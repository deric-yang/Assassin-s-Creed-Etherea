#include "RiverHarvest.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverMode.h"
#include "Materials/MaterialParameterCollection.h"
#include "ProceduralMeshComponent.h"

// Field machines, in a frame fixed to each landing. Static members hold
// the bearings only; each loaded part turns about its own pin.
namespace
{
    using River::FHandwork;
    using River::FFinish;
    const FFinish Pine(0x85472a),Shadow(0x412319),Cut(0xb37140),Ink(0x2e2422),
        Bronze(0xc99750,.43f,.435f),Cord(0xe2bc76),Bamboo(0xb89954),Green(0x566348),
        Cinnabar(0xb03620),Oak(0x582e21),Iron(0x413531,.63f,.473f),Clay(0x653d2a);
    const FVector DykeX(1.,0.,0.),DykeY(0.,1.,0.),DykeZ(0.,0.,1.);
    const FVector Pin(97.,0.,59.),Hub(428.,0.,-5.);
    const FVector Arm(-76.,0.,0.);
    const FQuat Across(DykeY,UE_DOUBLE_PI*.5),Lateral(DykeX,UE_DOUBLE_PI*.5);
    constexpr double Tau=UE_DOUBLE_PI*2.;
    double Lever(float T){return .766-.314*T;}
    FTransform Wharf(bool North)
    {
        return FTransform(FRotator(0.,North?0.:180.,0.),North?FVector(-1550.,-19000.,18.):FVector(1550.,19000.,18.));
    }
    void Strut(FHandwork& K,FVector A,FVector B,double W,double D,FFinish Paint)
    {
        K.Box((A+B)*.5,{(A-B).Size()*.5,W,D},Paint,(B-A).Rotation().Quaternion());
    }
    void BambooPole(FHandwork& K,FVector A,FVector B,double r,int Count)
    {
        const FVector N=(B-A).GetSafeNormal();
        K.Rod(A,B,r,r*.72,Bamboo,8);
        for(int I=0;I<Count;++I)
        {
            const double V=(.71+I)/Count;
            const FVector P=A+(B-A)*V;
            const double R=(1.14-.305*V)*r;
            K.Rod(P-N*.87,P+N*.87,R,R,Shadow,9);
        }
    }
    FHandwork Pivot(bool North)
    {
        FHandwork B;
        for(double S:{-1.,1.})
        {
            const double V=58.*S;
            B.Box({127.,V,6.},{38.,7.,6.},Oak);
            B.Box({98.,V,42.},{7.,6.,42.},Pine);
            Strut(B,{103.,V,51.},{157.,V,10.},5.,4.3,Cut);
            B.Box({98.,V,81.},{7.5,7.,3.1},Bronze);
            B.Box({98.,V,75.},{7.5,7.1,2.1},Iron);
            B.Rod({97.,V-8.,59.},{97.,V+8.,59.},10.,10.,Bronze,17);
            B.Rod({97.,V-9.,59.},{97.,V+9.,59.},6.,6.,Ink,14);
            B.Rod({142.,V,2.},{142.,V,92.},6.4,5.76,Oak);
            B.Oval({142.,V,92.},{6.,6.,4.},Bronze);
            B.Rod({142.,V-8.,65.},{142.,V+8.,65.},5.6,5.6,Bronze);
        }
        B.Rod({97.,-70.,59.},{97.,70.,59.},4.3,4.3,Iron);
        B.Rod({142.,-68.,65.},{142.,68.,65.},4.1,4.1,Iron);
        B.Rod({142.,-49.,65.},{142.,49.,65.},15.,15.,Shadow,13);
        for(double S:{-1.,1.})
        {
            B.Hoop({142.,S*44.,65.},20.,3.,Iron,20,Lateral);
            for(int I=0;I<7;++I)
            {
                const FQuat R(DykeY,Tau*I/7.);
                B.Box(FVector(142.,S*44.,65.)+R.RotateVector(DykeX*12.),{10.,3.,1.7},Pine,R);
            }
        }
        for(int I=-13;I<=13;++I)B.Hoop({142.,I*2.78,65.},16.,1.39,I%7?Cord:Green,19,Lateral);
        B.Box({128.,0.,9.},{27.,51.,4.},Pine);
        // Two tags on the shore-side cheek of each gear.
        for(int I=0;I<3;++I)
        {
            const FVector C(91.,58.,24.+I*8.);
            B.Box(C,{1.6,3.68,2.},North?Green:Cinnabar);
            B.Oval(C-DykeX*1.9,{.77,1.,1.},Bronze);
        }
        return B;
    }
    FHandwork Treadle()
    {
        FHandwork B;
        B.Rod({0,-52.,0},{0,52.,0},8.,8.,Shadow,14);
        B.Rod(Arm-DykeY*37.,Arm+DykeY*37.,3.2,3.2,Cut,13);
        for(double S:{-1.,1.})
        {
            B.Box({-36.,42.*S,0},{42.,3.8,3.76},Pine);
            B.Rod(Arm+DykeY*(34.*S),Arm+DykeY*(47.*S),4.28,4.28,Iron);
            for(double V:{-52.,-13.})B.Box({V,42.*S,0},{2.6,4.13,4.17},Bronze);
            B.Rod({0.,S*37.,0.},{0.,S*46.8,0.},9.,9.,Iron);
        }
        return B;
    }
    // Vertical grips stay plumb while the yoke rocks. Contact measured at
    // the centre of the plait, 12 cm above the crossbar.
    FHandwork Handles()
    {
        FHandwork B;
        for(double S:{-1.,1.})
        {
            FVector C(0,20.4*S,0.);
            B.Rod(C-DykeZ*4.,C+DykeZ*23.7,2.05,1.72,Oak,14);
            B.Oval(C+DykeZ*24.8,{2.57,2.57,2.29},Bronze);
            B.Rod(C,C+DykeZ*4.,3.21,3.21,Iron,14);
            B.Rod(C+DykeZ*19.6,C+DykeZ*22.4,2.17,2.17,Bronze);
            for(int J=0;J<16;++J)B.Hoop(C+DykeZ*(4.83+.96*J),1.87,.434,J%3?Shadow:Cinnabar,11);
        }
        return B;
    }
    FHandwork WaterWheel()
    {
        FHandwork W;
        W.Rod(-DykeX*61.,DykeX*61.,13.,13.,Shadow,16);
        for(double S:{-1.,1.})
        {
            const FVector A=DykeX*(S*33.);
            W.Rod(A-DykeX*7.,A+DykeX*7.,26.,26.,Cut,18);
            W.Rod(A-DykeX*8.,A+DykeX*8.,17.,17.,Iron,18);
            for(double R:{77.,165.,195.})W.Hoop(A,R,R<80.?3.:4.1,Oak,56,Across);
        }
        for(int I=0;I<16;++I)
        {
            const double A=Tau*I/16.;
            const FQuat R(DykeX,A);
            const FVector N=R.RotateVector(DykeY),T=R.RotateVector(DykeZ);
            for(double S:{-1.,1.})
            {
                const FVector C=DykeX*(S*33.);
                W.Box(C+N*105.,{3.,93.,3.1},I%3?Pine:Cut,R);
                Strut(W,C+N*56.,C+N*151.+T*62.,1.68,1.68,Bamboo);
                for(double B:{77.,166.,195.})
                {
                    W.Box(C+N*B,{4.56,5.26,4.88},B>180.?Cinnabar:Cord,R);
                    W.Oval(C+N*B+DykeX*S*4.57,{1.7,2.,2.},Bronze,7,4);
                }
            }
            const FVector C=N*196.;
            // Inclined buckets carry water up the downstream side. The
            // trough is open toward the bank so the pouring edge is visible.
            W.Box(C-T*10.,{35.46,15.,1.57},Pine,R);
            W.Box(C+N*13.,{35.,1.47,10.},Oak,R);
            W.Box(C+N*11.-T*3.,{33.,.91,6.},Cut,R);
            W.Box(C-N*11.,{35.,1.48,7.},Pine,R);
            W.Box(C+DykeX*32.,{1.53,13.,11.},Cut,R);
            W.Rod(C+N*12.4-DykeX*40.,C+N*12.4+DykeX*41.,2.66,2.61,Bamboo,8);
            W.Rod(C-T*11.-DykeX*38.,C-T*11.+DykeX*38.,2.6,2.6,Shadow,8);
        }
        return W;
    }
    FHandwork Sluice()
    {
        FHandwork K;
        K.Rod({118.,0.,-5.},{505.,0.,-5.},10.,10.,Oak,17);
        for(double U:{372.,484.})
        {
            K.Box({U,0.,-113.},{11.,11.,132.},Shadow);
            K.Box({U,0.,-4.},{15.,20.,18.},Pine);
            K.Rod({U-16.,0.,-5.},{U+16.,0.,-5.},14.5,14.5,Iron,16);
            for(double D:{-1.,1.})
            {
                K.Box({U,119.*D,-184.},{6.,6.,75.},Oak);
                Strut(K,{U,0.,-12.},{U,121.*D,-133.},6.,6.,Pine);
                for(double V:{30.,78.,108.})
                    K.Box({U,D*V,-12.-V},{6.6,6.6,6.6},Cord,FQuat(DykeX,-D*.7854));
            }
        }
        // Tapered rack to lead the water off the crown. End pilings
        // continue below low water, including the two taller braces.
        for(double V:{-119.,-5.,47.,166.,295.,367.})
        {
            const double H=V<=47.?134.:134.-(V-47.)*.338;
            K.Rod({361.,V,-242.},{361.,V,H},5.1,4.4,Oak);
            K.Box({361.,V,H-7.},{21.,4.5,5.},Cut);
            K.Box({361.,V,H-21.},{5.2,5.3,4.2},Cord);
        }
        Strut(K,{361.,-76.,82.},{361.,26.,128.},4.,4.,Pine);
        Strut(K,{361.,58.,63.},{361.,142.,95.},4.,4.,Pine);
        K.Box({373.,-35.,134.},{17.,86.,3.},Pine);
        K.Box({358.,-35.,143.},{2.1,86.,11.},Cut);
        K.Box({373.,-119.,143.},{17.,2.,10.},Oak);
        for(int I=0;I<7;++I)K.Box({373.,-109.+23.*I,135.},{17.23,1.62,4.1},Bronze);
        return K;
    }
    // A shallow wooden millrace. The channel under the footbridge feeds
    // the near furrow at the north end of the barley plot.
    constexpr double Half=15.;
    const FVector Race[]={{373.,36.,143.},{367.,72.,124.},{355.,352.,31.},
        {337.,371.,23.},{164.,371.,-4.8},{-347.,371.,-5.7},{-362.,389.,-6.},
        {-362.,851.,-8.6},{-399.,881.,-9.3},{-843.,881.,-11.6}};
    constexpr int RaceEnd=UE_ARRAY_COUNT(Race)-1;
    constexpr double Spills[]={88.,237.,386.};
    double RunLength()
    {
        static const double Length=[](){
            double D=0.;
            for(int I=0;I<RaceEnd;++I)D+=(Race[I+1]-Race[I]).Size();
            return D;
        }();
        return Length;
    }
    FVector Pace(int I)
    {
        return (Race[I+1]-Race[I]).GetSafeNormal();
    }
    FVector Side(int I)
    {
        return FVector::CrossProduct(DykeZ,Pace(I)).GetSafeNormal();
    }
    void Lay(FHandwork& K)
    {
        for(int I=0;I<int(UE_ARRAY_COUNT(Race))-1;++I)
        {
            const FVector N=Side(I),A=Race[I],B=Race[I+1],Dir=Pace(I);
            const auto R=Dir.Rotation().Quaternion();
            const double Span=(B-A).Size();
            const FVector C=(A+B)*.5;
            const double Wide=Half+(I>=6?-3.6:0.);
            K.Box(C-DykeZ*6.8,{.5*Span+4.6,Wide,2.7},Shadow,R);
            for(double D:{1.,-1.})
            {
                // The field faces +Y. Break the sideboard at three mouths,
                // with an inclined apron and short guide boards at each.
                if(I==RaceEnd-1 && D<0.)
                {
                    auto Rim=[&](double Lo,double Hi)
                    {
                        const FVector At=A+Dir*.5*(Lo+Hi)-N*Wide;
                        K.Box(At-DykeZ*2.,{(Hi-Lo)*.5,2.45,6.3},Pine,R);
                        K.Box(At+DykeZ*4.21,{(Hi-Lo)*.5,2.6,.55},Cut,R);
                    };
                    double End=-4.6;
                    for(double Tap:Spills)
                    {
                        Rim(End,Tap-9.4);
                        End=Tap+9.4;
                        const auto Gate=A+Dir*Tap;
                        const auto Here=Gate+DykeY*9.;
                        const auto There=Gate+DykeY*35.-DykeZ*3.2;
                        Strut(K,Here-DykeZ*5.4,There-DykeZ*5.4,11.6,1.72,Oak);
                        for(double S:{-1.,1.})
                        {
                            const auto SidePt=DykeX*10.4*S;
                            Strut(K,Here+SidePt-DykeZ*2.,There+SidePt-DykeZ*2.,1.47,4.31,Pine);
                            K.Oval(Here+DykeY*5.+SidePt+DykeZ*1.91,FVector(1.14),Iron,6,4);
                        }
                    }
                    Rim(End,Span+4.);
                    K.Box(B-DykeZ*2.,{2.2,Wide,6.7},Pine,R);
                    continue;
                }
                K.Box(C+N*D*Wide-DykeZ*2.,{.5*Span+5.1,2.45,6.3},Pine,R);
                K.Box(C+N*D*Wide+DykeZ*4.21,{.5*Span+5.2,2.6,.55},Cut,R);
            }
            for(double Q=17.;Q<Span;Q+=42.)
                K.Box(A+Dir*Q-DykeZ*7.8,{3.41,Wide+3.84,2.94},Oak,R);
        }
        // Culvert boards over the towpath.
        for(int I=0;I<18;++I)
        {
            const double U=104.-I*19.;
            K.Box({U,371.,-.49},{9.32,50.5,2.72},I%4?Pine:Cut);
            for(double D:{-1.,1.})K.Oval({U,371.+D*41.,2.25},{1.46,1.46,.395},Iron,7,3);
        }
        for(double V:{331.,411.})K.Box({-55.,V,-10.},{172.,5.,7.3},Oak);
    }
    constexpr double NetX=551.,HalfNet=134.;
    FHandwork Boom()
    {
        FHandwork K;
        for(double D:{-1.,1.})
        {
            const FVector A(178.,D*62.,13.),B(232.,D*28.,251.);
            K.Box({178.,D*62.,6.},{16.,11.,6.},Oak);
            Strut(K,A,B,6.7,5.26,Pine);
            Strut(K,{222.,D*64.,5.},A+(B-A)*.55,4.4,4.,Oak);
            K.Rod({222.,D*64.,-236.},{222.,D*64.,9.},7.,7.,Shadow);
            BambooPole(K,{136.,D*43.,121.},{NetX,D*3.,238.},5.4,11);
            BambooPole(K,B,{NetX,D*4.,238.},4.13,9);
            Strut(K,{179.,D*54.,10.},{332.,D*17.,179.},3.61,3.7,Cut);
            K.Wire({{160.,D*48.,21.},B,{NetX,D*5.,233.}},1.03,Cord);
            for(double T:{.115,.135,.57,.85,.867,.976})
                K.Rod(A+(B-A)*T,A+(B-A)*(T+.014),8.94,8.94,T>.8?Cinnabar:Cord,10);
        }
        for(double U:{234.,NetX})
        {
            const double W=U<300.?50.:19.,H=U<300.?236.:229.;
            K.Rod({U,-W,H},{U,W,H},3.67,3.67,Iron);
            K.Rod({U,-4.7,H},{U,4.7,H},11.84,11.84,Cut,19);
            K.Hoop({U,0.,H},11.61,1.63,Cord,21,Lateral);
            K.Oval({U,W,H},{4.,3.,4.},Bronze);
        }
        K.Wire({{129.,-14.,72.},{213.,0.,241.},{234.,0.,247.6},{NetX,0.,241.},{NetX+12.,0.,229.}},1.24,Cord);
        return K;
    }
    FVector Bag(double U,double V)
    {
        const double Knot=(1.-U*U)*(1.-V*V);
        return FVector(HalfNet*U*(.83+.17*V*V),HalfNet*V*(.834+.166*U*U),
                       -56.*Knot-17.2*(2.-U*U-V*V));
    }
    FHandwork Meshwork()
    {
        FHandwork K;
        // The fishing net is made of real strands. The corners and rings
        // are tied to flexible split bamboo. No opaque cloth over the river.
        constexpr int N=25;
        for(int J=0;J<=N;++J)
        {
            const double V=-1.+J*(2./N);
            const bool Edge=J==0 || J==N;
            const double R=Edge?1.16:(J%5==0?.49:.318);
            const auto& Dye=Edge?Cord:(J%5==0?Bamboo:Green);
            for(int I=0;I<N;++I)
            {
                const double A=-1.+I*(2./N),B=A+(2./N);
                K.Rod(Bag(A,V),Bag(B,V),R,R,Dye,4,false);
                K.Rod(Bag(V,A),Bag(V,B),R,R,Dye,4,false);
            }
        }
        for(double U:{1.,-1.})for(double V:{1.,-1.})
        {
            const auto Tip=[&](double T){return FVector(U*HalfNet*T,V*HalfNet*T,128.*(1.-T*T));};
            for(int I=0;I<13;++I)
            {
                const FVector A=Tip(I/13.),B=Tip((I+1)/13.);
                K.Rod(A,B,2.34-I*.096,2.31-I*.096,Bamboo,8);
                if(I%3==0)K.Rod(A,FMath::Lerp(A,B,.124),2.76-I*.086,2.76-I*.086,Shadow,8);
            }
            K.Rod(Tip(1.),Tip(1.)+DykeZ*6.,1.88,1.88,Cinnabar,8);
            K.Hoop(Tip(1.),3.7,.84,Iron,10);
            K.Wire({Tip(1.),Tip(.98)+DykeZ*6.,{0.,0.,136.}},.586,Cord);
        }
        K.Oval({0,0,128.},{8.,8.,4.},Shadow,10,6);
        K.Hoop({0.,0.,136.},7.83,1.33,Bronze,14,Lateral);
        return K;
    }
    FHandwork Fish(int I)
    {
        FHandwork B;
        FFinish Tail(I==0?0xca5534:0x927145,.14f,.42f),Back(I==0?0xc78243:0x55746d,.11f,.36f);
        const FFinish Flank(I==0?0xe7c070:0xd2bf97,.18f,.26f);
        B.Oval({0.,0.,0.},{15.6,4.45,6.1},Back,15,8);
        B.Oval({.84,0.,-.75},{14.66,4.53,5.2},Flank,16,8);
        B.Oval({11.68,0.,-.44},{5.16,3.35,3.93},Back,12,8);
        for(double D:{-1.,1.})
        {
            B.Oval({13.7,D*3.15,.81},{.96,.51,.95},Bronze);
            B.Oval({13.7,D*3.51,.81},{.62,.46,.61},Ink);
            B.Oval({-17.46,.0,D*2.13},{6.,.62,2.61},Tail,9,4,FQuat(DykeY,D*.466));
            B.Oval({4.,D*4.36,-1.35},{4.34,.57,1.69},Tail,9,4,FQuat(DykeZ,-D*.32));
            for(int N=0;N<5;++N)
                B.Oval({N*2.59-6.45,4.42*D,.87},{.91,.27,.68},Cord,5,3);
        }
        B.Oval({-2.,0.,5.64},{6.35,.7,2.31},Tail,9,6);
        return B;
    }
    // The left post of the open shed is at (2493,15592). Suspend the
    // whistle clear of the timber, rather than inside the wooden post.
    const FRotator ToyTurn(-12.,-88.,3.);
    const FVector ToyHome(2466.,15594.,140.);
    FHandwork HatPeg()
    {
        FHandwork K;
        const auto Knot=ToyHome+ToyTurn.RotateVector({-3.,0.,7.2});
        const FVector Peg(2466.,Knot.Y,173.);
        K.Rod(Peg+DykeX*26.,Peg-DykeX*4.,1.64,1.42,Oak,9);
        K.Oval(Peg-DykeX*4.5,FVector(1.42,2.15,2.13),Bronze);
        // A loop ready for the toy left hanging after the three calls.
        K.Wire({Knot,Peg-DykeY*1.73,Peg+DykeZ*1.83,Peg+DykeY*1.73,Knot},.427,Cinnabar,6);
        K.Oval(Knot,{1.3,1.37,1.51},Cinnabar);
        return K;
    }
    FHandwork Minnow()
    {
        FHandwork Toy;
        const FFinish Jade(0x12685f,.17f,.37f),Gold(0xe2b256,.37f,.361f);
        Toy.Oval({0.,0.,0.},{13.2,4.25,5.6},Gold,15,8);
        Toy.Oval({-2.,0.,2.8},{9.,3.47,3.5},Cinnabar,12,6);
        Toy.Rod({9.,0.,0.},{16.,0.,0.},3.7,2.53,Jade,13);
        Toy.Rod({15.,0.,0.},{16.6,0.,0.},1.64,1.53,Ink,12);
        for(double D:{-1.,1.})
        {
            Toy.Oval({-14.,0.,D*2.7},{6.,2.,3.1},Cinnabar,10,5,FQuat(DykeY,D*.36));
            Toy.Oval({7.,D*3.7,1.8},{1.45,.81,1.44},Ink);
            Toy.Oval({7.58,D*4.3,2.25},{.58,.37,.56},Cord);
            for(int I=0;I<4;++I)
            {
                const double U=-6.5+I*3.;
                Toy.Oval({U,4.12*D,-.55},{1.36,.63,1.35},Jade);
            }
        }
        Toy.Hoop({-3.,0.,5.83},1.373,.416,Gold,12,Lateral);
        Toy.Hoop({-9.,0.,-5.2},3.6,.76,Gold,15,Lateral);
        Toy.Wire({{-9.,0.,-8.},{-13.,0.,-13.},{-9.,0.,-17.},{-7.,0.,-13.},{-9.,0.,-8.}},.71,Cinnabar,7);
        for(int I=0;I<7;++I)
            Toy.Rod({-9.,0.,-16.},{-17.+I*.66,2.*FMath::Sin(3.71*I),-26.36+1.32*FMath::Cos(double(I))},.43,.21,Cinnabar,5);
        return Toy;
    }
    FHandwork Bob()
    {
        FHandwork K;
        K.Oval({},FVector(4.,4.,8.63),Cinnabar,11,7);
        K.Rod(-DykeZ*7.,DykeZ*17.65,.96,.81,Ink);
        K.Rod(DykeZ*14.,DykeZ*19.,1.15,1.15,0xffdb62);
        K.Rod(-DykeZ,DykeZ*3.5,4.15,4.15,0xffdc98,14);
        K.Hoop({0.,0.,-3.8},3.89,.44,Bronze);
        return K;
    }
    UProceduralMeshComponent* Place(ARiverEaves& H,const FHandwork& K,const FTransform& Frame,FVector C=FVector::ZeroVector)
    {
        auto* M=K.Make(&H,H.GetRootComponent(),true);
        M->SetWorldTransform(FTransform(Frame.GetRotation(),Frame.TransformPosition(C)));
        M->SetCullDistance(13600.f);
        return M;
    }
}

