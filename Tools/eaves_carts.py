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
           (73,-36.8,1.47),(82,-36.76,1.18),(91,-36.52,1.45),(103,-36.49,1.21),(111,-36.72,1.17),(117,-36.88,1.47),(124,-36.71,1.63)],
          [[45,72,88,121],[110,97,70,39]]),
 ('Dyers',[(-65.,-17.55,2.01),(-61.,-17.55,2.01),(-58.4,-16.73,1.76),(-56.4,-14.84,1.61),
           (-55.27,-12.54,1.36),(-55.02,-9.1,.83),(-55.09,-6.23,.77),(-54.89,-4.33,.83),
           (-53.48,-2.01,1.19),(-51.03,-.78,1.47),(-47.1,-.15,1.68),(-43.9,.06,1.69),(-40.15,.06,1.69)],
          [[-60,-48,-41],[-43,-49,-61]])]

# Divergence and rejoin on the axle line, control points in the alley
# and unloading locations on this itinerary. In the market the two
# passes share the narrow neck between a porch and the bamboo. The
# dyer's cart makes a delivery through the west gate to the pagoda,
# returning to its depot after it passes the gate a second time.
ALLEYS={
 'Silk': (96.08,119.46,
          [(104.1,1.61),(100.62,1.89),(98.36,3.92),(97.85,7.24),(97.95,11.36),
           (97.983,14.88),(98.425,17.90),(100.87,19.52),(106.9,18.78),(112.,18.32),(118.,18.36),
           (121.66,18.33),(125.19,19.01),(126.37,21.63),(124.75,23.99),(122.34,23.86),
           (119.69,21.58),(116.85,19.8),(113.41,19.6),(107.11,20.12),(104.46,20.03),
           (101.38,19.86),(99.092,18.17),(97.844,15.33),(97.89,11.24),(97.89,7.78),(97.62,5.27),(95.71,2.46),(92.65,1.56)],
          [(67,-1.2),(86,-2.),(109,-2.),(119,2.),(97.95,11.),(115.,18.),(109,20.),(82,1.),(51,1.6)]),
 'Salt': (81.75,156.84,
          [(123.49,-38.21),(126.23,-37.28),(127.89,-34.77),(128.22,-31.75),
           (128.28,-26.46),(128.1,-23.16),(126.98,-20.72),(124.33,-19.67),
           (119.,-19.62),(111.,-19.34),(102.,-19.57),(95.,-19.81),
           (85.,-19.4),(77.,-19.66),(70.35,-19.61),(66.83,-20.34),
           (65.21,-22.63),(64.98,-25.78),(65.07,-30.77),(64.19,-33.61)],
          [(45,-37.),(72,-38.),(88,-38.),(121,-38.2),(128.,-27.),(104.,-19.5),(75.,-19.6),(39.,-34.)]),
 'Dyers': (76.9,None,
          [(-64.22,-15.24),(-67.84,-14.27),(-70.48,-13.49),(-73.,-13.33),
           (-78.86,-12.32),(-88.88,-11.37),(-99.35,-10.74),(-111.,-9.74),(-119.05,-8.64),
           (-123.6,-7.42),(-126.29,-7.19),(-128.72,-8.36),(-129.18,-10.38),(-127.32,-12.43),
           (-124.11,-12.53),(-120.02,-11.77),(-109.05,-12.39),(-98.28,-13.11),(-88.15,-13.97),
           (-79.,-14.52),(-75.08,-14.28),(-72.7,-14.15),(-70.13,-15.39),(-68.38,-18.28)],
          [(-60.,-19.),(-48.,-1.72),(-41.,-1.7),(-49.,1.5),(-78.,-12.25),(-103.,-10.4),(-124.,-7.3),(-116.,-11.8),(-91.,-13.7)])
}

