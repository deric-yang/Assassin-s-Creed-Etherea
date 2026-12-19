"""Two Kingfishers greybox rehearsal. Physical frame, UE units converted to metres.
This pass checks conservative terrain, traffic and rider-centre clearances. A
separate pass after baking tests palms and the vertices of the new boat meshes.
"""
from halcyon import *
import canal,shelter
from pathlib import Path
from math import hypot
import itertools,hashlib
DATA=ROOT/'Content/River/Data'
KIT=json.loads((shelter.KIT/'kit.json').read_text())
CITY=json.loads((ROOT/'Design/city.json').read_text())

def bounds(k):
    points,_=shelter.glb(k,KIT[k])
    return points.min(axis=0).astype(float),points.max(axis=0).astype(float)
def projected(row):
    m=np.frombuffer(shelter.pose(**row),dtype='f4').reshape(4,4)
    a,b=bounds(row['mesh'])
    pts=np.array(list(itertools.product(*zip(a,b))))@m[:3,:3]+m[3,:3]
    return pts.min(axis=0),pts.max(axis=0)
def gap(a,b):
    return float(np.linalg.norm(np.maximum(0.,np.maximum(a[0]-b[1],b[0]-a[1]))))
def extent(i):
    x,y=KEELS[i]
    return (np.array([x-BEAM-.135,y+STERN-.105,WATER-.58]),
            np.array([x+BEAM+.135,y+LADDER+.164,WATER+HINGE+1.5]))
def site(i):
    # The hull and frame do not enter the existing collision and wharf band.
    x,y=KEELS[i]
    hero=extent(i)
    bank=[r for r in CITY['objects'] if r['p'][0]*x>0 and
          abs(r['p'][0])<12 and 40.<r['p'][1]<57. and r['mesh'] not in ('Reach','Drift','LeafDrift')]
    nearest=min((gap(hero,projected(r)),r['mesh']) for r in bank)
    assert nearest[0]>.17,nearest
    # Bounds are for solid gear. Sprays and foam are allowed to mingle.
    out=3.15+.09
    # Sine bound on heel for any yaw +/- 90, 1.3 degrees heel. Fore-and-aft pitch
    # does not increase x beyond a further 2 mm per 6 m. Allow 3 cm beyond that.
    bands={}
    for part,extra in [('Barge',0.),('Ferry',0.),('Tidegrain',0.),('Mast',.8),('TideSpar',.8)]:
        a,b=bounds(part)
        across=max(abs(a[1]),abs(b[1]))
        bands[part]=out+across+sin(radians(1.3))*(max(abs(a[2]),abs(b[2]))+extra)+.033
    lane=abs(x)-BEAM-.135-max(bands.values())
    assert lane>.552,(i,lane,bands)
    # Check the nearest bow of each moored vessel against the performance space.
    j=12+i
    b=canal.vessel(j,0.)
    v=bounds(b['hull'])
    limit=canal.QUAYS[j-8]+(1 if i==0 else -1)*(v[1][0]*b['s']+.061)
    impact=world(i,airborne(i,entry(i)))
    far=max(world(i,centre(i,t))[1] for t in np.linspace(entry(i),entry(i)+1.3,600))
    room=(hero[0][1]-limit if i==0 else limit-far-1.21)
    assert room>.393,(i,b,room)
    # Parabola and exact dimensions of the rigid trapeze. Probe the torso to
    # within half the arm span after release. Extended head/toes separately.
    c=np.arange(-12.5,14.,1./480)
    a=angle_track(i)
    v0_fit=float(a(0.,1))
    assert abs(v0_fit-v0(i))<2.1e-5
    angles=a(np.clip(c,-12.5,8.0))
    decks=HINGE-RADIUS*np.cos(angles[c<0])-DECK
    assert min(decks)>.257
    free=c[(c>=.145)&(c<entry(i))]
    A=np.array([centre(i,t) for t in free])
    barrel=np.array([stay(angle(i,t),GRIP) for t in free])
    R=np.array([rotate(facing(i,t)[0],0.,0.,1.) for t in free])
    head=np.linalg.norm(A+.832*R-barrel,axis=1)
    body=np.linalg.norm(A-barrel,axis=1)
    g_err=np.abs(np.diff(A,2,axis=0)*480**2+[0,0,G]).max()
    assert g_err<1e-7
    assert min(head)>.301 and min(body)>1.09,(min(head),min(body))
    assert all(np.isfinite(A.ravel()))
    # Clearance from the steps and the idle bar during approach. Body centre
    # is intended to pass BELOW the horizontal grip during the re-mount.
    T=np.linspace(entry(i)+.5,14.,1440)
    bar=np.array([stay(angle(i,t),GRIP) for t in T])
    swimmer=np.array([centre(i,t) for t in T])
    swim=float(np.linalg.norm(swimmer-bar,axis=1).min())
    assert swim>.907,swim
    return dict(name=['Amber','Azure'][i],lane_gap_m=lane,wharf_gap_m=nearest[0],wharf=nearest[1],landing=impact.tolist(),
                peak_m=float(airborne(i,peak(i))[2]),flight_s=entry(i),nearest_station_gap_m=room,foremost_centre_m=float(far),
                release_s=CAST[i],contact_s=CAST[i]+entry(i),angle_deg=float(degrees(theta0(i))),
                speed_rad_s=v0_fit,flight_head_bar_m=float(min(head)),flight_centre_bar_m=float(min(body)),
                return_centre_bar_m=swim,max_accel_residual_m_s2=float(g_err),test_hz=480)

