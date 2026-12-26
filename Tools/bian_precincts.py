"""Walkable open halls, loomed paper, carved brackets, mountain joinery.
A single plan feeds this art pass, the collision deck, the survey and NPCs.
"""
from bian_mesh import *
from bian_roofs import roof
from precinct_frame import support
from bian_studio import oil_tip
from bian_woodland import mount, crown, outcrops, leaf
import precincts as pl
from math import ceil,degrees
from functools import lru_cache

NAMES=dict(Lectern='明伦堂',Copy='芸窗',Study='绛帐',Books='观澜阁',Tea='试泉亭',
           Devas='天王殿',Abbey='大雄宝殿',Dormitory='云水寮',Belfry='闻钟阁',Library='藏经楼')
@lru_cache(maxsize=140)
def letter(char):
    from carved_type import face
    font=face(char)
    curve=bpy.data.curves.new('Plaque','FONT')
    curve.font=bpy.data.fonts.load(str(font),check_existing=True)
    curve.body=char;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.resolution_u=4
    ob=bpy.data.objects.new('Cast',curve)
    bpy.context.collection.objects.link(ob)
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mesh.calc_loop_triangles()
    points=[(v.co.x,v.co.y) for v in mesh.vertices]
    faces=[tuple(face.vertices) for face in mesh.loop_triangles]
    assert faces,('Missing glyph',char)
    lo=min(u for u,v in points);hi=max(u for u,v in points)
    bot=min(v for u,v in points);top=max(v for u,v in points)
    scale=1./max(hi-lo,top-bot,.3)
    points=[((u-(lo+hi)*.5)*scale,(v-(bot+top)*.5)*scale) for u,v in points]
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.data.curves.remove(curve)
    return points,faces

def plaque(m,title,origin,yaw,s=1.,dye='Burnished',bg='Ink',vertical=False):
    m.part='Written names'
    p=tr(*origin,yaw)
    w=(1.41 if vertical else len(title)*1.09+.57)*s
    h=(len(title)*1.09+.57 if vertical else 1.41)*s
    m.box('Elm',origin,(.16,w,h),yaw)
    m.box(bg,p(.089,0,0),(.038,w-.15*s,h-.15*s),yaw)
    for k in (-1,1):
        m.box('Brass',p(.118,0,k*(h*.5-.117*s)),(.019,w-.229*s,.022*s),yaw)
        m.box('Brass',p(.118,k*(w*.5-.117*s),0),(.019,.023*s,h-.229*s),yaw)
    for i,c in enumerate(title):
        pts,tris=letter(c)
        t=(i-.5*(len(title)-1))*1.09
        vs=[p(.129,((0. if vertical else t)-u*.92)*s,((0. if not vertical else -t)+v*.92)*s) for u,v in pts]
        idx=m.ids(vs)
        for i,j,k in tris:
            if (vs[j]-vs[i]).cross(vs[k]-vs[i]).dot(p(1,0,0)-V(origin))<0:j,k=k,j
            m.face(dye,[idx[i],idx[j],idx[k]])

def lantern(m,p,drop=.71,k=.66,shade='Paper'):
    v=V(p)-Z*drop
    m.rod('Cord',p,v+Z*.37*k,.012,5)
    m.lathe(shade,v,[(-.351*k,.174*k),(-.214*k,.281*k),(.18*k,.274*k),(.35*k,.173*k)],10)
    for a in (-1,1):
        m.rod('Elm',v+Z*(a*.296*k),v+Z*(a*.373*k),.202*k,10)
        m.ring('Burnished',v+Z*(a*.323*k),.206*k,.012*k,10)
    for i in range(8):
        f=V((cos(i*pi/4),sin(i*pi/4),0.))
        m.pipe('Loquat',[v+f*(r*k)+Z*(z*k) for z,r in [(-.32,.19),(-.204,.282),(.184,.277),(.321,.19)]],.005*k,4)
    m.rod('Sealed',v-Z*.36*k,v-Z*.673*k,.019*k,6,.044*k)
    m.rod('Brass',v-Z*.348*k,v-Z*.421*k,.045*k,6)
def base(m,x,y,z,h,r,red=False):
    m.lathe('Grey',(x,y,z),[(0,r*1.51),(.132,r*1.48),(.157,r*1.17),(.223,r*1.36),(.29,r*1.06)],12)
    m.post('Cinnabar' if red else 'Elm',x,y,z+.223,h-.223,r,16,r*.846)
    for v,k in ((.281,'Brass'),(h-.329,'Brass'),(.384,'Vermilion' if red else 'Oak')):
        m.post(k,x,y,z+v,.059,r*(1.027 if v<1 else .91),16)
    m.post('Jade' if red else 'Timber',x,y,z+h-.278,.289,r*1.118,10)

def lattice(m,origin,a,width,h,temple,hall=None):
    f=tr(*origin,a)
    def timber(k,x,t,z,b,d,height):m.box(k,f(x,t,z),(b,d,height),a)
    color='Vermilion' if temple else 'Timber'
    trim='Brass' if temple else 'Oak'
    m.part='Lattice'
    # Changing linen, reading a commentary and ringing the bronze call
    # for different amounts of light. Keep all the old mortises.
    pane='Madder' if temple else 'Cream'
    field='OldLacquer' if temple else 'Lime'
    lintel='Jade' if temple else 'Oak'
    detail=hall in ('Dormitory','Belfry','Library')
    if hall=='Dormitory':color,trim,pane,field,lintel='Elm','Bamboo','Hemp','Lime','Woad'
    if hall=='Belfry':color,trim,pane,field,lintel='OldLacquer','Brass','Jade','Timber','Sealed'
    if hall=='Library':color,trim,pane,field,lintel='Timber','Ochre','Cloud','Elm','OldLacquer'
    timber(field,0,0,h/2,.175,width,h)
    # Recessed wainscot, double-sided panes and overlapping diamond tracery.
    n=max(1,round(width/1.22));bay=width/n
    l=.912;top=min(3.51,h-.53)
    for j in range(n):
        t=width*((j+.5)/n-.5)
        timber(color,0,t,.54,.244,bay-.049,.68)
        timber(pane,0,t,(l+top)*.5,.196,bay-.091,top-l)
        for c in (-1,1):
            timber(color,0,t+c*bay*.475,h*.49,.277,.108,h*.98)
            timber(trim,0,t+c*bay*.361,.521,.268,.027,.404)
        for r in (.31,.718):
            timber(trim,0,t,r,.268,bay*.744,.024)
        for v in (-1.,1.):
            x=v*.109
            if detail:
                # Paper mullions, an inset fan and four staggered corner keys.
                for i in (-1,1):
                    timber(color,x,t+i*bay*.319,(l+top)*.5,.047,.036,top-l)
                    timber(trim,x,t+i*bay*.271,(l+top)*.5,.042,.012,top-l)
                for u in [l,l+.46,top-.46,top]:
                    timber(color,x,t,u,.047,bay-.048,.042)
                c=f(v*.132,t,(l+top)*.5)
                wall_normal=(f(v*.173,t,(l+top)*.5)-c).normalized()
                b0=min(bay*.244,.334)
                if hall=='Dormitory':
                    for j0 in (-1,1):
                        for s in (-1,1):
                            center=t+j0*.126*bay
                            r=(l+top)*.5+s*.332
                            timber(color,x,center,r,.046,bay*.294,.037)
                            timber(color,x,center+j0*bay*.103,r+s*.116,.048,.046,.247)
                            timber(trim,x,center+j0*bay*.063,r+s*.224,.049,bay*.123,.034)
                    m.ring(trim,c,b0,.018,20,wall_normal)
                    m.ring(color,c,b0*.766,.012,16,wall_normal)
                elif hall=='Library':
                    for j0 in range(3):
                        r=(l+top)*.5+(j0-1)*.512
                        for s in (-1,1):
                            m.beam(color,f(x,t-s*b0,r-.248),f(x,t+s*b0,r+.248),.031,.034)
                            timber(trim,x,t+s*b0*.4,r,.044,.013,.498)
                else:
                    for i in range(5):
                        for s in (-1.,1.):
                            z=(l+top)*.5-.501+i*.259
                            m.beam(color,f(x,t,z-.116),f(x,t+s*b0,z+.141),.042,.044)
                    timber(trim,x,t,(l+top)*.5,.046,.019,1.648)
            else:
                for i in range(3):
                    timber(color,x,t+(i-1)*bay*.217,(l+top)*.5,.048,.043,top-l)
                for u in arc(l,top,5):timber(color,x,t,u,.051,bay-.078,.046)
            for u in [l+.237,top-.255]:
                p=[f(v*.14,t+bay*b,u+c) for b,c in [(-.356,0),(0,.219),(.356,0),(0,-.219)]]
                for q,r in each(p,True):m.beam(trim,q,r,.029,.029)
    for h0,t in ((.128,.234),(.90,.17),(top,.177),(h-.199,.372)):
        timber(color,0,0,h0,.333,width,t)
        timber(trim,0,0,h0+.038,.344,width,.026)
    if h-top>.93:
        timber(lintel,0,0,(h+top)/2,.209,width,(h-top)*.67)
        for pos in arc(-width*.5+.12,width*.5-.12,max(1,int(width/.32))):
            timber(color,0,pos,(h+top)/2,.26,.063,h-top-.21)

