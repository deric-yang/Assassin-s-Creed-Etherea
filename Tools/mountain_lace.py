"""Plant on the actual ledges, in measured gaps in the cliff forest.
No meshes or tables are sampled at runtime. Measurements in global metres.
"""
from collections import Counter
from math import cos,sin,pi,degrees,atan2
import random
import numpy as np
from scipy.spatial import cKDTree
from west_scatter import surfaces

def samples():
    places=[]
    crowns=[]
    rock=[]
    for key in ('ScreeEast','ScreeWest','EasternEscarpment','WesternEscarpment'):
        # Use the whole, surveyed hillside for the random sequence.
        # quarter_plan rejects all placements inside the actual cut.
        for mat,p,tri in surfaces(key,survey=True):
            if mat=='Bark':
                crowns.append(p[::8])
                continue
            if mat not in ('MossySpur','CliffBand'):continue
            t=p[tri]
            c=t.mean(axis=1)
            # Island beyond splash areas, terrace walks and the footbridge
            # below the waterfall. Leave the open river valleys free.
            r=np.maximum(abs(c[:,0])-185.,abs(c[:,1])-250.)
            loc=((r>=4.15)&(r<=38.)&(c[:,2]>1.5)&(c[:,2]<42.)&
                 (abs(c[:,0])>35.)&~((c[:,0]<-183.)&(c[:,1]>48.)&(c[:,1]<141.)))
            c=c[loc];t=t[loc]
            v=np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0])
            twice=np.linalg.norm(v,axis=1)
            n=v/np.maximum(1.e-7,twice[:,None])
            rock.append(c)
            choice=(n[:,2]>.593)&(twice>.099)
            places.append(np.column_stack([c[choice],n[choice,2]]))
    return np.concatenate(places),np.concatenate(crowns),np.concatenate(rock)

def stands(w):
    p,shoot,outer=samples()
    bark=cKDTree(shoot[:,:2])
    ridge=cKDTree(outer[:,:2])
    rng=random.Random('West of the ferry, return in spring')
    u=rng.uniform
    open_space=bark.query(p[:,:2],distance_upper_bound=4.7)[0]
    indices=np.where(open_space>1.91)[0].tolist()
    rng.shuffle(indices)
    accepted=[]
    def exposed(x,y,z):
        near=ridge.query_ball_point([x,y],1.19)
        return len(near)>0 and outer[near,2].max()<z+.98
    for i in indices:
        x,y,z,h=p[i]
        if any((x-a)**2+(y-b)**2<8.2**2 for a,b in accepted):continue
        if not exposed(x,y,z):continue
        shore=max(abs(x)-185.,abs(y)-250.)
        facing=degrees(atan2(-y,-x))
        q=u(0.,1.)
        if h>.789 and open_space[i]>3.3 and q>.27:
            kind=rng.choice(['Windswept','AshThorn','AshThorn','CragPine'])
            size=u(3.7,6.43) if kind!='Windswept' else u(1.81,3.51)
        elif q>.39:
            kind=rng.choice(['PaleLedge','RiverStep','RivenShale','CragPine'])
            size=u(1.47,3.17) if kind!='CragPine' else u(3.18,5.93)
        elif h>.69 and shore<22.:
            kind='PearSprig'
            size=u(1.21,2.01)
        else:continue
        bury={'Windswept':.18,'AshThorn':.133,'PearSprig':.181,'CragPine':.2}.get(kind,.282)
        # The casting's base sits within the ledge. Slender plant roots
        # and the broad rock feet require different embed depths.
        w.bay(kind,(x,y,z-size*bury),facing+u(-65.,65.),(u(.861,1.24),u(.921,1.23),1.),size,
              103 if size>3.14 else 76,shore<19.,u(-4.,4.),u(-6.,6.))
        accepted.append((x,y))
        if size>3. and shore<22.:
            # Neighbours sit on their own distinct triangles.
            edges=ridge.query_ball_point([x,y],2.416)
            rng.shuffle(edges)
            for j in edges[:37]:
                a,b,c=outer[j]
                if (x-a)**2+(y-b)**2<1.02 or abs(c-z)>.751 or not exposed(a,b,c):continue
                w.bay(rng.choice(['SpringReed','PearSprig']),(a,b,c-.173),facing+u(-36.,42.),h=u(.85,1.522),r=56,shadow=False)
                break
        if len(accepted)>=274:break
    print('BIAN ledges',len(accepted),len(indices))
    assert len(accepted)>=103

