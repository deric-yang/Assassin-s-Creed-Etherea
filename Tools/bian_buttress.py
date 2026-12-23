"""Abutments for the west halls. Built in world metres so a five metre
drop gets several irregular courses instead of a single stretched boulder.
Collision is the stone surface itself. The hanging plants have none.
"""
from math import pi,ceil
from mathutils.bvhtree import BVHTree
from bian_mesh import Kit,V,X,Y,Z,tau,cos,sin,arc,each,random,mid
from bian_woodland import ray,leaf,crown
from bian_ravine import slate
import precincts as pl
import crags
from stone_shelter import Limestone,relief

NORMAL=(-X,X,-Y,Y)
RESERVE=[(min(a[0],b[0])-w*.5-.204,max(a[0],b[0])+w*.5+.204,
          min(a[1],b[1])-w*.5-.204,max(a[1],b[1])+w*.5+.204)
         for _,a,b,w in pl.LINKS]
RESERVE.extend([(-113.892,-106.916,-116.92,-108.15),(-185.18,-172.85,-73.26,-66.46)])
# Keep the three cave doors, the spring, the old ground-level gates and
# the passage back into the school free even at the widest bedding joint.
RESERVE.extend([(-180.3,-175.62,-100.33,-80.1)])

def allowed(key,p):
    x,y,_=p
    if any(x0<x<x1 and y0<y<y1 for x0,x1,y0,y1 in RESERVE):
        return False
    return not any(k!=key and max(x0-x,x-x1,y0-y,y-y1)<.31
                   for k,(x0,x1,y0,y1,_) in pl.TERRACES.items())

def room_for_slab(key,rows):
    # Endpoints alone miss long diagonal edges nipping across the corner
    # of a neighbouring platform. Reserve the projected convex hull.
    from mathutils.geometry import convex_hull_2d
    pts=[p.xy for row in rows for p in row]
    bounds=RESERVE+[(x0-.31,x1+.31,y0-.31,y1+.31)
             for k,(x0,x1,y0,y1,_) in pl.TERRACES.items() if k!=key]
    left=min(p.x for p in pts);right=max(p.x for p in pts)
    low=min(p.y for p in pts);high=max(p.y for p in pts)
    hull=None
    for a,b,c,d in bounds:
        gap=.164
        a-=gap;b+=gap;c-=gap;d+=gap
        if right<a or left>b or high<c or low>d:continue
        if hull is None:hull=[pts[i] for i in convex_hull_2d(pts)]
        if len(hull)<3:return False
        def apart(p,q):
            x,y=q.y-p.y,p.x-q.x
            u=[x*w.x+y*w.y for w in hull]
            v=[x*s+y*t for s in (a,b) for t in (c,d)]
            return max(v)<min(u) or min(v)>max(u)
        if not any(apart(p,q) for p,q in each(hull,True)):return False
    return True

def groups(beds, name):
    # Near-coincident seed points describe one wall, not a bundle of spires.
    for side in range(4):
        normal=NORMAL[side]
        hand=Z.cross(normal)
        rows=[(V((x,y,z)),t,a,k,phi) for key,s,x,y,z,t,a,k,phi in beds
              if key==name and side==s]
        rows.sort(key=lambda q:q[0].dot(hand))
        while rows:
            first=rows.pop(0)
            ribs=[first]
            while rows and (rows[0][0]-ribs[0][0]).dot(hand)<1.815:ribs.append(rows.pop(0))
            length=(ribs[-1][0]-ribs[0][0]).dot(hand)
            root=(first[0]+ribs[-1][0])*.5-normal*1.2
            root.z=min(row[0].z for row in ribs)
            yield root,normal,first[1],length*.5+first[2],first[3]

