"""White Alley. Measured shop fronts and two-storey workshops.
Local Z=0 at the worn stone or plank surface, same gaps as the contacts.
Repeated fittings are separate scenery instances in pale_stock.
"""
from bian_dusk import *
from pale_yards import (ROOMS,PORTS,LIFT,HEAD,WEST,EAST,END,EDGE,NOOK,POOL,
                        TITLES,CARRIES,LOFT,lengths,centre,ridge,platforms,bridge_rails,SPOUTS,MOUTH)
from bian_lode import tooth

# Main timber, paint, plaster, silk, luminous paper.
TINT={
    'Paper': ('Charred','Ink','Rag','Rag','ColdPaper'),
    'Clay':  ('Elm','Jade','ClayField','MountedWoad','Paper'),
    'Timber':('OldLacquer','Charred','Oak','MountedHemp','EmberPaper'),
    'Quiet': ('Charred','Vermilion','Lime','MountedMadder','HempPaper')
}

def stem(m,p,h,k):
    x,y,z=p
    block(m,'Grey',(x,y,z+.164),.425,.43,.263,.036)
    m.lathe('Stone',p,[(.14,.196),(.199,.211),(.253,.182),(.29,.197),(.337,.148)],10)
    m.post(k,x,y,z+.317,h-.32,.151,12,.124)
    for top in (.34,2.89,3.644):
        m.post('Iron',x,y,z+top,.107,.16,12)
        m.ring('Brass',(x,y,z+top+.1),.159,.009,12)

def woven(m,p,yaw,width,style):
    frame,trim,_,_,glow=TINT[style]
    # Tight head lattice over a framed light-transmitting panel. The
    # pierced middle row looks through to the furnishings on either side.
    def bar(k,x,z,w,h,d=.065,y=0.):
        m.box(k,p(x,y,z),(d,w,h),yaw)
    for z,h in [(.28,.519),(3.325,.432)]:
        bar(frame,0,z,width,h,.193)
    for z in (.16,.59,1.02,1.88,2.09,2.866,3.116,3.55):
        bar(trim,0,z,width,.077,.182)
    n=max(1,round(width/1.031))
    w=width/n
    for i in range(n):
        y=(i-(n-1)*.5)*w
        bar(frame,0,.867,w-.053,.662,.081,y)
        bar(glow,0,2.469,w-.063,.769,.029,y)
        bar('Rag' if style=='Paper' else 'Bamboo',0,3.024,w-.056,.145,.054,y)
        for j in [-1,1]:
            v=y+j*w*.467
            bar(frame,0,1.904,.063,2.848,.137,v)
            bar(trim,0,2.465,.036,.802,.081,y+j*w*.235)
            bar('Brass',0,.914,.036,.207,.113,y+j*w*.377)
            if style in ('Paper','Clay'):
                m.beam(trim,p(0,y+j*w*.404,1.542),p(0,y,1.811),.044)
                m.beam(trim,p(0,y+j*w*.404,1.542),p(0,y,1.224),.044)
        if style not in ('Paper','Clay'):
            for j in [-1,0,1]:bar(frame,0,1.525,.039,.792,.064,y+j*w*.234)
        bar(frame,0,2.399,w-.028,.048,.093,y)
        bar(frame,0,1.168,w-.027,.076,.112,y)

def boards(m,p,yaw,w,style):
    frame,trim,fill,_,_=TINT[style]
    m.box(fill,p(0,0,1.881),(.154,w,3.635),yaw)
    for z,h in ((.264,.522),(.59,.103),(1.003,.098),(3.331,.151)):
        m.box('Brick' if z<.3 else frame,p(0,0,z),(.246,w,h),yaw)
    if style=='Timber':
        n=round(w/.283)
        for i in range(n):
            y=(i+.5-n/2)*w/n
            m.box('Elm' if i%5 else 'Timber',p(0,y,1.98),(.184,w/n-.014,2.853),yaw)
    else:
        # Inset panel with a square iron grille or oblique clay lozenges.
        for side in (-1,1):
            for j in (-1,1):
                m.beam(frame,p(.11*side,.387*w*j,.787),p(.11*side,.387*w*j,3.29),.052)
            m.box(trim,p(.106*side,0,2.274),(.048,.632*w,.699),yaw)
            for j in range(8):
                y=(j-3.5)*w*.078
                m.box(frame,p(.157*side,y,2.274),(.057,.049,.755),yaw)
            for j in (-1,1):
                m.box(frame,p(.16*side,0,2.274+.368*j),(.072,w*.685,.059),yaw)

