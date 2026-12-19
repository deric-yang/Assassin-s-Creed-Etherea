#include "RiverProbe.h"
#include "Engine/SkeletalMesh.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverTraffic.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"

void ARiverProbe::PaperCheck(float Dt)
{
    static constexpr int32 Carriers[]={11,17,23,30,34,39,44,45,58,62,65,71,91,95,100,108,137,187};
    TestCount=UE_ARRAY_COUNT(Carriers)*2;
    if(!P->Crowd || P->Crowd->ParasolCount!=18 || !P->Crowd->RainShields)
    {Finish(false,TEXT("Incomplete collection of rain gear"));return;}
    if(Index==TestCount)
    {
        const bool bGood=UmbrellaSamples>=TestCount*6 && MaxHandGap<.15 && MinHeadRoom>34 &&
            MinPoleGap>14 && LowestTilt>.935 && P->Crowd->MaxUmbrellas>0;
        Finish(bGood,bGood?TEXT("Umbrellas in motion, sockets and head clearances"):TEXT("Review umbrella grip or clearance"));
        return;
    }
    const bool bWater=Name.Contains(TEXT("Drops"));
    if(bWater && !bIssued && !Index && P->Crowd->Traffic)
    {
        const bool bRaw=Name.Contains(TEXT("Open"));
        for(auto* Patch:P->Crowd->Traffic->Rain)
            if(Patch)if(auto* Ink=Patch->CreateDynamicMaterialInstance(0))
                Ink->SetScalarParameterValue(TEXT("RainInspection"),bRaw?2.f:1.f);
    }
    P->Crowd->bQuiet=true;
    P->SetActorHiddenInGame(true);
    const int32 Number=Carriers[Index/2];
    FResident* Person=P->Crowd->Locals.FindByPredicate([Number](const FResident& N){return N.Serial==Number;});
    if(!Person || !Person->Motion || !Person->Motion->bCanopy || !Person->Body || !Person->Accessory ||
       Person->Accessory->GetAttachParent()!=Person->Body || !Person->Body->GetSkeletalMeshAsset() ||
       !Person->Body->GetSkeletalMeshAsset()->GetName().EndsWith(TEXT("PaperGrip")))
    {Finish(false,FString::Printf(TEXT("Missing umbrella on resident %d"),Number));return;}
    auto& N=*Person;
    const bool bClose=(Index%2)!=0;
    if(!bIssued)
    {
        MarkSeconds=0;Frame=0;
        N.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        if(!bClose && N.Stops.Num()>1)N.Age=N.Stops[0].Hold+1.35f;
        if(bClose)N.SpeakLeft=1.22f;
        bIssued=true;
        Inspection->GetCameraComponent()->SetConstraintAspectRatio(false);
    }
    Seconds+=Dt;
    MarkSeconds+=FMath::Min(Dt,.057f);
    ++Frame;
    const auto Transform=N.Body->GetComponentTransform();
    const auto Foot=Transform.GetLocation();
    const FRotator Turn(0,N.Yaw,0);
    const FVector Center=Foot+FVector(0,0,103*N.Height);
    FVector Eye=Center+Turn.RotateVector(FVector(270,-195,67));
    FVector At=Center+FVector(0,0,3.);
    float Fov=73;
    if(bClose)
    {
        const FVector Grip=N.Accessory->GetComponentLocation();
        At=Grip+FVector(0,0,17.);
        Eye=At+Turn.RotateVector(FVector(91,-86,3));
        Fov=58;
    }
    else if(Number%3==0)
    {
        Eye=Center+Turn.RotateVector(FVector(186.,84.,263.));
        At=Center+FVector(0,0,58.);
        Fov=62;
    }
    // Approach from the river side of the shade and the gate approach.
    if(!bWater && !bClose && (Number==11 || Number==23 || Number==58 || Number==71))
    {
        Eye=Center+Turn.RotateVector(FVector(178,Number==58?-94.:107.,26));
        At=Center+FVector(0,0,13);
        Fov=78;
    }
    if(bWater)
    {
        // A cylinder just inside the stitched edge. Look along the actual
        // direction of rain. The lens starts within the shelter volume.
        const FVector Cap=N.Accessory->GetComponentTransform().TransformPosition(FVector(0,0,98.8));
        Eye=Cap+Turn.RotateVector(FVector(11,-10,-39));
        At=Eye+FVector(9.,-3.8,-200.);
        Fov=16.1f;
    }
    Inspection->SetActorLocationAndRotation(Eye,(At-Eye).Rotation());
    Inspection->GetCameraComponent()->SetFieldOfView(Fov);
    if(Frame==1)if(auto* PC=Cast<APlayerController>(P->GetController()))PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    if(Frame>8 && MarkSeconds>.52f && N.Body->IsVisible())
    {
        const FTransform Rod=N.Accessory->GetComponentTransform();
        const FVector Fist=N.Body->GetSocketTransform(TEXT("hand_l")).TransformPosition(FVector(9.8,-1.2,.5));
        const FVector Head=N.Body->GetSocketLocation(TEXT("Head"))+FVector(0,0,16*N.Height);
        const FVector Axis=Rod.GetUnitAxis(EAxis::Z);
        const FVector Cap=Rod.TransformPosition(FVector(0.,0.,98.8));
        const double Top=Cap.Z-Head.Z+16*N.Height;
        const double Gap=FVector::Dist(Fist,Rod.GetLocation());
        const double Width=FVector::CrossProduct(Head-Rod.GetLocation(),Axis).Size();
        MaxHandGap=FMath::Max(MaxHandGap,Gap);
        MinHeadRoom=FMath::Min(MinHeadRoom,Top);
        MinPoleGap=FMath::Min(MinPoleGap,Width);
        LowestTilt=FMath::Min(LowestTilt,Axis.Z);
        ++UmbrellaSamples;
        if(Name.Contains(TEXT("Seams")) && N.Headpiece)
        {
            // The four samples define the exact affine map from local cm on
            // the headpiece to local cm on the moving paper umbrella.
            const FTransform Hat=N.Headpiece->GetComponentTransform();
            auto ToPaper=[&](FVector V){return Rod.InverseTransformPosition(Hat.TransformPosition(V));};
            const FVector C=ToPaper(FVector::ZeroVector);
            const FVector X=ToPaper(FVector::ForwardVector)-C;
            const FVector Y=ToPaper(FVector::RightVector)-C;
            const FVector Z=ToPaper(FVector::UpVector)-C;
            UE_LOG(LogTemp,Display,TEXT("BIAN seams %s %s %d %d %.5f %.5f %.5f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f"),
             *N.Key,*N.Canopy.ToString(),Index,Frame,C.X,C.Y,C.Z,X.X,X.Y,X.Z,Y.X,Y.Y,Y.Z,Z.X,Z.Y,Z.Z);
        }
        if(Top<34. || Gap>.15 || Width<14. || Axis.Z<.935)
            UE_LOG(LogTemp,Display,TEXT("BIAN rain %d height %.1f slip %.3f pole %.2f tilt %.4f"),Number,Top,Gap,Width,Axis.Z);
    }
    if(bWater && (Frame==13 || Frame==18 || Frame==23 || Frame==28) && MarkSeconds<=.94f)
        Snap(FString::Printf(TEXT("Test_%02d_%02d"),Index,Frame));
    if(MarkSeconds>.98f && Frame>=19)
    {
        Snap(FString::Printf(TEXT("%s%03d"),bClose?TEXT("Grip"):TEXT("View"),Number));
        bIssued=false;++Index;
    }
}
