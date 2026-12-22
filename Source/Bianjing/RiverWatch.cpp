#include "RiverWatch.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Sound/SoundBase.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

namespace FireWatch
{
    // Same curve as Tools/watch_motion.py. Lengths in this file are in cm.
    const FVector Out(3172.,-2956.,1364.),Low(1388.6,-3064.,0.);
    const FVector Heading=(Low-Out).GetSafeNormal2D();
    const FVector Right=FVector::CrossProduct(FVector::UpVector,Heading);
    const FVector BellAt(3450.,-3084.,1685.8);
    const FVector Peg(3450.,-3191.,1685.8);
    constexpr double Pendulum=98.9;
    // Only the view across the city is stretched. Strike the bell in time
    // with the clapper, and keep boarding and landing on the cable clock.
    constexpr double TurnStart=3.096, TurnEnd=14.59;
    constexpr double Home=14.195, Shoulder=16.46;
    const FVector Hip(0,0,92.2);
    constexpr double Start=.97,Span=4.07,Accel=2.08,Brake=1.69,Rate=1./(Span-(Accel+Brake)*.5);
    double Slide(double Time)
    {
        const double T=FMath::Clamp(Time-Start,0.,Span);
        if(T<Accel)return .5*Rate*T*T/Accel;
        if(T>Span-Brake)return 1.-.5*Rate*(Span-T)*(Span-T)/Brake;
        return Rate*(T-.5*Accel);
    }
    double Lift(double T)
    {
        return 84.8*FMath::SmoothStep(.855,1.382,T) - 34.*FMath::SmoothStep(1.416,2.51,T)
              -50.8*FMath::SmoothStep(3.886,5.004,T)
              +12.6*FMath::SmoothStep(4.17,4.712,T)*FMath::Clamp((5.02-T)/.147,0.,1.);
    }
    FVector Base(double U)
    {
        return FMath::Lerp(Out,Low,U)-FVector(0,0,134.8*U*(1.-U));
    }
    double Slope(double U)
    {
        return FMath::Atan2(Low.Z-Out.Z-134.8*(1.-2.*U),FVector::Dist2D(Out,Low));
    }
    double Distance(double U)
    {
        // Simpson quadrature on the cable for continuous wheel rotation.
        const double H=FVector::Dist2D(Out,Low);
        auto Scale=[H](double S){return H/FMath::Cos(Slope(S));};
        return U*(Scale(0.)+4.*Scale(.5*U)+Scale(U))/6.;
    }
}

ARiverWatch::ARiverWatch()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>("Signal"));
}

void ARiverWatch::BeginPlay()
{
    Super::BeginPlay();
    Bell=River::Item(this,GetRootComponent(),TEXT("WatchBell"));
    Car=River::Item(this,GetRootComponent(),TEXT("WatchTraveller"));
    Roller=River::Item(this,GetRootComponent(),TEXT("WatchSheave"));
    if(Bell)Bell->SetWorldLocation(FireWatch::BellAt);
    Ram=River::Item(this,GetRootComponent(),TEXT("WatchRam"));
    bBuilt=Bell && Ram && Car && Roller;
    for(int I=0;I<2;++I)
    {
        Hangers.Add(River::Item(this,GetRootComponent(),TEXT("WatchHangers")));
        bBuilt=bBuilt && Hangers[I];
    }
    Chime(8.);
    for(int i=0;i<2;++i)
    {
        Lines.Add(River::Item(this,GetRootComponent(),TEXT("WatchDrop")));
        Grips.Add(River::Item(this,GetRootComponent(),TEXT("WatchHandle")));
        bBuilt=bBuilt && Lines[i] && Grips[i];
    }
    Drive(0.,0.);
}

