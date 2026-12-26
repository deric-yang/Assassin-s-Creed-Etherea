"""Wet market under the bluff. The horned gate faces the borrowed masks.
Stone and timber profiles are measured against the live ramp ledger.
"""
from bian_dusk import *
from shadow_lane import NOOK

def link(m,p,q,dip=.59,key='Iron'):
    a=V(p);b=V(q);d=(b-a).normalized()
    count=max(2,round((a-b).length/.233))
    def point(t):return a.lerp(b,t)-Z*dip*(4.*t*(1.-t))
    up=Z if abs(d.z)<.69 else X
    for i in range(count):
        centre=point((i+.5)/count)
        axis=(point((i+1.)/count)-point(i/count)).normalized()
        rot=axis.cross(up).normalized()
        if i%2:rot=axis.cross(rot)
        m.pipe(key,[centre+axis*(.138*cos(t))+rot*(.069*sin(t))for t in arc(0,tau,8)[:-1]],.018,5,axis.cross(rot),True)

def shrine():
    m=Kit('DuskShrine')
    o=V((0,0,0))
    m.part='Sand'
    m.lathe('Iron',o,[(0,.231),(.061,.242),(.146,.13),(.235,.237),(.328,.345),(.342,.318)],16)
    for z,r in [(.034,.24),(.147,.138),(.315,.336)]:
        m.ring('Burnished',o+Z*z,r,.019,16)
    m.lathe('Gritstone',o,[(.33,.317),(.391,.23),(.395,.156)],16)
    for i in range(9):
        a=i*2.4
        h=.23+.19*(.5+.5*sin(i*15.88))
        foot=ray(a)*(.056+.019*i)+Z*.329
        tip=foot+ray(a)*.04+Z*h
        m.rod('Madder',foot,tip,.027,7,.034)
        m.melon('WickCore',tip+Z*.037,.021,.021,.061,7,4)
        for j in range(2):
            root=foot+ray(a+j*.443)*.058
            stick=root+Z*(.492+.056*cos(i*27))+ray(a)*(.071+.13*j)
            m.rod('Oak',root,stick,.006,5)
            m.rod('WickRed',stick,stick+Z*.02,.008,5)
    return m

def ward_gate():
    m=Kit('DuskFaceGate')
    m.part='Banners'
    for s in (-1,1):
        y=s*3.467
        o=V((0,y,0))
        # Stone sockets, iron shoes and red columns.
        block(m,'Stone',o+Z*.296,1.07,1.124,.454,.062)
        m.lathe('Grey',o,[(.16,.512),(.345,.517),(.379,.455),(.591,.373),(.702,.482),(.796,.414)],16)
        m.post('Vermilion',0,y,.759,7.02,.325,18,.288)
        for h in [1.18,3.278,5.053,7.111]:
            r=.33 if h<3.4 else .319
            m.post('Iron',0,y,h-.09,.18,r,16)
            for a in arc(0,tau,12)[:-1]:
                m.melon('Brass',o+Z*h+ray(a)*r,.026,.028,.026,6,4)
            for t in [-1,1]:m.ring('Brass',o+Z*(h+.08*t),r,.016,16)
        for i in range(11):
            m.ring('Cord',o+Z*(1.75+.061*i),.336,.035,15)
        m.box('Timber',(0,y,7.251),(3.53,.266,.253))
        for k in [-1,1]:
            brackets(m,0,y,6.584,k,1.49,True)
            m.beam('Oak',(0,y,4.512),(1.345*k,y,6.863),.196)
            m.box('Charred',(.083*k,s*2.75,5.259),(.215,1.499,.258))
            for i in [-1,1]:
                v=k*(1.407+.117*i)
                m.rod('Iron',(v,y,7.186),(v,y,7.585),.041)
            if k==1:
                label='千金买物' if s>0 else '不问来路'
                plaque(m,label,(.327,y,2.929),0,.396,'WovenGold','Sealed',True)
        # A long chain supports each hanging incense cup.
        z=2.91+.446*s
        for side in (-1,1):
            ys=y-1.216*s
            m.rod('Charred',(-1.64,ys,7.42),(1.64,ys,7.42),.091)
            link(m,(side*1.386,ys,7.435),(side*1.386,ys,z+.71),0)
            for a in arc(0,tau,3)[:-1]:
                p=V((side*1.386,ys,z))
                m.rod('Brass',p+ray(a)*.369,p+Z*.774,.012,5)
            m.lathe('Iron',p,[(-.252,.087),(-.178,.267),(-.066,.356),(.016,.384)],14)
            m.ring('Burnished',p,.37,.021,14)
            for i in range(11):
                m.melon('EmberPaper',p+ray(i*.571)*.255+Z*.052,.094,.081,.089,8,4)
                m.melon('WickCore',p+ray(i*.571)*.255+Z*.123,.035,.032,.089,6,4)
            m.rod('Vermilion',(side*1.433,y,7.165),(side*1.433,s*4.978,7.165),.072)
            hanging(m,side*1.433,y+s*.278,7.16,1.058,'FlameSilk')
            hanging(m,side*1.433,y+s*.944,7.16,.74,'JewelPaper')
        m.box('Charred',(.03,y+s*.61,6.171),(.244,1.36,.211))
        silk=V((.114,y+s*1.019,5.821))
        m.rod('Oak',silk-.566*Y,silk+.566*Y,.044)
        m.patch('MountedMadder',[[silk+Y*u+X*(.079*cos(7*u+2.41*t)+.283*t*t+.036*cos(48*u+2*t))-Z*t*(3.22+.144*sin(9.5*u)) for u in arc(-.487,.487,14)] for t in arc(0,1,13)],True,True)
        for v in (-.432,.432):
            m.pipe('GoldCord',[silk+Y*v+X*(.079*cos(7*v+2.41*t)+.283*t*t+.036*cos(48*v+2*t)+.012)-Z*t*(3.22+.144*sin(9.5*v))for t in arc(0,1,13)],.013,6,X)
    m.part='Carvers'
    m.box('Charred',(0,0,6.847),(.431,8.611,1.483))
    m.box('Vermilion',(0,0,5.58),(.533,7.51,1.192))
    for i in range(32):
        m.box('Vermilion',(.251,(i-15.5)*.245,6.728),(.121,.172,1.47))
    for z in [4.964,6.169,7.435]:
        m.box('Charred',(0,0,z),(.846,8.73,.273))
        for f in [-1,1]:
            m.box('Burnished',(.424*f,0,z),(.027,8.61,.046))
    for s in [-1,1]:
        drape(m,(.92,-3.61*s,7.146),(1.044,-1.281*s,6.988),.872,.497,'MountedMadder',.81,-.054)
        link(m,(.49*s,-3.451,5.381),(.49*s,3.451,5.381),1.49)
    plaque(m,'百面街',(-.593,0,5.476),180,.643,'GoldCord','Ink')
    roof(m,7.62,10.80,4.342,1.41,.53,temple=True,rich=True)
    return m

