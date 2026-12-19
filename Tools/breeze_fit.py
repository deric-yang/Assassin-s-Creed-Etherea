"""Place an acorn-shaped lacquer base against the underside of each
child's fingers in the supinated right hand. All values in component cm.
The left hand is still free to follow its own link profile.
"""
from kin_clasp import PAIRS, uas, solveik
from stride_rig import Rig, Note, mag, unit, axes, rot, R, np, ROOT, json

RADIUS=2.63
CENTRE=RADIUS
GAP=.055

def handed(name):
    r=Rig(name,'SmallFlow')
    clips=['Rest','Nod','Talk','Pause','Walk','Wave','Point']
    loc=[uas(r.read(tag).P['upperarm_r']) for tag in clips]
    a,b='lowerarm_r','hand_r'
    return Note(P=np.vstack(loc),arm=mag(uas(r.delta[a])),reach=mag(uas(r.delta[b])),
                X=uas(r.delta[a]),Y=uas(r.delta[b]),r=r,base=loc[0].mean(0))

def palm(r,orient):
    # Sphere tangent to the deformed vertices around the first knuckles.
    # Estimate depth again at the curled tip and base of the thumb.
    weight=r.weight(['hand_r'])
    p=uas(r.v-r.P['hand_r'])[weight>.58]
    hand=p@orient.T
    span=np.percentile(-p[:,0],99.7)
    centre=orient@np.array([-.534*span,.45,-3.7])
    rho=mag(hand[:,:2]-centre[None,:2])
    within=rho<RADIUS+GAP
    height=hand[within,2]+np.sqrt((RADIUS+GAP)**2-rho[within]**2)
    centre[2]=height.max()
    gap=mag(hand-centre)-RADIUS
    assert abs(gap.min()-GAP)<.002
    return centre,dict(radius=RADIUS,clearance_cm=round(float(gap.min()),4),
                      palm_samples=int(np.sum(gap<.6)),high=float((hand[:,2]-centre[2]).max()))

def fit(name):
    a=handed(name)
    L=a.arm+a.reach
    wrist=a.base+np.array([-.071,.67,-.303])*L
    pole=np.array([-.47,-.08,-1.])
    axis=unit(np.array([.37,1.,.19]))
    orient=rot(axis*.55)@axes(axis,[0.,0.,1.])@axes([-1.,0.,0.],[0.,0.,-1.]).T
    centre,preview=palm(a.r,orient)
    peak=[0.,0.,-100.]
    for t in np.linspace(0.,1.,11):
        target=wrist+np.array([-.12,-.15,-.208])*L*t+np.array([0.,0.,.42])
        fit=solveik(a,target,orient,pole)
        peak=np.maximum(peak,[np.rad2deg(abs(fit.theta).max()),np.rad2deg(fit.bend.max()),fit.margin.max()])
    preview.update(roll_deg=peak[0],bend_deg=peak[1],margin_cm=peak[2],poses=len(a.P)*11)
    print(name,np.round(wrist+centre,1),preview)
    return dict(wrist=wrist.tolist(),pole=pole.tolist(),orientation=R.from_matrix(orient).as_quat().tolist(),
                offset=centre.tolist(),span=L),preview

def main():
    profiles={}
    qa={}
    for _,name,*_ in PAIRS:
        profiles[name],qa[name]=fit(name)
    here=ROOT/'QA/Kin'
    here.mkdir(exist_ok=True,parents=True)
    (here/'Cups.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
    assert all(s['roll_deg']<97.9 and s['bend_deg']<43. and s['margin_cm']<0 for s in qa.values())
    (ROOT/'Content/River/Data/Cups.json').write_text(json.dumps(profiles,indent=1),encoding='utf8')
if __name__=='__main__':main()
