#include "RiverCurios.h"
#include "RiverEaves.h"
#include "RiverKeepsakes.h"
#include "RiverAssets.h"
#include "RiverRetrieval.h"
#include "ProceduralMeshComponent.h"
#include "Components/BoxComponent.h"

#include "RiverFan.inl"

namespace BianCase
{
    void EarCup(FHandwork& W)
    {
        // The underside is visible in the cabinet. Leave the small seal
        // slightly proud of the lacquer but inside its raised oval foot.
        const FFinish Red(0x9F2518,.044f,.277f),Wine(0x77161C,.04f,.214f);
        const FFinish Ebony(0x321919,.037f,.226f),Black(0x201A19,.04f,.283f);
        const FFinish Brass(0xDEA849,.656f,.229f),Ivory(0xFAE5B9,.166f,.366f);
        const FVector Base(0.);
        W.Turn(Base,{{0.,0.,.274},{5.277,3.511,.274},{5.362,3.601,0.},{5.939,4.13,0.},
            {6.167,4.288,.55},{7.61,5.221,1.021},{8.882,6.104,1.889},
            {9.817,6.934,3.494},{10.096,7.16,4.686}},Ebony,52);
        W.Turn(Base,{{10.096,7.16,4.686},{10.056,7.144,4.81},{9.742,6.82,4.822},{9.626,6.761,4.733}},Brass,52);
        W.Turn(Base,{{9.626,6.761,4.733},{9.265,6.517,3.482},{8.38,5.892,2.321},
            {7.241,5.084,1.544},{5.82,3.818,.964},{0.,0.,.964}},Red,52);
        W.Turn(Base,{{9.986,7.077,4.037},{10.034,7.126,4.249}},Wine,52);
        W.Turn(Base,{{9.982,7.071,4.212},{10.023,7.11,4.288}},Brass,52);
        W.Turn(Base,{{6.94,4.529,1.422},{6.61,4.321,1.299}},Brass,52);
        W.Turn(Base,{{6.238,4.206,.642},{6.599,4.632,.732}},Brass,52);
        for(double Side:{-1.,1.})
        {
            // Flat ears. A gilt spiral is laid over a dark teardrop.
            W.Oval({.0,7.168*Side,4.199},{5.81,2.459,.434},Wine,36,8,FQuat(FVector::XAxisVector,.116*Side));
            W.Oval({.0,7.637*Side,4.319},{4.742,1.783,.372},Black,32,8,FQuat(FVector::XAxisVector,.116*Side));
            auto Point=[&](double T,double Scale)
            {
                return FVector(4.454*FMath::Cos(T)*Scale,(7.656+1.665*FMath::Sin(T)*Scale)*Side,
                    4.431+.194*FMath::Sin(T)*Scale+.239*(1.-Scale*Scale));
            };
            for(int J=0;J<38;++J)
                W.Rod(Point(Rad(J/38.),1.),Point(Rad((J+1)/38.),1.),.088,.088,Brass,6,false);
            for(double Wing:{-1.,1.})
            {
                auto Scroll=[&](int J)
                {
                    const double T=Rad(J/11.);
                    const double Radius=1.-J*.055;
                    return FVector((2.255+1.565*FMath::Cos(T)*Radius)*Wing,(7.71+.867*FMath::Sin(T)*Radius)*Side,
                        4.678-.123*FMath::Cos(T)*Radius+.096*FMath::Sin(T)*Radius);
                };
                for(int J=0;J<16;++J)W.Rod(Scroll(J),Scroll(J+1),.082,.076,Brass,6,false);
            }
            W.Oval({.0,7.762*Side,4.706},{.849,.406,.122},Ivory,12,4);
            // S-shaped necks point inward from two sides of the bowl.
            W.Oval({-2.951*Side,-1.005*Side,.974},{1.483,.649,.066},Ivory,24,6,FQuat(FVector::UpVector,.123));
            W.Wire({{-2.072*Side,-1.011*Side,.998},{-1.521*Side,-.566*Side,.998},
                {-1.744*Side,.349*Side,.998},{-1.328*Side,.793*Side,.998}},.166,Ivory,7);
            W.Oval({-1.136*Side,.802*Side,.995},{.448,.251,.078},Ivory,14,5);
            W.Oval({-1.124*Side,.861*Side,1.084},{.074,.074,.037},Black,8,4);
            W.Rod({-.711*Side,.862*Side,1.026},{.436*Side,.957*Side,.986},.137,.018,Brass,6);
            for(int J=0;J<3;++J)
                W.Rod({-2.689*Side,(-.982+.223*J)*Side,1.061},{(-4.619-.234*J)*Side,-1.382*Side,1.026},
                    .112,.025,Brass,6);
        }
        W.Box({0.,0.,.249},{1.972,1.982,.064},Red);
        W.Wire({{-1.694,-1.669,.142},{1.691,-1.669,.142},{1.691,1.637,.142},
            {-1.694,1.637,.142},{-1.694,-1.669,.142}},.117,Brass,6);
        W.Wire({{0.,-1.24,.153},{0.,1.317,.153},{.44,1.084,.153}},.137,Ivory,7);
        W.Wire({{1.151,-.588,.146},{.555,-.459,.146},{.76,.27,.146},{1.208,.729,.146}},.111,Ivory);
        W.Wire({{-1.132,-.783,.146},{-.381,-.156,.146},{-1.144,.809,.146}},.133,Ivory);
    }

