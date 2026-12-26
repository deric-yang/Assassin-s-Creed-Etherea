#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverSteel.h"
#include "RiverGarden.h"
#include "RiverWard.h"
#include "RiverTraffic.h"
#include "RiverOutrider.h"
#include "Components/BoxComponent.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

void ARiverProbe::WardShow(float Dt)
{
    ARiverWard* City=P->Ward.Get();
    auto* S=P->Steel.Get();
    if(!City || !S || City->Sentinels.Num()!=38 || City->Companies.Num()!=3 || !P->Crowd)
    {Finish(false,TEXT("Missing watch"));return;}
    const float T=Seconds;
    auto Once=[&](float A){return T>=A && T-Dt<A;};
    if(Name.Contains(TEXT("Mounted")))
    {
#include "RiverMountedCheck.inl"
        return;
    }
    if(Name.Contains(TEXT("Crossings")))
    {
#include "RiverCrossingCheck.inl"
        return;
    }
    if(Name.Contains(TEXT("Stores")))
    {
#include "RiverStoresCheck.inl"
        return;
    }
    const bool bCompany=Name.Contains(TEXT("Kin"));
    if(bCompany && P->Crowd->Kin.Pairs.IsEmpty()){Finish(false,TEXT("Missing family"));return;}
    if(bCompany)
    {
        auto& G=P->Crowd->Kin.Pairs[0];
        const auto& A=P->Crowd->Locals[G.Member[0]];
        const auto& B=P->Crowd->Locals[G.Member[1]];
        if(Frame==1){G.Phase=720.;Stand({-3098.,-84.,.7},-133.f);}
        if(Once(.86f))P->PointAt();
        if(Once(2.98f))P->ReturnBlade();
        if(Once(3.11f))Trait(TEXT("halt_phase"),G.Phase);
        if(Once(3.54f))Trait(TEXT("pause_drift"),FMath::Abs(G.Phase-Traits.FindRef(TEXT("halt_phase"))));
        if(T>7.73f)Peak(TEXT("resumed"),G.Phase-Traits.FindRef(TEXT("halt_phase")));
        if(City->FamilyStop(G.Member[0]))
        {
            Peak(TEXT("spacing_change"),FMath::Abs(FVector::Dist2D(A.Ground,B.Ground)-67.));
            for(int32 K:G.Member)Peak(TEXT("cover"),City->Flights.FindChecked(K).Cover);
        }
    }
    else
    {
    if(Frame==1)
    {
        int32 Armoured=0;
        for(const auto& Guard:City->Sentinels)
        {
            const auto* Mesh=Guard.Body->GetSkeletalMeshAsset();
            const bool Layered=Mesh && Mesh->GetFName()==TEXT("SK_ShieldFootArmed");
            if(!Mesh || Guard.Body->GetNumMaterials()!=(Layered?1:2) || !Mesh->FindMorphTarget("ShaftR") ||
               !Mesh->FindMorphTarget("ShaftL") || !Mesh->FindMorphTarget("Blink") ||
               !Guard.Motion || !Guard.Motion->Ready(Guard.Check) ||
               FMath::Abs(Guard.Motion->Library.FindRef(Guard.Check)->GetPlayLength()-3.f)>.002f)
                {Finish(false,TEXT("Watch outfit, hands or guard stance"));return;}
            Armoured+=int32(Layered);
            for(int Slot=0;Slot<Guard.Body->GetNumMaterials();++Slot)
                if(!Guard.Body->GetMaterial(Slot) || Guard.Body->GetMaterial(Slot)->GetName().Contains(TEXT("WorldGrid")))
                {Finish(false,TEXT("Watch missing livery"));return;}
        }
        Trait(TEXT("lamellar"),Armoured);
        if(!Armoured || Armoured==City->Sentinels.Num()){Finish(false,TEXT("Single uniform"));return;}
        Stand({4789.,-339.,.5},0);
        if(!City->Clear({5224.,-367.,157.},{6290.,-974.,152.}))Trait(TEXT("occluded"));
        if(City->Clear({5224.,-367.,157.},{4791.,-339.,139.}))Trait(TEXT("open"));
    }
    if(Once(.89f) || Once(1.21f) || Once(1.72f))P->PointAt();
    if(Once(4.2f))P->ReturnBlade();
    if(Once(7.26f)){S->Cancel();Stand({5748.,27.,.5},0);}
    if(Once(7.81f))P->PointAt();
    if(Once(10.34f)){Trait(TEXT("inside"),City->Orders);S->Cancel();Stand({-3100.,-150.,.7},0);}
    if(Once(10.88f)||Once(11.22f)||Once(11.69f))P->PointAt();
    if(Once(18.36f))
    {
        Trait(TEXT("fled"),City->Frightened);
        Trait(TEXT("back"),City->Flights.Num());
        auto& Post=City->Sentinels[6];
        auto Ground=Post.Here+FRotator(0,Post.Yaw,0).Vector()*533.;
        S->Cancel();Stand(Ground,Post.Yaw+180.);
    }
    if(Once(18.96f))P->PointAt();
    for(const auto& G:City->Sentinels)
    {
        if(!G.Pole || !G.Motion || !G.Motion->Ready(G.Check) || !G.Motion->Ready(G.March) || !G.Motion->Ready(G.Rest) ||
           (G.Style==EGateArm::Sword && !G.Shield) || (G.Style==EGateArm::Lantern && (!G.Lamp || !G.Ember))){Finish(false,TEXT("Missing pose"));return;}
        if(!G.Body->IsVisible() || FVector::DistSquared(G.Here,P->GetActorLocation())>FMath::Square(1860.))continue;
        if(G.Pose>.91f && G.Style==EGateArm::Spear)
        {
            const FVector Root=G.Pole->GetComponentLocation();
            const FVector Dir=G.Pole->GetUpVector();
            const FName Left=TEXT("hand_l");
            const FTransform Hand=G.Body->GetSocketTransform(Left);
            const auto& Rig=G.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
            const FQuat Q=Hand.GetRotation()*Rig.GetBoneAbsoluteTransform(G.Body->GetBoneIndex(Left)).GetRotation().Inverse();
            const FVector Grip=Hand.GetLocation()+Q.RotateVector({7.24,-.53,-1.5});
            Peak(TEXT("staff_error"),FVector::Distance(Grip,Root+Dir*38.6));
            Peak(TEXT("tip_height"),Dir.Z);
            const double Near=FMath::PointDistToSegment(P->GetActorLocation(),Root,Root+Dir*174.6);
            Peak(TEXT("intrusion"),52.-Near);
            Trait(TEXT("brace_samples"));
        }
    }
    }
    int32 Family=INDEX_NONE;
    for(int J=0;J<P->Crowd->Kin.Pairs.Num();J++)
    {
        const auto& G=P->Crowd->Kin.Pairs[J];
        if(!City->FamilyStop(G.Member[0]))continue;
        Family=J;
        const auto& A=P->Crowd->Locals[G.Member[0]];
        const auto& B=P->Crowd->Locals[G.Member[1]];
        if(A.Link.Weight>.998f)
        {
            auto Grasp=[](const FResident& R)
            {
                const FName Bone=R.Link.bLead?"hand_r":"hand_l";
                const FTransform X=R.Body->GetSocketTransform(Bone);
                const auto& Bones=R.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
                const FQuat Q=X.GetRotation()*Bones.GetBoneAbsoluteTransform(R.Body->GetBoneIndex(Bone)).GetRotation().Inverse();
                return X.GetLocation()+Q.RotateVector(R.Link.Fit.Offset);
            };
            Peak(TEXT("linked_seam"),FVector::Dist(Grasp(A),Grasp(B)));
            Trait(TEXT("linked_samples"));
        }
    }
    if(bCompany)
    {
        const auto& G=P->Crowd->Kin.Pairs[0];
        const auto& A=P->Crowd->Locals[G.Member[0]];
        const auto& B=P->Crowd->Locals[G.Member[1]];
        const auto At=(A.Ground+B.Ground)*.5;
        const double Angle=FMath::SmoothStep(1.46,3.27,double(T));
        Scope(At+FVector(344.-294.*Angle,-143.-171.*Angle,129.),At+FVector(0,0,91.),56.f);
        constexpr float Shots[]={.61f,1.31f,1.59f,1.744f,1.82f,1.93f,2.13f,2.36f,2.74f,3.11f,3.54f,4.12f,4.68f,5.23f,6.12f,7.79f};
        for(int I=0;I<UE_ARRAY_COUNT(Shots);I++)Plate(Shots[I],FString::Printf(TEXT("Escape%02d"),I));
        if(T>8.12f)
        {
            Trait(TEXT("escorted"),City->Escorted);
            Trait(TEXT("shielded"),City->Shielded);
            Trait(TEXT("distance"),City->Retreated);
            Trait(TEXT("voices"),City->Voices);
            Finish(City->Swings==1 && !City->FamilyStop(G.Member[0]) && City->Escorted==1 && City->Shielded>=2 &&
                Traits.FindRef(TEXT("linked_samples"))>40 && Traits.FindRef(TEXT("linked_seam"))<2. &&
                Traits.FindRef(TEXT("spacing_change"))<1. && Traits.FindRef(TEXT("pause_drift"))<.001 &&
                Traits.FindRef(TEXT("resumed"))>12 && Traits.FindRef(TEXT("cover"))>.9,
                TEXT("Family keeps hands linked and resumes the route together"));
        }
        return;
    }
    if(!Name.Contains(TEXT("Chase")))
    {
        if(T<2.25f)Scope({4954,-194,156},{5214,-361,105},45.f);
        else if(T<4.4f)Scope({4921.,38.,162.},{5047,-362,102},64.f);
        else if(T<7.26f)Scope({5027.,-396.,149.},{5227.,-369.,122.},48.f);
        else if(T<10.34f)Scope({5508,208,191},{5757.,32.,113.},61.f);
        else if(T<18.36f && Family!=INDEX_NONE)
        {
            const auto& G=P->Crowd->Kin.Pairs[Family];
            auto Mid=(P->Crowd->Locals[G.Member[0]].Ground+P->Crowd->Locals[G.Member[1]].Ground)*.5;
            Scope(Mid+FVector(312.,-219.,176.),Mid+FVector(0,0,92.),47.f);
        }
        else if(T<18.36f)Scope({-2739.,171.,234.},{-3022.,-95.,80.},68.f);
        else Scope(City->Sentinels[6].Here+FVector(328.,188.,149.),
            City->Sentinels[6].Here+FVector(0,107.,106.),56.f);
    }
    if(T>7.05f && T<7.2f)Peak(TEXT("returned"),City->Sentinels[0].Pose);
    constexpr float Plates[]={.55f,1.38f,1.561f,1.727f,1.91f,2.07f,2.41f,2.82f,3.53f,4.14f,4.85f,5.71f,6.74f,
        8.61f,10.56f,11.52f,11.797f,12.08f,12.44f,12.91f,13.51f,14.6f,15.45f,16.34f,18.f,18.827f,19.71f,20.11f,20.5f,22.21f,24.56f};
    for(int I=0;I<UE_ARRAY_COUNT(Plates);I++)Plate(Plates[I],FString::Printf(TEXT("Spear%02d"),I));
    if(T>25.1f)
    {
        Trait(TEXT("orders"),City->Orders);
        Trait(TEXT("raised"),City->Raised);
        Trait(TEXT("voices"),City->Voices);
        Trait(TEXT("alarms"),City->Swings);
        Trait(TEXT("escorted"),City->Escorted);
        Trait(TEXT("shielded"),City->Shielded);
        Trait(TEXT("distance"),City->Retreated);
        Trait(TEXT("patrolled"),City->Patrolled);
        Finish(City->Orders==2 && Traits.FindRef(TEXT("inside"))==1. && Traits.FindRef(TEXT("returned"))<=.01 &&
            Traits.FindRef(TEXT("occluded"))==1. && Traits.FindRef(TEXT("open"))==1. &&
            Traits.FindRef(TEXT("staff_error"))<2. && Traits.FindRef(TEXT("brace_samples"))>36 &&
            City->Retreated>77. && City->Shielded>0 && City->Patrolled>3601. && City->Voices>=3,
            TEXT("Sentries, patrol, line of sight, shouts, pause, hands and dispersal"));
    }
}
