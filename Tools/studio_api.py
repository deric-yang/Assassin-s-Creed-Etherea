"""Record available official editor tooling for content-only review."""
import json,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
groups=['BlueprintEditorLibrary','SubobjectDataSubsystem','SubobjectDataBlueprintFunctionLibrary','LevelEditorSubsystem','EditorActorSubsystem',
        'EditorLevelLibrary','AnimPoseExtensions','IKRetargetBatchOperationInputs','IKRetargetBatchOperation','IKRetargeterController','AssetTools','AnimBlueprintFactory',
        'LevelSequenceActor','MovieSceneSkeletalAnimationParams','MovieSceneSkeletalAnimationSection','MovieScene3DTransformTrack','EditorAssetLibrary',
        'AnimSequence','AnimationLibrary','AnimSequenceBase','K2Node','KismetSystemLibrary','MaterialEditingLibrary','StaticMeshEditorSubsystem','SystemLibrary']
def sig(cls):
    if not hasattr(u,cls):return []
    c=getattr(u,cls)
    return [x for x in dir(c) if x[0]!='_']
items={k:sig(k) for k in groups}
items['blueprints']=[x for x in dir(u) if 'Blueprint' in x and 'Library' in x]
items['capsule']=u.SystemLibrary.capsule_trace_single.__doc__
items['hit']=u.HitResult.__doc__
items['settings']=u.IKRetargetBatchOperationInputs.__doc__
(root/'QA/studio_api.json').write_text(json.dumps(items,indent=1))
