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
    # Z zero sits 1.081 m below the upper pavement. Lift the canopy and
    # its complete joints, leaving the steps, feet and plaque proportions.
    lift=.872
    m.box('Charred',(0,0,3.78+lift),(.841,5.27,.333))
    m.box('Vermilion',(.012,0,3.23+lift),(.217,4.884,.198))
    for s in (-1,1):
        y=s*1.828
        m.part='Posts'
        block(m,'KilnMoss',(0,y,.18),.67,.691,.521,.047)
        m.lathe('Stone',(0,y,0),[(.171,.341),(.254,.332),(.284,.297),(.324,.288),(.38,.32),(.483,.241)],16)
        m.post('Vermilion',0,y,.345,3.37+lift,.198,16,.183)
        for z in [.604,1.311,2.513+lift,3.114+lift]:
            m.post('Iron',0,y,z-.037,.085,.209,16)
            m.ring('Burnished',(0,y,z+.048),.207,.013,16)
            for t in arc(0,tau,9)[:-1]:
                m.melon('Brass',(.206*cos(t),y+.206*sin(t),z),.017,.017,.017,6,4)
        for j in range(6):
            m.ring('Cord',(0,y,.91+.051*j),.213,.032,14)
        m.box('Timber',(0,y,3.73+lift),(2.047,.156,.22))
        for a in (-1,1):brackets(m,0,y,3.217+lift,a,.946,True)
        for h in (2.59,3.26):
            m.beam('Charred',(.138,y,h+lift),(.733,y,3.38+lift),.112)
        m.beam('Vermilion',(.109,y,3.337+lift),(.981,y,3.337+lift),.109)
        for z in [3.36,3.62]:
            m.box('Burnished',(.18,s*.96,z+lift),(.068,1.54,.046))
        for j in range(10):
            m.box('Vermilion',(.136,(.29+.142*j)*s,3.467+lift),(.087,.071,.25))
        m.box('Oak',(0,y,1.717+lift*.5),(.218,.122,2.511+lift))
        plaque(m,'借一面' if s<0 else '忘一名',(.195,y,2.426),0,.362,'HempPaper','Sealed',True)
        m.rod('Iron',(-.081,y,3.39+lift),(-.521,y,3.39+lift),.053)
        for i in range(8):m.ring('Iron',(-.511,y,3.319+lift-i*.092),.071,.013,9,X if i%2 else Y)
        m.ring('Brass',(-.511,y,2.425+lift),.198,.03,14,Y)
        # Link the oil lantern to the projecting end of its joist.
        m.rod('Iron',(.914,y,3.32+lift),(.914,y,4.037),.022,7)
        for h in [4.071,4.124]:m.ring('Brass',(.914,y,h),.032,.009,8)
    m.part='Keystone'
    plaque(m,'鬼市',(.294,0,3.503+lift),0,.522,'GoldCord','Ink')
    drape(m,(.668,-1.89,3.413+lift),(.67,1.89,3.413+lift),.448,.216,turn=1.9)
    for i in range(14):
        m.beam('Timber',(-1.16,(i-6.5)*.367,3.92+lift),(1.16,(i-6.5)*.367,3.92+lift),.112,.111)
    roof(m,4.064+lift,5.711,2.974,1.054,.273,rich=True)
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

def railing(m,start,end,out=1,n=6,rope=False,without_posts=False,omit_end=False):
    a,b=V(start),V(end)
    d=(b-a).normalized()
    s=Z.cross(d).normalized()*out
    f=atan2(d.y,d.x)
    for i in range(n+1):
        mid=a.lerp(b,i/n)
        if (without_posts and i in (0,n)) or (omit_end and i==n):
            pass  # tenon into the standing post on the through rail
        elif rope:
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
        # Beyond the bridge the coping meets a solid outcrop, so the
        # last freestanding post ends at the bridge on the rock side.
        dx=1 if x<W else -1
        a=x+.154*dx
        railing(m,(a,-10.111,.138),(a,3.712,.138),1,7)
        if dx<0:
            railing(m,(a,-11.683,.138),(a,-10.111,.138),1,1,omit_end=True)
        # Continuous plinth tucked under the post feet.
        t=-10.482 if dx>0 else -11.908
        m.beam('Brick',(a,t,-.01),(a,3.95,-.01),.228,.271)
    straight(m,(-174.54,-20.23,0),(-168.793,-20.23,0),.173,.33)
    # The rear cap is set into the hillside above the elbow.
    # A shallow sloping arch begins past the gate, disappearing into
    # the well. The overland garden remains intact above the turning stair.
    return set_pivot(m,(W,0,0))

