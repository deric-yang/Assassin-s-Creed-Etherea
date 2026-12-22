"""Field shelters, landing stages and tow gates for the open riverbanks.

Run Tools/kit.py --parts harvest in Blender. The collision plans (pitch,
stair runs, capstan pockets, crest of the rope) live in cornlands.
"""
from bian_mesh import *
from bian_precincts import lantern, plaque
from bian_woodland import leaf, crown
import cornlands as p
from math import ceil

def peg(m,v,r=.107,h=.94,strap=True):
    x,y,z=v
    m.post('Elm',x,y,z-.09,h+.09,r,9,r*.894)
    if strap:
        m.post('Hemp',x,y,z+h-.16,.079,r*1.029,10)
        m.post('Straw',x,y,z+h-.156,.023,r*1.052,10)
        m.post('Cord',x,y,z+h-.19,.017,r*1.044,10)

def windbreak(m,a,b,top=.89,colour='Oak',cross=False):
    # Pegs are rigidly notched into the stringers. A sagging handrope
    # follows the pitch, with diagonal knees beneath the trestle.
    a,b=V(a),V(b)
    n=ceil((b-a).length/2.24)
    for t in arc(0,1,n):
        c=a.lerp(b,t)
        peg(m,c,.053,top+.078)
    for off in [.11,top-.066]:
        m.rod(colour,a+Z*off,b+Z*off,.048,7)
    for i in range(n):
        c,d=a.lerp(b,i/n),a.lerp(b,(i+1)/n)
        m.cord('Hemp',c+Z*.57,d+Z*.57,.079,.017,6)
        if cross:m.rod('Elm',c+Z*.13,d+Z*(top-.08),.046,6)

def timber(m,a,b,level,n=0):
    x,y=a;u,v=b
    n=n or max(3,round((v-y)/.226))
    pitch=(v-y)/n
    for i in range(n):
        z=level+m.rng.uniform(-.013,.0)
        j=y+(i+.5)*pitch
        m.box('Deck' if i%9 else 'Oak',((x+u)*.5,j,z-.047),(u-x+m.rng.uniform(-.02,.046),pitch-.005,.094))
        for s in [x+.19,u-.19]:
            if i%2:m.post('Iron',s,j,z-.003,.006,.014,6)
    for s in arc(x+.16,u-.16,max(1,ceil((u-x)/1.35))):
        m.box('Timber',(s,(y+v)*.5,level-.168),(.157,v-y+.06,.174))
    for j in (y+.15,v-.15):
        m.box('Elm',((x+u)*.5,j,level-.305),(u-x+.18,.149,.164))

def landing():
    # In template space X grows away from water. The nosings coincide
    # with the top planes of the eight test treads, even in low detail.
    m=Kit('FenSteps')
    timber(m,(11.72,-4.2),(13.13,4.2),p.slip(0))
    timber(m,(8.15,-1.46),(9.336,1.46),p.slip(8))
    for k in [-1,1]:
        for x,y,h in [(12.,3.94,.214),(11.9,1.63,.515),(8.51,1.294,-1.127)]:
            peg(m,(x,k*y,-2.82),.102,2.82+h)
        m.beam('Timber',(9.19,k*1.287,-1.861),(11.98,k*1.287,-.447),.132,.19)
        m.rod('Elm',(8.51,k*1.294,-1.751),(11.93,k*1.67,-.15),.046,7)
        m.cord('Hemp',(11.9,k*1.63,.37),(12.,k*3.94,.072),.212,.024,11)
        m.box('Stone',(12.78,k*3.95,-.581),(.69,.393,.452))
        m.box('Timber',(12.593,k*3.915,-.493),(1.46,.26,.331))
    for i in range(8):
        x=11.72-(i+.5)*.298;z=p.slip(i+1)
        m.box('Deck' if i<6 else 'Elm',(x,0,z-.06),(.31,2.92,.12))
        for k in [-1,1]:
            m.post('Iron',x,1.29*k,z-.014,.018,.023,6)
    # A rope thrown over the top fender, not over the boarding run.
    for i in range(6):
        m.ring('Hemp',(12.61,2.76,-.227+i*.031),.271+.041*sin(5.*i),.024,14)
    return m

