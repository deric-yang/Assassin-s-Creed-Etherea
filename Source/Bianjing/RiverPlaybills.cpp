#include "RiverJournal.h"
#include "RiverAssets.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

// Two wall-mounted signs around the fair. Local Y faces the street. Keep
// the backs flush with the existing brickwork and the paper below the
// overhanging roof. Neither the boards nor the silks occupy floor space.
namespace
{
    using River::FHandwork;
    using River::FFinish;

    const FFinish Ebony(0x291F1B), Lacquer(0x702C20), Elm(0xB37947), Charcoal(0x282425);
    const FFinish Gilt(0xEEC779,.38f,.39f), OldBrass(0xB38849,.54f,.42f);
    const FFinish Dust(0xAD8859), Rice(0xEADAB2), Rose(0xC93D28), Indigo(0x235E67), Sage(0x72907C);

    struct FSheet
    {
        FHandwork Print;
        // Lay thin paper cutouts on a shared backboard, in centimetres.
        void Strip(double X,double H,double Y,double Width,double Height,const FFinish& Dye,double Roll=0.)
        {
            Print.Box({X,Y,H},{Width*.5,.12,Height*.5},Dye,
                FQuat(FVector::YAxisVector,FMath::DegreesToRadians(Roll)));
        }
        void Stamp(double X,double H,double Y,double W,double R,const FFinish& Dye,int32 Count=20,double Roll=0.)
        {
            const FVector Centre(X,Y,H);
            const double A=FMath::DegreesToRadians(Roll);
            const FVector U(FMath::Cos(A)*W,0.,-FMath::Sin(A)*W);
            const FVector V(FMath::Sin(A)*R,0.,FMath::Cos(A)*R);
            FVector Last=Centre+U;
            for(int32 I=1;I<=Count;++I)
            {
                const double T=I*(2.*UE_DOUBLE_PI)/double(Count);
                const FVector Next=Centre+U*FMath::Cos(T)+V*FMath::Sin(T);
                Print.Triangle(Centre,Last,Next,FVector::YAxisVector,Dye);
                Last=Next;
            }
        }
        void Nail(double X,double H,double Y)
        {
            Print.Oval({X,Y,H},{1.32,.59,1.32},OldBrass,8,4);
        }

        // A sprig in rubbed gold crosses the dark centre. Keep it
        // quieter than the face of the person in front of the sign.
        void Sprig()
        {
            const FFinish Bark(0x815635,.21f), Bud(0xB37748,.21f);
            Print.Rod({-56.,2.8,114.},{-21.,2.8,132.},1.27,.88,Bark,5);
            Print.Rod({-21.,2.8,132.},{-12.,2.88,159.},.87,.64,Bark,5);
            Print.Wire({{-12.,2.88,159.},{3.,2.88,168.},{24.,2.88,198.}},.52,Bark,5);
            Print.Wire({{-45.,2.88,120.},{-43.,2.88,148.},{-49.,2.88,160.}},.64,Bark,5);
            Print.Wire({{-21.,2.88,132.},{7.,2.88,146.},{32.,2.88,145.}},.57,Bark,5);
            Print.Wire({{-15.,2.88,151.},{-24.,2.88,175.},{-40.,2.88,188.}},.44,Bark,5);
            Print.Wire({{6.,2.88,171.},{30.,2.88,177.}},.47,Bark,5);
            int32 Index=0;
            for(auto Tip : {FVector2D(-47.,160.),FVector2D(-43.,136.),FVector2D(-39.,188.),
                 FVector2D(-14.,159.),FVector2D(3.,143.),FVector2D(30.,146.),FVector2D(28.,177.),
                 FVector2D(22.,195.),FVector2D(11.,181.),FVector2D(-20.,132.)})
            {
                const double Size=Index==3?5.2:Index%2?2.61:3.88;
                for(int I=0;I<5;++I)
                {
                    const double A=I*UE_DOUBLE_PI*.4+Index;
                    Stamp(Tip.X+Size*FMath::Sin(A),Tip.Y+Size*FMath::Cos(A),3.64,
                        Size*.703,Size*.92,Bud.Tone(1.27f-.118f*I),7,FMath::RadiansToDegrees(A));
                }
                Stamp(Tip.X,Tip.Y,3.84,Size*.59,Size*.6,Lacquer,8);
                ++Index;
            }
        }

