"""Small shop implements, made for the handedness of each measured pitch.
All heights are metres above the stall origin. The apron spans 2.74 m.
"""
from bian_mesh import *
from bian_goods import lamp,oil,pitcher,weave,fruit
from wares import PITCHES

DECK=.8665
MAKERS={}
def pitch(owner):
    def register(f):
        assert owner not in MAKERS
        MAKERS[owner]=f
        return f
    return register

def slab(m,x,y,d,w,key='Bamboo',z=DECK):
    m.box(key,(x,y,z+.014),(d,w,.028))
    for s in (-1,1):
        m.box('Oak',(x,y+s*(w*.5-.024),z+.014),(d+.006,.021,.03))
    return z+.029

def tray(m,x,y,r,h=.078,z=DECK,key='Straw',ratio=1.):
    m.lathe(key,(x,y,z),[(0,r*.78),(.01,r*.8),(h-.008,r),(h,r*.991),
                         (h,r-.017),(.021,r*.753),(.019,.012)],14,ratio,False)
    m.pipe('Bamboo',[(x+r*cos(t),y+r*ratio*sin(t),z+h-.009)
                     for t in arc(0,tau,14)[:-1]],.009,5,closed=True)
    return z+.021

def bowl(m,x,y,r=.12,z=DECK,key='Celadon',soup=None):
    m.lathe(key,(x,y,z),[(r*h,r*w) for h,w in [(0,.4),(.118,.42),(.22,.54),(.433,.81),
             (.734,.98),(.8,1.),(.81,.94),(.68,.902),(.457,.76),(.243,.46),(.234,.06)]],14)
    m.post('DeepCeladon',x,y,z+r*.734,r*.037,r,14)
    if soup:m.post(soup,x,y,z+r*.613,.007,r*.883,14)
    return z+r*.641

def cups(m,x,y,n=4):
    for j in range(n):
        for i in [-1,1]:
            bowl(m,x+i*.103,y+j*.208,.089,key='Cloud' if j%2 else 'Celadon',
                 soup='Tea' if j%2 or i>0 else 'Ochre')

def lid(m,x,y,z,r,key='Timber'):
    m.lathe(key,(x,y,z),[(0,r),(.013,r+.006),(.024,.947*r),(.042,.104*r)],16)
    m.pipe('Oak',[(x+i*.065,y,z+h) for i,h in [(-1,.035),(-.79,.081),(.79,.081),(1,.035)]],.012)

def stockpot(m,x,y,soup='Tea'):
    # Counter rings carry a clay cauldron, with paired bronze loop handles.
    z=DECK
    m.post('Brick',x,y,z,.051,.235,14,.221)
    m.lathe('Iron',(x,y,z),[(.04,.19),(.166,.246),(.28,.233),(.316,.245),(.326,.244),
                            (.325,.224),(.288,.213),(.23,.209)],20)
    m.post(soup,x,y,z+.273,.022,.22,19)
    m.ring('Brass',(x,y,z+.299),.239,.009,16)
    for a in [-1,1]:
        m.ring('Iron',(x+a*.252,y,z+.205),.064,.014,10,Y)
    m.melon('Oak',(x+.055,y-.135,z+.297),.054,.051,.018,10)
    m.rod('Bamboo',(x+.063,y-.139,z+.297),(x-.239,y-.281,z+.49),.012,8,.017)
    return z+.296

def shears(m,x,y,z):
    for s in [-1,1]:
        m.ring('Iron',(x-.093,y+.032*s,z+.014),.032,.0075,11)
        m.pipe('Iron',[(x-.072,y+.031*s,z+.014),(x,y,z+.014+.004*s),
                     (x+.152,y-.024*s,z+.006)],[.009,.012,.0025],6)
    m.post('Brass',x,y,z,.031,.012,8)

def roll(m,x,y,z,key,r=.057,d=.555,core='Oak',ribbon=True):
    m.rod(core,(x-d*.54,y,z+r),(x+d*.54,y,z+r),r*.403,10)
    m.rod(key,(x-d*.5,y,z+r),(x+d*.5,y,z+r),r,12)
    if ribbon:
        for s in (-1,1):
            t=x+d*.367*s
            m.rod('Cream',(t-.009,y,z+r),(t+.009,y,z+r),r+.002,12)
    return z+2*r

def folded(m,x,y,d,w,colors,z=DECK):
    for j,key in enumerate(colors):
        h=.049+.011*cos(3*j)
        px=x+.021*sin(j*13)
        py=y-.009*cos(4*j)
        m.box(key,(px,py,z+h*.5),(d-.025,w,h),0.)
        m.rod(key,(px+.5*d-.012,py-.5*w,z+h*.5),(px+.5*d-.012,py+.5*w,z+h*.5),h*.512,9)
        for u in (-1,1):m.box('BambooWhite' if j%2 else 'Woad',
            (px,py+u*(w*.5-.043),z+h*.51),(d-.024,.011,h+.001))
        z+=h
    return z

def raised(m,x,y,d,w,h,key='Timber'):
    for i in (-1.,1.):
        for j in (-1.,1.):
            m.box(key,(x+i*d*.389,y+j*w*.419,DECK+h*.5-.01),(.046,.046,h-.02))
    m.box(key,(x,y,DECK+h-.014),(d,w,.028))
    m.box('Brass',(x+d*.5,y,DECK+h-.022),(.006,w,.007))
    return DECK+h
