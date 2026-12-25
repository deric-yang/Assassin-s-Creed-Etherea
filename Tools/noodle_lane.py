"""Open kitchens on two existing plots opposite the college booksellers.

Local +u is the door. v grows towards the gate. The two gables, step, furniture,
lamps and patrons all use the same finished floor, in metres.
"""
from forks import local

FLOOR=.198
BAKE='SilkOven'
SOUP='ElmNoodles'
# x, y, depth under the eave, width including verge, eave z, rise
PLOTS={BAKE:(-63.1,-73.28,10.18,10.448,3.761,1.608),
       SOUP:(-36.06296428571429,-67.69,9.52,7.438,3.928,1.791)}
FIT={
    BAKE:(
        ('Kiln',-3.138,-2.691,2.411,2.545,1.376),
        ('Spice',-3.984,1.996,.534,3.894,2.518),
        ('Counter',-.301,-2.693,.841,3.373,.939),
        ('Fruit',3.342,-3.106,1.439,2.093,.765),
        ('Grill',1.279,-3.78,.84,1.,1.488),
        ('Rug',-2.146,2.115,2.628,3.606,.611),
        ('Stiles',-.68,3.293,.161,2.291,2.45),
        ('Table',1.712,2.729,1.863,1.286,.767),
        ('Dais',3.935,3.24,.517,1.986,1.044)),
    SOUP:(
        ('Hearth',-2.984,1.418,1.793,2.817,1.149),
        ('Flour',-3.541,-1.615,.751,2.015,1.751),
        ('Stone',-.293,1.182,.877,2.204,.901),
        ('Hang',2.326,2.386,1.904,.741,1.967),
        ('SmallTable',1.896,-1.931,1.637,.851,.78),
        ('SmallTable',-.711,-1.931,1.637,.851,.78),
        ('Crock',.17,2.745,1.773,.611,.764),
        ('Table',5.449,1.49,1.108,1.198,.792))}
def mark(k,u,v,h=0.):
    x,y=PLOTS[k][:2]
    return local(x,y,-90.,u,v,FLOOR+h)

def room(k):
    _,_,d,w,z,_=PLOTS[k]
    return d*.5-.747,w*.5-.552,z-.238

def stools(k):
    for name,u,v,d,w,h in FIT[k]:
        if name in ('Table','SmallTable'):
            for side in [-1,1]:
                if name=='SmallTable' and side<0:continue
                if u>5.:yield u+side*.103,v+side*.991
                else:
                    for dx in [-.444,.399]:yield u+dx,v+side*(w*.5+.339)
        if name=='Rug':
            for s in [-1,1]:
                for t in [-1,1]:
                    yield u+s*.874,v+.681*t

def blockout(t):
    for k,(x,y,d,w,eave,rise) in PLOTS.items():
        a,b,c=room(k)
        def put(key,u,v,z,dx,dy,dz,mat='Timber'):
            t.box('BookLane_'+key,mark(k,u,v,z-FLOOR),(dx,dy,dz),mat,-90,dress=False)
        put('Floor',0.,0.,.062,2*a+.249,2*b+.221,.272,'Deck')
        put('Step',a+.368,0.,.035,.501,2*b-.008,.142,'Stone')
        put('Back',-a,0.,.5*c,.182,2*b,c,'Lime')
        for side in [-1,1]:
            put('Gable',0.,side*b,.5*c,2*a,.181,c,'Lime')
            put('Frame',a,side*b,.5*c,.201,.24,c)
            put('Column',a,side*1.559,.5*c,.199,.199,c)
            # Faceted runner contact follows the convex sweep of the fired tiles.
            for s,u in zip((0.,.135,.30,.48,.7,.88),(.135,.3,.48,.7,.88,1.)):
                h=lambda q:eave+rise*(.47*q+.53*q*q)+.056
                p=lambda q:(x,y-side*d*.5*(1-q))
                t.ramp('BookLane_Tiles',p(s),p(u),h(s),h(u),w,.22,'Tile',dress=False)
        put('Lintel',a,0.,c-.249,.252,2*b,.493)
        for key,u,v,dx,dy,h in FIT[k]:
            put(key,u,v,FLOOR+h*.5,dx,dy,h,'Stone' if key in ('Kiln','Hearth') else 'Timber')
        for u,v in stools(k):
            put('Stool',u,v,(.478 if u>5. else .478+FLOOR*2)*.5,.408,.41,.478)
        if k==SOUP:
            for v in (-2.336,2.528):put('Canopy',5.923,v,1.331,.123,.123,2.662)
            put('Fly',5.182,.092,2.937,1.82,5.034,.195)
        else:
            for j in [-1.,1.]:
                put('Display',a+.809,j*3.531,.776,.193,.193,1.549)

def install(s):
    for k,(x,y,d,w,eave,rise) in PLOTS.items():
        # Replace only the two surveyed blocks. Never compact the indices
        # used by saved route studies, pottery, roofs and western hillside.
        old=[o for o in s.things if o['mesh']=='BrewCourt' and o['folder']=='Courts' and
             abs(o['p'][0]-x)<.01 and abs(o['p'][1]-y)<.24]
        assert len(old)==1
        q=old[0]
        solids=[o for o in s.solids if o['name']=='Courtyard' and o['p'][:2]==q['p'][:2]]
        assert len(solids)==1,(k,solids)
        s.solids.remove(solids[0])
        q.update(p=(x,y,0.),scale=(1.,1.,1.),mesh=k,yaw=-90,folder='Copyists/Kitchens')
        s.put(k+'Service',(x,y,0.),-90,1,'Copyists/Kitchens',43)
        a,b,c=room(k)
        for u,v in [(-1.713,b-.69),(1.237,-b+.713),(a+.331,1.561),(a+.331,-1.561)]:
            s.glow(mark(k,u,v,c-1.027),275 if u>a else 469,3.813,2590 if k==BAKE else 3010)
        if k==SOUP:
            for v,size in [(.885,.427),(1.834,.298)]:s.put('Vapour',mark(k,-2.611,v,1.215),-90,size,'HotSoup',20,shadow=False)
            s.glow(mark(k,-2.14,1.349,.512),311,1.861,1890)
        else:
            s.put('Vapour',mark(k,-3.157,-2.662,1.37),-90,.339,'Supper',20,shadow=False)
            s.glow(mark(k,-2.173,-2.662,.593),417,2.352,1730)
