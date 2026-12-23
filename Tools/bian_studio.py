"""Shared measured details. Vectors and yaw follow the walkable survey,
in metres. 'u' is the horizontal on the wall as seen by the visitor.
"""
from bian_mesh import *

def painting(m,material,ctr,u,v,width,height,from_x=0,to_x=1):
    # Image origin is bottom left in Blender (top left in exported glTF).
    # The Unreal survey's up cross right gives the outward normal.
    q=V(ctr)
    corners=[q-u*width*.5-v*height*.5,q-u*width*.5+v*height*.5,
             q+u*width*.5+v*height*.5,q+u*width*.5-v*height*.5]
    m.face(material,m.ids(corners),[(from_x,0),(from_x,1),(to_x,1),(to_x,0)])


def sheets(m,idx,surface,ns=1,nt=1,reverse=False):
    # UV packing uses a 4x4 array. A small bleed guard isolates BC7 mips.
    # Surface arguments count from the top left of the finished sheet.
    def uv(u,v):
        return ((idx%4+.006+(.988*(1-u if reverse else u)))*.25,
            1.-(idx//4+.005+.99*v)*.25)
    for j in range(nt):
        for i in range(ns):
            args=[(i/ns,(j+1)/nt),(i/ns,j/nt),((i+1)/ns,j/nt),((i+1)/ns,(j+1)/nt)]
            m.face('StudySheets',m.ids([surface(a,b) for a,b in args]),[uv(a,b) for a,b in args],True)

def textleaf(m,idx,o,u,v,w,h,reverse=False):
    sheets(m,idx,lambda a,b:V(o)+u*(a-.5)*w+v*(.5-b)*h,reverse=reverse)

def vase(m,p,k=.38,colour='Celadon',ear=False):
    q=V(p)
    m.lathe(colour,q,[(a*k,b*k) for a,b in [(0,.232),(.057,.232),(.099,.197),(.262,.318),
        (.521,.369),(.585,.358),(.688,.283),(.767,.178),(.894,.148),(.978,.178),
        (.993,.198),(1.,.18),(.991,.147),(.877,.121),(.77,.145),(.449,.18)]],20)
    m.ring('Brass',q+Z*.977*k,.182*k,.009*k,19)
    m.ring('Glaze',q+Z*.106*k,.209*k,.011*k,18)
    if ear:
        for i in (-1,1):
            m.ring('Brass',q+Y*.229*k*i+Z*.758*k,.114*k,.024*k,10,X)

def tassel(m,a,length,key='Vermilion',r=.025):
    q=V(a)
    m.rod('Brass',q,q-Z*length*.19,.51*r,5)
    q-=Z*.19*length
    m.melon('Jade',q,r,r,1.65*r,8,4)
    m.rod('Burnished',q-Z*.013,q-Z*.063,.891*r,7)
    m.rod(key,q-Z*.061,q-Z*.82*length,r*.761,9,r*1.98)
    for i in range(4):
        t=(X*cos(i*pi*.5)+Y*sin(i*pi*.5))*r
        m.rod('Brass',q+t*.8-Z*.062,q+t*2.12-Z*.809*length,.004,4)

def cup(m,p,k=.114,key='Hare',liquid='Tea',top=False):
    q=V(p)
    m.lathe(key,q,[(k*h,k*r) for h,r in [(0,.331),(.082,.352),(.133,.315),(.273,.58),
             (.453,.744),(.696,.923),(.915,1.),(.943,.959),(.762,.902),(.212,.356),(.17,.012)]],14)
    m.ring('Burnished',q+Z*.909*k,.994*k,.022*k,20)
    if liquid:m.melon(liquid,q+Z*.726*k,.914*k,.914*k,.026*k,16,3)
    if top:
        m.lathe('Glaze',q+Z*.938*k,[(.0,k*1.017),(.161*k,.651*k),(.181*k,.224*k),(.351*k,.228*k)],14)

def saucer(m,p,r,key='Celadon'):
    m.lathe(key,p,[(r*h,r*t) for h,t in [(0,.36),(.066,.39),(.072,.594),(.214,.95),(.239,1.),(.258,.964),
             (.217,.872),(.103,.647),(.085,.004)]],19)
    m.ring('Burnished',V(p)+Z*.243*r,r*.993,r*.0116,20)

def oil_tip(m,q,scale):
    """Upper third of a flame is free to bend. Local height and a unique
    pilot phase travel with the fixture, even when baked into a single mesh.
    """
    t=sin(34.877*q.x+11.277*q.y+3.451*q.z)
    phase=(.51+.473*t)
    h=scale*(.113+.021*cos(phase*18.2))
    r=scale*(.026+.0031*t)
    rings=[]
    for y,b in ((.0,.192),(.046,.539),(.112,.833),(.231,.998),(.387,.883),
                (.552,.657),(.72,.423),(.88,.212),(.96,.093),(1.,.019)):
        c=q+Z*y*h+(X*.012+Y*.005)*(t*scale*y*y)
        rings.append((y,m.ids([c+(X*cos(i*tau/14.)+Y*sin(i*tau/14.))*r*b for i in range(14)])))
    for (v,a),(w,b) in each(rings):
        for i in range(14):
            j=(i+1)%14
            m.face('OilTip',[a[i],a[j],b[j],b[i]],[(phase,1-v)]*2+[(phase,1-w)]*2,True)

def lamp(m,p,k=1.,stem=False):
    q=V(p)
    if stem:
        m.lathe('Brass',q,[(a*k,b*k) for a,b in [(0,.155),(.034,.16),(.092,.083),(.108,.048),(.273,.023),
            (.31,.061),(.337,.038),(.43,.021),(.511,.087),(.527,.146)]],14)
        q+=Z*.525*k
    cup(m,q,.121*k,'Brass','ReedOil')
    m.rod('Ink',q+Z*.088*k,q+Z*.142*k,.009,5)
    oil_tip(m,q+Z*.127*k,k)

def curtains(m,top,u,width,height,dye='Madder',frac=.241,header=True):
    """A gathered split curtain. Keep the central opening free all the way
    from the drawn-back knots to the floor. Gold edging follows each fold.
    """
    q=V(top)
    n=Z.cross(u)
    m.rod('Elm',q-u*(width*.5+.07),q+u*(width*.5+.07),.052,12)
    k=width*frac
    for hand in (-1,1):
        def point(a,t,out=0.):
            grip=(.337+.657*min(1.,abs(t-.604)*1.901))**.734
            bow=(.5+abs(t-.58))*.061*sin(33.*a+.651*t)
            raised=(1.-abs(1.-t*2.))*sin(t*pi)*.033*height
            offset=.048+(1.-grip)*k*.117
            return q+u*hand*(.5*width-offset-a*k*grip)-Z*(height*t+t*.06*cos(17.*a)+raised*a)+n*(out+bow+.108*sin(2*pi*t)*a)
        # One two-sided fall with the trim woven directly into it. Normalise
        # both coordinates so that t=.61 is the tie even on a 9 m curtain.
        a_count,t_count=44,31
        grid=[m.ids([point(i/a_count,j/t_count) for i in range(a_count+1)]) for j in range(t_count+1)]
        for j in range(t_count):
            for i in range(a_count):
                cells=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
                if hand<0:cells.reverse()
                m.face('Tied'+dye,[grid[r][c] for r,c in cells],
                       [(c/a_count,1.-r/t_count) for r,c in cells],True)
        for row in range(4):
            a=point(0,.605)+Z*(row-.5)*.023
            b=point(1,.623)+Z*(row-.5)*.021
            m.cord('Burnished',a+n*.083,b+n*.103,.03,.014,8)
            m.cord('Brass',a-n*.073,b-n*.087,.047,.011,8)
        tassel(m,point(.925,.61,.109),.386,'Ochre',.046)
        for x in range(6):
            m.ring('Brass',point(x*.179,0.),.075,.012,10,u)
    if header:
        for hand in (-1,1):
            def arch(x,t):
                return q+u*x*width*.5*hand+n*(.146+.053*sin(x*54.))-Z*(height*(.105*t+.113*sin(pi*x)**.856)+.063)
            for s in (-1,1):
                for low,hi,col,pad in [(0.,1.,dye,.002),(.835,.904,'Burnished',.009),(.971,1.03,'Brass',.009)]:
                    m.patch(col,[[arch(a,t)+n*pad*s for a in arc(0,1,52)] for t in [low,hi]],True,hand*s<0.)
            for i in range(4):tassel(m,arch(i*.247+.12,1.),.241,'Ochre')
        tassel(m,q+n*.16-Z*height*.105,.411,'Cinnabar',.047)
