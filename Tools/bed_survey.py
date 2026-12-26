"""Rebuild pre-excavation samples without writing game assets.

Use Blender 4.5.17. Subtracting the light well changes triangle order in
four batches. Placement must remain stable at every other river and slope.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bian_mesh import OUT,bpy,export_one
from moon_well import planting_base
from bian_escarpment import author
from bian_roughwater import scree,surface
from bian_terrace_grade import seat
import bian_ridge,bian_horizon

bpy.ops.wm.read_factory_settings(use_empty=True)
for name in ('OrchardRidge','Headwaters'):
    for ungraded in (True,False):planting_base(name,ungraded)
dest=OUT.parents[1]/'QA'/'Eaves'/'Alluvium'
def record(m):
    obj,d=export_one(m,dest)
    data=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(data)
    print('BIAN ledge',m.name,d['sha256'],flush=True)
record(scree(surface(),-1))
for m in author():
    if m.name=='WesternEscarpment':record(m)
dest=dest.parent/'Graded'
dest.mkdir(exist_ok=True,parents=True)
for hillside in (bian_ridge.relief,bian_horizon.banks):
    m=hillside(True)
    seat(m)
    record(m)
    del m
