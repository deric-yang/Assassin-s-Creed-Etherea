"""Diagnostic orthographic mesh poses, measured in the r01 bind frame."""
from mien_shapes import *

def colour(x,y):
    # x = from one corner to the other on each of the three inner bands
    l=np.abs((np.mod(x,2.)-.5)/.46)
    tongue=np.exp(-((y-.796)/.145)**2-l*l*1.87)
    inner=np.stack([25+49*tongue+23*l,7+19*tongue+5*l,11+17*tongue+6*l],axis=2)
    width=np.maximum(0.,1.-l*l)**.73
    f=np.minimum(1.,np.abs(np.sin(l*3.23*np.pi))**.43)
    enamel=(.60+.40*f)*(.47+.53*np.sqrt(y))*width
    enamel*=np.where(x>6,.71,1.)
    return np.clip(np.where(x[:,:,None]>4.,inner*.62+enamel[:,:,None]*[128,112,92],inner),0,255).astype(np.uint8)

def draw(m,values,a=0,px=300,h=.222,step=0):
    v=m.shape[0]+sum((m.shape[i+1]*d for i,d in enumerate(values)),start=np.zeros_like(m.shape[0]))
    src=m.source
    at=np.round(src.at,3)
    if step:at+=BASIS[:,1]*step/UNIT
    uv=m.uv.copy();uv[:,1]=1.-uv[:,1]
    skin=Bunch(vertices=v,faces=m.skinfaces,vertex_normals=m.nz,visual=Bunch(material=src.model.visual.material,uv=uv))
    Y,X=np.mgrid[0.:1.:128j,0.:8.:1024j]
    texture=Image.fromarray(colour(X,Y))
    uv=m.mat.copy()
    uv[:,0]/=8
    uv[:,1]=1.-(.005+.99*uv[:,1])
    mouth=Bunch(vertices=v,faces=m.oral,vertex_normals=m.nz,visual=Bunch(material=Bunch(image=texture),uv=uv))
    return view(Bunch(geometry={'A':skin,'B':mouth}),a,at,h,px,px)

SOUNDS=[
 ('Rest',0,[]),('Open',0,[1.,0.,.02,.0,.32]),('Round',0,[.52,1.,.0,.01,.0]),
 ('Bright',0,[.31,.0,.96,.0,.63]),('Half',0,[.35,0.,0.,.53,.6]),('Blink',0,[0,0,0,1.]),
 ('Three quarters',32,[.86,0,.41,.0,.79]),('Commissures',-37,[1.,.05,.06,.0,.08])]
def evidence(name,px=306,variant='r01',tag='V2'):
    m=model(name,variant)
    board=Image.new('RGB',(4*px,2*px))
    for j,(expression,a,v) in enumerate(SOUNDS):
        frame=draw(m,v,a,px)
        board.paste(frame,(j%4*px,j//4*px))
    path=PANELS/(name+'Reads'+tag+'.jpg')
    board.save(path,quality=97,subsampling=0)
    print(name,len(m.tabs),m.shape.shape,len(m.faces),'tris')
if __name__=='__main__':evidence(*sys.argv[1:])
