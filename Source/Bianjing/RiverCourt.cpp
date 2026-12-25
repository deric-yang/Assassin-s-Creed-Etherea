#include "RiverCourt.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverLights.h"
#include "RiverSound.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
    constexpr double G=981.;
    constexpr double Radius=12.2;
    // Model origin is at z=6.4 cm. The ring centre is at z=472 cm in world space.
    const FVector Eye(3724.,-5195.,472.);
    constexpr double Clearance=52.1-8.1-Radius;
    constexpr double ToeZ=6.4+41.3;
    double Over(double AimZ){return 2.*FMath::Sqrt(2.*(AimZ-ToeZ)/G);}
}

FVector FCourtFlight::At(double Elapsed) const
{
    const double T=FMath::Clamp(Elapsed,0.,Span);
    FVector P=FMath::Lerp(Start,End,T/Span);
    P.Z+=.5*G*T*(Span-T);
    return P;
}

void URiverCourt::Open(ARiverCrowd& Owner)
{
    Crowd=&Owner;
    Ball=River::Item(Crowd,Crowd->GetRootComponent(),TEXT("StitchedBall"));
    if(!Ball)return;
    Ball->SetVisibility(false);
    for(int32 I=0;I<6;++I)
    {
        auto* C=River::Item(Crowd,Crowd->GetRootComponent(),TEXT("TallySilk"));
        if(!C)return;
        C->SetVisibility(false);
        Silks.Add(C);
    }
    for(int32 I=0;I<Crowd->Locals.Num();++I)
    {
        auto& N=Crowd->Locals[I];
        if(N.Serial>=173 && N.Serial<=186)Players.Add(N.Serial,I);
        if(!IsPlayer(N.Serial))continue;
        if(!N.Motion || !N.Body || N.Stops.IsEmpty())return;
        N.Motion->LoadLibrary(N.Kind,{"Guard","Lift","Drive"});
        for(const auto& Key:{"Guard","Lift","Drive"})if(!N.Motion->Ready(Key))return;
        // Stroke contact was solved on the bind shape for each of the six meshes.
        N.Body->SetWorldScale3D(FVector::OneVector);
    }
    if(Players.Num()!=14)return;
    bComplete=true;
    Rally(173);
    BallAt=Flight.Start;
    UE_LOG(LogTemp,Display,TEXT("BIAN court six players, eight seats. Eye %.3f cm. Clearance %.3f cm."),Eye.Z,Clearance);
}

FResident* URiverCourt::Find(int32 Serial) const
{
    const int32* I=Players.Find(Serial);
    return I && Crowd->Locals.IsValidIndex(*I)?&Crowd->Locals[*I]:nullptr;
}

FVector URiverCourt::Position(int32 Serial) const
{
    const auto* N=Find(Serial);
    return N?FVector(N->Stops[0].XY,6.4):FVector::ZeroVector;
}

FVector URiverCourt::Foot(int32 Serial) const
{
    const auto* N=Find(Serial);
    if(!N)return FVector::ZeroVector;
    return Position(Serial)+FRotator(0,N->Stops[0].Yaw,0).RotateVector(FVector(55.8,11.3,41.3));
}

void URiverCourt::Send(int32 From,int32 To,EBallPlay Play,double Seconds,bool bDrive)
{
    Flight=FCourtFlight{};
    Flight.From=From;Flight.To=To;
    Flight.Play=Play;
    Flight.bDrive=bDrive;
    Flight.Start=Foot(From);
    Flight.End=Foot(To);
    Flight.Span=Seconds;
    if(bDrive)Flight.TestAt=Seconds*.5;
    const FVector Velocity=Flight.End-Flight.Start;
    Axis=FVector::CrossProduct(FVector::UpVector,Velocity).GetSafeNormal();
    if(Axis.IsNearlyZero())Axis=FVector::RightVector;
    Axis=(Axis+FVector(.068,.124,.071*FMath::Sin(Clock))).GetSafeNormal();
    ++Toes;
    LastContact=From;
}

