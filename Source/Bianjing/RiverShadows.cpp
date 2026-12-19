#include "RiverShadows.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"

namespace HidePlay
{
    using Vec=FVector2D;
    enum Slots { Fish, Tail, Fin, FishPole, Crown, Chin, Paw, Talon, HeadPole, TailPole,
                 Pearl, PearlStem, Ember, Spray, Scales=Spray+8, Total=Scales+FRiverShadows::Rings };
    struct Key { double T,X,Z; };
    static Vec Spline(TConstArrayView<Key> Curve,double At)
    {
        auto K=[&](int32 J){return Curve[FMath::Clamp(J,0,Curve.Num()-1)];};
        auto V=[&](int32 J){const auto A=K(J);return Vec(A.X,A.Z);};
        int32 J=0;
        while(J+2<Curve.Num() && At>K(J+1).T)J++;
        const double Duration=K(J+1).T-K(J).T;
        const double U=FMath::Clamp((At-K(J).T)/Duration,0.,1.);
        const Vec In=(V(J+1)-V(J-1))*(Duration/(K(J+1).T-K(J-1).T));
        const Vec Out=(V(J+2)-V(J))*(Duration/(K(J+2).T-K(J).T));
        return FMath::Lerp(V(J),V(J+1),U*U*(3.-2.*U))+U*(1.-U)*((1.-U)*In-U*Out);
    }
    // Each attempt has its own approach, impulse and recoil. The third clears the roof.
    static Vec Swim(double T)
    {
        constexpr Key Route[]={
            {0,-2.224,.726},{.492,-2.174,1.529},{1.33,-1.908,1.848},{2.61,-1.269,1.707},
            {3.096,-1.124,1.387},{3.569,-.794,2.087},{4.037,-.342,2.271},{4.883,.036,1.347},
            {5.47,-.323,1.701},{6.851,-1.263,1.84},{7.781,-1.102,1.572},{8.168,-.984,1.427},
            {8.794,-.54,2.384},{9.17,-.244,2.579},{9.861,.106,1.562},{10.233,.113,1.367},
            {10.76,-.443,1.799},{11.894,-1.604,1.825},{12.406,-1.549,1.54},{12.982,-.984,1.368},
            {13.488,-.38,2.478},{14.084,.53,2.983},{14.39,.977,3.047},{14.787,1.591,2.921},
            {15.302,2.031,2.397},{15.876,2.184,1.294},{16.28,2.195,.684},{16.9,2.128,.41}};
        return Spline(Route,T);
    }
    // Mirror the apparatus on the return crossing. Each disc follows the preceding
    // hinge by its actual cut length even where the neck changes direction sharply.
    static Vec Spine(double T)
    {
        constexpr Key Route[]={
            {10,-7.,.43},{16.,-2.14,.764},{16.815,-2.131,1.244},{17.418,-2.029,2.175},
            {18.315,-1.529,2.813},{19.217,-.883,2.689},{20.37,-.18,2.126},
            {21.37,.672,2.314},{22.504,1.178,2.811},{23.41,1.576,2.735},
            {24.313,2.12,2.421},{25.154,2.196,1.561},{25.962,1.822,.8},
            {27.,.648,.563},{30.,-2.962,.423}};
        return Spline(Route,T);
    }
    static double Angle(Vec D){return FMath::RadiansToDegrees(FMath::Atan2(D.Y,D.X));}
    static double Fade(double A,double B,double C,double D,double T)
    {
        return FMath::SmoothStep(A,B,T)*(1.-FMath::SmoothStep(C,D,T));
    }
}

