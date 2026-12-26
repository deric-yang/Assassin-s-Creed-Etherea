"""Cut tile, raised lintels and ornaments for the five towers.
All positions before import share the same right-turn convention as
the navigation ledger. Keep the four common roofs instantiable.
"""
from bian_mesh import *
from bian_roofs import roof,brackets,fascia
from bian_goods import lamp
from bian_dusk import drape,hanging
from bian_precincts import plaque
from precinct_frame import support
from wine_crowns import CYMAS,PANELS
from wine_lane import RISE
import sys

def contact(name):
    w,d,h,hip,_,_=CYMAS[name]
    m=Kit(name+'Walk')
    a=d*.5;b=w*.5;r=min(a,b*.87)
    g=b-r*hip
    # Use the same break points as the tiled roof. Give the very narrow
    # coping a softly rolled cap. Close the returns along the eave.
    ts=[0,.135,.30,.48,.7,.88,hip,1.]
    xx=sorted(set([s*a*(1-u) for u in ts for s in (-1,1)]+[-.57,-.144,.144,.57]))
    yy=sorted({s*b*u for s in [-1,1] for u in (0.,.25,.5,.62,.73,.81,.91,1.)}
              |{s*(b-u*r) for u in ts for s in (-1.,1.) if u<=hip})
    def p(x,y):
        u=1.-abs(x)/a
        if abs(y)>g+.001:u=min(u,(b-abs(y))/r)
        t=knot((abs(y)-.64*b)/(.36*b))
        z=.076+h*(.47*u+.53*u*u)+(1-u)**1.8*t*t*.49
        if abs(y)<g+.002:z+=knot((.57-abs(x))/.426)*(.263+.117*(abs(y)/g)**6)
        return V((x,y,z))
    for i,j in each(xx):
        for u,v in each(yy):
            # The gable has a discontinuity at g. Do not fill the entire
            # last strip with a wedge extending past the outside board.
            out=(abs(u)+abs(v))*.5>g and hip>0
            def pt(x,y):return p(x,y+(.003 if y>0 else -.003) if out and abs(abs(y)-g)<.001 else y)
            ids=m.ids([pt(i,u),pt(j,u),pt(j,v),pt(i,v)])
            if (i+j)*(u+v)>0:
                m.face('Tile',ids[:3]);m.face('Tile',[ids[0],*ids[2:]])
            else:
                m.face('Tile',ids[1:]);m.face('Tile',[ids[3],*ids[:2]])
    for s in [-1,1]:
        rims=[(p(a*s,i),p(a*s,j)) for i,j in each(yy)]
        rims.extend((p(j,s*b),p(i,s*b)) for i,j in each(xx))
        for v,w0 in rims:
            pts=[v,v-Z*.349,w0-Z*.349,w0]
            m.face('Tile',m.ids(pts if s>0 else pts[::-1]))
        if hip:
            for x,y in each(xx):
                r0=p(x,g*s);r1=p(y,g*s)
                lo=p(x,(g+.003)*s);hi=p(y,(g+.003)*s)
                if max(r0.z-lo.z,r1.z-hi.z)>.04:
                    m.face('Tile',m.ids([r0,lo,hi,r1]))
    return m

