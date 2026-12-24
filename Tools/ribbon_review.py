"""Inspect both strips submitted by Unreal during a complete 40 s stage show.
Use -RiverRibbons on peonyShowRunSilkHands. Pass --live only for captures
with an unforced game clock, preferably with -NoRiverShots. All coordinates
are relative to the stage, in centimetres. Numbers describe the mesh, not
cloth appearance, skin weighting or the final composited pixels.
"""
import argparse
import json
from pathlib import Path
import numpy as np


def length(x):
    return np.sqrt(np.einsum('...i,...i->...', x, x))


def dot(x, y):
    return np.einsum('...i,...i->...', x, y)


def angle(a, b):
    ab = length(a)*length(b)
    if np.min(ab)<=1.e-6:
        raise ValueError('Degenerate silk')
    return np.degrees(np.arccos(np.clip(dot(a,b)/ab,-1.,1.)))


def separation(centres, step, breadth):
    """Distance lower bounds for both complete sheets and non-neighbouring strips.
    Every triangle stays inside a tube about the line between consecutive
    centre vertices. Each point can use the nearer endpoint, so subtract
    one half-step per strip in addition to both radii.
    """
    bound = float(np.max(step)+2*np.max(breadth))
    n = centres.shape[2]
    far = np.abs(np.subtract.outer(np.arange(n),np.arange(n))) >= 7
    separate = local = np.inf
    for i in range(0,len(centres),48):
        a,b = centres[i:i+48].transpose(1,0,2,3)
        separate = min(separate, length(a[:,:,None]-b[:,None,:]).min())
        for sheet in (a,b):
            local = min(local, length(sheet[:,:,None]-sheet[:,None,:])[:,far].min())
    return float(separate-bound),float(local-bound)


def surface(cloth):
    """Smallest triangle and largest fold across any shared edge in the mesh.
    Keep both triangles in the same winding order as FStageRibbon::Make.
    Splitting at frame boundaries avoids constructing the whole mesh twice.
    """
    smallest, fold = np.inf, 0.
    for i in range(0,len(cloth),96):
        c = cloth[i:i+96]
        a, b = c[:,:,:-1,:-1], c[:,:,1:,1:]
        p, q = c[:,:,1:,:-1], c[:,:,:-1,1:]
        n1 = np.cross(b-a, p-a)
        n2 = np.cross(q-a, b-a)
        smallest = min(smallest, length(n1).min()/2, length(n2).min()/2)
        if smallest <= 1.e-6:
            raise ValueError('Collapsed triangle')
        fold = max(fold,
                   angle(n1,n2).max(),
                   angle(n1[:,:,:-1],n2[:,:,1:]).max(),
                   angle(n2[:,:,:,:-1],n1[:,:,:,1:]).max())
    return smallest, fold


def intercepted(camera, target, cloth):
    """Count times a sightline actually hits a double-sided ribbon triangle."""
    blocked = np.zeros(len(camera),bool)
    origin = camera[:,None,None,None,:]
    ray = (target-camera)[:,None,None,None,:]
    a,b = cloth[:,:,:-1,:-1],cloth[:,:,1:,1:]
    # Both triangles have the leading-left to trailing-right diagonal.
    for c in (cloth[:,:,1:,:-1], cloth[:,:,:-1,1:]):
        x,y = b-a,c-a
        p = np.cross(ray,y)
        det = dot(p,x)
        valid = np.abs(det)>1.e-7
        inv = 1./np.where(valid,det,1.)
        t = origin-a
        q = np.cross(t,x)
        u,v,s = dot(t,p)*inv, dot(ray,q)*inv, dot(y,q)*inv
        hit = valid & (u>=0) & (v>=0) & (u+v<=1) & (s>0) & (s<1)
        blocked |= hit.any(axis=(1,2,3))
    return int(blocked.sum())


def closeups(rows, cloth):
    # Two camera cuts in RiverSpectacle.cpp. The eye point is a proxy, not
    # an eye socket. These results help select frames for visual review.
    records = []
    for start,end in [(2.,4.669),(23.852,26.954)]:
        select = (rows[:,2]>=start)&(rows[:,2]<end)
        take = rows[select]
        if not len(take):
            raise ValueError('Missing close-up')
        vertices = cloth[select]
        cam = take[:,4:7]
        v = vertices-cam[:,None,None,None,:]
        def proj(axis):
            return dot(v,take[:,None,None,None,axis:axis+3])
        z = proj(7)
        extent = z*np.tan(np.deg2rad(take[:,3]/2))[:,None,None,None]
        inside = (np.abs(proj(10))<=extent)&(np.abs(proj(13))<=extent*9/16)
        record = dict(start=start,frames=len(take),in_16_by_9_pct=round(100*float(inside.mean()),2))
        for label,target in [('face',take[:,16:19]+[7.,0.,14.]),
                             ('left',take[:,19:22]),('right',take[:,22:25])]:
            record[label] = intercepted(cam,target,vertices)
        records.append(record)
    return records


