"""Beyond the playable ward. Timber watch galleries and a faceted reliquary above low mist."""
from bian_mesh import *
from bian_roofs import roof,brackets
from bian_goods import lamp
from bian_garden import ray
def pin(m,midpoint,radius,height):
    x,y,z=midpoint
    m.post('Glaze',x,y,z,.61*height,radius*.59,12,radius*.22)
    m.post('Brass',x,y,z+height*.37,.65*height,radius*.19,9,radius*.064)
    for j in range(7):
        k=1-j/8;h=z+(.203+j*.083)*height
        m.lathe('Glaze' if j%2 else 'Brass',(x,y,h),[(0,.391*k*radius),(.105,radius*k),(.24,.39*k*radius)],12)
    m.melon('Brass',(x,y,z+height*.806),radius*.261,radius*.261,height*.063,11,7)
    m.ring('Brass',(x,y,z+height*.892),.254*radius,.061*radius,13,X)

def octagon():
    m=Kit('SutraHall')
    m.part='Stone terrace'
    m.post('Stone',0,0,-.37,2.11,10.311,8,9.689)
    m.post('Brick',0,0,1.61,1.08,8.831,8)
    for j in range(7):
        m.part='Gallery '+str(j+1)
        r=7.21-j*.493
        z=2.68+j*5.29
        rise=5.73 if j==0 else 5.04
        m.post('Charred',0,0,z-.13,.54,r+.852,8)
        m.post('Vermilion',0,0,z+.05,rise,r-.316,8)
        for i in range(8):
            f=(i+.5)*tau/8
            dx=ray(f);dy=ray(f+pi/2)
            c=dx*(r*.924)+Z*z
            w=2*sin(pi/8)*r
            def q(x,y,t):return c+dx*x+dy*y+Z*t
            def bar(kind,x,y,t,a,b,h):
                m.beam(kind,q(x,y-b*.5,t),q(x,y+b*.5,t),a,h)
            bar('Charred',0.,0,2.226,.19,w-.088,4.023)
            bar('Charred',.749,0,.426,.231,w+.676,.18)
            bar('Vermilion',.793,0,1.112,.139,w+.702,.146)
            for y in arc(-w*.5,w*.5,8):
                m.post('Vermilion',*q(.744,y*1.138,.326),.759,.057,5)
            for h in [-.309,.0,3.612,3.923]:bar('Vermilion',.16,0,h,.379,w+.247,.163)
            for side in [-1,1]:
                bar('Lime',.13,side*w*.341,1.903,.168,w*.267,2.891)
                bar('Paper' if (j*13+i*7)%5==0 else 'Haze',.119,side*w*.129,2.013,.12,w*.206,2.406)
                for k in range(6):
                    bar('Charred',.241,side*w*(.031+.039*k),2.017,.08,.052,2.608)
            for t in [-.5,-.241,.0,.241]:
                y=t*w
                m.post('Vermilion',*q(.208,y,.146),3.661,.114 if t else .073,8)
                bar('Jade',.237,y,3.66,.39,.36,.238)
                bar('Vermilion',.446,y,3.845,.874,.262,.176)
                bar('Timber',.656,y,3.986,.26,.886,.143)
                bar('Jade',.913,y,4.121,.83,.227,.179)
        # Convex corners share eave tip positions. All eight slopes meet under a lotus finial.
        m.part='Roof '+str(j+1)
        top=j==6
        outer=r+2.22
        inner=.172 if top else r-1.137
        for i in range(8):
            f=i*tau/8;v0=ray(f);v1=ray(f+tau/8)
            base=z+4.457
            def at(t,u):
                rr=outer+(inner-outer)*t
                tip=abs(u*2-1)**4
                h=(3.931 if top else 1.606)*(.38*t+.62*t*t)+.611*tip*(1.-t)**2
                return rr*((1.-u)*v0+u*v1)+Z*(base+h)
            grid=[[at(t,u) for u in arc(0,1,10)] for t in arc(0,1,6)]
            m.patch('Tile',grid,True,True)
            m.patch('Charred',[[p-Z*.178 for p in row] for row in grid],True,False)
            m.pipe('Charred',[p-Z*.124 for p in grid[0]],.171,6)
            m.pipe('Vermilion',[p-Z*.074 for p in grid[0]],.084,6)
            m.pipe('Glaze',[at(t,0.)+Z*.069 for t in arc(0,1,7)],.173,6)
            m.pipe('Glaze',[at(0,0),at(0,0)+v0*.281+Z*.25,at(0,0)+v0*.341+Z*.517],[.189,.142,.054],6)
            for k in range(1,15):
                m.pipe('Tile',[at(t,k/15)+Z*.022 for t in arc(0,1,4)],.071,4)
            tip=at(0,0)
            m.rod('Brass',tip,tip-Z*.46,.031,5)
            m.lathe('Brass',tip-Z*.608,[(0,.136),(.071,.093),(.178,.078),(.25,.031)],7)
    pin(m,(0,0,42.913),1.097,6.721)
    return m

