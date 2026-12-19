"""Walkable audience galleries and cedar benches for the Peony Shed."""
from bian_peony import *

def railing(m,a,b,z=DECK,h=.964,spaced=True):
    a=V((*a,z));b=V((*b,z))
    d=(b-a).normalized()
    L=(a-b).length
    n=max(1,round(L/1.915))
    for i in range(n+1):
        p=a.lerp(b,i/n)
        x,y,_=p
        if i in (0,n) and not spaced:continue
        m.lathe('OldLacquer',p,[(0,.094),(.105,.098),(.147,.067),(.875,.063),(.912,.087),
                (.949,.087),(1.057,.081),(1.077,.063)],8)
        m.lathe('Brass',p+Z*1.063,[(0,.079),(.054,.074),(.066,.045),(.097,.066),(.138,.034),(.153,.002)],10)
    for q,w,key in [(.055,.141,'Elm'),(.164,.048,'Sealed'),(.616,.065,'Vermilion'),(.862,.061,'Elm'),(.95,.096,'Sealed')]:
        spar(m,key,a+Z*q,b+Z*q,w,w*.847)
    k=max(2,round(L/.227))
    for j in range(1,k):
        p=a.lerp(b,j/k)
        m.box('OldLacquer',p+Z*.393,(.052,.056,.447))
    fret(m,a,b,.65,.177,max(3,round(L/.479)),.019)

def cross():
    m=Kit('PeonyCross')
    m.part='Deck'
    flooring(m,-12.41,12.41,-1.58,1.60,DECK)
    for y in (-1.47,1.48):
        for z,w,h,key in [(3.872,.357,.369,'Sealed'),(4.124,.37,.137,'Charred'),
                          (7.067,.282,.316,'OldLacquer'),(7.327,.338,.183,'Sealed'),(7.979,.311,.264,'Timber')]:
            spar(m,key,(-12.4,y,z),(12.4,y,z),w,h)
        for x in (-5.85,-2.16,2.16,5.85):
            cap(m,x,y,3.781,0,False)
            cap(m,x,y,7.04,DECK,False)
            brackets(m,x,y,7.372,1 if x>0 else -1,.774,True)
            for k in (-X,X):
                apron(m,(x,y,3.71),k,.842)
                apron(m,(x,y,6.96),k,.932)
            m.post('Iron',x,y,.293,.133,.143,12)
            m.post('Brass',x,y,3.248,.036,.147,12)
    for y in (-1.47,1.48):railing(m,(-9.39 if y<0 else -12.3,y),(9.39 if y<0 else 12.3,y),spaced=False)
    for x in arc(-12.29,12.29,57):
        m.box('Elm',(x,.01,3.999),(.124,3.523,.223))
        m.box('OldLacquer',(x,.012,8.082),(.107,4.6,.103))
    m.part='Lanterns'
    for s in (-1,1):
        for x in (-8.06,-4.03,-1.52,1.52,4.03,8.06):
            y=s*1.535
            # Keep the underside of the red gallery lanterns just above a running eye.
            for z in (2.947,6.672):
                m.rod('Iron',(x,y,z+(.245 if z>3 else .319)),(x,y,z+(.373 if z>3 else .711)),.018,6)
                lamp(m,x,y,z,.663 if z>3 else .811,'EmberPaper' if z>3 else 'Amber',z>3)
                if z>3:
                    # Arc of small pennants above the upper openings.
                    for k in (-1,1):
                        run=1.177 if abs(x)<4.1 and (abs(x)<1.57 or k*x<0) else 1.784
                        m.cord('Cord',(x,y,z+.282),(x+k*run,y,z+.282),.166,.011)
                        for j in range(4):
                            u=.156+.232*j;cx=x+k*run*u
                            pt=V((cx,y,z+.283-.664*u*(1-u)))
                            m.patch('Reserve' if (j+k)%2 else 'Madder',[
                                [pt-X*.134,pt+X*.134],[pt-X*.119-Z*.187+Y*.016,pt+X*.151-Z*.202-Y*.039],
                                [pt+X*.048-Z*.33+Y*.028,pt+X*.071-Z*.31+Y*.025]],True,s<0)
    return m