    void Garment(FHandwork& W,const FBianArticle& A)
    {
        const bool Short=A.Key==TEXT("Reed"),Straw=A.Key==TEXT("BankMantle"),Light=A.Key==TEXT("CloudSilk");
        const bool Dark=A.Key==TEXT("ShadowCoat"),Painted=A.Key==TEXT("PaintedSleeves");
        const FFinish Silk(A.Dye,.034f,.592f),Collar(0x172333),Strap(0x6F2A29),Plate(0x49525D,.67f,.374f);
        const FFinish Edge(Light?0x242B3B:0xCEA166,.421f,.398f),Stud(Light?0xE2E1D8:0xC59457,.58f,.221f);
        const FFinish Inside(0x15141D),Wrap=Short?Collar:Silk;
        W.Turn(FVector::ZeroVector,{{.0,.0,-3.},{6.44,4.663,-3.},{5.456,3.618,1.631},
            {7.059,4.411,8.432},{7.151,3.719,10.391},{4.046,3.531,12.257},{.0,.0,12.831}},Wrap,28);
        W.Turn(FVector::ZeroVector,{{5.651,4.163,-1.611},{6.052,4.182,.0},{5.491,4.09,1.479}},Strap,32);
        W.Box({.0,4.188,-.11},{1.636,.28,1.069},Edge);
        W.Oval({.0,4.441,-.11},{1.012,.34,.721},Inside);
        W.Oval({.0,4.67,-.131},FVector(.477),Stud);
        for(int I=0;I<3;I++)
            W.Oval({.0,.361,10.9+.921*I},{5.841-.354*I,4.719-.157*I,1.66},I%2?Collar:Wrap,20,8,
                FQuat(FVector::YAxisVector,.139-.183*I));
        W.Oval({.0,-.826,15.631},{4.4,5.221,5.92},Collar,20,12);
        W.Oval({.0,1.184,16.138},{3.891,4.368,5.351},Wrap,24,11);
        W.Oval({.0,3.222,16.391},{3.171,2.741,4.033},Inside,23,13);
        W.Oval({.0,4.056,14.91},{3.62,2.071,1.946},Collar,23,10);
        for(double S:{-1.,1.})
        {
            W.Wire({{1.341*S,4.112,1.469},{2.33*S,4.684,5.791},{4.183*S,3.362,10.192}},.177,Edge);
            W.Rod({6.181*S,0.,9.487},{11.044*S,.62,1.921},2.943,2.019,Wrap,18);
            W.Rod({11.044*S,.62,1.921},{13.141*S,1.47,-6.71},2.217,1.732,Collar,15);
            for(int K=0;K<4;K++)
            {
                const FVector C((11.481+.541*K)*S,.791+.211*K,.456-K*2.041);
                W.Oval(C,{2.411-.161*K,2.417-.141*K,.469},Edge,16,7,FQuat(FVector::YAxisVector,-.18*S));
            }
            for(int K=0;K<(Dark?5:3);K++)
            {
                const FVector C((6.21+.633*K)*S,-.12,10.824-1.011*K);
                auto Rotation=FQuat(FVector::YAxisVector,.427*S);
                W.Oval(C,{4.192-.254*K,4.122-.212*K,1.263},Straw?Silk:Dark||Painted?Silk:Plate,23,8,Rotation);
                W.Oval(C+FVector(0.,0.,-.46),{4.181-.254*K,4.121-.212*K,.627},Stud,23,6,Rotation);
            }
            if(Straw)
            {
                for(int K=0;K<20;K++)
                {
                    const double T=Rad(K/20.);
                    const auto Tip=Polar(3.76,T,.0)+FVector(10.4*S,.0,5.613+1.47*FMath::Sin(31.71*T));
                    W.Rod(Polar(3.464,T,.0)+FVector(7.*S,.0,11.041),Tip,.81,.061,K%2?Silk:Edge,6);
                }
            }
            if(Painted || Light)
                for(int K=0;K<6;K++)
                    W.Oval({S*(6.61+.713*FMath::Cos(Rad(K/6.))),4.008,10.071+.763*FMath::Sin(Rad(K/6.))},FVector(.341),Stud);
        }
        const int32 Design=Straw?0:Light?1:Dark?2:Painted?3:INDEX_NONE;
        auto Hem=[&](double U,double V)
        {
            const double Angle=(.122+.339*V)+(Rad(1.)-2.*(.122+.339*V))*U;
            const double Fold=FMath::Cos(17.63*Angle+V)*(.133+.476*V);
            const double Flaring=Painted?1.24:Light?.878:1.;
            const double X=FMath::Sin(Angle)*(6.271+5.172*V*Flaring+Fold);
            const double Y=FMath::Cos(Angle)*(4.396+4.153*V*Flaring+Fold);
            const double Back=FMath::Abs(2.*U-1.);
            const double Arc=FMath::Min(1.,Back*2.57);
            double Length=Short?5.641:21.943+2.63*FMath::Square(FMath::Sin(Angle))+.831*FMath::Cos(12.611*Angle);
            if(Straw)Length=16.134-2.*Arc+.872*FMath::Cos(15.*Angle);
            if(Light)Length=24.631-3.612*FMath::Square(Arc)+.72*Fold;
            if(Dark)Length+=((1.-FMath::SmoothStep(0.,.149,Back))*(-5.8)+FMath::Sin(Angle)*2.4);
            if(Painted)Length=20.424+1.655*FMath::Cos((U-.5)*UE_DOUBLE_PI*13.)+.65*Fold;
            return FVector(X,Y-1.716*V,-1.-Length*V);
        };
        for(int I=0;I<72;I++)
        {
            const double U=I/72.,Next=(I+1)/72.;
            for(int K=0;K<12;K++)
            {
                const double V=K/12.,NextV=(K+1)/12.;
                const auto C=Hem(U,V);
                const bool Pattern=I==2 || I==69 || (K==10 && Design!=INDEX_NONE);
                const int First=W.P.Num();
                W.Quad(C,Hem(Next,V),Hem(Next,NextV),Hem(U,NextV),{C.X,C.Y,0.},
                    Pattern?Edge:Silk.Tone(.997f-.017f*K),true);
                if(Design!=INDEX_NONE && I>=22 && I<50)
                {
                    // Same four woven designs as the wearable cloth. Mark
                    // only the outside, leaving the turned lining undecorated.
                    const double Left=4.+Design*2.+(I-22)/28.;
                    const double Right=Left+1./28.;
                    W.Grain[First]={Left,V};W.Grain[First+1]={Right,V};
                    W.Grain[First+2]={Right,NextV};W.Grain[First+3]={Left,NextV};
                }
                if(Design!=INDEX_NONE && K==9)
                    W.Rod(Hem(U,V+.029),Hem(Next,V+.029),.062,.062,Edge,6,false);
                if(I==0 || I==71)
                {
                    const double Trim=I==0?.0:1.;
                    W.Rod(Hem(Trim,V),Hem(Trim,NextV),.182,.178,Edge,7,false);
                }
            }
        }
    }
}