def palace():
    m=Kit('WatchHall')
    m.part='Walled terrace'
    m.box('Brick',(0,0,2.119),(17.14,21.146,4.286))
    m.box('Stone',(0,0,4.326),(17.61,21.832,.253))
    for j in range(3):
        x=6.521-j*.903
        y=8.377-j*1.416
        z=4.411+j*6.083
        m.part='Audience hall '+str(j+1)
        m.box('Charred',(0,0,z+.068),(2*x+.931,2*y+.994,.408))
        m.box('Charred',(0,0,z+2.236),(2*x-1.929,2*y-1.879,4.723))
        for s in [-1,1]:
            m.box('Timber',(0,s*y,z+3.845),(2*x+.342,.343,.413))
            m.box('Timber',(s*x,0,z+3.897),(.343,2*y+.748,.413))
            for ix in arc(-x,x,5):
                m.post('Vermilion',ix,s*y,z,4.111,.183,8)
            for k,iy in enumerate(arc(-y,y,6)):
                m.post('Vermilion',s*x,iy,z,4.103,.183,8)
                brackets(m,s*x,iy,z+3.873,s,1.407,True)
                if k>=6:continue
                midY=iy+y/6
                w=y/3
                m.box('Haze' if (j+k)%3 else 'Paper',(s*(x-.904),midY,z+2.477),(.23,w-.189,2.216))
                for a in arc(-.4,.4,7):
                    m.box('Timber',(s*(x-.745),midY+a*w,z+2.451),(.097,.076,2.433))
                if (k+j)%3==0:lamp(m,s*(x+.417),midY,z+3.038,.752,'Lamp',True,.78)
            for h in [.555,1.267]:
                m.box('Vermilion',(s*(x+.231),0,z+h),(.131,2*y+.613,.112))
                m.box('Vermilion',(0,s*(y+.214),z+h),(2*x+.331,.124,.112))
            for iy in arc(-y,y,31):m.post('Timber',s*(x+.201),iy,z+.187,1.102,.051,5)
            for ix in arc(-x,x,28):m.post('Timber',ix,s*(y+.203),z+.187,1.102,.051,5)
        roof(m,z+4.773,y*2+4.13,x*2+4.337,3.457 if j==2 else 2.977,.658 if j==2 else .847,temple=True,rich=False)
    pin(m,(0,0,24.992),.601,2.747)
    return m

