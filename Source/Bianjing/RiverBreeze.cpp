#include "RiverBreeze.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

namespace PalmPlay
{
    struct FPart
    {
        const TCHAR *Call,*Reply,*Name,*Action,*Base,*Turn,*Tip;
        FVector Pin,Knot;
    };
    const FPart Score[]={
        {TEXT("FoldedWind"),TEXT("SilkSleeve"),TEXT("纸风车"),TEXT("吹动风车"),
            TEXT("BreezeSpindle"),TEXT("BreezePetals"),nullptr,{.317,0.,12.16},{0.,0.,0.}},
        {TEXT("LittleMast"),TEXT("YoungHelm"),TEXT("小帆船"),TEXT("鼓起船帆"),
            TEXT("BreezeRipples"),TEXT("BreezeHull"),TEXT("BreezeSail"),{0.,0.,5.421},{.17,-1.57,1.25}},
        {TEXT("GrassPage"),TEXT("SpringMark"),TEXT("藏草书"),TEXT("吹开书页"),
            TEXT("BreezeFolio"),TEXT("BreezeLeaf"),TEXT("BreezeGrass"),{.855,0.,0.},{.569,-1.217,.512}},
        {TEXT("SilkWhisker"),TEXT("ApricotEyes"),TEXT("绦结狮儿"),TEXT("吹吹狮须"),
            TEXT("BreezeLion"),TEXT("BreezeChin"),TEXT("BreezeTassel"),{1.763,0.,4.025},{2.109,0.,-1.832}}
    };
    static_assert(UE_ARRAY_COUNT(Score)==FRiverWish::Count);
    constexpr double Knock=1.81;
    double Ease(double A,double B,double T){return FMath::SmoothStep(A,B,T);}
    double Blink(double T,double At){return FMath::Exp(-FMath::Square((T-At)/.122));}
    FVector Axis(const FResident& N){return FRotator(0.,N.Yaw,0.).Vector();}
    void Flash(UStaticMeshComponent* Eye,double Scale)
    {
        Eye->SetHiddenInGame(Scale<.181);
        Eye->SetRelativeScale3D(FVector(1.,FMath::Sign(Eye->GetRelativeScale3D().Y),Scale));
    }
}

const TCHAR* FRiverBreeze::Action(int32 I){return PalmPlay::Score[I].Action;}
const TCHAR* FRiverBreeze::Word(int32 I){return PalmPlay::Score[I].Name;}