def tower(up):
    m=Kit('BarleyWatch' if up else 'HeronWatch')
    for a,b,c,d,z in p.decks():timber(m,(a,c),(b,d),z)
    for x,y,z in p.piers():
        h=z-.185
        m.post('Timber',x,y,-.12,h+.14,.146,9,.126)
        m.lathe('Gritstone',(x,y,0),[(-.04,.276),(.124,.262),(.183,.185),(.268,.177)],8)
        for k in [-1,1]:
            m.rod('Oak',(x,y,h-min(1.54,h*.46)),(x+.62*k,y,h-.081),.067,7)
        for dr in (0.,.09):
            m.post('Cord',x,y,h-.25+dr,.072,.143,10)
    # Stagger diagonal wind braces under the tall deck.
    for x in (27.65,33.30):
        for s in (-1,1):
            m.rod('Bark',(x+s*.06,178.21,3.67+s*2.84),(x+s*.06,182.72,3.67-s*2.84),.072,8)
    for y in (178.21,182.72):
        m.rod('Bark',(27.65,y,3.82),(33.30,y,.745),.081,7)
        m.rod('Bark',(27.65,y,6.99),(33.30,y,3.87),.081,7)
        m.box('Elm',(30.475,y,3.67),(6.02,.173,.227))
    for n,(a,b,w,count) in enumerate(p.flights()):
        a,b=V(a),V(b)
        for k in [-1,1]:
            u=X*(k*(w*.5-.139))
            m.beam('Elm',a+u-Z*.182,b+u-Z*.182,.143,.197)
            windbreak(m,a+X*k*(w*.5-.06),b+X*k*(w*.5-.06),cross=(n==2))
        for i in range(count):
            t=(i+.5)/count
            q=a.lerp(b,t)
            board=(b-a)/count;board.y*=.982
            m.beam('Deck' if i%7 else 'Oak',q-.5*board-Z*.056,q+.5*board-Z*.056,w,.097)
            if n!=2:
                v=q+board*.21
                m.rod('Oak',v-X*w*.47,v+X*w*.47,.023,6)
            for k in [-1,1]:
                if i%4==0:m.post('Iron',q.x+k*(w*.5-.131),q.y,q.z-.014,.021,.019,6)
    for a,b in p.barriers():windbreak(m,a,b)
    # An actual raised, sagging three-ply crossing. The narrow web underneath
    # shares its piecewise height function with Farm_Braid.
    for side in (-1,0,1):
        rail=[V(p.rope(i))+X*.077*side-Z*.051 for i in range(17)]
        m.pipe('Bamboo' if not side else 'Oak',rail,.049,8)
    for i in range(60):
        t=(i+.5)/60.
        m.ring('Hemp' if i%6 else 'Madder',(28.4,178.-16*t,p.bow(t)-.067),.113,.014,8,Y)
    for j in range(3):
        strand=[]
        for t in arc(0,1,246):
            a=t*32*tau+j*tau/3
            strand.append((28.4+.119*sin(a),178.-16*t,p.bow(t)-.069+.07*cos(a)))
        m.pipe('Hemp' if j==0 else 'Straw',strand,.014,4)
    for c in (178.43,162.039):
        h=7.44 if c>172 else 5.13
        for k in (-1,1):
            peg(m,(28.4+.631*k,c,h-.345),.073,.794)
    for x,y,z in [(30.31,178.23,7.44),(32.98,178.23,7.44),
                  (26.53,193.12,3.72),(30.42,193.12,3.72)]:
        peg(m,(x,y,z),.087,2.841)
        m.box('Oak',(x,y-.11,z+2.46),(.12,.889,.117))
        lantern(m,(x,y-.43,z+2.411),.55,.817,'EmberPaper' if not up else 'Paper')
    m.box('Elm',(31.644,178.23,10.031),(3.451,.235,.219))
    m.box('Elm',(28.479,193.125,6.363),(4.47,.215,.213))
    plaque(m,'望禾台' if up else '候潮台',(31.65,178.113,9.946),-90,.391)
    plaque(m,'麦陇' if up else '晒网',(28.462,193.,6.149),-90,.484)
    # A conspicuous red wind marker on the unprotected side of the overlook.
    for x,y,z in [(27.54,182.61,7.44),(21.67,214.43,4.26)]:
        peg(m,(x,y,z),.07,3.29)
        m.rod('Bamboo',(x,y-.15,z+3.12),(x,y+1.4,z+3.12),.028,7)
        c='Madder' if up else 'Indigo'
        for b in (0,1):
            rows=[]
            for i in range(10):
                t=i/9.
                rows.append([(x+.157*sin(t*7.+w*4)*t,y+b*.57+w*.487+.143+.42*t*t,
                    z+3.12-1.93*t-.081*w*t) for w in arc(0,1,5)])
            m.patch(c,rows,True);m.patch(c,rows,True,True)
            m.pipe('Hemp',[row[0] for row in rows],.009,4)
    # Diagonal knees at the high stair stops.
    for x in (24.,26.,31.,33.):
        m.rod('Bark',(x,193.4,.05),(x,188.63,1.91 if x<30 else 5.123),.095,7)
        if x>30:
            m.rod('Bark',(x,183.17,.05),(x,188.58,5.128),.093,7)
    return m

