#include "RiverMode.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "RiverAssets.h"
#include "RiverMotion.h"
#include "RiverSound.h"

namespace
{
    constexpr double Fall=100./60.;
    constexpr int32 Pieces=66;
    struct FFlurry
    {
        double Start,Power,Swing,Lean,Angle,Length;
        FVector Foot;
    };

    // Sample once, then advance an analytic burst. All three beats share
    // one mesh, one moving instance buffer and the same local time origin.
    const TArray<FFlurry>& Seeds()
    {
        static const TArray<FFlurry> Batch=[]()
        {
            TArray<FFlurry> List;
            List.Reserve(Pieces);
            FRandomStream Stream(2809);
            for(int32 I=0;I<Pieces;++I)
            {
                auto& S=List.AddDefaulted_GetRef();
                const int32 Event=I<36?0:I<52?1:2;
                S.Start=Stream.FRandRange(.0f,.095f)+(Event==0?.0:Event==1?.491:1.005);
                const double Gain=Event?1.:1.34;
                const double X=Stream.FRandRange(-41.f,41.f)-(Event==0?12.:Event==1?61.:108.);
                const double Y=Stream.FRandRange(-49.f,49.f);
                S.Foot=FVector(3900.+X,Y,137.);
                S.Power=Stream.FRandRange(202.f,344.f)*Gain;
                S.Swing=Stream.FRandRange(-119.f,83.f)*Gain;
                S.Lean=Stream.FRandRange(49.f,174.f)*FMath::Sign(Y)*Gain;
                S.Angle=Stream.FRandRange(-180.f,180.f);
                S.Length=Stream.FRandRange(6.f,16.f);
            }
            return List;
        }();
        return Batch;
    }
    const FVector Bed(3900.,0.,227.6);

    // Synchronized to the same runner root curve as Tools/stride_hay.py.
    // Leave the solid cart before descending to the cobbles. The *body*
    // folds into the hay, the collision capsule always stays outside wood.
    FVector Track(double T)
    {
        return Bed-FVector(321.*FMath::SmoothStep(0.,2.24,T),0.,135.4*FMath::SmoothStep(1.535,1.935,T));
    }
}

void ARiverRunner::ClearStraw()
{
    if(IsValid(Chaff))Chaff->DestroyComponent();
    Chaff=nullptr;
    Flakes.Reset();
    FlyingStraw=0;
}

void ARiverRunner::StrawStep()
{
    if(Mode==ERunnerMove::Dive)
    {
        StrawSeat=Origin;
        if(!Chaff)
        {
            auto* Straw=River::Asset<UStaticMesh>(TEXT("Kit/SM_Chaff"));
            if(!Straw)return;
            Chaff=River::Movable<UInstancedStaticMeshComponent>(this,GetRootComponent());
            Chaff->SetAbsolute(true,true,true);
            Chaff->SetWorldTransform(FTransform(FVector(3900.,0.,137.)));
            Chaff->SetCastShadow(false);
            Chaff->SetCanEverAffectNavigation(false);
            Chaff->SetStaticMesh(Straw);
            Flakes.Init(FTransform(FQuat::Identity,FVector::ZeroVector,FVector::ZeroVector),Pieces);
            Chaff->AddInstances(Flakes,false,false,false);
            Chaff->SetVisibility(false);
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
        if(Beat(.499))Sound->Theatre("Rustle",Goal,.44f);
        if(Beat(1.028))Sound->Theatre("Rustle",Goal,.29f);
        if(Beat(1.831))Sound->Footfall(FVector(3579.,20.,.4),291.f,true);
        if(Beat(1.915))Sound->Footfall(FVector(3636.,-19.,.4),129.f,false);
    }
    if(!Chaff || T>2.)return;
    FlyingStraw=0;
    const auto& Spray=Seeds();
    const FVector Pivot=Chaff->GetComponentLocation();
    for(int32 I=0;I<Pieces;++I)
    {
        const auto& S=Spray[I];
        const double Sec=T-S.Start;
        const double Age=Sec/(2.*S.Power/981.);
        auto& Pose=Flakes[I];
        if(Age<=0. || Age>=1.){Pose.SetScale3D(FVector::ZeroVector);continue;}
        ++FlyingStraw;
        const double Fade=1.-FMath::SmoothStep(.644,1.,Age);
        const double Drift=(1.-FMath::Exp(-2.46*Sec))/2.46;
        Pose=FTransform(FRotator(S.Angle*.68+Sec*486.,S.Angle+Sec*S.Swing*2.,-S.Angle*Age),
            S.Foot-Pivot+FVector(S.Swing*Drift,S.Lean*Drift,Sec*(S.Power-490.5*Sec)),
            FVector(S.Length,.527,.371)*Fade);
    }
    if(Chaff->IsVisible()!=(FlyingStraw>0))Chaff->SetVisibility(FlyingStraw>0);
    if(FlyingStraw>0)Chaff->BatchUpdateInstancesTransforms(0,Flakes,false,true,true);
}

void ARiverRunner::StrawPose(URiverMotion& Motion,float Dt)
{
    const bool Air=Mode==ERunnerMove::Dive;
    if(Motion.Ready("Sheaf"))
    {
        // Maintain one playhead across the state boundary. A conventional
        // landing would plant the feet on the cart and pull the body upright.
        Motion.Pose("Sheaf",Dt,0.f,.177f,float((MoveTime+(Air?0.:Fall))/(Fall+StrawSpan)));
        return;
    }
    if(Air)Motion.Pose("Dive",Dt,1.f,.15f,.5f*MoveTime/MoveDuration);
    else Motion.Pose("Tuck",Dt,1.f,.13f,FMath::SmoothStep(1.19f,2.44f,MoveTime));
}

void ARiverRunner::StrawCamera(FMinimalViewInfo& Out)const
{
    const bool Air=Mode==ERunnerMove::Dive;
    const double T=Air?double(MoveTime)-Fall:double(MoveTime);
    const double Blend=FMath::SmoothStep(-Fall,-1.18,T)*(1.-FMath::SmoothStep(1.782,double(StrawSpan),T));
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
    const double Rise=FMath::SmoothStep(.374,1.151,T);
    const double Follow=FMath::SmoothStep(.622,1.913,T);
    const double Settle=FMath::SmoothStep(-.482,.133,T);
    FVector Centre=FMath::Lerp(Start,Bed,U);
    Centre.Z=Start.Z+(Bed.Z-Start.Z)*U*U+540.*U*(1.-U);
    Centre+=FVector(-31.*Settle,0.,54.-138.6*Settle);
    const double Az=FMath::DegreesToRadians(7.77+85.37*Cross);
    const double Range=311.+145.7*Cross;
    FVector Eye=Centre+FVector(Range*FMath::Cos(Az),-Range*FMath::Sin(Az),93.+84.*Cross);
    Eye+=FVector(52.*Follow,68.*Rise,-43.*Follow);
    Centre+=FVector(-265.*Follow,0.,47.*Rise-86.*FMath::SmoothStep(1.48,2.044,T));
    Out.Location=FMath::Lerp(Out.Location,Eye,Blend);
    const auto Aim=(Centre-Out.Location).Rotation();
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Aim.Quaternion(),Blend).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,float(77.-16.*FMath::SmoothStep(-.541,.389,T)+7.*Follow),float(Blend));
}
