"""Contact study of the two stunt rigs on their hand bar and mooring ladder."""
from halcyon_motion import *
from check_motion import GLB,Image,ImageDraw,view,scene_at
import trimesh
A=body_frame(0.,0.).T
def rig(name,rev,hold=True):
    base=ROOT/'SourceAssets/Characters'/name/'Prepared'
    g=GLB(base/rev/(name+'.glb'))
    if hold:
        hands=GLB(base/'ToolGrip'/(name+'.glb'))
        def sub(obj):return obj.doc['meshes'][0]['primitives'][0]['attributes']
        proc=g.accessor
        altered={sub(g)[attr]:hands.accessor(sub(hands)[attr]) for attr in ('POSITION','NORMAL','WEIGHTS_0')}
        g.accessor=lambda k:altered[k] if k in altered else proc(k)
    return g,g.doc['animations'][0]
def line(s,start,end,r=.017,color='#d29b56'):
    m=trimesh.creation.cylinder(radius=r,segment=np.array([start,end]),sections=14)
    m.visual=trimesh.visual.TextureVisuals(uv=np.zeros((len(m.vertices),2)),image=Image.new('RGB',(2,2),color))
    s.add_geometry(m)
def pose(g,a,i,t,viewdir,w,H):
    s=scene_at(g,a,CAST[i]+t)
    rot=A@body_frame(*facing(i,t))
    for m in s.geometry.values():m.vertices=m.vertices@rot.T
    here=centre(i,t)
    u=angle(i,t)
    if t<=.27 or t>=11.55:
        v=lambda y:A@(stay(u,GRIP,0,y)-here)
        line(s,v(-.47),v(.47))
        for y in (-HALF,HALF):line(s,v(y),A@(np.array([0.,y,HINGE])-here),.013,'#958575')
    if t>=6.4:
        q=lambda x,y,z:A@(np.array([x,y,z])-here)
        if t>=8.8:
            for j in range(9):
                v=min(-.05,here[0]-1.1)+j*.439
                if v<PROW:line(s,q(v,-.55,DECK-.028),q(v,.55,DECK-.028),.02,'#908276')
        if t<=11.33:
            for y in (-.31,.31):line(s,q(LADDER,y,-.841),q(LADDER,y,1.265))
            for j in range(6):
                z=.74-.28*j
                line(s,q(LADDER,-.31,z),q(LADDER,.31,z))
    im=view(s,viewdir,[0,0,0],2.21,w=w,px=H)
    ImageDraw.Draw(im).text((7,7),'%+05.2f'%t,fill='white')
    return im
def record(times,file,w=242,h=256,cols=6):
    d=Image.new('RGB',(cols*w,h*2*((len(times)+cols-1)//cols)))
    for i,name in enumerate(NAMES):
        g,a=rig(name,TAKE)
        for j,(t,angle) in enumerate(times):
            im=pose(g,a,i,t,angle,w,h)
            d.paste(im,(j%cols*w,(i*((len(times)+cols-1)//cols)+j//cols)*h))
    d.save(ROOT/('QA/Halcyon/'+file+'.jpg'),quality=94)
if __name__=='__main__':
    record([(-14.,23),(-3.88,53),(-.46,87),(.146,73),(.516,66),(.89,91),(1.247,46),(3.645,71),(7.8,-101),(9.19,-82),(10.89,140),(13.376,68)],'Study')

def playerview():
    from halcyon_players import PARTS,STICK,TABLE,RUBBER,BLOW,DRUM,STAND
    from render_motion import sample
    cut=Image.new('RGB',(1172,640))
    for i,(name,nick) in enumerate(PARTS):
        g,a=rig(name,TAKE)
        ids={q['name']:j for j,q in enumerate(g.doc['nodes'])}
        for j,(t,angle) in enumerate(([(.167,35),(.338,-76),(9.42,49),(11.857,-72)],[(5.781,3),(13.31,65),(18.702,-64),(34.1,33)])[i]):
            s=scene_at(g,a,t)
            mats=sample(g,a,t)
            att=lambda side,along:mats[ids['hand_'+side]][:3]@np.r_[bars(None,side)+along*Z,1.]
            if i==0:
                for side in 'lr':
                    line(s,att(side,.064),att(side,-STICK),.012)
                    line(s,att(side,-STICK+.027),att(side,-STICK-.027),RUBBER,'#f57a44')
                line(s,[0,.63,DRUM-STAND],[0,TABLE,DRUM-STAND],.375,'#992c16')
            else:
                line(s,att('l',-.074-BLOW),att('l',.532-BLOW),.015)
            im=view(s,angle,(0.,1.034,.209),1.886,w=293,px=320)
            cut.paste(im,(j*293,320*i))
    cut.save(ROOT/'QA/Halcyon/Duet.jpg',quality=94)
