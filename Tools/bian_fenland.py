"""Wind-bent groves, stone scars, split rails and thatch at the four passes.
Units are metres. Keep a single stem or a single footprint at each origin
for the physical instances authored by hedgerows.
"""
from bian_mesh import Kit, X, Y, Z, V, cos, sin, tau, pi
from bian_woodland import ray, crown, leaf


def copse(key):
    m=Kit(key)
    fir=key=='PloverPine'
    autumn=key=='GiltThorn'
    u=m.rng.uniform
    bark='Bark'
    tint='FirSpray' if fir else ('Kerria' if autumn else 'ElmSpray')
    height=8.41 if fir else (4.78 if autumn else 6.68)
    m.part='Buttresses'
    for j in range(7):
        a=2.39996*j
        d=ray(a)
        m.pipe(bark,[Z*u(.49,1.18),d*u(.27,.39)+Z*.057,d*u(.56,1.18)-Z*u(.34,.82)],
               [.151,.104,.034],6)
    m.part='Trunk'
    def trunk(h):
        k=max(0.,h-.1)
        return ray(4.79*h+.51)*(.28*k)+X*k*(.41 if fir else 1.35)+Z*h*height
    m.pipe(bark,[trunk(t) for t in (-.32,0.,.13,.21,.31,.41,.54,.62,.77,.91,1.)],
        [.35,.292,.215,.184,.155,.13,.116,.104,.086,.064,.022],9)
    for j in range(17 if fir else 11):
        m.part='Bough %02d'%j
        a=2.39996*j+u(-.39,.46)
        h=.224+(j+.2)*(.043 if fir else .061)
        reach=u(.71,1.05)*((1.16-h)*3.173 if fir else (1.61+sin(h*pi)*1.496))
        d=ray(a)*reach
        rise=u(.06,.7) if fir else u(1.12,2.85)*(1.29-.493*h)
        b=trunk(h)
        c=b+d*.38+ray(a+1.571)*u(-.25,.25)+Z*rise*.58
        e=b+d*.61+Z*rise*.858
        t=b+d+Z*rise
        r=u(.064,.109)*(1.12-h*.74)
        m.pipe(bark,[b,c,e,t],[r,r*.82,r*.63,.019],6)
        for l in (-1,0,1):
            if l:
                q=e+ray(a+l*u(.8,1.48))*reach*u(.32,.58)+Z*u(.06,.51)
                m.rod(bark,e,q,.036,5,.018)
            else:q=t
            size=u(.68,.94)*(1.185-.36*h) if fir else u(.964,1.32)
            crown(m,3382+j*13+l*2,q,size,tint,7 if fir else 9,fir)
    crown(m,5333,trunk(1.),.864 if fir else 1.32,tint,17,fir)
    return m


def shelf(key):
    """Small steps and large, interleaved near-vertical strata. Let the
    top rim lean into the hill and carry moss on the higher platforms."""
    m=Kit(key)
    u=m.rng.uniform
    # Offsets, frontages, depths and cap heights. Broad face along local X.
    if key=='Shale':
        tiers=[(0.,0.,2.08,1.29,1.71),(-1.4,.13,1.23,1.,1.12),(.95,-.537,1.,.831,.71),
               (-.83,-.733,.861,.712,.38),(-1.83,-.728,.634,.43,.448),(1.94,.617,.762,.54,.79)]
    else:
        tiers=[(0.,0.,1.39,1.14,2.688),(.64,.18,1.05,.864,2.22),(.26,-.36,1.03,.78,1.21),
               (-.683,.08,.914,.94,1.8),(-1.,-.17,.61,.671,.58),(.94,-.484,.546,.491,.56)]
    # A tilted, irregular cap instead of equal-height horizontal slices.
    # Concavity varies from one layer to the next but each ring stays
    # ordered. Give every lip an uphill lean and a sliver of ochre.
    for i,(x,y,w,d,h) in enumerate(tiers):
        m.part='Slab %02d'%i
        base=V((x,y,0.))
        n=13
        edge=[]
        angle=u(-.47,.47)
        for j in range(n):
            a=(j+u(-.084,.084))*tau/n+angle
            q=V((w*.532*cos(a)*u(.86,1.16),d*.552*sin(a)*u(.85,1.24),0.))
            edge.append(q)
        h*=u(.54,.786)
        lean=V((u(-.163,.24),u(.086,.38),0.))
        dx,dy=u(-.37,.28),u(.017,.366)
        relief=[u(-.128,.164)*min(w,h) for j in edge]
        def ring(z,k,noise=.081):
            return [base+lean*z+q*k*u(1.-noise,1.+noise)+Z*(z+dx*q.x+dy*q.y+relief[j])
                    for j,q in enumerate(edge)]
        taper=u(.73,.9)
        cap=u(.386,.604)
        seam=u(.265,.68)
        rows=[ring(-4.64,1.197),ring(-.178,1.165),ring(h*seam-.034,1.11),
              ring(h*seam,.92,.19),ring(h*.756,taper,.132),ring(h*.928,taper*.961,.117)]
        wet=ring(h+.016,cap,.167)
        m.profile('Gritstone' if i%2 else 'Stone',rows+[wet])
        if not i or u(0,1)>.514:
            m.profile('KilnMoss',[[p-Z*.031 for p in wet],[p+Z*.012 for p in wet]])
            for j in range(4 if i else 8):
                a=wet[(j*3)%n]-Z*.02
                for k in range(5):
                    v=ray(k*2.4)*u(.073,.208)+Z*u(.084,.264)
                    leaf(m,'ElmSpray',a,v,u(-.56,.91),v.length*.384)
    return m