def building(name):
    x,y,z,yaw,w,d,r,temple=pl.roof_dims(name)
    _,_,_,ww,dd,_=pl.HALLS[name]
    if name=='Books':ww,dd=9.21,7.48
    width=max(ww,dd);depth=min(ww,dd)
    if name=='Books':width,depth=ww,dd
    e=pl.elevation(name)
    m=FittedKit('Precinct'+name)
    oak='Vermilion' if temple else 'Timber'
    roof(m,e,w,d,r,.72 if temple else .42,temple=temple,rich=True)
    support(m,e,w,d,r,.72 if temple else .42,width,depth,temple)
    # Hinged door leaves lie against the wall to either side of the opening.
    for a,extent,run in [(0,depth,width),(180,depth,width),(90,width,depth),(-90,width,depth)]:
        f=tr(0,0,0,a)
        def p(u,v,h):return f(extent*.5+u,v,h)
        gap=min(4.62,run*.53)
        head=min(e-.61,4.5)
        if name=='Books':
            for j in (-1,1):base(m,*p(0,j*(run*.5-.145),0),e-.23,.174,False)
            m.box('Elm',p(0,0,e-.238),(.271,run,.431),a)
            continue
        for k in (-1,1):
            size=(run-gap)*.5
            lattice(m,p(0,k*(size+gap)*.5,0.),a,size,e-.168,temple,name)
            base(m,*p(0,k*(gap*.5+.167),0.),e-.244,.226 if temple else .174,temple)
            base(m,*p(0,k*(run*.5-.1),0.),e-.193,.281 if temple else .216,temple)
            for offset in arc(0,size,max(1,round(size/3.122)))[1:-1]:
                base(m,*p(0,k*(gap*.5+offset),0.),e-.27,.18 if temple else .143,temple)
            if size>1.186:
                b=min(size-.206,1.17)
                c=k*(gap*.5+b*.5+.19)
                m.box('Madder' if temple else 'Elm',p(-.243,c,head*.5),(.169,b,head-.15),a)
                for v in (-1,1):
                    for h0 in arc(.38,head-.25,7):
                        m.melon('Brass',p(-.324,c+v*b*.33,h0),.033,.033,.036,6,3)
            lantern(m,p(.673,k*(gap*.5+.39),head+.144),.812,.79 if temple else .56,'Amber' if temple else 'Paper')
        m.box(oak,p(0,0,(head+e)*.5),(.354,gap+.056,e-head),a)
        m.box('Jade' if temple else 'Timber',p(.02,0,e-.317),(.532,run+.65,.387),a)
        for sign in (-1,1):
            m.box('Burnished' if temple else 'Oak',p(sign*.297,0,e-.357),(.04,run+.61,.038),a)
        m.box(oak,p(0,0,head+.071),(.573,gap+.771,.184),a)
        if a==0 or (temple and a==180):
            plaque(m,NAMES[name],p(.344,0,head+min(1.13,(e-head)*.48)),a,
                    .831 if e-head>1.42 else .493,dye='WovenGold' if temple else 'Burnished')
    if name=='Books':
        plaque(m,NAMES[name],(depth*.5+.32,0,e-.59),0,.62)
        return m
    m.part='Thresholds'
    for h0 in (.025,.074):
        m.box('Deck' if not temple else 'Gritstone',(0,0,h0-.068),(depth-.146,width-.14,.052))
    # Rows of rafters lie clear of the gallery. Quiet medallions on the soffit.
    for k in range(3):
        m.ring('Brass' if k%2 else 'Cinnabar',(0,0,e-.366),.976+.183*k,.044,24)
    return m


def soffit(m,origin,extent,wid,yaw,height,tile=True):
    f=tr(*origin,yaw)
    for k in (-1,1):
        m.beam('Oak',f(-extent/2,k*wid/2,height),f(extent/2,k*wid/2,height),.22,.23)
        if tile:
            m.beam('Tile',f(-extent/2-.12,k*wid/2,height+.17),f(extent/2+.12,k*wid/2,height+.17),.24,.178)
    for i in arc(-extent/2,extent/2,max(2,round(extent/3.25))):
        for k in (-1,1):base(m,*f(i,k*wid/2,0),height,.162,True)
        m.beam('Vermilion',f(i,-wid*.5-.46,height),f(i,wid*.5+.46,height),.212,.165)

