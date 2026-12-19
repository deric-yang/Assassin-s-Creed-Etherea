"""Staging helpers for the Peony Shed.

The actor space is UE forward, right and up in metres, multiplied by frame(0).
All solver coordinates are relative to the actual bind joints on each body.
"""
import math,time
from dyer_motion import *
norm=np.linalg.norm
SIDES=('l','r')
def sign(side):return -1. if side=='l' else 1.

class Performer(Skin):
    def __init__(self,name):
        super().__init__(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
        self.bind={k:self.axes@self.rest[self.ids[k],:3,3] for k in self.tree}
        self.length=self.bind['Head'][2]
        self.hip=self.bind['pelvis'][2]
        self.feet=[]
        self.reset(.54)
    def p(self,k):return self.axes@self.P[k]
    def R(self,k):return self.axes@self.W[k]@self.axes.T
    def bone(self,bone,rotation):
        self.W[bone]=self.axes.T@rotation@self.axes
        for k in self.tree:
            if self.par.get(k)==bone:self.P[k]=self.P[bone]+self.W[bone]@self.local[k]
    def natural(self,height=None,offset=0.):
        self.reset(.54+offset)
        self.W['pelvis']=np.eye(3)
        # All the imported meshes here have a common erect rest frame. Remove
        # the residual turn of the source idle without losing its arm twist.
        for k in ('spine_01','spine_02','spine_03','neck_01','Head','clavicle_r','clavicle_l'):
            self.L[k]=np.eye(3)
        self.local['pelvis']=self.inv@(Z*(self.hip if height is None else height))
    def plan(self,centre,twist=0.,bend=0.,bank=0.,**body):
        self.natural()
        self.local['pelvis']=self.inv@np.asarray(centre)
        self.L['pelvis']=self.axes.T@(lz(twist)@ly(bend)@lx(bank))@self.axes
        self.body(**body)
    def arm(self,t,side,target,aim,pole=None,turn=-.49):
        """Aim along the fingers. Pole points toward the back of the open hand."""
        s=sign(side)
        if pole is None:pole=Y*s
        mat=orient(-s*(self.inv@unit(aim)),self.inv@pole)
        self.solve(t,side,self.inv@target,mat,1.,turn)
        return self.grip(side)
    def grip(self,side):
        s=sign(side)
        off=np.array([-s*(.092 if self.name=='Traveller' else .098),.005 if s<0 else .009,-.012])
        return self.axes@(self.P['hand_'+side]+self.W['hand_'+side]@off)
    def ankle(self,side):
        return self.bind['foot_'+side][2]+.004
    def leg(self,t,side,ankle,pole=None,angle=None):
        """Two-bone solve. Knee uses a forward pole, small lateral offset, and a
        separate torsion to prevent the ankle rotating with the shin."""
        s=sign(side)
        hi,knee,foot,toe=[k+'_'+side for k in ('thigh','calf','foot','ball')]
        if angle is None:angle=lz(s*6.1)
        if pole is None:pole=X+Y*(s*.133)
        a=self.p(hi)
        d=unit(ankle-a)
        u,v=norm(self.local[knee]),norm(self.local[foot])
        w=np.clip(norm(ankle-a),abs(u-v)+.0001,u+v-.00011)
        ed=(u*u+w*w-v*v)/(2*w)
        mid=a+d*ed+unit(pole-d*(pole@d))*np.sqrt(max(0.,u*u-ed*ed))
        self.feet.append((t,side,100*norm(a+d*w-ankle)))
        for k,target,nextbone in ((hi,mid,knee),(knee,a+d*w,foot)):
            initial=self.axes@self.local[nextbone]
            # Keep twist and the unit length of every source bone.
            base=lz(degrees(atan2(pole[1],pole[0])))
            rotation=swing(base@initial,target-self.p(k))@base
            self.bone(k,rotation)
        self.bone(foot,angle)
        self.bone(toe,angle)
    def mark(self,t):
        self.record(t,np.zeros(3),np.eye(3))
    def save(self,key,source,attachments=None):
        rev=key+'01'
        self.finish(rev,key)
        file=self.here/rev/'motion.json'
        data=json.loads(file.read_text())
        data['animations'][key]['source']=self.base+' with original articulated motion in Tools/'+source+'.py'
        if self.feet:
            data['ankleErrorCm']=float(max(v[2] for v in self.feet))
        if attachments:data['attachments']=attachments
        file.write_text(json.dumps(data,indent=2))
        return rev
def moves(tag,clips):
    (ROOT/'Design'/(tag+'_moves.json')).write_text(json.dumps(clips,indent=2))
def metrics(p):
    return [round(float(max([v[2] for v in a] or [0.])),3) for a in (p.errors,p.feet)]

def settle(sk,t,side,centre,spread=.178,yaw=7.,front=.068,high=0.):
    s=sign(side)
    sk.leg(t,side,X*front+Y*spread*s+Z*(sk.ankle(side)+high),X+Y*.136*s,lz(s*yaw))

def observer(name,clap=False):
    p=Performer(name)
    # Heel to hip. This is the bench baseline, with an adjustable box step
    # under the shoes of those in the back rows.
    centre=-.428*X+Z*(.504+.092*min(1.17,p.hip/.837))
    n=54 if clap else 132
    for j in range(n+1):
        t=j/30.
        a=TAU*j/n
        if clap:
            flurry=3.*a+.238*sin(a)
            rose=.5-.5*cos(flurry)
            off=.014*sin(flurry+.74)
            p.plan(centre,lean=11.3+2.3*sin(flurry),roll=3.1*cos(a),turn=2.*sin(a),nod=-15.+3.761*sin(a),gaze=4.217*cos(a))
        else:
            p.plan(centre,lean=14.7+5.268*cos(a),roll=3.711*sin(a),turn=4.71*cos(a),nod=-17.1+7.217*sin(2.*a+.213),gaze=7.51*sin(a+.573))
        for side in SIDES:
            s=sign(side)
            front=centre[0]+norm(p.local['calf_'+side])+.014*s
            settle(p,t,side,centre,spread=.174+.019*s,front=front)
            shoulder=p.p('upperarm_'+side)
            if clap:
                length=norm(p.local['lowerarm_'+side])+norm(p.local['hand_'+side])
                target=centre+X*(.56*length+off+.038)+Y*s*(.03+.185*rose)+Z*(shoulder[2]-.132-centre[2]+off)
                p.arm(t,side,target,X*.79+Y*s*(rose*.39-.532)+Z*.681,Y*s+Z*.034,-.867)
            else:
                length=norm(p.local['lowerarm_'+side])+norm(p.local['hand_'+side])
                target=shoulder+X*(length*.383+.036+.017*cos(a-s))-Y*(.039*s)+Z*(-.815*length-.016+.019*sin(a+s))
                p.arm(t,side,target,X-Y*(s*.216)-Z*.683,Z,-.48)
        p.mark(t)
    return p

def house(save,subset=None):
    from audience import SPECTATORS
    clips={}
    evaluations=[]
    for name in (subset or SPECTATORS):
        clips[name]=[]
        for ovation in (False,True):
            key='Clap' if ovation else 'Stalls'
            p=observer(name,ovation)
            row=metrics(p)
            evaluations.append(dict(name=name,pose=key,maxHandCm=row[0],maxAnkleCm=row[1]))
            print(name,key,row,flush=True)
            if save:clips[name].append(p.save(key,'revel_motion'))
    if save and not subset:
        moves('audience',clips)
        (ROOT/'QA/stalls.json').write_text(json.dumps(evaluations,indent=2))

if __name__=='__main__':house('--save' in sys.argv,[k for k in sys.argv[1:] if not k.startswith('--')])
