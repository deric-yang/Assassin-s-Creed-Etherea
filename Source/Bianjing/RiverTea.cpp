#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Camera/CameraTypes.h"
#include "GameFramework/Controller.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
    // The bench opens toward the rear garden. The capsule stays in the aisle,
    // with the animated pelvis going back over the bench on the sit transition.
    const FVector ChairMark(-2390.4,1243.3,124.55);
    const FRotator ToPond(0.,90.,0.);
    double Ease(double T,double A,double B){return FMath::SmoothStep(A,B,T);}
}
bool ARiverRunner::AtTable() const
{
    FVector Dist=GetActorLocation()-ChairMark;
    if(FMath::Abs(Dist.Z)>18. || FMath::Abs(Dist.X)>151.)return false;
    // Don't slide through the bench or the lip of the service counter.
    return Dist.Y> -37. && Dist.Y<29.;
}
void ARiverRunner::TakeTea()
{
    SeatAim=GetActorRotation();
    TeaBeat=0;
    bStandEarly=false;
    BeginMove(ERunnerMove::Tea,11.84f,ChairMark);
    NoteTime=0;
}
void ARiverCrowd::GreetTea(ARiverRunner* P)
{
    for(int32 I=0;I<Locals.Num();++I)
        if(Locals[I].Key==TEXT("B51"))
        {
            if(Current!=I || SpeechTime<.15f)Call(I,P,true);
            return;
        }
}
void ARiverRunner::TeaTick()
{
    // Once the player starts to lift the bowl, finish the gesture before standing.
    if(bStandEarly && MoveTime>=5.915f && MoveTime<9.775f)MoveTime=9.775f;
    const double T=MoveTime;
    SetActorLocationAndRotation(FMath::Lerp(Origin,Destination,Ease(T,0.,.698)),
        FQuat::Slerp(SeatAim.Quaternion(),ToPond.Quaternion(),Ease(T,.08,.72)),false);
    if(T>1.85 && TeaBeat<1){TeaBeat=1;if(Crowd)Crowd->GreetTea(this);}
    if(T>3.21 && TeaBeat<2)
    {
        TeaBeat=2;
        if(Sound)Sound->Cue("Pour");
    }
    if(T>9.072 && TeaBeat<3)
    {
        TeaBeat=3;
        if(!bStandEarly && Sound)Sound->Cue("Cup");
    }
    if(T>=9.72 && Controller)
        Controller->SetControlRotation(FQuat::Slerp(InitialAim.Quaternion(),FRotator(-8,172,0).Quaternion(),Ease(T,9.72,10.989)).Rotator());
}
void ARiverRunner::LeaveTable()
{
    if(TeaBeat>=3 && !bStandEarly)++Servings;
    TeaBeat=0;
    GetMesh()->SetRelativeLocation(FVector(0,0,-92.2));
}
void ARiverRunner::TeaPose(URiverMotion* M,float Dt)
{
    const float T=MoveTime;
    if(T<.635f)M->Pose("Walk",Dt,.9f,.17f);
    else if(T<1.935f)M->Pose("Sit",Dt,0,.16f,FMath::Clamp((T-.635f)/1.3f,0.f,.999f));
    else if(T<10.f)
    {
        const float At=bStandEarly && T>4.96f && T<9.775f?4.96f:T;
        if(M->Ready("Taste"))M->Pose("Taste",Dt,0,.16f,At*.1f);
        else M->Pose("Seat",Dt,1,.16f);
    }
    else if(T<11.04f)M->Pose("Stand",Dt,0,.16f,FMath::Clamp((T-10.f)/1.0333f,0.f,.999f));
    else M->Pose("Rest",Dt,1,.24f);
    const double X=-30.*Ease(T,.145,.709)-14.4*Ease(T,.7,1.926)-12.3*Ease(T,1.935,2.095)
          +12.7*Ease(T,10.,10.16)+44.*Ease(T,10.33,11.33);
    GetMesh()->SetRelativeLocation(FVector(X,0,-92.2));
}
void ARiverRunner::TeaFrame(FMinimalViewInfo& Out) const
{
    const double T=MoveTime;
    const double Weight=Ease(T,0.,1.37)*(1.-Ease(T,10.41,11.83));
    const double Arc=Ease(T,1.15,4.52)-Ease(T,8.47,10.93);
    const double Lift=Ease(T,4.56,6.417)-Ease(T,8.07,10.1);
    const FVector Shot=FMath::Lerp(FVector(-2619,1176,171),FVector(-2491,1267,151),Arc)+FVector(7.,99.,-25.)*Lift;
    const FVector Focus=FMath::Lerp(FVector(-2359,1243,135),FVector(-2326,1255,135),Arc)+FVector(-46.,-36.,-4.)*Lift;
    Out.Location=FMath::Lerp(Out.Location,Shot,Weight);
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Focus-Shot).Rotation().Quaternion(),Weight).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,66.f-15.f*float(Arc),float(Weight));
}

