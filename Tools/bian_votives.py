"""Four small craft lamps. Z zero follows the water, with 2 cm of additional draft.
Materials share the wax, fine grain and hand-painted paper of the Peony Shed.
"""
from bian_mesh import *

def flame(m,z,r=.049):
    m.post('Brass',0,0,z,.016,r,12,r*.85)
    m.post('Cord',0,0,z+.014,.021,.0047,6)
    m.lathe('Wick',(0,0,z+.024),[(0.,.007),(.014,.019),(.032,.014),(.069,.001)],9)

def circular(m,n=12,r=.162):
    m.part='Caulked cedar'
    m.lathe('Charred',(0,0,0),[(-.059,r*.731),(-.047,r*.814),(.003,r),(.037,r*1.081),(.049,r*.96)],n)
    m.post('OldLacquer',0,0,.033,.019,r*1.093,n,r*1.039)
    m.ring('Brass',Z*.051,r*1.034,.006,n)
    m.post('Burnished',0,0,.051,.016,r*.79,n)

def blossom():
    m=Kit('ThreadLotus')
    circular(m)
    m.part='Petals of reeled silk'
    m.lathe('Amber',(0,0,.064),[(0.,.067),(.063,.079),(.126,.063),(.149,.037)],14)
    flame(m,.211,.041)
    for layer,(n,r,h,spread,key) in enumerate([(11,.258,.083,.102,'RoseBrocade'),(8,.214,.151,.097,'VermilionSeal'),(7,.142,.216,.082,'HempPaper')]):
        for j in range(n):
            t=(j+.5*(layer%2))*tau/n
            axis=X*cos(t)+Y*sin(t)
            side=Y*cos(t)-X*sin(t)
            def at(q,s):
                bulge=(.113+.902*sin(pi*q)**.707)
                a=.065*(1.-.11*layer)+(r-.065*(1.-.11*layer))*q
                lift=h*(.44*q+.56*q**2.373)
                return axis*(a+s*s*.017*bulge)+side*(spread*bulge*s)+Z*(.046+lift+(.032*s*s-.029)*bulge)
            pts=[[at(q,s) for s in arc(-1,1,6)] for q in arc(0,1,9)]
            m.patch(key,pts,True)
            if layer>0:
                for i in (0,-1):m.pipe('GoldCord',[row[i] for row in pts],.00236,4)
            m.pipe('MoonScale' if layer>0 else 'ScaleLight',[at(q,0.) for q in arc(.02,.947,8)],.00271,4)
    return m

def sheaf():
    m=Kit('GoldenSheaf')
    circular(m,10,.178)
    m.part='Rice awns'
    m.lathe('Amber',(0,0,.052),[(0.,.115),(.091,.082),(.182,.116),(.254,.143),(.279,.135)],10,smooth=False)
    for j in range(15):
        a=tau*j/15
        unit=X*cos(a)+Y*sin(a)
        cross=Y*cos(a)-X*sin(a)
        def stalk(t):return (.098+.041*cos(5.62*t)+.038*t)*unit+(.039+.277*t)*Z+.019*cross*t
        m.pipe('Brass' if j%3 else 'OldLacquer',[stalk(t) for t in arc(0,1,9)],.008,6)
        tip=stalk(1)
        m.rod('MoonScale',tip,tip+Z*(.052+.018*sin(j*2.52))+unit*.026,.007,5,.0014)
        for i in range(5):
            v=stalk(.746+.059*i)
            m.melon('Burnished' if i%2 else 'GoldCord',v+cross*(.013 if i%2 else -.013)+unit*.008,.013,.014,.023,7)
    m.ring('GoldCord',Z*.145,.1,.016,17)
    m.ring('RoseBrocade',Z*.124,.096,.012,17)
    m.post('Madder',0,0,.325,.018,.135,10)
    m.lathe('Brass',Z*.336,[(0.,.116),(.021,.079),(.019,.062)],10)
    flame(m,.348)
    return m

