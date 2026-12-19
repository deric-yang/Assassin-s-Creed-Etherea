"""Hand-over-hand travel under the eaves. Input is the real hang and
backward swing from CMU 01_12. The route between beams belongs to the
capsule. In the local cycle the loaded hand stays on its beam while the
other reaches back, followed a fraction of a cycle later by the hips.
"""
from stride_bank import *
def brace(r):
    idx=np.arange(166,517)
    a=observed('01_12',idx,direction=-np.pi*.5)
    n=54
    W=cycle_fit((idx-207)/251.,n,4)
    t=Note(n=n,x=np.arange(n)/n,P={k:W@v for k,v in a.P.items()},
           Q={k:rot(W@rv(q)) for k,q in a.Q.items()},meta=a.meta)
    Q=upper_body(r,t,0,arm=False)
    w=t.x*2*np.pi
    l=t.P['LeftFoot'];h=t.P['LeftHand']
    H=np.column_stack([.037*np.sin(w-.09),
        .884+.015*np.sin(2*w+.193)-.051*(h[:,1]-h[:,1].mean()),
        .032+.23*(l[:,2]-l[:,2].mean())+.053*np.sin(2*w-1.257)])
    for j,base in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),
                      (-.32,-.27,-.21,-.127,-.343,-.368)):
        v=rv(Q[j]);v=(v-v.mean(0))*[.33,.47,.55]
        v[:,0]+=base-.079*np.sin(2*w-.93)
        v[:,1]+=.092*np.cos(w-.723)
        Q[j]=rot(v)
    for s,d in SIGN.items():
        k='clavicle_'+s
        v=rv(Q[k]); v=(v-v.mean(0))*[.32,.63,.48]
        v[:,0]-=.15
        v[:,1]-=d*.089+.309*np.cos(w-1.62)
        v[:,2]+=d*.248+.043*np.sin(w+.451)
        Q[k]=rot(v)
    P=r.fk(Q,H)
    for s,d in SIGN.items():
        ix=t.x-.5*(d==1)
        arm,wave=travel(ix,.411,.865)
        goal=np.column_stack([d*(.238+.056*wave),1.862-.116*wave,-.038-arm])
        target=goal-P['upperarm_'+s]
        bias=np.column_stack([d*(.59+.189*wave),-.428-.231*wave,.883-.091*wave])
        palm=np.where(r.weight(['hand_'+s])>.57)[0]
        # A slightly curled hand comes round the cross-beam at the end of the
        # reach. Fingers slide over its far edge as the shoulder passes below.
        aim=unit(np.column_stack([d*(.133+.152*wave),.812+.11*wave,-.576+.083*wave]))
        normal=np.tile(-Z,(n,1))
        for it in range(5):
            safe=sum(mag(r.delta[k+'_'+s]) for k in ('lowerarm','hand'))-.0071
            length=safe-.013*np.logaddexp(0.,(safe-mag(target))/.013)
            target=unit(target)*length[:,None]
            bind_arm(r,Q,s,target,bias)
            anatomical_hand(r,Q,s,axes(d*aim,normal),.81)
            if it!=4:
                sk=r.skin(Note(n=n,P=r.fk(Q,H),Q=Q),palm)
                diff=1.94-.112*wave-sk[:,:,1].max(1)
                target[:,1]+=ease(np.clip(diff,-.049,.043),.83,True)
        phi=ix*2*np.pi-1.2
        foot=t.P[('Left' if d==1 else 'Right')+'Foot']
        movement=foot-foot.mean(0)
        # Ankles trail the swing. Keep their arcs apart and knees below the
        # wall-normal limit, including when the body is still leaving plaster.
        ankle=np.column_stack([d*(.157+.022*np.sin(phi)),.263+.073*np.sin(phi)+.24*movement[:,1],
                               -.154+.108*np.sin(phi-.54)+.27*movement[:,2]])
        pole=unit(np.column_stack([d*(.485+.18*np.sin(phi)),.151+.153*np.cos(phi),.882-.074*np.sin(phi)]))
        leg(r,Q,s,ankle-P['thigh_'+s],pole)
        f='foot_'+s
        q=yaw(d*(.124+.047*np.sin(phi))-skews(r,s))@turn(0,.741+.175*np.sin(phi-.63))
        Q[f]=Q['calf_'+s]@lim_q(inv(Q['calf_'+s])@q,.892)
        Q['ball_'+s]=Q[f]@turn(0,-.142)
    m=join(r,Q,H,'Underbeam',t)
    m.metadata.update(adaptation='rearward hanging traverse, alternate hand contacts and leg swing',advance_cm=86.5,overhead_cm=101.8)
    return m
def review(tag='Under1'):
    from stride_studio import Studio,Image,ImageDraw
    w,h=238,311
    r=Rig('FerryRunner','Rover')
    m=brace(r)
    print([(q['side'],q['limb'],round(q['high']),round(q['low']),round(q['tip']),q['opposite']) for q in check(r,m)])
    sk=r.skin(m)
    print('top',np.round(np.percentile(sk[:,:,1].max(axis=1),[0,50,95,100]),3),'turn',sorted([(round(np.rad2deg(mag(rv(inv(q[1:])@q[:-1]))).max(),2),k)for k,q in m.Q.items()],reverse=True)[:6])
    print('arm',np.round(np.percentile(m.P['hand_r'],[0,50,100],axis=0),3))
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*6,(h+1)*2),'#101d21')
    for j in range(2):
        for col in range(6):
            i=round((m.n-1)*col/6)
            scale=2.12
            v=studio.render(m,i,angle=90. if j==0 else 34.,pitch=0,height=scale,centre=np.array([0.,.983,.0]),joints=False)
            d=ImageDraw.Draw(v,'RGBA')
            y=round(h*.5-h*(1.94-.983)/scale)
            d.line((0,y,w,y),fill=(148,218,217,197))
            out.paste(v,((w+1)*col,j*(h+1)))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()
if __name__=='__main__':review()