def read(folder,live=False):
    report = json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    if (not report['pass'] or report['case']!=folder.name or bool(report['fixed_time_step'])==live
            or 'SilkHands' not in folder.name or report['ribbon_floats']!=1501):
        raise ValueError('Check --live and use a complete SilkHands take with -RiverRibbons')
    data = np.fromfile(folder/'Ribbons.bin',dtype='<f4')
    return data.reshape(report['ribbon_rows'],1501).astype(float), report


def clock_rates(rows, live):
    dt = rows[:,1]
    if np.any(dt<=0.) or np.any(dt>.5):
        raise ValueError('Invalid frame duration')
    if live:
        if abs(dt.sum()-40.)>max(.05,2.*max(dt[0],dt[-1])):
            raise ValueError('Need one complete real-time performance')
        hz = round(1./float(dt.mean()),3)
    else:
        hz = round(1./dt[0])
        if hz<24 or not np.allclose(dt,1./hz,atol=1.e-6) or abs(len(rows)-hz*40)>1:
            raise ValueError('Need one complete fixed-step performance')
    # Seconds has not advanced at SampleRibbons, but the stage already has.
    # A skipped row must break the continuity of at least one clock.
    if (not np.allclose(np.diff(rows[:,0]),dt[:-1],atol=1.e-4)
            or not np.allclose(np.diff(rows[:,2])%40,dt[1:],atol=1.e-4)):
        raise ValueError('Missing frames or cut within performance')
    return hz, dt


def analyse(rows, with_lens, live=False):
    if len(rows)<2 or not np.isfinite(rows).all():
        raise ValueError('Invalid ribbon capture')
    hz, dt = clock_rates(rows,live)
    track = rows[:,25:].reshape(len(rows),2,246,3)
    tips = track[:,:,0]
    cloth = track[:,:,1:].reshape(len(rows),2,49,5,3)
    c = cloth[:,:,:,2]
    edge = cloth[:,:,:,-1]-cloth[:,:,:,0]
    chain = np.diff(c,axis=2)
    breadth = length(cloth-c[:,:,:,None])
    step = length(chain)
    area, fold = surface(cloth)
    between, same = separation(c,step,breadth)
    # Normalise time changes to a 1/60 s interval, including reports at other rates.
    scale = 1./(60.*dt[1:]) if live else np.full(len(dt)-1,hz/60.)
    each_turn = angle(edge[:-1],edge[1:])
    each_shift = length(np.diff(cloth,axis=0))
    turn = each_turn*scale[:,None,None]
    offset = each_shift*scale[:,None,None,None]
    bend = angle(chain[:,:,1:],chain[:,:,:-1])
    result = dict(hz=hz,frames=len(rows),vertices=int(np.prod(cloth.shape[:-1])),
                  pin_cm=length(c[:,:,0]-tips).max(),floor_cm=cloth[...,2].min(),
                  separation_cm=between,nonlocal_cm=same,
                  area_min_cm2=area,fold_deg=fold,
                  step_min_cm=step.min(),step_max_cm=step.max(),bend_deg=bend.max(),
                  twist_deg_60=turn.max(),twist_p99_deg_60=np.percentile(turn,99),
                  shift_cm_60=offset.max(),shift_p99_cm_60=np.percentile(offset,99))
    result = {k:v if isinstance(v,int) else round(float(v),5) for k,v in result.items()}
    if live:
        result.update(tick_max_ms=round(float(dt.max())*1000,3),
                      tick_p95_ms=round(float(np.percentile(dt,95))*1000,3),
                      twist_peak_deg=round(float(each_turn.max()),5),
                      shift_peak_cm=round(float(each_shift.max()),5))
    if with_lens:
        result['closeups'] = closeups(rows,cloth)
    return result


def check(report):
    for name,lo,hi in [('pin_cm',0,.01),('floor_cm',4,200),('separation_cm',2,100),
                       ('nonlocal_cm',2,100),('step_min_cm',6,7),('step_max_cm',6.5,7.4),
                       ('bend_deg',0,30),('twist_deg_60',0,17),('shift_cm_60',0,10),
                       ('area_min_cm2',2,12),('fold_deg',0,85)]:
        if not lo<=report[name]<=hi:
            raise ValueError(f'Inspect {name}: {report[name]}')
    for shot in report.get('closeups',[]):
        if (shot['in_16_by_9_pct']<90 or
                max(shot['face'],shot['left'],shot['right'])>.2*shot['frames']):
            raise ValueError(f'Inspect stage framing at {shot["start"]} s')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('take',type=Path,nargs='+')
    cli.add_argument('--check',action='store_true')
    cli.add_argument('--live',action='store_true',help='variable game step (also reports actual peaks)')
    args=cli.parse_args()
    for path in args.take:
        trace,state=read(path,args.live)
        result=analyse(trace,not state['null_rhi'] and 'SilkClose' not in path.name,args.live)
        print(path.name,json.dumps(result))
        if args.check:
            check(result)
