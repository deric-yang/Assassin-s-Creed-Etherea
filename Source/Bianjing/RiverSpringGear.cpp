#include "RiverSpring.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "ProceduralMeshComponent.h"

// Model the cranks, finger rests and paper in each mark's centimetre frame.
// Bearings are static. Moving surfaces and the hand constraints share poses.
namespace
{
    using River::FHandwork;
    using River::FFinish;
    using Part=UProceduralMeshComponent;
    const FVector Front(1.,0.,0.),Side(0.,1.,0.),Top(0.,0.,1.);
    const FQuat Face(Side,UE_HALF_PI),End(Front,UE_HALF_PI);
    const FVector Zero=FVector::ZeroVector;
    const FFinish Alder(0x944e2b),Split(0xc38747),Hon(0xe8bd79),Dusk(0x493024),Paint(0x9c2424),
        Rust(0xbb4228),Ash(0xf3ddab),Cold(0x6697a6),Teal(0x3a6766),Deep(0x193239),
        Cloison(0x518c90,.39f,.34f),Coal(0x22252b),Milk(0xf6e6c4),Brass(0xd9a359,.56f,.314f),
        Gilt(0xf7c668,.71f,.29f),Soot(0x271c17),Sun(0xf8b728),Vermilion(0xf3441a);
    const FVector Axle(35.9,19.,117.);
    const FFinish Notes[]={Hon,Paint,Cold};

    Part* At(ARiverEaves& H,const FHandwork& K,const FTransform& Space,FVector Place=FVector::ZeroVector)
    {
        auto* C=K.Make(&H,H.GetRootComponent(),true);
        C->SetWorldTransform(FTransform(Space.GetRotation(),Space.TransformPosition(Place)));
        return C;
    }
    void Move(Part* C,const FTransform& S,FVector V,FQuat Rot=FQuat::Identity)
    {
        C->SetWorldTransform(FTransform((S.GetRotation()*Rot).GetNormalized(),S.TransformPosition(V)));
    }
    void Renew(Part* C,const FHandwork& K)
    {
        K.Apply(C,C->GetNumSections()>0 && C->GetProcMeshSection(0)->ProcVertexBuffer.Num()==K.P.Num());
    }
    void Peg(FHandwork& K,FVector A,FVector B,double R,const FFinish& Finish)
    {
        K.Rod(A,B,R,R,Finish,10);
    }
    FHandwork Mill()
    {
        FHandwork K;
        const FVector P(82.,-22.,75.2);
        K.Turn(P,{{0.,0.,0.},{19.,17.,0.},{23.,21.,9.3},{23.,21.,13.1},
            {21.,19.,13.4},{19.,17.,7.2},{.001,.001,4.2}},Cloison,24);
        K.Oval(P+Top*9.8,{21.,18.9,.54},Teal);
        for(int I=0;I<33;++I)
        {
            double A=I*2.39996,R=FMath::Sqrt(I+.2)*3.;
            const FVector V=P+FVector(R*FMath::Cos(A),.94*R*FMath::Sin(A),10.1+1.37*FMath::Sin(13.*A));
            K.Oval(V,{3.21,2.,1.91},I%3?Ash:Hon,9,5,FQuat(Top,A));
        }
        K.Box({77.,19.,79.},{29.,19.,3.86},Dusk);
        for(double X:{54.,101.})
        {
            K.Box({X,19.,98.},{2.76,3.,19.},Alder);
            K.Rod({X-3.,19.,117.},{X+3.,19.,117.},4.4,4.4,Brass,13);
            for(double D:{-1.,1.})
                Peg(K,{X,19.+D*15.,81.},{X,19.,107.},1.573,Split);
        }
        for(double Y:{-38.,-27.,-16.,-5.})
        {
            Peg(K,{98.,Y,75.},{98.,Y,103.},.887,Split);
            K.Oval({98.,Y,103.},{1.63,1.63,1.5},Hon);
        }
        for(double Z:{90.,101.5})Peg(K,{98.,-41.,Z},{98.,0.,Z},1.01,Split);
        return K;
    }
    FHandwork MillRotor()
    {
        FHandwork K;
        const FVector J(0.,0.,9.13);
        Peg(K,Front*7.,Front*72.,1.47,Dusk);
        K.Box({6.,0.,4.5},{1.62,1.18,6.31},Alder);
        Peg(K,J+Front*5.9,J+Front*10.5,1.51,Hon);
        Peg(K,J+Front*9.23,J+Front*10.5,1.838,Brass);
        for(double L:{26.,58.})
        {
            K.Hoop(Front*L,18.61,1.18,Split,24,Face);
            for(int I=0;I<6;++I)
            {
                const FVector Ray=FQuat(Front,I*UE_PI/3.).RotateVector(Top);
                K.Rod(Front*L,Front*L+Ray*19.,1.35,.88,Alder,7);
                if(L<31.)Peg(K,Front*L+Ray*15.95,Front*58.+Ray*15.95,1.,Hon);
            }
        }
        return K;
    }
    FHandwork Spun()
    {
        FHandwork K;
        for(int I=0;I<5;++I)
        {
            const double D=32.+I*4.328;
            Peg(K,Front*D,Front*(D+4.48),16.89,I%3?Milk:Ash);
            K.Hoop(Front*(D+3.771),17.,.354,I==3?Paint:Hon,18,Face);
        }
        return K;
    }

