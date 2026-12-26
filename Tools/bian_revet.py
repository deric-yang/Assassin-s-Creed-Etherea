"""Close-range defence masonry. All bays share a 6 m running bond.
The core remains the contact surface. Last face points along local +X.
Ridges, broken lips and gutters are modelled at throwing distance.
"""
from bian_mesh import *
from bian_stone import block as base_block, grass
from functools import partial
block=partial(base_block,dressed=True)
from bian_carpentry import board


def bond(m,lo,hi,n,offset,jitter):
    pts=[lo]
    for i in range(1,n+1):
        pos=lo+(hi-lo)*(i-offset+m.rng.uniform(-jitter,jitter))/n
        if pos>hi-.22*(hi-lo)/n:break
        pts.append(pos)
    return list(each(pts+[hi]))


def ashlar(m,tone,origin,w,h,rim,depth,turn=0):
    """One open-back dressed block. Uneven face, flaked edges, metre UV."""
    rng=m.rng
    c=V(origin)
    f=X*cos(turn)+Y*sin(turn)
    n=Z.cross(f)
    w=w*.5
    h=h*.5
    R=min(w*.29,h*.36,rim)
    pts=[]
    for a,b,s,t in [(n,Z,w,h),(Z,-n,h,w),(-n,-Z,w,h),(-Z,n,h,w)]:
        d=c+b*-t
        r=R*rng.uniform(.34,1.2)
        pts.append((d+a*(-s+r),b,r))
        if s>h*1.16:
            pts.append((d+a*rng.uniform(-.49,.5)*s,b,R*rng.uniform(.32,1.66)))
        pts.append((d+a*(s-R*rng.uniform(.36,1.1)),b,R*rng.uniform(.62,1.11)))
    rings=[]
    for step in range(3):
        edge=[]
        for p,b,r in pts:
            if step==0:q=p-f*.026
            elif step==1:q=p+f*(depth-r*.99)+b*rng.uniform(-.19,.26)*R
            else:q=p+f*(depth+rng.uniform(-.14,.066)*r)+b*r
            edge.append(q)
        rings.append(m.ids(edge))
    uv=V((rng.uniform(0,1),rng.uniform(0,1)))
    def st(p):return uv+V(((p-c).dot(n),(p-c).z))
    # Project the rock grain across one face, with folded edge UVs.
    for k in (0,1):
        for i in range(len(pts)):
            j=(i+1)%len(pts)
            l=(pts[j][0]-pts[i][0]).length
            d=.026+depth
            m.face(tone,[rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i]],
                   [(0,0),(l,0),(l,d),(0,d)])
    skin=[p+f*depth+b*r for p,b,r in pts]
    uvs=[st(q) for q in skin]
    centre=m.ids([c+f*(depth+rng.uniform(-.37,.24)*R)])[0]
    for j in range(len(pts)):
        m.face(tone,[rings[2][j-1],rings[2][j],centre],[uvs[j-1],uvs[j],uv])


def skin(name,foot,index):
    m=Kit(name)
    m.part='Quoin and springing'
    u=m.rng.uniform
    patches=[(u(-3,3),u(.1,10.1),u(.18,.8)) for _ in range(6)]
    datum=[i for i in [-.18,.27,.67,1.02,1.19,4.1,6.8,9.965,10.233,10.585] if i>=foot]
    for k,(bottom,top) in enumerate(each(datum)):
        count=max(1,round((top-bottom)/.188)) if bottom>=1.19 and top<=9.965 else 1
        rise=(top-bottom)/count
        m.part='Soldiers' if count==1 else 'Stretchers'
        for i in range(count):
            z=bottom+rise*(i+.5)
            roll=i+k+index
            header=(roll%6==0)
            course=bool(count==1)
            cornice=course and (bottom>=9.965 or bottom==1.02)
            bonds=bond(m,-3,3,(7+(k%2)) if course else 16 if header else 10,.515 if roll%2 else 0,.11 if course else .055)
            for lo,hi in bonds:
                y=.5*(lo+hi)
                L=hi-lo
                p=u(0,1)
                damage=min(((y-a)**2*.35+(z-b)**2)**.5/r for a,b,r in patches)
                if course:
                    tone='Gritstone' if p<.31 else 'Grey' if p>.78 else 'Stone'
                    depth=(.105 if cornice else .054+max(0,1.03-z)*.031)+u(-.012,.003)
                else:
                    tone='Stone' if p<.31 else 'Grey' if p>.92 else 'Gritstone'
                    depth=.036+u(-.006,.009)
                if damage<1.19 and p<.29:tone='Rill'
                if p<.046 and damage<.91:tone='KilnMoss'
                gap=u(.007,.014)
                ashlar(m,tone,(0,y,z),L-gap,rise-gap*.84,u(.011,.022) if course else u(.006,.013),depth)
    # Occasionally a sprig roots in a projecting stone. Avoid the scupper
    # at mid-bay and do not model plants along every mortar line.
    for i in range(2+index):
        y=u(-2.88,2.88)
        z=m.rng.choice([10.231,10.58,1.181,.257] if foot==-.18 else [10.231,10.58])
        grass(m,(.068,y,z),u(.058,.135),11)
    return m


