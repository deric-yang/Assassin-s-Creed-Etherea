"""Wet passage and the upper cloth galleries. Units in metres in the builder's plan."""
from bian_mesh import *
from bian_tea import pivot,screen,fret
from bian_carpentry import board
from bian_roofs import brackets,roof
from bian_leat import volumes
from bian_goods import lamp,signet
from bian_rigging import lash
from dye_yard import AX,HALL,LOFT,W,E,N,S,MID
from math import ceil

def spar(m,key,a,b,width,height=None,edge=.011,up=Z):
    a,b=V(a),V(b)
    if height is None:height=width
    d,f,g=frame(a,b,up)
    r=width/2;h=height/2;v=min(edge,r*.44,h*.44)
    section=[(-r+v,-h),(r-v,-h),(r,-h+v),(r,h-v),(r-v,h),(-r+v,h),(-r,h-v),(-r,-h+v)]
    s=m.rng.uniform(-.0053,.0053)
    m.profile(key,[[p+f*x+g*y for x,y in section] for p in [a,(a+b)*.5+g*s,b]])

def cap(m,x,y,h,base,big):
    s=1 if big else .784
    r=.162*s
    u=m.rng.uniform
    finish='OldLacquer' if big else 'Elm'
    shape=[(0.,.251),(.076,.261),(.094,.256),(.128,.227),(.143,.194),(.155,.178),(.187,.178),
            (.202,.209),(.231,.213),(.274,.194),(.305,.171),(.319,.191),(.351,.179)]
    m.lathe('Stone' if big else 'Charred',(x,y,base),[(z*s,v*s) for z,v in shape],16)
    p=V((x,y,base+.338*s))
    # Each column has a slight entasis, wooden foot, collar and repair band.
    end=V((x+u(-.019,.019),y+u(-.018,.017),h-.36*s))
    m.rod(finish,p,end,r,20,r*.882)
    for j in range(3):
        z=base+(j*.027+.346)*s
        m.post('Charred' if j!=1 else 'Iron',x,y,z,.029*s,r*(1.044+.063*(j!=1)),16)
    if big and m.rng.random()<.449:
        z=base+u(.744,1.118)
        m.post('Iron',x,y,z,.105,r*1.012,16)
        for i in range(10):
            v=V((cos(tau*i/10),sin(tau*i/10),0))
            q=V((x,y,z+.052))+v*r*1.011
            m.rod('Brass',q-v*.006,q+v*.018,.012,6,.007)
    c=V((x,y,h-.304*s))
    m.box('Charred',c,(.346*s,.341*s,.19*s))
    m.box(finish,c+Z*.145*s,(.417*s,.407*s,.11*s))
    m.box('Oak',c+Z*.065*s,(.424*s,.422*s,.029*s))

def apron(m,a,dirn,k=1.):
    # Pierced cloud-shaped angle support, with a raised edge along the outside face.
    a=V(a);side=Z.cross(dirn)
    def pt(x,y,z):return a+(dirn*x+side*y-Z*z)*k
    border=[(.026,.626),(.216,.615),(.287,.481),(.251,.417),(.327,.296),(.472,.252),
            (.521,.287),(.649,.275),(.791,.157),(.952,.145),(.972,.024),(.027,.017)]
    def section(y):return [pt(x,y,z) for x,z in border]
    m.profile('Elm',[section(.071),section(-.071)])
    for s in (-1,1):
        path=[pt(x,.072*s,z) for x,z in [( .102,.551),(.162,.55),(.207,.457),(.2,.364),(.314,.221),(.492,.174),(.558,.221),(.637,.217),(.744,.111),(.88,.1)]]
        m.pipe('Oak',path,.012*k,5,side)
        for x,z in ((.247,.34),(.592,.158)):
            m.rod('Charred',pt(x,.068*s,z),pt(x,.078*s,z),.046*k,10)
            m.rod('Brass',pt(x,.078*s,z),pt(x,.087*s,z),.019*k,8)
    m.beam('Charred',pt(.161,0,.617),pt(.767,0,.101),.093*k,.115*k)