def rock(m, foot, out, top, half, aspect):
    # The foot of the slope runs along the retaining wall. Adjacent fans
    # overlap down there. The high portions part into irregular buttresses.
    u=m.rng.uniform
    side=Z.cross(out)
    ward=m.name.removeprefix('RidgeFoot')
    base=foot.z
    drop=top-base
    k=foot.dot(side)
    # The white plaster wall to the east of the academy already sits on
    # the podium of the outer gate. No boulders coming through its coping.
    if out.x>.98 and ward=='Gate':return base
    open_face=out.x>.98 and ward=='Scripture'
    ridge=.48+.26*sin(k*.635+top*.93)+.17*cos(k*.914+1.45)
    crest=min(top-u(.82,1.38),base+drop*min(.955,.41+.686*ridge+u(-.118,.139)))
    if drop<1.3:crest=base+.64
    shoulder=crest-base
    breadth=half*u(.922,1.521)+u(.15,.46)
    toe=min(3.91,.79+.236*drop)*u(.869,1.106)*aspect
    if open_face:toe*=1.45
    if ward=='Kings' and out.x>.98:toe*=.792
    reach=.842+u(.076,.389)*aspect
    lean=u(-.68,.778)
    pitch=(.225*cos(k*.104+top*1.37)+u(-.126,.168))
    down=u(-.296,-.093)
    scale=min(1.13,drop/3.+.061)
    # Use one local coordinate system for supporting shoulder, ledges
    # and splinters. The joint plane, not the course, controls the dip.
    def slab(z,h,extent,span,shift,angle,tip,style):
        if h<.083:return
        count=(14 if style==0 else 10 if style==1 else 8)
        lip=style==1
        chip=style==2
        if lip:
            # A true bed of stone supports its own broken leading edge.
            # Large ledges are thicker where they meet the main crag.
            h=max(h,.24+.271*span+.212*extent)
            span=min(span,1.306+1.311*extent)
            angle+=.119*sin(k*3.19+z*1.33)
        # Angular facets on the front face, with a receding toe.
        arc0=u(-.24,.21)
        yaw=u(-.25,.27)
        indent=u(.0,.167)
        def turn(x):return abs(x)**(.62 if chip else .48)*(1 if x>0 else -1)
        border=[]
        for j in range(count):
            t=(j+arc0+u(-.277,.255))*tau/count
            ax=turn(cos(t))*u(.846,1.087)
            by=turn(sin(t))*u(.831,1.14)
            border.append((ax,by,ax*yaw+u(-.063,.061),u(-.131,.074)))
        # Height and spread of the underside, abrupt fissure, ledge and
        # eroded crown. Profile returns into the same supporting mass.
        if chip:bands=[(-1.14,.61),(-.534,1.),(-.21,.912),(.0,.532)]
        elif lip:bands=[(-1.296,.619),(-.817,.947),(-.424,1.),(-.156,.914),(.0,.647)]
        else:bands=[(-1.31,.943),(-.921,1.02),(-.46,.987),(-.372,.916),
                    (-.287,.951),(-.053,.863),(.0,.656)]
        rings=[]
        reachback=max(-.38,tip-extent)
        fore=tip+extent
        for step,r in bands:
            row=[]
            # A visible triangular fan below the high cliff. More than
            # one crag can meet along a line, not in identical columns.
            fan=(1.-step*.51) if style==0 else 1.
            for dx,dy,skew,hang in border:
                a=reachback+(.5+dx*.506*r)*(fore-reachback)+dy*indent
                b=shift+span*(dy*r+skew)*fan+u(-.053,.041)
                a+=u(-.076,.054)
                if style==0:
                    a+=-step*(toe-reach)*max(.0,.61+dx*.431)
                    b-=step*lean
                else:
                    a+=step*u(-.021,.107)
                c=z+step*h+angle*(b-shift)+down*(a-tip)+hang*min(h,1.39)
                if lip:
                    c+=.092*sin(b*3.419+a-1.61)+(dy*skew-.088*dx)*h*.65
                    c+=.12*min(0.,step)*h*max(0.,-dx)
                # Keep the topmost plate below the dressed stone cornice.
                c=min(c,top-.608+.037*dy)
                row.append(foot+a*out+b*side+Z*(c-base))
            rings.append(row)
        # Withdraw the whole sliver around a bridge pier, never just one
        # vertex. Do not add isolated chips in a stair flight.
        towards=foot+out*.584
        for attempt in range(9):
            if room_for_slab(ward,rings):
                m.profile('BeddedStone',rings,True,True)
                return
            if chip:return
            for row in rings:
                for p in row:
                    p.x=towards.x+(p.x-towards.x)*.889
                    p.y=towards.y+(p.y-towards.y)*.889
                    if style:p.z=p.z*.924+(base-.39)*.076

    # High core and a wide fan binding the bedrock into the incline.
    slab(crest,shoulder+1.64,reach*.731,breadth,.0,pitch,reach*.324,0)
    slab(base+u(.271,.594)*shoulder,shoulder*.626+1.72,reach*.827,
         breadth*u(1.278,1.896),lean*.67,pitch*.656,reach*.561,0)
    # Varied thin shelves crossing the seams between the coarser outcrops.
    for i in range(ceil(shoulder/1.183)+1):
        f=u(.0,.96)
        h=u(.233,1.292)*scale
        level=crest-shoulder*f
        reach0=reach*(1-f)+toe*f
        slab(level,h,reach0*.615,breadth*u(.761,1.67),
             lean*f+u(-.713,.694),pitch+u(-.109,.081),reach0*u(.317,.588),1)

    # Fallen blocks against each tall wound of the slope. The narrow
    # return at the tail is set in solid masonry, under the same cornice.
    if drop>3.4:
        for j in range(2+int(shoulder*.51)):
            f=u(.087,.982)
            a=.962*((1.-f)*reach+toe*f)
            slab(crest-f*shoulder,u(.519,1.632),a*.558,u(.383,1.559),
                 lean*f+u(-1.381,1.684),pitch+u(-.457,.261),a*.547,1)
    # Loose, thin shards run out to the foot of the slope. Sink their
    # lower ends below the local terrain even if the bank falls away.
    for i in range(int(5+3*scale)):
        a=u(.515,1.201)*toe
        b=u(-1.227,1.247)*breadth
        spot=foot+out*a+side*b
        x,y,_=spot
        if not allowed(ward,spot):continue
        ground=pl.contour(x,y) if -182.17<x<-97.38 and -150.22<y<-21.7 else crags.earth(x,y)
        length=u(.161,.822)*scale
        high=ground+length*u(.41,1.27)
        if high>crest-.14:continue
        slab(high,max(.31,length*2.03),length*.786,length*u(.78,1.826),b,
             pitch+u(-.348,.36),a,2)
    return crest