def channel():
    m=Kit('DuskChute')
    m.part='Limestone'
    lining(m,(-174.335,4.34,-.51),(-174.335,-14.98,A-.58),.54,11.08,.83)
    lining(m,(-169.068,-14.816,A-.53),(-169.068,4.34,-.51),11.04,.54,.86)
    # At the open mouth the limestone lies under the rail, not in front
    # of the stairs. Roll the embedded spurs back below the coping where
    # the first course meets daylight. Kit vertices are mirrored on Y.
    def curb(x,my,z):
        if z<=-.23 or my>10.:return (x,my,z)
        t=min(1.,(10.-my)/4.)
        return (x,my,z-(z+.23)*.904*t*t*(3.-2.*t))
    m.v=[curb(*p) for p in m.v]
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
    railing(m,(-174.244,-10.111,.138),(-169.164,-10.111,.138),1,3,without_posts=True)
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

def keepers():
    # The last half-metre of pavement at either rail. Outboard mats and
    # bases meet the ground even to the west, where the turf starts to rise.
    m=Kit('DuskSill')
    m.part='Dressed corners'
    u=m.rng.uniform
    for side in (-1,1):
        o=V((side*2.73,4.307,0))
        block(m,'Stone',o+Z*.069,.959,.983,.317,.038)
        for key,z,w,d,h in [('KilnMoss',.091,.996,1.017,.124),('Stone',.186,.86,.89,.087),
                              ('Gritstone',.337,.793,.803,.241),('Brick',.469,.87,.89,.058),
                              ('Stone',.524,.97,.974,.096)]:
            block(m,key,o+Z*(z+.5*h),w,d,h+.008,.014)
        # Bronze rosette and tether through the front mortise.
        p=o+V((0,.409,.333))
        m.rod('Iron',p-Y*.024,p+Y*.032,.103,12)
        m.rod('Burnished',p+Y*.019,p+Y*.049,.076,12)
        m.ring('Brass',p+Y*.055-Z*.046,.068,.015,12,Y)
        for i in [-1,1]:
            m.melon('Brass',p+X*.297*i,.021,.021,.021,6,4)
        for i in range(11):
            p=o+X*side*u(.295,.461)+Y*(.433-.067*i)
            grass(m,p,.16+u(.01,.14),7)
        for i in range(9):
            c=o+V((side*u(.51,.558),u(-.469,.285),.014))
            m.melon('Gritstone',c,.084,.072,u(.027,.081),7,4)
    return m

def rim(m, line, face, wet=False):
    """Dress the exposed *side* of the two existing terrain cuts. Station
    heights are the higher lip of Headwaters and OrchardRidge. A return
    bends under the uphill side so there is no open back at a low angle.
    The path still has the same walls, rail and sky opening.
    """
    from bian_woodland import crown
    u=m.rng.uniform
    tangent=Z.cross(face)
    points=[]
    for p,q in zip(line,line[1:]):
        a,b=V(p),V(q)
        count=max(1,ceil(abs((b-a).dot(tangent))/.33))
        for i in range(count):
            points.append(a.lerp(b,i/count))
    points.append(V(line[-1]))
    # Cut face at d=0, lip of existing coping at d=.36. A low wet
    # seam and two irregular beds, slanting gently away from the cut.
    bands=[]
    for j,(t,d) in enumerate([(-1.,.145),(.0,.186),(.217,.183),(.289,.09),
                                (.52,.157),(.71,.139),(.95,.117),(1.,.041),
                                (1.,-.213),(.851,-.644),(-1.,-.627)]):
        row=[]
        for i,p in enumerate(points):
            depth=d+.027*sin(i*.78+j*.5)+.037*sin(i*.373-j*.291)+u(-.044,.05)
            h=-.255 if t<0 else .109+t*(p.z+.124)
            if t>=0:
                h+=min(.264,p.z*.093)*(.55*sin(i*.6+j*.91)+u(-.32,.32))
            row.append(V((p.x,p.y,h))+face*depth)
        bands.append(row)
    m.patch('CliffBand',bands)
    m.face('CliffBand',m.ids([r[0] for r in reversed(bands)]))
    m.face('CliffBand',m.ids([r[-1] for r in bands]))
    for i in range(2,len(points)-1,2):
        # Clefts, mossed ledges and broken ribs. Stay behind the rail.
        p=points[i]
        g=u(.167,.61)
        h=max(.107,min(1.67,p.z*.66))
        o=V((p.x,p.y,.035+p.z*u(.091,.38)))+face*.067
        key='MossySpur' if i%6==0 or wet else 'CliffBand'
        off=u(.12,.59)
        rings=[]
        for t,f in [(-.36,.251),(-.093,.787),(.263,1.),(.93,.824),(1.018,.598)]:
            pts=[]
            for v in arc(off,off+tau,8)[:-1]:
                pts.append(o+tangent*(cos(v)*g*f+.163*t)-face*(sin(v)*.212*f+u(-.037,.037))+
                           Z*(h*(t+.096*cos(v))))
            rings.append(pts)
        m.profile(key,rings)
        if i%4==0 or p.z<1.1:
            a=bands[7][i]-Z*.056
            grass(m,a,u(.134,.42),12)
            if i%8 or wet:
                crown(m,512+i,a,u(.341,.683),'ElmSpray',6,False)
        if p.z<.85 or i%4:continue
        # Ivy caught behind a flake of rock. No per-frame leaf actors.
        c=bands[6][i]-Z*.031
        length=u(.312,.851)*min(p.z,2.361)
        vine=[c]
        for j in range(1,10):
            s=j*.111
            a=c+face*min(.221,.85*s)-Z*s*length+tangent*.112*sin(j*.71)
            vine.append(a)
            leaf(m,'ElmSpray',a,face*.053-Z*.216+tangent*.138*(-1)**j,u(-1.,1.),.106)
        m.pipe('Bark',vine,.012,4,face)


