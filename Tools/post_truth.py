"""Independent, uncompressed skinning references for post_check.py."""
from post_clearance import *
def facts():
    qa=ROOT/'QA'
    house=json.loads((ROOT/'Distribution/Workshop/NightPost.json').read_text())
    f=GLB(DEST/'Tailor.glb')
    sources={a['name']:a for a in f.doc['animations']}
    bones=f.doc['skins'][0]['joints']
    joints=[f.doc['nodes'][j]['name'] for j in bones]
    heads=[]
    hat=[]
    case=[]
    frames=[]
    A=matrix()
    H,_,B,_=meshes()
    HH=H[::461]
    BB=B[::97]
    rest=np.stack(sample(f,{},0))
    for name,(lo,hi) in house['frames'].items():
        for t in np.linspace(0,1,5):
            frame=round(lo+t*(hi-lo))
            frames.append(frame)
            M=np.stack(sample(f,sources[name],(frame-lo)/30.))
            # glTF to Blender. Actor uses +X forward, +Y right, +Z up.
            heads.append(M[bones,:3,3][:,[0,2,1]]*[1,-1,1])
            def rigid(joint,v):
                j=bones[joints.index(joint)]
                d=A@M[j]@np.linalg.inv(rest[j])@A.T
                p=v@d[:3,:3].T+d[:3,3]
                return p[:,[1,0,2]]*[-1,-1,1]
            hat.append(rigid('Head',HH))
            case.append(rigid('spine_03',BB))
    np.savez(qa/'PostTruth.npz',frames=frames,joints=joints,heads=heads,hat=hat,case=case)
if __name__=='__main__':facts()