def gateway(m,p,yaw,room,w,main):
    frame,trim,_,silk,glow=TINT[room.style]
    m.box(frame,p(0,0,3.587),(.29,w+.131,.691),yaw)
    m.box('Stone',p(0,0,.034),(.423,w,.086),yaw)
    for z in (3.219,3.813):
        m.box(trim,p(0,0,z),(.34,w+.099,.086),yaw)
        m.box('Brass',p(0,0,z+.055),(.351,w+.132,.017),yaw)
    for t in (-1,1):
        for i in range(3):
            m.box(trim,p(.193*t,0,3.39+.131*i),(.099,w*.926,.053),yaw)
        for s in (-1,1):
            m.beam(frame,p(.338*t,w*.44*s,3.771),p(.078*t,w*.476*s,2.772),.136)
            m.box(trim,p(0,w*.443*s,3.631),(.914,.113,.164),yaw)
            for i in range(4):
                m.box(trim,p(.244*t,(w*.396-.133*i)*s,3.43),(.056,.051,.324),yaw)
    if main:
        plaque(m,TITLES[room.name],p(.411,0,3.505),yaw,.532,
               'Ink' if room.style=='Paper' else 'Burnished',
               'ColdPaper' if room.style=='Paper' else 'Ink')
        for side in (-1,1):
            x=side*(w*.5+.229)
            drape(m,p(.736,x,3.494),p(.742,x+2.28*side,3.637),.632,.263,silk,side)
            hanging(m,*p(.776,x,3.469),.516,glow)
    else:
        drape(m,p(.293,-w*.46,3.349),p(.295,w*.46,3.349),.158,.259,silk)

def house(room):
    x,X1,y,Y1=room.plan
    m=Kit('Pale'+room.name)
    mid=centre(room)
    z=room.z
    frame,trim,fill,silk,glow=TINT[room.style]
    corners=set()
    front=next((k for k in ('S','E','W') if k in room.gates))
    for edge,at,a,b,gaps in room.edges():
        m.part='Joinery'
        u,v={'E':(0,1),'N':(90,-1),'S':(-90,1),'W':(180,-1)}[edge]
        def point(l,h=0):
            return (at,l,z+h) if edge in 'WE' else (l,at,z+h)
        def post(t):
            if point(t) in corners:return
            corners.add(point(t))
            stem(m,point(t),4.031,frame)
            p=tr(*point(t),u)
            for s in (-1,1):
                m.beam(frame,p(.01,0,3.197),p(.009,.587*s,3.763),.109)
            if room.name not in CARRIES:
                m.beam(frame,p(-.46,0,3.881),p(1.007,0,3.881),.142,.184)
                m.beam(frame,p(.038,0,3.496),p(.721,0,3.906),.152,.129)
        for l,r in lengths(a,b,gaps):
            n=max(1,round((r-l)/3.199))
            for i in range(n):
                c=l+(r-l)*i/n
                d=l+(r-l)*(i+1)/n
                post(c)
                fn=woven if (edge in 'SE' or (i+int(not room.loft))%3==0) and d-c>1.1 else boards
                fn(m,tr(*point(.5*(c+d)),u),u,d-c,room.style)
            post(r)
        for l,r in gaps:
            gateway(m,tr(*point((l+r)/2),u),u,room,r-l,
                    edge==front and abs((r+l)/2-(a+b)/2)==min(abs((f+g)/2-(a+b)/2) for f,g in gaps))
        for h,o,d in [(3.68,.164,.257),(3.901,.261,.29),(4.053,.113,.218)]:
            m.beam(trim if h==3.68 else frame,point(a,h),point(b,h),d,o)
    m.part='Inner tie beams'
    # No intermediate obstructions in the nave, and room to string a screen.
    n=round((X1-x)/3.4)
    for i in range(n+1):
        cx=x+(X1-x)*i/n
        m.beam(frame,(cx,y-.501,z+3.93),(cx,Y1+.477,z+3.93),.187,.249)
        if room.name in CARRIES:continue
        for s in [-1,1]:
            end=mid[1]+s*(Y1-y)/2
            m.beam(trim,(cx,end,z+3.93),(cx,end-s*1.51,z+4.36),.122)
            m.beam(frame,(cx,end-s*1.51,z+3.89),(cx,end-s*1.51,z+4.438),.14)
    for i in range(1,9):
        cy=y+(Y1-y)*i/9
        m.beam('Oak',(x,cy,z+4.013),(X1,cy,z+4.013),.106,.091)
    if room.loft:
        m.part='Loft'
        m.box('Charred',(mid[0],mid[1],z-.154),(X1-x+.11,Y1-y+.11,.174))
        planks(m,x,X1,y,Y1,z)
    elif room.name not in CARRIES:
        m.box(frame,(mid[0],mid[1],z+4.095),(X1-x+.136,Y1-y+.141,.095))
        for s in (-1,1):
            m.beam('Elm',(x,mid[1]+s*(Y1-y)*.242,z+3.873),
                   (X1,mid[1]+s*(Y1-y)*.242,z+3.873),.163,.153)
    if room.loft:
        m.box('Charred',(mid[0],mid[1],z+4.095),(X1-x+.136,Y1-y+.141,.095))
    return set_pivot(m,mid)

