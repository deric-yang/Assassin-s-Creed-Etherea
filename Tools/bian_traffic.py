"""Cargo junks, covered ferries, load-bearing handcarts and a folding spar. Forward is +X."""
from bian_mesh import *
from bian_goods import lamp,crate,cask,bundle,weave
def keel(m,ferry):
    m.part='Hull'
    # Ordered transom stations from stern to bow. Lower chine, upper rub rail.
    stations=[(-5.7,1.04,1.072),(-5.104,1.19,.909),(-4.06,1.367,.753),(-2.615,1.446,.669),(0,1.5,.661),
              (2.481,1.438,.677),(3.594,1.285,.769),(4.862,.958,.954),(5.627,.513,1.169),(6.094,.218,1.276)]
    if ferry:stations=[(x*.89,w*.84,z*.87) for x,w,z in stations]
    shape=[]
    for x,w,z in stations:
        shape.append([(x,-w*.631,-.467),(x,w*.631,-.467),(x,w*.92,-.192),(x,w,z*.806),(x,w,z),(x,-w,z),(x,-w,z*.806),(x,-w*.92,-.192)])
    m.profile('Timber',shape)
    for f,g in each(stations):
        a,w,h=f;b,v,k=g
        A=V((a,0,h));B=V((b,0,k))
        d,side,up=frame(A,B)
        steps=max(2,round((b-a)/.201))
        for i in range(steps):
            t=(i+.5)/steps;p=mid(A,B,t)
            W=w*(1-t)+v*t
            m.beam('Deck' if i%3 else 'Oak',p+Z*.018-Y*W,p+Z*.018+Y*W,(B-A).length/steps-.007,.044,up)
        for s in [-1,1]:
            aa=V((a,w*s,h));bb=V((b,v*s,k))
            m.beam('Oak',aa+Z*.119,bb+Z*.119,.097,.194)
            m.beam('Timber',aa+Z*.232,bb+Z*.232,.125,.074)
            m.beam('Charred',aa-Z*.065,bb-Z*.065,.154,.131)
            m.beam('Russet',aa-Z*.163,bb-Z*.163,.084,.059)
            m.beam('Charred',(a,.968*s*w,.12),(b,.968*s*v,.12),.117,.089)
            m.rod('Oak',aa,aa+Z*.313,.059,8)
    for side in [-1,1]:
        line=[(x,s*side+.032*side,z+.33) for x,s,z in stations]
        for i,(A,B) in enumerate(each(line)):
            if i in (2,4,5):m.cord('Straw',A,B,.116,.021,7)
    for j in (-1,1):
        stem=V((stations[-1 if j>0 else 0][0],0,stations[-1 if j>0 else 0][2]))
        m.post('Timber',stem.x-.191*j,0,stem.z-.082,.542,.087,8)
        m.box('Oak',stem+V((-.201*j,0,.31)),(.11,.661,.105))
        for q in range(3):m.ring('Straw',stem+V((-.38*j,0,.053+q*.036)),.183,.021)
    # A tall sculling sweep on a stern pivot.
    end=V((stations[0][0],-.411,stations[0][2]))
    m.rod('Bamboo',end+V((1.277,0,.632)),end+V((-2.5,-.275,-.958)),.041,9,.065)
    m.beam('Oak',end+V((-1.784,-.223,-.668)),end+V((-2.771,-.321,-1.24)),.273,.102)
    m.rod('Charred',end-Z*.156,end+Z*.33,.063,8)
