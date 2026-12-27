"""Planar geometric constraints and a numerical sketch solver."""
import copy
import math
import numpy as np
from scipy.optimize import least_squares


DIMENSIONS = {
    'Point distance': 2, 'Horizontal distance': 2, 'Vertical distance': 2,
    'Point to line': 2, 'Line spacing': 2, 'Angle': 2, 'Directed angle': 2,
    'Line length': 1, 'Arc length': 1, 'Radius': 1, 'Diameter': 1,
    'Ellipse X radius': 1, 'Ellipse Y radius': 1, 'Ellipse X diameter': 1, 'Ellipse Y diameter': 1,
    'X coordinate': 1, 'Y coordinate': 1,
}


def reference_point(points, ref):
    if ref == 'midpoint':
        return (points[0] + points[-1]) / 2
    return points[int(ref)]


def arc_measure(points):
    a, b, c = points
    ab, ac = b-a, c-a
    cross = ab[0]*ac[1] - ab[1]*ac[0]
    if abs(cross) < 1e-10:
        raise ValueError('Arc points must be non-collinear.')
    center = a + np.linalg.solve(2*np.array([ab, ac]), np.array([np.dot(ab,ab), np.dot(ac,ac)]))
    radius = np.linalg.norm(a-center)
    angles = [math.atan2(*(p-center)[::-1]) for p in points]
    sweep = (angles[2]-angles[0]) % (2*math.pi)
    if (angles[1]-angles[0]) % (2*math.pi) > sweep:
        sweep = 2*math.pi-sweep
    return radius, sweep


def dimension_measure(name, refs, p, commands):
    ids = [r['entity'] for r in refs]
    a = p[ids[0]]
    if name in ('Point distance', 'Horizontal distance', 'Vertical distance'):
        v = reference_point(a, refs[0]['point']) - reference_point(p[ids[1]], refs[1]['point'])
        return np.linalg.norm(v) if name == 'Point distance' else abs(v[0 if name == 'Horizontal distance' else 1])
    if name in ('X coordinate', 'Y coordinate'):
        return reference_point(a, refs[0]['point'])[0 if name == 'X coordinate' else 1]
    v = a[-1]-a[0]
    length = max(np.linalg.norm(v), 1e-10)
    if name == 'Line length': return length
    if name in ('Point to line', 'Line spacing'):
        line = p[ids[1]]
        w = line[1]-line[0]
        point = reference_point(a, refs[0]['point']) if name == 'Point to line' else a[0]
        delta = point-line[0]
        return abs(w[0]*delta[1]-w[1]*delta[0])/max(np.linalg.norm(w), 1e-10)
    if name in ('Angle', 'Directed angle'):
        b = p[ids[1]]
        w = b[1]-b[0]
        cross = v[0]*w[1]-v[1]*w[0]
        angle = math.degrees(math.atan2(cross, np.dot(v,w)))
        return abs(angle) if name == 'Angle' else angle % 360
    if name.startswith('Ellipse '):
        radius = np.linalg.norm(a[1 if ' X ' in name else 2]-a[0])
        return radius * (2 if name.endswith('diameter') else 1)
    if name in ('Radius', 'Diameter', 'Arc length'):
        if kind(commands[ids[0]]) == 'arc':
            radius, sweep = arc_measure(a)
        else:
            radius, sweep = np.linalg.norm(a[1]-a[0]), 2*math.pi
        return radius * (2 if name == 'Diameter' else sweep if name == 'Arc length' else 1)
    raise ValueError('Unknown dimension.')