namespace
{
    bool ReadService(TArray<FTransform>& Track,const TArray<TSharedPtr<FJsonValue>>& Keys)
    {
        Track.Reset(Keys.Num());
        for(auto& Frame:Keys)
        {
            const auto& A=Frame->AsArray();
            if(A.Num()!=9)return false;
            auto Vector=[&](int32 N){return FVector(A[N]->AsNumber(),A[N+1]->AsNumber(),A[N+2]->AsNumber());};
            Track.Emplace(FRotationMatrix::MakeFromXZ(Vector(3),Vector(6)).ToQuat(),Vector(0));
        }
        return Track.Num()>1;
    }
    FTransform ReadPose(const TArray<FTransform>& Track,float T)
    {
        const float U=FMath::Clamp(T*30.f,0.f,float(Track.Num()-1));
        int32 I=FMath::Min(Track.Num()-2,FMath::FloorToInt(U));
        FTransform Blend;
        Blend.Blend(Track[I],Track[I+1],U-float(I));
        return Blend;
    }
}
bool ARiverCrowd::LayTable()
{
    auto Keys=River::Read("TeaService");
    if(!Keys || !ReadService(PourTrack,Keys->GetArrayField(TEXT("host"))) ||
        !ReadService(DrinkTrack,Keys->GetArrayField(TEXT("guest"))))return false;
    Ewer=River::Item(this,GetRootComponent(),TEXT("WaterEwer"));
    Bowl=River::Item(this,GetRootComponent(),TEXT("HareBowl"));
    Whisked=River::Item(this,GetRootComponent(),TEXT("CloudTea"));
    Pouring=River::Item(this,GetRootComponent(),TEXT("KettleStream"));
    if(!Ewer || !Bowl || !Whisked || !Pouring)return false;
    Pouring->SetCastShadow(false);
    Pouring->SetVisibility(false);
    Ewer->SetWorldTransform(PourTrack[0]);
    Bowl->SetWorldTransform(DrinkTrack[0]);
    Whisked->SetVisibility(false);
    UE_LOG(LogTemp,Display,TEXT("BIAN tea table %d / %d"),PourTrack.Num(),DrinkTrack.Num());
    return true;
}
bool ARiverCrowd::Serve(FResident& N,ARiverRunner* P,const FVector& Loc,float Dt)
{
    if(!Ewer || !Bowl || !Whisked || !Pouring || !N.Motion->Ready("Brew"))return false;
    const bool bServing=P->Mode==ERunnerMove::Tea;
    const float T=bServing?P->MoveTime:0.f;
    const float PotTime=bServing?FMath::Min(6.999f,T):.11f+.53f*(.5f+.5f*FMath::Sin(Clock*1.12f));
    const float CupTime=P->bStandEarly?0.f:T;
    N.Yaw=-171.918f;
    N.Body->SetWorldLocationAndRotation(Loc,FRotator(0,N.Yaw-90,0));
    N.Motion->Pose("Brew",Dt,0.f,.21f,PotTime/7.f);
    Ewer->SetWorldTransform(ReadPose(PourTrack,PotTime));
    const FTransform Cup=ReadPose(DrinkTrack,CupTime);
    Bowl->SetWorldTransform(Cup);
    const double Fill=Ease(T,3.226,5.119)*(1.-.49*Ease(CupTime,7.32,8.05));
    const double Wet=Ease(T,3.19,3.43)*(1.-Ease(T,5.04,5.344));
    Whisked->SetVisibility(Fill>.002);
    if(Fill>.002)
    {
        const double R=FMath::Lerp(.586,1.025,FMath::Sqrt(Fill));
        const FQuat Tilt=FQuat::Slerp(FQuat::Identity,Cup.GetRotation(),.72);
        Whisked->SetWorldTransform(FTransform(Tilt,Cup.TransformPosition(FVector(0,0,3.+3.97*Fill)),FVector(R,R,1)));
    }
    Pouring->SetVisibility(Wet>.001);
    if(Wet>.001)
    {
        const FVector Tip=Ewer->GetComponentTransform().TransformPosition(FVector(32.6,0.,23.9));
        const FVector Lip=Cup.TransformPosition(FVector(0.,0.,3.+4.*Fill));
        const FVector D=FMath::Lerp(Tip,Lip,Ease(T,3.19,3.29))-Tip;
        if(D.SizeSquared()>.01)
        {
            const double W=FMath::Sqrt(Wet)*(.941+.092*FMath::Sin(T*21));
            Pouring->SetWorldTransform(FTransform(FRotationMatrix::MakeFromXZ(D,FVector(-1.,-.15,0.)).ToQuat(),Tip,FVector(D.Size()*.01,W,W)));
            ++PourFrames;
        }
    }
    if(CupTime>7.224 && CupTime<8.17)++SipFrames;
    return true;
}