def planks(m,x,X1,y,Y1,z):
    n=max(3,round((Y1-y)/.329))
    for i in range(n):
        yy=y+(i+.5)*(Y1-y)/n
        for a,b in bond(m,x,X1,max(2,round((X1-x)/4.41)),(i%3)*.315,.318):
            m.box('Deck' if (i+b)%3.37>1.01 else 'Timber',(.5*(a+b),yy,z-.054),
                  (b-a-.008,(Y1-y)/n-.009,.106))

def canopy(room):
    m=Kit('Pale'+room.name+'Roof')
    x,X1,y,Y1=room.plan
    roof(m,4.243,X1-x+2.438,Y1-y+2.236,ridge(room),
         {'Timber':.314,'Paper':.68,'Quiet':.843,'Clay':.465}[room.style],
         temple=room.style=='Quiet')
    return m

def arch(j):
    m=Kit('PaleGate'+str(j))
    a,b=PORTS[j]
    h=(b-a)/2
    for s in (-1,1):
        y=(h-.078)*s
        block(m,'Gritstone',(0,y,.23),1.13,.667,.31,.06)
        stem(m,(0,y,0),4.424,'Charred')
        for t in (-1,1):
            m.beam('Timber',(1.01*t,y,4.043),(.08*t,y,2.919),.229)
            m.beam('Charred',(.063*t,y,3.098),(.09*t,y-1.267*s,4.072),.239)
            brackets(m,0,y,3.71,t,1.28)
            plaque(m,('只记生辰' if s>0 else '不留姓名') if j else
                   ('开门收木' if s>0 else '落闩封漆'),(.18*t,y,1.839),0 if t>0 else 180,.326,
                   'ColdPaper','Ink',True)
        for z in (.632,2.967):m.ring('Bamboo',(0,y,z),.177,.043,12)
    for z,k,depth,thick in [(3.989,'Oak',.41,.274),(4.358,'Elm',.587,.467),(4.651,'Charred',1.84,.219)]:
        m.box(k,(0,0,z),(depth,2*h+.684,thick))
    for i in range(-8,9):
        m.box('Brass',(.295,i*.363,4.361),(.057,.091,.379))
    for t in (-1,1):
        p=tr(0,0,0,0 if t==1 else 180)
        title=('白事巷' if j else '寿材街') if t==1 else '还阳路'
        for s in (-1,1):
            m.beam('Charred',p(.174,s*1.129,4.32),p(1.04,s*1.129,4.32),.136)
        plaque(m,title,p(1.073,0,4.243),0 if t==1 else 180,.844,'Ink' if j else 'GoldCord',
               'PaperAsh' if j else 'Sealed')
        for s in (-1,1):
            drape(m,p(.934,1.674*s,4.446),p(.888,h*s,4.294),.583,.263,'Rag' if j else 'MountedWoad',s*.88)
            hanging(m,*p(.784,(h-.496)*s,3.89),.73,'ColdPaper' if j else 'Paper')
    return m

