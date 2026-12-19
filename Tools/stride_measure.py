"""Contact slip on the deformed sole and upper/lower-body timing in the rig.
Units are cm and seconds in a simulated straight pass at known speed.
This is a mesh comparison on flat ground, independent of terrain and UE.
"""
from stride_rig import *
from scipy.ndimage import binary_closing
from scipy.stats import pearsonr
SPEEDS={'Walk':1.53,'Jog':3.27,'Run':6.26}
RATES={'Walk':1.38,'Jog':3.04,'Run':5.25}
def metrics(r,m,speed,native,debug=False):
    # Sample adjacent midpoint velocities on the same vertices, not a
    # difference between the two successive lowest envelope positions.
    # A contact has at least one vertex within 1.5 cm of the floor.
    duration=m.t*native/speed
    dt=duration/(m.n-1)
    results=[]
    world=[]; sweeps=[]
    for s,other in [('l','r'),('r','l')]:
        xyz=r.skin(m,r.sock[s])
        lo=xyz[:,:,1].min(1)
        foot=m.P['foot_'+s]
        start=xyz[:-1];end=xyz[1:]
        idx=np.arange(len(start))
        mid=(start+end)*.5
        heel=mid[:,:,1].argmin(1)
        val=mid[idx,heel,1]
        slip=(end-start)[idx,heel]/dt
        slip[:,2]+=speed
        grounded=val<.015
        horizontal=mag(slip[:,[0,2]])
        palm=m.P['hand_'+s]
        hand=palm[:,2]-m.P['pelvis'][:,2]
        step=m.P['foot_'+other][:,2]-m.P['pelvis'][:,2]
        wrist=mag(rv(inv(m.Q['lowerarm_'+s])@m.Q['hand_'+s]))*180/np.pi
        tip=mag(rv(inv(m.Q['foot_'+s])@m.Q['ball_'+s]))*180/np.pi
        results.append(dict(side=s,contact_fraction=grounded.mean(),floor_cm=lo.min()*100,
               toe_clear_cm=lo.max()*100,ankle_max_cm=foot[:,1].max()*100,
               contact_matched_speed_mps=speed-np.median(slip[grounded,2]) if grounded.any() else None,
               slide_cm_per_step=100*horizontal[grounded].sum()*dt,
               contact_speed_mean_cm_s=100*horizontal[grounded].mean() if grounded.any() else None,
               wrist_max_deg=wrist.max(),toe_max_deg=tip.max(),arm_leg_correlation=float(np.corrcoef(hand,step)[0,1]),hand_span_cm=100*np.ptp(hand)))
        world.append(lo)
    return dict(name=r.name,clip=m.clip,expected_mps=speed,recorded_mps=native,full_cycle_s=duration,
               cadence=120/duration,flight_percent=100*np.mean(np.min(world,axis=0)[:-1]>.015),
               max_penetration_cm=max(0,-np.min(world)*100),sides=results)
def line(d):
    def avg(k):return np.mean([r[k] for r in d['sides'] if r[k]!=None])
    return '%s %s %3.0f spm  %.1f cm slide  air %.1f%%  floor %.2f cm  wrist %.0f  opposite %.2f  speed %.2f m/s'%(d['name'],d['clip'],d['cadence'],avg('slide_cm_per_step'),d['flight_percent'],d['max_penetration_cm'],avg('wrist_max_deg'),avg('arm_leg_correlation'),avg('contact_matched_speed_mps'))
def baseline():
    data=[]
    for name in HUMANS:
        r=Rig(name)
        for k in (SPEEDS if name=='FerryRunner' else ['Walk']):
            a=metrics(r,r.read(k),SPEEDS[k] if name=='FerryRunner' else 1.25,RATES[k] if name=='FerryRunner' else 1.33)
            print(line(a))
            data.append(a)
    (CACHE/'Baseline.json').write_text(json.dumps(data,indent=2,default=float))
if __name__=='__main__':baseline()
