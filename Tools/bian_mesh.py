"""Measured timber, ceramic, cloth and joinery primitives. Units are metres.
Authoring convention matches the game. Reflect Y and reverse winding once into Blender.
"""
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi,tau,atan2,sqrt,hypot,radians
import bpy, random, hashlib, json,sys
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'SourceAssets/Architecture'
OUT.mkdir(exist_ok=True,parents=True)
# These are sRGB swatches, reduced to linear for engine and glTF.
SWATCH={
  'SteamWater':'608484','SteamJet':'aadadc','SteamCloud':'bfdcd8',
  'WellWater':'0c3235','BreathLight':'32b8b9','WickCore':'ffd070','PaperAsh':'d4bc94','LotusRice':'d8b881',
  'Nightingales':'134340','Egrets':'d9c4a3','CupRill':'39676c','CupPour':'80a7a6',
  'ShaftLight':'9fbdb8','SilkFall':'8aa6a3','FallSpray':'c4d1c5',
  'IncenseStone':'53463f','BeddedStone':'625f53','CliffBand':'696c59','MossySpur':'636752','TwoHawsers':'928164','WashingDay':'986444','CloudQuarters':'bb8247','SongPetals':'c08a57','SevenCrossings':'bd9764','HeavenlyMusicians':'265d58','SnowInSummer':'bdaf92','StudySheets':'e2cdaa',
  'HermitageGrass':'657436','ElmSpray':'637d3c','FirSpray':'395043','Kerria':'b67a35',
  'WetFeathers':'9ac1c8',
  'SwiftLoom':'b99c75','Tideskin':'9eaeb2',
  'VesselSpring':'355455','Cascade':'add6d7','Floss':'cfedec','WellJet':'bbddd8','MouthMist':'d0f6ee',
  'FlameSilk':'e64011','LagoonSilk':'28ab98','HoneySilk':'ffc063','FrostSilk':'c8fbcb',
  'ReedFlame':'7c180f','DeepCeladon':'135353','WaxLight':'fff0c7','LanternShadow':'221a25',
  'HempPaper':'f9edcc','VermilionSeal':'fe3521','InkPaper':'24344a','WovenGold':'f6a340',
  'BambooWhite':'fcfadb','ColdPaper':'b9e8ee','ReedChar':'211d23',
  'MadderOil':'9b3121','WoadOil':'344b60','AmberOil':'bd8039','CeladonOil':'849677','TipDrop':'d6e6f4',
  'RiverFlag':'6f6c60','Rill':'4c4c3c','PlaneLeaf':'927043',
  'PaperScreen':'ffbd72','HideInk':'2b1518','HideRed':'a02318','HideLight':'ffd894',
  'HideBlue':'21404c','HideGold':'ff9f23','HideClay':'bb5536','HideMist':'dfa866','HideHills':'86523b',
  'LadleGlass':'cee6ee','LadleDrop':'c5ddef','LadleBead':'b6ccd4',
  'RoseBrocade':'e3311c','GoldCord':'f5a54d','ScaleLight':'f6652f','MoonScale':'ffd594','SeaFoam':'86cbb7','JewelPaper':'e72f13',
  'ClayField':'745e43','BallHide':'b88855','RedHide':'913320','DyedHide':'38595e','DrumSkin':'b39163','Burnished':'e0b96c',
  'Timber':'53392b','Oak':'89654a','Bamboo':'ae8555','Charred':'372721','Vermilion':'813729','Cinnabar':'ad4830',
  'Deck':'795d47','Straw':'ae8c55','Brass':'ae8650','Iron':'38363a','Tile':'364149','Glaze':'4c5759',
  'Grey':'73736c','Stone':'67686a','Brick':'4b5259','Lime':'c0ac8c','Haze':'8f9189','Street':'777873',
  'Water':'324d50','Amber':'ffb453','Lamp':'ff7530','Paper':'e8bd80','Wick':'fff6ba',
  'Cream':'cab489','Jade':'467677','Indigo':'334769','Russet':'954c35','Ochre':'bf8642','Green':'687344',
  'Peach':'d57450','Pear':'9b9f4c','Orange':'e39638','Cloud':'d0c7ac','Celadon':'789491',
  'Bark':'44372b','Moss':'586342','Willow':'5a763e','Bud':'8c9748','Laurel':'304d3b','Reed':'8f885a',
  'WheelDrip':'b7d7e6','WheelSpray':'c5d6dd','WheelFrill':'adc5cd','WheelBreath':'adbbbf',
    'Afterdrop':'bdd3da','RustTower':'774231','ChalkTower':'aa9c84','FiredClay':'444747','KilnMoss':'565a34','Runnel':'accad7','Beading':'bfd2e3','Crown':'cfdde6','Runoff':'d1e3ed','Spout':'c1d5dd','Pearl':'d4e7ee','Breeze':'ab994a','RiverVeil':'9cbcbc','Disturbance':'7c8788','Petition':'d4c8ad',
  'Gritstone':'60635e','Verdure':'4b592a','Rag':'d3cbba','Sealed':'743026','Ivy':'406544','WickRed':'bf190a','WickWax':'a83c22','OilTip':'f3a85a','Loquat':'8d652c',
  'ReedOil':'685235','Sedge':'473b2a','Cord':'39251a','SealingWax':'90211c','Tabard':'941719',
  'Elm':'483526','OldLacquer':'643027','EmberPaper':'ba3215','DrySilk':'731d18',
  'Reserve':'324c66','MotherVat':'172933','FloatingSilk':'355374',
  'Madder':'94342c','Woad':'394c56','Hemp':'c9aa74',
  'LotusLeaf':'5e763b','Pond':'29443e','Hare':'372020','Whisk':'c6b787','Porcelain':'bfc8b4','FreshWater':'b6d3db','Lotus':'eab7cd',
  'Tea':'6b3824','Ink':'1f2629','Foam':'b6c3bc','Mist':'a8bfbe','Rain':'adbec9','Ash':'e8bf77',
}
for key in ('Hemp','Madder','Woad'):SWATCH['Mounted'+key]=SWATCH[key]
for key in ('Madder','Woad','Jade','DrySilk'):SWATCH['Tied'+key]=SWATCH[key]
GLOW={'BreathLight':4.8,'WickCore':5.6,'PaperAsh':.08,'FlameSilk':1.165,'LagoonSilk':.925,'HoneySilk':.856,'FrostSilk':.693,'WaxLight':1.962,'HempPaper':.873,'VermilionSeal':1.31,'InkPaper':.168,'WovenGold':.79,'BambooWhite':1.77,
      'ColdPaper':.736,'ReedChar':.069,'PaperScreen':1.13,'HideLight':1.34,'HideRed':.59,'HideBlue':.396,'HideGold':1.02,'HideMist':.824,'HideHills':.62,'HideClay':.77,'HideInk':.167,'RoseBrocade':.334,'GoldCord':.217,'ScaleLight':1.66,'MoonScale':1.42,'SeaFoam':.867,'JewelPaper':1.269,'EmberPaper':2.32,'WickRed':2.9,'Amber':2.6,'Wick':6,'Lamp':1.8,'Paper':.46}
