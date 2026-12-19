"""Twenty lantern cranes. Right-handed arrays with the same numeric XYZ triples as UE.
X through the gate, Y downstream, Z up. Local X to beak, local Y to starboard.
Keys cover all articulated pieces and can be reopened in the Blender project.
"""
from pathlib import Path
import math, struct, hashlib, json, sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from math import pi
from town import ROOT
X,Y,Z=np.eye(3)
TAU=2*pi
DURATION=38
RATE=30
T=np.arange(DURATION*RATE+1)/RATE
DATA=ROOT/'Content/River/Data'
FILE=DATA/'RiverWings.bin'
META=DATA/'RiverWings.json'
K=1.20
CROWN=23.77351
END=18.254*.5-.416*10.721*.5+.041
PARTS=['StrawCrane','BowReed','BlackThroat','ScarletCap','InnerPort','OuterPort','InnerStarboard','OuterStarboard',
       'OnyxLeg','OnyxLeg','InkClaw','OnyxLeg','OnyxLeg','InkClaw']
def ease(t,a,b):
    s=np.clip((t-a)/(b-a),0.,1.)
    return s*s*(3.-2*s)
def stack(a,b,c):
    return np.stack(np.broadcast_arrays(a,b,c),axis=-1)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)
def eu(roll=0.,pitch=0.,yaw=0.):
    return Rotation.from_euler('xyz',stack(roll,-np.asarray(pitch),yaw)).as_matrix()
def along(R,v):return (R@np.array(v)[...,None])[...,0]
def orbiter(i):
    row,j=divmod(i,6)
    rate=[.402,.318,.445][row]
    a=(T-31.)*rate+(j+.134+.3*row)*TAU/6.+.057*np.sin(i*6.794)
    gather=(1.-ease(T,2+row*1.682,24.354+row*1.184))
    # Three flights arrive at different heights, then turn through the same rising column.
    rx=[11.63,15.47,9.17][row]+(.93+.49*row)*np.sin(2*a+1.51*row)
    ry=[13.4,16.7,12.36][row]+(1.37+.9*row)*np.cos(a*3.+1.131*row)
    h=[26.327,30.365,34.33][row]+.711*np.sin(a+.314*i)+.357*np.cos(1.701*a-i)
    # The outer arc remains clear of both approach paths until the two birds land.
    h+=[3.646,3.844,4.234][row]*ease(T,16.,20.)*(1.-ease(T,26.73,31.84))
    dx=(rx+44.*gather)*np.cos(a)
    dy=(ry+52.*gather)*np.sin(a)
    z=h+gather*(2.3*np.cos(2*a)+1.421*np.sin(3*a+i))
    return stack(56.18+dx,dy,z)
def leader(i):
    side=1. if not i else -1.
    delay=0. if not i else 2.951
    t=T-delay
    stamps=[0.,1.,2.6,4.62,6.939,9.373,11.13,13.66,15.8,18.,20.,22.,23.6,24.628,25.479,26.44]
    targets=[[0.,-43.8,-1.412],[0.,-43.41,-.986],[-.17,-39.849,-.479],[.051,-33.426,.685],
       [-.265,-24.031,5.228],[.179,-9.847,8.728],[.21,.896,10.736],[3.35,14.223,13.961],
       [11.21,19.742,15.942],[22.459,17.237,19.393],[33.42,13.437,21.915],
       [44.83,11.462,24.705],[52.81,10.592,26.251],[56.228,9.509,26.31],
       [57.446,7.759,25.683],[57.5,END,CROWN+.826*K]]
    if i:
        # The second follows the bridge, then approaches the opposite finial.
        for j in range(8,len(targets)):targets[j][1]*=-1
        targets[6]=[2.141,-1.476,11.337]
        targets[7]=[6.736,-13.481,15.703]
        targets[8]=[12.859,-19.113,18.189]
    q=CubicSpline(stamps,targets,bc_type='clamped')(np.clip(t,0,stamps[-1]))
    q[:,0]*=ease(t,7.948,10.818)
    if i:
        # A wider bow on the upstream turn keeps the trailing bird moving
        # through the apex. Below the mast heads both keep to the middle.
        knots=[7.948]+stamps[5:]
        bend=CubicSpline(knots,[0.,-1.82,2.141,9.251,13.612]+[v[0] for v in targets[9:]],bc_type='clamped')
        q[:,0]=bend(t.clip(knots[0],knots[-1]))
        q[:,1]-=8.*(1.-ease(t,-2.951,0.))
    return q
