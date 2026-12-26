"""Close-range defence masonry. All bays share a 6 m running bond.
The core remains the contact surface. Last face points along local +X.
Ridges, broken lips and gutters are modelled at throwing distance.
"""
from bian_mesh import *
from bian_stone import block as base_block, grass
from functools import partial
from math import degrees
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


def stair_head(m):
    """The two posterns have opposite bearings. In either frame the curtain
    is to the right (+Y) and the uncovered side of the landing is at -Y.
    The stairs meet a 4.3 m square at z=10.6. Leave both desire lines open."""
    u=m.rng.uniform
    pick=m.rng.choice
    m.part='Turning flags'
    # The band falls slightly into the outside channel. Keep the old
    # smooth collision deck as the bed below the dressed stones.
    runs=[-2.18,-1.87,-1.566,-.949,-.33,.29,.91,1.526,2.149]
    for row,(a,b) in enumerate(each(runs)):
        gutter=row==1
        curb=row==0
        height=10.609 if gutter else 10.675 if curb else 10.616+.0017*a
        n=6 if curb or gutter else 4
        for i,(lo,hi) in enumerate(bond(m,19.60,23.587,n,.47*(row%2),.097)):
            x=(lo+hi)*.5
            y=(a+b)*.5
            z=height+u(-.001,.0013)
            gap=u(.008,.011)
            tone=pick(['Rill','Gritstone']) if gutter else pick(['Stone','Grey','Stone','Stone','Gritstone'])
            block(m,tone,(x,y,z),hi-lo-gap,b-a-gap,.16 if curb else .107,u(.008,.014))
            if not gutter:continue
            if i==3:
                m.box('Iron',(x,y,z+.001),(.297,.197,.016))
                for j in range(7):
                    m.box('Burnished',(x-.134+.0446*j,y,z+.012),(.012,.207,.011))
                outlet=x
            elif i in (1,5):
                grass(m,(lo+.051,a+.016,z+.003),u(.052,.112),11)
            else:
                for j in range(4):
                    m.melon('Rill',(lo+u(.02,.21),a+u(.033,.12),z+.005),u(.01,.03),.014,.011,6,3)
    for i,(l,r) in enumerate(bond(m,-2.18,2.148,6,0,.094)):
        block(m,'Grey' if i%3!=1 else 'Stone',(23.77,(l+r)*.5,10.673 if i<5 else 10.632),
              .353,r-l-.011,.159,.019)

    m.part='Drip course'
    # The end profile conceals the original core from below as well.
    for i,(z,h,p) in enumerate([(9.711,.211,.067),(9.932,.216,.046),(10.144,.196,.06),
                                 (10.305,.118,.091),(10.443,.144,.118)]):
        for a,b in bond(m,19.55,23.94,7-(i>2)*2,.47*(i%2),.095):
            ashlar(m,pick(['Gritstone','Stone','Grey'] if i!=3 else ['Rill','Gritstone']),
                   ((a+b)*.5,-2.147,z),b-a-.008,h-.004,.01,p,-pi*.5)
        for a,b in bond(m,-2.19,2.164,7-(i>2)*2,.48*(i%2),.08):
            ashlar(m,'Stone' if i%2==0 else 'Gritstone',(23.898,(a+b)*.5,z),b-a-.008,h-.004,.012,p)
    # An iron-lined water chute with stone cheeks, a dark open centre
    # and a narrow lip that throws the drip beyond the end of the braces.
    x=outlet
    m.beam('Gritstone',(x,-2.2,10.147),(x,-2.649,10.113),.366,.086)
    m.beam('Iron',(x,-2.2,10.198),(x,-2.644,10.165),.218,.018)
    m.box('Charred',(x,-2.247,10.257),(.231,.033,.117))
    for side in (-1,1):
        q=x+.15*side
        m.beam('Grey',(q,-2.203,10.236),(q,-2.643,10.203),.069,.14)
        m.rod('Gritstone',(q,-2.645,10.207),(q,-2.667,10.207),.043,9)
    m.beam('Burnished',(x-.185,-2.605,10.062),(x+.185,-2.605,10.062),.043,.028)

    m.part='Knee braces'
    # Transfer the load to the curtain, leaving the long lane below clear.
    m.box('Timber',(21.75,0,9.574),(4.292,4.268,.087))
    for i in range(12):
        m.box('Oak' if i%4==1 else 'Timber',(19.777+i*.357,0,9.521),(.348,4.255,.025))
    for y in (-1.828,.043,1.806):
        m.beam('Timber',(19.39,y,9.388),(24.059,y,9.388),.251,.265)
        m.box('Iron',(24.04,y,9.388),(.057,.272,.283))
        m.rod('Brass',(24.067,y,9.388),(24.088,y,9.388),.036,9)
    for x in (19.879,21.73,23.579):
        m.box('Gritstone',(x,1.943,8.38),(.477,.541,1.829))
        for j in range(3):
            m.box('Grey' if j==2 else 'Stone',(x,1.633-j*.28,8.533+j*.237),
                  (.53+j*.061,1.121+j*.567,.239))
        m.beam('Timber',(x,2.188,9.18),(x,-2.36,9.18),.281,.267)
        m.beam('Timber',(x,1.748,7.706),(x,-1.842,9.161),.236,.213)
        m.beam('Oak',(x,.201,8.42),(x,-.119,9.126),.161,.168)
        for y in (-2.269,-1.631,.241):
            m.box('Iron',(x,y,9.176),(.292,.069,.288))
        m.box('Iron',(x,-2.36,9.179),(.24,.032,.219))
        m.rod('Burnished',(x,-2.373,9.179),(x,-2.421,9.179),.072,10,.061)
        m.rod('Brass',(x,-2.418,9.179),(x,-2.434,9.179),.024,8)
    m.part='Gallery returns'
    # Return the flight's newel around both exposed sides. The iron shoes
    # straddle the stone channel. The front of the stair remains open.
    corners=[V((19.53,-2.112,10.615)),V((23.763,-2.013,10.615)),V((23.763,2.036,10.615))]
    for a,b in zip(corners,corners[1:]):
        u=(b-a).normalized()
        v=Z.cross(u)
        yaw=degrees(atan2(u.y,u.x))
        for i in (1,2):
            p=a.lerp(b,i*.5)
            m.lathe('Grey',p,[(-.023,.163),(.101,.159),(.125,.12),(.18,.123),(.228,.09)],8)
            m.box('Timber',p+.639*Z,(.172,.172,.961),yaw)
            for h in (.264,.858,1.002,1.108):
                m.box('Iron',p+h*Z,(.189,.186,.033),yaw)
                m.rod('Burnished',p+h*Z-v*.101,p+h*Z+v*.101,.018,7)
            m.lathe('Stone',p,[(1.117,.145),(1.163,.134),(1.206,.152),(1.237,.125),
                               (1.265,.09),(1.289,.019)],12)
        for h,w,d in ((.276,.087,.079),(.756,.067,.058),(.959,.133,.111),(.976,.115,.121)):
            m.beam('Timber' if h!=.976 else 'Oak',a+Z*h,b+Z*h,w,d)
        # Deep criss-crossed joinery and four iron bosses per half-bay.
        for i in range(8):
            p=a.lerp(b,(i+.5)*.125)
            m.beam('Timber',p-u*.19+Z*.266,p+u*.19+Z*.767,.051,.061)
            m.beam('Oak',p-u*.19+Z*.767,p+u*.19+Z*.266,.079,.038)
            m.rod('Iron',p+Z*.519-v*.066,p+Z*.519+v*.066,.074,8)
            m.rod('Burnished',p+Z*.519-v*.076,p+Z*.519+v*.076,.046,8)
            if i%2==0:
                q=p+u*.242
                m.box('Timber',q+Z*.612,(.081,.092,.691),yaw)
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
