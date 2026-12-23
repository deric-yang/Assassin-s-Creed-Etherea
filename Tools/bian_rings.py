"""The tide, pilgrim and mountain towers. All lengths use tower_forms.

The structures have different cross sections and load paths. The octagonal
belvederes have identical useful space around the last flight. Leave the first
bay of every belvedere open for the player's hands and the votive threads.
"""
from bian_mesh import *
from bian_garden import ray
from bian_goods import lamp
import bian_sutra as common
from bian_sutra import beam, joinery, lotus, disc
from tower_forms import PREFIX, SIDES, radius, ledges, sector
from math import tan

TIDE,CLOUD,CHAPTER=1,2,3


def facade(i,n,r):
    alpha=i*tau/n
    forward,side=ray(alpha),ray(alpha+pi*.5)
    foot=forward*r
    return lambda x,y,z:foot+forward*x+side*y+Z*z


def medallion(m,f,x,y,z,r,metal):
    centre=f(x,y,z)
    normal=f(1.,0,0)-f(0,0,0)
    m.ring(metal,centre,r,.059*r,23,normal)
    m.ring(metal,centre,.676*r,.078*r,14,normal)
    for a in range(8):
        def at(d):return f(x+.006,y+d*r*sin(tau*a/8.),z+d*r*cos(tau*a/8.))
        m.rod(metal,at(.118),at(.667),r*.068,5,r*.032)


def mold(m,n,r,z,h,key,shadow=.17):
    for i in range(n):
        beam(m,facade(i,n,r),key,-.5*shadow,0,z,shadow,2*r*tan(pi/n),h)


def prism(m,n,a,b,r0,r1,key):
    m.rod(key,(0,0,a),(0,0,b),r0/cos(pi/n),n,r1/cos(pi/n),False,pi/n)


def edge(m,sweep,j):
    n,outer,inner,z,rise,tip,order=sweep
    style=order in ('wave','beam')
    roof='Tile' if style else 'ChalkTower' if order=='chalk' else 'RustTower'
    strip='OldLacquer' if style else 'Stone' if order=='chalk' else 'Iron'
    trim='Jade' if style else 'Gritstone' if order=='chalk' else 'Brass'
    tiles=46 if n==4 else max(10,round(outer*tan(pi/n)*7.14))
    for i in range(n):
        def at(t,u):return V(sector(sweep,i,t,u))
        def row(t):return [at(t,u) for u in arc(0,1,18)]
        m.part='Roofs'
        grid=[row(t) for t in arc(0,1,8 if j==6 else 5)]
        m.patch(roof,grid,True)
        m.patch(strip,[[v-Z*.151 for v in band] for band in grid],True,True)
        m.pipe(strip,[v-Z*.137 for v in grid[0]],.133,7)
        m.pipe(trim,[v-Z*.034 for v in grid[0]],.068 if style else .044,7)
        m.pipe('Glaze' if style else strip,[at(t,0.)+Z*.062 for t in arc(0,1,10)],.167 if style else .121,8)
        for k in range(1,tiles):
            u=k/tiles
            pts=[at(t,u)+Z*.022 for t in arc(0,.98,7 if style else 4)]
            if order!='chalk' or k%2==0:
                m.pipe(roof,pts,.068 if style else .051,5)
            if k%2==0:
                m.rod(strip,pts[0]-.172*Z,pts[-1]-.17*Z,.074 if style else .052,6)
                m.rod(trim,pts[0]+ray(tau*i/n)*.029,pts[0]+ray(tau*i/n)*.113,.087,7)
        m.part='Drips'
        d=ray((i-.5)*tau/n)
        point=at(0.,0.)
        if style:
            # The southern building has an upturned fishmouth finial.
            m.pipe('Glaze',[point+Z*.04,point+.39*d+Z*.316,point+.538*d+Z*.665,point+.391*d+Z*.926],
                   [.235,.174,.103,.048],8)
            v=ray((i-.5)*tau/n+pi*.5)
            for sign in (-1.,1.):
                m.pipe('Brass',[point+Z*.121,point+.121*d+.142*v*sign+Z*.449,
                                point+.326*d+.176*v*sign+.618*Z],[.116,.066,.019],6)
            if order=='wave':
                for s in (.064,.124,.184,.244):
                    p=at(s,0)
                    m.melon('Jade',p+Z*.238,.123,.123,.176,9,6)
                    m.rod('Jade',p+Z*.293,p+d*.162+Z*.456,.093,7,.045)
        if order=='beam':continue
        m.rod('Brass',point,point-Z*.403,.017,5)
        m.lathe('Brass' if style else 'Burnished',point-Z*.536,
                [(0,.118),(.041,.099),(.127,.076),(.16,.041),(.177,.021)],10)
        m.rod('Cord',point-Z*.509,point-Z*.684,.012,5)
        m.rod('Madder' if style else 'Jade',point-Z*.634,point-Z*.794,.022,5,.056)