def base(i):
    return leader(i) if i<2 else orbiter(i-2)
def course(i):
    hero=i<2
    phase=.83*i+(.28*np.cos(8*i))
    t=T if i!=1 else T-2.951
    brake=ease(t,23.83,26.332) if hero else 0.
    sit=ease(t,26.36,27.73) if hero else 0.
    wake=ease(t,.011,1.472) if hero else 1.
    a=TAU*(t*(.782+.108*np.sin(i*3.921))+phase*.144+.034*np.sin(2.34*t+i))
    hold=ease(np.sin(1.412*t+phase),.38,.88)
    if hero:hold=hold*ease(t,5,8)*(1.-ease(t,22.45,24.))
    strength=.87-.69*hold
    # The two outer primaries change direction after the elbow. Shoulders and
    # centre of mass move oppositely. Glide along the river before the final flare.
    load=(1.-sit)
    inner=(strength*np.sin(a)+.172)*load+.267*brake-.601*sit
    outer=(.533*np.sin(a-.734)-.287)*strength*load+.128*brake
    sweep=(.056+.116*hold+.14*(1.-np.cos(a)))*load
    coord=base(i)
    coord[:,2]+=-.092*strength*np.sin(a-.37)*load*wake*(1.-brake)
    if hero:
        # Weight is taken through the stilts and released through the rump.
        coord[:,2]+=-.051*np.exp(-((t-26.601)/.19)**2)+.004*sit*np.sin(3.*t+i)
    vel=np.gradient(gaussian_filter1d(base(i),2.,axis=0),1/RATE,axis=0)
    hspeed=np.linalg.norm(vel[:,:2],axis=1)
    yaw=np.unwrap(np.arctan2(vel[:,1],vel[:,0]))
    pitch=np.arctan2(vel[:,2],np.maximum(hspeed,.02))*.684
    if hero:
        body=pi/2.
        yaw=body+(yaw-body)*ease(t,.47,1.722)
        spot=int((25.913+(2.951 if i else 0.))*RATE)
        angle=(-1 if not i else 1)*pi/2.
        aim=angle+TAU*round((yaw[spot]-angle)/TAU)
        yaw[spot:]=yaw[spot]
        yaw+=(aim-yaw)*ease(t,25.028,26.546)
        pitch=(pitch*ease(t,.513,2.107)*(1.-ease(t,23.311,25.16))+.369*brake-.237*sit)
    roll=-np.arctan(gaussian_filter1d(np.gradient(yaw,1/RATE)*hspeed,8)/9.81)
    bank=np.clip(roll,-.596,.596)+.064*np.sin(.672*t+phase)*load
    M=eu(bank,pitch+.042*np.sin(a+.32)*load,yaw)
    size=(.609+.591*ease(t,8.1,10.71))*(.014+.986*ease(t,.114,1.812)) if hero else (.807+.236*(.5+.5*np.cos(i*2.393)))*np.ones_like(t)
    return t,coord,M,size,inner,outer,sweep,sit,brake,a,load
def turn(first,second,f):
    turn=Rotation.from_matrix(first.transpose(0,2,1)@second).as_rotvec()
    return first@Rotation.from_rotvec(turn*f[:,None]).as_matrix()

def grip(i,side,k,t,hip,H,A,Q):
    # Pin three toes around the glazed ridge as the bird takes its weight.
    # The heel joint is behind the leg, opposite the beak.
    d=1. if not i else -1.
    heel=np.array([57.50+.062*d*side,d*6.983,CROWN])
    setdown=ease(t,25.324,26.26)
    dxy=hip-heel
    dxy[:,2]=0.
    target=heel+(1.-setdown[:,None])*(dxy+np.array([0.,-.244*d,0.]))
    target[:,2]=np.maximum(CROWN,hip[:,2]-.896+.003*side)
    delta=target-hip
    reach=np.clip(np.linalg.norm(delta,axis=1),.02,.764*k-.0002)
    axis=unit(delta)
    pole=d*Y
    perpendicular=unit(pole-axis*np.sum(axis*pole,axis=1,keepdims=True))
    leg=np.sqrt((.382*k)**2-(reach*.5)**2)
    mid=axis*reach[:,None]*.5
    upper=mid+perpendicular*leg[:,None]
    lower=mid-perpendicular*leg[:,None]
    def joint(u):
        a=unit(u)
        r=unit(np.cross(a,d*Y))
        return np.stack([a,r,np.cross(a,r)],axis=-1)
    weight=ease(t,25.014,26.064)
    foot=np.broadcast_to(eu(-side*.285,.210,-d*pi*.5+side*.236),Q.shape)
    return turn(H,joint(upper),weight),turn(A,joint(lower),weight),turn(Q,foot,weight)

