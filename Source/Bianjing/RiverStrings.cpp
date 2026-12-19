#include "RiverStrings.h"
#include "RiverAssets.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"

namespace Marionette
{
    enum EPieces { Breast, NearWing, FarWing, Curve, Mask, Jaw, Leg, FarLeg, Pendant, Rail,
        Heads, Shoulder, Tail, Sail, Lotus, Rod, Halo, Bloom, Nest, Bar, Silks, Left, Right, Red, Second, Third };
    // The ledge of SilkStringStage is at z=100.5. Both sides of the
    // figure are decorated. Turning through +Y keeps its beak clear.
    const FVector Centre(11048.3,-469.3,0.);
    const FVector Hinge(7.63,0.,1.22);
    const FVector Skull(11.,0.,15.);
    const FVector Bill(12.868,0.,-.279);
    constexpr double Lowest=.302;
    double S(double L,double H,double Value){return FMath::SmoothStep(L,H,Value);}
    double Bow(double T){return S(.0,Lowest,T)*(1.-S(.394,.868,T));}
    double Side(int32 I){return I==1?-1.:1.;}
    FVector Home(int32 I){return Centre+FVector(9.*(I-1),9.7,106.21);}
    FVector OffsetAt(double Bend,double Pitch)
    {
        return Hinge+FRotator(Bend,0,0).RotateVector(Skull)+FRotator(Pitch,0,0).RotateVector(Bill);
    }
    FVector StageEye(double In){return Centre+FMath::Lerp(FVector(59.,186.,161.1),FVector(3.4,132.4,144.2),In);}
    const FVector Pressed=OffsetAt(-63.,-72.);
}
const FVector FRiverStrings::Step(11005.,-376.8,92.35);

bool FRiverStrings::Open(ARiverFair& Show)
{
    if(!Show.Guest || !Show.Guest->bWanderer)return false;
    Showman=&Show;
    auto* M=Cast<URiverMotion>(Show.Guest->GetMesh()->GetAnimInstance());
    if(!M || !M->Ready("Rest"))return false;
    const TCHAR* Names[]={TEXT("Heart"),TEXT("SunWing"),TEXT("ShadeWing"),TEXT("Bow"),TEXT("Mask"),TEXT("Tip"),
        TEXT("PinLeg"),TEXT("FarLeg"),TEXT("Tassel"),TEXT("Reel"),TEXT("Thread"),TEXT("Thread"),TEXT("Thread"),
        TEXT("Thread"),TEXT("Cup"),TEXT("Thread"),TEXT("Gleam"),TEXT("Bloom"),TEXT("Nest"),TEXT("Shuttle"),TEXT("Tassel"),
        TEXT("Thread"),TEXT("Thread"),TEXT("Pearl"),TEXT("Pearl"),TEXT("Pearl")};
    static_assert(UE_ARRAY_COUNT(Names)==Marionette::Third+1);
    for(const auto* Name:Names)
    {
        UStaticMeshComponent* Part=River::Item(&Show,Show.GetRootComponent(),FString(TEXT("Crane"))+Name);
        if(!Part)
        {
            for(auto* Existing:Parts)Existing->DestroyComponent();
            return false;
        }
        Part->SetCullDistance(5200.f);
        Part->SetCastShadow(false);
        Parts.Add(Part);
    }
    Draw(false,false);
    UE_LOG(LogTemp,Display,TEXT("BIAN jointed crane ready %d parts"),Parts.Num());
    return true;
}

bool FRiverStrings::Spot(const ARiverRunner& P) const
{
    const FVector Here=P.GetActorLocation();
    return Here.Y>-415. && Showman->Reachable(P,Step,160.,-.18) &&
        FVector::DotProduct((Marionette::Centre-Here).GetSafeNormal2D(),P.GetControlRotation().Vector())>.053;
}

void FRiverStrings::Chime(FName Key,float Level)
{
    auto* S=Showman->Guest->Sound.Get();
    if(!S || !S->Samples.Contains(FName(*(Key.ToString()+TEXT("1")))))return;
    S->Theatre(Key,Marionette::Centre+FVector(0,0,129.),Level);
    ++Sounds;
}

void FRiverStrings::Enter(ARiverRunner& P)
{
    Showman->Arrange(P,ELaneGame::String,Step,-90.f,90.);
    Round=Flip=Finish=Tap=Distance=Worst=Beat=SinceMiss=OldYaw=0.;
    Score=Miss=Tries=Turns=Sounds=0;
    ++Plays;
    Aim=FVector2D(9.,133.);
    LastAim=Aim;
    Speed=FVector2D::ZeroVector;
    bBite=bAim=bMarked=bEnded=bMove=false;
    Float=Target();
}

