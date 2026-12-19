#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverRobe.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "RiverSeason.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "HAL/FileManager.h"

void ARiverProbe::FrameInputs(float Dt)
{
    struct FStep { FKey Key; float Wait; const TCHAR* Caption; };
    static const FStep Steps[]={
        {EKeys::RightMouseButton,.84f,TEXT("Close")},
        {EKeys::Invalid,.91f,TEXT("Wide")},
        {EKeys::P,.4f,TEXT("Open")},
        {EKeys::W,.55f,TEXT("Dolly")},
        {EKeys::E,.75f,TEXT("Crane")},
        {EKeys::G,.39f,TEXT("Grid")},
        {EKeys::V,.42f,TEXT("Street")},
        {EKeys::MouseScrollUp,.46f,TEXT("Tight")},
        {EKeys::Hyphen,1.04f,TEXT("Dark")},
        {EKeys::F,.92f,TEXT("Saved")},
        {EKeys::Tab,.21f,TEXT("Bare")},
        {EKeys::T,5.42f,TEXT("Late")},
        {EKeys::Gamepad_LeftThumbstick,.85f,TEXT("Night")},
        {EKeys::Escape,.48f,TEXT("Returned")},
        {EKeys::Gamepad_RightThumbstick,.48f,TEXT("Reopen")},
        {EKeys::Gamepad_DPad_Left,.58f,TEXT("Broader")},
        {EKeys::P,.38f,TEXT("Restored")},
        {EKeys::W,.62f,TEXT("Onward")},
        {EKeys::H,.39f,TEXT("Guide")}
    };
    TestCount=UE_ARRAY_COUNT(Steps);
    if(Index>=TestCount){Finish(true,TEXT("PlayerController viewfinder checks passed"));return;}
    auto* PC=CastChecked<APlayerController>(P->GetController());
    const auto& Step=Steps[Index];
    auto Key=[&](bool bDown)
    {
        if(!Step.Key.IsValid())return;
        auto* GC=GetWorld()->GetGameViewport();
        auto Send=[&](FKey KeyCode)
        {
            PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                KeyCode,bDown?IE_Pressed:IE_Released,bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
        };
        if(Index==3 && P->bHeron)Send(EKeys::Gamepad_LeftTrigger);
        Send(Step.Key);
    };
    if(!bIssued)
    {
        Key(true);bIssued=true;MarkSeconds=0;
        if(!Index)TripodStart=P->GetActorLocation();
        return;
    }
    Distance+=FVector::Dist(P->GetActorLocation(),Last);
    Last=P->GetActorLocation();
    MarkSeconds+=Dt;
    if(MarkSeconds<Step.Wait || (P->bWaitingForPrint && MarkSeconds<4.5f))return;
    bool Ok=Index>16 || FVector::Dist(TripodStart,Last)<2;
    if(Index>=2 && Index<=12) Ok&=P->bFraming;
    switch(Index)
    {
        case 0:Ok&=P->LeanWeight>.87f && P->Lens->FieldOfView<60;break;
        case 1:Ok&=P->LeanWeight<.02f && P->Lens->FieldOfView>70;break;
        case 2:Ok&=P->bOverlay;OriginSpot=P->FramePoint;break;
        case 3:Ok&=P->FramePoint.X>OriginSpot.X+42;OriginSpot=P->FramePoint;break;
        case 4:Ok&=P->FramePoint.Z>OriginSpot.Z+90;break;
        case 5:Ok&=P->bThirds;break;
        case 6:Ok&=P->IsHidden() && !P->bSubject;break;
        case 7:Ok&=P->FrameFOV<68;break;
        case 8:Ok&=P->FrameBias<-.68f;break;
        case 9:Ok&=GUsingNullRHI || (P->Prints==1 && IFileManager::Get().FileSize(*P->LastPrint)>4096);break;
        case 10:Ok&=!P->bOverlay;break;
        case 11:Ok&=P->Weather->bEvening && P->Weather->TimeOfDay>.99f;break;
        case 12:Ok&=GUsingNullRHI || (P->Prints==2 && IFileManager::Get().FileSize(*P->LastPrint)>4096);break;
        case 13:Ok&=!P->bFraming && !P->IsHidden() && !P->bQuitConfirm;break;
        case 14:Ok&=P->bFraming && P->bSubject && P->bOverlay;break;
        case 15:Ok&=P->FrameFOV>77;break;
        case 16:Ok&=!P->bFraming;break;
        case 17:Ok&=FVector::Dist(TripodStart,Last)>75;break;
        case 18:Ok&=P->bHelp;break;
    }
    Key(false);
    UE_LOG(LogTemp,Display,TEXT("BIAN finder %s ok=%d loc=%s f=%.2f bias=%.2f prints=%d"),Step.Caption,Ok,
        *P->FramePoint.ToString(),P->FrameFOV,P->FrameBias,P->Prints);
    Snap(Step.Caption);
    if(!Ok){Finish(false,FString(TEXT("Input failed: "))+Step.Caption);return;}
    bIssued=false;++Index;
}