def towgate(north):
    m=Kit('PaddyGate' if north else 'CasterGate')
    for k in [-1,1]:
        for s in [-1,1]:
            m.post('Elm',k*2.24,s*.361,.1,3.48,.125,12)
            m.lathe('Gritstone',(k*2.24,s*.361,0.),[(0.,.25),(.16,.25),(.22,.185),(.35,.165)],10)
            m.box('Deck',(k*2.22,s*.501,3.195),(.782,.21,.195))
            m.rod('Vermilion',(k*2.24,s*.45,2.619),(k*1.71,s*.45,3.288),.092,8)
            lantern(m,(k*2.71,s*.754,3.468),.818,.899,'EmberPaper' if north else 'Paper')
        m.box('Timber',(k*2.25,0.,3.53),(.166,2.12,.16))
        for j in (-1,1):
            m.box('Timber',(0.,j*.37,3.30+.564*(k+1)/2),(5.97,.214,.138))
    for k in [-1,1]:
        a=V((0,0,4.392));b=V((0,k*.992,3.882))
        m.beam('Tile',a,b,6.252,.143)
        m.box('Oak',(0.,k*.84,3.847),(6.22,.13,.118))
        for x in arc(-3.062,3.062,43):
            h=.138*(abs(x)/3.06)**6
            m.rod('Glaze' if int((x+4)*76.)%5 else 'Tile',a+X*x+Z*.073,b+X*x+Z*(.075+h),.061,7)
        plaque(m,'北郭' if north else '南浦',(0.,k*.455,3.56),90*k,.438)
        m.box('Vermilion',(k*2.208,0.,3.013),(.134,.86,.51))
    m.box('Glaze',(0,0,4.48),(6.24,.203,.16))
    return m

