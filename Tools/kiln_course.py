"""Separate slip faces, exposed breaks, pan troughs and clay overlaps.
The integer part of U is a firing sample. In Blender V stores the surface
role and distance up a tile. Unreal receives 1 - V after glTF conversion.
"""
from bian_mesh import *

def panel(m,courses,lot,depth,reverse=False,smooth=True):
    count=len(courses[0])-1
    rows=[m.ids(row) for row in courses]
    for j in range(len(rows)-1):
        for k in range(count):
            order=[(j,k),(j,k+1),(j+1,k+1),(j+1,k)]
            if reverse:order.reverse()
            m.face('FiredClay',[rows[r][t] for r,t in order],
                   [(lot+.078+.844*t/count,depth[r]) for r,t in order],smooth)

def patch_of_moss(m,rng,p,d,y,z,w):
    # Low mounds in sheltered seams. Keep the highest point below the
    # crown so a runner can pass over them without brushing a grass tuft.
    a=rng.uniform(.024,.057)
    b=min(w*.79,rng.uniform(.012,.031))
    for k in range(rng.randrange(3,8)):
        centre=p+d*rng.uniform(-a,a)+y*rng.uniform(-b,b)
        base=[]
        for angle in arc(0,tau,5)[:-1]:
            q=(d*(.65*a*cos(angle))+y*(b*.87*sin(angle)))*rng.uniform(.65,1.24)
            base.append(centre+q+z*rng.uniform(-.011,.004))
        ridge=m.ids([centre+z*rng.uniform(.006,.017)])
        low=m.ids(base)
        for l,h in each(low,True):m.face('KilnMoss',[l,h,ridge[0]],smooth=False)

def shape(m,key,pts,rad,side_pitch,temple):
    lengths=pathlength(pts)
    length=lengths[-1]
    if length<.155:
        m.pipe(key,pts,rad,6)
        return
    def at(s):
        j=1
        while j<len(pts)-1 and s>lengths[j]:j+=1
        return mid(pts[j-1],pts[j],(s-lengths[j-1])/(lengths[j]-lengths[j-1]))
    # Preserve the established sequence of joints, including the small
    # displacements of adjoining shop work generated after these covers.
    r=m.rng
    count=max(1,round(length/(.406 if temple else .316)))
    marks=arc(0,length,count)
    for j in range(1,count):marks[j]+=r.uniform(-.027,.031)
    pat=random.Random((m.name+':course:')+','.join('%.4f'%v for v in pts[0]))
    for j,(a,b) in enumerate(each(marks)):
        prev,nxt=at(a),at(b+.024 if j+1<count else b)
        d,y,z=frame(prev,nxt)
        radius=rad*r.uniform(.969,1.087)
        dx=r.uniform(-.005,.005)
        shift=y*r.uniform(-.006,.006)
        chipped=r.random()<.046
        tooth=r.randrange(1,5)
        light=r.random()<.116
        cap=pat.randint(0,95)+(24 if (key=='Glaze')!=light else 0)
        bias=pat.uniform(-.009,.006)
        rock=pat.uniform(-.039,.039)
        if not chipped and pat.random()<.082:
            chipped=True
            tooth=pat.randint(1,5)
        n=8 if temple else 6
        # Leading cut, front, shoulder and the slightly narrower tail.
        rings=[[],[],[],[]]
        for k,theta in enumerate(arc(.035,pi-.035,n)):
            notch=(max(0.,1.-abs(k-tooth)/1.28) if chipped else 0.)
            yaw=theta+rock
            up=y*cos(yaw)+z*sin(yaw)
            broken=notch*pat.uniform(.025,.065)
            lip=prev+shift+d*(bias+dx*cos(theta)+broken)
            outer=radius*(1.185+pat.uniform(-.027,.024)-notch*.261)
            rings[0].append(lip+d*.003+up*(outer-.0154))
            rings[1].append(lip+up*outer)
            rings[2].append(lip+d*.021+up*(radius*1.112-notch*.0067))
            rings[3].append(nxt+shift*.46+up*radius*.917)
        panel(m,rings[:2],cap,[2.074,2.913],smooth=False)
        panel(m,rings[1:],cap,[.019,.092,.973])
        if side_pitch>0.:
            w=side_pitch*.5
            h=r.uniform(.009,.021)
            pan=[[],[],[],[]]
            pan_id=pat.randint(0,102)
            fade=pat.uniform(-.006,.009)
            corner=pat.choice([-2,1,2,3,-1]) if pat.random()<.106 else -1
            for k,s in enumerate((-1.,-.51,0.,.51,1.)):
                dip=pat.uniform(.007,.011) if k==corner else 0.
                p=prev+y*(w+s*(w-.017))+d*(fade+.006*s+dip*4.3)
                a0=.039*s*s+h-dip
                pan[0].append(p+z*(a0-.018))
                pan[1].append(p+z*a0)
                pan[2].append(p+d*.022+z*(a0-.0031))
                pan[3].append(nxt+y*(w+s*(w-.014))+z*(.039*s*s-.003))
            panel(m,pan[:2],pan_id,[3.078,3.914],True,False)
            panel(m,pan[1:],pan_id,[1.024,1.105,1.974],True)
            # Coherent patches collect in groups, especially close to the foot.
            c=prev+d*.051
            wet=.55+.267*cos(c.x*2.43+c.y*.7)+.201*cos(c.y*4.1+c.z*.83)
            probability=(.126 if j<3 else .049)*wet*wet
            if pat.random()<probability:
                side=pat.choice([.559,1.441])
                patch_of_moss(m,pat,c+y*(w*side)+z*(h+.006),d,y,z,w)