void FRiverShadows::Build(AActor& Host,const FTransform& Stage)
{
    using namespace HidePlay;
    Frame=Stage;
    auto Add=[&](const TCHAR* Asset)
    {
        UStaticMeshComponent* C=River::Item(&Host,Host.GetRootComponent(),Asset);
        Parts.Add(C);
        if(!C)return;
        C->SetCastShadow(false);
        C->SetVisibility(false);
        C->SetCullDistance(7600.f);
    };
    for(const TCHAR* Mesh:{TEXT("PaperCarp"),TEXT("CarpTrain"),TEXT("CarpFan"),TEXT("PaperRod"),
                          TEXT("GateDragon"),TEXT("GateChin"),TEXT("DragonClaw"),TEXT("DragonClaw"),
                          TEXT("PaperRod"),TEXT("PaperRod"),TEXT("FirePearl"),TEXT("PaperRod"),TEXT("CinderTail")})Add(Mesh);
    for(int32 J=Spray;J<Scales;J++)Add(TEXT("CloudPin"));
    for(int32 J=0;J<Rings;J++)Add(TEXT("DragonJoint"));
    bInstalled=Parts.Num()==Total && !Parts.Contains(nullptr);
    UE_LOG(LogTemp,Display,TEXT("BIAN Shadow players %d of %d at %s"),bInstalled?Parts.Num():0,Total,*Frame.GetLocation().ToCompactString());
}

bool FRiverShadows::InRange(const FVector& Eye) const
{
    const FVector V=Frame.InverseTransformPosition(Eye);
    return bInstalled && FMath::Abs(V.X)<225. && FMath::Abs(V.Z-92.)<24. && V.Y>=146. && V.Y<537.;
}

void FRiverShadows::Start()
{
    Leaps=Turns=Claps=0;
    MaxPivotGap=PassedAt=LastRing=0.;
    Time=0.;
    if(bInstalled)Pose();
}

void FRiverShadows::Move(int32 Slot,FVector2D Point,double Plane,double Degrees,double Magnification,double Sign,double Stretch)
{
    auto* C=Parts[Slot];
    const bool Visible=Magnification>.009 && Point.Y>.572 && FMath::Abs(Point.X)<3.34;
    if(Visible!=C->IsVisible())C->SetVisibility(Visible);
    if(!Visible)return;
    const FVector Q(Sign*Point.X,Plane,Point.Y);
    const FTransform Local(FRotator(Sign*Degrees,0.,0.),Q*100.,FVector(Sign*Magnification,1.,Magnification*Stretch));
    C->SetWorldTransform(Local*Frame);
}
void FRiverShadows::Staff(int32 Slot,FVector2D Pivot,double Delta,double Sign)
{
    const double H=FMath::Max(Pivot.Y-1.053,.0);
    const double D=FMath::Sqrt(H*H+Delta*Delta);
    Move(Slot,{Pivot.X-Delta,1.053},.893,-FMath::RadiansToDegrees(FMath::Atan2(Delta,H)),H>.163?.733:0.,Sign,D/.733);
}

