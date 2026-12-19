"""A compact pulling stroke for the narrow gap between ships.

Same CMU 125_04 catch, recovery, breath timing and heel draw as the open
breaststroke. Higher trunk, palms sweep close to the shoulders and the
whip kick slopes down, away from the timbers.
"""
from stride_swim import *
from stride_export import pack

def oarside(r):
    take=swim(r)
    n=take.n-1
    t=stroke(n)
    ph=2*np.pi*t.x
    Q,breath=stroke_body(r,t)
    for k,tilt,rise in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),
                            (.938,.914,.823,.763,.44,.253),(.157,.185,.21,.247,.302,.274)):
        Q[k]=yaw(.084*np.sin(ph-.74))@turn(0,tilt-rise*breath)@turn(2,.039*np.sin(ph+.419))
    for s in SIDES:
        d=SIGN[s]
        Q['clavicle_'+s]=Q['spine_03']@turn(2,-d*(.093+.046*breath))
        a,b,c=['%s_%s'%(j,s) for j in ('upperarm','lowerarm','hand')]
        aim=(take.P[c]-take.P[a])[:n]
        ref=(take.P[b]-take.P[a])[:n]
        # Reserve the last hand-span for the bend of the wrist. Use the
        # stroke's measured lateral motion and time of maximum extension.
        goal=aim*[.711,.686,.577]+[d*.008,-.044,.119]
        goal[:,2]+=.064*smooth(.31,.065,mag(goal))
        goal[:,1]+=.061*smooth(.197,.397,goal[:,2])
        elbow(r,Q,s,goal,ref*1.1+[d*.057,-.047,-.029],roll=0.)
        v=Q[b]@unit(r.delta[c])
        target=unit(np.column_stack([d*.156*np.ones(n),np.maximum(.144,v[:,2]),-v[:,1]]))
        N=Q[b]@Y
        theta=np.arctan2((np.cross(N,target)*v).sum(1),(N*target).sum(1))
        Q[b]=rot(v*ease(np.clip(theta,-1.16,1.16),1.71,True)[:,None])@Q[b]
        Q[c]=Q[b]@turn(2,-d*(.143+.079*np.sin(ph)))
        L=take.P['foot_'+s][:n]-take.P['thigh_'+s][:n]
        slant=turn(0,-.482-.085*breath)
        goal=mul(slant,L)*[.83,.97,.948]
        pole=unit(np.column_stack([d*(.449+.146*breath),-np.ones(n),np.zeros(n)]))
        leg(r,Q,s,goal,mul(slant,pole),.007)
        Q['foot_'+s]=Q['calf_'+s]@turn(0,.651-.39*breath)@yaw(-skews(r,s)+d*.105)
        Q['ball_'+s]=Q['foot_'+s]@turn(0,-.09)
    H=np.zeros((n,3))
    H[:,0]=.012*np.cos(ph)
    H[:,2]=-.109+.027*np.sin(ph-.77)
    H[:,1]=.942+.055+.116*breath-r.fk(Q,H)['Head'][:,1]
    m=join(r,Q,H,'Oarside',t)
    m.metadata.update(adaptation='Close-quarters breaststroke below a gunwale',source_clip='125_04',
                      fps=120,period=n,cycle_bounds=[2518,2720,2929,3120])
    return m

def inspect(tag='Gunwale',publish=False):
    r=Rig('FerryRunner','Rover')
    m=oarside(r)
    q=check(r,m)
    print([(row['side'],row['limb'],row['bad'],row['skew'],round(row['low'],2),round(row['high'],2),row['opposite']) for row in q])
    for j in ['Head','lowerarm_l','hand_l','pelvis','calf_l','foot_l']:
        a=m.P[j]-[0,.942,0]
        print(j,'water cm',(a.min(0)*100).round(2),(a.max(0)*100).round(2))
    assert all(row['bad']==row['skew']==0 and row['low']>3.5 and row['high']<=145.5 for row in q)
    write(q,tag+'Joints')
    if publish:
        _,report=pack(r,[m],'Oarside')
        print(report)
    from stride_studio import Studio,Image,ImageDraw
    w=301;h=243
    studio=Studio(r,w,h)
    out=Image.new('RGB',((w+1)*5,(h+1)*3),'#101d21')
    for row in range(3):
        for col in range(5):
            i=round((m.n-1)*(col/5+.019))
            centre=np.array([0.,.714 if row==1 else .557,0.])
            scale=1.91
            v=studio.render(m,i,angle=[90.,53.,0.][row],pitch=[0.,69.,0.][row],height=scale,centre=centre,joints=(row==2))
            if row!=1:
                d=ImageDraw.Draw(v,'RGBA')
                y=round(h*(.5-(.942-centre[1])/scale))
                d.rectangle((0,y,w,h),fill=(27,92,122,67))
                d.line((0,y,w,y),fill=(148,218,217,196))
            out.paste(v,((w+1)*col,(h+1)*row))
    out.save(CACHE/(tag+'.jpg'),quality=96)
    studio.close()

if __name__=='__main__':inspect(publish=True)