def capital(name):
    width,depth,h,hip,span,run=CYMAS[name]
    m=Kit(name)
    high=name=='SongHallTop'
    roof(m,0,width,depth,h,hip,temple=True,rich=not high)
    support(m,0,width,depth,h,hip,span,run,True)
    m.part='Centre beam'
    for s in (-1,1):
        y=s*span*.5;x=s*run*.5
        for z,w,th,shade in [(-.19,.23,.258,'Vermilion'),(-.302,.273,.048,'Burnished'),(-.415,.241,.171,'OldLacquer')]:
            m.box(shade,(0.,y,z),(run+.318,w,th))
            m.box(shade,(x,0.,z),(w,span+.318,th))
    # Each outer rafter picks up a projecting brace. Close the long walk
    # with a run of red lamps above, ochre under the inner lintel.
    if high:
        for s in (-1.,1.):
            for y in arc(-16.72,16.72,8):
                m.beam('Vermilion',(s*10.82,y,-.317),(s*15.797,y,-.313),.213,.224)
                m.beam('Jade',(s*11.10,y,-1.374),(s*15.15,y,-.431),.177,.164)
                m.box('Burnished',(s*15.793,y,-.316),(.083,.216,.229))
                hanging(m,s*15.216,y,-.418,.824,'JewelPaper')
            m.beam('Timber',(s*15.27,-16.97,-.237),(s*15.27,16.97,-.237),.229,.247)
            for x in [-9.4,-5.86,-3.28,3.28,5.86,9.4]:
                m.beam('OldLacquer',(x,s*16.516,-.227),(x,s*18.861,-.21),.204,.21)
                hanging(m,x,s*18.269,-.268,.893,'FlameSilk')
            for x in (10.97,-10.97):
                m.beam('Jade',(x,s*16.71,-.66),(x*1.324,s*18.3,-.119),.334,.261)
                hanging(m,x*1.32,s*18.3,-.21,1.09,'Amber')
    elif name!='SongWalkTop':
        for s in [-1,1]:
            for t in arc(-span*.49,span*.49,4):
                lamp(m,(run*.5+.799)*s,t,-1.147,1.12,'FlameSilk',True,.611)
    return m

def brow(name):
    m=Kit(name);w,d,stations=PANELS[name]
    e=.5*w
    m.part='Turning corners'
    def edge(u,t):
        return V((d*(1-u),t,-.356+.283*u+.461*u*u+.263*(1.-u)**2*(abs(t)/e)**9))
    rows=[0.,.18,.45,.73,1.]
    col=arc(-e,e,max(12,round(w/.82)))
    sheet=[[edge(i,j) for j in col] for i in rows]
    m.patch('Tile',sheet,True,True)
    m.patch('Vermilion',[[q-Z*.062 for q in row] for row in sheet],False,False)
    fascia(m,sheet[0],True,'Vermilion',.933)
    n=round(w/.248)
    for i,t in enumerate(arc(-e,e,n)):
        pts=[edge(u,t)+Z*.023 for u in rows]
        pts[0]+=X*.116
        m.pipe('Glaze' if i%5 else 'Tile',pts,.066,7,Y)
        m.rod('Burnished' if i%2==1 else 'Tile',pts[0],pts[0]+X*.04,.069,8)
        if i%2==1:
            m.beam('OldLacquer',pts[0]-X*.171-Z*.23,pts[-1]-Z*.305,.093,.141)
            m.box('Vermilion',pts[0]-X*.17-Z*.223,(.093,.114,.186))
    m.part='Lintel'
    for k,z,t,h in [('Vermilion',-.28,.328,.343),('OldLacquer',-.527,.306,.185),('GoldCord',-.487,.319,.023)]:
        m.box(k,(0,0,z),(t,w-.22,h))
    for i,t in enumerate(stations):
        if abs(t)<.01 and name=='SongBrow':continue
        brackets(m,0.,t,-.976,1,.83,True)
        m.beam('OldLacquer',(0.,t,-.664),(d-.09,t,-.521),.143,.172)
        m.box('Burnished',(d-.097,t,-.52),(.035,.156,.182))
        lamp(m,d*.71,t,-1.237,1.068 if name=='SongBrow' else .907,
             'JewelPaper' if i%2 else 'HoneySilk',i%2==1,.523)
    if name=='SongBrow':
        for i,s in each(stations):
            if abs(i+s)<4.:continue
            drape(m,(1.369,i,-.699),(1.369,s,-.699),.285,.312,'MountedMadder',i)
    return m

def author():
    makers={}
    for name in CYMAS:
        makers[name]=(capital,name)
        makers[name+'Walk']=(contact,name)
    for name in PANELS:makers[name]=(brow,name)
    makers.update(furnish())
    for key,(fn,*args) in makers.items():
        if '--only' in sys.argv and key not in sys.argv:continue
        m=fn(*args)
        assert m.name==key
        yield m

