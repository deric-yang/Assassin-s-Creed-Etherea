"""Courtyard houses with a shared wall envelope. Authored for a 30–200 metre view.
Each eave uses its own draining plane. Long timber galleries, clerestories and
lean-to roofs vary the silhouette without changing the lane collision footprint.
"""
from bian_mesh import *
def plane(m,x,y,z,d,w,h,lift,hip=0.,pitch=0.,ridge='Glaze',rib=0,wall='Timber'):
    # d and w span to the eave. Slopes rise from the drip at u=0.
    a=d/2;b=w/2
    def p(s,u,t,offset=0):
        return V((x+s*a*(1.-u),y+t*(b-hip*u),z+h*(.36*u+.64*u*u)+lift*t**8*(1.-.622*u)+offset+pitch*t))
    for s in (-1,1):
        layers=[[p(s,u,t) for t in arc(-1.,1.,8)] for u in arc(0.,1.,5)]
        m.patch('Tile',layers,True,s<0)
        m.pipe('Timber',[v-Z*.086 for v in layers[0]],.133,5)
        if rib:
            for t in arc(-.97,.97,rib):
                m.pipe(ridge,[p(s,u,t,.006) for u in arc(0,1,4)],.051,4)
        for t in (-1,1):
            end=[p(s,u,t) for u in arc(0,1,5)]
            m.pipe(ridge,end,.106,5)
            if hip==0.:
                low=[V((pt.x,pt.y,z-.148)) for pt in end]
                m.patch(wall,[low,end],False,s*t<0)
            else:
                top=end[-1].copy();lo=p(s,0,t);mid=V((x,y+t*b,z-.027+pitch*t))
                row=[]
                for u,pt in zip(arc(0,1,5),end):
                    toe=mid.lerp(top,u)
                    toe.z-=u*(1.-u)*.624*h
                    if u<1:row.append([toe,pt])
                m.patch('Tile',row,True,s*t>0)
                m.face('Tile',m.ids([row[-1][0],row[-1][1],top] if s*t<0 else [top,row[-1][1],row[-1][0]]))
                m.pipe('Timber',[mid-Z*.059,lo-Z*.059],.126,5)
                m.box(wall,(x,y+t*(b-hip-.102),z+.271),(a*1.626,.166,.768))
    m.pipe(ridge,[p(1,1,u,.052) for u in arc(-1.,1.,10)],.161,6)
    for t in (-1,1):
        end=p(1,1,t)
        m.rod(ridge,end,end+V((0,t*.224,.35)),.173,6,.111)
def lower(m,finish='Haze',z=3.739,shade=False,n=3,trim='Timber',glow=-1):
    m.part='Ground floor'
    m.box(finish,(0,0,z/2-.07),(7.963,7.94,z+.126))
    m.box('Brick',(0,0,.382),(8.093,8.024,.864))
    for s in (-1,1):
        m.box(trim,(s*4.086,0,z-.291),(.207,8.11,.343))
        m.box(trim,(0,s*3.965,z-.34),(7.978,.181,.28))
        for i in arc(-3.864,3.864,n):
            m.box(trim,(s*4.011,i,z/2),(.219,.155,z+.025))
        for j in range(n):
            u=7.728/n
            t=(j+.5)*u-3.864
            if j==n//2 and s>0:
                m.box('Charred',(4.046,t,1.297),(.172,u*.788,2.676))
                for off in [-.331,0,.331]:m.box(trim,(4.153,t+u*off,1.275),(.081,.102,2.607))
                m.box(trim,(4.146,t,2.587),(.144,u*.819,.129))
                continue
            m.box('Paper' if j==glow and s>0 else 'Charred',(s*4.041,t,z*.544),(.154,u*.715,z*.361))
            m.box(trim,(s*4.142,t,z*.336),(.205,u*.782,.13))
            for off in (-.223,0,.223):m.box(trim,(s*4.128,t+u*off,z*.539),(.076,.072,z*.401))
        for j in (-1,1):
            m.box(trim,(j*2.486,s*3.976,z/2),(.145,.121,z))
        if shade:
            m.part='Window hoods'
            pts=[[V((s*(4.+k*.798),u,2.926-.37*k+.05*u*u/16)) for u in [-3.992,3.992]] for k in [0.,1.]]
            m.patch('Tile',pts,False,s>0)
            m.box(trim,(s*4.759,0,2.477),(.091,8.02,.151))
            for t in arc(-3.778,3.778,3):m.rod(trim,(s*4,t,2.147),(s*4.631,t,2.53),.087,4)

