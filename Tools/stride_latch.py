"""Actual mesh fingertips vs the nearest wall boxes at each change of support."""
from stride_touch import *

def measure_latch(case):
    _,m=replay(case)
    folder=ROOT/'Saved/Checks'/case
    report=json.loads((folder/'report.json').read_text(encoding='utf-8-sig'))
    a=np.genfromtxt(folder/'Channel.csv',delimiter=',',names=True)
    rows=np.fromfile(folder/'Seams.bin','<f4').reshape(-1,report['seam_floats'])
    assert len(rows)==m.n==len(a) and np.allclose(rows[:,0],m.frame)
    assert rows.shape[1]==26+2340
    before=np.flatnonzero((m.mode[1:]==20)&(m.mode[:-1]==19))+1
    kicks=np.flatnonzero((m.mode[:-1]==20)&(m.mode[1:]==0))
    if len(before):
        j=before[0]
        check=np.flatnonzero(m.time>m.time[j]-1.34)
    elif len(kicks):
        j=kicks[-1]
        check=np.flatnonzero((m.time>=m.time[j]-.56)&(m.time<=m.time[j]+.61))
    else:raise ValueError('Expected swim to wall or wall to air')
    lip=np.array([a[k][j] for k in ('x','y','z')])
    lines={}
    if len(kicks):
        k=kicks[-1]
        yaw=np.rad2deg(np.unwrap(np.deg2rad(a['yaw'])))
        mask=(m.time[:-1]>=m.time[k])&(m.time[1:]-m.time[k]<.53)
        step=np.diff(yaw)[mask]
        lines['kick']={'swing':round(float(step.sum()),2),'peak':round(float(np.max(np.abs(step))),2),
                       'degrees_per_s':round(float(np.max(np.abs(step)/np.diff(m.time)[mask])),2)}
        print(case,lines['kick'],flush=True)
    for side in ('l','r'):
        pts=fingertips(m,check,rows,side)
        gap=solid(pts,lip)
        both=np.r_[0.,np.max(mag(np.diff(pts,axis=0)),axis=1)/m.dt[check[1:]]]
        lines[side]=[]
        for mode in (19,20,21,0):
            window=(m.mode[check]==mode)
            if mode==0:window&=m.time[check]<m.time[-1]-.6
            if not window.any():continue
            i=window.nonzero()[0][np.argmax(gap[window])]
            z=window.nonzero()[0][np.argmax(both[window])]
            h=[int(mode),round(float(gap[i]),3),round(float(m.time[check[i]]),3),str(m.labels[check[i]]),
                round(float(both[z]),2),round(float(m.time[check[z]]),3)]
            lines[side].append(h)
        print(case,side,*lines[side],flush=True)
    (folder/'Latch.json').write_text(json.dumps(lines,indent=2))
    return lines
if __name__=='__main__':
    for case in sys.argv[1:]:measure_latch(case)