def check_path():
    f=DATA/'HalcyonPath.bin'
    raw=f.read_bytes()
    magic,n,hz,count=struct.unpack('<4siii',raw[:16])
    assert magic==b'HAL1' and n==int(HZ*SPAN)+1 and hz==HZ and count==ROW
    a=np.frombuffer(raw[16:],dtype='<f4').reshape(n,2,count)
    r=max(abs((a[0,:,:14]-a[-1,:,:14])[:,0:7]).ravel())
    assert r<.00003
    # Interpolated motion exposed to all real frame rates, including hitches.
    err=np.zeros(ROW)
    for i in range(2):
        mid=(a[1:,i]+a[:-1,i])*.5
        exact=np.stack([sample(i,(k+.5)/hz-CAST[i]) for k in range(n-1)])
        err=np.maximum(err,np.abs(mid-exact).max(0))
    assert max(err[1:7])<.002 and max(err[7:9])<.1,err
    return dict(bytes=len(raw),frames=n,rate=hz,mm=float(1000*max(err[1:7])),degrees=float(max(err[7:9])),
                sha256=hashlib.sha256(raw).hexdigest())
def light():
    path=json.loads((DATA/'RiverPath.json').read_text())
    before=json.loads((ROOT/'QA/BeforeKingfishers.json').read_text())
    assert all(path[k]==before[k] for k in before if k not in ('lanterns','roofs'))
    # The earlier exported chart retained eight superseded standard houses
    # beneath the dedicated Peony, watch and dye-shop plans in RiverHUD.
    from town import Layout
    removed=[r for r in before['roofs'] if r not in path['roofs']]
    expected={(r['x'],round(r['y'],2)) for r in Layout().shops if r.get('replaced')}
    assert len(removed)==8 and all(tuple(r[:2]) in expected for r in removed),removed
    assert path['roofs']==[r for r in before['roofs'] if r not in removed]
    pts=[(a*.01,b*.01,f) for a,b,f in path['lanterns']]
    assert len(pts)==104
    assert [q[2] for q in pts]==[q[2] for q in before['lanterns']]
    active=[j for j,q in enumerate(path['lanterns']) if q!=before['lanterns'][j]]
    assert len(active)==13
    edge=min(site_gap(x,y,.408,.646) for x,y,_ in pts)
    lane=min(canal.clearance_margin(x,y) for x,y,_ in pts)
    assert edge>.133 and lane>.111
    assert all(abs(a-u)>.903 or abs(b-v)>1.406 for (a,b,f),(u,v,g) in itertools.combinations(pts,2))
    return dict(number=len(pts),adjusted=active,performance_m=edge,lanes_m=lane,obsolete_plots=removed)
def run():
    report=dict(sites=[site(i) for i in range(2)],lights=light(),track=check_path())
    out=ROOT/'QA/Halcyon/Space.json';out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report,indent=1))
    print(json.dumps(report))
if __name__=='__main__':run()