def skeleton():
    m=Kit('DyersFrame')
    for r in volumes('Post'):
        x,y,z=r['p'];w,_,h=r['size']
        if h<1.:continue
        base=z-h/2
        if abs(y-5.51)<.1 and base<.05:base=0.
        if abs(x+52.528)<.08 and base<.35 and y>6:base=HALL
        if x>-52.54 and 6.17<y<31.49 and base<.1:base=HALL
        hi=z+h/2
        m.part='Covered walk' if base<1. else 'Columns of the airing floor'
        cap(m,x,y,hi,base,w>.23)
        # Carved corbels under the primary tie beams.
        if abs(x-AX)<2.5:
            if 25.07<y<25.1 or 18.84<y<25.98:continue
            apron(m,(x,y,hi-.19),X if x<AX else -X,.959 if base<1 else .719)
        if abs(x-AX)>4. and hi>6.:
            brackets(m,x,y,hi-.427,1 if x>AX else -1,.767)
    for y in (5.51,9.182,12.527,17.49,26.58,30.036):
        m.part='Lower beams'
        for h,w,t,k in ((3.745,.342,.356,'Elm'),(3.492,.389,.096,'Charred'),(3.423,.317,.052,'OldLacquer'),
                           (3.878,.429,.053,'Timber')):
            spar(m,k,(-52.832,y,h),(-42.267,y,h),w,t)
        m.part='Gallery ties'
        for h,w,t,k in ((7.201,.274,.317,'Timber'),(6.994,.341,.114,'Elm')):
            spar(m,k,(-52.914,y,h),(-42.203,y,h),w,t)
        for x in (-52.541,-49.912,-45.108,-42.601):
            for z in [3.7,7.14]:
                m.beam('Elm',(x,y-.431,z),(x,y+.431,z),.183,.177)
                for s in [-1,1]:
                    m.rod('Charred',(x,y+s*.409,z),(x,y+s*.452,z),.068,8)
                    m.rod('Brass',(x,y+s*.448,z),(x,y+s*.468,z),.019,7)
    for x in (-52.482,-49.912,-45.108,-42.595):
        for y0,y1 in ([(5.102,31.369)] if x<-47. else [(5.102,17.508),(26.559,31.269)]):
            spar(m,'Timber',(x,y0,3.783),(x,y1,3.783),.207,.209)
            spar(m,'Charred',(x,y0,7.147),(x,y1,7.147),.188,.254)
            for h in (3.88,6.996):m.beam('OldLacquer',(x,y0,h),(x,y1,h),.249,.031)
    for y in (21.103,23.664):
        spar(m,'Elm',(-52.752,y,7.184),(-49.559,y,7.184),.257,.207)
        spar(m,'Elm',(-52.752,y,3.712),(-49.559,y,3.712),.247,.177)
    return pivot(m,(AX,18.,2.))

def lattice():
    m=Kit('DyersJoinery')
    m.part='Wainscot and inner sashes'
    for x,y0,y1 in ((-52.515,5.521,17.481),(-42.438,5.521,27.121)):
        for a,b in each(arc(y0,y1,round((y1-y0)/3.7))):
            screen(m,(x,a),(x,b),HALL,3.746,'screen')
        m.box('Brick',(x,(5.524+6.182)/2,HALL/2),(.217,.675,HALL))
        for a,b in each(arc(5.523,13.846 if x<-47. else 17.508,3)):
            screen(m,(x,a),(x,b),LOFT,7.216,'screen')
    m.part='Rafter screens'
    for x in (-49.845,-45.067):
        for a,b in [(5.563,9.161),(12.524,17.483),(26.58,30.036)]:
            screen(m,(x,a),(x,b),HALL,3.67,'transom')
            screen(m,(x,a),(x,b),LOFT,7.21,'transom')
    # Punched lintel, gable infill and dentil band over the high floor.
    for y in (5.45,9.192,12.54,17.51,26.593,31.198):
        for x0,x1 in [(-52.53,-49.916),(-49.916,-45.108),(-45.108,-42.588)]:
            if x0<-50. and y in (9.192,12.54,17.51,26.593):continue
            if x0>-46. and y in (9.192,12.54,17.51):continue
            screen(m,(x0,y),(x1,y),LOFT,7.212,'transom')
        if y in (5.45,31.198):
            for x in arc(-52.403,-42.716,31):
                m.box('Timber',(x,y,6.463),(.063,.122,.117))
                m.post('Brass',x,y,6.321,.103,.014,6,.024)
    return pivot(m,(AX,18.,2.))

def tiled(name,w,b,h,hip,deep=False):
    m=Kit(name)
    roof(m,0,w,b,h,hip,rich=True)
    # Structural purlins, tile shadows, wavy planking backing the ceiling.
    m.part='Rafting'
    a=b*.5;c=w*.5-.43
    for side in [-1,1]:
        m.beam('Timber',(side*(a-.409),-c,-.167),(side*(a-.409),c,-.167),.192,.173)
        for y in arc(-c,c,ceil(c*5.93)):
            low=V((side*(a-.152),y,-.121));top=V((0.,y,h-.152))
            bent=mid(low,top,.51)-Z*h*.113
            for q,r in ((low,bent),(bent,top)):m.beam('Elm',q,r,.112,.139)
    if deep:
        for x in arc(-a+.616,a-.616,5):m.beam('Timber',(x,-c,-.196),(x,c,-.196),.201,.141)
    return m

