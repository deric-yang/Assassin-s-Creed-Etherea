#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverParade.h"
#include "RiverSchool.h"
#include "RiverPool.h"
#include "RiverPress.h"
#include "RiverStrings.h"
#include "RiverSupper.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Camera/CameraTypes.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"

const FVector ARiverFair::Base(-2994.,-514.,.15);
const FVector ARiverFair::Rim=ARiverFair::Base+FVector(0.,18.2,123.5);
const FVector ARiverFair::Step(-3015.,-445.,92.35);

ARiverFair::ARiverFair()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Market")));
}

FResident* ARiverFair::Person(int32 Serial) const
{
    if(!Guest || !Guest->Crowd)return nullptr;
    return Guest->Crowd->Locals.FindByPredicate([Serial](const FResident& N){return N.Serial==Serial;});
}

void ARiverFair::Speak(ARiverRunner& P,int32 Who)
{
    auto* C=P.Crowd.Get();
    if(!C || C->SpeechTime>0.f || C->WaitingForReply())return;
    const int32 Id=C->Locals.IndexOfByPredicate([Who](const FResident& N){return N.Serial==Who;});
    if(Id!=INDEX_NONE && C->Locals[Id].Voice && C->Clock-C->Locals[Id].LastCall>12.f)
        C->Call(Id,&P,false,FString(),true);
}

void ARiverFair::Open(ARiverRunner& P)
{
    Guest=&P;
    AddTickPrerequisiteActor(&P);
    if(P.Crowd)P.Crowd->AddTickPrerequisiteActor(this);
    BuildBooth(P);
    Lion=MakeShared<FRiverLion>();
    if(!Lion->Open(*this))Lion.Reset();
    else Troupe=MakeShared<FRiverTroupe>();
    School=MakeShared<FRiverSchool>();
    if(!School->Open(*this))School.Reset();
    Pool=MakeShared<FRiverPool>();
    if(!Pool->Open(*this))Pool.Reset();
    Prints=MakeShared<FRiverPress>();
    if(!Prints->Open(*this))Prints.Reset();
    Strings=MakeShared<FRiverStrings>();
    if(!Strings->Open(*this))Strings.Reset();
    Supper=MakeShared<FRiverSupper>();
    if(!Supper->Open(*this))Supper.Reset();
}

void ARiverFair::BuildBooth(ARiverRunner& P)
{
    if(!P.bWanderer)return;
    auto* M=Cast<URiverMotion>(P.GetMesh()->GetAnimInstance());
    if(!M)return;
    M->LoadLibrary(TEXT("FerryRunner"),{"TurnVane"});
    if(!M->Ready("TurnVane"))return;
    Tray=River::Item(this,GetRootComponent(),TEXT("HawkerBox"));
    if(!Tray)return;
    Tray->SetWorldLocation(Base);
    auto* Hull=River::Movable<UBoxComponent>(this,GetRootComponent());
    Hull->SetBoxExtent(FVector(89.1,24.4,39.6));
    Hull->SetWorldLocation(Base+FVector(0.,0.,39.6));
    Hull->SetCollisionObjectType(ECC_WorldStatic);
    Hull->SetCollisionResponseToAllChannels(ECR_Block);
    Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    struct FMount{const TCHAR* Mesh; FVector Offset; double Scale;};
    const FMount Places[]={
        {TEXT("ApricotFan"),{0.,10.6,123.5},1.},
        {TEXT("SwallowFan"),{-47.8,-4.8,143.6},.86},
        {TEXT("KingfisherFan"),{45.9,-3.6,151.2},.91},
        {TEXT("KingfisherFan"),{-75.8,4.1,117.},.63},
        {TEXT("SwallowFan"),{75.3,3.,116.9},.688}
    };
    for(const auto& Row:Places)
    {
        auto* Fan=River::Item(this,GetRootComponent(),Row.Mesh);
        if(!Fan)return;
        Fan->SetWorldTransform(FTransform(FQuat::Identity,Base+Row.Offset,FVector(Row.Scale)));
        Fan->SetCullDistance(4020.f);
        Fans.Add(Fan);
    }
    if(auto* Child=Person(224);Child && Child->Body)
    {
        const auto* Mesh=Child->Body->GetSkeletalMeshAsset();
        const auto& Skeleton=Mesh->GetRefSkeleton();
        const int32 Id=Skeleton.FindBoneIndex(TEXT("Head"));
        if(Id!=INDEX_NONE)
        {
            Knot=River::Item(this,Child->Body,TEXT("KingfisherFan"),TEXT("Head"));
            if(Knot)
            {
                const FTransform Ornament(FRotator(0.,-69.,-13.),FVector(-8.57,5.64,101.4),FVector(.224));
                Knot->SetRelativeTransform(Ornament.GetRelativeTransform(Skeleton.GetBoneAbsoluteTransform(Id)));
                Rosette=Knot->GetRelativeTransform().GetRotation();
                Knot->SetHiddenInGame(true);
                Knot->SetCullDistance(1560);
                Knot->SetCastShadow(false);
            }
        }
    }
    bBooth=Fans.Num()==5;
}

