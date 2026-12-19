"""Cut the brothers' two-person silk over the moving sleeves and backs.

Offline fit, metres in the two animation rigs, centimetres in the yard.
Only the hoops ship. Their hems, threads and folds are dressed in the game.
"""
from lion_steps import first,second,points,np,Path
from scipy.ndimage import maximum_filter1d,gaussian_filter,minimum_filter1d
import json,hashlib

root=Path(__file__).resolve().parents[1]
cache=root/'QA'/'Kin'/'Patterns'
cache.mkdir(parents=True,exist_ok=True)
def shoulders(part,y):
    r,m,d=part()
    ix=np.unique(np.round(r.v,5),axis=0,return_index=True)[1]
    ix=ix[(r.v[ix,1]>.712)|(r.weight(r.names[2:13])[ix]>.39)]
    sha=hashlib.sha256()
    for a in (r.v,r.w,r.j,ix,m.P['pelvis'],*m.Q.values()):sha.update(np.ascontiguousarray(a))
    filename=cache/(r.name+sha.hexdigest()[:10]+'.npy')
    if filename.exists():p=np.load(filename)
    else:
        p=points(r.skin(m,ix)).astype('f')
        np.save(filename,p)
    p[:,:,1]+=y
    # The skirt covers the waist; the two pairs of legs remain visible.
    limb=np.isin(r.j[ix],np.arange(7,13))
    sleeve=(limb*r.w[ix]).sum(axis=1)>.62
    print(r.name,p.shape,filename.name,'sleeve',np.count_nonzero(sleeve))
    return p,d,sleeve
def measure():
    a,front,f=shoulders(first,0)
    b,back,g=shoulders(second,-132)
    return np.concatenate([a,b],axis=1),np.c_[front,back],np.r_[f,g]
def dress():
    v,s,arm=measure()
    x,y,z=v.transpose(2,0,1)
    n=len(s)
    k=40
    times=np.arange(n)[:,None]
    def silk(a,radius=1.62,step=1.75):
        return gaussian_filter(a,(step,radius),mode='nearest')
    # Build on 41 rails moving with the two torsos. The lion's mouth
    # protrudes over the leading edge; the tail covers the other selvage.
    nose=silk(y.max(1,keepdims=True))+5.3
    train=s[:,25:26]-132.-4.
    along=np.linspace(0.,1.,k+1)[None]
    run=nose+(train-nose)*along
    fraction=np.clip((nose-y)/(nose-train)*k,0.,k-.0001)
    slot=np.rint(fraction).astype('i')
    def peaks(field):
        grid=np.full_like(run,-np.inf)
        np.maximum.at(grid,(times,slot),field)
        return grid
    def above(a,floor):
        return maximum_filter1d(np.maximum(a,floor),5,axis=1)
    def read(a):
        ii=fraction.astype('i')
        r=a[times,ii]
        return r+(a[times,ii+1]-r)*(fraction-ii)
    # Keep the broad shape even where there is open air at the join.
    # Hinge points near both napes precede the flared tail.
    anchors=np.stack([s[:,:3],s[:,7:10],s[:,18:21]-(0,132,0),s[:,21:24]-(0,132,0),s[:,24:27]-(0,132,0)],1)
    anchors[:,0,2]-=22.
    anchors[:,-1,2]+=8.
    def reference(j):
        return np.stack([np.interp(a,b[::-1,1],b[::-1,j]) for a,b in zip(run,anchors)])
    ridge=reference(2)
    middle=reference(0)
    # A smooth top bridges the gap between the two performers. Do not
    # let elbow room depend on the nearest animation sample alone.
    top=silk(above(peaks(z),ridge-4.),2.13)+9.6
    top+=silk(above(peaks(z-read(top)+6.7),0.),1.)*1.62
    foot=np.maximum(21.,s[:,12,None]-26.3)*(1.-along)+np.maximum(21.,s[:,26,None]-41.9)*along
    # Leave the paired anklets in view. The front follows the jaw,
    # pulling up slightly when the mask rises.
    foot=silk(foot,1.5)+np.clip((s[:,2,None]-135.)*.123,0.,6.35)*(1.-along)**2
    reach=silk(np.maximum(peaks(np.where(arm,6.9-(z-read(foot)),-20.)),0.),1.1,.9)
    foot-=maximum_filter1d(reach,7,axis=1)
    # The nearly flat underside of the arms hangs well below the arch.
    # Measure the required radius on both sides, independently.
    depth=np.clip((read(top)-z)/28.,.048,1.)
    profile=np.sqrt(1.-(1.-depth)**3)
    bare=np.interp(along,[0.,.106,.27,.44,.58,.71,.88,1.],[13.,31.,32.,21.,26.,27.,23.,13.])
    def fit(sign,c):
        return peaks((sign*(x-read(c))+1.)/profile)
    left,right=[above(fit(sign,middle),bare) for sign in (1.,-1.)]
    c=silk(middle+.39*(left-right),2.1)
    rough=above(np.maximum(fit(1.,c),fit(-1.,c)),bare)
    width=silk(rough,1.85)+5.13
    before=(np.abs(x-read(c))/profile-read(width))
    width+=silk(above(peaks(before+3.97),0.),1.16)*1.247
    width+=silk(above(peaks(np.abs(x-read(c))/profile-read(width)+3.16),0.),.93)
    # The top of the leading hem is hidden in the papier-mache head.
    # Sculpt a small turned-under panel at each end in the game.
    width=np.round(width,3)
    clear=(read(width)-2.44)*profile-np.abs(x-read(c))
    low=z-read(foot)
    print('cuff floor',np.round(np.percentile(low[:,arm],[0,.1,5,50]),3),'arch min',round(float((read(top)-z).min()),3))
    print('raw and fitted',np.round(np.percentile(-before,[0,.1,5]),3),np.round(np.percentile(clear,[0,.1,5]),3))
    print('width',np.round(np.percentile(width,[0,.1,5,50,95,99,100]),2))
    data=np.stack([c,run,top,width,foot],axis=-1)
    print('frame delta',np.max(np.abs(np.diff(data,axis=0)),axis=(0,1)).round(2))
    assert np.all(np.isfinite(data)) and clear.min()>-.3
    assert float((read(top)-z).min())>2.7 and float(low[:,arm].min())>1.
    # Tenths of a mm are plenty for the resting shot.
    assert np.max(np.abs(data))<327.
    header=np.array([0x524E5553,n,k+1,5],'<u4')
    binary=header.tobytes()+np.rint(data*100).astype('<i2').tobytes()
    law=root/'Content/River/Data/Cloud.bin'
    law.write_bytes(binary)
    report={'skinVertices':list(v.shape),'timeSamples':n,'sampledClearanceCm':float(clear.min()),
        'upperClearanceCm':float((read(top)-z).min()),'armClearanceCm':float(low[:,arm].min()),
        'file':law.name,'sha256':hashlib.sha256(binary).hexdigest()}
    (root/'QA/Kin/Cloud.json').write_text(json.dumps(report,indent=2))
    return data
if __name__=='__main__':dress()