def clothe(fern, stone, stands):
    # Each root is ray-cast into the actual rock face. Branches droop
    # over the outer lip. Kit.v has already been reflected into Blender.
    def mirror(p):return V((p.x,-p.y,p.z))
    tree=BVHTree.FromPolygons(stone.v,stone.f)
    u=fern.rng.uniform
    ward=stone.name.removeprefix('RidgeFoot')
    colonies=trees=0
    far=[]
    def sapling(start,n,hand,scale):
        nonlocal trees
        # A pine with an exposed elbow and uneven horizontal pads.
        sgn=1 if u(0.,1.)>.5 else -1
        def pt(x,y,h):return start+(n*x+hand*(sgn*y)+Z*h)*scale
        arm=[pt(-.18,.0,-.088),pt(.261,.0,.12),pt(.538,.212,.273),pt(.654,.31,.563),
             pt(.64,.462,.716),pt(.57,.606,.99),pt(.73,.71,1.307),pt(.712,.979,1.529)]
        if any(not allowed(ward,p) for p in arm):return
        trees+=1
        fern.pipe('Bark',arm,[.108,.089,.074,.066,.057,.053,.041,.019],7)
        for l,i in enumerate([2,3,3,4,5,6,7]):
            angle=(2.3*l+u(-.427,.318))
            axis=(n*(.53+.46*cos(angle))+hand*(sin(angle)*1.12))
            rise=Z*u(.142,.47)
            limb=axis*(1.19-.124*l)*u(.77,1.19)
            q=[arm[i],arm[i]+(.38*limb-Z*.114)*scale,arm[i]+(.81*limb+Z*.035)*scale,
               arm[i]+(limb+rise)*scale]
            fern.pipe('Bark',q,[.049,.035,.023,.011],5)
            crown(fern,fern.rng.randrange(120800),q[-1],u(.39,.692)*scale,'FirSpray',
                  n=fern.rng.randint(5,8),fir=True,mountain=True)
            if l<4:
                sub=q[-2]+(hand*u(-.56,.49)+n*.186+rise*.53)*scale
                fern.rod('Bark',q[1],sub,.022,5,.007)
                crown(fern,fern.rng.randrange(120800),sub,u(.24,.46)*scale,'FirSpray',n=4,fir=True,mountain=True)

    def trail(start,n,hand,scale,space,gold=False):
        # A fringe caught at the lip, then a denser mass draped over it.
        reach=u(.162,.438)*scale
        hang=min(u(.92,2.921)*scale,max(.4,space+.28))
        levels=max(5,int(hang*6.2))
        wave=u(.0,tau)
        sway=u(-.77,.71)
        for l in range(fern.rng.randint(3,7)):
            origin=start-n*.092
            lean=sway+u(-.282,.23)
            slip=reach*u(.73,1.41)
            side=u(-.42,.37)
            tint='Kerria' if gold and l%4==2 else ('ElmSpray' if l%3 else 'FirSpray')
            points=[]
            for t in arc(0.,u(.46,1.064),levels):
                offset=hand*(lean*t+.05*sin(14.83*t+wave)*t+side*(2-t)*t)
                points.append(origin+n*slip*(2.-t)*t+offset+Z*(.21*t-t**1.47*hang))
            fern.pipe('Willow',points,[.012*(1.-.78*t) for t in arc(0,1,levels)],4)
            for b,(s,e) in enumerate(each(points)):
                length=scale*u(.91,1.12)*(.374-.186*b/levels)
                along=(e-s).normalized()+hand*u(.39,1.073)*(-1. if b%2 else 1.)+n*.26
                leaf(fern,tint,s,along*length,u(-1.03,.928),length*.429)

    for i,(p,n,z) in enumerate(stands):
        hand=Z.cross(n)
        distance=z-p.z
        if distance<.22 or i%8==3:continue
        for j in range(2+int(distance/1.594)):
            q=p+Z*distance*(u(.81,.93) if not j else u(.09,1.1))+hand*u(-1.33,1.257)
            hit,norm,_,_=tree.ray_cast(mirror(q+n*7.312),mirror(-n),7.22)
            if hit is None:continue
            start=mirror(hit)
            if not allowed(ward,start):continue
            if start.x> -182. and -150.22<start.y<-22. and start.x<-97.4:
                if start.z<pl.contour(start.x,start.y)-.088:continue
            colonies+=1
            scale=u(.644,1.346)
            if (j==0 and distance>2.24 and (i%4!=0 or distance>5.)
                and all((start-old).length>3.21 for old in far)):
                far.append(start)
                sapling(start,n,hand,scale)
            elif j==1 or (j%3==2 and i%3==1):
                # Low drifts of shrubs on the earth collecting in a joint.
                for k in range(3):
                    fork=hand*u(-.458,.372)+n*u(.192,.491)+Z*u(.23,.75)
                    stem=start+fork*scale
                    fern.rod('Bark',start-n*.083,stem,.027,5,.012)
                    hue='Kerria' if (i*5+j)%8==0 and k else ('ElmSpray' if (i+k)%3 else 'FirSpray')
                    crown(fern,fern.rng.randrange(913047),stem,u(.238,.49)*scale,hue,n=6)
            else:
                for k in range(fern.rng.randint(13,21)):
                    blade=n*u(.173,.543)+hand*u(-.441,.474)+Z*u(-.098,.586)
                    hue='FirSpray' if (i+k)%3 else 'ElmSpray'
                    leaf(fern,hue,start-n*.062,blade*scale,u(-1.,1.),u(.083,.157)*scale)
            if j%3!=2 and (i+2*j)%5 and distance>.57:
                trail(start,n,hand,scale,start.z-p.z,(i+3*j)%13==0)
    print('Shrub line',ward,trees,'young pines')
    return colonies


