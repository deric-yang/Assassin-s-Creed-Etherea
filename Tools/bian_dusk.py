"""The west well. Feet, ramps and lantern stations use shadow_lane's section.
Stone arrises sit either side of the slope. A returning runner never
collides with a sculpted nosing or an invisible gap in the turning landings.
"""
from bian_mesh import *
from bian_roofs import roof,brackets
from bian_precincts import plaque
from bian_revet import bond,ashlar,block,grass
from bian_woodland import leaf,ray
from shadow_lane import W,L,N,A,B,BED,paths
from math import ceil,degrees

def set_pivot(m,anchor):
    x,y,z=anchor
    m.v=[(a-x,b+y,c-z) for a,b,c in m.v]
    return m

def drape(m,p,q,hang,width,tint='MountedMadder',turn=0.,fold=0.):
    # A weighted catenary, with a wide facing and a narrow rolled edge.
    a=V(p);b=V(q);d=(b-a).normalized();n=d.cross(Z).normalized()
    def hem(t,u):
        f=4*t*(1.-t)
        warp=.67+.27*cos(t*5.17+turn)+.23*sin(14.13*t)
        h=hang*f*(.94+.06*sin(5.1*t+turn))
        v=width*(.57+.47*f)*u
        return a.lerp(b,t)+n*(f*fold+v*(.18+.13*sin(t*5.31))+.048*sin(t*19+turn+u*13.)*warp)-Z*(h+v)
    length=(a-b).length
    r=list(arc(0,1,max(14,int(5.44*length))))
    m.patch(tint,[[hem(t,u) for u in arc(0,1,6)]for t in r],True)
    for s in (.04,.93):
        m.pipe('GoldCord',[hem(t,s) for t in r],.012,5)
    for e in (a,b):
        m.rod('GoldCord',e-Z*width*.63,e+Z*.04,.062,7)
        for i in (-1,1):
            m.pipe(tint,[e-Z*.031,e+n*i*.103-Z*.48,e+n*i*.083-Z*(.86+.09*i)],[.041,.089,.061],6,X)

def hanging(m,x,y,z,h=.51,color='ReedFlame'):
    m.rod('Iron',(x,y,z),(x,y,z-.14),.012,6)
    for i in range(3):
        k=h*(1.-.053*i);v=z-.134-i*h*.736
        m.ring('Burnished',(x,y,v),.055,.009,9,X)
        m.lathe(color,(x,y,v),[(a*k,b*k)for a,b in [(-.65,.137),(-.556,.241),(-.409,.312),(-.225,.31),(-.052,.192),(0,.128)]],12)
        for a in [-.667,-.033]:m.post('Brass',x,y,v+a*k,.027,.162*k,10)
        for a in [-.536,-.482,-.17,-.111]:m.ring('Vermilion',(x,y,v+a*k),.253*k,.009,12)
    m.box('GoldCord',(x,y,v-k*.78),(.064,.066,.158))
    for i in range(5):
        base=V((x+.021*cos(1.26*i),y+.019*sin(1.26*i),v-k*.8))
        m.rod('MountedMadder',base,base+ray(i*1.26)*.067-Z*k*(.74+.22*sin(i)),.022,5,.009)

def gate():
    m=Kit('DuskBorrow')
    m.box('Charred',(0,0,3.78),(.841,5.27,.333))
    m.box('Vermilion',(.012,0,3.23),(.217,4.884,.198))
    for s in (-1,1):
        y=s*1.828
        m.part='Posts'
        block(m,'KilnMoss',(0,y,.18),.67,.691,.521,.047)
        m.lathe('Stone',(0,y,0),[(.171,.341),(.254,.332),(.284,.297),(.324,.288),(.38,.32),(.483,.241)],16)
        m.post('Vermilion',0,y,.345,3.37,.198,16,.183)
        for z in [.604,2.513,3.114]:
            m.post('Iron',0,y,z-.037,.085,.209,16)
            m.ring('Burnished',(0,y,z+.048),.207,.013,16)
            for t in arc(0,tau,9)[:-1]:
                m.melon('Brass',(.206*cos(t),y+.206*sin(t),z),.017,.017,.017,6,4)
        for j in range(6):
            m.ring('Cord',(0,y,.91+.051*j),.213,.032,14)
        m.box('Timber',(0,y,3.73),(2.047,.156,.22))
        for a in (-1,1):brackets(m,0,y,3.217,a,.946,True)
        for h in (2.59,3.26):
            m.beam('Charred',(.138,y,h),(.733,y,3.38),.112)
        m.beam('Vermilion',(.109,y,3.337),(.981,y,3.337),.109)
        for z in [3.36,3.62]:
            m.box('Burnished',(.18,s*.96,z),(.068,1.54,.046))
        for j in range(10):
            m.box('Vermilion',(.136,(.29+.142*j)*s,3.467),(.087,.071,.25))
        m.box('Oak',(0,y,1.717),(.218,.122,2.511))
        plaque(m,'借一面' if s<0 else '忘一名',(.184,y,1.805),0,.318,'HempPaper','Sealed',True)
        m.rod('Iron',(-.081,y,3.39),(-.521,y,3.39),.053)
        for i in range(7):m.ring('Iron',(-.511,y,3.319-i*.092),.071,.013,9,X if i%2 else Y)
        m.ring('Brass',(-.511,y,2.517),.198,.03,14,Y)
    m.part='Keystone'
    plaque(m,'鬼市',(.294,0,3.503),0,.522,'GoldCord','Ink')
    drape(m,(.668,-1.89,3.413),(.67,1.89,3.413),.448,.216,turn=1.9)
    for i in range(14):
        m.beam('Timber',(-1.16,(i-6.5)*.367,3.92),(1.16,(i-6.5)*.367,3.92),.112,.111)
    roof(m,4.064,5.711,2.974,1.054,.273,rich=True)
    return m

