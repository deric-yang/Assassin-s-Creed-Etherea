#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Controller.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    const FVector Crest(-4269.,-1127.,709.24);
    const FVector RootOffset(0.,0.,92.2);
    const FTransform Rooftop(Crest-RootOffset);
    const FRotator ToWinder(0,83.,0);
    const FTransform Court(ToWinder,FVector(-5517.3,-3084.3,543.)-ToWinder.Vector()*96.2);
    bool ReadSwallow(const TArray<TSharedPtr<FJsonValue>>& Data,TArray<FTransform>& Track)
    {
        for(const auto& Key:Data)
        {
            const auto& A=Key->AsArray();
            if(A.Num()!=9)return false;
            auto V=[&](int32 I){return FVector(A[I]->AsNumber(),A[I+1]->AsNumber(),A[I+2]->AsNumber());};
            Track.Emplace(FRotationMatrix::MakeFromXZ(V(3),V(6)).ToQuat(),V(0));
        }
        return !Track.IsEmpty();
    }
    FTransform SampleKite(const TArray<FTransform>& Track,float Sec)
    {
        const float T=FMath::Clamp(Sec*30.f,0.f,float(Track.Num()-1));
        const int K=FMath::Min(FMath::FloorToInt(T),Track.Num()-2);
        FTransform Sample;
        Sample.Blend(Track[K],Track[K+1],T-float(K));
        return Sample;
    }
}
void ARiverRunner::HangKite()
{
    auto Data=River::Read(TEXT("Swallow"));
    TArray<FTransform> Anchor;
    if(!Data || !ReadSwallow(Data->GetArrayField(TEXT("collect")),PickTrack) ||
        !ReadSwallow(Data->GetArrayField(TEXT("offer")),PassTrack) ||
        !ReadSwallow(Data->GetArrayField(TEXT("anchor")),Anchor) || PickTrack.Num()<3 || PassTrack.Num()<3)return;
    KiteAnchor=Anchor[0];
    if(bHeron)
    {
        // Keep the same bamboo stay in the right hand throughout the turn.
        // Seat the kite beside the diagonal sword, following the spine.
        const FVector Shift(0.,24.8,0.);
        const FVector InWing=KiteAnchor.InverseTransformVectorNoScale(Shift);
        KiteAnchor.AddToTranslation(Shift);
        for(int32 I=0;I<PickTrack.Num();++I)
            PickTrack[I].AddToTranslation(PickTrack[I].TransformVectorNoScale(InWing)*FMath::SmoothStep(3.817,4.196,I/30.));
        for(int32 I=0;I<PassTrack.Num();++I)
            PassTrack[I].AddToTranslation(PassTrack[I].TransformVectorNoScale(InWing)*(1.-FMath::SmoothStep(.41,.918,I/30.)));
    }
    Rack=River::Item(this,RootComponent,TEXT("KiteRest"));
    Kite=River::Item(this,RootComponent,TEXT("Swallow"));
    if(!Rack || !Kite)return;
    Rack->SetAbsolute(true,true,true);
    Rack->SetWorldTransform(Court);
    Kite->SetAbsolute(true,true,true);
    Kite->SetLightingChannels(true,true,false);
    Kite->SetWorldTransform(PickTrack[0]*Rooftop);
}
bool ARiverRunner::NearKite() const
{
    if(!Kite || Mode!=ERunnerMove::Free || Swallow>=ESwallow::Carried)return false;
    const FVector D=GetActorLocation()-Crest;
    return D.Size2D()<123. && FMath::Abs(D.Z)<49.;
}
bool ARiverRunner::TakeKite()
{
    if(!NearKite())return false;
    SwallowFacing=GetActorRotation();
    BeginMove(ERunnerMove::Retrieve,5.146f,Crest);
    NoteTime=0;
    return true;
}
FString ARiverRunner::KiteReply(const FString& Speaker)
{
    if(!Kite)return {};
    if(Speaker==TEXT("B117") && Swallow==ESwallow::Missing)
    {
        bAdvised=true;
        return TEXT("ClimbingWay");
    }
    if(Speaker!=TEXT("B120"))return {};
    if(Swallow==ESwallow::Safe)return TEXT("Repaired");
    if(Swallow==ESwallow::Carried)
    {
        SwallowFacing=GetActorRotation();
        BeginMove(ERunnerMove::ReturnKite,5.957f,Court.GetLocation()+RootOffset);
        return TEXT("SwallowHome");
    }
    if(Swallow==ESwallow::Loose)
    {
        Swallow=ESwallow::Missing;
        if(!Bookmark)Bookmark=8;
        return TEXT("BrokenString");
    }
    return {};
}
void ARiverRunner::KiteMotion(float Dt)
{
    if(!Kite)return;
    const bool Pick=Mode==ERunnerMove::Retrieve;
    const bool Offer=Mode==ERunnerMove::ReturnKite;
    if(Pick || Offer)
    {
        const double T=FMath::SmoothStep(0.,Pick?.487:.684,double(MoveTime));
        const FQuat Turn=FQuat::Slerp(SwallowFacing.Quaternion(),Pick?FQuat::Identity:ToWinder.Quaternion(),T);
        SetActorLocationAndRotation(FMath::Lerp(Origin,Destination,T),Turn,false);
    }
    if(Pick)
    {
        Kite->SetWorldTransform(SampleKite(PickTrack,MoveTime-.487f)*Rooftop);
        if(MoveTime>1.741f && Swallow!=ESwallow::Carried)
        {
            if(Swallow==ESwallow::Loose && !Bookmark)Bookmark=8;
            Swallow=ESwallow::Carried;
            ++KiteTransfers;
            if(Sound)Sound->Cue("Tinder");
            SetNote(TEXT("回到纸马街，将纸燕还给安宁。"),6.36f);
        }
        return;
    }
    if(Offer && MoveTime>.684f)
    {
        if(Kite->GetAttachParent()==GetMesh())
        {
            KiteDeparture=Kite->GetComponentTransform();
            Kite->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
            Kite->SetAbsolute(true,true,true);
        }
        // The last stride is still settling when we unhook the frame.
        // Match that pose before the fixed hand-off to the shopkeeper.
        const float T=ExchangeTime();
        FTransform Offering=SampleKite(PassTrack,T)*Court;
        if(T<.241f)
        {
            FTransform Release;
            Release.Blend(KiteDeparture,Offering,FMath::SmoothStep(0.f,.241f,T));
            Offering=Release;
        }
        Kite->SetWorldTransform(Offering);
        if(ExchangeTime()>4.354f && Swallow==ESwallow::Carried)
        {
            Swallow=ESwallow::Safe;
            if(Bookmark==8)Bookmark=0;
            ++KiteTransfers;
            if(Sound)Sound->Cue("Tinder");
            SetNote(TEXT("纸燕有了避雨的地方。"),4.68f);
        }
        return;
    }
    if(Swallow==ESwallow::Carried && Kite->GetAttachParent()!=GetMesh())
    {
        auto* Chest=GetMesh();
        const FName Joint(TEXT("spine_03"));
        const FReferenceSkeleton& Rig=Chest->GetSkeletalMeshAsset()->GetRefSkeleton();
        int I=Rig.FindBoneIndex(Joint);
        if(I==INDEX_NONE)return;
        FTransform Rest=FTransform::Identity;
        while(I!=INDEX_NONE)
        {
            Rest=Rest*Rig.GetRefBonePose()[I];
            I=Rig.GetParentIndex(I);
        }
        const FTransform Held=KiteAnchor*FTransform(FRotator(0,90,0));
        Kite->SetAbsolute(false,false,false);
        Kite->AttachToComponent(Chest,FAttachmentTransformRules::KeepWorldTransform,Joint);
        Kite->SetRelativeTransform(Held.GetRelativeTransform(Rest));
    }
}
void ARiverRunner::KitePose(URiverMotion* Motion,float Dt)
{
    const bool Pick=Mode==ERunnerMove::Retrieve;
    const float Approach=Pick?.487f:.684f;
    if(MoveTime<Approach && FVector::Dist2D(Origin,Destination)>31.)
        Motion->Pose("Walk",Dt,.91f,.127f);
    else if(Pick)Motion->Pose("Gather",Dt,0,bHeron?.304f:.154f,FMath::Max(0.f,(MoveTime-Approach)*30.f/(PickTrack.Num()-1)));
    else Motion->Pose("Pass",Dt,0,.167f,ExchangeTime()/5.2f);
    if(!Kite || MoveTime<Approach)return;
    const double PassTime=Pick?MoveTime-Approach:ExchangeTime();
    const auto KiteLocal=Kite->GetComponentTransform().GetRelativeTransform(GetMesh()->GetComponentTransform());
    for(int I=0;I<2;++I)
    {
        const double D=I?-1.:1.;
        const double Engage=Pick?FMath::SmoothStep(.338+I*.073,.914+I*.167,PassTime):
                                  FMath::SmoothStep(I?(bHeron?1.082:.83):1.226,I?1.435:1.984,PassTime);
        const double Draw=Pick?FMath::SmoothStep(I?3.029:2.926,I?3.486:3.315,PassTime):
                                FMath::SmoothStep(I?2.78:2.657,I?3.274:3.178,PassTime);
        const auto Pin=KiteLocal.TransformPosition(FVector(13.8,D*12.4,6.7));
        if(I && bHeron && (Pick?PassTime>=3.486:PassTime<=1.082))
        {
            const auto& Rig=GetMesh()->GetSkeletalMeshAsset()->GetRefSkeleton();
            const int32 Tip=Rig.FindBoneIndex(TEXT("hand_r"));
            if(Tip!=INDEX_NONE)
            {
                const FVector Pad=Rig.GetBoneAbsoluteTransform(Tip).GetRotation().UnrotateVector(FRiverContact::BowlPad(1));
                // Grip applies its own easing. Doubling it would snap the
                // wrist as the elbow unfolds at the end of the reach.
                auto Mix=[&](double A,double B){return FMath::Clamp((PassTime-A)/(B-A),0.,1.);};
                const double Reach=Pick?Mix(3.486,3.812)*(1.-Mix(4.262,4.652)):
                                        Mix(0.,.357)*(1.-Mix(.807,1.082));
                Motion->Hands[I].Grip(Pin,Pad,float(Reach));
                continue;
            }
        }
        const auto Ax=KiteLocal.GetUnitAxis(EAxis::X);
        const double Yaw=FMath::Atan2(Ax.X,-Ax.Y);
        const double Cant=FMath::SmoothStep(66.,110.,Pin.Z);
        Motion->Hands[I].Cradle(I,Pin,FRiverContact::BowlPad(I),float(Engage*(1.-Draw)),
            -.68+.711*Cant,.25,.14,FMath::Clamp(Yaw,-1.89,1.89));
    }
}
void ARiverRunner::KiteView(FMinimalViewInfo& Out) const
{
    const bool Pick=Mode==ERunnerMove::Retrieve;
    const double T=MoveTime;
    const double U=FMath::SmoothStep(0.,Pick?.984:1.26,T)*(1.-FMath::SmoothStep(MoveDuration-.674, double(MoveDuration),T));
    const double Kneel=FMath::SmoothStep(.691,1.69,T)*(1.-FMath::SmoothStep(2.91,3.75,T));
    const double Give=FMath::SmoothStep(2.11,5.18,T);
    const FVector Aim=Pick?Rooftop.TransformPosition(FVector(21.+Kneel*21.,0.,120.-Kneel*38.)):
        Court.TransformPosition(FVector(45.+Give*7.,Give*19.,121.));
    const FVector Cam=Pick?Rooftop.TransformPosition(FVector(148.-T*42.,213.-Kneel*45.,159.-Kneel*27.)):
        Court.TransformPosition(FVector(-47.+Give*49.,-245.+Give*31.,153.+Give*4.));
    const FVector OldAim=Out.Location+Out.Rotation.Vector()*FVector::Dist(Aim,Out.Location);
    const FVector A=Out.Location-Aim,B=Cam-Aim;
    const FQuat Arc=FQuat::Slerp(A.Rotation().Quaternion(),B.Rotation().Quaternion(),U);
    Out.Location=Aim+Arc.GetForwardVector()*FMath::Lerp(A.Size(),B.Size(),U);
    Out.Rotation=(FMath::Lerp(OldAim,Aim,U)-Out.Location).Rotation();
    Out.FOV=FMath::Lerp(Out.FOV,Pick?54.f:49.f,float(U));
}

void ARiverRunner::SettleKite()
{
    if(!Kite)return;
    if(Swallow==ESwallow::Carried)
    {
        KiteMotion(0);
        return;
    }
    Kite->SetAbsolute(true,true,true);
    if(Swallow==ESwallow::Safe)Kite->SetWorldTransform(PassTrack.Last()*Court);
    else Kite->SetWorldTransform(PickTrack[0]*Rooftop);
}