def loft_lantern():
    # Suspended over each pair of trestles, between the eaves of the
    # shop and the drying shed. Keep the worker's actual exit open.
    m=Kit('PaleYoke')
    for side in (-1,1):
        y=side*5.024
        m.box('Elm',(0.,y,3.56),(.229,.646,.233))
        m.ring('Burnished',(0.,side*4.864,3.646),.084,.014,9,X)
    m.cord('Cord',(0.,-4.891,3.694),(0.,4.891,3.694),.458,.026,36)
    for side in (-1,1):
        m.cord('Cord',(0.,side*4.81,3.69),(0.,side*.052,3.183),.348,.015,18)
        drape(m,(0.,side*4.902,3.591),(0.,side*2.023,3.298),.352,.213,'MountedWoad',side*5)
    o=V((0.,.358,2.283))
    m.ring('Burnished',o+Z*.899,.069,.014,10,Y)
    m.lathe('OldLacquer',o,[(.721,.176),(.766,.318),(.792,.291),(.842,.127),(.864,.067)],8)
    m.lathe('HoneySilk',o,[(.119,.143),(.238,.237),(.652,.237),(.756,.149)],8)
    m.lathe('Burnished',o,[(.016,.047),(.052,.163),(.086,.211),(.122,.206),(.188,.173)],8)
    for j in range(8):
        d=ray(j*tau/8)
        m.pipe('Charred',[o+d*r+Z*z for z,r in [(.132,.153),(.238,.241),(.652,.241),(.77,.144)]],.012,5)
    for r,h in [(.195,.114),(.236,.257),(.236,.281),(.236,.616),(.236,.641),(.307,.792)]:
        m.ring('Burnished',o+Z*h,r,.013,8)
    m.melon('Vermilion',o,.044,.044,.073,7,4)
    return m

