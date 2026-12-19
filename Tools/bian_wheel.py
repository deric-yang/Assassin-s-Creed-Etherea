"""Undershot wheel, fixed abutment, floodgate and lever.
All pivots built explicitly. Roll -theta in UE advances the vanes downstream (+Y)
at the foot and returns them across the top. Centre in dye_yard.HUB, in metres.
"""
from bian_mesh import *
from bian_tea import pivot
from bian_carpentry import board
from bian_indigo import spar
from bian_rigging import lash,coil,pole
from bian_goods import lamp,pitcher,weave,crate,bundle
from bian_colour import vat
from bian_eaves import patch,run,strew
import dye_yard as d
from dye_yard import RILL,HUB,HALL
C=V(HUB)
def radius(t):return Y*cos(t)+Z*sin(t)
def spoke(t):return -Y*sin(t)+Z*cos(t)

def rim(m,key,x,r,h,w,pieces,offset,ds=.001):
    # Scarf joints fall between spokes on the outer rail.
    for j in range(pieces):
        start=(j+offset)*tau/pieces
        end=(j+1+offset)*tau/pieces
        u=m.rng.uniform
        half=w/2;rad=h/2;k=.008
        profile=[(half-k,-rad),(half,-rad+k),(half,rad-k),(half-k,rad),
                 (-half+k,rad),(-half,rad-k),(-half,-rad+k),(-half+k,-rad)]
        mitre=u(-.018,.018);runout=u(-.002,.002)
        sections=[]
        for a in arc(start+ds,end-ds,7):
            q=(a-start)/(end-start)
            sections.append([X*(x+dx+runout*sin(pi*q))+radius(a+mitre*dx+dr*.156/r)*(r+dr) for dx,dr in profile])
        m.profile(key,sections,True,True)

def paddles():
    m=Kit('CornWheel')
    u=m.rng.uniform
    m.part='Feathered axle'
    for i in range(9):
        a=tau*i/9
        m.rod('Elm',-X*.79+radius(a)*.143,X*.76+radius(a)*.143,.064,7)
    m.rod('Timber',-X*1.236,X*1.247,.193,14)
    for s in [-1.,1.]:
        p=X*.47*s
        m.rod('Elm',p-.177*X,p+.177*X,.395,20)
        m.rod('OldLacquer',p+s*.181*X,p+s*.211*X,.298,16,.258)
        for dx,r in ((.149,.402),(.203,.282),(.248,.219),(.397,.211)):
            m.ring('Iron',p+X*(s*dx),r,.027,32,X)
        for j in range(8):
            q=p+X*(s*.173)+radius(tau*j/8)*.344
            m.rod('Iron',q,q+X*s*.041,.025,6,.019)
        for dx,r in ((.00,.312),(-.121,.413)):
            m.ring('Charred',p+X*(s*dx),r,.017,37,X)
        m.part='Outer plates' if s>0 else 'Inner plates'
        rim(m,'Elm',s*.504,1.964,.191,.112,12,.497)
        rim(m,'Timber',s*.597,1.934,.171,.071,12,.062)
        rim(m,'Charred',s*.539,1.301,.132,.092,12,.125)
        for i in range(12):
            t=tau*i/12
            r=radius(t)
            f=spoke(t)
            spar(m,'Elm',p+r*.17,p+r*2.087,.147,.12,.014,X)
            for h in (1.297,1.915,2.007):
                q=X*(s*(.571 if h<1.5 else .623))+r*h
                m.rod('Iron',q-X*.022,q+X*.022,.027,8)
            if i%3==0:
                lash(m,p+r*1.713,r,.098,6,.009,.012,'ReedOil')
            q=X*.492*s
            spar(m,'Timber',q+radius(t)*.739,q+radius(t+tau/12)*1.332,.091,.074,.012,X)
            spar(m,'Charred',q+radius(t)*1.267,q+radius(t+tau/12)*1.997,.069,.084,.009,X)
            if s>0:m.rod('Timber',q+r*1.573-f*.054,-q+r*1.573-f*.054,.053,10)
            q=X*(s*.635)+radius(t+tau/24)*1.971
            m.melon('Iron',q,.033,.026,.026)
    m.part='Scoop blades'
    for i in range(24):
        t=i*tau/24;r=radius(t);f=spoke(t)
        m.rod('Elm',r*1.948-X*.691,r*1.948+X*.691,.072,10)
        m.rod('Timber',r*1.835-X*.592,r*1.835+X*.592,.046,8)
        # Three individual slightly skewed planks to a vane. Water drains at the ends.
        for j in range(3):
            h=1.948+j*.175
            p=r*h-f*(.051+.05*j)
            grain=m.rng.choice(('Timber','Charred','Elm','Elm','Elm','Elm'))
            up=(f*-1.-r*.289).normalized()
            board(m,grain,p-X*u(.534,.583),p+X*u(.534,.583),.177,.048,up,False,True)
        for s in (-1.,1.):
            a=X*.426*s+r*1.837+f*.046
            b=X*.426*s+r*2.346-f*.083
            spar(m,'Elm',a,b,.077,.054,.007,X)
            for q in (a,b):m.rod('Iron',q-.075*f,q+.043*f,.015,7)
            lash(m,1.946*r+.476*s*X,X,.084,3,.008,.006,'Cord')
        if i%3==1:
            m.rod('Brass',r*1.952+X*.692,r*1.952+X*.703,.036,9)
    return m