# Coffers over a triple-height well. The outer nine bays carry narrow
# turquoise soffits. Each centre is a faceted lotus of folded timber.
def coffer():
    m=Kit('SongCoffer')
    m.part='Gilt soffits'
    m.box('Elm',(0,0,-.179),(33.61,22.081,.12))
    for y in [-11.12,-5.87,-4.43,4.43,5.87,11.12]:
        for slot,wide,deep in [('Jade',.61,.35),('Burnished',.586,.397),('Vermilion',.441,.527)]:
            m.beam(slot,(-16.89,y,-deep+.1),(16.89,y,-deep+.1),wide,.17)
    for i,x in enumerate(arc(-16.8,16.8,8)):
        for slot,wide,deep in [('OldLacquer',.474,.42),('Burnished',.382,.486),('Timber',.338,.598)]:
            m.box(slot,(x,0.,.098-deep),(wide,22.036,.173))
        if i<8:
            for s in (-1,1):
                for j in [-1.,1.]:
                    a=x+2.1
                    y=s*8.425
                    m.beam('Jade',(a+j*.112,y-2.331,-.321),(a-j*1.674,y,-.321),.157,.157)
                    m.beam('Jade',(a+j*.112,y+2.331,-.321),(a-j*1.674,y,-.321),.157,.157)
                m.ring('GoldCord',(a,y,-.362),1.091,.056,12)
                m.ring('Vermilion',(a,y,-.366),.886,.094,12)
                m.lathe('Burnished',(a,y,-.424),[(-.186,.17),(-.076,.414),(0,.64),(.091,.512)],8,smooth=False)
    for c in [-8.28,0,8.28]:
        cen=V((c,0,-.53))
        for j in range(6):
            col=['Brass','OldLacquer','Jade'][j%3]
            m.ring(col,cen-Z*(.049*j),4.021-.137*j,.118 if j%3 else .087,8)
        m.lathe('Jade',cen,[(-.217,3.438),(-.047,3.78),(.218,3.636)],16,smooth=False)
        for i in range(16):
            a=i*pi/8
            u=V((cos(a),sin(a),0));v=Z.cross(u)
            for k in (-1,1):
                edge=[cen+u*r+v*(k*w)-Z*h for r,w,h in [(.11,0.,.54),(.983,.112,.479),(2.021,.289,.467),
                    (2.61,.254,.383),(2.94,.141,.355),(3.16,.014,.273)]]
                m.pipe('Burnished' if i%2 else 'Cinnabar',edge,.071,5,Z)
                m.rod('Brass',edge[-1],edge[-1]+u*.181,.106,6,.042)
            m.box('GoldCord',cen+u*3.777-Z*.266,(.182,.251,.178),i*22.5)
        for z,shade,r in [(-.346,'OldLacquer',1.24),(-.483,'Jade',.947),(-.571,'Burnished',.736),
                            (-.712,'OldLacquer',.446),(-.778,'Burnished',.231)]:
            m.rod(shade,cen+Z*z,cen+Z*(z+.193),r,12)
        m.rod('Burnished',cen-Z*.733,cen-Z*1.299,.026,7)
        # A small pool of warm paper light within the real bronze shade.
        lamp(m,c,0.,-2.693,1.317,'Amber',False,.336)
    return m

def canopy():
    m=Kit('SongPortal')
    m.part='Hawthorn'
    from bian_studio import curtains
    plaque(m,'丰乐楼',(-1.211,0.,3.286),180.,.922)
    for s in [-1,1]:
        m.beam('Elm',(-1.261,s*1.345,3.344),(-.081,s*1.345,3.9),.119,.16)
        m.beam('Timber',(-1.223,s*1.88,3.724),(-.078,s*2.223,3.962),.128,.195)
        m.box('Burnished',(-1.274,s*1.921,3.25),(.124,.218,.237))
        for z in [-.111,.111]:
            m.ring('Brass',(-1.381,s*1.922,3.25+z),.082,.024,12,X)
        lamp(m,-1.28,s*2.613,2.618,1.231,'FlameSilk',True,.624)
        for x in (.11,-.11):
            plaque(m,'云开连画阁' if s>0 else '月出满金樽',(x,s*3.513,1.94),180.,.398,vertical=True)
    curtains(m,(.202,0.,3.651),Y,6.361,3.577,'Madder',.195,False)
    for j in [-1,1]:
        x=j*16.72+17.
        for i in [-1,1]:
            m.box('Vermilion',(x,i*8.335,3.969),(.222,4.978,.351))
            drape(m,(x,i*5.968,3.79),(x,i*10.97,3.79),.609,.424,'MountedMadder')
    return m