def make_dimension(name, refs, commands, value):
    if len(refs) != DIMENSIONS[name]:
        raise ValueError('Select the required number of entities.')
    ids = [r['entity'] for r in refs]
    kinds = [kind(commands[i]) for i in ids]
    required = {'Line length':['line'], 'Arc length':['arc'], 'Angle':['line','line'],
                'Directed angle':['line','line'], 'Line spacing':['line','line'],
                'Ellipse X radius':['ellipse'], 'Ellipse Y radius':['ellipse'],
                'Ellipse X diameter':['ellipse'], 'Ellipse Y diameter':['ellipse']}
    if name in required and kinds != required[name]:
        raise ValueError(f'{name} requires {", ".join(required[name])}.')
    if name in ('Radius','Diameter') and kinds[0] not in ('circle','arc'):
        raise ValueError('Select a circle or arc.')
    if name == 'Point to line' and kinds[1] != 'line':
        raise ValueError('Select the point entity first and the line second.')
    if name not in ('X coordinate','Y coordinate') and value <= 0:
        raise ValueError('Dimension must be positive.')
    if name == 'Angle' and value > 180:
        raise ValueError('Angle must be between 0 and 180 degrees.')
    if name == 'Directed angle' and value >= 360:
        raise ValueError('Directed angle must be below 360 degrees.')
    return {'name': name, 'ids': ids, 'refs': refs, 'value': value}


def kind(command):
    return command[0].removeprefix('construction_')


def endpoints(command):
    k = kind(command)
    return (0, 2) if k == 'arc' else (0, len(command[1])-1) if k in ('line', 'spline') else ()


def make_constraint(name, ids, commands, value=None):
    ids = list(ids)
    if not ids:
        raise ValueError('Select sketch entities first.')
    kinds = [kind(commands[i]) for i in ids]
    one_line = ('Horizontal', 'Vertical', 'Length')
    two_lines = ('Parallel', 'Perpendicular', 'Equal length')
    if name in one_line and kinds != ['line']:
        raise ValueError('Select one line.')
    if name in two_lines and kinds != ['line', 'line']:
        raise ValueError('Select two lines.')
    if name == 'Radius' and kinds != ['circle']:
        raise ValueError('Select one circle.')
    if name == 'Concentric' and kinds != ['circle', 'circle']:
        raise ValueError('Select two circles.')
    if name == 'Equal radius' and kinds != ['circle', 'circle']:
        raise ValueError('Select two circles.')
    if name == 'Tangent':
        if sorted(kinds) != ['circle', 'line']:
            raise ValueError('Select one line and one circle.')
        ids = [ids[kinds.index('line')], ids[kinds.index('circle')]]
    if name == 'Midpoint':
        if kinds != ['line', 'line']:
            raise ValueError('Select two lines. The nearer endpoint joins the other line midpoint.')
    if name == 'Coincident' and (len(ids) != 2 or not all(endpoints(commands[i]) for i in ids)):
        raise ValueError('Select two open curves.')
    if name in ('Fix', 'X coordinate', 'Y coordinate') and len(ids) != 1:
        raise ValueError('Select one entity.')
    c = {'name': name, 'ids': ids, 'value': value}
    if name == 'Fix':
        c['anchor'] = [list(p[:2]) for p in commands[ids[0]][1]]
    if name == 'Coincident':
        a, b = ids
        _, i, j = min((np.linalg.norm(np.subtract(commands[a][1][i][:2], commands[b][1][j][:2])), i, j)
                      for i in endpoints(commands[a]) for j in endpoints(commands[b]))
        c['ends'] = [i, j]
    if name == 'Midpoint':
        a, b = ids
        midpoint = np.mean(np.array(commands[b][1])[:, :2], axis=0)
        c['ends'] = [min((0, 1), key=lambda i: np.linalg.norm(np.array(commands[a][1][i][:2])-midpoint))]
    return c


