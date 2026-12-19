"""Cypress-lacquer lamp racks, twisted cords and paired auspicious panels.
Lengths in metres. +X normal of the wall, Z up. The embroiders use an
outline of couching thread rather than a decal on the hanging silk.
"""
from bian_mesh import *
from gleam import COURT
RED='RedHide'; TOP='Vermilion'; TRIM='Burnished'; PEARL='HempPaper'; SHADOW='Charred'
def strand(m,root,length,dye,scale=1):
    m.rod(TRIM,root,root-.054*Z*scale,.012*scale,8,.043*scale)
    m.ring('GoldCord',root-.059*Z*scale,.039*scale,.005*scale,9)
    m.rod(dye,root-.053*Z*scale,root-Z*length,.041*scale,8,.028*scale)
    for j in range(5):
        q=.041*(cos(1.256*j)*X+sin(1.256*j)*Y)*scale
        m.rod(dye,root-.061*Z*scale+q,root-Z*length*(1.+.063*sin(j*45))+.6*q+.012*Y*scale,.0052*scale,4)
def paper(m,p,scale,tall,ivory=False):
    def at(h):return p+h*Z*scale
    rib='Brass' if ivory else 'Vermilion'
    light='Amber' if ivory else 'Lamp'
    R=.192 if tall else .255
    H=.297 if tall else .204
    path=[(-1,.646),(-.81,.898),(-.58,.985),(.58,.985),(.81,.898),(1,.646)] if tall else \
       [(sin(a),.58+.42*cos(a)**2) for a in arc(-1.56,1.56,12)]
    path=[(z*scale*H,r*scale*R) for z,r in path]
    m.lathe(light,p,path,24)
    for j in range(12 if tall else 16):
        a=tau*j/(12 if tall else 16)
        u=X*cos(a)+Y*sin(a)
        m.pipe(rib,[p+z*Z+r*u for z,r in path],scale*.0057,5)
    for d in (-1,1):
        m.lathe(SHADOW,at(d*H),[(z*scale,r*R*scale) for z,r in [(-.029,.65),(.026,.65)]],18)
        for v in (-1,1):
            m.ring(TRIM,at(d*H+v*.022),R*scale*.65,scale*.0058,20)
        m.ring(rib,at(d*H*.815),R*scale*(.896 if tall else .74),.009*scale,24)
    m.ring('Brass',at(H+.059),.044*scale,.009*scale,10,X)
    m.lathe(TRIM,at(-H-.028),[(-.071*scale,.021*scale),(-.053*scale,.073*scale),(-.03*scale,.119*scale),(0.,.08*scale)])
    strand(m,at(-H-.094),(.361 if tall else .289)*scale,TOP if ivory else RED,scale)
    # Paired cords and three red beads above the silk fringe.
    for d in (-1,1):
        root=at(-H)+X*d*R*.571*scale
        m.pipe(TRIM,[root,at(-H-.212)+X*d*.072*scale,at(-H-.234)],.005*scale,5)
        m.melon('Cinnabar',at(-H-.212)+X*d*.072*scale,.021*scale,.021*scale,.029*scale,7,4)
def rope(m,a,b,dip,count,seed=1):
    side=(b-a).normalized()
    cross=Z.cross(side)
    def pin(t):return mid(a,b,t)-Z*(dip*4*t*(1-t))
    m.cord('Straw',a,b,dip,.012,30)
    m.cord(SHADOW,a+Z*.096,b+Z*.096,dip*.686,.013,30)
    for j in range(count):
        t=(j+.654)/(count+.308)
        top=pin(t)
        scale=(1.+.092*cos(12*t))*(.894 if j%2 else 1.)
        h=(.73 if (j+seed)%2==0 else .45)+.076*cos(24*t)
        m.rod(SHADOW,top,top-Z*h,.008,7)
        m.melon(RED,top,.034,.032,.043)
        paper(m,top-Z*h,scale,(j+seed)%2==0,j%3==1)
        if j==0:continue
        u=(j+.154)/(count+.308)
        o=pin(u)
        # Two swallowtail streamers between the globes, with a soft kick.
        for d in (-1,1):
            run=[]
            for x in arc(0,1,10):
                v=o+side*(d*(.042+x*.142))-.77*x*Z+cross*(x*.156+.052*sin(x*8))
                width=.049-.021*x
                run.append([v+side*i*width+Z*(.064 if i==0 and x>.99 else 0.) for i in (-1,0,1)])
            for face in (True,False):m.patch('DeepCeladon' if d<0 else 'RoseBrocade',run,True,face)
        m.cord('GoldCord',pin(u-.072),pin(u+.072),.29,.006,12)
def pole():
    m=Kit('LustrePole')
    m.part='Bronze foot'
    m.lathe('Stone',(0,0,0),[(0,.151),(.057,.151),(.084,.146),(.126,.116),(.241,.103),(.286,.122),(.308,.092)],10)
    m.rod('Bamboo',Z*.28,Z*4.621,.065,10,.047)
    for j,z in enumerate((.334,.914,1.446,1.972,2.574,3.082,3.631,4.129,4.44)):
        m.rod(TOP,Z*z,Z*(z+.061),.072-.0018*j,10)
        for d in (.0,.059):m.ring(TRIM,Z*(z+d),.072-.0018*j,.0037,12)
    m.melon(TRIM,Z*4.613,.086,.086,.092,13,7)
    m.lathe(TOP,Z*4.66,[(-.01,.071),(.05,.057),(.186,.004)],11)
    return m