void URiverCourt::Rally(int32 From)
{
    // The two wings cross the ball to each other without entering the central
    // net. The two facing players exchange arcing shots over the longer route.
    ++Rallies;
    switch(From)
    {
        case 173:
            if(Relay%4==0){++Relay;Send(173,174,EBallPlay::Rally,Over(Eye.Z),true);}
            else if(Relay%4==1){++Relay;Send(173,178,EBallPlay::Rally,1.209);}
            else if(Relay%4==2){++Relay;Send(173,175,EBallPlay::Rally,1.144);}
            else {++Relay;Send(173,173,EBallPlay::Rally,1.063);}
            break;
        case 174:
            if(LastContact==173)Send(174,176,EBallPlay::Rally,1.144);
            else if(LastContact==177)Send(174,174,EBallPlay::Rally,1.011);
            else Send(174,173,EBallPlay::Rally,Over(Eye.Z),true);
            break;
        case 175:Send(175,LastContact==173?178:173,EBallPlay::Rally,1.177);break;
        case 176:Send(176,177,EBallPlay::Rally,1.233);break;
        case 177:Send(177,174,EBallPlay::Rally,1.103);break;
        default:Send(178,LastContact==173?175:173,EBallPlay::Rally,1.159);break;
    }
}

void URiverCourt::PlayCue(ARiverRunner& P,FName Cue,FVector World,float Gain)
{
    if(P.Sound && !P.bTitle && (bActive || FVector::DistSquared(World,P.GetActorLocation())<FMath::Square(2850.)))
        P.Sound->Theatre(Cue,World,Gain*(bActive?1.f:.546f)*(Crowd->SpeechTime>.06f?.6f:1.f));
}

void URiverCourt::Call(ARiverRunner& P,int32 Serial)
{
    if(!bActive || bLeaving || Crowd->SpeechTime>.115f)return;
    if(auto* I=Players.Find(Serial))Crowd->Call(*I,&P,false);
}

void URiverCourt::Volley(ARiverRunner& P)
{
    const double Seconds=Over(Eye.Z+MissCm);
    Send(173,174,EBallPlay::Shoot,Seconds,true);
    Flight.bAttempt=true;
    // A miss reaches the near surface of the cords before its centre would
    // reach the plane of the eye. Find that time within the current step.
    if(FMath::Abs(MissCm)>Clearance)
        Flight.TestAt=(Eye.X-Radius-4.-Flight.Start.X)/(Flight.End.X-Flight.Start.X)*Seconds;
    ++Shots;
    bLocked=false;
    PulseAge=0.;
    PlayCue(P,TEXT("DustKick"),Flight.Start,.206f);
}