// Mechanical origin and hand constraints share this function so changes
// to the lever cannot put a hand through the wooden grip.
FVector FRiverHarvest::Handhold(bool North,int I,float Stroke)
{
    return Wharf(North).TransformPosition(Pin+FQuat(DykeY,Lever(Stroke)).RotateVector(Arm)
            +FVector(0.,I?20.4:-20.4,12.));
}
void FRiverHarvest::Open(ARiverEaves& Hall)
{
    Furrow=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/River/Surfaces/MPC_Furrow.MPC_Furrow"));
    for(int I:{0,1})
    {
        const auto K=Wharf(!I);
        Place(Hall,Pivot(!I),K);
        Handle[I]=Place(Hall,Treadle(),K,Pin);
        Grip[I]=Place(Hall,Handles(),K);
    }
    const auto North=Wharf(true),South=Wharf(false);
    FHandwork Pack=Sluice();
    Lay(Pack);
    Place(Hall,Pack,North);
    Rotor=Place(Hall,WaterWheel(),North,Hub);
    Place(Hall,Boom(),South);
    Basket=Place(Hall,Meshwork(),South,{NetX,0.,-219.});
    Basket->SetCastShadow(false);
    Whistle=Place(Hall,Minnow(),South);
    Place(Hall,HatPeg(),FTransform::Identity);
    for(int I=0;I<4;I++)
    {
        Catch[I]=Place(Hall,Fish(I),South);
        Float[I]=Place(Hall,Bob(),South);
        Catch[I]->SetVisibility(false);
    }
    FHandwork Blank;
    Blank.Box(FVector::ZeroVector,FVector(1.),Ink);
    Sheet=Place(Hall,Blank,North);
    Spout=Place(Hall,Blank,North);
    Rig=Place(Hall,Blank,South);
    Foam=Place(Hall,Blank,South);
    Thread=Place(Hall,Blank,South);
    for(auto* Mesh:{Sheet,Spout,Rig,Foam,Thread})
    {
        Mesh->ClearAllMeshSections();Mesh->SetVisibility(false);Mesh->SetCastShadow(false);
    }
    Animate();
    DrawNet(0.f);
}
void FRiverHarvest::Animate()
{
    for(int I:{0,1})
    {
        const auto Local=Wharf(!I);
        const FQuat Tilt(DykeY,Lever(Crank[I]));
        Handle[I]->SetWorldRotation(Local.GetRotation()*Tilt);
        Grip[I]->SetWorldLocation(Local.TransformPosition(Pin+Tilt.RotateVector(Arm)));
    }
    Rotor->SetWorldRotation(Wharf(true).GetRotation()*FQuat(DykeX,Turn*Tau/360.));
}
namespace
{
    const FFinish Brook(0x669092,.174f,.242f),SplashDye(0xd0ded1,.247f,.271f),
        Current(0x96b4ad,.23f,.17f),Sun(0xebc472,.1f,.46f);
    void Update(const FHandwork& Mesh,UProceduralMeshComponent* Part)
    {
        if(!Mesh.P.Num()){Part->SetVisibility(false);return;}
        // A near surface is refreshed without reallocating sections unless
        // the strand count changes (e.g. another reach filled with water).
        const auto* L=Part->GetProcMeshSection(0);
        Mesh.Apply(Part,L && L->ProcVertexBuffer.Num()==Mesh.P.Num() &&
                         L->ProcIndexBuffer.Num()==Mesh.Faces.Num());
        Part->SetVisibility(true);
    }
    FVector FloatAt(int I,double Depth,float Life)
    {
        FVector P=Bag((I&1?.812:-.812),(I>1?.812:-.812));
        P.X+=NetX;
        const double T=FMath::Max(0.,(Depth+162.)/149.);
        P.Z=FMath::Max(-202.+3.4*FMath::Sin(Life*5.81+I*1.57),Depth+P.Z+7.);
        P.X+=FMath::Sin(I*1.812+Life*2.41)*(1.81+8.*T);
        P.Y+=FMath::Cos(I*.86+Life*2.31)*(2.44+7.6*T);
        return P;
    }
}
void FRiverHarvest::DrawNet(float Travel)
{
    const auto Frame=Wharf(false);
    const double L=FMath::SmoothStep(.0,1.,double(Travel));
    const double High=-225.+196.*L;
    const double Sway=FMath::Sin(Time*1.741)*(.8+4.*L);
    const FVector Centre(NetX,Sway,High);
    FHandwork Lines;
    Lines.Rod({NetX+12.,0.,229.},Centre+DykeZ*141.,1.31,1.36,Cord,7);
    Basket->SetWorldLocation(Frame.TransformPosition(Centre));
    for(int I=0;I<4;++I)
    {
        const bool Mark=I==0 || I==2;
        FVector A=FloatAt(I,High,Time);
        A.Y+=Sway;
        A.Z-=Mark && Stage==Reach::Fishing?Quick*(I?10.:13.):0.;
        const double Cant=FMath::Sin(Time*4.3+I)*.078+Quick*(Mark?.76:.18);
        Float[I]->SetWorldTransform(FTransform(Frame.GetRotation()*FQuat(DykeX,Cant),Frame.TransformPosition(A)));
        Lines.Rod(A-DykeZ*5.,Centre+Bag(I&1?.812:-.812,I>1?.812:-.812),.517,.51,Cord,5);
    }
    Update(Lines,Rig);
    FHandwork Waves;
    const double Bloom=Time-SignTime;
    if(Bloom>=0. && Bloom<2.43 && Stage==Reach::Fishing)
    {
        for(int I=0;I<3;++I)
        {
            const double U=Bloom-I*.37;
            if(U<=0. || U>1.67)continue;
            const double R=13.+67.*U;
            auto At=[&](double Q){return FVector(NetX-21.+R*FMath::Cos(Q),R*.71*FMath::Sin(Q),-199.3+FMath::Cos(Q*5.+U)*.74);};
            for(int J=0;J<39;++J)
            {
                if((J+I)%8==0)continue;
                const double W=(1.-U/1.68)*(1.13+.51*FMath::Sin(.551*J+I));
                Waves.Rod(At(J*Tau/39.),At((J+1)*Tau/39.),W,W*.97,J%2?SplashDye:Current,4,false);
            }
        }
    }
    Update(Waves,Foam);
    const bool Caught=Landed && (Stage==Reach::Raising || Stage==Reach::Inspect || Stage==Reach::Lowering);
    for(int I=0;I<4;++I)
    {
        const double S=I&1?1.:-1.;
        const double A=I*1.65+Time*(4.7+.5*I);
        const double Hop=FMath::Max(0.,FMath::Sin(A));
        const double Urge=FMath::Clamp(Quick*1.68f,0.f,1.f);
        FVector Pt=Centre+FVector(S*(24.+7.*FMath::Sin(A*.83)),I<2?15.:-22.,-78.+26.*Hop*Hop);
        double Scale=I==0?1.4:.77+.11*I;
        double Cant=S*.75+.18*Hop;
        if(!Caught)
        {
            Pt={NetX-62.+I*28.+(1.-Urge)*S*84.,36.*S+31.*FMath::Sin(A*.612),-242.+Urge*45.+8.*Hop};
            Cant=.07;
        }
        const bool See=Caught || (Stage==Reach::Fishing && Quick>.12f);
        Catch[I]->SetVisibility(See);
        if(See)Catch[I]->SetWorldTransform(FTransform(Frame.GetRotation()*FQuat(DykeZ,S*1.17+A*.057)*
            FQuat(DykeY,.4*FMath::Sin(A*1.4))*FQuat(DykeX,Cant),Frame.TransformPosition(Pt),FVector(Scale)));
    }
    const bool Kept=Report>=2;
    const float Pickup=FMath::SmoothStep(.0f,1.29f,Time-Panel);
    const bool Showing=Kept && Pickup<1.f;
    const bool OnLine=Caught && !Kept;
    const bool AtHome=Returned && !Showing;
    Whistle->SetVisibility(OnLine || Showing || AtHome);
    if(OnLine || Showing)
    {
        const FVector Knot=Centre+Bag(-.325,.491)+FVector(0.,0.,9.);
        const FVector Carve=FMath::Lerp(Knot,FVector(424.,-83.,-24.),Showing?Pickup:0.f);
        Whistle->SetWorldTransform(FTransform(Frame.GetRotation()*FQuat(DykeZ,.654+Sway*.023+Pickup*.353)*
            FQuat(DykeX,-.636),Frame.TransformPosition(Carve),FVector(Showing?1.f-FMath::SmoothStep(.73f,1.f,Pickup):1.f)));
    }
    if(AtHome)
    {
        // Hung from the corner lashing on the child's threshing shed.
        Whistle->SetWorldTransform(FTransform(ToyTurn,ToyHome));
    }
    FHandwork Drips;
    const double T=Time-Dropped;
    if(High>-160. && T>=0. && T<2.83)
    {
        for(int J=0;J<39;++J)
        {
            const double U=FMath::Frac(J*.66137+T*1.683);
            const FVector A=Centre+Bag(.81*FMath::Sin(J*2.17),.793*FMath::Cos(J*1.273));
            const FVector B=A-DykeZ*(U*U*168.);
            if(B.Z<-200. || A.Z<-198.)continue;
            Drips.Rod(B,B-DykeZ*(1.17+8.*U),.656,.35,J%3?Current:SplashDye,4,false);
        }
    }
    Update(Drips,Thread);
}
void FRiverHarvest::DrawTrough()
{
    FHandwork Stream,Churn;
    if(Water>.001f)
    {
        // Filling front travels down the graded launder, then under the
        // footpath and along the ridge of the field.
        const double End=Water*RunLength();
        double Walked=0.;
        for(int I=0;I<int(UE_ARRAY_COUNT(Race))-1 && Walked<End;++I)
        {
            const FVector N=Side(I),V=Pace(I);
            const double D=FVector::Distance(Race[I],Race[I+1]);
            const double Span=FMath::Min(End-Walked,D);
            const double Wide=Half+(I>=6?-5.46:-1.85);
            auto StepAt=[&](double U)
            {
                const double Ripple=FMath::Sin((Walked+U)*.093-Time*6.)+.77*FMath::Sin(U*.21-Time*9.41);
                return Race[I]+V*U+DykeZ*(.83+.61*Ripple);
            };
            for(double J=0.;J<Span;J+=12.)
            {
                const double Finish=FMath::Min(Span,J+12.);
                const FVector A=StepAt(J),B=StepAt(Finish);
                const FVector Edge=N*Wide;
                Stream.Quad(A-Edge,B-Edge,B+Edge,A+Edge,DykeZ,I<4?Current:Brook);
                for(int T=0;T<2;++T)
                {
                    double Sideways=FMath::Sin(J*.034+I*2.23+T*3.8+Time*.75);
                    const FVector Shift=N*(Sideways*Wide*.81)+DykeZ*.44;
                    const double U=FMath::Frac((J+Time*62.)/48.+T*.73);
                    const double R=.65*FMath::Sin(U*UE_DOUBLE_PI)+.17;
                    Stream.Rod(A+Shift,B+Shift,R,.126,T?Current:SplashDye,4,false);
                }
            }
            if(I==RaceEnd-1)
            {
                int Row=0;
                for(double Tap:Spills)
                {
                    ++Row;
                    const double Reach=FMath::Clamp((Span-Tap)/42.,0.,1.);
                    if(Reach<.01)continue;
                    const auto Gate=Race[I]+V*Tap;
                    // Stream over the lip; below the mouth it falls clear of
                    // the wood and spreads out over the low bare margin.
                    auto Down=[&](double U)
                    {
                        double S=FMath::Clamp((U-.482)/.458,0.,1.);
                        double H=FMath::Lerp(Gate.Z+1.-6.4*U,-16.42,S*S);
                        return FVector(Gate.X+U*U*2.5*FMath::Sin(Row*3.4),Gate.Y+9.+U*57.,
                            H+.244*FMath::Sin(U*17.-Time*7.41+Row));
                    };
                    for(int J=0;J<10;++J)
                    {
                        const double Q=.1*J*Reach,R=Q+.1*Reach;
                        const auto A=Down(Q),B=Down(R);
                        auto SpanAt=[Row](double U)
                        {
                            return DykeX*(8.+U*U*U*(4.+2.85*FMath::Sin(U*12.+Row)));
                        };
                        const FVector X=SpanAt(Q),Y=SpanAt(R);
                        Stream.Quad(A-X,A+X,B+Y,B-Y,DykeZ,Q<.5?Brook:Current);
                        const double Flake=.5+.5*FMath::Sin(Time*7.8-Q*16.+5.1*Row);
                        Stream.Rod(A-X*.68+DykeZ*.33,B-Y*.68+DykeZ*.33,.31+.497*Flake,.35,SplashDye,5,false);
                        Stream.Rod(A+X*.54+DykeZ*.28,B+Y*.54+DykeZ*.28,.372,.71-.55*Flake,Current,4,false);
                    }
                    if(Reach>.82 && Pour>.04f)for(int J=0;J<8;++J)
                    {
                        const double U=FMath::Frac(Time*3.14+.63*J+Row);
                        const auto Drop=Down(.835)+FVector(11.*FMath::Sin(J*4.),3.*U,23.*U*(1.-U));
                        Stream.Oval(Drop,FVector(.67,.968,.801),SplashDye,5,3);
                    }
                }
            }
            Walked+=D;
        }
    }
    if(Pour>.01f)
    {
        // Water spills as the bucket goes past the vertical. Use a
        // ballistic arc from each actual raised lip into the collector.
        for(int J=0;J<16;++J)
        {
            const double Angle=Turn*Tau/360.+J*Tau/16.;
            const double Q=FMath::Cos(Angle);
            if(FMath::Sin(Angle)<.71 || Q>.135 || Q<-.573)continue;
            const double Part=FMath::Sin(UE_DOUBLE_PI*(.135-Q)/.708);
            const FVector Begin=Hub+FQuat(DykeX,Angle).RotateVector({-35.,198.,-6.});
            for(int K=0;K<7;++K)
            {
                auto Route=[&](double U){
                    const double Whirl=FMath::Sin(Time*23.4+K*2.71+U*.43);
                    return Begin+FVector(-24.*U+Whirl*U*2.,(K-3.)*2.16-6.*U+2.*Whirl*U,
                        U*4.6-(Begin.Z-136.+Whirl*.85)*U*U);
                };
                const double Radius=(2.776-.33*FMath::Abs(K-3.))*FMath::Sqrt(Part*Pour);
                for(int N=0;N<6;++N)
                    Churn.Rod(Route(N/6.),Route((N+1)/6.),Radius,Radius*.937,K%3?Current:SplashDye,5,false);
                const FVector Drop=Route(1.);
                const double U=FMath::Frac(Time*4.+K*.38);
                const FVector R=Drop+FVector(-12.*U,5.*(K-3.)*U,33.*U*(1.-U));
                Churn.Oval(R,FVector(FMath::Max(.33,Radius*.84)),SplashDye,5,3);
            }
        }
        Churn.Box({373.,-33.,139.},{12.,84.,1.55+FMath::Cos(Time*11.)*.7},Brook);
    }
    Update(Stream,Sheet);
    Update(Churn,Spout);
}