def gallery():
    m=Kit('PaleGallery')
    for a,b,c,d in platforms():
        w=b-a
        k=(a+b)/2
        y=(c+d)/2
        m.box('Charred',(k,y,NOOK-.152),(w,d-c,.138))
        if d-c<.3:
            m.box('Deck',(k,y,NOOK-.047),(w,d-c,.093))
            continue
        planks(m,a,b,c,d,NOOK)
        for h in (c+.127,d-.127):
            m.beam('Timber',(a,h,NOOK-.21),(b,h,NOOK-.21),.237,.21)
            m.beam('OldLacquer',(a,h,NOOK+3.36),(b,h,NOOK+3.36),.167,.196)
            for x,t in ((a+.24,1),(b-.24,-1)):
                m.beam('Elm',(x,h,NOOK-1.439),(x+1.32*t,h,NOOK-.224),.227)
                stem(m,(x,h,NOOK),3.464,'Charred')
                m.beam('Timber',(x,h,NOOK+2.781),(x+.71*t,h,NOOK+3.361),.146)
            for s in (-1,1):
                drape(m,(k,h,NOOK+3.399),(k+s*w*.456,h,NOOK+3.417),.562,.293,'Rag',turn=h)
            hanging(m,k,h,NOOK+3.394,.511,'ColdPaper')
            # The lane below is warm, the open upper passage is cold.
            # Keep the centreline and the coffered ends clear.
            m.beam('Burnished',(a+.017,h,NOOK-.319),(b-.017,h,NOOK-.319),.136,.025)
            e=.271*w
            drape(m,(k-e,h,NOOK-.262),(k+e,h,NOOK-.262),.145,.141,'MountedWoad',.27)
            for sign in (-1,1):
                hanging(m,k+sign*e,h,NOOK-.325,.409,'HoneySilk')
        for x in arc(a+.16,b-.16,round(w/.553)):
            m.beam('Elm',(x,c,NOOK-.223),(x,d,NOOK-.223),.161,.124)
        for x in arc(a,b,round(w/.378)):
            m.beam('Elm',(x,c-.325,NOOK+3.38),(x,d+.325,NOOK+3.38),.149,.145)
            for t in (-1,1):
                m.beam('Tile',(x,y,NOOK+4.037),(x,y+2.213*t,NOOK+3.423),.401,.149)
                m.rod('Glaze',(x,y,NOOK+4.138),(x,y+2.213*t,NOOK+3.513),.066,7)
        for t in (-1,1):
            m.beam('OldLacquer',(a,y+2.27*t,NOOK+3.386),(b,y+2.27*t,NOOK+3.386),.095,.156)
        m.beam('Tile',(a,y,NOOK+4.191),(b,y,NOOK+4.191),.184,.25)
    for a,b in bridge_rails():railing(m,a,b,n=max(3,round((b[0]-a[0])/1.369)))
    # The stair at the side of the yard is for carrying paper patterns.
    x,y=-211.73,87.28
    for j in range(25):
        h=(j+.5)*LIFT/25
        v=y+(j+.5)*9.58/25
        m.box('Elm',(x,v,BED+h-.171),(2.679,.384,.314))
        m.box('Deck',(x,v,BED+h-.033),(2.684,.39,.07))
        for t in (-1,1):
            m.box('Charred',(x+t*1.29,v,BED+h*.5-.115),(.128,.379,h+.29))
            if j%3==1:
                m.ring('Burnished',(x+t*1.083,v-.088,BED+h+.004),.044,.011,8)
    for t in (-1,1):
        a=V((x+t*1.26,y,BED));b=V((a.x,96.86,NOOK))
        for h in (-.201,.273,.931):
            m.beam('Charred',a+Z*h,b+Z*h,.11,.127)
        for i in range(23):
            p=a.lerp(b,i/22)
            k=i%4==0 or i==22
            m.box('OldLacquer' if k else 'Timber',p+Z*.457,(.114 if k else .071,)*2+(1.253 if k else .891,))
            if k:m.melon('Brass',p+Z*1.091,.061,.061,.113,7,4)
    for a,b in [(LOFT[0],LOFT[1]),(66.59,71.47),(111.02,115.90)]:
        m.box('Brick',(EDGE-.21,(a+b)*.5,BED+1.89),(.47,b-a,4.175))
        m.box('Stone',(EDGE-.068,(a+b)*.5,NOOK-.248),(.45,b-a,.329))
    return set_pivot(m,(-223.,96.,BED))

def canopy_cave():
    m=Kit('PaleVault')
    u=m.rng.uniform
    def cut(x,y):
        return -11.482+.376*sin(.381*y+.272*x)+.264*cos(.671*x)+.184*sin(1.913*x-.166*y)
    # The vault bridges both walls. The old loft has thick unbroken
    # clay above it. There is an outlet at the pond sill.
    m.part='Dripstone beds'
    rows=[]
    for y in arc(62.,140.1,86):
        rows.append([V((x,y,cut(x,y)+u(-.17,.2))) for x in arc(-263.71,-191.3,74)])
    m.patch('CliffBand',rows,False,True)
    for i in range(39):
        x,y=u(WEST,EAST),u(63.,139.)
        tooth(m,(x,y,cut(x,y)+.068),u(.491,1.836),u(.7,1.133 if x<EDGE or 96<y<109 else 2.644),'MossySpur')
    m.part='Bedded walls'
    path=[(EAST,HEAD),(EAST,END),(WEST,END),(WEST,HEAD)]
    for (x,y),(X1,Y1) in zip(path,path[1:]):
        a=V((x,y,BED-.77));b=V((X1,Y1,BED-.77))
        n=Z.cross(b-a).normalized()
        m.beam('CliffBand',a-n*.683+Z*7.,b-n*.683+Z*7.,1.,15.1)
        lining(m,a,b,15.61,15.61,.94)
    for x,v in lengths(WEST,EAST,PORTS):
        a,b=V((x,HEAD,BED-.74)),V((v,HEAD,BED-.74))
        lining(m,a,b,14.87,14.87,.959)
        if v<-251 or x>-198 or x<WEST+.01 or v>EAST-.01:
            m.beam('CliffBand',a-Y*.37+Z*6.42,b-Y*.37+Z*6.42,.574,15.11)
    return set_pivot(m,(-228.,101.,BED))