    FHandwork WindTable()
    {
        FHandwork K;
        K.Box({82.,-2.,82.},{27.,46.,6.21},Dusk);
        K.Box({82.,-2.,89.},{28.,46.6,1.06},Alder);
        K.Box({75.,-17.5,95.},{20.,17.,5.721},Paint);
        for(double S:{-1.,1.})
        {
            Peg(K,{99.,S*63.,75.},{99.,S*63.,164.},3.86,Alder);
            for(double Z:{84.,153.,160.})K.Hoop({99.,S*63.,Z},3.91,.777,Brass);
        }
        Peg(K,{99.,-68.,160.},{99.,68.,160.},2.1,Brass);
        for(int I=0;I<3;++I)
        {
            const double Y=17.3+9.8*(I-1);
            const FVector P(71.,Y,90.);
            double Height=I==0?57.:I==1?32.:43.;
            K.Rod(P,P+Top*Height,3.44,3.31,Hon,12);
            K.Hoop(P+Top*Height,3.27,.4,Notes[I],13);
            K.Rod(P+Top*Height,P+Top*(Height+.23),2.79,2.77,Soot);
            for(int J=0;J<4;++J)
            {
                const FVector V=P+Top*(Height*(J*.21+.18));
                K.Hoop(V,3.38,.426,J==2?Brass:Alder,13);
                K.Oval(V-Front*3.33+Top*2.,{.31,.7,.717},Soot,9,4);
            }
            Peg(K,P+Top*16.,FVector(48.,Y,105.),1.41,Alder);
            Peg(K,{48.,Y,75.},{48.,Y,106.},2.252,Dusk);
        }
        for(int J=0;J<5;++J)
        {
            const FVector A(72.,-18.,100.7+J*1.72);
            K.Box(A,{14.,13.,.916},J%2?Dusk:Split);
        }
        return K;
    }
    FHandwork Body(int I)
    {
        FHandwork K;
        const FFinish Coat=I==0?FFinish(0x928779):I==1?Rust:Cold;
        K.Oval({0.,0.,0.},{11.6,6.1,6.03},Coat,13);
        K.Oval({2.,0.,-2.89},{8.7,5.9,4.31},Ash,14);
        K.Oval({7.81,0.,5.194},{5.86,5.32,5.43},Coat,15);
        K.Rod({11.5,0.,4.31},{17.1,0.,4.68},1.638,.1,Sun,6);
        for(double S:{-1.,1.})
        {
            const FVector E(10.2,S*4.6,6.277);
            K.Oval(E,FVector(1.207),Ash,9);
            K.Oval(E+Side*S*.47,FVector(.896),Coal,9);
            K.Oval(E+Side*S*1.17+Top*.331,FVector(.25),Milk,6,3);
            Peg(K,{-1.41,S*2.33,-5.71},{.0,S*3.6,-9.21},.3,Alder);
            K.Rod({-6.,0.,.63},{-22.,S*3.2,2.71},3.2,.641,Coat,8);
        }
        return K;
    }
    FHandwork Feather(int I,int S)
    {
        FHandwork K;
        for(int J=0;J<8;++J)
        {
            double A=J*.166;
            FVector H(-15.*FMath::Sin(A),S*19.*FMath::Cos(A),-2.6+J*.67);
            H.X-=3.65;
            K.Rod({-.14*J,.31*S,0.},H,2.797,.307,J==1?Hon:Notes[I].Tone(.731+.058*J),7);
        }
        return K;
    }
    FHandwork Dart()
    {
        FHandwork K;
        K.Rod(Zero,-Front*4.,.17,1.19,Brass);
        K.Rod(-Front*3.92,-Front*56.,.711,.658,Hon);
        for(double L:{8.,12.,17.,45.,47.,53.,54.})Peg(K,-Front*L,-Front*(L+.73),.775,Paint);
        for(int I=0;I<3;++I)
        {
            const FVector V=FQuat(Front,I*2.*UE_PI/3.).RotateVector(Top);
            K.Quad(-Front*42.,V*2.14-Front*49.,V*2.76-Front*55.,-Front*54.,
                V.Cross(Front),I?Vermilion:Sun,true);
        }
        return K;
    }
    FHandwork Winch()
    {
        FHandwork K;
        Peg(K,-Side*21.,Side*12.,1.65,Dusk);
        for(double S:{-1.,1.})
        {
            K.Hoop(Side*S*9.,9.76,.979,Alder,24,End);
            for(int J=0;J<6;++J)
            {
                const FVector V=FQuat(Side,J*UE_PI/3.).RotateVector(Top);
                Peg(K,Side*S*9.,Side*S*9.+V*10.31,.807,Hon);
            }
        }
        Peg(K,-Side*8.,Side*8.,6.411,Ash);
        for(int J=0;J<15;++J)K.Hoop(Side*(J-7.),6.37,.417,J%4?Ash:Rust,16,End);
        Peg(K,Side*10.+Top*6.83,Side*21.+Top*6.83,1.646,Split);
        K.Oval(Side*21.1+Top*6.83,FVector(1.83),Brass);
        return K;
    }