void FRiverShadows::Dragon()
{
    using namespace HidePlay;
    const double T=Time;
    const double M=.824*Fade(16.082,16.547,28.624,29.105,T);
    if(M<=.009)
    {
        for(int32 J=Crown;J<Spray;++J)if(Parts[J]->IsVisible())Parts[J]->SetVisibility(false);
        for(int32 J=Scales;J<Total;++J)if(Parts[J]->IsVisible())Parts[J]->SetVisibility(false);
        return;
    }
    const Vec Center=Spine(T);
    const double A=FMath::Clamp(Angle(Spine(T+.13)-Spine(T-.13))*.593,-58.,53.)+4.71*FMath::Sin(T*5.26);
    const double Cry=Fade(17.012,17.625,17.927,18.6,T)+Fade(20.56,21.01,21.335,21.879,T)
                    +Fade(22.407,22.83,23.021,23.261,T);
    Move(Crown,Center,.961,A,M,-1.);
    auto Offset=[&](Vec P){return Center+P.GetRotated(A)*M;};
    Snout=Offset(Vec(.523,.016));
    const Vec Joint=Offset(Vec(.097,-.087));
    Move(Chin,Joint,.954,A-6.-Cry*20.251-3.96*FMath::Cos(12.31*T),M,-1.);
    Staff(HeadPole,Center,.181*FMath::Sin(5.1*T),-1.);
    double Cursor=T-.09;
    Vec Pivot=Offset(Vec(-.126,.02));
    int32 Live=0;
    for(int32 J=0;J<Rings;J++)
    {
        const double Size=(.938-.43*FMath::Pow(J/(Rings-1.),2.49))*M;
        const double Cut=.242*Size;
        // Intersect the swept path with the circle about this hinge. Bisection
        // keeps the result independent of frame rate or direction of playback.
        double High=Cursor,Low=High;
        for(int32 Step=0;Step<24 && Vec::Distance(Spine(Low),Pivot)<Cut;Step++)Low-=.048;
        for(int32 Step=0;Step<11;++Step)
        {
            const double Mid=(Low+High)*.5;
            if(Vec::Distance(Spine(Mid),Pivot)<Cut)High=Mid;
            else Low=Mid;
        }
        Cursor=(Low+High)*.5;
        const Vec Target=Spine(Cursor);
        const double R=Angle(Pivot-Target);
        Move(Scales+J,Pivot,.932-.00164*J,R,Size,-1.);
        if(Pivot.Y>1.421 && FMath::Abs(Pivot.X)<2.81)++Live;
        if(J==1 || J==9)
        {
            const Vec Leg=Pivot+Vec(-.122,-.07).GetRotated(R)*Size;
            const double PawAngle=R*.432+28.*FMath::Cos(T*5.5+.573*J);
            Move(J==1?Paw:Talon,Leg,.945,PawAngle,Size,-1.);
        }
        if(J==9)Staff(TailPole,Pivot,.25*FMath::Cos(T*3.34),-1.);
        const Vec Pin=Pivot+Vec(-Cut,0).GetRotated(R);
        // Read the two actual mesh pivots back in stage space, including the
        // reflection and non-uniform depth, instead of testing authored data.
        if(J && Parts[Scales+J]->IsVisible() && Parts[Scales+J-1]->IsVisible())
        {
            const FVector Previous=Frame.InverseTransformPosition(Parts[Scales+J-1]->GetComponentTransform().TransformPosition(FVector(-24.2,0,0)));
            const FVector Current=Frame.InverseTransformPosition(Parts[Scales+J]->GetComponentLocation());
            MaxPivotGap=FMath::Max(MaxPivotGap,FMath::Sqrt(FMath::Square(Previous.X-Current.X)+FMath::Square(Previous.Z-Current.Z)));
        }
        Pivot=Pin;
    }
    const Vec Root=Pivot-Spine(Cursor-.103);
    Move(Ember,Pivot,.906,Angle(Root)+14.1*FMath::Sin(6.671*T),.659*M,-1.);
    LastRing=FMath::Max(LastRing,double(Live));
    const double Rise=Fade(16.721,17.791,24.347,24.971,T);
    const Vec Ball=Spine(T+1.091)+Vec(.197,.084*FMath::Sin(T*6.25)+.091);
    Move(Pearl,Ball,.966,T*107.,.702*Rise,-1.);
    Staff(PearlStem,Rise>.03?Ball:Vec(0,0),.13*FMath::Cos(4.02*T),-1.);
}

void FRiverShadows::Splash()
{
    using namespace HidePlay;
    constexpr Key Breaks[]={{.241,-2.074,.43},{2.947,-1.14,.566},{4.502,-.036,.956},
        {8.011,-1.06,.48},{9.675,.096,1.129},{12.853,-.96,.916},{15.519,2.149,1.388},
        {16.357,2.101,1.163},{24.929,-2.153,1.11},{26.122,-1.029,.746},{26.811,.219,.665}};
    Key Hit=Breaks[0];
    for(auto& B:Breaks)if(B.T<=Time)Hit=B;
    for(int32 I=0;I<8;++I)
    {
        const int32 J=I/2;
        const double S=I%2?-1.:1.;
        const double Q=FMath::Clamp((Time-Hit.T-.067*J-.041*double(I%2))/(.672-.03*J),0.,1.);
        const double U=4.*Q*(1.-Q);
        const double H=Hit.Z*(1.-.147*J);
        const Vec P=Vec(Hit.X+S*(.055+(.137+.083*J)*Q),1.126+U*H*.412);
        Move(Spray+I,P,.971+.0014*I,-S*(19.+11.*J+23.*Q),H*U*.876);
    }
}

