"""The four inner faces of the gate. Unit metres, in the survey frame.
The source sheet remains intact. Quarter UVs leave room for the mip filter.
"""
from bian_fixtures import *


def soffit(m,origin,u,number):
    m.part='Four rooms of the sky'
    q=V(origin)
    n=Z.cross(u)
    def p(a,b,t=0.):return q+u*a+Z*b+n*t
    left=.005+.5*(number%2)
    bottom=.512-.5*(number//2)
    corners=[p(-2.166,-1.102),p(-2.166,1.102),p(2.166,1.102),p(2.166,-1.102)]
    m.face('CloudQuarters',m.ids(corners),[(left,bottom),(left,bottom+.477),
                                           (left+.49,bottom+.477),(left+.49,bottom)])
    for s in (-1.,1.):
        for key,deep,extra,w in [('OldLacquer',.009,.058,.132),('Burnished',.049,.007,.021),
                                 ('Jade',.038,.071,.052),('Brass',.044,.113,.012)]:
            b=(1.102+extra)*s
            m.beam(key,p(-2.257,b,deep),p(2.257,b,deep),.036,w)
            a=(2.166+extra)*s
            m.beam(key,p(a,-1.19,deep),p(a,1.19,deep),w,.036,n)
        for y in (-1.,1.):
            a,b=2.231*s,1.169*y
            m.melon('Burnished',p(a,b,.068),.037,.037,.037,10,5)
            for i in range(1,5):
                m.melon('Brass',p(a-.175*i*s,b,.064),.016,.016,.016,6,3)
        # A wooden pendant hangs from the top of each jamb. The lowest
        # yarn is more than three metres above the passage.
        a=s*2.324
        m.beam('OldLacquer',p(a,1.221,.024),p(a,1.221,.306),.123,.094)
        m.rod('Brass',p(a,1.216,.284),p(a,-.361,.284),.017,7)
        for i in range(5):
            v=1.096-.119*i
            m.melon(('Brass','Glaze')[i%2],p(a,v,.284),.052,.052,.047,8,4)
        m.ring('Burnished',p(a,-.457,.284),.144,.017,12,n)
        m.melon('Jade',p(a,-.457,.284),.083,.083,.099,12,6)
        for j in (-1.,0.,1.):
            h=-.645+.053*abs(j)
            b=a+.111*j
            m.rod('Brass',p(b,h,.284),p(b+.004*j,-.453,.284),.009,6)
            tassel(m,p(b,h,.284),.888 if j==0 else .645,'Madder' if j else 'Burnished',.039)
    # Three gathers, fully pleated along the bias with a woven double edge.
    # The beam above carries all four loops.
    m.part='Under the musicians'
    count=3
    a0=-2.239
    w=-a0*2/count
    for i in range(count):
        a=a0+i*w
        dip=.264 if i==1 else .351
        def swag(t,z):
            k=4.*t*(1.-t)
            r=.135+.061*sin(5*pi*z+.73*t)*k+.016*cos(9*pi*t-1.67*z)
            return p(a+t*w,-1.346-k*dip-z*(.105+.168*k),r+.034*z)
        for lo,hi,colour in [(0.,.13,'Brass'),(.13,.769,('Woad','Madder','Jade','OldLacquer')[number]),
                             (.769,.855,'Burnished'),(.855,.939,'Vermilion'),(.939,1.,'Brass')]:
            surface=[[swag(t,z) for z in arc(lo,hi,max(1,int((hi-lo)*14)))] for t in arc(0.,1.,26)]
            # front = down cross right reversed
            for reverse in (False,True):m.patch(colour,surface,True,reverse)
    for i in range(count+1):
        z=p(a0+i*w,-1.363,.197)
        m.rod('Brass',z-n*.16,z+n*.066,.08,12)
        m.ring('Burnished',z+n*.061,.092,.017,12,n)
        m.melon('Jade',z+n*.076,.046,.046,.046,8,4)
        tassel(m,z+n*.068,.399,'Ochre',.028)


def flower_tile(m,c,r,count,phase):
    """Cut stone, flush with the old paving. No Z layering at a seam."""
    def p(x,y,angle):
        return c+X*(x*cos(angle)-y*sin(angle))*r+Y*(x*sin(angle)+y*cos(angle))*r
    for i in range(count):
        a=phase+i*tau/count
        # An elongated leaf encloses a smaller lozenge. The stone visible
        # in its centre and between petals is the original tiled surface.
        v=pi/count
        def petal(length,w,b):
            return [p(.53+(x-.53)*length,v*y*w,b) for x,y in ((.188,0.),(.464,-.319),(.693,-.346),
                    (.875,0.),(.693,.346),(.464,.319))]
        outer=petal(1.,1.,a)
        inner=petal(.817,.612,a)
        for j in range(6):
            k=(j+1)%6
            m.face('Glaze' if (i+count//2)%2 else 'Stone',m.ids([outer[j],outer[k],inner[k],inner[j]]))
        for end,key in [(.918,'Glaze'),(.997,'Haze')]:
            for j in range(5):
                t=a+v*(j/2.-1.)
                h=t+v*.5
                m.face(key,m.ids([p(end-.037,0,t),p(end,0,t),p(end,0,h),p(end-.037,0,h)]))
        m.face('Brass',m.ids([p(.09,0.,a),p(.112,0.,a),p(.112,0.,a+2.*v),p(.09,0.,a+2.*v)]))
        m.face('Grey',m.ids([p(.216,0.,a+v),p(.45,-.053,a+v),p(.659,0.,a+v),p(.45,.053,a+v)]))


def crossing(m):
    m.part='Stone lotuses'
    q=V((-116.,-50.,3.036))
    flower_tile(m,q,1.615,12,0.)
    for d in (X,-X,Y,-Y):
        f=Z.cross(d)
        k=4 if d.x else 3
        for i in range(k):
            flower_tile(m,q+d*(2.463+1.349*i),.512,8,.19635*(i%2))
        for s in (-1.,1.):
            for reach,width,key in [(.861,.062,'Glaze'),(.964,.024,'Haze')]:
                a=q+d*1.63+f*reach*s
                b=q+d*(1.65+k*1.349)+f*reach*s
                m.face(key,m.ids([a,b,b+f*width,a+f*width]))


def quarters(m):
    for i,(x,y,u) in enumerate([(-128.5,-50.,-Y),(-103.5,-50.,Y),(-116.,-43.2,-X),(-116.,-56.8,X)]):
        soffit(m,V((x,y,8.959))+Z.cross(u)*.212,u,i)
    crossing(m)

def altar_lace(m,at,w,h):
    """Thread follows the same pleats as the silk below it."""
    def line(key,xy,size=.0075,t=.016):
        p=[at(x,d,t) for x,d in xy]
        m.pipe(key,p,size,5,Y)
    m.part='Seven pools'
    pitch=.72*w/7.
    for j in range(-3,4):
        center=j*pitch
        for sign in (-1.,1.):
            # Leaves unroll from the star in alternating directions.
            a=center+sign*pitch*.5
            seq=arc(0.,pi,15)
            for d in (-1.,1.):
                xys=[(center+sign*pitch*(.315+.181*t/pi),.388+d*.043*sin(t)+.041*cos(t)) for t in seq]
                line('Brass',xys,.007)
            m.melon('Celadon',at(a,.35,.021),.031,.024,.031,7,4)
        r=.193+.018*(1-abs(j)%2)
        for i in range(8):
            a=tau*(i+.5*(j%2))/8
            xy=[(center+r*(cos(a)*x-sin(a)*y),.389+r*(sin(a)*x+cos(a)*y))
                for x,y in ((.18,0),(.495,.157),(.813,.166),(1.,0.),(.813,-.166),(.495,-.157),(.18,0.))]
            line('Burnished' if i%2 else 'Brass',xy)
        for scale,key in [(1.087,'Brass'),(.206,'Burnished')]:
            line(key,[(center+r*scale*cos(a),.389+r*scale*sin(a)) for a in arc(0,tau,24)],.006)
        m.melon('Jade',at(center,.389,.026),.032,.021,.032,9,4)
        for sign in (-1.,1.):
            mol=center+pitch*sign*.354
            tassel(m,at(mol,h-.028,.022),.171,'Madder',.012)