def distant(teeth):
    # Alternating talus slopes and broken ridges beyond the last walkway.
    m=Kit('RidgeTeeth')
    m.part='Beyond the pine line'
    u=m.rng.uniform
    for x,y,z,a,b,h,direction in teeth:
        t=direction*pi/180.
        pt=V((x,y,z+h*u(.382,.751)))
        tiers=ceil(h/3.123)
        tilt=u(-.263,.097)
        for k in range(tiers):
            drop=h/tiers*1.44
            slate(m,pt,a*u(.831,1.11),b*u(.86,1.16),drop,t,tilt,9)
            pt-=Z*(drop*.718)+ray(t)*u(-.6,.578)
            a*=1.151;b*=1.132
    return m


def author():
    beds,teeth=crags.place(crags.NullPlan())
    fern=Kit('RidgeCrevices')
    for area in crags.SHELVES:
        stone=Limestone('RidgeFoot'+area)
        stone.part='Beds and thresholds'
        stands=[]
        for origin,out,datum,n,k in groups(beds,area):
            peak=rock(stone,origin,out,datum,n,k)
            stands.append((origin,out,peak))
        relief(stone,lambda p:allowed(area,p))
        fern.part=area
        plants=clothe(fern,stone,stands)
        assert plants and len(stands)>5,area
        assert all(allowed(area,V((x,-y,z))) for x,y,z in stone.v)
        print('SPUR',area,len(stands),'plant groups',plants,len(stone.f),'faces',flush=True)
        yield stone
    yield fern
    yield distant(teeth)