def bearings():
    m=Kit('WheelFrame')
    u=m.rng.uniform
    m.part='Stone socket and oak abutment'
    for sign in [-1,1]:
        centre=C+X*sign*.991
        # Two uprights and two shores support the shaft clear of the paddles.
        for dy in (-.411,.411):
            q=centre+Y*dy
            spar(m,'Elm',q-Z*2.85,q+Z*.284,.198,.202,.016)
            for h in (.197,-.459,-1.696):lash(m,q+Z*h,Z,.149,5,.014,.0,'Cord')
            h=1.683
            m.rod('Stone',q-Z*2.357,q-Z*h,.273,9,.251)
            m.ring('Moss',q-Z*h,.199,.044,16)
            side=1 if dy>0 else -1
            spar(m,'Elm',q-Z*2.521+Y*.853*side,q-Z*.274,.148,.147,.012,X)
        for dz in [-.211,.253]:
            spar(m,'Timber',centre-Y*.668+Z*dz,centre+Y*.668+Z*dz,.243,.126)
        for x in (-.115,.115):
            m.ring('Iron',centre+X*x,.231,.041,32,X)
        for yy in (-.36,.36):
            m.rod('Iron',centre+Y*yy-Z*.327,centre+Y*yy+Z*.371,.023,7)
        m.rod('Iron',centre+X*.142*sign,centre+X*.293*sign,.173,16,.124)
        m.rod('Brass',centre+X*.291*sign,centre+X*.316*sign,.075,12)
    m.part='Wheel pit and dripping shelf'
    for y in (24.47,29.417):
        q=V((-58.024,y,-1.911))
        m.rod('Charred',q-Z*.338,q+Z*1.863,.123,11,.093)
        lash(m,q+Z*1.692,Z,.107,6,.012)
        spar(m,'Elm',q+Z*1.821-X*.331,q+Z*1.821+X*.311,.141,.127)
    # South-side control frame, bearings for the capstan.
    for x in (-58.066,-55.073):
        for y in (30.213,30.731):
            p=V((x,y,0))
            spar(m,'Elm',p-Z*2.901,p+Z*1.009,.209,.172,.012)
            for h in (-1.719,-.41,.224,.826):lash(m,p+Z*h,Z,.139,4,.014,.02,'Cord')
        spar(m,'Timber',(x,30.019,.587),(x,30.958,.587),.246,.173)
        m.ring('Iron',(x,30.467,.768),.121,.037,18,X)
        m.rod('Iron',(x-.206,30.467,.768),(x+.188,30.467,.768),.096,12)
        # Two raised catches where the sliding posts enter the channel.
        for dy in (-1,1):
            spar(m,'Charred',(x,30.168+dy*.208,-1.921),(x,30.168+dy*.208,-.127),.177,.118)
    m.part='Reed baskets and soaked wood'
    for yy in (31.818,34.162,36.951):
        v=V((-57.988,yy,-.356))
        m.rod('Elm',v-Z*1.955,v+Z*.163,.114,10,.097)
        lash(m,v+Z*.07,Z,.096,7,.014)
    for x,y in ((-54.729,36.344),(-52.792,37.59)):
        q=V((x,y,-1.422))
        m.rod('Oak',q-Z*1.041,q+Z*.47,.088,12,.057)
        lash(m,q+Z*.264,Z,.068,6,.011)
        m.ring('Iron',q+Y*.089+Z*.192,.083,.009,14,Y)
    coil(m,(-54.519,37.384,-1.439),.269,5,.016,.763,'Straw')
    weave(m,-52.944,36.372,-1.435,1.051)
    pitcher(m,-52.834,36.976,-1.437,.744,'Hare',2)
    # Clamped rail carries a small bell pull. Passage remains south of this frame.
    for x in (-54.791,-52.772):
        spar(m,'Elm',(x,29.174,.422),(x,29.174,2.372),.167,.171)
        spar(m,'Timber',(x,29.148,2.303),(x,29.732,2.303),.097,.087)
        spar(m,'Elm',(x,29.117,1.917),(x,29.538,2.304),.067,.069)
        lash(m,(x,29.176,2.155),Z,.126,5,.009)
    spar(m,'Elm',(-54.973,29.507,2.243),(-52.516,29.507,2.243),.149,.158)
    for dz in (-.017,.049):
        m.rod('Bamboo',(-54.864,29.597,2.232+dz),(-52.573,29.597,2.232+dz),.019,8)
    # The left hand braces on this side cleat. Its centreline is .353 m in front of the runner.
    spar(m,'Elm',(-54.67,29.586,1.398),(-53.813,29.586,1.398),.095,.084)
    for xx in (-54.623,-53.907):
        spar(m,'Timber',(xx,29.117,1.239),(xx,29.598,1.367),.074,.083)
        m.rod('Brass',(xx,29.569,1.407),(xx,29.569,1.447),.008,8)
    lash(m,(-53.867,29.581,1.39),X,.068,5,.009)
    lamp(m,-54.528,29.555,1.871,.483,'Amber',False,.303)
    for x in (-53.548,-53.352):
        m.ring('Iron',(x,29.567,2.197),.061,.016,14,Y)
        m.rod('Cord',(x,29.576,2.162),(x,29.576,1.96),.014,7)
        m.rod('Brass',(x,29.576,1.946),(x,29.576,2.019),.021,8)
    for a,b,z in [(-57.977,-55.021,.773),(-55.021,-54.81,.815)]:
        m.rod('Elm',(a,30.474,z),(b,30.474,z),.069,14)
    m.cord('Cord',(-54.84,30.456,.922),(-54.861,29.397,2.341),.064,.018,13)
    m.cord('Cord',(-54.774,29.542,2.362),(-53.524,29.503,2.331),.036,.013,15)
    for v in [(-54.864,29.498,2.302),(-54.907,30.47,.768)]:
        m.rod('Oak',V(v)-X*.04,V(v)+X*.042,.141,18)
        m.ring('Charred',v,.146,.017,18,X)
        m.rod('Brass',V(v)-X*.052,V(v)+X*.067,.036,8)
    return pivot(m,HUB)
