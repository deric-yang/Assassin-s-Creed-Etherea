#include "RiverSupper.h"

#include "RiverAssets.h"
#include "RiverEaves.h"
#include "RiverPenny.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

namespace GateCounters
{
    constexpr double RiseTime=.42;
    constexpr double FallTime=.48;
    constexpr double Pause=.57;
    constexpr double Transfer=.604;
    const FVector Lip(0.,-15.,19.);
    const FVector Grip(-13.8,0.,11.1);
    const FVector Rest(54.4,9.,.6);
    const FVector Cup(54.4,-14.2,.6);
    const FVector Pivot(66.5,0.,35.5);
    // Pinch at the near edge of the saucer. Its centre is behind the
    // front three peels, out of comfortable reach when the elbow is bent.
    const FVector Plate(54.28,50.56,6.12);
    const FVector Paper(51.9,9.4,.6);
    double Ease(double A,double B,double T){return FMath::SmoothStep(A,B,T);}
    double One(double T){return FMath::Clamp(T,0.,1.);}
    // All geometry in counter space. Keeping the last line of the tray
    // orthogonal to the post prevents a change in roll tilting the load.
    void Put(UStaticMeshComponent* Piece,const FTransform& Base,FVector V,
             FQuat Q=FQuat::Identity,FVector Scale=FVector::OneVector)
    {
        Piece->SetWorldTransform(FTransform(Q,V,Scale)*Base);
        if(!Piece->IsVisible())Piece->SetVisibility(true);
    }
    struct Strip
    {
        TArray<FVector> Points,Normals;
        TArray<FVector2D> Tex;
        TArray<int32> Order;
        // Eight points per section. The profile can flatten independently
        // along and across the surface for the wide noodles.
        void Tube(const TArray<FVector>& Centres,FVector Up,double W,double H)
        {
            constexpr int32 N=8;
            for(int32 I=0;I<Centres.Num();++I)
            {
                const auto D=(Centres[FMath::Min(I+1,Centres.Num()-1)]-Centres[FMath::Max(I-1,0)]).GetSafeNormal();
                const auto Across=(Up-D*FVector::DotProduct(D,Up)).GetSafeNormal();
                Up=Across;
                const auto Other=FVector::CrossProduct(D,Across);
                const int32 K=Points.Num();
                for(int32 J=0;J<N;++J)
                {
                    const double Angle=UE_TWO_PI*J/N;
                    const FVector A=Across*FMath::Cos(Angle),B=Other*FMath::Sin(Angle);
                    Points.Add(Centres[I]+W*A+H*B);
                    Normals.Add((A*H+B*W).GetSafeNormal());
                    Tex.Emplace(double(J)/N,double(I)/(Centres.Num()-1));
                    if(I)
                    {
                        const int32 L=K+J,R=K+(J+1)%N;
                        Order.Append({L-N,L,R,R,R-N,L-N});
                    }
                }
            }
        }
        void Steam(FVector Base,double Size,double Phase)
        {
            for(int32 I=0;I<3;++I)
            {
                const double A=I*1.92+Phase;
                const FVector Half=FVector(FMath::Cos(A),FMath::Sin(A),0.)*Size;
                const FVector Normal=FVector::CrossProduct(FVector::UpVector,Half).GetSafeNormal();
                const auto V=Base+Half*.28;
                const auto Z=FVector(.13,0.,3.85-.31*I)*Size;
                const int32 B=Points.Num();
                Points.Append({V-Half*.53,V+Half*.53,V+Z+Half,V+Z-Half});
                for(int32 J=0;J<4;++J)Normals.Add(Normal);
                const double U=I+Phase;
                Tex.Append({{U+.001,0.},{U+.999,0.},{U+.999,1.},{U+.001,1.}});
                Order.Append({B,B+1,B+2,B,B+2,B+3});
            }
        }
        void Write(UProceduralMeshComponent* Piece)const
        {
            auto* Last=Piece->GetProcMeshSection(0);
            const TArray<FLinearColor> Colors;
            const TArray<FProcMeshTangent> Tangents;
            if(Last && Last->ProcVertexBuffer.Num()==Points.Num())
                Piece->UpdateMeshSection_LinearColor(0,Points,Normals,Tex,Colors,Tangents);
            else
                Piece->CreateMeshSection_LinearColor(0,Points,Order,Normals,Tex,Colors,Tangents,false,false);
            if(!Piece->IsVisible())Piece->SetVisibility(true);
        }
    };
}