def shelter(open_sides):
    m=Kit('ReedBarn' if open_sides else 'FenCottage')
    def gable(side):
        # Woven split-reed panels inside each gable. Each seam is overlapped
        # by a batten and the eaves show both rafters and twig ends.
        y=4.321*side
        m.box('Elm',(0,y,2.917),(7.31,.192,.212))
        m.box('Timber',(0,y,3.919),(.147,.173,2.029))
        for k in range(18):
            x=-3.47+(k+.5)*6.94/18
            h=next(b+(d-b)*(abs(x)-a)/(c-a) for (a,b),(c,d) in each(p.PITCH) if a<=abs(x)<=c)
            h-=3.221
            if h>.05:
                m.box('Bamboo' if k%3 else 'Straw',(x,y,2.99+h*.5),(.39,.057,h))
                m.box('Elm',(x-.184,y+.056*side,2.984+h*.5),(.02,.05,h))
        for s in (-1,1):
            m.rod('Elm',(s*3.43,y,2.96),(s*1.46,y,4.023),.093,8)
            m.rod('Elm',(s*1.46,y,4.023),(0.,y,4.886),.093,8)
            m.rod('Oak',(s*1.35,y,2.96),(s*1.35,y,4.024),.053,7)
            m.rod('Oak',(s*1.74,y,2.96),(.0,y,4.533),.063,7)
    m.box('Gritstone',(0,0,.014),(7.54,9.17,.228))
    for j in (-1,1):
        for x in arc(-3.31,3.31,8):
            m.box('Grey' if x<0 else 'Gritstone',(x,4.474*j,.003),(.82,.321,.252))
        for y in arc(-4.18,4.18,10):
            m.box('Gritstone',(j*3.693,y,.011),(.264,.83,.247))
        m.box('Elm',(j*3.47,0.,2.93),(.211,9.83,.203))
        gable(j)
        for y in (-4.35,-1.38,1.38,4.35):
            m.lathe('Stone',(j*3.47,y,.114),[(0,.2),(.154,.2),(.25,.154)],9)
            m.post('Timber',j*3.47,y,.22,2.797,.136,10,.11)
            m.box('Oak',(j*3.47,y,2.831),(.268,.458,.106))
        if not open_sides:
            m.box('Lime',(0,j*4.332,1.49),(6.913,.144,2.789))
            for x in arc(-3.45,3.45,6):m.box('Elm',(x,j*4.389,1.494),(.122,.147,2.756))
            for z in (.182,.357,.534):m.box('Bark',(0,j*4.348,z),(6.88,.19,.167))
            for k in (-1,1):
                y=k*2.83
                m.box('Lime',(j*3.47,y,.814),(.136,2.899,1.379))
                m.box('Lime',(j*3.47,y,2.666),(.159,2.899,.492))
                for z in (.215,1.446,2.417):
                    m.box('Elm',(j*3.47,y,z),(.191,2.82,.126))
                for j0 in (-1,1):
                    m.box('Elm',(j*3.47,y+j0*1.189,1.949),(.186,.358,.973))
                for d in arc(-1,1,9):
                    m.box('Oak',(j*3.47,y+d,1.941),(.071,.041,.908))
                for z in (1.712,2.159):m.box('Elm',(j*3.47,y,z),(.062,2.051,.039))
                for q in range(6):
                    m.box('Deck' if q%3 else 'Oak',(j*3.623,k*(1.54+q*.148),1.198),(.113,.145,2.092))
                for z in (.55,1.966):
                    m.box('Timber',(j*3.705,k*1.911,z),(.082,1.03,.117))
            m.box('Elm',(j*3.47,0,2.578),(.157,2.83,.573))
            plaque(m,'过客' if j<0 else '汀舍',(j*3.531,0.,2.565),0 if j>0 else 180,.319)
        for k in [-1,1]:
            m.beam('Oak',(j*3.47,k*4.37,2.134),(j*2.654,k*4.37,2.89),.095)
            lantern(m,(j*3.934,k*2.811,3.027),.848,.72)
        m.rod('Bamboo',(j*2.13,-5.39,4.167),(j*2.13,5.39,4.167),.054,7)
        # Steeper at the crest. Timber and two layers of cut straw project
        # past the eave with uneven length and patches of dark wet moss.
        for r,((a,u),(b,v)) in enumerate(each(p.PITCH)):
            m.beam('Timber',(j*a,0,u-.174),(j*b,0,v-.174),10.46,.183)
            for y in arc(-5.04,5.04,24):
                m.rod('Oak',(j*a,y,u-.277),(j*(b+.07),y,v-.29),.051,7)
            for i in range(49):
                y=-5.116+i*.213
                tint=m.rng.choice(['Straw','Straw','Bamboo','Bamboo','Reed'])
                f=m.rng.uniform(.055,.149)
                m.beam(tint,(j*(a-.023),y,u-.06),(j*(b+f),y,v-.085),.227,.125)
                for l in range(3):
                    d=y+m.rng.uniform(-.074,.073)
                    s=m.rng.uniform(.59,.97)
                    z=m.rng.uniform(-.024,.055)
                    m.rod(tint,(j*(a+.147),d,u-.077+z),(j*(b+f*s),d+.011,v+z-.012),.016,4,.009)
                if r==2:
                    for l in range(4):
                        d=y+(l-1.5)*.054
                        m.rod(tint,(j*(b-.229),d,v-.073),(j*(b+m.rng.uniform(.134,.279)),d,v-.132),.027,5,.011)
        for a,b in [(.145,4.997),(1.451,4.26),(3.2,3.429),(4.29,3.21)]:
            m.rod('Elm',(j*a,-5.321,b),(j*a,5.321,b),.04,8)
    for y in arc(-4.64,4.64,9):
        m.rod('Timber',(-.29,y,4.907),(.293,y,5.244),.046,7)
        m.rod('Oak',(.267,y,4.924),(-.27,y,5.24),.047,7)
    m.rod('Bamboo',(0.,-5.41,5.091),(0.,5.41,5.091),.09,9)
    return m

def author():
    for up in (True,False):
        yield tower(up)
        yield towgate(up)
        yield shelter(up)
    yield landing()