void FRiverShadows::Pose()
{
    using namespace HidePlay;
    if(!bInstalled)return;
    const double T=Time;
    const double S=.98*Fade(.0,.453,15.931,16.259,T);
    Carp=Swim(T);
    const Vec Motion=Swim(T+.055)-Swim(T-.055);
    const double Flap=FMath::Sin(15.07*T)+.437*FMath::Cos(7.986*T);
    const double A=FMath::RadiansToDegrees(FMath::Atan2(Motion.Y*.674,FMath::Max(.111,FMath::Abs(Motion.X))))+3.05*Flap;
    Move(Fish,Carp,.948,A,S);
    Move(Tail,Carp+Vec(-.323,0).GetRotated(A)*S,.928,A+16.7*Flap,S);
    Move(Fin,Carp+Vec(.048,-.067).GetRotated(A)*S,.971,A+14.4*FMath::Cos(11.4*T),S);
    Staff(FishPole,Carp,.143*FMath::Sin(2.938*T));
    if(T>=14.217 && T<=14.58)PassedAt=FMath::Max(PassedAt,Carp.Y);
    Splash();
    Dragon();
    bVisible=true;
}

void FRiverShadows::Score(double Last,double Now)
{
    const auto P=Customer.Get();
    struct FCue{ double T; const TCHAR* Name; float Gain; double Pan; };
    static const FCue Notes[]={
        {.072,TEXT("WoodClap"),.393f,-1.52},{.438,TEXT("WoodClap"),.267f,-1.52},
        {.958,TEXT("RainBell"),.286f,-1.8},{2.739,TEXT("PlayDrum"),.278f,-1.22},
        {3.08,TEXT("PlayDrum"),.339f,-.92},{4.611,TEXT("Plunge"),.211f,.01},
        {5.366,TEXT("WoodClap"),.324f,-1.028},{7.596,TEXT("PlayDrum"),.238f,-1.014},
        {7.87,TEXT("PlayDrum"),.21f,-.744},{8.183,TEXT("PlayDrum"),.325f,-.49},
        {9.842,TEXT("Plunge"),.278f,.076},{10.443,TEXT("WoodClap"),.255f,-.92},
        {11.943,TEXT("PlayDrum"),.188f,-1.121},{12.31,TEXT("PlayDrum"),.233f,-1.08},
        {12.58,TEXT("PlayDrum"),.256f,-.764},{12.773,TEXT("PlayDrum"),.267f,-.553},
        {12.936,TEXT("PlayDrum"),.324f,-.263},{13.262,TEXT("Warble"),.216f,.246},
        {14.286,TEXT("Gong"),.427f,.911},{15.711,TEXT("Plunge"),.364f,2.114},
        {16.725,TEXT("Pan"),.36f,1.546},{17.558,TEXT("RainBell"),.254f,1.163},
        {19.968,TEXT("PlayDrum"),.217f,.128},{20.722,TEXT("PlayDrum"),.236f,-.159},
        {21.182,TEXT("PlayDrum"),.279f,-.48},{22.378,TEXT("Gong"),.302f,-1.634},
        {23.175,TEXT("Applause"),.331f,-1.969},{25.171,TEXT("Plunge"),.264f,-2.14},
        {26.676,TEXT("WoodClap"),.386f,-1.616},{27.164,TEXT("WoodClap"),.304f,-1.616}};
    for(auto& Cue:Notes)
    {
        if(Cue.T<=Last || Cue.T>Now)continue;
        if(P && P->Sound)
        {
            const FVector At=Frame.TransformPosition(FVector(Cue.Pan*100.,113.,197.));
            const float Level=(P->Seat==3)?1.f:.412f;
            P->Sound->Theatre(FName(Cue.Name),At,Cue.Gain*Level);
        }
        if(Cue.T==3.08 || Cue.T==8.183 || Cue.T==12.936)Leaps++;
        if(Cue.T==16.725)Turns++;
        ++Claps;
    }
}

void FRiverShadows::Update(float Dt)
{
    if(!bInstalled)return;
    const ARiverRunner* P=Customer.Get();
    const bool Guest=P && P->Seat==3;
    const double Old=Time;
    Time=Study>=0.?Study:Guest?FMath::Min(double(P->MoveTime),double(Length)):FMath::Fmod(Time+Dt,double(Length));
    if(Study<0. && !Guest && (!P || FVector::DistSquared(P->GetActorLocation(),Frame.GetLocation())>FMath::Square(7030.)))
    {
        if(bVisible)for(auto* Part:Parts)Part->SetVisibility(false);
        bVisible=false;
        return;
    }
    if(Study<0. && !Guest && P && (P->Seat>0 || P->Mode==ERunnerMove::Cuju))
    {
        Pose();
        return;
    }
    Pose();
    if(Study<0.)
    {
        if(Time<Old)Score(Old,Length);
        Score(Time<Old?-.01:Old,Time);
    }
}

