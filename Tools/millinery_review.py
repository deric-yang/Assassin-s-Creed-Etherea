"""Development views and clearance readings of fitted bind frames. No gameplay rendering."""
import sys,json
from millinery_fit import out
from millinery_plan import ROOT,roster
from mien_study import read_face,view,Bunch,GLB,Image,ImageDraw,np
from functools import lru_cache

data=json.loads((ROOT/'Design/fillets.json').read_text())
arch=ROOT/'SourceAssets/Architecture'
@lru_cache(maxsize=4)
def person(name):
    source=read_face(name)
    model=source.model
    k=data[name]
    origin=np.array(k['head'])[[0,2,1]]
    model.vertices-=origin
    c=np.array(k['centre'])[[0,2,1]]
    model.faces=model.faces[model.vertices[model.faces,1].max(axis=1)>c[1]-.35]
    return model,c
def studio(order):
    name=order['skin']
    model,c=person(name)
    g=GLB(arch/('SM_'+order['mesh']+'.glb'))
    d={'player':model}
    for i,part in enumerate(g.doc['meshes'][0]['primitives']):
        m=g.doc['materials'][part['material']]
        rgb=(np.array(m['pbrMetallicRoughness']['baseColorFactor'][:3])**(1./2.2)*255).astype(int)
        tex=Image.new('RGB',(2,2),tuple(rgb))
        a=part['attributes']
        vertices=g.accessor(a['POSITION'])
        d[m['name']]=Bunch(vertices=vertices,faces=g.accessor(part['indices']).reshape(-1,3),
                            vertex_normals=g.accessor(a['NORMAL']),visual=Bunch(material=Bunch(image=tex),uv=g.accessor(a['TEXCOORD_0'])))
    return Bunch(geometry=d),c
def plates(tag,items,size=198,columns=3,angles=(0,79)):
    w=size*len(angles)+3;h=size+25
    sheet=Image.new('RGB',(columns*w,((len(items)+columns-1)//columns)*h),'#182127')
    draw=ImageDraw.Draw(sheet)
    for i,q in enumerate(items):
        mx=(i%columns)*w;my=(i//columns)*h
        scene,c=studio(q)
        for j,a in enumerate(angles):
            p=view(scene,a,c+[0,.028,0],.561 if q['family']=='Sedge' else .477,size,size)
            sheet.paste(p,(mx+j*size,my))
        draw.text((mx+4,my+size+4),'    '.join([q['id'],q['trade'],q['skin']]),fill='#e2d6bd')
        print(q['id'],q['mesh'],flush=True)
    sheet.save(out/(tag+'.jpg'),quality=94)
if __name__=='__main__':
    orders=roster()
    if sys.argv[1]=='--all':
        groups=sorted(orders.values(),key=lambda x:(x['skin'],x['family'],x['id']))
        for i in range(0,len(groups),24):
            plates('Ward%02d'%(i//24),groups[i:i+24],188,4,(-12,83))
    else:plates(sys.argv[1],[orders[int(x)] for x in sys.argv[2:]],198,4)
