"""Original motions for the ten adults in the flower chamber.

Local metrical axes are +X to the performer's left, +Y up, +Z forward.
The torso, arm poles and held transforms are solved on the same clock.
A pose is an array of absolute rotations until stride_export bakes it.
"""
from wine_host import base,rise,pack
from stride_correct import *
from silk_cast import CAST as CASTING, TIME, PARTS, LAP, CUP, SEAT
from math import pi,tau
from functools import lru_cache
import argparse
sin,cos=np.sin,np.cos

def pt(a,b,c):return np.stack(np.broadcast_arrays(a,b,c),axis=-1)
def mm(a,b):return np.einsum('...ij,...j->...i',a,b)
def arc3(yaw,pitch=0.,roll=0.):
    return turn(1,yaw)@turn(0,pitch)@turn(2,roll)
def pair(t,on,up,down,off):
    return smooth(on,up,t)*(1.-smooth(down,off,t))

@lru_cache(maxsize=5)
def figure(name,folder=None):
    return Rig(name,folder)
@lru_cache(maxsize=3)
def cushion(r):
    return base(r)

class Score:
    def __init__(self,clip,spec=None,seconds=None):
        if spec is None:spec=PARTS[clip]
        self.spec=spec
        self.r=r=figure(spec.rig)
        self.o=figure(spec.portrait,'Portrait') if spec.portrait else r
        self.t=t=np.arange(int((seconds or TIME[clip])*60)+1)/60.
        self.u=t/t[-1]
        self.a=tau*self.u
        self.zero=t*0.
        self.Q={k:np.broadcast_to(E,(len(t),3,3)).copy() for k in r.names}
        self.props={}
        self.contacts={}
        self.shapes={}
        self.bounds={}
        self.clip=clip
        self.hip=None
        self.frames=len(t)
    def pose(self):
        return self.r.fk(self.Q,self.hip)
    def axis(self,q):
        return np.broadcast_to(q,(self.frames,3,3)).copy()
    def repeat(self,p):
        return np.broadcast_to(p,(self.frames,3)).copy()
    def stand(self,hip=None,yaw=0.,w=.104,split=.097):
        r=self.r
        if hip is None:
            v=.52*sin(self.a)+.148*sin(2*self.a)
            hip=pt(v*.044,.774+.005*cos(self.a*2-.674),-.019+v*.016)
        self.hip=hip
        self.Q['pelvis']=arc3(yaw+self.zero,-.061+.016*sin(self.a),-.634*hip[:,0])
        for s,sg in SIGN.items():
            v=pt(sg*w,self.zero+.044,.003+split*sg*.5)
            self.foot(s,v,.116*sg+self.zero+split*.04)
    def foot(self,s,v,yaw,pitch=0.,tip=.0,pole=None):
        # The IK uses the actual mean sole at the ends of the shoes.
        # Correct for small differences between each portrait and the rig.
        r,q=self.r,self.Q
        sg=SIGN[s]
        ankle=arc3(yaw,pitch)
        q['foot_'+s]=self.axis(ankle)
        q['ball_'+s]=self.axis(arc3(yaw,tip))
        if pole is None:pole=self.repeat(arc3(yaw+sg*.057)@Z)
        home=self.hip+q['pelvis']@r.delta['thigh_'+s]
        leg(r,q,s,v-home,pole,.00096)
    def seat(self,yaw=0.,lift=0.,dx=0.,dz=0.,couch=False):
        s=cushion(self.r)
        q=self.Q
        zero=self.zero
        root=s.P['pelvis'][0]
        self.hip=self.repeat(root)+pt(zero+dx,lift,dz)
        q['pelvis']=arc3(yaw+zero)@s.Q['pelvis'][0]
        for hand,sg in SIGN.items():
            for name in ('foot_','ball_'):
                key=name+hand
                q[key]=self.axis(s.Q[key][0])
            v=self.repeat(s.P['foot_'+hand][0])
            if couch:
                v+=pt(-sg*.028,0.,.047)
            home=self.hip+q['pelvis']@self.r.delta['thigh_'+hand]
            leg(self.r,q,hand,v-home,self.repeat([sg*.107,.775,.65]),.001)
    def torso(self,twist,lean,bend,look,nod,tilt,heading=0.,across=0.):
        q=self.Q
        # Lower spine lags. The shoulders move together on inhalation.
        for key,v in [('spine_01',.193),('spine_02',.577),('spine_03',.88),
                      ('neck_01',.983),('clavicle_l',1.),('clavicle_r',1.)]:
            a=.0 if key[-2:] not in ('_l','_r') else (1. if key.endswith('l') else -1.)
            q[key]=self.axis(arc3(heading+v*twist-a*across,v*lean,v*bend-.031*a))
        q['neck_01']=mix(q['neck_01'],self.axis(arc3(heading+look,nod,tilt)),.38)
        q['Head']=self.axis(arc3(heading+look,nod,tilt))
        self.P=self.pose()
    def solve_feet(self,ground=.004,move=True):
        r,q,o=self.r,self.Q,self.o
        # The two actual fitted footwear skins have different welt depths.
        for side,sg in SIGN.items():
            k='foot_'+side
            pivot=self.pose()[k].copy()
            v=pivot-self.hip-q['pelvis']@r.delta['thigh_'+side]
            pole=self.pose()['calf_'+side]-self.hip-q['pelvis']@r.delta['thigh_'+side]
            goal=ground[side] if isinstance(ground,dict) else ground
            for _ in range(2):
                pose=self.finish(False)
                ix=o.sock[side]
                # The opening of a dancer's shoe can be below the ankle.
                feet=o.skin(pose,ix[::2])[:,:,1].min(1)
                v[:,1]+=np.clip(goal-feet,-.042,.042)
                leg(r,q,side,v,pole,.00057)
        self.P=self.pose()
    def fingers(self,s):
        a=self.a
        role=self.clip
        key=1. if s=='l' else -1.
        if role=='SilkPatron':return self.zero
        if role=='SilkLute':
            return .635+.233*cos(a*32.-.44) + .127*sin(a*24) if s=='r' else .721+.139*cos(a*12.)+.097*cos(a*24.)
        if role=='SilkPipe':
            return .715+.184*cos(24*a+key)+.087*sin(16*a)
        if role in ('SilkWine','SilkTea'):
            return .861+.074*cos(a*2.) if s=='l' else .986+self.zero
        if role=='SilkFold' and s=='r':return .961+self.zero
        return .576+.279*cos(a*3.+key)+.101*cos(7*a-key)
    def curvature(self,s):
        if s not in self.shapes:
            from silk_hands import shape
            self.shapes[s]=shape(self.o,self.spec.portrait,s) if self.spec.portrait else np.zeros_like(self.o.v)
        return self.shapes[s]
    def pad(self,s,where):
        k='hand_'+s
        o=self.o
        v=o.v-o.P[k]
        mask=o.weight([k])>.83
        x=v[:,0]*SIGN[s]
        lo,hi=where
        w=mask&(x>lo)&(x<hi)
        assert w.any(),(self.clip,s,where)
        grip=v[w].mean(axis=0)+self.fingers(s)[:,None]*self.curvature(s)[w].mean(axis=0)
        return grip
    def grip(self,s,target,along,palm,where=(.056,.098),pole=None,amount=.942):
        # Reduce residual after anatomical roll limiting. Preserve the
        # measured pad offset for cup stems, finger tips and flute holes.
        sg=SIGN[s]
        k='hand_'+s
        off=self.pad(s,where)
        t=self.repeat(target)
        start=self.P['upperarm_'+s]
        axis=unit(self.repeat(along))
        inward=self.repeat(palm)
        roll=axes(sg*axis,-inward)
        ref=self.repeat(pole) if pole is not None else None
        v=t-mm(roll,off)
        for j in range(9):
            elbow(self.r,self.Q,s,v-start,reference=ref,hold=roll,allow=amount,lock=True)
            cur=self.pose()[k]+mm(self.Q[k],off)
            v+=.8*(t-cur)
        self.contacts[s]=(off,t)
    def prop(self,name,p,q=E,scale=1.):
        self.props[name]=(self.repeat(p),self.axis(q),float(scale))
    def finish(self,seal=True):
        if seal:
            self.hip[-1]=self.hip[0]
            for k,q in self.Q.items():q[-1]=q[0]
            for name,(p,q,size) in self.props.items():
                p[-1]=p[0]
                q[-1]=q[0]
        m=place(self.r,self.Q,self.hip,self.clip,self.t)
        m.metadata=dict(source='Original flower chamber gestures',
              operation='Coupled poses and props, positive elbow and knee IK, fitted portrait pads')
        return m
