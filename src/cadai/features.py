"""Parametric feature catalog. Dimensions are in model units, angles in degrees."""
from dataclasses import dataclass
import math
import cadquery as cq
from . import geometry


@dataclass
class Feature:
    group: str
    inputs: tuple
    params: tuple
    build: object


CATALOG = {}


def register(name, group, inputs, params, build):
    CATALOG[name] = Feature(group, tuple(inputs), tuple(params), build)


def dim(name, value, low=0.001, high=1e6):
    return (name, value, low, high)


def signed(name, value=0):
    return dim(name, value, -1e6)


def profile(wp):
    return wp.val()


def wire(shape):
    wires = shape.Wires()
    if len(wires) != 1 or not wires[0].IsClosed():
        raise ValueError('Choose one closed profile.')
    return wires[0]


def wp(shape):
    return cq.Workplane(obj=shape)


def top(shape):
    return wp(shape).faces('>Z').workplane(centerOption='CenterOfMass')


def tube(radius, bore, height):
    if bore >= radius:
        raise ValueError('Bore radius must be smaller than outer radius.')
    return cq.Workplane('XY').circle(radius).circle(bore).extrude(height).val()


def rectangular_tube(length, width, wall, height):
    if 2 * wall >= min(length, width):
        raise ValueError('Wall is too thick for the section.')
    return cq.Workplane('XY').rect(length, width).rect(length-2*wall, width-2*wall).extrude(height).val()


def rounded(length, width, height, radius):
    return cq.Workplane('XY').box(length, width, height).edges('|Z').fillet(radius).val()


def slot(length, diameter):
    if length <= diameter:
        raise ValueError('Slot length must exceed its diameter.')
    return cq.Workplane('XY').slot2D(length, diameter).val()


def count(n):
    if int(n) != n:
        raise ValueError('Count must be a whole number.')
    return int(n)


def pad(base, section, height, cut=False):
    tool = geometry.extrude(section, height)
    return (base.cut(tool) if cut else base.fuse(tool)).clean()


def linear_pattern(shape, n, spacing):
    return cq.Compound.makeCompound([shape.translate((i*spacing, 0, 0)) for i in range(count(n))])


def circular_pattern(shape, n, angle):
    n = count(n)
    step = angle / n if abs(angle) == 360 else angle / max(n-1, 1)
    return cq.Compound.makeCompound([shape.rotate((0, 0, 0), (0, 0, 1), i*step) for i in range(n)])


def trim(shape, z):
    b = shape.BoundingBox()
    if z >= b.zmax:
        raise ValueError('Trim plane is above the body.')
    margin = max(b.xlen, b.ylen, 1) + 1
    tool = cq.Solid.makeBox(b.xlen+2*margin, b.ylen+2*margin, b.zmax-z+margin,
                            (b.xmin-margin, b.ymin-margin, z))
    return shape.intersect(tool).clean()


D = dim
S = signed
N = lambda name, value=4: dim(name, value, 2, 100)
register('Torus', 'Solids', (), [D('Major radius', 15), D('Tube radius', 4)], lambda r,t: cq.Solid.makeTorus(r,t))
register('Wedge', 'Solids', (), [D('Length',20),D('Width',15),D('Height',10)],
         lambda l,w,h: cq.Solid.makeWedge(l,w,h,0,0,l,h/2))
register('Tube', 'Solids', (), [D('Outer radius',10),D('Bore radius',6),D('Height',20)], tube)
register('Polygon prism', 'Solids', (), [N('Sides',6),D('Diameter',20),D('Height',10)],
         lambda n,d,h: cq.Workplane('XY').polygon(count(n),d).extrude(h).val())
register('Rectangular tube', 'Solids', (), [D('Length',30),D('Width',20),D('Wall',2),D('Height',15)], rectangular_tube)
register('Rounded block', 'Solids', (), [D('Length',30),D('Width',20),D('Height',10),D('Corner radius',3)], rounded)
register('Tapered block', 'Solids', (), [D('Length',30),D('Width',20),D('Height',10),D('Draft angle',5,0.001,30)],
         lambda l,w,h,a: cq.Workplane('XY').rect(l,w).extrude(h,taper=a).val())
