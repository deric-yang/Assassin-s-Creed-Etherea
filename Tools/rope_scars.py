"""Conform two old rope marks to Wuwen's original Mien rig, in bind cm.

Clipping the hand triangles preserves the silhouette around the heel. This
is a thin layer on the skin, never a ring floating at a target in the air.
"""
import argparse
from testimony import ROOT, Rig, np

def cut(poly,edge,sign,axis=3):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ia,ib=(a[axis]-edge)*sign>=0,(b[axis]-edge)*sign>=0
        if ia:out.append(a)
        if ia!=ib:out.append(a+(b-a)*((edge-a[axis])/(b[axis]-a[axis])))
    return out

def marks():
    r=Rig("Cantor","Mien")
    v=(r.v-r.P["hand_l"])[:,[0,2,1]]*100.
    w=r.weight(["hand_l"])
    tri=r.tri[(w[r.tri].min(axis=1)>.99)]
    a,b,c=v[tri].transpose(1,0,2)
    area=np.cross(b-a,c-a)
    # The Y/Z exchange changes winding. Estimate the sign on the palm.
    mid=(a+b+c)/3.
    rel=mid-[0.,-1.6,.5]
    rel[:,0]=0
    turn=np.sign(np.sum(area*rel))
    assert turn
    n=np.zeros_like(v)
    for i in range(3):np.add.at(n,tri[:,i],area*turn)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-8)
    skin=v+n*.038
    x,y,z=v.T
    out=['// Tools/rope_scars.py. Wuwen left hand, coordinates in 0.1 mm.']
    for i,station in enumerate([5.94,8.58]):
        along=x+.146*y+.13*np.sin(y*1.27+z+i)+z*(.24-i*.23)-station
        along=along/(1.+.146*np.sin(2.94*y-z+i))
        sliver=np.column_stack([skin,along])
        hits=tri[(along[tri].min(axis=1)<.26)&(along[tri].max(axis=1)>-.26)]
        count=0
        for lo,hi,tone in [(-.26,-.14,0),(-.14,.185,1),(.185,.26,2)]:
            for source in hits:
                poly=cut(cut(list(sliver[source]),lo,1),hi,-1)
                # The thumb lies outside the rope. One turn also caught the
                # heel of the hand. The second left a mark only on the palm.
                poly=cut(poly,2.42 if i==0 else 1.14,-1,1)
                if i==1:poly=cut(poly,-.58,-1,2)
                for j in range(1,len(poly)-1):
                    p=np.round(np.array([poly[k][:3]for k in (0,j,j+1)])*100).astype(int)
                    if not np.any(np.cross(p[1]-p[0],p[2]-p[0])):continue
                    if turn>0:p=p[::-1]
                    out.append('    {'+','.join(str(t) for t in (*p.flat,tone))+'},')
                    count+=1
        assert 60<count<3500,count
        print('mark',i+1,'triangles',count)
    return ('\n'.join(out)+'\n').encode()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verify',action='store_true')
    dest=ROOT/'Source/Bianjing/RiverPalmLines.inl'
    blob=marks()
    if p.parse_args().verify:assert dest.read_bytes()==blob
    else:dest.write_bytes(blob)
