"""Square ties, four oblique beams and open octagonal coffers.
Author the sculpted bays in metres. The three loose centre bosses in the
nave are made by RiverListening.cpp so the pocket relief uses the same die.
"""
from bian_mesh import *
from bian_fixtures import glyph

def ray(a):
    return X*cos(a)+Y*sin(a)

def petal(m,p,u,rise,width,high,dye,jewel=True):
    # One pressed and gilt lotus petal, cut on the bias and curled at the tip.
    v=Z.cross(u.normalized())
    def pt(t,b):
        w=(.077+.923*sin(pi*t)**.654)*width
        return p+u*t+v*w*b-Z*(rise*sin(pi*t*.5)+high*(1.-b*b)*sin(pi*t)**.52)
    xy=[[pt(t,b) for t in arc(0.,1.,6)] for b in (-1.,-.56,0.,.56,1.)]
    m.patch(dye,xy,True,True)
    # A raised fillet caps each exposed edge, the back is hidden by the timber.
    m.pipe('Burnished',xy[0]+xy[-1][::-1],.0104 if width>.16 else .0065,4,Z,True)
    if jewel:
        m.pipe('Brass',[pt(t,0.)-Z*.005 for t in arc(.069,.82,5)],.012,5)
        m.melon('Burnished',pt(.83,0.)-Z*.002,.034,.034,.017,8,3)

def rails(m,o,r,h,w,n,key,a=0.,lip=.029):
    for i in range(n):
        u=ray(tau*i/n+a);v=u.cross(Z)
        d=sin(pi/n)/cos(pi/n)*r
        c=o+r*u
        m.beam(key,c-v*(d+.019),c+v*(d+.019),w,h)
        if lip:m.beam('Brass',c-v*d-Z*h*.5,c+v*d-Z*h*.5,lip,.0235)

def cloud(m,p,u,v,k,dye):
    # Two short wings rise steeply from a central block, then flatten.
    m.box('Jade',p,(.201*k,.21*k,.212*k))
    for s in (-1.,1.):
        a=p+v*s*k*.058
        c=p+v*s*k*.268+Z*.127*k
        d=c+v*s*k*.177
        m.beam(dye,a,c,.121*k,.143*k)
        m.beam(dye,c-v*s*.023,d,.127*k,.129*k)
        m.beam('Burnished',a-u*.063*k,c-u*.063*k,.018*k,.023*k)
        m.beam('Brass',c-u*.066*k,d-u*.066*k,.014*k,.023*k)
        m.beam('Vermilion',d-u*.114*k+Z*.089*k,d+u*.11*k+Z*.089*k,.136*k,.084*k)
    m.beam('Brass',p-u*.103*k,p-u*.119*k,.129*k,.072*k)

def knot(m,p,u,v,r):
    # Cropped flower in the four corner panels between the square and octagon.
    for j in range(8):
        b=ray(pi*j/4.)
        c=p+b*.36*r
        a=p+b*.73*r
        m.beam('Jade' if j%2 else 'Madder',c,a,.241*r,.058)
        m.melon('Brass',a,.108*r,.108*r,.054,7,3)
    m.ring('Burnished',p-Z*.012,.247*r,.018,16)
    m.melon('Burnished',p,.145*r,.145*r,.085,9,4)