def coat(w):
    # The framed roundels are always on an exposed return. Corbels mount
    # along the post, not across the open bays. Their iron tang is hidden.
    import town,placement,house_dress
    from math import radians
    city=town.Layout()
    things=placement.Scheme(city).things
    # Young shoots between the banks. Keep every old trunk with a hull.
    # Replace only marked, non-blocking bamboo clumps. The original root
    # is used as the key as well as the contact measurement.
    from dyke_ground import slope
    rng=random.Random('Field reed, wild pear')
    for b in things:
        if b['folder']!='Fen/Wood' or b['mesh']!='Thicket':continue
        x,y,z=p=b['p']
        if rng.random()>.291:continue
        gx,gy=slope(x,y,.37)
        grade=np.hypot(gx,gy)
        if grade>1.01:continue
        heading=degrees(atan2(gy,gx))
        phase=b['yaw']
        pitch=degrees(atan2(grade,1.))
        root=b['scale'][0]
        h=b['scale'][2]
        if grade>.39 and rng.random()<.67:
            key=rng.choice(('RiverStep','RivenShale','PaleLedge'))
            face=heading+180.
            height=1.56*root
            tilt=-.57*pitch
        elif root<.461 and rng.random()<.61:
            key='SpringReed'
            face=heading
            height=1.895*root
            tilt=.783*pitch
        else:
            key=rng.choice(['PearSprig','Windswept','Windswept','AshThorn'])
            height=(3.551 if key=='AshThorn' else 2.336)*root
            face=phase
            tilt=0.
        w.row('bud',key,p,face,(1.,rng.uniform(.79,1.041),1.),height,66,key!='SpringReed',tilt)
    index=0
    for key,x,y,z,a,dx,dy,dz,_,_ in house_dress.author(things,city.shops):
        def pos(u,v,h):return placement.local((x,y,z),a,dx*u,dy*v,h)
        if key=='ReturnLeaves0':
            if index%3==0:
                w.bay('Moonsill',pos(.177,0.,1.153),a,(1.,dy,1.),1.581,40)
            elif index%3==1:
                w.bay('LimePot',pos(.218,0.,.005),a-13,h=.482,r=29)
            index+=1
        elif key in ('ReturnLeaves1','ReturnLeaves2') and index%3==1:
            w.bay('RoofClimber',pos(.093,1.875,-.067),a,(.71,.618,.993),3.089,43)
            index+=1
        elif key=='ReturnLeaves1':
            if index%2==1:w.bay('BloomUrn',pos(.207,-2.5,1.239),a+42.,h=.453,r=29)
            index+=1
    # Curved front end of the rung is in local -Y on the casting.
    j=0
    ridge={}
    for b in things:
        if not (b['folder'].startswith('Shops/') and b['mesh'].startswith('Shop')):continue
        dx,dy,dz=b['scale'];a=b['yaw']
        def pos(u,v,h):return placement.local(b['p'],a,dx*u,dy*v,h)
        if j%4 in (0,1):
            for sign in (-1,1):
                w.bay('GiltLion',pos(4.474,4.01*sign,2.201),a+90.,(1.,dx,1.),.69,35)
        if b['mesh'] in ('Shop2_1','Shop2_4','Shop2_6'):
            k=b['mesh']
            if k not in ridge:
                v=np.concatenate([v for s,v,t in surfaces(k)])
                crest=v[v[:,2]>v[:,2].max()-.045]
                ridge[k]=float(crest[:,1].max()),float(crest[:,2].max())
            end,level=ridge[k]
            for s in (-1,1):w.bay('ShopHood',pos(0.,s*(end-.29),level-.203),a+(180 if s>0 else 0),(.787,.92,1.),.565,57)
        j+=1
    print('BIAN shop ornaments',j,index)

def author(w):
    w.enter(0)
    mark=len(w.rows)
    coat(w)
    stands(w)
    print('BIAN new features',Counter(row.split()[1] for row in w.rows[mark:]))
