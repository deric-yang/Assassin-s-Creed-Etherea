#include "RiverSteel.h"
#include "RiverAssets.h"
#include "RiverJoinery.h"
#include "RiverMode.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

#include "RiverJournal.h"

// A given family has one physical tip, shared by render, strike and ribbon.
// Distances are from the gripping hand, with the guard 8.1 cm above it.
double River::BladeLength(const FString& Key)
{
    if(Key==TEXT("ReedDagger"))return 76.1;
    if(Key==TEXT("GoldKnife"))return 90.1;
    if(Key==TEXT("WildGoose"))return 95.1;
    if(Key==TEXT("MarshBlade"))return 112.1;
    if(Key==TEXT("FineOar"))return 104.1;
    if(Key==TEXT("WindBlade"))return 102.1;
    return 99.1;
}

double River::CutRate(const FString& Key)
{
    if(Key==TEXT("ReedDagger"))return 1.18;
    if(Key==TEXT("GoldKnife"))return 1.06;
    if(Key==TEXT("WildGoose"))return 1.046;
    if(Key==TEXT("MarshBlade"))return .92;
    if(Key==TEXT("FineOar"))return .88;
    if(Key==TEXT("WindBlade"))return 1.105;
    return 1.;
}

void ARiverSteel::Replace(const FString& Key)
{
    if(!Sword || IsBusy() || Key==BladeId)return;
    Cancel();
    Track.Reset();
    BladeId=Key;
    TipCm=River::BladeLength(Key);
    RateFactor=River::CutRate(Key);
    River::FHandwork Variant;
    River::Temper(Variant,Key);
    Variant.Apply(Sword);
}

