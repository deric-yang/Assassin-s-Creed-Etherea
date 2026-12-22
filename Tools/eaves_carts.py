"""Bake delivery roads. Coordinates, widths and depot distances in metres.
Keep rear wheels tangent to the road. The animal follows the traced hitch point,
not a scaled version of the axle's path. This is also the animation clock.
"""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline
from town import Layout
ROOT=Path(__file__).resolve().parents[1]

# (axle x,y, half carriageway) in the outward direction, stopping berths
# given independently in each direction. Six metres clear the side arch.
ROUTES=[
 ('Silk',[(48.2,-.25,1.81),(53.1,-.25,1.81),(59,.13,1.54),(68,.12,1.32),(78,-.08,1.43),
           (87,-.32,1.77),(96,0,1.43),(103,.32,1.47),(111,-.33,1.87),(117,.23,1.82),(123,.23,1.82)],
          [[67,86,109,120],[118,100,78,51]]),
 ('Salt',[(38,-35.52,1.31),(42,-35.52,1.31),(46,-36.04,1.1),(55,-36,1.05),(62,-36,1.07),
           (73,-36.8,1.47),(82,-36.76,1.18),(91,-36.52,1.45),(103,-36.49,1.21),(111,-36.23,1.25),(117,-36.71,1.63),(124,-36.71,1.63)],
          [[45,72,88,121],[110,97,70,39]]),
 ('Dyers',[(-65.,-17.55,2.01),(-61.,-17.55,2.01),(-58.4,-16.73,1.76),(-56.4,-14.84,1.61),
           (-55.73,-12.54,1.35),(-55.83,-9.1,1.16),(-55.877,-6.1,1.19),(-55.11,-3.45,1.33),
           (-51.44,-.91,1.46),(-47.1,-.15,1.68),(-43.9,.06,1.69),(-40.15,.06,1.69)],
          [[-60,-48,-41],[-43,-49,-61]])]

def bake(tag,points,berths):
    pole=2.298 if tag=='Salt' else 3.031
    points=np.array(points)
    way=points[:,:2]
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(way,axis=0),axis=1))]
    curve=CubicSpline(d,points,bc_type=((1,[1,0,0]),(1,[1,0,0])))
    tick=np.linspace(0.,d[-1],int(d[-1]*30))
    mid=curve(tick)
    vec=curve(tick,1)[:,:2]
    vec/=np.linalg.norm(vec,axis=1)[:,None]
    side=np.column_stack((-vec[:,1],vec[:,0]))*mid[:,2:3]
    legs=[mid[:,:2]-side,(mid[:,:2]+side)[::-1]]
    def around(start,end):
        # Clothoid-like steering eases into/out of the turn over a third of
        # its length. The end of the turn remains exactly tangent to the road.
        u=(np.arange(400)+.5)/400
        k=np.minimum(u,1-u)
        f=.309
        angle=np.pi*np.where(k<f,.5*k*k/f,k-.5*f)/(1-f)
        a=np.where(u>.5,np.pi-angle,angle)
        step=np.column_stack((np.cos(a),np.sin(a)))
        return start+np.cumsum(step,axis=0)[:-1]*(end[1]-start[1])/step[:,1].sum()
    path=np.concatenate([legs[0],around(legs[0][-1],legs[1][0]),legs[1],around(legs[1][-1],legs[0][0]),legs[0][0:1]])
    path[-1]=path[0]
    roll=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    c=CubicSpline(roll,path,bc_type='periodic')
    samples=np.linspace(0.,roll[-1],int(roll[-1]/.064)+1)
    axle=c(samples)
    # Finite wheelbase steering. Average the local chord, suppressing tiny
    # curvature spikes at the joint between the spline and a turn.
    def tangent(t):
        tt=(t+np.linspace(-.285,.285,13)[:,None])%roll[-1]
        v=c(tt,1).mean(axis=0)
        return v/np.linalg.norm(v,axis=1)[:,None]
    forward=tangent(samples)
    yaw=np.unwrap(np.arctan2(forward[:,1],forward[:,0]))
    hitch=axle+forward*pole
    b=np.gradient(hitch,axis=0)
    bend=np.arctan2(b[:,1],b[:,0])-yaw
    bend=np.arctan2(np.sin(bend),np.cos(bend))
    bend[0]=bend[-1]=(bend[0]+bend[-1])*.5
    travel=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(hitch,axis=0),axis=1))]
    stops=[]
    for i in range(2):
        for x in berths[i]:
            j=np.argmin(abs(axle[:,0]-x)+1000*((samples>roll[-1]*.5)!=i))
            stops.append(round(travel[j]*100,1))
    # A stable centerline keeps pedestrians on their present verge, even when
    # the animal swings out. At either terminal first clear the whole fan.
    from scipy.spatial import cKDTree
    nearest=cKDTree(mid[:,:2]).query(axle)[1]
    raw=np.column_stack((axle*100,yaw,bend,samples*100,travel*100,
                         mid[nearest,:2]*100,vec[nearest],mid[nearest,2]*100))
    print(tag,len(samples),round(travel[-1],1),'m, max angle',round(np.rad2deg(abs(bend).max()),1),stops)
    return dict(stops=stops,rows=raw.round(6).tolist())

def survey(tag,route):
    # Broad phase against the city authoring plan. In-engine tests below
    # also cover dynamic NPCs and components created outside Layout.
    raw=np.asarray(route['rows'])
    big=tag!='Salt'
    pole=3.031 if big else 2.298
    a=raw[:,:2]*.01
    bearing=raw[:,2]
    d=np.column_stack((np.cos(bearing),np.sin(bearing)))
    tests=[(a,bearing,1.22 if big else .79,.89 if big else .62),
           (a+pole*.609*d,bearing,.372*pole,.49 if big else .38),
           (a+pole*d,bearing+raw[:,3],.88 if big else .74,.36 if big else .28)]
    samples=[]
    from placement import Scheme
    town=Layout()
    for row in town.boxes+[dict(item,block=True) for item in Scheme(town).solids]:
        x,y,z=row['p'];w,h,t=row['size']
        if z-t*.5>2.11 or z+t*.5<.17 or not row['block']:continue
        if not ((abs(a[:,0]-x)<w/2+h/2+5.)&(abs(a[:,1]-y)<w/2+h/2+5.)).any():continue
        samples.append((row['name'],x,y,np.deg2rad(row['yaw']),w*.5,h*.5))
    for i,(p,ang,l,r) in enumerate(tests):
        gaps=[]
        for name,x,y,v,b,k in samples:
            dx,dy=(p-[x,y]).T
            C,S=np.abs(np.cos(v-ang)),np.abs(np.sin(v-ang))
            sep=np.maximum.reduce([abs(dx*np.cos(v)+dy*np.sin(v))-b-(C*l+S*r),
                                abs(dy*np.cos(v)-dx*np.sin(v))-k-(C*r+S*l),
                                abs(dx*np.cos(ang)+dy*np.sin(ang))-l-(C*b+S*k),
                                abs(dy*np.cos(ang)-dx*np.sin(ang))-r-(C*k+S*b)])
            j=sep.argmin()
            gaps.append((float(round(sep[j],3)),name,p[j].round(1).tolist()))
        print(i,sorted(gaps)[:2])
        assert min(gaps)[0]>.14, (tag,i,min(gaps))
if __name__=='__main__':
    routes={}
    for key,points,b in ROUTES:
        routes[key]=bake(key,points,b)
        survey(key,routes[key])
    (ROOT/'Content/River/Data/Harness.json').write_text(json.dumps(routes,separators=(',',':'))+'\n',encoding='utf-8')
