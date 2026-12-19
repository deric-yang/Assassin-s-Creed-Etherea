"""Compact lower hull of the courier boots for the runtime contact solver.
Choose support samples on the original skin across foot poses and slopes.
"""
from stride_rig import *
def support(r,s):
    full=r.sock[s]
    full=full[r.v[full,1]<.042]
    hist=[];lookup=[]
    for k in ['Walk','Jog','Run','Rest','Land','Tuck']:
        m=r.read(k)
        xyz=r.skin(m,full);xyz-=m.P['foot_'+s][:,None]
        dirs=unit(np.array([[x,1.,z] for x in (-.52,-.24,.0,.24,.52) for z in (-.67,-.236,0.,.236,.67)]))
        v=(xyz@dirs.T).transpose(0,2,1).reshape(-1,len(full))
        v=np.concatenate([v,(v[:-len(dirs)]+v[len(dirs):])*.5])
        hist.append(v-v.min(axis=1,keepdims=True))
        lookup.extend([k]*len(v))
    loss=np.concatenate(hist,axis=0)
    # Greedy worst-view correction. One vertex suffices in each support zone.
    keep=[]
    residual=np.full(len(lookup),1.)
    # A sub-millimetre height error can pick a different end of the
    # heel during a turn. Keep the exact extrema of these samples,
    # including the mid-frame directions between heel and toe strike.
    while residual.max()>.000002:
        row=np.argmax(residual)
        hit=np.argmin(loss[row])
        if hit in keep:raise ValueError(hit)
        keep.append(hit)
        residual=np.minimum(residual,loss[:,hit])
    which=full[keep]
    toe=r.weight(['ball_'+s])[which]
    if (r.weight(['foot_'+s])[which]+toe).min()<.99999:raise ValueError('unexpected weights')
    print(s,len(keep),'max observed height error mm',round(residual.max()*1000,3))
    v=r.v[which][:,[0,2,1]]*100.
    return ['        {%.4ff,%.4ff,%.4ff,%.5ff},'%(*pos,w) for pos,w in zip(v,toe)]
def footprint(r,s):
    """Interior vertices near a break in grade. A convex support point
    alone can miss the top of a step midway between heel and toe."""
    ids=r.sock[s]
    ids=ids[r.v[ids,1]<.042]
    basis=r.v[ids][:,[0,2,1]]*100.
    weight=r.weight(['ball_'+s])[ids]
    assert np.allclose(r.weight(['foot_'+s])[ids]+weight,1.,atol=.00001)
    return ['        {%.4ff,%.4ff,%.4ff,%.5ff},'%(*pos,w) for pos,w in zip(basis,weight)]

def gaiter(r,s):
    # Vertical edges can strike the laced boot above the heel, where
    # support extrema alone do not reproduce the dressed silhouette.
    full=r.sock[s]
    keep=set()
    def profile(xyz):
        for a in xyz:
            low=a[:,1].min()
            order=np.argsort(a[:,1])
            order=order[a[order,1]<low+.219]
            for sign in (1.,-1.):
                best=-1.e4
                for index in order:
                    projection=a[index,2]*sign
                    if projection>best+.00065:
                        best=projection
                        keep.add(int(index))
    for k in ['Walk','Jog','Run','Rest','Land','Tuck']:
        m=r.read(k)
        profile(r.skin(m,full)[::2])
    # Allow for small changes of pitch and foot yaw on landing.
    angles=np.array([[x,y,0.] for x in range(-62,65,9) for y in range(-24,25,6)])
    profile(r.v[full]@R.from_euler('xy',angles[:,:2],degrees=True).as_matrix().transpose(0,2,1))
    ids=full[sorted(keep)]
    ball=r.weight(['ball_'+s])[ids]
    calf=r.weight(['calf_'+s])[ids]
    assert (abs(r.weight(['foot_'+s])[ids]+ball+calf-1.)<.00002).all()
    v=r.v[ids][:,[0,2,1]]*100.
    print(s,len(keep),'side samples from',len(full),'vertices')
    return ['        {%.4ff,%.4ff,%.4ff,%.5ff,%.5ff},'%(*pos,b,c) for pos,b,c in zip(v,ball,calf)]

def bake(heron=False):
    driver=Rig('FerryRunner','Flow')
    r=driver
    label='Wanderer'
    name='RiverBoots.inl'
    if heron:
        r=Rig('NightHeron','Flow')
        # Night Heron is a mesh-only skin with this exact bind and motion library.
        assert r.names==driver.names
        r.read=driver.read
        label='Night Heron'
        name='RiverHeronBoots.inl'
    text=['// Generated from '+label+' in Tools/stride_sole.py. Mesh cm and toe blend.']
    for s in SIDES:
        text+=['static const FSolePin Sole'+s.upper()+'[]={',*support(r,s),'};']
        text+=['static const FEdgePin Edge'+s.upper()+'[]={',*gaiter(r,s),'};']
        text+=['static const FSolePin Ground'+s.upper()+'[]={',*footprint(r,s),'};']
    (ROOT/'Source/Bianjing'/name).write_bytes(('\n'.join(text)+'\n').encode('utf-8'))
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--heron',action='store_true')
    bake(ap.parse_args().heron)
