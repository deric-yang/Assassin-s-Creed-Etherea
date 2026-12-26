"""Blender entry point. Build individual GLBs and an editable, linked source file."""
import sys, json, argparse, time, os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bian_mesh import *
from bian_roofs import *
def proof():
    m=Kit('GateProof')
    roof(m,4.8,22,13,3.44,.38,temple=True)
    return [m]
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--parts',nargs='+',default=['proof'])
    ap.add_argument('--save',action='store_true')
    ap.add_argument('--single',default='')
    ap.add_argument('--only',nargs='+',default=[])
    ap.add_argument('--library-only',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    manifest=OUT/'kit.json'
    table=json.loads(manifest.read_text()) if manifest.exists() else {}
    index={}
    for part in args.parts:
        mods=proof() if part=='proof' else __import__('bian_'+part).author()
        for kit in mods:
            if args.single and args.single!=kit.name:continue
            if args.only and kit.name not in args.only:continue
            if kit.name in table and table[kit.name]['category']!=part:
                raise ValueError(f"{kit.name} already belongs to {table[kit.name]['category']}. Choose another name for {part}.")
            if kit.name in index:raise ValueError(f'Duplicate kit name {kit.name}')
            from moon_well import MANTLE,trim
            if kit.name in MANTLE:trim(kit)
            if args.library_only:
                assert table[kit.name]['vertices']==len(kit.v),(part,kit.name,table[kit.name]['vertices'],len(kit.v))
                index[kit.name]=kit.build()
                continue
            obj,info=export_one(kit)
            info['category']=part
            table[kit.name]=info
            index[kit.name]=obj
    if args.only:
        assert set(index)==set(args.only),('missing names',set(args.only)-set(index))
    manifest.write_text(json.dumps(table,indent=1,sort_keys=True))
    (OUT/'palette.json').write_text(json.dumps(dict(srgb=SWATCH,emission=GLOW),indent=1,sort_keys=True))
    if args.save:
        from bian_finish import prepare
        prepare()
        for j,(name,obj) in enumerate(index.items()):
            obj.location=(j%8*38,j//8*32,0)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Joinery.blend'),compress=True)
    print('BIAN',len(index),'modules')
if __name__=='__main__':main()
