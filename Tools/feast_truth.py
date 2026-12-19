"""Reference gallery rig heads using final glTF motion tracks, in Blender metres."""
from windlass_motion import *
def reference():
    rigs={}
    for k,name in enumerate(WORKERS):
        a=Skin(name,'Windlass01','Windlass',(122.297,36.+(2*k-1)*2.986,4.929),(1.,1.,1.),180.)
        names=[a.bones[i] for i in a.doc['skins'][0]['joints']]
        data=[]
        for f in range(61):
            mats=sample(a.g,a.anim,f/30.)
            data.append([(a.origin+a.axes@mats[a.ids[n]][:3,3])*[1.,-1.,1.] for n in names])
        rigs[name]=np.asarray(data)
        rigs[name+'Joints']=names
    np.savez_compressed(ROOT/'QA/FeastTruth.npz',**rigs)
    print('Windlass joints',[(k,v.shape) for k,v in rigs.items() if type(v)==np.ndarray])
if __name__=='__main__':reference()