void ARiverFair::Wind(float Dt)
{
    if(!bBooth || !Guest)return;
    const double Clock=Guest->Clock;
    Fly*=FMath::Exp(-.925*Dt);
    if(bKnot && Knot)
    {
        const double Tail=FMath::Max(0.,Clock-LastPush-.153);
        Flutter=FMath::Exp(-2.7*Tail)*FMath::Sin(15.91*Tail)*.276;
        const double Across=.038*FMath::Sin(3.23*Clock+.5)*(.82+.18*FMath::Sin(1.17*Clock));
        Knot->SetRelativeRotation(Rosette*FQuat(FVector::RightVector,Flutter+Across));
    }
    for(int32 i=0;i<5;++i)
    {
        const bool Center=i==0;
        const double Echo=FMath::SmoothStep(.12,.51,Clock-LastPush);
        double Breeze=FMath::Max(.0,.49+.735*FMath::Sin(.723*Clock+i*.862)+.453*FMath::Sin(.436*Clock+i*2.07));
        const double Want=(Center?.321:.638)*Breeze+(Center?1.:.41*Echo)*Fly;
        const double Sign=(i==1 || i==4)?-1.:1.;
        if(Guest->bTitle)Rate[i]=0;
        else Rate[i]=FMath::FInterpTo(Rate[i],Want,double(Dt),Center?27.:5.6);
        const double Age=Guest->MoveTime-TurnTime;
        if(!(Center && Game==ELaneGame::Wheel && !bQuitting && Age>=.4 && Age<=.6))Angle[i]=FMath::Fmod(Angle[i]+Sign*Dt*Rate[i],2.*UE_PI);
        Fans[i]->SetWorldRotation(FQuat(FVector::RightVector,Angle[i]));
    }
}

void ARiverFair::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Guest || Guest->bTitle)return;
    Wind(Dt);
    if(Lion)Lion->Update(*Guest,Dt);
    if(Troupe)Troupe->Update(*this,*Guest,Dt);
    if(School)School->Update(*Guest,Dt);
    if(Pool)Pool->Update(*Guest,Dt);
    if(Strings)Strings->Update(*Guest,Dt);
}

bool ARiverFair::Reachable(const ARiverRunner& P,FVector Goal,double Radius,double Facing) const
{
    const FVector D=Goal-P.GetActorLocation();
    if(FMath::Abs(D.Z)>54. || D.SizeSquared2D()>Radius*Radius)return false;
    return D.SizeSquared2D()<61.*61. ||
        FVector::DotProduct(D.GetSafeNormal2D(),P.GetControlRotation().Vector())>=Facing;
}
ELaneGame ARiverFair::Spot(const ARiverRunner& P) const
{
    if(Troupe && Troupe->Ready && Troupe->Awake && Troupe->Lesson.CanPlay(P))return ELaneGame::Answer;
    if(Lion && Lion->Spot(P))return ELaneGame::Dance;
    if(School && School->Spot(P))return ELaneGame::Kick;
    if(Pool && Pool->Spot(P))return ELaneGame::Bait;
    if(Prints && Prints->Spot(P))return ELaneGame::Print;
    if(Strings && Strings->Spot(P))return ELaneGame::String;
    if(Supper && Supper->Find(P)!=FRiverSupper::Away)return ELaneGame::Supper;
    const FVector Here=P.GetActorLocation();
    if(bBooth && Here.Y>Base.Y+48. && Reachable(P,Step,154.,.192) &&
       FVector::DotProduct((Rim-Here).GetSafeNormal2D(),P.GetControlRotation().Vector())>.194)
        return ELaneGame::Wheel;
    return ELaneGame::None;
}