def paving(key,bay):
    m=Kit(key)
    u=m.rng.uniform
    m.part='Wheel paths'
    # The longitudinal cartway has larger flags than the edge gutters.
    edges=[-4.,-3.52,-3.182,-2.54,-1.908,-1.27,-.628,.003,.635,1.27,1.903,2.544,3.183,3.52,4.]
    for row,(a,b) in enumerate(each(edges)):
        gutter=row in (1,12)
        end=row in (0,13)
        stones=bond(m,-3,3,9 if gutter else 6 if end else 6+(row+bay)%2,.46 if row%2 else 0,.16)
        for j,(lo,hi) in enumerate(stones):
            y=.5*(lo+hi)
            x=.5*(a+b)
            gap=u(.0071,.0126)
            height=(.019 if end else .009 if gutter else .0165-.0013*abs(x))+u(-.001,.002)
            if gutter:tone=m.rng.choice(['Gritstone','Rill'])
            elif end:tone=m.rng.choice(['Stone','Grey'])
            else:tone=m.rng.choice(['Stone','Gritstone','Grey','Stone','Stone','Gritstone'])
            block(m,tone,(x,y,height),b-a-gap,hi-lo-gap,.103,u(.008,.015))
            if gutter and j==1+bay*2:
                m.box('Iron',(x,y,height+.002),(.189,.263,.011))
                for tooth in range(6):
                    m.box('Burnished',(x,y-.109+tooth*.043,height+.009),(.201,.014,.009))
            if gutter and u(0,1)<.37:
                grass(m,(x+(.145 if x>0 else -.145),lo+.017,.016),u(.035,.097),10)
                for i in range(5):
                    m.melon('Rill',(x+u(-.09,.09),lo+u(-.16,.14),.015),u(.013,.036),u(.008,.016),.007,6,3)
    return m


def curtain(m):
    m.part='Running bond'
    m.box('Brick',(0,0,.332),(.523,2.397,.655))
    for j in [-1,1]:
        m.box('Brick',(0,j*.478,1.019),(.518,.712,.673))
    m.box('Brick',(0,0,.878),(.52,.465,.301))
    for side in (-1,1):
        for row in range(7):
            low=(.003+row*.212 if row<3 else .709+(row-3)*.156)
            height=.209 if row<3 else .154
            if row<3:spans=[(-1.2,1.2)]
            elif row<5:spans=[(-.844,.844)]
            else:spans=[(-.844,-.112),(.112,.844)]
            for l,r in spans:
                for a,b in bond(m,l,r,max(1,round((r-l)/.42)),.44 if row%2 else 0,.056):
                    ashlar(m,m.rng.choice(['Gritstone','Gritstone','Stone','Rill']),
                           (side*.258,(a+b)*side*.5,low+height*.5),b-a-.007,height-.006,.008,m.rng.uniform(.023,.034),0 if side==1 else pi)
    for a,b in bond(m,-1.2,1.2,3,0,.19):
        block(m,'Grey',(0,(a+b)/2,.718),.603,b-a-.009,.104,.013)
    block(m,'Gritstone',(0,0,1.031),.565,.248,.056,.007)
    m.part='Coping'
    for k in [-1,1]:
        block(m,'Grey',(0,k*.479,1.446),.614,.774,.128,.016)
        for sign in [-1,1]:
            m.beam('Gritstone',(sign*.302,k*.102,1.363),(sign*.302,k*.855,1.363),.023,.041)
        for y in [.125,.817]:
            m.box('Gritstone',(0,y*k,1.16 if y<.3 else 1.015),(.562,.041,.306 if y<.3 else .588))
    return m


def author():
    for i in range(3):
        yield skin('Embank'+str(i),-.18,i)
        yield paving('Cartway'+str(i),i)
    yield skin('OilSpan',4.1,0)
    yield skin('GateSpan',6.8,1)