def alley(tag,route):
    """Follow a second delivery list via the back lanes, using the same
    approach to the depot. The engine changes waybills only while parked."""
    pole=2.298 if tag=='Salt' else 3.031
    source=np.array(route['rows'])
    start,end,inner,calls=ALLEYS[tag]
    i=np.argmin(abs(source[:,4]-100*start))
    j=len(source)-1 if end is None else np.argmin(abs(source[:,4]-100*end))
    # Entry/exit picked in metres on the original axle line. Only replace
    # the road between these chainages. Preserve the original seam exactly.
    p=np.array([source[i,:2]*.01,*inner,source[j,:2]*.01])
    arcs=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    a=source[[i,j],2]
    unit=np.column_stack((np.cos(a),np.sin(a)))
    c=CubicSpline(arcs,p,bc_type=((1,unit[0]),(1,unit[1])))
    time=np.linspace(0.,arcs[-1],round(arcs[-1]/.064)+1)
    axle=c(time)
    d=c(time,1)
    # A clamped cubic matches the axle tangent, but not the direction
    # the animal is pulling: hitch angle = atan(pole * curvature). Match
    # the second derivative at each join as well. This compact quintic
    # correction has zero position, slope and curvature at the far end.
    for at,sign,index,direction in ((0,1,i,unit[0]),(-1,-1,j,unit[1])):
        u=(time-time[at])*sign
        length=5.6
        decay=np.maximum(0.,1.-u/length)
        normal=np.array([-direction[1],direction[0]])
        correction=normal*(np.tan(source[index,3])/pole-normal@c(time[at],2))
        axle+=.5*(u*u*decay**3)[:,None]*correction
        d+=sign*(u*decay**2*(1.-2.5*u/length))[:,None]*correction
    forward=d/np.linalg.norm(d,axis=1)[:,None]
    yaw=np.unwrap(np.arctan2(forward[:,1],forward[:,0]))
    yaw+=np.round((a[0]-yaw[0])/(np.pi*2))*np.pi*2
    hitch=axle+forward*pole
    b=np.gradient(hitch,axis=0)
    bend=np.arctan2(b[:,1],b[:,0])-yaw
    bend=np.arctan2(np.sin(bend),np.cos(bend))
    bend[[0,-1]]=source[[i,j],3]
    assert abs(yaw[-1]-a[1])<.00001 and abs(bend).max()<.96,tag
    if tag=='Dyers':
        assert np.count_nonzero(np.diff(axle[:,0]<-73.))==2 and axle[:,0].min()<-125.,tag
    def lengths(points):
        return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    interior=np.column_stack((axle*100,yaw,bend,lengths(axle)*100,lengths(hitch)*100,
                              axle*100,forward,np.zeros(len(time))))
    interior[:,4:6]+=source[i,4:6]
    tail=source[j:].copy()
    tail[:,4:6]+=interior[-1,4:6]-tail[0,4:6]
    out=np.concatenate((source[:i+1],interior[1:-1],tail))
    calls=[np.argmin(np.linalg.norm(out[:,:2]*.01-u,axis=1)) for u in calls]
    stops=out[calls,5].round(1)
    assert (np.diff(stops)>0).all() and (np.diff(out[:,5])>0).all()
    print(tag,len(out),round(out[-1,5]*.01,1),'m; branch steering',round(np.rad2deg(abs(bend).max()),2),
          'peak rate',round(np.max(abs(np.diff(bend)))*180/np.pi/.064,1),'deg/m')
    return dict(stops=stops.tolist(),rows=out.round(6).tolist())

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
    print(tag,len(samples),round(travel[-1],1),'m, max angle',round(np.rad2deg(abs(bend).max()),1),list(map(float,stops)))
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
    # Compare each segment of the actual baked path with the tangent
    # interpolated in the game. Check the *moving* yoke, not just the
    # rear axle. Both are measured before any stops or pauses.
    for label,trace,heading in (('axle',a,bearing),('hitch',a+pole*d,bearing+raw[:,3])):
        step=np.diff(trace,axis=0)
        angle=np.arctan2(step[:,1],step[:,0])-.5*(heading[1:]+heading[:-1])
        slip=np.abs(np.rad2deg(np.arctan2(np.sin(angle),np.cos(angle))))
        assert slip.max()<.6,(tag,label,slip.max(),slip.argmax())
        print(label,'max misalignment (degrees)',round(float(slip.max()),3))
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
        routes[key+'Back']=alley(key,routes[key])
        survey(key,routes[key+'Back'])
    (ROOT/'Content/River/Data/Harness.json').write_text(json.dumps(routes,separators=(',',':'))+'\n',encoding='utf-8')