FVector FRiverSupper::Mark(ECounter K)const
{
    return K==Inn?FVector(7104.,-1454.,124.8):K==Wheat?FVector(7327.,949.,124.8):FVector(8938.,1337.,124.8);
}
double FRiverSupper::Angle(ECounter K)const
{
    return K==Inn?-90.:K==Wheat?0.:90.;
}
FVector FRiverSupper::World(FVector Point)const
{
    return Desk[At].TransformPosition(Point);
}

bool FRiverSupper::Open(ARiverFair& Show)
{
    Host=&Show;
    bool Valid=true;
    TArray<USceneComponent*> Made;
    for(auto K:{Inn,Wheat,Medicine})
    {
        FVector P=Mark(K);
        P.Z=K==Inn?126.7:K==Wheat?119.7:141.5;
        Desk[K]=FTransform(FRotator(0.,Angle(K),0.),P);
    }
    auto Block=[&](ECounter K,const TCHAR* Name)->FBlock
    {
        auto* C=River::Item(&Show,Show.GetRootComponent(),Name);
        if(!C){Valid=false;return nullptr;}
        Made.Add(C);
        C->SetCastShadow(false);
        C->SetCullDistance(2760.f);
        C->SetWorldTransform(Desk[K]);
        return C;
    };
    auto Cloth=[&](const TCHAR* Material)
    {
        auto* C=River::Movable<UProceduralMeshComponent>(&Show,Show.GetRootComponent());
        Made.Add(C);
        C->SetVisibility(false);
        C->SetCastShadow(false);
        C->SetCullDistance(2760.f);
        if(auto* Surface=River::Asset<UMaterialInterface>(FString(TEXT("Surfaces/M_"))+Material))C->SetMaterial(0,Surface);
        else Valid=false;
        return C;
    };
    Block(Inn,TEXT("SoupTable"));
    Kettle=Block(Inn,TEXT("SoupEwer"));
    Broth=Block(Inn,TEXT("ClearSoup"));
    Stream=Cloth(TEXT("Ochre"));
    Heat=Cloth(TEXT("SoupHeat"));
    Block(Wheat,TEXT("FlourBoard"));
    for(int I:{0,1})
        for(int J:{0,1})Bowls[I][J]=Block(Wheat,I?TEXT("CutWide"):TEXT("CutFine"));
    Dough=Cloth(TEXT("Cloud"));
    Block(Medicine,TEXT("PeelStand"));
    Beam=Block(Medicine,TEXT("ScaleYoke"));
    Parcel=Block(Medicine,TEXT("PeelWrap"));
    for(auto& Part:Platters)Part=Block(Medicine,TEXT("ScaleTray"));
    for(auto& Part:Mass)Part=Block(Medicine,TEXT("ScalePoise"));
    for(auto& Part:Peels)Part=Block(Medicine,TEXT("PeelCurl"));
    if(!Valid)
    {
        for(auto* Piece:Made)Piece->DestroyComponent();
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing gate counter parts"));
        return false;
    }
    for(auto K:{Inn,Wheat,Medicine})Set(K);
    At=Away;
    return true;
}

FRiverSupper::ECounter FRiverSupper::Find(const ARiverRunner& P)const
{
    if(Active() || !P.GetCharacterMovement()->IsMovingOnGround())return Away;
    for(auto K:{Inn,Wheat,Medicine})
    {
        const auto Q=Desk[K].InverseTransformPosition(P.GetActorLocation());
        if(Q.X>12. || Q.X<-144. || FMath::Abs(Q.Y)>76. || FMath::Abs(Q.Z)>46.)continue;
        if(K==Inn && Q.Y<-7.5)continue;
        // The examination screen separates the entrance from the balance.
        if(K==Medicine && Q.X<-35.)continue;
        const auto Look=Desk[K].InverseTransformVector(P.GetControlRotation().Vector()).GetSafeNormal2D();
        const auto To=(FVector(57.,0.,0.)-Q).GetSafeNormal2D();
        if(FVector::DotProduct(Look,To)>.39)return K;
    }
    return Away;
}

void FRiverSupper::Set(ECounter K)
{
    At=K;
    Step=Approach;
    T=Stamp=Fill=Draw=Tilt=BeginDraw=BeginFill=Rate=Until=0.;
    LastSound=-10.;
    Load=FoldCount=Delta=Queued=0;
    Tap=EndAtRest=NewFind=WasServed=false;
    Feedback.Reset();
    Broad=true;
    if(K==Medicine)
    {
        Need=3;
        // Two even stacks are left on the scale between visits.
        Load=Need;
    }
    if(K==Inn)Stream->SetWorldTransform(Desk[K]);
    if(K==Wheat)Dough->SetWorldTransform(Desk[K]);
    Heat->SetVisibility(false);
    Animate();
}
void FRiverSupper::Begin(ARiverRunner& P)
{
    const ECounter K=Find(P);
    if(K==Away)return;
    Set(K);
    if(K==Medicine)
    {
        Need=2+((1+Finished[Medicine]*3)%4);
        Load=0;
        Tilt=.056*Need;
        Weigh();
    }
    Heat->SetWorldTransform(Desk[K]);
    Host->Arrange(P,ELaneGame::Supper,Mark(K),float(Angle(K)),180.);
}