void ARiverWatch::Drive(double U,double Rise)
{
    using namespace FireWatch;
    const FVector Root=Base(U)+Heading*15.;
    const FVector Hanger=Root+FVector(0,0,305.3);
    const FRotator Face=Heading.Rotation();
    if(Car)Car->SetWorldLocationAndRotation(Hanger,Face);
    // Keep the pitch circle tangent to the actual gradient of the line.
    const double Angle=Slope(U);
    const FVector Normal=FVector::UpVector*FMath::Cos(Angle)-Heading*FMath::Sin(Angle);
    if(Roller)Roller->SetWorldLocationAndRotation(Hanger+Normal*13.7,
        Face.Quaternion()*FQuat(FVector::RightVector,Distance(U)/12.6));
    for(int i=0;i<2;++i)
    {
        const FVector Side=Right*(i?41.1:-41.1);
        Target[i]=Root+FVector(0,0,170.7+Rise)+Side;
        const FVector Upper=Hanger+Side-FVector(0,0,24.);
        if(Lines[i])Lines[i]->SetWorldTransform(FTransform(Face,Target[i],FVector(1.,1.,(Upper.Z-Target[i].Z)/100.)));
        if(Grips[i])Grips[i]->SetWorldLocationAndRotation(Target[i],Face);
    }
    Last=U;
    Slack=Rise;
}

void ARiverWatch::Chime(double Age)
{
    using namespace FireWatch;
    // Four equal-length falls form a parallelogram. The ram remains level,
    // its rounded end just touching the cast boss when the sound is cued.
    const double T=FMath::Max(0.,Age);
    const double Tail=1.-FMath::SmoothStep(6.31,7.39,T);
    const double BellAngle=-6.1*FMath::Sin(5.91*T)*FMath::Exp(-T*1.07)*Tail;
    const double Reach=Age<-.375?18.6+26.*FMath::SmoothStep(-.774,-.375,Age):
        (Age<0.?44.6*FMath::Sin(-Age*UE_HALF_PI/.375):
         18.6+(-18.6*FMath::Cos(6.5*T)+6.*FMath::Sin(13.*T))*FMath::Exp(-6.*T)*Tail);
    const double A=FMath::Asin(Reach/Pendulum);
    const FVector Heart=Peg+FVector(0.,-Reach,-Pendulum*FMath::Cos(A));
    if(Bell)Bell->SetWorldRotation(FRotator(0,0,BellAngle));
    if(Ram)Ram->SetWorldLocation(Heart);
    for(int I=0;I<2;++I)if(auto* Fall=Hangers[I].Get())
    {
        const FVector Station(0.,I==0?-33.6:24.,0.);
        Fall->SetWorldLocationAndRotation(Peg+Station,FRotator(0,0,FMath::RadiansToDegrees(A)));
        for(double X:{-12.1,12.1})
        {
            const FVector Pin=Heart+Station+FVector(X,0.,0.);
            const FVector Tip=Fall->GetComponentTransform().TransformPosition(FVector(X,0.,-Pendulum));
            HangError=FMath::Max(HangError,FVector::Dist(Pin,Tip));
        }
    }
    if(Age==0. && Ram && Bell)StrikeOffset=FVector::Dist(
        Ram->GetComponentTransform().TransformPosition(FVector(0.,53.9,0.)),
        Bell->GetComponentTransform().TransformPosition(FVector(0.,-53.1,-98.9)));
}

void ARiverWatch::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!bManual && RingTime<7.4)
    {
        RingTime+=Dt;
        Chime(RingTime);
    }
    if(ResetTime>=0.)
    {
        ResetTime+=Dt;
        Drive(StartReturn*(1.-FMath::SmoothStep(.835,6.23,ResetTime)),0.);
        if(ResetTime>=6.23){ResetTime=-1.;++Returns;}
    }
}

bool ARiverWatch::AtRail(const ARiverRunner& P) const
{
    const FVector D=P.GetActorLocation()-FireWatch::Out-FireWatch::Hip;
    return D.Size2D()<118. && FMath::Abs(D.Z)<19.;
}

bool ARiverWatch::InUse(const ARiverRunner& P) const
{
    return P.Mode==ERunnerMove::Watchtower || P.Mode==ERunnerMove::Roller;
}