    // Bamboo bow, curled wings and split tail. The line comes out on
    // the concave side. Thin panels have distinct faces from both banks.
    FHandwork Swallow()
    {
        FHandwork K;
        auto P=[](double Y,double Z)
        {
            return FVector(8.63*FMath::Square(Y/78.)+.13*FMath::Abs(Z)-4.,Y,Z);
        };
        for(double D:{-1.,1.})
        {
            auto Q=[&](double A,double B,double C,double V,double U,double W,double L,double M,const FFinish& Dye)
            {
                K.Quad(P(A*D,B),P(C*D,V),P(U*D,W),P(L*D,M),-Front,Dye,true);
            };
            Q(0.,36.,12.,33.,15.,-12.,0.,-19.,Milk);
            Q(0.,-10.,15.,-8.,38.,-59.,10.,-42.,Deep);
            Q(12.,-22.,19.,-19.,29.,-47.,16.,-34.,Paint);
            Q(0.,-9.,12.,-4.,16.,-15.,0.,-24.,Rust);
            Q(12.,33.,39.,49.,31.,-6.,15.,-12.,Teal);
            Q(39.,49.,85.,35.,57.,4.,31.,-6.,Deep);
            Q(16.,31.,39.,44.,50.,30.,19.,17.,Paint);
            for(int J=0;J<6;++J)
            {
                double A=29.+6.7*J;
                Q(A,12.+2.6*J,A+6.2,14.+2.6*J,A+8.,-2.1+2.43*J,A+4.2,5.+2.6*J,J%2?Ash:Cold);
            }
            // The far side is seen when the camera has passed the kite.
            // Thin umber slats, copper tail bands and a pair of silk eyes
            // sit proud of the convex paper and remain legible against trees.
            auto Back=[&](double A,double B){return P(D*A,B)+Front*2.76;};
            K.Quad(Back(17.,27.),Back(39.,43.),Back(57.,32.),Back(26.,8.),Front,Paint,true);
            K.Quad(Back(15.,-13.),Back(27.,-36.),Back(34.,-52.),Back(22.,-36.),Front,Rust,true);
            K.Oval(Back(33.,25.)+Front*1.41,{.86,8.14,8.14},Ash,14,6);
            K.Oval(Back(33.,25.)+Front*2.1,{.97,6.01,6.01},Deep,14,6);
            K.Oval(Back(32.,25.)+Front*2.85,{.77,2.31,2.31},Cloison,11,5);
            for(int I=0;I<4;++I)
            {
                const FVector Mark=Back(48.+5.3*I,16.+I*2.6)+Front*2.;
                K.Rod(Mark,Mark+FVector(1.04,9.*D,8.),1.96,.38,I%2?Cold:Milk,6);
            }
            Peg(K,P(0.,28.),P(D*85.,35.),.793,Hon);
            Peg(K,P(0.,15.),P(D*38.,-59.),.682,Hon);
            K.Oval(P(D*33.,31.)-Front*1.2,{1.06,5.4,5.4},Ash,10,6);
            K.Oval(P(D*33.,31.)-Front*1.9,{1.,3.75,3.75},Teal,10,6);
            K.Oval(P(D*9.,36.)-Front*2.97,FVector(4.7),Ash,14);
            K.Oval(P(D*9.,37.)-Front*5.37,FVector(3.1),Coal,12);
        }
        K.Oval({.36,0.,34.},{4.8,14.,11.},Deep,19);
        K.Rod({-4.,0.,32.},{-13.,0.,27.},4.,.103,Paint,5);
        Peg(K,P(0.,-23.),P(0.,44.),.613,Split);
        K.Wire({P(0.,26.),{-21.,0.,0.},P(0.,-18.)},.362,Dusk);
        return K;
    }
}

