"""A cloth consignment beneath the arch and its willow mooring."""
from bian_mesh import *
from bian_goods import lamp, pitcher, weave
from bian_skiffs import hull, awning
from bian_rigging import lash, coil, pole
from bian_colour import folded
from bian_court import lily,flower,rock,ray
from bian_tea import pivot
from bian_garden import cubic
import dye_yard as plan

def load(m,x,y,z,turn):
    # Two contrasting folded edges under two lengths of twine.
    u=m.rng.uniform
    a=V((cos(turn),sin(turn),0));b=Z.cross(a)
    h=0
    for j in range(6):
        c=V((x,y,z+h))+a*u(-.011,.009)+b*u(-.009,.009)
        ht=u(.039,.055)
        folded(m,c,.519,.374,ht,turn+u(-.022,.022),['Woad','Hemp','Woad','Reserve','Madder','Hemp'][j])
        h+=ht
    for d in (-.147,.147):
        c=V((x,y,z))+a*d
        rope=[c+b*side+Z*height for side,height in [(-.156,.005),(-.19,.026),(-.196,h-.019),
            (-.172,h),(-.095,h+.006),(.164,h),(.191,h-.015),(.189,.014),(.178,.0)]]
        m.pipe('Straw',rope,.008,6)
        for j in (.015,.051):
            m.ring('Cord',c+Z*(h+.007)+b*j,.009,.004,8,b)
    return h