void FRiverBreeze::Open(ARiverCrowd& C)
{
    for(int32 I=0;I<FRiverWish::Count;++I)
    {
        auto& Toy=Toys[I];
        const auto& Plan=PalmPlay::Score[I];
        Toy.Young=C.Locals.IndexOfByPredicate([I](const FResident& Y){return Y.Serial==Child(I);});
        if(Toy.Young==INDEX_NONE)continue;
        const auto& N=C.Locals[Toy.Young];
        Toy.Older=N.Pair;
        if(!N.Body || !N.Motion || N.Link.Span<1. || !C.Locals.IsValidIndex(Toy.Older) ||
           C.Locals[Toy.Older].Serial!=N.Serial-1 || !C.Replies.Contains(Plan.Call) ||
           !C.Replies.Contains(Plan.Reply) || C.ReplyOwner.FindRef(Plan.Call)!=N.Key ||
           C.ReplyOwner.FindRef(Plan.Reply)!=C.Locals[Toy.Older].Key)continue;
        const auto& Ref=N.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FName Hand(TEXT("hand_r"));
        const int32 Bone=Ref.FindBoneIndex(Hand);
        if(Bone<0)continue;
        const auto& Fit=N.Link.Offer;
        const FQuat InPalm=(Fit.Palm*Ref.GetBoneAbsoluteTransform(Bone).GetRotation()).Inverse();
        auto Piece=[&C](USceneComponent* Parent,const TCHAR* Name,const FVector& P,FName Socket=NAME_None)
        {
            UStaticMeshComponent* Item=Parent?River::Item(&C,Parent,Name,Socket):nullptr;
            if(Item)
            {
                Item->SetLightingChannels(true,false,true);
                Item->SetRelativeLocation(P);
                Item->SetCastShadow(false);
                Item->SetHiddenInGame(true);
            }
            return Item;
        };
        Toy.Shell=Piece(N.Body,TEXT("PalmShell"),InPalm.RotateVector(Fit.Offset),Hand);
        if(!Toy.Shell)continue;
        Toy.Shell->SetRelativeRotation(InPalm*FRotator(0.,90.,0.).Quaternion());
        Toy.Base=Piece(Toy.Shell,Plan.Base,FVector(0.,0.,I==3?3.07:I==2?5.:0.));
        if(!Toy.Base)continue;
        if(I==2)Toy.Base->SetRelativeRotation(FRotator(7.,0.,0.));
        Toy.Turn=Piece(I==0?Toy.Shell:Toy.Base,Plan.Turn,Plan.Pin);
        if(!Toy.Turn)continue;
        if(Plan.Tip)
        {
            Toy.Tip=Piece(I==2?Toy.Base:Toy.Turn,Plan.Tip,Plan.Knot);
            if(!Toy.Tip)continue;
        }
        if(I==3)
        {
            Toy.Eye[0]=Piece(Toy.Base,TEXT("BreezeEye"),FVector(5.118,2.472,7.934));
            Toy.Eye[1]=Piece(Toy.Base,TEXT("BreezeEye"),FVector(5.118,-2.472,7.934));
            if(!Toy.Eye[0] || !Toy.Eye[1])continue;
            Toy.Eye[1]->SetRelativeScale3D(FVector(1.,-1.,1.));
        }
        Toy.bReady=true;
        ++Ready;
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN palm plays %d"),Ready);
}

bool FRiverBreeze::With(int32 I) const
{
    return Active() && (Toys[Kind].Young==I || Toys[Kind].Older==I);
}
int32 FRiverBreeze::Nearby(const ARiverCrowd& C,const ARiverRunner& P) const
{
    if(Active() || !P.Traverse || P.Mode!=ERunnerMove::Free || P.bTitle || P.bMap || P.bHelp || P.bFraming ||
       !P.GetCharacterMovement()->IsMovingOnGround())return INDEX_NONE;
    const auto& Book=P.Traverse->Wish;
    const bool Pointed=P.Bookmark==FRiverWish::Chart && Book.HasRead(Book.Follow);
    for(int32 I=0;I<FRiverWish::Count;++I)
    {
        const auto& Toy=Toys[I];
        if(!Toy.bReady || !Book.HasRead(I))continue;
        // Once the visit is entered in the book, keep ordinary lines
        // available. Asking for the child from the leaf replays the toy.
        if(Pointed?I!=Book.Follow:
           (Book.HasEcho(I) || (C.Nearby!=Toy.Young && C.Nearby!=Toy.Older)))continue;
        const FVector At=P.GetActorLocation();
        const auto& A=C.Locals[Toy.Young];
        const auto& B=C.Locals[Toy.Older];
        if(FVector::DistSquared2D(A.Ground,B.Ground)>202.*202. ||
           FVector::DistSquared2D(At,A.Ground)>219.*219. || FVector::DistSquared2D(At,B.Ground)>366.*366. ||
           FMath::Abs(At.Z-92.-A.Ground.Z)>71.)continue;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(PalmVisit),false,&P);
        Params.AddIgnoredActor(&C);
        if(!C.GetWorld()->LineTraceTestByChannel(At+FVector(0.,0.,42.),A.EyesWorld(),ECC_Visibility,Params))return I;
    }
    return INDEX_NONE;
}
FString FRiverBreeze::Prompt(const ARiverCrowd& C,const ARiverRunner& P) const
{
    const int32 I=Nearby(C,P);
    if(I<0)
    {
        if(!P.Traverse || P.Bookmark!=FRiverWish::Chart || P.Mode!=ERunnerMove::Free || P.bMap || Active())return FString();
        const int32 K=P.Traverse->Wish.Follow;
        if(!P.Traverse->Wish.HasRead(K) || !Toys[K].bReady)return FString();
        const auto& A=C.Locals[Toys[K].Young];
        const auto& B=C.Locals[Toys[K].Older];
        const FVector Visitor=P.GetActorLocation();
        if(FMath::Abs(Visitor.Z-92.-A.Ground.Z)>71. || !C.Kin.Pairs.IsValidIndex(A.Link.Group) ||
           FMath::Min(FVector::DistSquared2D(Visitor,A.Ground),FVector::DistSquared2D(Visitor,B.Ground))>276.*276.)
            return FString();
        if(C.Kin.Pairs[A.Link.Group].bBlocked)
            return FString::Printf(TEXT("往旁边让一步，等%s过来。"),FRiverWish::Author(K));
        if(FVector::DistSquared2D(A.Ground,B.Ground)>202.*202.)
            return FString::Printf(TEXT("%s还没回来，在路旁等一等。"),FRiverWish::Author(K));
        return FString();
    }
    return FString::Printf(TEXT("E　看%s的%s"),FRiverWish::Author(I),Word(I));
}

