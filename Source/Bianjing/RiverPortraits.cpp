#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "Engine/SkeletalMesh.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"
#include "Sound/SoundBase.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

// Diagnostic cuts only. No locomotion, no modification of the residents'
// action library and no need to move them into a separate lighting setup.
void ARiverProbe::Portraits(float Dt)
{
    auto* Company=P->Crowd.Get();
    if(!Company || Company->Locals.IsEmpty())
    {
        if((WarmWait+=Dt)>12.f)Finish(false,TEXT("Missing cast"));
        return;
    }
    Company->bQuiet=true;
    auto& People=Company->Locals;
    const bool Full=Name.Contains(TEXT("All"));
    const bool Speaking=!Name.Contains(TEXT("Silent"));
    if(!bReady)
    {
#if WITH_EDITOR
        if(!GUsingNullRHI && FAssetCompilingManager::Get().GetNumRemainingAssets()>0 && WarmWait<70.f)
        {
            WarmWait+=FMath::Min(Dt,.10f);
            return;
        }
#endif
        AfterStart+=Dt;
        if(AfterStart<(GUsingNullRHI?.4f:2.8f))return;
        if(Company->Mien.Fitted!=People.Num() || Company->DressedHeads!=Company->Millinery.Num())
        {Finish(false,TEXT("Incomplete wardrobe or morph assignment"));return;}
        FString Order;
        if(FParse::Value(FCommandLine::Get(),TEXT("Sitters="),Order))
        {
            TArray<FString> Tokens;
            Order.ParseIntoArray(Tokens,TEXT("+"));
            for(const FString& Token:Tokens)Sitters.AddUnique(FCString::Atoi(*Token));
        }
        else if(Full)
        {
            for(const auto& N:People)Sitters.Add(N.Serial);
        }
        else
        {
            // One per distinct body plus a boat grip and a working grip.
            Sitters={1,2,3,4,5,6,7,35,9,10,11,12,13,14,15,16,17,18,193,221};
        }
        P->SetActorHiddenInGame(true);
        bReady=true;
    }
    Seconds+=Dt;
    if(!Sitters.IsValidIndex(Index))
    {
        Finish(!Sitters.IsEmpty() && FitsSeen==Sitters.Num() && HeadSlip<.08f,
               TEXT("Fixed close-up tests on the live cast"));
        return;
    }
    const int32 Who=Sitters[Index];
    const int32 At=People.IndexOfByPredicate([Who](const FResident& N){return N.Serial==Who;});
    if(At<0 || !People[At].Body || !People[At].Voice){Finish(false,TEXT("Missing sitter"));return;}
    auto& N=People[At];
    const double Sign=(Who%2==0)?1.:-1.;
    const bool Broad=N.Headpiece && Company->Millinery.FindRef(N.Key).Value.StartsWith(TEXT("Sedge"));
    if(!Frame)
    {
        Company->ClearHearing();
        N.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        Inspection->SetActorLocation(N.Ground+FVector(64,0,152));
        Inspection->GetCameraComponent()->SetConstraintAspectRatio(false);
        Inspection->GetCameraComponent()->SetFieldOfView(Broad?47.f:39.f);
        MarkSeconds=0;HighJaw=0.f;bSnapped=false;bIssued=false;
        BufferJaw=0.f;MinFitError=2.f;RequestedError=2.f;AppliedFits=0;
    }
    ++Frame;
    MarkSeconds+=Dt;
    if(Frame<6 || !N.Body->IsVisible())
    {
        if(MarkSeconds>2.4f)Finish(false,TEXT("Sitter hidden"));
        return;
    }
    const FTransform Pose=N.Body->GetSocketTransform(TEXT("Head"));
    const FVector Head=Pose.GetLocation();
    if(auto* Piece=N.Headpiece)
    {
        HeadSlip=FMath::Max(HeadSlip,float(FVector::Distance(Head,Piece->GetComponentLocation())));
    }
    const FQuat Ortho=Pose.GetRotation()*N.Expression.HeadBasis.Inverse();
    const FVector Front=Ortho.RotateVector(FVector::RightVector);
    const double Turn=Name.Contains(TEXT("Profile"))?64.:14.;
    const FVector Bearing=Front.GetSafeNormal2D().RotateAngleAxis(Sign*Turn,FVector::UpVector);
    const FVector Aim=Head+Front*4.+FVector(0.,0.,10.8*N.Height);
    const FVector Position=Aim+Bearing*108.+FVector(0,0,Broad?-4.:3.);
    Inspection->SetActorLocationAndRotation(Position,(Aim-Position).Rotation());
    if(Frame==6)
    {
        if(auto* PC=Cast<APlayerController>(P->GetController()))PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    const float Dwell=Index==0?1.37f:(Full?.66f:1.03f);
    if(MarkSeconds<Dwell)return;
    // Sample the animation output, not just the curves last submitted by
    // the crowd. The animation component may refresh a frame later.
    static const FName ProfileKeys[]={TEXT("Mandible"),TEXT("Malar"),TEXT("Bridge"),TEXT("Forehead")};
    auto Applied=[&](FName Target)
    {
        const auto* Shape=N.Body->GetSkeletalMeshAsset()->FindMorphTarget(Target);
        const int32* Slot=Shape?N.Body->ActiveMorphTargets.Find(Shape):nullptr;
        return Slot && N.Body->MorphTargetWeights.IsValidIndex(*Slot)?N.Body->MorphTargetWeights[*Slot]:0.f;
    };
    if(!GUsingNullRHI)
    {
        float FitError=0.f,ReqError=0.f;
        for(int32 K=0;K<4;++K)
        {
            const float Expected=N.Expression.bIndividual?N.Expression.Profile[K]:0.f;
            FitError=FMath::Max(FitError,FMath::Abs(Applied(ProfileKeys[K])-Expected));
            ReqError=FMath::Max(ReqError,FMath::Abs(N.Body->GetMorphTarget(ProfileKeys[K])-Expected));
        }
        if(FitError<.002f)++AppliedFits;
        MinFitError=FMath::Min(FitError,MinFitError);
        RequestedError=FMath::Min(ReqError,RequestedError);
        if(bIssued)BufferJaw=FMath::Max(BufferJaw,Applied(TEXT("Part")));
    }
    if(!bIssued)
    {
        Snap(N.Key+TEXT("_Rest"));
        if(Speaking)Company->Call(At,P,false,FString(),true);
        bIssued=true;
        return;
    }
    const float Elapsed=MarkSeconds-Dwell;
    HighJaw=FMath::Max(HighJaw,N.Expression.Sent[0]);
    if(Speaking && !bSnapped && (N.Expression.Sent[0]>.50f || Elapsed>1.f))
    {
        Snap(N.Key+TEXT("_Line"));
        bSnapped=true;
    }
    if(Elapsed<(Speaking?(Name.Contains(TEXT("Whole"))?N.Voice->GetDuration()+.21f:1.34f):.14f))return;
    auto V=MakeShared<FJsonObject>();
    V->SetStringField(TEXT("id"),N.Key);
    V->SetStringField(TEXT("skin"),N.Kind);
    V->SetStringField(TEXT("trade"),N.Trade);
    V->SetStringField(TEXT("piece"),Company->Millinery.FindRef(N.Key).Value);
    V->SetNumberField(TEXT("jaw"),HighJaw);
    V->SetNumberField(TEXT("jaw_buffer"),BufferJaw);
    V->SetNumberField(TEXT("profile_error"),MinFitError);
    V->SetNumberField(TEXT("request_error"),RequestedError);
    V->SetNumberField(TEXT("fitted_frames"),AppliedFits);
    V->SetNumberField(TEXT("slip_cm_max"),HeadSlip);
    Visits.Add(MakeShared<FJsonValueObject>(V));
    if((!Speaking || HighJaw>.145f) && (GUsingNullRHI || (AppliedFits>=2 && (!Speaking || BufferJaw>.145f))))++FitsSeen;
    else UE_LOG(LogTemp,Warning,TEXT("BIAN missed pose %s jaw %.4f applied %.4f identity %.5f send %.5f frames %d"),*N.Key,HighJaw,BufferJaw,MinFitError,RequestedError,AppliedFits);
    // Return to normal distance-based evaluation after the shot.
    if(N.Boat!=0 && N.Boat<15 && Who!=201 && Who!=202)
        N.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    ++Index;
    Frame=0;
}