def straight(m,a,b,top,thick,width=.41):
    a,b=V(a),V(b)
    n=max(2,int((a-b).length/.88))
    f=b-a
    a.z=top
    for i in range(n):
        k=a+f*((i+.5)/n)
        block(m,'Gritstone' if i%4 else 'Stone',k,width,f.length/n-.006,thick,.024,atan2(f.y,f.x)+pi/2)
    m.beam('Brick',a-Z*thick*.79,b-Z*thick*.79,width*.93,.072)

def railing(m,start,end,out=1,n=6,rope=False):
    a,b=V(start),V(end)
    d=(b-a).normalized()
    s=Z.cross(d).normalized()*out
    f=atan2(d.y,d.x)
    for i in range(n+1):
        mid=a.lerp(b,i/n)
        if rope:
            m.rod('Timber',mid-Z*.136,mid+Z*1.07,.061,8,.073)
            for j in range(6):
                m.ring('Cord',mid+Z*(.84+.026*j),.073,.017,9)
        else:
            block(m,'Stone',mid+Z*.215,.258,.253,.381,.02,f)
            m.box('Vermilion',mid+Z*.497,(.159,.161,.986),degrees(f))
            m.box('Charred',mid+Z*.915,(.208,.202,.096),degrees(f))
            m.lathe('Burnished',mid,[(.954,.092),(.992,.078),(1.039,.094),(1.12,.009)],8)
        if i<n:
            tip=a.lerp(b,(i+1)/n)
            if rope:
                for z in (.415,.892):
                    m.pipe('Cord',[mid.lerp(tip,x)+Z*(z-.373*x*(1.-x)) for x in arc(0,1,8)],.028,6)
            else:
                for h in (.181,.808,.871):
                    m.beam('Charred' if h==.871 else 'Vermilion',mid+Z*h,tip+Z*h,.124 if h>.85 else .087,.071)
                for h in (.279,.715):
                    m.beam('Oak',mid+Z*h,tip+Z*h,.052)
                for j in range(7):
                    p=mid.lerp(tip,(j+.5)/7)
                    m.box('Vermilion',p+Z*.476,(.05,.049,.58),degrees(f))

def flagging(m,x0,x1,y0,y1,top,dx=1.,dy=.69):
    m.box('Brick',((x0+x1)*.5,(y0+y1)*.5,top-.193),(x1-x0,y1-y0,.275))
    k=max(1,int((y1-y0)/dy+.51))
    for j in range(k):
        for l,r in bond(m,x0,x1,max(2,round((x1-x0)/dx)),.359*(j%2),.15):
            z=top+m.rng.uniform(-.015,.003)
            block(m,m.rng.choice(['Rill','Gritstone','RiverFlag']),(.5*(l+r),y0+(j+.5)/k*(y1-y0),z),
                  r-l-.009,(y1-y0)/k-.009,.148,.017)