def consignment():
    m=Kit('ClothBoat')
    hull(m);awning(m)
    m.part='Folded lengths for the dye house'
    u=m.rng.uniform
    for x,y in [(-.764,.231),(-.764,-.225),(-.299,-.226),(.402,.217),(.402,-.229),(.979,.238),(.991,-.191)]:
        p=.174
        if x<0:x-=.046
        for j in range(1 if x>.88 else 2):
            p+=load(m,x,y,p,u(-.067,.067))
    m.part='Bolts tied with raffia'
    for i in range(6):
        x=.561;y=-.251+.236*(i%3)+u(-.009,.009);z=.787+.203*(i//3)
        p=V((x,y,z));d=V((1.,u(-.044,.044),u(-.057,-.025))).normalized()
        r=u(.083,.106)
        m.rod('Bamboo',p-d*.497,p+d*.497,.026,10)
        m.rod(['Reserve','Hemp','Indigo','Woad','Madder','Hemp'][i],p-d*.446,p+d*.446,r,16)
        for s in [-1,1]:
            end=p+d*(s*.446)
            for j in range(1,5):
                m.ring('Straw',end+d*.003*s,r-j*.013,.002,16,d)
            lash(m,p+d*(s*.31),d,r+.001,3,.004,0,'Cord')
    m.part='Bow lantern'
    pole(m,(1.619,.389,.146),(1.594,.394,1.379),.029)
    m.beam('Charred',(1.449,.446,1.342),(1.92,.286,1.342),.057,.041)
    lash(m,(1.59,.393,1.354),Z,.047,4,.007)
    lamp(m,1.821,.326,1.064,.521,'Amber',False,.144)
    pitcher(m,1.919,-.086,.148,.775,'Jade')
    weave(m,-1.682,-.141,.158,.85)
    m.part='Awning bands'
    for j in range(5):
        d=.153+j*.158
        p=V((.603,.835*cos(d),.419+sin(d)*.841))
        m.cord('Madder',p,p+V((.027,.013,-u(.036,.124))),.034,.014,6)
    return m

def hitch():
    # The fixed leg is wrapped round the willow above its buttress roots.
    # The other leg flexes in UE between this eye and the moving stern.
    m=Kit('WillowKnot')
    m.part='Five coils'
    o=V(plan.TREE);eye=V(plan.EYE)
    def center(t):
        a=cubic([(0,0,-.133),(-.43,.06,.7),(.189,-.31,1.29),(.582,.126,2.978)],t)
        a+=ray(t*tau)*(.074*sin(t*pi))
        return o+V((a.y,-a.x,a.z))*plan.TREE_SCALE
    # Fit the knot to the actual tilted trunk and bark flutes. The analytic
    # centreline does not capture their silhouette on the water side.
    from bian_garden import willow
    from mathutils.bvhtree import BVHTree
    tree=willow(1)
    trunk=set(tree.group['Root crown'])
    points=[o+V((-v[1],-v[0],v[2]))*plan.TREE_SCALE for v in tree.v]
    bvh=BVHTree.FromPolygons(points,[f for f in tree.f if f[0] in trunk])
    strands=[]
    for i in range(221):
        a=i/44*tau-pi/2+.16
        c=center(.248+i*.000367)
        d=ray(a)
        loc,n,tri,dist=bvh.ray_cast(c+d*.61,-d,.58)
        if loc is None:raise ValueError(('trunk gap',i,c))
        strands.append(loc+d*.0227)
    # A taut rope bridges the grooves between the prominent pieces of bark.
    for j in range(2):
        for i in range(1,len(strands)-1):
            d=ray(i/44*tau-pi/2+.16)
            p=(strands[i-1]+strands[i+1])*.5
            strands[i]+=d*max(0.,(p-strands[i]).dot(d))
    m.pipe('Straw',strands,.0164,8,X)
    c=center(.284);top=strands[-1]-Y*.043
    m.pipe('Straw',[strands[-1],top,top+V((.043,-.039,-.108)),top+V((.031,-.049,-.155))],.015,7)
    m.part='Rope guide'
    m.cord('Straw',top,eye,.061,.017,12)
    m.cord('Straw',top+Z*.033,eye-Z*.024,.089,.015,12)
    lash(m,top+(eye-top)*.116,(eye-top).normalized(),.034,6,.006,0,'Cord')
    for d in (-1,1):
        m.rod('Iron',eye+X*d*.087-Z*.228,eye+X*d*.087,.017,9)
        m.melon('Iron',eye+X*d*.088,.029,.028,.032)
    m.rod('Bamboo',eye-X*.087,eye+X*.087,.038,12)
    m.box('Elm',eye-Z*.145,(.461,.428,.086))
    m.box('Charred',eye-Z*.216,(.413,.394,.105))
    m.part='Wash stairs'
    m.cord('Cord',top,c+V((.51,.237,-.39)),.139,.013,12)
    coil(m,(o.x+.61,o.y+.365,.015),.238,6,.016,.76)
    for x in (-57.362,-56.411):
        m.post('Charred',x,43.424,-2.191,2.967,.108,12,.092)
        m.post('Deck',x,43.424,.771,.029,.097,11)
        lash(m,(x,43.424,.558),Z,.101,5,.012)
    for j in range(7):
        m.rod('Oak',(-57.362,43.424,.353-.29*j),(-56.411,43.424,.376-.29*j),.046,11)
    m.cord('Straw',(-57.362,43.424,.622),(-56.411,43.424,.622),.192,.022)
    # Uneven rope-sewn parcels still awaiting collection.
    for j in range(5):
        x=-56.89+j*.186
        m.box('Timber' if j%2 else 'Deck',(x,44.326,.043),(.179,.77,.098),m.rng.uniform(-2,2))
    for x,y,n in [(-56.62,44.164,3),(-56.451,44.495,2),(-55.981,44.194,1)]:
        z=.092
        for i in range(n):z+=load(m,x,y,z,m.rng.uniform(-.067,.05))
    weave(m,-55.871,44.73,.0,1.102)
    pitcher(m,-56.205,44.921,0,.659)
    m.part='Watch lamp'
    pole(m,(-57.342,43.87,-.07),(-57.277,43.87,2.768),.055)
    m.rod('Charred',(-57.482,43.907,2.608),(-56.619,43.798,2.552),.041,8,.028)
    m.rod('Bamboo',(-57.29,43.87,2.124),(-56.982,43.857,2.572),.021,8)
    lash(m,(-57.299,43.87,2.599),Z,.079,4,.011)
    lamp(m,-56.773,43.812,2.093,.746,'Amber',False,.243)
    return pivot(m,plan.TREE)

def fringe():
    m=Kit('SedgeBank')
    u=m.rng.uniform
    for x,y in [(-57.387,42.927),(-57.454,40.64),(-53.123,42.966),(-52.155,39.008),(-50.542,42.814),(-42.617,42.963),(-38.34,38.984)]:
        for j in range(9):
            a=u(0.,tau);r=u(.118,.397)
            p=V((x+u(-.588,.58),y+u(-.229,.226),plan.RILL-.204))
            rock(m,p,(r*1.23,r*.878,r*.802))
        for j in range(6):
            a=j*2.389;d=.144*sqrt(j)
            p=V((x+d*cos(a),y+d*sin(a)+(-.323 if y>42. else .224),plan.RILL+u(.009,.028)))
            lily(m,p,u(.117,.203),u(0,tau),'Willow')
            if j==3:
                top=p+Z*u(.131,.241)+ray(a)*.122
                m.rod('Green',p-Z*.09,top,.006,6,.004)
                flower(m,top,u(.541,.837),u(0,tau))
    return pivot(m,(-49.,41.,plan.RILL))
def author():
    yield consignment()
    yield hitch()
    yield fringe()