register('Rectangle', 'Profiles', (), [D('Length',30),D('Width',20)], lambda l,w: profile(cq.Workplane('XY').rect(l,w)))
register('Circle', 'Profiles', (), [D('Radius',10)], lambda r: profile(cq.Workplane('XY').circle(r)))
register('Ellipse', 'Profiles', (), [D('X radius',15),D('Y radius',8)], lambda x,y: profile(cq.Workplane('XY').ellipse(x,y)))
register('Regular polygon', 'Profiles', (), [N('Sides',6),D('Diameter',20)],
         lambda n,d: profile(cq.Workplane('XY').polygon(count(n),d)))
register('Slot', 'Profiles', (), [D('Length',30),D('Diameter',8)], slot)
register('Revolve', 'Create', ('profile',), [D('Angle',360,0.001,360)],
         lambda p,a: cq.Solid.revolve(wire(p),[],a,(0,0,0),(0,1,0)))
register('Loft', 'Create', ('profile','profile'), [], lambda a,b: cq.Solid.makeLoft([wire(a),wire(b)]))
register('Sweep', 'Create', ('profile','path'), [],
         lambda p,path: cq.Solid.sweep(wire(p),[],path.Wires()[0] if path.Wires() else path.Edges()[0]))
register('Fillet', 'Modify', ('solid',), [D('Radius',2)], lambda s,r: wp(s).edges().fillet(r).val())
register('Chamfer', 'Modify', ('solid',), [D('Distance',1)], lambda s,d: wp(s).edges().chamfer(d).val())
register('Shell', 'Modify', ('solid',), [D('Wall thickness',1)], lambda s,t: wp(s).faces('>Z').shell(-t).val())
register('Hole', 'Modify', ('solid',), [D('Diameter',4),D('Depth',10)], lambda s,d,h: top(s).hole(d,h).val())
register('Counterbore', 'Modify', ('solid',), [D('Hole diameter',4),D('Bore diameter',8),D('Bore depth',3),D('Hole depth',10)],
         lambda s,d,b,t,h: top(s).cboreHole(d,b,t,h).val())
register('Countersink', 'Modify', ('solid',), [D('Hole diameter',4),D('Sink diameter',8),D('Angle',90,1,179),D('Hole depth',10)],
         lambda s,d,b,a,h: top(s).cskHole(d,b,a,h).val())
register('Pocket', 'Modify', ('solid','profile'), [S('Distance',10)], lambda s,p,h: pad(s,p,h,True))
register('Pad', 'Modify', ('solid','profile'), [S('Distance',10)], lambda s,p,h: pad(s,p,h))
register('Translate', 'Transform', ('shape',), [S('X',10),S('Y'),S('Z')], lambda s,x,y,z: s.translate((x,y,z)))
register('Rotate', 'Transform', ('shape',), [S('Z angle',45)], lambda s,a: s.rotate((0,0,0),(0,0,1),a))
register('Mirror', 'Transform', ('shape',), [], lambda s: s.mirror('YZ'))
register('Scale', 'Transform', ('shape',), [D('Factor',2)], lambda s,f: s.scale(f))
register('Linear pattern', 'Transform', ('shape',), [N('Count'),S('X spacing',20)], linear_pattern)
register('Circular pattern', 'Transform', ('shape',), [N('Count'),S('Angle',360)], circular_pattern)
register('Trim below Z', 'Modify', ('solid',), [S('Plane Z',5)], trim)


def build(name, shapes, values):
    spec = CATALOG[name]
    if len(shapes) != len(spec.inputs) or len(values) != len(spec.params):
        raise ValueError('Incorrect feature inputs.')
    result = spec.build(*shapes, *values)
    if result.isNull() or not result.isValid():
        raise ValueError('The feature could not produce valid geometry with these parameters.')
    return result