def terraces():
    m=Kit('TerraceWays')
    for name,(x1,x2,y1,y2,z) in pl.TERRACES.items():
        m.part=name
        x=(x1+x2)/2;y=(y1+y2)/2;w=x2-x1;d=y2-y1
        if name=='School':
            m.box('ClayField',(x,y,z-.062),(w,d,.117))
            # Lighter paving along the routes, bordered orchard beds beyond it.
            for xa,xb,ya,yb in [(-96.6,-49.61,-110.,-103.93),(-75.7,-68.3,-120.,-97.),
                  (-59.1,-53.21,-141.,-98.52),(-96.2,-60.1,-115.,-110.),(-96.,-84.,-105.,-96.74),
                  (-97.,-52.,-145.,-139.9),(-85.,-60.,-102.,-92.6)]:
                m.box('Gritstone',((xa+xb)*.5,(ya+yb)*.5,z-.025-m.rng.uniform(.0,.009)),(xb-xa,yb-ya,.074))
            continue
        m.box('Brick',(x,y,z*.5-.188),(w-.104,d-.104,z+.216))
        m.box('Gritstone',(x,y,z-.103),(w+.02,d+.02,.192))
        for a,L,span in [(0,w,d),(90,d,w),(180,w,d),(-90,d,w)]:
            f=tr(x,y,z,a)
            m.box('Stone',f(L/2,0,-.14),(.268,span+.103,.283),a)
            m.box('Brick',f(L/2-.038,0,-.354),(.118,span+.02,.131),a)
            for j in arc(-span/2,span/2,max(2,int(span/2.18))):
                m.box('Grey',f(L/2+.023,j,-.132),(.238,.046,.278),a)
                if z>=3.:
                    m.box('Brick',f(L/2-.298,j,-z*.5-.21),(.706,.574,z-.434),a)
                    m.box('Stone',f(L/2,j,-.527),(.216,.684,.269),a)
    m.part='North bench'
    m.box('Deck',(-110.48,-112.605,7.96),(3.49,3.21,.38))
    # Pegged oak boards and a continuous handrail around the half-landing.
    # Both stair openings and the 2.8 m traverse come from school_edges.
    m.box('Timber',(-89.345,-99.705,5.018),(5.05,2.49,.255))
    for j in range(14):
        m.box('Deck' if j%4 else 'Elm',(-89.345,-100.95+(j+.5)*2.49/14,5.164),
              (5.05,2.49/14-.003,.052))
    for x in (-91.651,-87.039):
        m.post('Stone',x,-98.68,.005,.31,.201,8)
        m.post('Grey',x,-98.68,.26,.122,.167,8)
        m.post('Elm',x,-98.68,.363,4.603,.129,10)
        m.ring('Brass',(x,-98.68,.51),.13,.017,12,Z)
        m.box('OldLacquer',(x,-98.68,4.81),(.41,.414,.191))
        m.beam('Elm',(x,-98.68,3.76),(x,-99.71,4.963),.146,.144)
        m.beam('Elm',(x,-98.68,3.76),((x-89.345)*.5,-98.68,4.963),.146,.144)
    joins=set()
    for a,b in pl.school_edges():
        if a[2]!=b[2]:continue   # the inclined rails are made with their steps
        a,b=V(a),V(b)
        across=(b-a).normalized()
        n=max(1,ceil((b-a).length/1.43))
        for i in range(n+1):
            p=a.lerp(b,i/n)
            address=tuple(round(v,3) for v in p)
            if address in joins:continue
            joins.add(address)
            if p.z>7. and (abs(p.x+96.19)<.01 or abs(p.x+85.31)<.01):continue
            m.post('Vermilion',*p,.994,.088,8)
            m.post('Brass',*p,.096,.103,8)
            m.post('Brass',*(p+Z*.861),.042,.094,8)
            m.melon('Brass',p+Z*1.016,.084,.084,.115,7,4)
        for h in (.132,.572,.94):
            m.beam('Vermilion',a+Z*h,b+Z*h,.156,.106)
        for i in range(n):
            c=a.lerp(b,(i+.5)/n)
            for sign in (-1,1):
                v=across*sign*min(.177,.24*(b-a).length/n)
                m.beam('OldLacquer',c+v+Z*.166,c+v+Z*.904,.049,.053)
                for h in (.184,.528):
                    m.beam('Elm',c+v+Z*.356,c+Z*h,.039,.039)
            m.ring('Brass',c+Z*.745,.075,.014,12,across.cross(Z))
    m.box('Timber',(-90.75,-112.5,pl.READ_TOP-.187),(11.1,11.82,.371))
    for yy in arc(-118.35,-106.65,56):
        m.box(m.rng.choice(['Elm','Oak','Timber']),(-90.75,yy,pl.READ_TOP-.024),(11.1,.201,.052))
    for i in (-1.,1.):
        x=-90.75+5.44*i
        for p in arc(-118.,-106.7,7):
            m.post('Vermilion',x,p,pl.READ_TOP,1.005,.078,8)
            m.melon('Brass',(x,p,pl.READ_TOP+1.),.086,.086,.086)
        for h in [.21,.67,.958]:m.beam('Vermilion',(x,-118.,pl.READ_TOP+h),(x,-106.71,pl.READ_TOP+h),.11,.094)
    # Treads sit just below their capsule ramps. Covered bridges are
    # suspended across the streambed and bear little oil lamps on the beam.
    for mode,a,b,width in list(pl.LINKS)+[('ladder',i,j,2.22) for i,j in pl.LADDERS]:
        dx,dy,yaw,run=pl.step(a,b)
        along=V((dx,dy,0.));side=V((-dy,dx,0.))
        stone=mode in ('stone','tower')
        rise=b[2]-a[2]
        n=max(1,round(max(abs(rise)/.176,run/(.54 if stone else .327))))
        step=run/n;h=rise/n
        def p(t,y=0.,z=0.):return mid(a,b,t)+y*side+z*Z
        k='Gritstone' if stone else 'Oak'
        m.part='Treads'
        m.beam('Brick' if stone else 'Timber',p(0,0,-.255),p(1,0,-.255),width,.25)
        for i in range(n):
            m.box(k if i%4 else ('Grey' if stone else 'Deck'),p(i/n)+along*step*.5-Z*.052,
                  (step+.011,width,.121),yaw)
            if h>.002:
                m.box('Stone' if stone else 'Elm',p(i/n)+along*.025-Z*(h/2+.008),(.053,width,h+.02),yaw)
            if i%6==0 and not stone:m.box('Elm',p(i/n,0,-.386),(.183,width+.516,.203),yaw)
        for s in (-1,1):
            v=(width*.5-.11)*s
            m.beam('Stone' if stone else 'Elm',p(0,v,-.215),p(1,v,-.215),.23,.504)
            if mode=='tower':continue
            for t in arc(.023,.977,max(2,int(run/.879))):
                m.post('Stone' if stone else 'Vermilion',*p(t,v,-.212),1.23,.088,8)
                m.post('Grey' if stone else 'Brass',*p(t,v,.86),.051,.094,8)
                m.melon('Grey' if stone else 'Brass',p(t,v,1.016),.084,.084,.115,7,4)
            for height in (.132,.572,.94):
                m.beam('Grey' if stone else 'Vermilion',p(0,v,height),p(1,v,height),.156,.106)
            if stone:
                # Stepped cheeks down to the local rock.
                for i in range(max(1,round(run/1.38))):
                    count=max(1,round(run/1.38))
                    z=a[2]+i/count*rise
                    if z>.5:m.box('Brick',p((i+.5)/count,v-.32*s,-(z+.21)/2),(.986*run/count,.599,z-.3),yaw)
            elif mode=='wood':
                count=max(1,int(run/4.1))
                for i in range(count+1):
                    t=.043+.914*i/count
                    q=p(t,v)
                    m.post('Elm',*p(t,v,-q.z-.09),q.z+.15,.17,10)
                    m.beam('Vermilion',p(t,v,-1.76),p(min(1.,t+.104),v,-.3),.19,.21)
                    m.beam('Vermilion',p(t,v,-1.76),p(max(0.,t-.104),v,-.3),.19,.21)
                    base(m,*q,3.25,.142,True)
                    m.box('Jade',p(t,v,2.91),(.385,.442,.14),yaw)
                    if s==1:m.beam('Vermilion',p(t,v+.38,3.17),p(t,-v-.38,3.17),.206,.201)
                    if i<count:lantern(m,p(t+.33/count,v-s*.103,3.04),.536,.61,'Amber')
                m.beam('Jade',p(0,v,3.25),p(1,v,3.25),.223,.213)
                # Pitched covered galleries. Their roof has its own solid skin.
                for j in range(12):
                    lo=(width*.5+.591)*j/12.;hi=(width*.5+.591)*(j+1)/12.
                    w=(lo+hi)*.5
                    v0=w*s
                    m.beam('Tile',p(0,v0,4.18-.314*w),p(1,v0,4.18-.314*w),hi-lo+.09,.204)
                    m.rod('Glaze',p(0,lo*s,4.303-.314*lo),p(1,lo*s,4.303-.314*lo),.074,7)
                m.beam('Vermilion',p(0,(width*.5+.545)*s,3.998-.314*(width*.5+.545)),
                    p(1,(width*.5+.545)*s,3.998-.314*(width*.5+.545)),.197,.194)
        if mode=='wood':m.rod('Glaze',p(0,0,4.376),p(1,0,4.376),.146,9)
    return m