def cabin(m,ferry):
    m.part='Canopy'
    r=1.094 if ferry else 1.142
    low=-3.434 if ferry else -3.701;high=.463 if ferry else -.33
    key='Jade' if ferry else 'Straw'
    ledge=1.769 if ferry else 1.49
    def line(x,t):return V((x,r*cos(t),ledge+sin(t)*.774))
    for s in [-1,1]:
        for x in arc(low,high,4):
            m.post('Timber',x,s*(r-.081),.621,ledge-.596,.05,8)
        m.beam('Oak',(low-.182,s*r,ledge),(high+.169,s*r,ledge),.096,.069)
        m.beam('Timber',(low,s*(r-.081),.929),(high,s*(r-.081),.929),.076,.119)
        if ferry:
            for x,y in each(arc(low,high,4)):
                m.box('Paper',((x+y)/2,s*(r-.115),1.316),(y-x-.07,.035,.741))
                for v in arc(x,y,4):m.box('Oak',(v,s*(r-.087),1.316),(.036,.037,.73))
                m.beam('Oak',(x,s*(r-.08),1.389),(y,s*(r-.08),1.389),.041,.056)
        else:
            for xx in arc(low+.37,high-.41,4):cask(m,xx,.542*s,.706,.93)
    for j,(a,b) in enumerate(each(arc(low-.109,high+.147,5))):
        cloth=[[line(x,t) for x in arc(a,b,3)] for t in arc(0,pi,14)]
        m.patch(key if j%2 else ('Indigo' if ferry else 'Bamboo'),cloth,True,False)
        for p in [a,b-.021]:
            m.pipe('Oak',[(x,y*1.017,z+.013) for x,y,z in [line(p,t) for t in arc(0,pi,14)]],.029,6,X)
    for s in [-1,1]:
        x=high+.157
        lamp(m,x,s*.885,ledge-.149,.55,'Amber',True,.461)
        m.beam('Oak',(x,s*.915,ledge+.368),(x,s*.628,ledge+.546),.053)
    m.beam('Timber',(low,0,ledge+.759),(high,0,ledge+.759),.095,.079)
def boat(ferry):
    m=Kit('Ferry' if ferry else 'Barge')
    keel(m,ferry);cabin(m,ferry)
    m.part='Foredeck'
    m.box('Timber',(1.193,0,.74),(.456,.526,.146))
    m.rod('Iron',(1.19,-.29,.8),(1.19,.29,.8),.091,9)
    for s in [-1,1]:
        m.post('Oak',1.19,s*.188,.758,.268,.074,8)
        if ferry:
            m.box('Timber',(2.146,s*.766,.768),(2.16,.385,.23))
            weave(m,2.71,.767*s,.889,.746,True)
        else:
            crate(m,1.996,.622*s,.711,.839,.871,.704)
            bundle(m,3.577,.453*s,.791,1.13)
            bundle(m,2.905,.73*s,.732,1.354)
        for k in [0,1,2]:
            m.ring('Straw',(.382,.67*s,.707+.032*k),.203+.028*k,.021)
    return m
def spar():
    m=Kit('Mast')
    m.post('Oak',0,0,0,6.89,.134,11,.059)
    for z in [.12,.291,1.116,4.55,5.713,6.77]:
        m.post('Iron',0,0,z,.084,.15-.01*z,9)
    m.rod('Bamboo',(0,-1.805,5.345),(0,1.777,5.825),.052,8)
    m.rod('Cream',(0,-1.764,5.204),(0,1.726,5.686),.101,10)
    for y in arc(-1.63,1.63,9):
        m.rod('Timber',(0,y,5.32+y*.134),(0,y,5.63+y*.134),.02,5)
    for s in [-1,1]:
        m.cord('Straw',(0,s*1.672,5.558+s*.207),(0,0,6.671),.132,.014,7)
        m.cord('Straw',(0,s*1.581,5.453+s*.213),(0,s*.119,.895),.139,.013,12)
    m.post('Brass',0,0,6.874,.219,.094,9,.041)
    flag=[[(-t*.938,.052*sin(t*12),6.828-.257*t-.318*q+.089*sin(t*7+q)) for t in arc(0,1,12)] for q in [0,1]]
    m.patch('Cinnabar',flag,True)
    return m
def wheel(m,x,y,z,r=.55):
    c=V((x,y,z))
    m.ring('Oak',c,r*.923,r*.078,22,Y)
    m.ring('Iron',c,r*.983,r*.027,24,Y)
    m.rod('Timber',c-Y*.126,c+Y*.126,.121,10)
    for s in [-1,1]:
        m.rod('Iron',c+Y*.107*s,c+Y*.138*s,.109,9)
        m.rod('Brass',c+Y*.138*s,c+Y*.159*s,.053,8)
    for t in arc(0,tau,12)[:-1]:
        m.rod('Oak',c,c+V((cos(t),0,sin(t)))*r*.914,.031,6,.024)
