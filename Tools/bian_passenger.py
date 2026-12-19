"""An open ferry for the two crossings. X runs towards the lamp, Z=0 is the waterline."""
from bian_mesh import *
from bian_goods import lamp,pitcher,weave
from bian_rigging import pole,lash,coil

def rail(x,s):
    t=abs(x)/2.611
    w=.823-.143*t*t-.481*t**4
    h=.622+.177*t*t+.148*t**4
    if s>0 and x<-1.55:
        # Cut a narrow sculling notch into the stern under the loom.
        w=min(w,max(.312,.654+(x+1.55)*1.015))
    return s*w,h

def watercraft(m):
    m.part='Strakes'
    stations=sorted([*arc(-2.611,2.611,34),-1.55,-1.887,-.695,.695])
    def marks(x,s,v):
        y,z=rail(x,s)
        return (x,y*(.567+.633*v-.20*v*v),-.232+(z+.232)*v)
    m.profile('Charred', [[marks(x,-1,0),marks(x,1,0),marks(x,1,.062),marks(x,-1,.062)] for x in stations])
    for s in (-1,1):
        for i,key in enumerate(['Charred','Timber','Charred','Timber','Oak','Timber','Charred']):
            a=i/7.;b=a+.142
            strips=[]
            for x in stations:
                low=V(marks(x,s,a));high=V(marks(x,s,b))
                strip=[low-Y*s*.046,low,high,high-Y*s*.046]
                strips.append(strip if s>0 else strip[::-1])
            m.profile(key,strips)
        for v,r,key in [(.624,.021,'Charred'),(.794,.02,'Timber'),(.892,.015,'Vermilion'),(1.,.031,'Oak')]:
            m.pipe(key,[marks(x,s,v) for x in stations],r,7)
        for x in stations[2::3]:
            for v in (.545,.817):
                p=V(marks(x,s,v))
                m.rod('Iron',p-Y*s*.006,p+Y*s*.009,.009,7)
    for s in (-1,1):
        x=s*2.611;y,z=rail(x,1)
        m.profile('Timber',[[(x+d,-y*.567,-.232),(x+d,y*.567,-.232),(x+d,y,z),(x+d,-y,z)] for d in (-.021,.021)])
        m.beam('Charred',(x,-y-.023,z),(x,y+.023,z),.069,.094)
        m.beam('Vermilion',(x-.002,-y-.033,z+.042),(x-.002,y+.033,z+.042),.052,.034)
        m.beam('Charred',(x,0,-.196),(x+s*.012,0,z+.086),.093,.096)
    m.part='Thwarts and caulked floor'
    for i in range(34):
        x=(stations[0]+(i+.5)*(5.222/34))
        key=['Oak','Timber','Oak','Oak','Timber','Timber','Oak'][i%7]
        rise=max(abs(x)-1.781,0)*.207
        sections=[]
        for a in (x-.0762,x+.0762):
            y1,y2=rail(a,-1)[0]+.026,rail(a,1)[0]-.026
            z=.67+rise
            sections.append([(a,y1,z-.056),(a,y2,z-.056),(a,y2,z-.005),(a,y2-.004,z),
                (a,y1+.004,z),(a,y1,z-.005)])
        m.profile(key,sections)
        for s in (-1,1):
            y=rail(x,s)[0]-s*.098
            m.post('Iron',x+.033,y,.667+rise,.006,.009,6)
            if i%3!=0:m.post('Iron',x-.031,y,.666+rise,.007,.008,6)
    for s in (-1,1):
        for x in (s*.713,):
            m.box('Charred',(x,.0,.676),(.069,1.495,.043))
        m.box('Timber',(.0,s*.785,.648),(1.378,.126,.047))
        m.box('Vermilion',(.0,s*.825,.666),(1.36,.017,.012))
        for x in (-.178,.178):
            m.box('Iron',(x,s*.394,.669),(.088,.105,.008))
    m.part='Lashed side rails'
    for s in (-1,1):
        for end in (-1,1):
            stop=2.157 if end*s>0 or end>0 else 1.518
            row=[]
            for x in arc(.705,stop,3 if stop>2 else 2):
                u=x*end
                y,z=rail(u,s);y-=s*.035
                p=V((u,y,z+.379+.055*(x-.705)))
                row.append(p)
                m.post('Charred',u,y,z-.048,p.z-z+.096,.0375,9,.0307)
                m.post('Brass',u,y,p.z+.027,.02,.033,9)
                lash(m,p-Z*.048,Z,.038,4,.0067)
            m.pipe('Timber',row,.03,8)
            m.pipe('Vermilion',[p-.074*Z for p in row],.014,7)
            for a,b in each(row):
                m.cord('Straw',a-Z*.184,b-Z*.184,.053,.012)
    for x in (1.934,-2.049):
        base=V((x,-.179,.68+max(0,abs(x)-1.781)*.207))
        m.rod('Charred',base,base+Z*.274,.041,9,.049)
        m.rod('Oak',base+Z*.243-X*.11,base+Z*.243+X*.11,.028,8)
        lash(m,base+Z*.168,Z,.055,6,.008)

