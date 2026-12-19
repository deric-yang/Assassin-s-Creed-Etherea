"""Pear-wood thread theatre. Work at the puppeteer's scale (cm).
Each origin is a mechanical pivot used by FRiverStrings. Both sides
are finished so the moving bird can turn through the audience.
"""
from bian_mesh import *

def pin(m,c,r,d=1.):
    c=V(c)
    m.rod('Burnished',c-Y*d,c+Y*d,r,14)
    for i in (-1,1):
        m.melon('Amber',c+Y*(d*i),r*.447,.15,r*.447,9,4)

def enamel(m,c,wh,offset,col):
    # Gold wire outline with a cloisonne inset.
    c=V(c)
    for s in (-1.,1.):
        m.melon('Burnished',c+Y*(s*offset),wh[0],.237,wh[1],19,6)
        m.melon(col,c+Y*(s*(offset+.22)),wh[0]*.876,.189,wh[1]*.843,19,6)

def plume(m,a,b,w,tilt,key,sign,vein=True):
    along,wide,_=frame(a,b,Y)
    toward=V((0.,float(sign),0.))
    h=toward*.269
    centres=[mid(a,b,t)+Z*(tilt*sin(pi*t))+h*(1.16*sin(pi*t)) for t in arc(0,1,9)]
    m.profile(key,[[p+wide*(w*f*cos(t))+Y*(w*.222*f*sin(t)) for t in arc(0,tau,9)[:-1]]
        for p,f in zip(centres,[.11,.568,.825,.984,1.,.948,.761,.547,.285,.02])],smooth=True)
    if vein:
        line=[p+Y*sign*(w*.199+.095) for p in centres[1:-1]]
        m.pipe('Burnished',line,[.128,.124,.115,.097,.089,.057,.032,.012],5)

def breast():
    m=Kit('CraneHeart')
    m.part='Breast'
    m.profile('Cream',[
        [(x,ry*cos(t),z+rz*sin(t)) for t in arc(0,tau,28)[:-1]]
        for x,z,ry,rz in [(-11.,1.6,.72,.46),(-9.,1.2,2.54,1.82),(-6.,.67,4.01,3.24),
            (-3.,.36,4.854,4.48),(1.,0.,5.13,5.17),(3.4,0.,4.82,5.49),(6.28,.62,4.11,4.71),
            (7.6,1.14,3.247,3.94),(8.63,1.28,2.815,2.63),(9.,1.61,1.35,1.54)]],smooth=True)
    m.part='Tail'
    for s in (-1.,1.):
        for j in range(4):
            plume(m,(-6,s*(.52+j*.521),1.-.52*j),(-21.5+j*1.25,s*(.73+j*1.18),2.74-j*2.16),1.694,
                  1.92-j*.15,['ReedChar','Ink','DeepCeladon','ReedChar'][j],s,j<3)
    m.part='Collar'
    c=V((7.4,0,1.06))
    for a,b,r in [(.61,.18,3.831),(-.45,.25,4.21),(-.667,.126,4.38)]:
        m.ring('Burnished',c+X*a,r,b,26,X+.166*Z)
    for j in range(11):
        t=.306+j*.264
        m.melon('Cinnabar',c+X*.54+V((0,cos(t)*3.89,-sin(t)*3.89)),.382,.412,.432,8,5)
    pin(m,(7.63,0,1.22),1.163,3.727)
    pin(m,(-4.359,0,-1.181),1.154,4.268)
    m.part='Line'
    m.ring('Brass',(-5.6,0,4.468),.964,.152,16,Y)
    m.ring('Brass',(4.85,0,5.065),.868,.165,16,Y)
    return m