        // A peony cut from concentric, slightly offset rows of crepe.
        void Flower(double X,double H,double Y,double Size)
        {
            for(int Ring=0;Ring<3;++Ring)
            {
                const int Count=9-2*Ring;
                for(int I=0;I<Count;++I)
                {
                    const double A=I*(2.*UE_DOUBLE_PI)/double(Count)+.49*Ring;
                    const double L=(.58-.165*Ring)*Size;
                    Stamp(X+L*FMath::Sin(A),H+L*FMath::Cos(A),Y+.16*Ring,
                        (.285-.042*Ring)*Size,(.42-.072*Ring)*Size,
                        Ring==0?Lacquer:Ring==1?Rose:FFinish(0xEB8054),10,FMath::RadiansToDegrees(A)-7.);
                }
            }
            Stamp(X,H,Y+.52,.171*Size,.164*Size,Gilt,13);
        }

        // The circular paper and its braided strap remain when the
        // troupe disperses. A gong takes the place of the players.
        void Players(const FString& Leaf)
        {
            const bool Gone=Leaf==TEXT("gong"), Silent=Leaf==TEXT("still");
            const bool Duet=Leaf==TEXT("twice"),Again=Leaf==TEXT("loop");
            constexpr double X=-107.,Z=158.;
            Stamp(X,Z,2.51,43.,43.,Lacquer,36);
            Stamp(X,Z,2.66,41.,41.,Gilt,36);
            Stamp(X,Z,2.81,39.82,39.82,Gone?Ebony:Rice,36);
            if(Gone)
            {
                Stamp(X,Z,3.,29.,29.,OldBrass,33);
                Stamp(X,Z,3.15,27.,27.,Gilt,32);
                Stamp(X,Z,3.31,24.,24.,Dust,32);
                Print.Oval({X,3.96,Z},{12.81,1.57,12.81},OldBrass,22,9);
                Strip(X+22.,Z-10.,3.52,2.,44.,Elm,-18.);
                Stamp(X+14.7,Z+11.,3.78,5.61,5.61,Rose,13);
            }
            else
            {
                for(double S:{-1.,1.})
                {
                    Stamp(X+26.*S,Z-7.,3.,4.82,13.,Indigo,10,29.*S);
                    Stamp(X+21.*S,Z+3.,3.,5.5,12.83,Sage,11,-17.*S);
                }
                if(!Silent)Flower(X,Z+4.,3.31,Again?13.1:21.7);
                if(Again)Flower(X-13.,Z-13.,3.38,6.6);
                for(double S:{-1.,1.})
                {
                    if(Silent)
                    {
                        // Two shoes, curled paper toes and silk ties.
                        Stamp(X+S*10.8,Z-2.,3.24,7.92,18.3,Charcoal,16,17.*S);
                        Stamp(X+S*11.1,Z+.7,3.42,7.,15.94,Rose,16,17.*S);
                        Stamp(X+S*9.,Z-5.,3.54,4.9,7.54,Rice,13,17.*S);
                        Stamp(X+S*14.,Z+12.,3.6,4.2,7.68,Indigo,13,42.*S);
                        Flower(X+12.*S,Z+4.,3.72,4.49);
                    }
                    else
                    {
                        const auto Silk=S<0.||!Duet?Rose:Indigo;
                        Strip(X+S*14.,Z-21.,4.05,22.,6.6,Silk,-33.*S);
                        Strip(X+S*7.,Z-28.,4.32,15.7,5.8,Duet?Silk:Lacquer,21.*S);
                    }
                }
            }
            // Number of pegs in use and the colour of the sleeves
            // change with the company. A vacant peg is left in place.
            for(int I=0;I<5;++I)
            {
                const double A=57.+I*24.;
                Nail(A,199.,2.75);
                // The unfaded rectangles left by the cloth become
                // visible again when the actors take their ribbons away.
                Strip(A,156.,2.19,17.8,67.,FFinish(0x4C3827));
                if(Gone || (Again && I!=2) || (Duet && I!=1 && I!=3))continue;
                const double Low=(Again?95.:120.)+FMath::Sin(I*2.56)*4.;
                Strip(A,(Low+198.)*.5,2.51,1.2,198.-Low,OldBrass);
                const auto Ink=Silent?Rice:(Duet?I<2:I%2==0)?Rose:Indigo;
                const double Top=188.,Height=Top-Low;
                const double Y=Again?4.84:2.79;
                Strip(A,(Low+Top)*.5,Y,17.,Height,Ink);
                Strip(A,Low+6.,Y+.39,17.2,2.9,Gilt);
                Stamp(A,Top-11.,Y+.33,6.36,6.36,Silent?Indigo:Rice,4);
                Stamp(A,Top-11.,Y+.52,3.2,3.2,Silent?Rice:Ink,4);
                for(double Side:{-1.,1.})
                {
                    Strip(A+Side*7.,(Low+Top)*.5,Y+.32,.48,Height-4.,Dust);
                    Strip(A+Side*2.,Low+14.,Y+.31,1.72,5.6,Ink.Tone(.54f),Side*38.);
                }
                for(int J=-2;J<=2;++J)
                    Strip(A+3.54*J,Low-2.36,Y+.28,1.53,6.41+2.66*(2.-FMath::Abs(J)),Ink.Tone(1.f+J*.12f));
            }
        }