def knotted_tree(m):
    """A wind-trained pine growing out of the revetment over the closed
    return. The lower bough carries strips from the vanished names.
    """
    from bian_woodland import crown
    u=m.rng.uniform
    trunk=[V(p) for p in [(-3.66,-14.61,1.72),(-3.038,-14.426,2.136),
           (-2.524,-14.2,2.682),(-2.113,-14.1,3.683),(-1.627,-14.189,4.02),
           (-1.026,-14.191,4.79),(-1.174,-14.196,5.14),(-.533,-14.16,5.42),
           (-.376,-14.18,5.931),(-.562,-13.93,6.276)]]
    # The long branch must clear a returning third-person camera on the
    # cap. Stagger the lift at the root to keep it inside the cut.
    trunk=[p+Z*min(1.421,i*.438) for i,p in enumerate(trunk)]
    m.pipe('Bark',trunk,[.514,.384,.316,.249,.243,.202,.161,.138,.094,.064],10,Y)
    for i in range(7):
        a=trunk[2]+Y*u(-.198,.216)-Z*u(.01,.178)
        p=[a]
        side=(-1)**i
        for j in range(1,6):
            p.append(a-X*(j*.128+.105*sin(j*1.267))+
                     Y*(j*side*(.192+.058*i)+.095*sin(j*1.13))-Z*(j*(.255+.046*i)))
        m.pipe('Bark',p,[.113,.095,.063,.048,.028,.011],7)
    # Branches taken from actual bends; each terminal spray rests on
    # several secondary twigs rather than a single round clump.
    for j,(k,dx,dy,dz,size) in enumerate([(3,2.904,.543,-.379,.826),(3,.618,-2.42,-.26,.895),
             (4,.47,2.594,.118,.892),(5,2.268,-.83,-.427,1.104),
             (6,-1.83,.37,.31,.896),(7,1.752,1.744,.057,1.074),
             (8,-1.892,-1.157,.259,1.089),(9,.823,0.,.277,1.263)]):
        a=trunk[k]
        b=a+V((dx,dy,dz))
        d=Z.cross(b-a).normalized()
        span=[a]
        for i in range(1,7):
            t=i/6
            span.append(a.lerp(b,t)+d*.118*sin(t*8)+Z*(.126*sin(t*6+j)-.226*sin(t*pi)))
        m.pipe('Bark',span,[.121,.101,.077,.069,.056,.033,.014],8)
        for i in (2,3,4,5,6):
            p=span[i]
            q=p+V((.113,.087,.127))+d*u(.32,.709)*(-1)**i
            m.pipe('Bark',[p,p.lerp(q,.47)-Z*.082,q],[.032,.023,.011],5)
            crown(m,j*11+i,q,size*u(.591,.933),'FirSpray',8,True,True)
        if j not in (0,1,2,5):continue
        for i in ((2,3,5) if j==0 else (4,)):
            p=span[i]
            axis=(span[i+1]-span[i-1]).normalized()
            m.ring('MountedMadder',p,.103,.038,10,axis)
            for s in (-1,1):
                h=u(.391,.827)
                path=[p+Y*s*.035+X*(.123*t*s+.048*sin(t*7))+Y*(.063*sin(t*5))-Z*(t*h)
                      for t in arc(0.,1.,7)]
                m.pipe('MountedMadder',path,[.022,.029,.033,.046,.034,.039,.032,.023],5,X)
                if s>0:
                    m.ring('Burnished',path[-1]-Z*.018,.05,.011,10,Y)