def wing(s):
    m=Kit('CraneSunWing' if s>0 else 'CraneShadeWing')
    m.part='Flight'
    for j in range(8):
        a=V((-.235-j*.54,s*j*.195,-.243))
        b=V((-20.141+j*1.386,s*(1.01+j*.448),6.98-j*2.191))
        plume(m,a,b,1.563-.041*j,1.245-j*.097,['ReedChar','Ink','HideBlue','Ink','ReedChar'][j%5],s)
    m.part='Coverts'
    for i in range(7):
        a=V((-1.212,s*1.89,.256))
        b=V((-13.671+i*.999,s*(2.542+i*.279),5.964-1.775*i))
        plume(m,a,b,1.476,1.36-i*.21,['DeepCeladon','Jade','SeaFoam'][i%3],s,i!=5)
    for i in range(6):
        plume(m,(1.86,s*2.284,-.21),(-9.987+i*.975,s*(3.3+i*.203),4.342-i*1.423),1.215,
              .872-i*.182,'Cream',s,False)
    m.part='Enamel'
    m.melon('Cinnabar',(-.956,s*3.72,.42),3.663,1.397,3.021,18,8)
    for size,offset,key in [(2.39,4.967,'Burnished'),(2.063,5.064,'DeepCeladon'),(1.32,5.214,'GoldCord')]:
        m.melon(key,(0,s*offset,0),size,.255,size,18,6)
    m.melon('JewelPaper',(0,s*5.367,0),.908,.568,.908,16,6)
    for j in range(8):
        t=tau*j/8
        m.melon('MoonScale',(1.696*cos(t),s*5.272,1.696*sin(t)),.163,.117,.163,6,4)
    return m

def neck():
    m=Kit('CraneBow')
    m.part='Bent reed'
    c=[V((x,0,z)) for x,z in [(-.192,.1),(1.334,1.637),(3.104,2.679),(4.778,4.812),
                (5.416,6.29),(5.186,7.74),(4.767,9.386),(4.934,11.19),(5.735,12.751),
                (7.202,13.98),(8.975,14.769),(11.,15.)]]
    r=[2.98,2.938,2.467,2.219,1.819,1.779,1.731,1.806,1.929,2.16,2.441,2.19]
    m.pipe('ReedChar',c,r,18,Y)
    for s in (-1.,1.):
        m.pipe('Cream',[p+Y*s*(.69*a)+X*.419 for p,a in zip(c,r)],[a*.433 for a in r],10,Y)
        m.pipe('Burnished',[p+Y*s*(1.102*a)+X*.685 for p,a in zip(c,r)],.129,6,Y)
    for j in [4,5,9]:
        m.ring('GoldCord',c[j],r[j]*1.122,.216,24,c[j+1]-c[j-1])
    pin(m,(11.,0.,15.),1.47,2.781)
    return m

def mask():
    m=Kit('CraneMask')
    m.part='Crest'
    m.melon('Ink',(.223,0,.13),4.49,2.94,3.197,24,13)
    m.melon('JewelPaper',(-.718,0,2.45),3.294,2.536,1.473,20,9)
    for s in (-1.,1.):
        m.pipe('Cream',[(3.68,1.421*s,1.223),(2.003,2.492*s,1.67),(-1.234,2.22*s,1.753),(-4.96,1.829*s,.98),(-6.71,s*1.563,1.619)],[.622,.655,.81,.529,.086],10,Y)
        m.pipe('GoldCord',[(2.112,2.329*s,2.13),(-.482,2.576*s,2.498),(-2.85,2.236*s,2.11),(-5.948,1.656*s,2.928)],[.165,.189,.164,.062],6,Y)
    enamel(m,(1.585,0,.368),(1.328,1.245),2.827,'Amber')
    enamel(m,(1.711,0,.346),(.913,.912),3.133,'Ink')
    for s in (-1.,1.):
        m.melon('WaxLight',(1.93,s*3.548,.666),.278,.17,.278,10,5)
    m.part='Bill'
    m.rod('Burnished',(2.667,0,-.025),(12.868,0,-.279),1.316,12,.148)
    m.rod('GoldCord',(4.594,0,.693),(11.967,0,-.077),.281,7,.082)
    pin(m,(3.014,0,-1.116),.612,1.418)
    m.ring('Brass',(-2.65,0,3.769),.778,.164,14,Y)
    return m

