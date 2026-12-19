"""Inspect the eight shops' lofts end-on in Blender, independent of the city.
Check both storeys and both returns for degenerate geometry, flipped infill and
overreach. Metres. This plate is for authoring and is not game footage.
"""
from pathlib import Path
import json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from bian_mesh import *
from gable_joinery import finish
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
report=[]
for lv in (1,2):
    for typ,h in enumerate([1.925,2.148,1.816,1.647,2.218,1.982,2.274,1.681]):
        name=f'Shop{lv}_{typ}'
        m=Kit(name)
        a,b,z=5.3475,4.5165,3.6*lv+.197
        hip=.374 if typ in (1,4,6) else 0
        g=b-hip*min(a,b*.87)
        wall=g-(.235 if hip else .349)
        def H(t,y):
            f=knot((abs(y)-.64*b)/(.36*b))
            return z+h*(.47*t+.53*t*t)+(1-t)**1.8*f*f*.235
        k=H(hip,g)
        steps=sorted(set([t for t in [0,.135,.30,.48,.7,.88,1.] if t>=hip]+[hip]))
        for s in (-1,1):finish(m,a,g,wall,s,k,z,z+h,hip,H,steps)
        obj=m.build()
        geo=obj.data
        geo.calc_loop_triangles()
        mn=min(t.area for t in geo.loop_triangles)
        assert mn>1e-8,(name,mn)
        pos=m.group['Loft infill']
        for p in geo.polygons:
            if p.vertices[0] in pos:assert p.normal.y*p.center.y>0,(name,p.center,p.normal)
        assert max(abs(pt[1]) for pt in m.v)<g+.17
        assert min(pt[2] for pt in m.v)>z-.12
        assert max(pt[2] for pt in m.v)<z+h+.16
        report.append(dict(name=name,verts=len(m.v),triangles=len(geo.loop_triangles),min_face=mn,
                           span=g,top=z+h,moulding=max(abs(pt[1]) for pt in m.v)))
        obj.location=(5.6*(1 if typ%2 else -1),g,(1.5-typ//2)*2.88-(k+z+h)*.5)
        obj.hide_render=(lv==1)
(ROOT/'QA/GableForms.json').write_text(json.dumps(report,indent=2))
print('BIAN 16 forms passed, mean new triangles',sum(t['triangles'] for t in report)/16,flush=True)
if '--plate' in sys.argv:
    scene.render.engine='CYCLES'
    scene.cycles.samples=10
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_x=2600
    scene.render.resolution_y=1370
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Loft study')
    scene.world.color=(.145,.186,.214)
    def place(name,data,pos,toward):
        obj=bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        obj.location=pos
        obj.rotation_euler=(V(toward)-V(pos)).to_track_quat('-Z','Y').to_euler()
        return obj
    for pos,energy,size,color in [((-11,-9,10),6200,6,(.86,.92,1)),((8,-13,6),3230,9,(1,.94,.81)),((1,-6,-9),1070,11,(.83,.88,1))]:
        lamp=bpy.data.lights.new('Softbox','AREA')
        lamp.energy=energy
        lamp.size=size
        lamp.color=color
        place('Loft light',lamp,pos,(0,0,0))
    data=bpy.data.cameras.new('Elevation')
    data.type='ORTHO';data.ortho_scale=22.91
    scene.camera=place('Elevation',data,(.041,-45,.07),(0,0,0))
    scene.render.filepath=str(ROOT/'QA/GableForms.png')
    bpy.ops.render.render(write_still=True)
