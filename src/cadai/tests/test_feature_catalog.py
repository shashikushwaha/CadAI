import cadquery as cq
import pytest
from cadai import features


def sample_inputs(name, spec):
    solid = cq.Workplane('XY').box(30, 30, 20).val()
    profile = cq.Workplane('XY').circle(3).val()
    path = cq.Edge.makeLine(cq.Vector(0, 0, 0), cq.Vector(0, 0, 20))
    if name == 'Revolve':
        return [profile.translate((10, 0, 0))]
    if name == 'Loft':
        return [profile, profile.translate((0, 0, 10))]
    if name == 'Sweep':
        return [profile, path]
    return [{'solid': solid, 'shape': solid, 'profile': profile, 'path': path}[kind]
            for kind in spec.inputs]


@pytest.mark.parametrize('name', list(features.CATALOG))
def test_catalog_defaults(name):
    spec = features.CATALOG[name]
    result = features.build(name, sample_inputs(name, spec), [p[1] for p in spec.params])
    assert result.isValid()
    assert result.Faces() or result.Edges()