double FRiverBreeze::PostRoom(const FVector& From,const FVector& Face)
{
    // Market uprights are part of an instanced prop. A physical trace
    // only finds the bench below them. Test the line to the eyes while
    // choosing the shot, rather than cutting the camera mid-speech.
    static const FVector Posts[]={
#include "RiverAwnings.inl"
    };
    const FVector Ray=Face-From;
    const double Scale=1./FMath::Max(.01,Ray.SizeSquared2D());
    double Best=512.;
    for(const auto& Post:Posts)
    {
        if(FVector::DistSquared2D(Face,Post)>1.6e6)continue;
        const double U=FMath::Clamp(((Post.X-From.X)*Ray.X+(Post.Y-From.Y)*Ray.Y)*Scale,0.,1.);
        const auto Nearest=From+Ray*U;
        if(Nearest.Z<Post.Z-20. || Nearest.Z>Post.Z+288.)continue;
        Best=FMath::Min(Best,FVector::Dist2D(Nearest,Post));
    }
    return Best;
}
double FRiverBreeze::ArcEase(double T)
{
    // A constant angular cruise with a short acceleration at either
    // end uses less peak angular velocity than a cubic half-turn.
    constexpr double Ramp=.19;
    if(T<Ramp)return .5*T*T/(Ramp*(1.-Ramp));
    if(T>1.-Ramp)return 1.-.5*(1.-T)*(1.-T)/(Ramp*(1.-Ramp));
    return (T-.5*Ramp)/(1.-Ramp);
}
static FVector AtArrival(const FRiverBreeze::FArrival& Path,FVector From,FVector To,double T)
{
    const auto& Pivot=Path.Pivot;
    const double Yaw=Path.Yaw,Push=Path.Push,Bend=Path.Bend,Power=Path.Power,Rise=Path.Rise;
    if(T<=0.)return From;
    if(T>=1.)return To;
    const FVector A=From-Pivot,B=To-Pivot;
    const double Bearing=A.Rotation().Yaw;
    const double Sweep=Yaw+FRotator::NormalizeAxis(B.Rotation().Yaw-Bearing-Yaw);
    const double Weight=4.*T*(1.-T);
    // Normalised skewed arch. Some approaches must clear a shop
    // counter early, others have to pass inside a post near the end.
    const double Bias=Power==1.?Weight:FMath::Pow(T*(1.+1./Power),Power)*(1.+Power)*(1.-T);
    const double Radius=FMath::Lerp(A.Size2D(),B.Size2D(),T)*(1.+Push*Bias);
    const FVector Axis=FRotator(0.,Bearing+Sweep*T+Bend*Weight,0.).Vector();
    return Pivot+Axis*Radius+FVector::UpVector*(FMath::Lerp(A.Z,B.Z,T)+Rise*Weight);
}
FVector FRiverBreeze::FArrival::View(FVector From,FVector To,double T) const
{
    if(T<=0.)return From;
    if(T>=1.)return To;
    // Spend time in proportion to both the track and the pan. The
    // early dive around a post can otherwise cover a metre in a frame.
    // Sample densely near the two ends of the skewed radial arch.
    constexpr int32 Count=56;
    FVector Path[Count+1];
    double Distance[Count+1]={};
    Path[0]=From;
    for(int32 I=1;I<=Count;++I)
    {
        const double U=.5-.5*FMath::Cos(UE_DOUBLE_PI*I/Count);
        Path[I]=AtArrival(*this,From,To,U);
        const FVector A=(Path[I]-Pivot).GetSafeNormal();
        const FVector B=(Path[I-1]-Pivot).GetSafeNormal();
        Distance[I]=Distance[I-1]+FMath::Sqrt(FVector::DistSquared(Path[I],Path[I-1])+
            310.*310.*FVector::DistSquared(A,B));
    }
    const double D=T*Distance[Count];
    for(int32 I=1;I<=Count;++I)
    {
        if(D<=Distance[I])
            return FMath::Lerp(Path[I-1],Path[I],(D-Distance[I-1])/FMath::Max(.0001,Distance[I]-Distance[I-1]));
    }
    return To;
}
void FRiverBreeze::PlanArrival(ARiverCrowd& C)
{
    Arrival={};
    if(!Active() || FParse::Param(FCommandLine::Get(),TEXT("StraightDolly")))return;
    const FVector From=C.RenderView,To=C.ListenFrom,Up=FVector::UpVector;
    const FVector Child=C.Locals[Toys[Kind].Young].EyesWorld();
    const FVector Adult=C.Locals[Toys[Kind].Older].EyesWorld();
    const FVector Mid=(Child+Adult)*.5-Up*8.;
    const FVector Shoulder=C.ListenBase+Up*50.,Hat=C.ListenBase+Up*70.;
    const double Yaw=FRotator::NormalizeAxis((To-Mid).Rotation().Yaw-(From-Mid).Rotation().Yaw);
    if(FVector::Dist2D(From,Mid)<112.)return;
    bool Need=FMath::Abs(Yaw)>89.;
    for(int32 J=1;!Need && J<23;++J)
    {
        const double T=J/23.;
        const auto Eye=FMath::Lerp(From,To,T)+C.ListenArch*(4.*T*(1.-T));
        if(PostRoom(Eye,Child)<26. || PostRoom(Eye,Adult)<26.)Need=true;
    }
    if(!Need)return;

    FCollisionQueryParams Q(SCENE_QUERY_STAT(ToyArc),false,&C);
    Q.AddIgnoredActor(UGameplayStatics::GetPlayerPawn(&C,0));
    const double Degrees=FMath::Abs(Yaw);
    const double Duration=FMath::Clamp(.94+.00319*Degrees,.95,1.52);
    double Best=1.e12;
    for(const double Power:{1.,2.42,.43,3.68})
    for(const double Push:{0.,-.25,-.39,-.475,-.55,-.616,-.689,.145})
    for(const double Bend:{0.,-9.,9.,-21.,21.,-32.,32.})
    {
        if(Push==0. && Power!=1.)continue;
        FArrival Route{Mid,Yaw,Bend,Push,0.,Power,Duration};
        double Cost=FMath::Square(Bend*.27)+105.*FMath::Square(Push);
        double Worst=.0;
        FVector Last=From;
        for(int32 J=1;J<24;++J)
        {
            const double T=ArcEase(J/24.);
            const auto Eye=AtArrival(Route,From,To,T);
            const double Step=FVector::Dist(Eye,Last)*24./Duration;
            Last=Eye;
            const double Dist=FMath::PointDistToSegment(Eye,C.ListenBase-Up*28.,Hat);
            double Loss=FMath::Square(FMath::Max(.0,93.-Dist))*.79+
                        FMath::Square(FMath::Max(.0,Step-886.)*.0075);
            for(const auto& Speaker:{Child,Adult})
            {
                const double Focus=FVector::Dist2D(Eye,Speaker);
                const double Near=FMath::Max(.0,114.-Focus);
                const double Timber=FMath::Max(.0,25.-PostRoom(Eye,Speaker));
                const double Head=FMath::Min(FMath::PointDistToSegment(Shoulder,Eye,Speaker),
                                              FMath::PointDistToSegment(Hat,Eye,Speaker));
                Loss+=Near*Near*.61+FMath::Square(FMath::Max(.0,54.-Head))*.19*FMath::SmoothStep(.0,.29,T)+
                      Timber*Timber*1.43*FMath::SmoothStep(.0,.18,T);
                Loss+=FMath::Square(FMath::Max(.0,Eye.Z-Speaker.Z-Focus*.51-9.))*.037;
            }
            Worst=FMath::Max(Worst,Loss);
            Cost+=Loss*.18;
            if(Cost+Worst>=Best)break;
            if((J%3)==0 && C.GetWorld()->SweepTestByChannel(C.ListenBase+Up*63.,Eye,FQuat::Identity,
                ECC_Camera,FCollisionShape::MakeSphere(11.),Q))Cost+=730.;
        }
        Cost+=Worst;
        if(Cost<Best){Best=Cost;Arrival=Route;}
    }
#if !UE_BUILD_SHIPPING
    UE_LOG(LogTemp,Display,TEXT("BIAN arrival %.1f %.3f %.2f %.1f %.2f %.2f"),
        Yaw,Arrival.Push,Arrival.Power,Arrival.Bend,Arrival.Time,Best);
#endif
}
bool FRiverBreeze::Begin(ARiverCrowd& C,ARiverRunner& P)
{
    const int32 I=Nearby(C,P);
    if(I<0)return false;
    Kind=I;
    Age=Mix=Dip=0.;
    Gust=End=-1.;
    bPressed=bSaid=bPaid=false;
    ++Calls;
    FToy& Toy=Toys[Kind];
    // Keep the regular two-speaker shot and voice rig, but hold the reply
    // until the visitor gives the signal. Never auto-complete a silent visit.
    P.GetCharacterMovement()->StopMovementImmediately();
    C.Call(Toy.Young,&P,true,PalmPlay::Score[Kind].Call);
    C.Listening=0.f;
    C.Conversant=INDEX_NONE;
    C.Listen(&P);
    const auto& N=C.Locals[Toy.Young];
    const FVector Face=N.EyesWorld();
    if(C.Conversant==INDEX_NONE)
    {
        // Leaning into the interaction from behind or off axis.
        C.ListenFrom=Face+PalmPlay::Axis(N)*238.+FVector(0.,0.,33.);
        C.ListenAt=FMath::Lerp(Face,C.Locals[Toy.Older].EyesWorld(),.47)-FVector(0.,0.,5.);
        C.ListenAside=FVector::CrossProduct(FVector::UpVector,PalmPlay::Axis(N));
        C.ListenBegan=C.Clock;
        C.ListenGaze=C.ListenThen=Face;
        C.ListenSwitch=0.f;
        C.ListenSpan=276.;
        C.Conversant=Toy.Young;
        ++C.Framed;
    }
    C.bKinView=C.bDuetView=true;
    C.ListenBase=P.GetActorLocation();
    C.StartLook=P.GetControlRotation();
    // When the child comes back from an errand the pair can still be
    // nearly two metres apart. Choose a two-shot before starting the
    // approach. Keep the visitor's hat out of both sightlines.
    const auto& Elder=C.Locals[Toy.Older];
    const FVector Other=Elder.EyesWorld();
    const double Apart=FVector::Dist2D(Face,Other);
    const FVector Initial=(C.ListenFrom-Face).GetSafeNormal2D();
    const FVector ForwardAxis=PalmPlay::Axis(N);
    const FVector AtPalm=ForwardAxis.RotateAngleAxis(-38.,FVector::UpVector);
    if(Apart>111. || FVector::DotProduct(Initial,ForwardAxis)<.13 ||
       FVector::DotProduct(Initial,AtPalm)<.35)
    {
        const auto Up=FVector::UpVector;
        const auto Mid=(Face+Other)*.5-Up*8.;
        const auto Start=C.ListenFrom;
        const auto To=(Start-Mid).GetSafeNormal2D();
        const auto Along=(Other-Face).GetSafeNormal2D();
        const auto Hat=C.ListenBase+Up*69.;
        const auto Shoulder=Hat-Up*28.;
        const double Span=FMath::Max(245.,Apart*1.25+95.);
        FCollisionQueryParams Params(SCENE_QUERY_STAT(PalmGather),false,&P);
        Params.AddIgnoredActor(&C);
        double Best=1.e9;
        for(double Yaw:{0.,14.,-14.,28.,-28.,42.,-42.,56.,-56.,75.,-75.,102.,-102.,127.,-127.,150.,-150.,167.,-167.,180.})
        for(double Depth:{.89,1.02,.775})
        {
            const FVector View=To.RotateAngleAxis(Yaw,Up);
            const FVector From=Mid+View*(FMath::Max(292.,Span)*Depth)+Up*24.;
            if(C.GetWorld()->SweepTestByChannel(Hat-Up*6.,From,FQuat::Identity,ECC_Camera,
                 FCollisionShape::MakeSphere(13.),Params))continue;
            double Cost=.14*FVector::Dist(From,Start)+131.*FMath::Abs(FVector::DotProduct(Along,View))+
                FMath::Max(.0,.9-Depth)*211.;
            for(const auto& EndPoint:{Face,Other})
            {
                if(C.GetWorld()->LineTraceTestByChannel(From,EndPoint,ECC_Camera,Params)){Cost=1.e10;break;}
                Cost+=FMath::Square(FMath::Max(.0,39.-PostRoom(From,EndPoint)))*2.;
                const auto Near=FMath::Min(FMath::PointDistToSegment(Hat,From,EndPoint),
                    FMath::PointDistToSegment(Shoulder,From,EndPoint));
                Cost+=FMath::Square(FMath::Max(0.,68.-Near))*1.4;
                for(const auto& B:C.Locals)
                {
                    if(!B.bLoaded || !B.Body || &B==&Elder || &B==&N ||
                       FVector::DistSquared2D(B.Ground,Mid)>FMath::Square(529.))continue;
                    const auto Head=B.EyesWorld();
                    const auto Range=FMath::Min(FMath::PointDistToSegment(Head,From,EndPoint),
                        FMath::PointDistToSegment(Head-Up*43.,From,EndPoint));
                    Cost+=FMath::Square(FMath::Max(.0,43.-Range))*.31;
                }
            }
            // On the way home the child can be facing back down the
            // street. A technically clear view from the visitor's side
            // then travels through the child on the way to the book.
            const auto Toward=(From-Face).GetSafeNormal2D();
            const auto Forward=PalmPlay::Axis(N);
            const auto NearAxis=Forward.RotateAngleAxis(-38.,Up);
            Cost+=355.*FMath::Max(.0,.54-FVector::DotProduct(Toward,NearAxis));
            Cost+=140.*FMath::Max(.0,.24-FVector::DotProduct(Forward,Toward));
            if(Cost<Best){Best=Cost;C.ListenFrom=From;}
        }
        C.ListenAt=Mid;
        C.ListenSpan=Apart>111.?Span:FMath::Max(C.ListenSpan,223.);
    }
    C.PlanDolly();
    PlanArrival(C);
    C.Answerer=INDEX_NONE;
    Target=N.Ground+PalmPlay::Axis(N)*21.+FVector(0.,0.,N.Link.Offer.Wrist.Z+12.);
    C.Prompt.Reset();
    UE_LOG(LogTemp,Display,TEXT("BIAN breeze %d %s %s"),Kind,*N.Key,*C.SpokenReply);
    return true;
}
bool FRiverBreeze::Press()
{
    if(!Active())return false;
    if(End<0. && Gust<0.)bPressed=true;
    return true;
}
void FRiverBreeze::Exit(ARiverCrowd& C)
{
    if(!Active() || End>=0.)return;
    if(!bPaid)++Departures;
    End=0.;
    C.Conversant=C.Answerer=INDEX_NONE;
    if(With(C.Current))
    {
        C.Locals[C.Current].SpeakLeft=0.f;
        C.Mien.Clear();
        if(C.Speech && C.Speech->IsPlaying())C.Speech->FadeOut(.17f,0.f);
        C.SpeechTime=0.f;
        C.Subtitle.Reset();
        C.Speaker.Reset();
    }
    C.Cooldown=3.73f;
}
void FRiverBreeze::Reset()
{
    if(Active())Toys[Kind].Shell->SetHiddenInGame(true,true);
    Kind=INDEX_NONE;
    Arrival={};
    Mix=Dip=0.;
    End=Gust=-1.;
    bPressed=bSaid=bPaid=false;
}
FVector FRiverBreeze::Stone() const
{
    return Active()?Toys[Kind].Shell->GetComponentLocation():FVector::ZeroVector;
}
void FRiverBreeze::Step(ARiverCrowd& C,ARiverRunner& P,float Dt)
{
    if(!Active())return;
    auto& Toy=Toys[Kind];
    const auto& Young=C.Locals[Toy.Young];
    const auto& Adult=C.Locals[Toy.Older];
    Age+=Dt;
    if(Gust>=0.)Gust+=Dt;
    const auto Turn=(P.GetControlRotation()-C.StartLook).GetNormalized();
    if(End<0. && (P.Mode!=ERunnerMove::Free || !With(C.Current) || P.bMap || P.bHelp || P.bTitle || P.bFraming ||
        FVector::DistSquared(P.GetActorLocation(),C.ListenBase)>30.*30. || FMath::Abs(Turn.Yaw)>15. ||
        FMath::Abs(Turn.Pitch)>13. || (!bPressed && Age>19.) || !P.Traverse))Exit(C);
    if(End>=0.)
    {
        End+=Dt;
        if(End>.73 && C.Listening<.002){Reset();return;}
    }
    else
    {
        C.Cooldown=FMath::Max(C.Cooldown,3.84f);
        if(bPressed && Gust<0. && Age>1.907)
        {
            Gust=0.;
            ++Blows;
            if(P.Sound)
            {
                // These events share the part's first moving frame. Their
                // batten strikes, bell pulses and page flicks are timed
                // against the hinge curves in Tools/breeze_sound.py.
                static const FName Sound[]={"PaperSpoke","SilkJunk","SpringLeaf","KnottedBells"};
                constexpr float Gain[]={.147f,.165f,.149f,.107f};
                P.Sound->Theatre("SilkPuff",Stone(),.173f);
                P.Sound->Theatre(Sound[Kind],Stone(),Gain[Kind]);
            }
            UE_LOG(LogTemp,Display,TEXT("BIAN puff %d at %.3f"),Kind,Age);
        }
        if(!bSaid && Gust>PalmPlay::Knock && C.SpeechTime<-.107f)
        {
            bSaid=true;
            C.LastPair=Young.Key+TEXT("/")+Adult.Key;
            C.ListenThen=C.ListenGaze;
            C.ListenSwitch=.58f;
            C.Conversant=Toy.Older;
            C.Call(Toy.Older,&P,false,PalmPlay::Score[Kind].Reply,true);
            ++C.Answers;
            ++Replies;
        }
        if(bSaid && !bPaid && C.SpeechTime<.181f && C.SpokenReply==PalmPlay::Score[Kind].Reply)
        {
            bPaid=true;
            auto& Book=P.Traverse->Wish;
            const bool New=!Book.HasEcho(Kind);
            Book.Reply(Kind);
            if(Book.Follow==Kind)
            {
                Book.Follow=INDEX_NONE;
                if(P.Bookmark==FRiverWish::Chart)P.Bookmark=0;
            }
            if(New || !Book.bEchoStored)
                P.SetNote(Book.bEchoStored?FString::Printf(TEXT("灯笺添了一句回音　　%d ／ 4"),Book.EchoCount()):
                      Book.SavePath().IsEmpty()?FString(TEXT("灯笺添了一句回音，本次游览可以回看。")):
                      FString(TEXT("回音未能写入，只记到本次辞别。")),3.36f);
        }
        if(bSaid && C.SpeechTime<-.38f)Exit(C);
    }
    // Lower the cup with its hand. A cancellation holds the current
    // reveal level, including an interruption before the toy is shown.
    const double Held=End<0.?Age:FMath::Max(0.,Age-End);
    Mix=PalmPlay::Ease(.157,.941,Held)*(End<0.?1.:1.-PalmPlay::Ease(.212,.694,End));
    Dip=1.-PalmPlay::Ease(.794,1.563,Held)*(End<0.?1.:1.-PalmPlay::Ease(.0,.421,End));
    const double Visible=PalmPlay::Ease(.901,1.146,Held)*(End<0.?1.:1.-PalmPlay::Ease(.052,.246,End));
    if((Visible<.001)!=Toy.Shell->bHiddenInGame)Toy.Shell->SetHiddenInGame(Visible<.001,true);
    Toy.Shell->SetRelativeScale3D(FVector(FMath::Max(.001,Visible)));
    if(Visible>.001)Play(Toy);
    if(Mix>.79)
    {
        const FVector First=Stone()+FVector(0.,0.,Kind==0?10.:8.);
        Target=FMath::Lerp(Target,First,1.-FMath::Exp(-Dt*12.));
    }
}
void FRiverBreeze::Play(FToy& Toy)
{
    using namespace PalmPlay;
    const double T=FMath::Max(0.,Gust);
    const double Start=Ease(0.,.45,T);
    if(Kind==0)
    {
        const double Left=1.-FMath::Clamp(T/2.876,0.,1.);
        Toy.Turn->SetRelativeRotation(FRotator(0.,0.,13.+1550.*(1.-Left*Left*Left)));
    }
    if(Kind==1)
    {
        Toy.Turn->SetRelativeRotation(FRotator(0.,6.*Start*FMath::Sin(7.*T),6.5*Start*FMath::Sin(T*5.63)));
        Toy.Tip->SetRelativeScale3D(FVector(1.,1.,.105+.895*Ease(0.,1.12,T)));
    }
    if(Kind==2)
    {
        Toy.Turn->SetRelativeRotation(FRotator(0.,177.*Ease(0.,1.06,T),0.));
        Toy.Tip->SetRelativeRotation(FRotator(0.,0.,-12.*FMath::Sin(7.*T)*Start));
        Toy.Tip->SetRelativeScale3D(FVector(1.,1.,.008+.992*Ease(.732,1.522,T)));
        Toy.Tip->SetHiddenInGame(T<.763);
    }
    if(Kind==3)
    {
        Toy.Base->SetRelativeRotation(FRotator(6.*Start*FMath::Sin(6.4*T),7.*Start*FMath::Sin(4.428*T),4.*Start*FMath::Sin(7.*T)));
        const double Wide=.061+.939*Ease(.16,.572,T);
        Flash(Toy.Eye[0],Wide*(1.-.92*FMath::Max(Blink(T,1.108),Blink(T,2.529))));
        Flash(Toy.Eye[1],Wide*(1.-.92*FMath::Max3(Blink(T,1.162),Blink(T,1.638),Blink(T,2.486))));
        Toy.Turn->SetRelativeRotation(FRotator(-Start*(5.5-5.5*FMath::Cos(T*8.91)),0.,0.));
        Toy.Tip->SetRelativeRotation(FRotator(22.+Start*(14.+11.*FMath::Sin(T*8.51)),0.,17.*Start*FMath::Sin(7.*T)));
    }
}
void FRiverBreeze::Pose(FResident& N,int32 I) const
{
    if(Mix<=.001 || !Active() || Toys[Kind].Young!=I)return;
    const auto& H=N.Link;
    const auto& Fit=H.Offer;
    const FVector Reach=Fit.Wrist+FVector(-.12,-.15,-.208)*(H.Span*Dip)+FVector(0.,0.,.42*FMath::Sin(3.21*Age));
    N.Motion->Hands[1].Lead(Reach,Fit.Pole,Fit.Palm,Mix,true);
}
FVector FRiverBreeze::Look(const FVector& Other,int32 I) const
{
    if(!Active())return Other;
    const bool Adult=I==Toys[Kind].Older;
    const double A=PalmPlay::Ease(Adult?.71:1.21,Adult?1.49:1.92,Age);
    const double Wait=Gust>=0.?1.-PalmPlay::Ease(Adult?1.9:2.2,Adult?2.62:3.04,Gust):1.;
    return FMath::Lerp(Other,Target,A*Wait*Mix);
}
double FRiverBreeze::DetailWeight() const
{
    if(!Active())return 0.;
    const double Back=Gust<0.?0.:PalmPlay::Ease(1.765,3.472,Gust);
    return PalmPlay::Ease(1.09,2.729,Age)*(1.-Back);
}
void FRiverBreeze::Frame(const ARiverCrowd& C,FVector& Where,FVector& Aim,double& Span,double Aspect) const
{
    if(!Active())return;
    const auto& N=C.Locals[Toys[Kind].Young];
    const FVector Facing=PalmPlay::Axis(N);
    const FVector Right=FVector::CrossProduct(FVector::UpVector,Facing);
    const double Play=Gust<0.?0.:PalmPlay::Ease(0.,.63,Gust);
    const double Approach=DetailWeight();
    // The cup sits in the child's right palm. See it from the opposite
    // cheek so the spinning vanes and the sail have their own silhouette.
    const double Hand=FMath::Lerp(.568,.67,Play);
    const FVector Detail=FMath::Lerp(N.EyesWorld(),Target,Hand)+FVector(0.,0.,FMath::Lerp(1.,.62,Play));
    const double Across=Kind==2?41.:57.;
    const FVector Close=Detail+Facing*(98.-19.*Play)-Right*FMath::Lerp(82.,Across,Play)+FVector(0.,0.,8.+5.*Play);
    const FVector Young=N.EyesWorld();
    const FVector Older=C.Locals[Toys[Kind].Older].EyesWorld();
    const double Wide=PalmPlay::Ease(93.,143.,FVector::Dist2D(Young,Older));
    if(Wide>.001)
    {
        // Centre between projected faces, rather than between feet in
        // world space. In the three-quarter view the closer face would
        // otherwise crowd the edge and the reply would pan past the child.
        const FVector Left=Young-Where-FVector(0.,0.,9.);
        const FVector Other=Older-Where-FVector(0.,0.,9.);
        const FVector Bisector=(Left.GetSafeNormal()+Other.GetSafeNormal()).GetSafeNormal();
        const double Range=.5*(Left.Size()+Other.Size());
        Aim=FMath::Lerp(Aim,Where+Bisector*Range,Wide*.92);
        double Room=0.;
        const auto FrameAxis=(Aim-Where).Rotation().Quaternion();
        for(const auto& Edge:{Left,Other})
        {
            const FVector InView=FrameAxis.UnrotateVector(Edge);
            const double Extent=FMath::Max(FMath::Abs(InView.Y)+46.,(FMath::Abs(InView.Z)+43.)*1.778*Aspect);
            Room=FMath::Max(Room,2.*Range*Extent/FMath::Max(55.,InView.X));
        }
        Span=FMath::Lerp(Span,FMath::Max(Span,Room),Wide);
    }
    Aim=FMath::Lerp(Aim,Detail,Approach);
    const FVector Linear=FMath::Lerp(Where,Close,Approach);
    if(Wide>.001 && Approach>.0 && Approach<1.)
    {
        // Swing around the near speaker at a continuous radius. An
        // ordinary straight line can dive inside the loose sleeve.
        const FVector A=Where-Young;
        const FVector B=Close-Young;
        const double Delta=FRotator::NormalizeAxis(B.Rotation().Yaw-A.Rotation().Yaw);
        const auto Axis=A.GetSafeNormal2D().RotateAngleAxis(Delta*Approach,FVector::UpVector);
        const auto Arc=Young+Axis*FMath::Lerp(A.Size2D(),B.Size2D(),Approach);
        Where=FMath::Lerp(Linear,FVector(Arc.X,Arc.Y,Linear.Z),Wide);
    }
    else Where=Linear;
    Span=FMath::Lerp(Span,FMath::Lerp(107.,73.,Play)*Aspect,Approach);
}