void FRiverSpring::Build(ARiverEaves& H)
{
    const auto& R=Frames[Reel];
    const auto& B=Frames[Pipes];
    const auto& A=Frames[Pitch];
    const auto& K=Frames[Kite];
    At(H,Mill(),R);
    Spindle=At(H,MillRotor(),R,Axle);
    // A free bearing on the rod lets the wooden grip remain vertical.
    FHandwork Knob;
    Peg(Knob,Front*10.,Front*10.-Top*7.33,1.21,Brass);
    Peg(Knob,Front*10.-Top*7.33,-Top*7.33,1.28,Alder);
    Peg(Knob,-Top*7.5,Top*7.16,1.67,Hon);
    for(double S:{-7.25,7.05})Peg(Knob,Top*S,Top*(S+.8),1.859,Brass);
    Crank=At(H,Knob,R,Axle+Top*9.13);
    Bobbin=At(H,Spun(),R,Axle);
    FHandwork Blank;
    Blank.Box(Zero,FVector(.14),Soot);
    Threads=At(H,Blank,R);
    At(H,WindTable(),B);
    for(int I=0;I<3;++I)
    {
        FHandwork P;
        P.Rod({7.,0.,-14.},{7.,0.,0.},1.46,1.42,Hon);
        P.Rod({7.,0.,0.},{-1.,0.,0.},1.611,1.72,Notes[I]);
        P.Oval(Zero,{3.73,3.71,1.74},Notes[I]);
        P.Hoop(Zero,3.54,.341,Brass,15);
        Plugs[I]=At(H,P,B);
        Bird[I]=At(H,Body(I),B);
        for(int J=0;J<2;++J)Plume[I][J]=At(H,Feather(I,J?1:-1),B);
    }
    FHandwork Handle;
    Handle.Box({18.,.0,-5.87},{18.2,1.38,1.412},Alder);
    Peg(Handle,{34.,0.,-5.87},{34.,0.,0.},1.7,Alder);
    Handle.Rod({0.,0.,-6.3},{0.,0.,6.5},1.72,1.61,Split);
    Handle.Box({35.,.0,0.},{7.98,10.,1.3},Split);
    Fan=At(H,Handle,B);
    Shaft=At(H,Dart(),A);
    FHandwork Aim;
    Aim.Oval(Zero,FVector(3.15),Vermilion);
    Aim.Rod({0.,0.,-12.},{0.,0.,-2.},.6,2.6,Paint);
    Aim.Hoop(Zero,3.451,.482,Sun,15,Face);
    Target=At(H,Aim,A);
    FHandwork Ring;
    Ring.Hoop(Zero,8.5,.88,Gilt,40,Face);
    for(double D:{-1.,1.})Ring.Rod(Side*D*8.,Side*D*14.,.8,.371,Gilt);
    Hoop=At(H,Ring,A,{428.8,0.,108.});
    Roll=At(H,Winch(),K);
    Sail=At(H,Swallow(),K);
    Wire=At(H,Blank,K);
    Braid=At(H,Blank,K);
    FHandwork Gold,Bell;
    Gold.Hoop({-7.,.0,-.21},10.12,1.431,Gilt,31,Face);
    Gold.Hoop({2.,.0,.35},9.82,1.24,Gilt,32,Face);
    Gold.Hoop({2.,.0,.35},6.35,1.,Paint,28,Face);
    Gold.Oval({2.,.0,.35},{.78,3.9,3.9},Sun);
    for(int I=0;I<8;++I)
    {
        FVector Q=FQuat(Front,I*UE_PI*.25).RotateVector(Top);
        Gold.Rod(-Front*7.+Q*3.,-Front*7.+Q*11.,.86,.275,Gilt);
    }
    for(double D:{-1.,1.})
    {
        Bell.Rod({.45,8.*D,38.},{.45,8.*D,53.},2.41,2.071,Hon,11);
        Bell.Hoop({.45,8.*D,49.},2.213,.471,Paint);
    }
    Knot=At(H,Gold,K);Tassel=At(H,Bell,K);
    for(auto* C:{Wire,Threads,Braid,Target,Hoop})C->SetCastShadow(false);
}

