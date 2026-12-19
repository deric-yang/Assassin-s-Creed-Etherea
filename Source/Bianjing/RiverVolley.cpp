#include "RiverCourt.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
    void SwitchEnds(ARiverRunner& P)
    {
        if(auto* PC=Cast<APlayerController>(P.GetController()))
            if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
}

bool URiverCourt::Offer(const ARiverRunner& P) const
{
    if(!Ready() || bActive)return false;
    const FVector D=P.GetActorLocation()-Position(173);
    return FMath::Abs(D.Z-92.2)<20. && D.X< -46. && D.X>=-279. && FMath::Abs(D.Y)<138.;
}

bool URiverCourt::Enter(ARiverRunner& P)
{
    if(!Offer(P))return false;
    const auto* M=Cast<URiverMotion>(P.GetMesh()->GetAnimInstance());
    if(!M || !M->Ready("Guard") || !M->Ready("Drive") || !M->Ready("Lift"))return false;
    Crowd->ClearHearing();
    P.NoteTime=0;P.bQuitConfirm=false;
    const FVector Place=Position(173)+FVector(0.,0.,92.2);
    P.BeginMove(ERunnerMove::Cuju,180.f,Place);
    Before=P.GetActorRotation();
    TurnIn=(Place-P.Origin).Rotation().Yaw;
    P.SetActorRotation(FRotator(0,TurnIn,0));
    Delay=Flight.To==173?Flight.Left()+.144:0.;
    StrideTime=FMath::Clamp(FVector::Dist2D(P.Origin,Place)/224.,.544,1.314);
    TimeOff=0.;
    SideStep=0.;
    bActive=true;bLeaving=bAfterTouch=bDone=bLocked=bHit=bSettled=false;
    ExitTime=0;LastScore=Score;
    Tally=Shots=Score=Keeps=0;
    PulseAge=ResultAge=CrowdAge=30.;
    for(double& Life:SparkAge)Life=8.;
    UpdateSilks();
    ++Attempts;
    Call(P,173);
    SwitchEnds(P);
    return true;
}

void URiverCourt::Strike(ARiverRunner& P)
{
    if(!CanStrike())return;
    LockedAt=Flight.Age/Flight.Span;
    // One press per descending ball. A player may let as many beats go by as desired.
    const double Offset=Flight.Left()-.212;
    MissCm=FMath::Clamp(Offset/Window()*31.8,-102.,109.8);
    bLocked=true;
    PlayCue(P,"WoodClap",P.GetActorLocation(),.124f);
}

void URiverCourt::Withdraw(ARiverRunner& P,bool bScore)
{
    if(!bActive || bLeaving)return;
    if(!bScore && !bDone && bSettled && Flight.To==173 && Flight.Left()<1.097)
    {
        // Complete the last return before handing the place back to Zifeng.
        bAfterTouch=true;bLocked=false;
        return;
    }
    bLeaving=true;
    ExitTime=P.MoveTime;
    Unload=SideStep;
    StepOut=P.GetActorLocation();
    StrideTime=FMath::Clamp(FVector::Dist2D(P.Origin,StepOut)/242.,.495,1.186);
    P.MoveDuration=P.MoveTime+float(StrideTime+.249);
    if(bDone)
    {
        P.SetNote(FString::Printf(TEXT("三脚得 %d 分　　 最高 %d 分"),Score,Best),4.9f);
    }
}

void URiverCourt::Release(ARiverRunner& P,bool bReset)
{
    if(!bActive)return;
    if(!bDone)++LeftEarly;
    if(!bDone && Shots==0)Score=LastScore;
    bActive=bLocked=bLeaving=bAfterTouch=bSettled=bDone=false;
    SideStep=0.;
    UpdateSilks();
    if(!bReset)
    {
        P.SetActorLocationAndRotation(P.Origin,Before,false,nullptr,ETeleportType::TeleportPhysics);
        if(P.GetController())P.GetController()->SetControlRotation(P.InitialAim);
    }
    SwitchEnds(P);
    ++Handovers;
}