def wave_crest(m,f,y,z,s,key='Jade'):
    # A rising crest with a hollow at the lip, repeated along the balcony beam.
    for offset in (0.,.143):
        points=[(-.68,-.261),(-.286,-.159),(-.132,.026),(.0,.17),(.174,.228),(.381,.221),
                (.591,.131),(.433,.144),(.353,.084),(.41,-.019),(.531,-.02)]
        m.pipe(key,[f(.01,y+k*s,z+l*s-offset*s) for k,l in points],s*.031,6)
    for dy,dz in [(.092,.35),(.384,.449),(.723,.269)]:
        m.melon('Burnished',f(.017,y+dy*s,z+dz*s),s*.052,s*.048,s*.064,6,4)


def curtain(m,f,y,z,w,h,kind):
    # Loose double layers with a second, shorter valance.
    for length,cloth,dx in [(h,kind,.032),(h*.208,'GoldCord' if kind=='Madder' else 'Jade',.08)]:
        def p(u,t):
            return f(dx+.029*cos(5*tau*u)+.064*t*t+.011*sin(tau*t),
                     y+w*(u-.5)+.027*sin(3*t),z-t*(length+.057*cos(2*tau*u)))
        grid=[[p(a,b) for a in arc(0,1,18)] for b in arc(0,1,7)]
        m.patch(cloth,grid,True);m.patch(cloth,grid,True,True)
        m.pipe('Brass',[p(a,.929) for a in arc(0,1,22)],.015,4)
    m.rod('Timber',f(0,y-.625*w,z),f(0,y+.625*w,z),.041,8)


def tide_panel(m,f,i,j,w,portal):
    m.part='Red posts'
    for s in (-1.,1.):
        for k in (1.991,w*.5-.119):
            m.post('Gritstone',*f(.012,s*k,0),.238,.283,10,.253)
            m.post('Cinnabar',*f(.012,s*k,.171),4.584,.194,16,.166)
            for z in (.29,.412,3.274,3.468):
                m.post('Brass',*f(.012,s*k,z),.046,.201,12)
        # Long casement units on both sides of a pair of folding doors.
        a=2.12;b=w*.5-.23
        beam(m,f,'OldLacquer',0,s*(a+b)/2,.458,.242,b-a,.917)
        for box in range(3):
            d=(b-a)/3
            mid=s*(a+d*(box+.5))
            for edge_at in (-.486,.486):
                beam(m,f,'Vermilion',0,mid+d*edge_at,2.063,.175,.089,2.523)
            if (i+j+box)%3!=1:
                beam(m,f,'HempPaper' if (j+box)%4==1 else 'Paper',0,mid,2.107,.03,d-.061,2.386)
            for side in (-.052,.052):
                for y in (-.275,0,.275):
                    beam(m,f,'Charred',side,mid+y*d,2.106,.041,.032,2.418)
                for h in (1.224,1.488,2.617,2.87):
                    beam(m,f,'OldLacquer',side,mid,h,.045,d,.042)
                size=min(.314,d*.43)
                m.pipe('Timber',[f(side*1.25,mid+y*size,2.048+z*size) for y,z in ((0,1),(1,0),(0,-1),(-1,0),(0,1))],.026,5)
            if j<3:medallion(m,f,-.13,mid,.468,.205,'Brass')
    for low,key,sz,deep in [(3.406,'Cinnabar',.241,.52),(3.605,'Brass',.098,.523),
                             (4.06,'OldLacquer',.849,.39),(4.677,'Vermilion',.624,.44),
                             (5.05,'Charred',.34,.716)]:
        beam(m,f,key,0,0,low,deep,w+.21,sz)
    if not portal:
        beam(m,f,'MountedWoad',0,0,.482,.318,3.921,.958)
        for y in (-1.77,-1.173,-.593,.0,.593,1.173,1.77):
            beam(m,f,'Vermilion',0,y,2.196,.245,.119,2.424)
        for t in (.171,.962,1.455,2.847,3.174):
            beam(m,f,'Cinnabar',0.,0.,t,.317,3.921,.161)
        for y in (-1.496,-.884,-.292,.292,.884,1.496):
            for z in (1.182,3.008):m.melon('Brass',f(.181,y,z),.046,.067,.063,8,5)
    m.part='Tide gauge'
    for y in (-w*.5,-3.33,-1.996,-.628,.628,1.996,3.33):
        joinery(m,f,y,3.194 if j%2 else 3.675)
    for sign in (-1.,1.):
        for y in (1.29,2.892):
            crest=lambda x,t,z:f(x+.214,t,z)
            wave_crest(m,crest,y*sign,4.722,.867,'Burnished')
        if not j:
            lamp(m,*f(.671,2.472*sign,2.988),1.16,'Lamp',True,.618)
        elif j%2==1:
            lamp(m,*f(1.538,3.577*sign,2.994),1.076,'HempPaper',True,.545)
        if j%2==0:
            # Dyed cloth marks every second return from the inside.
            curtain(m,lambda x,t,h:f(-.253-x,t,h),sign*(w*.5-.691),3.322,.693,2.062,'Madder')
    if j:
        v=1.72 if j%2 else .888
        for h,thick,depth in [(-.137,.247,v+.423),(.152,.128,.153),(.934,.123,.149),(.296,.066,.077)]:
            beam(m,f,'Charred' if h<0. else 'Cinnabar',
                 v-depth*.5,0,h,depth,w+v*2,thick)
        for y in arc(-.5,.5,22):
            m.post('Vermilion',*f(v-.104,y*(w+2*v),-.131),1.119,.055 if abs(y)<.451 else .109,8)
        for y in arc(-.47,.47,12):
            m.beam('Charred',f(.177,y*w,-.841),f(v-.136,y*(w+2*v),-.218),.098,.149)