def crossing():
    m=Kit('SilkCrossing')
    pts=[V((x-COURT[0][0],y-COURT[0][1],0.)) for x,y in COURT]
    rope(m,pts[0],pts[1],.462,9)
    rope(m,pts[2],pts[1],.341,6,2)
    return m
def bridge():
    m=Kit('TasselBridge')
    for d in (-1,1):
        a=d*3.607*X
        m.box('Timber',a,(.17,.217,.89))
        m.rod(TOP,a,a-X*d*.366,.059,9)
        m.rod('Oak',a-Z*.34,a-X*d*.32,.041,8)
        m.melon(TRIM,a-X*d*.378,.09,.063,.067)
    rope(m,-3.358*X,3.358*X,.723,7)
    return m

def hanging(moon=False):
    m=Kit('LionEmbroidery' if moon else 'ButterflySilk')
    m.part='Brackets'
    w=.763
    for d in (-1,1):
        a=Y*d*.707
        m.box('Timber',a,(.161,.134,.436))
        m.rod(SHADOW,a-Z*.173,a+X*.207+Z*.09,.041,8)
        m.rod('Vermilion',a+Z*.09,a+X*.264+Z*.052,.052,8)
    pivot=X*.224+Z*.053
    m.rod('Vermilion',pivot-Y*.934,pivot+Y*.934,.032,10)
    for d in (-1,1):m.melon(TRIM,pivot+Y*.936*d,.057,.071,.057,12,6)
    front=RED if moon else 'DeepCeladon'
    accent='DyedHide' if moon else 'Cinnabar'
    def f(y,z,v=0.):
        k=min(1.,max(0.,z/2.683))
        r=sin(y*11.+z*.36-1)*.027+cos(y*7-z*1.17)*.016+cos(y*4.+z*1.89)*.036
        return pivot+Y*y-Z*(z+.272*k**7*(1.-abs(y)/w))+X*(r*min(1.,k*11.)+v)
    def field(key,y0,y1,z0,z1,v):
        p=[[f(y,z,v) for y in arc(y0,y1,24)] for z in arc(z0,z1,27)]
        m.patch(key,p,True)
    m.part='Brocade'
    field(front,-w,w,0.,2.61,0.)
    def line(key,p,r=.008,v=.013):
        m.pipe(key,[f(y,z,v) for y,z in p],r,5)
    def oval(key,y,z,R,r,wire):
        line(key,[(y+R*cos(a),z+r*sin(a)) for a in arc(0,tau,38)],wire)
    for d in (-1,1):
        for k in (.024,.086):
            line(TRIM,[(d*(w-k),z) for z in arc(.02,2.61,32)],.0094)
        for k in range(7):
            p=2.605
            y=d*w*(k+.5)/7.
            strand(m,f(y,p),.147+.054*abs(y),front if k%2 else TRIM,.42)
        for j in range(4):
            run=[(d*(.545-.08*cos(a)),.283+.592*j+.048*sin(a)) for a in arc(0,tau,12)]
            line('GoldCord',run,.006)
        # A stepped hook at each corner, a cord hem below.
        for k in (0.,1.):
            s=1.-2*k
            line(TRIM,[(u*d,2.58*k+z*s) for u,z in [(.652,.52),(.652,.067),(.248,.067),(.248,.174),(.496,.174),(.496,.375),(.386,.375),(.386,.289)]],.013)
    for z in (.037,2.534,2.592):line(TRIM,[(y,z) for y in arc(-w,w,32)],.009)
    m.part='Cloud wheel'
    for k in range(3):
        R=.571-.037*k
        oval(TRIM,0,1.332,R,R,.014 if k!=1 else .004)
    if moon:
        # Double spiral crest. Three cloud scrolls unfurl round the pearl.
        for j in range(3):
            a0=tau*j/3
            Y0=.265*cos(a0);Z0=.265*sin(a0)
            for d in (0,1):
                p=[]
                for u in arc(.036,1,22):
                    t=a0+u*6.32-d*.172
                    r=.201*u
                    p.append((Y0+r*cos(t),1.332+Z0+r*sin(t)))
                line(TRIM if not d else 'GoldCord',p,.016 if not d else .008)
        oval('GoldCord',0.,1.332,.117,.117,.02)
        oval('HempPaper',0.,1.332,.046,.046,.034)
    else:
        for j in range(9):
            a=tau*j/9
            outline=[]
            for t in arc(0,tau,19):
                h=.283+.186*cos(t)
                b=.098*sin(t)
                outline.append((h*cos(a)-b*sin(a),1.332+h*sin(a)+b*cos(a)))
            line('Burnished',outline,.011)
        oval('GoldCord',0,1.332,.106,.106,.019)
    for up in (-1,1):
        z0=1.332+up*.876
        for j in range(2):
            line(TRIM,[(.46*sin(t),z0+(.12+.045*j)*sin(t*2+.6)) for t in arc(0,tau,57)],.008)
        oval('GoldCord',0,z0,.068,.067,.011)
    return m

def author():return pole(),crossing(),bridge(),hanging(),hanging(True)