void FRiverSupper::Sound(ARiverRunner& P,FName Key,float Gain)
{
    if(P.Sound && Active())P.Sound->Theatre(Key,World({55.,0.,15.}),Gain);
}

void FRiverSupper::Say(const FString& Text,double Duration)
{
    Feedback=Text;
    Until=T+Duration;
}

bool FRiverSupper::Enough()const
{
    return Fill>=Lower && Fill<=Upper;
}
bool FRiverSupper::Balanced()const
{
    return Load==Need && FMath::Abs(Tilt)<.009 && FMath::Abs(Rate)<.11;
}
void FRiverSupper::Press(ARiverRunner& P)
{
    if(!Active() || Host->bQuitting || Tap || T<.05)return;
    if(Step!=Ready && Step!=Approach)
    {
        if(Step==Shift)Say(TEXT("先等秤盘停稳"),.87);
        return;
    }
    Tap=true;
    Feedback.Reset();
    if(Step==Approach)return;
    if(At==Inn)
    {
        BeginFill=Fill;
        Next(Tipping);
        Sound(P,TEXT("Handle"),.126f);
    }
    else if(At==Wheat)
    {
        BeginDraw=Draw;
        Next(Pulling);
        Sound(P,TEXT("Burnish"),.18f);
    }
    else
    {
        if(!Balanced())
        {
            ++Unlevel;
            Say(Load<Need?TEXT("右盘轻了，再添一片"):Load>Need?TEXT("右盘重了，取下一片"):TEXT("等指针稳在红线上"),1.4);
            return;
        }
        Next(Wrapping);
        Sound(P,TEXT("PaperPull"),.41f);
    }
}

void FRiverSupper::Release(ARiverRunner& P)
{
    Tap=false;
    if(!Active() || Host->bQuitting)return;
    if(Step==Tipping)
    {
        StopRoll=Roll();
        StopLift=Lift();
        Next(Righting);
        if(Fill<Lower)Say(TEXT("还浅，接着倒就行"));
        else if(Fill>Upper)Say(TEXT("汤太满了，留一指宽才端得稳"),2.59);
    }
    else if(Step==Pulling)
    {
        BeginDraw=Draw;
        Next(Fold);
        if(BeginDraw<.927)
        {
            ++Short;
            Say(TEXT("还没拉开，按住空格再试"),2.1);
        }
        else
        {
            ++FoldCount;
            Sound(P,TEXT("Husk"),.38f);
        }
    }
}

void FRiverSupper::Choose(ARiverRunner& P,int32 Direction)
{
    if(!Active() || !Direction || Host->bQuitting || Step==Served || Step==Wrapping)return;
    if(At==Wheat)
    {
        if((Step==Ready || Step==Approach) && !FoldCount)
        {
            const bool Wide=Direction<0;
            if(Broad!=Wide)Sound(P,TEXT("Handle"),.11f);
            Broad=Wide;
            Feedback.Reset();
        }
        else Say(TEXT("这一绺已开了头，先把它拉完"),1.29);
    }
    if(At!=Medicine)return;
    const int32 Sign=Direction<0?1:-1;
    if(Step==Shift || Step==Approach)
    {
        // Buffer at most one action. A reversal cancels the queued move.
        Queued=Queued==-Sign?0:Sign;
        return;
    }
    if(Step==Ready)Change(P,Sign);
}

void FRiverSupper::Change(ARiverRunner& P,int32 Sign)
{
    if(Load+Sign<0){Say(TEXT("右盘已经空了，按 ↑ 添一片"));return;}
    if(Load+Sign>Capacity){Say(TEXT("秤盘满了，按 ↓ 减一片"));return;}
    Delta=Sign;
    Feedback.Reset();
    Next(Shift);
    Sound(P,TEXT("PaperPull"),.115f);
}

void FRiverSupper::Serve(ARiverRunner& P)
{
    Next(Served);
    Feedback.Reset();
    ++Finished[At];
    WasServed=true;
    const FString Key=At==Inn?TEXT("SeamBowl"):At==Wheat?TEXT("FoldGauge"):TEXT("PeelWeight");
    if(P.Eaves && P.Eaves->Journal.bReady && P.Eaves->Journal.Reward(*P.Eaves,Key))
    {
        P.Eaves->Journal.Persist();
        NewFind=true;
        ++Awards;
    }
    if(At==Inn)Sound(P,TEXT("Cup"),.48f);
    if(At==Medicine)Sound(P,TEXT("Handle"),.245f);
    P.MoveDuration=P.MoveTime+3.84f;
}