def well(m,origin,k,rank):
    p=V(origin)
    # All parts are suspended inside the clear depth between the normal
    # ties and the two front lantern beams. No closed cube behind the petals.
    q=lambda z:p+Z*(k*z)
    blue=('Woad','Jade','Woad','Vermilion')[rank]
    red=('OldLacquer','Vermilion','OldLacquer','Madder')[rank]
    m.part='Square frame'
    for z,r,h,w,key in [(-1.335,2.768,.198,.204,'Elm'),(-1.21,2.766,.127,.24,red),
                         (-1.118,2.773,.059,.247,'Jade'),(-.329,2.766,.153,.22,'Timber')]:
        rails(m,q(z),r*k,h*k,w*k,4,key,lip=.031)
    for i in range(4):
        u=ray(pi*i*.5)
        v=Z.cross(u)
        for t in arc(-2.71,2.71,12):
            c=p+u*2.777*k+v*t*k
            m.beam(blue,c-Z*1.111*k,c+Z*.185*k,.084*k,.084*k)
        # The board faces down and fills the triangle cut by the diagonal.
        a=q(-1.165)+(u+v)*2.727*k
        b=a-v*1.881*k
        c=a-u*1.881*k
        m.profile('Charred',[[t+Z*z*k for t in (a,c,b)] for z in (0.,.095)])
        d=q(-1.195)+(u+v)*2.15*k
        knot(m,d,u,v,.486*k)
        for w in (u,v):
            m.beam(red,a-w*.072*k-Z*.01,a-w*1.467*k-Z*.01,.087*k,.101*k)
        # A bent gold line in each corner.
        for line in (.154,.196):
            t=a-(u+v)*line*k-Z*.034
            m.pipe('Brass',[t-u*.817*k,t,t-v*.817*k],.015*k,5)
    m.part='Eight-sided frame'
    for h,r,dye in [(-1.413,2.501,blue),(-1.226,2.489,'Charred'),(-.899,2.311,red),
                    (-.798,2.245,blue),(-.517,2.054,'Vermilion'),(-.39,1.939,'Jade')]:
        rails(m,q(h),r*k,.116*k,.172*k,8,dye)
    for i in range(8):
        u=ray(pi*(i+.5)*.25);v=u.cross(Z)
        o=p+u*2.712*k
        m.beam('Timber',o-Z*1.49*k,o+Z*.134*k,.177*k)
        m.beam('Jade',q(-1.366)+u*2.679*k,q(-.093)+u*1.992*k,.164*k,.204*k)
        m.beam('Burnished',q(-1.379)+u*2.607*k,q(-.116)+u*1.906*k,.032*k,.079*k)
        m.melon('Burnished',o-Z*1.473*k,.095*k,.095*k,.092*k,9,4)
        radial=ray(i*pi*.25)
        tangent=Z.cross(radial)
        for j in (-1.,0.,1.):
            c=q(-1.161)+(radial*2.446+tangent*.691*j)*k
            cloud(m,c,radial,tangent,.738*k,red if j==0. else blue)
        for j in (-1.,1.):
            c=q(-.726)+(radial*2.182+tangent*.436*j)*k
            cloud(m,c,radial,tangent,.691*k,'Oak' if rank==0 else 'Jade')
        m.beam('Charred',q(-1.22)+radial*2.594*k,q(-.063)+radial*1.979*k,.104*k)
    m.part='Painted blossom'
    for i in range(16):
        u=ray(pi*i/8.+pi/16)
        c=p+u*1.69*k
        m.beam(blue,c-Z*.091*k,c+u*.613*k-Z*.596*k,.143*k,.119*k)
        m.beam('Brass',c-Z*.165*k,c+u*.613*k-Z*.672*k,.029*k,.034*k)
    m.lathe('Elm',p,[(-.126*k,1.874*k),(-.078*k,1.904*k),(.015*k,1.878*k)],48)
    m.lathe('MotherVat',p,[(-.144*k,1.824*k),(-.126*k,1.851*k)],48)
    for i,(r,h) in enumerate([(1.915,.183),(1.786,.188),(1.148,.296),(.973,.325)]):
        m.ring('Brass' if i%2==0 else 'Burnished',q(-h),r*k,.034*k,48)
    for j in range(32):
        m.melon('Burnished',q(-.155)+ray(j*pi/16.)*1.708*k,.044*k,.044*k,.06*k,7,3)
    for num,a,r,d,z,t,b,hue in [
        (8,0.,.911, .901,.167,.263,.418,'Jade' if rank==0 else red),
        (8,1.,.886, .742,.206,.263,.355,'Madder' if rank==0 else blue),
        (16,.5,.786,.562,.301,.184,.197,'Celadon' if rank!=3 else 'Jade')]:
        for j in range(num):
            u=ray((j+a*.5)*tau/num)
            petal(m,q(-z)+u*r*k,u*d*k,t*k,b*k,.148*k,hue,num==8)
    m.lathe('MotherVat',p,[(-.482*k,.987*k),(-.446*k,1.046*k),(-.233*k,1.022*k),(-.139*k,.92*k)],48)
    m.ring('Brass',q(-.479),.971*k,.042*k,64)
    m.ring('Burnished',q(-.483),.916*k,.016*k,64)
    if rank==3:
        for i in range(8):
            u=ray(i*pi/4.)
            petal(m,q(-.509)+u*.154*k,u*.674*k,.154*k,.178*k,.066*k,'Vermilion',True)
        m.ring('Burnished',q(-.645),.26*k,.046*k,24)
        m.melon('Burnished',q(-.569),.233*k,.233*k,.25*k,18,6)
        m.melon('Jade',q(-.757),.139*k,.139*k,.103*k,18,6)