FString ARiverWatch::Prompt() const
{
    if(!bSignalled)return TEXT("E　鸣响巡火钟");
    return ResetTime>=0.?TEXT("稍候，滑索还在回来"):
        TEXT("空格　滑向河埠　　 E　再看一回");
}

bool ARiverWatch::Survey(ARiverRunner& P)
{
    using namespace FireWatch;
    if(!AtRail(P))return false;
    P.BeginMove(ERunnerMove::Watchtower,float(Shoulder+.06),Out+Hip);
    P.NoteTime=0.f;
    bLocked=false;
    bManual=true;
    RingTime=-.813;
    Chime(RingTime);
    return true;
}

bool ARiverWatch::Ride(ARiverRunner& P)
{
    using namespace FireWatch;
    if(!AtRail(P) || !bSignalled || ResetTime>=0.)return false;
    FootContacts=0;
    P.BeginMove(ERunnerMove::Roller,6.f,Low+Hip);
    P.NoteTime=0.f;
    if(P.Sound)
        if(USoundBase* S=P.Sound->Samples.FindRef("Flywheel"))
        {
            RunSound=UGameplayStatics::SpawnSound2D(&P,S,.846f);
            if(RunSound)++Sounds;
        }
    return true;
}

void ARiverWatch::Step(ARiverRunner& P)
{
    using namespace FireWatch;
    const double T=P.MoveTime;
    const bool bRide=P.Mode==ERunnerMove::Roller;
    const double U=bRide?Slide(T):0.;
    const double Rise=bRide?Lift(T):0.;
    const FVector To=Base(U)+Hip+FVector(0,0,Rise);
    const FVector Next=FMath::Lerp(P.Origin,To,FMath::SmoothStep(0.,bRide?.535:.72,T));
    const FRotator Face=Heading.Rotation();
    const FVector Previous=P.GetActorLocation();
    FHitResult Hit;
    P.SetActorLocationAndRotation(Next,Face,true,&Hit);
    const double Error=FVector::Dist(Next,P.GetActorLocation());
    MaxError=FMath::Max(MaxError,Error);
    if(Hit.bBlockingHit && Error>3.)
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN blocked line %s on %s time=%.4f error=%.2f"),*Next.ToCompactString(),*GetNameSafe(Hit.GetActor()),T,Error);
        P.EndMove(true);
        return;
    }
    if(bRide)
    {
        Drive(U,Rise);
        if(P.Sound)
        {
            // Decouple the iron trolley from the two boot contacts. The
            // wharf surface chooses its own wet earth or stone takes.
            if(!FootContacts && T>=4.728 && IsValid(RunSound))
            {
                RunSound->FadeOut(.276f,0.f);
                RunSound=nullptr;
            }
            if(!FootContacts && T>=5.017)
            {
                P.Sound->Footfall(Next,385.f,true);
                P.Sound->Theatre("HeelSet",Next-Hip,.606f);
                ++FootContacts;
            }
            else if(FootContacts==1 && T>=5.118)
            {
                P.Sound->Footfall(Next,243.f,false);
                P.Sound->Theatre("Rustle",Next,.143f);
                ++FootContacts;
            }
        }
        PeakSpeed=FMath::Max(PeakSpeed,FVector::Dist(Previous,P.GetActorLocation())/FMath::Max(.0001,double(GetWorld()->GetDeltaSeconds())));
        if(T>1.727 && T<3.75)
        {
            FHitResult Below;
            FCollisionQueryParams Filter(SCENE_QUERY_STAT(WatchCable),false,&P);
            const FVector Foot=Next-Hip;
            if(GetWorld()->LineTraceSingleByChannel(Below,Foot,Foot-FVector(0,0,1775.),ECC_Visibility,Filter))
                MinSpace=FMath::Min(MinSpace,double(Below.Distance));
        }
    }
    else if(!bLocked && T>=.813)
    {
        bLocked=bSignalled=true;
        ++Bells;
        if(P.Sound && P.Sound->Samples.Contains("WatchBell")){P.Sound->Cue("WatchBell");++Sounds;}
    }
    if(!bRide)
    {
        RingTime=bLocked && RingTime<0.?0.:T-.813;
        Chime(RingTime);
    }
    // Do not turn the spring arm under a partially visible tracking shot.
    if(P.Controller && (!bRide || T>1.045))
        P.Controller->SetControlRotation(FRotator(bRide?-9.:-17.,Face.Yaw,0.));
}

