"""A fixed cargo lighter under load. Coordinates expressed relative to foredeck centre.
The hold cover is sewn to transverse hoops. Side boards taper above the waterline.
"""
from bian_loading import *
from bian_carpentry import board
from bian_rigging import pole
import landing_plan as plan
MID=(plan.STERN+plan.BOW)*.5
HALF=(plan.STERN-plan.BOW)*.5
Y0=plan.WALK-MID

def width(y):
    t=y/HALF
    return 1.142-.037*t-.093*t*t-.328*t**8
def rise(y):
    t=y/HALF
    return .192+.036*t+.104*t*t+.195*t**8
def hull(m):
    m.part='Stepped hull'
    sides=(-1,1)
    gap=.845
    for s in sides:
        def hull_point(y,t,d=0):
            x=width(y)*(.713+.389*t-.102*t*t)+d
            top=rise(y)
            return V((s*x,y,-1.333+t*(1.333+top)))
        for k in range(7):
            l,h=k/7,(k+1)/7
            stops=sorted(arc(-HALF,HALF,34)+[Y0-gap,Y0+gap])
            for j,(a,b) in enumerate([(-HALF,Y0-gap),(Y0-gap,Y0+gap),(Y0+gap,HALF)]):
                rows=[]
                for y in stops:
                    if not a-1.e-6<=y<=b+1.e-6:continue
                    def point(t,d):
                        p=hull_point(y,t,d)
                        if s==1 and j==1:p.z-=.474*t*t
                        return p
                    section=[point(l,-.047),point(l,.01),point(h-.009,.0),point(h,-.049)]
                    rows.append(section if s<0 else section[::-1])
                m.profile(['Charred','Charred','Timber','Timber','OldLacquer','Timber','Charred'][k],rows)
                if k in (2,4,5,6):
                    m.pipe('Elm' if k!=4 else 'Madder',[(r[1] if s==1 else r[2]) for r in rows],
                        .019 if k==6 else .011,5,X)
        m.part='Rubbing strakes'
        for a,b in ([(-HALF,HALF)] if s<0 else [(-HALF,Y0-gap),(Y0+gap,HALF)]):
            path=[hull_point(t,1.,-.032) for t in arc(a,b,20)]
            m.pipe('Elm',path,.064,7,Z)
            if b-a>2.42:
                m.pipe('Bamboo',[q+.035*Z+.054*s*X for q in path],.016,6)
        for y in arc(-HALF+.091,HALF-.125,27):
            if s>0 and abs(y-Y0)<gap:continue
            p=hull_point(y,1.,-.077)
            m.beam('Oak',p,p-Z*(rise(y)+.138),.088,.099)
            m.rod('Iron',p+s*X*.043-.09*Z,p+s*X*.1-.09*Z,.017,7)
    for s in sides:
        y=s*HALF
        m.box('Charred',(0,y,-.431),(width(y)*1.93,.101,1.746))
        for j in range(6):m.box('Timber',(0,y+s*.071,.291-j*.201),(width(y)*1.99,.061,.197))
        m.box('Elm',(0,y,.439),(width(y)*2.161,.249,.131))
        for x in (-.366,.366):
            m.post('Timber',x,y,.13,.557,.061)
            lash(m,(x,y,.548),Z,.062,3,.009)
    m.box('Charred',(0,0,-1.311),(1.038,2*HALF,.141))
    m.part='Flat ends and foredeck'
    for j in range(31):
        y=-HALF+.11+.219*j
        w=width(y)-.067
        key=['Deck','Oak','Timber','Deck'][m.rng.randrange(4)]
        board(m,key,(-w,y,0.),(w,y,0.),.217,.075,loose=(j%4==1))
    for s in sides:
        m.beam('Timber',(s*.58,-HALF,-.194),(s*.58,HALF,-.194),.183,.27)
        for y in (-HALF+.326,HALF-.41):
            m.box('Bamboo',(0,y,.121),(width(y)*1.92,.177,.228))
    # Distressed oar leathers and side knots.
    for s in sides:
        for y in (-1.238,-.247,.745,1.766):
            x=s*(width(y)+.067)
            m.ring('Cord',(x,y,-.203),.182,.044,15,X)
            m.ring('Straw',(x+s*.005,y,-.215),.15,.034,14,X)
            m.pipe('Hemp',[(x-s*.122,y,.072),(x,y,.246),(x,y,-.088)],.018,6)
    for k,y in enumerate((2.25,2.619)):
        a=V((-.68,y,.33+.02*k))
        b=V((.96,y+.52,.51))
        pole(m,a,b)
        m.beam('Oak',a,a-.249*(b-a),.151,.041)
    coil(m,(.23,2.412,.021),r=.219,k=5,h=.014)