void ARiverProbe::CoatInputs(float Dt)
{
    struct FStage { FKey Key; float Wait; const TCHAR* Caption; bool Coat; };
    static const FStage Steps[]={
        {EKeys::Invalid,.66f,TEXT("Dressed"),true},
        {EKeys::RightMouseButton,.77f,TEXT("Details"),true},
        {EKeys::C,.94f,TEXT("Reed"),false},
        {EKeys::Gamepad_RightTrigger,.39f,TEXT("NightPost"),true},
        {EKeys::H,.41f,TEXT("Help"),true},
        {EKeys::C,.29f,TEXT("GuardedHelp"),true},
        {EKeys::H,.32f,TEXT("Resume"),true},
        {EKeys::P,.41f,TEXT("View"),true},
        {EKeys::C,.27f,TEXT("ViewReed"),false},
        {EKeys::Gamepad_RightTrigger,.39f,TEXT("ViewPost"),true},
        {EKeys::Escape,.57f,TEXT("Back"),true},
        {EKeys::T,5.57f,TEXT("Evening"),true},
        {EKeys::RightMouseButton,.87f,TEXT("Late"),true},
        {EKeys::W,.81f,TEXT("Moving"),true},
        {EKeys::SpaceBar,.32f,TEXT("Jump"),true},
        {EKeys::Invalid,1.14f,TEXT("Landed"),true}
    };
    TestCount=UE_ARRAY_COUNT(Steps);
    if(Index>=TestCount){Finish(true,TEXT("Moving coat, two sets of bindings and camera switches passed"));return;}
    auto* PC=CastChecked<APlayerController>(P->GetController());
    const auto& Step=Steps[Index];
    auto Key=[&](bool bDown)
    {
        if(!Step.Key.IsValid())return;
        auto* GC=GetWorld()->GetGameViewport();
        auto Send=[&](FKey KeyCode)
        {
            PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                KeyCode,bDown?IE_Pressed:IE_Released,bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
        };
        if(Index==3 && P->bHeron)Send(EKeys::Gamepad_LeftTrigger);
        Send(Step.Key);
    };
    if(!bIssued){Key(true);bIssued=true;MarkSeconds=0;return;}
    Distance+=FVector::Dist(P->GetActorLocation(),Last);
    Last=P->GetActorLocation();
    MarkSeconds+=Dt;
    if(MarkSeconds<Step.Wait)return;
    bool Ok=P->bHeron ? P->Robe && P->Robe->IsVisible()==Step.Coat && P->bNightPost==Step.Coat &&
        P->Robe->GetMaterial(0) && P->Robe->GetMaterial(0)->GetName()==TEXT("M_HeronSilk") &&
        P->Robe->Surface().Num()>1000 : P->Mantle && P->RainGear.Num()==(P->bWanderer?1:3) && P->bNightPost==Step.Coat &&
        P->Mantle->IsVisible()==Step.Coat && (P->bWanderer || (P->RainGear[1]->IsVisible()!=Step.Coat &&
        P->RainGear[2]->IsVisible()!=Step.Coat)) && P->RainGear[0]->IsVisible() &&
        P->Mantle->GetNumBones()==P->GetMesh()->GetNumBones() &&
        P->Mantle->GetNumMaterials()==2 && P->Mantle->GetMaterial(0) &&
        P->Mantle->GetMaterial(0)->GetName()==TEXT("M_NightPost") &&
        P->Mantle->IsMaterialSectionShown(P->RegisterSlot,0);
    Ok&=P->bFraming==(Index>=7 && Index<=9) && P->bHelp==(Index==4 || Index==5);
    if(Index==13)Ok&=Distance>86.;
    if(Index==15)Ok&=P->bHeron ? (P->Robe && P->Robe->MaxReach<135. && P->Robe->Steps>128) :
        (MaxCoatSlip<.1f && CoatChecks>18);
    Key(false);
    Snap(Step.Caption);
    if(!Ok){Finish(false,FString(TEXT("Costume input failed at "))+Step.Caption);return;}
    bIssued=false;++Index;
}
