"""Courtyard football in forward / right / up metres. The seven bodies share
the same ball strike point but solve clearance against their own leather shoes.
Trigger frame 12 is the collision frame of both takes. No prop or IK targets
are part of the exported skeleton.
"""
from revel_motion import *
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from math import sin,cos,pi
import sys

PLAYERS=('FerryRunner','Runner','Traveller','Woodworker','ReedGirl','Fisher','SilkDyer')
HIT=X*.558+Y*.113+Z*.413
RADIUS=.122
def shoes(p,side):
    pts=[]
    mask=np.array([p.bones[j] in ('foot_'+side,'ball_'+side) for j in p.doc['skins'][0]['joints']])
    for m in p.doc['meshes']:
        for f in m['primitives']:
            a=f['attributes']
            if 'JOINTS_0' not in a:continue
            j=p.g.accessor(a['JOINTS_0'])
            w=p.g.accessor(a['WEIGHTS_0'])
            use=(w*mask[j]).sum(axis=1)>.52
            pts.append(p.g.accessor(a['POSITION'])[use]@p.axes.T)
    return np.concatenate(pts)-p.bind['foot_'+side]

def contact(pts,rot):
    # Pin the equator to the centre line of the boot. Lower the instep until
    # the closest mesh sample lies on the bottom hemisphere of the ball.
    q=pts@rot.T
    front=q[q[:,0]>.59*q[:,0].max()]
    p=HIT-X*(q[:,0].max()+.012)-Y*np.median(front[:,1])
    gap=np.linalg.norm((q+p-HIT)[:,:2],axis=1)
    use=gap<RADIUS
    p[2]-=np.max(q[use,2]+np.sqrt(RADIUS**2-gap[use]**2))
    return p

def perform(name,key):
    p=Performer(name)
    soles={s:shoes(p,s) for s in SIDES}
    # Ground the stance on the actual soles even on bodies with low ankle pivots.
    rotations={s:lz(10.*sign(s)) for s in SIDES}
    rest={s:np.array([-.094 if s=='r' else .065,.124*sign(s),.002-soles[s][:,2].min()]) for s in SIDES}
    hard=key=='Drive'
    wait=key=='Guard'
    N=72 if wait else 33
    angle=9. if hard else -6.8
    meet=contact(soles['r'],lz(-7.)@ly(angle))
    height=1. if hard else .59
    start=[*rest['r'],0.,10.]
    swing=PchipInterpolator([0,3,6,9,11,12,13,16,19,24,29,33],[
        start,start,
        [-.207,.159,.163,39.,6.],
        [-.296 if hard else -.168,.166,.278 if hard else .194,59.,.3],
        [meet[0]-.222,.119,meet[2]-.135,29. if hard else 8.,-5.],
        [*meet,angle,-7.],
        [meet[0]+.148,.087,meet[2]+.154*height,angle-16.,-8.],
        [.718 if hard else .536,.048,meet[2]+.454*height,-27.,-11.],
        [.557 if hard else .453,.069,meet[2]+.314*height,-17.,-5.],
        [.245,.107,.104,14.,3.],
        start,start],axis=0)
    tests=[]
    for j in range(N+1):
        t=j/30.
        a=2.*pi*j/N
        pull=span(j,0,7,7,12) if not wait else 0.
        hit=span(j,7,13,15,24) if not wait else 0.
        balance=span(j,0,7,19,31) if not wait else 0.
        f=span(j,19,25,25,33) if not wait else 0.
        centre=X*(.031*pull+.071*hit-.039*f)+Y*(-.114*balance+.014*sin(a))+Z*(p.hip-.057-.051*pull-.038*f-.012*(1.-cos(2*a))+.021*hit)
        p.plan(centre,twist=11.+8.*pull-29.*hit,bend=4.3*pull-4.1*hit,bank=-3.16*balance,
            lean=9.1+8.87*pull-15.77*hit+6.13*f,turn=-9.8-19.*pull+31.*hit,
            roll=4.56*balance+1.01*sin(a),nod=13.+21.*pull+12.*hit-24.*f+3.*sin(a),
            gaze=8.*pull-4.*hit+3.63*sin(a))
        for side in SIDES:
            s=sign(side)
            if side=='r' and not wait:
                x,y,z,pitch,yaw=swing(j)
                ankle=np.array([x,y,z])
                rot=lz(yaw)@ly(pitch)
            else:
                ankle=rest[side]
                rot=rotations[side]
            ankle[2]=max(ankle[2],.002-float((soles[side]@rot.T)[:,2].min()))
            p.leg(t,side,ankle,X+Y*(.138*s+(.099*hit if s>0 else 0.)),rot)
            toe=soles[side]@rot.T+p.p('foot_'+side)
            if side=='r' and not wait and j==12:
                contact_error=norm(toe-HIT,axis=1).min()-RADIUS
            shoulder=p.p('upperarm_'+side)
            direction=unit(X*(.237+.486*(pull if s<0 else hit)-.453*(hit if s<0 else pull))+
                  Y*s*(.263+.738*balance)+Z*(-.743+.628*balance+.104*pull*s+.037*cos(a)))
            length=norm(p.local['lowerarm_'+side])+norm(p.local['hand_'+side])
            p.arm(t,side,shoulder+direction*(length*(.771+.143*balance)+.079),direction,
                  unit(-X*.367+Y*s*.61+Z*.376),-.451)
            tests.append(float(toe[:,2].min()))
        p.mark(t)
    return p,dict(type=key,frames=N+1,drift=metrics(p),floor=round(min(tests)*100.,3),
                  frame=None if wait else 12,contact=None if wait else round(float(contact_error)*100.,4))

def main():
    save='--save' in sys.argv
    actors=[n for n in PLAYERS if n in sys.argv] or PLAYERS
    table={}
    log=[]
    for name in actors:
        table[name]=[]
        for k in ('Guard','Lift','Drive'):
            p,data=perform(name,k)
            data['player']=name
            log.append(data)
            print('CUT',data,flush=True)
            assert data['drift'][1]<.21 and abs(data['contact'] or 0)<.21 and data['floor']>-.66
            if save:table[name].append(p.save(k,'cuju_motion'))
    if save:
        moves('cuju',table)
        (ROOT/'QA/cuju_feet.json').write_text(json.dumps(log,indent=2))
if __name__=='__main__':main()
