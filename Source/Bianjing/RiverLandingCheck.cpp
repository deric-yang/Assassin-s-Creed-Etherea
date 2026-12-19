#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverCrowd.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"

void ARiverProbe::LandingCheck(float Dt)
{
    struct FLook{int32 Id; const TCHAR* Label; FVector Eye; FVector At; float Fov,Time;};
    static const FLook Views[]={
        {193,TEXT("Load"),{8.254,23.246,1.242},{7.495,24.927,.054},57,1.08f},
        {193,TEXT("Porter"),{10.378,21.579,1.34},{8.56,24.866,.37},67,5.368f},
        {193,TEXT("Unload"),{10.211,26.781,1.24},{10.999,24.909,.71},65,10.1f},
        {193,TEXT("StepDown"),{7.309,22.103,.657},{8.87,24.842,.095},65,16.f},
        {194,TEXT("Tally"),{9.444,24.448,1.31},{11.073,23.274,.768},48,2.71f},
        {195,TEXT("Silk"),{-8.099,15.163,1.26},{-10.532,16.8,.565},54,2.03f},
        {196,TEXT("Spring"),{-8.717,18.092,1.389},{-10.536,19.408,.721},49,2.81f},
        {197,TEXT("Oil"),{9.142,-42.644,.804},{10.412,-41.748,.488},48,3.22f},
        {198,TEXT("Jars"),{11.937,-35.981,1.806},{10.711,-34.336,.688},61,4.53f},
        {198,TEXT("Market"),{12.408,-34.65,1.51},{10.688,-32.851,.641},62,7.99f},
        {199,TEXT("Basin"),{-8.527,-42.847,1.112},{-10.499,-41.326,.688},52,1.59f},
        {200,TEXT("Blue"),{-9.226,-34.168,1.404},{-10.487,-35.722,.743},52,3.471f},
    };
    TestCount=UE_ARRAY_COUNT(Views);
    if(!P->Crowd || P->Crowd->Total<200 || P->Crowd->VoiceCount<200)
    {Finish(false,TEXT("Missing landing residents or recordings"));return;}
    if(Index>=TestCount)
    {
        const bool bOK=QuayFrames>=TestCount*10 && QuayHands>2*TestCount*7 && QuayHandError<2.5 &&
             QuayStops==TestCount && QuaySteps>72;
        Finish(bOK,bOK?TEXT("Eight landing jobs and two load paths"):TEXT("Inspect work samples and palm residuals"));
        return;
    }
    P->Crowd->bQuiet=true;
    P->SetActorHiddenInGame(true);
    const auto& V=Views[Index];
    auto* Who=P->Crowd->Locals.FindByPredicate([&](const FResident& N){return N.Serial==V.Id;});
    if(!Who || !Who->Motion || !Who->Accessory || !Who->Body || !Who->Body->GetSkeletalMeshAsset() ||
        !Who->Body->GetSkeletalMeshAsset()->GetName().EndsWith(TEXT("ToolGrip")) ||
        Who->WorkClip.IsNone() || !Who->Motion->Ready(Who->WorkClip) || Who->WorkSpan<5)
    {Finish(false,FString::Printf(TEXT("Missing asset or clip for %d"),V.Id));return;}
    FResident& N=*Who;
    const float End=N.ToolFrames.Num()-1;
    const bool bNew=!Index || Views[Index-1].Id!=V.Id;
    const bool bWhole=Name.Contains(TEXT("Full"));
    const bool bLast=Index+1==TestCount || Views[Index+1].Id!=V.Id;
    if(!bIssued)
    {
        if(TreadLog.IsEmpty())TreadLog.Add(TEXT("id,frame,actorX,actorY,actorZ,leftX,leftY,leftZ,rightX,rightY,rightZ,grip,gap"));
        MarkSeconds=0;Frame=0;
        N.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        if(bNew || !bWhole)
        {
            N.WorkClock=FMath::Fmod(End+V.Time*30.f-(bWhole?V.Time*30.f:19.f),End);
            N.WorkRate=1.f;
        }
        Inspection->GetCameraComponent()->SetConstraintAspectRatio(false);
        Inspection->SetActorLocationAndRotation(V.Eye*100.,(V.At-V.Eye).Rotation());
        Inspection->GetCameraComponent()->SetFieldOfView(V.Fov);
        if(auto* PC=Cast<APlayerController>(P->GetController()))PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        bIssued=true;
        bSnapped=false;
    }
    ++Frame; MarkSeconds+=Dt;Seconds+=Dt;
    const double Time=N.WorkClock/30.;
    if(Frame>6 && N.Body->IsVisible())
    {
        const int32 J=FMath::Clamp(FMath::FloorToInt(N.WorkClock),0,N.ToolFrames.Num()-2);
        const float Weight=N.ContactWeights.IsEmpty()?1.f:FMath::Lerp(N.ContactWeights[J],N.ContactWeights[J+1],N.WorkClock-J);
        const FTransform Tool=N.Accessory->GetComponentTransform();
        double Worst=0.;
        if(Weight>.9995f && N.Accessory->IsVisible())
        {
            for(int32 S:{-1,1})
            {
                const FVector Hand=N.Body->GetSocketTransform(S<0?TEXT("hand_l"):TEXT("hand_r")).TransformPosition(FVector(-S*9.8,-1.2,S<0?.5:.9));
                const FVector Grip=Tool.TransformPosition(FVector(S*N.WorkSpan,0,0));
                const double Err=FVector::Dist(Grip,Hand);
                Worst=FMath::Max(Worst,Err);
                if(Err>2.49 && Err>QuayHandError)
                    UE_LOG(LogTemp,Display,TEXT("BIAN contact %d hand %d time %.3f residual %.3f"),V.Id,S,Time,Err);
                QuayHandError=FMath::Max(QuayHandError,Err);
                QuayHandTotal+=Err;
                ++QuayHands;
            }
        }
        if(!N.WorkSteps.IsEmpty())
        {
            const auto A=N.Body->GetComponentLocation(), L=N.Body->GetSocketLocation(TEXT("foot_l")), R=N.Body->GetSocketLocation(TEXT("foot_r"));
            TreadLog.Add(FString::Printf(TEXT("%d,%.5f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.5f,%.4f"),
                V.Id,N.WorkClock,A.X,A.Y,A.Z,L.X,L.Y,L.Z,R.X,R.Y,R.Z,Weight,Worst));
            ++QuaySteps;
        }
        ++QuayFrames;
    }
    if(!bSnapped && (bWhole?Time>=V.Time && Frame>=7:MarkSeconds>.69f))
    {
        Snap(V.Label);bSnapped=true;
        ++QuayStops;
        if(bLast)N.SpeakLeft=1.23f;
    }
    const bool bEnd=bWhole?(bLast?N.WorkClock>End-2 || (bSnapped && Time<V.Time-.1):Time>=V.Time+.2):MarkSeconds>1.87f;
    if(bSnapped && bEnd){bIssued=false;++Index;}
    else if(MarkSeconds>28.f)Finish(false,TEXT("Landing clock lost"));
}