def banks(survey=False):
    from bian_highwood import soften,canopy,far_dip
    from saddle_forest import outwards,forest
    # Soft, interleaved ridges with erosion in world units. Evaluate noise in
    # Cartesian space so there is no vertical seam where the angle wraps.
    from mathutils.noise import noise
    from rural_paths import saddle
    m=Kit('Headwaters')
    def n(x,y,z):return noise((x,y,z),noise_basis='PERLIN_NEW')
    for tier,(R,H,samples) in enumerate([(224,19,1088),(332,56,1328),(474,117,1680),(674,178,2032)]):
        m.part='Hills '+str(tier+1)
        seed=13.2391*tier+.8103
        rows=[[] for i in range(23 if tier<2 else 46)]
        for f in arc(0,tau,samples):
            d=ray(f)
            def a(q,z=0):return n(q*d.x,q*d.y,z+seed)
            # Large lobes make a few mountain groups high and leave wide passes.
            bulk=knot(.5+.71*a(1.878)-.153*cos(3*f+seed)+.25*a(4.63,2.51))
            macro=.39+.798*bulk+.29*a(9.71)-.162*abs(a(28.3,1.2))
            width=36.+H*(.703+.25*a(5.,3.1))
            mid=R+27.*a(3.5)+14.1*a(9.6)+12.21*a(19.4)+3.77*a(53.29)
            if not tier:
                mid+=61.*knot((abs(d.y)-.662)/.338)
                macro*=1.-knot((abs(d.y)-.887)/.113)*.61
            # The top line leans in irregular slabs. The contour, gradients and
            # small valleys are correlated across distances along the slope.
            crest=.558+.129*a(5.16,2.7)+.058*a(21.79,.269)
            if tier>=2:
                # Sculpt the summit and the foothill separately. A single
                # contour extruded through the full fall makes long stripes.
                mid=R+17.*a(3.5)+5.78*a(8.21)
                width=H*1.28+44.7
                macro=.461+.706*bulk+.293*a(8.92)-.077*abs(a(21.82,1.61))
            for j,row in enumerate(rows):
                t=j/(len(rows)-1)
                k=knot(t/crest if t<crest else (1.-t)/(1.-crest))
                q=(1.-(1.-k)**1.392)*(.617+.383*k)
                r=mid+width*(t-.5)
                px=(d.x*r+17.3*seed)/H;py=(d.y*r+7.1*seed)/H
                wx=.11*n(1.8*px,1.8*py,3.);wy=.127*n(1.9*px,1.9*py,21.)
                px+=wx;py+=wy
                erosion=(.141*n(2.98*px,2.98*py,5.)-.107*abs(n(5.831*px,5.831*py,9.))
                         +.044*n(12.33*px,12.33*py,11.)+.021*n(23.21*px,23.21*py,17.)
                         +.009*n(51.27*px,51.27*py,seed))
                h=H*(q*macro+q**.652*erosion)-5.5
                if tier>=2:
                    toe=1.-knot(t/crest)
                    warp=n(px*2.267,py*2.267,5.39+seed)
                    turn=knot(t/crest+toe*.41*warp) if t<crest else k
                    body=turn*turn*(3.-2.*turn)
                    shelf=sin(17.66*t-2.49*warp+seed)*.061
                    lobes=.222*n(3.173*px,3.173*py,3.44+seed)-.176*abs(n(5.134*px,5.134*py,1.12))
                    comb=.069*n(10.51*px,10.51*py,2.62)-.043*abs(n(18.194*px,18.194*py,.566))
                    h=H*(body*macro+(shelf+lobes+comb)*body**.55)-5.5
                if tier<2:
                    # The river used to end in a solid wall of hills just
                    # past the last ferry. Open a misty defile beyond the
                    # limit of play without moving the near-bank contacts.
                    distance=abs(d.y*r)
                    if 254.<distance<367.:
                        X=d.x*r+31.
                        channel=(1 if d.y>0 else -1)*21.*knot((distance-297.)/42.)
                        reach=abs(X-channel)
                        section=knot((distance-254.)/14.)*(1.-knot((distance-328.)/31.))
                        target=-4.61+min(knot((reach-13.)/27.),1.)*(5.3+.46*max(0.,h))
                        h+=(min(h,target)-h)*section*(1.-knot((reach-31.)/24.))
                if not tier:h=saddle(d.x*r+31.,d.y*r,h-.3)+.3
                row.append(d*r+Z*h)
        soften(rows,tier)
        outwards(rows,tier)
        origin=(len(m.v),len(m.f),len(m.uv))
        m.patch(['Laurel','Moss','Brick','Haze'][tier],rows,True,True)
        canopy(m,rows,tier)
        forest(m,rows,tier,origin)
    far_dip(m)
    # Land outside the playable bank conceals the previous vertical map edge.
    # Headwaters is placed at (31,0,-.3). Its apron used to be one centimetre
    # ABOVE the new mill water. Cut the west side back past the retaining walls.
    from dye_yard import W, NY, S
    def apron(x0,x1,y0,y1):
        m.box('Laurel',(.5*(x0+x1)-31,.5*(y0+y1),-5.89),(x1-x0,y1-y0,8.7))
    # The eastern infill was 1 cm above mean water. Leave the whole
    # fork basin open down to the channel bed, including wet highlights.
    from forks import LO,HI,SOUNDINGS
    apron(17.5,336.5,-310.,LO-1.)
    apron(17.5,336.5,HI+1.,310.)
    apron(SOUNDINGS[-1][0]+1.,336.5,LO-1.,HI+1.)
    from underway import cut,basement
    if survey:apron(-336.5,W-1.,-310.,310.)
    else:basement(m.box,-336.5,W-1.,-310.,310.,-5.89,8.7)
    apron(W-1.,-17.5,-310.,NY-1.)
    apron(W-1.,-17.5,S+1.,310.)
    if survey:
        m.box('Laurel',(0,0,-8.51),(880,880,5.03))
        return m
    basement(m.box,-409.,471.,-440.,440.,-8.51,5.03)
    from bian_terrace_grade import seat
    seat(m)
    cut(m)
    return m
