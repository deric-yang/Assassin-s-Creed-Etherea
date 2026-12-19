#include "RiverSchool.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Camera/CameraTypes.h"
#include "Components/SkeletalMeshComponent.h"

const FVector FRiverSchool::Step(2189.,-3586.,92.35);

bool FRiverSchool::Open(ARiverFair& Show)
{
    Fair=&Show;
    if(!Fair->Guest || !Fair->Guest->bWanderer)return false;
    auto Book=River::Read(TEXT("Courtyard"));
    if(!Book)return false;
    const auto& Points=Book->GetArrayField(TEXT("points"));
    const auto& Names=Book->GetArrayField(TEXT("order"));
    if(Points.Num()!=5 || Names.Num()!=5)return false;
    Radius=Book->GetNumberField(TEXT("radius"));
    const double Hz=Book->GetNumberField(TEXT("hz"));
    Windup=Book->GetNumberField(TEXT("at"))/Hz;
    Take=Book->GetNumberField(TEXT("end"))/Hz;
    for(int i=0;i<5;++i)
    {
        auto& K=Turn[i];
        auto* M=Cast<URiverMotion>(Show.Guest->GetMesh()->GetAnimInstance());
        const auto Kind=Names[i]->AsString();
        if(i<4)
        {
            auto* N=Fair->Person(237+i);
            if(!N || !N->Body || !N->bChild || N->Kind!=Kind || N->Stops.IsEmpty())return false;
            K.Ground=FTransform(FRotator(0.,N->Stops[0].Yaw-90.,0.),FVector(N->Stops[0].XY,.15));
            Crew[i]=N;
            M=N->Motion;
        }
        else K.Ground=Show.Guest->GetMesh()->GetRelativeTransform()*FTransform(Step);
        if(!M)return false;
        M->LoadLibrary(Kind,{"CloudLeft","CloudRight"});
        if(!M->Ready("CloudLeft") || !M->Ready("CloudRight"))return false;
        K.Side=i%2;
        const auto& Row=Points[i]->AsArray();
        if(Row.Num()!=12)return false;
        const auto Read=[&](int j){return FVector(Row[j]->AsNumber(),Row[j+1]->AsNumber(),Row[j+2]->AsNumber());};
        for(int j=0;j<2;++j)
        {
            K.Aim[j]=K.Ground.TransformPosition(Read(j*6));
            K.Toe[j]=Read(j*6+3);
        }
    }
    Ball=River::Item(Fair,Fair->GetRootComponent(),TEXT("PaintedBall"));
    if(!Ball)return false;
    Ball->SetCullDistance(3940.);
    Ball->SetCastShadow(true);
    bActive=true;
    Turn[0].Cue=0.;
    End=Turn[0].Aim[Turn[0].Side];
    Launch(2);
    Ball->SetWorldLocation(Start);
    return true;
}

bool FRiverSchool::Spot(const ARiverRunner& P) const
{
    const FVector ToPlay=Step+FVector(238.,16.,0.)-P.GetActorLocation();
    return Fair->Reachable(P,Step,196.,-.45) && FVector::DotProduct(ToPlay.GetSafeNormal2D(),P.GetControlRotation().Vector())>.31;
}

FString FRiverSchool::Hint(const ARiverRunner& P) const
{
    if(Fair->Game!=ELaneGame::Kick)return TEXT("E　和孩子们踢一场白打");
    if(bWon)return TEXT("好个连珠脚！　　 E　离开");
    if(Age-Dropped<.85)return TEXT("落地了，再来！　　 E　离开");
    if(To==4 && bJoined && !bLost)
    {
        const TCHAR* Names[]={TEXT("麦粒"),TEXT("小旦"),TEXT("双喜"),TEXT("小禾")};
        return FString::Printf(TEXT("%s%s　　 %d / 3　　 E　离开"),
          bTap?TEXT("回传给"):TEXT("A / D 选人　 空格传给"),Names[bTap?Next:Pick(P)],Returns);
    }
    return FString::Printf(TEXT("等球传来　　回传 %d / 3　　 E　离开"),Returns);
}

void FRiverSchool::Enter(ARiverRunner& P)
{
    Fair->Arrange(P,ELaneGame::Kick,Step,0.f,38.);
    ++Guests;
    bJoined=bTap=bCaught=bWon=false;
    Returns=Offers=Misses=Bounces=0;
    Prize=Latest=Receive=Dropped=-6.;
    History.Reset();
    Fair->Speak(P,238);
}

void FRiverSchool::Close(ARiverRunner& P,bool Failed)
{
    bJoined=bTap=bCaught=false;
    if(!Failed && bWon)P.SetNote(TEXT("孩子们把那一脚，唤作「燕子穿云」。"),3.27f);
}