        void Score(const FString& Leaf)
        {
            const bool Empty=Leaf==TEXT("loud"), Closed=Leaf==TEXT("dry");
            const bool Paired=Leaf==TEXT("pass"), Left=Leaf==TEXT("free");
            // Hide strips, stitched seams and six leather panels.
            const double BallX=Left?-129.:-98.;
            Stamp(BallX,160.,2.48,31.,31.,Ebony,32);
            Stamp(BallX,160.,2.69,29.8,29.8,Dust,32);
            for(int I=0;I<6;++I)
            {
                const double A=I*UE_DOUBLE_PI/3.;
                Stamp(BallX+20.*FMath::Sin(A),160.+20.*FMath::Cos(A),2.88,
                    9.54,8.71,I%2?Indigo:Rice,5,FMath::RadiansToDegrees(A));
            }
            Stamp(BallX,160.,3.01,10.,10.,Lacquer,6);
            Stamp(BallX,160.,3.17,5.,5.,Gilt,6);
            for(int I=0;I<2;++I)
            {
                const double Height=I==0?177.:137.;
                Strip(69.,Height,2.67,161.,2.1,Elm);
                Strip(69.,Height+.46,2.92,161.,.66,Gilt);
                for(double End:{-8.,146.})Nail(End,Height,3.11);
                if(Empty)continue;
                for(int K=0;K<7;++K)
                {
                    const int Apart=Paired?4:Closed?0:Left?(I?2:4):(I?3:1);
                    const double At=7.+16.*K+(K<Apart?0.:23.);
                    const FFinish Colour=Closed?Dust:(Paired?(K+I)%2:I)?Indigo:Rose;
                    Print.Oval({At,3.61,Height},{6.4,1.46,13.},Colour,12,7);
                    Strip(At,Height,5.14,2.02,19.,Gilt);
                }
            }
            if(Closed)Strip(64.,158.,5.6,5.9,115.,Rice,-43.);
            if(Empty)
            {
                for(int I=0;I<3;++I)
                {
                    // Refund slips. Each has the tally cut in two by
                    // the countermark, and two square-hole cash rubbings.
                    const double X=24.+I*38.;
                    const double Angle=I==1?-4.3:I==2?7.5:3.;
                    const double Drift=FMath::Tan(FMath::DegreesToRadians(Angle));
                    const double H=160.+(I==1?-3.:2.);
                    Strip(X,H,3.05,24.,65.,I==1?Rice:Rice.Tone(.887f),Angle);
                    for(double Side:{-1.,1.})
                    {
                        Strip(X+10.*Side,H,3.34,.75,61.,Lacquer,Angle);
                        Strip(X+30.*Side*Drift,H+30.*Side,3.36,19.8,.85,Lacquer,Angle);
                        const double Z=Side>0.?17.:6.;
                        const double At=X+Z*Drift+3.3*Side;
                        Stamp(At,H+Z,3.46,6.4,6.4,Ebony,16);
                        Stamp(At,H+Z,3.57,5.2,5.2,OldBrass,16);
                        Strip(At,H+Z,3.75,4.2,4.2,Ebony,Angle);
                        Strip(At,H+Z,4.03,2.6,2.6,Rice,Angle);
                    }
                    for(int Row=0;Row<3;++Row)
                    {
                        const double Z=-6.-Row*3.2;
                        Strip(X+Z*Drift-1.5*Row,H+Z,3.32,15.-Row*3.,1.5,Charcoal,Angle);
                    }
                    const double Seal=X-21.*Drift+3.3;
                    Strip(Seal,H-21.,3.46,10.,10.,Lacquer,Angle-8.);
                    Strip(Seal,H-21.,3.76,8.,8.,Rose,Angle-8.);
                    for(double S:{-2.,2.})
                        Strip(Seal+S,H-21.,4.05,1.07,5.,Rice,Angle-8.);
                    Nail(X+28.*Drift,H+28.,3.69);
                }
            }
        }
    };