void ARiverFair::Arrange(ARiverRunner& P,ELaneGame Which,FVector Stance,float Face,double Duration)
{
    Game=Which;
    StartYaw=P.GetActorRotation().Yaw;
    FinalYaw=Face;
    WalkTime=FMath::Clamp(float(FVector::Dist2D(P.GetActorLocation(),Stance)/164.)+.11f,.53f,1.37f);
    P.BeginMove(ERunnerMove::Market,Duration+WalkTime,Stance);
    P.NoteTime=0;
    P.bLeaning=false;
    if(P.Crowd)P.Crowd->ClearHearing(.182f);
    Opening=WalkTime;
    EndClock=0;
    bQuitting=false;
}

bool ARiverFair::Enter(ARiverRunner& P)
{
    const auto Which=Spot(P);
    if(Which==ELaneGame::Kick && School){School->Enter(P);return true;}
    if(Which==ELaneGame::Bait && Pool){Pool->Enter(P);return true;}
    if(Which==ELaneGame::Print && Prints){Prints->Enter(P);return true;}
    if(Which==ELaneGame::String && Strings){Strings->Enter(P);return true;}
    if(Which==ELaneGame::Supper && Supper){Supper->Begin(P);return true;}
    if(Which==ELaneGame::Answer && Troupe){Troupe->Lesson.Begin(P);return true;}
    if(Which==ELaneGame::Dance && Lion){Lion->Enter(P);return true;}
    if(Which==ELaneGame::Wheel)
    {
        Arrange(P,Which,Step,-90.f,5.72);
        Touches=0;
        TurnTime=WalkTime+.437;
        bLaunched=false;
        bTapped=false;
        bQueued=false;
        return true;
    }
    return false;
}

bool ARiverFair::Taut(const ARiverRunner& P) const
{
    return Lion && Lion->Taut(P);
}
void ARiverFair::Press(ARiverRunner& P)
{
    if(bQuitting)return;
    if(Game==ELaneGame::Supper && Supper){Supper->Press(P);return;}
    if(Game==ELaneGame::Answer && Troupe){Troupe->Lesson.Strike(P);return;}
    if(Game==ELaneGame::Dance && Lion){Lion->Press(P);return;}
    if(Game==ELaneGame::Kick && School){School->Press(P);return;}
    if(Game==ELaneGame::Bait && Pool){Pool->Press(P);return;}
    if(Game==ELaneGame::Print && Prints){Prints->Press(P);return;}
    if(Game==ELaneGame::String && Strings){Strings->Press(P);return;}
    if(Game==ELaneGame::Wheel)
    {
        if(P.MoveTime<TurnTime+.351 || Touches>=5)return;
        bQueued=true;
        P.MoveDuration=FMath::Max(P.MoveDuration,P.MoveTime+3.395f);
    }
}

void ARiverFair::Leave(ARiverRunner& P)
{
    if(bQuitting)return;
    if(Game==ELaneGame::Supper && Supper){Supper->Leave(P);return;}
    if(Game==ELaneGame::Answer && Troupe){Troupe->Lesson.Withdraw(P);return;}
    if(Game==ELaneGame::Dance && Lion){Lion->Return(P);return;}
    bQuitting=true;
    bQueued=false;
    EndClock=P.MoveTime;
    P.MoveDuration=P.MoveTime+.697f;
    if(Game==ELaneGame::Print && Prints)Prints->Withdraw(P);
}

