"""Four silk strings, wrapped pegs, clamshell bridge and fitted frets."""
from bian_mesh import *
from bower_section import point,SECTIONS
from math import exp

def p(u,v,w=0.):
    x,y,z=point(u,v,w)
    return V((x,z,y))
U=p(1,0)-p(0,0)
D=p(0,1)-p(0,0)
N=p(0,0,1)-p(0,0)
def pear():
    m=Kit('PearlLute')
    dark='Hare'
    rim='OldLacquer'
    s=SECTIONS
    def belt(h,name='Brass',rad=.00128,edge=1.):
        curve=[p(t*edge*x,y,h) for t in [1,-1] for y,x,_ in s[::t]]
        m.pipe(name,curve,rad,6,N,True)
    # Half elliptical backs and a thin bevel at the bridge face.
    sections=[]
    for y,r,d in s:
        row=[p(r*cos(a),y,-.0048-d*sin(a)) for a in arc(0,pi,20)]
        row+=[p(-r*.985,y,-.0013),p(-r*.961,y,0),p(r*.961,y,0),p(r*.985,y,-.0013)]
        sections.append(row[::-1])
    m.profile(rim,sections,True,True)
    m.patch('Cream',[[p(-.956*r,y,.00088),p(.956*r,y,.00088)] for y,r,_ in s],False)
    # Ebony fingerboard thins as it approaches the peg box.
    m.patch(dark,[[p(-.886*r,y,.00161),p(.886*r,y,.00161)] for y,r,_ in s if y>=.43],False)
    belt(-.00283,dark,.0028)
    belt(.00063,'Brass',.00093,.903)
    for y in [.070,.221,.36]:
        m.beam(rim,p(-.063 if y<.1 else -.036,y,.005),p(.063 if y<.1 else .036,y,.005),.013,.009,N)
    m.beam('Cream',p(-.0389,.078,.011),p(.0389,.078,.011),.006,.013,N)
    for v in [-1,1]:
        # Floating moon apertures rimmed with brass. The inlaid twigs are
        # matched to the plum blossom on the musician's half-mask.
        a=[p(v*(.079+.014*sin(t)),.2+.031*cos(t),.00182) for t in arc(0,pi,16)]
        b=[p(v*(.079+.0016*sin(t)),.2+.031*cos(t),.00182) for t in arc(0,pi,16)]
        m.patch(dark,[[x,y] for x,y in zip(a,b)],flip=v<0)
        m.pipe('Brass',a,.00098,5,N)
        m.pipe('Brass',b,.00098,5,N)
        curve=[p(v*x,y,.0028) for x,y in [(.018,.054),(.081,.081),(.129,.133),(.124,.216),(.079,.293),(.051,.352)]]
        m.pipe(rim,curve,.00198,5,N)
        for i,(x,y) in enumerate([(.123,.148),(.117,.232),(.062,.334)]):
            c=p(x*v,y,.00287)
            for a in arc(0,2*pi,5)[:-1]:
                off=U*cos(a)+D*sin(a)
                m.rod(rim if i!=1 else 'Madder',c+.0017*off,c+.0096*off,.0021,7,.0043)
            m.rod('Brass',c,c+N*.003,.0037,7)
    for k in range(15):
        y=.271+.458*(exp(1.17*k/14.)-1.)/(exp(1.17)-1.)
        width=.028+.038*(1.-k/14.)**3
        m.beam('Brass' if k<10 else 'Cream',p(-width,y,.008),p(width,y,.008),.0039 if k<10 else .0086,.0125,N)
    for i in range(4):
        v=i-1.5
        m.rod('Cream',p(.01263*v,.079,.0181),p(.00976*v,.742,.017),.00084,5)
        m.rod(rim,p(.01263*v,.055,.0017),p(.01263*v,.079,.0184),.00141,6)
    tip=p(0,.742,-.012)
    for la,lb in zip([(.717,-.014),(.779,-.037),(.823,-.107)],[(.779,-.037),(.823,-.107),(.858,-.139)]):
        m.beam(dark,p(0,*la),p(0,*lb),.048,.041,N)
    for i in range(4):
        t=1 if i%2 else -1
        y=.762+.0189*i
        depth=-.026-.021*i
        a=p(t*.014,y,depth)
        b=p(t*.083,y,depth)
        m.rod(rim,a,b,.0058,10,.012)
        for j in [.25,.73,.87,1.]:
            m.rod('Brass',a.lerp(b,j),a.lerp(b,j+.072),.011 if j<.6 else .013,9)
    c=p(0,.859,-.135)
    m.melon(rim,c,.029,.027,.037,13,6)
    m.rod('Brass',c+N*.019,c+N*.026,.018,12)
    m.rod('Jade',c+N*.025,c+N*.031,.012,12)
    # Tassel drawn down under gravity.
    a=p(.067,.822,-.088)
    m.pipe('Madder',[a,a+U*.025-Z*.014,a+U*.037-Z*.092],.00265,7,N)
    c=a+U*.037-Z*.092
    m.melon('Jade',c,.008,.008,.011,10,4)
    m.rod('Brass',c-Z*.021,c-Z*.011,.007,10)
    for i in range(6):
        off=V((cos(pi*i/3),sin(pi*i/3),0.))
        m.rod('Madder',c-Z*.019+off*.0039,c-Z*(.103+.007*cos(i))+off*.0092,.0027,5,.0036)
    return m

def author():
    yield pear()
