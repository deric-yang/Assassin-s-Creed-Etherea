"""Drive the two silk handles from the *final* Musician shoulder path.

Re-run after rebuilding Flow/Streamers. The solver below works in UE mesh cm.
Output keys in the stage frame so the same delayed curve can drive the fabric.
"""
import json
import numpy as np
from stride_rig import Rig, ROOT, mag
from scipy.spatial.transform import Rotation

def sweep():
    rig = Rig('Musician','Flow')
    move = rig.read('Streamers')
    dst = ROOT / 'Content/River/Data/Revels.json'
    doc = json.loads(dst.read_text())
    act = doc['B143']
    assert act['clip'] == 'Streamers' and len(act['frames']) == 241
    stage = np.array([[0.,1.,0.],[-1.,0.,0.],[0.,0.,1.]])
    unit = lambda x: x/np.linalg.norm(x)
    basis = np.eye(3)[[0,2,1]]
    keys = []
    for index in range(240):
        a = 2*np.pi*index/240
        key = []
        for j, s in enumerate('lr'):
            d = 1-2*j
            # Keep the two loops on the audience side of the shoulder.
            # Relax across the body on the downstroke, open on the lift.
            phase = 4*a+.315*np.sin(2*a)+d*1.019+.104*np.sin(6*a)
            upper = 100*mag(rig.delta['lowerarm_'+s])
            fore = 100*mag(rig.delta['hand_'+s])
            shoulder = basis@move.P['upperarm_'+s][index*2]*100
            ray = unit(np.array([d*(.287+.772*np.cos(phase)), .766+.14*np.sin(2*a+d), .934*np.sin(phase)-.048]))
            pole = np.array([d*.38, ray[2], -ray[1]])
            bend = unit(pole-ray*(pole@ray))
            # A soft elbow through the top, 65-87 degrees on the scoop.
            f = np.deg2rad(48+21*np.cos(phase+1.83)+11*np.sin(2*a))
            length = np.sqrt(upper**2+fore**2+2*upper*fore*np.cos(f))
            along = (upper**2-fore**2+length**2)/(2*length)
            arm = ray*along+bend*np.sqrt(upper**2-along**2)
            lower = unit(ray*length-arm)
            dorsal = unit(np.cross(arm,lower))*d
            thumb = unit(np.cross(dorsal,lower*d))
            wrist = shoulder+ray*length
            # Let the baton follow the forearm with restrained wrist motion.
            direction = unit(lower+thumb*(.124*np.sin(phase-.47))+.071*dorsal)
            z = unit(dorsal-direction*(dorsal@direction))
            grip = wrist+direction*7.26-z*1.54
            key.extend(np.r_[stage@grip, stage@direction, stage@z].round(6).tolist())
        keys.append(key)
    keys.append(keys[0])
    for side in (0,9):
        arr = np.array(keys)[:,side:side+9]
        x,z = arr[:,3:6],arr[:,6:]
        R = Rotation.from_matrix(np.stack((x,np.cross(z,x),z),axis=-1))
        speed = np.rad2deg((R[1:]*R[:-1].inv()).magnitude())
        print(side, round(max(speed),3),round(max(np.linalg.norm(np.diff(arr[:,:3],axis=0),axis=1)),3))
        assert max(speed)<19.5
    act['frames'] = keys
    doc['B143']['grip']='forearm'
    dst.write_text(json.dumps(doc,separators=(',',':')))

if __name__=='__main__':
    sweep()