def soil(contact=False):
    m=Kit('RidgeContact' if contact else 'RidgeSoil')
    m.part='Valley and scarps'
    rows=[[V((x,y,pl.contour(x,y))) for y in arc(-150.3,-21.56,317)] for x in arc(-182.2,-97.36,207)]
    m.patch('Laurel',rows,True,True)
    if not contact:
        for column,row in enumerate(rows):
            for j,q in enumerate(row):
                x,y,z=q
                if j%4 or column%4 or m.rng.random()>.349 or z<1.311:continue
                if any(max(a-x,x-b,c-y,y-d)<2.671 for a,b,c,d,h in pl.TERRACES.values()):continue
                if any(min(a[0],b[0])-2.81<x<max(a[0],b[0])+2.81 and min(a[1],b[1])-2.81<y<max(a[1],b[1])+2.81 for _,a,b,_ in pl.LINKS):continue
                r=m.rng.uniform(.394,1.64)
                # Weathered strata face down the ravine. Keep the same
                # seeded order at the next survey node.
                mat=m.rng.choice(['Verdure','Laurel','Stone','KilnMoss'])
                noise=random.Random(937*column+12708*j)
                rings=[]
                angles=[i*tau/8.+noise.uniform(-.226,.226) for i in range(8)]
                radius=[noise.uniform(.837,1.058) for _ in angles]
                for h,s in [(-1.716,.72),(-.527,1.032),(.135,.881),(.393,.598)]:
                    rim=[]
                    for t,k in zip(angles,radius):
                        rim.append(q+r*V((cos(t)*k*s+.29*h,sin(t)*s*.794*k,
                                       h+sin(t+.23)*.093+noise.uniform(-.062,.062))))
                    rings.append(rim)
                m.profile(mat,rings,True,True)
                for i in range(3):
                    offset=V((m.rng.uniform(-1,1),m.rng.uniform(-1,1),.2))*r
                    # Root the ferns in the uphill joint of the rock.
                    # The toe continues below grade on the downhill side.
                    c=q+offset
                    c.z=pl.contour(c.x,c.y)-.112
                    high=max(.196,min(.46*r,q.z+.324*r-c.z))
                    m.rod('Bark',c-Z*.194,c+Z*high,.031,5,.014)
                    for l in range(16):
                        a=tau*l/16.+noise.uniform(-.2,.18)
                        t=V((cos(a),sin(a),0.))
                        b=c+Z*high*noise.uniform(.67,.986)
                        d=t*noise.uniform(.236,.54)*r+Z*noise.uniform(.062,.597)
                        leaf(m,noise.choice(['ElmSpray','FirSpray']),b,d,
                             noise.uniform(-.82,.73),d.length*noise.uniform(.136,.327))
        outcrops(m)
        return m
    for name in pl.HALLS:
        m.part=name
        x,y,z,yaw,w,d,r,temple=pl.roof_dims(name)
        f=tr(x,y,z,yaw)
        a=d*.5;b=w*.5;R=min(a,b*.87);hip=.72 if temple else .42
        def at(u,v):
            q=max(0.,1.-abs(u)/a)
            if abs(v)>b-R*hip:q=min(q,max(0.,(b-abs(v))/R))
            creep=knot((abs(v)-.64*b)/(.36*b))
            h=pl.elevation(name)+r*(.47*q+.53*q*q)+(1-q)**1.8*creep*creep*(.49 if temple else .235)
            return f(u,v,h+(.09 if temple else .067)+.204*max(0.,1.-abs(u)/.29))
        xs=sorted(set(arc(-a,a,24)+[-.286,0.,.286]))
        ys=sorted(set(arc(-b,b,24)+[b-R*hip,-b+R*hip]))
        m.patch('Tile',[[at(u,v) for v in ys] for u in xs],True)
    for mode,a,b,width in pl.LINKS:
        if mode!='wood':continue
        dx,dy,angle,l=pl.step(a,b);s=width*.5+.591
        m.patch('Tile',[[mid(a,b,t)+V((-dy*v,dx*v,4.353-.314*abs(v))) for v in (-s,0.,s)] for t in (0,1)])
    return m

def walls():
    m=Kit('CourtyardWalls')
    m.part='Unfired brick with tiled coping'
    for x,y,u,v,z,h in pl.WALLS:
        a,b=(x,y,z),(u,v,z)
        _,_,angle,l=pl.step(a,b)
        m.beam('Lime',V(a)+Z*h*.5,V(b)+Z*h*.5,.342,h)
        for height,d,w,k in [(.23,.435,.52,'Brick'),(.498,.469,.08,'Stone'),(h-.178,.433,.103,'Elm'),(h,.69,.19,'Tile'),(h+.122,.181,.15,'Glaze')]:
            m.beam(k,V(a)+Z*height,V(b)+Z*height,d,w)
        for i in range(round(l/.33)):
            c=mid(a,b,i/round(l/.33))+Z*(h+.082)
            m.box('Glaze',c,(.103,.721,.091),angle)
        for t in arc(0.,1.,max(1,round(l/4.75))):
            c=mid(a,b,t)
            m.box('Brick',c+Z*h*.49,(.389,.47,h*.982),angle)
            m.box('Stone',c+Z*.769,(.489,.55,.164),angle)
    for name,(x,y,z,w,d,e) in pl.HALLS.items():
        if name!='Books':continue
        for a,L,span in [(0,w,d),(180,w,d),(90,d,w),(-90,d,w)]:
            f=tr(x,y,z,a);gap=min(4.62,span*.53)
            def p(u,v,h):return f(L/2+u,v,h)
            for k in (-1,1):
                size=(span-gap)*.5
                lattice(m,p(0,k*(size+gap)*.5,0.),a,size,e-.338,False)
                for i in (gap*.5+.084,span*.5):base(m,*p(0,k*i,0.),e-.334,.214,False)
            m.box('Ink',p(0,0,e-.778),(.361,gap+.15,.893),a)
            m.box('Jade',p(.03,0,e-.447),(.588,span,.314),a)
            if a==0:plaque(m,NAMES[name],p(.287,0,e-.827),a,.755)
    return m

def cloisters():
    m=FittedKit('Cloisters')
    for x,y,a,title in [(-49.58,-106.84,0,'汴水书院'),(-116.,-21.436,90,'叠翠寺'),
                         (-97.,-112.5,0,'问山'),(-116.,-120.59,90,'经藏')]:
        m.part=title
        # Only the lower gates have a full ceremonial lintel.
        z=0 if title in ('汴水书院','叠翠寺') else (2.68 if a==0 else 15.54)
        f=tr(x,y,z,a)
        for k in (-1,1):
            base(m,*f(0,k*2.962,0),4.956,.271,True)
            lantern(m,f(.54,k*2.218,4.053),.728,.926,'Amber')
            for q in (-1,1):
                m.box('Jade',f(q*.34,k*2.951,3.99),(.744,.464,.2),a)
                m.beam('Madder',f(q*.371,k*2.962,4.11),f(q*.582,k*3.941,4.549),.148,.209)
        m.box('Vermilion',f(0,0,4.62),(.683,8.21,1.189),a)
        m.box('Jade',f(0,0,4.066),(.73,8.58,.181),a)
        m.box('Burnished',f(0,0,4.138),(.752,8.68,.051),a)
        plaque(m,title,f(.408,0,4.636),a,.712)
        plaque(m,title,f(-.408,0,4.636),a+180.,.712)
        for s in (-1.,1.):
            for i in arc(-4.68,4.68,43):
                q=[f(s*1.664*t,i,5.787-1.161*t+.617*t**2+.386*knot((abs(i)-3.412)/1.272)**2) for t in arc(0.,1.,6)]
                m.pipe('Glaze',q,.081,6)
                if i> -4.665:m.patch('Tile',[q,[p-V((-sin(radians(a)),cos(radians(a)),0))*.226-Z*.066 for p in q]],False,s==1.)
        m.beam('Tile',f(0,-4.734,5.85),f(0,4.734,5.85),.299,.24)
    # Open-sided reading and conversation bays. Cross exits remain clear.
    for x,y,z,l,w,a in [(-84.56,-140.99,.015,14.61,2.384,0.),(-52.41,-115.02,.015,8.558,2.291,90.),
                         (-103.,-59.82,3.,8.61,2.72,0.),(-131.76,-98.,9.2,8.76,2.68,90.),
                         (-171.53,-88.32,15.2,11.71,2.81,90.),(-153.25,-142.4,pl.BASE,9.761,3.12,0.)]:
        soffit(m,(x,y,z),l,w,a,3.37)
        f=tr(x,y,z,a)
        for s in (-1,1):
            for u in arc(0,w*.5+.626,9):
                m.beam('Tile',f(-l*.5-.45,s*u,4.201-u*.31),f(l*.5+.45,s*u,4.201-u*.31),.334,.194)
                m.rod('Glaze',f(-l*.5-.45,s*u,4.31-u*.31),f(l*.5+.45,s*u,4.31-u*.31),.064,7)
            lantern(m,f(s*l*.37,0,3.415),.701,.661)
    return m