def loft(m,z,d,w,h,n,kind='Vermilion',rear=False,light=False):
    m.part='Gallery floor'
    m.box('Charred',(0,0,z),(2*d+.694,2*w+.47,.296))
    m.box('Timber',(0,0,z+h/2),(2*d-1.467,2*w-1.448,h+.02))
    for s in (-1,1):
        m.box('Charred',(0,s*w,z+h-.18),(2*d+.39,.204,.295))
        m.box('Charred',(s*d,0,z+h-.176),(.266,2*w+.631,.322))
        m.box(kind,(s*(d+.143),0,z+1.077),(.119,2*w+.322,.106))
        m.box(kind,(0,s*(w+.092),z+1.077),(2*d+.311,.122,.105))
        for y in arc(-w,w,n):
            m.box(kind,(s*d,y,z+h/2),(.149,.147,h))
            m.box('Charred',(s*d,y,z+h-.324),(.764,.463,.151))
        for x in arc(-.83*d,.83*d,n-1):m.box(kind,(x,s*w,z+h/2),(.153,.141,h))
        for y in arc(-w,w,n*4):m.box('Timber',(s*(d+.116),y,z+.59),(.06,.062,.938))
        for i,y in enumerate(arc(-w,w,n)[:-1]):
            if rear and s==-1:continue
            y+=w/n
            k='Paper' if light and s==1 and i==n-2 else 'Charred'
            m.box(k,(s*(d-.702),y,z+.558*h),(.13,1.486*w/n,h*.637))
            for j in (-1.,0.,1.):
                m.box('Timber',(s*(d-.626),y+j*.434*w/n,z+.559*h),(.062,.087,h*.741))
def small():
    m=Kit('Brewery')
    lower(m,'Timber',3.68,True,trim='Charred',glow=2)
    m.part='Gabled workshop'
    plane(m,0,0,3.618,9.45,8.263,1.48,.207,wall='Charred',rib=17)
    # A dark vented curb and a ceramic flue break up the long ridge line.
    m.box('Charred',(0,-1.333,5.014),(1.824,3.424,.993))
    for i in arc(-2.882,.201,4):m.box('Timber',(0,i,5.259),(2.05,.144,.754))
    plane(m,0,-1.347,5.542,2.691,3.991,.618,.082)
    m.box('Brick',(-1.713,2.156,4.884),(.548,.541,2.444))
    m.box('Tile',(-1.713,2.156,6.016),(.709,.731,.18))
    return m
def flank():
    m=Kit('Weavers')
    lower(m,'Haze',3.729,False,n=4)
    m.part='Eaves'
    plane(m,0,0,3.685,9.598,8.44,2.194,.332,1.882,rib=13)
    return m
def screens():
    m=Kit('ScreenCourt')
    lower(m,'Timber',3.677,False,n=3,trim='Charred')
    m.part='Gallery awning'
    plane(m,0,0,3.477,9.493,8.497,1.666,.183,1.477)
    loft(m,4.159,3.131,3.477,2.456,3,kind='Timber',light=True)
    m.part='Upper roof'
    plane(m,0,0,6.658,8.729,8.269,1.894,.377,wall='Haze',rib=16)
    return m
def rainhall():
    m=Kit('GuildCourt')
    lower(m,'Brick',3.781,True,trim='Charred')
    m.part='Tiled eaves'
    plane(m,0,0,3.619,9.176,8.554,1.342,.22,1.273)
    loft(m,4.066,3.474,3.473,2.813,4,light=True)
    m.part='Upper roof'
    plane(m,0,0,6.893,9.457,8.436,2.017,.434,2.063,rib=21)
    return m
def grain():
    m=Kit('StoreCourt')
    lower(m,'Haze',3.752,False,n=4,trim='Charred')
    m.part='Two ridges'
    m.box('Timber',(-1.914,0,4.073),(3.29,7.882,1.207))
    plane(m,-1.916,0,4.566,5.333,8.313,1.017,.096,wall='Charred')
    plane(m,2.081,0,3.757,5.263,8.201,1.22,.088,wall='Timber')
    return m
def author():
    return [f() for f in (small,flank,screens,rainhall,grain)]