bool FRiverStrings::Playing() const
{
    return Showman && Showman->Game==ELaneGame::String && !Showman->bQuitting &&
        Showman->Guest->MoveTime>=Showman->Opening && !bEnded;
}
bool FRiverStrings::Within() const
{
    return ((Float-Aim)/FVector2D(5.83,5.34)).SizeSquared()<=1.;
}
FVector2D FRiverStrings::Target() const
{
    const double Phase=Round+2.15*Score;
    const double X[]={33.2,-39.,19.8};
    const double Z[]={119.3,133.1,123.8};
    const int32 I=FMath::Min(Score,2);
    return FVector2D(X[I]+(5.4+2.67*I)*FMath::Sin(Phase*(.651+.247*I)),
                     Z[I]+(1.46+1.107*I)*FMath::Sin(Phase*(1.102+.293*I)-1.817));
}
void FRiverStrings::Press(ARiverRunner& P)
{
    if(!Playing() || bMove || Flip>0. || Round<.51)return;
    bMove=true;
    bBite=Within();
    bMarked=false;
    LastAim=Aim;
    Speed=FVector2D::ZeroVector;
    Tap=0.;
    ++Tries;
    P.MoveDuration=P.MoveTime+90.f;
    Chime(TEXT("Handle"),.138f);
}

FString FRiverStrings::Hint(const ARiverRunner& P) const
{
    if(Showman->Game!=ELaneGame::String)return TEXT("E　提线戏 · 木鹤衔珠");
    if(Showman->bQuitting || P.MoveTime<Showman->Opening-.04f)return FString();
    if(bEnded)return TEXT("三珠齐了，木鹤谢幕。　　 E　收线");
    if(Flip>0.)return TEXT("换一边，瞧那朵莲。");
    if(bMove && bBite)return FString::Printf(TEXT("衔珠　%d / 3"),FMath::Min(Score+1,3));
    if(SinceMiss>0. && !bAim)return TEXT("看准莲上的红珠，金轮亮时再收线。　　 E　离开");
    if(bAim)return TEXT("空格　收线衔珠　　 E　放下");
    return FString::Printf(TEXT("A D　左右　　W S　升降　　空格　衔珠　　%d / 3　　E　离开"),Score);
}

void FRiverStrings::Close(ARiverRunner& P,bool Failed)
{
    if(!Failed && bEnded)P.SetNote(Tries==3?TEXT("三起三落，一颗不差。蝶娘向你作了个揖。"):
        TEXT("三颗明珠落在案头，帘后又响了一声铃。"),2.93f);
    bMove=bAim=bBite=false;
    if(auto* M=Cast<URiverMotion>(P.GetMesh()->GetAnimInstance()))M->Attention=FVector2D::ZeroVector;
    Draw(false,false);
}

void FRiverStrings::Advance(ARiverRunner& P,float Dt)
{
    using namespace Marionette;
    if(P.MoveTime<Showman->Opening || Showman->bQuitting)return;
    if(bEnded)
    {
        Finish+=Dt;
        if(Finish>=4.64)Showman->Leave(P);
        return;
    }
    if(Flip>0.)
    {
        Flip=FMath::Max(.0,Flip-Dt);
        const double V=S(.0,.944,.944-Flip);
        Aim=FMath::Lerp(LastAim,FVector2D(-LastAim.X,129.),V);
        Round=0.;
        Float=Target();
        if(Flip<=0.)++Turns;
        return;
    }
    const double Before=Round;
    Round+=Dt;
    if(Before<.246 && Round>=.246)Chime(TEXT("PaperPull"),.097f);
    SinceMiss=FMath::Max(0.,SinceMiss-Dt);
    if(!bMove)
    {
        Float=Target();
        const FVector2D Input=P.Traverse?P.Traverse->Stick:FVector2D::ZeroVector;
        const double D=Side(Score);
        const FVector2D Want(34.*Input.Y,23.*Input.X);
        // Analytic damping keeps the stopping distance consistent when
        // input is sampled at different frame rates.
        const double K=Input.SizeSquared()>.01?14.:27.;
        const double E=FMath::Exp(-K*Dt);
        const FVector2D Prev=Aim;
        Aim+=Want*Dt+(Speed-Want)*((1.-E)/K);
        Speed=Want+(Speed-Want)*E;
        Aim.X=D*FMath::Clamp(D*Aim.X,-.14,51.7);
        Aim.Y=FMath::Clamp(Aim.Y,113.6,138.6);
        Distance+=(Aim-Prev).Size();
        const bool Ready=Within() && Round>.51;
        if(Ready && !bAim)Chime(TEXT("WheelFlower"),.092f);
        bAim=Ready;
        return;
    }
    Tap+=Dt;
    if(bBite)Aim=FMath::Lerp(LastAim,Float,S(.0,.26,Tap));
    if(Tap>=Lowest && !bMarked)
    {
        bMarked=true;
        bAim=false;
        if(bBite)Chime(TEXT("WheelFlower"),.289f);
        else{++Miss;SinceMiss=1.86;Chime(TEXT("Handle"),.10f);}
    }
    if(bBite && Tap>=1.473)
    {
        Chime(TEXT("Handle"),.172f);
        OldYaw=Score==1?180.:0.;
        ++Score;
        bBite=bMove=bMarked=false;
        LastAim=Aim;
        if(Score==3)
        {
            ++Ever;bEnded=true;
            Chime(TEXT("Applause"),.148f);
            P.MoveDuration=P.MoveTime+6.f;
        }
        else {Flip=.944;Float=Target();}
    }
    else if(!bBite && Tap>=.887)bMove=bMarked=false;
}

