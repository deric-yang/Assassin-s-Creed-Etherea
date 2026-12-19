"""Inspect the imported animation sources with the actual boot vertices.
The pitch centre, radius and key come from cuju_motion.py and bian_ballcourt.py.
"""
from stride_correct import Rig,mag,np,ROOT
import json

def study(r,label,point=(-.113,.413,.558),radius=.122,age=.4):
    m=r.read(label)
    i=abs(m.time-age).argmin()
    shoe=r.skin(m,r.sock['r'],frame=i)[0]
    clearance=mag(shoe-point)-radius
    sample=clearance.argmin()
    local=(m.Q['foot_r'][i].T@(shoe[sample]-m.P['foot_r'][i]))[[0,2,1]]*100
    return dict(kind=r.name,clip=label,at=round(m.time[i],5),sample=int(sample),
        surface_cm=round(min(clearance)*100,4),ankle_offset_cm=local.round(4).tolist(),
        plant_cm=round(np.min(r.skin(m,r.sock['l'],frame=i)[:,:,1])*100,3))
def run():
    data=[]
    for name in ('FerryRunner','Runner','Traveller','Woodworker','ReedGirl','Fisher','SilkDyer'):
        r=Rig(name,'Flow')
        for label in ('Lift','Drive'):
            sample=study(r,label)
            data.append(sample)
            print(name,label,sample['surface_cm'],sample['ankle_offset_cm'])
    (ROOT/'QA/Stride/Instep.json').write_text(json.dumps(data,indent=2))
    assert all(abs(d['surface_cm'])<.43 and abs(d['plant_cm'])<.43 for d in data)
if __name__=='__main__':run()