void FRiverSupper::Leave(ARiverRunner& P)
{
    if(!Active() || Host->bQuitting)return;
    if(Step!=Served)
    {
        StopRoll=Roll();StopLift=Lift();
        BeginDraw=At==Medicine && Step==Shift?Since():Draw;
        Next(Stop);
        ++Quits;
    }
    Host->bQuitting=true;
    Host->EndClock=P.MoveTime;
    P.MoveDuration=P.MoveTime+.697f;
}

void FRiverSupper::Close(ARiverRunner& P,bool Failed)
{
    if(!Active())return;
    if(WasServed && !Failed)
    {
        if(P.Eaves && River::Penny::Next(P.Eaves->Journal.Satchel)==River::Penny::Landing)
            P.SetNote(TEXT("三件东西上的钱都缺了三道口。去双汊埠问问胡二伯。"),5.75f);
        else if(NewFind)
            P.SetNote(At==Inn?TEXT("收下「锔钉汤碗」　按 B 翻看碗底的故事"):At==Wheat?
                TEXT("收下「双齿面筹」　按 B 翻看面筹上的账"):TEXT("收下「陈皮小砝码」　按 B 翻看药铺的旧事"),4.35f);
    }
    Set(At);
    At=Away;
}

void FRiverSupper::Advance(ARiverRunner& P,float Dt)
{
    using namespace GateCounters;
    if(!Active())return;
    T=P.MoveTime-Host->Opening;
    if(T<0. && Step!=Stop)return;
    const double D=Since();
    if(Step==Approach && D>=Pause)
    {
        Next(Ready);
        if(Queued)
        {
            const int32 ChangeBy=Queued;Queued=0;Change(P,ChangeBy);
        }
        if(Tap){Tap=false;Press(P);}
    }
    else if(Step==Tipping)
    {
        const double Flow=FMath::Max(0.,D-RiseTime);
        Fill=One(BeginFill+.395*Flow);
        if(Flow>.001 && T-LastSound>.63)
        {
            Sound(P,TEXT("Droplet"),.34f);
            LastSound=T;
        }
        if(Fill>=1.)Release(P);
    }
    else if(Step==Righting && D>=FallTime)
    {
        if(Enough())Serve(P);
        else if(Fill>Upper)
        {
            ++Spills;
            BeginFill=Fill;
            Next(Reset);
            Sound(P,TEXT("Droplet"),.49f);
        }
        else Next(Ready);
    }
    else if(Step==Reset)
    {
        Fill=BeginFill*(1.-Ease(.12,.72,D));
        if(D>.77)Next(Ready);
    }
    else if(Step==Pulling)
    {
        const double Length=Broad?1.33:1.08;
        Draw=Ease(0.,Length,D);
        if(D>Length+.55)Release(P);
    }
    else if(Step==Fold)
    {
        Draw=BeginDraw*(1.-Ease(0.,.646,D));
        if(D>.675)
        {
            if(FoldCount>=(Broad?1:3))Serve(P);
            else
            {
                if(BeginDraw>=.927)Say(FoldCount==1?TEXT("对折再拉，还差两回"):TEXT("最后一次，别松手"),1.86);
                Next(Ready);
            }
        }
    }
    else if(Step==Shift && D>=Transfer)
    {
        Load+=Delta;
        ++Motions;
        Rate-=Delta*.27;
        Delta=0;
        Next(Ready);
        Sound(P,TEXT("Husk"),.309f);
        if(Queued)
        {
            const int32 ChangeBy=Queued;Queued=0;
            Change(P,ChangeBy);
        }
    }
    else if(Step==Wrapping && D>=1.15)Serve(P);
    else if(Step==Stop)Draw=BeginDraw*(1.-Ease(0.,.419,D));
    if(At==Medicine)
    {
        // Unit mass, damped rotational spring. A substep is cheaper than a
        // discontinuity in the needle if the last shader arrives late.
        const double Level=(Need-Load)*.056;
        for(double R=FMath::Min(.125,double(Dt));R>1.e-7;R-=1./160.)
        {
            const double H=FMath::Min(R,1./160.);
            Rate+=H*(165.*(Level-Tilt)-15.9*Rate);
            Tilt+=Rate*H;
        }
        if(Balanced() && !EndAtRest && Step==Ready)
        {
            Sound(P,TEXT("Handle"),.31f);
            EndAtRest=true;
            Feedback.Reset();
        }
        if(!Balanced())EndAtRest=false;
    }
    Animate();
}

