"""Short pieces for the timber wharves, market lofts, parapets and low LOD skyline."""
from bian_mesh import *
from bian_goods import lamp,crate,pitcher,weave,bundle,fruit,oil
def yard():
    m=Kit('FarGable')
    # 8 m wide by 8 m deep. Keep a joined roof silhouette from the watchtower.
    m.box('Lime',(0,0,1.896),(8,7.96,3.806))
    for side in [-1,1]:
        m.box('Charred',(0,side*3.889,3.63),(8.732,.3,.46))
        m.box('Timber',(side*4.069,0,3.425),(.26,8.04,.29))
        m.box('Brick',(side*3.976,0,.45),(.161,7.947,.876))
        for y in [-3.89,-1.32,1.32,3.89]:m.box('Timber',(side*3.96,y,1.79),(.213,.201,3.58))
        for y in [-2.61,0,2.61]:
            m.box('Charred',(side*4.013,y,2.026),(.109,1.644,1.408))
            for k in [1.574,2.477]:m.box('Timber',(side*4.108,y,k),(.181,1.774,.109))
        def rim(t,f):
            return V((side*4.88*(1-t),f*4.18,3.83+.67*t+1.09*t*t+.243*(1-t)*f**8))
        pts=[[rim(t,f) for f in arc(-1,1,6)] for t in arc(0,1,4)]
        m.patch('Tile',pts,True,side<0)
        m.box('Timber',(side*4.79,0,3.75),(.229,8.42,.159))
        for s in [-1,1]:
            edge=[row[0 if s==-1 else -1] for row in pts]
            m.pipe('Glaze',edge,.129,5)
            for a,b in each(edge):
                plane=[a,b,V((b.x,b.y,3.613)),V((a.x,a.y,3.613))]
                m.face('Lime',m.ids(plane if side*s<0 else plane[::-1]))
        m.rod('Tile',(0,4.07*side,5.635),(0,4.32*side,5.931),.171,6,.092)
    m.box('Glaze',(0,0,5.615),(.43,8.437,.251))
    return m
def pile():
    m=Kit('Pier')
    m.post('Charred',0,0,-2.24,2.941,.172,10,.138)
    m.post('Oak',0,0,.627,.161,.157,10)
    for h in [.16,.32,.583,-.46]:m.post('Iron',0,0,h,.051,.166,10)
    for j in range(5):m.ring('Straw',(0,0,.19+j*.023),.161+j*.005,.016)
    return m
def band():
    m=Kit('WharfLip')
    m.box('Oak',(0,0,-.091),(.201,3.116,.18))
    for j in [-1,0,1]:
        m.box('Timber',(.01,j*1.106,-.227),(.233,.166,.44))
        m.box('Charred',(.03,j*1.106,-.196),(.291,.173,.067))
        m.rod('Iron',(-.132,j*1.106,-.076),(.171,j*1.106,-.076),.027,6)
    m.box('Charred',(0,0,-.312),(.217,3.146,.122))
    return m
def gallery():
    m=Kit('DryingLoft')
    for j in range(13):
        m.box('Deck',(0,(j-6)*.237,3.212),(5.875,.234,.16))
    for y in [-1.403,-.17,1.403]:
        m.box('Timber',(0,y,3.068),(6,.211,.234))
    for s in [-1,1]:
        x=s*2.525
        m.box('Timber',(x,0,2.986),(.21,3.18,.2))
        m.beam('Timber',(x,-1.28,1.886),(x,.09,2.989),.15,.142)
        m.post('Timber',x,-1.19,0,3.092,.076,9)
        m.box('Charred',(s*2.892,0,3.118),(.124,3.09,.162))
        for z in [.144,.313,2.652]:m.post('Iron',x,-1.19,z,.037,.095,8)
    m.box('Oak',(0,1.536,3.127),(5.911,.138,.241))
    for j in range(9):
        m.rod('Iron',((j-4)*.645,1.567,3.119),((j-4)*.645,1.621,3.119),.034,6,.019)
    for j in [-1,1]:
        lamp(m,2.185*j,1.297,2.386,.747,'Lamp',False,.373)
        for i in range(7):
            x=j*(.1+i*.223)
            m.post('Bamboo',x,1.418,2.431,.556,.023,5)
            m.post('Cinnabar' if i%4==1 else 'Ochre',x,1.427,2.548,.18,.029,6)
    return m