void River::Effigy(const FBianArticle& Item,FHandwork& Out)
{
    const auto& F=Item.Form;
    if(F==TEXT("MoonWheel"))FRiverListening::Carve(Out,1,true);
    else if(F==TEXT("TwinAir"))BianCase::TwinAir(Out);
    else if(F==TEXT("EarCup"))BianCase::EarCup(Out);
    else if(F==TEXT("ServedBowl") || F==TEXT("SplitTally") || F==TEXT("PeelPoise") ||
        Item.Key==TEXT("FirstFare"))BianCase::CounterPiece(Out,Item);
    else if(F==TEXT("Robe"))BianCase::Garment(Out,Item);
    else if(F==TEXT("Blade"))Temper(Out,Item.Key);
    else if(F==TEXT("Sheet") || F==TEXT("Ledger"))BianCase::Paper(Out,Item);
    else if(F==TEXT("Link") || F==TEXT("Coin") || F==TEXT("Bell") || F==TEXT("Mirror") || F==TEXT("Gong") || F==TEXT("Weight"))
        BianCase::Silver(Out,Item);
    else if(F==TEXT("Shoes") || F==TEXT("Whistle") || F==TEXT("Ball") || F==TEXT("Knot") || F==TEXT("Cap") || F==TEXT("Comb"))
        BianCase::Game(Out,Item);
    else if(F==TEXT("Lion") || F==TEXT("Horse") || F==TEXT("Duck") || F==TEXT("Fish") || F==TEXT("Dancer"))
        BianCase::Animal(Out,Item);
    else if(F==TEXT("Cup") || F==TEXT("Vase") || F==TEXT("Seal") || F==TEXT("Jade") ||
        F==TEXT("Flower") || F==TEXT("Powder") || F==TEXT("Cage"))BianCase::Shrine(Out,Item);
}

