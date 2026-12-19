"""A travelling toy box under the eaves. Each painted vane is a pocket of
folded paper. Its front can catch a fingertip. +Y faces into the lane."""
from bian_mesh import *
from bian_rigging import lash,coil

def picture(m,key,p,d=.00062):
    def bend(j,k):
        return V(p[min(len(p)-1,j+1)][k])-V(p[max(0,j-1)][k])
    q=[[V(a)+d*bend(j,k).cross(V(row[min(k+1,len(row)-1)])-V(row[max(0,k-1)])).normalized()
             for k,a in enumerate(row)] for j,row in enumerate(p)]
    m.patch(key,p,True)
    m.patch(key,q,True,True)
    for a,b in [(p[0],q[0]),(p[-1],q[-1]),([r[0] for r in p],[r[0] for r in q]),([r[-1] for r in p],[r[-1] for r in q])]:
        m.patch('GoldCord',[a,b])
def vane(name,colors,count):
    m=Kit(name)
    for i in range(count):
        m.part='Pocket %d'%(i+1)
        theta=i*tau/count+.13
        def at(u,v):
            # A deep curl sweeps inwards on the trailing corner. Keep a
            # shallow radial rib at the fold and a little sag at its end.
            length=.024+.202*(1.-v*.116)*u
            radius=length*(1.-.873*(v**2.87)*u**1.4)
            t=theta+(1.19*v-.257*u-.14*v*u+v**3*.161)*4/count
            y=.018+.043*sin(v*pi)*(.34+.66*u)-.046*(1.-v)*u+.034*v**4*u**2
            return V((cos(t)*radius,y,sin(t)*radius))
        wheel=lambda us,vs:[[at(u,v) for v in vs] for u in us]
        outside=colors[i%len(colors)]
        inside=colors[(i+1)%len(colors)]
        picture(m,outside,wheel(arc(0,.915,9),arc(0,.65,8)))
        picture(m,'HempPaper',wheel(arc(0,.915,9),arc(.65,.685,1)))
        picture(m,inside,wheel(arc(0,.915,9),arc(.685,1.,5)))
        picture(m,'GoldCord',wheel(arc(.915,.94,2),arc(0,1.,14)))
        picture(m,outside,wheel(arc(.94,1.,2),arc(0,1.,14)))
        m.pipe('Burnished',[at(u,0) for u in arc(0,1,11)],.0021,4)
        # One little plum in each pocket, cut from contrasting paper.
        c=at(.703,.278)+Y*.002
        for k in range(5):
            a=k*tau/5
            m.melon('HempPaper',c+V((.0113*cos(a),.0,.0113*sin(a))),.0069,.0023,.0068,7,3)
        m.melon('GoldCord',c+Y*.001,.0054,.003,.0054,7,3)
    m.part='Axle'
    m.rod('Brass',-Y*.025,Y*.052,.033,16,.028)
    # A raised brass rim on the near side. The courier pushes this
    # and never has to put a hand through the moving paper pockets.
    for j in range(4):
        a=.1+j*tau/4
        d=X*cos(a)+Z*sin(a)
        m.rod('Brass',Y*.058+d*.018,Y*.076+d*.0775,.0036,6)
    m.ring('Burnished',Y*.076,.0775,.0075,48,Y)
    m.ring('GoldCord',Y*.05,.026,.0039,20,Y)
    m.rod('SealingWax',Y*.046,Y*.067,.021,18,.016)
    m.melon('Burnished',Y*.067,.011,.005,.011,12,5)
    return m

def bell(m,p,r=.031):
    m.ring('Brass',p+Z*r*1.07,r*.35,r*.091,9,Y)
    m.lathe('Burnished',p,[(z*r,w*r) for z,w in ((-1.,1.),(-.73,.935),(-.22,.763),(.46,.694),(.893,.32))])
    m.ring('Brass',p-Z*r*.981,r,r*.101,12)
    m.rod('Cord',p-Z*r*.57,p-Z*r*1.44,.0017,5)
    m.melon('Sealed',p-Z*r*1.42,r*.244,r*.262,r*.24,7,3)

