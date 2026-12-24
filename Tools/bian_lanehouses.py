"""Six occupied plots. Master in metres, local X points towards the street.
The hidden pitch is sampled from the same eave, hip and valley data as the tiles.
"""
from bian_mesh import *
from bian_roofs import roof,brackets,half_rounds
from bian_neighbours import loft,lower
from bian_goods import lamp
from ward_roofs import SETS,SIDE,FRONT

def cover(m,hull,x,y,z,w,d,h,hip):
    first=len(m.v)
    roof(m,z,w,d,h,hip)
    m.v[first:]=[(u+x,v-y,c) for u,v,c in m.v[first:]]
    a=d*.5;b=w*.5;r=min(a,.87*b)
    # Exact breaks in pitch, with additional marks inside the rolled ridge
    # and at the outer tips where the sheet turns up towards the bargeboard.
    bends=[0.,.135,.30,.48,.7,.88,1.]
    if hip:bends.append(hip)
    xs=sorted({s*(1-t)*a for s in (-1,1) for t in bends}|{-.34,.34})
    ys=sorted({s*t*b for t in (0.,.56,.64,.735,.875,.94,1.) for s in (-1,1)}|
              {s*(b-t*r) for t in bends if t<=hip for s in (-1,1)})
    def at(u,v):
        t=1.-abs(u)/a
        if hip and abs(v)>b-r*hip:t=min(t,(b-abs(v))/r)
        s=knot((abs(v)-.64*b)/(.36*b))
        top=z+h*(.47*t+.53*t*t)+.235*s*s*(1-t)**1.8+.074
        if abs(v)<=b-hip*r+.01:top+=knot(1-abs(u)/.34)*(.207+.069*(abs(v)/b)**6)
        return V((x+u,y+v,top))
    def face(pts):
        o=hull.ids(pts)
        hull.face('Tile',o[:3]);hull.face('Tile',[o[0],o[2],o[3]])
    for u,v in each(xs):
        for j,k in each(ys):
            face([at(u,j),at(v,j),at(v,k),at(u,k)])
    for s in (-1.,1.):
        for line in ([at(s*a,t*s) for t in ys],[at(-s*t,s*b) for t in xs]):
            for p,q in each(line):face([p,p-Z*.294,q-Z*.294,q])
    # At a pitched gable, the wall runs under the bargeboard. Stop
    # inside the sheet so the upper edge cannot emerge through any tile.
    g=b-hip*r
    for s in (-1,1):
        for lo,hi in each(xs):
            if abs((lo+hi)*.5)>a*(1-hip):continue
            p,q=at(lo,s*g),at(hi,s*g)
            p.z-=.147;q.z-=.147
            pts=[p,q,V((q.x,q.y,z-.21)),V((p.x,p.y,z-.21))]
            face(pts if s==1 else pts[::-1])

def veranda(m,hull,s,z,trim):
    # A separate lean-to, set below the open upper gallery. No rafter or
    # awning runs through the first-floor window.
    w=3.955
    def at(t,y):
        z0=z+.319*t+.047*t*t+.082*(y/w)**6
        return V((s*(4.753-.969*t),y,z0))
    lines=[[at(t,y) for y in arc(-w,w,14)] for t in (0.,.47,1.)]
    m.patch('Tile',lines,True,s<0)
    m.patch('Charred',[[v-Z*.098 for v in line] for line in lines],False,s>0)
    hull.patch('Tile',[[v+Z*.058 for v in line] for line in lines],False,s<0)
    m.box(trim,(4.718*s,0,z-.061),(.134,7.962,.156))
    for j,t in enumerate(arc(-w+.062,w-.062,36)):
        points=[at(i,t)+Z*.019 for i in (0.,.47,1.)]
        half_rounds(m,'Tile',points,.052,0. if j in (0,36) else .213,False)
        m.rod('Glaze',points[0],points[0]+X*s*.034,.067,9)
        if j%6==0:m.beam(trim,points[0]-Z*.122,at(.887,t)-Z*.137,.075,.098)