def pose(i):
    t,o,M,k,inner,outer,sweep,sit,brake,a,load=course(i)
    pieces=[]
    def point(p,Q,d):return p+along(Q,d)*k[:,None]
    def add(p,Q):
        keys=Rotation.from_matrix(Q.copy()).as_quat()
        sign=np.r_[1.,np.cumprod(np.where(np.sum(keys[:-1]*keys[1:],axis=1)<0,-1.,1.))]
        pieces.append(np.column_stack([p*100.,keys*sign[:,None],k]))
    add(o,M)
    bob=.064*np.sin(a-.61)*load
    tilt=.097*np.cos(t*1.447+1.982*i)
    # A two-link curve through the black neck. Look forward during the descent.
    p=point(o,M,[.226,0,.069])
    Q=M@eu(0.,.032+bob+.142*brake+1.395*sit,tilt*.408)
    add(p,Q)
    p=point(p,Q,[.358,0.,-.014])
    Q=M@eu(0.,.197-bob-.229*brake+.721*sit,-.423*tilt)
    add(p,Q)
    p=point(p,Q,[.355,0.,.0])
    Q=M@eu(0.,-.009+.039*np.sin(t*2.77)-.309*brake+.111*sit,tilt+.197*sit*np.cos(2.657*t+i))
    add(p,Q)
    for d in (-1,1):
        joint=point(o,M,[.107,.184*d,.05])
        Q=M@eu(d*inner,-.057+.185*np.sin(a+.674)*load+.793*sit,d*(sweep+1.187*sit))
        add(joint,Q)
        wrist=point(joint,Q,[.051,.676*d,0.])
        R=Q@eu(d*outer,.133*np.sin(a-.331)*load-.266*sit,d*(.092*np.cos(a)*load+.177*sit))
        add(wrist,R)
    # Stilt legs draw forward before contact. At rest the feet are level and
    # the lane through the claws straddles the end tile.
    for s in (-1,1):
        hip=point(o,M,[-.078,.061*s,-.078])
        trailing=1.-brake
        leg=.042*np.sin(a+.4*s)*trailing
        H=M@eu(0.,-pi+.061+leg+brake*1.97-.464*sit,s*.061*trailing)
        A=M@eu(0.,-pi-.056+leg+brake*1.371+.087*sit,s*.032*trailing)
        Q=M@eu(0.,-.11*trailing-.316*brake+.184*sit,pi*trailing+.096*s)
        if i<2:H,A,Q=grip(i,s,k,t,hip,H,A,Q)
        add(hip,H)
        ankle=point(hip,H,[.382,0.,0.])
        add(ankle,A)
        claw=point(ankle,A,[.382,0.,0.])
        add(claw,Q)
    assert len(pieces)==len(PARTS)
    return np.stack(pieces,axis=1)