def coronet():
    m=Kit('OilCoronet')
    circular(m,16,.157)
    m.part='The fan in miniature'
    m.lathe('OldLacquer',Z*.068,[(0.,.073),(.052,.041),(.068,.126),(.078,.125)],16)
    for i in range(9):
        a=tau*i/9.
        d=V((cos(a),sin(a),0))
        v=d*.177+Z*.106
        m.pipe('Brass',[d*.063+Z*.074,d*.175+Z*.063,v,v+.029*Z],.0091,6)
        m.lathe('ScaleLight' if i%3==0 else 'MoonScale',v,[(0.,.027),(.011,.047),(.064,.041),(.078,.022)],8)
        m.ring('Charred',v+.069*Z,.036,.0061,9)
        m.melon('Wick',v+Z*.087,.008,.008,.019,6)
    m.lathe('MoonScale',Z*.142,[(0,.072),(.023,.102),(.083,.107),(.143,.073),(.152,.058)],13)
    for i in range(6):
        a=tau*i/6.
        v=X*cos(a)+Y*sin(a)
        m.pipe('GoldCord',[Z*.139+.063*v,Z*.161+.108*v,Z*.232+.112*v,Z*.296+.071*v],.007,6)
    m.post('Charred',0,0,.284,.012,.079,12)
    flame(m,.295)
    return m

def skiff():
    m=Kit('WoadBoat')
    m.part='Dipped hull'
    ss=[]
    for u in arc(-1,1,13):
        x=.254*u;w=.114*(1-.931*abs(u)**2.13);z=.099*u**4
        ss.append([V((x,v*w,z+h)) for v,h in [(-1,.086),(-.89,.018),(-.643,-.056),(.643,-.056),(.89,.018),(1,.086),(.913,.091),(-.913,.091)]])
    m.profile('OldLacquer',ss)
    for v in (0,-3):m.pipe('GoldCord',[s[v] for s in ss],.01,6)
    for v in (-1,1):
        m.post('Brass',.234*v,0,.151,.04,.023,8)
        m.melon('ScaleLight',V((.233*v,0,.2)),.031,.033,.051,7)
    m.part='Two stitched sails'
    m.post('Bamboo',.018,0,.07,.339,.009,9)
    m.melon('Lamp',(.018,0,.406),.021,.021,.027,8)
    for side in (-1,1):
        w=.193 if side<0 else .139
        def sail(u,v):
            return V((.018+w*(1.-.951*u)*v*side,.053*sin(v*pi)*(1.-u),.129+u*(.245 if side<0 else .181)-.015*sin(v*pi)))
        m.patch('SeaFoam' if side<0 else 'MoonScale',[[sail(u,v) for v in arc(.015,1.,9)] for u in arc(0,1,7)])
        for j in (0,.32,.66,1):m.pipe('Reserve',[sail(j,v) for v in arc(0,1,9)],.004,5)
        m.pipe('Brass',[sail(u,1) for u in arc(0,1,9)],.004,5)
    for s in (-1,1):
        m.post('Lamp',-.013,.09*s,.084,.088,.036,8)
        m.post('Ink',-.013,.09*s,.169,.008,.031,8)
    return m

def ears(m):
    m.part='Plaited handles'
    for d in (-1,1):
        for s in (-1,1):
            a=V((-.067+s*.062,.202*d,.183))
            m.pipe('Bamboo',[(a.x,.072*d,.058),(a.x,.198*d,.061),(a.x,.207*d,.096),a],.0075,6,X)
            m.ring('Cord',a-.023*Z,.009,.0034,8)
        p=V((-.067,.202*d,.183))
        m.rod('GoldCord',p-.069*X,p+.069*X,.012,8)
        for i in range(-4,5):m.ring('Oak',p+X*.012*i,.012,.0026,7,X)
    return m

def author():
    return [ears(item) for item in (blossom(),sheaf(),coronet(),skiff())]
