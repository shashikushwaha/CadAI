import pytest
from cadai import geometry as g


def test_block_and_boolean():
    base = g.block((0, 0, 0), (10, 20, 30))
    tool = g.block((5, 0, 0), (10, 20, 30))
    assert base.Volume() == pytest.approx(6000)
    assert g.boolean(base, tool, 'subtract').Volume() == pytest.approx(3000)
    assert g.boolean(base, tool, 'intersection').Volume() == pytest.approx(3000)
    assert g.boolean(base, tool, 'union').Volume() == pytest.approx(9000)


@pytest.mark.parametrize('extension', ['step', 'brep'])
def test_round_trip(tmp_path, extension):
    path = tmp_path / f'block.{extension}'
    g.save(g.block((0, 0, 0), (10, 20, 30)), path)
    assert g.load(path).Volume() == pytest.approx(6000)


def test_reject_zero_dimension():
    with pytest.raises(ValueError):
        g.block((0, 0, 0), (0, 1, 1))


def test_union_removes_coplanar_seams():
    a = g.block((0, 0, 0), (10, 10, 10))
    b = g.block((5, 5, 0), (10, 10, 10))
    result = g.boolean(a, b, 'union')
    assert len(result.Faces()) == 10
    assert len(result.Edges()) == 24
    assert result.Volume() == pytest.approx(1750)


@pytest.mark.parametrize('kind,values', [
    ('cylinder', [0, 0, 0, 5, 10]),
    ('sphere', [0, 0, 0, 5]),
    ('cone', [0, 0, 0, 5, 10]),
])
def test_primitives(kind, values):
    shape = g.primitive(kind, values)
    assert shape.isValid()
    assert len(shape.Solids()) == 1
    assert shape.Volume() > 0


def test_sketch_extrusion():
    points = [(0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0)]
    profile = g.sketch([('line', [points[i], points[(i + 1) % 4]]) for i in range(4)])
    assert g.extrude(profile, 5).Volume() == pytest.approx(500)


def test_open_sketch_cannot_extrude():
    profile = g.sketch([('line', [(0, 0, 0), (10, 0, 0)])])
    with pytest.raises(ValueError, match='closed'):
        g.extrude(profile, 5)
