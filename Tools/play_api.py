"""List only official editor Python APIs used by the Play in Editor workshop."""
import json,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
groups=['EditorPythonScripting','UnrealEditorSubsystem','LevelEditorSubsystem','EditorLevelLibrary','PlayerController','Actor','GameplayStatics','PlayerCameraManager',
        'World','Key','InputSettings','Character','CharacterMovementComponent','CameraActor','CameraComponent','HUD','Canvas','KismetRenderingLibrary','SoundBase',
        'UserWidget','TextBlock','WidgetBlueprintLibrary','UserWidgetBlueprint','WidgetTree','Viewport','ViewportSubsystem','GameViewportSubsystem','WidgetLayoutLibrary',
        'EnhancedInputLocalPlayerSubsystem','GameInstance','InputComponent','DynamicMeshComponent','ProceduralMeshComponent','SkeletalMeshComponent','NiagaraFunctionLibrary',
        'MaterialEditingLibrary','AnimInstance','AudioComponent','SkeletalMeshActor','StaticMeshActor','SpringArmComponent','GameModeBase','WidgetComponent','TextRenderActor',
        'InputKeyEventArgs','KismetInputLibrary','InputAction','InputActionValue','EditorActorSubsystem','SystemLibrary','GameMode','WorldSettings','BlueprintEditorLibrary',
        'EditorUtilitySubsystem','EditorUtilityLibrary','GameFeaturesSubsystem','InputActionKeyMapping','KeyEvent','SlateBlueprintLibrary','AnimSingleNodeInstance','InputActionValue']
docs={}
for n in groups:
    c=getattr(u,n,None)
    docs[n]={p:(getattr(c,p).__doc__ or '')[:2400] for p in dir(c) if p[0]!='_'} if c else {}
    if c:docs[n]['type']=(c.__doc__ or '')[:18000]
docs['toplevel']=[n for n in dir(u) if any(t in n.lower() for t in ('slate','editorplay','gamemode','inputkey','python','widgetblueprint','playin','blueprintgraph','widgettree','keyboard','userwidget','viewport'))]
docs['bkeys']=[n for n in dir(u) if 'Key'==n or 'InputKey' in n or 'Keys'==n]
(root/'QA/play_api.json').write_text(json.dumps(docs,indent=1,ensure_ascii=False),encoding='utf8')
