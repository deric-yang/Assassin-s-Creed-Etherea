"""Fixed shoulder frame, positive elbow and independent wrist angles.
Keep the authored drumhead accents. Roll both palms around the flute
to keep it in contact through the player's turn and inhale.
"""
from stride_correct import *


def wrist(s):
    return np.array([SIGN[s]*.098,.005 if s=='l' else .009,-.012])

class Player:
    def __init__(self,r,m,out,s):
        self.u,self.f,self.h=[joint+'_'+s for joint in ('upperarm','lowerarm','hand')]
        self.d=SIGN[s]
        self.pad=wrist(s)
        self.a=r.delta[self.f]
        self.b=r.delta[self.h]
        self.fwd=unit(np.cross(self.a,Z))
        self.rest=between(self.b,self.a)
        self.axis=unit(self.b)
        self.top=out.P[self.u]
        self.goal=m.P[self.h]+m.Q[self.h]@self.pad
        self.body=out.Q['spine_03']
        self.bar=m.Q[self.h]@Z
        self.drum=m.clip=='Rebound'
        self.bar*=(-1 if self.drum else 1)
        self.strike=self.goal+self.bar*.296
        if self.drum:
            from halcyon_score import ACCENT,TABLE,RUBBER
            # Preserve the take's exact keyed beats. Let the raised stick
            # tip describe a more compact arc between fast double strokes.
            down=np.zeros(m.n)
            lift=np.zeros(m.n)
            for when,side,volume in ACCENT:
                if s!=side:continue
                at=m.time-when
                down=np.maximum(down,1.-smooth(0.,1.,np.abs(at)/np.where(at<0,.154,.179)))
                lift=np.maximum(lift,np.exp(-((at+.13)/.107)**2)*volume)
            z=.577+.022*np.cos(6.28*m.time*2.28)+.017*lift
            idle=np.c_[self.d*(.149+.016*lift),1.322+.171*lift,z]
            self.strike=approach(idle,self.strike*0.+np.array([self.d*.113,TABLE+RUBBER,.603]),down)
            self.bar=unit(np.c_[-.217*self.d+down*.034,.081+.618*lift-.518*down,np.ones(m.n)])
            self.goal=self.strike-self.bar*.296
        else:
            # Keep the mouthpiece in place when the left arm rolls.
            self.lip=self.goal-.173*self.bar
        base={}
        base['spine_03']=np.broadcast_to(np.eye(3),(4,3,3)).copy()
        elbow(r,base,s,np.array([[self.d*.105,-.23,.276]]*4),np.array([self.d*.33,-.44,-.06]))
        self.base=base[self.u][0]
        self.n=m.n
    def bones(self,x):
        U=rot(x[:,:3])@self.base
        V=U@rot(self.fwd*x[:,3,None])@self.rest@rot(self.axis*x[:,4,None]*self.d)
        H=V@turn(1,-self.d*x[:,5])@turn(2,-self.d*x[:,6])
        return U,V,H
    def marks(self,x):
        U,V,H=self.bones(x)
        el=self.top+U@self.a
        tip=el+V@self.b
        grip=tip+H@self.pad
        rod=(H@Z) if self.drum or self.d<0 else H@unit(np.array([.647,-.155,-.747]))
        return el,tip,grip,rod
    def cost(self,x,tight=1.):
        el,tip,grip,rod=self.marks(x)
        rib=np.maximum(.0,-.011-self.d*mul(inv(self.body),el-self.top)[:,0])
        reach=np.maximum(0.,mag(x[:,5:])-.54)
        want=np.maximum(.0,np.abs(x[:,4])-1.394)
        regular=np.c_[x*[.222,.27,.28,.112,.123,.443,.442],rib*35.,reach*12.,want*6.,np.maximum(0.,x[:,3]-2.44)*12.,np.minimum(0.,x[:,3]-.23)*8.,np.maximum(0.,abs(x[:,:3])-1.95)*8.]
        if self.drum:
            bat=grip+rod*.296
            return np.c_[regular,(bat-self.strike)*np.array([32.,129.,32.])*tight,
                    (rod-self.bar)*.879,(grip-self.goal)*1.67,
                    np.maximum(.0,1.155-grip[:,1])*15.,np.maximum(.0,.097-tip[:,0]*self.d)*12.]
        palm=grip-self.goal
        if self.d==1:
            return np.c_[regular,palm*31.*tight,(grip-rod*.173-self.lip)*66.*tight]
        return np.c_[regular,palm*47.*tight,(rod-self.bar)*.185]
    def adapt(self,seed=1.2,rounds=42):
        x=np.tile(np.array([.0,.0,.0,1.453,seed,.17,.09]),(self.n,1))
        for j in range(rounds):
            # Solve for the whole score in parallel. Damping on joint
            # angles is strongest before seeking submillimetre contacts.
            tight=.164 if j<7 else .442 if j<14 else 1. if j<rounds-4 else 2.6
            f=self.cost(x,tight)
            g=np.stack([(self.cost(x+.00017*v,tight)-f)/.00017 for v in np.eye(7)],axis=2)
            A=inv(g)@g
            b=mul(inv(g),f)
            d=np.linalg.solve(A+np.eye(7)*(.734 if j<10 else .254),b[:,:,None])[:,:,0]
            y=x-.84*d*np.minimum(1.,.319/(1.e-8+abs(d).max(1,keepdims=True)))
            y=ease(y,1.73 if j<12 else 1.47 if j<rounds-12 else .97 if j<rounds-4 else .278)
            x=np.clip(y,[-2.61,-2.61,-2.61,.1,-1.69,-.89,-.89],[2.61,2.61,2.61,2.64,1.69,.89,.89])
        # Filter the free rotation including wraps at breath changes.
        # Damped Jacobian projection of the contact restores precision.
        x=ease(x,.73 if self.drum else 2.34)
        def task(x):
            el,tip,grip,rod=self.marks(x)
            if self.drum:return grip+.296*rod-self.strike
            if self.d==1:return np.c_[grip-.173*rod-self.lip,(grip-self.goal)*.136]
            else:return grip-self.goal
        for i in range(5):
            f=task(x)
            J=np.stack([(task(x+.0001*v)-f)*1.e4 for v in np.eye(7)],axis=2)
            K=J@inv(J)+np.eye(f.shape[1])*(.0015 if self.d==1 and not self.drum else .0005)
            d=mul(inv(J),np.linalg.solve(K,f[:,:,None])[:,:,0])
            x-=.846*d
            x[:,3:5]=np.clip(x[:,3:5],[.16,-1.51],[2.512,1.51])
        return x

def band(r,m,out):
    for s in SIDES:
        a=Player(r,m,out,s)
        if not a.drum and s=='r':
            a.goal=parent
        x=a.adapt(1.23 if a.drum else -.354 if a.d>0 else .688)
        out.Q[a.u],out.Q[a.f],out.Q[a.h]=a.bones(x)
        _,_,grip,rod=a.marks(x)
        if a.drum:
            err=grip+rod*.296-a.strike
        elif s=='l':
            parent=grip+rod*.163
            err=grip-rod*.173-a.lip
        else:
            err=grip-parent
        assert mag(err).max()<.0012,(r.name,s,mag(err).max())
        assert (.055<x[:,3]).all() and (x[:,3]<2.54).all() and mag(x[:,5:]).max()<.83
    return place(r,out.Q,out.P['pelvis'],m.clip,m.time)
