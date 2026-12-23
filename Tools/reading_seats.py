"""Keep a common footrest height for five readers on the lecture mats.
Run with the art Python environment. Inputs are the normalized r01 skeletons
and the CC0 Quaternius sitting cycle recorded in the motion ledger.
"""
from stride_correct import correct,place,leg,np,SIDES,ROOT,Rig
from stride_export import pack
import weave_motion as wm
import argparse,json

# Personal scale, then lateral offset of each foot. Slightly part the legs
# of the listener so both hands can rest above the knees.
SIZE={'Traveller':.96,'GateClerk':.97,'Herbalist':.97,'InkMaster':.96,'Musician':1.014}
from chambers import STOOL_TOP as TOP,REED_MAT as MAT
BANK='StudySeat01'
STOCK='StudySeat'
LOOP='Sitting_Idle_Loop'

def fit(r,m,scale):
    Q={k:q.copy() for k,q in m.Q.items()}
    seat=m.P['pelvis'].copy()
    ankles={s:m.P['foot_'+s].copy() for s in SIDES}
    for s in SIDES:
        dx=1 if s=='l' else -1
        ankles[s][:,0]+=dx*(.017 if r.name=='GateClerk' else -.006)
        ankles[s][:,2]+=.032 if s=='l' else -.029
    for step in range(8):
        for s in SIDES:
            tgt=ankles[s]-seat-Q['pelvis']@r.delta['thigh_'+s]
            # Preserve the thigh plane from the corrected take across the
            # small shift of the seat. Never request a reverse-knee branch.
            pole=m.P['calf_'+s]-m.P['thigh_'+s]
            leg(r,Q,s,tgt,pole)
        out=place(r,Q,seat.copy(),'ReadSeat',m.time)
        shoes=[r.skin(out,r.sock[s])[:,:,1].min(1) for s in SIDES]
        v=r.skin(out,frame=0)[0]
        at=v[(abs(v[:,0])<.167)&(v[:,2]>-.058)&(v[:,2]<.115)]
        bottom=at[:,1].min()
        if step<7:
            for s,y in zip(SIDES,shoes):
                ankles[s][:,1]+=(MAT+.002)/scale-y
            seat[:,1]+=(TOP-.006)/scale-bottom
    gaps=[np.round((np.array([y.min(),y.max()])*scale-MAT)*1000,1).tolist() for y in shoes]
    # Check the anterior knee solution and sole support for the cycle,
    # and the soft cloth contact at the reference frame.
    def knee_motion(s):
        d,e,p=[out.P[k+'_'+s] for k in ['thigh','calf','foot']]
        return ((e[:,2]-d[:,2])*(d[:,1]-p[:,1])-(p[:,2]-d[:,2])*(d[:,1]-e[:,1]))*scale*scale
    minimum=min(knee_motion(s).min() for s in SIDES)
    assert minimum>.059 and np.abs(np.array(gaps)-2.).max()<.41,(r.name,gaps,minimum)
    # The small allowance sinks the loose hem in the wadded seat cover.
    assert abs(bottom*scale-TOP+.006)<.001
    data=dict(knee_min_m2=round(float(minimum),4),scale=scale,shoe_gap_mm=gaps,skirt_mm=round(float(bottom*scale-TOP)*1000,2),
              seat_mm=round(float(seat[0,1])*1000*scale,2),input_keys=m.n)
    return out,data

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse',action='store_true',help='Reuse uncorrected intermediate poses for iteration')
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    if not args.reuse:
        wm.LIBRARY=wm.load_motion()
        wm.PUBLIC.update(Seat=LOOP)
    ledger={}
    for name,scale in SIZE.items():
        r=Rig(name)
        if not args.reuse:wm.bake(name,round(r.h*100),False,BANK,only={'Seat'})
        o=Rig(name,BANK)
        seat,fit_record=fit(r,correct(r,o,o.read('Seat'),False),scale)
        seat.metadata=dict(source='Quaternius / '+LOOP,operation='Stationary foot solve and stool fit')
        _,report=pack(r,[seat],STOCK)
        ledger[name]=dict(fit=fit_record,**report)
        print(name,fit_record)
    receipt=ROOT/'Design/Reading.json'
    output=json.dumps(ledger,ensure_ascii=False,indent=2)+'\n'
    if args.verify:assert receipt.read_text(encoding='utf-8')==output
    else:receipt.write_text(output,encoding='utf-8',newline='\n')

if __name__=='__main__':main()
