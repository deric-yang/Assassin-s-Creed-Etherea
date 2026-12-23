#include "RiverVotive.h"
#include "RiverAssets.h"
#include "RiverJoinery.h"
#include "RiverSpire.h"
#include "RiverMode.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
    using River::FHandwork;
    using River::FFinish;
    constexpr double Tau=2.*UE_DOUBLE_PI;
    const FFinish Gilt(0xd69c4c,.87f,.31f),Gilding(0xedc774,.86f,.37f);
    const FFinish Rope(0x793021),Oxide(0x336461,.68f,.46f),Iron(0x352b2b,.66f,.42f);
    const FFinish Ebony(0x2d2120),Red(0xbc4532),Clay(0x703322),Blue(0x436473);
    // Negative metal values mark pierced bronze and paper lit from within.
    const FFinish Pearl(0xffedbd,-1.26f),Mineral(0x68b4a9,-.53f),Flame(0xffbe5d,-2.06f);
    const FVector Z(0.,0.,1.),Zero(0.,0.,0.);
    FVector Around(double A){return {FMath::Cos(A),FMath::Sin(A),0.};}
    FQuat Phase(double A){return FQuat(FVector::UpVector,A);}

    // The uppermost cap fits the underside of the gallery. Adjoining
    // spindles are coaxial, so the cords cannot slip when a frame turns.
    void Collar(FHandwork& H,int32 Row,double Top,double Bottom)
    {
        const double Beam=Row==4?316.:260.;
        H.Rod(Z*Top,Z*Beam,1.28,1.28,Rope,7);
        H.Rod(Z*Bottom,Z*(Row? -260.:-211.),1.28,1.28,Rope,7);
        for(const double W:{Top+15.,Bottom-15.})
        {
            H.Turn(Z*W,{{1.,1.,-11.},{7.,7.,-5.},{9.,9.,-4.},{4.,4.,-.4},
                   {9.,9.,4.},{7.,7.,5.},{1.,1.,11.}},Gilt,12);
            H.Oval(Z*(W+18.),{4.2,4.2,6.2},Oxide);
        }
        if(Row==4)
            H.Turn(Z*Beam,{{0.,0.,-11.},{8.,8.,-11.},{12.,12.,-6.},{20.,20.,-5.},{20.,20.,0.}},Gilt,20);
        else H.Rod(Z*251.,Z*264.,3.5,3.5,Oxide);
        if(Row==0)
        {
            H.Oval(Z*(-203.),{7.,7.,11.},Gilt);
            H.Turn(Z*(-213.),{{10.,10.,-36.},{4.,4.,-4.},{5.,5.,-1.},{1.,1.,6.}},Red);
        }
    }

    void Tassel(FHandwork& H,FVector At,double L,double S,const FFinish& Silk)
    {
        const FVector Knot=At-Z*L;
        H.Rod(Knot,At,S*.62,S*.49,Rope,6);
        H.Oval(Knot,{3.4*S,3.4*S,4.78*S},Gilt,8,5);
        H.Oval(Knot-Z*S*6.,{2.1*S,2.1*S,3.4*S},Mineral,7,5);
        for(int32 K=0;K<6;++K)
            H.Rod(Knot-Z*S*8.+Around(Tau*K/6.)*1.47*S,
                Knot-Z*((31.+K%3*2.16)*S)+Around(Tau*K/6.)*3.47*S,1.28*S,2.34*S,
                Silk.Tone(.79f+.16f*(K%3)),5);
    }

    // Brass pinpoints lie along tilted great circles, including a
    // changing sky of bright beads on a small dark lacquer sphere.
    void Stars(FHandwork& H,int32 Row)
    {
        Collar(H,Row,104.,-104.);
        H.Rod(Z*(-104.),Z*104.,2.,2.,Gilt);
        H.Hoop(Zero,102.,2.72,Oxide,64,FQuat(FVector::RightVector,Tau/4.));
        H.Hoop(Zero,93.,1.2,Gilding,56,FQuat(FVector::RightVector,Tau/4.));
        for(int32 I=0;I<52;++I)
        {
            const auto Pin=FVector(0.,FMath::Cos(I*Tau/52.),FMath::Sin(I*Tau/52.));
            H.Rod(Pin*93.,Pin*102.,I%4?.53:1.25,.72,Gilt,5);
            if(!(I%4))H.Oval(Pin*105.,{2.82,2.82,2.82},Pearl,7,4);
        }
        for(int32 J=0;J<3;++J)
        {
            const FQuat Ring=Phase(.5*J+.34*Row)*FQuat(FVector::ForwardVector,-1.24+J*.86);
            const double R=86.-J*14.;
            H.Hoop(Zero,R,J==0?2.24:1.34,J==0?Gilt:Oxide,56,Ring);
            const auto Hinge=Ring.GetAxisX();
            H.Rod(-Hinge*R,Hinge*R,1.,1.,Gilt,7);
            for(double Sign:{-1.,1.})
            {
                const double Size=Sign>0.?6.99:3.81;
                H.Oval(Ring.RotateVector(Around(.23*Row+J))*R*Sign,FVector(Size),J?Mineral:Flame);
            }
        }
        const double Globe=32.+2.9*Row;
        H.Oval(Zero,FVector(Globe),FFinish(0x193e4a,.34f,.44f),28,16);
        H.Hoop(Zero,Globe,.94,Gilding,36);
        for(int32 I=0;I<4;++I)
            H.Hoop(Zero,Globe,.49,Gilt,34,Phase(Tau*I/8.)*FQuat(FVector::RightVector,Tau/4.));
        FRandomStream Seed(101+Row);
        for(int32 I=0;I<43;++I)
            H.Oval(FVector(Seed.VRand())*Globe,FVector(I%6?1.46:2.36),I%6?Pearl:Flame,6,3);
        for(double Sign:{-1.,1.})Tassel(H,{0.,Sign*95.1,-37.},43.,1.14,Red);
    }

    void Carp(FHandwork& H,int32 Row)
    {
        Collar(H,Row,104.,-82.);
        H.Rod({0.,-68.,104.},{0.,72.,104.},2.4,2.1,Ebony);
        for(double Y:{-43.,49.})
        {
            H.Rod({0.,Y,12.},{0.,Y,107.},.87,.87,Gilt,7);
            H.Oval({0.,Y,104.},{3.9,4.28,4.02},Red);
        }
        const uint32 Lacquer[]={0xec502d,0x38a59a,0xf59433,0x316d9f,0xe95439};
        const FFinish Dye(Lacquer[Row],-.75f),Ivory(0xffdb9e,-.86f),Tail(Lacquer[Row],-.336f);
        // Stations of the split bamboo cage, tail joint towards the mouth.
        const FVector Ends[]={{5.,8.,-59.},{11.,15.,-41.},{19.,26.,-23.},{26.,37.,-3.},
                              {30.,42.,18.},{28.,40.,41.},{23.,32.,60.},{14.,21.,76.},{7.,8.,83.}};
        auto P=[&](int32 J,double Angle,double Rise=0.)
        {
            const auto R=Ends[J];
            return FVector((R.X+Rise)*FMath::Sin(Angle),R.Z,(R.Y+Rise)*FMath::Cos(Angle)+3.*FMath::Sin(J*.83));
        };
        const int32 N=24;
        for(int32 J=0;J<UE_ARRAY_COUNT(Ends);++J)
            for(int32 I=0;I<N;++I)
            {
                const double A=I*Tau/N,B=A+Tau/N;
                const bool Cream=FMath::Cos((A+B)*.5)<-.50;
                H.Rod(P(J,A,.31),P(J,B,.31),J==5?1.28:.51,J==5?1.28:.51,J==5?Gilding:Clay,6,false);
                if(J+1>=UE_ARRAY_COUNT(Ends))continue;
                const FVector V(FMath::Sin((A+B)*.5),0.,FMath::Cos((A+B)*.5));
                H.Quad(P(J,A),P(J,B),P(J+1,B),P(J+1,A),V,
                    (Cream?Ivory:Dye).Tone(.84f+.098f*((J+I/3)%3)));
                if(I%6==0)H.Rod(P(J,A,.3),P(J+1,A,.3),.5,.42,Gilt,5,false);
                if(Cream || J==0 || J>4 || I%2)continue;
                // Two fine pick-shaped strokes over each scale.
                const auto M=FMath::Lerp(P(J,B,.61),P(J+1,B,.61),.26);
                for(double K:{B-Tau/N,B+Tau/N})
                    H.Wire({M,FMath::Lerp(P(J,(B+K)*.5,1.),P(J+1,(B+K)*.5,1.),.35),
                         FMath::Lerp(P(J,K,.68),P(J+1,K,.68),.87)},.53,Gilding,5);
            }
        H.Oval({0.,83.,1.},{9.,4.55,7.1},Red);
        H.Oval({0.,86.,1.},{6.,3.,4.4},Ebony);
        H.Oval({0.,-59.,0.},{5.9,6.4,8.8},Tail);
        for(double D:{-1.,1.})
        {
            H.Oval({D*24.8,54.,10.},{4.93,12.4,12.4},Gilt,14);
            H.Oval({D*27.1,54.,10.},{4.2,10.4,10.4},Pearl,14);
            H.Oval({D*30.,56.,10.},{3.4,7.5,7.5},Iron,14);
            H.Oval({D*32.4,60.,13.},FVector(1.94),Pearl);
            H.Wire({{D*7.,82.,.0},{D*21.,98.,-3.},{D*31.,97.,-14.},{D*34.,91.,-24.},
                    {D*27.,81.,-22.}},.88,Gilt);
            auto Fan=[&](int32 Kind,FVector V)
            {
                auto FanPt=[&](double T,double W)
                {
                    const double Fringe=FMath::Sin(T*15.)*2.9;
                    if(Kind==0)return FVector(D*(2.+12.*T)*W,-57.-(33.+T*18.+Fringe)*W,
                        D*(1.+(53.-39.*T*T)*W));
                    return FVector(D*(25.+W*(14.+26.*T)),32.-W*(62.-T*21.+Fringe),-6.-W*(40.*T));
                };
                for(int32 K=0;K<9;++K)
                {
                    const double A=K/9.,B=(K+1)/9.;
                    H.Quad(FanPt(A,.01),FanPt(A,1.),FanPt(B,1.),FanPt(B,.01),V,
                        K%2?Tail:Tail.Tone(1.38f),true);
                    H.Rod(FanPt(A,0.),FanPt(A,1.),1.,.27,Gilding,6,false);
                }
            };
            Fan(0,FVector::ForwardVector);
            Fan(1,{D,0.,.3});
            H.Wire({{0.,41.,43.},{D*5.,31.,58.},{D*7.,-18.,34.},{0.,-39.,16.}},1.,Gilt);
            H.Quad({0.,41.,39.},{D*5.,31.,58.},{D*7.,-18.,34.},{0.,-39.,16.},{D,0.,1.},Tail,true);
        }
        H.Rod({0.,0.,-82.},{0.,0.,-28.},1.13,1.13,Gilt);
        for(double Y:{-68.,72.})Tassel(H,{0.,Y,104.},27.,.87,Red);
    }

    void Lotus(FHandwork& H,int32 Row)
    {
        Collar(H,Row,128.,-113.);
        H.Turn(Z*(-79.),{{.1,.1,-36.},{13.,13.,-32.},{25.,25.,-30.},
            {27.,27.,-26.},{12.,12.,-19.},{8.,8.,-11.},{10.,10.,8.},{16.,16.,18.},
            {30.,30.,26.},{52.,52.,38.},{54.,54.,43.},{51.,51.,44.},{36.,36.,36.},{0.,0.,35.}},Oxide,24);
        for(const auto& P:{FVector(0.,54.,-37.),FVector(0.,24.,-103.),FVector(0.,12.,-63.)})
            H.Hoop(Z*P.Z,P.Y,1.83,Gilt,32);
        H.Turn(Z*(-42.),{{5.,5.,0.},{26.,26.,7.},{28.,28.,16.},{21.,21.,24.},
            {20.,20.,41.},{14.,14.,46.},{0.,0.,46.}},Pearl,24);
        H.Oval(Z*13.,{9.3,9.3,21.15},Flame,16);
        H.Turn(Z*122.,{{0.,0.,-16.},{18.,18.,-11.},{22.,22.,-5.},{16.,16.,1.},
            {7.,7.,3.},{4.,4.,10.}},Gilt);
        // Three staggered whorls open further at each stair landing.
        const double Open=Row*.25;
        for(int32 J=0;J<3;++J)
        {
            const int32 Count=12-2*J;
            const double Ajar=(1.08-.199*J)*(.286+Open*.924);
            for(int32 K=0;K<Count;++K)
            {
                const double A=Tau*(K+.417*J)/Count;
                const FVector Radial=Around(A),Cross=Z.Cross(Radial);
                auto At=[&](double T,double S)
                {
                    const double Bend=FMath::Sin(UE_DOUBLE_PI*T);
                    const double Width=1.08+17.3*FMath::Pow(Bend<.0?.0:Bend,.63);
                    const double Push=33.-5.*J+(70.-9.*J)*T*FMath::Sin(Ajar)+Bend*(6.5-S*S*6.3);
                    return Radial*Push+Cross*(S*Width)+Z*(-43.+J*5.6+T*(102.-5.64*J)*FMath::Cos(Ajar)
                        +T*T*13.-5.*Bend-3.*Bend*S*S);
                };
                const auto Outside=Radial*FMath::Cos(Ajar)-Z*FMath::Sin(Ajar);
                for(int32 I=0;I<7;++I)
                {
                    const double T=I/7.,U=(I+1)/7.;
                    const FLinearColor Pink=FMath::Lerp(FLinearColor(.93f,.84f,.607f),
                        FLinearColor(.93f,.213f,.199f),float(T*T*.89));
                    const FFinish Silk(Pink,-.63f-.064f*J,.48f);
                    for(double S:{-1.,1.})
                    {
                        H.Quad(At(T,0.),At(T,S),At(U,S),At(U,0.),Outside,Silk,true);
                        H.Rod(At(T,S),At(U,S),.61,.51,Gilt,5,false);
                    }
                    H.Rod(At(T,0.),At(U,0.),.63,.32,I<3?Mineral:Pearl,5,false);
                }
            }
        }
        // Brass hanger arms fly over the petals. Three separate stays
        // return under the blossom to carry the porcelain lamp foot.
        for(int32 I=0;I<3;++I)
        {
            const FVector V=Around(Tau*(I+.078*Row)/3.);
            const FVector Tip=V*110.+Z*91.;
            H.Wire({Z*115.+V*14.,Z*123.+V*53.,Z*109.+V*94.,Tip},2.24,Gilt);
            H.Rod(Tip,Tip-Z*144.,.97,.97,Gilt,7);
            H.Wire({Tip-Z*144.,V*66.-Z*71.,V*27.-Z*69.,-Z*59.},1.5,Oxide);
            Tassel(H,Tip-Z*144.,32.,.92,Red);
        }
    }

    void Bronze(FHandwork& H,int32 Row)
    {
        Collar(H,Row,111.,-124.);
        H.Box(Z*77.,{8.,103.,9.5},Clay);
        H.Box(Z*90.,{7.,111.,3.},Gilt);
        H.Box(Z*100.,{5.,99.,7.},Oxide);
        H.Box(Z*112.,{5.,57.,5.},Gilt);
        H.Box(Z*(-104.),{7.,101.,8.},Clay);
        H.Box(Z*(-115.),{6.,86.,3.4},Gilt);
        H.Box(Z*(-122.),{5.,36.,4.4},Oxide);
        for(double S:{-1.,1.})
        {
            const auto Post=FVector(0.,91.*S,0.);
            H.Rod(Post-Z*113.,Post+Z*116.,5.2,5.2,Oxide,12);
            for(double D:{-101.,-92.,56.,71.,104.,117.})
                H.Rod(Post+Z*(D-2.1),Post+Z*(D+2.1),7.5,7.5,Gilt);
            H.Wire({Z*115.+FVector(0.,56.*S,0.),Post+Z*118.,
                Post+Z*135.+FVector(0.,17.*S,0.)},3.2,Gilding);
            Tassel(H,Post+FVector(0.,17.*S,133.),28.,.822,Red);
        }
        // The tiers carry one, two, two, three and four bells.
        const int32 Bells=Row==4?4:(Row==3?3:(Row==2?2:(Row==1?2:1)));
        const double Scale[]={1.225,.876,.772,.575,.432};
        for(int32 I=0;I<Bells;++I)
        {
            const double K=Scale[Row]*(1.-.062*I);
            const double Y=Bells==1?0.:(I-(Bells-1)*.5)*(170./Bells);
            const FVector Peg(0.,Y,62.);
            H.Rod(Peg,Peg+Z*11.,2.2,2.2,Gilt);
            H.Hoop(Peg-Z*5.,6.9,1.6,Iron,16,FQuat(FVector::RightVector,Tau/4.));
            H.Hoop(Peg-Z*17.,8.4,2.31,Gilding,16,FQuat(FVector::ForwardVector,Tau/4.));
            const FVector C=Peg-Z*(25.+92.*K);
            auto At=[&](double A,double R,double W){return C+FVector(FMath::Cos(A)*R*.858,FMath::Sin(A)*R,W)*K;};
            auto R=[&](double D,double W){return FVector(D*.858,D,W)*K;};
            H.Turn(C,{R(6.,73.),R(22.,71.),R(32.,62.),R(35.,19.),R(38.,6.),R(39.,.0),
                     R(42.,.0),R(41.,9.),R(38.,20.),R(36.,63.),R(32.,69.),R(12.,78.),
                     R(9.,91.),R(0.,94.)},Row%2?Oxide:FFinish(0x9c7045,.7f,.43f),24);
            for(const auto D:{FVector(0.,45.,3.),FVector(0.,39.5,24.),FVector(0.,38.,61.)})
                H.Turn(C,{R(D.Y-2.,D.Z-2.),R(D.Y,D.Z),R(D.Y-2.,D.Z+2.)},Gilding,24);
            for(int32 A=0;A<8;++A)
            {
                const double B=Tau*A/8.;
                for(int32 L=0;L<3;++L)
                    H.Oval(At(B,37.9-L*.65,31.+10.5*L),FVector(3.65*K),Gilt,7,4);
                H.Wire({At(B,40.,9.),At(B+.21,39.,15.),At(B,39.,22.),
                        At(B-.21,39.,15.),At(B,40.,9.)},1.23*K,Mineral,5);
            }
            H.Rod(C+Z*11.,C-Z*9.,1.5,1.5,Iron);
            H.Oval(C-Z*7.,FVector(6.*K),Red);
        }
    }
}

