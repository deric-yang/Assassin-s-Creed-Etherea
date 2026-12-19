"""Socket-space cloth check with the existing deforming Tripo rig."""
from halcyon_measure import *
def study():
    n='Fisher'
    actor,_=rig(n,'r01',False)
    cloth=GLB(ROOT/'SourceAssets/Architecture/SM_SedgeMantle.glb')
    cells=cloth.doc['meshes'][0]['primitives']
    sid={n['name']:j for j,n in enumerate(actor.doc['nodes'])}['spine_03']
    cases=[('Rest',.43,18),('Rest',1.,124),('Point',.84,-15),('Talk',.09,12),('Talk',.48,-44),('Talk',.91,58)]
    canvas=Image.new('RGB',(3*361,2*321))
    for num,(clip,t,yaw) in enumerate(cases):
        a=next(a for a in actor.doc['animations'] if a['name']==clip)
        s=scene_at(actor,a,t)
        state=frames(actor,a,np.asarray([t]))[0,sid]
        for p in cells:
            v=cloth.accessor(p['attributes']['POSITION'])
            tri=cloth.accessor(p['indices']).reshape((-1,3))
            mat=cloth.doc['materials'][p['material']]
            colour=np.array(mat['pbrMetallicRoughness']['baseColorFactor'][:3])**.4545
            colour=tuple(np.round(255*colour).clip(0,255).astype(int))
            mesh=trimesh.Trimesh(v@state[:3,:3].T+state[:3,3],tri,process=False)
            mesh.visual=trimesh.visual.TextureVisuals(uv=np.zeros((len(v),2)),image=Image.new('RGB',(2,2),colour))
            s.add_geometry(mesh)
        im=view(s,yaw,[0.,1.158,0.],.966,w=360,px=320)
        canvas.paste(im,(num%3*361,num//3*321))
    canvas.save(ROOT/'QA/Halcyon/Mantle.jpg',quality=90)
if __name__=='__main__':study()
