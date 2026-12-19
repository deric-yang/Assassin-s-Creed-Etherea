"""From a scull to a two-handed pull at a quay.

Join the end of the breaststroke to the climbing take, and turn the
palms over the lip with the outside arm first. End exactly at the first
sample of the mantle. No copied frame from a commercial game.
"""
from stride_bank import *
from stride_export import pack

LEVEL=.922

def underway(r,t,w,c):
    n=55
    x=np.linspace(0.,1.,n)
    # Preserve the roll and opposing clavicle motion of the ladder take.
    a=smooth(.034,.54,x)
    b=smooth(.543,.994,x)
    q=np.clip((.057+x*.425)*(w.n-1),0,w.n-1)
    Q={}
    for k in r.names:
        middle=Slerp(np.arange(w.n),R.from_matrix(w.Q[k]))(q).as_matrix()
        Q[k]=mix(mix(t.Q[k][0],middle,a),c.Q[k][0],b)
    H=curve(x,(0.,*t.P['pelvis'][0]),(.087,.013,.49,-.035),
            (.285,-.022,.597,-.108),(.515,-.065,.833,-.089),
            (.739,.004,.911,-.072),(.922,.009,.94,-.042),(1.,*c.P['pelvis'][0]))
    # Clear the last finger pad before loading the wrist.
    H[:,1]+=.015*smooth(.90,.951,x)*smooth(1.,.951,x)
    P=r.fk(Q,H)
    wall=.43+.12*(1.-smooth(0.,.415,x))
    step=1.18*smooth(0.,1.,x)
    for s,d in SIGN.items():
        left=s=='l'
        # The rear palm braces during the first step. The lead hand
        # clears the wall, reaches over, and lowers onto the coping.
        A,B,C=['%s_%s'%(k,s) for k in ('upperarm','lowerarm','hand')]
        v0=t.P[C][0]-Y*LEVEL
        v1=c.P[C][0]-Y*LEVEL
        if left:
            route=curve(x,(0.,*v0),(.16,.386,.097,.255),(.38,.282,.46,.381),
                (.526,.272,.563,.368),(.663,.311,.825,.278),
                (.773,.336,.906,.325),(.858,.372,.844,.449),(.962,.367,.795,.49),(1.,*v1))
            release=smooth(.531,.841,x)
            brace=smooth(.083,.354,x)
        else:
            route=curve(x,(0.,*v0),(.16,-.32,.214,.284),(.331,-.265,.477,.329),
                (.384,-.262,.541,.369),(.517,-.264,.362,.376),(.596,-.285,.391,.344),(.704,-.346,.58,.277),
                (.84,-.327,.82,.291),(.928,-.316,.85,.413),(1.,*v1))
            release=smooth(.609,.947,x)
            brace=smooth(.0,.328,x)
        air=smooth(.616 if left else .759,.813 if left else .915,x)*(1.-smooth(.912,.994,x))
        route[:,1]+=(.054 if left else .03)*air
        if not left:
            grip=smooth(.218,.358,x)*smooth(.645,.476,x)
            route[:,1]=lerp(route[:,1],.541-(step-.402),smooth(.345,.402,x)*smooth(.528,.474,x))
        else:grip=smooth(.276,.424,x)*smooth(.582,.471,x)
        u=route+Y*LEVEL-P[A]
        l=mag(u)
        # Cap reach smoothly rather than locking a knee or elbow in extension.
        hi=sum(mag(r.delta[k]) for k in (B,C))-.013
        low=.192
        soft=lambda v:.026*np.logaddexp(0.,v/.026)
        goal=unit(u)*(low+soft(l-low)-soft(l-hi))[:,None]
        bias=unit(np.c_[d*(.76+.25*release),-.616+.315*release,-.655-.733*release])
        bias=unit(lerp(np.tile(t.P[B][0]-t.P[A][0],(n,1)),bias,smooth(0.,.23,x)[:,None]))
        upright=axes(unit(np.array([d*.09,1.,.017]))*d,-Z)
        wrist=mix(mix(t.Q[C][0],upright,brace),c.Q[C][0],release)
        for j in range(5):
            bind_arm(r,Q,s,goal,bias)
            anatomical_hand(r,Q,s,wrist,1.062)
            if j<4:
                gloved=r.skin(Note(n=n,Q=Q,P=r.fk(Q,H)), r.weight([C])>.58)
                reach=wall-gloved[:,:,2].max(1)
                goal[:,2]+=ease(grip*np.clip(reach-.0034,-.03,.028),1.15)
                hi=sum(mag(r.delta[k]) for k in (B,C))-.012
                d0=unit(goal)
                reach=mag(goal)
                reach=lerp(reach,ease(reach,1.71),smooth(.1,.23,x)*smooth(.986,.858,x)*(1.-smooth(1.23,3.,j)))
                goal=d0*(hi-.011*np.logaddexp(0.,(hi-reach)/.011))[:,None]
        # A submerged recovery on one side and a loaded boot on the
        # other, changing sides below the second hand's contact.
        K,F,V=['%s_%s'%(k,s) for k in ('calf','foot','ball')]
        start=t.P[F][0]-Y*LEVEL
        end=c.P[F][0]-Y*LEVEL
        if left:
            route=curve(x,(0.,*start),(.19,.202,-.949,-.14),(.43,.194,-.816,.159),
                        (.577,.247,-.599,.264),(.674,.237,-.723,.232),(.791,.273,-.482,.19),(.912,.226,-.321,.236),(1.,*end))
            high=smooth(.638,.847,x)
        else:
            route=curve(x,(0.,*start),(.177,-.238,-.955,.068),(.285,-.283,-.68,.229),
                        (.388,-.268,-.423,.32),(.521,-.252,-.618,.328),(.614,-.201,-.734,.247),(.829,-.222,-.796,.109),(1.,*end))
            high=smooth(.2,.432,x)*smooth(.699,.493,x)
        if not left:
            route[:,1]=lerp(route[:,1],-.427-(step-.404),smooth(.325,.397,x)*smooth(.557,.503,x))
        u=route+Y*LEVEL-P['thigh_'+s]
        pole=unit(np.c_[d*(.53+.682*high),.201*high,.727-.177*high])
        q=yaw(d*(.242+.172*high)-skews(r,s))@turn(0,.494+.397*high)
        # The ankle may roll as the weight goes onto a boot. Fix the
        # same material point at the toe, not the ankle. Let go of the
        # wall first, then swing the shin towards the next hold.
        if left:
            anchor=np.array([.276,.082])
            pick,down,up,clear=.392,.548,.68,.826
        else:
            anchor=np.array([-.352,-.21])
            pick,down,up,clear=.2,.388,.528,.664
        load=smooth(pick,down,x)*smooth(clear,up,x)
        firm=smooth(pick,down+.028,x)*smooth(clear,up-.025,x)
        peel=.00225+.083*(1.-smooth(down-.116,down+.02,x)*smooth(up+.121,up-.018,x))
        # Distribute the recovery over the free section of each step.
        free=1.-smooth(down-.103,down,x)*smooth(up+.095,up,x)
        for j in range(8):
            if j in (3,5):
                u=lerp(u,ease(u,1.95),free[:,None]*.91)
            leg(r,Q,s,u,pole,.006)
            Q[F]=Q[K]@lim_q(inv(Q[K])@q,.961)
            Q[V]=Q[F]@turn(0,-.112-.091*high)
            if j<7:
                shoes=r.skin(Note(n=n,Q=Q,P=r.fk(Q,H)),r.sock[s])
                if not j:centre=shoes[round(.5*(down+up)*(n-1)),:,2].argmax()
                residual=anchor-shoes[:,centre,:2]+(LEVEL-step[:,None])*Y[:2]
                # Weighting remains fixed across the iterative solve.
                wgt=(load+.63*load**4)/7. if j==0 else np.minimum(.75,load**2/(7.-j))
                u[:,:2]+=ease(wgt[:,None]*residual,.77)
                diff=wall-shoes[:,:,2].max(1)
                blend=np.minimum(.89,firm**2/(7.-j))
                u[:,2]+=ease(blend*(diff-peel),.84)
        # Smooth only the free recovery, using a local tangent frame.
        lifting=smooth(down+.009,down-.085,x)+smooth(up-.012,up+.072,x)
        for key in (F,K,'thigh_'+s):
            pivot=Q[key][27]
            wave=rv(inv(pivot)@Q[key])
            Q[key]=mix(Q[key],pivot@rot(ease(wave,2.11)),lifting)
        Q[V]=Q[F]@turn(0,-.112-.091*high)
    # Blend each extremity in parent space over the first/last 130 ms.
    # This also keeps forearm twist separate from flexion during the join.
    for k in reversed(r.names):
        j=r.par[k]
        if not j or k=='pelvis':continue
        l0=inv(t.Q[j][0])@t.Q[k][0]
        l1=inv(c.Q[j][0])@c.Q[k][0]
        if k.startswith(('hand','lowerarm','upperarm','foot','ball','calf','thigh')):
            Q[k]=mix(mix(l0,inv(Q[j])@Q[k],smooth(0.,.213,x)),l1,smooth(.885,1.,x))
    for k in r.names:
        if k.startswith(('hand','lowerarm','upperarm','foot','ball','calf','thigh')):
            Q[k]=Q[r.par[k]]@Q[k]
    m=place(r,Q,H,'Springboard',np.arange(n)/FPS)
    m.metadata=dict(w.metadata,adaptation='first step against quay wall, hands staggered onto coping',
        scull=t.metadata,mantle=c.metadata,wall_cm=43.,lip_cm=75.)
    m.metadata.pop('period',None)
    m.metadata.pop('advance_cm',None)
    return m

