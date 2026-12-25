#include "RiverWard.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"

// A file always reverses as a unit. No soldier has to walk through his
// opposite number. The lantern remains between both ranks on the return.
void ARiverWard::File(const FVector& From,const FVector& To,double HalfWidth,float Speed,double First)
{
    const FVector Road=(To-From).GetSafeNormal();
    const FVector Across(-Road.Y,Road.X,0.);
    const int32 Index=Companies.Num();
    const int32 Head=Sentinels.Num();
    const FVector Centre=FMath::Lerp(From,To,First);
    for(int J=0;J<5;++J)
    {
        const FVector Slot=J==4?FVector::ZeroVector:
            (J%2?HalfWidth:-HalfWidth)*Across+(J<2?177.:-183.)*Road;
        const EGateArm Gear=J==4?EGateArm::Lantern:J<2?EGateArm::Sword:EGateArm::Spear;
        Arm(Centre+Slot,Road.Rotation().Yaw,{},Gear);
        if(Sentinels.Num()!=Head+J+1)return;
        auto& S=Sentinels.Last();
        S.Company=Index;
        S.Speed=Speed;
    }
    auto& C=Companies.AddDefaulted_GetRef();
    C.First=Head;
    C.Axis=Road;
    C.Length=FVector::Distance(From,To);
    C.Travel=C.Length*First;
    C.Pace=Speed;
}

void ARiverWard::MarchFiles(float Dt)
{
    const FVector PlayerAt=Player->GetActorLocation();
    for(auto& C:Companies)
    {
        const FVector Direction=C.Axis*double(C.Way);
        const double Aim=Direction.Rotation().Yaw;
        bool Halt=false;
        C.Wait=FMath::Max(0.,C.Wait-Dt);
        for(int K=0;K<5;++K)
        {
            FSentry& S=Sentinels[C.First+K];
            if(C.Wait<1.191-.124*K)S.Facing=Aim;
            const FVector Near=PlayerAt-S.Here;
            const double Along=Near.Dot(Direction);
            const bool Blocked=Along>0. && Along<127. && FMath::Abs(Near.Z-92.)<117. &&
                (Near-Along*Direction).SizeSquared2D()<FMath::Square(78.);
            Halt|=S.Watch>0. || S.Pose>.04f || S.Alert>0. || S.bReturning || Blocked ||
                FMath::Abs(FRotator::NormalizeAxis(S.Yaw-Aim))>20.;
        }
        const double Speed=Halt || C.Wait>0. ? 0.:C.Pace;
        C.Speed=FMath::FInterpConstantTo(C.Speed,Speed,double(Dt),Speed>0.?241.:591.);
        if(C.Speed<=0. || Halt)continue;
        const double Next=FMath::Clamp(C.Travel+C.Way*C.Speed*Dt,0.,C.Length);
        const FVector Offset=C.Axis*(Next-C.Travel);
        for(int K=0;K<5;++K)Sentinels[C.First+K].Here+=Offset;
        Patrolled+=5.*FMath::Abs(Next-C.Travel);
        C.Travel=Next;
        if(C.Travel<=0. || C.Travel>=C.Length)
        {
            C.Way*=-1;
            C.Wait=2.07+Sentinels[C.First].Breath;
            C.Speed=0.;
            ++C.Turns;
        }
    }
}

