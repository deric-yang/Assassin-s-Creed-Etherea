"""Fit the game map to measured features on a new sheet. Offline only.

Run from the game folder. The result is a candidate C++ include in QA.
Review against actual landmarks before replacing the previous register.
SciPy is needed only here. Rendering, map_fit and verification do not use it.
"""
from pathlib import Path
import argparse
import hashlib
import os
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ.setdefault(key, '1')

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from check_ink_marks import LANDMARKS, SHEET
from map_fit import CODE, painter, registration, check_registration


def corrections(points, xy):
    """Column per correction. Fade to zero through two derivatives at the rim."""
    x, y, a, b = points[:, :4].T
    u, v = (xy[:, 0:1]-x)/a, (xy[:, 1:2]-y)/b
    t = np.maximum(1.-u*u-v*v, 0.)
    return t**3, -6*t*t*u/a, -6*t*t*v/b


def sample(points):
    # Regular three-metre grid. Beyond most districts the distortion
    # decays very slowly. The acceptance check covers even that rim at 2 m.
    xx, yy = np.mgrid[-360:363:3, -375:378:3]
    _, dx, dy = corrections(points, np.column_stack((xx.ravel(), yy.ravel())))
    return csr_matrix(dx), csr_matrix(dy)


def solve(points, anchors):
    project = painter(proof=True)
    def coordinates(at):
        return np.array(project(at))*[1672/3072, 941/1728]

    origin = coordinates((0., 0., 0.))
    east = coordinates((1., 0., 0.))-origin
    north = coordinates((0., 1., 0.))-origin
    reference = np.linalg.det([east, north])
    xy = np.array([where[:2] for _, where, _, _ in anchors])
    delta = np.array([centre-coordinates(w) for _, w, centre, _ in anchors])
    radii = np.array([r for _, _, _, r in anchors])[:, None]
    weights = (17./radii)**2
    c = corrections(points, xy)[0]
    dx, dy = sample(points)
    original = points[:, 4:].copy()

    affine = np.linalg.inv([east, north])
    # The determinant cannot detect a long thin sliver. For a relative
    # Jacobian M, ||M||^2 / det(M) = aspect + 1/aspect when orientation
    # is preserved. Also limit shear between landmarks.
    aspect = 2.52
    limit = aspect + 1./aspect
    def loss(flat):
        shift = flat.reshape(-1, 2)
        error = c @ shift-delta
        sq = (error*error).sum(axis=1, keepdims=True)
        # A point near its allowance needs more weight than an already good fit.
        scale = weights*(1.+sq/radii**2)
        cost = (weights*sq*(1.+.5*sq/radii**2)).sum()
        grad = 2.*c.T @ (error*scale)
        # Keep unconstrained parts close to their previous placement.
        cost += .015*((shift-original)**2).sum()
        grad += .03*(shift-original)
        # Guard the signed area. A pure least-squares warp may fold a lane
        # back onto itself between the measured ends of a street.
        e, n = east+dx @ shift, north+dy @ shift
        ratio = (e[:, 0]*n[:, 1]-e[:, 1]*n[:, 0])/reference
        excess = ratio-np.clip(ratio, .565, 1.70)
        cost += 520.*(excess @ excess)
        factor = (1040./reference)*excess
        grad[:, 0] += dx.T @ (factor*n[:, 1])-dy.T @ (factor*e[:, 1])
        grad[:, 1] += dy.T @ (factor*e[:, 0])-dx.T @ (factor*n[:, 0])
        a, b = affine[0, 0]*e + affine[0, 1]*n, affine[1, 0]*e + affine[1, 1]*n
        stretch = np.maximum((a*a+b*b).sum(axis=1)-limit*ratio, 0.)
        cost += 2.*(stretch @ stretch)
        de = 2.*(affine[0, 0]*a + affine[1, 0]*b)
        dn = 2.*(affine[0, 1]*a + affine[1, 1]*b)
        de[:, 0] -= limit/reference*n[:, 1]
        de[:, 1] += limit/reference*n[:, 0]
        dn[:, 0] += limit/reference*e[:, 1]
        dn[:, 1] -= limit/reference*e[:, 0]
        grad += dx.T @ (4.*stretch[:, None]*de) + dy.T @ (4.*stretch[:, None]*dn)
        return cost, grad.ravel()

    result = minimize(loss, original.ravel(), jac=True, method='L-BFGS-B',
                      options={'maxiter': 500, 'maxcor': 25, 'ftol': 1.e-10})
    if not np.isfinite(result.fun):
        raise ValueError(result.message)
    out = points.copy()
    out[:, 4:] = result.x.reshape(-1, 2).round(2)
    residual = c @ out[:, 4:]-delta
    distance = np.linalg.norm(residual, axis=1)
    for (name, _, _, size), miss, (du, dv) in zip(anchors, distance, residual):
        print(f'{name:<21} {du:6.2f} {dv:6.2f}  {miss:5.2f}/{size}' +
              ('  inspect' if miss > size else ''))
    print(f'{result.nit} iterations. Mean error {distance.mean():.2f}, '
          f'maximum {distance.max():.2f}. {result.message}')
    if (distance > radii.ravel()-.01).any():
        raise ValueError('Review measured centres and correction footprints before import')
    check_registration(out.tolist())
    return out


def emit(basis, path, result):
    rows = iter(result)
    body = []
    for line in basis.read_text('utf8').splitlines():
        if line.lstrip().startswith('{'):
            suffix = line[line.index('}')+1:]
            line = '    {'+','.join(f'{v:g}' for v in next(rows))+'}'+suffix
        body.append(line)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('x', encoding='utf8', newline='\n') as out:
        out.write('\n'.join(body)+'\n')
    if registration(path) != list(map(tuple, result)):
        raise ValueError('Check the printed register for numeric rounding')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    cli.add_argument('--basis', type=Path, default=CODE/'RiverInkRegister.inl')
    cli.add_argument('--sheet', type=Path, default=CODE.parents[1]/'SourceAssets/Handscroll/City.png')
    a = cli.parse_args()
    if hashlib.sha256(a.sheet.read_bytes()).hexdigest() != SHEET:
        raise ValueError('Measure the new painting in check_ink_marks before fitting')
    points = np.array(registration(a.basis), dtype=float)
    if not len(points) or not LANDMARKS:
        raise ValueError('An initial set of ellipses and measured anchors is required')
    emit(a.basis, a.output, solve(points, LANDMARKS))


if __name__ == '__main__':
    main()
