"""Read back actual evaluated poses from the imported Unreal clips."""
import json,math
from pathlib import Path
import unreal as u
ROOT=Path(__file__).resolve().parents[1]
names=json.loads((ROOT/'Design/import_people.json').read_text())
supplement=[pair for key in ('extra_moves','tea_moves','scull_moves','ridge_moves','string_moves','sluice_moves','mill_moves') for pair in json.loads((ROOT/'Design'/(key+'.json')).read_text()).items()]
watchlist=list(json.loads((ROOT/'Design/watch_moves.json').read_text()).items()) if (ROOT/'Design/watch_moves.json').exists() else []
for name,rev in (watchlist if '-WatchOnly' in u.SystemLibrary.get_command_line() else list(names.items())+supplement+watchlist):
    base='/Game/River/People/'+name
    mesh=u.load_asset(base+'/SK_'+name)
    opts=u.AnimPoseEvaluationOptions()
    opts.optional_skeletal_mesh=mesh
    poses={}
    expected=json.loads((ROOT/'SourceAssets/Characters'/name/'Prepared'/rev/'motion.json').read_text())
    for move in expected['animations']:
        sequence=u.load_asset(base+'/Moves/'+name+move)
        length=sequence.get_play_length()
        frames=[]
        n=int(expected['animations'][move]['frames']) if rev in ('Sluice01','Work01','Watch01') else 0
        for fraction in ([i/(n-1) for i in range(n)] if n else [.08,.22,.47,.72,.9]):
            t=length*fraction
            p=u.AnimPoseExtensions.get_anim_pose_at_time(sequence,t,opts)
            P={}
            bones=['root','pelvis','Head']+[v+'_'+s for v in ['hand','upperarm','lowerarm','thigh','calf','foot','ball'] for s in ['l','r']]
            if name in ('Chestnut','Miller'):
                bones=['root','Spine_3','Head_4','Tail_3']+[side+'_'+str(t) for side in ('fore_R','fore_L','hind_R','hind_L') for t in range(5)]
            for b in bones:
                T=u.AnimPoseExtensions.get_bone_pose(p,b,u.AnimPoseSpaces.WORLD).translation
                assert all(math.isfinite(x) for x in (T.x,T.y,T.z))
                P[b]=[T.x,T.y,T.z]
            frames.append({'t':t,'bones':P})
            if rev in ('Sluice01','Work01','Watch01'):
                grips={}
                for side,a in [('r',(-9.8,-1.2,.9)),('l',(9.8,-1.2,.5))]:
                    hand=u.AnimPoseExtensions.get_bone_pose(p,'hand_'+side,u.AnimPoseSpaces.WORLD)
                    pos=hand.transform_location(u.Vector(*a))
                    grips[side]=[pos.y,-pos.x,pos.z]
                frames[-1]['palms']=grips
        poses[move]=frames
    out=ROOT/'QA'/name/rev
    out.mkdir(exist_ok=True,parents=True)
    (out/'evaluated.json').write_text(json.dumps(poses,indent=1))
    u.log('BIAN poses '+name+' '+str(sum(len(frames) for frames in poses.values())))
