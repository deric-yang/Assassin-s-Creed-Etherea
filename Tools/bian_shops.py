"""Three-bay timber buildings, shop goods, awnings and stalls along the post road."""
from bian_mesh import *
from bian_roofs import roof,porch,brackets
from bian_drapery import curtain,hang_chain,DYES,sales_cloth
from bian_goods import lamp,pitcher,signet,bundle,cask,weave,crate,fruit,parasol,oil
CLOTH=['Indigo','Russet','Ochre','Jade','Cream','Vermilion','Green']
def lattice(m,x,y,z,w,h,key,pattern,glow=True,side=1):
    # The mortised outer frame surrounds a solid lower panel and translucent paper lights.
    m.part='Screens'
    x0=x-.043*side
    m.box('Timber',(x0,y,z+h*.5),(.087,w,h))
    za=z+.36*h
    m.box('Paper' if glow else 'Haze',(x+.004*side,y,z+.66*h),(.026,w-.06,h*.61))
    for v in [-.49,0,.49]:m.box(key,(x+.043*side,y+w*v,z+h*.5),(.089,.073,h))
    for at in [.041,.326,.374,.635,.97]:m.box(key,(x+.044*side,y,z+h*at),(.086,w,.061))
    for v in [-1,1]:
        m.box(key,(x+.012*side,y+w*.25*v,z+.192*h),(.04,w*.417,.2*h))
        m.box('Timber',(x+.046*side,y+w*.25*v,z+.192*h),(.046,w*.35,.153*h))
        if side>0:m.rod('Brass',(x+.087,y+v*.077,za-.182),(x+.117,y+v*.077,za-.182),.032,7)
    n=10 if pattern%2==0 else 8
    for j,t in enumerate(arc(-.5,.5,n)):
        if j in [0,n,n//2]:continue
        m.box(key,(x+.045*side,y+t*w,z+h*.675),(.042,.034,h*.57))
    for j,t in enumerate([.454,.55,.75,.878]):
        if pattern%3==1 and j%2==0:
            for q in [-.45,.45]:m.box(key,(x+.045*side,y+w*q,z+t*h),(.042,w*.1,.038))
            continue
        m.box(key,(x+.045*side,y,z+t*h),(.042,w,.034))
    if pattern%3==2:
        for by in [-.25,.25]:
            pts=[(x+.088*side,y+w*by+.215*w*sin(i*pi/2),z+h*(.675+.227*cos(i*pi/2))) for i in range(4)]
            for a,b in each(pts,True):m.beam(key,a,b,.035)
def rail(m,x,lo,hi,z):
    m.part='Railings'
    span=hi-lo
    for h,s in [(.087,.11),(.228,.042),(.642,.047),(.84,.105)]:
        m.box('Timber',(x,(lo+hi)*.5,z+h),(.102,span,s))
    for y in arc(lo,hi,round(span/1.33)):
        m.box('Oak',(x,y,z+.494),(.144,.142,.989))
        m.melon('Timber',(x,y,z+.998),.084,.084,.10,8)
    for y in arc(lo,hi,round(span/.264)):
        m.box('Oak',(x,y,z+.464),(.051,.051,.676))
def display(m,k,x,y,z,w):
    m.part='Wares'
    kind=k%7
    if kind in [0,6]:
        for a in [-1,0,1]:
            pitcher(m,x-.095,y+a*.30*w,z,1.13 if a!=0 else 1.37,'Celadon' if kind==0 else 'Tea',0 if a==0 or kind==0 else 2)
        for a in range(6):pitcher(m,x+.24,y+(a-2.5)*.26,z,.84,'Cloud' if kind==0 else 'Celadon',3)
    elif kind==1:
        for a in [-1,0,1]:
            m.lathe('Bamboo',(x,y+.28*w*a,z),[(0,.224),(.149,.232),(.177,.253)],14)
            for t in arc(0,tau,6)[:-1]:
                m.melon('Cloud',(x+.142*cos(t),y+.142*sin(t)+a*.28*w,z+.222),.067,.067,.063,8)
            m.melon('Cream',(x,y+.28*w*a,z+.268),.079,.079,.065,8)
    elif kind==2:
        for j,f in enumerate([-1,0,1]):fruit(m,x,y+f*w*.285,z,['Pear','Peach','Orange'][j],1.03)
    elif kind==3:
        for a in range(5):
            for b in range(2 if a%3==0 else 1):
                p=(x-.34,y+(a-2)*w*.16,z+.09+.17*b)
                m.rod(CLOTH[(a+b*4)%7],p,V(p)+X*.728,.093,12)
                m.rod('Straw',V(p)+X*.722,V(p)+X*.74,.044,8)
                m.rod('Bamboo',V(p)+X*.377,V(p)+X*.402,.099,12)
    elif kind==4:
        for a in [-.28,0,.28]:
            lamp(m,x-.13,y+w*a,z+.337,.544,'Lamp' if a else 'Amber',False,0)
        for a in range(4):oil(m,x+.265,y+(a-1.5)*.322,z,.794)
    elif kind==5:
        for a in [-1,0,1]:
            weave(m,x,y+a*w*.28,z,.954 if a==0 else 1,False)
            for j in range(9):
                b=j*tau/9
                m.melon('Pear' if j%2 else 'Green',(x+cos(b)*.143,y+a*w*.28+sin(b)*.144,z+.445),.068,.073,.114,6)
def stall(k,custom=False):
    m=Kit('Stall'+str(k))
    dye=CLOTH[k%len(CLOTH)]
    # Back of the stall leaves a narrow standing space behind the counter.
    for a in [-1,1]:
        for b in [-1,1]:
            m.box('Timber',(.409*a,1.156*b,.243),(.101,.104,1.17))
        m.box('Timber',(.425*a,0,.674),(.098,2.42,.214))
        m.box('Oak',(0,1.1*a,.265),(.941,.084,.086))
        m.post('Bamboo',-.426,1.327*a,-.412,3.118,.05,8)
        m.post('Timber',-.426,1.327*a,1.84,.085,.064,8)
    for t in arc(-.45,.45,4):m.box('Oak',(t,0,.828),(.218,2.741,.077))
    sales_cloth(m,k,dye)
    # Vendors keep their stock under the card table, well clear of the lane.
    if k%2:
        bundle(m,.241,-.772,0,.667)
        crate(m,.156,.54,.015,.518,.715,.357)
        cask(m,.121,-.163,0,.58)
    else:
        weave(m,.14,-.683,0,.825,False)
        pitcher(m,.123,.411,0,1.202,'Tea',2)
        pitcher(m,.139,.861,0,1.043,'Tea' if k else 'Celadon',0)
    m.box('Timber',(-.433,0,2.34),(.115,2.886,.124))
    if not custom:display(m,k,.047,0,.867,2.514)
    if k in [0,2,5]:
        # Offset umbrella and a lamp on the short ridge spar.
        parasol(m,-.376,.257,2.985,1.406,dye,False)
        m.post('Bamboo',-.376,.257,.831,1.286,.049,7)
        m.rod('Bamboo',(-.376,.257,2.541),(-.424,-1.282,2.361),.024,7)
        lamp(m,-.424,-1.116,1.929,.565,'Amber',True,.387)
        for s in [-1,1]:
            m.cord('Straw',(-.376,.257,2.125),(-.426,1.327*s,1.873),.056,.007)
        if k in (0,2):
            # A merchant's vertical banner above the umbrella.
            m.post('Bamboo',-.486,1.472,0,3.626,.039,8,.023)
            m.rod('Oak',(-.486,1.328,3.545),(-.486,2.075,3.545),.026,8)
            curtain(m,'Woad' if k==0 else 'Madder',(-.486,1.755,3.53),.508,1.216,.01,.036,0,False,12,.171,.024)
    else:
        m.part='Canopy'
        for j,s in enumerate([-1,1]):
            run=1.33 if s>0 else 1.05
            def p(a,t):
                return V((s*t*run-.13,a*1.526,2.863-.496*t-.12*sin(pi*t)-.098*(1-a*a)+.039*cos(7*a*pi)))
            for i in range(7):
                left=i*2/7-1
                pts=[[p(a,t)+Z*.021*sin(t*4+13*a)*t for t in [0,.2,.46,.593,.74,.87,1]] for a in arc(left,left+2/7,6)]
                color=dye if i not in (0,6) else 'Cream'
                m.patch(color,pts,True,s<0)
                if s==1:
                    end=[row[-1] for row in pts]
                    m.patch(color,[end,[f+V((.024,.015,-.18-.032*sin(11*f.y)+m.rng.uniform(-.021,.021))) for f in end]],True,True)
                    m.pipe('Straw',end,.009,5)
            for a in [-.88,.88]:
                m.rod('Bamboo',p(a,0)-Z*.039,p(a,1)-Z*.039,.048,7)
                m.rod('Bamboo',(-.43,a*1.526,1.78),p(a,.825)-Z*.073,.044,6)
            m.rod('Bamboo',p(-1,1)-Z*.045,p(1,1)-Z*.045,.034,6)
        m.beam('Oak',(-.128,-1.572,2.788),(-.128,1.564,2.788),.071)
        for y in [-1.327,1.327]:
            m.beam('Timber',(-.46,y,2.291),(-.133,y,2.782),.076)
            lamp(m,.794,y,1.954,.616,'Lamp' if k==4 else 'Amber',True,.316)
    return m
def shop(k,levels,adjoining=(),enter=False,meeting=''):
    m=(FittedKit if enter else Kit)('Shop'+str(levels)+'_'+str(k))
    d=4.2;w=8.4;b=w/2
    h=3.6*levels
    shade=['Timber','Vermilion','Charred','Timber','Oak','Vermilion','Timber','Charred'][k%8]
    wall=['Lime','Lime','Haze','Oak','Lime','Lime','Haze','Lime'][k%8]
    m.box('Brick',(-.174,0,.168),(8.055,w-.048,.335))
    m.box('Stone',(d-.422,0,.108),(.90,w,.211))
    m.box('Deck',(d-.673,0,.27),(1.286,w-.083,.123))
    # Closed rear + returns, and recessed ground-floor interior walls behind the shopfronts.
    m.box(wall,(-d+.124,0,h*.5),(.19,w-.12,h))
    for s in [-1,1]:
        m.box(wall,(-.506,s*(b-.147),h*.5),(7.226,.193,h))
        m.box('Brick',(-.486,s*(b-.139),.511),(7.278,.252,.624))
        m.box('Timber',(-.436,s*(b-.168),h-.12),(7.645,.235,.172))
        if levels>1:m.box('Oak',(-.411,s*(b-.138),3.6),(7.721,.286,.21))
        for x in [-3.993,-1.737,.205,2.946]:
            m.box(shade,(x,s*(b-.142),h*.5),(.188,.253,h))
    if not enter:
        m.box(wall,(1.192,0,1.723),(.181,w-.28,3.242))
        m.box('Deck',(2.22,0,.302),(2.12,w-.301,.096))
    if levels==2:m.box('Timber',(-.439,0,3.512),(7.355,w-.185,.202))
    cols=[-4.01,-1.326,1.326,4.01]
    for j,y in enumerate(cols):
        m.part='Frame'
        for s,x in [(1,d-.124),(-1,-d+.16)]:
            m.post(shade,x,y,.112,h-.38,.126 if s>0 else .115,10,.106)
            m.lathe('Stone',(x,y,0),[(0,.222),(.149,.195),(.204,.175),(.367,.157),(.398,.14)],10)
            if s>0:
                m.post('Brass',x,y,.467,.037,.13,9)
                m.post('Brass',x,y,2.573,.034,.132,9)
            m.part='Brackets'
            if s>0 or j in [0,3]:brackets(m,x,y,h-.643,s,1.02)
            else:m.beam('Timber',(x,y,h-.63),(x+s*.686,y,h-.013),.16)
        m.box('Timber',(3.1,y,1.754),(.146,.171,3.411))
        if levels==2:m.box(shade,(3.079,y,5.235),(.159,.18,3.311))
        m.beam('Timber',(2.996,y,2.873),(d+.062,y,2.873),.19,.255)
    for x in [d-.125,-d+.145]:
        m.box(shade,(x,0,h-.517),(.259,w+.146,.204))
        m.box('Timber',(x+(.51 if x>0 else -.51),0,h-.039),(.26,w+.518,.164))
        m.box('Oak',(x,0,2.838),(.186,w+.068,.212))
    m.box('Timber',(3.128,0,3.127),(.161,w-.131,.66))
    for i,(a,c) in enumerate(each(cols)):
        y=(a+c)*.5
        if enter:
            if i!=1:
                lattice(m,3.124,y,.342,c-a-.102,2.477,shade,k,True)
                lattice(m,2.99,y,.342,c-a-.102,2.477,shade,k,True,-1)
            else:
                # Folded shutters, open in the middle. Visible from either side.
                for sign in (-1,1):
                    for j in range(3):
                        m.box('Elm',(3.18+.157*j,1.211*sign,1.541),(.168,.12,2.391),sign*(13-26*(j%2)))
                    for z in (.52,1.29,2.452):
                        m.box('Brass',(3.346,1.143*sign,z),(.415,.042,.056))
        elif (i==1 and k not in (2,6)) or k==7 or (i==0 and k==3):
            lattice(m,3.124,y,.342,c-a-.102,2.477,shade,k,(i+k)%4!=0)
        else:
            m.part='Counter'
            m.box('Timber',(3.048,y,.625),(.456,c-a-.13,.587))
            m.box('Oak',(3.114,y,.94),(.847,c-a-.124,.09))
            m.box('Ink',(1.333,y,1.47),(.155,c-a-.192,2.526))
            for height in [1,1.634,2.26]:
                m.box('Oak',(1.59,y,height),(.474,c-a-.18,.081))
                for j in range(5):
                    if j==2 and height>2:continue
                    at=y+(j-2)*.46
                    pitcher(m,1.58,at,height+.042,.996 if height>1 else 1.163,'Tea' if k%4 or j%2 else 'Celadon',2 if j%2 else 0)
            lamp(m,2.18,y,2.36,.801,'Amber',False,.891)
            display(m,(k+i)%7,3.153,y,.987,2.506)
            m.box('Oak',(3.136,y,2.722),(.181,c-a,.139))
            for j in range(5):
                t=y+(j-2)*.469
                curtain(m,DYES[(k+1)%3],(3.302,t,2.744),.449,.389+.084*sin(j*3.232),.014,.015,0,k==6,8,.052)
        lattice(m,-4.14,y,.85,c-a-.64,1.821,'Timber',k,False,-1)
        if levels==2:
            lattice(m,3.062,y,3.59,c-a-.09,3.016,shade,k+i,(i+k)%4!=1)
            lattice(m,-4.14,y,4.291,c-a-.632,1.885,'Timber',k,(i+k)%2==1,-1)
    if levels==2:
        m.box('Oak',(3.822,0,3.54),(1.609,w+.135,.193))
        rail(m,4.448,-4.054,4.054,3.628)
        for s in [-1,1]:m.box('Oak',(3.75,s*4.055,4.457),(1.427,.122,.095))
        porch(m,4.005,w+.414,3.181,.926,'Tile' if k%2 else CLOTH[k%7])
        for sign in (-1,1):
            y=3.586*sign
            m.beam('Timber',(3.481,y,6.753),(5.419,y,6.753),.094,.114)
            m.beam('Oak',(4.218,y,6.216),(4.932,y,6.742),.081,.085)
            if (k+sign)%3 and k!=4:
                hang_chain(m,5.263,y,6.711,3 if k%3 else 2,.791 if k%2 else .724,'Lamp' if (k+sign)%4 else 'Amber',.227)
            else:
                lamp(m,4.761,y,5.889,.836,'Amber' if k%2 else 'Lamp',True,.611)
            if (k==4 and sign<0) or (k==1 and sign>0) or (k==7 and sign<0):
                m.beam('Oak',(5.311,y-1.51*sign,6.741),(5.311,y+.117*sign,6.741),.078,.074)
                m.cord('Straw',(5.311,y-1.389*sign,6.767),(3.376,y-1.4*sign,7.231),.148,.017)
                curtain(m,DYES[k%3],(5.289,y-.908*sign,6.723),1.018,1.654,.098,.139,0,True,24,.135)
    elif k in (2,4,5):
        porch(m,3.218,w+.33,2.641,1.841,CLOTH[k%7],True)
    m.part='Ceiling'
    # A continuous tie and infill shield the deep cornice, the wall returns and the gallery.
    m.box('Charred',(-.375,0,h-.012),(7.872,w-.106,.183))
    m.box('Timber',(3.076,0,h-.278),(.178,w-.18,.651))
    m.box('Timber',(3.171,0,h-.21),(.358,w-.21,.188))
    for s in [-1,1]:
        m.box('Charred',(-.146,s*(b-.021),h+.105),(8.042,.134,.347))
        m.box('Charred',(-3.972,0,h+.081),(.274,w-.142,.326))
    for y in arc(-3.84,3.84,9):
        m.beam(shade,(2.792,y,h-.18),(4.535,y,h-.112),.106,.136)
    if levels==2:
        m.box('Timber',(3.497,0,h+.061),(1.684,w-.188,.205))
        # Cloth shades are pinched at the corners and pulled up at one side.
        if k in [0,2,4,7]:
            m.part='Reed shades'
            for j,yy in enumerate(([-2.63,2.63] if k==4 else [0] if k==0 else [-2.63])):
                L=1.071+.121*k
                for t in arc(0,1,round(L/.061)):
                    i=t*L
                    m.rod('Straw' if round(i/.061)%4 else 'Bamboo',(3.498,yy-1.074,6.412-i),(3.498,yy+1.074,6.412-i+t*.167),.027,5)
                for ss in [-1,1]:
                    m.rod('Charred',(3.536,yy+.867*ss,6.503),(3.536,yy+.867*ss,6.403-L+(.083+ss*.066)),.014,5)
                m.rod('Bamboo',(3.482,yy-1.134,6.404-L),(3.482,yy+1.135,6.573-L),.066,8)
        if k in [3,5,6]:
            m.part='Silk swags'
            for j in range(3):
                start=-4.01+j*2.675
                m.rod('Bamboo',(4.618,start-.03,6.592),(4.618,start+2.72,6.592),.033,6)
                m.beam('Timber',(3.47,start,6.631),(4.697,start,6.59),.073,.084)
                m.cord('Straw',(4.613,start,6.579),(4.613,start+2.67,6.579),.392,.021)
                curtain(m,DYES[(k+1)%3],(4.593,start+1.333,6.571),2.675,.381,.395,.061,0,k==3,31,.146)
    m.part='Shopfront'
    if k in (2,5) and not enter:
        m.box('Timber',(4.504,-1.39,2.796),(1.535,.098,.087))
        m.box(CLOTH[(k+2)%7],(5.008,-1.39,2.084),(.498,.047,1.37))
        for zz in [1.443,2.71]:m.box('Cream',(5.008,-1.39,zz),(.514,.058,.044))
        signet(m,5.008,-1.39,2.083,.223,k,True)
    if k not in [2,5] and not enter:
        m.box('Charred',(4.241,0,2.733),(.081,2.46,.598))
        for h1 in [-.254,.254]:m.box('Brass',(4.292,0,2.733+h1),(.023,2.361,.023))
        for yy in [-1.165,1.165]:m.box('Brass',(4.292,yy,2.733),(.021,.026,.516))
        for yy in [-.72,.72]:
            for j in [0,1]:m.beam('Brass',(4.301,yy-.228,2.626+.214*j),(4.301,yy+.228,2.626+.214*j),.022)
        signet(m,4.309,0,2.732,.231,k)
    for side in [-1,1]:
        y=side*3.418
        m.box('Timber',(4.215,y,2.806),(.949,.088,.091))
        lamp(m,4.639,y,2.205,.88,'Amber' if k%2==0 else 'Lamp',k%3!=0,.247)
    if k in [0,3,6]:
        m.box('Timber',(4.599,1.33,2.781),(1.165,.108,.105))
        m.beam('Timber',(4.126,1.33,2.37),(4.731,1.33,2.782),.065)
        m.rod('Iron',(5.013,1.33,2.79),(5.013,1.33,2.33),.022)
        signet(m,5.013,1.33,2.226,.361,k,True)
    if adjoining:
        from shared_walls import SETBACK
        assert levels==1 and k in (0,3,5,7)
        m.adjoining=adjoining
        before=len(m.v)
        w-=len(adjoining)*SETBACK
    edge=len(m.v)
    roof(m,h+.197,w+.633,10.695,[1.925,2.148,1.816,1.647,2.218,1.982,2.274,1.681][k],.374 if k in (1,4,6) else 0,rich=True)
    if adjoining:
        # Reflection in Kit.ids means +Y here is local -Y in the game.
        offset=sum(adjoining)*SETBACK*.5
        m.v[before:]=[(x,y+offset,z) for x,y,z in m.v[before:]]
        for s in adjoining:
            assert max(-s*v[1] for v in m.v[before:])<4.24
    if meeting:
        from roof_returns import verge
        verge(m,edge,meeting)
    return m
def author():
    for j in range(7):yield stall(j)
    for l in [1,2]:
        for k in range(8):yield shop(k,l)