def woodland_bed(m):
    """A low gravel spine with moss to either side of the wash stones.
    Use the existing cutout material for the fronds. Large bulk grass
    blades close to this view can read as up-ended flags.
    """
    from bian_woodland import crown
    u=m.rng.uniform
    m.part='Moss verge'
    m.box('MossySpur',(0,-14.254,.197),(4.86,7.526,.057))
    def rosette(a,size,k):
        for i in range(k):
            d=ray(2.4*i+u(-.26,.23))
            leaf(m,'ElmSpray',a+d*.026,d*u(.51,1.21)*size+Z*size*u(.193,1.13),u(-.919,1.237),.483*size)
    for j in range(9):
        r=-17.412+j*.79
        x=.256*sin(j*.847)
        block(m,'Gritstone' if j%3 else 'Stone',(x,r,.263+u(-.009,.011)),u(1.076,1.484),u(.641,.788),.123,.038,u(-.067,.086))
        for s in (-1,1):
            a=V((x+s*u(.678,.826),r+u(-.327,.327),.211))
            rosette(a,u(.097,.193),7)
            for i in range(5):
                k=u(.031,.091)
                o=V((x+s*u(.756,1.062),r+u(-.323,.327),.216))
                m.melon('Gritstone',o,k,k*.713,k*.591,6,3)
            for i in range(2):
                o=V((s*u(1.781,2.337),r+u(-.387,.389),.221))
                width=u(.201,.459)
                m.melon('MossySpur',o,width,width*.862,u(.107,.346),8,4)
                crown(m,370+29*j+11*s+i,o+Z*.096,u(.341,.673),'ElmSpray',7)
                rosette(o-X*s*(width*.97)-Y*.141,u(.164,.367),12)
                # Copper-brown leaves lie flat beside the path.
                for k in range(6):
                    p=V((s*u(1.071,1.649),r+u(-.327,.376),.232+u(0,.005)))
                    d=ray(u(0,tau))*u(.046,.081)
                    b=Z.cross(d)*u(.32,.57)
                    m.face('Vermilion' if i else 'Bark',m.ids([p-d,p-b,p+d+Z*.013,p+b]))


