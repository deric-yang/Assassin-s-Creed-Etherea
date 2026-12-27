"""Fitting the linen loan over the courier's live skeleton and hand-authoring
the bench gesture. One mount for both pools. Interchange uses a different bank
for the one seated take so no existing move or animation index is replaced.
"""
from silk_score import *
from silk_proof import report
from stride_rig import Rig,CAST,mag,unit
from stride_export import pack
import weave_motion as wm
import willow
from copy import deepcopy
from stride_grasp import add
import mien_shapes
from silk_hands import shape,HANDS
from scipy.spatial import cKDTree as Tree
from types import SimpleNamespace
import json

NAME='LotusHeron'

class Wash(Score):
    def fingers(self,s):return self.zero

    def __init__(self):
        super().__init__('Wash',SimpleNamespace(rig='FerryRunner',portrait=''),14.)
        self.r=Rig('FerryRunner','Flow')
        self.o=Rig(NAME,'Stand')
        # Keep both knees over the shins just in front of the cedar bench.
        # The seat is .497, soles rest on the boards under the water.
        r=self.r
        seat=r.read('Seat')
        self.hip=self.repeat(seat.P['pelvis'][0])+[0.,.069,0.]
        self.Q['pelvis']=self.axis(seat.Q['pelvis'][0])
        for side,sg in SIGN.items():
            for bone in ('foot_','ball_'):
                key=bone+side
                self.Q[key]=self.axis(seat.Q[key][0])
            v=self.repeat(seat.P['foot_'+side][0])+[-sg*.035,.071,.019]
            home=self.hip+self.Q['pelvis']@r.delta['thigh_'+side]
            leg(r,self.Q,side,v-home,self.repeat([sg*.197,.775,.65]),.001)
        t,a,z=self.t,self.a,self.zero
        scoop=pair(t,2.83,4.711,8.144,10.573)
        raiseup=pair(t,5.111,6.498,7.491,9.19)
        dab=pair(t,6.46,6.998,7.302,8.135)
        breathe=sin(a*3.)
        relax=pair(t,9.435,11.467,12.388,13.976)
        self.torso(.127*sin(a)-.146*relax,.074+.368*scoop-.089*raiseup+.019*breathe-.149*relax,
                   .039*cos(2.*a),.214*sin(a)+.317*relax,.071+.534*scoop+.055*breathe-.373*relax,
                   .023*cos(3.*a)-.087*relax,across=.071+.146*scoop)
        for side,sg in SIGN.items():
            # Wet palms dip, cup and tip forward together. Stagger release.
            rise=pair(t,5.119+.072*sg,6.469+.065*sg,7.475+.084*sg,9.219+.24*sg)
            V=pt(sg*(.339-.254*scoop-.009*rise+(.003+.042*rise)*(scoop-rise)+.006*dab+.005*cos(3.*a)),
                 .819+.008*scoop+.266*rise+.031*dab+.012*breathe,
                 .284+.187*scoop-.166*rise-.019*dab+(.02315-.01385*sg)*rise+sg*.009*sin(3.*a))
            along=pt(-sg*(.52-.334*scoop-.22*rise),-.378+.103*scoop+.927*rise,.88-.924*rise)
            palm=pt(-sg*(.817-.393*scoop-.086*rise),-.56+1.56*scoop-.887*rise,.019-.979*rise)
            self.grip(side,V,along,palm,pole=[sg*.597,-.878,-.26],amount=.971)
        self.solve_feet(ground=.078)

def prepare():
    base=Rig('FerryRunner','Flow')
    h=round(base.h*100.)
    rev='Frame'+str(h)
    wm.bake(NAME,h,False,rev,{'BindOnly'})
    body=Rig(NAME,rev)
    dest=CAST/NAME/'Prepared/Stand'/(NAME+'.glb')
    fit=willow.pack(body,base,dest)
    r=Rig(NAME,'Stand')
    doc=deepcopy(r.g.doc)
    buf=bytearray(r.g.binary)
    # Keep the same gentle curl while walking, scooping and drying the face.
    # Preserve authored normals along seams instead of averaging across them.
    HANDS[NAME]=(.671,.671)
    shift=shape(r,NAME,'l')+shape(r,NAME,'r')
    def normals(p):
        v=p[r.tri]
        area=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        n=np.zeros_like(p)
        for i in r.tri.T:np.add.at(n,i,area)
        return mag(area),unit(n)
    old,n=normals(r.v)
    new,nn=normals(r.v+shift)
    assert not np.any((new<.194*old)&(old>1e-6))
    mask=mag(shift)>.000002
    out=r.n.copy()
    out[mask]=unit((r.n+nn-n)[mask])
    a=doc['meshes'][0]['primitives'][0]['attributes']
    a['POSITION']=add(doc,buf,r.v+shift)
    a['NORMAL']=add(doc,buf,out)
    fit.update(curled=int(mask.sum()),stand_sha256=wm.serialize(doc,buf,dest))
    mien_shapes.POSES[NAME]=mien_shapes.Features(mouth=(154.,260.4,25.,1.12,.28),
            left=(118.7,182.5,16.,8.5,1.33,.66),right=(195.2,182.4,16.,8.53,-1.61,.55),scale=.94)
    face=mien_shapes.write(NAME,'Stand',reference='Stand',out_name='Portrait')
    print('Fitted',fit)
    return fit

def probe(s,m):
    # Signed local tangent estimates on close vertices, neutral expression.
    # This is not an intersection proof for the rendered eyelid morph.
    o=s.o
    ix=np.nonzero(o.weight(['Head'])>.8)[0]
    head=o.v[ix]-o.P['Head']
    tree=Tree(head)
    both={}
    result={}
    for side in 'lr':
        mask=np.nonzero(o.weight(['hand_'+side])>.78)[0]
        v=o.skin(m,mask)
        both[side]=v
        local=np.einsum("fnj,fjk->fnk",v-m.P['Head'][:,None,:],m.Q['Head'])
        d,k=tree.query(local[345:501])
        a,b=np.unravel_index(d.argmin(),d.shape)
        below=np.sum((local[345:501]-head[k])*o.n[ix[k]],axis=-1)
        signed=float(below[d<.014].min()*1000.)
        closest=float(d[a,b]*1000.)
        result[side]=dict(closest_mm=round(closest,3),frame=int(a+345),worst_normal_mm=round(signed,3))
        assert signed>2. and 3.<closest<9.,result
    gap=both['l'][:,:,0].min(1)-both['r'][:,:,0].max(1)
    result['gap_mm']=round(float(gap.min()*1000.),3)
    assert result['gap_mm']>8.,result
    return result

if __name__=='__main__':
    fit=prepare()
    s=Wash()
    c=report(s)
    m=s.finish()
    m.metadata.update(source='Original seated ablutions')
    checks=probe(s,m)
    _,data=pack(s.r,[m],NAME)
    assert data['animations']['Wash']['peak'][0]<3.
    print('Washed',checks,data)
    (CAST/NAME/'Prepared/Portrait/fitting.json').write_text(json.dumps(dict(fit=fit,sweep=checks,pose=c,motion=data),indent=2,default=float))
