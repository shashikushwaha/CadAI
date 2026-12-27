"""Qt viewport using VTK for display and picking."""
import os
import math
import time
os.environ.setdefault("QT_API", "pyside6")

from PySide6 import QtWidgets  # select PySide6 before VTK imports Qt
from PySide6.QtCore import Qt
from vtkmodules.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkRenderingCore import vtkActor, vtkPolyDataMapper, vtkRenderer, vtkPropPicker, vtkCellPicker, vtkTextActor
import vtkmodules.vtkRenderingOpenGL2  # register rendering backend
import vtkmodules.vtkInteractionStyle
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleTrackballCamera


class Viewer(QVTKRenderWindowInteractor):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.renderer = vtkRenderer()
        self.renderer.SetBackground(0.12, 0.16, 0.22)
        camera = self.renderer.GetActiveCamera()
        camera.SetPosition(1, 1, 1)
        camera.SetViewUp(0, 0, 1)
        self.GetRenderWindow().AddRenderer(self.renderer)
        self.actors = {}
        self.edge_actors = {}
        self.shapes = {}
        self.selected = set()
        self.selection_mode = 'Body'
        self.subselection = set()
        self.on_select = lambda key, additive=False: None
        self.on_context = lambda key, pos: None
        self.on_plane_click = None
        self.sketch_z = 0.0
        self.sketch_plane = 'XY'
        self.grid_step = 1.0
        self.grid_snap = False
        self.grid_actors = []
        self.dimension_props = []
        self.sketch_hud = None
        self.grid_signature = None
        self.last_cursor_render = 0.0
        self.on_grid_step = lambda step: None
        self.press_position = None
        self.right_position = None
        interactor = self.GetRenderWindow().GetInteractor()
        interactor.SetInteractorStyle(vtkInteractorStyleTrackballCamera())

    def initialize_view(self):
        from vtkmodules.vtkInteractionWidgets import vtkOrientationMarkerWidget
        from vtkmodules.vtkRenderingAnnotation import vtkAxesActor
        self.Initialize()
        self.axes = vtkAxesActor()
        self.axes_marker = vtkOrientationMarkerWidget()
        self.axes_marker.SetOrientationMarker(self.axes)
        self.axes_marker.SetInteractor(self.GetRenderWindow().GetInteractor())
        self.axes_marker.SetViewport(0.0, 0.0, 0.13, 0.18)
        self.axes_marker.SetEnabled(1)
        self.axes_marker.InteractiveOff()
        self.GetRenderWindow().Render()
    def display_position(self, pos):
        width, height = self.GetRenderWindow().GetSize()
        return (int(pos.x() * width / max(1, self.width())),
                height - 1 - int(pos.y() * height / max(1, self.height())))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.press_position = event.position()
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_position = event.position()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        pos = event.position()
        if event.button() == Qt.MouseButton.LeftButton and self.press_position is not None:
            if (pos - self.press_position).manhattanLength() <= 5:
                x, y = self.display_position(pos)
                if self.on_plane_click:
                    p = self.sketch_cursor_position(x, y)
                    self.sketch_hud.SetInput(f'{self.sketch_plane}   X {p[0]:.3f}   Y {p[1]:.3f}   |   Grid {self.grid_step:g}')
                    self.on_plane_click(p)
                else:
                    self.pick(x, y, bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier))
            self.press_position = None
        elif event.button() == Qt.MouseButton.RightButton and self.right_position is not None:
            if not self.on_plane_click and (pos - self.right_position).manhattanLength() <= 5:
                key = self.pick_key(*self.display_position(pos))
                if key is not None:
                    self.on_context(key, event.globalPosition().toPoint())
            self.right_position = None

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        if self.on_plane_click and self.sketch_hud:
            x, y = self.display_position(event.position())
            p = self.sketch_cursor_position(x, y)
            self.sketch_hud.SetInput(f'{self.sketch_plane}   X {p[0]:.3f}   Y {p[1]:.3f}   |   Grid {self.grid_step:g}')
            now = time.monotonic()
            if now - self.last_cursor_render > 0.033:
                self.last_cursor_render = now
                self.GetRenderWindow().Render()

    def sketch_cursor_position(self, x, y):
        u, v, _ = self.plane_position(x, y)
        if self.grid_snap:
            u, v = round(u / self.grid_step) * self.grid_step, round(v / self.grid_step) * self.grid_step
        return u, v, 0

    def grid_world(self, u, v):
        if self.sketch_plane == 'XZ': return (u, 0, v)
        if self.sketch_plane == 'YZ': return (0, u, v)
        return (u, v, 0)

    def clear_dimension_labels(self):
        for prop in self.dimension_props:
            self.renderer.RemoveViewProp(prop)
        self.dimension_props.clear()

    def add_dimension_label(self, position, text, segments=()):
        from vtkmodules.vtkRenderingCore import vtkBillboardTextActor3D
        label = vtkBillboardTextActor3D()
        label.SetInput(text)
        label.SetPosition(*self.grid_world(*position))
        prop = label.GetTextProperty()
        prop.SetFontSize(14)
        prop.SetColor(1, .83, .38)
        prop.SetBackgroundColor(.10, .14, .20)
        prop.SetBackgroundOpacity(.8)
        label.PickableOff()
        self.renderer.AddViewProp(label)
        self.dimension_props.append(label)
        if segments:
            points, lines, data = vtkPoints(), vtkCellArray(), vtkPolyData()
            for a, b in segments:
                lines.InsertNextCell(2)
                for p in (a, b):
                    lines.InsertCellPoint(points.InsertNextPoint(*self.grid_world(*p)))
            data.SetPoints(points)
            data.SetLines(lines)
            mapper = vtkPolyDataMapper()
            mapper.SetInputData(data)
            actor = vtkActor()
            actor.SetMapper(mapper)
            actor.GetProperty().SetColor(1, .75, .28)
            actor.PickableOff()
            self.renderer.AddActor(actor)
            self.dimension_props.append(actor)

    def update_grid(self, caller=None, event=None):
        camera = self.renderer.GetActiveCamera()
        scale = max(camera.GetParallelScale(), 1e-6)
        width, height = self.GetRenderWindow().GetSize()
        if height <= 0: return
        focal = camera.GetFocalPoint()
        u, v = ((focal[0], focal[1]) if self.sketch_plane == 'XY' else
                (focal[0], focal[2]) if self.sketch_plane == 'XZ' else (focal[1], focal[2]))
        raw = 2 * scale / 22
        power = 10 ** math.floor(math.log10(raw))
        step = min((power, 2*power, 5*power, 10*power), key=lambda n: abs(n-raw))
        half_v = scale * 1.15
        half_u = scale * max(width, 1) / height * 1.15
        bounds = (math.floor((u-half_u)/step), math.ceil((u+half_u)/step),
                  math.floor((v-half_v)/step), math.ceil((v+half_v)/step))
        signature = (self.sketch_plane, step, bounds)
        if signature == self.grid_signature: return
        self.grid_signature = signature
        self.grid_step = step
        self.on_grid_step(step)
        for actor in self.grid_actors:
            self.renderer.RemoveActor(actor)
        self.grid_actors.clear()
        groups = [[], [], []]
        for i in range(bounds[0], bounds[1]+1):
            groups[2 if i == 0 else 1 if i % 5 == 0 else 0].append(((i*step,bounds[2]*step),(i*step,bounds[3]*step)))
        for i in range(bounds[2], bounds[3]+1):
            groups[2 if i == 0 else 1 if i % 5 == 0 else 0].append(((bounds[0]*step,i*step),(bounds[1]*step,i*step)))
        for segments, color in zip(groups, ((.22,.29,.38), (.31,.40,.51), (.42,.68,.85))):
            points, lines, data = vtkPoints(), vtkCellArray(), vtkPolyData()
            for a, b in segments:
                lines.InsertNextCell(2)
                for p in (a, b):
                    lines.InsertCellPoint(points.InsertNextPoint(*self.grid_world(*p)))
            data.SetPoints(points)
            data.SetLines(lines)
            mapper = vtkPolyDataMapper()
            mapper.SetInputData(data)
            actor = vtkActor()
            actor.SetMapper(mapper)
            actor.GetProperty().SetColor(*color)
            actor.PickableOff()
            self.renderer.AddActor(actor)
            self.grid_actors.append(actor)

    def plane_position(self, x, y):
        points = []
        for depth in (0, 1):
            self.renderer.SetDisplayPoint(x, y, depth)
            self.renderer.DisplayToWorld()
            p = self.renderer.GetWorldPoint()
            points.append([p[i] / p[3] for i in range(3)])
        a, b = points
        axis = {'XY': 2, 'XZ': 1, 'YZ': 0}[self.sketch_plane]
        t = -a[axis] / (b[axis] - a[axis]) if abs(b[axis] - a[axis]) > 1e-9 else 0
        p = [a[i] + t * (b[i] - a[i]) for i in range(3)]
        return (p[0], p[1], 0) if axis == 2 else (p[0], p[2], 0) if axis == 1 else (p[1], p[2], 0)

    def sketch_view(self):
        camera = self.renderer.GetActiveCamera()
        self.saved_camera = camera.NewInstance()
        self.saved_camera.DeepCopy(camera)
        position, up = {'XY': ((0,0,100),(0,1,0)), 'XZ': ((0,-100,0),(0,0,1)),
                        'YZ': ((100,0,0),(0,0,1))}[self.sketch_plane]
        camera.SetFocalPoint(0, 0, 0)
        camera.SetPosition(*position)
        camera.SetViewUp(*up)
        camera.ParallelProjectionOn()
        camera.SetParallelScale(25)
        self.grid_signature = None
        self.grid_observer = self.renderer.AddObserver('StartEvent', self.update_grid)
        self.sketch_hud = vtkTextActor()
        self.sketch_hud.GetPositionCoordinate().SetCoordinateSystemToNormalizedViewport()
        self.sketch_hud.SetPosition(.02, .94)
        text = self.sketch_hud.GetTextProperty()
        text.SetFontSize(15)
        text.SetColor(.85, .92, 1)
        text.SetBackgroundColor(.08, .12, .18)
        text.SetBackgroundOpacity(.85)
        self.sketch_hud.SetInput(f'{self.sketch_plane}   X 0.000   Y 0.000')
        self.renderer.AddActor2D(self.sketch_hud)
        self.GetRenderWindow().Render()

    def end_sketch_view(self):
        self.clear_dimension_labels()
        self.renderer.RemoveObserver(self.grid_observer)
        for actor in self.grid_actors:
            self.renderer.RemoveActor(actor)
        self.grid_actors.clear()
        if self.sketch_hud:
            self.renderer.RemoveActor2D(self.sketch_hud)
            self.sketch_hud = None
        self.grid_snap = False
        camera = self.renderer.GetActiveCamera()
        camera.DeepCopy(self.saved_camera)
        self.GetRenderWindow().Render()

    def add_shape(self, key, shape, fit=True):
        if isinstance(key, int):
            self.shapes[key] = shape
        points = vtkPoints()
        cells = vtkCellArray()
        verts, triangles = shape.tessellate(0.15)
        for v in verts:
            points.InsertNextPoint(v.x, v.y, v.z)
        for tri in triangles:
            cells.InsertNextCell(3)
            for i in tri:
                cells.InsertCellPoint(i)
        data = vtkPolyData()
        data.SetPoints(points)
        data.SetPolys(cells)
        lines = vtkCellArray()
        if not triangles:
            for vertex in shape.Vertices():
                p = vertex.Center()
                idx = points.InsertNextPoint(p.x, p.y, p.z)
                lines.InsertNextCell(1)
                lines.InsertCellPoint(idx)
            data.SetVerts(lines)
            lines = vtkCellArray()
        if not triangles:
            for edge in shape.Edges():
                samples, _ = edge.sample(32)
                lines.InsertNextCell(len(samples))
                for p in samples:
                    lines.InsertCellPoint(points.InsertNextPoint(p.x, p.y, p.z))
            data.SetLines(lines)
        mapper = vtkPolyDataMapper()
        mapper.SetInputData(data)
        actor = vtkActor()
        actor.SetMapper(mapper)
        palette = ((0.65, 0.77, 0.9), (0.48, 0.78, 0.72), (0.72, 0.65, 0.88),
                   (0.88, 0.70, 0.48), (0.56, 0.73, 0.86))
        color = palette[(key - 1) % len(palette)] if isinstance(key, int) else palette[0]
        actor.GetProperty().SetColor(*color)
        actor._base_color = color
        actor.GetProperty().SetPointSize(8)
        actor.GetProperty().SetLineWidth(2)
        self.renderer.AddActor(actor)
        self.actors[key] = actor
        if isinstance(key, int) and triangles:
            self.add_boundary_edges(key, shape)
        if fit:
            self.fit()

    def add_boundary_edges(self, key, shape):
        # Draw the BRep curves separately. Mesh triangle edges are not CAD edges.
        points = vtkPoints()
        lines = vtkCellArray()
        for edge in shape.Edges():
            samples, _ = edge.sample(2 if edge.geomType() == 'LINE' else 64)
            lines.InsertNextCell(len(samples))
            for point in samples:
                lines.InsertCellPoint(points.InsertNextPoint(point.x, point.y, point.z))
        data = vtkPolyData()
        data.SetPoints(points)
        data.SetLines(lines)
        mapper = vtkPolyDataMapper()
        mapper.SetInputData(data)
        mapper.SetResolveCoincidentTopologyToPolygonOffset()
        mapper.SetRelativeCoincidentTopologyLineOffsetParameters(0, -2)
        actor = vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(0.18, 0.24, 0.31)
        actor.GetProperty().SetLineWidth(1.5)
        actor.PickableOff()
        self.renderer.AddActor(actor)
        self.edge_actors[key] = actor

    def remove_shape(self, key):
        self.shapes.pop(key, None)
        edges = self.edge_actors.pop(key, None)
        if edges:
            self.renderer.RemoveActor(edges)
        actor = self.actors.pop(key, None)
        if actor:
            self.renderer.RemoveActor(actor)
        self.GetRenderWindow().Render()

    def set_shape_visible(self, key, visible):
        if not visible:
            for token in list(self.subselection):
                if token[0] == key:
                    self.remove_highlight(token)
        if key in self.actors:
            self.actors[key].SetVisibility(visible)
        if key in self.edge_actors:
            self.edge_actors[key].SetVisibility(visible)
        self.GetRenderWindow().Render()

    def select(self, keys):
        for key in self.selected:
            if key in self.actors:
                actor = self.actors[key]
                actor.GetProperty().SetColor(*actor._base_color)
        self.selected = set(keys)
        for key in self.selected:
            if key in self.actors:
                self.actors[key].GetProperty().SetColor(1, 0.65, 0.2)
        self.GetRenderWindow().Render()

    def pick(self, x, y, additive=False):
        key = self.pick_key(x, y)
        if self.selection_mode == 'Body':
            self.clear_subselection()
            self.on_select(key, additive)
            return
        import cadquery as cq
        best = None
        best_distance = float('inf')
        if self.selection_mode == 'Face':
            if key is None:
                return
            picker = vtkCellPicker()
            picker.SetTolerance(0.005)
            picker.PickFromListOn()
            picker.AddPickList(self.actors[key])
            if not picker.Pick(x, y, 0, self.renderer):
                return
            point = cq.Vertex.makeVertex(*picker.GetPickPosition())
            for index, face in enumerate(self.shapes[key].Faces()):
                distance = face.distance(point)
                if distance < best_distance:
                    best, best_distance = (key, index, face), distance
        else:
            # Search projected CAD edges and vertices, including just outside the silhouette.
            candidates_keys = [key] if key is not None else [
                k for k in self.shapes if self.actors[k].GetVisibility()]
            for body in candidates_keys:
                shape = self.shapes[body]
                candidates = shape.Vertices() if self.selection_mode == 'Point' else shape.Edges()
                for index, candidate in enumerate(candidates):
                    if self.selection_mode == 'Line' and candidate.geomType() != 'LINE':
                        continue
                    samples = [candidate.Center()] if self.selection_mode == 'Point' else candidate.sample(64)[0]
                    projected = [self.screen_position(p) for p in samples]
                    distance = min(math.hypot(px - x, py - y) for px, py in projected)
                    if distance < best_distance:
                        best, best_distance = (body, index, candidate), distance
        tolerance = 12 * self.GetRenderWindow().GetSize()[0] / max(1, self.width())
        if best is None or (self.selection_mode != 'Face' and best_distance > tolerance):
            return
        key, index, subshape = best
        token = (key, self.selection_mode, index)
        if token in self.subselection:
            self.remove_highlight(token)
        else:
            self.add_shape(token, subshape, fit=False)
            actor = self.actors[token]
            actor.GetProperty().SetColor(1, 0.65, 0.2)
            actor.GetProperty().SetLineWidth(4)
            actor.GetProperty().SetPointSize(10)
            actor.PickableOff()
            if self.selection_mode == 'Face':
                actor.GetProperty().SetOpacity(0.75)
            self.subselection.add(token)
        self.GetRenderWindow().Render()

    def screen_position(self, point):
        self.renderer.SetWorldPoint(point.x, point.y, point.z, 1)
        self.renderer.WorldToDisplay()
        return self.renderer.GetDisplayPoint()[:2]

    def remove_highlight(self, token):
        self.subselection.discard(token)
        self.remove_shape(token)

    def clear_subselection(self):
        for token in list(self.subselection):
            self.remove_highlight(token)

    def set_selection_mode(self, mode):
        self.clear_subselection()
        self.selection_mode = mode
        self.on_select(None, False)

    def pick_key(self, x, y):
        picker = vtkPropPicker()
        picker.Pick(x, y, 0, self.renderer)
        return next((k for k, a in self.actors.items() if a == picker.GetActor()), None)

    def fit(self):
        self.renderer.ResetCamera()
        self.GetRenderWindow().Render()