def niche(m,f,y,z,k,key):
    """Small fired votive tile, arch folded around a seated figure."""
    def p(a,b,x=0.):return f(x*k,y+a*k,z+b*k)
    arch=[p(-.382,-.423),p(-.382,.13)]
    arch.extend(p(-.382*cos(t),.128+.449*sin(t)) for t in arc(.095,pi-.095,9))
    m.pipe(key,arch+[p(.382,.13),p(.382,-.423)],k*.036,6)
    beam(m,f,key,k*.027,y,z-k*.371,.091*k,.719*k,.102*k)
    for a,h,s in ((0.,.234,.133),(0.,.358,.062),(-.141,-.224,.143),(.141,-.224,.143)):
        m.melon(key,p(a,h,.089),k*s*.82,k*s,k*s*(.63 if a else 1.05),7,4)
    m.rod(key,p(0,-.266,.069),p(0,.107,.062),k*.228,9,k*.091)
    normal=f(1,0,0)-f(0,0,0)
    m.ring('Brass',p(0,.232,.016),.184*k,.022*k,11,normal)
    for a in (-1.,1.):
        m.pipe(key,[p(0,.049,.056),p(a*.176,-.064,.113),p(.043*a,-.166,.219)],.042*k,5)


def archway(m,f,r,spring,wide,stone):
    # Jointed voussoirs, visible from the court and from the stair.
    count=13 if r>1.15 else 9
    for y in (r+wide*.5,-r-wide*.5):
        beam(m,f,stone,0,y,spring*.5,.572,wide,spring)
        for h in (.146,spring-.23,spring):
            beam(m,f,'Burnished' if stone=='OldLacquer' else 'Stone',0,y,h,.668,wide*1.28,.117)
    for k in range(count):
        def plane(x):
            def corner(a,d):return f(x,(r+d)*cos(a*pi/count),spring+(r+d)*.722*sin(a*pi/count))
            return [corner(k+.011,0),corner(k+.011,wide),corner(k+.989,wide),corner(k+.989,0)]
        d=.358 if k==count//2 else .278 if k%2 else .306
        m.profile(stone if k!=count//2 else 'Brass',[plane(-d),plane(d)])
    # Arched reveal with real open daylight up to the cap.
    def outside(x):
        def run(k):
            a=pi*k/count
            return f(x,(r+.5*wide)*cos(a),spring+(r+.5*wide)*.722*sin(a))
        return [run(k) for k in range(count+1)]
    for i in range(count):
        def face(x):
            a,b=outside(x)[i:i+2]
            return [a,a+Z*(4.878-a.z),b+Z*(4.878-b.z),b]
        m.profile('Grey' if stone=='Stone' else 'RustTower',[face(-.169),face(.169)])


def brick_panel(m,f,i,j,width,portal,light):
    m.part='Arches'
    # Keep the lower gate at 3.68 m clear. Lattice fills the other bays.
    r=1.84 if portal else 1.066 if light else .79
    spring=3.331 if portal else 2.942 if light else 2.229
    key='Stone' if light else 'OldLacquer'
    glaze='Lime' if light else 'Iron'
    pale='Haze' if light else 'Oak'
    archway(m,f,r,spring,.292,key)
    if not portal:
        beam(m,f,'Gritstone',0,0,.421,.396,2*r,.842)
        beam(m,f,key,0,0,.85,.577,2*r+.13,.137)
        for y in arc(-.84,.84,6 if light else 4):
            h=spring+.722*r*sqrt(1.-y*y)
            beam(m,f,'OldLacquer' if light else 'Brass',0,y*r,(.906+h)/2,.123,.078,h-.811)
        for h in (1.128,spring-.129):
            beam(m,f,'Vermilion' if light else 'Iron',0,0,h,.184,2.*r,.122)
        if (i+3*j)%5 in (1,3):
            beam(m,f,'HempPaper',.082,0,(spring+.884)/2,.017,1.982*r,spring-.884)
        if light:
            medallion(m,f,-.221,0,.438,.344,'Brass')
        else:
            for y in (-.497,0.,.497):m.ring('Burnished',f(.214,y,.469),.184,.026,12,f(1,0,0)-f(0,0,0))
    for sign in (-1.,1.):
        a=r+.23;b=.5*width+.101
        beam(m,f,'Gritstone' if light else 'Charred',0,sign*(a+b)*.5,2.59,.36,b-a,5.222)
        if not light:
            m.post('RustTower',*f(0,sign*(b-.153),0),5.24,.267,10,.228)
        # Offset alternating courses. The inner brickwork also gets a bond.
        m.part='Mortar'
        for row in range(12):
            z=.219+row*.43
            count=max(1,round((b-a)/.929))
            joints=[a]+[a+(b-a)*(t+.5*(row%2))/count for t in range(0 if row%2 else 1,count)]+[b]
            for left,right in each(joints):
                ink=m.rng.choice(['ChalkTower','ChalkTower','Grey','Lime','ChalkTower'] if light else ['RustTower','RustTower','Elm','RustTower','Charred'])
                beam(m,f,ink,0,sign*(left+right)/2,z,.383+m.rng.uniform(.008,.043),right-left-.017,.413)
        if portal:
            lamp(m,*f(.744,sign*(a+.123),3.31),1.165,'HempPaper' if light else 'Amber',True,.486)
        m.part='Votive moulds'
        if light and b-a>.874:
            for z,k in ((1.288,1.076),(2.507,1.076),(3.716,1.076)):
                pp=sign*(a+b)/2
                for side in (1.,-1.):
                    beam(m,f,'Gritstone',side*.214,pp,z,.088,k*1.094,k*1.112)
                    if side>0 or j<2:
                        niche(m,lambda x,y,h:f(side*(x+.259),y,h),pp,z,k,'Cloud' if side>0 else 'ChalkTower')
                    else:medallion(m,f,-.284,pp,z,.409,'Lime')
        if not light and b-a>.531:
            for z in (.986,1.918,3.817):
                pp=sign*(a+b)*.5
                medallion(m,f,.229,pp,z,min(.417,(b-a)*.411),'Brass')
            if j<3:curtain(m,lambda x,y,h:f(-x-.241,y,h),sign*(a+b)*.5,3.891,
                            min(b-a-.144,.928),2.639,'Madder')
    beam(m,f,glaze,0,0,5.021,.379,width+.093,.404)
    if light:
        for off,hh,ink in ((.053,.225,'Gritstone'),(.29,.158,'Grey'),(.534,.091,'Stone'),
                           (4.54,.116,'Grey'),(4.799,.285,'Cloud'),(5.065,.229,'Grey')):
            if not portal or off>4.5:beam(m,f,ink,0,0,off,.562,width+.195,hh)
        for y in arc(-.49,.49,15):
            beam(m,f,'Haze',.229,y*width,4.573,.379,.195,.235)
        if (i+j)%2==1 and j%2==0:
            lamp(m,*f(-.326,0.,3.998),.702,'HempPaper',False,.679)
    else:
        for h,hh,ink in ((.092,.197,'RustTower'),(.338,.161,'RustTower'),(3.632,.491,'RustTower'),
                         (4.141,.229,'Brass'),(4.91,.422,'Charred'),(5.147,.129,'RustTower')):
            if not portal or h>4.7:beam(m,f,ink,0,0,h,.498,width+.114,hh)
        for h in ((2.667,4.396) if j>=2 else (4.123,)):
            if not portal:beam(m,f,'Burnished',.24,0,h-.248,.138,width,.111)
            for s in arc(-.427,.427,5):
                beam(m,f,'RustTower',.362,s*width,h-.187,.674,.257,.247)
                beam(m,f,'Brass',.679,s*width,h-.124,.465,.44,.124)
        if not portal:
            curtain(m,lambda x,y,z:f(x+.237,y,z),0,3.992,1.224,.755,'Madder')


def shell(k,j):
    m=Kit(PREFIX[k]+'Ring'+str(j))
    r=radius(k,j);n=SIDES[k]
    w=2*r*tan(pi/n)
    for i in range(n):
        f=facade(i,n,r)
        portal=i==0 and j==0
        if k==TIDE:tide_panel(m,f,i,j,w,portal)
        else:brick_panel(m,f,i,j,w,portal,k==CLOUD)
    if j==5:
        # Four or six corners can project beyond the octagonal terrace.
        # Return the wall head below the floor without spanning the stair.
        m.part='Corner spandrels'
        for i in range(n):
            f=facade(i,n,r)
            def layer(h):
                return [f(x,(r+x)*s*tan(pi/n),h)
                        for x,s in ((-1.03,-1),(.16,-1),(.16,1),(-1.03,1))]
            m.profile('Charred',[layer(4.876),layer(5.148)])
    for sweep in ledges(k,j):edge(m,sweep,j)
    return m


def author():
    for i in (TIDE,CLOUD,CHAPTER):
        yield relic(i)
        for j in range(6):yield shell(i,j)
        yield roof(i)


def crescent(m,c,r,yaw=0):
    t=ray(yaw);d=ray(yaw+pi/2.)
    for off in (-.054,.054):
        def side(a,u):
            b=.01+.403*sin(a*pi)
            angle=(a-.5)*1.369*pi
            return c+r*(-Z*cos(angle)*(1-u*b)+d*sin(angle)*(1-u*b)+off*t)
        m.patch('Burnished',[[side(a,u) for a in arc(0,1,34)] for u in (0.,1.)],True,off<0.)
        for u in (0.,1.):
            m.pipe('Brass',[side(a,u) for a in arc(0,1,34)],.066*r,8)
    m.melon('WovenGold',c+Z*.189*r,.199*r,.199*r,.199*r,12,6)


def moon_instrument(m):
    m.part='Gnomon'
    m.box('Gritstone',(0,.57,.149),(2.188,1.15,.289))
    for x in (-.844,.844):
        m.post('Jade',x,.57,.228,1.38,.144,12,.104)
        for s in (-1,1):
            m.beam('Brass',(x,.57+s*.428,.306),(x,.57,1.142),.086)
        for h in (.362,.718,1.319):m.post('Burnished',x,.57,h,.084,.178,12)
        m.melon('Brass',(x,.57,1.684),.152,.152,.103,10,6)
    middle=V((0,.57,1.686))
    m.rod('Brass',middle-1.161*X,middle+1.161*X,.059,12)
    # Meridian, horizon and equator carry staggered engraved divisions.
    for k,(axis,r) in enumerate([(Z,.786),(Y,.927),(X*.385+Z,.774),(X,.696),(Z*.338+Y,.655)]):
        m.ring('Jade' if k==4 else 'Brass',middle,r,.041,51,axis)
        tangent=axis.cross(X if k!=3 else Z).normalized()
        other=axis.cross(tangent).normalized()
        for j in range(36):
            v=tangent*cos(tau*j/36.)+other*sin(tau*j/36.)
            m.rod('Burnished',middle+v*(r-.092),middle+v*r,.022 if j%3 else .041,5,.009)
    m.melon('WovenGold',middle,.297,.297,.289,24,12)
    m.ring('Brass',middle,.297,.019,24)
    for sign in (-1,1):crescent(m,V((sign*.874,.57,1.996)),.235,pi*.5)


def tide_drum(m):
    m.part='Tide warning'
    c=V((0,.57,1.557))
    for sign in (-1.,1.):
        x=sign*.886
        m.box('Gritstone',(x,.57,.093),(.469,1.205,.195))
        for j in (-1.,1.):
            m.beam('OldLacquer',(x,.57+j*.459,.123),(x,.57,2.76),.135,.136)
            m.beam('Brass',(x,.57+j*.459,.123),(x,.57,.732),.065,.065)
        m.post('Cinnabar',x,.57,1.182,1.707,.084,12)
        m.ring('Brass',(x,.57,1.548),.203,.044,18,Y)
        m.rod('Iron',c+X*.563*sign,c+X*sign*1.126,.069,8)
        m.melon('Burnished',c+X*sign*1.083,.073,.102,.102,10,6)
        m.melon('Brass',(x,.57,2.879),.123,.123,.164,8,4)
    m.box('Timber',(0,.57,2.624),(2.339,.339,.193))
    m.box('Cinnabar',(0,.57,2.728),(2.224,.357,.082))
    for x in (-.527,.527):wave_crest(m,lambda i,j,h:V((j,.387-i,h)),x,2.613,.651,'Burnished')
    for sign in (-1.,1.):
        m.rod('MountedMadder',c,c+sign*Y*.38,.803,40,.737)
        m.rod('DrumSkin',c+sign*Y*.38,c+sign*Y*.425,.755,40,.727)
        for r,h,ink in ((.738,.403,'Brass'),(.773,.285,'Cinnabar'),(.791,.196,'Brass'),(.687,.429,'MountedMadder'),(.319,.428,'MountedMadder')):
            m.ring(ink,c+sign*Y*h,r,.015,36,Y)
        for k in range(28):
            d=X*sin(tau*k/28.)+Z*cos(tau*k/28.)
            m.melon('Burnished',c+sign*Y*.328+d*.756,.029,.027,.033,7,4)
        # Two different waves, one rising, the other falling on the skin.
        for s in (-1.,1.):
            wave_crest(m,lambda i,j,h:c+V((j,.424*sign+i*sign,h)),0,.116*s,.466,'OldLacquer')
    for x in (-.65,.65):
        m.rod('Timber',(x,.388,.076),(x*.57,.075,.716),.031,9)
        m.melon('DrySilk',(x*.57,.075,.716),.076,.076,.083,10,6)


def scroll_wheel(m):
    m.part='Six scriptures'
    m.box('Stone',(0,.57,.158),(2.293,1.18,.323))
    for x in (-.949,.949):
        m.post('Charred',x,.57,.293,2.449,.139,10,.106)
        for h in (.381,.576,2.579):m.post('Brass',x,.57,h,.095,.172,10)
    for h in (.661,2.551):
        m.box('Vermilion',(0,.57,h),(2.346,.361,.182))
        m.box('Burnished',(0,.57,h+.094),(2.074,.376,.034))
        m.ring('Brass',(0,.57,h),.249,.046,24)
    m.post('Oak',0.,.57,.44,2.299,.134,12)
    m.melon('Jade',(0.,.57,2.742),.129,.129,.176,11,8)
    m.rod('OldLacquer',(0,.57,.893),(0,.57,2.363),.574,6,None,False,pi/6.)
    for z in (.851,.972,1.208,2.13,2.341,2.413):
        m.post('Brass',0,.57,z,.044,.624,12)
    for i in range(6):
        t=i*pi/3
        f=lambda x,y,z:ray(t)*(.505+x)+ray(t+pi/2.)*y+Z*z+.57*Y
        beam(m,f,'Jade',0,0,1.68,.061,.445,.864)
        niche(m,lambda x,y,z:f(.034+x,y,z),0,1.633,.489,'Burnished')
        for z in (1.328,2.028):
            for k in (-1,0,1):m.melon('Burnished',f(.047,.134*k,z),.034,.034,.033,6,4)


def crest(m,style):
    from tower_forms import coronet
    shade=('','OldLacquer','ChalkTower','RustTower')[style]
    for j,(n,band) in enumerate(coronet(style)):
        for (a,r),(b,R) in each(band):
            prism(m,n,a,b,r,R,'Brass' if b>10.36 or r<.926 else shade)
        if style==CHAPTER:
            low,high=band[0][0],band[-1][0]
            rad=band[1][1]
            for z in (low+.224,low+.403):mold(m,n,rad+.151,z,.082,'Brass',.234)
            if j!=4:
                for i in range(n):
                    t=facade(i,n,rad+.071)
                    for end in (-.67,.0,.67):
                        y=rad*tan(pi/n)*end
                        beam(m,t,'Charred',.043,y,low+.693,.275,.236,.628)
                        beam(m,t,'Burnished',.129,y,low+.637,.157,.318,.136)
    if style==TIDE:
        m.part='Codfish and pennants'
        for j in range(4):
            g=facade(j,4,3.553)
            for o in (-2.825,-.957,.957,2.825):
                beam(m,g,'HempPaper',-.031,o,6.461,.153,1.846,.707)
                for y in arc(-.857,.857,7):beam(m,g,'MountedWoad',.051,o+y,6.461,.054,.074,.742)
            for z in (6.053,6.851):beam(m,g,'Cinnabar',.053,0,z,.209,7.282,.225)
            n=ray(pi/4.+j*pi/2.)
            a=n*1.413+Z*9.433
            m.pipe('Glaze',[a,a+n*.152+Z*.485,a+n*.514+Z*.877,a+n*.741+Z*.919],
                   [.313,.206,.153,.061],10)
            for s in (-1.,1.):
                v=ray(pi/4.+j*pi/2.+s*pi*.5)
                m.pipe('Burnished',[a,a+n*.207+Z*.581,a+n*.293+Z*.994+v*.196],[.191,.098,.047],7)
        m.melon('Burnished',(0.,0.,11.019),.371,.371,.489,14,8)
    if style==CLOUD:
        m.part='White urn'
        for i in range(6):
            f=facade(i,6,3.424)
            for k in (-1.,0.,1.):medallion(m,f,.053,1.228*k,5.891,.321,'Brass')
        for z,r in ((5.387,4.062),(6.203,3.577)):mold(m,6,r,z,.091,'Burnished',.227)
        for z,r in ((6.682,2.51),(7.07,2.656),(9.631,1.626),(9.881,1.068),(10.263,1.138)):
            m.ring('Brass',(0.,0.,z),r,.076,40)
        for i in range(12):
            t=tau*i/12.
            # Long copper ribs follow the masonry up the reliquary dome.
            m.pipe('Brass',[ray(t)*(r+.029)+Z*z for z,r in coronet(style)[1][1][:9]],.05,7)
            x=ray(t)*2.813+Z*7.958
            m.ring('Burnished',x,.441,.053,22,ray(t))
            m.melon('Jade',x,.164,.164,.239,11,7)
        for j in range(8):
            m.post('Burnished',0.,0.,10.688+.308*j,.096,1.427-j*.137,24)
        m.melon('Brass',(0.,0.,13.262),.579,.579,.456,16,9)
    if style==CHAPTER:
        m.part='Lightning mast'
        for j in range(7):
            m.post('Burnished',0.,0.,11.265+.256*j,.147,.867-.081*j,18,.453-.043*j)
        m.melon('Jade',(0.,0.,13.289),.396,.396,.494,16,8)
        for i in range(8):
            a=ray(tau*(i+.5)/8.)
            b=sector(ledges(style,6)[0],i,0.,1.)
            m.cord('Brass',Z*13.661,V(b)+Z*.09,1.551,.022,24)
            for s in (.287,.448,.604,.773):
                t=mid(Z*13.661,V(b)+Z*.09,s)-Z*(4*1.551*s*(1-s))
                m.melon('Brass',t,.078,.078,.077,8,4)


def balcony(m,style):
    # The stair exit, rail and beam stay where the player's hands expect them.
    # Change the surface and joinery around those fixed clearances.
    m.part='Painted soffits'
    for i in range(8):
        f=facade(i,8,5.294)
        for h in (.667,2.578,2.741):
            tint='Brass' if style!=CLOUD else 'Celadon'
            m.post(tint,*f(.0,-5.294*common.TAN,h),.054,.21,14)
        if not i:continue
        if style==TIDE:
            # Rope rails and knots, described with the same wave as the drum.
            for y in (-1.522,0.,1.522):
                wave_crest(m,lambda x,a,h:f(.776-x,a,h),y,.428,1.062,'Burnished')
            for y in (-1.397,1.397):
                m.cord('Hemp',f(.142,y-.749,3.38),f(.142,y+.749,3.38),.261,.029,15)
                for sign in (-1.,1.):m.melon('Jade',f(.14,y+sign*.692,3.321),.118,.118,.096,7,4)
        if style==CLOUD:
            for y in (-1.4,0.,1.4):
                beam(m,f,'ChalkTower',.837,y,.442,.095,1.381,.529)
                wave_crest(m,lambda x,a,h:f(.772-x,a,h),y,.444,.763,'Gritstone')
            for y in (-1.706,1.706):
                # Carved hanging spandrel.
                beam(m,f,'Stone',0,y,3.154,.247,.56,.62)
                medallion(m,f,-.142,y,3.154,.236,'Cloud')
        if style==CHAPTER:
            curtain(m,lambda x,y,z:f(.357-x,y,z),0,3.458,3.966,.397,'Madder')
            for y in (-1.591,1.591):
                # Valance cords and gilded chimes avoid the player's tie.
                m.rod('Cord',f(.358,y,3.417),f(.358,y,2.679),.021,5)
                m.lathe('Brass',f(.358,y,2.384),
                        [(0,.219),(.061,.17),(.213,.145),(.274,.046),(.332,.029)],10)
                m.rod('Cord',f(.358,y,2.398),f(.358,y,2.162),.011,5)
                m.rod('Madder',f(.358,y,2.181),f(.358,y,2.022),.021,6,.052)
        if i%2 and style!=CLOUD:
            beam(m,f,'Jade' if style==TIDE else 'RustTower',.043,0,3.236,.236,1.591,.498)
            for y in (-.487,0.,.487):
                medallion(m,f,-.09,y,3.254,.176,'Burnished')
    m.part='Coats of paint'
    for j in range(16):
        theta=tau*j/16.
        def disk(r):return ray(theta)*r+Z*3.542
        ink='Celadon' if style==CLOUD else 'MountedMadder' if style==CHAPTER else 'MountedWoad'
        m.beam(ink,disk(1.641),disk(4.258),.31,.086)
        for r in (2.102,3.424):m.ring('Brass',disk(r)-Z*.058,.119,.022,11,Z)


def roof(style):
    m=Kit(PREFIX[style]+'Crown')
    common.gallery(m,style)
    balcony(m,style)
    if style==1:tide_drum(m)
    if style==2:scroll_wheel(m)
    if style==3:common.bell(m)
    for sweep in ledges(style,6):edge(m,sweep,6)
    crest(m,style)
    return m


def plinth(m,style):
    for a,b,r,R,key in ((0.,.149,1.238,1.197,'Gritstone'),(.149,.261,1.19,1.13,'Stone'),
                        (.252,.371,1.164,1.156,'Brass'),(.371,.667,1.081,1.093,'OldLacquer'),
                        (.658,.715,1.175,1.211,'Charred'),(.713,.758,1.211,1.213,'Brass')):
        n=(8,4,6,8)[style]
        prism(m,n,a,b,r,R,key)
    for i in range(n):
        f=facade(i,n,1.13)
        for k in range(1 if n>4 else 2):
            x=0 if n>4 else k-.5
            if style==TIDE:wave_crest(m,f,x,.488,.621,'Burnished')
            else:medallion(m,f,0,x,.506,.145,'Brass')


def junk(m):
    # Barge offered by the porters. The raised stem faces the tower door.
    m.part='Grain barge'
    for x in (-.58,.58):
        m.box('Gritstone',(x,0,.858),(.182,.883,.217))
        m.box('Charred',(x,0,.967),(.244,1.079,.082))
    def hull(t,y,h):
        return V((1.22*t,.442*(1.-.761*abs(t)**2.2)*y,
                  1.219+.268*t**4+h+.088*t))
    for s in (-1.,1.):
        def edge(x,b):return hull(x,s*(.624+.376*b),.491*b-.181)
        for j in range(6):
            rows=[[edge(a,b) for b in ((j+.003)/6,(j+.996)/6)] for a in arc(-1.,1.,32)]
            m.patch('Timber' if j%2 else 'Oak',rows,True,s<0)
            m.patch('Charred',rows,True,s>0)
        m.pipe('Burnished',[edge(x,1.) for x in arc(-1.,1.,32)],.023,7)
        for x in arc(-.89,.89,11):
            m.rod('Charred',edge(x,.029),edge(x,1.019),.019,7)
            m.rod('Oak',edge(x,1.007),edge(x,1.345),.014,6)
        m.pipe('Madder',[edge(a,1.345) for a in arc(-.904,.904,24)],.018,6)
        m.profile('OldLacquer',[[hull(s,-.624,-.192),hull(s,-1.,.318),hull(s,1.,.318),hull(s,.624,-.192)],
                                [hull(s*1.073,-.624,-.072),hull(s*1.073,-1.,.476),hull(s*1.073,1.,.476),hull(s*1.073,.624,-.072)]])
        m.box('Vermilion',(-.592,.208*s,1.802),(.516,.044,.496))
        m.box('Charred',(-.592,.208*s,1.863),(.371,.046,.23))
        for x in arc(-.777,-.41,5):m.post('Brass',x,.236*s,1.747,.243,.015,6)
        m.beam('Glaze',(-.91,.174*s,2.081),(-.247,.174*s,2.081),.368,.075)
        m.cord('Cord',(.133,.0,3.576),hull(.898*s,0,.239),.056,.007,16)
        m.cord('Cord',(.133,.0,3.576),hull(0,s,.239),.056,.007,16)
    for x in arc(-.99,.99,28):
        m.beam('Deck',hull(x,-.977,.277),hull(x,.977,.277),.085,.06)
    m.post('Timber',.133,0,1.436,2.237,.05,11,.026)
    m.melon('Burnished',(.133,0,3.689),.043,.043,.059,8,6)
    def sail(u,v):
        return V((.151+.167*sin(pi*v)+.427*u, u*(.6-.256*v), 1.869+1.526*v+.103*abs(u)))
    grid=[[sail(u,v) for u in arc(-1.,1.,12)] for v in arc(0.,1.,11)]
    m.patch('Hemp',grid,True);m.patch('Hemp',grid,True,True)
    for t in arc(0,1,8):m.rod('Bamboo',sail(-1.094,t),sail(1.094,t),.016,8)
    for s in (-1.,1.):m.pipe('Madder',[sail(s,t) for t in arc(0,1,8)],.024,5)
    m.pipe('Madder',[(.132,0,3.648),(.542,-.035,3.67),(.785,.021,3.511),(1.036,-.062,3.586)],
           [.062,.078,.066,.027],6)


def screen(m):
    m.part='Folded shrine'
    for k in range(6):
        f=facade(k,6,.676)
        beam(m,f,'Timber',0,0,1.831,.109,.792,2.148)
        for y in (-.387,.387):
            m.post('OldLacquer',*f(.044,y,.72),2.308,.063,10)
            for z in (.868,2.826):m.post('Brass',*f(.044,y,z),.138,.069,10)
        for z in (1.09,1.928,2.768):
            beam(m,f,'Burnished',.074,0,z,.057,.747,.047)
        for z in (1.456,2.302):
            beam(m,f,'MountedMadder',.069,0,z+.022,.029,.648,.741)
            niche(m,lambda x,y,h:f(x+.109,y,h),0,z,.699,'Burnished')
        if k:lamp(m,*f(.361,0,1.033),.319,'Amber',False,.135)
    prism(m,6,2.838,3.179,1.046,.339,'Jade')
    m.ring('Brass',(0.,0.,3.191),.391,.046,26)
    for j in range(3):m.post('Brass',0,0,3.171+.119*j,.142,.245-.052*j,12,.145-.033*j)
    m.melon('WovenGold',(0,0,3.567),.119,.119,.145,12,7)


def tripod(m):
    m.part='Three-foot brazier'
    for i in range(3):
        v=ray(tau*i/3.)
        m.pipe('Iron',[v*.748+Z*.754,v*.659+Z*1.111,v*.793+Z*1.454,v*.749+Z*1.65],
               [.186,.091,.12,.213],12)
        m.melon('Brass',v*.748+Z*.791,.216,.202,.071,10,6)
        m.melon('Burnished',v*.788+Z*1.46,.131,.131,.146,12,6)
    m.lathe('Jade',(0,0,1.346),[(0,.419),(.059,.568),(.199,.81),(.494,1.019),
            (.759,1.072),(.922,.949),(1.159,.771),(1.311,.903),(1.341,.985)],32)
    for z,r in ((1.416,.604),(1.741,.951),(1.797,.991),(2.149,1.069),(2.214,1.042),(2.615,.893),(2.691,.984)):
        m.ring('Brass',(0,0,z),r,.035,33)
    for i in range(12):
        v=ray(tau*i/12.)
        m.ring('Burnished',v*1.047+Z*1.971,.149,.026,12,v)
        m.melon('Brass',v*1.079+Z*1.971,.079,.079,.079,9,5)
    for s in (-1.,1.):
        m.pipe('Iron',[(0,.715*s,2.232),(0,1.172*s,2.453),(0,1.15*s,3.027),
                       (0,1.041*s,3.109),(0,.931*s,3.031),(0,.924*s,2.894)],.077,9)
    m.post('Grey',0,0,2.674,.046,.857,28)
    for i in range(26):
        a=ray(tau*i/26.)*m.rng.uniform(.139,.572)
        b=a*1.245+Z*m.rng.uniform(3.229,3.69)
        m.rod('ReedOil',a+Z*2.713,b,.021,6)
        m.rod('Madder',a+Z*2.721,a*1.072+Z*2.873,.023,6)
        m.rod('WickRed',b,b+Z*.033,.018,6,.014)


def relic(style):
    m=Kit(PREFIX[style]+'Relic')
    plinth(m,style)
    (None,junk,screen,tripod)[style](m)
    return m