double FRiverSupper::Roll()const
{
    using namespace GateCounters;
    if(Step==Tipping)return Ease(.117,RiseTime,Since());
    if(Step==Stop || Step==Righting)return StopRoll*(1.-Ease(0.,.36,Since()));
    return 0.;
}

double FRiverSupper::Lift()const
{
    using namespace GateCounters;
    if(Step==Tipping)return Ease(0.,.348,Since());
    if(Step==Stop || Step==Righting)return StopLift*(1.-Ease(.094,FallTime,Since()));
    return 0.;
}

FTransform FRiverSupper::Jug()const
{
    using namespace GateCounters;
    const FQuat Turn(FVector::ForwardVector,Roll()*1.049);
    const FVector Hand=Rest+GateCounters::Grip+FVector(1.48,-6.34,18.2)*Lift();
    return FTransform(Turn,Hand-Turn.RotateVector(GateCounters::Grip));
}

void FRiverSupper::Pour()
{
    using namespace GateCounters;
    const FTransform J=Jug();
    Kettle->SetWorldTransform(J*Desk[Inn]);
    const double Height=2.03+5.98*Fill;
    // Inner meridian of the bowl, just clear of the porcelain. Raising a
    // full-size disc even a centimetre too soon makes soup show outside.
    const double Radius=Height<2.4?FMath::Lerp(4.4,5.8,(Height-1.9)/.5):
        Height<3.9?FMath::Lerp(5.8,7.6,(Height-2.4)/1.5):
        Height<6.8?FMath::Lerp(7.6,9.3,(Height-3.9)/2.9):FMath::Lerp(9.3,9.8,(Height-6.8)/1.6);
    const double Scale=(Radius-.11)/9.3;
    const FVector Surface=Cup+FVector(0,0,Height);
    if(Fill>.006)Put(Broth,Desk[Inn],Surface,FQuat::Identity,{Scale,Scale,.31});
    else Broth->SetVisibility(false);

    const bool Running=Step==Tipping && Since()>RiseTime-.14;
    const bool Falling=Step==Righting && Since()<.142 && StopRoll>.93;
    if(Running || Falling)
    {
        const auto Start=J.TransformPosition(Lip);
        const double Begin=Falling?One(Since()/.142):0.;
        const double End=Falling?1.:One((Since()-RiseTime+.14)/.14);
        if(End-Begin>.016)
        {
            Strip S;
            TArray<FVector> Line;
            for(int32 I=0;I<=11;++I)
            {
                const double R=FMath::Lerp(Begin,End,I/11.);
                // A ballistic arc, with the last drop continuing to fall as
                // the ewer rights. The garnish rides the rising surface.
                const auto Q=FMath::Lerp(Start,Surface,R);
                Line.Add({Q.X+.14*FMath::Sin(T*24.+R*7.)*R,Q.Y,FMath::Lerp(Start.Z,Surface.Z,.34*R+.66*R*R)});
            }
            const double R=.38+.052*FMath::Sin(T*27.);
            S.Tube(Line,FVector::ForwardVector,R,R);
            S.Write(Stream);
            return;
        }
    }
    Stream->SetVisibility(false);
}