def sluice():
    m=Kit('Sill')
    # Lower edge sits on the silt when closed. Raised by eighty-six centimetres.
    for i in range(10):
        y=30.473
        z=-2.351+i*.191
        board(m,'Elm' if i%3 else 'Charred',(-57.989,y,z),(-55.154,y,z),.191,.125,Y)
    for xx in (-57.802,-56.535,-55.356):
        spar(m,'Timber',(xx,30.476,-2.473),(xx,30.476,-.345),.179,.183,.011)
        for h in (-1.023,-2.116):
            m.rod('Iron',(xx,30.27,h),(xx,30.601,h),.031,7)
        if xx!=-56.535:
            m.ring('Iron',(xx,30.468,-.298),.104,.016,14,Y)
    for z in (-.676,-1.835):
        spar(m,'Charred',(-58.086,30.477,z),(-55.11,30.477,z),.188,.129)
    return pivot(m,d.BOARD_PIN)

def cables():
    m=Kit('GateTies')
    for xx in (-57.802,-55.356):
        m.rod('Cord',(xx,30.481,-.248),(xx,30.481,.768),.024,9)
    return pivot(m,d.BOARD_PIN)

def drum():
    m=Kit('Hoist')
    # Bearing axis is local X.
    m.rod('Timber',X*-1.386,X*1.412,.113,17)
    for h in (-1.227,1.211):
        for dx in (-.149,.149):
            m.rod('Elm',X*(h+dx-.029),X*(h+dx+.029),.229,18)
            m.ring('Iron',X*(h+dx),.222,.021,25,X)
        lash(m,(h,0.,0.),X,.136,8,.016,.0,'Straw')
    for x in (-.406,.414):
        m.rod('Elm',X*(x-.043),X*(x+.043),.206,12)
        for k in range(4):
            v=radius(k*tau/4.)
            spar(m,'Bamboo',X*x+v*.138,X*x+v*.423,.066,.074,.009,X)
            m.rod('OldLacquer',X*x+v*.389,X*x+v*.441,.048,10)
    return m

def pull():
    m=Kit('Toll')
    # The two extended cords disappear into the crossbar at the high end.
    for x in (-.098,.098):
        m.rod('Cord',(x,.017,.004),(x,.017,.607),.011,7)
        m.ring('Brass',(x,.004,.046),.045,.008,12,Y)
        lash(m,(x,0,0),X,.028,4,.004,.0,'Straw')
    m.rod('Oak',(-.134,0.,0.),(.134,0.,0.),.026,13)
    for x in (-.141,.141):m.rod('Brass',(x-.014,0.,0.),(x+.014,0.,0.),.029,10)
    return m
def author():
    yield from (paddles(),bearings(),sluice(),drum(),pull(),cables())
