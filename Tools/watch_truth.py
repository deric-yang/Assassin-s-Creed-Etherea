"""Reference for the editable ride, in metres with Blender world axes."""
from watch_motion import *

def reference():
    a=Skin('FerryRunner','r01','Rest',(0.,0.,0.),(1.,1.,1.),0)
    j=a.doc['skins'][0]['joints']
    joints=[a.bones[i] for i in j]
    x0=np.array(watch.OUT)
    x1=np.array(watch.LOW)
    fw=unit((x1-x0)*[1.,1.,0.])
    side=np.cross(Z,fw)
    u=np.stack([fw,side,Z]).T
    out=[]
    for frame in range(181):
        t=frame/30.
        pose(t,a)
        s=phase(t)
        root=lerp(x0,x1,s)+Z*(raise_roller(t)-4.*SAG*s*(1-s))
        heads=[root+u@(a.axes@a.P[n]) for n in joints]
        grips=[root+u@np.array([DX,sg*HALF,PALM]) for sg in [-1.,1.]]
        out.append(np.array(heads+grips)*[1.,-1.,1.])
    path=ROOT/'QA/WatchTruth.npz'
    np.savez_compressed(path,keypoints=np.stack(out),bones=joints)
    print(path,np.shape(out))
if __name__=='__main__':reference()
