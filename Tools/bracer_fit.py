"""Fit two leather bands to the posed Night Heron vambrace. Lengths in cm.
Requires the original Flow GLB and an engine run with -RiverBones.
Run bracer_fit.py heronCowlWristStudy; add --installed NAME for a staged build.
Values are ordered as Profile[band][edge][angle] in RiverVeil.cpp.
Use --verify to check the existing bindings against further motion samples.
"""
import argparse
import csv
import re
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from stride_replay import ROOT, replay
from stride_rig import unit

N = 32
STEP = np.pi*2 / N
WIDTH = .79


def samples(folder):
    with (folder/"Skeleton.csv").open(encoding='utf-8-sig') as f:
        rows = [q for q in csv.DictReader(f) if int(q['id']) == 0]
    # Include lifted, turned and relaxed wrists. No wrist or bracer wrap
    # is baked into the source GLB, so this can run against new or old clips.
    use = np.linspace(0, len(rows)-1, min(53, len(rows)), dtype=int)
    r,m = replay(folder.name, 0, 'NightHeron', version='Flow', samples=[rows[i] for i in use])
    hand = m.P['hand_l']
    x = unit(hand - m.P['lowerarm_l'])
    up = m.Q["lowerarm_l"][:, :, 1]
    z = unit(up - (up*x).sum(-1, keepdims=True)*x)
    rail = np.stack((x, unit(np.cross(x,z)), z), axis=2)
    arm = r.weight(["lowerarm_l","hand_l"])
    faces = r.tri[(arm[r.tri] > .72).any(axis=1)]
    ix, order = np.unique(faces, return_inverse=True)
    return (r.skin(m,ix)-hand[:, None, :]) @ rail*100, order.reshape((-1,3))


def cross(v, triangles, x):
    t = v[triangles]
    clipped = t[(t[:,:,0].min(-1) < x) & (t[:,:,0].max(-1) >= x)]
    a,b = clipped, np.roll(clipped,-1,axis=1)
    use = (a[:,:,0]<x) != (b[:,:,0]<x)
    a,b = a[use], b[use]
    return a+(b-a)*((x-a[:,0:1])/(b[:,:1]-a[:,:1]))


def fit(p, t, i, u):
    # Constrain the two neighbouring rays at every sample, solving
    # in inverse radii for a close fit. Check the actual triangulated
    # surface against all clipped samples after quantizing to 0.1 mm.
    length = (np.linalg.norm(p[:,1:],axis=1)+.14)/np.sin(STEP)
    a0 = length*np.sin(STEP-u)
    a1 = length*np.sin(u)
    m = np.zeros((len(p),2*N))
    for shift,b in enumerate([a0,a1]):
        for offset,w in [(0,1-t),(N,t)]:
            m[np.arange(len(p)),(i+shift)%N+offset]=w*b
    # Bound taper and twist so tightly laced leather does not form a
    # saddle across any quad. Enforce convex angular sections.
    eye = np.eye(N)
    guard = 2*np.cos(STEP)*eye - np.roll(eye,1,axis=1) - np.roll(eye,-1,axis=1)
    convex = np.kron(np.eye(2), guard)
    slope = np.hstack((eye,-eye))
    bend = slope-np.roll(slope,1,axis=0)
    mat = np.vstack((m,convex,slope,-slope,bend,-bend))
    limits = np.r_[np.ones(len(m)),np.zeros(2*N),np.full(2*N,.024),np.full(2*N,.009)]
    ans = linprog(-np.ones(2*N),A_ub=mat,b_ub=limits,bounds=(1/7.,1/2.65),method='highs')
    if not ans.success:
        raise ValueError(ans.message)
    return np.ceil(100/ans.x)/100


def wrap(v, faces, center, radii=None):
    # Clip the entire skin to this band's width. Checking the two end
    # contours alone would miss studs that project through the middle.
    cloud = [v[abs(v[:,:,0]-center)<WIDTH]]
    for part in v:
        for edge in [center-WIDTH,center+WIDTH]:
            cloud.append(cross(part,faces,edge))
    p = np.unique(np.asarray(np.vstack(cloud)).round(4),axis=0)
    a = np.arctan2(p[:,1],p[:,2]) % (2*np.pi)
    i = np.floor(a/STEP).astype(int)
    u = a-i*STEP
    t = np.clip((p[:,0]-center+WIDTH)/(2*WIDTH),0,1)
    if radii is None:
        radii = fit(p, t, i, u)
    i, j = i%N, (i+1)%N
    # The actual diagonal is (i,-WIDTH) to (j,+WIDTH). In the first
    # triangle the weight of (j,+WIDTH) cannot exceed t; otherwise
    # the ray intersects the second triangle instead.
    d0 = np.sin(STEP-u)/np.sin(STEP)
    d1 = np.sin(u)/np.sin(STEP)
    ri, rj = radii[i], radii[j]
    si, sj = radii[i+N], radii[j+N]
    left = ((1-t)*ri+t*si)/(d0+d1*si/sj)
    right = ((1-t)*rj+t*sj)/(d1+d0*rj/ri)
    support = np.where(left*d1 <= t*sj,left,right)
    clearance = np.min(support-np.linalg.norm(p[:,1:],axis=1))
    if clearance < .07:
        raise ValueError(f'Band {center}: {clearance:.4f} cm minimum sampled clearance')
    print(center,len(p),'points, margin',round(clearance,4))
    return radii.reshape(2,N)


def current():
    source = (ROOT / 'Source/Bianjing/RiverVeil.cpp').read_text(encoding='utf8')
    block = source.split('Profile[2][2][32]=', 1)[1].split(';', 1)[0]
    return np.array(re.findall(r'\d+\.\d+', block), dtype=float).reshape(2,2*N)


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cases', nargs='+')
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--installed')
    args=ap.parse_args()
    base=ROOT/'QA'/'Standalone'/args.installed if args.installed else ROOT
    if len(args.cases)>1 and not args.verify:
        ap.error('Fit one reference take, then use --verify to test additional motions')
    bands=current() if args.verify else (None,None)
    for case in args.cases:
        print(case)
        surface, triangles=samples(base/'Saved/Checks'/case)
        for x,band in zip((-3.63,-16.21),bands):
            radii=wrap(surface,triangles,x,band)
            if not args.verify:
                for row in radii:
                    print(','.join(f'{value:.2f}' for value in row))