def cart(large,hitched=False):
    m=Kit(('SilkCoach' if large else 'SaltCart') if hitched else ('Carriage' if large else 'HandCart'))
    w=.737 if large else .494
    l=1.135 if large else .791
    m.rod('Timber',(0,-w-.157,.55),(0,w+.157,.55),.079,10)
    for s in [-1,1]:
        m.beam('Timber',(-l,s*w,.679),(l,s*w,.679),.138,.175)
        if hitched:
            m.beam('Oak',(.141,s*w*.813,.67),(l-.06,s*(.568 if large else .445),.773),.068,.078)
            m.box('Iron',(l-.121,s*(.568 if large else .445),.771),(.14,.127,.124))
        else:
            m.beam('Oak',(.141,s*w*.813,.67),(3.672 if large else 2.641,s*(.458 if large else .366),1.027 if large else .814),.068,.078)
        m.beam('Timber',(-l,s*w,1.19),(l,s*w,1.19),.088,.078)
        for a in arc(-l,l,5):
            m.box('Oak',(a,s*w,.96),(.066,.068,.446))
    for q in arc(-l,l,12):m.box('Deck',(q,0,.768),(l/6-.01,w*2,.059))
    if large:
        for s in [-1,1]:
            if hitched and s>0:
                # A notched front rail below the driver's folded knees.
                m.box('Vermilion',(l,0,.9),(.074,w*1.916,.192))
                for k in [-1,1]:
                    m.box('Vermilion',(l,k*.557,1.091),(.074,.297,.19))
            else:m.box('Vermilion',(l*s,0,.995),(.074,w*1.916,.381))
            for k in [-1,1]:m.post('Timber',s*l,k*w,.693,1.247,.064,8)
            for i in range(3):m.box('Jade',(-.588+i*.594,s*w,1.646),(.589,.036,.872 if i!=1 else .395))
        sail=[[V((x,w*1.146*cos(t),1.933+.479*sin(t))) for x in arc(-l*1.161,l*1.209,10)] for t in arc(0,pi,17)]
        m.patch('Indigo',sail,True,False)
        for row in [0,2,5,8,10]:m.pipe('Bamboo',[p[row]+Z*.014 for p in sail],.027,6,X)
        for y in [-.33,.33]:bundle(m,-.321,y,.806,1.165)
        lamp(m,.921,-.701,1.637,.456,'Lamp',True,.391)
        if hitched:
            # The compressed pad follows the two seated profiles. The offset
            # soles of the teamster and ferryman share this one wide tread.
            m.beam('Timber',(.803,0,1.144),(1.091,0,1.003),1.392,.068)
            m.beam('Russet',(.837,0,1.184),(1.088,0,1.062),1.128,.041)
            for s in (-1,1):
                m.box('Timber',(.859,s*.513,.916),(.096,.085,.363))
                m.beam('Oak',(.959,s*.393,.678),(1.742,s*.393,.666),.065,.073)
                m.rod('Iron',(1.148,s*.457,1.065),(1.637,s*.401,.687),.019,7)
                for p in (1.062,1.281,1.53,1.732):
                    m.box('Brass',(p,s*.408,.717),(.027,.076,.04))
            m.box('Timber',(1.522,0,.711),(.519,.88,.058))
            # Stop just behind the face so the driver can lean forward.
            for s in (-1,1):
                m.beam('Bamboo',(.773,s*.731,1.25),(.773,s*.731,2.029),.067,.061)
                lamp(m,-1.089,s*.676,1.567,.41,'Lamp',True,.344)
    else:
        cask(m,-.361,0,.79,.826)
        if hitched:
            # The smaller load leaves space for a driver on the headboard.
            # Keep both heels inside the traces at their tightest steering lock.
            for s in [-1,1]:
                bundle(m,.205,.176*s,.804,.591)
                m.box('Oak',(.617,s*.364,.933),(.212,.066,.292))
                m.beam('Timber',(.388,s*.284,.694),(1.227,s*.284,.673),.061,.076)
                m.rod('Iron',(.784,s*.346,1.12),(1.198,s*.314,.681),.014,8)
                m.box('Iron',(.604,s*.361,1.071),(.073,.075,.089))
            m.beam('Timber',(.416,0,1.186),(.763,0,1.036),.846,.072)
            m.beam('Deck',(.455,0,1.223),(.752,0,1.095),.737,.037)
            # Narrow footrest across the two forward rails, with a raised toe strip.
            for x in [.986,1.197]:m.box('Oak',(x,0,.725),(.203,.714,.058))
            m.box('Timber',(1.324,0,.747),(.05,.716,.093))
            for s in [-1,1]:
                m.box('Iron',(.974,s*.287,.702),(.066,.064,.094))
                for z in (.954,1.002,1.047):
                    m.rod('Bamboo',(.493,s*.334,z),(.751,s*.334,z),.014,7)
        else:
            for s in [-1,1]:bundle(m,.277,.225*s,.804,.928)
    return m
