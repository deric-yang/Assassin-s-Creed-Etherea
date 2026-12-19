"""Diagnostic in centimetres. Replay the entire load-bearing skin at
the sentry gallery. Separate the top rail, spindles and overhead beams.
"""
from stride_replay import *
import sys
def beam(case,step=1):
    r,m=replay(case)
    v=r.skin(m)[::step,:, [2,0,1]]*[100,-100,100]
    def margin(k,x,z,width,height,y=None,depth=0):
        L,B,U=v.transpose(2,0,1)
        off=np.minimum(width*.5-abs(L-x),height*.5-abs(U-z))
        if y is not None:
            d=(B-min(y))%np.diff(y)[0]
            off=np.minimum(off,depth*.5-np.minimum(d,np.diff(y)[0]-d))
        m0=off.max(1);near=m0>.125
        if not near.sum():return
        i,j=np.unravel_index(off.argmax(),off.shape)
        print(k,round(float(m0.max()),2),'cm',int(near.sum()),'range',np.where(near)[0][[0,-1]]*step+1,'max',i*step+1,m.labels[i*step],r.names[r.j[j,r.w[j].argmax()]])
    print(case,'each',step)
    for j,(h,g) in enumerate([(.087,.11),(.228,.042),(.642,.047),(.84,.105)]):
        margin('rail'+str(j),6105.8,1720.5+h*100,10.2,g*100)
    margin('post',6105.8,1769.9,14.4,99,np.linspace(-745.9,745.9,12),14.2)
    margin('ball',6105.8,1820.3,16.8,20,np.linspace(-745.9,745.9,12),16.8)
    margin('bar',6105.8,1766.9,5.1,67.6,np.linspace(-745.9,745.9,58),5.1)
    margin('window',6100.7,1830,19,232)
    margin('lintel',6104.7,1938.9,18.6,23.8)
    margin('divider',6094.4,1840,26,272,np.linspace(-753.1,753.1,7),26)
    margin('batten',6153.3,1987.6,19.4,27.4)
    margin('beam',5750,1999.2,899.6,30.7)
    margin('lip',6284.25,1995.4,21.2,36.4)
if __name__=='__main__':
    for n in sys.argv[1:]:beam(n)