void ARiverVotive::Lanterns(float Dt)
{
    const FVector Here=Player->GetActorLocation();
    if(Shafts.Num()==0)Shafts.SetNumZeroed(20);
    for(int32 I=0;I<UE_ARRAY_COUNT(River::Courts);++I)
    {
        const auto& Site=River::Courts[I];
        const auto Local=Site.Local(Here);
        const bool NearWell=Local.SizeSquared2D()<FMath::Square(2890.);
        for(int32 Row=0;Row<5;++Row)
        {
            const int32 Id=I*5+Row;
            auto& Part=Shafts[Id];
            auto& Spindle=Arbors[Id];
            if(!NearWell)
            {
                if(Part && Part->IsVisible())Part->SetVisibility(false);
                continue;
            }
            const double Height=968.+520.*Row;
            if(!Part)
            {
                FHandwork H;
                switch(I)
                {
                case 0:Stars(H,Row);break;
                case 1:Carp(H,Row);break;
                case 2:Lotus(H,Row);break;
                case 3:Bronze(H,Row);break;
                }
                Part=H.Make(this,GetRootComponent(),true);
                Part->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_RisingLantern")));
                Part->SetLightingChannels(true,false,true);
                Part->SetCastShadow(false);
                Part->SetWorldLocation(Site.World(0.,0.,Height));
            }
            if(!Part->IsVisible())Part->SetVisibility(true);
            // Damped torsion about the suspension pin. Foot traffic on the
            // nearest flight produces a draft with the sign of the ascent.
            const double Drift=FMath::Sin(.705*Age+Id*1.713)+.38*FMath::Sin(1.563*Age-Id*.791);
            const FVector Air=Site.Local(Here+Player->GetVelocity())-Local;
            const double From=FMath::Clamp((Air.X*Local.Y-Air.Y*Local.X)/
                (249.*FMath::Max(100.,Local.Size2D())),-1.,1.);
            const double Passing=(1.-FMath::SmoothStep(370.,648.,Local.Size2D()))*
                (1.-FMath::SmoothStep(68.,290.,FMath::Abs(Local.Z-Height)));
            const double Elapsed=Age-Stream[I].Strike-.24*(4-Row);
            const double Echo=Elapsed>=0. && Elapsed<5.?FMath::Exp(-1.73*Elapsed)*FMath::Sin(4.48*Elapsed):.0;
            const double K=I==3?.16:(I==1?1.:.54);
            const double Rest=K*(.207*Drift-.55*Passing*From+.89*Echo);
            for(double Left=FMath::Min(double(Dt),.1);Left>.00001;)
            {
                const double H=FMath::Min(Left,.016);
                Spindle.Speed+=((Rest-Spindle.Angle)*8.31-Spindle.Speed*2.92)*H;
                Spindle.Angle+=H*Spindle.Speed;
                Left-=H;
            }
            const double Turn=.34*FMath::Sin(2.197*Row+.74*I)+Spindle.Angle;
            Part->SetWorldRotation(FRotator(0.,Site.Yaw+FMath::RadiansToDegrees(Turn),0.));
            if(Has(I) && Elapsed>=0.)Spindle.Lit=FMath::Min(1.,Spindle.Lit+Dt*3.2);
            const float Glow=float(.424+.026*Drift+Spindle.Lit*(.46+.647*Echo));
            if(FMath::Abs(Spindle.Glow-Glow)>.009f)
            {
                Spindle.Glow=Glow;
                Part->SetCustomPrimitiveDataFloat(0,Glow);
            }
        }
    }
}