def hay():
    # Only fittings live here. Wheel mesh, bound sheaves and main load
    # retain the original Tripo pigments and have independent mip caps.
    from foundry import surface, LIBRARY
    from mathutils.bvhtree import BVHTree
    import numpy as np
    q,tri=surface(LIBRARY/'FlaxLoad'/'model.glb')
    q=(q-(q.max(0)+q.min(0))*.5)*[.982,1.802,1]*.77/np.ptp(q[:,2])
    q=np.stack([-q[:,1],q[:,0],q[:,2]+1.063],1)
    assert np.all(np.abs(q[:,:2])<[1.666,.765]) and q[:,2].min()>.675
    tree=BVHTree.FromPolygons(q.tolist(),tri.tolist(),all_triangles=True)
    m=Kit('Harvest')
    pick=m.rng.uniform
    # Lapped tailboards. Iron tongues and pegs catch each board. Leave
    # the open kickstep under the runner's heels on the city side.
    for s in (-1,1):
        x=s*1.702
        for j in range(3):
            z=.799+.117*j
            m.box('Oak' if j!=1 else 'Timber',(x,0,z),(.055,1.788,.114))
            m.box('Timber',(x+s*.023,0,z+.05),(.019,1.76,.008))
        for side in (-1,1):
            y=side*.772
            m.box('Timber',(x+s*.052,y,.904),(.08,.071,.442))
            for z in (.808,1.022):
                m.box('Iron',(x+s*.086,y,z),(.029,.096,.072))
                m.rod('Iron',(x+s*.09,y,z),(x+s*.112,y,z),.023,8,.011)
            for z in (.883,1.107):
                m.box('Iron',(x+s*.072,y,z),(.064,.084,.026))
            m.ring('Iron',(x+s*.109,y,1.004),.042,.007,15,X)
    # Each kinked stalk grows from a specific point on the new heap.
    # Refuse a strand if either tip could cross the side or tail board.
    m.part='Awns'
    for i in range(572):
        x=pick(-1.43,1.43)
        y=pick(-.58,.58)
        hit,_,_,_=tree.ray_cast(V((x,y,1.57)),-Z,.47)
        if not hit or hit.z<1.17:continue
        theta=pick(-.73,.73)+pi*(i%2)
        along=V((cos(theta),sin(theta),0.))
        for j in range(1+i%4):
            start=hit-Z*pick(.015,.045)+V((pick(-.018,.018),pick(-.014,.014),0))
            tip=start+along*pick(.129,.387)+V((pick(-.022,.022),pick(-.039,.039),pick(.039,.109)))
            mid=start.lerp(tip,pick(.42,.62))+Z*pick(.016,.057)
            if abs(tip.x)>1.565 or abs(tip.y)>.799:continue
            key=['Straw','Ochre','Bamboo','Cream','Straw','Cream','Straw'][i%7]
            m.pipe(key,[start,mid,tip],[.0043,.0048,.0013],3)
            if j==2:
                m.rod(key,mid,mid.lerp(tip,.77)+V((.012,.016,.027)),.0041,3,.0018)
    loose=[m.v[k] for k in m.group['Awns']]
    assert all(abs(x)<1.59 and abs(y)<.814 and z>1.09 for x,y,z in loose)
    print('PROOF straw and awns',len(q),len(loose),np.max(np.abs(loose),0))
    return m
def author():
    for k in [False,True]:
        yield boat(k)
        yield cart(k)
        yield cart(k,True)
    yield spar()
    m=Kit('Wheel')
    wheel(m,0,0,0)
    yield m
    yield hay()