void ARiverWatch::Measure(const ARiverRunner& P)
{
    if(P.Mode!=ERunnerMove::Roller || P.MoveTime<.83f || P.MoveTime>5.172f)return;
    USkeletalMeshComponent* Body=P.GetMesh();
    if(!Body || !Body->GetSkeletalMeshAsset())return;
    for(int i=0;i<2;++i)
    {
        const FTransform Hand=Body->GetSocketTransform(i?TEXT("hand_r"):TEXT("hand_l"));
        const FVector Palm=Hand.TransformPosition(i?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5));
        const FVector Grip=Grips[i]?Grips[i]->GetComponentLocation():Target[i];
        const double Error=FVector::Dist(Palm,Grip);
        if(Error>HandError)
        {
            HandError=Error;
            if(Error>1.)UE_LOG(LogTemp,Display,TEXT("BIAN grip %d t=%.3f target %s real %s error %.2f"),i,P.MoveTime,*Grip.ToCompactString(),*Palm.ToCompactString(),Error);
        }
        ++HandSamples;
    }
}

void ARiverWatch::Release(ARiverRunner& P,bool bInterrupted)
{
    if(P.Mode==ERunnerMove::Roller)
    {
        if(bInterrupted)
        {
            if(IsValid(RunSound))RunSound->FadeOut(.084f,0.f);
            Drive(0.,0.);
            ResetTime=-1.;
        }
        else
        {
            ++Descents;
            StartReturn=Last;
            ResetTime=0.;
            P.SetNote(TEXT("东埠"),1.95f);
        }
        RunSound=nullptr;
    }
    else
    {
        bManual=false;
        if(!bLocked){RingTime=8.;Chime(RingTime);}
        if(!bInterrupted && bLocked)
        {
            ++Surveys;
            P.SetNote(TEXT("舆图已开，按空格沿滑索去河埠。"),3.64f);
        }
    }
}