def solve(commands, constraints):
    if not commands:
        return [], 0
    sizes = [len(points) for _, points in commands]
    initial = np.array([p[:2] for _, points in commands for p in points], dtype=float).ravel()
    def unpack(x):
        pts = x.reshape((-1, 2))
        return np.split(pts, np.cumsum(sizes)[:-1])
    def residual(x):
        p = unpack(x)
        out = []
        for command, pts in zip(commands, p):
            if kind(command) == 'circle':
                out.append(pts[1, 1] - pts[0, 1])
            elif kind(command) == 'ellipse':
                out.extend((pts[1, 1] - pts[0, 1], pts[2, 0] - pts[0, 0]))
        for c in constraints:
            ids, name = c['ids'], c['name']
            if 'refs' in c:
                out.append(dimension_measure(name, c['refs'], p, commands) - c['value'])
                continue
            a = p[ids[0]]
            v = a[-1] - a[0]
            length = max(np.linalg.norm(v), 1e-10)
            if name == 'Horizontal': out.append(v[1])
            elif name == 'Vertical': out.append(v[0])
            elif name == 'Length': out.append(length - c['value'])
            elif name == 'Radius': out.append(np.linalg.norm(a[1]-a[0]) - c['value'])
            elif name == 'Fix': out.extend((a - np.array(c['anchor'])).ravel())
            elif name == 'X coordinate': out.append(a[0, 0] - c['value'])
            elif name == 'Y coordinate': out.append(a[0, 1] - c['value'])
            elif name == 'Coincident':
                i,j = c['ends']
                out.extend(a[i] - p[ids[1]][j])
            elif name == 'Concentric': out.extend(a[0] - p[ids[1]][0])
            elif name == 'Equal radius':
                b = p[ids[1]]
                out.append(np.linalg.norm(a[1]-a[0]) - np.linalg.norm(b[1]-b[0]))
            elif name == 'Midpoint': out.extend(a[c['ends'][0]] - np.mean(p[ids[1]], axis=0))
            elif name == 'Tangent':
                circle = p[ids[1]]
                delta = circle[0] - a[0]
                out.append(abs(v[0]*delta[1]-v[1]*delta[0])/length - np.linalg.norm(circle[1]-circle[0]))
            elif name in ('Parallel', 'Perpendicular', 'Equal length'):
                b = p[ids[1]]
                w = b[-1] - b[0]
                other = max(np.linalg.norm(w), 1e-10)
                if name == 'Parallel': out.append((v[0]*w[1]-v[1]*w[0]) / other)
                elif name == 'Perpendicular': out.append(np.dot(v,w) / other)
                else: out.append(length - other)
            else: raise ValueError('Unknown sketch constraint.')
        return np.asarray(out, dtype=float)
    if not constraints and not any(kind(c) in ('circle', 'ellipse') for c in commands):
        return copy.deepcopy(commands), len(initial)
    result = least_squares(residual, initial, max_nfev=500, ftol=1e-10, xtol=1e-10, gtol=1e-10)
    if np.max(np.abs(residual(result.x)), initial=0) > 1e-5:
        raise ValueError('Constraints conflict or could not be solved.')
    # Rank of the constraint Jacobian gives the remaining local degrees of freedom.
    rank = np.linalg.matrix_rank(result.jac, tol=1e-6)
    solved = [(k, [tuple((float(v[0]), float(v[1]), 0.0)) for v in pts])
              for (k, _), pts in zip(commands, unpack(result.x))]
    return solved, len(initial) - int(rank)


def join_coincident(commands, constraints, new_ids):
    """Preserve endpoints that were drawn at the same location when solving."""
    existing = {(tuple(c['ids']), tuple(c.get('ends', []))) for c in constraints if c['name'] == 'Coincident'}
    for i in new_ids:
        for j in range(i):
            for a in endpoints(commands[i]):
                for b in endpoints(commands[j]):
                    if np.linalg.norm(np.subtract(commands[i][1][a], commands[j][1][b])) < 1e-7:
                        entry = ((i,j), (a,b))
                        if entry not in existing:
                            constraints.append({'name':'Coincident', 'ids':[i,j], 'ends':[a,b], 'value':None})
                            existing.add(entry)
