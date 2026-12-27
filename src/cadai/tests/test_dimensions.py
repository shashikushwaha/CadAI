import math
import numpy as np
import pytest
from cadai import sketch_constraints as s


def measure(name, commands, refs):
    p = [np.array(points, dtype=float)[:, :2] for _, points in commands]
    return s.dimension_measure(name, refs, p, commands)


def test_linear_dimension_solves():
    commands = [('line', [(0,0,0),(10,0,0)])]
    refs = [{'entity': 0, 'point': 0}, {'entity': 0, 'point': 1}]
    c = s.make_dimension('Horizontal distance', refs, commands, 25)
    solved, _ = s.solve(commands, [c])
    assert measure('Horizontal distance', solved, refs) == pytest.approx(25)


def test_arc_and_angle_measurements():
    arc = [('arc', [(1,0,0),(0,1,0),(-1,0,0)])]
    assert measure('Radius', arc, [{'entity':0,'point':0}]) == pytest.approx(1)
    assert measure('Arc length', arc, [{'entity':0,'point':0}]) == pytest.approx(math.pi)
    lines = [('line', [(0,0,0),(1,0,0)]), ('line', [(0,0,0),(0,1,0)])]
    assert measure('Angle', lines, [{'entity':0,'point':0},{'entity':1,'point':0}]) == pytest.approx(90)


def test_ellipse_diameter():
    ellipse = [('ellipse', [(0,0,0),(8,0,0),(0,3,0)])]
    assert measure('Ellipse Y diameter', ellipse, [{'entity':0,'point':0}]) == pytest.approx(6)