def shelter(m):
    m.part='Reed hold cover'
    def pt(t,y,a=0.):
        u=(y-.979)/1.45
        return V(((1.017+.036*cos(u*pi*.5)+a)*cos(t),y,.112+(1.674-.126*u*u+a)*sin(t)))
    for j,(a,b) in enumerate(each(arc(-.436,2.385,6))):
        # Boards dampen the underside of the high hoop.
        grid=[[pt(t,y) for t in arc(.009,pi-.009,24)] for y in arc(a,b,3)]
        m.patch(['ReedOil','Sedge','ReedOil','ReedOil','ReedOil','Sedge'][j],grid,True,True)
        m.patch('Straw',[[pt(t,y,-.02) for t in arc(.009,pi-.009,24)] for y in arc(a,b,3)],True,False)
        for y in (a,b):
            m.pipe('Oak',[pt(t,y,-.037) for t in arc(-.05,pi+.074,24)],.042,7,Y)
            m.pipe('Bamboo',[pt(t,y,.015) for t in arc(-.05,pi+.074,24)],.029,7,Y)
        for y in arc(a+.033,b-.043,6):
            m.pipe('Sedge' if j%3 else 'Bamboo',[pt(t,y,.009) for t in arc(.06,pi-.06,21)],.006,4,Y)
    for i in range(11):
        a=.13+i*(pi-.26)*.1
        m.pipe('Cord',[pt(a,y,.026) for y in arc(-.46,2.46,9)],.013,6)
    m.part='Thirty measures'
    n=0
    for level in range(3):
        for j in range(5 if level<2 else 3):
            for d in (-1,1):
                sack(m,(d*(.362-.018*level)+.031*sin(level*2+j),-.234+.48*j,.497+.407*level),.9-.035*level,
                     ('Hemp','Straw','Cream')[(level+j+int(d>0))%3],'Madder' if level%2 else 'Ink',n)
                n+=1
    for d in (-1,1):
        for level in range(2):
            sack(m,(d*.321,-.942,.39+.401*level),.855,'Hemp' if d>0 else 'Straw','Ink',n)
            n+=1
    m.part='Storm bindings'
    for x in (-.774,.774):
        m.post('Oak',x,-.734,0.,1.01,.051,8)
        lash(m,(x,-.734,.839),Z,.05,4)
    for z in [.344,.66]:
        m.cord('Straw',(-.774,-.796,z),(.774,-.796,z),.058,.019)
    for j in (-1,1):
        m.pipe('Straw',[(j*.778,-.734,.641),(j*.716,-1.178,.827),(j*.707,-1.229,.084)],.022,5)

def boxwork(m,centre,breadth,length,h):
    m.part='Staved bin'
    x,y,z=centre
    w,d=breadth/2,length/2
    for s in (-1,1):
        for j in range(4):
            u=z+(j+.5)*h/4.
            m.box('Oak' if j%2 else 'Timber',(x+s*w,y,u),(.035,length,h/4-.006))
            m.box('Deck' if j%2 else 'Oak',(x,y+s*d,u),(breadth,.039,h/4-.006))
        m.box('Elm',(x+s*w,y,z+h),(.065,length+.049,.032))
        m.box('Elm',(x,y+s*d,z+h),(breadth+.073,.067,.034))
        for v in (-1,1):
            m.post('Bamboo',x+s*w,y+v*d,z,h+.049,.035,7)
            for a in (.079,h-.087):lash(m,(x+s*w,y+v*d,z+a),Z,.052,3,.007)
    m.box('Charred',(x,y,z+.044),(breadth,length,.08))