void FRiverSpring::Rest(int32 I)
{
    if(I==Reel)
    {
        Move(Spindle,Frames[I],Axle);
        Move(Crank,Frames[I],Axle+Top*9.13);
        Move(Bobbin,Frames[I],Axle);
        Threads->SetVisibility(false);
    }
    else if(I==Pipes)
    {
        Move(Fan,Frames[I],{36.5,-18.9,119.});
        for(int J=0;J<3;++J)
        {
            Move(Plugs[J],Frames[I],{39.72,17.3+(J-1)*9.8,119.87});
            Bird[J]->SetVisibility(Won[Pipes]);
            for(auto* C:Plume[J])C->SetVisibility(Won[Pipes]);
            if(Won[Pipes])Flight(J,1.);
        }
    }
    else if(I==Pitch)
    {
        Shaft->SetVisibility(false);
        Target->SetVisibility(false);
        Hoop->SetVisibility(false);
    }
    else
    {
        Roll->SetVisibility(false);
        Wire->SetVisibility(false);
        Braid->SetVisibility(false);
        Knot->SetVisibility(false);
        Tassel->SetVisibility(false);
        Sail->SetVisibility(false);
    }
}

void FRiverSpring::DrawReel(float T)
{
    const auto& R=Frames[Reel];
    const FVector D=Palm(1,T)-Axle;
    const double A=-FMath::Atan2(D.Y,D.Z);
    Move(Spindle,R,Axle,FQuat(Front,A));
    Move(Crank,R,Palm(1,T));
    Move(Bobbin,R,Axle,FQuat(Front,A));
    const FVector Here=Palm(0,T);
    const FVector SpunAt=Axle+Front*37.-Top*16.78;
    FHandwork Strand;
    auto Span=[&](FVector Start,FVector Last,double Sag,const FFinish& Color)
    {
        FVector Q=Start;
        for(int J=1;J<=14;++J)
        {
            double U=J/14.;
            const FVector Next=FMath::Lerp(Start,Last,U)-Top*(4.*Sag*U*(1.-U));
            Strand.Rod(Q,Next,.237,.237,Color,6,false);
            Q=Next;
        }
    };
    for(int I=0;I<4;++I)
        Span({77.+6.*I,-29.+4.*I,86.},Here,.4+1.17*I,Milk);
    Span(Here,SpunAt,Slack(T)*17.04,Vermilion);
    for(int J=0;J<3;++J)
        Strand.Hoop(Axle+Front*(31.92+8.*J),17.17,.65,J<Turn?Rust:Ash,31,Face);
    Renew(Threads,Strand);Threads->SetVisibility(true);
}

void FRiverSpring::Flight(int I,double U)
{
    const auto& B=Frames[Pipes];
    const double D=I==1?1.:-1.;
    const double T=FMath::SmoothStep(0.,1.,U);
    FVector Land(99.,-34.+36.*I,171.67);
    const FVector Fly=FMath::Lerp(FVector(83.,373.*D,243.),Land,T)
        +FVector(-48.,0.,36.)*FMath::Sin(UE_PI*T);
    const FQuat Yaw(Top,-D*UE_HALF_PI-.853*D*T);
    Move(Bird[I],B,Fly,Yaw);
    for(int J=0;J<2;++J)
    {
        const double S=J?1.:-1.;
        const double Flutter=FMath::Sin(U*47.)*1.096;
        const double Fold=FMath::SmoothStep(.78,1.,T);
        Move(Plume[I][J],B,Fly+Yaw.RotateVector({2.,4.6*S,1.62}),
             Yaw*FQuat(Top,S*1.287*Fold)*FQuat(Front,S*FMath::Lerp(Flutter,-.104,Fold)));
    }
}

