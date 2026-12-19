"""Faster passage through the canal. CMU 125_06 front crawl.
Use the measured recovery arc, alternating body roll and flutter kick.
"""
from stride_swim import *

def freestyle(n):
    peaks=np.array([2406.,2618.,2828.,3035.,3237.])
    idx=np.arange(peaks[0],peaks[-1]+1)
    c=observed('125_06',idx,direction=.044)
    A=cycle_fit(np.interp(idx,peaks,np.arange(5.)-1.),n,6)
    return Note(n=n,x=np.arange(n)/n,P={k:A@v for k,v in c.P.items()},
            Q={k:rot(A@rv(v)) for k,v in c.Q.items()},meta=c.meta)

def pull(r,t,s,Q):
    d=SIGN[s]
    source=t.P
    src,dst=('Left','Right') if d>0 else ('Right','Left')
    def point(k):
        return .733*source[src+k]+.267*np.roll(source[dst+k],t.n//2,axis=0)*[-1.,1.,1.]
    u=unit(point('ForeArm')-point('Arm'))
    v=unit(point('Hand')-point('ForeArm'))
    # The elbow leads through recovery, clears the hat and enters
    # with a soft bend. Retain a single signed flexion plane.
    hand='hand_'+s;fore='lowerarm_'+s
    a=mag(r.delta[fore]);b=mag(r.delta[hand])
    u[:,0]=d*np.maximum(.144,d*u[:,0])
    u=unit(u)
    bend=np.arccos(np.clip((u*v).sum(axis=1),-1.,1.))
    arc=np.mod(t.x+(.5 if d<0 else 0.)+.5,1.)-.5
    recover=np.exp(-(arc/.173)**4)
    bend=np.clip(bend,.305,2.295)
    # Estimate hinge direction from a small neighbourhood instead of
    # normalizing a nearly straight limb independently at each frame.
    axis=unit(ease(np.cross(u,v),2.3,True))
    axis=unit(axis-u*(u*axis).sum(1)[:,None])
    v=mul(rot(axis*bend[:,None]),u)
    flex_arm(r,Q,s,a*u,b*v,0.,0.,0.,axis)
    # Limited forearm roll so the palm turns down through the catch.
    drive=1.-recover
    Q[fore]=rot(v*(d*(.281+drive*.739))[:,None])@Q[fore]
    Q[hand]=Q[fore]@turn(2,-d*(.082+.133*recover))@turn(1,d*(.042+.193*drive))

def crawl(r):
    t=freestyle(76)
    phi=2.*np.pi*t.x
    breathe=.5+.5*np.cos(phi+.105)
    H=np.zeros((t.n,3))
    q=upper_body(r,t,1,False)
    for j,a,w in [('pelvis',1.397,.51),('spine_01',1.37,.596),('spine_02',1.26,.724),('spine_03',1.154,.84),
                  ('neck_01',.892,.504),('Head',.707,.192)]:
        v=rv(q[j])
        v[:,0]=(v[:,0]-v[:,0].mean())*.398+a
        v[:,1:]=(v[:,1:]-v[:,1:].mean(0))*w
        if j=='Head':
            v[:,1]+=breathe*.636-.121
            v[:,2]+=breathe*.218
            v[:,0]-=breathe*.148
        q[j]=rot(v)
    for s,d in SIGN.items():
        arm=q['clavicle_'+s]
        rel=rv(inv(q['spine_03'])@arm)
        rel-=rel.mean(0)
        q['clavicle_'+s]=q['spine_03']@rot(rel*.652)@turn(1,-d*.213)@turn(2,-d*.046)
        pull(r,t,s,q)
        k='Left' if d>0 else 'Right'
        a=unit(t.P[k+'Leg']-t.P[k+'UpLeg'])
        delta=np.clip(a[:,1]-a[:,1].mean(),-.268,.303)*1.09
        beat=d*np.sin(3.*phi+.428)
        fall=.211+.182*d*np.cos(3.*phi+.569)
        u=unit(np.column_stack([.08*d+a[:,0]*.305,-.332+delta-.153*beat,np.full(t.n,-1.)]))
        axis=unit(np.cross(u,np.broadcast_to(-Y+.097*d*X,u.shape)))
        v=mul(rot(-axis*fall[:,None]),u)
        Q=q
        L,V=lengths(r,s)
        leg(r,Q,s,L*u+V*v,-Y+.097*d*X,.002)
        Q['foot_'+s]=Q['calf_'+s]@turn(0,.763+.094*beat)@yaw(-skews(r,s)+d*.175)
        Q['ball_'+s]=Q['foot_'+s]@turn(0,-.082)
    H[:,0]=np.clip(t.P['Head'][:,0]*-.184,-.043,.043)
    H[:,1]=.969+.025*np.cos(2.*phi-.116)+.057*breathe-r.fk(q,H)['Head'][:,1]
    H[:,2]=-.062+.027*np.cos(2.*phi+.474)
    m=join(r,q,H,'Crawl',t)
    m.metadata.update(adaptation='front crawl at speed')
    return m

def review(tag='Fast1',joints=True):
    from stride_studio import Studio,Image,ImageDraw
    w=252;h=192
    r=Rig('FerryRunner','Rover');m=crawl(r)
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*6,(h+1)*3),'#101d21')
    print(m.clip,[(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
    print('reach',[(k,np.round(np.percentile(m.P[k][:,1]-.942,[0,100]),2).tolist()) for k in ('Head','hand_l','upperarm_l','pelvis')])
    for s in SIDES:
        print('turn',sorted([(int(np.rad2deg(mag(rv(inv(q[1:])@q[:-1]))).max()),k)for k,q in m.Q.items() if k.endswith(s)],reverse=True)[:6])
    for j in range(3):
        for col in range(6):
            i=round((m.n-1)*(col/6+.028))
            centre=np.array([0.,.943,.0])
            scale=1.691 if j<2 else 1.852
            v=studio.render(m,i,angle=[91.,163.,91.][j],pitch=[0,16,72][j],height=scale,centre=centre,joints=joints)
            if j==0:
                d=ImageDraw.Draw(v,'RGBA')
                d.rectangle((0,h*.5,w,h),fill=(58,134,144,68))
            out.paste(v,((w+1)*col,j*(h+1)))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()
if __name__=='__main__':review()