def mandible():
    m=Kit('CraneTip')
    m.rod('Brass',(-.355,0,0),(9.63,0,.34),.846,10,.129)
    m.rod('Vermilion',(0,0,-.137),(8.51,0,.399),.513,9,.114)
    return m

def leg(s):
    m=Kit('CranePinLeg' if s>0 else 'CraneFarLeg')
    c=V((-7.,s*.6,-5.94))
    a=V((-14.791,s*.285,-10.484))
    m.rod('Vermilion',(0,0,0),c,.616,9,.375)
    m.melon('Burnished',c,.713,.711,.776,12,7)
    m.rod('Brass',c,a,.461,9,.286)
    m.rod('ReedChar',mid(c,a,.42),a,.414,9,.32)
    for j in [-1,0,1]:
        m.pipe('ReedChar',[a,a+V((-2.,j*.416,.237*j-.86)),a+V((-2.767+abs(j)*.58,j*.784,.867*j-1.643))],[.252,.178,.079],7,Y)
    return m

def thread():
    m=Kit('CraneThread')
    m.post('ReedChar',0,0,0,100.,.121,6)
    for z in [1.,92.]:
        m.post('Cinnabar',0,0,z,5.,.149,7)
        m.post('GoldCord',0,0,z-.64,.64,.183,7)
    return m

def loom():
    m=Kit('CraneReel')
    m.box('Ink',(0,0,0),(35.,1.39,1.13))
    for u in [-16.,-5.6,4.85,16.]:
        m.rod('Brass',(u-.48,0.,0.),(u+.48,0.,0.),1.062,13)
        m.ring('Burnished',(u,0.,-.78),.99,.154,16,Y)
    for s in (-1.,1.):
        m.rod('Burnished',(s*16,-1.467,0),(s*16,1.467,0),.48,11)
        m.pipe('ReedChar',[(s*9.2,0,0),(s*9.2,0,1.941),(s*6.6,0,3.1)],.271,6)
    return m

def tassel():
    m=Kit('CraneTassel')
    m.post('Madder',0,0,-6.4,6.56,.188,8)
    m.melon('DeepCeladon',(0,0,-2.4),1.249,1.249,1.486,13,7)
    m.ring('Burnished',(0,0,-2.4),1.256,.172,22)
    m.melon('MoonScale',(0,0,-4.487),.683,.683,.692,11,6)
    m.lathe('Cinnabar',(0,0,-5.35),[(-5.68,1.32),(-4.597,1.243),(-1.349,.729),(-.89,.581),(-.881,.01)],18)
    m.post('GoldCord',0,0,-6.432,.671,.781,12)
    for i in range(11):
        d=V((cos(tau*i/11),sin(tau*i/11),0))
        m.rod('RoseBrocade',d*.646-Z*6.38,d*1.326-Z*(11.29+.238*sin(i)),.128,5,.058)
    return m

def lotus():
    m=Kit('CraneCup')
    # The bead rests on the seeds, radius 2.43. The socket is Z=-2.03.
    m.lathe('DeepCeladon',(0,0,-4.6),[(-2.26,.706),(-1.765,1.821),(-1.07,3.716),(-.612,4.103),(0,4.43),(1.136,4.12),(1.876,1.617),(2.478,.041)],19)
    m.ring('Burnished',(0,0,-4.412),4.393,.203,26)
    for j in range(12):
        t=tau*j/12.
        d=X*cos(t)+Y*sin(t)
        r=Y*cos(t)-X*sin(t)
        for h,w,k in [(0,.971,'Cinnabar'),(.63,.594,'MoonScale')]:
            row=[]
            for f in arc(0.,1.,8):
                c=d*(2.154+w*6.146*f)+Z*(-5.624+4.21*f*f+h)
                e=sin(f*pi)**.6+.009
                row.append([c+r*(1.65*e*cos(a))+Z*(.534*e*sin(a)) for a in arc(0,tau,8)[:-1]])
            m.profile(k,row,True,True)
    return m