def copse(k):
    """A freestanding grove, including the return side seen from the crags.
    The outer windbreak is visible from the country lanes at eye height.
    Seven distinct trunks with tiered lateral twigs replace opaque green hulls.
    """
    from bian_woodland import leaf,crown
    m=Kit('Grove'+str(k))
    u=m.rng.uniform
    for j in range(7):
        m.part='Stand '+str(j)
        a=j*2.39996+u(-.13,.13)+k*.73
        root=ray(a)*(.38 if not j else u(3.05,5.516))
        height=u(6.54,10.2)+(.969 if j==0 else 0.)
        lean=ray(a+u(-.97,.729))*u(.51,1.423)
        fir=(j+2*k)%4==1
        kind='FirSpray' if fir else ('Kerria' if (j+2*k)%4==0 else 'ElmSpray')
        def trunk(t):
            return root+(lean*t+ray(a+.78+t*7.)*.21)*t+Z*(height*t)
        m.pipe('Bark',[trunk(t) for t in (-.28,.01,.051,.23,.391,.527,.721,.91,1.)],
                 [.34,.32,.212,.184,.164,.118,.078,.047,.018],9)
        for i in range(6):
            dr=ray(i*tau/6+a+u(-.23,.21))
            m.pipe('Bark',[trunk(.065),root+dr*.29+Z*.134,root+dr*u(.59,.801)-Z*.071],
                   [.093,.123,.061],5)
        n=12 if fir else 9
        for i in range(n):
            t=.395+(.595/n)*(i+u(-.221,.232))
            f=a+i*2.4+u(-.31,.32)
            d=ray(f)
            cross=Z.cross(d)
            length=(1.064+.432*cos(3.48*t))*u(1.59,2.27)
            if fir:length=2.55*(1.23-t)
            seat=trunk(t)
            fork=seat+length*(d*.63+cross*u(-.13,.18))+Z*float(.134 if fir else u(.31,1.04))
            tip=fork+d*length*.43+cross*u(-.39,.328)+Z*u(.044,.75)
            m.pipe('Bark',[seat,fork,tip],[.09,.059,.02],6)
            for s in (-1,0,1):
                top=fork+ray(f+s*.921)*length*.41+Z*u(.041,.742) if s else tip
                if s:m.rod('Bark',fork,top,.039,4,.016)
                crown(m,k*79003+j*1321+i*31+s+4,top,u(.896,1.493)*(1.327-.368*t),
                      kind,7 if s else 11,fir,False)
        crown(m,k*791+j*812,trunk(.961),1.27,kind,14,fir,True)
    assert len(m.f)<64000
    return m
def author():
    yield octagon()
    yield palace()
    yield banks()
    yield copse(0)
    yield copse(1)
