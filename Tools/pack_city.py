"""A portable study file with meshes, scenes, textures and a short source note."""
from pathlib import Path
import bpy,sys,json,hashlib
root=Path(__file__).resolve().parents[1]
slug=sys.argv[sys.argv.index('--')+1]
assert slug.isascii() and slug.isalnum()
out=root/'Distribution/Workshop'/(slug+'.blend')
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'SourceAssets/Architecture/RainOnTheBian.blend'),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
images=[im for im in bpy.data.images if im.source=='FILE' and im.filepath]
assert images and not list(bpy.data.libraries)
sources={}
for im in images:
    path=Path(bpy.path.abspath(im.filepath))
    sources[im.name]=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
guide=bpy.data.texts.new('汴水听澜　工坊小引')
guide.write("""汴水听澜　　街市与建筑工坊

此文件用米为单位。时间线每隔 48 帧换一个角度，按 F12 可渲染当前镜头。
Joinery 场景收存了共用的建筑构件。改动会同时影响所有副本。雕刻单独变体前，请先将网格设为单用户。
虚幻引擎的地图反转了 Y 轴，另有材质和运动系统。进入游戏可看船行、雨势与行人，听到街头交谈。

The Dragon Gate 为三十秒的独立场景。在顶栏切换场景，将光标移到时间线按 Home 后播放。
在 Articulated cutouts 中选取三十五件影偶部件之一，调整动画曲线。另有两条可见性曲线控制上下场。
街市中的影偶与此处共用网格，但可独立移动。

场景索引
    Wings over the Bian　鹤过汴河　　　　The High Watch　城头晚钟
    Lantern Mountain　灯山夜宴　　　　　A Handspan to Spare　一掌之隙
    Two Kingfishers　双翠入水

街市镜头
""")
for marker in sorted(sc.timeline_markers,key=lambda m:m.frame):
    guide.write(f'  {marker.frame:4d}   {marker.camera.name}\n')
guide.write("""
本工坊用 Blender 原创建模。构图与市井细节参考传为北宋张择端所绘的《清明上河图》。
https://www.dpm.org.cn/collection/paint/228226.html
表面扫描来自 Poly Haven，采用 CC0 1.0。文件散列请查看随附清单。
https://polyhaven.com/license
""")
for stem in sorted({v['file'].split('_diff')[0].split('_rough')[0].split('_nor')[0].split('_disp')[0] for v in sources.values() if not v['file'].startswith('T_Swift')}):
    guide.write('  '+stem+'\n')
swift_art=json.loads((root/'SourceAssets/Cloth/Swift.json').read_text())['maps']
for item in sources.values():
    stem=Path(item['file']).stem
    if stem in swift_art:
        assert item['sha256']==swift_art[stem]['sha256']
        item['author']='Rain on the Bian / Tools/grain_mark.py'
        guide.write('原创帆面绘纹与纱织    '+stem+'\n')
    else:
        item['author']='Poly Haven / CC0'
is_birds=slug.startswith('Kingfishers') or '--birds' in sys.argv
is_grain=is_birds or slug.startswith(('RiverSwift','TimberRain')) or '--swift' in sys.argv
is_fair=slug.startswith('LanternMountain') or is_grain
is_watch=slug.startswith('HighWatch') or is_fair
is_flight=slug.startswith('Wings') or is_watch
if '--verify' in sys.argv:
    if not out.is_file():raise FileNotFoundError(out)
    sys.path.insert(0,str(root/'Tools'))
    if is_flight:import wing_edit
    if is_watch:import watch_edit
    if is_fair:import feast_edit
    if is_grain:import grain_edit
    if is_birds:import halcyon_edit
else:
    if is_flight:
        sys.path.insert(0,str(root/'Tools'))
        import wing_edit
        score=wing_edit.prepare(sc,guide)
    if is_watch:
        import watch_edit
        effects=watch_edit.prepare(sc,guide)
    if is_fair:
        import feast_edit
        turns=feast_edit.prepare(sc,guide)
    if is_grain:
        import grain_edit
        swift=grain_edit.prepare(sc,guide)
    if is_birds:
        import halcyon_edit
        birds=halcyon_edit.prepare(sc,guide)
    bpy.ops.file.pack_all()
    if is_birds:
        for key,source in birds:
            assert source.packed_file
            source.filepath='//Kingfishers/'+key+'.wav'
    if is_grain:
        for key,source in swift:
            assert source.packed_file
            source.filepath='//Swift/'+key+'.wav'
    if is_fair:
        for i,pcm in enumerate(turns):
            assert pcm.packed_file
            pcm.filepath='//Score/'+['FestivalWind.wav','CopperFall.wav','JadeFall.wav'][i]
    if is_watch:
        for i,sound in enumerate(effects):
            assert sound.packed_file
            sound.filepath='//Sound/'+['WatchBell.wav','Flywheel.wav'][i]
    if is_flight:
        assert score.packed_file
        score.filepath='//Score/WingsOverTheBian.wav'
    for im in images:
        assert im.packed_file,im.name
        im.filepath='//Surface/'+sources[im.name]['file']
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False)
sc=bpy.context.scene
report=json.loads((root/'QA/blender_city.json').read_text())
assert sc.name==report['scene'] and len(sc.objects)==report['objects']
assert not list(bpy.data.libraries)
assert len(sc.timeline_markers)==report['cameras']
for name,src in sources.items():
    im=bpy.data.images[name]
    assert im.packed_file and hashlib.sha256(im.packed_file.data).hexdigest()==src['sha256']
    assert im.size[0]>1 and im.size[1]>1 and im.has_data
    src['size']=list(im.size)
sys.path.insert(0,str(root/'Tools'))
from dragon_rig import verify
rig=verify()
manifest=dict(file=out.name,puppets=rig,blender=bpy.app.version_string,images=sources,linked_modules=report['linked_modules'],
              scenes=[s.name for s in bpy.data.scenes],objects=report['objects'],cameras=report['cameras'],sha256=hashlib.sha256(out.read_bytes()).hexdigest())
if is_grain:
    manifest['swift']=grain_edit.verify()
    scene=bpy.data.scenes[grain_edit.NAME]
    recordings={}
    for track in scene.sequence_editor.strips:
        assert track.sound.packed_file,track.name
        digest=hashlib.sha256(track.sound.packed_file.data).hexdigest()
        assert digest==scene[track.name]
        recordings[track.name]=dict(sha256=digest,path=track.sound.filepath,
                                     first=track.frame_start,duration=track.frame_duration)
    assert len(recordings)==9
    manifest['swift']['recordings']=recordings
    assert not [s.name for s in bpy.data.sounds if s.users and not s.packed_file]
    manifest['sound_files']=len([s for s in bpy.data.sounds if s.users and s.packed_file])
if is_birds:
    manifest['birds']=halcyon_edit.verify()
    assert not [s.name for s in bpy.data.sounds if s.users and not s.packed_file]
if is_fair:manifest['fair']=feast_edit.verify()
if is_flight:manifest['flight']=wing_edit.verify()
if is_watch:
    manifest['watch']=watch_edit.verify()
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.filepath and im.name not in ('Render Result','Viewer Node'))
    manifest['packed_textures']=len([im for im in bpy.data.images if im.packed_file])
out.with_suffix('.json').write_text(json.dumps(manifest,indent=1))
print('PORTABLE',out,len(sources),'maps verified. Bytes',out.stat().st_size)