def crane(m):
    m.part='Grain tackle'
    c=V((-.847,-1.079,0))
    shaft=c+Z*4.965
    m.rod('Oak',c,shaft,.126,12,.091)
    m.rod('Charred',c,c+.316*Z,.154,11)
    boom=c+Z*1.35
    head=V((2.86,-1.37,3.948))
    d=(head-boom).normalized()
    m.rod('Timber',boom,head,.107,12,.076)
    m.rod('Elm',boom-.517*d,boom,.134,10)
    m.pipe('Oak',[c+Z*2.472,c+X*.873+Z*1.975,boom+1.129*d],.048,6)
    m.rod('Bamboo',boom+1.41*d,c-.235*Y+Z*2.522,.047,8)
    for h in [.372,.991,1.324,2.502,4.526,4.877]:
        lash(m,c+h*Z,Z,.134-h*.008,5,.011)
    for f in (.134,.203,.53,.832,.953):
        lash(m,mid(boom,head,f),d,.128-.042*f,4,.01)
    m.cord('Straw',shaft-.31*Z,head-.14*d,.078,.027)
    m.cord('Cord',shaft-.37*Z,head-.81*d,.13,.014)
    for x in (-.731,.739):
        m.cord('Cord',shaft-Z*.5,(x,2.849,.35),.201,.018)
    # A double sheave and wooden block. All rigging clears the plank by over two metres.
    pulley=head-d*.193-.192*Z
    low=pulley-.521*Z
    for at in (pulley,low):
        m.rod('Brass',at-.081*Y,at+.081*Y,.136,16)
        for s in (-1,1):
            p=at+s*.086*Y
            m.rod('Timber',p-.016*Y,p+.016*Y,.151,14)
        m.rod('Iron',at-.125*Y,at+.125*Y,.038,8)
        m.ring('Straw',at,.152,.018,16,Y)
    for s in (-1,1):m.rod('Hemp',low+s*.152*X,pulley+s*.152*X,.016,7)
    for x in (-.358,.358):
        p=low+X*x-.451*Z
        m.rod('Straw',low,p,.018,6)
        m.rod('Elm',p-.162*Y,p+.162*Y,.035,8)
    # Luminous suspended tally cage below the pulley.
    m.rod('Elm',low-.391*X-.451*Z,low+.391*X-.451*Z,.034,8)
    for j in (-1,0,1):
        lamp(m,low.x+.268*j,low.y,low.z-.654,.41,'Amber' if j else 'Lamp',True)
    for i in range(6):
        a=mid(shaft,head,.063+i*.069)
        m.cord('Madder',a-.389*Z,a-.643*Z,.009,.016)
    x,y,z=c
    m.rod('Timber',(x,y,4.861),(x,y+1.649,4.85),.037,8)
    # Swallowtail pennon on its own little spar.
    for key,a,b in [('Madder',0.,.78),('Cream',.78,.86),('Madder',.86,1.)]:
        folds=[]
        for u in arc(0,1.,11):
            row=[]
            for v in arc(a,b,6):
                h=v*(1.246-.748*abs(u*2.-1.)-.161*sin(4.*u))
                row.append((x+.13*h*sin(u*7.56+h*3.),y+.278+1.247*u+.101*h,z+4.823-h))
            folds.append(row)
        m.patch(key,folds,True);m.patch(key,[[V(p)-X*.008 for p in row] for row in folds],True,True)
    for q in (.337,.575,1.294,1.514):
        m.ring('Straw',(x,y+q,z+4.823),.078,.012,9,Y)