void FRiverSpring::DrawPipe(float T)
{
    const float A=T-Action;
    const double Press=FMath::SmoothStep(.0f,.365f,A)*(1.-FMath::SmoothStep(.688f,1.255f,A));
    Move(Fan,Frames[Pipes],Palm(0,T));
    for(int I=0;I<3;++I)
    {
        const bool Seen=I<Answers;
        Bird[I]->SetVisibility(Seen);
        for(auto* C:Plume[I])C->SetVisibility(Seen);
        if(Seen)Flight(I,I==Answers-1 && bLine && bSpent?FMath::Clamp((double(A)-1.06)/1.492,.0,1.):1.);
        Move(Plugs[I],Frames[Pipes],{39.72,17.3+9.8*(I-1),119.87-(I==Tone?4.672*Press:0.)});
    }
}

void FRiverSpring::DrawArrow(float T)
{
    const double A=T-Action;
    const auto& F=Frames[Pitch];
    Target->SetVisibility(!bDraw);
    Hoop->SetVisibility(!bDraw);
    const double S=Drift();
    Move(Target,F,{428.8,S,108.});
    Shaft->SetVisibility(T>.741f);
    if(!bDraw || A<.412)
    {
        const double Carry=.81+.21*FMath::Sin(2.41*T);
        FVector Direction(Carry,-.041,1.);
        const double Release=bDraw?FMath::SmoothStep(.178,.412,A):0.;
        const FVector Aim=(ArrowPath(.002,Offset)-ArrowPath(0.,Offset)).GetSafeNormal();
        Direction=FMath::Lerp(Direction.GetSafeNormal(),Aim,Release).GetSafeNormal();
        const FVector Hold=Palm(1,T)+Direction*28.87;
        Move(Shaft,F,Hold,Direction.ToOrientationQuat());
    }
    else
    {
        const double U=A-.412;
        FVector Dir=(ArrowPath(U+.003,Offset)-ArrowPath(FMath::Max(0.,U-.003),Offset)).GetSafeNormal();
        if(U>.96)
        {
            const FVector K=(ArrowPath(.963,Offset)-ArrowPath(.961,Offset)).GetSafeNormal();
            const bool Win=FMath::Abs(Offset)<8.26;
            const double Blend=FMath::SmoothStep(.961,Win?1.041:1.207,U);
            const FVector Exit=Win?FVector(.036*FMath::Sin((U-.963)*33.)*FMath::Exp(-4.*(U-.963)),Offset*.002,-1.):
                FVector(1.,.53*FMath::Sign(Offset),-.009);
            Dir=FMath::Lerp(K,Exit,Blend).GetSafeNormal();
        }
        Move(Shaft,F,Tip(T),Dir.ToOrientationQuat());
    }
}