def hurdle():
    m=Kit('Stack')
    for i in [-1,1]:crate(m,0,.751*i,0,1.748,1.472,1.066,'Oak')
    for i in [-1,1]:m.box('Oak',(0,i*1.445,1.035),(1.734,.067,.063))
    m.box('Charred',(0,0,1.051),(1.723,.057,.046))
    return m
def outlook():
    m=Kit('Lookout')
    for j in range(9):
        m.box('Deck',(0,(j-4)*.262,-.074),(5.899,.256,.148))
    for j in [-1,1]:
        m.box('Timber',(.06,.891*j,-.276),(5.889,.27,.365))
        m.beam('Timber',(-2.047,j*.89,-.381),(2.675,j*.89,-3.153),.277,.253)
        for x in [-2.246,-.089,1.831]:
            m.box('Oak',(x,0,-.247),(.179,2.503,.264))
            m.box('Iron',(x,1.226*j,-.233),(.196,.133,.309))
        for y in [-.12,.12]:
            m.rod('Brass',(-2.731,y+.877*j,-.11),(-2.731,y+.877*j,.031),.048)
    for i in range(9):
        a=i*tau/9
        anchor=V((-1.934,0,.013))
        p=anchor+V((cos(a),sin(a),0))*.431
        m.rod('Ochre',anchor+V((cos(a),sin(a),0))*.126,p,.011,5)
    m.ring('Brass',(-1.934,0,.009),.46,.016,24)
    return m
def standard():
    m=Kit('Tether')
    m.post('Stone',0,0,-.04,.323,.162,8,.138)
    m.post('Oak',0,0,.20,4.902,.061,10,.049)
    m.post('Timber',0,0,5.052,.141,.076,8,.052)
    for h in [.34,.418,1.761,3.849,4.88]:
        m.post('Iron',0,0,h,.044,.069,8)
    for i in range(7):
        m.ring('Straw',(0,0,4.914+i*.024),.061,.014,10)
    m.post('Brass',0,0,5.187,.074,.047,8,.021)
    return m
def festoon():
    from bian_drapery import curtain,DYES
    m=Kit('FestivalLine')
    def run(t):return V((.183*sin(t*7),5.6*t,.916*t*t))
    path=[run(t) for t in arc(-1,1,32)]
    m.pipe('Straw',path,.022,6)
    for j in range(9):
        f=(j-4)/5
        center=run(f)
        if j%2==0:
            k=.758 if j%4==0 else .626
            lamp(m,center.x,center.y,center.z-.441,k,'Lamp' if j%4 else 'Amber',True,.452/k-.38)
            m.ring('Timber',center,.044,.009,9,Y)
        else:
            for s in [-1,1]:
                p=run(f+.041*s)
                dye=DYES[(j+int(s>0))%3]
                curtain(m,dye,p,.142,.574+.083*s,.004,.028,0,False,6,.134,.046*f)
                m.ring('Straw',p,.031,.011,7,Y)
    return m
def gutter():
    m=Kit('Kerb')
    for j in range(12):
        y=(j-5.5)*.70
        m.box('Grey' if j%4==0 else 'Stone',(0,y,.018),(.288,.693,.073))
        if j%4==0:
            for k in [-1,1]:m.box('Iron',(0,y+.157*k,.055),(.223,.059,.012))
    m.box('Charred',(.165,0,-.016),(.047,8.4,.041))
    return m
def coping():
    m=Kit('Coping')
    for j in range(15):
        y=(j-7)*.188
        for s in [-1,1]:
            a=(0,y,.195);b=(s*.543,y,-.043)
            m.rod('Tile',a,b,.098,7,.1)
            if j%2:m.rod('Glaze',(s*.483,y,-.016),b,.119,7)
    m.box('Brick',(0,0,-.044),(.834,2.827,.131))
    m.box('Glaze',(0,0,.249),(.163,2.819,.109))
    return m
def author():
    yield yard();yield pile();yield band()
    yield gallery();yield hurdle();yield outlook()
    yield festoon();yield gutter();yield coping();yield standard()