double FRiverStrings::Grasp(const ARiverRunner& P) const
{
    return Marionette::S(.0,.496,FMath::Min(P.MoveTime-Showman->Opening,P.MoveDuration-P.MoveTime));
}

void FRiverStrings::Move(int32 Part,FVector Where,FRotator Angle,FVector Size)
{
    auto* C=Parts[Part];
    C->SetVisibility(true);
    C->SetWorldTransform(FTransform(Angle,Where,Size));
}

void FRiverStrings::Line(int32 Index,FVector From,FVector To)
{
    const FVector D=To-From;
    const double L=D.Size();
    if(L<.12){Parts[Index]->SetVisibility(false);return;}
    Move(Index,From,FRotationMatrix::MakeFromZ(D).Rotator(),FVector(1,1,L*.01));
}

void FRiverStrings::Station(FVector2D Cursor,FVector2D Pearl,double Yaw,double Nod,double Time,double Tension)
{
    using namespace Marionette;
    const FRotator Spin(0.,Yaw,0.);
    const auto Turn=Spin.Quaternion();
    const double Ease=1.-Nod,Flap=FMath::Sin(6.132*Time);
    Origin=Centre+FVector(Cursor.X,0.,Cursor.Y+1.79-Pressed.Z+.619*Flap*Ease)-FVector(Pressed.X*FMath::Cos(FMath::DegreesToRadians(Yaw)),0.,0.);
    // The pivot, not the bird's beak, is constrained to the silk.
    // The mandible and the shoulder follow different arcs.
    const double Bend=Ease*(-6.1+3.2*FMath::Sin(3.3*Time))-63.*Nod;
    const double Pitch=Ease*(-16.6+3.6*FMath::Cos(2.91*Time))-72.*Nod;
    const FVector Neck=Origin+Turn.RotateVector(Hinge);
    const FRotator NodAt(Bend,Yaw,0.);
    const FVector Face=Neck+NodAt.RotateVector(Skull);
    const FRotator AimAt(Pitch,Yaw,0.);
    Beak=Face+AimAt.RotateVector(Bill);
    Move(Breast,Origin,Spin);
    Move(Curve,Neck,NodAt);
    Move(Mask,Face,AimAt);
    const double Gape=10.9*FMath::Sin(Nod*PI)+Tension*7.2;
    Move(Jaw,Face+AimAt.RotateVector(FVector(3.014,0,-1.116)),FRotator(Pitch-Gape,Yaw,0.));
    const double Flutter=(7.6+6.06*Flap+13.*Tension)*Ease-12.*Nod;
    for(int32 I=0;I<2;++I)
    {
        const double Sgn=I?-1.:1.;
        const FVector Root=Origin+Turn.RotateVector(FVector(2.17,Sgn*2.45,1.32));
        const FRotator Angle(-Flutter,Yaw,(-5.-6.*Flap-4.*Tension)*Sgn);
        Move(NearWing+I,Root,Angle);
        const double Swing=FMath::Sin(4.14*Time-.81*I)*4.07;
        Move(Leg+I,Origin+Turn.RotateVector(FVector(-4.359,Sgn*2.41,-1.181)),FRotator(17.6+5.1*Nod+Swing+5.*Sgn,Yaw,0.));
    }
    Move(Pendant,Origin+Turn.RotateVector(FVector(-4.359,0.,-3.46)),FRotator(8.4*Flap+Nod*15.,Yaw,0));
    const FVector Top(Origin.X,Centre.Y,186.38);
    const FRotator Roll(2.55*Flap-3.36*Nod,Yaw,0.);
    Move(Rail,Top,Roll);
    Line(Heads,Top+Roll.RotateVector(FVector(16.,0.,-1.48)),Face+AimAt.RotateVector(FVector(-2.65,0.,4.48)));
    Line(Shoulder,Top+Roll.RotateVector(FVector(4.85,0.,-1.48)),Origin+Turn.RotateVector(FVector(4.85,0.,5.662)));
    Line(Tail,Top+Roll.RotateVector(FVector(-5.6,0.,-1.48)),Origin+Turn.RotateVector(FVector(-5.6,0.,5.237)));
    Line(Sail,Top+Roll.RotateVector(FVector(-16.,0.,-1.48)),Origin+Turn.RotateVector(FVector(-14.12,0.,2.281)));
    Move(Nest,Centre+FVector(0,9.7,100.53));
    if(!bEnded || Showman->Game!=ELaneGame::String)
    {
        const FVector Base=Centre+FVector(Pearl.X,0.,Pearl.Y);
        Move(Lotus,Base,FRotator(0.,Time*16.,0.));
        const FVector A=Centre+FVector(Pearl.X*.97,0.,100.6);
        const FVector Delta=Base-FVector(0.,0.,6.32)-A;
        Move(Rod,A,FRotationMatrix::MakeFromZ(Delta).Rotator(),FVector(4.,4.,Delta.Size()*.01));
    }
    else {Parts[Lotus]->SetVisibility(false);Parts[Rod]->SetVisibility(false);}
}