def weave(m,o,span,deep,dye):
    # Low-profile cut tesserae. The central flagstones and the edges
    # below all the round rush mats stay at their old contact height.
    for side in (-1.,1.):
        for u,v,a,b in ((X,Y,span,deep),(Y,-X,deep,span)):
            p=o+v*b*.5*side
            for t,w,key in ((0.,.194,dye),(-.135,.033,'Brass'),(.135,.044,'Loquat')):
                q=p+v*side*t
                m.beam(key,q-u*(a*.5+.016),q+u*(a*.5+.016),w,.012)
            n=max(2,int((a-.5)/.416))
            for i in range(n):
                c=p+u*((i+.5-n*.5)*(a-.5)/n)+Z*.009
                m.beam('Hemp',c-u*.139,c+v*.061,.013,.004)
                m.beam('Brass',c+v*.061,c+u*.139,.013,.004)
                m.beam('Hemp',c+u*.139,c-v*.061,.013,.004)
                m.beam('Brass',c-v*.061,c-u*.139,.013,.004)
                m.box('Jade' if i%2 else 'Ochre',c,(.047,.047,.006),45.)
            c=p+u*a*.5*side
            m.box('Charred',c,(.267,.267,.032),45.)
            m.box('Brass',c+Z*.016,(.198,.198,.014),45.)
            m.box(dye,c+Z*.024,(.149,.149,.007),45.)
            m.box('Burnished',c+Z*.03,(.091,.091,.006))

def invitation(m):
    # The brass work projects slightly above the stone, below the boots.
    o=V((-116.,-88.925,9.249))
    m.part='Offering in the floor'
    m.lathe('Woad',o,[(-.027,.701),(.002,.701)],48)
    m.lathe('Hare',o,[(.002,.609),(.005,.605)],48)
    for i in range(8):
        d=ray(pi*i/4.);v=d.cross(Z)
        a=o+d*.247+Z*.008
        b=o+d*.529+Z*.008
        for s in (-1.,1.):
            m.pipe('Burnished',[a,a+d*.108+v*.091*s,b-d*.076+v*.082*s,b],.008,5)
            m.beam('Jade' if i%2 else 'Vermilion',a+d*.058+v*s*.021,b-d*.089+v*s*.021,.041,.007)
    for r,t in ((.186,.016),(.559,.008),(.578,.011),(.655,.012),(.701,.013)):
        m.ring('Brass',o+Z*.007,r,t,48)
    # Hand cut rim spells out the invitation when approaching from the south.
    for i,c in enumerate('仰看莲心'):
        glyph(m,c,o+X*(i-1.5)*.313+Y*.926+Z*.003,X,-Y,.219,'Burnished')
    m.melon('Celadon',o,.145,.145,.032,24,4)
    m.ring('Burnished',o+Z*.016,.143,.011,24)

def author():
    m=FittedKit('ThreeWells')
    for slot,x,k in [(0,-116.,1.057),(1,-123.23,.883),(2,-108.77,.883)]:
        well(m,(x,-89.07,19.185),k,slot)
    # Two rails tie all three square cradles. Slatted spandrels between
    # them leave the timbers above visible through the gaps.
    for s in (-1.,1.):
        y=-89.07+s*2.945
        for z,dye in [(18.381,'Jade'),(18.137,'Vermilion'),(17.978,'Brass')]:
            m.box(dye,(-116.,y,z),(27.817,.217,.241 if z>18. else .032))
        for j in (-1.,1.):
            for i in range(5):
                x=-116.+(3.189+i*.331)*j
                m.box('Elm',(x,y,18.92),(.17,.178,1.162))
                m.box('Brass',(x,y,18.597),(.191,.194,.043))
            for x in (3.615,7.23,10.845):
                m.beam('Elm',(-116.+x*j,y,18.396),(-116.+x*j,y,19.624),.177)
        weave(m,V((-116.+s*3.696,-87.321,9.241)),5.998,3.312,'MotherVat')
    invitation(m)
    yield m
    m=FittedKit('GuardianFlower')
    well(m,(-116.,-50.,10.15),.791,3)
    for s in (-1.,1.):
        x=-116.+s*2.242
        m.box('Vermilion',(x,-50.,9.809),(.24,13.04,.336))
        m.box('Brass',(x,-50.,9.64),(.052,12.682,.021))
        for o in (-1.,1.):
            weave(m,V((-116.+s*5.161,-50.+o*3.227,3.041)),2.622,1.608,'OldLacquer')
    yield m
