# CadAI User Guide

CadAI is a desktop CAD prototype for building 3D geometry from sketches and editable features. This guide covers the Windows setup and the current modeling workflow.

## Install on Windows

You need Windows x64, Python 3.12 x64, PowerShell, and an OpenGL-capable graphics driver. The project uses CadQuery, PySide6 and VTK. Installing the packages requires internet access and several GB of free space.

1. Put the CadAI project on your computer. Open PowerShell in the project root, the folder containing `src`.
2. If Python 3.12 is missing, install the 64-bit Windows installer from [Python.org](https://www.python.org/downloads/release/python-31210/). Python 3.12.10 is the last 3.12 release with the standard Windows installer. Later 3.12 security releases may be available through other Python distributors.
3. Check the interpreter and create the environment.

```powershell
py -3.12 --version
py -3.12 -m venv cadai-env
.\cadai-env\Scripts\python.exe -m pip install --upgrade pip
.\cadai-env\Scripts\python.exe -m pip install -r .\src\cadai\cadai-requirements.txt
```

If `cadai-env` already exists and works, skip environment creation and installation. Virtual environments are machine-specific. Recreate one on a different computer instead of copying it. If `py` is unavailable, use the full path to a Python 3.12 `python.exe` for the environment creation command.

## Start and check

```powershell
.\cadai-env\Scripts\python.exe .\src\cadai\run_cadai.py --check
.\cadai-env\Scripts\python.exe .\src\cadai\run_cadai.py
```

The check prints Python, CadQuery and PySide6 versions. Activation is optional. To activate in PowerShell, run `.\cadai-env\Scripts\Activate.ps1` and then use `python .\src\cadai\run_cadai.py`.

## Workspace and navigation

- **Home** contains primitives, Extrude and Boolean operations.
- **Sketch** contains Create sketch and simple point and line tools.
- **Features** groups additional solids, profiles, creation, modification and transform tools.
- **View → Fit view** or **Ctrl+F** fits the model to the viewport.
- The model browser lists features. Click the eye beside a feature to show or hide it. Right-click an editable feature and choose **Edit Feature**.
- Left-drag orbits, middle-drag pans, the wheel zooms, and right-drag zooms. A right-click opens the feature menu.
- Select Body, Face, Edge, Line or Point from the selection filter. Ctrl+click adds bodies. Clicking subentities toggles them individually. **Clear selection** clears the selection.

## Create a solid

Choose **Home → Block**, enter its origin and dimensions, then confirm. Cylinder, Sphere and Cone use their own parameter dialogs. New primitives are independent bodies.

For a Boolean, choose **Union**, **Subtract** or **Intersect**. Pick the base and tool bodies in the viewport or browser. Subtract removes the tool from the base. The input bodies become hidden when the result is created. Use the eye icons to show them again.

## Draw and extrude a sketch

1. Choose **Sketch → Create sketch** and select XY, XZ or YZ.
2. In **Draw**, choose Line, Arc, Circle, Rectangle, Center rectangle, Ellipse, Polygon or Spline. Click in the viewport or enter coordinates and choose **Add coordinate**.
3. The viewport shows a grid and live local coordinates. Enable **Snap to grid** to place points on grid intersections. Grid spacing changes with zoom. The panel shows the last point.
4. For a spline, choose **Finish spline**. Use **Close profile** to connect the ends of an open chain with a line. Construction geometry is excluded from the finished profile.
5. Choose **Finish sketch**, select the closed sketch, then choose **Home → Extrude**. Enter the distance. A negative distance extrudes in the opposite direction.

In the sketch panel, select entities in the list or choose Select to pick them in the viewport. Use Edit, Delete, Construction, Offset, Mirror, Trim / extend, Undo or Redo. Offset supports lines and circles. Trim / extend currently modifies one line against another.

## Constraints and dimensions

Open the sketch panel’s **Constraints** tab. Select the required entities using the list or viewport. Apply horizontal, vertical, coincident, concentric, parallel, perpendicular, equal length, equal radius, tangent, midpoint or fix constraints. Tangency currently supports a line and circle.

Choose **Add dimension** and select a dimension type. Set each reference entity and, where relevant, its point. Enter the value and confirm. Supported dimensions include point distance, horizontal and vertical distance, line length, point-to-line distance, line spacing, angle, directed angle, radius, diameter, arc length, ellipse radii and diameters, and X/Y coordinates. Angles use degrees.

Dimension labels appear in the viewport. Double-click a dimension in the constraints list to edit it. The panel reports remaining degrees of freedom. Conflicting constraints are rejected. Delete a constraint using **Remove selected constraint**.

## Additional features

Open the **Features** ribbon and choose a group. Enter parameters and pick any required inputs. The result hides its input features. Right-click a result to change parameters and rebuild dependent features.

- **Solids** includes Torus, Wedge, Tube, Polygon prism, Rectangular tube, Rounded block and Tapered block.
- **Profiles** includes Rectangle, Circle, Ellipse, Regular polygon and Slot.
- **Create** includes Revolve, Loft and Sweep.
- **Modify** includes Fillet, Chamfer, Shell, Hole, Counterbore, Countersink, Pocket, Pad and Trim below Z.
- **Transform** includes Translate, Rotate, Mirror, Scale, Linear pattern and Circular pattern.

Fillet and Chamfer currently apply to all edges. Hole tools use the center of the top face. Revolve uses the Y axis, Rotate uses Z and Mirror uses the YZ plane. Translate profiles to position them for lofts or revolutions.

## Open and export geometry

Use **File → Open** for STEP, STP or BRep files. Use **File → Save** or Ctrl+S to export selected objects. With nothing selected, visible objects are exported. Choose a STEP or BRep file extension in the save dialog.

STEP and BRep store geometry. They do not preserve CadAI’s editable feature history or sketch constraints. Keep the application session open if you need to continue editing its current history.

## Troubleshooting

### Python cannot find run_cadai.py

Run the command from the project root and include `src\cadai\run_cadai.py` as shown above.

### Python DLL conflict or Anaconda error

If Conda is active, run `conda deactivate` until the base environment is inactive. Then launch using the explicit `cadai-env` interpreter. Run the `--check` command to verify imports.

### Package installation fails

Check that `py -3.12 --version` reports Python 3.12 and that the interpreter is 64-bit. Confirm internet access and available disk space. Use the environment’s `python.exe -m pip` command shown above.

### Blank viewport

Check the graphics driver and try Ctrl+F after creating a body. Confirm the feature’s eye icon is open. OpenGL rendering requires a working desktop graphics session.

### Sketch will not extrude

Make sure the profile forms one closed loop. Construction curves are excluded. Check for gaps, overlapping curves or conflicting constraints. Select the finished sketch before choosing Extrude.

## Developer checks

```powershell
.\cadai-env\Scripts\python.exe -m pytest .\src\cadai\tests -q
```