void FRiverStrings::Draw(bool Player,bool Holding)
{
    using namespace Marionette;
    const double Idle=FMath::Fmod(Clock,6.3);
    const double PlayTime=Player?Tap:Idle-3.48;
    const bool Show=Player && !bEnded;
    const double Turn=Flip>0.?S(.0,.944,.944-Flip):1.;
    const double Heading=Player?FMath::Lerp(OldYaw,Score==1?180.:0.,Turn):0.;
    const double Sway=FMath::Sin(.831*Clock);
    const double Dip=Player?(bEnded?Bow(Finish-.883):bMove?Bow(Tap):0.):Bow(PlayTime);
    const double Lift=Player && bBite && Tap>=Lowest && Tap<=.976 ? 1. : 0.;
    const FVector2D Demo(28.+12.67*Sway,122.2+4.981*FMath::Cos(.916*Clock));
    const FVector2D Position=Player?Aim:Demo;
    const FVector2D Pod=Player?Float:Demo;
    Station(Position,Pod,Heading,Dip,Clock,Lift);
    const int32 Placed=Player?Score:(Ever?3:0);
    for(int32 I=0;I<3;++I)
    {
        if(I<Placed)Move(Red+I,Home(I));
        else if(I>Placed)Parts[Red+I]->SetVisibility(false);
        else
        {
            Ball=Centre+FVector(Pod.X,0.,Pod.Y);
            if(Show && bBite && bMarked)
            {
                const FVector Held=Beak-FVector(0.,0.,1.79);
                const double U=FMath::Clamp((Tap-.973)/.471,0.,1.);
                if(Tap<=.396)Worst=FMath::Max(Worst,FVector::Distance(Held,Ball));
                Ball=FMath::Lerp(Held,Home(I),U)+FVector(0.,0.,31.2*U*(1.-U));
            }
            Move(Red+I,Ball,FRotator(0,Clock*62.,0));
        }
    }
    Parts[Halo]->SetVisibility(false);
    Parts[Bloom]->SetVisibility(false);
    if(Show && !bMove && Flip<=0. && !Showman->bQuitting)
    {
        // The sight must stay in front of every petal. Project along
        // the camera ray so that the rim centres on the actual pickup.
        const double Size=bAim?.899+.04*FMath::Sin(Clock*9.7):1.;
        const double In=S(.192,1.496,Showman->Guest->MoveTime-Showman->Opening);
        const FVector Eye=StageEye(In);
        const FVector On=Centre+FVector(Position.X,0.,Position.Y);
        const double U=10.6/(Eye.Y-Centre.Y);
        Move(bAim?Bloom:Halo,FMath::Lerp(On,Eye,U),
            FRotator(Clock*(bAim?71.:19.),0.,0.),FVector(Size*(1.-U)));
    }

    // A second set of cords descends into the counter to the live
    // crossbar, which is lowered back onto its rests on withdrawal.
    const double In=Holding?Grasp(*Showman->Guest):0.;
    const FVector Start(Step.X,-435.25,89.13);
    const FVector Ready(Step.X+(Position.X*.121),Step.Y-42.64+2.7*Dip,119.7+(Position.Y-126.)*.393-6.12*Dip);
    const FVector C=FMath::Lerp(Start,Ready,In);
    const FRotator Twist((-Position.X*.125+4.31*Dip)*In,1.08*In*FMath::Sin(Clock),0.);
    Control=FTransform(Twist,C);
    Move(Bar,C,Twist);
    Move(Silks,Control.TransformPosition(FVector(17.86,0.,-1.22)),FRotator(In*7.*Sway,0,0),FVector(.752));
    for(int32 I=0;I<2;++I)
    {
        const double D=I==0?-1.:1.;
        Mark[I]=Control.TransformPosition(FVector(D*13.91,0,0));
        Line(Left+I,Control.TransformPosition(FVector(18.887*D,0,-2.42)),Start+FVector(19.*D,-5.7,-2.83));
    }
}