def rabbit(m,x,y,z,r,tone):
    m.part='Clay hares'
    p=V((x,y,z))
    m.melon(tone,p+r*Z*.71,r*.79,r,r*.746,12,6)
    m.melon(tone,p+r*(Z*1.59+Y*.576),r*.657,r*.646,r*.681,12,7)
    m.melon('Peach',p+r*(Z*1.463+Y*1.22),r*.137,r*.083,r*.108,8,4)
    for k in (-1,1):
        s=p+r*(Z*1.76+Y*1.092+X*.399*k)
        m.melon('SealingWax',s,r*.086,r*.075,r*.082,7,4)
        a=p+r*(Z*2.014+Y*.548+X*k*.263)
        b=a+r*(Z*1.232-Y*.528+X*k*.341)
        m.rod(tone,a,b,r*.249,8,r*.119)
        m.rod('Peach',a+Y*r*.223,b+Y*r*.113,r*.116,8,r*.063)
        m.melon(tone,p+r*(X*.43*k+Y*.779+Z*.184),r*.324,r*.526,r*.175)
    m.ring('JewelPaper',p+r*(Z*1.194+Y*.372),r*.55,r*.082,14)

# x, y (back of wheel), z. Spinning models are instanced in the game.
HUBS=((0,.106,1.235),(-.478,-.048,1.436),(.459,-.036,1.512),(-.758,.041,1.17),(.753,.03,1.169))
def counter():
    m=Kit('HawkerBox')
    m.part='Mitred corner'
    for x in [-.773,.773]:
        for y in [-.16,.16]:
            m.box('OldLacquer',(x,y,.367),(.072,.066,.73))
            m.box('Brass',(x,y,.072),(.088,.078,.093))
        m.beam('Elm',(x,-.243,.326),(x,.244,.326),.071,.069)
        m.beam('Sealed',(x,-.23,.635),(x,.23,.635),.08,.088)
    for y in [-.147,.147]:
        m.beam('Timber',(-.82,y,.278),(.82,y,.278),.066,.07)
        m.beam('Brass',(-.82,y,.603),(.82,y,.603),.046,.044)
    for i in range(8):
        x=(i-3.5)*.177
        m.box('Oak' if i%2 else 'ReedOil',(x,0,.443),(.174,.363,.26))
        m.box('Brass',(x,.185,.458),(.079,.011,.028))
        m.ring('Burnished',(x,.201,.424),.036,.0043,12,Y)
        m.rod('Brass',(x,.181,.458),(x,.211,.458),.009)
    for i in range(4):
        m.box('Elm' if i==3 else 'Oak',(0,(i-1.5)*.122,.746),(1.759,.12,.09))
    for y in [-.243,.243]:
        m.box('SealingWax',(0,y,.752),(1.811,.032,.078))
        m.box('Burnished',(0,y*1.064,.769),(1.823,.012,.016))
    for x in [-.896,.896]:
        m.box('SealingWax',(x,0,.756),(.042,.5,.086))
        for z in [.442,.75]:m.ring('Brass',(x,.214,z),.061,.008,16,Y)
    m.part='Reed uprights'
    for i,(x,y,z) in enumerate(HUBS):
        q=V((x,y-.089,z))
        m.rod('Bamboo',q,V((x*.913,y-.089,.776)),.012,10,.024)
        m.rod('Brass',q-Y*.034,q+Y*.103,.013,10)
        lash(m,q,Y,.018,4,.0035)
        for d in (.152,.276):
            v=mid(q,V((x*.913,y-.089,.776)),d/(z-.776))
            m.ring('Brass',v,.017,.0039,10)
        if i in (1,2):
            a=q-X*x*.356
            b=a-Z*.238
            m.rod('Bamboo',q,a,.012,8,.009)
            m.rod('Sealed',a,b,.0037,6)
            m.melon('Cinnabar',b+Z*.093,.011,.012,.026)
            bell(m,b)
    for i in range(9):
        x=(i-4)*.181
        height=.051+(.012 if i%4==0 else 0.)
        rabbit(m,x,.138,.795,height,('Porcelain','Cloud','Celadon')[i%3])
    m.part='Painted reed whistles'
    for i in [-1,1]:
        x=i*.627
        m.lathe('SealingWax',(x,-.134,.78),[(0,.059),(.11,.079),(.166,.065)],10)
        for j in range(8):
            a=j*.754
            b=V((x+.045*cos(a),-.134+.04*sin(a),.881))
            v=b+V((.056*cos(a),.038*sin(a),.146+.05*sin(a*3)))
            m.rod('Bamboo',b,v,.008)
            m.melon('JewelPaper' if j%2 else 'SeaFoam',v,.018,.017,.022)
    return m

def author():
    return [counter(),vane('ApricotFan',['RoseBrocade','SeaFoam','RoseBrocade','HempPaper'],4),
        vane('SwallowFan',['GoldCord','DeepCeladon','Peach','SeaFoam','SealingWax','HempPaper'],6),
        vane('KingfisherFan',['Peach','RoseBrocade','HempPaper','GoldCord'],4)]
