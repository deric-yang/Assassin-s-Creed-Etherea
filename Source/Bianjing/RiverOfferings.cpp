#include "RiverEaves.h"
#include "RiverAssets.h"
#include "RiverJoinery.h"
#include "RiverRitual.h"
#include "RiverFoundry.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Misc/App.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
    using River::FHandwork;
    using River::FFinish;
    const FFinish Brass(0xc39a53,.66f,.35f),Dark(0x37251e),Cord(0x9a3926),
        Lacquer(0x913a24,.12f,.26f),Gold(0xffd18a,.48f,.3f),Bamboo(0xd8ae66);
    const FVector Upright(0,0,1);
    void CarveLeaf(FHandwork& H,const FTransform& Frame,bool Polished)
    {
        const FFinish Oxide(0x254039,.51f,.48f),Cast(0x845a32,.58f,.38f);
        const auto Metal=Polished?FFinish(0xc48945,.47f,.29f):FFinish(0x577567,.50f,.47f);
        const auto Edge=Polished?Gold:Brass.Tone(.72f);
        const auto R=Frame.GetRotation();
        auto At=[&](double X,double Z,double Relief){return Frame.TransformPosition(FVector(X,-Relief,Z));};
        H.Box(At(0.,0.,-.12),{17.13,.51,9.98},Oxide,R);
        for(int I:{-1,1})
        {
            H.Box(At(0.,9.17*I,.61),{16.92,.24,.43},Cast,R);
            H.Box(At(I*16.38,0.,.57),{.29,.27,9.49},Cast,R);
            for(int K:{-1,1})H.Oval(At(I*15.45,K*7.77,.73),{.49,.36,.49},Edge,8,4,R);
        }
        // Chase a plump central lotus petal and two narrow turned leaves.
        for(int Wing=-1;Wing<=1;++Wing)
        {
            auto P=[&](double T,double U)
            {
                const double Fold=FMath::Pow(FMath::Max(.0001,FMath::Sin(T*UE_DOUBLE_PI)),.69);
                const double X=Wing*(1.2+T*13.46)+U*Fold*(Wing?4.34:7.89);
                const double Z=-8.62+(Wing?14.75:17.31)*T-U*Wing*Fold*2.56;
                const double Y=(Wing?.68:1.84)+Fold*(.35+(Wing?.59:.81)*(1.-U*U));
                return At(X,Z,Y);
            };
            for(int Row=0;Row<14;++Row)
            {
                const double A=Row/14.,B=(Row+1)/14.;
                for(int J=-5;J<5;++J)
                {
                    const double C=J/5.,D=(J+1)/5.;
                    H.Quad(P(A,C),P(A,D),P(B,D),P(B,C),R.RotateVector({0.,-1.,0.}),
                        Metal.Tone((Wing?.72f:1.f)*(J%2?.93f:1.f)));
                }
                for(double U:{-1.,1.})H.Rod(P(A,U),P(B,U),.19,.19,Edge,5,false);
                if(Wing || !Polished)H.Rod(P(A,0.),P(B,0.),.17,.13,Edge,5,false);
            }
        }
        if(!Polished)return;
        // The fourth string ends halfway up the instrument. At a grazing
        // angle the inlay catches the lamp before the writing appears.
        H.Oval(At(0.,-2.66,3.04),{3.29,.32,3.36},Dark,14,6,R);
        H.Oval(At(0.,-2.71,3.29),{2.79,.23,2.88},Bamboo,14,6,R);
        H.Box(At(0.,2.64,3.05),{.97,.38,3.64},Dark,R);
        H.Quad(At(-2.79,-1.85,3.489),At(2.79,-1.85,3.489),At(.92,1.78,3.45),
            At(-.92,1.78,3.45),R.RotateVector(-FVector::YAxisVector),Bamboo);
        for(double I:{-1.,1.})H.Rod(At(2.79*I,-1.85,3.491),At(.921*I,1.78,3.47),.115,.083,Gold,7);
        for(int J=0;J<4;++J)
        {
            const double X=(J-1.5)*.453;
            H.Rod(At(X,-4.41,3.68),At(X,J==3?.0:5.76,3.68),.117,.073,J==3?Cord:Gold,6);
            H.Rod(At(0.,3.27+.71*J,3.18),At(J%2?-1.74:1.74,3.27+.71*J,3.18),.16,.29,Gold,7);
        }
        H.Box(At(0.,-4.43,3.57),{1.93,.2,.26},Lacquer,R);
        H.Hoop(At(-9.8,.41,2.19),2.24,.48,Gold,19,R*FQuat(FVector::ForwardVector,UE_DOUBLE_HALF_PI));
        H.Oval(At(-9.8,.41,2.08),{1.84,1.66,1.84},Brass,14,7,R);
    }
    void Lots(FHandwork& H,FVector C)
    {
        H.Turn(C,{{0,0,-10},{4.4,4.4,-10},{5.1,5.1,-9},{5.45,5.45,10},{4.94,4.94,10},{4.94,4.94,3.},{0,0,3}},Lacquer,22);
        for(double Z:{-8.8,-4.9,7.,9.7})H.Hoop(C+Upright*Z,5.24,.29,Brass);
        for(int I=0;I<21;++I)
        {
            const FVector Q=FRotator(0.,I*137.45,0).Vector();
            const FVector A=C+Q*(.43+.128*I)+Upright*1.98;
            const FVector B=A+Q*(1.+I*.092)+Upright*(16.+(I%6));
            H.Rod(A,B,.53,.64,Bamboo,5);
            H.Rod(B,B+Upright*1.32,.63,.6,I%2?Lacquer:Dark,5);
        }
    }
    void Drawer(FHandwork& H,FVector At,double Wide,double Deep)
    {
        for(int I:{-1,1})for(int K:{-1,1})
        {
            const auto A=At+FVector((Wide-8.)*I,(Deep-7.)*K,0.);
            H.Box(A+Upright*40.,{3.45,3.45,40.},Dark);
            H.Box(A+Upright*6.,{3.53,3.53,1.9},Brass);
        }
        H.Box(At+Upright*70.,{Wide-6,Deep-5,7},0x5b3122);
        H.Box(At+Upright*80.,{Wide,Deep,3},0x733d29);
        H.Box(At+Upright*83.,{Wide-3.,Deep-1.,.55},0x253448);
        H.Box(At+FVector(0,-Deep+.89,57.),{Wide-3.,.7,26.},0x293d53);
        H.Box(At+FVector(0,-Deep,34.),{Wide-3.,.48,1.},Bamboo);
    }
    void DiviningBoard(FHandwork& H,FVector At,FQuat Q,double Ratio)
    {
        auto V=[&](double X,double Y,double Z){return At+Ratio*Q.RotateVector({X,Y,Z});};
        auto Disc=[&](double X,double Y,double Z,double R,FFinish C)
        {
            H.Rod(V(X,Y,Z),V(X,Y,Z+.23),R*Ratio,R*Ratio,C,56);
        };
        Disc(0,0,-1.7,32.,Dark);
        H.Rod(V(0,0,-1.5),V(0,0,0),31.3*Ratio,31.3*Ratio,0x1a171a,8);
        for(double R:{13.,28.,31.})H.Hoop(V(0,0,.4),R*Ratio,.46*Ratio,Brass,48,Q);
        const FFinish Light(0xebdcb9);
        const FFinish Jet(0x14161d);
        for(int32 I=0;I<40;++I)
        {
            double A=I*UE_DOUBLE_PI/40.,B=(I+1)*UE_DOUBLE_PI/40.;
            H.Triangle(V(0,0,.31),V(FMath::Cos(A)*12.34,FMath::Sin(A)*12.34,.31),
                V(FMath::Cos(B)*12.34,FMath::Sin(B)*12.34,.31),Q.GetAxisZ(),I<20?Light:Jet);
        }
        Disc(-6.17,0,.36,6.17,Jet);Disc(6.17,0,.36,6.17,Light);
        Disc(-6.17,0,.66,1.54,Light);Disc(6.17,0,.66,1.54,Jet);
        const int32 Series[]={7,3,5,1,0,4,2,6};
        for(int I=0;I<8;++I)
        {
            FQuat R=Q*FQuat(Upright,UE_DOUBLE_PI*I/8.);
            for(int K=0;K<3;++K)
            {
                const bool Whole=Series[I]&(1<<K);
                for(int J=0;J<(Whole?1:2);++J)
                {
                    const auto C=At+Ratio*R.RotateVector({Whole?0.:(J?3.97:-3.97),16.5+K*4.,.65});
                    H.Box(C,FVector(Whole?6.99:2.99,1.05,.43)*Ratio,Gold,R);
                }
            }
        }
    }
}
void ARiverEaves::Articles()
{
    // Two low candles and a paper lantern, on the lectern and reading wall.
    if(FApp::CanEverRender())
    {
        auto Lamp=[&](FVector At,float Wick,float Reach,FLinearColor Colour)
        {
            auto* L=NewObject<UPointLightComponent>(this);
            AddInstanceComponent(L);
            L->SetupAttachment(RootComponent);
            L->SetMobility(EComponentMobility::Movable);
            L->SetCastShadows(false);
            L->SetAttenuationRadius(Reach);
            L->SetLightColor(Colour);
            L->SetIntensity(Wick);
            L->SetSourceRadius(22.f);
            L->RegisterComponent();
            L->SetWorldLocation(At);
        };
        Lamp({-7071.,-13030.,287.},217.f,357.f,{1.f,.762f,.509f});
        Lamp({-7334.,-13021.,277.},94.f,303.f,{1.f,.633f,.424f});
        Lamp({-7713.,-13314.,346.},68.f,331.f,{1.f,.711f,.394f});
        // A pair of paper lamps bracketing the belfry door. Each light ends
        // at its own bay, avoiding another shadow pass on the hillside.
        Lamp({-16447.2,-9245.7,1814.},306.f,383.f,{1.f,.674f,.366f});
        Lamp({-16740.8,-9245.7,1814.},235.f,350.f,{1.f,.724f,.531f});
    }
    if(auto Plan=River::Read(TEXT("Precincts")))
    {
        for(const auto& Row:Plan->GetArrayField(TEXT("statues")))
        {
            const auto& R=Row->AsArray();
            const auto Key=R[0]->AsString();
            auto* Skin=River::Asset<UStaticMesh>(TEXT("Shrine/")+Key+TEXT("/SM_")+Key);
            if(!Skin)continue;
            auto* Form=River::Movable<UStaticMeshComponent>(this,RootComponent);
            Form->SetStaticMesh(Skin);
            const double Height=100.*R[5]->AsNumber();
            const auto B=Skin->GetBoundingBox();
            const double Scale=Height/(B.Max.Z-B.Min.Z);
            const FVector At(R[1]->AsNumber()*100.,R[2]->AsNumber()*100.,R[3]->AsNumber()*100.+60.55);
            const FRotator Yaw(0.,R[4]->AsNumber(),0.);
            const FVector Origin(B.GetCenter().X,B.GetCenter().Y,B.Min.Z);
            Form->SetWorldTransform(FTransform(Yaw,At-Yaw.RotateVector(Origin*Scale),FVector(Scale)));
            Form->SetLightingChannels(true,false,true);
            Images.Add(Form);
        }
        for(const auto& Row:Plan->GetArrayField(TEXT("burners")))
        {
            const auto& R=Row->AsArray();
            Braziers.Add(100.*FVector(R[0]->AsNumber(),R[1]->AsNumber(),R[2]->AsNumber()));
        }
    }
    FHandwork Fragrance,Draw,Drink,Leaf,Chest;
    for(int I=-1;I<2;++I)
    {
        const FVector K(I*1.15,0.,-11.),U(I*2.74,0.,29.-I);
        Fragrance.Rod(K,U,.48,.48,0xb88a47,7);
        Fragrance.Rod(U,U+Upright*1.13,.54,.49,FFinish(FLinearColor(6.8f,.61f,.086f)),7);
    }
    Lots(Draw,{0,0,0});
    Drink.Turn({0,0,0},{{0,0,-4},{3.2,3.2,-4},{3.3,3.3,-3},{5.8,5.8,1.},{7.,7.,4.},
        {6.6,6.6,4.1},{6.,6.,2.},{0,0,-3.}},0x90b5a6,28);
    Drink.Rod({0.,0.,2.},{0,0,2.8},6.11,6.36,0x9b6535,28);
    Leaf.Box({0,0,0},{10,13.6,.64},0xe8d3aa,FQuat(FVector::ForwardVector,.33));
    for(int I=0;I<7;++I)
    {
        Leaf.Box({-7.+2.21*I,0.,.87},{.51,7.2-(I%3),.16},Dark,FQuat(FVector::ForwardVector,.33));
    }
    Sticks=Fragrance.Make(this,RootComponent);
    Crane=Draw.Make(this,RootComponent);
    Cup=Drink.Make(this,RootComponent);
    InkPad=Leaf.Make(this,RootComponent);
    for(auto* P:{Sticks.Get(),Crane.Get(),Cup.Get(),InkPad.Get()})P->SetVisibility(false);
    FHandwork Petals,Slide,Lid;
    using Lily=River::Ritual::FLotus;
    const Lily StartLock(0.);
    for(int J:{-2,-1,1,2})CarveLeaf(Petals,StartLock.Rail(J,Lily::Radius),false);
    CarveLeaf(Slide,FTransform::Identity,true);
    const auto Mount=Lily::Centre();
    for(int I:{-1,1})
    {
        Petals.Box(Mount+FVector(16.21*I,-285.6,-.21),{.89,12.34,10.36},Lacquer);
        Petals.Box(Mount+FVector(12.1*I,-287.,-7.97),{1.68,14.1,.74},Brass);
    }
    Petals.Box(Mount+FVector(0.,-274.,-.68),{16.01,.41,9.99},Dark);
    Petals.Make(this,RootComponent);
    ThirdPetal=Slide.Make(this,RootComponent);
    ThirdPetal->SetWorldTransform(StartLock.Catch());
    // Lacquer rails, folded wish, pivoting lid and a long sliding tongue.
    Chest.Box({0.,0.,-4.86},{14.8,8.3,1.44},Dark);
    Chest.Box({0.,0.,.15},{14.31,8.,4.23},Lacquer);
    Chest.Box({0.,-1.,4.24},{13.,7.,.46},Dark);
    Chest.Box({0.,-.7,5.09},{10.04,5.35,.52},0xd9be8b);
    Chest.Box({0.,-.7,5.69},{.85,5.55,.19},Cord);
    for(int J=0;J<3;++J)Chest.Box({0.,-6.21,4.71+J*.36},{10.18,.12,.081},0xf0ddb3);
    Chest.Box({6.,-2.,5.67},{1.41,1.41,.119},Lacquer);
    Lid.Box({0.,-7.98,.0},{14.68,8.76,.75},Lacquer);
    Lid.Box({0.,-8.16,-.83},{12.73,7.6,.12},Bamboo);
    for(int I:{-1,1})
    {
        Lid.Box({12.*I,-8.,.17},{.71,8.79,.76},Brass);
        Lid.Rod({I*7.,0.,0.},{I*12.8,0.,0.},1.03,1.03,Brass);
        Chest.Box({I*12.,0.,-.5},{.66,8.36,5.86},Brass);
        Chest.Box({I*14.4,0.,-.44},{.58,8.24,5.74},Brass);
        Chest.Hoop({I*11.93,-8.76,.98},1.96,.31,Brass,12,FQuat(FVector::ForwardVector,UE_DOUBLE_HALF_PI));
        for(int J:{-1,1})Chest.Oval({I*12.,-8.68,J*3.6},{.46,.38,.5},Gold);
    }
    Chest.Box({0.,-8.39,.87},{2.22,.67,3.18},Brass);
    Chest.Box({0.,-9.07,.91},{.61,.38,1.02},Dark);
    Chest.Box({0.,14.66,-5.17},{10.89,18.41,1.06},Dark);
    Uncovered=Chest.Make(this,RootComponent);
    Uncovered->SetWorldLocation(StartLock.Tray());
    LacquerLid=Lid.Make(this,RootComponent);
    LacquerLid->SetWorldTransform(StartLock.Lid());
    if(auto* Ink=River::Asset<UStaticMesh>(TEXT("Kit/SM_StoneRecord")))
    {
        LedgerInk=River::Movable<UStaticMeshComponent>(this,RootComponent);
        LedgerInk->SetStaticMesh(Ink);
        LedgerInk->SetCastShadow(false);
        LedgerInk->SetWorldLocation({-11800.,-13753.4,1709.1});
        LedgerInk->SetVisibility(false);
    }
    NewTie=River::Movable<UProceduralMeshComponent>(this,RootComponent);
    NewTie->SetVisibility(false);
    NewTie->SetWorldLocation(River::Ritual::Tie);
    FHandwork Swatch,Drawn;
    for(double Side:{1.,-1.})
    {
        Swatch.Hoop({0,0,0},3.4,.76,Lacquer,16,FQuat(FVector::RightVector,Side*.85));
        Swatch.Hoop({0,0,0},2.47,.76,0xbe372b,16,FQuat(FVector::RightVector,Side*.85));
        for(int I=0;I<13;++I)
        {
            auto Edge=[&](double T,double D){return FVector(1.45*Side*T+D*3.,FMath::Sin(T*.73)*2.134,-3.37*T);};
            Swatch.Quad(Edge(I,-1),Edge(I,1),Edge(I+1,1),Edge(I+1,-1),FVector::ForwardVector,
                I!=11?FFinish(0xac211f):Brass,true);
        }
    }
    Sash=Swatch.Make(this,RootComponent);
    Sash->SetVisibility(false);
    Drawn.Box({0.,0.,0.},{1.58,.672,12.5},Bamboo);
    Drawn.Box({0.,0.,10.54},{1.623,.74,2.19},Lacquer);
    for(int I=0;I<6;I++)
    {
        Drawn.Box({.21,-.697,6.3-I*1.816},{.68,.08,.332},Dark);
        Drawn.Box({.053,-.732,6.3-I*1.816},{.22,.08,.692},Dark);
    }
    Strip=Drawn.Make(this,RootComponent);
    Strip->SetVisibility(false);
    // Wheel track, bed and loose load use the same origin as SM_Harvest.
    River::Foundry::Display(this,RootComponent,TEXT("WheatDray"),{3900.,0.,-.4},132.,0.,12400.f,{1.052,1.31,1.});
    River::Foundry::Display(this,RootComponent,TEXT("FlaxLoad"),{3900.,0.,67.8},77.,90.,12400.f,{.982,1.802,1.});
    if(auto* Ties=River::Foundry::CastMesh(TEXT("RiceTies")))
    {
        TArray<FTransform> Sheaves;
        for(double Side:{-1.,1.})
            for(double End:{-1.,1.})
                Sheaves.Add(River::Foundry::Fit(Ties,{3900.+74.*End,Side*71.4,106.8},
                    27.,Side*End*90.,{.731,1.716,1.}));
        River::Foundry::Group(this,RootComponent,Ties,Sheaves,4250.f);
    }
    // The iron pin through the dragon crown and the end of the swing share the same datum.
    River::Foundry::Display(this,RootComponent,TEXT("SoundingBronze"),{-16594.,-9421.,1621.},295.2);
    FHandwork Timber;
    Timber.Rod({-149.,0.,0.},{149.,0.,0.},16.8,16.2,0x694029,24);
    for(double Part:{-148.,-116.,-112.,-12.,12.,112.,116.,148.})
        Timber.Rod({Part-3.,0.,0.},{Part+3.,0.,0.},17.1,17.1,Brass,24);
    for(int I=0;I<12;++I)
        Timber.Hoop({(I-6)*1.73,0.,0.},16.94,1.133,Bamboo,18,FQuat(FVector::RightVector,UE_DOUBLE_HALF_PI));
    Striker=Timber.Make(this,RootComponent);
    // A small three-ring wind bell on the real ridge, just beyond the standing mark.
    FHandwork Finial;
    FVector Eave(-2752.,2055.,890.);
    Finial.Rod(Eave-Upright*13.,Eave+Upright*81.,4.32,3.14,Dark);
    for(double D:{10.,65.,78.})Finial.Rod(Eave+Upright*D,Eave+Upright*(D+4.2),4.88,4.6,Brass,12);
    Finial.Rod(Eave+FVector(-8.,0.,71.),Eave+FVector(26.,0.,71.),2.1,2.1,Lacquer);
    const FVector Mouth=Eave+FVector(21.,0.,49.);
    Finial.Rod(Mouth-Upright*4.,Mouth+Upright*22.,.75,.75,Gold);
    Finial.Turn(Mouth,{{11.,11.,.0},{8.,8.,4.},{6.4,6.4,13.},{0.,0.,17.}},Brass,20);
    Finial.Hoop(Mouth,10.6,1.14,Gold);
    Finial.Oval(Mouth-Upright*3.,{2.2,2.2,2.63},Lacquer);
    Finial.Rod(Mouth-Upright*6.,Mouth-Upright*32.,1.34,3.36,Cord);
    Finial.Make(this,RootComponent);
    Striker->SetWorldLocation({-16308.,-9421.,1709.});
    Hang=River::Movable<UProceduralMeshComponent>(this,RootComponent);
    Chime=-55.;
    // Dress the peripheral stalls without blocking the approach to the stairs.
    FHandwork Goods;
    for(int I=0;I<4;++I)
    {
        const FVector At(10631.,8585.,32.+I*7.71);
        Goods.Box(At,{41.,23.,3.8},I%2?0x70685c:0x544b42,FRotator(0.,2.*I-4.,0.).Quaternion());
        Goods.Box(At+FVector(0.,0.,3.89),{29.,16.,.26},0xb5996a);
    }
    Goods.Box({10631.,8585.,14.},{47.,25.,15.},0x614029);
    Goods.Rod({10631.,8585.,65.},{10648.,8585.,65.},2.8,2.91,Cord);
    Goods.Make(this,RootComponent);

    // Small crossed ribbons with a real hot tip. Curl and density drift in
    // the translucent shader, without rebuilding this geometry each frame.
    if(auto* Vapor=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_Sandalwood")))
    {
        FHandwork Wisps,Embers;
        auto Plume=[&](const FVector& U,double Phase,double Height,double Width,double Growth)
        {
            for(int32 D=0;D<2;++D)for(int J=0;J<24;++J)
            {
                const FVector Across(D,1.-D,0);
                auto P=[&](int L,double S){return U+Upright*(L*Height)+Across*(S*(Width+L*Growth));};
                const double V=J/24.,W=(J+1)/24.;
                const int32 B=Wisps.P.Num();
                Wisps.Quad(P(J,-1),P(J,1),P(J+1,1),P(J+1,-1),{1.-D,-double(D),0},Bamboo);
                Wisps.Properties[B]={Phase+.001,V};Wisps.Properties[B+1]={Phase+.999,V};
                Wisps.Properties[B+2]={Phase+.999,W};Wisps.Properties[B+3]={Phase+.001,W};
            }
        };
        for(const auto& C:Braziers)for(int I=0;I<5;++I)
        {
            const double A=I*2.42;
            const FVector K=C+FVector(FMath::Cos(A)*39.,FMath::Sin(A)*38.,116.);
            const FVector U=K+FVector(6.,3.,43.+I*6.);
            Embers.Rod(K,U,.9,.72,Cord,7);
            Embers.Oval(U,{1.,1.,1.51},FFinish(FLinearColor(7.f,1.05f,.19f)),7,4);
            Plume(U,I,5.,1.28,.39);
        }
        // A much smaller ember marks the transition from pale ash to
        // fresh powder on the guest hall's incense seal. The open tray
        // and the first turn of the seal are in bian_housebook.py.
        {
            const FVector Coal(-15578.,-5416.2,775.1);
            Embers.Oval(Coal,{.756,.689,.493},FFinish(FLinearColor(4.3f,.311f,.041f)),9,5);
            Plume(Coal,6.,3.7,.753,.304);
        }
        Embers.Make(this,RootComponent);
        Smoke=Wisps.Make(this,RootComponent);
        Smoke->SetMaterial(0,Vapor);Smoke->SetCastShadow(false);
    }
}

void ARiverEaves::Bazaar()
{
    using V=ERiverVisit;
    Site(V::Mirror,TEXT("Mirror"),TEXT("阿莲　·　照影"),TEXT("试照铜镜"),88.475,-4.19,0.,-77.,
         TEXT("镜子刚磨过。客官，想试试新到的花钿么？"),INDEX_NONE,167.);
    // Leave the whole central aisle to the noodle house open.
    constexpr double Station=67.81;
    const int32 Seer=Guest(TEXT("RiverElder"),TEXT("Host"),Station,5.93,.0,-90.,1.);
    Site(V::Divination,TEXT("Eight"),TEXT("周卜者"),TEXT("摇签问卦"),Station,3.70,.0,90.,
         TEXT("钱留在袖中，只把心里的事搁在这八卦盘上。"),Seer,148.);
    FHandwork Table,Board,Sign;
    const FVector Base(Station*100.,506.,0.);
    Drawer(Table,Base,111.,39.);
    Lots(Table,Base+FVector(-49.,-13.,94.));
    Table.Rod(Base+FVector(89.,18.,0.),Base+FVector(89.,18.,224.),3.63,3.16,Dark);
    Table.Rod(Base+FVector(29.,18.,221.),Base+FVector(135.,18.,221.),2.91,2.76,Brass);
    Table.Box(Base+FVector(84.,13.,170.),{41.,.69,48.},0xf4d4a3);
    for(int I:{-1,1})
    {
        Table.Box(Base+FVector(84.+I*39.,12.,170.),{2.34,.61,48.},Cord);
        Table.Rod(Base+FVector(84.+I*36.,12.,122.),Base+FVector(84.+I*36.,12.,106.),.94,1.99,Cord);
    }
    DiviningBoard(Table,Base+FVector(84.,10.,171.),FQuat(FVector::ForwardVector,.5*UE_DOUBLE_PI),1.067);
    Table.Make(this,RootComponent);
    DiviningBoard(Board,FVector::ZeroVector,FQuat::Identity,.9);
    Augury=Board.Make(this,RootComponent);
    Augury->SetWorldLocation(Base+FVector(0.,-1.8,85.67));
    // A double rack of dried roots, tied travelling packs and a pinwheel
    // draw the eye along the long processional street between towers.
    FHandwork Low,Glide;
    const FVector Drug(-9466.,-1297.,0.);
    for(int J=0;J<2;++J)
    {
        const FVector Tray=Drug+FVector(-91.*J,33.,49.+J*14.);
        for(int S:{-1,1})for(int D:{-1,1})
        {
            FVector P=Tray+FVector(23.*S,23.*D,0.);
            Low.Rod(P,P-FVector(0.,0.,P.Z),2.62,3.41,Dark,7);
        }
        Low.Turn(Tray,{{0,0,-4},{33,33,-4},{40,40,4},{43,43,11},{41,41,11},{38,38,6},{0,0,4}},Bamboo,32);
        Low.Hoop(Tray+Upright*9.,42.,1.,Dark);
        for(int K=0;K<90;++K)
        {
            const FVector At=Tray+FRotator(0.,K*42.81,0).Vector()*Chance.FRandRange(0.,31.)+Upright*Chance.FRandRange(5.f,9.f);
            Low.Oval(At,{6.,3.5,1.7},J?K%3?0x7c493d:0x643925:K%3?0x475928:0x7b773f,6,3,FRotator(6,K*13.,0.).Quaternion());
        }
    }
    for(int K=0;K<3;++K)
    {
        const FVector Pos(-13913.+K*35.,-1271.-K*24.,0.);
        Low.Turn(Pos,{{0,0,0},{21,21,1},{25,25,12},{26,26,29},{9,9,47},{17,17,58}},K%2?0x948f69:0xb39a6a);
        Low.Hoop(Pos+Upright*46.9,9.8,2.1,Cord);
        Low.Hoop(Pos+Upright*25.,26.4,1.,Dark);
    }
    const FVector Post(-10981.,-1108.,0.);
    Low.Rod(Post,Post+Upright*154.,3.21,2.7,Bamboo);
    Low.Rod(Post+Upright*148.,Post+FVector(0,21.,148.),2.94,3.05,Brass);
    Low.Make(this,RootComponent);
    for(int J=0;J<6;++J)
    {
        auto Q=[&](double U,double V,double W){return FVector(U,V,W).RotateAngleAxis(60.*J,FVector::RightVector);};
        FFinish Colour=J%3==0?Cord:J%3==1?FFinish(0x26605c):Gold;
        Sign.Quad({0,0,0},Q(15,5,23),Q(8,12,31),Q(-9,4,21),{0.,1.,0.},Colour,true);
        Sign.Quad({0,0,0},Q(-9,4,21),Q(-13,0,16),Q(-16,-4,9),{0.,1.,0.},Bamboo,true);
    }
    Sign.Oval({0.,2.,0.},FVector(4.),Brass);
    Wheel=Sign.Make(this,RootComponent);Wheel->SetWorldLocation(Post+FVector(0,11.,148.));
    for(int S:{-1,1})
    {
        const FVector A(15.,.0,-2.),B(2.,S*4.,1.),C(-18.,0.,-1.),D(-6.,S*28.,10.);
        Glide.Quad(A,B,C,{7.,0.,-5.},{0.,double(S),0.},Bamboo,true);
        Glide.Quad(A,B,D,C,{.0,.0,1.},0xe9dbb9,true);
        Glide.Rod(C,A,.76,.76,Cord);
    }
    Glider=Glide.Make(this,RootComponent);Glider->SetVisibility(false);
}

void ARiverEaves::Ritual()
{
    if(Wheel)Wheel->SetWorldRotation(FRotator(Spin,0.,0.));
    if(bChiming && Age-Chime>=River::Ritual::Impact)
    {
        bChiming=false;
        if(Player->Sound)Player->Sound->Theatre("ShrineBell",River::Ritual::FBell(River::Ritual::Impact,bLoud).Striker,bLoud?.83f:.37f);
    }
    if(Striker && Hang && (Coil<=0.f || Age-Chime<5.4f))
    {
        const River::Ritual::FBell Arc(Age-Chime,bLoud);
        const FVector C=Arc.Striker;
        Striker->SetWorldLocation(C);
        FHandwork Lines;
        for(double S:{-1.,1.})
        {
            const FVector D(-16308.+S*114.,-9421.,2098.);
            Lines.Rod(D,C+FVector(S*114.,0.,0.),1.84,1.89,Bamboo,8);
        }
        const FVector Knot=Arc.Rope;
        Lines.Rod(C,Knot,1.69,1.86,Bamboo,9);
        Lines.Rod(Knot,Knot-FVector(0,0,29.),1.93,1.79,Bamboo,9);
        Lines.Rod(Knot-FVector(0,0,29.),Knot-FVector(0,0,39.),3.,5.36,Cord,11);
        Lines.Apply(Hang,Coil>0.f);
        Coil=1.f;
    }
    if(Glider && AirTime>=0.f)
    {
        const float T=Age-AirTime;
        Glider->SetVisibility(T<6.2f);
        if(T>=6.2f)AirTime=-1.f;
        else
        {
            const FVector A(-3581.,-10359.,147.);
            const double Phi=.89*T;
            Glider->SetWorldLocationAndRotation(A+FVector(-283.*FMath::Sin(Phi),292.*(FMath::Cos(Phi)-1.),T*92.+FMath::Sin(T*3.)*43.),
                FRotator(11.*FMath::Cos(T*3.),180.+FMath::RadiansToDegrees(Phi),23.*FMath::Sin(T*1.9)));
        }
    }
    if(Augury && Current()==ERiverVisit::Divination && Lot>=0)
    {
        const double U=FMath::SmoothStep(0.,1.21,double(Act-Start));
        const int32 Map[]={4,3,5,1,6,2,7,0};
        Augury->SetWorldRotation(FRotator(0,(720.-45.*Map[Lot])*U,0.));
    }
    if(Seal==3 && LedgerInk && !LedgerInk->IsVisible() &&
       (Current()!=ERiverVisit::Scriptorium || Act-Start>.53f))LedgerInk->SetVisibility(true);
    if(Seal>=2 && ThirdPetal && Uncovered && LacquerLid && LockNotes<3)
    {
        const double Since=Age-Unseal;
        const River::Ritual::FLotus Lock(Since);
        ThirdPetal->SetWorldTransform(Lock.Catch());
        Uncovered->SetWorldLocation(Lock.Tray());
        LacquerLid->SetWorldTransform(Lock.Lid());
        static constexpr double Beats[]={.32,.89,1.913};
        if(Since>=Beats[LockNotes])
        {
            if(Unseal>=0.f && Player->Sound)
            {
                if(LockNotes<2)Player->Sound->Theatre(LockNotes?"Burnish":"Handle",Lock.Tray(),LockNotes?.32f:.28f);
                else Player->Sound->Theatre("Fortune",Lock.Tray(),.39f);
            }
            ++LockNotes;
        }
    }
    if(NewTie && bRed && Age-TieAt>=.84f)
    {
        const FVector Anchor=River::Ritual::Tie;
        const bool Made=NewTie->GetNumSections()>0;
        const double Since=Age-TieAt-.84;
        if(Made && Since>2. && FVector::DistSquared(Player->GetActorLocation(),Anchor)>1800.*1800.)return;
        FHandwork Silk;
        const FVector Tangent=FVector(-22.,-35.,11.).GetSafeNormal();
        const FQuat Axis=FQuat::FindBetweenNormals(Upright,Tangent);
        for(int I:{-1,1})
        {
            Silk.Hoop(River::Ritual::Bough-Anchor+Tangent*I*1.12,5.93,.97,0xa62320,18,Axis);
            Silk.Hoop({0,0,0},3.4,.76,Lacquer,16,FQuat(FVector::RightVector,I*.85));
            Silk.Hoop({0,0,0},2.47,.76,0xbe372b,16,FQuat(FVector::RightVector,I*.85));
            // Propagate wind from the fixed loop down the two free tails.
            // Integrate unit tangents to keep arc length constant.
            FVector Tip=FVector::ZeroVector;
            FVector Edge=FVector(3.,0.,0.);
            const double Release=FMath::SmoothStep(.02,.81,Since);
            for(int K=0;K<13;K++)
            {
                const double U=(K+1.)/13.,Phase=Age*3.2-3.9*U+I*.42;
                const double Wave=Release*U*(FMath::Sin(Phase)*.39+.19*FMath::Cos(Phase*1.73));
                const FVector Down=FVector(I*.394+Wave,.38*FMath::Cos(K*.73)+.62*Wave,-1.).GetSafeNormal();
                const FVector Next=Tip+Down*3.77;
                const FVector Wide=FVector::CrossProduct(Down,FVector(.32*Release*U,1.,0.)).GetSafeNormal()*3.;
                const FVector N=FVector::CrossProduct(Down,Wide).GetSafeNormal();
                Silk.Quad(Tip-Edge,Tip+Edge,Next+Wide,Next-Wide,N,K==11?Brass:FFinish(0xac211f),true);
                Tip=Next;Edge=Wide;
            }
        }
        Silk.Apply(NewTie,Made);
        if(!Made){NewTie->SetVisibility(true);NewTie->SetCastShadow(true);}
    }
}