def inspect(tag='Spring1',publish=False,render=False):
    r=Rig('FerryRunner','Rover')
    c=rise(r); w=wall(r); t=swim(r,True)
    m=underway(r,t,w,c)
    audit=check(r,m)
    print([(row['side'],row['limb'],row['bad'],row['skew'],round(row['low'],2),round(row['high'],2)) for row in audit])
    speeds=[]
    for k in r.names:
        j=r.par[k]
        if not j:continue
        q=inv(m.Q[j])@m.Q[k]
        delta=np.rad2deg(mag(rv(inv(q[:-1])@q[1:])))
        speeds.append((round(delta.max()*FPS),k,int(delta.argmax())))
    print(sorted(speeds,reverse=True)[:13])
    write(audit,tag+'Joints')
    x=m.time/m.t
    for d in ('l','r'):
        for k,mask in [('hand',r.weight(['hand_'+d])>.58),('toe',r.sock[d]),('knee',r.weight(['calf_'+d,'thigh_'+d])>.58)]:
            pts=r.skin(m,mask)
            # Conservative profile. At 1.93 m, the highest planned quay.
            gap=.43+.12*(1-smooth(0.,.415,x))
            height=LEVEL+.75+1.18*(1-smooth(0.,1.,x))
            penetration=np.minimum(pts[:,:,2]-gap[:,None],height[:,None]-pts[:,:,1]).max(1)*100
            print(d,k,round(float(penetration.max()),2),int(penetration.argmax()),
                ' '.join(str(round(float(q),1)) for q in penetration[::4]))
    print('endpoint cm',max(mag(m.P[k][-1]-c.P[k][0]) for k in r.names)*100.)
    if render:
        from stride_studio import Studio,Image,ImageDraw
        w=277;h=341
        studio=Studio(r,w,h)
        out=Image.new('RGB',((w+1)*7,(h+1)*3),'#101d21')
        for row in range(3):
            for col,i in enumerate([4,14,23,31,38,46,52]):
                centre=np.array([0.,m.P['pelvis'][i,1],.02])
                centre[1]=max(centre[1],.52)
                scale=2.28
                v=studio.render(m,i,angle=[90.,17.,96.][row],pitch=[0.,12.,2.][row],height=scale,centre=centre,joints=row==2)
                if row==0:
                    f=smooth(0.,1.,x[i])
                    a=round(w*.5-h*(.43+.12*(1-smooth(0.,.415,x[i]))-centre[2])/scale)
                    b=round(h*(.5-(LEVEL+.75+1.18*(1-f)-centre[1])/scale))
                    ImageDraw.Draw(v,'RGBA').rectangle((0.,b,a,h),fill=(138,218,217,88))
                out.paste(v,((w+1)*col,(h+1)*row))
        out.save(CACHE/(tag+'.jpg'),quality=96)
        studio.close()
    if publish:
        assert all(q['bad']==q['skew']==0 and q['low']>3.5 and q['high']<=145.5 for q in audit)
        assert max(mag(m.P[k][-1]-c.P[k][0]) for k in r.names)<.0001
        pack(r,[m],'Quay')
    return m

if __name__=='__main__':inspect(publish=True,render=True)
