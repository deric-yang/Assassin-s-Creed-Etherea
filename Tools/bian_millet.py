"""A folded leaf as broad as the ferryman's palm. Every grain is solid."""
from bian_mesh import *
def cup():
    m=Kit('MarshFold')
    m.part='Leaf blade'
    def leaf(t,r):
        a=1+.057*sin(3*t)+.023*sin(8*t+1)
        y=sin(t)*r*.0572*a
        x=cos(t)*r*.067*a
        h=-.01084+.0321*r**2.2-.00423*sin(2*t+1)*r**3+.00148*cos(12*t)*r
        return V((x,y,h))
    for k,col in ((0,'Laurel'),(1,'Willow')):
        field=[[leaf(t,r)-Z*k*.000893 for t in arc(0,tau,48)] for r in arc(.001,1,12)]
        m.patch(col,field,True,k==1)
    m.pipe('Reed',[leaf(t,1.) for t in arc(0,tau,48)],.000735,5)
    for j in range(12):
        a=j*tau/12
        line=[leaf(a+.083*r,r) for r in arc(0.,.96,16)]
        m.pipe('Willow',line,[.00112-k*.000051 for k in range(16+1)],4)
        for d in (-1,1):
            for t in (.317,.531,.725):
                m.pipe('Moss',[leaf(a+r*.083+d*(r-t)*.822,r) for r in arc(t,t+.207,5)],.00029,4)
    # The tip folds back under a narrow binding of wet reed.
    for d in (-1,1):
        a=leaf(0. if d==1 else pi,1.)
        m.pipe('Straw',[a+X*d*.0044*sin(t)+Y*.006*cos(t)+Z*.0002 for t in arc(0.,tau,12)],.000784,5)
        m.pipe('Bamboo',[a-Z*.0048,a+Z*.0045+X*d*.0008,a+Z*.023+X*d*.007],.00126,6)
    return m
def ration():
    m=Kit('Ration')
    g=random.Random(1225)
    for k,r,h in ((0,.045,.009),(1,.032,.0193),(2,.0186,.029),(3,.008,.036)):
        for j in range((73,41,14,4)[k]):
            rad=sqrt(g.random())*r
            angle=j*2.4
            p=V((rad*cos(angle),rad*sin(angle),h+g.uniform(-.003,.0015)))
            a=g.uniform(.00329,.0071)
            m.melon(g.choice(['Pear','Straw','Cream','Straw','Bamboo']),p,a,a*.86,a*1.08,6,4)
    return m
def hand():
    m=Kit('Chaff')
    m.melon('Straw',V(),.00465,.0048,.0049,8,4)
    for j in range(4):
        m.melon('Cream' if j%2 else 'Pear',V((.004*cos(j*1.57),.004*sin(j*1.57),.0006+.0021*(-1)**j)),
                .00264,.0037,.00297,6,4)
    return m
def kernel():
    m=Kit('RiceCake')
    m.lathe('Straw',V(),[(-.006,.0018),(-.0036,.005),(.001,.00562),(.004,.003),(.005,.0005)],6,.8)
    m.melon('Cream',V((.002,.001,-.001)),.005,.00382,.004,6,4)
    return m
def author():return cup(),ration(),hand(),kernel()
