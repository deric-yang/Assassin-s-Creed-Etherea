"""Combined readout for water movement, skinned clearance, and sight lines."""
from stride_sight import sight,mag,np,ROOT,json,sys
from stride_channel import measure_channel
from stride_fleet import check as broadside

def observe(case,detail=False):
    base=ROOT/'Saved/Checks'/case
    ch=np.genfromtxt(base/'Channel.csv',delimiter=',',names=True)
    evidence=measure_channel(case)
    intervals=np.diff(ch['time'])
    where=np.array([ch[k] for k in ('x','y','z')]).T
    eye=np.array([ch['camera'+k] for k in 'XYZ']).T
    pitch=np.rad2deg(np.arctan2((eye-where)[:,2]-39.,mag((eye-where)[:,:2])))
    wet=ch['mode']==19
    looking=wet[:-1]|wet[1:]
    def peak(a,mask=looking):
        a=np.where(mask,a,-1.)
        i=np.argmax(a)
        return [round(float(a[i]),3),round(float(ch['time'][i]),4)]
    camera=mag(np.diff(eye,axis=0))/intervals
    view=sight(case)
    hood=broadside(case,detail)
    evidence.update(yaw_step=peak(np.abs(np.diff(np.unwrap(ch['yaw'],period=360.)))),
                    eye_speed=peak(camera),eye_pitch=peak(pitch,wet),eye_step=peak(np.abs(np.diff(pitch))),sight=view,
                    hulls={k:v['closest']['cm'] for k,v in hood['contacts'].items() if 'Lamp' not in k},
                    lights={k:v['closest']['cm'] for k,v in hood['contacts'].items() if 'Lamp' in k})
    (base/('ChannelFull.json' if detail else 'Current.json')).write_text(json.dumps(evidence,indent=2))
    print('Overall',case,evidence['pass_route'],evidence['reversed'],evidence['lateral'],evidence['eye_step'],view['any'],flush=True)
    return evidence

if __name__=='__main__':
    for k in sys.argv[1:]:
        if not k.startswith('--'):observe(k,'--full' in sys.argv)
