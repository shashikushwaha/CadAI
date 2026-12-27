# CadAI

CadAI is a Python desktop CAD prototype with parametric features, sketch constraints, dimensions and STEP/BRep exchange.

## CadAI demo

[![Animated CadAI modeling demo](videos/cadai-demo-preview.gif)](videos/cadai-demo.mp4)

[Watch the 13-second demo](videos/cadai-demo.mp4) to see a block, a cylindrical tool and Boolean subtraction in the CadAI viewport.

## Getting started

See the [CadAI User Guide](src/cadai/USER_GUIDE.md) for installation, modeling and troubleshooting. It is also available from **Help → User Guide** in the application.

From PowerShell in the project directory:

```powershell
.\cadai-env\Scripts\python.exe .\src\cadai\run_cadai.py
```

The workspace uses a resizable model browser and 3D viewport. The block and point dialogs reuse the Qt Designer forms from `src/cadai/forms/`. Use Home → Block to create a solid, or Sketch → Point / Line for simple geometry. Boolean dialogs let you pick the base and tool in the viewport or model browser. Use View → Fit view to reset the camera. Save writes selected objects, or visible objects if none are selected, to STEP or BRep.

For a sketch, open **Sketch → Create sketch** and choose XY, XZ or YZ. The Draw panel supports lines, three-point arcs, circles, rectangles, center rectangles, ellipses, polygons and splines. Enter exact coordinates or click in the viewport. Finish splines explicitly. Select entities in the list or use Select in the viewport to edit, delete, mirror, offset, trim or extend lines, or toggle construction geometry. Offset supports lines and circles. Use the Constraints tab for geometric constraints and dimensions. Select a closed sketch and use **Home → Extrude**. Right-click a sketch or extrusion to edit it.

The **Features** ribbon contains 30 additional operations. Open a group to choose one, enter its parameters, and pick any required inputs in the viewport or model browser. Use the eye icons to show hidden inputs. Right-click a feature to edit its parameters and rebuild dependent features.

- Solids: Torus, Wedge, Tube, Polygon prism, Rectangular tube, Rounded block, Tapered block.
- Profiles: Rectangle, Circle, Ellipse, Regular polygon, Slot.
- Create: Revolve, Loft, Sweep.
- Modify: Fillet, Chamfer, Shell, Hole, Counterbore, Countersink, Pocket, Pad, Trim below Z.
- Transform: Translate, Rotate, Mirror, Scale, Linear pattern, Circular pattern.

Fillet and Chamfer currently act on all edges. Hole tools use the center of the top face. Revolve uses the Y axis, Rotate uses Z, and Mirror uses the YZ plane. Translate profiles to position them for lofts or revolutions. Pocket and Pad extrude a closed profile along Z into the selected body.

The Python implementation uses CadQuery for geometry and VTK for display. Sketch constraints are solved numerically and report remaining local degrees of freedom. Tangency currently supports a line and circle. Dimensions are numeric values. Arbitrary face planes, linked projections, named parameters, automatic constraint inference beyond coincident endpoints and rectangle axes, and general curve trimming remain pending. STEP and BRep store geometry and do not preserve the feature history.

Run the geometry checks with

```powershell
.\cadai-env\Scripts\python.exe -m pytest .\src\cadai\tests -q
```

`src/cadai/cadai-requirements.txt` records the installed package versions. If Anaconda is active and DLL loading fails, deactivate its base environment before starting the app.