def family_shelf(m,x,y):
    """Seven packets in the rail bay above the pool. A folded sheet, a
    band of silk and a pierced cash coin held by it for the ferry toll."""
    # Read north to south facing the water. Raise the water side just
    # enough to let the player see the bundles from the bank.
    across=V((.972,0.,-.235)).normalized()
    up=across.cross(Y)
    o=V((x-.077,y,BED+.986))
    def plate(k,c,axis,dx,dy,h):
        m.beam(k,c-axis*(dx*.5),c+axis*(dx*.5),dy,h,up)
    plate('Charred',o-up*.043,across,.482,2.315,.086)
    plate('Elm',o-up*.002,across,.452,2.119,.029)
    for sign in (-1.,1.):
        v=y+sign*1.135
        a=V((x,v,BED))
        m.beam('Charred',a-Z*.071,a+Z*.861,.114)
        m.beam('Timber',a+Z*.526,a+Z*.942-X*.299,.075)
        m.box('Elm',(x-.065,v,BED+.838),(.48,.114,.083))
        plate('Burnished',o+sign*across*.212+up*.024,Y,2.165,.029,.027)
        plate('Burnished',o+Y*sign*1.046+up*.019,across,.457,.027,.027)
        for t in (-.81,-.534,-.257,0.,.257,.534,.81):
            m.rod('Burnished',o+sign*across*.175+Y*t+up*.012,
                  o+sign*across*.175+Y*t+up*.031,.010,7)
        # The two small drip cups are on the rope posts, outside the
        # readable span. Keep the flames away from the fore edge.
        p=a+Z*1.042
        m.lathe('Burnished',p,[(-.047,.081),(.009,.086),(.071,.038),(.109,.057),(.145,.117),(.16,.104)],12)
        m.ring('Burnished',p+Z*.156,.111,.01,14)
        h=.260+.033*sign
        m.post('WaxLight',x,v,p.z+.154,h-.154,.032,9,.029)
        tip=p+Z*h
        m.rod('Charred',tip,tip+Z*.042,.005,5)
        m.melon('WickCore',tip+Z*.048,.021,.023,.042,7,5)
        m.rod('WickCore',tip+Z*.056,tip+Z*.114+X*.013,.018,7,.001)
    for i in range(7):
        n=sin(i*3.81+.846)
        p=o+Y*((3-i)*.288)+across*(.012*n)
        a=(across+.044*n*Y).normalized()
        b=up.cross(a)
        length=.286+.014*sin(i*2.19)
        width=.176+.012*cos(i*6.73)
        colour=('PaperAsh','Rag','HempPaper','PaperAsh','Rag','HempPaper','Rag')[i]
        silk=('Cord','WoadOil','Madder','Cord','WoadOil','Madder','Cord')[i]
        # Corners of the folded paper and the seam of the flap.
        plate('Rag',p+up*.016,a,length+.006,width+.004,.007)
        plate(colour,p+up*.024,a,length,width,.012)
        top=p+up*.032
        plate(colour,top-a*.088,a,length-.177,width-.003,.005)
        plate('Sealed',top+a*.115,a,.006,width-.019,.003)
        plate('Sealed',top+a*.126,a,.003,width-.019,.003)
        # The cords pass underneath the band. Each one carries a coin.
        t=top+a*(.007*n)
        plate(silk,t+up*.005,b,width+.01,.024,.006)
        for e in (-1,1):
            m.rod(silk,t+b*.018*e+up*.013,top-a*.142+b*e*.042+up*.007,.003,5)
            m.rod(silk,t+b*e*(width*.5)+up*.008,t+b*e*(width*.5)-up*.018,.004,5)
        c=t+up*.009
        # The centre is actually open. Black under the rim gives the coin
        # weight even when this pass has no dynamic shadows.
        m.ring('Charred',c,.022,.013,14,up)
        m.ring('Burnished',c+up*.004,.024,.012,14,up)
        m.ring('Burnished',c+up*.014,.033,.003,14,up)
        for j in (-.011,.011):
            plate('Burnished',c+b*j+up*.011,a,.025,.005,.008)
            plate('Burnished',c+a*j+up*.011,b,.025,.005,.008)


