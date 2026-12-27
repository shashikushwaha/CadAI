"""Geometry and file operations shared by the desktop application."""
import cadquery as cq


def block(origin, dimensions):
    if any(d <= 1e-7 for d in dimensions):
        raise ValueError("All dimensions must be positive.")
    return cq.Workplane("XY", origin=origin).box(*dimensions, centered=(False, False, False)).val()


def point(coords):
    return cq.Vertex.makeVertex(*coords)


def primitive(kind, values):
    origin = cq.Vector(*values[:3])
    if kind == 'cylinder':
        return cq.Solid.makeCylinder(values[3], values[4], origin)
    if kind == 'sphere':
        return cq.Workplane('XY', origin=values[:3]).sphere(values[3]).val()
    if kind == 'cone':
        return cq.Solid.makeCone(values[3], 0, values[4], origin)
    raise ValueError('Unknown primitive')


def sketch(commands, include_construction=False):
    plane = 'XY'
    if isinstance(commands, dict):
        plane = commands.get('plane', 'XY')
        commands = commands['commands']
    edges = []
    for kind, points in commands:
        if kind.startswith('construction_'):
            if not include_construction:
                continue
            kind = kind.removeprefix('construction_')
        vectors = [cq.Vector(*p) for p in points]
        if kind == 'line':
            edges.append(cq.Edge.makeLine(*vectors))
        elif kind == 'arc':
            edges.append(cq.Edge.makeThreePointArc(*vectors))
        elif kind == 'spline':
            edges.append(cq.Edge.makeSpline(vectors))
        elif kind == 'circle':
            radius = (vectors[1] - vectors[0]).Length
            if radius <= 1e-7:
                raise ValueError('Circle radius must be positive.')
            edges.append(cq.Edge.makeCircle(radius, vectors[0]))
        elif kind == 'ellipse':
            a = (vectors[1] - vectors[0]).Length
            b = (vectors[2] - vectors[0]).Length
            if min(a, b) <= 1e-7:
                raise ValueError('Ellipse radii must be positive.')
            major, minor = max(a, b), min(a, b)
            axis = (1, 0, 0) if a >= b else (0, 1, 0)
            edges.append(cq.Edge.makeEllipse(major, minor, vectors[0], (0, 0, 1), axis))
        else:
            raise ValueError('Unknown sketch curve')
    if not edges:
        raise ValueError('Add at least one curve to the sketch.')
    wires = cq.Wire.combine(edges)
    result = wires[0] if len(wires) == 1 else cq.Compound.makeCompound(wires)
    return place_on_plane(result, plane)


def place_on_plane(shape, plane):
    if plane == 'XZ':
        return shape.rotate((0,0,0), (1,0,0), 90)
    if plane == 'YZ':
        return shape.rotate((0,0,0), (1,1,1), 120)
    return shape


def extrude(profile, height):
    wires = profile.Wires()
    if len(wires) != 1 or not wires[0].IsClosed():
        raise ValueError('Extrude requires one closed sketch loop.')
    if abs(height) <= 1e-7:
        raise ValueError('Extrusion distance must be nonzero.')
    normal = cq.Face.makeFromWires(wires[0]).normalAt()
    # Keep extrusion direction consistent with the XY, XZ and YZ sketch planes.
    components = (normal.x, normal.y, normal.z)
    axis = max(range(3), key=lambda i: abs(components[i]))
    sign = (1, -1, 1)[axis]
    if components[axis] * sign < 0:
        normal = normal.multiply(-1)
    return cq.Solid.extrudeLinear(wires[0], [], normal.multiply(height))


def line(start, end):
    return cq.Edge.makeLine(cq.Vector(*start), cq.Vector(*end))


def load(path):
    if str(path).lower().endswith((".step", ".stp")):
        return cq.importers.importStep(str(path)).val()
    if str(path).lower().endswith(".brep"):
        return cq.Shape.importBrep(str(path))
    raise ValueError("Choose a STEP or BRep file.")


def save(shape, path):
    if str(path).lower().endswith(".brep"):
        shape.exportBrep(str(path))
    elif str(path).lower().endswith((".step", ".stp")):
        cq.exporters.export(shape, str(path), exportType="STEP")
    else:
        raise ValueError("Choose a STEP or BRep file.")


def boolean(first, second, operation):
    result = {"union": first.fuse, "subtract": first.cut, "intersection": first.intersect}[operation](second)
    # Merge adjacent faces and edges on the same underlying surface after a Boolean.
    return result.clean()