def fret(m,p,q,face):
    # A carved cloud spandrel. Offset the glaze and the fillet rather
    # than painting the edge into a single flat texture.
    d=(q-p).normalized();n=Z.cross(d)*face
    m.beam('Timber',p,q,.31,.297)
    for v,r,col in [(.134,.343,'Jade'),(.221,.35,'Burnished'),(.315,.369,'Vermilion'),(.388,.393,'Burnished')]:
        m.beam(col,p-Z*v,q-Z*v,r,.053 if v!=.315 else .154)
    for sign in [-1,1]:
        end0=q if sign<0 else p;v=d*sign
        end=end0+n*.175-Z*.36
        m.beam('OldLacquer',end-Z*.527,end+v*.82,.139,.199)
        m.box('Vermilion',end+v*.117-Z*.45,(.217,.118,.194))
        tip=[end+v*u-Z*w for u,w in [(1.261,.014),(.826,.093),(.577,.284),(.399,.478),
                                     (.322,.681),(.207,.731),(.157,.654),(.194,.56),(.256,.601)]]
        m.pipe('Burnished',tip,.027,5)
        m.ring('GoldCord',end+v*.397-Z*.119+n*.054,.101,.023,10,n)
        m.rod('Jade',end+v*.397-Z*.119,end+v*.397-Z*.119+n*.041,.09,8)

PILLARS=[-16.72,-12.77,-8.51,-4.25,0.,4.25,8.51,12.77,16.72]

def row():
    m=Kit('SongLanternRow')
    m.part='Paired columns'
    for i in range(4):
        z=RISE*(1+i)-.351
        for j,(a,b) in enumerate(each(PILLARS)):
            p=V((a,0,z));q=V((b,0,z))
            fret(m,p,q,1)
            if j not in (0,7) and i in (0,2):
                drape(m,p+Y*.262-Z*.439,q+Y*.262-Z*.439,.411,.319,'MountedMadder',.51*j)
            center=(a+b)*.5
            m.beam('Vermilion',(center-.19,-.33,z-.281),(center-.19,.512,z-.194),.075,.128)
            lamp(m,center-.19,.403,z-1.016,
                .911 if i<2 else .791,'Amber' if (i+j)%3 else 'FlameSilk',False,.687)
    return m

def balcony():
    m=Kit('SongBalcony')
    for i in range(4):
        z=RISE*(1+i)-.287
        for j,(a,b) in enumerate(each(PILLARS)):
            m.beam('Vermilion',(a,0.,z),(b,0.,z),.247,.291)
            m.beam('Brass',(a,0.,z-.114),(b,0.,z-.114),.267,.035)
            if i in (1,3):
                drape(m,(a,.113,z-.164),(b,.113,z-.164),.417,.309,'MountedMadder',.67*j)
            lamp(m,(a+b)*.5,0.,z-.891,.78,'JewelPaper',True,.757)
    return m

def foot():
    m=Kit('SongFootlights')
    for s in (-1,1):
        y=s*2.02
        m.box('Vermilion',(0.,y,3.467),(21.022,.229,.376))
        m.box('Brass',(0.,y,3.25),(21.062,.25,.044))
        for j in range(4):
            a=(j-2.)*4.7;b=a+4.7
            drape(m,(a,y+s*.075,3.24),(b,y+s*.075,3.24),.423,.273,'MountedMadder',j*.83)
            for x in (a+.36,b-.36):
                lamp(m,x,y+s*.064,2.391,.83,'Amber',False,.675)
    for x in [-9.4,-4.7,0,4.7,9.4]:
        for s in [-1.,1.]:
            m.beam('Timber',(x,s*2.017,-.527),(x,s*.847,-.177),.144,.172)
        m.box('Vermilion',(x,0.,3.431),(.228,4.273,.251))
        lamp(m,x,0.,2.738,.761,'HoneySilk',False,.453)
    return m

def furnish():
    return {'SongCoffer':(coffer,),'SongPortal':(canopy,),'SongLanternRow':(row,),
            'SongBalcony':(balcony,),'SongFootlights':(foot,)}