def basin():
    from bian_scarp import streams
    a,b,c,d=POOL
    m=Kit('PaleSpring')
    m.patch('WellWater',[[V((x,y,BED-.627)) for x in arc(a-.17,b+.17,31)]for y in arc(c-.12,d+.12,33)],True)
    for side,(x,X1,y,Y1) in enumerate([(a,b,c,c),(b,b,c,d),(b,a,d,d),(a,a,d,c)]):
        p=V((x,y,BED));q=V((X1,Y1,BED))
        n=(q-p).length
        m.beam('Brick',p-Z*.615,q-Z*.615,.557,1.111)
        straight(m,p,q,BED+.084,.264,.539)
        railing(m,p-Z*.03,q-Z*.03,n=round(n/2.2),rope=True)
    family_shelf(m,b,(c+d)*.5)
    # The stream must issue from the space inside each bronze fish's
    # lower lip. All dimensions here share the art ledger's metre pivots.
    for y,face,h in SPOUTS:
        x=EDGE+.07
        t=face-.296*h
        m.box('Stone',(x+.646,y,BED+3.489),(1.382,h*.731,.997))
        for j in (-1,1):
            v=y+j*h*.262
            m.box('KilnMoss',(x+.684,v,BED+3.93),(1.451,.213,.227))
            m.beam('Charred',(x,v,BED+2.085),(x+1.279,v,BED+3.272),.163)
            m.beam('Burnished',(x+.14,v,BED+2.549),(x+.114,v,BED+3.129),.235)
        m.box('Stone',(t-.061,y,BED+3.904),(.37,h*.817,1.207))
        streams(m,[(face+h*.114,y,BED+MOUTH+.255*h-.092,BED-.621,.122*h,1.926)])
    # A low stone niche set into the wall between the mouths. Keep the
    # narrow service walk behind the pool free for the returning runner.
    y=127.529
    x=EDGE+.036
    for z,w,t,depth,mat in ((.142,2.743,.29,.525,'KilnMoss'),(.362,2.496,.165,.464,'Stone'),
                            (3.427,2.3,.156,.492,'Stone'),(3.651,2.854,.313,.64,'KilnMoss'),
                            (3.842,2.941,.094,.706,'Burnished')):
        m.box(mat,(x+.083,y,BED+z),(depth,w,t))
    for i in [-1,1]:
        v=y+i*1.063
        m.post('Stone',x+.135,v,BED+.474,2.963,.168,10)
        for z in (.586,.752,3.048,3.262):
            m.ring('Burnished',(x+.126,v,BED+z),.171,.025,14)
        m.box('Stone',(x+.076,v,BED+3.238),(.494,.413,.189))
    for j in range(5):
        z=BED+.268+j*.128
        m.beam('Burnished',(x,y-2.343-j*.338,z),(x+.16,y-2.938-j*.318,z+.331),.046)
        m.beam('Burnished',(x,y+2.343+j*.338,z),(x+.16,y+2.938+j*.318,z+.331),.046)
    return set_pivot(m,(-228.3,127.46,BED))

def cresset():
    # Three little floating wicks. The black underside disappears into the
    # bottom of the bowl, even where the Tripo casting is slightly uneven.
    m=Kit('PaleOil')
    m.lathe('OldLacquer',(0.,0.,0.),[(-.038,.052),(-.006,.087),(.007,.117),(.01,.076)],14)
    for i in range(3):
        a=(i+.178)*tau/3
        o=ray(a)*.069
        h=(.127,.084,.113)[i]
        m.rod('Charred',o,o+Z*.057,.009,6)
        m.melon('WickCore',o+Z*.071,.026,.027,.049,9,5)
        m.rod('WickCore',o+Z*.084,o+Z*(.051+h)+X*.025,.022,7,.001)
    return m

