"""Fit expression controls to the head region of each local, rigged model.
Development views only. No redistribution of the unedited source models.
"""
from check_motion import ROOT,GLB,view
from types import SimpleNamespace as Bunch
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import io,json,sys

ROOTS=ROOT/'SourceAssets/Characters'
PANELS=ROOT/'QA/Mien'
NAMES=[q.stem for q in sorted(ROOTS.glob('*/Prepared/r01/*.glb')) if q.stem not in ('Miller','Chestnut')]
def read_face(name,rev='r01'):
    g=GLB(ROOTS/name/'Prepared'/rev/(name+'.glb'))
    d=g.doc
    prim=d['meshes'][0]['primitives'][0]
    a=prim['attributes']
    def get(k):return g.accessor(a[k]).astype(float)
    v,j,w=get('POSITION'),get('JOINTS_0'),get('WEIGHTS_0')
    ids=d['skins'][0]['joints']
    i=[str(d['nodes'][k].get('name','')).lower() for k in ids].index('head')
    amt=np.sum((j==i)*w,axis=1)
    head=v[amt>.4]
    tid=d['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    index=d['textures'][tid]['source']
    buf=d['bufferViews'][d['images'][index]['bufferView']]
    start=buf.get('byteOffset',0)
    tex=Image.open(io.BytesIO(g.binary[start:start+buf['byteLength']])).convert('RGB')
    uv=get('TEXCOORD_0');uv[:,1]=1.-uv[:,1]
    model=Bunch(vertices=v,faces=g.accessor(prim['indices']).reshape(-1,3).astype(int),
                vertex_normals=get('NORMAL'),visual=Bunch(material=Bunch(image=tex),uv=uv))
    front=head[head[:,2]>np.max(head[:,2])-.023]
    at=np.median(front,axis=0)
    return Bunch(doc=d,g=g,model=model,prim=prim,at=at,weight=amt,name=name)

def studies(names):
    PANELS.mkdir(parents=True,exist_ok=True)
    positions={}
    w,h=324,360
    count=len(names)
    canvas=Image.new('RGB',(4*w,((count+3)//4)*h),'#162124')
    for k,name in enumerate(names):
        f=read_face(name)
        x,y,z=f.at
        at=np.round(f.at,3)
        positions[name]=at.tolist()
        s=Bunch(geometry={'face':f.model})
        frame=view(s,0,at,.275,w,h)
        panel=frame.copy()
        p=ImageDraw.Draw(panel)
        p.text((8,8),name+'   '+' '.join('%.1f'%(q*100) for q in at),fill='white')
        for j in range(-6,7):
            a=round(h*.91*j*.02/.275)
            p.line((w//2+a,h-8,w//2+a,h-1),fill='white')
            p.line((0,h//2+a,7,h//2+a),fill='white')
        canvas.paste(panel,(k%4*w,k//4*h))
        frame.save(PANELS/(name+'.png'))
    canvas.save(PANELS/'Heads.jpg',quality=96)
    (PANELS/'Views.json').write_text(json.dumps(positions,indent=2))

if __name__=='__main__':studies(sys.argv[1:] or NAMES)