void ARiverWatch::Camera(const ARiverRunner& P,FMinimalViewInfo& View) const
{
    using namespace FireWatch;
    const double T=P.MoveTime;
    const FVector Feet=P.GetActorLocation()-Hip;
    FVector Eye,Focus;
    double Fov=66.,Roll=0.;
    double Weight=1.;
    if(P.Mode==ERunnerMove::Watchtower)
    {
        // Follow the sound across the river before returning to the beam.
        const double Pan=FMath::SmoothStep(TurnStart,TurnEnd,T);
        const double Wide=FMath::Square(FMath::Sin(Pan*UE_PI));
        // A complete orbit would put the brick shaft between the eye and
        // the beam for two seconds. Stay on the open side of the tower.
        const double Az=-1.342-3.588*Pan;
        const double Reach=257.+Wide*1743.;
        Eye=Out+FVector(FMath::Cos(Az)*Reach,FMath::Sin(Az)*Reach,168.+694.*Wide);
        Focus=Out+FVector(-117.+Wide*434.,117.-Pan*208.,119.-Wide*142.);
        Fov=65.+Wide*8.;
        // Ease off the striker, linger over the river, then meet the live
        // shoulder camera. Space can launch the rider as soon as we return.
        constexpr double Recede=3.548;
        if(T<Recede)
        {
            const double S=FMath::SmoothStep(0.,1.695,T);
            const double Tone=FMath::SmoothStep(1.042,Recede,T);
            const FVector Close=BellAt+FVector(-121.+37.*S,-206.-14.*S,-87.+27.*S);
            const FVector Strike=BellAt+FVector(0.,-54.+10.*S,-92.+21.*S);
            Eye=FMath::Lerp(Close,Eye,Tone);
            Focus=FMath::Lerp(Strike,Focus,Tone);
            Fov=FMath::Lerp(58.-3.*S,Fov,Tone);
        }
        Weight=1.-FMath::SmoothStep(Home,Shoulder,T);
    }
    else
    {
        const double Flight=FMath::SmoothStep(.38,2.74,T)*(1.-FMath::SmoothStep(3.33,5.72,T));
        const double Change=FMath::SmoothStep(1.48,5.882,T);
        const double Fall=FMath::SmoothStep(1.28,4.15,T)*(1.-FMath::SmoothStep(4.28,5.38,T));
        const double Ease=FMath::SmoothStep(4.034,4.916,T)*(1.-FMath::SmoothStep(5.318,6.,T));
        const double Dip=FMath::SmoothStep(5.034,5.214,T)*(1.-FMath::SmoothStep(5.214,5.763,T));
        // Keep the player in profile as the trolley brakes. From directly
        // behind, the hem hides the flex of both knees at first contact.
        const double Coil=FMath::SmoothStep(2.184,4.792,T);
        const double Angle=.894*Coil;
        Weight=FMath::SmoothStep(0.,1.015,T)*(1.-FMath::SmoothStep(5.131,5.989,T));
        const double Along=FMath::Lerp(101.,316.,Change)+Flight*81.;
        const double Side=FMath::Lerp(202.,-39.,Change)+Flight*121.+Ease*64.;
        Eye=Feet-Heading*(Along*FMath::Cos(Angle)-Side*FMath::Sin(Angle))
                +Right*(Side*FMath::Cos(Angle)+Along*FMath::Sin(Angle))
                +FVector(0,0,172.+Flight*202.+Fall*91.-Ease*61.-Dip*8.-Coil*13.);
        Focus=Feet+Heading*(46.+Flight*117.-Coil*37.)+FVector(0,0,102.-Flight*82.+Ease*9.-Dip*8.);
        Fov=73.+Flight*5.+Change*1.-Coil*5.5;
        Roll=Flight*-3.6;
    }
    // Follow a short arc, even if the player turned on the platform.
    // A straight chord between opposite views can cross the torso.
    FRotator Aim=(Focus-Eye).Rotation();
    Aim.Roll=Roll;
    if(Weight>=1.)
    {
        View.Location=Eye;
        View.Rotation=Aim;
        View.FOV=Fov;
        return;
    }
    const FVector From=View.Location-Feet,To=Eye-Feet;
    const double Turn=FRotator::NormalizeAxis(To.Rotation().Yaw-From.Rotation().Yaw);
    const FVector Side=From.SizeSquared2D()<.01 ?
        To.GetSafeNormal2D() : From.GetSafeNormal2D().RotateAngleAxis(Turn*Weight,FVector::UpVector);
    const double SpanXY=FMath::Lerp(From.Size2D(),To.Size2D(),Weight);
    View.Location=Feet+Side*SpanXY+FVector(0.,0.,FMath::Lerp(From.Z,To.Z,Weight));
    View.Rotation+=(Aim-View.Rotation).GetNormalized()*Weight;
    View.FOV=FMath::Lerp(double(View.FOV),Fov,Weight);
    // Clear both sides of the cable frame. The bell rack and paired
    // uprights sit 2.4 and 1.71 metres from the launch mark. Never force
    // an already retracted spring arm outwards.
    const bool Boarding=P.Mode==ERunnerMove::Roller;
    if(!Boarding || T<1.015)
    {
        const double Close=Boarding ?
            FMath::SmoothStep(0.,.426,T)*(1.-FMath::SmoothStep(.686,1.015,T)) :
            FMath::SmoothStep(Home,Home+.796,T)*(1.-FMath::SmoothStep(Shoulder-.754,Shoulder,T));
        const double Inset=FMath::Max(0.,SpanXY-(Boarding?133.:142.))*Close;
        View.Location-=Side*Inset+FVector(0,0,.232*Inset);
        // The hands rise to the grips as the shoulder moves past the post.
        View.Rotation.Pitch+=Boarding?.076*Inset:0.;
        View.FOV+=5.4*Close;
    }
}