def shell(m,x1,x2,y1,y2,n,height,front,side):
    # Walls on every side of a solid collision volume. The dye house has its
    # own wheel door and running shutters overlooking the water.
    for level in range(n):
        z=height*level/n
        h=height/n
        for x in [x1,x2]:
            stepped=level or x==front
            k=round((y2-y1)/4.2)
            for a,b in each(arc(y1,y2,k)):
                screen(m,(x,a),(x,b),z,z+h,'screen' if stepped else 'post')
                if not stepped:m.box('Lime',(x,(a+b)/2,z+h/2),(.207,b-a,h))
                m.post('Elm',x,a,z,h,.144,12)
            if level==0:
                m.beam('Brick',(x,y1,.205),(x,y2,.205),.241,.41)
                m.beam('Stone',(x,y1,.422),(x,y2,.422),.281,.076)
            m.beam('Timber',(x,y1-.207,z+h-.13),(x,y2+.207,z+h-.13),.294,.263)
        for y in [y1,y2]:
            m.box('Lime',((x1+x2)/2,y,z+h/2),(x2-x1,.216,h))
            for x in arc(x1,x2,ceil((x2-x1)/2.56)):
                m.beam('Timber',(x,y,z),(x,y,z+h),.192,.29)
            for o in [.21,.91,h-.41,h-.119]:
                m.beam('Charred',(x1-.147,y,z+o),(x2+.147,y,z+o),.291,.144)
            if y==side:
                for f in (.25,.75):
                    x=x1+f*(x2-x1)
                    screen(m,(x-.69,y+.134),(x+.69,y+.134),z,z+h-.026,'screen')
    m.box('Charred',((x1+x2)/2,(y1+y2)/2,height-.073),(x2-x1+.27,y2-y1+.31,.176))

def outbuildings():
    for name,block in (('ClothStore','Store'),('DyeMill','WheelHouse'),('DyeKitchen','Weft')):
        m=Kit(name)
        for r in volumes(block):
            x,y,z=r['p'];a,b,c=r['size']
            m.part=name+' lower wall'
            shell(m,x-a*.5,x+a*.5,y-b*.5,y+b*.5,2 if c>5. else 1,c,x+.5*a,y+.5*b)
            if name=='DyeMill' and c>6:
                m.part='Mill door'
                for i in range(7):
                    q=21.72+i*.229
                    spar(m,'Elm',(-58.053,q,1.303),(-58.053,q,3.516),.108,.226,up=X)
                for h in (1.478,2.156,3.324):
                    spar(m,'Charred',(-57.979,21.579,h),(-57.979,23.243,h),.092,.179)
                for y0 in (21.564,23.266):
                    m.post('Timber',-58.041,y0,1.21,2.468,.129)
                    m.ring('Brass',(-57.919,y0,2.391),.109,.014,16,X)
            if name=='ClothStore':
                m.part='Side door'
                for q in arc(-41.941,-40.189,9):
                    m.beam('Elm',(q,6.932,.23),(q,6.932,2.796),.188,.093,up=Y)
                for q in [-42.102,-40.022]:
                    m.post('OldLacquer',q,6.926,.12,3.36,.126)
                spar(m,'Charred',(-42.343,6.859,2.811),(-39.72,6.859,2.811),.325,.196)
        yield pivot(m,{'ClothStore':(-40.35,11.906,0.),'DyeMill':(-62.21,32.,0.),'DyeKitchen':(-35.73,32.,0.)}[name])
def lanterns():
    m=Kit('DyersLights')
    u=m.rng.uniform
    # Corridors receive small irregular pairs. Some unlit silk separates the pools of colour.
    import dye_yard as y
    for i,(x0,y0,z0,s,shade,bar,lm) in enumerate(y.LAMPS):
        m.part='Silk light '+str(i+1)
        lamp(m,x0,y0,z0,s,shade,True,max(.052,(bar-z0)/s-.39))
        m.rod('Cord',(x0,y0,z0+s*.391),(x0,y0,bar),.009,6)
        if abs(x0-AX)<2.2:
            arm=V((AX+(2.392 if x0>AX else -2.392),y0,bar))
            m.beam('Charred',arm,(x0,y0,bar),.052)
            m.beam('Elm',arm-Z*.177,(x0,y0,bar),.031)
        else:m.beam('Bamboo',(x0-.281,y0,bar),(x0+.176,y0,bar),.049)
        for j in range(8):
            a=tau*j/8.
            o=V((x0,y0,z0))+V((cos(a),sin(a),0))*.107*s
            m.cord('Oak',o-Z*.332*s,o-Z*.447*s,.012,.003,5)
    return pivot(m,(AX,18.,2.))
def author():
    yield from (skeleton(),lattice(),lanterns())
    yield from outbuildings()
    yield tiled('DyeRoof',12.547,5.32,1.728,.409,True)
    yield tiled('DyeSide',11.21,4.29,1.335,.311)
    yield tiled('DyeShed',12.984,9.84,2.15,.722,True)