def ball():
    m=Kit('CranePearl')
    m.melon('JewelPaper',(0.,0.,0.),2.43,2.43,2.43,26,17)
    for t in [-.838,.838]:
        m.ring('GoldCord',Z*t,2.321,.191,32)
    for j in range(13):
        a=tau*j/13.
        d=X*cos(a)+Y*sin(a)
        m.melon('WaxLight',d*2.364,.242,.242,.331,7,5)
    m.melon('Amber',(.496,1.733,1.413),.553,.417,.542,9,5)
    return m

def tray():
    m=Kit('CraneNest')
    m.box('Ink',(0,0,1.071),(27.85,9.,2.142))
    for j in [-9.,0.,9.]:
        m.lathe('Jade',(j,0.,2.14),[(0,3.672),(.352,3.433),(.723,2.267),(1.145,2.469),(2.087,3.451),(2.363,3.346),(2.37,2.741),(2.,2.341),(1.512,1.759),(1.24,.212)],22)
        m.ring('Burnished',(j,0.,4.36),3.351,.156,22)
        m.box('Burnished',(j,4.46,1.071),(1.416,.181,.712))
    m.box('Madder',(0.,4.51,1.802),(27.73,.14,.218))
    return m

def hoop(ready):
    # Recess the dark bronze backing to keep gold legible on silk at noon.
    m=Kit('CraneBloom' if ready else 'CraneGleam')
    for i in range(5):
        a=i*tau/5.
        for k,y,r,t in [('Ink',0.,.326,.088),('Amber' if ready else 'GoldCord',.273,.171,.137)]:
            m.pipe(k,[(5.416*cos(u),y,5.416*sin(u)) for u in arc(a+t,a+tau/5.-t,14)],r,7)
        d=X*cos(a)+Z*sin(a)
        e=Z*cos(a)-X*sin(a)
        c=d*5.416+Y*.172
        m.melon('Ink',c,.565,.235,.565,9,6)
        m.melon('Wick' if ready else 'Cinnabar',c+Y*.24,.368,.164,.368,9,6)
        if ready:
            for side in (-1,1):
                m.pipe('Ink',[d*8.21,d*6.729+e*(.819*side),d*5.696],.199,7)
                m.pipe('Amber',[d*8.13+Y*.22,d*6.729+e*(.641*side)+Y*.22,d*5.691+Y*.22],.159,7)
            m.melon('Wick',d*6.817+Y*.221,.417,.279,.417,9,6)
    return m

def handle():
    m=Kit('CraneShuttle')
    m.rod('Timber',(-20.,0,0),(20.,0,0),1.498,22)
    for s in (-1.,1.):
        for i in [6.,10.12,17.8,19.8]:
            m.rod('Burnished',(s*i,0,0),(s*(i+.537),0,0),1.71,19)
        m.ring('Brass',(s*18.887,0,-1.926),1.34,.188,16,Y)
    m.rod('Madder',(0,-6.19,0),(0,5.545,0),1.422,17)
    for i in [-5.768,5.545]:
        m.melon('Burnished',(0,i,0),1.852,1.663,1.795,13,7)
    return m

def author():
    pieces=[breast(),wing(1),wing(-1),neck(),mask(),mandible(),leg(1),leg(-1),
            thread(),loom(),tassel(),lotus(),ball(),tray(),hoop(False),hoop(True),handle()]
    for piece in pieces:
        piece.v=[(x*.01,y*.01,z*.01) for x,y,z in piece.v]
        piece.uv=[(x*.01,y*.01) for x,y in piece.uv]
    return pieces
