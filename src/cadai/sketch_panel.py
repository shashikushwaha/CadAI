"""Interactive planar sketch tools, dimensions and constraint editing."""
import copy
import math
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QComboBox, QDoubleSpinBox, QSpinBox, QPushButton, QListWidget,
    QListWidgetItem, QCheckBox, QTabWidget, QDialog, QDialogButtonBox, QMessageBox, QInputDialog)
from . import geometry, sketch_constraints as solver
import numpy as np


class SketchPanel(QDockWidget):
    def __init__(self, window, data, finish, cancel):
        super().__init__('Sketch · XY plane', window)
        data = copy.deepcopy(data)
        self.commands = data.get('commands', []) if isinstance(data, dict) else data
        self.constraints = data.get('constraints', []) if isinstance(data, dict) else []
        self.plane = data.get('plane', 'XY') if isinstance(data, dict) else 'XY'
        self.setWindowTitle(f'Sketch · {self.plane} plane')
        self.pending, self.undo_stack, self.redo_stack = [], [], []
        self.preview = lambda: None
        self.finish_callback, self.cancel_callback = finish, cancel
        panel = QWidget()
        layout = QVBoxLayout(panel)
        tabs = QTabWidget()
        draw, constrain = QWidget(), QWidget()
        draw_layout, constraint_layout = QVBoxLayout(draw), QVBoxLayout(constrain)
        tabs.addTab(draw, 'Draw')
        tabs.addTab(constrain, 'Constraints')
        layout.addWidget(tabs)
        self.mode = QComboBox()
        self.mode.addItems(['Line', 'Arc', 'Circle', 'Rectangle', 'Center rectangle', 'Ellipse', 'Polygon', 'Spline', 'Select'])
        draw_layout.addWidget(self.mode)
        self.mode.currentTextChanged.connect(self.change_mode)
        tabs.currentChanged.connect(lambda i: self.mode.setCurrentText('Select' if i else 'Line'))
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        draw_layout.addWidget(self.hint)
        form = QFormLayout()
        self.x, self.y = QDoubleSpinBox(), QDoubleSpinBox()
        for field in (self.x, self.y):
            field.setRange(-1e6, 1e6)
            field.setDecimals(4)
        form.addRow('X', self.x)
        form.addRow('Y', self.y)
        self.sides = QSpinBox()
        self.sides.setRange(3, 100)
        self.sides.setValue(6)
        form.addRow('Polygon sides', self.sides)
        draw_layout.addLayout(form)
        self.construction = QCheckBox('Construction geometry')
        self.grid = QCheckBox('Snap to grid')
        self.grid_step = 1.0
        self.grid_info = QLabel('Grid spacing: 1')
        self.last_click = QLabel('Last point: —')
        self.last_click.setWordWrap(True)
        draw_layout.addWidget(self.construction)
        draw_layout.addWidget(self.grid)
        draw_layout.addWidget(self.grid_info)
        draw_layout.addWidget(self.last_click)
        for title, callback in [('Add coordinate', lambda: self.add_point((self.x.value(), self.y.value(), 0), False)),
                                ('Finish spline', self.finish_spline), ('Close profile', self.close_profile)]:
            button = QPushButton(title)
            button.clicked.connect(callback)
            draw_layout.addWidget(button)
        draw_layout.addStretch()
        constraint_layout.addWidget(QLabel('Select entities in the list or viewport.'))
        self.constraint_type = QComboBox()
        self.constraint_type.addItems(['Horizontal', 'Vertical', 'Coincident', 'Concentric', 'Parallel',
            'Perpendicular', 'Equal length', 'Equal radius', 'Tangent', 'Midpoint', 'Fix', 'Length', 'Radius', 'X coordinate', 'Y coordinate'])
        constraint_layout.addWidget(self.constraint_type)
        add = QPushButton('Apply constraint / dimension')
        add.clicked.connect(self.add_constraint)
        constraint_layout.addWidget(add)
        dimension = QPushButton('Add dimension…')
        dimension.clicked.connect(self.dimension_dialog)
        constraint_layout.addWidget(dimension)
        self.constraint_list = QListWidget()
        self.constraint_list.itemDoubleClicked.connect(lambda item: self.edit_dimension())
        constraint_layout.addWidget(self.constraint_list, 1)
        edit_dimension = QPushButton('Edit dimension…')
        edit_dimension.clicked.connect(self.edit_dimension)
        constraint_layout.addWidget(edit_dimension)
        remove = QPushButton('Remove selected constraint')
        remove.clicked.connect(self.remove_constraint)
        constraint_layout.addWidget(remove)
        self.status = QLabel()
        self.status.setWordWrap(True)
        constraint_layout.addWidget(self.status)
        layout.addWidget(QLabel('Sketch entities · Ctrl + click for multiple'))
        self.list = QListWidget()
        self.list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.list.itemSelectionChanged.connect(lambda: self.preview())
        layout.addWidget(self.list, 1)
        for row in [[('Edit', self.edit_entity), ('Delete', self.delete_entities)],
                    [('Construction', self.toggle_construction), ('Offset', self.offset)],
                    [('Trim / extend', self.trim), ('Mirror X', lambda: self.mirror(0))],
                    [('Mirror Y', lambda: self.mirror(1))],
                    [('Undo', self.undo), ('Redo', self.redo)]]:
            bar = QHBoxLayout()
            for title, callback in row:
                button = QPushButton(title)
                button.clicked.connect(callback)
                bar.addWidget(button)
            layout.addLayout(bar)
        for title, callback in [('Finish sketch', finish), ('Cancel', cancel)]:
            button = QPushButton(title)
            button.clicked.connect(callback)
            layout.addWidget(button)
        self.setWidget(panel)
        self.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        self.change_mode('Line')
        self.refresh()

    def snapshot(self):
        return copy.deepcopy((self.commands, self.constraints, self.pending))

    def remember(self):
        self.undo_stack.append(self.snapshot())
        self.redo_stack.clear()

    def restore(self, state):
        self.commands, self.constraints, self.pending = state
        self.refresh()

    def refresh(self):
        self.list.blockSignals(True)
        self.list.clear()
        for i, (kind, points) in enumerate(self.commands):
            self.list.addItem(f'{i+1}. {kind.replace("construction_", "Construction · ").title()}')
        self.list.blockSignals(False)
        self.constraint_list.clear()
        for c in self.constraints:
            value = f" = {c['value']:g}" if c.get('value') is not None else ''
            self.constraint_list.addItem(f"{c['name']} ({', '.join(str(i+1) for i in c['ids'])}){value}")
        try:
            _, dof = solver.solve(self.commands, self.constraints)
            self.status.setText('Fully constrained' if dof == 0 else f'{dof} degrees of freedom')
        except Exception as exc:
            self.status.setText(str(exc))
        self.preview()

    def change_mode(self, mode):
        self.pending = []
        self.hint.setText({'Line':'Click start and end. Lines continue from the last point.',
            'Arc':'Click start, a point on the arc, then end.', 'Circle':'Click center and a point on the circle.',
            'Rectangle':'Click opposite corners.', 'Center rectangle':'Click center and a corner.',
            'Ellipse':'Click center, X radius and Y radius.', 'Polygon':'Click center and a vertex.',
            'Spline':'Click points, then Finish spline.', 'Select':'Click a curve to toggle selection.'}.get(mode, ''))
        self.preview()

    def ids(self):
        return sorted(self.list.row(item) for item in self.list.selectedItems())

    def add_commands(self, commands, auto_axes=False):
        self.remember()
        start = len(self.commands)
        prefix = 'construction_' if self.construction.isChecked() else ''
        self.commands.extend((prefix+k, list(p)) for k,p in commands)
        ids = range(start, len(self.commands))
        solver.join_coincident(self.commands, self.constraints, ids)
        if auto_axes:
            for i in ids:
                p,q = self.commands[i][1]
                axis = 'Horizontal' if abs(p[1]-q[1]) < 1e-8 else 'Vertical'
                self.constraints.append(solver.make_constraint(axis, [i], self.commands))
        self.refresh()

    def add_point(self, point, snap=True):
        p = tuple(round(v, 4) for v in point)
        mode = self.mode.currentText()
        if mode == 'Select':
            self.last_click.setText(f'Last point: X {p[0]:.4f}  Y {p[1]:.4f}')
            self.pick_curve(p)
            return
        if snap and self.grid.isChecked():
            p = (round(p[0] / self.grid_step) * self.grid_step, round(p[1] / self.grid_step) * self.grid_step, 0)
        elif snap:
            for _, pts in self.commands:
                for q in pts:
                    if math.dist(p, q) < 0.3:
                        p = q
        self.last_click.setText(f'Last point: X {p[0]:.4f}  Y {p[1]:.4f}')
        self.x.setValue(p[0])
        self.y.setValue(p[1])
        if self.pending and p == self.pending[-1]:
            return
        self.pending.append(p)
        n = {'Line':2, 'Arc':3, 'Circle':2, 'Rectangle':2, 'Center rectangle':2,
             'Ellipse':3, 'Polygon':2}.get(mode)
        if n and len(self.pending) == n:
            pts, self.pending = self.pending, []
            if mode in ('Rectangle', 'Center rectangle'):
                (x,y,_),(u,v,_) = pts
                if mode == 'Center rectangle':
                    x,y,u,v = 2*x-u,2*y-v,u,v
                corners = [(x,y,0),(u,y,0),(u,v,0),(x,v,0)]
                if x != u and y != v:
                    self.add_commands([('line',[corners[i],corners[(i+1)%4]]) for i in range(4)], True)
            elif mode == 'Polygon':
                x,y,_ = pts[0]
                r = math.dist(pts[0], pts[1])
                a = math.atan2(pts[1][1]-y, pts[1][0]-x)
                count = self.sides.value()
                corners = [(x+r*math.cos(a+2*math.pi*i/count), y+r*math.sin(a+2*math.pi*i/count), 0) for i in range(count)]
                if r > 1e-7:
                    self.add_commands([('line',[corners[i],corners[(i+1)%count]]) for i in range(count)])
            else:
                if mode == 'Ellipse':
                    c = pts[0]
                    pts = [c, (pts[1][0],c[1],0), (c[0],pts[2][1],0)]
                elif mode == 'Circle':
                    c = pts[0]
                    pts = [c, (c[0] + math.dist(c, pts[1]), c[1], 0)]
                self.add_commands([(mode.lower(), pts)])
                if mode == 'Line' and pts[-1] != self.commands[0][1][0]:
                    self.pending = [pts[-1]]
        self.preview()

    def set_grid_step(self, step):
        self.grid_step = step
        self.grid_info.setText(f'Grid spacing: {step:g}')

    def finish_spline(self):
        if self.mode.currentText() == 'Spline' and len(self.pending) >= 2:
            pts, self.pending = self.pending, []
            self.add_commands([('spline', pts)])

    def close_profile(self):
        self.finish_spline()
        if self.commands and solver.endpoints(self.commands[0]) and solver.endpoints(self.commands[-1]):
            start, end = self.commands[0][1][0], self.commands[-1][1][-1]
            if start != end:
                self.add_commands([('line',[end,start])])
            self.pending = []
            self.refresh()

    def pick_curve(self, point):
        import cadquery as cq
        vertex = cq.Vertex.makeVertex(*point)
        best = (float('inf'), -1)
        for i, command in enumerate(self.commands):
            try:
                distance = geometry.sketch([command], True).distance(vertex)
                best = min(best, (distance, i))
            except Exception:
                pass
        if best[0] < 0.5 and best[1] >= 0:
            item = self.list.item(best[1])
            item.setSelected(not item.isSelected())

    def apply_constraints(self, constraints):
        try:
            commands, _ = solver.solve(self.commands, constraints)
        except Exception as exc:
            QMessageBox.warning(self, 'Sketch constraints', str(exc))
            return
        self.remember()
        self.commands, self.constraints = commands, constraints
        self.refresh()

    def add_constraint(self):
        name = self.constraint_type.currentText()
        value = None
        if name in ('Length','Radius','X coordinate','Y coordinate'):
            value, ok = QInputDialog.getDouble(self, name, 'Value', 10, 0.001 if name in ('Length','Radius') else -1e6, 1e6, 4)
            if not ok: return
        try:
            c = solver.make_constraint(name, self.ids(), self.commands, value)
            self.apply_constraints(self.constraints + [c])
        except ValueError as exc:
            QMessageBox.warning(self, 'Sketch constraints', str(exc))

    def dimension_dialog(self):
        if not self.commands:
            QMessageBox.information(self, 'Dimension', 'Draw a sketch entity first.')
            return
        dialog = QDialog(self)
        dialog.setWindowTitle('Add sketch dimension')
        form = QFormLayout(dialog)
        dimension = QComboBox()
        dimension.addItems(list(solver.DIMENSIONS))
        form.addRow('Dimension type', dimension)
        entities, points, rows = [], [], []
        selected = self.ids()
        for n in range(2):
            row = QWidget()
            layout = QVBoxLayout(row)
            layout.setContentsMargins(0, 0, 0, 0)
            entity, point = QComboBox(), QComboBox()
            for i, (kind, _) in enumerate(self.commands):
                entity.addItem(f'{i+1} · {kind.removeprefix("construction_").title()}', i)
            if selected:
                entity.setCurrentIndex(selected[min(n, len(selected)-1)])
            elif n and len(self.commands) > 1:
                entity.setCurrentIndex(1)
            layout.addWidget(entity)
            layout.addWidget(point)
            form.addRow(f'Reference {n+1}', row)
            entities.append(entity)
            points.append(point)
            rows.append(row)
        value = QDoubleSpinBox()
        value.setDecimals(4)
        value.setRange(-1e6, 1e6)
        form.addRow('Value (degrees for angles)', value)
        def refs():
            return [{'entity': entities[i].currentData(), 'point': points[i].currentData()}
                    for i in range(solver.DIMENSIONS[dimension.currentText()])]
        def measure():
            try:
                p = [np.array(pts, dtype=float)[:, :2] for _, pts in self.commands]
                value.setValue(float(solver.dimension_measure(dimension.currentText(), refs(), p, self.commands)))
            except (ValueError, IndexError, TypeError, ZeroDivisionError):
                pass
        def fill_points(i):
            combo = points[i]
            combo.blockSignals(True)
            combo.clear()
            kind, coords = self.commands[entities[i].currentData()]
            kind = kind.removeprefix('construction_')
            if kind in ('circle', 'ellipse'):
                combo.addItem('Center', 0)
            else:
                for j in range(len(coords)):
                    label = 'Start' if j == 0 else 'End' if j == len(coords)-1 else f'Point {j+1}'
                    combo.addItem(label, j)
                if kind == 'line': combo.addItem('Midpoint', 'midpoint')
            combo.blockSignals(False)
            measure()
        def configure():
            name = dimension.currentText()
            for i, row in enumerate(rows):
                row.setVisible(i < solver.DIMENSIONS[name])
                points[i].setVisible(name in ('Point distance','Horizontal distance','Vertical distance','Point to line','X coordinate','Y coordinate'))
            measure()
        for i in range(2):
            fill_points(i)
            entities[i].currentIndexChanged.connect(lambda _, n=i: fill_points(n))
            points[i].currentIndexChanged.connect(measure)
        dimension.currentTextChanged.connect(configure)
        configure()
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        def accept():
            try:
                c = solver.make_dimension(dimension.currentText(), refs(), self.commands, value.value())
                extra = [c]
                if dimension.currentText() == 'Line spacing':
                    extra.append(solver.make_constraint('Parallel', c['ids'], self.commands))
                solved, _ = solver.solve(self.commands, self.constraints + extra)
            except Exception as exc:
                QMessageBox.warning(dialog, 'Dimension', str(exc))
                return
            self.remember()
            self.commands = solved
            self.constraints.extend(extra)
            self.refresh()
            dialog.accept()
        box.accepted.connect(accept)
        box.rejected.connect(dialog.reject)
        form.addRow(box)
        dialog.exec()

    def edit_dimension(self):
        i = self.constraint_list.currentRow()
        if i < 0: return
        c = self.constraints[i]
        if c.get('value') is None: return
        value, ok = QInputDialog.getDouble(self, 'Edit dimension', c['name'], c['value'], -1e6, 1e6, 4)
        if ok:
            if c['name'] not in ('X coordinate', 'Y coordinate') and value <= 0:
                QMessageBox.warning(self, 'Dimension', 'Dimension must be positive.')
                return
            constraints = copy.deepcopy(self.constraints)
            constraints[i]['value'] = value
            self.apply_constraints(constraints)

    def remove_constraint(self):
        i = self.constraint_list.currentRow()
        if i >= 0:
            self.remember()
            self.constraints.pop(i)
            self.refresh()

    def edit_entity(self):
        ids = self.ids()
        if len(ids) != 1: return
        i = ids[0]
        dialog = QDialog(self)
        dialog.setWindowTitle('Edit entity coordinates')
        form = QFormLayout(dialog)
        fields = []
        for n, p in enumerate(self.commands[i][1], 1):
            pair = []
            row = QHBoxLayout()
            for v in p[:2]:
                field = QDoubleSpinBox()
                field.setRange(-1e6, 1e6)
                field.setDecimals(4)
                field.setValue(v)
                row.addWidget(field)
                pair.append(field)
            form.addRow(f'Point {n} · X / Y', row)
            fields.append(pair)
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dialog.accept)
        box.rejected.connect(dialog.reject)
        form.addRow(box)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            commands = copy.deepcopy(self.commands)
            commands[i] = (commands[i][0], [(a.value(),b.value(),0) for a,b in fields])
            try:
                solved, _ = solver.solve(commands, self.constraints)
                geometry.sketch(solved, True)
            except Exception as exc:
                QMessageBox.warning(self, 'Edit entity', str(exc))
                return
            self.remember()
            self.commands = solved
            self.refresh()

    def delete_entities(self):
        ids = set(self.ids())
        if not ids: return
        self.remember()
        mapping = {old:new for new,old in enumerate(i for i in range(len(self.commands)) if i not in ids)}
        self.commands = [c for i,c in enumerate(self.commands) if i not in ids]
        self.constraints = [dict(c, ids=[mapping[i] for i in c['ids']],
            **({'refs': [dict(r, entity=mapping[r['entity']]) for r in c['refs']]} if 'refs' in c else {}))
            for c in self.constraints if not ids.intersection(c['ids'])]
        self.pending = []
        self.refresh()

    def toggle_construction(self):
        ids = self.ids()
        if not ids: return
        self.remember()
        for i in ids:
            k,p = self.commands[i]
            self.commands[i] = (k.removeprefix('construction_') if k.startswith('construction_') else 'construction_'+k, p)
        self.refresh()

    def offset(self):
        ids = self.ids()
        if len(ids) != 1: return
        d, ok = QInputDialog.getDouble(self, 'Offset', 'Distance', 2, -1e6, 1e6, 4)
        if not ok or d == 0: return
        k, pts = self.commands[ids[0]]
        kind = solver.kind(self.commands[ids[0]])
        if kind == 'line':
            a,b = pts
            length = math.hypot(b[0]-a[0], b[1]-a[1])
            if length < 1e-8: return
            dx,dy = -(b[1]-a[1])*d/length, (b[0]-a[0])*d/length
            out = [(p[0]+dx,p[1]+dy,0) for p in pts]
        elif kind == 'circle':
            a,b = pts
            r = math.dist(a,b)
            if r < 1e-8 or r+d <= 0: return
            out = [a, (a[0]+(b[0]-a[0])*(r+d)/r,a[1]+(b[1]-a[1])*(r+d)/r,0)]
        else:
            QMessageBox.information(self, 'Offset', 'Offset currently supports lines and circles.')
            return
        self.add_commands([(kind,out)])

    def mirror(self, axis):
        ids = self.ids()
        if not ids: return
        self.remember()
        new = []
        for i in ids:
            k, pts = self.commands[i]
            new.append((k, [(-x if axis == 0 else x, -y if axis == 1 else y, z) for x,y,z in pts]))
        self.commands.extend(new)
        solver.join_coincident(self.commands, self.constraints, range(len(self.commands)-len(new),len(self.commands)))
        self.refresh()

    def trim(self):
        ids = self.ids()
        if len(ids) != 2 or any(solver.kind(self.commands[i]) != 'line' for i in ids):
            QMessageBox.information(self, 'Trim / extend', 'Select two lines. The first listed line is modified.')
            return
        i, j = ids
        a,b = self.commands[i][1]
        c,d = self.commands[j][1]
        vx,vy = b[0]-a[0], b[1]-a[1]
        wx,wy = d[0]-c[0], d[1]-c[1]
        cross = vx*wy-vy*wx
        if abs(cross) < 1e-9:
            QMessageBox.warning(self, 'Trim / extend', 'Parallel lines have no unique intersection.')
            return
        t = ((c[0]-a[0])*wy-(c[1]-a[1])*wx)/cross
        point = (a[0]+t*vx, a[1]+t*vy, 0)
        end, ok = QInputDialog.getItem(self, 'Trim / extend', 'Endpoint to move', ['Start', 'End'], 0, False)
        if not ok: return
        linked = [c for c in self.constraints if i in c['ids']]
        if linked and QMessageBox.question(self, 'Trim / extend', 'Remove constraints on the modified line?') != QMessageBox.StandardButton.Yes:
            return
        self.remember()
        points = list(self.commands[i][1])
        points[0 if end == 'Start' else 1] = point
        self.commands[i] = (self.commands[i][0], points)
        self.constraints = [c for c in self.constraints if i not in c['ids']]
        self.refresh()

    def undo(self):
        if self.pending:
            self.pending.pop()
            self.preview()
        elif self.undo_stack:
            self.redo_stack.append(self.snapshot())
            self.restore(self.undo_stack.pop())

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(self.snapshot())
            self.restore(self.redo_stack.pop())

    def data(self):
        return {'commands': copy.deepcopy(self.commands), 'constraints': copy.deepcopy(self.constraints), 'plane': self.plane}