void ARiverFair::Close(ARiverRunner& P,bool Failed)
{
    if(Game==ELaneGame::Answer && Troupe)Troupe->Lesson.Finish(P,Failed);
    if(Game==ELaneGame::Dance && Lion)Lion->Close(P,Failed);
    if(Game==ELaneGame::Kick && School)School->Close(P,Failed);
    if(Game==ELaneGame::Bait && Pool)Pool->Close(P,Failed);
    if(Game==ELaneGame::Print && Prints)Prints->Close(P,Failed);
    if(Game==ELaneGame::String && Strings)Strings->Close(P,Failed);
    if(Game==ELaneGame::Supper && Supper)Supper->Close(P,Failed);
    if(Game==ELaneGame::Wheel && !Failed && !bQuitting && !bKnot && Touches<3)
        P.SetNote(TEXT("铜铃再响几声，便能讨一朵纸花。"));
    Game=ELaneGame::None;
}

FString ARiverFair::Hint(const ARiverRunner& P) const
{
    if(P.Mode==ERunnerMove::Free)
    {
        const auto Which=Spot(P);
        if(Which==ELaneGame::Supper && Supper)return Supper->Prompt(P);
        if(Which==ELaneGame::Answer && Troupe)return Troupe->Lesson.Prompt(P);
        if(Which==ELaneGame::Dance && Lion)return Lion->Hint(P);
        if(Which==ELaneGame::Kick && School)return School->Hint(P);
        if(Which==ELaneGame::Bait && Pool)return Pool->Hint(P);
        if(Which==ELaneGame::Print && Prints)return Prints->Hint(P);
        if(Which==ELaneGame::String && Strings)return Strings->Hint(P);
        if(Which==ELaneGame::Wheel)return TEXT("E　拨一拨纸风车");
    }
    else if(P.Mode==ERunnerMove::Market && !bQuitting)
    {
        if(Game==ELaneGame::Answer && Troupe)return Troupe->Lesson.Prompt(P);
        if(Game==ELaneGame::Supper && Supper)return Supper->Prompt(P);
        if(Game==ELaneGame::Dance && Lion)return Lion->Hint(P);
        if(Game==ELaneGame::Kick && School)return School->Hint(P);
        if(Game==ELaneGame::Bait && Pool)return Pool->Hint(P);
        if(Game==ELaneGame::Print && Prints)return Prints->Hint(P);
        if(Game==ELaneGame::String && Strings)return Strings->Hint(P);
        if(Game==ELaneGame::Wheel && P.MoveTime>TurnTime-.37)
        {
            if(Touches>=5)return TEXT("听风过铜铃　　 E　离开");
            if(!bKnot)return FString::Printf(TEXT("空格　再拨一下　　铜铃 %d / 3　　 E　离开"),Touches);
            return TEXT("空格　再拨一下　　 E　离开");
        }
    }
    return FString();
}

void ARiverFair::Pin()
{
    if(bKnot || !Knot)return;
    Knot->SetHiddenInGame(false);
    bKnot=true;
    ++Presents;
    if(Guest)Guest->SetNote(TEXT("团儿的发髻上，多了一朵纸花。　　E　离开"),2.42f);
}

void ARiverFair::Vane(ARiverRunner& P)
{
    if(bQuitting)return;
    const double T=P.MoveTime-TurnTime;
    if(T>=.4 && !bTapped)
    {
        bTapped=bLaunched=true;
        ++Touches;++Spins;
        LastPush=P.Clock;
        StartAngle=Angle[0];
        Fly=11.026;
        if(P.Sound && P.Sound->Samples.Contains(TEXT("WheelFlower1")))
        {
            P.Sound->Theatre(TEXT("WheelFlower"),Rim,.363f);
            ++Chimes;
        }
        if(Touches==1)
        {
            const auto* Child=Person(224);
            Speak(P,Child && FVector::DistSquared2D(Child->Ground,Base)<366.*366.?224:235);
        }
        if(Touches==3)
        {
            if(bKnot)P.SetNote(TEXT("铜铃又响了三声，团儿鬓边的纸花也颤了颤。"),2.47f);
            else Pin();
        }
    }
    if(bTapped && T>=.4 && T<=.6)
    {
        Angle[0]=StartAngle+1.75*FMath::Pow((T-.4)/.2,1.26);
        Rate[0]=11.025*FMath::Pow((T-.4)/.2,.26);
    }
    if(T>1.143 && bQueued)
    {
        bQueued=false;
        bTapped=false;
        TurnTime=P.MoveTime;
        ++Clicks;
    }
}