def flight(m,start,end,num,span):
    u=m.rng.uniform
    a,b=V(start),V(end)
    d=(b-a);d.z=0.
    run=d.length/num
    rise=abs(b.z-a.z)/num
    d.normalize();s=Z.cross(d)
    turn=atan2(d.y,d.x)
    soil=['Rill','Gritstone','RiverFlag','KilnMoss','Grey','Rill']
    for j in range(num):
        o=a.lerp(b,(j+.5)/num)
        m.box('Brick',o-Z*(rise+.14),(run+.016,span+.007,.434),degrees(turn))
        for p,q in bond(m,-span*.5+.31,span*.5-.31,4,.408*(j%2),.094):
            t=m.rng.choice(soil)
            block(m,t,o+s*((p+q)*.5)+Z*u(-.009,.024),run-.004,q-p-.007,rise+.116,.021,turn)
        for sign in (-1,1):
            root=o+sign*s*(span*.5-.15)
            block(m,'Stone',root+Z*.112,run-.005,.312,rise+.223,.019,turn)
            if j%4==1:
                p=root+d*u(-.144,.161)-s*sign*u(.028,.182)
                grass(m,p,u(.092,.211),6)
    for sign in (-1,1):
        offset=s*((span*.5-.43)*sign)
        railing(m,a+offset,b+offset,sign,max(2,round(num/7)),True)

def lining(m,a,b,h1,h2,depth=1.):
    """Fluted, fractured rock wall from a to b. The visible side is to
    the right in world plan. Corners deliberately bite into each other."""
    u=m.rng.uniform
    a=V(a);b=V(b)
    e=V((b.x-a.x,b.y-a.y,0))
    face=Z.cross(e).normalized()
    n=max(6,int(e.length*1.98))
    k=max(5,int(max(h1,h2)/.724))
    rows=[]
    for j in range(k+1):
        t=j/k
        row=[]
        for i in range(n+1):
            v=i/n
            p=a.lerp(b,v)
            h=(1.-v)*h1+v*h2
            w=.123*sin(i*.61+j*.443)+.154*sin(i*2.31+j*.232)+.143*sin(v*19+3*t)+u(-.107,.123)
            row.append(p+Z*(t*h+(u(-.23,.215) if 0<j<k else 0.))+face*depth*w)
        rows.append(row)
    m.patch('CliffBand',rows,False,True)
    # Embedded oblique rock ribs share the cliff material, with a separate
    # channel for damp crevices. Preserve a 3.75 m clear escape envelope.
    for i in range(ceil(e.length*.973)):
        t=u(.01,.989)
        h=(1.-t)*h1+t*h2
        origin=a.lerp(b,t)+Z*u(-.21,.733)*h-face*u(.146,.49)
        r=u(.44,1.08)*depth
        size=u(1.093,2.63)
        rings=[]
        seed=u(0,6.28)
        for dz,f,g in [(-.24,.61,.5),(.12,.91,1.),(.72,1.,.78),(1.,.74,.54),(1.21,.31,.19)]:
            rings.append([origin+Z*(size*(dz+.058*sin(v*3)))+e.normalized()*(.713*dz+r*f*cos(v))+
                          face*(r*g*.49*sin(v)+.061*sin(4*v+dz)) for v in arc(seed,seed+tau,7)[:-1]])
        m.profile('MossySpur' if i%5==0 else 'CliffBand',rings,True)
    return m

def chase():
    m=Kit('DuskSteps')
    m.part='Brick and wet stone'
    for args in paths:flight(m,*args)
    flagging(m,-174.43,-168.97,-20.24,-14.79,A)
    flagging(m,-205.62,-199.50,-20.23,-14.345,B)
    for x in (-174.398,-169.01):
        straight(m,(x,-20.34,0),(x,4.29,0),.173,.33)
        railing(m,(x,-20.2,.138),(x,4.2,.138),1,11)
    straight(m,(-174.54,-20.23,0),(-168.793,-20.23,0),.173,.33)
    railing(m,(-174.39,-20.23,.132),(-168.99,-20.23,.132),1,3)
    # A shallow sloping arch begins past the gate, disappearing into
    # the well. The overland garden remains intact above the turning stair.
    return set_pivot(m,(W,0,0))