FVector FRiverSupper::DoughEnd(int32 Side)const
{
    using namespace GateCounters;
    const double Height=Step==Fold?9.4*FMath::Sin(UE_PI*Ease(0.,.646,Since())):0.;
    const double Out=Step==Served?Ease(0.,.581,Since()):0.;
    // Leave the dough on the board until the hand closes. Bring both
    // ends back to the floured strip when the cook lets go.
    const double Grasp=Step==Approach?Ease(.172,.451,T):Step==Stop?1.-Ease(.093,.445,Since()):1.;
    return FVector(43.1-1.52*Draw+2.1*Out+2.5*(1.-Grasp),(Side?1.:-1.)*(12.6+29.7*Draw+9.*Out),
                   4.52+9.08*Grasp+8.1*Draw+Height-3.*Out);
}
void FRiverSupper::Stretch()
{
    using namespace GateCounters;
    const bool ReadyToEat=Step==Served;
    for(int32 K:{0,1})
        for(int32 I:{0,1})
        {
            const FVector AtBowl(91.9,I?15.4:-15.4,0.);
            if(ReadyToEat && K==(Broad?1:0))
                Put(Bowls[K][I],Desk[Wheat],AtBowl,FQuat(FVector::UpVector,I?2.16:.17));
            else Bowls[K][I]->SetVisibility(false);
        }
    if(ReadyToEat){Dough->SetVisibility(false);return;}
    Strip S;
    const auto Left=DoughEnd(0),Right=DoughEnd(1);
    const double Still=Step==Approach?Ease(.17,.55,T):Step==Stop?1.-Ease(0.,.45,Since()):1.;
    const double LiftOff=Step==Fold?6.82*FMath::Sin(UE_PI*Ease(.07,.646,Since())):0.;
    const int32 Count=Broad?2:(2<<FMath::Min(FoldCount,2));
    for(int32 I=0;I<Count;++I)
    {
        TArray<FVector> Strand;
        const double Spread=(I-(Count-1)*.5);
        const double Area=Broad?1.34:.68/FMath::Sqrt(double(Count/2));
        for(int32 J=0;J<=36;++J)
        {
            const double R=J/36.,Sag=4.*R*(1.-R);
            const double Bowing=1.-.38*Draw;
            auto Q=FMath::Lerp(Left,Right,R);
            // Slack moves away from the wrists. The centre briefly clears
            // the work board when the cook flips the fold back towards them.
            Q.X+=Sag*(12.6*Bowing+LiftOff+.6*FMath::Sin(17.*R+T*7.31*Still+I));
            Q.X+=Spread*Area*(.693+Sag*2.32);
            Q.Z-=Sag*(8.82+3.3*Draw-LiftOff*.64+.52*FMath::Sin(T*8.16+I));
            Q.Z=FMath::Max(4.43,Q.Z);
            Strand.Add(Q);
        }
        const double Thin=FMath::Sqrt(1.+1.32*Draw);
        S.Tube(Strand,FVector::ForwardVector,Area/Thin,(Broad?.392:Area*.87)/Thin);
    }
    S.Write(Dough);
}

FVector FRiverSupper::Tray(int32 Side)const
{
    return GateCounters::Pivot+FQuat(FVector::ForwardVector,Tilt).RotateVector({0.,Side?22.4:-22.4,0.});
}
FVector FRiverSupper::Peg(int32 Index,bool Spice)const
{
    const double A=Index*2.4+.02;
    const double R=Index?4.97:0.;
    return Tray(Spice?1:0)+FVector(R*FMath::Cos(A),R*FMath::Sin(A),-24.5+
            (Spice?1.76+Index*.17:(Index?1.32:.8)));
}
FVector FRiverSupper::Travelling()const
{
    using namespace GateCounters;
    const int32 I=Delta>0?Load:Load-1;
    const FVector End=Peg(FMath::Clamp(I,0,Capacity-1),true);
    const double When=Step==Stop?BeginDraw*(1.-Ease(0.,.475,Since())):Since();
    const double S=Ease(.11,Transfer-.175,When);
    const double R=Delta>0?S:1.-S;
    // Bring the peel around the front string, not through its plane.
    const FVector Front(55.9,24.,End.Z+2.5);
    return FMath::Lerp(Plate,Front,Ease(0.,.63,R))+
        (End-Front)*Ease(.51,1.,R)+FVector(0,0,5.35*FMath::Sin(UE_PI*R));
}

void FRiverSupper::Weigh()
{
    using namespace GateCounters;
    const auto& Basis=Desk[Medicine];
    const bool Packet=Step==Wrapping || Step==Served;
    const double FoldPaper=Step==Served?1.:Step==Wrapping?Ease(.046,1.,Since()):0.;
    Put(Beam,Basis,Pivot,FQuat(FVector::ForwardVector,Tilt));
    for(int32 I:{0,1})Put(Platters[I],Basis,Tray(I));
    for(int I=0;I<Capacity;++I)
    {
        if(I<Need)Put(Mass[I],Basis,Peg(I,false));
        else Mass[I]->SetVisibility(false);
        if((Step==Shift || (Step==Stop && Delta)) && I==(Delta>0?Load:Load-1))
            Put(Peels[I],Basis,Travelling(),FQuat(FVector::UpVector,I*1.12));
        else if(I<Load && FoldPaper<.86)
        {
            const double Move=Ease(.01,.8,FoldPaper);
            const FVector Target=Paper+FVector(I%2?2.:-2.,.91*(I-2.),.46+.46*I);
            Put(Peels[I],Basis,FMath::Lerp(Peg(I,true),Target,Move)+
                FVector(-6.,0.,6.)*FMath::Sin(UE_PI*Move),FQuat(FVector::UpVector,I*1.12));
        }
        else Peels[I]->SetVisibility(false);
    }
    if(Packet)Put(Parcel,Basis,Paper,FQuat::Identity,{1.,1.,.04+.96*Ease(.57,.92,FoldPaper)});
    else Parcel->SetVisibility(false);
}