void ARiverWard::Alarm(const FVector& Store)
{
    if(!Player)return;
    const FVector Thief=Player->GetActorLocation();
    if(FMath::Abs(Store.Z+92.-Thief.Z)>187.)return;
    int Leader=INDEX_NONE;
    double Best=DBL_MAX;
    const FVector Above=Store+FVector(0,0,146.);
    int32 Count=0;
    for(int I=0;I<Sentinels.Num();++I)
    {
        FSentry& S=Sentinels[I];
        const double D=FVector::Dist2D(S.Here,Store);
        // A clattering stand can be heard from behind. A soldier on the
        // street must never try to pursue a rooftop player through the wall.
        if(FMath::Abs(Store.Z-S.Here.Z)>44. || D>1436. || (D>732. &&
           !Clear(S.Here+FVector(0.,0.,151.),Above)))continue;
        if(!S.bReturning && S.Alert<=0.)
        {
            S.Post=S.Here;
            S.HomeYaw=S.Facing;
        }
        S.Alert=10.8+.57*S.Breath;
        S.bReturning=false;
        S.Watch=0.;
        if(D<Best){Leader=I;Best=D;}
        ++Count;
    }
    if(!Count)return;
    LastDanger=11.32;
    ++Alarms;
    Incensed+=Count;
    Player->SetNote(TEXT("惊动守军　·　收剑，离开军械架"),3.68f);
    if(NextAlarm<=0. && (WhoCalls!=INDEX_NONE || NextCall<1.33))
    {
        WhoCalls=INDEX_NONE;
        auto& S=Sentinels[Leader];
        const int Cue=10+((Alarms-1)&1);
        S.Talk=Cue==10?3.18:2.41;
        Voice(Cue,S.Here+FVector(0,0,154),TEXT("守城军士"));
        Previous=Cue;
        NextCall=3.87;
        NextAlarm=4.82;
        ++Orders;
    }
}

bool ARiverWard::Intercept(FSentry& S,float Dt)
{
    if(S.Alert<=0. && !S.bReturning)return false;
    const FVector At=Player->GetActorLocation();
    const double Range=FVector::Dist2D(At,S.Here);
    S.Alert=FMath::Max(0.,S.Alert-Dt);
    if(FMath::Abs(At.Z-S.Here.Z-92.)>159. || Range>1721. || FVector::Dist2D(At,S.Post)>1865.)
        S.Alert=0.;
    S.bReturning=S.Alert<=0.;
    const FVector Towards=S.bReturning?S.Post:At;
    const FVector Facing=(Towards-S.Here).GetSafeNormal2D();
    S.Facing=Facing.Rotation().Yaw;
    const double Separation=FVector::Dist2D(S.Here,Towards);
    const double Reach=S.Style==EGateArm::Spear?228.:S.Style==EGateArm::Lantern?261.:151.;
    if(S.bReturning && Separation<2.8)
    {
        S.Here=S.Post;
        S.bReturning=false;S.Facing=S.HomeYaw;
        S.Watch=0.;
        return true;
    }
    if(!S.bReturning && Separation<=Reach+14.)
    {
        S.Watch=.36;
        return true;
    }
    S.Watch=0.;
    if(FMath::Abs(FRotator::NormalizeAxis(S.Facing-S.Yaw))>51.)return true;
    const double Move=FMath::Min((S.bReturning?124.:156.)*Dt,Separation-(S.bReturning?0.:Reach));
    const FVector Side(-Facing.Y,Facing.X,0.);
    const auto Legal=[&](const FVector& End)
    {
        if(End.X<5521. || End.X>5981. || (S.bReturning && FMath::Abs(At.Z-End.Z-92.)<146. && FVector::DistSquared2D(End,At)<FMath::Square(78.)))return false;
        for(const auto& Other:Sentinels)
            if(&Other!=&S && FMath::Abs(Other.Here.Z-S.Here.Z)<123. &&
                FVector::DistSquared2D(End,Other.Here)<FMath::Square(95.))return false;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(GuardFooting),false,Player);
        Query.AddIgnoredActor(this);
        return !GetWorld()->OverlapBlockingTestByChannel(End+FVector(0,0,84.),FQuat::Identity,
            ECC_Pawn,FCollisionShape::MakeCapsule(30.f,76.f),Query);
    };
    const double Sidestep=S.Here.X>5750.?1.:-1.;
    for(double Skew:{0.,.84*Sidestep,-.84*Sidestep,1.4*Sidestep,-1.4*Sidestep})
    {
        const FVector End=S.Here+(Facing*FMath::Cos(Skew)+Side*FMath::Sin(Skew))*Move;
        if(!Legal(End))continue;
        S.Here=End;
        if(!S.bReturning)Pursuit+=Move;
        return true;
    }
    if(!S.bReturning)S.Watch=.23;
    return true;
}