def linear(h):
    x=[int(h[j:j+2],16)/255 for j in [0,2,4]]
    return tuple(c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4 for c in x)
def material(key):
    name='Mat_'+key
    found=bpy.data.materials.get(name)
    if found:return found
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    c=(*linear(SWATCH[key]),1)
    m.diffuse_color=c;p.inputs['Base Color'].default_value=c
    p.inputs['Roughness'].default_value=.28 if key in ('Tile','Glaze','Water','Celadon','Iron') else .58
    if key in ('Burnished','Brass','Iron'):p.inputs['Metallic'].default_value=.66
    if key=='SwiftLoom' and '--library-only' in sys.argv:
        for channel,source in [('Base Color','T_SwiftDye'),('Normal','T_SwiftWeft')]:
            tex=m.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(ROOT/'SourceAssets/Cloth'/(source+'.png')),check_existing=True)
            tex.location=(-760,300 if channel=='Base Color' else -75)
            node=tex.outputs['Color']
            if channel=='Normal':
                tex.image.colorspace_settings.name='Non-Color'
                bump=m.node_tree.nodes.new('ShaderNodeNormalMap');bump.location=(-375,-85)
                m.node_tree.links.new(node,bump.inputs['Color']);node=bump.outputs['Normal']
            m.node_tree.links.new(node,p.inputs[channel])
    if key in GLOW:
        p.inputs['Emission Color'].default_value=c
        p.inputs['Emission Strength'].default_value=GLOW[key]
    return m
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def vec(a):return V(a)
def mid(a,b,u):return V(a).lerp(V(b),u)
def uvp(v):return (float(v[0]),float(v[1]))
def frame(a,b,up=Z):
    axis=(V(b)-V(a)).normalized()
    if abs(axis.dot(V(up)))>.995:up=Y if abs(axis.y)<.97 else X
    y=V(up).cross(axis).normalized()
    return axis,y,axis.cross(y)