def tree(m,x,y,z,i):
    m.part='Prayer elm'
    r=m.rng
    trunk=[V((x+u,y+v,z+h)) for u,v,h in [(0,0,-.112),(-.04,.08,.596),(0,0,1.55),(.12,-.145,2.183),(.26,.12,3.429),(.01,.217,4.881)]]
    m.pipe('Bark',trunk,[.413,.376,.314,.275,.227,.151],15)
    for n in range(8):
        a=n*tau/8+.331*i+r.uniform(-.26,.29)
        f=V((cos(a),sin(a),0))
        m.rod('Bark',trunk[1]-Z*.086,trunk[0]+Z*.146+f*r.uniform(.838,1.435),.18,8,.036)
        p=trunk[r.choice([3,4,4,5])]
        h=p+f*r.uniform(.9,1.824)+Z*r.uniform(.33,1.21)
        l=h+f*r.uniform(.797,2.12)+Z*r.uniform(.43,1.279)
        m.pipe('Bark',[p,h,h.lerp(l,.33),l],[.169,.124,.11,.047],10)
        for j in range(6):
            w=V((r.uniform(-.717,.717),r.uniform(-.65,.65),r.uniform(-.084,.929)))
            leaf=l+w
            m.rod('Bark',mid(h,l,.74),leaf,.038,6,.009)
            tint='ElmSpray' if i%4 else 'Kerria'
            crown(m,3814+1102*i+n*19+j,leaf,r.uniform(.661,1.128),tint,12)
        for j in range(4):
            t=(j+.6)*.21
            o=mid(h,l,t)
            length=r.uniform(.56,1.733)
            w=r.uniform(.039,.084)
            mat=r.choice(['Madder','Sealed','Cinnabar','Tabard'])
            m.ring(mat,o,.136-.067*t,.022,9,(l-h).normalized())
            p=[]
            for u in arc(0.,1.,15):
                g=o+V((.27*u**2+.043*sin(2*tau*u+j),.082*cos(1.74*tau*u+i)*u,-u*length))
                p.append([g+V((cos(a+2*u)*v*w,sin(a+2*u)*v*w,0.)) for v in (-1.,1.)])
            m.patch(mat,p,True);m.patch(mat,p,True,True)
            m.rod('WovenGold',*p[-2],.011,5)
            if j%3==0:m.box('Oak',mid(*p[-1],.5)-Z*.118,(.156,.034,.251),degrees(a))
def prune_elms(m,start,x,y,z):
    # Restrict each crown to the open side of a plane separating the
    # trunk and its nearest hall. A soft limit keeps the leaf tips distinct.
    for name,(a,b,base_z,w,d,e) in pl.HALLS.items():
        if z>=base_z+e+1. or z+10.<base_z:continue
        u=max(a-.5*w,min(a+.5*w,x))-x
        v=max(b-.5*d,min(b+.5*d,y))-y
        dist=hypot(u,v)
        if dist>7.5:continue
        assert dist>1.74,(name,x,y)
        u/=dist;v/=dist
        limit=dist-.55
        falloff=min(1.13,.48*limit)
        for j in range(start,len(m.v)):
            # Vertices are stored after reflection into Blender's Y axis.
            px,py,pz=m.v[j]
            t=(px-x)*u+(-py-y)*v-(limit-falloff)
            if t<=0:continue
            offset=t*t/(t+falloff)
            m.v[j]=(px-offset*u,py+offset*v,pz)

def edging(m):
    """Shade-tolerant grasses, small river stones and windrows of leaves."""
    r=random.Random(41381)
    m.part='Garden underplanting'
    for beds,bed in ((pl.TREES,.388),(pl.WILLOWS,.239)):
        for x,y,z in beds:
            for j in range(32):
                a=tau*(j+r.uniform(-.37,.37))/32.
                p=V((x,y,z+bed))+V((cos(a),sin(a),0.))*r.uniform(.82,1.183)
                if j%4==2:
                    m.melon(r.choice(['Stone','Grey','Gritstone']),p+Z*.071,.114,.087,.064,8,4)
                    continue
                for k in range(r.randint(3,7)):
                    t=a+k*2.363
                    toward=V((cos(t),sin(t),0.))
                    across=Z.cross(toward)
                    span=r.uniform(.17,.367)
                    w=r.uniform(.011,.028)
                    q=p+toward*span*.124
                    # A gently arched leaf with a folded rib and a tapered
                    # edge. Both sides share one shading surface. Duplicating
                    # reversed faces used to leave black, flashing tips.
                    bend=r.uniform(.48,.923)
                    r.choice(range(5))  # preserve the neighbouring stones
                    rows=[]
                    for t in (0.,.277,.49,.709,.865,1.):
                        mid=q+toward*span*(.077*t+.784*t*t)+Z*span*(1.76*t-(1.76-bend)*t*t)
                        width=w*(.37+.646*sin(3.37*t))*(1.-.789*t**4)
                        fold=Z.cross(across)*(.204*width)+Z*(.314*width)
                        rows.append(m.ids([mid-across*width,mid+fold,mid+across*width]))
                        if len(rows)>1:
                            s=prev
                            for h in (0,1):
                                m.face('HermitageGrass',[rows[-2][h],rows[-2][h+1],rows[-1][h+1],rows[-1][h]],
                                       [(s,h*.5),(s,h*.5+.5),(t,h*.5+.5),(t,h*.5)],True)
                        prev=t
            # Scatter only onto an exposed terrace, never onto empty air,
            # thresholds, adjacent treads or the occupied part of a shrine.
            for j in range(57):
                a=r.uniform(0,tau)
                radius=1.41+2.22*r.random()**2
                x0=x+radius*cos(a);y0=y+radius*sin(a)
                if any(abs(x0-cx)<w*.5+.214 and abs(y0-cy)<d*.5+.214 for cx,cy,_,w,d,h in pl.HALLS.values()):continue
                if not any(x1+.27<x0<x2-.27 and y1+.27<y0<y2-.27 and abs(z-top)<.1 for x1,x2,y1,y2,top in pl.TERRACES.values()):continue
                p=V((x0,y0,z+(.016 if z<1. else .003)))
                a+=r.uniform(0.,2.64)
                tip=V((cos(a),sin(a),0.))*r.uniform(.039,.094)
                side=Z.cross(tip)*r.uniform(.263,.489)
                ring=m.ids([p-tip,p-side-Z*.003,p+tip+Z*.004,p+side+Z*.002])
                key=r.choice(['Loquat','Reed','Russet','Ochre','Bark','KilnMoss'])
                m.face(key,ring[:3]);m.face(key,[ring[0],ring[2],ring[3]])

