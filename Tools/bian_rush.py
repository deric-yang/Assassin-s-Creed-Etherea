"""A short packer's rain cape, fitted to the Fisher model.
Every course laps the next. The opening is cut short over the dominant arm.
The actor socket rotates with spine_03. Dimensions are in metres.
"""
from bian_mesh import *
from mathutils import Matrix
from bian_goods import lamp
from math import pi,tau,sin,cos,exp

# local bone forward from the sampled glTF bind rig
BASE=Matrix(((.99207,.02938,.12218),(0.,.97228,-.23382),(-.12567,.23196,.96457)))
def frame(p):
    x,y,z=BASE.transposed() @ V(p)
    return V((x,z,y))
def wedge(x):
    return max(0.,min(1.,x))
def edge(a,t,d=0.):
    s=sin(a);c=cos(a);f=max(c,0.);b=max(-c,0.)
    # A pleated reed yoke across the two shoulders. The back skirt
    # clears the belt. The throat leaves a gap below the chin.
    side=s*s
    x=(.114+.302*(1.-(1.-min(1.,t))**1.59))*s
    width=.116+.114*(1.-exp(-4.73*t))-.026*f
    z=c*(width+.049*b*t)-.035-.01*b
    h=.234-.019*b-.13*f**1.48
    loss=.071*t+.132*t**3+.453*b*b*t**1.479+.101*f*t
    slash=max(0.,sin(2*a))**3*.104*t
    y=h-loss+slash
    if s>0:
        z+=.016*s*t
    ripple=(.012*sin(14.*a+t)+.004*sin(31.*a-t*1.79))*wedge(t*3.2)
    point=V((x,y,z))
    lift=V((s*.693*t,max(.18,1.-t),c*t)).normalized()
    point+=lift*(d+ripple)
    return frame(point)
def reed(m,hue,a,begin,end,width,depth,trail):
    rows=[]
    for t in arc(0.,1.,6):
        v=begin+(end-begin)*t
        w=width*(1.-.742*t*t*t)*(.96-.26*v)
        phi=a+trail*(.283*t+.717*t*t)
        d=depth+.0088*sin(t*pi)+.0065*t*t*t
        ids=m.ids((edge(phi-w,v,d),edge(phi,v,d+.0024),edge(phi+w,v,d)))
        if rows:
            old=rows[-1]
            for j in (0,1):m.face(hue,(old[j],old[j+1],ids[j+1],ids[j]),smooth=True)
        rows.append(ids)
def cape():
    m=Kit('SedgeMantle');r=m.rng
    m.part='Plaited lining'
    rows=[]
    for t in arc(0.,.936,13):
        row=m.ids([edge(a,t,-.003) for a in arc(.096,2*pi-.096,77)])
        if rows:
            for k in range(77):m.face('Sedge',[rows[-1][k],rows[-1][k+1],row[k+1],row[k]],smooth=True)
        rows.append(row)
    m.part='Broken rushes'
    for j,n in enumerate((289,239,157)):
        begin=(.514,.26,.012)[j];end=(1.,.753,.516)[j]
        for a in arc(.085,tau-.085,n):
            hue=r.choice(['ReedOil','ReedOil','Sedge','Straw','Bamboo','Hemp','ReedOil','Straw'])
            reed(m,hue,a+r.uniform(-.009,.009),begin,end+r.uniform(-.053,.061),r.uniform(3.78,6.09)/n,
                 .005+.012*j+r.uniform(-.005,.007),r.uniform(-.052,.027))
    m.part='Braid'
    for j in range(3):
        for side in (-1,1):
            def point(a):
                q=36.*a+j*3.37
                return edge(a,.039+.0375*j+side*.014*sin(q),.049+.003*side*cos(q))
            m.pipe('ReedOil' if j==1 else ('Straw' if side>0 else 'Hemp'),[point(a) for a in arc(.075,tau-.075,240)],.0045,5)
    m.part='Cinnabar tie'
    for s in (-1,1):
        m.pipe('Cord',[edge(a*s,.159,.041) for a in arc(.072,pi,62)],.0058,7)
        a=edge(.102*s,.112,.056)
        b=frame((s*.016,.126,.165))
        m.rod('Madder',a,b,.007,9)
        m.rod('Madder',b,frame((0.,.098,.177)),.006,9)
        m.pipe('Madder',[frame((s*(.028+.033*sin(t)),.104+.013*cos(t),.187+.011*sin(t))) for t in arc(0,tau,22)],.0035,6)
        m.pipe('Madder',[frame((s*(.014+.015*sin(t)),.105-t*(.074+.017*s),.184+.014*t)) for t in arc(0,1.,8)],.0047,6)
    jewel=frame((0.,.102,.191))
    m.melon('Jade',jewel,.014,.009,.014,14,8)
    m.ring('Brass',jewel,.014,.0028,19,Y)
    return m
def festival_beacon():
    # A counterweighted timber arm points towards the water (-X).
    m=Kit('SouthChime')
    m.part='Mooring stanchion'
    m.post('Timber',0.,0.,.489,2.998,.069,12,.046)
    for z in (.61,.795,.934,2.382,2.596,3.076,3.245,3.421):
        m.post('Brass' if z>1. else 'Cord',0.,0.,z,.054,.077,12)
    m.beam('Timber',(-1.018,0.,3.318),(.297,0.,3.115),.111,.15)
    m.beam('OldLacquer',(-.024,0.,2.541),(-.533,0.,3.215),.094,.128)
    m.beam('Brass',(-.939,0.,3.268),(-.985,0.,3.381),.141,.044)
    m.lathe('Brass',(0.,0.,3.48),[(0.,.045),(.083,.083),(.141,.031),(.223,.014)],11)
    for p in range(7):
        m.post('ReedOil',0.,0.,1.349+.021*p,.026,.073,12)
    m.part='Mandarin and duck'
    lamp(m,-.805,0.,2.782,.725,'HoneySilk',False,.271)
    lamp(m,.217,0.,2.842,.437,'FlameSilk',True,.194)
    for s in (-1,1):
        for h,r in [(0.,.157),(.026,.122),(.053,.084)]:
            m.ring('Madder' if h else 'Brass',(-.805,s*.178,2.782),r,.0055,28,Y)
        m.ring('Brass',(-.805,s*.18,2.782),.041,.0084,18,Y)
        m.melon('DeepCeladon',(-.805,s*.189,2.782),.034,.013,.034,12,7)
        long=V((.173,s*.076,3.12))
        m.pipe('GoldCord',[long,long+V((0.,s*.049,-.154)),V((.162,s*.124,2.477))],.006,5)
        m.lathe('Burnished',(.162,s*.124,2.477),[(-.11,.065),(-.069,.041),(-.01,.037),(.006,.012)],12)
        m.melon('GoldCord',(.162,s*.124,2.337),.018,.018,.022,9,5)
    return m
def author():
    return [cape(),festival_beacon()]