void FRiverSupper::Warm()
{
    using namespace GateCounters;
    if(At==Inn && Fill>.029)
    {
        Heat->SetWorldLocation(World(Cup+FVector(0,0,2.03+5.98*Fill)));
        if(!Heat->IsVisible()){Strip S;S.Steam(FVector::ZeroVector,6.32,0.);S.Write(Heat);}
    }
    else if(At==Wheat && Step==Served)
    {
        if(Heat->IsVisible())return;
        Strip S;
        for(int I:{0,1})S.Steam({91.9,I?15.4:-15.4,9.},5.6,I*3.);
        S.Write(Heat);
    }
    else Heat->SetVisibility(false);
}

void FRiverSupper::Animate()
{
    if(At==Inn)Pour();
    if(At==Wheat)Stretch();
    if(At==Medicine)Weigh();
    Warm();
}

FVector FRiverSupper::Touch(int32 Hand)const
{
    using namespace GateCounters;
    if(At==Inn)
    {
        // Hold the repaired side of the rim, not the moving surface.
        if(!Hand)return Cup+FVector(-5.34,-8.,7.08);
        return Jug().TransformPosition(GateCounters::Grip);
    }
    if(At==Wheat)return DoughEnd(Hand);
    const FVector Wait=Hand?FVector(48.2,39.6,8.28):FVector(49.,-18.6,4.82);
    if(Hand && (Step==Shift || (Step==Stop && Delta)))
    {
        using namespace GateCounters;
        const double When=Step==Stop?BeginDraw*(1.-Ease(0.,.475,Since())):Since();
        const double R=Delta>0?When:Transfer-When;
        const double Catch=Ease(0.,.11,R)*(1.-Ease(Transfer-.175,Transfer,R));
        const double Over=Ease(.10,Transfer-.17,R);
        const auto Tip=Travelling()+FVector(-3.01,-.76+.73*Over,1.02+.78*Over);
        return FMath::Lerp(Wait,Tip,Catch)+FVector(-2.9*Over,0.,2.46)*FMath::Sin(UE_PI*Catch);
    }
    if(Step==Wrapping || Step==Served)
    {
        const double S=Step==Served?1.:Ease(0.,1.02,Since());
        if(!Hand)return FMath::Lerp(Wait,Paper+FVector(-3.2,-5.7,3.35),Ease(0.,.66,S));
        const auto Near=Peg(0,true)+FVector(-5.7,0.,2.3);
        const auto Folded=Paper+FVector(-1.,4.65,4.6);
        return FMath::Lerp(Wait,Near,Ease(0.,.29,S))+
            (Folded-Near)*Ease(.29,.85,S)+FVector(0.,0.,3.5*FMath::Sin(UE_PI*S));
    }
    return Wait;
}

void FRiverSupper::Pose(ARiverRunner& P,URiverMotion& M,float Dt)const
{
    if(!Active())return;
    M.Pose("Rest",Dt,.743f,.225f);
    const double Life=FMath::Min(T,double(P.MoveDuration-P.MoveTime));
    double Weight=GateCounters::Ease(.0,.46,Life);
    if(Step==Served)Weight*=1.-GateCounters::Ease(At==Wheat?.01:.31,1.1,Since());
    const auto Body=P.GetMesh()->GetComponentTransform();
    for(int32 I:{0,1})
    {
        const auto Pin=Body.InverseTransformPosition(World(Touch(I)));
        if(At==Inn && I)
        {
            // The loop rests under a closed thumb. Apply its roll in the
            // component frame rather than in world space at a rotated counter.
            const FVector Pad(-7.24,-.53,-1.50);
            const FQuat Neutral=FRotationMatrix::MakeFromYZ(FVector::UpVector,FVector(-1.,-.135,0.)).ToQuat();
            const FQuat Axis=Body.GetRotation().Inverse()*Desk[Inn].GetRotation();
            const FQuat Q=(Axis*Jug().GetRotation()*Axis.Inverse()*Neutral).GetNormalized();
            M.Hands[I].Lead(Pin-Q.RotateVector(Pad),{-.84,-.62,-.91},Q,float(Weight),true,Pad);
        }
        else if(At==Inn)
        {
            M.Hands[I].Cradle(I,Pin,FRiverContact::BowlPad(I),float(Weight),-.37,.28,.105);
        }
        else if(At==Wheat)
        {
            M.Hands[I].Cradle(I,Pin,FRiverContact::PinchPad(I),float(Weight),-.35+.14*Draw,.14,.16);
        }
        else
        {
            M.Hands[I].Cradle(I,Pin,FRiverContact::PinchPad(I),float(Weight),-.52,.14,-.26);
        }
    }
    M.Hands[1].LeanIn=float(Weight*(At==Inn?.86:At==Wheat?1.046+.09*Draw:1.203));
    M.Look(World(At==Inn?GateCounters::Cup:At==Wheat?FVector(57.,0.,9.):GateCounters::Pivot),float(.596*Weight),Dt);
}
FRiverSpring::Fingers FRiverSupper::Grip(const URiverMotion& M)const
{
    FRiverSpring::Fingers F;
    const float L=M.Hands[0].Weight,R=M.Hands[1].Weight;
    if(At==Inn)F.Right=R;
    else
    {
        F.Thread=L;
        F.Arrow=R;
    }
    return F;
}

