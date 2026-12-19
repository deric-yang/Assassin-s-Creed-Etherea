"""Gallery tenders trade the load round the driving wheel. One quarter turn
per two-hand cycle, hold on the wood then withdraw to reach for the next pin."""
from kite_motion import *
import json
TAU=2*math.pi
WORKERS=['Woodworker','SilkDyer']
R=.346
def grip(phase,side):
    d=1. if side=='l' else -1.
    a=(phase+(.5 if side=='l' else 0.))%1.-.5
    # cubic recovery through the negative angle, never across the spokes
    t=a%1.
    w=ease(t,.312,.688)
    angle=(t-w)*TAU*.25
    withdraw=span(t,.254,.383,.617,.746)
    gap=.571-.169-.154*withdraw
    return np.array([gap,-d*R*cos(angle),1.145+d*R*sin(angle)]),withdraw
def generate(k,save,n=60):
    name=WORKERS[k]
    actor=Skin(name,'r01','Rest',(0.,0.,0.),(1.,1.,1.),0.)
    clearance=[]
    excursion={'l':[],'r':[]}
    for i in range(n+1):
        u=i/n
        a=TAU*u
        body=dict(lean=13.612-8.45*sin(a),turn=3.41*cos(a+.1),roll=2.169*cos(a),nod=3.18+3.*sin(a),gaze=3.26*cos(a))
        actor.reset(.74)
        actor.body(**body)
        for side in ('l','r'):
            point,w=grip(u,side)
            reach(actor,i/30.,side,point,1.,-.636)
            palm=actor.W['hand_'+side]
            excursion[side].append(palm.copy())
            if w>.15 and w<.97:
                for j in range(8):
                    t=j*TAU/8.+a/4.
                    nail=np.array([.39,-R*cos(t),1.145+R*sin(t)])
                    clearance.append(np.linalg.norm(point-nail))
        actor.record(i/30.,np.zeros(3),np.eye(3))
    for s,v in excursion.items():
        delta=[degrees(np.linalg.norm(Rot.from_matrix(a@b.T).as_rotvec())) for a,b in zip(v,v[1:])]
        print(name,s,'rotation',round(max(delta),3),'wrap',np.max(abs(v[0]-v[-1])))
    k=max(actor.errors,key=lambda e:e[-1])
    print(name,'max palm cm',k,'closest recovery',min(clearance))
    if save:
        assert k[-1]<.33
        rev='Windlass01'
        actor.finish(rev,'Windlass')
        dest=actor.here/rev/'motion.json'
        meta=json.loads(dest.read_text())
        meta['animations']['Windlass']['source']='Rest, two-hand quarter-turn IK by Tools/windlass_motion.py'
        meta['wheel']=dict(separation_m=.571,radius_m=R,root_m=1.145,axis='World X',pins=8,arc_deg=90)
        dest.write_text(json.dumps(meta,indent=2))
if __name__=='__main__':
    out='--save' in sys.argv
    for k in [0,1]:generate(k,out)
    if out:(ROOT/'Design/lantern_moves.json').write_text(json.dumps({k:'Windlass01' for k in WORKERS},indent=2))