def arc(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def each(p,loop=False):return zip(p,p[1:]+p[:1] if loop else p[1:])
def pathlength(p):
    s=[0]
    for a,b in each(p):s.append(s[-1]+(V(b)-V(a)).length)
    return s
def knot(v):return max(0,min(1,v))
def tr(x,y,z,yaw=0):
    c=cos(radians(yaw));s=sin(radians(yaw))
    return lambda i,j,k:V((x+c*i-s*j,y+s*i+c*j,z+k))
class Kit:
    def __init__(self,name):
        self.name=name
        self.v=[];self.f=[];self.index=[];self.uv=[];self.smooth=[];self.slots=[]
        self.group=defaultdict(list);self.part='Frame'
        self.rng=random.Random('Rain_'+name)
    def ids(self,coords):
        i=len(self.v)
        self.v.extend((v[0],-v[1],v[2]) for v in coords)
        span=range(i,len(self.v))
        if self.part:self.group[self.part].extend(span)
        return list(span)
    def face(self,key,idx,uv=None,smooth=False):
        if key not in self.slots:
            assert key in SWATCH,key
            self.slots.append(key)
        self.index.append(self.slots.index(key))
        self.f.append(tuple(reversed(idx)))
        if uv is None:
            v=[V(self.v[i]) for i in idx]
            e=(v[1]-v[0]).normalized()
            f=e.cross(v[-1]-v[0]).cross(e).normalized()
            uv=[(p.dot(e),p.dot(f)) for p in v]
        self.uv.extend(reversed(uv));self.smooth.append(smooth)
    def patch(self,key,p,smooth=False,flip=False):
        # Structured grid with positive face normal (row direction cross column direction).
        ii=[self.ids(row) for row in p];lens=[pathlength(row) for row in p]
        rails=[pathlength([row[i] for row in p]) for i in range(len(p[0]))]
        for j in range(len(p)-1):
            for i in range(len(p[0])-1):
                q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
                if flip:q.reverse()
                self.face(key,[ii[r][c] for r,c in q],[(lens[r][c],rails[c][r]) for r,c in q],smooth)
    def profile(self,key,cross_sections,closed=True,smooth=False):
        # Positive sense looking into the last section from its high side.
        n=len(cross_sections[0])
        ii=[self.ids(row) for row in cross_sections]
        if closed:
            self.face(key,ii[0][::-1])
            self.face(key,ii[-1])
        lengths=pathlength([sum((V(p) for p in row),V())/n for row in cross_sections])
        s=pathlength(cross_sections[0]+cross_sections[0][:1])
        du=self.rng.random();dv=self.rng.random()
        for k,(a,b) in enumerate(each(ii)):
            for i in range(n):
                j=(i+1)%n
                self.face(key,[a[i],a[j],b[j],b[i]],[(du+s[i],dv+lengths[k]),(du+s[i+1],dv+lengths[k]),(du+s[i+1],dv+lengths[k+1]),(du+s[i],dv+lengths[k+1])],smooth)
    def box(self,key,c,size,turn=0):
        a,b,h=size
        yaw=radians(turn)
        axis=X*cos(yaw)+Y*sin(yaw)
        self.beam(key,V(c)-axis*a/2,V(c)+axis*a/2,b,h)
    def beam(self,key,a,b,width,h=None,up=Z):
        if h is None:h=width
        d,f,g=frame(a,b,up)
        if d.length<.01:return
        dy=f*width/2;dz=g*h/2
        self.profile(key,[[V(c)-dy-dz,V(c)+dy-dz,V(c)+dy+dz,V(c)-dy+dz] for c in (a,b)])
    def rod(self,key,a,b,r,n=8,r2=None,smooth=True,angle=0):
        axis,y,z=frame(a,b)
        if axis.length<.01:return
        section=[y*cos(tau*i/n+angle)+z*sin(tau*i/n+angle) for i in range(n)]
        self.profile(key,[[V(c)+q*rad for q in section] for c,rad in [(a,r),(b,r if r2 is None else r2)]],True,smooth)
    def post(self,key,x,y,z,h,r,n=12,r2=None):
        self.rod(key,(x,y,z),(x,y,z+h),r,n,r2)
    def pipe(self,key,pts,r,n=6,up=Z,closed=False):
        if not pts:return
        pts=[V(p) for p in pts]
        stages=[]
        rad=r if isinstance(r,(list,tuple)) else [r]*len(pts)
        axis,y,z=frame(pts[0],pts[1],up)
        for i,p in enumerate(pts):
            left=pts[(i-1)%len(pts)] if closed or i>0 else p
            right=pts[(i+1)%len(pts)] if closed or i<len(pts)-1 else p
            d=(right-left).normalized()
            y=(y-d*y.dot(d)).normalized()
            z=d.cross(y)
            stages.append([p+rad[i]*(cos(tau*k/n)*y+sin(tau*k/n)*z) for k in range(n)])
        if closed:stages.append(stages[0])
        self.profile(key,stages,not closed,True)
    def ring(self,key,c,r,t,n=14,axis=Z):
        origin=V(c)
        d,y,z=frame(origin,origin+axis)
        self.pipe(key,[origin+r*(cos(tau*i/n)*y+sin(tau*i/n)*z) for i in range(n)],t,5,axis,True)
    def lathe(self,key,c,outline,n=12,ratio=1,smooth=True):
        x,y,z=c
        self.profile(key,[[(x+max(.002,r)*cos(i*tau/n),y+ratio*max(.002,r)*sin(i*tau/n),z+t) for i in range(n)] for t,r in outline],True,smooth)
    def melon(self,key,c,a,b,d,n=8,t=4):
        self.lathe(key,c,[(sin(r)*d,cos(r)*a) for r in arc(-pi/2,pi/2,t)],n,b/a)
    def cord(self,key,a,b,dip,r=.009,n=10):
        self.pipe(key,[mid(a,b,t)-Z*(dip*4*t*(1-t)) for t in arc(0,1,n)],r,5)
    def build(self):
        mesh=bpy.data.meshes.new('SM_'+self.name)
        mesh.from_pydata(self.v,[],self.f)
        mesh.update()
        for key in self.slots:mesh.materials.append(material(key))
        mesh.polygons.foreach_set('material_index',self.index)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        uv=mesh.uv_layers.new(name='Measured')
        uv.data.foreach_set('uv',[f for pt in self.uv for f in pt])
        if mesh.validate(verbose=False):print('Repaired geometry',self.name,flush=True)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        bpy.context.collection.objects.link(obj)
        for k,indices in self.group.items():
            group=obj.vertex_groups.new(name=k)
            group.add(indices,1.0,'REPLACE')
        return obj
class FittedKit(Kit):
    """Reserve wind for a free surface with documented attachments.
    Paper, painted beams, bookbindings and trim must stay on the wood."""
    def face(self,key,idx,uv=None,smooth=False):
        super().face('Mounted'+key if key in ('Madder','Hemp','Woad') else key,idx,uv,smooth)


def export_one(kit,folder=OUT):
    obj=kit.build()
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=folder/(obj.name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
          export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',
          export_cameras=False,export_lights=False,export_animations=False,export_apply=False,export_skins=False)
    bounds=list(zip(*kit.v))
    info=dict(name=kit.name,slots=kit.slots,triangles=sum(len(f)-2 for f in kit.f),vertices=len(kit.v),
              min=[min(bounds[0]),-max(bounds[1]),min(bounds[2])],max=[max(bounds[0]),-min(bounds[1]),max(bounds[2])],
              sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print('BIAN',kit.name,info['triangles'],'triangles',len(kit.slots),'slots',flush=True)
    return obj,info