void FRiverJournal::MakeCache(ARiverEaves& H,FBianCache& C)
{
    using River::FFinish;
    using River::FHandwork;
    const auto* V=Find(C.Key);
    if(!V || (GUsingNullRHI && C.bChest))return;
    FHandwork Base,Lid;
    const bool Long=C.Key==TEXT("MarshBlade"),Folded=C.Key==TEXT("BankMantle");
    FHandwork Piece;
    if(Folded)RiverFind::RainCape(Piece);
    else River::Effigy(*V,Piece);
    if(Piece.P.IsEmpty())return;
    RiverFind::Measure(C,*V,Piece);
    if(GUsingNullRHI)return;
    if(Long)RiverFind::SwordCase(Base,Lid,RiverFind::Trunk(C.Key));
    else if(C.bChest)
    {
        const auto& Box=RiverFind::Trunk(C.Key);
        const FFinish Elm(Box.Wood),Sandal=Elm.Tone(1.36f),Iron(Box.Strap,.47f,.417f);
        const FFinish Brass(0xD4A35B,.574f,.269f),Ink(0x30262B),Casing(Box.Enamel),Pad(Box.Silk);
        Base.Box({0.,.0,6.4},{19.623,31.42,2.291},Elm);
        Base.Box({0.,.0,18.26},{17.531,29.481,10.616},Ink);
        Base.Box({0.,.0,28.382},{17.654,29.671,1.16},Pad);
        for(double S:{-1.,1.})
        {
            for(int I=0;I<4;I++)
            {
                Base.Box({18.97*S,.0,11.251+5.96*I},{1.442,31.331,2.931},I%2?Elm:Sandal);
                Base.Box({.0,30.721*S,11.251+5.96*I},{18.476,1.182,2.931},I%2?Elm:Sandal);
            }
            for(double D:{-1.,1.})
            {
                Base.Box({17.394*S,28.404*D,4.341},{3.872,4.142,4.339},Elm);
                Base.Box({19.495*S,30.451*D,18.36},{1.621,2.083,13.65},Iron);
                Base.Box({20.417*S,20.942*D,19.414},{.627,2.172,13.231},Iron);
                for(int K=0;K<4;K++)Base.Oval({21.15*S,20.942*D,9.013+6.614*K},FVector(.586),Brass);
                Base.Oval({6.45*S,32.042*D,23.831},FVector(1.763),Brass);
            }
            for(double Z:{7.614,31.273})
            {
                Base.Box({.0,S*31.278,Z},{21.461,1.569,.881},Iron);
                Base.Box({S*19.602,.0,Z},{1.859,29.719,.881},Iron);
            }
            Base.Wire({{-6.34,32.513*S,23.838},{-6.34,35.33*S,19.718},{6.34,35.33*S,19.718},{6.34,32.513*S,23.838}},.841,Brass,10);
        }
        Base.Box({-20.83,.0,25.937},{.611,3.843,5.57},Brass);
        Base.Box({-21.71,.0,26.093},{.471,2.291,3.341},Ink);
        // Local origin lies on the back edge; the negative-X front swings upward.
        for(int K=0;K<6;K++)Lid.Box({-20.84,-26.586+10.667*K,4.092},{20.917,5.281,3.718},K%2?Sandal:Elm);
        Lid.Box({-20.84,.0,7.845},{19.988,30.947,1.091},Casing);
        Lid.Box({-20.84,.0,.719},{21.451,32.792,.774},Iron);
        for(double S:{-1.,1.})
        {
            Lid.Box({-20.84,S*20.941,8.807},{21.243,2.176,.835},Iron);
            Lid.Box({-41.888,S*20.941,4.319},{.637,2.176,4.843},Iron);
            for(int K=0;K<6;K++)Lid.Oval({-37.681+6.61*K,S*20.941,9.712},FVector(.634),Brass);
            Lid.Rod({.0,20.938*S-3.,.0},{.0,20.938*S+3.,.0},1.216,1.216,Brass);
        }
        Lid.Box({-42.041,.0,4.412},{.912,4.181,4.347},Brass);
        Lid.Hoop({-42.97,.0,1.784},2.191,.827,Brass,16,FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI));
        Lid.Box({-20.84,.0,9.204},{6.841,6.841,.574},Brass,FQuat(FVector::ZAxisVector,UE_DOUBLE_PI*.25));
        Lid.Box({-20.84,.0,9.718},{5.831,5.831,.32},Ink,FQuat(FVector::ZAxisVector,UE_DOUBLE_PI*.25));
        BianCase::Glyph(Lid,Box.Mark,{-20.84,.0,10.156},{.0,8.619,.0},{8.619,.0,.0},Brass);
        RiverFind::Lacquer(Base,Lid,Box);
    }
    else RiverFind::Place(Base,C.Key);
    C.Base=Base.Make(&H,H.GetRootComponent());
    C.Base->SetWorldLocationAndRotation(C.Origin,FRotator(0.,C.Facing,0.));
    // Keep boots outside the wood. Small ornaments, handles and tassels
    // remain clear of traversal and of the closing camera.
    auto* Body=River::Movable<UBoxComponent>(&H,C.Base);
    const double Depth=C.bChest?20.6:14.9;
    const double Width=Long?74.74:C.bChest?31.8:FMath::Clamp(FBox(Base.P).GetExtent().Y-2.4,15.,29.);
    const double Height=C.bChest?19.85:14.872;
    Body->SetBoxExtent({Depth,Width,Height});
    Body->SetRelativeLocation(FVector(0.,0.,Height));
    Body->SetCollisionObjectType(ECC_WorldDynamic);
    Body->SetCollisionResponseToAllChannels(ECR_Ignore);
    Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    if(C.bChest)
    {
        C.Lid=Lid.Make(&H,C.Base);
        C.Lid->SetRelativeLocation({20.84,0.,32.122});
    }
    RiverFind::ReadingLight(&H,C.Base,C.Key);
    C.Relic=Piece.Make(&H,C.Base);
    C.Relic->SetRelativeTransform(C.Mounted);
    if(C.bChest)C.Relic->SetVisibility(false);
    FHandwork Gleam;
    const FFinish Light(FLinearColor(4.3f,2.721f,.694f),.031f,.55f);
    Gleam.Oval(FVector::ZeroVector,{1.573,1.573,3.32},Light);
    for(double D:{-1.,1.})
    {
        Gleam.Rod(FVector::ZeroVector,{.0,4.42*D,.0},.91,.037,Light);
        Gleam.Rod(FVector::ZeroVector,{.0,.0,7.59*D},.93,.037,Light);
    }
    C.Shine=Gleam.Make(&H,C.Base);
    C.Shine->SetCastShadow(false);
    C.Shine->SetVisibility(false);
}