def wishes():
    m=Kit('Supplications')
    for i,(x,y,z) in enumerate(pl.TREES):
        # Raised stone beds keep the roots entirely off the paving.
        m.lathe('Brick',(x,y,z),[(0,1.372),(.32,1.372),(.393,1.449),(.441,1.448),(.441,1.318),(.337,1.242)],12)
        m.lathe('Bark',(x,y,z),[(.31,1.311),(.412,1.28),(.49,.471)],16)
        m.ring('Grey',(x,y,z+.207),1.371,.039,24)
        start=len(m.v)
        tree(m,x,y,z+.341,i)
        prune_elms(m,start,x,y,z)
        if i==1:
            # A low cut bough that can be reached without entering the bed.
            a=V((x,y,z+1.907));b=a+V((-.2,-1.05,-.12));end=b+V((-.22,-.35,.11))
            # Continuous tapered bark through the elbow of the bough.
            m.pipe('Bark',[a,a.lerp(b,.17)-Z*.012,a.lerp(b,.884),b,
                           b.lerp(end,.242),b.lerp(end,.839),end],
                   [.144,.118,.081,.076,.069,.054,.047],15)
            heel=a.lerp(b,.726)
            tip=heel+V((-.083,-.082,.187))
            m.pipe('Bark',[heel,heel.lerp(tip,.637)+Y*.033,tip],[.06,.038,.023],9)
            for u in (.1,.42,.84):
                c=mid(a,b,u)
                m.ring('Cinnabar',c,.133-.047*u,.014,18,(a-b).normalized())
                m.rod('Madder',c,c-Z*(.5+.23*u),.021,7,.037)
                m.box('Timber',c-Z*(.583+.23*u),(.128,.037,.179))
    # Off the stone walks, or anchored inside a separate unpaved bed.
    for x,y,z in pl.WILLOWS:
        m.lathe('Brick',(x,y,z),[(0,1.241),(.17,1.252),(.27,1.339),(.294,1.262),(.267,1.019)],12)
        m.lathe('Bark',(x,y,z),[(.211,1.17),(.278,1.163),(.321,.411)],14)
        m.ring('Stone',(x,y,z+.241),1.291,.052,24)
    for i,(x,y,z) in enumerate(pl.BURNERS):
        m.part='Lion-foot censer'
        c=V((x,y,z))
        m.lathe('Grey',c,[(0,.966),(.124,.944),(.176,.759),(.248,.792)],16)
        for a in arc(0,tau,3)[:-1]:
            f=V((cos(a),sin(a),0))
            m.rod('Brass',c+f*.521+Z*.22,c+f*.412+Z*.934,.094,9,.071)
            m.melon('Brass',c+f*.521+Z*.29,.12,.122,.083,9,4)
        m.lathe('Brass',c,[(.609,.324),(.702,.57),(.918,.733),(1.132,.735),(1.156,.756),(1.193,.776),(1.228,.667),(1.082,.624)],32)
        for h,r in ((.77,.643),(1.089,.736),(1.192,.764)):
            m.ring('Burnished',c+Z*h,r,.027,36)
        for j in range(26):
            a=j*tau/26;f=V((cos(a),sin(a),0))
            m.melon('Burnished',c+f*.712+Z*.935,.042,.042,.093,5,4)
        for s in (-1,1):
            m.pipe('Brass',[c+X*(s*r)+Z*h for r,h in ((.636,.92),(.915,1.255),(.946,1.573),(.887,1.633),(.782,1.547))],.054,8)
        m.lathe('Haze',c,[(1.071,.636),(1.151,.668),(1.19,.364)],24)
        for j in range(43):
            t=m.rng.uniform(0,tau);r=m.rng.uniform(.046,.552)
            q=c+V((cos(t)*r,sin(t)*r,1.12));p=q+V((.18*cos(t),.153*sin(t),m.rng.uniform(.216,.742)))
            m.rod('Madder' if j%2 else 'Hemp',q,p,.008,5)
            m.rod('WickRed',p,p+Z*.016,.011,5)
    edging(m)
    for name,(a,b,z,w,d,e) in pl.HALLS.items():
        # Check the rendered bark, fronds, stonework and incense, including
        # the wall thickness. The cylinder test in the game covers visitors.
        for u,v,h in m.v:
            if z<h<z+e and abs(u-a)<.5*w+.146 and abs(-v-b)<.5*d+.146:
                raise ValueError(f'Planting or censer inside {name} at {u:g}, {-v:g}, {h:g}')
    return m

def book(m,x,y,z,a,s=1.,open_book=False):
    q=tr(x,y,z,a)
    m.box('Reserve',q(0,0,.021*s),(.305*s,.233*s,.041*s),a)
    if not open_book:
        m.box('Cream',q(0,.005*s,.02*s),(.312*s,.215*s,.031*s),a)
        m.box('Cloud',q(0,-.051*s,.044*s),(.214*s,.052*s,.004),a)
        for i in range(4):m.box('Hemp',q((i-1.5)*.073*s,-.106*s,.021*s),(.006,.019,.048*s),a)
        return
    from bian_studio import textleaf
    for k in [-1.,1.]:
        m.box('Cream',q(0,k*.113*s,.052*s),(.302*s,.226*s,.018*s),a)
        key=(abs(int(x*11+y*7))+int(k>0))%10
        u=V((sin(radians(a)),-cos(radians(a)),0.))
        v=V((-cos(radians(a)),-sin(radians(a)),0.))
        textleaf(m,key,q(0,k*.113*s,.064*s),u,v,.216*s,.296*s)

def paper(m,x,y,z):
    m.lathe('Ink',(x,y,z),[(.0,.084),(.027,.093),(.034,.071),(.024,.063)],16,.715)
    m.melon('Tea',(x,y,z+.026),.059,.038,.006,14,4)
    p=V((x+.064,y+.029,z+.037))
    m.rod('Bamboo',p,p+V((-.173,.163,.031)),.007,7)
    m.rod('Ink',p,p+V((.028,-.031,-.028)),.009,7,.003)
    m.rod('Timber',(x-.17,y,z),(x-.17,y,z+.152),.057,10)
    for i in range(5):
        a=i*tau/5;q=V((x-.17,y,z+.052));v=q+V((.079*cos(a),.078*sin(a),m.rng.uniform(.227,.342)))
        m.rod('Bamboo',q,v,.0072,6);m.rod('Charred',v,v+Z*.033,.009,6,.003)
def candle(m,p,s=1.):
    c=V(p)
    t=.5+.5*sin(33.23*c.x+21.66*c.y+8.136*c.z)
    h=.424+.183*t
    m.lathe('Brass',c,[(a*s,r*s) for a,r in [(0,.123),(.016,.129),(.037,.109),
        (.044,.118),(.053,.092),(.094,.047),(.154,.03),(.171,.044),(.18,.042),
        (.216,.099),(.229,.133),(.239,.133),(.234,.104),(.223,.066),(.222,.014)]],20)
    m.ring('Burnished',c+Z*.238*s,.131*s,.0048*s,20)
    m.lathe('Cinnabar',c,[(a*s,r*s) for a,r in ((.221,.062),(.248,.063),(h-.037,.062),
        (h-.016,.061),(h,.064),(h+.004,.053),(h-.015,.038),(h-.021,.011))],19)
    wax=c+Z*h*s
    # Glossy pooled wax around the wick, solid runs down one side.
    for j in range(3):
        a=j*2.391+t*8.9
        d=V((cos(a),sin(a),0))
        top=wax+d*.059*s
        tail=top-Z*s*(.058+.094*(.5+.5*sin(3.37*j+t*21)))+d*.003*s
        m.pipe('WickWax',[top,mid(top,tail,.52),tail],[.011*s,.007*s,.006*s],7)
        m.melon('WickWax',tail,.007*s,.007*s,.015*s,8,4)
    m.melon('WickWax',wax-Z*.013*s,.044*s,.044*s,.006*s,16)
    m.rod('Ink',wax-Z*.021*s,wax+Z*.029*s,.0048*s,8)
    oil_tip(m,wax+Z*.013*s,s*.911)