def rail():
    m=Kit('ReedFence')
    u=m.rng.uniform
    m.part='Split rails'
    for i in range(5):
        x=(i-2)*1.19
        m.rod('Bark',(x,u(-.05,.05),-.325),(x+u(-.046,.036),u(-.051,.046),u(.941,1.24)),
              u(.057,.084),7,.045)
        for z in (.364,.832):
            for k in (-1,1):
                m.ring('Hemp',(x,-.027,z+k*.021),.093,.011,8)
    for i,z in enumerate((.357,.822)):
        m.pipe('Bamboo' if i else 'Oak',[(x,-.087,z+u(-.036,.033)) for x in (-2.51,-1.19,0,1.19,2.49)],.043,7)
    for i in (0,1,2):
        m.rod('Timber',(i*1.19-2.37,.045,.314),(i*1.19-1.15,.021,.903),.029,6,.022)
    m.part='Withies'
    for j in range(5):
        x=u(-2.31,2.31)
        m.rod('Bamboo',(x,.07,0.),(x+.172,.057,u(.756,.98)),.023,6)
    return m


def hay():
    m=Kit('Sheaves')
    u=m.rng.uniform
    m.part='Rice straw rain cap'
    m.post('Timber',0,0,-.309,2.74,.063,9)
    outline=[(-.181,.79),(.168,.928),(.971,.86),(1.297,.791),(1.758,.6),(2.173,.114)]
    m.lathe('Straw',(0,0,0),outline,n=17)
    m.lathe('Straw',(0,0,0),[(1.13,.876),(1.546,.744),(1.996,.412),(2.254,.104)],n=17)
    for j in range(82):
        a=j*2.4
        d=ray(a)
        m.pipe('Straw' if j%3 else 'Reed',[ray(a+.414)*.21+Z*2.184,d*.692+Z*u(1.51,1.68),
               d*u(.887,1.036)+Z*u(.823,1.24)],[.049,.071,.022],4)
        m.rod('Bamboo' if j%3 else 'Straw',d*.849+Z*1.179,ray(a+.139)*u(.92,1.034)+Z*u(-.044,.234),.064,5,.037)
    for j in range(3):
        m.ring('Cord',(0.,0.,2.154+.038*j),.276-j*.059,.028,14)
    m.ring('Cord',(0,0,.513),.981,.026,22)
    m.part='Lean prop'
    m.rod('Timber',(1.27,.107,-.215),(.728,.19,1.737),.028,7)
    return m


def lantern():
    m=Kit('PassBeacon')
    m.part='Footstone'
    m.lathe('Gritstone',(0,0,0),[(-.32,.341),(.129,.338),(.167,.298),(.228,.266),(.31,.224)],n=8,smooth=False)
    m.part='Stem'
    m.post('Timber',0.,0.,.259,2.74,.092,8,.068)
    for h in (.36,.71,2.46,2.885):
        m.post('Oak',0.,0.,h,.069,.106,8)
        for z in (h,h+.065):
            m.ring('Hemp',(0,0,z),.105,.009,10)
    m.box('Oak',(.352,0.,2.73),(1.29,.102,.122))
    m.beam('Elm',(0,0,2.234),(.466,0,2.71),.073)
    m.part='Short pennon'
    m.patch('Madder',[[(-.26,.053,2.665),(-.098,.03,2.665)],
                      [(-.298,-.01,2.31),(-.126,-.028,2.31)],
                      [(-.31,-.08,1.9),(-.152,-.075,1.85)]],True)
    m.part='Hanging lamp'
    x=.764
    m.post('Cord',x,0.,2.364,.325,.018,6)
    m.lathe('Lamp',(x,0,2.16),[(-.271,.1),(-.224,.196),(-.173,.22),(.173,.22),(.223,.196),(.261,.1)],n=14)
    for z in (1.885,2.417):
        m.post('Madder',x,0.,z,.049,.16,12)
    for i in range(8):
        v=ray(i*tau/8)
        m.pipe('RedHide',[X*x+v*r+Z*(2.16+z) for z,r in [(-.248,.151),(-.19,.223),(.19,.223),(.248,.151)]],.007,4)
    m.post('Madder',x,0.,1.64,.259,.039,8,.018)
    m.ring('Hemp',(x,0.,1.811),.034,.007,8)
    return m


def author():
    for key in ('PloverPine','GiltThorn','SilkwormTree'):
        yield copse(key)
    for key in ('Shale','Limestone'):
        yield shelf(key)
    yield rail()
    yield hay()
    yield lantern()