def lamp_foot():
    m=Kit('PaleSocle')
    for k,z,a,b,h in [('KilnMoss',.044,.792,.828,.123),('Stone',.143,.744,.768,.072),
                       ('Gritstone',.254,.634,.653,.167),('Stone',.357,.693,.739,.059),
                       ('Grey',.412,.809,.841,.082)]:
        # The schedule is measured to each course centre. The chisel
        # tool takes a top face and cuts downward through the joint.
        block(m,k,(0.,0.,z+.5*h),a,b,h+.006,.012)
    for a in range(4):
        d=ray(a*tau/4);s=Z.cross(d)
        o=d*(.319 if a%2==0 else .329)+Z*.256
        m.ring('Burnished',o,.061,.011,14,d)
        m.rod('Burnished',o-d*.041,o+d*.022,.028,10,.018)
        for k in [-1,1]:
            p=o+s*k*.217
            m.beam('Burnished',p-s*.085-Z*.052,p+s*.032+Z*.054,.014)
            m.beam('Burnished',p-s*.085+Z*.052,p+s*.032-Z*.054,.014)
    return m

def taper(m,root,colour='FrostSilk'):
    # Set on the actual rope-post centres, clear of the moving hand.
    m.lathe('Burnished',root,[(-.101,.097),(.029,.107),(.108,.048),(.176,.153),(.204,.168)],10)
    m.lathe(colour,root,[(.198,.126),(.244,.14),(.543,.14),(.606,.105)],10)
    m.lathe('Charred',root,[(.584,.102),(.599,.196),(.644,.191),(.685,.106),(.732,.027)],10)
    for h in [.243,.543,.594,.641]:m.ring('Burnished',root+Z*h,.142 if h<.57 else .194,.009,10)
    for i in range(10):
        p=root+ray(i*tau/10)*.143
        m.rod('Charred',p+Z*.182,p+Z*.601,.011,5)
    m.melon('Burnished',root+Z*.739,.044,.044,.053,7,4)

def lights():
    m=Kit('PaleRoadLights')
    # Shared by the front and rear ascent. The first post is at the
    # landing, then two more down the slope and the last by the street.
    for side in (-1,1):
        for j in (1,2,3):
            o=V((9.08*j/3,side*2.035,1.063-LIFT*j/3))
            taper(m,o,'FrostSilk' if j==2 else 'HoneySilk')
        p=V((8.887,side*2.398,-LIFT))
        m.post('Charred',p.x,p.y,p.z-.094,5.8,.073,9,.058)
        for j in (0.,.781,1.47,4.63,5.31,5.58):
            m.ring('Burnished',p+Z*j,.086,.017,9)
        m.melon('Burnished',p+Z*5.688,.102,.102,.14,9,5)
        m.beam('Charred',p+Z*4.495,p+Z*5.373-Y*side*.749,.073)
    z=5.424-LIFT
    x=8.887
    m.rod('Charred',(x,-2.799,z),(x,2.799,z),.081,10)
    for j in [-1,1]:m.rod('Burnished',(x,j*2.79,z),(x,j*2.864,z),.104,10,.092)
    m.cord('Cord',(x,-2.398,z),(x,2.398,z),.752,.025,22)
    for i in range(-7,8):
        y=i*.293
        u=z-.752*(1.-(y/2.398)**2)
        if i in (-6,0,6):
            hanging(m,x,y,u,.523 if i==0 else .39,'HempPaper' if i==0 else 'HoneySilk')
            continue
        # Cut paper coins hang in alternating strings above the way.
        drops=3+i%2
        m.rod('Cord',(x,y,u),(x,y,u-.19*drops-.057),.007,5)
        for j in range(drops):
            p=V((x,y,u-.182-.19*j))
            m.ring('PaperAsh' if j%2 else 'HempPaper',p,.064,.032,11,X)
            m.ring('Charred',p,.03,.006,7,X)
        m.box('Madder',(x,y,u-.19*drops-.122),(.034,.055,.185))
    return m


def promenades():
    for i in [0,1]:yield arch(i)
    for f in (gallery,canopy_cave,basin,cresset,lamp_foot,lights,loft_lantern):yield f()

def author():
    yield from promenades()
    for room in ROOMS:
        yield house(room)
        if room.name not in CARRIES:yield canopy(room)