    void Hang(ARiverEaves& Hall,UProceduralMeshComponent* Frame,bool Troupe)
    {
        FSheet Case;
        FHandwork Paper;
        // Mortised stiles, a drip rail, narrow planks, and a gilt line.
        for(int I=0;I<18;++I)
        {
            const double X=(I-8.5)*18.6;
            Case.Print.Box({X,1.,157.},{9.23,1.,54.},
                (Troupe?Ebony:FFinish(0x313B38)).Tone(.94f+.076f*FMath::Sin(3.8f*I)));
        }
        FRandomStream Patina(Troupe?7137:9413);
        for(int I=0;I<214;++I)
        {
            const double X=Patina.FRandRange(-164.f,164.f);
            const double H=Patina.FRandRange(114.f,201.f);
            const double Length=Patina.FRandRange(.7f,6.9f);
            const double Width=Patina.FRandRange(.14f,.55f);
            Case.Print.Triangle({X,2.033,H-Length},{X+Width,2.033,H+Length},
                {X-Width*.66,2.033,H-.18*Length},FVector::YAxisVector,
                (I%3==0?Elm:Charcoal).Tone(I%3==0?.31f:1.2f));
        }
        for(double End:{-1.,1.})
        {
            for(int I=0;I<29;++I)
            {
                const double X=-161.+11.5*I;
                Case.Stamp(X,157.+End*49.,2.27,3.61,1.91,OldBrass,4);
                Case.Stamp(X,157.+End*49.,2.35,1.55,.82,Ebony,4);
            }
            for(int I=0;I<81;++I)
            {
                const double X=Patina.FRandRange(-162.f,162.f);
                const double H=157.+End*Patina.FRandRange(53.1f,56.2f);
                Case.Strip(X,H,4.15,Patina.FRandRange(.71f,6.f),.32,I%2?Ebony:Elm);
            }
        }
        if(Troupe)Case.Sprig();
        for(double S:{-1.,1.})
        {
            const double Height=157.+S*56.;
            Case.Print.Box({0.,2.,Height},{174.,2.01,3.52},Lacquer);
            Case.Strip(0.,Height+S*1.3,4.24,349.,.81,OldBrass);
            Case.Print.Box({169.*S,2.,157.},{3.5,1.91,60.},Elm);
            Case.Strip(165.*S,157.,3.94,1.07,107.,Gilt);
            for(double Z:{101.,213.})
            {
                Case.Strip(169.*S,Z,4.47,10.,9.2,Ebony);
                Case.Nail(169.*S,Z,4.81);
            }
            // A backlit silk plaque with an inset lattice. Kept shallow
            // so that it does not catch the lens along a wall.
            const double X=202.*S;
            Case.Print.Box({X,1.1,164.},{24.,1.1,42.},Lacquer);
            Paper.Box({X,2.55,164.},{20.7,.21,38.7},Rice);
            for(double K:{-1.,1.})
            {
                Case.Strip(X+K*20.,164.,3.21,1.47,79.,Ebony);
                Case.Strip(X+K*16.8,164.,3.21,.71,76.,OldBrass);
                for(double Row:{-1.,1.})
                {
                    Case.Strip(X,164.+Row*37.,3.13,40.86,2.2,Ebony);
                    Case.Strip(X+13.2*K,164.+Row*30.5,3.73,2.3,18.3,Ebony,-45.*K*Row);
                }
                Case.Strip(X,164.+K*15.,3.74,2.,15.,Ebony);
                Case.Strip(X+K*7.7,164.,3.85,2.,18.2,Ebony,90.);
                Case.Strip(X,164.+K*41.,3.84,53.,3.,Elm);
                Case.Print.Box({X,1.84,164.+K*45.},{17.,1.9,1.3},Ebony);
            }
            Case.Stamp(X,164.,3.94,10.6,10.6,Ebony,8,22.5);
            Case.Stamp(X,164.,4.09,8.8,8.8,OldBrass,8,22.5);
            Case.Stamp(X,164.,4.28,6.6,6.6,Troupe?Rose:Indigo,4);
            for(int I=-1;I<=1;++I)
            {
                const double Hook=X+I*11.;
                Case.Strip(Hook,108.,2.44,1.4,19.,Ebony);
                Case.Nail(Hook,103.,3.);
                Case.Strip(Hook,92.,2.66,3.2,14.+double(I==0)*8.,Troupe?Rose:Sage);
            }
            auto* Glow=NewObject<UPointLightComponent>(&Hall);
            Hall.AddInstanceComponent(Glow);
            Glow->SetupAttachment(Frame);
            Glow->SetMobility(EComponentMobility::Movable);
            Glow->SetRelativeLocation({X-26.*S,59.,172.});
            Glow->SetCastShadows(false);
            Glow->SetIntensityUnits(ELightUnits::Candelas);
            Glow->SetLightColor(FLinearColor(1.f,.673f,.398f));
            Glow->SetAttenuationRadius(293.f);
            Glow->SetSourceRadius(39.f);
            Glow->SetIntensity(Troupe?8.3f:9.6f);
            Glow->SetVolumetricScatteringIntensity(0.f);
            Glow->SetIndirectLightingIntensity(0.f);
            Glow->MaxDrawDistance=2050.f;
            Glow->MaxDistanceFadeRange=390.f;
            Glow->RegisterComponent();
        }
        // Soft light returned by the wet paving on the open side of
        // the alley. The wall lamps are behind the listener. Limit the
        // return to the same character layer as the conversation fill.
        auto* Return=NewObject<UPointLightComponent>(&Hall);
        Hall.AddInstanceComponent(Return);
        Return->SetupAttachment(Frame);
        Return->SetMobility(EComponentMobility::Movable);
        Return->SetRelativeLocation({-58.,Troupe?183.:515.,186.});
        Return->SetLightingChannels(false,false,true);
        Return->SetCastShadows(false);
        Return->SetLightColor(FLinearColor(1.f,.884f,.719f));
        Return->SetIntensityUnits(ELightUnits::Candelas);
        Return->SetSourceRadius(57.f);
        Return->SetAttenuationRadius(241.f);
        Return->SetIntensity(Troupe?1.27f:2.17f);
        Return->SetVolumetricScatteringIntensity(0.f);
        Return->SetIndirectLightingIntensity(0.f);
        Return->MaxDrawDistance=1430.f;
        Return->MaxDistanceFadeRange=271.f;
        Return->RegisterComponent();
        Case.Print.Apply(Frame);
        auto* Silk=Paper.Make(&Hall,Frame);
        Silk->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_HoneySilk")));
        Silk->SetCastShadow(false);
        Silk->SetCullDistance(3600.f);
    }
}