int32 FRiverSchool::Pick(const ARiverRunner& P) const
{
    // Left and right select a flank. Look for a child other than the sender.
    const double Side=P.Traverse?P.Traverse->Stick.Y:0.;
    const int32 Order[]={0,2,1,3};
    int32 Id=Order[Offers%4];
    if(Side<-.28)Id=(Offers/2)%2;
    if(Side>.28)Id=3-(Offers/2)%2;
    if(From==Id)Id^=1;
    return Id;
}

void FRiverSchool::Press(ARiverRunner& P)
{
    if(!bJoined || To!=4 || bTap || bLost || bWon || Meet-Age<.184)return;
    bTap=true;
    Next=Pick(P);
}

FVector FRiverSchool::Arc(double T) const
{
    const double S=T-Sent;
    return FMath::Lerp(Start,End,S/(Meet-Sent))+FVector(0.,0.,490.*S*(Meet-T));
}

FQuat FRiverSchool::Spin(double T) const
{
    return FQuat(Axis,(T-Sent)*Rate)*Angle;
}

void FRiverSchool::Launch(int32 Receiver,double Hold)
{
    Angle=Spin(Meet).GetNormalized();
    Sent=Meet;
    Start=End;
    From=To;
    To=Receiver;
    auto& K=Turn[To];
    K.Side=1-K.Side;
    End=K.Aim[K.Side];
    const double Reach=FVector::Dist2D(Start,End);
    const double Duration=Hold>0.?Hold:To==4?1.229:
        FMath::Clamp(.744+Reach*.000892,.883,1.198);
    Meet=Sent+Duration;
    K.Cue=Meet;
    const FVector Fly=(End-Start).GetSafeNormal2D();
    Axis=(FVector::CrossProduct(Fly,FVector::UpVector)+FVector(0.,0.,.313*FMath::Sin(Sent*3.))).GetSafeNormal();
    Rate=FMath::Clamp(Reach/(Duration*36.),5.,11.);
    bTap=bLost=false;
}

int32 FRiverSchool::Child(int32 Kicker)
{
    // A changing mix of diagonal crosses and short passes, leaving
    // the last receiver enough time to plant the raised foot again.
    constexpr int32 Offer[]={1,3,2,0,3,1,0,2,3,0,1,2};
    for(int j=0;j<12;++j)
    {
        const int32 Id=Offer[(Round++)%12];
        if(Id!=Kicker && Id!=From)return Id;
    }
    return (Kicker+2)%4;
}

void FRiverSchool::Touch(ARiverRunner& P)
{
    const bool Playing=Fair->Game==ELaneGame::Kick && !Fair->bQuitting;
    if(To==4 && (!Playing || !bJoined || !bTap))
    {
        // A missed kick stays on its parabola. Solve the time of the
        // bounce instead of snapping to ground on the animation marker.
        const double Vy=(End.Z-Start.Z)/(Meet-Sent)-490.*(Meet-Sent);
        const double Dt=(Vy+FMath::Sqrt(Vy*Vy+1960.*(End.Z-Radius-.15)))/980.;
        End=Arc(Meet+Dt);
        Meet+=Dt;
        bLost=true;
        bCaught=false;
        To=5;
        if(Playing && bJoined)
        {
            Dropped=Meet;
            ++Misses; ++Offers;
            Fair->Speak(P,240);
        }
        return;
    }
    const bool Bounce=To==5;
    int32 Id=0;
    if(Bounce)
    {
        if(Playing && bJoined)++Bounces;
        Id=From==3?0:3;
    }
    else
    {
        ++Kicks;
        if(To==4)
        {
            Latest=Meet;
            bCaught=true;
            ++Returns; ++Offers;
            Id=Next;
            History.Add(Id);
            if(Returns>=3)
            {
                bWon=true;
                ++Victories;
                Prize=Meet;
                P.MoveDuration=P.MoveTime+2.986f;
                Fair->Speak(P,239);
            }
        }
        else if(Playing && !bWon && P.MoveTime>Fair->Opening+.09f && From!=4 && From!=5)
        {
            bJoined=true;
            bCaught=false;
            Id=4;
            Receive=Meet;
            if(Offers==1 && To!=0)Fair->Speak(P,237);
        }
        else Id=Child(To);
    }
    if(P.Sound && FVector::DistSquared(End,P.GetActorLocation())<1730.*1730.)
        P.Sound->Theatre(TEXT("Volley"),End,Bounce?.179f:To==4?.368f:.234f);
    Launch(Id,Bounce?.831:0.);
    if(Playing && !bWon && P.MoveDuration-P.MoveTime<5.f)
        P.MoveDuration=P.MoveTime+5.f;
}