def wing(k):
    m=Kit('PeonyWing'+('West' if k<0 else 'East'))
    # Centred at the wing midpoint. X increases east, Y increases downstream.
    m.part='Wing'
    flooring(m,-1.52,1.52,-6.29,6.14,DECK)
    for i in (-1,1):
        x=1.42*i
        for z,w,h,key in [(3.871,.327,.369,'Sealed'),(4.121,.351,.138,'Charred'),
                           (7.082,.276,.317,'OldLacquer'),(7.312,.336,.218,'Sealed'),(7.989,.311,.285,'Timber')]:
            spar(m,key,(x,-6.293,z),(x,9.23,z),w,h)
        for y in WINGS:
            y+=72.5
            cap(m,x,y,3.781,0,False)
            cap(m,x,y,7.04,DECK,False)
            brackets(m,x,y,7.372,i,.784,True)
            for d in (-Y,Y):
                apron(m,(x,y,3.71),d,.914)
                apron(m,(x,y,6.976),d,.884)
            m.post('Iron',x,y,.293,.133,.143,12)
            m.post('Brass',x,y,3.248,.036,.147,12)
            spar(m,'Elm',(-1.625,y,3.831),(1.625,y,3.831),.236,.275)
        if i==k:
            for lo,hi in [(-6.16,-3.667),(-1.1,9.19)]:
                railing(m,(x,lo),(x,hi),spaced=False)
        else:railing(m,(x,-6.16),(x,6.25),spaced=False)
    for y in arc(-6.24,6.09,31):
        m.box('Elm',(0,y,3.966),(3.269,.121,.213))
        m.box('OldLacquer',(0,y,8.104),(4.38,.15,.136))
    for v in (-1,0,1):
        screen(m,(-1.36+v*.0+.92*(v+1),-6.14),(-.462+.92*(v+1),-6.14),4.268,6.987,'screen')
    for y in (-4.12,.041,4.23):
        for x in (-1.373*k,1.365*k):
            for z in (2.851,6.671):
                lamp(m,x,y,z,.574 if z>3 and x*k>0 else .692 if z>3 else .914,'EmberPaper' if x*k<0 else 'Amber',x*k<0,.294 if z>3 and x*k>0 else .195 if z>3 else .408)
    m.part='Wings'
    sx=k*3.15
    a,b,w,count=STAIR
    a+=72.5;b+=72.5
    flooring(m,sx-1.631,sx+1.631,b-2.58,b,DECK,True)
    railing(m,(sx+k*1.059,b-2.483),(sx+k*1.059,b))
    railing(m,(sx-k*1.489,b-2.483),(sx+k*1.013,b-2.483))
    for y in (b-2.481,b):
        cap(m,sx+k*1.033,y,3.985,0,False)
        m.box('Elm',(sx,y,3.987),(3.166,.252,.34))
    for i in (-1,1):
        x=sx+i*(w/2-.03)
        for h in (-.174,.916):
            spar(m,'Timber' if h<0 else 'Sealed',(x,a,max(.038,h)),(x,b,DECK+h),.176 if h<0 else .112,.228 if h<0 else .107)
        for j in range(count+1):
            u=j/count
            y=a+(b-a)*u
            z=DECK*u
            r=.046 if j%4 else .075
            m.post('Elm',x,y,max(0,z-.171),.973+min(.171,z),r,8)
            if not j%4:m.post('Brass',x,y,z+.974,.043,r,8)
    for j in range(count):
        y=a+(b-a)*(j+.5)/count
        z=DECK*(j+1)/count
        board(m,'Timber' if j%4==1 else 'Deck',(sx-w/2,y,z),(sx+w/2,y,z),(a-b)/count+.022,.102)
        m.box('Elm',(sx,y+.146,z-.124),(w,.051,.143))
    return m

def bench():
    m=Kit('AudienceSeat')
    for y in (-.128,.128): board(m,'Elm',(-.5,y,1.),(.5,y,1.),.254,.152,pins=False)
    for x in (-.403,.0,.403):
        for y in (-.164,.164):
            m.box('Sealed',(x,y,.426),(.028,.103,.849))
            m.box('Iron',(x,y,.083),(.029,.109,.127))
        m.box('OldLacquer',(x,0,.75),(.037,.485,.169))
        m.box('Oak',(x,0,.28),(.025,.425,.117))
    for y in (-.198,.198):
        m.box('Timber',(0,y,.64),(.932,.067,.278))
        m.box('Ochre',(0,y,.663),(.933,.071,.038))
        for x in (-.368,-.19,.19,.368):m.rod('Brass',(x,y,.66),(x,y*1.195,.66),.014,9)
    return m
def steps():
    m=Kit('BoxStep')
    for i in range(6):
        y=-.846+i*.196
        m.box('Deck',(0,y,.916),(.998,.192,.168))
    for x in (-.448,-.216,0.,.216,.448):
        m.box('Charred',(x,-.356,.437),(.036,1.176,.842))
    m.box('Elm',(0,-.912,.447),(1.002,.081,.884))
    return m
def pillar():
    m=Kit('HighTraverse')
    m.lathe('Stone',(0,0,0),[(0,.29),(.112,.32),(.133,.274),(.176,.226),(.282,.236),(.384,.173)])
    m.post('Sealed',0,0,.231,WIRE+.777,.135,16,.111)
    for z in (.411,.534,DECK,DECK+1.54,WIRE-.155,WIRE+.213,WIRE+.732,WIRE+.899):
        m.post('Iron',0,0,z,.121,.147,16)
        m.post('Brass',0,0,z+.097,.02,.149,16)
    for j in range(8):m.ring('Bamboo',(0,0,WIRE-.097+j*.033),.148,.0168,14)
    for k in (-1,1):
        m.box('Timber',(0,k*.414,6.997),(.12,.949,.11))
        m.beam('OldLacquer',(0,0,6.541),(0,k*.81,7.016),.085)
        lamp(m,0,k*.872,6.672,.556,'EmberPaper',True,.17)
    return m
def author():
    a=Kit('LowerShed')
    roof(a,8.235,16.899,4.528,1.327,.47)
    b=Kit('GalleryShed')
    roof(b,8.205,18.92,4.534,1.394,.339)
    return [wing(-1),wing(1),cross(),a,b,bench(),steps(),pillar()]