void FBianTrace::Post(ARiverEaves& Hall,const FBianDetail& Page)
{
    const bool Troupe=Body==TEXT("TracePit");
    if(GUsingNullRHI || (!Troupe && Body!=TEXT("TraceReedCup")))return;
    if(!Bill)
    {
        // At the rear entrance to the stage and under the western
        // watch stairs. Front faces of Limit_Lane and Wall_RammedCore.
        auto* Frame=River::Movable<UProceduralMeshComponent>(&Hall,Hall.GetRootComponent());
        Frame->SetWorldLocationAndRotation(Troupe?FVector(3542.,-8870.,0.):FVector(5350.,-2417.,0.),
            FRotator(0.,Troupe?0.:90.,0.));
        Frame->SetCastShadow(false);
        Frame->SetCullDistance(3600.f);
        Hang(Hall,Frame,Troupe);
        Bill=River::Movable<UProceduralMeshComponent>(&Hall,Frame);
        Bill->SetCastShadow(false);
        Bill->SetCullDistance(3600.f);
    }
    // Same source of truth as the clue at the original meeting place.
    // The old board comes back at once on retelling or loading a save.
    FSheet Sheet;
    for(const auto& Leaf:Leaves)
    {
        if(Leaf.Value.Mesh!=Page.Mesh)continue;
        if(Troupe)Sheet.Players(Leaf.Key);
        else Sheet.Score(Leaf.Key);
        Sheet.Print.Apply(Bill);
        break;
    }
}
