"""Desktop entry point. The original Qt Designer forms are loaded at runtime."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import cadquery as cq
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt, QTimer, QEventLoop
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFileDialog, QFormLayout, QHBoxLayout, QMainWindow, QMessageBox, QSplitter,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, QLineEdit, QToolBar, QMenuBar,
    QLabel, QHeaderView, QFrame, QSizePolicy, QMenu, QComboBox, QPushButton,
    QTabWidget, QToolButton, QStyle, QRadioButton, QButtonGroup, QDockWidget, QInputDialog, QTextBrowser)
from PySide6.QtGui import (QAction, QKeySequence, QIcon, QPixmap, QPainter,
                           QPainterPath, QPen, QColor)
from PySide6.QtCore import Signal, QSize
from . import geometry
from .viewer import Viewer
from .sketch_panel import SketchPanel
from . import features

ROOT = Path(__file__).resolve().parent


def load_form(name):
    root = ET.parse(ROOT / "forms" / name).getroot()
    # The original form uses a misspelled Qt class and workstation-only icons.
    for widget in root.iter("widget"):
        if widget.get("class") == "QComboBox":
            widget.set("class", "QComboBox")
    for parent in root.iter():
        for child in list(parent):
            if child.tag == "resources" or (child.tag == "property" and child.get("name") == "icon"):
                parent.remove(child)
    buffer = QBuffer()
    buffer.setData(QByteArray(ET.tostring(root)))
    buffer.open(QIODevice.OpenModeFlag.ReadOnly)
    loader = QUiLoader()
    widget = loader.load(buffer)
    if widget is None:
        raise RuntimeError(loader.errorString())
    return widget


def child(parent, cls, name):
    result = parent.findChild(cls, name)
    if result is None:
        raise RuntimeError(f"Missing form object {name}")
    return result


def coordinates(dialog, names):
    return [float(child(dialog, QLineEdit, n).text()) for n in names]


def validated_dialog(name, dimensions=False, initial=None):
    from PySide6.QtWidgets import QLineEdit
    dialog = load_form(name)
    names = [f"lineEdit{axis}Cor" for axis in "XYZ"]
    if dimensions:
        names += [f"lineEdit{axis}Length" for axis in "XYZ"]
    from PySide6.QtGui import QDoubleValidator
    for i, n in enumerate(names):
        field = child(dialog, QLineEdit, n)
        validator = QDoubleValidator(-1e6 if i < 3 else 1e-6, 1e6, 6, field)
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        validator.setLocale(__import__('PySide6.QtCore', fromlist=['QLocale']).QLocale.c())
        field.setValidator(validator)
        field.setText(f"{initial[i]:.6f}" if initial is not None else ("0" if i < 3 else "10"))
    box = child(dialog, QDialogButtonBox, "buttonBox")
    def accept():
        if all(child(dialog, QLineEdit, n).hasAcceptableInput() for n in names):
            dialog.accept()
        else:
            QMessageBox.warning(dialog, "Invalid input", "Enter valid coordinates and positive dimensions.")
    # Replace the Designer connection so validation controls acceptance.
    box.accepted.disconnect()
    box.accepted.connect(accept)
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    return coordinates(dialog, names)


def visibility_icon(visible):
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor('#91b7d9' if visible else '#778697'), 1.7))
    outline = QPainterPath()
    outline.moveTo(2, 12)
    outline.cubicTo(7, 4, 17, 4, 22, 12)
    outline.cubicTo(17, 20, 7, 20, 2, 12)
    painter.drawPath(outline)
    if visible:
        painter.drawEllipse(9, 9, 6, 6)
    else:
        painter.drawLine(4, 20, 20, 4)
    painter.end()
    return QIcon(pixmap)


def modeling_icon(name):
    cube = '<path d="M5 10 16 4 27 10 16 16Z" fill="#8cc8f5"/><path d="M5 10v13l11 6V16Z" fill="#5399d0"/><path d="M16 16 27 10v13l-11 6Z" fill="#356eaa"/>'
    marks = {
            'Block': cube,
            'Cylinder': '<ellipse cx="16" cy="8" rx="10" ry="4" fill="#8cc8f5"/><path d="M6 8v16c0 5 20 5 20 0V8c0 5-20 5-20 0Z" fill="#5399d0"/>',
            'Sphere': '<circle cx="16" cy="16" r="11" fill="#5399d0"/><ellipse cx="16" cy="16" rx="5" ry="11"/><path d="M5 16h22"/>',
            'Cone': '<path d="m16 3 11 22c0 5-22 5-22 0Z" fill="#5399d0"/><ellipse cx="16" cy="25" rx="11" ry="4"/>',
        'Union': cube + '<path d="M21 3v8m-4-4h8" stroke="#b2edaa" stroke-width="2.5"/>',
        'Subtract': cube + '<path d="M17 7h9" stroke="#ffd08a" stroke-width="2.5"/>',
        'Intersect': cube + '<path d="m18 7 5 3 5-3-5-3Z" fill="#f5b65f"/>',
        'Point': '<circle cx="16" cy="16" r="4" fill="#8cc8f5"/><path d="M16 4v6m0 12v6M4 16h6m12 0h6"/>',
        'Line': '<path d="M5 25 27 7" stroke="#8cc8f5" stroke-width="3"/><circle cx="5" cy="25" r="2"/><circle cx="27" cy="7" r="2"/>',
        'Fit view': '<path d="M5 12V5h7m8 0h7v7m0 8v7h-7m-8 0H5v-7" stroke-width="2.5"/><rect x="12" y="12" width="8" height="8" fill="#8cc8f5"/>',
            'Create sketch': '<path d="M4 23 14 5l14 6-10 17Z" fill="#356eaa"/><path d="m9 21 12-11 3 3-12 11Z" fill="#ffd08a"/>',
            'Extrude': cube + '<path d="M16 13V2m-4 4 4-4 4 4" stroke="#ffd08a" stroke-width="2"/>',
    }
    if name not in marks:
        return None
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><g stroke="#b6d8f5" stroke-width="1.3" stroke-linejoin="round" fill="none">{marks[name]}</g></svg>'
    pixmap = QPixmap()
    pixmap.loadFromData(svg.encode(), 'SVG')
    return QIcon(pixmap)


class FeatureTree(QTreeWidget):
    visibility_requested = Signal(object)

    def __init__(self):
        super().__init__()
        self.eye_pressed = False
        self.setIconSize(QSize(22, 22))

    def mousePressEvent(self, event):
        item = self.itemAt(event.position().toPoint())
        if item and event.button() == Qt.MouseButton.LeftButton:
            rect = self.visualItemRect(item)
            if 0 <= event.position().x() - rect.left() < 26:
                self.eye_pressed = True
                self.visibility_requested.emit(item)
                return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if self.eye_pressed and event.button() == Qt.MouseButton.LeftButton:
            self.eye_pressed = False
            return
        super().mouseReleaseEvent(event)


class Window:
    def __init__(self):
        self.window = QMainWindow()
        self.window.setWindowTitle("CadAI | Modeling")
        self.window.setWindowIcon(QIcon(str(ROOT / 'assets' / 'cadai-mark.svg')))
        self.window.resize(1250, 800)
        self.shapes = {}
        self.features = {}
        self.items = {}
        self.visibility = {}
        self.boolean_picker = None
        self.sketch_panel = None
        self.sketch_edit_key = None
        self.eye_icons = {True: visibility_icon(True), False: visibility_icon(False)}
        self.counter = 0
        central = QWidget()
        self.window.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(190)
        sidebar.setMaximumWidth(380)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 18, 14, 12)
        side_layout.setSpacing(12)
        title = QLabel("MODEL BROWSER")
        title.setObjectName("sectionTitle")
        side_layout.addWidget(title)
        caption = QLabel("Objects in the current workspace")
        caption.setObjectName("muted")
        caption.setWordWrap(True)
        side_layout.addWidget(caption)
        self.tree = FeatureTree()
        self.tree.setHeaderLabels(["Name", "Type"])
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(True)
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.setSelectionMode(QTreeWidget.SelectionMode.ExtendedSelection)
        side_layout.addWidget(self.tree, 1)
        hint = QLabel("Ctrl + click to select multiple objects")
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        side_layout.addWidget(hint)
        splitter.addWidget(sidebar)
        viewport = QWidget()
        view_layout = QVBoxLayout(viewport)
        view_layout.setContentsMargins(0, 0, 0, 0)
        view_layout.setSpacing(0)
        header = QWidget()
        header.setObjectName("viewHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 9, 16, 9)
        header_layout.addWidget(QLabel("3D VIEWPORT"))
        header_layout.addStretch()
        self.selection_hint = QLabel("Body selection · Ctrl + click to add")
        header_layout.addWidget(self.selection_hint)
        view_layout.addWidget(header)
        self.viewer = Viewer()
        self.viewer.setMinimumSize(160, 160)
        self.viewer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        view_layout.addWidget(self.viewer, 1)
        splitter.addWidget(viewport)
        splitter.setSizes([250, 1000])
        self.viewer.on_select = self.pick
        self.viewer.on_context = self.viewport_context
        self.tree.itemSelectionChanged.connect(self.selection_changed)
        self.tree.visibility_requested.connect(self.toggle_visibility)
        self.tree.itemClicked.connect(self.browser_pick)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.tree_context)
        self.build_actions()
        self.window.statusBar().showMessage("Click to select · Left drag to orbit · Middle drag to pan · Scroll to zoom · Ctrl+F to fit")
        self.window.setStyleSheet("""
            QMainWindow, QWidget#sidebar { background: #202936; color: #e3eaf4; }
            QMenuBar, QToolBar, QStatusBar, QWidget#viewHeader { background: #283445; color: #e3eaf4; }
            QTabWidget::pane { border: 1px solid #354457; background: #283445; }
            QTabBar::tab { background: #202936; color: #b8c8da; padding: 8px 22px; }
            QTabBar::tab:selected { background: #304258; color: #ffffff; border-bottom: 2px solid #65aaf0; }
            QWidget#ribbonPage, QFrame#ribbonGroup { background: #283445; }
            QToolButton#ribbonButton { color: #e3eaf4; padding: 5px 9px; border: 1px solid transparent; }
            QToolButton#ribbonButton:hover { background: #38516b; border: 1px solid #557391; }
            QLabel#groupTitle { color: #a8b8ca; font-size: 11px; }
            QComboBox { background: #1c2735; color: #e3eaf4; border: 1px solid #46596d; padding: 5px; }
            QComboBox QAbstractItemView { background: #283445; color: #e3eaf4; selection-background-color: #285b8d; }
            QToolBar { border: 0; spacing: 5px; padding: 7px; }
            QToolButton { color: #e3eaf4; padding: 7px 11px; border-radius: 4px; }
            QToolButton:hover, QMenuBar::item:selected { background: #3b5069; }
            QMenuBar::item { padding: 6px 12px; }
            QMenu { background: #283445; color: #e3eaf4; }
            QMenu::item:selected { background: #3b5069; }
            QLabel#sectionTitle { color: #78bafa; font-weight: bold; }
            QLabel#muted { color: #a8b8ca; }
            QWidget#viewHeader QLabel { color: #d4e3f3; font-weight: bold; }
            QTreeWidget { background: #18212d; alternate-background-color: #222e3c;
                color: #e3eaf4; border: 1px solid #354457; border-radius: 4px; }
            QTreeWidget::item { padding: 6px 2px; }
            QTreeWidget::item:selected { background: #285b8d; }
            QHeaderView::section { background: #303d4e; color: #d4e3f3; padding: 5px; border: 0; }
            QSplitter::handle { background: #344256; width: 4px; }
        """)

    def build_actions(self):
        groups = {
            "File": [("New", self.new, "Ctrl+N"), ("Open", self.open, "Ctrl+O"),
                     ("Save", self.save, "Ctrl+S"), ("Exit", self.window.close, "")],
            "Model": [("Block", self.add_block, ""),
                      ("Cylinder", lambda: self.add_primitive('cylinder'), ""),
                      ("Sphere", lambda: self.add_primitive('sphere'), ""),
                      ("Cone", lambda: self.add_primitive('cone'), ""),
                      ("Extrude", self.extrude, ""),
                      ("Union", lambda: self.boolean('union'), ""),
                      ("Subtract", lambda: self.boolean('subtract'), ""),
                      ("Intersect", lambda: self.boolean('intersection'), "")],
            "Curve": [("Create sketch", self.start_sketch, ""), ("Point", self.add_point, ""), ("Line", self.add_line, "")],
            "View": [("Fit view", self.viewer.fit, "Ctrl+F")],
        }
        icons = {
            'New': QStyle.StandardPixmap.SP_FileIcon, 'Open': QStyle.StandardPixmap.SP_DirOpenIcon,
            'Save': QStyle.StandardPixmap.SP_DialogSaveButton, 'Block': QStyle.StandardPixmap.SP_ComputerIcon,
            'Union': QStyle.StandardPixmap.SP_ArrowUp, 'Subtract': QStyle.StandardPixmap.SP_ArrowDown,
            'Intersect': QStyle.StandardPixmap.SP_BrowserReload, 'Point': QStyle.StandardPixmap.SP_DialogApplyButton,
            'Line': QStyle.StandardPixmap.SP_ArrowForward, 'Fit view': QStyle.StandardPixmap.SP_TitleBarMaxButton,
        }
        ribbon = QTabWidget()
        ribbon.setObjectName('ribbon')
        ribbon.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.window.centralWidget().layout().insertWidget(0, ribbon)
        pages = {}
        for page_name in ('Home', 'Sketch', 'Features', 'View'):
            page = QWidget()
            page.setObjectName('ribbonPage')
            row = QHBoxLayout(page)
            row.setContentsMargins(10, 5, 10, 5)
            row.setSpacing(8)
            pages[page_name] = row
            ribbon.addTab(page, page_name)

        def ribbon_group(row, title, actions):
            frame = QFrame()
            frame.setObjectName('ribbonGroup')
            column = QVBoxLayout(frame)
            column.setContentsMargins(7, 2, 7, 2)
            column.setSpacing(2)
            buttons = QHBoxLayout()
            buttons.setSpacing(3)
            column.addLayout(buttons)
            for action in actions:
                button = QToolButton()
                button.setObjectName('ribbonButton')
                button.setDefaultAction(action)
                button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                button.setIconSize(QSize(28, 28))
                buttons.addWidget(button)
            label = QLabel(title)
            label.setObjectName('groupTitle')
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            column.addWidget(label)
            row.addWidget(frame)

        commands = {}
        for group, entries in groups.items():
            menu = self.window.menuBar().addMenu(group) if group in ('File', 'View') else None
            commands[group] = []
            for label, callback, shortcut in entries:
                action = QAction(label, self.window)
                custom_icon = modeling_icon(label)
                if custom_icon:
                    action.setIcon(custom_icon)
                elif label in icons:
                    action.setIcon(self.window.style().standardIcon(icons[label]))
                if shortcut:
                    action.setShortcut(QKeySequence(shortcut))
                action.triggered.connect(lambda checked=False, fn=callback: self.run(fn))
                if menu:
                    menu.addAction(action)
                self.window.addAction(action)
                commands[group].append(action)
        ribbon_group(pages['Home'], 'File', commands['File'][:3])
        ribbon_group(pages['Home'], 'Primitives', commands['Model'][:4])
        ribbon_group(pages['Home'], 'Features', commands['Model'][4:5])
        ribbon_group(pages['Home'], 'Boolean', commands['Model'][5:])
        ribbon_group(pages['Sketch'], 'Sketch', commands['Curve'][:1])
        ribbon_group(pages['Sketch'], 'Curves', commands['Curve'][1:])
        ribbon_group(pages['View'], 'Camera', commands['View'])
        for category in ('Solids', 'Profiles', 'Create', 'Modify', 'Transform'):
            button = QToolButton()
            button.setObjectName('ribbonButton')
            button.setText(category)
            button.setIcon(self.window.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setIconSize(QSize(28, 28))
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            menu = QMenu(button)
            for name, spec in features.CATALOG.items():
                if spec.group == category:
                    action = menu.addAction(name)
                    action.triggered.connect(lambda checked=False, n=name: self.run(lambda: self.catalog_feature(n)))
            button.setMenu(menu)
            pages['Features'].addWidget(button)
        self.mode_combo = QComboBox()
        self.mode_combo.setMinimumWidth(140)
        self.mode_combo.addItems(['Body', 'Face', 'Edge', 'Line', 'Point'])
        filter_box = QWidget()
        filter_layout = QVBoxLayout(filter_box)
        filter_layout.setContentsMargins(7, 6, 7, 6)
        filter_layout.addWidget(QLabel('Selection filter'))
        filter_layout.addWidget(self.mode_combo)
        clear_button = QPushButton('Clear selection')
        clear_button.clicked.connect(self.clear_selection)
        filter_layout.addWidget(clear_button)
        pages['Home'].addWidget(filter_box)
        for row in pages.values():
            row.addStretch()
        self.mode_combo.currentTextChanged.connect(self.change_selection_mode)
        for index in range(1, 6):
            action = QAction(self.window)
            action.setShortcut(QKeySequence(f'Alt+{index}'))
            self.window.addAction(action)
            action.triggered.connect(lambda checked=False, i=index - 1: self.mode_combo.setCurrentIndex(i))
        help_menu = self.window.menuBar().addMenu('Help')
        help_menu.addAction('User Guide', self.show_user_guide)

    def show_user_guide(self):
        dialog = QDialog(self.window)
        dialog.setWindowTitle('CadAI User Guide')
        dialog.resize(760, 620)
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setMarkdown((ROOT / 'USER_GUIDE.md').read_text(encoding='utf-8'))
        layout.addWidget(browser)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.exec()

    def change_selection_mode(self, mode):
        self.viewer.set_selection_mode(mode)
        hint = 'Ctrl + click to add' if mode == 'Body' else 'Click to toggle multiple elements'
        self.selection_hint.setText(f"{mode} selection · {hint}")

    def clear_selection(self):
        self.viewer.clear_subselection()
        self.tree.clearSelection()

    def run(self, fn):
        if self.boolean_picker is not None or self.sketch_panel is not None:
            return
        try:
            fn()
        except Exception as exc:
            QMessageBox.warning(self.window, "CadAI", str(exc))

    def add(self, shape, kind, feature=None):
        self.counter += 1
        key = self.counter
        self.viewer.add_shape(key, shape)
        self.shapes[key] = shape
        self.features[key] = feature or ("static", None)
        item = QTreeWidgetItem([f"{kind} ({key})", kind])
        item.setData(0, Qt.ItemDataRole.UserRole, key)
        item.setIcon(0, self.eye_icons[True])
        item.setToolTip(0, "Click the eye to show or hide this feature")
        self.visibility[key] = True
        self.items[key] = item
        self.tree.addTopLevelItem(item)
        return key

    def toggle_visibility(self, item):
        key = item.data(0, Qt.ItemDataRole.UserRole)
        self.set_visible(key, not self.visibility[key])

    def set_visible(self, key, visible):
        self.visibility[key] = visible
        self.items[key].setIcon(0, self.eye_icons[visible])
        self.viewer.set_shape_visible(key, visible)

    def pick(self, key, additive=False):
        if self.boolean_picker is not None:
            self.boolean_picker(key)
            return
        if not additive:
            self.tree.clearSelection()
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            if item.data(0, Qt.ItemDataRole.UserRole) == key:
                item.setSelected(not item.isSelected() if additive else True)
                break

    def browser_pick(self, item, column):
        if self.boolean_picker is not None:
            self.boolean_picker(item.data(0, Qt.ItemDataRole.UserRole))

    def selection_changed(self):
        self.viewer.select(item.data(0, Qt.ItemDataRole.UserRole) for item in self.tree.selectedItems())

    def add_block(self):
        initial = None
        if self.shapes:
            bounds = [shape.BoundingBox() for shape in self.shapes.values()]
            right = max(bound.xmax for bound in bounds)
            span = max(right - min(bound.xmin for bound in bounds), 10.0)
            initial = [right + max(2.0, span * 0.1), 0, 0, 10, 10, 10]
        values = validated_dialog("block.ui", True, initial)
        if values:
            self.add(geometry.block(values[:3], values[3:]), "Block", ("block", values))

    def primitive_values(self, kind, initial=None):
        dialog = QDialog(self.window)
        dialog.setWindowTitle(f"{kind.title()} parameters")
        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 16)
        form.setSpacing(10)
        labels = ['Origin X', 'Origin Y', 'Origin Z', 'Radius']
        if kind != 'sphere':
            labels.append('Height')
        if initial is None:
            x = 0
            if self.shapes:
                bounds = [shape.BoundingBox() for shape in self.shapes.values()]
                x = max(b.xmax for b in bounds) + 12
            initial = [x, 0, 0, 5] + ([10] if kind != 'sphere' else [])
        fields = []
        for index, (label, value) in enumerate(zip(labels, initial)):
            field = QDoubleSpinBox()
            field.setDecimals(6)
            field.setRange(-1e6 if index < 3 else 1e-6, 1e6)
            field.setValue(value)
            form.addRow(label, field)
            fields.append(field)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return [field.value() for field in fields]
        return None

    def add_primitive(self, kind):
        values = self.primitive_values(kind)
        if values:
            self.add(geometry.primitive(kind, values), kind.title(), (kind, values))

    def add_point(self):
        values = validated_dialog("dialogPoint.ui")
        if values:
            self.add(geometry.point(values), "Point", ("point", values))

    def line_values(self, initial=None):
        dialog = QDialog(self.window)
        dialog.setWindowTitle("Create line")
        form = QFormLayout(dialog)
        fields = []
        for label, value in zip(("Start X", "Start Y", "Start Z", "End X", "End Y", "End Z"), initial or (0, 0, 0, 10, 0, 0)):
            field = QDoubleSpinBox()
            field.setRange(-1e6, 1e6)
            field.setValue(value)
            form.addRow(label, field)
            fields.append(field)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return [f.value() for f in fields]
        return None

    def add_line(self):
        values = self.line_values()
        if values:
            self.add(geometry.line(values[:3], values[3:]), "Line", ("line", values))

    def start_sketch(self, key=None):
        if self.sketch_panel is not None:
            return
        if key is None:
            plane, ok = QInputDialog.getItem(self.window, 'Create sketch', 'Sketch plane', ['XY', 'XZ', 'YZ'], 0, False)
            if not ok:
                return
            commands = {'commands': [], 'constraints': [], 'plane': plane}
        else:
            commands = self.features[key][1]
        self.sketch_edit_key = key
        self.sketch_was_visible = self.visibility.get(key, False)
        if key is not None:
            self.set_visible(key, False)
        self.sketch_panel = SketchPanel(self.window, commands, self.finish_sketch, self.cancel_sketch)
        self.window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.sketch_panel)
        self.viewer.clear_subselection()
        self.viewer.sketch_z = 0
        self.viewer.sketch_plane = self.sketch_panel.plane
        self.viewer.on_grid_step = self.sketch_panel.set_grid_step
        self.sketch_panel.grid.toggled.connect(self.set_grid_snap)
        self.viewer.sketch_view()
        self.viewer.on_plane_click = self.sketch_panel.add_point
        self.sketch_panel.preview = self.preview_sketch
        self.preview_sketch()

    def set_grid_snap(self, enabled):
        self.viewer.grid_snap = enabled

    def clear_sketch_preview(self):
        self.viewer.clear_dimension_labels()
        for key in list(self.viewer.actors):
            if isinstance(key, tuple) and key[0] == 'sketch-preview':
                self.viewer.remove_shape(key)

    def preview_sketch(self):
        self.clear_sketch_preview()
        panel = self.sketch_panel
        if panel is None:
            return
        try:
            selected = set(panel.ids())
            for i, command in enumerate(panel.commands):
                try:
                    token = ('sketch-preview', i)
                    self.viewer.add_shape(token, geometry.sketch({'commands': [command], 'plane': panel.plane}, True), fit=False)
                    color = (1, .65, .2) if i in selected else (.5, .7, .55) if command[0].startswith('construction_') else (.4, .8, 1)
                    self.viewer.actors[token].GetProperty().SetColor(*color)
                    self.viewer.actors[token].PickableOff()
                except Exception:
                    continue
            for i, point in enumerate(panel.pending, len(panel.commands)):
                self.viewer.add_shape(('sketch-preview', i), geometry.place_on_plane(geometry.point(point), panel.plane), fit=False)
            self.preview_dimensions(panel)
            self.viewer.GetRenderWindow().Render()
        except Exception:
            # An unfinished curve can temporarily be geometrically invalid.
            pass

    def preview_dimensions(self, panel):
        from . import sketch_constraints as constraints
        import numpy as np
        gap = max(self.viewer.grid_step * 1.5, .01)
        points = [np.array(pts, dtype=float)[:, :2] for _, pts in panel.commands]
        for c in panel.constraints:
            if c.get('value') is None or not c.get('ids'):
                continue
            try:
                name, value = c['name'], c['value']
                refs = c.get('refs', [])
                segments = []
                if len(refs) == 2 and name in ('Point distance', 'Horizontal distance', 'Vertical distance'):
                    a, b = [constraints.reference_point(points[r['entity']], r['point']) for r in refs]
                    if name == 'Horizontal distance':
                        y = max(a[1], b[1]) + gap
                        u, v = (a[0], y), (b[0], y)
                    elif name == 'Vertical distance':
                        x = max(a[0], b[0]) + gap
                        u, v = (x, a[1]), (x, b[1])
                    else:
                        delta = b-a
                        length = max(float(np.linalg.norm(delta)), 1e-9)
                        offset = np.array([-delta[1], delta[0]]) * gap / length
                        u, v = a+offset, b+offset
                    segments = [(a, u), (u, v), (v, b)]
                    position = (np.array(u)+np.array(v))/2
                else:
                    position = np.mean(points[c['ids'][0]], axis=0) + (gap, gap)
                prefix = 'R' if name == 'Radius' else 'Ø' if name == 'Diameter' else ''
                suffix = '°' if name in ('Angle', 'Directed angle') else ''
                self.viewer.add_dimension_label(tuple(position), f'{prefix}{value:g}{suffix}', segments)
            except (IndexError, ValueError, TypeError):
                continue

    def close_sketch_panel(self):
        self.viewer.on_plane_click = None
        self.viewer.on_grid_step = lambda step: None
        self.clear_sketch_preview()
        self.viewer.end_sketch_view()
        panel = self.sketch_panel
        self.sketch_panel = None
        self.window.removeDockWidget(panel)
        panel.deleteLater()
        self.sketch_edit_key = None

    def finish_sketch(self):
        try:
            self.sketch_panel.finish_spline()
            commands = self.sketch_panel.data()
            shape = geometry.sketch(commands)
            key = self.sketch_edit_key
            if key is None:
                key = self.add(shape, 'Sketch', ('sketch', commands))
            else:
                self.apply_feature_edit(key, 'sketch', commands)
                self.set_visible(key, self.sketch_was_visible)
            self.close_sketch_panel()
            self.viewer.fit()
            self.pick(key)
        except Exception as exc:
            QMessageBox.warning(self.window, 'Sketch', str(exc))

    def cancel_sketch(self):
        if self.sketch_edit_key is not None:
            self.set_visible(self.sketch_edit_key, self.sketch_was_visible)
        self.close_sketch_panel()

    def extrude(self):
        selected = [item.data(0, Qt.ItemDataRole.UserRole) for item in self.tree.selectedItems()]
        sketches = [key for key, shape in self.shapes.items()
                    if not shape.Solids() and len(shape.Wires()) == 1 and shape.Wires()[0].IsClosed()]
        candidates = [key for key in selected if key in sketches]
        if len(candidates) != 1:
            raise ValueError('Select one closed sketch or profile in the model browser or viewport first.')
        key = candidates[0]
        height, ok = QInputDialog.getDouble(self.window, 'Extrude', 'Distance', 10, -1e6, 1e6, 4)
        if ok:
            result = geometry.extrude(self.shapes[key], height)
            result_key = self.add(result, 'Extrude', ('extrude', (key, height)))
            self.set_visible(key, False)
            self.pick(result_key)

    def catalog_values(self, name, limit, initial_inputs=(), initial_values=None):
        spec = features.CATALOG[name]
        dialog = QDialog(self.window)
        dialog.setWindowFlag(Qt.WindowType.Tool, True)
        dialog.setWindowTitle(f'{name} parameters')
        dialog.setMinimumWidth(330)
        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 16)
        form.setSpacing(10)
        selected = list(initial_inputs) or [None] * len(spec.inputs)
        active = [0]
        fields, buttons = [], []
        def matches(key, expected):
            if key not in self.shapes or key >= limit:
                return False
            shape = self.shapes[key]
            if expected == 'solid':
                return bool(shape.Solids())
            if expected == 'profile':
                wires = shape.Wires()
                return not shape.Solids() and len(wires) == 1 and wires[0].IsClosed()
            if expected == 'path':
                return not shape.Solids() and bool(shape.Edges())
            return True
        def refresh():
            for i, field in enumerate(fields):
                field.setText(self.items[selected[i]].text(0) if selected[i] in self.items else 'Select in viewport')
                buttons[i].setText('Picking…' if active[0] == i else 'Pick')
        def select_source(key):
            if not matches(key, spec.inputs[active[0]]):
                return
            selected[active[0]] = key
            self.viewer.select(k for k in selected if k is not None)
            active[0] = (active[0] + 1) % len(selected)
            refresh()
        for i, expected in enumerate(spec.inputs):
            row = QWidget()
            layout = QHBoxLayout(row)
            layout.setContentsMargins(0, 0, 0, 0)
            field = QLineEdit()
            field.setReadOnly(True)
            button = QPushButton('Pick')
            def activate(checked=False, index=i):
                active[0] = index
                refresh()
            button.clicked.connect(activate)
            layout.addWidget(field, 1)
            layout.addWidget(button)
            fields.append(field)
            buttons.append(button)
            form.addRow(f'Input {i+1} · {expected}', row)
        params = []
        for i, (label, default, low, high) in enumerate(spec.params):
            field = QDoubleSpinBox()
            field.setDecimals(0 if label in ('Count', 'Sides') else 4)
            field.setRange(low, high)
            field.setValue(initial_values[i] if initial_values is not None else default)
            form.addRow(label, field)
            params.append(field)
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.button(QDialogButtonBox.StandardButton.Ok).setText('Apply')
        def accept():
            if any(not matches(k, expected) for k, expected in zip(selected, spec.inputs)) or len(set(selected)) != len(selected):
                QMessageBox.warning(dialog, 'Inputs', 'Pick distinct inputs of the indicated types.')
                return
            dialog.accept()
        box.accepted.connect(accept)
        box.rejected.connect(dialog.reject)
        form.addRow(box)
        if not spec.inputs:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return None
        else:
            previous_mode = self.mode_combo.currentText()
            self.mode_combo.setCurrentText('Body')
            self.mode_combo.setEnabled(False)
            self.boolean_picker = select_source
            refresh()
            self.viewer.select(k for k in selected if k is not None)
            loop = QEventLoop()
            dialog.finished.connect(loop.quit)
            dialog.adjustSize()
            dialog.move(self.window.mapToGlobal(self.window.rect().topRight()) - dialog.rect().topRight())
            dialog.show()
            try:
                loop.exec()
            finally:
                self.boolean_picker = None
                self.mode_combo.setEnabled(True)
                self.mode_combo.setCurrentText(previous_mode)
                self.selection_changed()
            if dialog.result() != QDialog.DialogCode.Accepted:
                return None
        return tuple(selected), tuple(field.value() for field in params)

    def catalog_feature(self, name):
        spec = features.CATALOG[name]
        selected = [item.data(0, Qt.ItemDataRole.UserRole) for item in self.tree.selectedItems()]
        inputs = tuple(selected[:len(spec.inputs)]) + (None,) * max(0, len(spec.inputs) - len(selected))
        result = self.catalog_values(name, self.counter + 1, inputs)
        if result is None:
            return
        inputs, values = result
        shape = features.build(name, [self.shapes[k] for k in inputs], values)
        key = self.add(shape, name, ('catalog', (name, inputs, values)))
        for source in inputs:
            self.set_visible(source, False)
        self.pick(key)

    def boolean(self, op):
        solids = [key for key, shape in self.shapes.items() if shape.Solids()]
        if len(solids) < 2:
            raise ValueError("Create or import two solid objects first.")
        selected = [item.data(0, Qt.ItemDataRole.UserRole) for item in self.tree.selectedItems()
                    if item.data(0, Qt.ItemDataRole.UserRole) in solids]
        first = selected[0] if selected else None
        second = selected[1] if len(selected) > 1 else None
        values = self.boolean_values(self.counter + 1, (op, first, second), creating=True)
        if values is None:
            return
        op, first, second = values
        result = geometry.boolean(self.shapes[first], self.shapes[second], op)
        if not result.Solids():
            raise ValueError("The operation produced no solid.")
        result_key = self.add(result, op.title(), ("boolean", (op, first, second)))
        self.set_visible(first, False)
        self.set_visible(second, False)
        self.pick(result_key)

    def tree_context(self, pos):
        item = self.tree.itemAt(pos)
        if item:
            self.viewport_context(item.data(0, Qt.ItemDataRole.UserRole), self.tree.viewport().mapToGlobal(pos))

    def viewport_context(self, key, global_pos):
        if key not in self.features:
            return
        self.pick(key)
        menu = QMenu(self.window)
        action = menu.addAction("Edit Feature…")
        action.setEnabled(self.features[key][0] in ("block", "point", "line", "boolean", "cylinder", "sphere", "cone", "sketch", "extrude", "catalog"))
        if menu.exec(global_pos) == action:
            self.run(lambda: self.edit_feature(key))

    def boolean_values(self, key, initial, creating=False):
        dialog = QDialog(self.window)
        dialog.setWindowFlag(Qt.WindowType.Tool, True)
        dialog.setWindowTitle("Create Boolean feature" if creating else "Edit Boolean feature")
        dialog.setMinimumWidth(330)
        form = QFormLayout(dialog)
        form.setContentsMargins(20, 20, 20, 16)
        form.setSpacing(12)
        description = QLabel("Pick a solid in the viewport or model browser. Subtract removes the tool from the base.")
        description.setWordWrap(True)
        form.addRow(description)
        op_group = QButtonGroup(dialog)
        op_row = QWidget()
        op_layout = QHBoxLayout(op_row)
        op_layout.setContentsMargins(0, 0, 0, 0)
        for operation in ('union', 'subtract', 'intersection'):
            radio = QRadioButton(operation.title())
            radio.setProperty('operation', operation)
            radio.setChecked(operation == initial[0])
            op_group.addButton(radio)
            op_layout.addWidget(radio)
        form.addRow('Operation', op_row)
        selected = list(initial[1:])
        active = [0]
        fields = []
        pick_buttons = []
        def refresh():
            for i, field in enumerate(fields):
                field.setText(self.items[selected[i]].text(0) if selected[i] in self.items else 'Select a body')
                pick_buttons[i].setText('Picking…' if active[0] == i else 'Pick')
        def activate(i):
            active[0] = i
            refresh()
        for i, label in enumerate(('Base body', 'Tool body')):
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 0, 0, 0)
            field = QLineEdit()
            field.setReadOnly(True)
            pick_button = QPushButton('Pick')
            pick_button.clicked.connect(lambda checked=False, n=i: activate(n))
            row_layout.addWidget(field, 1)
            row_layout.addWidget(pick_button)
            fields.append(field)
            pick_buttons.append(pick_button)
            form.addRow(label, row)
        swap = QPushButton("Swap base and tool")
        def swap_inputs():
            selected.reverse()
            refresh()
        swap.clicked.connect(swap_inputs)
        form.addRow(swap)
        def select_body(candidate):
            if candidate is None or candidate >= key or candidate not in self.shapes or not self.shapes[candidate].Solids():
                return
            selected[active[0]] = candidate
            self.viewer.select(selected)
            active[0] = 1 if active[0] == 0 else 0
            refresh()
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Create" if creating else "Apply")
        def accept():
            first, second = selected
            if first is None or second is None or first == second:
                QMessageBox.warning(dialog, "Choose objects", "Choose two different solid objects.")
                return
            dialog.accept()
        buttons.accepted.connect(accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        previous_mode = self.mode_combo.currentText()
        self.mode_combo.setCurrentText('Body')
        self.mode_combo.setEnabled(False)
        self.boolean_picker = select_body
        refresh()
        self.viewer.select(k for k in selected if k is not None)
        loop = QEventLoop()
        dialog.finished.connect(loop.quit)
        dialog.adjustSize()
        dialog.move(self.window.mapToGlobal(self.window.rect().topRight()) - dialog.rect().topRight())
        dialog.show()
        try:
            loop.exec()
        finally:
            self.boolean_picker = None
            self.mode_combo.setEnabled(True)
            self.mode_combo.setCurrentText(previous_mode)
            self.selection_changed()
        if dialog.result() != QDialog.DialogCode.Accepted:
            return None
        first, second = selected
        if first is None or second is None or first == second:
            raise ValueError("Choose two different solid features.")
        return op_group.checkedButton().property('operation'), first, second

    def edit_feature(self, key):
        kind, values = self.features[key]
        if kind == 'sketch':
            self.start_sketch(key)
            return
        if kind == "block":
            updated = validated_dialog("block.ui", True, values)
        elif kind in ("cylinder", "sphere", "cone"):
            updated = self.primitive_values(kind, values)
        elif kind == "point":
            updated = validated_dialog("dialogPoint.ui", initial=values)
        elif kind == "line":
            updated = self.line_values(values)
        elif kind == "boolean":
            updated = self.boolean_values(key, values)
        elif kind == 'extrude':
            height, ok = QInputDialog.getDouble(self.window, 'Edit extrude', 'Distance', values[1], -1e6, 1e6, 4)
            updated = (values[0], height) if ok else None
        elif kind == 'catalog':
            name, inputs, params = values
            result = self.catalog_values(name, key, inputs, params)
            updated = (name, *result) if result is not None else None
        else:
            return
        if updated is None:
            return
        self.apply_feature_edit(key, kind, updated)

    def apply_feature_edit(self, key, kind, updated):
        # Build all affected shapes first so a failed Boolean leaves the model intact.
        replacements = {}
        for feature_key, (feature_kind, data) in self.features.items():
            if feature_key == key:
                if kind == "block":
                    replacements[key] = geometry.block(updated[:3], updated[3:])
                elif kind == "point":
                    replacements[key] = geometry.point(updated)
                elif kind == "line":
                    replacements[key] = geometry.line(updated[:3], updated[3:])
                elif kind in ("cylinder", "sphere", "cone"):
                    replacements[key] = geometry.primitive(kind, updated)
                elif kind == 'sketch':
                    replacements[key] = geometry.sketch(updated)
                elif kind == 'extrude':
                    source, height = updated
                    replacements[key] = geometry.extrude(self.shapes[source], height)
                elif kind == 'catalog':
                    name, inputs, params = updated
                    replacements[key] = features.build(name, [self.shapes[k] for k in inputs], params)
                else:
                    op, first, second = updated
                    result = geometry.boolean(self.shapes[first], self.shapes[second], op)
                    if not result.Solids():
                        raise ValueError("Edit would produce an empty Boolean result.")
                    replacements[key] = result
            elif feature_kind == "boolean":
                op, first, second = data
                if first in replacements or second in replacements:
                    result = geometry.boolean(replacements.get(first, self.shapes[first]),
                                              replacements.get(second, self.shapes[second]), op)
                    if not result.Solids():
                        raise ValueError("Edit would produce an empty Boolean result.")
                    replacements[feature_key] = result
            elif feature_kind == 'extrude':
                source, height = data
                if source in replacements:
                    replacements[feature_key] = geometry.extrude(replacements[source], height)
            elif feature_kind == 'catalog':
                name, inputs, params = data
                if any(source in replacements for source in inputs):
                    replacements[feature_key] = features.build(name, [replacements.get(k, self.shapes[k]) for k in inputs], params)
        self.features[key] = (kind, updated)
        self.viewer.clear_subselection()
        for feature_key, shape in replacements.items():
            visible = self.visibility[feature_key]
            self.viewer.remove_shape(feature_key)
            self.shapes[feature_key] = shape
            self.viewer.add_shape(feature_key, shape, fit=False)
            if not visible:
                self.viewer.set_shape_visible(feature_key, False)
        if kind == "boolean":
            for source in updated[1:]:
                self.set_visible(source, False)
        elif kind == 'catalog':
            for source in updated[1]:
                self.set_visible(source, False)
        self.pick(key)

    def new(self):
        if self.shapes and QMessageBox.question(self.window, "New", "Clear the current model?") != QMessageBox.StandardButton.Yes:
            return
        self.viewer.clear_subselection()
        for key in list(self.shapes):
            self.viewer.remove_shape(key)
        self.shapes.clear()
        self.features.clear()
        self.items.clear()
        self.visibility.clear()
        self.tree.clear()

    def open(self):
        path, _ = QFileDialog.getOpenFileName(self.window, "Open CAD file", "", "CAD files (*.step *.stp *.brep)")
        if path:
            self.add(geometry.load(path), Path(path).stem)

    def save(self):
        keys = [item.data(0, Qt.ItemDataRole.UserRole) for item in self.tree.selectedItems()] or [
            key for key in self.items if self.visibility[key]]
        if not keys:
            raise ValueError("Create or open a shape first.")
        path, _ = QFileDialog.getSaveFileName(self.window, "Save CAD file", "model.step", "STEP (*.step);;BRep (*.brep)")
        if path:
            shape = self.shapes[keys[0]] if len(keys) == 1 else cq.Compound.makeCompound([self.shapes[k] for k in keys])
            geometry.save(shape, path)


def main():
    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('CadAI.Modeling.Desktop')
    app = QApplication(sys.argv)
    app.setApplicationName('CadAI')
    app.setWindowIcon(QIcon(str(ROOT / 'assets' / 'cadai-mark.png')))
    window = Window()
    window.window.show()
    QTimer.singleShot(0, window.viewer.initialize_view)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
