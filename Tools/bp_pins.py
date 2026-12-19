"""Read stock engine node signatures from a temporary graph. Nothing here is saved."""
import unreal as u,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
u.EditorLoadingAndSavingUtils.new_blank_map(False)
f=u.BlueprintFactory();f.set_editor_property('parent_class',u.Character)
bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_Dictionary','/Game/Testing',u.Blueprint,f)
L=u.BlueprintEditorLibrary
g=u.BlueprintGraphEditor.get_graph_editor(L.find_event_graph(bp))
inventory={}
def inspect(k,n):
    if not n:inventory[k]=None;return
    row=dict(kind=n.get_class().get_name())
    for what,pins in [('in',L.list_input_pins(n)),('out',L.list_output_pins(n))]:
        row[what]={str(p.get_pin_name()):[str(p.get_pin_type_display_string()),str(p.get_pin_value())] for p in pins}
    inventory[k]=row
def save():(root/'QA/Blueprint/catalog.json').write_text(json.dumps(inventory,indent=1,ensure_ascii=False),encoding='utf8')
requests={
'Actor':'K2_AddActorWorldOffset SetActorRelativeLocation K2_GetActorLocation K2_GetActorRotation GetTransform GetActorForwardVector K2_SetActorLocation K2_SetActorLocationAndRotation K2_SetActorRotation SetActorScale3D SetActorTickEnabled SetActorTickInterval SetActorHiddenInGame SetActorEnableCollision GetVelocity GetDistanceTo GetComponentByClass GetGameTimeSinceCreation GetActorTimeDilation SetLifeSpan GetHorizontalDistanceTo K2_DestroyActor WasRecentlyRendered',
'Pawn':'AddMovementInput GetControlRotation K2_GetMovementComponent GetMovementComponent IsLocallyControlled',
'Controller':'Possess K2_GetPawn SetControlRotation GetControlRotation',
'Character':'Jump StopJumping LaunchCharacter CanJump',
'CharacterMovementComponent':'SetMovementMode K2_GetWalkableFloorAngle IsWalking',
'NavMovementComponent':'IsFalling IsMovingOnGround StopMovementImmediately',
'MovementComponent':'StopMovementImmediately',
'PlayerController':'SetViewTargetWithBlend GetInputMouseDelta GetInputAnalogKeyState IsInputKeyDown WasInputKeyJustPressed WasInputKeyJustReleased GetViewportSize ConsoleCommand SetPause',
'CameraComponent':'SetFieldOfView',
'SceneComponent':'K2_GetComponentLocation K2_GetComponentRotation GetSocketLocation GetSocketTransform SetRelativeScale3D K2_SetWorldLocation K2_SetRelativeLocation K2_SetRelativeRotation K2_SetWorldLocationAndRotation SetVisibility',
'PrimitiveComponent':'SetCastShadow SetMaterial SetCollisionEnabled',
'SkeletalMeshComponent':'PlayAnimation SetPlayRate SetPosition Play GetPosition SetAnimInstanceClass SetAnimation Stop IsPlaying GetSingleNodeInstance',
'GameplayStatics':'BreakHitResult GetPlayerController GetPlayerPawn GetPlayerCharacter GetPlayerCameraManager GetTimeSeconds GetRealTimeSeconds GetWorldDeltaSeconds PlaySound2D SpawnSound2D SpawnSoundAtLocation PlaySoundAtLocation SetGlobalTimeDilation GetCurrentLevelName SetGamePaused IsGamePaused GetActorOfClass GetAllActorsOfClass OpenLevel',
'AudioComponent':'AdjustVolume SetVolumeMultiplier FadeOut Stop IsPlaying',
'PlayerCameraManager':'GetCameraLocation GetCameraRotation StartCameraShake',
'KismetSystemLibrary':'MakeLiteralBool MakeLiteralInt MakeLiteralDouble MakeLiteralFloat MakeLiteralString LineTraceSingle SphereTraceSingle CapsuleTraceSingle IsValid PrintString QuitGame ExecuteConsoleCommand GetCommandLine ParseParam ParseParamValue GetDisplayName GetObjectName BreakHitResult GetGameTimeInSeconds GetEngineVersion SetTimerByFunctionName',
'KismetMathLibrary':'Vector_Distance2D Vector_Normal2D RotateAngleAxis GreaterEqual_IntInt NotEqual_ObjectObject MakeVector BreakVector MakeRotator BreakRotator GetForwardVector GetRightVector FindLookAtRotation Add_DoubleDouble Multiply_DoubleDouble Multiply_VectorFloat Add_VectorVector Subtract_VectorVector EqualEqual_ObjectObject EqualEqual_IntInt NotEqual_IntInt Greater_DoubleDouble GreaterEqual_DoubleDouble Less_DoubleDouble LessEqual_DoubleDouble Percent_FloatFloat Percent_IntInt FMod Abs FAbs FMax FMin Min Max FInterpTo VInterpTo RInterpTo ClampAngle NormalizeAxis Normal Normal2D VSize VSizeXY Vector_Distance Vector_Distance2D GetDirectionUnitVector Dot_VectorVector RotateAngleAxis Greater_IntInt LessEqual_IntInt Ease Lerp VLerp RLerp RandomFloatInRange RandomIntegerInRange BooleanAND BooleanOR Not_PreBool SelectFloat SelectInt SelectObject SelectVector SelectString SelectRotator MakeLinearColor DegAtan2 MakeTransform Sin Cos DegSin DegCos Conv_BoolToInt Conv_IntToDouble Conv_IntToFloat Conv_ByteToInt Conv_DoubleToFloat FTrunc Round Floor FCeil MakeLiteralInt',
'KismetStringLibrary':'Conv_FloatToString Conv_VectorToString Conv_IntToString Conv_BoolToString Conv_DoubleToString Append Concat_StrStr Conv_StringToName Len EqualEqual_StrStr',
'HUD':'DrawMaterial DrawTextureSimple GetOwningPlayerController DrawText DrawRect DrawLine DrawTexture GetTextSize Project',
'KismetInputLibrary':'EqualEqual_KeyKey', 'KismetArrayLibrary':'Array_Get Array_LastIndex Array_Length Array_Contains Array_Find',
'EngineTypes':'BreakHitResult'}
for cls,funcs in requests.items():
    for fn in funcs.split():
        k=cls+'.'+fn
        n=g.add_call_function_node('/Script/Engine.'+k)
        inspect(k,n)
    save()
for owner,names in [('Character','Mesh CharacterMovement CapsuleComponent'),('SkeletalMeshActor','SkeletalMeshComponent'),('CameraActor','CameraComponent'),('StaticMeshActor','StaticMeshComponent'),('CharacterMovementComponent','MaxWalkSpeed MovementMode'),('HUD','PlayerOwner')]:
    for name in names.split():
        n=g.add_get_member_variable_node(name,'/Script/Engine.'+owner)
        inspect(owner+':'+name,n)
save()
u.log('BIAN pins '+str([k for k,v in inventory.items() if v is None]))
