#include "RiverSteel.h"
#include "RiverMode.h"
#include "RiverGarden.h"
#include "RiverWard.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverAssets.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/SkeletalMesh.h"
#include "ProceduralMeshComponent.h"

ARiverSteel::ARiverSteel()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostUpdateWork;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Weapon"));
}
float ARiverSteel::FForm::Distance(float AtFrame) const
{
    if(Path.IsEmpty())return 0.f;
    const float T=FMath::Clamp(AtFrame,0.f,End);
    const int32 K=FMath::FloorToInt(T);
    return FMath::Lerp(Path[K],Path[FMath::Min(K+1,Path.Num()-1)],T-K);
}
void ARiverSteel::Equip(ARiverRunner* OwnerRunner)
{
    Player=OwnerRunner;
    auto Data=River::Read(TEXT("Steel"));
    const auto* Motion=Cast<URiverMotion>(Player->GetMesh()->GetAnimInstance());
    if(!Data || !Motion)return;
    const TCHAR* Keys[]={TEXT("CutA"),TEXT("CutB"),TEXT("CutC"),TEXT("Watch"),TEXT("Draw")};
    for(int I=0;I<5;I++)
    {
        FForm& F=Forms[I];
        F.Name=FName(Keys[I]);
        if(!Motion->Ready(F.Name) || !Data->HasField(Keys[I]))return;
        const auto& Row=Data->GetObjectField(Keys[I]);
        for(const auto& V:Row->GetArrayField(TEXT("reach")))F.Path.Add(float(V->AsNumber()));
        if(F.Path.Num()<2)return;
        F.End=F.Path.Num()-1;
        F.Chain=float(Row->GetNumberField(TEXT("join")));
        auto& Hit=Row->GetArrayField(TEXT("live"));
        F.From=Hit[0]->AsNumber();F.To=Hit[1]->AsNumber();
    }
    auto Belt=[&](const TCHAR* Name)
    {
        const auto& A=Data->GetObjectField(TEXT("belt"))->GetArrayField(Name);
        return FVector(A[0]->AsNumber(),A[1]->AsNumber(),A[2]->AsNumber());
    };
    Grip=Belt(TEXT("grip"));Place=Belt(TEXT("place"));
    Edge=Belt(TEXT("edge"));Axis=Belt(TEXT("direction"));
    AddTickPrerequisiteComponent(Player->GetMesh());
    Forge();
    bFit=Sword && Slipstream && Sword->GetMaterial(0) && Slipstream->GetMaterial(0);
    UE_LOG(LogTemp,Display,TEXT("BIAN steel attached=%d"),int32(bFit));
}
bool ARiverSteel::Allowed() const
{
    return bFit && Player && !Player->bHelp && !Player->bMap && !Player->bTitle && !Player->bFraming &&
        !Player->bQuitConfirm && !Player->bWaitingForPrint && Player->Mode==ERunnerMove::Free &&
        Player->GetCharacterMovement()->IsMovingOnGround();
}
bool ARiverSteel::IsBusy() const
{
    return State==EPhase::Attacking || State==EPhase::Drawing || State==EPhase::Returning;
}
bool ARiverSteel::IsDrawn() const
{
    return State==EPhase::Attacking || State==EPhase::Ready ||
        ((State==EPhase::Drawing || State==EPhase::Returning) && At>=Forms[4].Chain);
}
bool ARiverSteel::CanMove() const
{
    return !IsBusy() || (State==EPhase::Attacking && Queue==0 && At>(Active==2?62.f:Forms[Active].Chain+4.f));
}
int32 ARiverSteel::Stage() const
{
    return State==EPhase::Attacking?Active+1:0;
}
float ARiverSteel::Clasp() const
{
    if(IsDrawn())return 1.f;
    if(State==EPhase::Packed)return 0.f;
    return FMath::SmoothStep(6.f,Forms[4].Chain,At);
}
void ARiverSteel::Attack()
{
    if(!Allowed())return;
    bPutAway=false;
    const int32 Limit=Stage()?3-Stage():3;
    if(State==EPhase::Attacking && At>Forms[Active].Chain+3.f)
    {
        if(At>=Forms[Active].End-15.f)Queue=1;
        return;
    }
    Queue=FMath::Min(Limit,Queue+1);
    if(State==EPhase::Packed)Draw();
    else if(State==EPhase::Returning)State=EPhase::Drawing;
    else if(State==EPhase::Ready)Swing(0);
}
void ARiverSteel::Toggle()
{
    if(!Allowed())return;
    if(State==EPhase::Packed){Queue=0;Draw();}
    else if(State==EPhase::Ready)Sheathe();
    else if(State==EPhase::Returning){Queue=0;State=EPhase::Drawing;}
    else {Queue=0;bPutAway=true;}
}
void ARiverSteel::Cancel()
{
    Wait=At=Prev=StillTime=Pause=Lens=Kick=0.f;
    Live=bPast=bPutAway=bOut=false;
    State=EPhase::Packed;
    Active=Queue=0;
    Track.Reset();
}
void ARiverSteel::Guard()
{
    State=EPhase::Ready;
    At=Prev=0.f;Live=false;
    Wait=4.28f;
    if(Queue)Swing(0);
    else if(bPutAway)Sheathe();
}
void ARiverSteel::Draw()
{
    State=EPhase::Drawing;
    At=Prev=0.f;bPutAway=bSounded=false;
    Player->ConsumeMovementInputVector();
    Player->GetCharacterMovement()->StopMovementImmediately();
}
void ARiverSteel::Sheathe()
{
    Queue=0;
    State=EPhase::Returning;
    At=Forms[4].End;
    bSounded=false;
}
void ARiverSteel::Swing(int32 Which,float Offset)
{
    Active=Which;
    State=EPhase::Attacking;
    At=FMath::Clamp(Offset,0.f,3.5f);
    Prev=0.f;
    Queue=FMath::Max(0,Queue-1);
    Live=bSounded=false;
    ++Started;
    if(Which==2)++Combinations;
    Player->GetCharacterMovement()->StopMovementImmediately();
    Player->ConsumeMovementInputVector();
    if(Player->bLeaning && Player->GetController())
        Player->SetActorRotation(FRotator(0.,Player->GetController()->GetControlRotation().Yaw,0.));
    bLow=Player->Garden.IsValid() && Player->Garden->NearLow(Player->GetActorLocation()-FVector(0,0,92.),Player->GetActorForwardVector());
    if(bLow)++LowCuts;
    if(Player->Ward.IsValid())Player->Ward->Warn();
    if(Player->Eaves)Player->Eaves->Alarm();
}
void ARiverSteel::Advance(float Dt)
{
    if(!bFit)return;
    Age+=Dt;
    if(Player->Mode!=ERunnerMove::Free || !Player->GetCharacterMovement()->IsMovingOnGround())
    {
        Cancel();
        return;
    }
    Kick=FMath::Max(0.f,Kick-Dt*6.6f);
    Lens=FMath::FInterpTo(Lens,Live?1.f:0.f,Dt,Live?18.f:7.f);
    if(State==EPhase::Packed)return;
    if(Player->bHelp || Player->bMap || Player->bQuitConfirm || Player->bFraming)
    {
        Live=false;
        return;
    }
    const bool Walking=Player->GetVelocity().SizeSquared2D()>196. || !Player->GetPendingMovementInputVector().IsNearlyZero();
    StillTime=Walking?0.f:StillTime+Dt;
    Prev=At;
    switch(State)
    {
        case EPhase::Drawing:
        {
            // The bracer has to clear the bent knee before the hand can
            // reach the back clip. Slow only that part of the draw.
            const float Rise=At<Forms[4].Chain?Player->CoverDepth():0.f;
            At+=Dt*(Queue>0?86.f:62.f)*(1.f-.895f*Rise);
            if(At>=Forms[4].Chain && !bSounded)
            {
                bSounded=true;
                ++Uncovered;
                Ring("Bare");
            }
            if(At>=Forms[4].End)Guard();
            break;
        }
        case EPhase::Returning:
            At-=Dt*69.f;
            if(At<Forms[4].Chain && !bSounded)
            {
                bSounded=true;++Returned;
                Ring("Pack");
            }
            if(At<=0.f)Cancel();
            break;
        case EPhase::Ready:
            Wait-=Dt;
            if(Wait<0.f && StillTime>.33f)Sheathe();
            break;
        case EPhase::Attacking:
        {
            if(Pause>0.f){Pause-=Dt;return;}
            if(Walking && CanMove()){++Finished;Guard();break;}
            const auto& F=Forms[Active];
            At+=Dt*float(RateFactor)*(Active==2?64.f:72.f);
            const float Delta=F.Distance(At)-F.Distance(Prev);
            if(Delta>.0001f)
            {
                const FVector Here=Player->GetActorLocation();
                FHitResult Hit;
                Player->AddActorWorldOffset(Player->GetActorForwardVector()*Delta,true,&Hit);
                Reached+=FVector::Dist2D(Player->GetActorLocation(),Here);
            }
            if(!bSounded && At>=F.From-2.3f)
            {
                bSounded=true;
                ++Strokes;
                Ring(Active==0?FName("Rise"):Active==1?FName("Turn"):FName("Drop"));
            }
            const float Step=Active==0?12.f:Active==1?20.f:33.f;
            if(At>=Step && Prev<Step && Player->Sound)
                Player->Sound->Footfall(Player->GetActorLocation(),289.f,Active==2);
            Live=At>=F.From && Prev<F.To;
            if(Active<2 && Queue>0 && At>=F.Chain && Prev<=F.Chain+3.f)
            {
                ++Finished;Swing(Active+1,At-F.Chain);
            }
            else if(At>=F.End)
            {
                ++Finished;
                Guard();
            }
            break;
        }
        default:break;
    }
}
bool ARiverSteel::Pose(URiverMotion& Motion,float Dt)
{
    if(!bFit || State==EPhase::Packed)return false;
    if(State==EPhase::Ready)
    {
        if(Player->GetVelocity().Size2D()>13.)return false;
        Motion.Pose(Forms[3].Name,Dt,1.f,.19f);
    }
    else
    {
        const bool Cut=State==EPhase::Attacking;
        const auto& F=Forms[Cut?Active:4];
        static const FName Low[]={"LowA","LowB","LowC"};
        const FName Key=Cut && bLow && Motion.Ready(Low[Active])?Low[Active]:F.Name;
        const float Fade=Cut?(Active==0?.076f:.015f):.097f+.151f*Player->CoverDepth();
        Motion.Pose(Key,Dt,0.f,Fade,FMath::Clamp(At/F.End,.0f,.99999f));
    }
    return true;
}
FVector ARiverSteel::Point(double AtCm) const
{
    return Position.TransformPositionNoScale(FVector(0.,0.,AtCm));
}
void ARiverSteel::Ring(FName Cue)
{
    if(Player->Sound)Player->Sound->Theatre(Cue,Player->GetActorLocation(),Cue=="Bare"?.274f:Cue=="Pack"?.343f:Cue=="Drop"?.682f:.552f);
}
void ARiverSteel::Trace(const FTransform& A,const FTransform& B,float Dt)
{
    ++HitFrames;
    const double Speed=FVector::Dist(A.TransformPositionNoScale({0.,0.,TipCm}),Point(TipCm))/FMath::Max(.00001f,Dt);
    BladeSpeed=FMath::Max(Speed,BladeSpeed);
    if(Player->Garden.IsValid())
    {
        const int32 Contacts=Player->Garden->Sweep(A,B,Started,TipCm);
        if(Contacts)
        {
            Impacts+=Contacts;
            Pause=.022f;
            Kick=1.f;
        }
    }
}
void ARiverSteel::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!bFit || !IsValid(Player))return;
    auto* Body=Player->GetMesh();
    const auto& Rig=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
    const bool Visible=Body->IsVisible() && !Player->IsHidden() && Player->Mode!=ERunnerMove::Swim;
    if(Sword->IsVisible()!=Visible)Sword->SetVisibility(Visible);
    auto Pivot=[&](FName Key,FVector Offset,FVector Z,FVector X)
    {
        auto Socket=Body->GetSocketTransform(Key);
        auto Q=Socket.GetRotation()*Rig.GetBoneAbsoluteTransform(Body->GetBoneIndex(Key)).GetRotation().Inverse();
        const FVector AtW=Socket.GetLocation()+Q.RotateVector(Offset);
        return FTransform(FRotationMatrix::MakeFromZX(Q.RotateVector(Z),Q.RotateVector(X)).ToQuat(),AtW);
    };
    auto Back=Pivot("spine_03",Place,Axis,Edge);
    if(Carrier)
    {
        Carrier->SetWorldTransform(Back);
        if(Carrier->IsVisible()!=Visible)Carrier->SetVisibility(Visible);
    }
    auto Hand=Pivot("hand_r",Grip,FVector::YAxisVector,FVector::XAxisVector);
    const bool Out=IsDrawn();
    const bool Transition=State==EPhase::Drawing || State==EPhase::Returning;
    Position=Out?Hand:Back;
    if(Transition)
    {
        // Fractional-frame catch for low or variable refresh. The guard
        // releases at the same calibrated frame in both directions.
        const float Weight=FMath::SmoothStep(Forms[4].Chain-1.34f,Forms[4].Chain+.76f,At);
        Position.Blend(Back,Hand,Weight);
        if(FMath::Abs(At-Forms[4].Chain)<.52f)
            LatchError=FMath::Max(LatchError,FVector::Distance(Back.GetLocation(),Hand.GetLocation()));
    }
    Sword->SetWorldTransform(Position);
    if(Live && Visible && bOut)Trace(Last,Position,Dt);
    Ribbon();
    Last=Position;
    bPast=Live;
    bOut=Out;
}