def niche(m):
    """A small open-air votive recess opposite the toll, on top of the
    tunnel. The rail across the light well is the foremost garden edge.
    """
    u=m.rng.uniform
    m.part='Votive niche'
    y=-18.958
    for z,w,d,h,stone in [(.348,2.753,1.942,.217,'KilnMoss'),(.445,2.373,1.622,.149,'Stone'),
                           (.812,1.95,1.264,.411,'Gritstone'),(.926,2.336,1.653,.136,'Stone')]:
        block(m,stone,(0,y,z),w,d,h,.023)
    # The fox hangs from a bronze pin. A dark tablet behind the mask
    # leaves a clear edge to its chin and both ears against the high rock.
    m.box('Charred',(0,y-.21,1.618),(1.893,.316,1.443))
    m.box('MountedMadder',(0,y-.042,1.517),(.629,.043,1.217))
    m.rod('Burnished',(0,y-.046,1.722),(0,y+.23,1.722),.033,8)
    for s in (-1,1):
        x=s*.849
        block(m,'Gritstone',(x,y+.222,1.111),.399,.398,.21,.022)
        m.post('Vermilion',x,y+.222,1.088,1.138,.108,12,.093)
        for z in (1.148,2.07):
            m.post('Burnished',x,y+.222,z-.033,.068,.116,12)
        for i in range(4):
            a=(i+1)*s*.184
            m.box('Timber',(a,y,1.56),(.037,.044,1.318))
        x=s*.602
        for i in range(3):
            h=.173+i*.062
            p=V((x-.083*s*i,y+.623+.065*sin(i*7),.921))
            m.post('WickRed',p.x,p.y,p.z,h,.034,8)
            m.melon('OilTip',p+Z*(h+.038),.022,.024,.049,6,4)
        # Bundles of unclaimed names hang under the eaves.
        for i in range(6):
            a=s*(.981+i*.081)
            o=V((a,y+.25,2.263))
            k=u(.196,.623)
            m.rod('Cord',o-Z*k,o,.007,4)
            m.box('HempPaper' if i%4 else 'MountedMadder',o-Z*(k+.089),(.076,.029,.231),u(-31,31))
            m.rod('MountedMadder',o-Z*(k+.297),o-Z*(k+.186),.011,5,.019)
    m.box('Elm',(0,y,2.201),(2.948,.838,.136))
    block(m,'Stone',(0,y,2.359),3.112,1.446,.142,.035)
    for i in range(-12,13):
        x=i*.129
        m.pipe('Gritstone',[(x,y-.726,2.354),(x,y-.38,2.421),(x,y,2.608),
                                (x,y+.38,2.421),(x,y+.753,2.354)],.082,8)
        m.rod('Gritstone',(x,y+.699,2.352),(x,y+.771,2.352),.088,10)
    m.beam('Stone',(-1.664,y,2.661),(1.664,y,2.661),.179,.149)
    plaque(m,'还名龛',(0,y+.428,2.137),90,.223,'Burnished','Ink')
    m.lathe('Burnished',(0,y+.549,.909),[(0,.104),(.052,.076),(.105,.168),(.183,.189),
            (.194,.208),(.219,.202),(.212,.154),(.191,.122)],16)
    for i in (-1,0,1):
        a=V((i*.031,y+.569,1.092))
        m.rod('Bark',a,a+Z*.255+X*i*.041,.007,6)
    woodland_bed(m)
    for s in (-1,1):
        p=V((1.671*s,-17.876,.213))
        m.lathe('Gritstone',p,[(0,.289),(.096,.324),(.144,.28),(.198,.183),
                (.591,.132),(.666,.166),(.717,.297),(.811,.312),(.858,.251)],10)
        m.box('HoneySilk',p+Z*1.006,(.272,.29,.342))
        for side in (-1,1):
            m.box('Bark',p+Y*.149*side+Z*1.031,(.311,.021,.024))
        for sign in (-1,1):
            for side in (-1,1):
                m.box('Stone',p+Z*1.019+X*.149*sign+Y*.149*side,(.073,.073,.408))
        m.lathe('Gritstone',p,[(1.177,.239),(1.247,.379),(1.461,.123),(1.498,.103),
                (1.568,.124),(1.672,.021)],8)


def arbour():
    m=Kit('DuskArbour')
    u=m.rng.uniform
    m.part='Cut and rock garden'
    rim(m,[(-2.841,y,z) for y,z in [(-21.04,4.671),(-20.287,5.472),(-18.4,5.739),
            (-16.31,5.29),(-14.46,4.519),(-12.203,3.086),(-11.28,3.24),
            (-10.72,4.018),(-8.19,2.84),(-5.31,2.116),(-3.41,1.578),
            (-1.25,1.053),(1.6,.517),(3.23,.164),(3.9,.055)]],X)
    rim(m,[(2.841,y,z) for y,z in [(-11.6,.085),(-12.27,.179),(-12.88,.725),
            (-13.72,1.726),(-15.073,2.328),(-16.3,2.002),(-19.07,2.776),
            (-20.57,2.275),(-20.88,1.856)]],-X,True)
    rim(m,[(x,-20.37,z) for x,z in [(3.359,1.848),(2.798,2.381),(2.257,2.79),
            (.156,4.391),(-2.038,4.883),(-2.99,5.701),(-3.583,5.991)]],Y)
    # Low bed under the rendered wall. A gap at the stairhead for
    # the stone horse and the watcher on the gate side.
    m.part='Fern bed'
    for i in range(25):
        p=V((3.163,3.271-.598*i,.132))
        block(m,'KilnMoss',p,.577,.607,u(.198,.314),.027)
        for j in range(4):
            a=p+X*u(-.196,.196)+Y*u(-.241,.241)-Z*.047
            grass(m,a,u(.138,.351),16)
            for k in range(7):
                d=ray(k*2.399)
                leaf(m,'ElmSpray',a,d*u(.117,.221)+Z*u(.139,.452),u(-1.,1.),.116)
    m.part='Bent pine'
    knotted_tree(m)
    niche(m)
    return m


def author():
    for f in (gate,chase,channel,keepers,arbour):yield f()