def furniture(m,t,monastery):
    x,y,z,w,d,h=t
    if not monastery and y<-101.:
        from bian_brushroom import lesson,lectern
        (lectern if w>2. else lesson)(m,t)
        return
    m.part='Offering table' if monastery else 'Desk'
    k='OldLacquer' if monastery else 'Elm'
    if abs(h-3.45)<.01:
        # SoundingBronze is a separate PBR mesh. Suspend the open dragon
        # crown from the lintel by two forged straps and a 71 mm pin.
        a=V((x,y,z+3.7955))
        m.rod('Iron',a-X*.468,a+X*.468,.0355,19)
        for s in (-1,1):
            p=a+X*(s*.392)
            m.ring('Iron',p,.055,.021,22,X)
            m.rod('Burnished',p+X*(s*.024),p+X*(s*.061),.071,21,.047)
            m.box('Iron',p+Z*.52525,(.049,.114,1.0065))
            m.box('Iron',p+Z*1.0595,(.065,.409,.066))
            for side in (-1,1):
                q=p+Y*(side*.188)
                m.box('Iron',q+Z*.8685,(.081,.033,.434))
                for drop in (.7665,.9405):
                    m.rod('Brass',q+Z*drop,q+Z*drop+Y*(side*.037),.023,12)
            m.box('Iron',p+Z*.6625,(.066,.398,.041))
        m.box('Cinnabar',(x,y,z+4.664),(5.071,.337,.356))
        # Brace the bell to either side. Leave the striker's travel free.
        for s in [-1,1]:
            base(m,x-2.192,y+s*.842,z,4.52,.179,True)
            base(m,x+2.192,y+s*.842,z,4.52,.179,True)
            m.box('Vermilion',(x+s*2.192,y,z+4.45),(.288,2.373,.272))
        for s in [-1,1]:
            brace=V((x+s*2.192,y+.842,z+4.3))
            high=brace+V((-s*.724,.911,0))
            m.beam('Elm',brace,high,.085,.093)
            m.beam('Elm',brace-Z*.41,high*.62+brace*.38,.066,.073)
            lantern(m,high,1.21,.76,'Amber')
        m.box('Timber',(x+2.94,y,z+5.78),(4.594,.231,.35))
        for q in (1.7,4.):
            m.beam('Vermilion',(x+q,y-1.43,z+6.916),(x+q,y,z+5.78),.164,.241)
            m.beam('Vermilion',(x+q,y+1.43,z+6.916),(x+q,y,z+5.78),.164,.241)
        return
    m.box(k,(x,y,z+h-.059),(w,d,.117))
    m.box('Oak',(x,y,z+h-.009),(w-.086,d-.086,.019))
    for u in [-1,1]:
        m.box('Brass',(x,y+u*d*.49,z+h-.048),(w,.033,.018))
        for v in [-1,1]:
            cx=x+u*(w*.5-.133);cy=y+v*(d*.5-.11)
            m.box(k,(cx,cy,z+h*.46),(.104,.104,h*.92))
            m.box('Brass',(cx,cy,z+.075),(.113,.113,.052))
            m.beam(k,(cx,cy,z+h-.331),(cx-.293*u,cy,z+h-.088),.062)
        m.box(k,(x,y+u*(d*.5-.11),z+h-.186),(w-.18,.095,.144))
    if not monastery:
        if y>-101.:
            for i in (-1,1):
                m.lathe('Celadon',(x+i*.312,y,z+h),[(0,.047),(.043,.068),(.094,.074),(.102,.075)],16)
                m.melon('Tea',(x+i*.312,y,z+h+.093),.071,.071,.007,12,4)
            m.lathe('FiredClay',(x,y+.22,z+h),[(0,.079),(.113,.124),(.184,.076),(.203,.082),(.233,.011)],24)
            m.ring('Bark',(x,y+.22,z+h+.219),.142,.014,19,Y)
            return
        raise AssertionError('unbound school desk')
    # Only the altar in the main hall has a symmetrical votive setting.
    from bian_housebook import replace_service
    if replace_service(m,t):return
    for s in (-1,1):
        for i in range(4):
            candle(m,(x+s*(w*.5-.247-i*.297),y+.22,z+h+.018),.96+.418*m.rng.random())
        p=x+s*(w*.5-.72)
        m.lathe('Burnished',(p,y-.244,z+h),[(0,.112),(.169,.059),(.243,.289),(.276,.328)],16)
        for i in range(7):
            a=i*tau/6.
            m.melon('Orange' if s>0 else 'Peach',(p+cos(a)*.204*(i<6),y-.244+sin(a)*.173*(i<6),z+h+.341+.043*(i>=6)),.102,.102,.101,9,5)
    m.lathe('Brass',(x,y,z+h),[(0,.182),(.091,.154),(.206,.284),(.389,.229),(.444,.259)],20)

def cabinet(m,x,y,z,yaw,n=3):
    f=tr(x,y,z,yaw)
    m.part='Bookcase'
    m.box('Charred',f(-.237,0,1.309),(.076,1.1*n,2.61),yaw)
    for j in range(6):
        m.box('Elm',f(0,0,.119+.482*j),(.561,1.109*n,.059),yaw)
        if j==5:break
        for col in range(n):
            k=(col+.5-n*.5)*1.1
            m.box('Oak',f(0,k+.52,1.283),(.549,.063,2.54),yaw)
            count=m.rng.randint(2,6)
            for i in range(count):
                p=f(.011,k+.165+.037*sin(i),.171+.482*j+i*.065)
                m.box(m.rng.choice(['Ink','Reserve','Tabard','Woad','Oak']),p,(.381,.495,.063),yaw+.63*i)
                m.box('Hemp',p+V((cos(radians(yaw)),sin(radians(yaw)),0))*.189,(.009,.451,.043),yaw)
            for i in range(3):
                p=f(0,k-.338+i*.114,.213+.482*j)
                m.rod('Cream',p,p+Z*.352,.051,8)
                m.rod('Timber',p+Z*.336,p+Z*.379,.027,7)
                m.rod('Cinnabar',p+Z*.143,p+Z*.172,.053,8)
    m.box('Oak',f(0,-.55*n,1.283),(.549,.066,2.559),yaw)
def hanging(m,origin,u,w,h,dye,pledge=False,stitch=False):
    # Front at u cross down. The pattern follows the pleats on both sides.
    m.part='Brocade'
    o=V(origin)
    n=Z.cross(u)
    waves=2 if pledge else 12
    def at(x,d,t=0.):
        bow=.011*(1.+d/h)*cos(tau*waves*x/w+.57*d)+.013*sin(tau*x/w+.79*d)
        return o+u*x-Z*d+n*(t+bow)
    def stripe(x1,x2,top,end,k,pad,div):
        for side in (1.,-1.):
            rows=[[at(x,d,pad*side) for x in arc(x1,x2,div)] for d in arc(top,end,max(1,round((end-top)*3)))]
            m.patch(k,rows,True,side<0.)
    stripe(-.5*w,.5*w,0.,h,dye,.003,4*waves)
    for sign in (-1,1):
        a,b=sorted([.405*w*sign,.46*w*sign])
        stripe(a,b,0.,h,'Brass',.011,3)
    for d in (.071,h-.154):
        stripe(-.47*w,.47*w,d,d+.046,'Burnished',.015,4*waves)
    for i in range(5):
        x=.177*(i-2)*w
        p=at(x,h-.012)
        t=(.31-.054*abs(i-2)) if pledge else .162
        m.rod('Brass',p,p-Z*.049,.022,6)
        m.rod('Ochre' if i%2==0 else 'Sealed',p-Z*.04,p-Z*t,.012,7,.041)
    if stitch:
        from bian_doorheads import altar_lace
        altar_lace(m,at,w,h)
    # A small eight-petal rosette with a lozenge above and below.
    if not pledge:return
    m.rod('Elm',o-u*(.5*w+.147),o+u*(.5*w+.147),.038,10)
    for s in (-1.,1.):
        m.rod('Burnished',o+s*u*(.5*w+.114),o+s*u*(.5*w+.19),.058,8)
        d=h*.49
        r=min(w*.306,h*.209)
        def flower(a,b):
            return at(a*r,d-b*r,s*.027)
        for i in range(8):
            a=i*pi/4
            pts=[flower(cos(a)*x+sin(a)*y,sin(a)*x-cos(a)*y)
                 for x,y in ((.12,0),(.43,.192),(.704,.195),(1.,0),(.704,-.195),(.43,-.192))]
            m.pipe('Burnished',pts,.013,4,n,True)
        for t in (-1.,1.):
            m.pipe('Burnished',[flower(0,t*1.36),flower(.168,t*1.59),flower(0,t*2.19),
                                 flower(-.168,t*1.59)],.012,4,n,True)
    m.rod('Jade',at(0,h*.49,-.049),at(0,h*.49,.049),.093,12)