void FRiverSchool::Roll(ARiverRunner& P,float Dt)
{
    // A seam where velocity reverses cannot be reconstructed by linear
    // interpolation. Show the actual contact, paying the fraction of a
    // frame back over the next arc rather than skipping the touch.
    const double Due=FMath::Min(.075*Dt,Carry);
    const double Target=Age+Dt+Due;
    Age=FMath::Min(Target,Meet);
    Carry=FMath::Min(.097,Carry-Due+Target-Age);
    if(Age>=Meet)Touch(P);
    Ball->SetWorldLocationAndRotation(Arc(Age),Spin(Age));
}

void FRiverSchool::Update(ARiverRunner& P,float Dt)
{
    if(Fair->Game==ELaneGame::Kick || FVector::DistSquared2D(P.GetActorLocation(),Step)>4620.*4620.)return;
    Roll(P,Dt);
}

void FRiverSchool::Advance(ARiverRunner& P,float Dt)
{
    Roll(P,Dt);
}

bool FRiverSchool::Play(URiverMotion& M,int32 Actor,float Dt,FName& Movement) const
{
    const FTurn& K=Turn[Actor];
    double T=Age-K.Cue+Windup;
    if(T<0. || T>=Take)return false;
    if(Actor==4 && !(bCaught || (bTap && To==4)))
    {
        // Without a press the visitor only shifts weight, then recovers.
        constexpr double Lead=.184;
        T=FMath::Min(T,2.*(Windup-Lead)-T);
        if(T<.0)return false;
    }
    Movement=K.Side?"CloudRight":"CloudLeft";
    M.Pose(Movement,Dt,0.f,.116f,float(T/Take));
    return true;
}

void FRiverSchool::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    FName Pose;
    if(!bJoined || Fair->bQuitting || !Play(M,4,Dt,Pose))M.Pose("Rest",Dt,.972f,.193f);
    M.Look(Ball->GetComponentLocation(),.71f,Dt);
}

bool FRiverSchool::Perform(FResident& N,float Dt)
{
    const int32 i=N.Serial-237;
    if(i<0 || i>=4)return false;
    const FTurn& K=Turn[i];
    N.Ground=K.Ground.GetLocation();
    N.Yaw=N.Stops[0].Yaw;
    N.Body->SetWorldTransform(K.Ground);
    if(!Play(*N.Motion,i,Dt,N.Gesture))
    {
        const bool Cheer=bWon && Age-Prize>.27+i*.143 && Age-Prize<2.31+i*.119;
        const bool Ask=To==4 && bJoined && bTap && Next==i && Meet-Age>.12;
        N.Gesture=Cheer?FName("Cheer"):N.SpeakLeft>0?FName("Talk"):Ask?FName("Call"):FName("Rest");
        N.Motion->Pose(N.Gesture,Dt,.917f+i*.078f,.212f);
    }
    const bool Answer=N.SpeakLeft>0. && To!=i && From!=i;
    const FVector Target=Answer?Fair->Guest->GetActorLocation()+FVector(0.,0.,56.):Ball->GetComponentLocation();
    N.Motion->Look(Target,Answer?.846f:.712f,Dt);
    return true;
}

void FRiverSchool::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    const double T=Age-Turn[4].Cue;
    const double Track=bJoined ? FMath::SmoothStep(-1.21,-.134,T)*(1.-FMath::SmoothStep(.127,1.222,T)):0.;
    const double Hit=(Offers==0 || (Offers==1 && T>=0. && T<1.223))?.897:.24;
    const double Detail=Track*Hit;
    const double Win=Age-Prize;
    const double All=bWon?FMath::SmoothStep(.69,1.73,Win):0.;
    const FVector Home=Step+FVector(0.,0.,-92.2);
    const FVector High=Home+FVector(-366.,-97.,246.);
    const FVector Low=Home+FVector(47.,195.,40.);
    const FVector Eye=FMath::Lerp(FMath::Lerp(High,Low,Detail),Home+FVector(-324.,-82.,214.),All);
    const FVector Match=Home+FVector(207.,39.,72.);
    const FVector First=Home+FVector(45.,-1.,48.);
    const FVector Play=Ball->GetComponentLocation();
    const FVector Target=FMath::Lerp(FMath::Lerp(Match,First,Detail),Play,.122*(1.-All));
    Fair->Cut(P,Out,Eye,Target,60.2f-10.02f*Detail+All*2.9f,Fair->Opening+.382f,.967f);
}