void River::Temper(FHandwork& W,const FString& Key)
{
    const bool Mended=Key==TEXT("WildGoose");
    const bool Scissor=Key==TEXT("ReedDagger"),Kiln=Mended || Key==TEXT("GoldKnife");
    const bool Marsh=Key==TEXT("MarshBlade"),Oar=Key==TEXT("FineOar"),Wind=Key==TEXT("WindBlade");
    const FFinish Bronze(0x93603C,.78f,.41f), Gold(0xDEB879,.813f,.286f), Black(0x382724,.63f,.47f);
    const FFinish Cord(0x302837,.04f,.67f);
    const FFinish Braid(Mended?0x273342:Scissor?0x975941:Kiln?0xAD321B:Marsh?0x335051:Oar?0xB58254:Wind?0x237263:0x514055,.05f,.75f);
    const FFinish Stone(0x348D81,.27f,.153f);
    const FFinish Silver(0xDCE4E7,.861f,.211f),Ridge(0x4E555F,.84f,.312f), Iron(0x242C37,.74f,.376f);
    const FVector O=FVector::ZeroVector;
    // 29.8 mm wound handle. Slight ellipses on the collars register the edge
    // direction in the hand. All fittings share one section with the blade.
    W.Rod({0,0,-11.},{0,0,7.4},1.37,1.372,Cord,18);
    for(int I=-12;I<8;++I)
    {
        const FFinish Color=(I%3)?Braid:Cord;
        for(int J=0;J<16;J++)
        {
            auto Strand=[&](int K)
            {
                const double U=K/16.,A=U*UE_DOUBLE_PI*2.;
                return FVector(1.34*FMath::Cos(A),1.34*FMath::Sin(A),.853*(I+U));
            };
            W.Rod(Strand(J),Strand(J+1),.148,.148,Color,5,false);
        }
    }
    for(double Z:{-10.,-9.64,5.89,6.3})
        W.Rod({0,0,Z},{0,0,Z+.28},1.58,1.58,Gold,16);
    W.Turn(O,{{0,0,-13.03},{1.73,1.51,-13.03},{1.62,1.54,-12.36},{1.91,1.78,-11.28},{1.81,1.61,-10.56},{1.48,1.46,-10.16},{0,0,-10.16}},Bronze,16);
    W.Hoop({0,0,-11.43},1.82,.18,Gold);
    W.Oval({0.,0.,-13.21},{1.47,1.47,2.57},Stone,14,8);
    if(Key==TEXT("OldJian"))
    {
        // Forked terminal framing a bead, open around the sides.
        for(double S:{-1.,1.})
        {
            W.Wire({{S*.2,0,-14.51},{S*2.3,0,-16.33},{S*2.5,0,-18.13},{S*1.29,0,-19.21},{S*.44,0,-18.14}},.49,Bronze,9);
            W.Oval({S*.5,0,-18.1},{.65,.56,.8},Gold,9,6);
            W.Wire({{S*.31,.418,-14.76},{S*2.31,.418,-16.44},{S*2.49,.418,-18.07}},.131,Gold);
        }
        W.Oval({.0,.0,-16.42},{.79,.86,.83},Stone);
        W.Turn(O,{{0,0,6.38},{1.61,1.62,6.38},{2.08,1.88,7.05},{2.9,2.,7.73},{2.31,1.18,9.76},{1.93,.71,10.7},{0,0,10.7}},Bronze,14);
        // Cloud-shouldered guard, backed in blackened bronze.
        for(double S:{-1.,1.})
        {
            W.Rod({0,0,8.26},{S*4.69,0,8.64},1.75,1.15,Black,10);
            W.Rod({S*4.69,0,8.64},{S*6.42,0,7.28},1.23,.621,Bronze,9);
            W.Oval({S*6.32,0.,7.29},{.71,.89,1.11},Gold,10,6);
            W.Oval({S*4.88,0.,8.34},{1.34,1.46,1.51},Bronze,9,6);
            for(double Face:{-1.,1.})
            {
                W.Wire({{0.,Face*1.35,7.21},{3.67*S,Face*1.13,7.18},{5.18*S,Face*1.14,7.44},{6.27*S,Face*.6,6.87}},.189,Gold);
                W.Wire({{1.6*S,Face*1.4,9.29},{2.93*S,Face*1.33,8.91},{4.86*S,Face*1.17,9.39},{5.64*S,Face*1.25,8.48},{4.95*S,Face*1.55,7.94},{4.39*S,Face*1.51,8.53}},.173,Gold);
                W.Wire({{2.61*S,Face*1.21,7.38},{3.44*S,Face*1.31,8.51},{3.91*S,Face*1.36,8.12}},.16,Bronze);
                W.Oval({2.56*S,1.34*Face,8.06},{.48,.25,.38},Gold,8,5);
            }
            W.Oval({0.,S*1.78,8.24},{1.5,.68,1.49},Black,14,8);
            W.Hoop({0.,S*2.18,8.24},1.06,.191,Gold,14,FQuat(FVector::XAxisVector,UE_DOUBLE_PI*.5));
            W.Oval({0.,S*2.32,8.24},{.901,.45,.901},Stone);
        }
        W.Turn(O,{{1.94,.71,9.44},{2.12,.67,10.27},{2.01,.55,11.77},{0,0,11.77}},Gold,8);
        // A straight double edge with a narrow dark fuller and separately lit bevels.
        // The final faceted section converges to one tip, 91 cm from the guard.
        const double Breaks[]={0.,.114,.232,.807,1.};
        const double Profile[]={.307,.284,.411,.189,.014};
        const FFinish Faces[]={Ridge,Iron,FFinish(0xA3AFBD,.783f,.269f),Silver};
        for(double U:{-1.,1.})for(double V:{-1.,1.})for(int S=0;S<4;S++)
        {
            auto Cross=[&](double Z,double Half,double D,int I)
            {
                return FVector(U*Half*Breaks[I],V*D*Profile[I],Z);
            };
            auto Strand=[&](double Z1,double Z2,double X1,double X2,double D1,double D2)
            {
                W.Quad(Cross(Z1,X1,D1,S),Cross(Z1,X1,D1,S+1),Cross(Z2,X2,D2,S+1),Cross(Z2,X2,D2,S),{0.,V,0.},Faces[S]);
            };
            Strand(10.81,80.4,1.883,1.556,1.,.809);
            Strand(80.4,92.56,1.556,1.234,.809,.7);
            W.Triangle(Cross(92.56,1.234,.7,S),Cross(92.56,1.234,.7,S+1),{0.,0.,99.1},{0.,V,0.},Faces[S]);
            if(S==3)
            {
                W.Quad({1.883*U,.014,10.81},{1.883*U,-.014,10.81},{1.556*U,-.012,80.4},{1.556*U,.012,80.4},{U,0.,0.},Silver);
                W.Wire({{.22*U,.439*V,12.02},{.64*U,.423*V,13.84},{.31*U,.408*V,15.39}},.057,Gold);
            }
        }
        return;
    }
    const FQuat Front(FVector::XAxisVector,UE_DOUBLE_HALF_PI);
    const FFinish Willow(0xA86539,.025f,.47f),Cinnabar(0xA83D27,.42f,.48f);
    const FFinish Rim=Oar?Willow:Kiln?Gold:Marsh?Silver:Wind?Stone:Bronze;
    if(Scissor)
    {
        W.Hoop({-1.16,0.,-16.1},3.14,.62,Bronze,26,Front);
        W.Rod({1.,0.,-12.},{3.94,0.,-15.4},.84,.39,Gold);
        W.Rod({3.94,0.,-15.4},{3.35,0.,-17.1},.39,.22,Bronze);
        W.Oval({0.,0.,8.1},{3.,2.18,2.52},Bronze,20,9);
        W.Rod({-2.,0.,8.},{-6.36,0.,10.19},.88,.27,Gold);
        W.Oval({-6.31,0.,10.19},{.65,.76,.91},Bronze);
        W.Rod({0.,-2.4,8.1},{0.,2.4,8.1},.87,.87,Gold);
    }
    else if(Kiln || Oar)
    {
        W.Hoop({0.,0.,-15.94},2.36,.6,Bronze,26,Front);
        W.Turn(O,{{0.,0.,6.35},{1.61,1.61,6.35},{2.7,1.71,7.14},{5.56,3.41,7.2},{5.84,3.59,8.14},
                    {5.61,3.42,8.63},{3.1,1.52,8.81},{2.3,.82,10.35},{0.,0.,10.35}},Rim,24);
        for(int I=0;I<14;I++)
        {
            const double Angle=I*(2.*UE_DOUBLE_PI)/14.;
            W.Oval({5.72*FMath::Cos(Angle),3.38*FMath::Sin(Angle),8.02},{.286,.286,.277},Oar?Gold:Cinnabar);
        }
        for(double Z:{9.1,9.39,9.71})W.Box({.0,.0,Z},{2.52,1.5,.105},Oar?Bronze:Black);
    }
    else
    {
        W.Oval({0.,0.,-15.12},{1.97,1.86,3.11},Rim,12,9);
        W.Hoop({0.,0.,-15.13},1.97,.25,Gold);
        W.Oval({0.,0.,8.1},{2.24,1.84,2.11},Bronze,16,9);
        for(double S:{-1.,1.})
        {
            if(Wind)
            {
                // Two open eyes, through the guard and clear of the fuller.
                W.Hoop({4.76*S,0.,8.2},2.56,.67,Rim,26,Front);
                W.Hoop({4.76*S,0.,8.2},2.05,.22,Gold,26,Front);
                W.Wire({{0.,0.,7.18},{2.27*S,0.,5.67},{5.69*S,0.,4.66},{8.93*S,0.,6.85}},.44,Bronze);
            }
            else
            {
                for(int K=0;K<4;K++)
                {
                    W.Rod({S*(K+1.),0.,8.3},{S*(8.66-.63*K),0.,12.2-1.4*K},.77,.22,K%2?Gold:Silver);
                }
                W.Wire({{S*.99,0.,7.14},{S*5.27,0.,6.7},{S*7.93,0.,8.13}},.38,Iron);
            }
            W.Oval({0.,S*1.58,8.1},{.94,.61,.89},Stone);
        }
    }

    // Profile loft. The kiln knife is ground only on the right. The
    // lacquered oar changes to a blunt rectangular spine at the middle.
    const double End=BladeLength(Key);
    auto Root=[&](double Z){return Mended?-.87*Z*Z:Kiln?-.41*Z*Z*Z:0.;};
    auto Width=[&](double T)
    {
        if(Mended)return 2.04+.562*FMath::Sin(3.01*T);
        if(Kiln)return 2.24+.82*FMath::Sin(2.48*T);
        if(Oar)return 1.76+.84*T*T;
        if(Wind)return 1.42+.64*FMath::Square(FMath::Sin(2.66*T));
        if(Scissor)return 1.74-.89*T;
        return 1.97-.57*T;
    };
    const FFinish Inlay(Mended?0x929DA9:Kiln?0xC4754B:Marsh?0x658E90:Scissor?0x6D594C:0x498274,.78f,.32f);
    const FFinish Faces[]={Oar?Willow.Tone(.78f):Ridge,Oar?Willow:Inlay,Oar?Willow.Tone(1.21f):FFinish(0xBACAD3,.789f,.25f),Oar?Willow.Tone(.63f):Silver};
    auto Sample=[&](double T,int I,double U,double V)
    {
        const double R[]={0.,.175,.29,.78,1.}, H[]={.46,.36,.427,.218,.018};
        const double Near=Oar?.96:Scissor?.78:Wind?.79:.91;
        const double Tip=FMath::Max(.0,(T-Near)/(1.-Near));
        const double Radius=(1.-(Oar?Tip*.45:Tip))*Width(T);
        const double Depth=H[I]*(Oar?1.63:1.)*(1.-(Oar?.47:.92)*Tip);
        const double Edge=Kiln && U<0.?R[I]*.72:R[I];
        return FVector(Root(T)+U*Edge*Radius+(Kiln?Tip*-1.24:0.),V*(Kiln&&U<0.?FMath::Max(.279*(1.-Tip),Depth):Depth),9.52+T*(End-9.52));
    };
    for(int M=0;M<32;M++)
    {
        const double T0=M/32.,T1=(M+1)/32.;
        for(double U:{-1.,1.})for(double V:{-1.,1.})
        {
            for(int I=0;I<4;I++)
            {
                const auto Paint=(Kiln&&U<0.&&I>1)?Ridge:Faces[I];
                W.Quad(Sample(T0,I,U,V),Sample(T0,I+1,U,V),Sample(T1,I+1,U,V),Sample(T1,I,U,V),{0.,V,0.},Paint);
            }
            if(V<0.)W.Quad(Sample(T0,4,U,V),Sample(T1,4,U,V),Sample(T1,4,U,-V),Sample(T0,4,U,-V),{U,0.,0.},Faces[3]);
        }
    }
    if(Mended)
    {
        // Follow the facets of the two faces across the scarf weld.
        for(double V:{-1.,1.})for(double U:{-1.,1.})
        {
            const double Cut[5]={.476,.471,.472,.459,.466};
            for(int K=0;K<4;++K)
            {
                auto Join=[&](int J,double T){return Sample(.48+U*(Cut[J]-.48)+T,J,U,V)+FVector(0.,V*.017,0.);};
                W.Quad(Join(K,0.),Join(K+1,0.),Join(K+1,.0041),Join(K,.0041),{0.,V,0.},Silver);
            }
        }
    }
    if(Oar)
    {
        for(double Z:{11.,12.,51.8,52.8,98.,99.})
            W.Box({.0,.0,Z},{Width((Z-9.52)/(End-9.52))+.07,.787,.305},Bronze);
        W.Oval({0.,0.,End-.33},{1.86,.37,.33},Willow);
    }
    for(double Side:{-1.,1.})for(int M=0;M<3;M++)
    {
        const double Z=13.+M*4.91, Wing=M==1?-1.:1.;
        if(Marsh)
        {
            W.Wire({{-1.26,.36*Side,Z},{-.59,.46*Side,Z+.81*Wing},{.0,.49*Side,Z+.36*Wing},
                    {.71,.43*Side,Z+1.11*Wing},{1.34,.32*Side,Z+.65*Wing}},.117,Gold);
        }
        else if(Kiln || Wind)
        {
            W.Oval({.16*M,.45*Side,Z},{.31,.086,.79},Kiln?Cinnabar:Gold,12,6,
                   FQuat(FVector::YAxisVector,.54*Wing));
        }
    }
}

