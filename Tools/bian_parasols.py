"""Crown, split ribs, crossing threads, bindings, turned finial and rim droplets.
Local origin at the centre of the fist. Local X points along the curled fingers.
"""
from bian_mesh import *
from bian_weather import pane
def parasol(name,key,r,n,rise,flat):
    m=Kit(name)
    m.part='A turned bamboo stave'
    post=m.post
    post('Bamboo',0,0,-.165,1.153,.0123,12,.0102)
    m.lathe('Elm',(0,0,0),[(-.183,.013),(-.173,.0193),(-.158,.0188),(-.142,.0172),(.073,.0172),(.078,.019),(.09,.017),(.095,.012)],14)
    for z in (-.166,-.127,.062,.083):
        m.ring('Burnished',(0,0,z),.0179,.00181,14)
    m.pipe('Cord',[V((.01745*cos(t),.01745*sin(t),-.1195+.005*t/tau)) for t in arc(0,34*tau,34*9)],.0019,4)
    crown=.988
    runner=.627
    m.part='Runner and ferrule'
    m.lathe('Bamboo',(0,0,runner),[(-.048,.014),(-.026,.021),(-.018,.026),(-.004,.049),(.008,.051),(.023,.031),(.027,.017)],19)
    m.lathe('Charred',(0,0,crown),[(-.058,.016),(-.032,.029),(-.024,.048),(-.008,.053),(.007,.044),(.042,.019),(.084,.014)],20)
    for z,rad in [(crown+.015,.044),(crown+.039,.022),(runner-.014,.044),(runner+.012,.048)]:
        m.ring('Burnished',(0,0,z),rad,.00284,20)
    m.melon('Burnished',(0,0,crown+.084),.016,.016,.013,10,4)
    def hem(a,k):
        t=(k%1.)-.5
        scallop=flat*(1.-4.*t*t)
        return r*(1.-.014*scallop)
    def at(t,k):
        a=k*tau/n
        # Optional shallow flutes. Summit never intersects the main shaft.
        sag=.0136*(sin(pi*k)**2)*t
        reach=t*hem(a,k)
        return V((cos(a)*reach,sin(a)*reach,crown-rise*(.593*t+.407*t**2)-sag))
    rows=[.047,.117,.211,.346,.50,.613,.741,.854,.928,.967,1.]
    drops=[]
    for i in range(n):
        m.part='Oiled paper'
        steps=arc(i,i+1,4)
        v=[m.ids([at(t,k) for k in steps]) for t in rows]
        for j in range(len(rows)-1):
            for q in range(len(steps)-1):
                face=[(j,q),(j+1,q),(j+1,q+1),(j,q+1)]
                m.face(key,[v[e][h] for e,h in face],[(steps[h]/n,rows[e]) for e,h in face],True)
        m.part='Radial slats'
        m.pipe('Bamboo',[at(t,i)-.0069*Z for t in rows]+[at(1.019,i)-.0069*Z],.00467,5)
        m.pipe('Cord',[at(.971,i)-.0069*Z,at(1.023,i)-.0069*Z],.00505,6)
        m.melon('Burnished',at(1.026,i)-.0069*Z,.0058,.0058,.0063,6,2)
        a=tau*i/n
        h=V((.034*cos(a),.034*sin(a),runner))
        m.rod('Bamboo',h,at(.50,i)-.011*Z,.0044,5,.0038)
        m.melon('Elm',at(.50,i)-.0123*Z,.0087,.0087,.0082,6,2)
        m.part='Whipped rim'
        m.pipe('Cord',[at(1,k)-.00126*Z for k in steps],.00386,4)
        m.pipe('Burnished',[at(.963,k)+.00097*Z for k in steps],.00159,4)
        for t in (.51,.72):
            m.rod('Cord',at(t,i)-.0104*Z,at(t,i+1)-.0104*Z,.00135,4)
        if i%2==0:
            m.part='Rim drops'
            for k in (i+.49,i+.5,i+1.):
                a=at(1.,k)-.006*Z
                b=m.rng.randrange(0,256)
                pane(m,'TipDrop',a,X*.0089,Z*.021,b)
                pane(m,'TipDrop',a,Y*.0089,Z*.021,b)
    return m
def author():
    return [
        parasol('PeachRain','MadderOil',.681,24,.224,.17),
        parasol('IndigoRain','WoadOil',.646,28,.243,.61),
        parasol('HoneyRain','AmberOil',.712,32,.216,.0),
        parasol('MintRain','CeladonOil',.643,24,.218,.693)]