void FRiverSpring::FlyCord(FVector Tie,float T)
{
    FHandwork Yarn;
    FVector EndAt=Paper+Turned.RotateVector({-21.,0.,0.});
    const FVector Span=EndAt-Tie;
    const double Air=FMath::Clamp(FloatHeight/967.,.0f,1.f);
    const double Sag=(1.-.245*FMath::Sin(T*2.055))*(11.+.054*Span.Size())*(1.141-.35*Air);
    FVector Last=Tie;
    for(int I=1;I<=41;++I)
    {
        const double U=I/41.;
        const double L=FMath::Sin(U*UE_DOUBLE_PI);
        FVector P=Tie+Span*U+L*FVector(0.,11.*FMath::Sin(U*6.17-2.9*T),-Sag);
        Yarn.Rod(Last,P,.179+.242*Air,.179+.242*Air,I%6?Milk:Paint,6,false);
        Last=P;
    }
    Renew(Wire,Yarn);Wire->SetVisibility(true);
    // Verlet motion of the two tassels in the kite's own frame. Constraint
    // passes keep the ribbons attached even when a game frame is delayed.
    const double Dt=FMath::Clamp(double(T-LastFrame),.0001,.119);
    const bool Reset=LastFrame<0.f || T<LastFrame || T-LastFrame>.192;
    const int Steps=FMath::Clamp(FMath::CeilToInt(116.*Dt),1,16);
    const double Step=Dt/Steps;
    const bool Silk=Given&1;
    const double Segment=Silk?9.71:6.11;
    FHandwork Strip;
    for(int K=0;K<2;++K)
    {
        const double D=K?1.:-1.;
        auto& R=Tail[K];auto& Lag=Past[K];
        R[0]=Lag[0]=FVector(4.,35.*D,-55.);
        if(Reset)
            for(int I=1;I<18;++I)R[I]=Lag[I]=R[0]-Top*Segment*I;
        for(int J=0;J<Steps;++J)
        {
            for(int I=1;I<18;++I)
            {
                const FVector At0=R[I];
                const FVector V=(R[I]-Lag[I])*FMath::Exp(-Step*3.33);
                const double Gust=FMath::Sin(T*6.713-I*.314+K*.57);
                const FVector Force=FVector(861.+476.*Gust,264.*D+467.*FMath::Sin(T*2.421+.34*I),-837.+146.*Gust);
                R[I]+=V+Force*(Step*Step);
                Lag[I]=At0;
            }
            for(int L=0;L<7;++L)
            {
                for(int I=1;I<18;++I)
                {
                    FVector Gap=R[I]-R[I-1];
                    const double Alpha=I==1?0.:.5;
                    FVector Error=Gap-Segment*Gap.GetSafeNormal(.00001,-Top);
                    R[I]-=(1.-Alpha)*Error;
                    R[I-1]+=Error*Alpha;
                }
            }
            // Keep the last links on the turf during a lull. Constrain on
            // the plane and the length sphere together to avoid stretching.
            const FVector Up=Turned.UnrotateVector(Top);
            for(int I=1;I<18;++I)
            {
                FVector Delta=Segment*(R[I]-R[I-1]).GetSafeNormal(.00001,-Top);
                const double Floor=4.-Paper.Z-FVector::DotProduct(Up,R[I-1]);
                if(FVector::DotProduct(Up,Delta)<Floor)
                {
                    const auto Along=FVector::VectorPlaneProject(Delta,Up).GetSafeNormal(.0001,Turned.UnrotateVector(Front));
                    const double L=FMath::Sqrt(FMath::Max(0.,Segment*Segment-Floor*Floor));
                    Delta=Along*L+Up*Floor;
                }
                R[I]=R[I-1]+Delta;
            }
        }
        for(int I=1;I<18;++I)
        {
            auto Ribbon=[&](int N){
                return FQuat(Top,.76*FMath::Sin(N*.46-T*4.31+D*.6)).RotateVector(Side)*(5.013-.153*N);
            };
            const FVector P=R[I-1],Q=R[I],E=Ribbon(I-1),N=Ribbon(I);
            Strip.Quad(P-E,P+E,Q+N,Q-N,-Front,I%6?(Silk?Vermilion:Cold):Sun,true);
        }
    }
    LastFrame=T;
    Move(Braid,Frames[Kite],Paper,Turned);
    Renew(Braid,Strip);Braid->SetVisibility(true);
}
void FRiverSpring::DrawKite(float T)
{
    const float A=T-Action;
    const double High=FMath::SmoothStep(132.,830.,double(FloatHeight));
    const double Z=FloatHeight;
    const double RiseAngle=High*FMath::Sin(T*.821)*.151;
    const auto& K=Frames[Kite];
    Paper={351.+.429*Z+High*74.*FMath::Sin(T*1.167),
        (35.+High*139.)*FMath::Sin(T*.884),Z+25.+(12.+23.*High)*FMath::Sin(T*1.931)};
    const double Summit=FMath::SmoothStep(0.,7.4,double(VistaTime));
    Turned=FQuat(Front,.239*FMath::Sin(1.916*T))*FQuat(Top,.247*FMath::Sin(1.35*T)+.408*Summit)*
        FQuat(Side,.173+High*.64+RiseAngle-.52*Summit);
    Move(Sail,K,Paper,Turned);Sail->SetVisibility(true);
    Move(Knot,K,Paper,Turned);Knot->SetVisibility(Given&4);
    Move(Tassel,K,Paper,Turned);Tassel->SetVisibility(Given&2);
    const double Angle0=FMath::SmoothStep(.0f,1.6f,A)*4.*UE_DOUBLE_PI;
    const FVector Centre=Palm(0,T)+Side*15.;
    Move(Roll,K,Centre,FQuat(Side,Angle0));Roll->SetVisibility(true);
    FlyCord(Centre+Top*6.81,T);
}
