#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverMotion.h"
#include "RiverSound.h"

namespace
{
    constexpr double Fall=100./60.;
    constexpr double OutOfHay=212./60.;
    const FVector Bed(3900.,0.,227.6);

    // Synchronized to the same runner root curve as Tools/stride_hay.py.
    // Leave the solid cart before descending to the cobbles. The *body*
    // folds into the hay, the collision capsule always stays outside wood.
    FVector Track(double T)
    {
        return Bed-FVector(321.*FMath::SmoothStep(0.,3.16,T),0.,135.4*FMath::SmoothStep(2.30,2.682,T));
    }
}

void ARiverRunner::ClearStraw()
{
    for(auto& Bit:Chaff)if(IsValid(Bit))Bit->DestroyComponent();
    Chaff.Reset();
}

void ARiverRunner::StrawStep()
{
    if(Mode==ERunnerMove::Dive)
    {
        StrawSeat=Origin;
        if(Chaff.IsEmpty())
        {
            auto* Straw=River::Asset<UStaticMesh>(TEXT("Kit/SM_Chaff"));
            if(!Straw)return;
            for(int32 I=0;I<66;++I)
            {
                auto* C=River::Movable<UStaticMeshComponent>(this,GetRootComponent());
                C->SetVisibility(false);
                C->SetUsingAbsoluteLocation(true);
                C->SetUsingAbsoluteRotation(true);
                C->SetCastShadow(false);
                C->SetStaticMesh(Straw);
                Chaff.Add(C);
            }
        }
        return;
    }
    const double T=MoveTime;
    const FVector Goal=Track(T);
    FHitResult Contact;
    SetActorLocation(Goal,true,&Contact);
    if(Contact.bBlockingHit && FVector::Dist(GetActorLocation(),Goal)>3.)
    {
        EndMove(true);
        return;
    }
    if(Sound)
    {
        const auto Beat=[&](double At){return T>=At && T-GetWorld()->GetDeltaSeconds()<At;};
        if(Beat(.578))Sound->Theatre("Rustle",Goal,.44f);
        if(Beat(1.532))Sound->Theatre("Rustle",Goal,.29f);
        if(Beat(2.60))Sound->Footfall(FVector(3568.,17.,.4),291.f,true);
        if(Beat(2.755))Sound->Footfall(FVector(3611.,-16.,.4),129.f,false);
    }
    FRandomStream Seeds(2809);
    for(int32 I=0;I<Chaff.Num();++I)
    {
        const int32 Event=I<38?0:I<54?1:2;
        const double Sec=T-Seeds.FRandRange(.0f,.104f)-(Event==0?.0:Event==1?.528:1.54);
        const double Speed=Event?1.:1.46;
        const double X=Seeds.FRandRange(-72.f,65.f)-(Event==0?22.:Event==1?62.:134.);
        const double Y=Seeds.FRandRange(-55.f,55.f);
        const double Z=Seeds.FRandRange(218.f,344.f)*Speed;
        const double Swing=Seeds.FRandRange(-121.f,96.f)*Speed;
        const double Lean=Seeds.FRandRange(40.f,167.f)*FMath::Sign(Y)*Speed;
        const double Angle=Seeds.FRandRange(-180.f,180.f);
        const double Length=Seeds.FRandRange(6.f,17.f);
        const double Age=Sec/(2.*Z/904.);
        auto* Flake=Chaff[I].Get();
        if(Age<=0. || Age>=1.){Flake->SetVisibility(false);continue;}
        const double Fade=1.-FMath::SmoothStep(.631,1.,Age);
        const double Drift=(1.-FMath::Exp(-2.46*Sec))/2.46;
        Flake->SetWorldLocationAndRotation(FVector(3900.+X+Swing*Drift,Y+Lean*Drift,138.+Sec*(Z-452.*Sec)),
            FRotator(Angle*.68+Sec*486.,Angle+Sec*Swing*2.,-Angle*Age));
        Flake->SetWorldScale3D(FVector(Length,.527,.371)*Fade);
        Flake->SetVisibility(true);
    }
}

void ARiverRunner::StrawPose(URiverMotion& Motion,float Dt)
{
    const bool Air=Mode==ERunnerMove::Dive;
    if(Motion.Ready("Sheaf"))
    {
        // Maintain one playhead across the state boundary. A conventional
        // landing would plant the feet on the cart and pull the body upright.
        Motion.Pose("Sheaf",Dt,0.f,.177f,float((MoveTime+(Air?0.:Fall))/(Fall+OutOfHay)));
        return;
    }
    if(Air)Motion.Pose("Dive",Dt,1.f,.15f,.5f*MoveTime/MoveDuration);
    else Motion.Pose("Tuck",Dt,1.f,.13f,FMath::SmoothStep(1.73f,3.42f,MoveTime));
}

void ARiverRunner::StrawCamera(FMinimalViewInfo& Out)const
{
    const bool Air=Mode==ERunnerMove::Dive;
    const double T=Air?double(MoveTime)-Fall:double(MoveTime);
    const double Blend=FMath::SmoothStep(-Fall,-1.18,T)*(1.-FMath::SmoothStep(2.433,OutOfHay,T));
    if(Blend<=0.)return;
    const FVector Start=Air?Origin:StrawSeat;
    // Follow an arc about the actor. A straight chord between the shoulder
    // and side views crosses the actor mid-air, causing a whip pan. Ease the
    // root through impact with a small, symmetric shutter (in seconds).
    const double Open=.178;
    const double Edge=FMath::Clamp(T+Open,0.,2.*Open);
    const double LensT=T-Edge*Edge/(4.*Open);
    const double U=FMath::Clamp(1.+LensT/Fall,0.,1.);
    const double Cross=FMath::SmoothStep(.022,1.,U);
    const double Rise=FMath::SmoothStep(.405,1.883,T);
    const double Follow=FMath::SmoothStep(.831,2.732,T);
    const double Settle=FMath::SmoothStep(-.482,.133,T);
    FVector Centre=FMath::Lerp(Start,Bed,U);
    Centre.Z=Start.Z+(Bed.Z-Start.Z)*U*U+540.*U*(1.-U);
    Centre+=FVector(-31.*Settle,0.,54.-138.6*Settle);
    const double Az=FMath::DegreesToRadians(7.77+85.37*Cross);
    const double Range=311.+145.7*Cross;
    FVector Eye=Centre+FVector(Range*FMath::Cos(Az),-Range*FMath::Sin(Az),93.+84.*Cross);
    Eye+=FVector(52.*Follow,68.*Rise,-43.*Follow);
    Centre+=FVector(-265.*Follow,0.,45.*Rise-82.*FMath::SmoothStep(2.17,2.81,T));
    Out.Location=FMath::Lerp(Out.Location,Eye,Blend);
    const auto Aim=(Centre-Out.Location).Rotation();
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Aim.Quaternion(),Blend).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,float(77.-16.*FMath::SmoothStep(-.541,.389,T)+7.*Follow),float(Blend));
}