#if WITH_EDITOR
bool FRiverShadows::WriteKeys(const FString& Folder)
{
    if(!bInstalled)return false;
    // Export evaluated pivots with world quaternions for the editable Blender study.
    // Switch back to the live pose once the samples have been read.
    const double Was=Time,Gap=MaxPivotGap,Height=PassedAt,Links=LastRing;
    FString CSV=TEXT("frame,slot,mesh,show,x,y,z,qx,qy,qz,qw,sx,sy,sz\n");
    CSV.Reserve(7200000);
    for(int32 Tick=0;Tick<=int32(Length*30.);++Tick)
    {
        Time=Tick/30.;
        Pose();
        for(int32 I=0;I<Parts.Num();++I)
        {
            const auto* C=Parts[I];
            const FVector X=C->GetComponentLocation()*.01;
            const FQuat Q=C->GetComponentQuat();
            const FVector K=C->GetComponentScale();
            CSV.Appendf(TEXT("%d,%d,%s,%d,%.7f,%.7f,%.7f,%.9f,%.9f,%.9f,%.9f,%.7f,%.7f,%.7f\n"),
                Tick+1,I,*C->GetStaticMesh()->GetName(),int(C->IsVisible()),
                X.X,X.Y,X.Z,Q.X,Q.Y,Q.Z,Q.W,K.X,K.Y,K.Z);
        }
    }
    Time=Was;
    Pose();
    MaxPivotGap=Gap;PassedAt=Height;LastRing=Links;
    return FFileHelper::SaveStringToFile(CSV,*(Folder/TEXT("DragonGate.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
#endif

// Seven setups. Keep the entire gate in frame for the ascent and the dragon's crossing.
// Eyes are above a passer-by's hat, even during the close approach.
void FRiverShadows::View(double At,FMinimalViewInfo& Out,int32& Shot) const
{
    struct Beat {double Begin;FVector Eye,Eye2,Look,Look2; float A,B;};
    static const Beat Views[]={
        {0.,{-.72,6.889,2.533},{-.23,5.547,2.421},{.0,.966,2.366},{-.061,.955,2.213},75,72},
        {2.526,{-1.537,3.92,2.111},{-.679,3.624,2.176},{-.901,.958,1.973},{-.71,.958,1.95},60,57},
        {6.988,{-1.052,4.375,2.281},{-1.42,4.544,2.324},{-.242,.957,2.106},{.116,.965,2.125},69,62},
        {11.244,{-.11,5.342,2.318},{.297,5.563,2.311},{-.093,.955,2.262},{.228,.961,2.243},68,70},
        {16.38,{1.603,4.891,2.185},{.101,5.34,2.524},{.92,.968,2.189},{.011,.971,2.192},62,71},
        {21.079,{.044,5.369,2.504},{-.37,5.228,2.451},{.011,.957,2.253},{-.087,.948,2.245},73,72},
        {25.163,{-.289,5.721,2.375},{-1.577,7.483,2.487},{-.17,.965,2.243},{0,.975,2.433},71,74}};
    constexpr int32 N=UE_ARRAY_COUNT(Views);
    Shot=0;
    while(Shot+1<N && Views[Shot+1].Begin<=At)Shot++;
    const auto& B=Views[Shot];
    const double End=Shot+1<N?Views[Shot+1].Begin:Length;
    const double U=FMath::SmoothStep(B.Begin,End,At);
    const FVector Aim=Frame.TransformPosition(FMath::Lerp(B.Look,B.Look2,U)*100.);
    Out.Location=Frame.TransformPosition(FMath::Lerp(B.Eye,B.Eye2,U)*100.);
    Out.Rotation=(Aim-Out.Location).Rotation();
    Out.FOV=FMath::Lerp(B.A,B.B,float(U));
}