# Shot changes are hard cuts. Linear sub-frame solves within a shot use both
# world-space aim and eye, avoiding interpolation of wrapped camera angles.
CUTS=[0.,4.7,8.8,13.4,18.5,22.6,26.8,30.4,38.]
def camera(p):
    out=np.zeros((len(T),8))
    for j,t in enumerate(T):
        i=int(np.clip(np.searchsorted(CUTS,t,side='right')-1,0,len(CUTS)-2))
        f=(t-CUTS[i])/(CUTS[i+1]-CUTS[i])
        s=f*f*(3.-2*f)
        a=p[j,0,0,:3]*.01
        b=p[j,1,0,:3]*.01
        if i==0:
            eye=a+np.array([.013+.19*s,-6.57+2.959*s,-.112+.727*s])
            at=a+np.array([0.,.314,.116-.237*s])
            fov=51+7*s
        elif i==1:
            eye=a+np.array([.121+.316*s,3.36+.953*s,-.408+.725*s])
            at=a+np.array([0.,.205,-.11*s])
            fov=53.+5*s
        elif i==2:
            eye=np.array([-7.967+1.612*f,-5.16+5.23*f,6.619+3.104*f])
            at=.943*a+.057*np.array([.108,0.,6.71])+Z*.116
            fov=63.-7*s
        elif i==3:
            eye=a+np.array([-4.72-.732*s,-3.034-3.721*s,2.169-.182*s])
            at=a+.007*np.array([57.5-a[0],-a[1],27.-a[2]])
            fov=59.+4.*s
        elif i==4:
            at=.51*a+.49*b
            eye=at+unit(np.cross(a-b,Z))*(13.485-2.64*s)+Z*(23.19-3.85*s)
            fov=86.67-2.5*s
        elif i==5:
            eye=a+np.array([-5.41-1.18*f,3.527-4.63*s,.729-1.223*f])
            at=a+np.array([-.17,-.079,.09-.10*s])
            fov=62.-.2*s
        elif i==6:
            eye=b+np.array([-6.356-.12*s,3.355+.399*s,.842-2.531*s])
            at=b+np.array([.08,.174,.089-.21*s])
            fov=54.6+.72*s
        else:
            eye=np.array([5.34-2.611*s,-.706+.397*s,21.77-1.819*s])
            at=np.array([57.50,0.,28.211-1.194*s])
            fov=48.03+3.68*s
        out[j]=[*eye,*at,fov,i]
    return out

def ribbon():
    from passage import lamp_gap
    import random
    rng=random.Random(111216)
    result=[]
    for line,mid in enumerate((-41.68,39.3)):
        for n in range(54):
            for _ in range(2700):
                y=mid+rng.uniform(-14.521,14.43)
                x=rng.uniform(-.742,.742)
                if lamp_gap(x,y)<.16:continue
                if any(np.hypot(x-u,y-v)<.625 for u,v,_,_,_ in result):continue
                k=rng.uniform(.61,.857)
                phase=rng.uniform(0,TAU)
                on=rng.random()*.571+max(0.,abs(y+43.53)*.121) if not line else 5.61+abs(y-24.78)*.10+rng.random()*.71
                result.append([x,y,k,phase,on])
                break
            else:raise ValueError((line,n))
    return result
def save():
    import flight_truth as test
    p=np.stack([pose(i) for i in range(20)],axis=1)
    eyes=camera(p)
    rows=20*len(PARTS)+1
    raw=np.concatenate([p.reshape(len(T),rows-1,8),eyes[:,None,:]],axis=1).astype('<f4')
    assert np.isfinite(raw).all()
    from wing_screen import inspect
    coverage=inspect(p,eyes)
    assert all(r['margin']>.035 for r in coverage),coverage
    cloud=list(p.transpose(1,0,2,3))
    feet=[test.contact(raw[:,i*14:(i+1)*14].astype(float),i) for i in (0,1)]
    radius=test.birds_margin(cloud)
    assert radius[0]>.25,radius
    height=test.field()
    faces=[test.one(height,i,cloud[i]) for i in range(2)]
    for i,m in enumerate(faces):
        assert min(m['water'][0],m['mast'][0],m['low'][0])>.085,m
    cams=eyes[:,:3]
    gaps=cams[:,2]-test.get(height,cams)
    print('Camera clearance',min(gaps),T[gaps.argmin()])
    assert min(gaps)>.1
    path=FILE
    path.write_bytes(raw.tobytes())
    lights=ribbon()
    info=dict(meshes=PARTS,version=1,rate=RATE,frames=len(T),duration=DURATION,cast=20,parts=len(PARTS),stride=rows,
              cuts=CUTS,lights=lights,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    META.write_text(json.dumps(info,indent=1))
    (ROOT/'QA/FlightCheck.json').write_text(json.dumps(dict(camera_height_m=float(gaps.min()),
          distance_m=test.distance(cloud),grip=feet,shots16x9=coverage,clearance_m=radius,leaders=faces,**{k:v for k,v in info.items() if k!='lights'}),indent=1))
    print('Keys',raw.shape,path.stat().st_size,'lamps',len(lights),'margin',radius)
if __name__=='__main__':save()