void URiverCourt::Resolve(ARiverRunner& P)
{
    Flight.bChecked=true;
    const FVector Mid=Flight.At(Flight.Span*.5);
    const double Error=FVector::Distance(Mid,Eye);
    if(!Flight.bAttempt)
    {
        if(!bActive)
        {
            CrowdAge=0.;
            PlayCue(P,TEXT("Applause"),Eye,.093f);
        }
        return;
    }
    if(!bActive || bLeaving)return;
    bHit=Error<=Clearance+1.e-4;
    ResultAge=0.;
    if(bHit)
    {
        SparkAge[Score]=0.;
        ++Score;++Goals;
        Tally|=1<<(Shots-1);
        Best=FMath::Max(Best,Score);
        CrowdAge=0.;
        PlayCue(P,TEXT("Gong"),Eye,.278f);
        PlayCue(P,TEXT("Applause"),FVector(3240,-5780,171),.427f);
        if(Score==1)Call(P,179);
        else if(Score==2 && Shots<3)Call(P,174);
    }
    else
    {
        const FVector Contact=Flight.At(Flight.TestAt);
        ++Bounces;
        PlayCue(P,TEXT("VolleyNet"),Contact,.443f);
        const double Fall=FMath::Sqrt(2.*(Contact.Z-ToeZ)/G);
        Flight=FCourtFlight{};
        Flight.Play=EBallPlay::Rebound;
        Flight.From=0;Flight.To=175;
        Flight.Start=Contact;Flight.End=Foot(175);
        Flight.Span=Fall*.959;
        Axis=(FVector(-.59,1.,.17)).GetSafeNormal();
        if(Shots==1)Call(P,177);
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN cuju strike %d error %.2f radius %.2f scored=%d tally=%d"),Shots,MissCm,Error,int(bHit),Score);
    if(Shots>=3)
    {
        bDone=true;FinalAge=0.;
        ++Matches;
        if(Score==3)
        {
            ++MatchesWon;
            if(P.RiverLights)P.RiverLights->DrumRoll();
        }
    }
}

void URiverCourt::Exchange(ARiverRunner& P)
{
    const int32 Who=Flight.To;
    const auto Play=Flight.Play;
    if(!bActive || bLeaving || bDone)
    {
        // Keep the ball away from the substitution until the striker is back.
        if(bActive && Who==174)Send(174,176,EBallPlay::Close,1.18);
        else if(bActive && Who==175)Send(175,178,EBallPlay::Close,1.23);
        else if(bActive && Who==178)Send(178,175,EBallPlay::Close,1.23);
        else Rally(Who);
    }
    else if(bAfterTouch && Who==173)
    {
        Send(173,178,EBallPlay::Close,1.222);
        bAfterTouch=false;
        Withdraw(P);
    }
    else if(Play==EBallPlay::Rally || Play==EBallPlay::Close)
    {
        // Finish the current exchange in full view. A feed from the far bank
        // first goes through the east striker so it cannot cut across a post.
        if(Who==174)Send(174,173,EBallPlay::Serve,Over(Eye.Z),true);
        else if(Who==176 || Who==177)Send(Who,174,EBallPlay::Gather,1.211);
        else Send(Who,Who==178?175:178,EBallPlay::Gather,1.18);
    }
    else if(Play==EBallPlay::Gather)
    {
        if(Who==174)Send(174,173,EBallPlay::Serve,Over(Eye.Z),true);
        else Send(Who,173,EBallPlay::Serve,1.257);
        if(Who==178 && Shots>0)Call(P,178);
    }
    else if(Play==EBallPlay::Serve || Play==EBallPlay::Keep || Play==EBallPlay::Return)
    {
        if(bLocked)Volley(P);
        else
        {
            static constexpr double TempoS[]={1.197,1.315,1.028};
            Send(173,173,EBallPlay::Keep,TempoS[FMath::Min(Shots,2)]);
            ++Keeps;
        }
    }
    else if(Play==EBallPlay::Shoot)Send(174,173,EBallPlay::Return,Over(Eye.Z),true);
    else Send(175,178,EBallPlay::Gather,1.26);
    PlayCue(P,TEXT("Volley"),Flight.Start,Flight.bDrive?.474f:.337f);
}

void URiverCourt::Step(ARiverRunner& P,const FVector& View,float Dt)
{
    if(!Ready())return;
    Clock+=Dt;CrowdAge+=Dt;ResultAge+=Dt;PulseAge+=Dt;
    if(bDone)FinalAge+=Dt;
    for(double& T:SparkAge)T+=Dt;
    if(bActive && !bLeaving)
    {
        TimeOff=FMath::Clamp(TimeOff+Dt,0.,1.);
        if(bDone && FinalAge>=3.431)Withdraw(P,true);
    }
    else TimeOff=FMath::Max(0.,TimeOff-Dt);
    const bool Old=bVisible;
    bVisible=bActive || FVector::Distance(View,Eye)<8700 || FVector::Distance(P.GetActorLocation(),Eye)<8700;
    if(Old!=bVisible)Ball->SetVisibility(bVisible);
    // A capture stall must not skip the human timing window or send the ball
    // off before the forward swing is drawn. During play, pin one frame to
    // boot contact and repay the subframe over the next few flight steps.
    const bool Playing=bActive && !bLeaving && !bDone;
    if(!Playing)Remainder=0.;
    const double Restore=FMath::Min(Remainder,.151*Dt);
    Remainder-=Restore;
    double Remain=Playing?FMath::Min(double(Dt)+Restore,1./24.):double(Dt);
    if(Playing && bLocked && Flight.Play==EBallPlay::Keep && Flight.Left()<=Remain)
    {
        Remainder+=Remain-Flight.Left();
        Remain=Flight.Left();
    }
    const double Elapsed=Remain;
    int32 Loops=0;
    while(Remain>0. && ++Loops<=12)
    {
        const bool AtGoal=!Flight.bChecked && Flight.bDrive;
        const double Stop=AtGoal?Flight.TestAt:Flight.Span;
        const double Slice=FMath::Clamp(Stop-Flight.Age,0.,Remain);
        Flight.Age+=Slice;Remain-=Slice;
        Turn=(FQuat(Axis,(Flight.bDrive?15.73:8.35)*Slice)*Turn).GetNormalized();
        if(Flight.Age<Stop-1.e-7)break;
        if(AtGoal)Resolve(P);
        else Exchange(P);
    }
    const FVector Next=Flight.At(Flight.Age);
    MaxStep=FMath::Max(MaxStep,FVector::Distance(Next,BallAt)/FMath::Max(.0001,Elapsed));
    BallAt=Next;
    if(bVisible)Ball->SetWorldLocationAndRotation(BallAt,Turn);
    if(bVisible || Old)UpdateSilks();
}

void URiverCourt::UpdateSilks()
{
    ScoreSilks=0;
    for(int32 I=0;I<6;I++)
    {
        const int32 K=I%3;
        const bool bSmall=I>=3;
        auto* C=Silks[I].Get();
        const bool bDraw=K<Score && bVisible;
        if(C->IsVisible()!=bDraw)C->SetVisibility(bDraw);
        if(!bDraw)continue;
        if(!bSmall)++ScoreSilks;
        const double A=FMath::Max(.015,FMath::SmoothStep(.0,.392,SparkAge[K]));
        const double Gust=Clock*2.85+K*1.773;
        const double Bend=4.*FMath::Cos(Gust*1.43)+12.*FMath::Sin(Gust)+54.*(1.-A);
        const FVector X=bSmall?FVector(3716.,-5195.+(K-1)*71.,608.5):
            FVector(3240.+(K-1)*104.4,-5834.5,280.9);
        const double Span=bSmall?.513:1.;
        const FRotator Rotation(4.7*FMath::Sin(Gust),bSmall?90.:0.,Bend);
        C->SetWorldTransform(FTransform(Rotation,X,FVector(Span,Span,Span*A)));
    }
}

bool URiverCourt::Support(const FResident& N) const
{
    if(N.Serial<179 || N.Serial>186)return false;
    const float Reaction=FMath::Frac(.618034f*N.Serial);
    const float ResponseDelay=.069f+.513f*Reaction;
    const float Length=(bActive?1.79f:.978f)+1.13f*FMath::Frac(.4142136f*N.Serial);
    return CrowdAge>ResponseDelay && CrowdAge<ResponseDelay+Length;
}

void URiverCourt::Tempo(URiverMotion* M,int32 Serial,float Dt) const
{
    const bool BeforeHit=Flight.To==Serial && Flight.Left()<.4;
    const bool AfterHit=Flight.From==Serial && Flight.Age<=.7;
    if(BeforeHit || AfterHit)
    {
        const bool Drive=BeforeHit?
            ((Flight.Play==EBallPlay::Keep && bLocked && !bAfterTouch) ||
             (Serial==174 && !bDone && (bActive?Flight.Play==EBallPlay::Shoot || Flight.Play==EBallPlay::Gather:LastContact==174)) ||
             (Serial==173 && !bActive && Relay%4==0)):Flight.bDrive;
        const double At=BeforeHit?-Flight.Left():Flight.Age;
        M->Pose(Drive?FName("Drive"):FName("Lift"),Dt,0,.057f,float((At+.4)/1.1));
        // Even a very late input must leave the old keep-up pose by contact.
        if(Drive && Serial==173 && bActive && M->Previous && At>-.057)
        {
            M->Blend=FMath::Max(M->Blend,float(FMath::SmoothStep(-.057,0.,At)));
            if(M->Blend>=1.f)M->Previous=nullptr;
        }
    }
    else M->Pose("Guard",Dt,.87f,.131f);
}

void URiverCourt::Animate(FResident& N,float Dt)
{
    const bool bSub=N.Serial==173 && SideStep>0.;
    N.Ground=Position(N.Serial);
    N.Yaw=N.Stops[0].Yaw;
    if(bSub)
    {
        N.Ground+=FVector(-35.,-205.,0.)*SideStep;
        const double Mid=FMath::Sin(PI*SideStep);
        const double Look=bLeaving?80.3:-99.7;
        N.Yaw=float(FMath::Lerp(SideStep*34.,Look,FMath::SmoothStep(.0,.539,Mid)));
    }
    N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0,N.Yaw-90,0));
    if(bSub)
    {
        if(SideStep<.997)N.Motion->Pose("Jog",Dt,.99f,.122f);
        else if(CrowdAge<1.82 && bActive)N.Motion->Pose("Wave",Dt,1.21f,.14f);
        else N.Motion->Pose(N.SpeakLeft>0?"Talk":"Rest",Dt,.911f,.14f);
    }
    else Tempo(N.Motion,N.Serial,Dt);
    N.Gesture=N.Motion->State;
}
