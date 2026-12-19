"""Water line masks in metres. +X bow, +/-Y outer rail."""
from bian_mesh import *
from bian_weather import pane
def stations(t):
    # Ordinates at the beam, measured close to the keel and not the gunwale.
    s=[(-.32,0.),(.03,.18),(.467,.49),(1.232,.917),(2.5,1.21),
        (3.613,1.365),(6.094,1.408),(8.709,1.369),(10.154,1.285),
        (11.198,1.168),(11.794,1.034),(15.,.786),(18.,.49)]
    for (a,x),(b,y) in each(s):
        if t<=b:return x+(y-x)*(t-a)/(b-a)
    return .49
def roll():
    m=Kit('TideRill')
    u=m.rng.uniform
    m.part='Two rising shoulders'
    for k,s in enumerate((-1,1)):
        # Offset v along the hull, with a broad afterbody for the diverging waves.
        # UV.y is deck length from the nose. First 76 cm are in front of the stem.
        ts=arc(-.391,3.,43)[:-1]+arc(3.,12.,60)[:-1]+arc(12.,18.,28)
        cut=18
        vv=[]
        def uv(j,i):return (k+.0625+.875*i/cut,1.-ts[j])
        for t in ts:
            span=1.05+max(0.,t)*.143
            b=stations(t)
            vv.append(m.ids([(6.094-t,s*(b+span*(i/cut)-.17),.018) for i in range(cut+1)]))
        for j in range(len(ts)-1):
            for i in range(cut):
                turns=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
                if s>0:turns.reverse()
                m.face('Tideskin',[vv[a][b] for a,b in turns],[uv(a,b) for a,b in turns],True)
        m.part='Stem spray'
        for j in range(131):
            t=(.032+u(0.,1.)**1.65*2.863)
            p=V((6.094-t,s*(stations(t)+u(.013,.105)),.023))
            r=u(.006,.028)*(1.-.118*t)
            a=u(0.,tau)
            pane(m,'Tideskin',p,(X*cos(a)+Y*sin(a))*r,Z*r*u(.949,1.84),2+2*j+k)
    return m

# Solid deck lamps, a wood relief at the transom, riveted brass eyes and a rope
# fender leave the whole sweep of the pilot's blade and the pole on the port side.
def fittings(m):
    from bian_goods import lamp
    m.part='Guide lamps'
    for x,y,z,r in ((4.795,.817,1.974,.588),(2.316,-1.203,2.212,.502)):
        a=1 if y>0 else -1
        up=z+(.39+.278)*r
        post=y+a*.213
        m.post('Charred',x,post,.762,up+.07-.762,.043,8)
        m.rod('Oak',(x,y-.18*a,.941),(x,post,.941),.058,8)
        m.post('Brass',x,post,up+.051,.024,.059,8)
        m.rod('Oak',(x,y-a*.097,up),(x,post+a*.065,up),.027,7)
        m.cord('Cord',(x,post,up-.32),(x,y+a*.035,up),.012,.013,6)
        for zz in (up-.35,up-.079,1.351,1.213):m.post('Brass',x,post,zz,.027,.051,8)
        lamp(m,x,y,z,r,'Amber',True,.278)
        m.lathe('Charred',(x,y,z),[(.30*r,.38*r),(.325*r,.38*r),(.457*r,.071*r)],14)
        m.ring('Vermilion',(x,y,z+.312*r),r*.381,.009,16)
    for s in (-1.,1.):
        m.part='Fenders'
        for x,y,z,r in ((4.425,1.144,.542,.211),(1.38,1.541,.484,.217),(-2.981,1.469,.574,.204)):
            for i in range(3):
                m.ring('Cord' if i!=2 else 'Straw',(x,(y+.018*i)*s,z),r-.017*i,.024,23,Y)
            for i in range(14):
                a=i*tau/14
                x1=x+cos(a)*r;z1=z+sin(a)*r
                m.rod('Hemp',(x1,s*(y+.061),z1),(x1-.043*cos(a),s*(y+.063),z1-.043*sin(a)),.012,6)
            m.pipe('Cord',[(x-.013,s*(y-.216),.835),(x,s*(y+.043),1.092),(x,s*(y+.06),z+r)],.018,7)
        m.part='Heron eyes'
        # Trace the two lines through the side planks with thin red, gold and dark strips.
        def local(x,z):
            b=6.094-x
            return V((x,s*(stations(b)*1.066+.031),z))
        for j in range(3):
            path=[]
            for t in arc(0.,1.,20):
                xx=4.181+t*1.736
                zz=.318+.123*j+.193*t+.142*sin(t*4.923+.054*j)
                path.append(local(xx,zz))
            m.pipe(['Madder','Cinnabar','Brass'][j],path,.012 if j==2 else .022,7)
        for j in range(15):
            x=5.30-.055*j
            pos=local(x,.607+.108*sin((x-4.181)*2.84)+.113*(x-4.181))
            m.melon('Brass',pos,.014,.016,.014,7,4)
        # Paint the sharp bow end. Brass at the ends catches the moving lanterns.
        for h in (.331,.397,.935,1.055):
            m.rod('Burnished',(6.109,0.,h),(6.107,.191*s,h+.052),.019,7)
        m.rod('Iron',(6.105,s*.153,.17),(6.105,s*.177,1.276),.027,8)
    m.box('OldLacquer',(6.102,.0,.721),(.037,.291,.8))
    m.ring('Brass',(6.149,0.,.734),.12,.024,21,X)
    for j in range(9):
        a=tau*j/9
        m.melon('Burnished',(6.158,cos(a)*.094,.734+sin(a)*.094),.019,.013,.013,8,5)
    m.melon('Brass',(6.148,0.,.734),.044,.061,.057)
    m.melon('Ink',(6.181,0.,.734),.019,.028,.034)
    m.post('Iron',6.146,0.,.258,.218,.021,7)
    for j in range(5):
        m.rod('Vermilion',(6.148,j*.011-.022,.329),(6.152,.031*j-.063,.17+.043*m.rng.random()),.009,5)
