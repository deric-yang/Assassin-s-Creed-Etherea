#include "RiverMode.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Misc/DateTime.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"

void ARiverRunner::FrameView()
{
    if(bFraming)
    {
        bFraming=false;
        FrameDrive=FVector::ZeroVector;
        if(!bSubject)SetActorHiddenInGame(false);
        bSubject=true;
        PrintTime=0;
        return;
    }
    if(Mode!=ERunnerMove::Free || bMap || bHelp || bTitle || !GetCharacterMovement()->IsMovingOnGround())return;
    auto* PC=Cast<APlayerController>(Controller);
    if(!PC || !PC->PlayerCameraManager)return;
    const auto& Shot=PC->PlayerCameraManager->GetCameraCacheView();
    FramePoint=Shot.Location;
    FrameOrigin=GetActorLocation()+FVector(0,0,58);
    FrameAngle=Shot.Rotation;
    GoalFOV=FrameFOV=Shot.FOV;
    FrameBias=FrameDial=0;
    FrameDrive=FVector::ZeroVector;
    for(TActorIterator<APostProcessVolume> It(GetWorld());It;++It)
        if(It->bEnabled && It->bUnbound && It->Settings.bOverride_AutoExposureBias)
            BaseExposure=It->Settings.AutoExposureBias;
    bLeaning=false; bOverlay=true;
    bSubject=true; bQuitConfirm=false;
    bFraming=true;
    NoteTime=PrintTime=0;
    ConsumeMovementInputVector();
    GetCharacterMovement()->StopMovementImmediately();
}
void ARiverRunner::Subject()
{
    if(!bFraming)return;
    bSubject=!bSubject;
    SetActorHiddenInGame(!bSubject);
}

void ARiverRunner::Zoom(float Factor)
{
    if(bMap)
    {
        auto* PC=Cast<APlayerController>(GetController());
        if(PC && (PC->IsInputKeyDown(EKeys::Gamepad_DPad_Right) || PC->IsInputKeyDown(EKeys::Gamepad_DPad_Left)))return;
        Scroll.ZoomBy(Factor<1.f?1.245:1./1.245,Scroll.bOnPaper?Scroll.Pointer:Scroll.Now.Size*.5);
        return;
    }
    if(!bFraming)return;
    const float Half=FMath::DegreesToRadians(GoalFOV*.5f);
    GoalFOV=FMath::Clamp(2.f*FMath::RadiansToDegrees(FMath::Atan(Factor*FMath::Tan(Half))),18.f,92.f);
}
void ARiverRunner::FramingStep(float Dt)
{
    if(!bFraming)return;
    FrameFOV=FMath::FInterpTo(FrameFOV,GoalFOV,Dt,16.f);
    FrameBias=FMath::Clamp(FrameBias+Dt*FrameDial*.86f,-2.f,2.f);
    if(FrameDrive.IsNearlyZero())return;
    // A live camera on a short tether. Use the same channel as the spring arm,
    // including a glancing slide so the camera can brush past a pillar.
    const double Rate=(bSlow?47.:bStride?688.:201.)*FMath::Clamp(FrameFOV/63.f,.46f,1.2f);
    FVector Heading=FrameAngle.Vector()*FrameDrive.X
        + FRotator(0,FrameAngle.Yaw+90,0).Vector()*FrameDrive.Y + FVector::UpVector*FrameDrive.Z;
    FVector Goal=FramePoint+Heading.GetClampedToMaxSize(1)*Rate*FMath::Min(Dt,.1f);
    Goal=FrameOrigin+(Goal-FrameOrigin).GetClampedToMaxSize(1480);
    FCollisionQueryParams Pass(SCENE_QUERY_STAT(Framing),false,this);
    for(int32 I=0;I<2;++I)
    {
        if((Goal-FramePoint).SizeSquared()<.00001)break;
        FHitResult Hit;
        if(!GetWorld()->SweepSingleByChannel(Hit,FramePoint,Goal,FQuat::Identity,ECC_Camera,
               FCollisionShape::MakeSphere(10.5f),Pass))
        {
            FramePoint=Goal;
            break;
        }
        if(Hit.bStartPenetrating)
        {
            FramePoint+=Hit.Normal*FMath::Min(Hit.PenetrationDepth+.1,12.);
            break;
        }
        FramePoint=Hit.Location+.19*Hit.Normal;
        Goal=FramePoint+FVector::VectorPlaneProject(Goal-FramePoint,Hit.Normal);
    }
}

void ARiverRunner::SaveView()
{
    if(bMap){if(!Scroll.bBare)Scroll.FlipRoof(*this);return;}
    if(bTitle || bHelp || bMap || bQuitConfirm || GUsingNullRHI ||
        bWaitingForPrint || FScreenshotRequest::IsScreenshotRequested())return;
    FString Folder=FPaths::ProjectSavedDir()/TEXT("Photographs");
    FString Check;
    if(FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Check))
        Folder=FPaths::ProjectSavedDir()/TEXT("Checks")/FPaths::MakeValidFileName(Check)/TEXT("Photographs");
    Folder=FPaths::ConvertRelativePathToFull(Folder);
    const auto Now=FDateTime::Now();
    FString Stem=TEXT("Bian_")+Now.ToString(TEXT("%Y%m%d_%H%M%S"));
    auto& Files=IFileManager::Get();
    if(!Files.MakeDirectory(*Folder,true))
    {
        PrintTime=3.f;
        PrintReceipt=TEXT("无法打开留影目录");
        return;
    }
    LastPrint=Folder/(Stem+TEXT(".png"));
    for(int32 I=1;Files.FileExists(*LastPrint);++I)
        LastPrint=Folder/(Stem+FString::Printf(TEXT("_%02d.png"),I));
    bWaitingForPrint=true;
    PrintTime=PrintWait=0.f;
    FScreenshotRequest::RequestScreenshot(LastPrint,false,false,false,FIntRect(),true);
}

void ARiverRunner::PrintCheck(float Dt)
{
    PrintTime=FMath::Max(PrintTime-Dt,0.f);
    if(!bWaitingForPrint)return;
    PrintWait+=Dt;
    const bool bDone=!FScreenshotRequest::IsScreenshotRequested() && IFileManager::Get().FileSize(*LastPrint)>128;
    if(!bDone && PrintWait<4.f)return;
    bWaitingForPrint=false;
    if(bDone)++Prints;
    PrintTime=2.8f;
    PrintReceipt=bDone?TEXT("已存下留影　·　")+FPaths::GetCleanFilename(LastPrint):TEXT("留影未能保存");
    UE_LOG(LogTemp,Display,TEXT("BIAN print %d %s"),bDone,*LastPrint);
}