def channel():
    m=Kit('DuskChute')
    m.part='Limestone'
    lining(m,(-174.335,4.34,-.51),(-174.335,-14.98,A-.58),.54,11.08,.83)
    lining(m,(-169.068,-14.816,A-.53),(-169.068,4.34,-.51),11.04,.54,.86)
    lining(m,(-169.068,-20.44,A-.66),(-169.068,-14.51,A-.52),11.24,11.09,.842)
    lining(m,(-174.51,-20.24,A-.62),(-168.87,-20.24,A-.62),11.16,11.16,.876)
    # Backing returns stay behind the natural ridges, closing the ends of
    # the mitres even where two independent fracture profiles pull apart.
    m.box('CliffBand',(-168.611,-8.066,-5.736),(.495,24.953,11.45))
    m.box('CliffBand',(-174.961,-5.254,-5.763),(.549,19.762,11.49))
    m.box('CliffBand',(W,-20.471,-5.735),(5.946,.373,11.47))
    for y in (-20.673,-14.365):
        m.beam('CliffBand',(-174.076,y,A+2.33),(-199.663,y,B+2.33),.588,11.7)
    m.box('CliffBand',(-202.723,-20.565,-17.313),(6.839,.482,13.992))
    m.box('CliffBand',(-205.862,-13.052,-18.893),(.419,14.842,14.132))
    m.box('CliffBand',(-199.217,-10.666,-18.95),(.314,9.826,14.271))
    # Weathered apron hides the squared-off edge of the roof over the well.
    for i in range(17):
        t=i/16
        x=-174.39+5.423*t
        m.box('Gritstone',(x,-10.11,.136),(.33,.619,.37))
        if i%2:
            m.box('Charred',(x,-10.056,-.316),(.245,1.12,.226))
            m.rod('Burnished',(x,-9.59,-.32),(x,-9.472,-.32),.07,8)
    railing(m,(-174.39,-10.112,.262),(-168.99,-10.112,.262),1,3)
    # Wind-blown roots bend from the lip into the well.
    u=m.rng.uniform
    for i in range(34):
        c=V((u(-174.48,-168.96),-9.673,-.158))
        points=[]
        v=u(1.,4.21) if abs(c.x-W)>1.53 else u(.38,1.37)
        for j in range(10):
            f=j/9.
            a=f*4.78+i*.936
            points.append(c+X*(.12*sin(a)+.127*sin(a*1.98))+Y*(.18*sin(a+1.257)+.219)-Z*(v*f))
        m.pipe('Bark',points,[.032-.0029*j for j in range(10)],6,X)
        for j in range(2,10):
            q=points[j]
            s=1 if j%2 else -1
            m.rod('Laurel',q,q+X*s*.116-Z*.132,.018,5,.0021)
            m.melon('Willow' if j%3 else 'Laurel',q+X*s*.13-Z*.124,.064,.031,.113,6,4)
    drape(m,(-174.18,-9.415,-.127),(-169.23,-9.415,-.127),.766,.291,fold=.183)
    for x in (-173.58,-169.83):hanging(m,x,-9.243,-.319,.635,'FlameSilk')
    # Ceiling sections and apron extend above the shoulder to hide even
    # the 3-D seam where the exposure changes at the first blind turn.
    m.box('CliffBand',(W,-15.15,-.019),(5.81,10.47,.48))
    for y in (-19.78,-17.,-14.37,-11.343):
        m.beam('Charred',(-174.85,y,-.379),(-168.79,y,-.379),.309,.382)
    # Tunnel border winds clockwise, facing into the excavated space.
    lining(m,(-174.07,-14.866,A-.52),(-199.72,-14.866,B-.526),8.3,12.26,.91)
    lining(m,(-205.74,-20.16,B-3.52),(-174.05,-20.16,A-.71),15.76,9.54,.924)
    lining(m,(-205.47,-5.82,BED-.63),(-205.47,-20.26,B-.53),14.4,12.15,1.09)
    lining(m,(-199.66,-14.88,B-.4),(-199.66,-5.98,BED-.63),12.17,14.55,1.)
    m.beam('CliffBand',(-174.25,L,-4.3),(-201.27,L,-12.16),6.51,.594)
    m.box('CliffBand',(-202.64,-12.99,-12.058),(7.072,15.43,.697))
    for i in range(7):
        x=-175.739-i*3.754
        z=A-(x+174.42)*((B-A)/25.08)
        h=5.04+.463*i
        for s in (-1,1):
            o=V((x,L+2.396*s,z-.343))
            m.post('Timber',o.x,o.y,o.z,h,.12,10)
            m.beam('Timber',o+Z*(h-1.567),o+Z*(h-.34)-Y*s*1.036,.13)
            for j in range(5):m.ring('Cord',o+Z*(h-1.531+.041*j),.132,.026,11)
        m.beam('Charred',(x,L-2.853,z+h-.416),(x,L+2.853,z+h-.416),.261,.193)
        if i in (0,3,6):
            drape(m,(x,L+2.48,z+h-.261),(x,L-2.42,z+h-.261),.84,.375,turn=i,fold=.259)
    return set_pivot(m,(W,0,0))

def author():
    for f in (gate,chase,channel):yield f()