void FRiverStrings::Update(ARiverRunner& P,float Dt)
{
    const bool Active=Showman->Game==ELaneGame::String;
    Clock+=Dt;
    const auto* PC=Cast<APlayerController>(P.GetController());
    const auto Eye=PC && PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraLocation():P.GetActorLocation();
    if(!Active && FVector::DistSquared2D(Eye,Step)>FMath::Square(4210.))
    {
        if(!Parts[Marionette::Breast]->IsVisible())return;
        for(auto* Part:Parts)Part->SetVisibility(false);
        return;
    }
    if(!Active)Draw(false,false);
}

void FRiverStrings::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    Draw(true,true);
    M.Pose("Rest",Dt,.743f,.29f);
    const double Weight=Grasp(P);
    const auto Body=P.GetMesh()->GetComponentTransform();
    // A closed drum grip is measured about the local Y axis of the hand.
    // Turn the two palms in opposite directions onto one horizontal bar.
    for(int32 I=0;I<2;++I)
    {
        const double D=I==0?1.:-1.;
        const auto Delta=FRotator(0.,180.+90.*D,0.).Quaternion();
        const auto Hand=(Body.GetRotation().Inverse()*Control.GetRotation()*Delta).GetNormalized();
        const FVector Pad=Hand.RotateVector(FVector(7.24*D,-.53,-1.50));
        const FVector Wrist=Body.InverseTransformPosition(Mark[I])-Pad;
        M.Hands[I].Lead(Wrist,FVector(D*.46,-.526,-.92),Hand,float(Weight));
    }
    M.Look(Beak,float(Weight*.825),Dt);
}

bool FRiverStrings::Perform(FResident& N,float Dt)
{
    if(N.Serial!=81)return false;
    const bool Live=Showman->Game==ELaneGame::String;
    if(!Live && (N.SpeakLeft>0 || N.bListeningIn || !Parts[0]->IsVisible()))return false;
    const double Loop=FMath::Fmod(Clock,6.3);
    const bool Dip=Live?bMove:Loop>3.09 && Loop<4.7;
    const auto Act=N.SpeakLeft>0?FName("Talk"):Live && bEnded?
        (Finish<1.76?FName("Nod"):FName("Wave")):Dip?FName("Point"):Live?FName("Rest"):FName("Pick");
    const FVector Face=Live && bEnded?Showman->Guest->GetActorLocation()+FVector(0,0,61):Beak;
    N.Yaw=FMath::FixedTurn(N.Yaw,Live && bEnded?48.f:31.f,Dt*133.f);
    N.Gesture=Act;
    N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0,N.Yaw-90.,0.));
    N.Motion->Pose(Act,Dt,.776f,.294f);
    N.Motion->Look(Face,.832f,Dt);
    return true;
}

void FRiverStrings::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    using namespace Marionette;
    // First show both hands taking the shuttle. Approach the open side
    // of the stage from screen right to clear the courier's shoulder.
    const double T=(Showman->bQuitting?Showman->EndClock:P.MoveTime)-Showman->Opening;
    const double U=S(.192,1.496,T)*(1.-S(.44,2.8,Finish));
    const FVector At=StageEye(U);
    const FVector Gaze=Centre+FMath::Lerp(FVector(-29.,4.,133.7),FVector(.0,.0,136.28),U);
    Showman->Cut(P,Out,At,Gaze,FMath::Lerp(71.9,66.57,U),Showman->Opening+.576f,.782f);
}