void ARiverFair::Advance(ARiverRunner& P,float Dt)
{
    if(P.MoveTime<=WalkTime+Dt && !bQuitting)
    {
        const float T=FMath::Clamp(P.MoveTime/WalkTime,0.f,1.f);
        // Trapezoid with constant stride through the middle 74%.
        constexpr float Edge=.13f;
        const float D=T<Edge?T*T/(2.f*Edge):T>1.f-Edge?1.f-Edge-FMath::Square(1.f-T)/(2.f*Edge):T-.5f*Edge;
        const FVector Where=FMath::Lerp(P.Origin,P.Destination,FMath::Clamp(D/(1.f-Edge),0.f,1.f));
        const double Way=FVector::Dist2D(P.Origin,P.Destination)>18.?(P.Destination-P.Origin).Rotation().Yaw:FinalYaw;
        const double A=StartYaw+FRotator::NormalizeAxis(Way-StartYaw)*FMath::SmoothStep(0.,.409,double(T));
        const double B=A+FRotator::NormalizeAxis(FinalYaw-A)*FMath::SmoothStep(.61,1.,double(T));
        FHitResult Hit;
        P.SetActorLocationAndRotation(Where,FRotator(0.,B,0.),true,&Hit);
        if(Hit.bBlockingHit && FVector::Dist(Where,P.GetActorLocation())>3.)
        {
            P.EndMove(true);
            return;
        }
    }
    if(Game==ELaneGame::Wheel)Vane(P);
    if(Game==ELaneGame::Dance && Lion)Lion->Advance(P,Dt);
    if(Game==ELaneGame::Kick && School)School->Advance(P,Dt);
    if(Game==ELaneGame::Bait && Pool)Pool->Advance(P,Dt);
    if(Game==ELaneGame::Print && Prints)Prints->Advance(P,Dt);
    if(Game==ELaneGame::String && Strings)Strings->Advance(P,Dt);
    if(Game==ELaneGame::Supper && Supper)Supper->Advance(P,Dt);
}

void ARiverFair::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    if(Game==ELaneGame::Bait && Pool && P.MoveTime>=Opening-.036)
    {
        Pool->Pose(P,M,Dt);return;
    }
    if(Game==ELaneGame::Supper && Supper && P.MoveTime>=Opening-.036)
    {
        Supper->Pose(P,M,Dt);return;
    }
    if(Game==ELaneGame::String && Strings && P.MoveTime>=Opening-.036)
    {
        Strings->Pose(P,M,Dt);return;
    }
    if(Game==ELaneGame::Print && Prints && P.MoveTime>=Opening-.036)
    {
        Prints->Pose(P,M,Dt);return;
    }
    if(Game==ELaneGame::Answer && Troupe && P.MoveTime>=Opening-.036)
    {
        Troupe->Lesson.Pose(P,M,Dt);return;
    }
    if(Game==ELaneGame::Dance && Lion && P.MoveTime>=Opening-.036)
    {
        Lion->Pose(P,M,Dt);return;
    }
    if(bQuitting)
    {
        M.Pose("Rest",Dt,1.f,.32f);
        return;
    }
    if(P.MoveTime<WalkTime-.036f && FVector::Dist2D(P.Origin,P.Destination)>18.)
    {
        const double Speed=FVector::Dist2D(P.Origin,P.Destination)/WalkTime;
        M.Pose("Walk",Dt,FMath::Clamp(float(Speed/133.),.49f,1.33f),.177f);
        return;
    }
    if(Game==ELaneGame::Kick && School){School->Pose(P,M,Dt);return;}
    if(Game==ELaneGame::Wheel)
    {
        const double T=P.MoveTime-TurnTime;
        if(T>=0. && T<76./60.)M.Pose("TurnVane",Dt,0.f,.129f,T*60./76.);
        else M.Pose("Rest",Dt,.87f,.244f);
        M.Look(Rim,T>=-.25 && T<.953 ? .174f:.735f,Dt);
    }
}