def plank():
    m=Kit('DuskHouseBridge')
    m.part='Stringers'
    # Deliberately cambered ends. Body and collision share all four knots.
    for s in (-1,1):
        for y in (-1.945,1.945):
            pts=[(s*x,y,z)for x,z in [(6.39,.001),(3.83,.777),(.85,1.68),(0,1.68)]]
            for a,b in each(pts):
                m.beam('Timber',V(a)-Z*.184,V(b)-Z*.184,.287,.379)
                m.beam('Brass',V(a)-Z*.061,V(b)-Z*.061,.297,.027)
            m.beam('Charred',(s*3.85,y,-1.38),(s*.61,y,1.39),.237)
            m.post('Timber',s*3.84,y,-1.76,2.46,.166,9)
            for z in (-.136,.066):
                m.ring('Cord',(s*3.84,y,z),.167,.046,10)
            m.beam('Charred',(s*3.9,y,-.091),(s*1.13,y,1.33),.116)
            railing(m,(s*5.375,y,.311),(s*.85,y,1.687),s,4)
            if s==1:railing(m,(-.85,y,1.681),(.85,y,1.681),1,1)
        m.beam('Charred',(s*3.841,-2.31,.313),(s*3.841,2.31,.313),.217,.267)
    m.part='Deck'
    for p,q,n in [((-6.431,0,-.01),(-.85,0,1.68),22),((-.85,0,1.68),(.85,0,1.68),7),((.85,0,1.68),(6.431,0,-.01),22)]:
        for j in range(n):
            a=V(p).lerp(V(q),(j+.014)/n)-Z*.077
            b=V(p).lerp(V(q),(j+.986)/n)-Z*.077
            m.beam(m.rng.choice(['Deck','Timber','Oak']),a,b,3.809,.149)
            for side in [-1,1]:
                t=a.lerp(b,.5)+Y*side*1.607+Z*.073
                m.melon('Iron',t,.019,.019,.012,6,4)
    return m

def water():
    m=Kit('DuskCanal')
    m.patch('WellWater',[[V((x,y,0)) for x in arc(-3.39,3.39,17)]for y in arc(-36.72,36.72,121)],True)
    return m

def slabs(code):
    m=Kit('DuskFlag'+str(code))
    flagging(m,-3,3,-3,3,0,1.209 if code else 1.01,.744 if code else .593)
    return m

def wall():
    m=Kit('DuskParapet')
    m.box('Brick',(-.15,0,-.855),(.671,5.01,1.622))
    for k in range(3):
        for l,r in bond(m,-2.5,2.5,6,k%2*.5,.132):
            ashlar(m,'KilnMoss' if k==1 else 'Stone',(.215,(l+r)*.5,-.221-.298*k),r-l-.012,.295,.016,.194)
    for l,r in bond(m,-2.5,2.5,6,0,.114):
        block(m,'Grey',(0,(l+r)*.5,.094),.518,r-l-.008,.196,.026)
    railing(m,(0,-2.5,-.019),(0,2.5,-.019),1,3,True)
    for z in (.32,.365):
        m.rod('Iron',(-.241,0,z),(.234,0,z),.075)
    m.ring('Iron',(.26,0,.187),.147,.029,12,X)
    return m

def west():
    m=Kit('DuskHighStair')
    flight(m,(4.54,0,0),(-4.54,0,NOOK-BED),24,4.93)
    for s in (-1,1):
        for j in range(24):
            h=(NOOK-BED)*(j+.5)/24
            m.box('Brick',(4.54-9.08*(j+.5)/24,s*2.408,(h-.227)*.5),(.379,.117,h+.09))
    return m

def festoon():
    m=Kit('DuskCord')
    m.cord('Cord',(0,-5,0),(0,5,0),1.146,.026,26)
    for j in range(7):
        y=(j-3)*1.312
        hanging(m,0,y,-1.146*(1.-(y/5.)**2),.427 if j%2 else .626,'HoneySilk' if j%3 else 'FlameSilk')
    return m

def author():
    yield water()
    for i in (0,1):yield slabs(i)
    for f in (plank,west,wall,ward_gate,shrine,festoon):yield f()
