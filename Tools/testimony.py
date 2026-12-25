"""Measure left/right palmar contact on the original witness meshes.
Units are centimetres in the skeletal mesh bind frame, ordered XYZ as in UE.
Run from the project with the unstripped, prepared (Mien) rig files.
"""
import os, argparse
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from stride_rig import Rig, SIGN, ROOT
import numpy as np
from scipy.spatial.transform import Rotation

CAST=('InkMaster','Woodworker','Merchant','Herbalist','RiverElder','Embroiderer')
def measure(r,s,d):
    k='hand_'+s
    ix=r.weight([k])>.92
    orig=(r.v-r.P[k])[:,[0,2,1]]*100.
    v=orig[ix]
    ext=v[:,0]*d
    h=v[(ext>ext.max()*.22)&(ext<=ext.max()*.94)]
    # Include a weak horizontal prior to ignore separated thumbs.
    X=np.c_[h[:,:2],np.ones(len(h))]
    fit=np.linalg.solve(X.T@X+np.diag([90,90,0]),X.T@h[:,2])
    z=np.array([-fit[0],-fit[1],1.])
    z/=np.linalg.norm(z)
    y=np.cross(z,[1.,0.,0.])
    y/=np.linalg.norm(y)
    x=np.cross(y,z)
    basis=np.column_stack([x,y,z])
    hand=v@basis
    mid=np.median(hand[:,1])
    span=np.max(hand[:,0]*d)
    # Include triangle interiors to measure a narrow contact against a paper edge.
    tri=orig[r.tri[np.all(ix[r.tri],axis=1)]]
    density=9
    bary=np.array([(i,j,density-i-j) for i in range(density+1)
                   for j in range(density-i+1)]) / density
    points=(bary@tri).reshape(-1,3)
    centre=(np.abs(hand[:,1]-mid)<2.84)&(np.abs(hand[:,0]*d-span*.52)<2.513)
    near=hand[centre]
    assert len(near)>=16 and 13<span<24
    return points,near.mean(0)@basis.T,basis

def unit(a):
    return a/np.linalg.norm(a)

# A side view of each solid, in the same local cm as RiverTestimony.cpp.
def envelope(item,p):
    x,y,z=p.T
    if item=='TabletProof':
        return np.where((abs(y)<.241)&(abs(z)<10.81),14.25,-np.inf)
    if item=='LacquerSeal':
        r=np.interp(z,[-3.5,-3.1,-2.82,-1.85,-.57,.48,1.67,2.8,3.18,3.48],
                    [3.4,4.36,4.64,5.8,6.47,6.51,6.18,4.52,3.97,2.08])
        return np.where((abs(y)<r)&(abs(z)<3.5),np.sqrt(np.maximum(.0,r*r-y*y)),-np.inf)
    if item=='Filament':
        # Two flattened silk knots, with the frayed length between them.
        radial=1.-(y/1.06)**2-(z/1.52)**2
        return np.where(radial>=0,5.45+1.52*np.sqrt(np.maximum(radial,.0)),-np.inf)
    if item=='Coin':
        r=np.hypot(x/12.2,y/8.35)
        t=np.interp(r,[.0,.81,1.],[-1.10,-1.10,.38])
        return np.where(r<=1.,t,np.inf)
    if item=='CricketFlask':
        r=np.interp(z,[-9.,-7.3,-5.1,-1.7,1.51,3.91,6.37,7.83,10.4,13.34,15.85,17.1],
                    [4.8,6.7,7.55,7.84,7.09,5.8,3.76,3.45,5.16,5.53,4.45,3.73])+.083
        return np.where((abs(y)<r)&(z>=-9)&(z<=17.1),np.sqrt(np.maximum(.0,r*r-y*y)),-np.inf)
    if item in ['TableMirror','StageGong']:
        r,low,high=(10.08,-1.134,1.18) if item=='TableMirror' else (13.325,-1.75,.72)
        return np.where((abs(z)<r)&(y>low)&(y<high),
                        np.sqrt(np.maximum(.0,r*r-z*z)),-np.inf)
    depth=1.221 if item=='PromptBook' else .316
    return np.where((abs(y)<depth)&(abs(z)<13.91),9.64,-np.inf)

def vec(a):
    return 'FVector('+','.join('%.5f'%x for x in a)+')'

def cast(r,s,d,item,data):
    cloud,mid,basis=data
    dish=item=='Coin'
    jar=item=='CricketFlask'
    # Keep the thumb clear of the edges while including it in the surface
    # check. Both the crease and the back of the hand differ by speaker.
    level={'TabletProof':-2.9,'Filament':0.,'LacquerSeal':-.27,'Coin':-1.1,'Roll':-6.18,'CallingCard':-6.01,'StageGong':-4.06,
           'PromptBook':-6.1,'CricketFlask':(1.27 if d>0 else -2.36),'TableMirror':-4.11}[item]
    q=Rotation.from_matrix(basis).as_rotvec()
    align=Rotation.from_rotvec(-.76*q).as_matrix()
    rise,across,cup=(.237,.46,6.7) if dish else (.42,.27,.09) if jar else (.392,.224,.131)
    if item in ['Filament','LacquerSeal','TabletProof']:
        rise,across,cup=(.48,.28,.185) if item=='TabletProof' else (.59,.43,.201)
    x=unit(np.array([-across, d, rise*d]))
    y=unit(np.cross(np.array([d,.058,-cup]),x))
    post=np.column_stack([x,y,np.cross(x,y)])@align
    centre=np.array([9.13*d if dish else 0.,-.54 if not dish else .72,level])
    v=(cloud-mid)@post.T+centre
    if dish:
        step=envelope(item,v)-v[:,2]
        idx=step.argmin()
        v[:,2]+=step[idx]+.071
    else:
        step=envelope(item,v)-v[:,0]*d
        idx=step.argmax()
        v[:,0]+=d*(step[idx]-.076)
    target=v[idx].copy()
    # At 43 degrees the wrist is stopped by the forearm. Give the
    # compressed side of the hand a little room at the curved surfaces.
    if dish:target[2]-=.367 if d>0 else .062
    else:
        trim={'TableMirror':(.223,.141),'StageGong':(.138,.019),'CricketFlask':(.221,0.)}
        target[0]+=d*trim.get(item,(0.,0.))[int(s=='r')]
    pad=cloud[idx]
    assert np.isfinite(target).all()
    assert np.linalg.norm(v.mean(0)-target)<11.
    quat=Rotation.from_matrix(post).as_quat()
    print(item,s,'pin',target.round(1),'pad',pad.round(1),'wrist',(target-post@pad).round(1))
    return '        {TEXT("'+item+'"),'+str(int(s=='r'))+','+vec(pad)+','+vec(target)+',FQuat('+','.join('%.9f'%x for x in quat)+')},'

def build():
    lines=['// Generated by Tools/testimony.py from the original Mien hands.']
    for name,items in zip(CAST,[['CallingCard'],['Roll'],['PromptBook','TableMirror','StageGong'],['Coin'],['CricketFlask'],['TabletProof','LacquerSeal','Filament']]):
        r=Rig(name,'Mien')
        for s,d in SIGN.items():
            data=measure(r,s,d)
            for item in items:lines.append(cast(r,s,d,item,data))
    return ('\n'.join(lines)+'\n').encode()
if __name__=='__main__':
    dest=ROOT/'Source/Bianjing/RiverPalmar.inl'
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify',action='store_true')
    b=build()
    if p.parse_args().verify:assert b==dest.read_bytes()
    else:dest.write_bytes(b)