void ARiverFair::Cut(const ARiverRunner& P,FMinimalViewInfo& Out,FVector Eye,FVector Target,float Field,float Ramp,float Exit) const
{
    const double In=bQuitting?EndClock:P.MoveTime;
    const double Blend=FMath::SmoothStep(0.,double(Ramp),In)*FMath::SmoothStep(0.,bQuitting && Game!=ELaneGame::Print?.697:double(Exit),double(P.MoveDuration-P.MoveTime));
    if(Blend<=.0001)return;
    Out.Location=FMath::Lerp(Out.Location,Eye,Blend);
    const FQuat Look=(Target-Eye).Rotation().Quaternion();
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Look,Blend).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,Field,float(Blend));
}

void ARiverFair::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    if(Game==ELaneGame::Answer && Troupe){Troupe->Lesson.Frame(P,Out);return;}
    if(Game==ELaneGame::Dance && Lion){Lion->Frame(P,Out);return;}
    if(Game==ELaneGame::Kick && School){School->Frame(P,Out);return;}
    if(Game==ELaneGame::Bait && Pool){Pool->Frame(P,Out);return;}
    if(Game==ELaneGame::Print && Prints){Prints->Frame(P,Out);return;}
    if(Game==ELaneGame::String && Strings){Strings->Frame(P,Out);return;}
    if(Game==ELaneGame::Supper && Supper){Supper->Frame(P,Out);return;}
    if(Game!=ELaneGame::Wheel)return;
    const double Time=bQuitting?EndClock:P.MoveTime;
    const double T=Time-Opening;
    const auto* Girl=Person(224);
    const double With=Girl && Girl->Body?1.-FMath::SmoothStep(133.,205.,FVector::Dist2D(Base,Girl->Ground)):0.;
    const double Back=FMath::SmoothStep(1.143,3.058,T)*(1.-FMath::SmoothStep(3.96,5.72,T));
    const FVector Detail=Rim+FVector(-3.,5.,-2.6);
    const FVector Wide=Base+FVector(2.,0.,129.);
    // Cross the end of the counter. Look along the row of toys toward
    // the child's cheek instead of retreating behind her head.
    const FVector Reaction=Girl?Girl->Ground+FVector(-6.,-4.,91.):Wide;
    const FVector End=FMath::Lerp(Base+FVector(154.,211.,158.),Base+FVector(194.,34.,116.),With);
    const FVector Eye=FMath::Lerp(Rim+FVector(84.,55.,11.26+FMath::Sin(T*.61)*4.8),End,Back);
    Cut(P,Out,Eye,FMath::Lerp(Detail,FMath::Lerp(Wide,Reaction,With),Back),48.9+Back*(11.-With*7.)+10.*Back*(1.-Back),Opening+.536f);
}

bool ARiverFair::Perform(FResident& N,float Dt)
{
    if(!Guest || !N.Body || !N.Motion)return false;
    if(Prints && Prints->Perform(N,Dt))return true;
    if(Strings && Strings->Perform(N,Dt))return true;
    if(Lion && Lion->Perform(N,Dt))return true;
    if(School && School->Perform(N,Dt))return true;
    if(N.Serial==235 || N.Serial==236)
    {
        const bool Playing=Game==ELaneGame::Wheel;
        const double Time=Guest->Clock;
        const bool Sewing=FMath::Fmod(Time+N.Serial*4.107,10.19)>6.6;
        const auto Action=N.SpeakLeft>0?FName("Talk"):
            Playing?FName(N.Serial==235?"Nod":"Point"):Sewing?FName(N.Serial==235?"Pick":"Pause"):FName("Rest");
        N.Yaw=N.Serial==235?55.:132.;
        N.Gesture=Action;
        N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0.,N.Yaw-90.,0.));
        N.Motion->Pose(Action,Dt,.933f,.249f);
        N.Motion->Look(N.SpeakLeft>0?Guest->GetActorLocation()+FVector(0,0,66.):Rim,Playing?1.f:Sewing?.764f:.23f,Dt);
        return true;
    }
    return false;
}