def bridge(m):
    m.part='Gangplank'
    a,b=plan.LOW-plan.CENTRE,plan.HIGH-plan.CENTRE
    h=plan.TOP-plan.BOTTOM
    w=plan.BOARD
    rise=h/(b-a)
    for j in range(8):
        y=Y0+w*((j+.5)/8-.5)
        key=['Deck','Oak','Deck','Deck','Timber','Oak','Deck','Timber'][j]
        board(m,key,(a,y,.008),(b,y,h+.008),w/8-.001,.085)
    for k in range(7):
        f=(k+.45)/7.
        x=a+f*(b-a)
        board(m,'Elm' if k%2 else 'Oak',(x,Y0-w*.479,h*f+.023),(x,Y0+w*.479,h*f+.023),.047,.024)
        for side in (-1,1):
            m.post('Iron',x,Y0+side*w*.393,h*f+.023,.004,.012,7)
    for v in (-1,1):
        y=Y0+v*(w*.5-.033)
        m.beam('Oak',(a,y,0),(b,y,h),.074,.117)
        m.beam('Charred',(a,y-v*.128,-.111),(b,y-v*.128,h-.111),.137,.143)
        for t in (.135,.906):
            lash(m,(a+t*(b-a),y,t*h),X+rise*Z,.072,4,.009)
    # The two mooring lines run outside the gate. Joints are above the gunwale.
    for y,fy in [(22.9525,23.535),(25.905,26.063)]:
        post=V((9.29-plan.CENTRE,y-MID,.931))
        cleat=V((.734 if fy<24 else .945,fy-MID,.531 if fy<24 else .367))
        m.post('Oak',cleat.x,cleat.y,-.045,.1+cleat.z,.068)
        for j in range(3):
            m.cord('Cord' if j==2 else 'Straw',post+Z*.026*j,cleat-.032*Z*j,.178-.026*j,.019)
        lash(m,cleat-.016*Z,Z,.079,4,.012)

def vessel():
    m=Kit('GrainLighter')
    hull(m)
    shelter(m)
    crane(m)
    bridge(m)
    boxwork(m,(6.992-plan.CENTRE,plan.PORTER-MID,0.),.534,.842,.437)
    # A small night light on the port bollard, away from the boarding line.
    m.part='Foredeck lantern'
    post=V((-.623,23.668-MID,.018))
    m.rod('Timber',post,post+Z*2.013,.053,10,.031)
    lash(m,post+Z*.361,Z,.076,5,.011)
    lash(m,post+Z*1.793,Z,.055,6,.009)
    m.rod('Bamboo',post+Z*1.823-X*.096,post+Z*1.823+X*.408,.028,8)
    m.rod('Elm',post+Z*1.498,post+Z*1.826+X*.227,.026,8)
    lamp(m,post.x+.301,post.y,1.497,.517,'Paper',False,.271)
    lamp(m,-.683,2.513,1.048,.536,'Amber',False,.251)
    m.beam('Timber',(-.683,2.51,1.395),(-.683,2.141,1.328),.058)
    return m

def bank():
    # Landward receiving station in coordinates relative to the first step.
    m=Kit('GrainTally')
    boxwork(m,(1.353,.925,0.),.599,1.079,.57)
    # A layer of grain lies at the bottom of the receiver.
    m.melon('Straw',(1.35,.934,.159),.235,.487,.109,18)
    for s in (-1,1):
        for v in (-1,1):
            m.post('Timber',.555+.168*s,-.722+.349*v,.009,.811,.041,7)
    board(m,'Oak',(.555,-1.115,.841),(.555,-.3,.841),.45,.058)
    m.box('Cloud',(.558,-.872,.866),(.277,.255,.044))
    for i in range(9):
        m.box('Cord',(.544+i*.016,-.862,.889),(.004,.176+.026*sin(i),.002))
    for j in range(6):
        m.rod('Bamboo',(.421+j*.035,-.711,.858),(.462+j*.035,-.465,.858),.011,6)
    m.post('Ink',.409,-.989,.864,.113,.049)
    for j in range(4):
        m.rod('Timber',(.409,-.989,.869),(.372+j*.013,-1.015+j*.017,1.206+.01*sin(j)),.007,6)
    m.part='Receipt screen'
    for j in range(2):
        m.post('Oak',1.83,.414+j*1.064,0,2.563,.055)
        lash(m,(1.83,.414+j*1.064,2.379),Z,.062,3,.009)
    m.box('Timber',(1.83,.946,2.453),(.137,1.683,.12))
    m.post('Oak',1.83,.978,1.04,1.264,.06)
    for j in range(13):
        y=.459+j*.081
        z=2.01+.053*cos(j*2.5)
        m.box('Bamboo',(1.761,y,z),(.035,.07,.523))
        m.rod('Cord',(1.76,y,z+.207),(1.816,y,2.494),.011,5)
        for h in range(1+(j%4)):
            m.box('Ink' if j%2 else 'Madder',(1.74,y,z+.048-.055*h),(.004,.049,.017))
    coil(m,(.06,1.591,.01),r=.153,k=3,h=.013)
    return m
def author():return [vessel(),bank()]
