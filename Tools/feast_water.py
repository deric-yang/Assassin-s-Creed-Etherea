"""Twin cascades. UV0 encodes seconds of free fall along the hand-shaped core.
Separate cards carry body spray, rebound and rolling mist. Before deployment the
backs, entry points, fall travel and edge of the receiving stone are checked here."""
from bian_mesh import *
import math
import mountain as t
from lamp_dragon import wick

def waterline(s):
    x,y,z=t.snout(s,*t.NOZZLE)
    stop=(.238+sqrt(.238**2+2.*9.81*(z-.612)))/9.81
    vel=V((-.457,.128*s,.238))
    root=V((x-t.SUMP,y,z))
    def at(u):
        return root+vel*u-Z*(.5*9.81*u*u)
    dst=at(stop)
    assert abs(stop-1.116)<.002 and abs(dst.y-t.POSTS[0]*s)<.047 and abs(dst.x)<.398
    print('Source:',root,'Impact:',dst,'secs:',stop)
    return at,stop

def jet(m,s):
    at,stop=waterline(s)
    # Mouth and side streams taper as the water gains speed.
    # A tenth of a second of fine breakup blends into the pool.
    norm=V((.27*s,.962,0.))
    for j in range(6):
        a=j*2.398
        def axis(u):
            point=at(u)
            d=(at(u+.001)-at(u-.001)).normalized()
            p=(norm-d*d.dot(norm)).normalized()
            up=d.cross(p)
            spread=.0 if j==0 else (.052+.074*(u/stop)**.681)
            return point+(p*cos(a)+up*sin(a))*spread,d,p,up
        def side(u,b):
            c,d,p,z=axis(u)
            rad=.091 if not j else .019+.006*cos(8.*j)
            r=rad*(.614+.386*math.exp(-3.67*u))
            r*=1.+.061*sin(b*4.+u*19.)+.103*sin(b*3.-u*21.)
            return c+(p*cos(b)+z*sin(b))*r
        us=[stop*(v**1.347) for v in arc(0,1.002,94 if j==0 else 55)]
        bs=arc(0,tau,16 if j==0 else 5)
        wick(m,'Cascade',[[side(u,b) for b in bs] for u in us],
            [[(u,2.*j+b/tau) for b in bs] for u in us])
    # Soft particles are authored as small cross-sections with per-card ids.
    # Keep their rest bounds large enough for the streamer silhouette.
    rng=m.rng
    for j,(key,n) in enumerate([('WellJet',173),('Floss',188),('MouthMist',32)]):
        for i in range(n):
            seed=(i+.5)/n
            base=at(stop*seed if j==0 else stop)
            a=(seed*377.)%tau
            d=X*cos(a)+Y*sin(a)
            w=(.019,.021,.217)[j]
            anchor=.107*d if j!=0 else V()
            uv=[(i+.08,float(s0)) for s0 in [0,1]]+[(i+.92,float(s0)) for s0 in [1,0]]
            pts=[base+anchor+Y*w*px+Z*w*pz for px,pz in [(-1,1),(-1,-1),(1,-1),(1,1)]]
            m.face(key,m.ids(pts),[(u,1-v) for u,v in uv],False)

def author():
    m=Kit('FeastFlow')
    for s in (-1,1):
        m.part='Rain west' if s<0 else 'Rain east'
        jet(m,s)
    return m