def ritual_furnishings(m):
    # Thin rush pads above the flagstones. Leave both processional axes clear.
    def mat(x,y,z,s):
        m.part='Rush braid'
        c=V((x,y,z+.031))
        m.lathe('Straw',c,[(0,.39*s),(.022,.39*s),(.034,.31*s),(.037,.14*s)],20)
        for r,key,t in [(.381,'Sealed',.024),(.328,'Brass',.029),(.266,'Loquat',.032),(.151,'Loquat',.035)]:
            m.ring(key,c+Z*t,r*s,.006 if r<.38 else .012,20)
    for s in (-1.,1.):
        for y in (-88.24,-86.38):
            for x in (1.59,3.02,4.45,5.88):
                mat(-116.+s*x,y,9.2,1.154)
        for k in (-1.,1.):
            for x in (4.5,5.84):
                mat(-116.+s*x,-50.+k*3.22,3.,1.046)
        # The rafters of the two halls lie on seven and eight equal bays.
        x=-116.+s*5.357143
        m.beam('Vermilion',(x,-55.96,10.388),(x,-44.04,10.388),.118,.142)
        for t in (-1.,1.):
            for a in (1.26,5.45):
                q=V((x,-50.+t*a,10.34))
                for b in (-1.,1.):m.rod('Brass',q+Y*b*.29,q+Y*b*.29-Z*.738,.014,6)
                hanging(m,q-Z*.731,Y,.89,2.85,'Sealed' if a>4. else 'Vermilion',True)
            lantern(m,(x,-50.+t*3.223,10.34),1.547,1.03)
            lantern(m,(-116.+s*1.785714,-50.+t*2.866,10.423),2.645,1.29)
        # Crossbars over the dais and above the front ranks of mats.
        for y in (-92.47,-85.75):
            m.beam('Elm',(-116.+s*3.44,y,19.179),(-116.+s*10.83,y,19.179),.181,.243)
            for a in (4.15,5.711,9.744):
                q=V((-116.+s*a,y,19.12))
                for b in (-1.,1.):m.rod('Brass',q+X*b*.32,q+X*b*.32-Z*1.304,.018,6)
                hanging(m,q-Z*1.298,X,1.152,4.263 if a>5. else 5.449,'Sealed' if a!=5.711 else 'Jade',True)
            lantern(m,(-116.+s*7.694,y,19.08),4.623,1.62)
    # A skirt of silk on the public side, flower jars, cymbal cups,
    # lamps, fruit, and sticks actually resting inside the table burner.
    x,y,z,w,d,h=next(t for t in pl.TABLES if t[0]==-116.)
    o=V((x,y,z+h))
    hanging(m,o+Y*(.5*d+.059)-Z*.014,X,w-.27,.812,'Sealed',stitch=True)
    m.box('Cinnabar',o+Y*.627-Z*.015,(w-.27,.162,.021))
    m.part='Bronze and celadon'
    for s in (-1.,1.):
        p=o+X*s*1.694-Y*.143
        m.lathe('Celadon',p,[(0,.133),(.06,.13),(.181,.193),(.342,.19),(.49,.078),(.651,.086),(.696,.127)],18)
        m.ring('Burnished',p+Z*.693,.132,.012,18)
        for k in range(3):
            a=(k-1)*.25
            b=p+V((a,.107*cos(k*4),1.285-.387*abs(a*3)))
            m.pipe('Laurel',[p+Z*.634,p+Z*.716+X*a*.26,b],.012,5)
            for j in range(8):
                t=j*pi*.25
                v=V((cos(t),sin(t),0))
                m.rod('Cream' if j%2 else 'Paper',b+v*.045,b+v*.121+Z*(.126+.053*(j%2)),.074,6,.012)
            m.melon('Ochre',b+Z*.079,.064,.064,.041,8,4)
        for i in range(3):
            c=o+X*(.508+i*.357)*s+Y*.302
            m.lathe('Brass',c,[(0,.086),(.068,.051),(.14,.119),(.16,.131)],14)
            m.rod('Ink',c+Z*.14,c+Z*.181,.008,6)
            oil_tip(m,c+Z*.169,.91)
    for s in (-1.,1.):
        m.pipe('Burnished',[o+X*r*s+Z*v for r,v in ((.253,.23),(.354,.27),(.341,.485),(.389,.541))],.019,7,Y)
    m.lathe('Haze',o,[(.431,.234),(.458,.194)],18)
    for j in range(17):
        q=o+V((.159*cos(j*2.867),.153*sin(j*2.867),.436))
        v=q+V((.093*cos(j*2.867),.071*sin(j*2.867),.344+.175*sin(3.726*j)))
        m.rod('Russet',q,v,.007,5)
        m.rod('WickRed',v,v+Z*.011,.008,5)

def fittings(monastery):
    m=FittedKit('HillFittings' if monastery else 'CollegeFittings')
    for t in pl.TABLES:
        if (t[0]<-97)==monastery:furniture(m,t,monastery)
    if monastery:
        for k,x,y,z,a,h,w in pl.FIGURES:
            if k=='WaterMoon':continue  # the rock seat and its own mount are in bian_grotto
            m.part='Lotus dais'
            r=w*.471
            m.lathe('Vermilion',(x,y,z),[(0,r),(.172,r),(.279,r*.83),(.378,r*.79),(.523,r),(.606,r*.946)],32)
            for v in (.106,.492):m.ring('Burnished',(x,y,z+v),r,.047,32)
            for i in range(32):
                d=V((cos(i*tau/32),sin(i*tau/32),0))
                m.melon('Brass',V((x,y,z+.364))+d*r*.857,.167,.167,.191,7,5)
            if k=='Vairocana':
                # Freestanding gilt and verdigris nimbus, open in the centre.
                centre=V((x,y-2.34,z+h*.78))
                for j in range(5):
                    m.ring('Burnished' if j%2==0 else 'Jade',centre,1.672+j*.103,.047,64,Y)
                for i in range(68):
                    t=tau*i/68.
                    d=V((cos(t),0,sin(t)))
                    m.rod('Burnished',centre+d*2.08,centre+d*(2.26+.22*(i%2)),.084,7,.009)
                for s in (-1,1):
                    for n in range(4):
                        candle(m,(x+s*(2.01+.177*n),y+1.12,z+.61),1.13+.48*n)
        ritual_furnishings(m)
        for layout in pl.chambers.BOOKCASES:
            if layout[0]<-97.:cabinet(m,*layout)
        for y in (-80.8,-103.2):
            for x in (-105.2,-126.87):
                base(m,x+.672,y,9.2,3.764,.123,True)
                m.beam('Elm',(x-.15,y,12.83),(x+.864,y,12.83),.147,.157)
                lantern(m,(x,y,12.81),1.182,1.104,'Paper')
    else:
        for layout in pl.chambers.BOOKCASES:
            if layout[0]>-97.:cabinet(m,*layout)
        for i in (-1.,1.):
            # Handscroll panels frame the open back door. Each brush
            # character is a mesh on silk with a hardwood roller and seal.
            verses=(('溪云浮砚水','庭树入书窗','问津须渡水','论道在人情') if i<0 else
                    ('一叶知春水','千帆入汴津','灯前思故旧','桥上见行人'))
            for j,line in enumerate(verses):
                x=-72.+i*(3.135+.582*(j if i>0 else 3-j))
                m.part='Couplet'
                m.box('Reserve',(x,-133.924,3.32),(.548,.043,3.194))
                m.box('Hemp',(x,-133.892,3.32),(.493,.026,2.592))
                for h0 in (1.718,4.922):
                    m.rod('Oak',(x-.287,-133.902,h0),(x+.287,-133.902,h0),.033,10)
                m.box('Cinnabar',(x-.118,-133.863,2.207),(.082,.012,.089))
                m.box('Hemp',(x-.114,-133.854,2.214),(.018,.009,.057))
                for k,c in enumerate(line):
                    pts,tris=letter(c)
                    vs=[V((x+u*.386,-133.872,4.304-.461*k+v*.386)) for u,v in pts]
                    idx=m.ids(vs)
                    for a,b,c0 in tris:
                        if (vs[b]-vs[a]).cross(vs[c0]-vs[a]).y<0:b,c0=c0,b
                        m.face('Ink',[idx[a],idx[b],idx[c0]])
            # Spun paper lanterns separate the wall and the shelves.
            lantern(m,(-72.+i*5.131,-133.337,6.383),2.941,.727,'Paper')
    return m

def author():
    for name in pl.HALLS:yield building(name)
    yield terraces()
    yield soil()
    yield soil(True)
    yield walls()
    yield wishes()
    yield cloisters()
    yield fittings(True)
    yield fittings(False)
    from bian_housebook import addition
    yield addition(FittedKit('StoneRecord'))
    yield mount(True)
    yield mount(False)