def boat():
    m=Kit('PassageBoat')
    watercraft(m)
    m.part='Bow light'
    x=1.792
    m.post('Charred',x,-.489,.662,1.268,.031,8,.023)
    m.rod('Timber',(x,-.641,1.841),(x,.023,1.863),.023,8)
    m.rod('Oak',(x,-.493,1.54),(x,-.193,1.847),.019,7)
    lash(m,(x,-.489,1.828),Z,.032,5,.007)
    lash(m,(x,-.076,1.861),Y,.027,5,.005)
    lamp(m,x,-.068,1.578,.552,'Amber')
    m.part='Bundles and a flask of tea'
    weave(m,1.23,.326,.673,.886)
    pitcher(m,1.095,-.419,.674,.833,'Celadon')
    coil(m,(2.013,.148,.773),.166,5,.011,tail=False)
    coil(m,(-1.648,-.311,.698),.157,4,.013,tail=False)
    m.part='Oar rest'
    m.beam('Charred',(-1.865,-.14,.729),(-1.865,.738,.729),.108,.093)
    m.beam('Timber',(-1.865,.188,.551),(-1.865,.683,.754),.059,.054)
    m.post('Oak',-1.865,.684,.72,.528,.055,9,.047)
    m.post('Iron',-1.865,.684,1.191,.098,.06,9,.041)
    lash(m,(-1.865,.684,.843),Z,.058,6,.009)
    m.ring('Brass',(-1.865,.684,1.292),.063,.016,13,Y)
    for s in (-1,1):
        m.rod('Iron',(-1.865,.684,1.296),(-1.865,.684+s*.082,1.296),.018,8)
    return m

def bridge():
    m=Kit('PassageBridge')
    m.part='Folding ramp'
    for s in (-1,1):
        m.box('Charred',(.55,s*.319,-.084),(1.099,.081,.081))
        m.box('Timber',(.55,s*.422,.003),(1.10,.045,.075))
        for x in (.084,.906):
            lash(m,(x,s*.422,.003),X,.046,4,.0056)
            m.box('Iron',(x,s*.412,-.047),(.074,.021,.094))
    for i in range(11):
        x=(i+.5)*.1
        m.box('Oak' if i%3 else 'Timber',(x,0,-.022),(.099,.802,.043))
        if i%2==0:
            m.box('Timber',(x,0,.009),(.034,.79,.019))
        for s in (-1,1):m.post('Iron',x,s*.322,0,.023 if i%2==0 else .005,.010,6)
    m.rod('Iron',(0,-.545,-.042),(0,.545,-.042),.037,12)
    for s in (-1,1):m.rod('Brass',(0,s*.478,-.042),(0,s*.515,-.042),.058,12)
    return m

def seat():
    m=Kit('PassageSeat')
    m.part='Rising thwart'
    for x in (-.148,.148):
        m.box('Charred',(x,0,.365),(.047,.969,.061))
        for y in (-.391,.391):
            m.box('Charred',(x,y,.181),(.052,.055,.371))
            m.box('Brass',(x,y,.279),(.061,.064,.018))
            m.post('Iron',x,y,.417,.014,.012,7)
            m.beam('Oak',(x,y,.194),(x,y*.554,.365),.038,.035)
    for i in range(4):
        m.box('Oak' if i%2 else 'Timber',((i-1.5)*.098,.0,.405),(.096,.981,.044))
    for s in (-1,1):
        m.box('Vermilion',(0,s*.498,.392),(.395,.024,.071))
    return m

def scull():
    m=Kit('Scull')
    m.part='Oar'
    # These offsets are locked to the hand targets in scull_motion.
    hand=V((.357,-.462,.411));axis=V((-.006,-.371,.144))
    butt=V((-.421,-.212,-1.569))
    path=[V((0,0,0)),V((.121,-.097,.164)),V((.303,-.281,.314)),hand-.237*axis,hand+.966*axis]
    m.pipe('Oak',path,.025,9)
    m.rod('Timber',-.065*butt,.704*butt,.035,10,.024)
    m.rod('Brass',.074*butt,.114*butt,.037,10)
    for u in [.015,.678]:
        lash(m,hand+u*axis,axis.normalized(),.025,11,.0045,key='Hemp')
    m.rod('Charred',hand+.853*axis,hand+.996*axis,.033,10)
    c=butt.normalized()
    side=c.cross(Y+X*.785).normalized()
    up=c.cross(side).normalized()
    rows=[]
    for a,w,r in [(.604,.025,.018),(.678,.073,.018),(.789,.099,.015),(.954,.102,.011),(1.,.065,.006)]:
        rows.append([a*butt+side*i*w+up*j*r for i,j in [(-1,0),(-.82,-.7),(0,-1),(.82,-.7),(1,0),(.82,.7),(0,1),(-.82,.7)]])
    m.profile('Timber',rows)
    lash(m,.557*butt,c,.03,5,.007)
    return m

def author():
    return [boat(),bridge(),seat(),scull()]