void ARiverSteel::Forge()
{
    using River::FFinish;
    River::FHandwork W;
    const FFinish Bronze(0x93603C,.78f,.41f), Gold(0xDEB879,.813f,.286f), Black(0x382724,.63f,.47f);
    River::Temper(W,BladeId);
    // Two open rests at the back on a faded oxhide baldric. A closed 90 cm
    // scabbard could not clear the arm's reach on the over-shoulder draw.
    River::FHandwork Rig;
    const FFinish Leather(0x492923,.064f,.721f),Oxblood(0x6D3631,.073f,.613f);
    Rig.Box({0.,1.693,32.81},{2.888,.667,19.61},Leather);
    for(double S:{-1.,1.})
    {
        Rig.Rod({2.69*S,1.116,13.4},{2.69*S,1.116,51.73},.209,.232,Oxblood,6);
        for(int I=0;I<24;++I)
        {
            const double KnotZ=14.02+1.557*I;
            Rig.Rod({S*2.393,.993,KnotZ},{S*2.392,.993,KnotZ+.684},.074,.074,Bronze,4,false);
        }
    }
    for(double Z:{17.21,43.91})
    {
        Rig.Box({0.,4.863,Z},{2.367,3.8,2.074},Leather);
        Rig.Box({0.,1.14,Z},{3.342,.48,2.16},Black);
        for(double S:{-1.,1.})
        {
            const FVector Post(2.82*S,0.,Z);
            Rig.Box(Post,{.539,1.401,1.923},Bronze);
            Rig.Box(Post+FVector(-.152*S,-1.355,0.),{.643,.28,1.58},Black);
            Rig.Oval(Post+FVector(-.065*S,-1.64,0.),{.463,.19,.563},Gold,9,5);
            Rig.Rod({S*2.91,2.,Z},{S*4.76,4.42,Z-2.47},.483,.507,Black,8);
            Rig.Hoop({S*4.76,4.32,Z-2.47},.914,.192,Bronze,12,FQuat(FVector::XAxisVector,UE_DOUBLE_PI*.5));
        }
    }
    Carrier=Rig.Make(this,RootComponent,true);
    Carrier->SetLightingChannels(true,true,false);
    Sword=W.Make(this,RootComponent,true);
    Sword->SetLightingChannels(true,true,false);
    Slipstream=River::Movable<UProceduralMeshComponent>(this,RootComponent);
    Slipstream->SetAbsolute(true,true,true);
    Slipstream->SetVisibility(false);
    Slipstream->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_EdgeWind")));
    Slipstream->SetCastShadow(false);
}
void ARiverSteel::Ribbon()
{
    constexpr float Span=.106f;
    Track.RemoveAll([&](const FWake& A){return Age-A.Stamp>Span;});
    if(Live && !bPast)Track.Reset();
    if(Live && (Track.IsEmpty() || FVector::DistSquared(Track.Last().End,Point(TipCm))>4.))
    {
        const FVector Root=Point(13.),Tip=Point(TipCm);
        if(!Track.IsEmpty())
        {
            const FWake Tail=Track.Last();
            const FVector A0=(Tail.End-Tail.Start).GetSafeNormal();
            const FVector A1=(Tip-Root).GetSafeNormal();
            const auto Arc=FQuat::FindBetweenNormals(A0,A1);
            const int32 Count=FMath::Clamp(FMath::CeilToInt(FVector::Dist(Tip,Tail.End)/7.),1,33);
            for(int I=1;I<Count;++I)
            {
                const double A=double(I)/Count;
                const FVector H=FMath::Lerp(Tail.Start,Root,A);
                const FVector D=FQuat::Slerp(FQuat::Identity,Arc,A).RotateVector(A0);
                Track.Add({H,H+D*(TipCm-13.),FMath::Lerp(Tail.Stamp,Age,float(A))});
            }
        }
        Track.Add({Root,Tip,Age});
    }
    if(Track.Num()<2){Slipstream->SetVisibility(false);return;}
    Slipstream->SetVisibility(true);
    const FVector O=Track.Last().Start;
    Slipstream->SetWorldLocationAndRotation(O,FQuat::Identity);
    TArray<FVector> V,N;
    TArray<int32> Tri;
    TArray<FLinearColor> C;
    TArray<FVector2D> Tex;
    TArray<FProcMeshTangent> T;
    for(const auto& Wake:Track)
    {
        int I=V.Num();
        V.Add(Wake.Start-O);V.Add(Wake.End-O);
        if(I)Tri.Append({I-2,I-1,I+1,I-2,I+1,I});
        for(int K=0;K<2;K++)
        {
            C.Add(K?FLinearColor(.737f,.857f,.91f):FLinearColor(.16f,.272f,.309f));
            Tex.Emplace((Age-Wake.Stamp)/Span,double(K));
            N.Add(FVector::ZAxisVector);
        }
    }
    Slipstream->CreateMeshSection_LinearColor(0,V,Tri,N,Tex,C,T,false,false);
}