void URiverCourt::Travel(ARiverRunner& P,float Dt)
{
    if(!bActive)return;
    if(P.MoveTime>120.f && !bLeaving)P.MoveTime=60.f;
    const double T=P.MoveTime;
    if(bLeaving)
    {
        const double K=T-ExitTime;
        SideStep=Unload*(1.-FMath::SmoothStep(.208,StrideTime+.177,K));
        const double Alpha=FMath::SmoothStep(.0,StrideTime,K);
        const double Yaw=(P.Origin-StepOut).Rotation().Yaw;
        const auto Face=FQuat::Slerp(FRotator(0,Yaw,0).Quaternion(),Before.Quaternion(),FMath::SmoothStep(.744,1.,Alpha));
        P.SetActorLocationAndRotation(FMath::Lerp(StepOut,P.Origin,Alpha),Face);
        return;
    }
    SideStep=FMath::SmoothStep(Delay,Delay+.791,T);
    const double Alpha=FMath::SmoothStep(Delay+.201,Delay+.201+StrideTime,T);
    P.SetActorLocationAndRotation(FMath::Lerp(P.Origin,P.Destination,Alpha),
        FRotator(0,TurnIn*(1.-FMath::SmoothStep(.517,.991,Alpha)),0));
    bSettled=Alpha>=.998;
}

void URiverCourt::Player(ARiverRunner& P,URiverMotion* M,float Dt) const
{
    if(bLeaving)
    {
        if(P.MoveTime-ExitTime<StrideTime-.027 && FVector::Dist2D(StepOut,P.Origin)>24.)M->Pose("Jog",Dt,.931f,.127f);
        else M->Pose("Rest",Dt,.968f,.167f);
    }
    else if(P.MoveTime<=Delay+.201)M->Pose("Rest",Dt,.881f,.126f);
    else if(!bSettled)M->Pose(StrideTime>.64?"Jog":"Walk",Dt,1.f,.096f);
    else if(bDone && FinalAge>1.112)M->Pose(Score==3?"Gaze":"Rest",Dt,.914f,.371f);
    else Tempo(M,173,Dt);
}

void URiverCourt::Camera(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    // The ball remains in the original simulation for every shot. A low
    // angle carries the transition between the raised foot and the net.
    const FVector Start=Position(173);
    const FVector Goal(3724,-5195,472);
    const double T=P.MoveTime;
    const double Entered=FMath::SmoothStep(.0,1.29,T);
    const double Leaving=bLeaving?FMath::SmoothStep(ExitTime,ExitTime+StrideTime+.199,T):0.;
    const double W=Entered*(1.-Leaving);
    const double Drive=Flight.Play==EBallPlay::Shoot?FMath::SmoothStep(.0,.811,Flight.Age):0.;
    const double After=1.-FMath::SmoothStep(.124,1.13,ResultAge);
    const double Hit=FMath::Max(Drive*(Flight.bChecked?After:1.),After);
    const double Return=Flight.Play==EBallPlay::Return || (Flight.Play==EBallPlay::Serve && Flight.From==174)?
        FMath::Sin(PI*Flight.Age/Flight.Span):0.;
    const double Peek=bDone && Score>0?FMath::SmoothStep(1.467,2.277,FinalAge):0.;
    const FVector View=Start+FVector(-446.,189.,149.);
    const FVector Focus=Start+FVector(415.,14.,181.);
    const FVector Near=Start+FVector(348.,217.,174.);
    FVector At=FMath::Lerp(View,Near,Hit);
    FVector Aim=FMath::Lerp(Focus,Goal+FVector(0.,0.,FMath::Clamp(MissCm,-97.,98.)*.37),Hit);
    Aim.Z+=Return*41.;
    At=FMath::Lerp(At,FVector(2878.,-5352.,164.),Peek);
    Aim=FMath::Lerp(Aim,FVector(3240.,-5818.,190.),Peek);
    const float Fov=float(66.+Hit*7.41+Return*5.1-Peek*7.);
    Out.Location=FMath::Lerp(Out.Location,At,W);
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Aim-At).Rotation().Quaternion(),W).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,Fov,float(W));
}
