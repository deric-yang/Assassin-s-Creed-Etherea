"""Needlework and light for the long aisle. Six coloured thread paths
make one repeat. Geometry and its narrow hem remain shared instances.
"""
from bian_mesh import *
from bian_goods import lamp
from bian_dusk import drape
import sys

def runner():
    m=Kit('SongLotus')
    m.part='Rep'
    m.box('Madder',(0,0,.001),(3.42,2.063,.016))
    def band(k,u,v,b,h=.011):
        for s in (-1,1):
            y=s*(u+v)*.5
            # Cut borders to avoid coplanar overlap at each repeat.
            m.box(k,(0,y,h-.002),(b,v-u,.004))
    for u,v,col in [(.721,.739,'Hemp'),(.748,.760,'Brass'),(.764,.965,'Woad'),
                    (.972,.988,'Hemp'),(1.008,1.025,'Woad')]:
        band(col,u,v,3.418)
    def dot(color,xy,n=14,r=.01,dy=None,h=.014,turn=0.,f=0.):
        x,y=xy
        ring=[]
        for i in range(n):
            a=i*tau/n
            k=(1.+f*sin(a*4.))
            dx=r*cos(a)*k;dt=(dy or r)*sin(a)*k
            ring.append((x+dx*cos(turn)-dt*sin(turn),y+dx*sin(turn)+dt*cos(turn),h))
        vs=m.ids([(x,y,h)]+ring)
        for i,j in each(vs[1:],True):m.face(color,[vs[0],i,j])
    def trace(k,points,w=.011,h=.014):
        for (x,t),(y,u) in each(points):
            r=w/max(hypot(y-x,u-t),.0001)
            dx=(t-u)*r;dv=(y-x)*r
            m.face(k,m.ids([(x-dx,t-dv,h),(y-dx,u-dv,h),(y+dx,u+dv,h),(x+dx,t+dv,h)]))
    for s in (-1,1):
        y=s*.864
        for a,b in each(arc(-1.71,1.71,9)):
            x=(a+b)*.5
            trace('Hemp',[(a,y),(x,y+.063),(b,y),(x,y-.063),(a,y)],.009,.014)
            dot('Brass',(x,y),6,.029)
        for x in [-1.29,-.43,.43,1.29]:
            trace('Brass',[(x-.38,s*.597),(x-.205,s*.496),(x,s*.639),(x+.205,s*.496),(x+.38,s*.597)],.009)
            dot('Hemp',(x,s*.546),8,.036,.024)
        for x in [-.865,.865]:
            dot('Woad',(x,.461*s),24,.165,.136,.012,f=.181)
            dot('Hemp',(x,.461*s),6,.053,.053,.014)
    for cen in [-1.29,-.43,.43,1.29]:
        for r,color,z in [(.402,'Brass',.011),(.383,'Madder',.013),(.301,'Woad',.015)]:
            dot(color,(cen,0.),48,r,r,z,f=.086)
        for i in range(8):
            a=tau*i/8
            u,v=cos(a),sin(a)
            dot('Brass' if i%2 else 'Hemp',(cen+.19*u,.19*v),8,.097,.042,.017,a)
            dot('Hemp',(cen+.34*u,.34*v),6,.018,h=.015)
        dot('Madder',(cen,0.),12,.116,h=.018)
        dot('Hemp',(cen,0.),8,.064,h=.020)
    return m

def tassels():
    m=Kit('SongHem')
    for i in range(94):
        y=(i-46.5)*.0215
        m.rod('Hemp',(-.04,y,.003),(m.rng.uniform(.098,.171),y+.012*cos(12.*y),.006),.009,4,.008)
    m.box('Woad',(0.,0.,.003),(.069,2.064,.017))
    return m

def pendant():
    m=Kit('SongThread')
    # A perforated double ring strung with pendant chains. The branch
    # hangs below the high beams, off the view axis of both the stage
    # and the fourth-floor gallery.
    for z,r,k in [(0.,.765,'Burnished'),(-.07,.83,'Vermilion'),(-.156,.846,'Brass'),(-.786,.743,'Brass')]:
        m.ring(k,(0.,0.,z),r,.041,12)
    for i in range(12):
        a=tau*i/12
        x,y=cos(a),sin(a)
        d=V((x,y,0.))
        m.rod('Brass',d*.06+Z*1.168,d*.755,.018,6)
        if i%2==0:
            m.rod('OldLacquer',d*.809,d*.743-Z*.826,.044,8)
            m.pipe('Burnished',[d*.74-Z*.813,d*.942-Z*1.05,d*1.101-Z*.987],.024,6)
            p=d*1.088
            lamp(m,p.x,p.y,-1.481,.654,'HoneySilk',False,.423)
        else:
            p=d*.615
            for j in range(8):
                z=-.762-j*.161
                m.rod('Brass',p+Z*z,p+Z*(z-.166),.012,5)
                m.melon('WovenGold',p+Z*z,.036,.036,.047,6,3)
            m.post('Madder',p.x,p.y,-2.562,.57,.081,8,.041)
        m.rod('Brass',d*.86-Z*.088,d*1.11-Z*.126,.024,6)
    lamp(m,0.,0.,-.257,1.83,'FlameSilk',True,.394)
    m.post('Brass',0.,0.,1.157,1.869,.043,8)
    for j in range(3):
        lamp(m,0.,0.,-1.899-1.271*j,1.061-j*.092,'JewelPaper',True,.776+j*.162)
    m.post('Brass',0.,0.,-5.028,.228,.055,8)
    m.lathe('Madder',(0.,0.,-5.018),[(-.711,.083),(-.059,.039),(0.,.051)],9)
    return m

def brocade():
    m=Kit('SongSwag')
    for i in (-1.,1.):
        m.box('OldLacquer',(0.,i*1.61,.051),(8.451,.189,.217))
        m.box('Burnished',(0.,i*1.61,-.032),(8.453,.213,.03))
        for j in (-1.,1.):
            a=V((0.,i*1.61,0.))
            b=V((j*4.161,i*1.61,.0))
            drape(m,a,b,.711,.593,'MountedMadder',.418)
            drape(m,a+Y*.021*i,b+Y*.021*i,.472,.091,'MountedHemp',.413)
        lamp(m,0.,1.644*i,-.694,.817,'FlameSilk',True,.454)
    return m

def author():
    names={'SongLotus':runner,'SongHem':tassels,'SongThread':pendant,'SongSwag':brocade}
    return [f() for n,f in names.items() if '--only' not in sys.argv or n in sys.argv]