void FRiverSupper::Frame(const ARiverRunner& P,FMinimalViewInfo& Out)const
{
    // A full height screen divides the consulting room. When the free
    // boom gets pinned between screen and hood, look down the aisle from
    // outside the right shoulder. The input direction stays untouched.
    if(At==Medicine || !Active())
    {
        const auto& Table=Desk[Medicine];
        const FVector Here=P.GetActorLocation();
        const auto Q=Table.InverseTransformPosition(Here);
        if(Q.X>=-60. && Q.X<22. && FMath::Abs(Q.Y)<148. && FMath::Abs(Q.Z)<42.)
        {
            const double Room=FVector::Dist2D(Here,Out.Location);
            const double Blend=(1.-GateCounters::Ease(71.,154.,Room))*
                (1.-GateCounters::Ease(102.,148.,FMath::Abs(Q.Y)))*
                GateCounters::Ease(-60.,-33.,Q.X);
            if(Blend>.001)
            {
                const FVector View=Table.InverseTransformVector(Out.Rotation.Vector());
                const FVector Shoulder=Table.TransformPosition({-33.,Q.Y+92.,93.});
                const FVector Focus=Here+Table.TransformVector(View*83.+FVector(0.,0.,47.));
                Out.Location=FMath::Lerp(Out.Location,Shoulder,Blend);
                Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Focus-Shoulder).Rotation().Quaternion(),Blend).Rotator();
            }
        }
    }
    if(!Active())return;
    // Keep the camera on the entry side of the removable place setting.
    const double Detail=Step==Served?GateCounters::Ease(.0,1.9,Since()):0.;
    FVector Eye,Point;
    float Field=54.f;
    if(At==Inn)
    {
        Eye={26.,-79.,80.};Point={49.,-6.,13.};
        Field=float(49.-3.*Detail);
    }
    else if(At==Wheat)
    {
        Eye={54.+9.*Detail,-2.,151.-3.*Detail};Point={56.+33.*Detail,-1.95+.91*Detail,9.};
        Field=float(54.-12.*Detail);
    }
    else
    {
        Eye={14.,69.,105.};Point={55.,14.,11.};
        Field=62.f;
    }
    Host->Cut(P,Out,World(Eye),World(Point),Field,1.21f,.9f);
}

FString FRiverSupper::Prompt(const ARiverRunner& P)const
{
    if(!Active())
    {
        const auto K=Find(P);
        if(K==Inn)return TEXT("E　给早行客盛汤");
        if(K==Wheat)return TEXT("E　试试拉面");
        if(K==Medicine)return TEXT("E　替掌柜称陈皮");
        return {};
    }
    if(Host->bQuitting)return {};
    if(Step==Served)
    {
        if(At==Inn)return TEXT("刚好留出一指宽，端着赶路也不烫手。");
        if(At==Wheat)return Broad?TEXT("一绺宽面，正好分两碗。"):TEXT("细面拉好了。两只碗，一只大勺分着浇。");
        return TEXT("这一包就放在柜上，给明早赶船的人。");
    }
    if(Step==Wrapping)return TEXT("收起秤盘，将陈皮包好");
    if(!Feedback.IsEmpty() && T<Until)return Feedback+TEXT("　　 E　离开");
    if(At==Inn)
    {
        if(Step==Righting || Step==Reset)return TEXT("放稳汤壶　　 E　离开");
        return TEXT("按住空格倒汤，进入金线之间松手　　 E　离开");
    }
    if(At==Wheat)
    {
        if(Step==Fold)return TEXT("对折收面　　 E　离开");
        if(Step==Pulling)return Draw<.927?TEXT("按住空格，双手向外拉　　 E　离开"):TEXT("松开空格，对折　　 E　离开");
        if(FoldCount>0)return TEXT("再按住空格，拉开后松手　　 E　离开");
        return TEXT("↑　宽面　 ↓　细面　　按住空格拉开　　 E　离开");
    }
    if(Balanced() && Step==Ready)return TEXT("两边一样重了。按空格包好陈皮　　 E　离开");
    return TEXT("↑　加一片　 ↓　减一片　　秤平后按空格　　 E　离开");
}