def fronts(m,trim,eave,n,door):
    m.part='Eave supports and lintels'
    for s in (-1.,1.):
        for v in arc(-3.693,3.693,n):
            brackets(m,s*3.995,v,eave-.652,s,.713)
            m.post('Stone',s*4.079,v,.048,.343,.153,8)
            m.post(trim,s*4.079,v,.386,eave-.968,.107,10)
        for j in range(n):
            span=7.728/n
            y=(j+.5)*span-3.864
            if s>0 and j==n//2:
                for p in (-1,1):
                    for k in range(5):
                        v=y+p*span*(k+.5)*.076
                        m.box('Oak' if k%3 else 'Elm',(4.156,v,1.278),(.054,.075*span,2.452))
                    for z in (.326,1.548,2.342):m.box(trim,(4.202,y+p*.184*span,z),(.091,.37*span,.107))
                    m.melon('Iron',(4.265,y+p*.122,1.393),.041,.066,.064,9,4)
                    m.ring('Brass',(4.303,y+p*.122,1.328),.063,.011,13,X)
                m.box('Charred',(4.222,y,2.731),(.144,.846*span,.275))
                if door:lamp(m,4.367,y-.397*span,2.263,.728,'Amber',False,.292)
            else:
                for k in (-1,1):
                    m.box(trim,(4.176*s,y+.356*span*k,1.963),(.086,.077,1.435))
                for h in (1.323,1.593,2.393,2.599):
                    m.box(trim,(4.195*s,y,h),(.047,span*.728,.051))
                for v in arc(-.299,.299,6):
                    m.box(trim,(4.163*s,y+v*span,1.988),(.038,.031,1.126))
                for sign in [-1,1]:
                    m.beam('Charred',(4.023*s,y+sign*.32*span,eave-.613),
                           (4.263*s,y+sign*.098*span,eave-.268),.072,.092)
    m.part='Lintel and gable screens'
    for s in (-1.,1.):
        for x in (-2.38,-.782,.782,2.38):
            m.box(trim,(x,3.993*s,eave*.524),(.111,.081,eave*.929))
            m.box(trim,(x,4.013*s,2.057),(.36,.124,.128))
        for h in (.493,2.826,3.227):m.box(trim,(0,s*3.985,h),(7.948,.116,.116))

def author():
    for idx,name in enumerate(SETS.values()):
        m=FittedKit(name)
        hull=Kit('Pitch'+name)
        double=name in ('FeltCourt','InkCourt')
        trim=('Charred','Timber','Oak','Vermilion','Timber','Elm')[idx]
        n=4 if idx in (1,4) else 3
        bottom=3.473 if double else 3.675
        lower(m,('Timber','Haze','Lime','Brick','Timber','Lime')[idx],
              bottom,False,n,trim,2 if n==4 else 0)
        fronts(m,trim,bottom,n,idx in (1,3,5))
        hull.box('Brick',(0,0,bottom-.105),(8.139,7.966,.398))
        if double:
            height=2.847 if idx==3 else 2.527
            level=3.768
            loft(m,level,3.344,3.427,height,4,kind=trim,light=True)
            for s in (-1.,1.):veranda(m,hull,s,3.268,trim)
            hull.box('Timber',(0,0,level+height/2-.13),(6.821,7.054,height+.352))
            hull.box('Timber',(0,0,level-.09),(7.618,7.414,.336))
            cover(m,hull,0,0,level+height+.104,8.048,9.192,1.89 if idx==3 else 1.765,.571 if idx==3 else 0.)
        elif name=='MealCourt':
            m.box('Charred',(0,0,3.681),(7.921,7.945,.408))
            for s in (-1.,1.):
                cover(m,hull,2.299*s,0,3.92,8.043,4.31,1.123 if s<0 else 1.361,0.)
            m.box('Timber',(0,0,3.827),(.365,8.033,.203))
            hull.box('Timber',(0,0,3.794),(7.899,7.952,.269))
            for x in (-.118,.118):m.box('Glaze',(x,0,3.948),(.036,8.197,.102))
        elif name=='BrewCourt':
            cover(m,hull,0,0,3.788,8.031,9.244,1.362,0.)
            m.box('Charred',(0,-1.27,5.125),(1.837,3.285,1.13))
            hull.box('Timber',(0,-1.27,5.146),(1.841,3.301,1.089))
            for s in (-1,1):
                for z in (5.14,5.31,5.48):
                    m.box('Timber',(.988*s,-1.27,z),(.152,3.272,.074))
                for v in (-2.861,-1.27,.321):
                    m.box('Elm',(.978*s,v,5.274),(.136,.099,.761))
            cover(m,hull,0,-1.27,5.719,3.982,2.691,.553,.0)
            for o in (m,hull):o.box('Brick',(-1.713,2.156,5.001),(.537,.572,1.944))
            for h in (5.637,5.953):m.box('Tile',(-1.713,2.156,h),(.682,.744,.124))
        else:
            cover(m,hull,0,0,3.752,8.061,9.239,1.832 if idx==5 else 2.095,
                  .0 if idx==5 else .413)
            if idx==5:
                for side in (-1.,1.):
                    m.ring('Burnished',(0,side*3.994,2.25),.484,.033,19,Y)
                    for i in range(-2,3):
                        m.box('Elm',(.132*i,4.024*side,2.25),(.041,.044,.856))
        assert all(abs(v[0])<=FRONT and abs(v[1])<=SIDE for v in m.v),(name,max(abs(x) for x,y,z in m.v),max(abs(y) for x,y,z in m.v))
        yield m
        yield hull
