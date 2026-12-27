import pytest
from cadai import geometry as g, sketch_constraints as s


def test_dimension_and_horizontal():
    commands = [('line', [(0, 0, 0), (9, 2, 0)])]
    constraints = [s.make_constraint('Horizontal', [0], commands),
                   s.make_constraint('Length', [0], commands, 20)]
    solved, dof = s.solve(commands, constraints)
    a, b = solved[0][1]
    assert a[1] == pytest.approx(b[1], abs=1e-5)
    assert abs(b[0]-a[0]) == pytest.approx(20, abs=1e-5)
    assert dof == 2


def test_coincident_and_construction():
    commands = [('line', [(0,0,0),(10,0,0)]), ('line', [(10,0,0),(10,10,0)]),
                ('construction_line', [(0,0,0),(4,4,0)])]
    constraints = []
    s.join_coincident(commands, constraints, range(3))
    assert constraints
    assert len(g.sketch(commands).Edges()) == 2


@pytest.mark.parametrize('plane', ['XY', 'XZ', 'YZ'])
def test_circle_extrusion_on_planes(plane):
    import math
    data = {'plane': plane, 'commands': [('circle', [(0,0,0),(5,0,0)])]}
    result = g.extrude(g.sketch(data), 10)
    assert result.Volume() == pytest.approx(math.pi * 25 * 10)
    bounds = result.BoundingBox()
    assert {'XY': bounds.zlen, 'XZ': bounds.ylen, 'YZ': bounds.xlen}[plane] == pytest.approx(10)


def test_conflicting_radius_constraints():
    commands = [('circle', [(0,0,0),(5,0,0)])]
    constraints = [s.make_constraint('Radius', [0], commands, r) for r in (5, 10)]
    with pytest.raises(ValueError, match='conflict'):
        s.solve(commands, constraints)
