#include "RiverCurios.h"

namespace BianCase
{
    static void Foal(FHandwork& W,const FFinish& Clay)
    {
        const FFinish Gold(0xDEAB65,.371f,.493f),Hoof(0x332726),Teal(0x376D6C),White(0xEACDA4);
        W.Oval({.0,.0,11.362},{7.717,3.914,4.072},Clay,28,13);
        W.Oval({-5.348,.0,14.204},{2.917,2.724,5.743},Clay,22,10,FQuat(FVector::YAxisVector,-.438));
        W.Oval({-8.076,.0,18.346},{2.483,2.329,2.412},Clay,18,10);
        W.Oval({-9.684,.0,17.032},{1.79,1.958,3.267},Clay,20,11,FQuat(FVector::YAxisVector,.681));
        W.Oval({-11.22,.0,15.363},{1.441,1.789,1.446},Hoof,18,7);
        W.Oval({.162,0.,14.717},{3.981,4.121,1.184},Teal,24,7);
        W.Oval({.032,0.,15.416},{3.284,3.221,.771},Hoof,19,6);
        for(int I=0;I<14;I++)
        {
            const double U=I/13.;
            const FVector H(-6.631+2.744*U,.0,19.842-5.624*U);
            W.Oval(H+FVector(1.531,.0,.0),{2.627,1.023,.383},I%3?Hoof:Gold,13,6,FQuat(FVector::YAxisVector,-.327));
        }
        for(double S:{-1.,1.})
        {
            W.Rod({-7.31,1.34*S,19.543},{-7.18,1.93*S,22.656},.825,.087,Clay);
            W.Oval({-8.783,2.19*S,18.623},{.489,.32,.536},Hoof);
            W.Oval({-8.941,2.463*S,18.828},FVector(.169),White);
            W.Wire({{-7.11,1.872*S,20.611},{-8.182,2.413*S,17.716},{-10.354,1.72*S,15.33}},.163,Teal);
            W.Wire({{-10.354,1.72*S,15.33},{-8.36,3.221*S,12.631},{-4.53,3.47*S,14.761}},.112,Gold);
            W.Box({.17,3.844*S,12.914},{3.67,.193,2.17},Teal);
            for(int K=0;K<7;K++)W.Oval({-2.761+.94*K,4.024*S,11.154},FVector(.241),Gold);
            W.Hoop({.0,4.133*S,10.788},.83,.147,Hoof,12,Front());
            for(double J:{-1.,1.})
            {
                const FVector Hip(4.731*J,2.324*S,11.021),Knee(4.621*J+.94*S,2.069*S,5.703);
                const FVector Ankle(5.74*J+1.651*S,2.11*S,1.421);
                W.Oval(Hip,{2.37,1.442,2.69},Clay,14,7);
                W.Rod(Hip,Knee,1.571,.852,Clay);
                W.Oval(Knee,FVector(.921),Clay);
                W.Rod(Knee,Ankle,.763,.62,Clay);
                W.Rod(Ankle,Ankle-FVector(.27,.0,1.29),.892,1.091,Hoof);
            }
        }
        W.Wire({{6.427,.0,13.04},{8.62,.0,13.31},{10.41,.0,10.712},{10.971,.0,8.165}},.841,Hoof);
        W.Oval({11.73,.0,7.092},{1.311,1.332,2.991},Hoof,18,9,FQuat(FVector::YAxisVector,-.352));
        W.Hoop({11.14,.0,8.917},1.18,.176,Gold,16,FQuat(FVector::YAxisVector,-.352));
    }

    static void Swirl(FHandwork& W,const FFinish& Dress)
    {
        const FFinish Silk(0x74A895),Shoe(0x31201D),Face(0xF1C492),Dark(0x2D2223),Gold(0xEBBD64,.54f,.319f);
        W.Turn({.0,.0,.0},{{.0,.0,.0},{6.49,6.49,.0},{6.77,6.77,.821},{5.821,5.821,1.6},{.0,.0,1.6}},Silk,32);
        W.Rod({.0,.0,1.3},{.0,.0,7.4},.87,1.121,Shoe);
        W.Oval({1.421,.0,1.92},{2.11,.831,.766},Dress);
        W.Rod({-5.93,.0,4.831},{.0,.0,8.83},.53,.971,Shoe);
        W.Oval({-6.47,.0,5.46},{1.991,.83,.746},Dress,15,7,FQuat(FVector::YAxisVector,.63));
        W.Turn({.0,.0,8.91},{{.0,.0,-.3},{8.473,8.473,-1.181},{9.121,9.121,-.362},{6.36,6.36,1.03},{2.11,2.11,4.483},
            {1.63,1.63,6.387},{2.483,1.734,8.34},{2.143,1.324,9.2},{.0,.0,9.2}},Dress,28,FQuat(FVector::YAxisVector,-.227));
        for(int I=0;I<16;I++)
        {
            const FQuat Slant(FVector::YAxisVector,-.227);
            const double T=Rad(I/16.);
            auto Point=[&](double R,double Z,double Twist){return Slant.RotateVector(Polar(R,T+Twist,Z))+FVector(0.,0.,8.91);};
            W.Wire({Point(9.,-.28,0.),Point(6.631,1.03,.21),Point(2.133,4.371,.63)},.146,I%2?Gold:Silk);
            W.Oval(Point(9.019,-.863,.0),FVector(.313),Gold);
        }
        W.Oval({-1.99,.0,17.483},{2.98,1.917,1.36},Silk);
        W.Oval({-2.37,.0,20.952},{2.71,2.51,2.38},Dark,18,10);
        W.Oval({-2.68,1.102,20.171},{2.316,2.173,2.467},Face,18,11);
        W.Oval({-2.71,3.22,19.349},{.387,.19,.162},Dress);
        for(double S:{-1.,1.})
        {
            W.Oval({-2.69+S*.81,3.139,20.721},{.38,.19,.126},Dark);
            W.Oval({-2.136+2.11*S,.031,22.47},FVector(1.49),Dark);
            W.Oval({-2.18+2.611*S,.81,21.088},FVector(.531),Gold);
            const FVector Elbow(-1.943+5.58*S,.0,18.19+2.71*S);
            const FVector Hand(-1.813+7.614*S,.581,18.881+4.943*S);
            W.Rod({-2.+2.02*S,.0,17.483},Elbow,.841,1.343,Dress);
            W.Rod(Elbow,Hand,1.139,1.44,Silk);
            W.Oval(Hand,{.829,.773,.94},Face);
            W.Wire({Elbow,Elbow+FVector(2.08*S,0.,-.48),Elbow+FVector(3.08*S,.48,-2.813),
                Elbow+FVector(6.28*S,1.41,-3.621)},.471,Gold);
        }
        W.Oval({-2.761,2.92,22.017},FVector(.473),Gold);
    }

    // A palm-sized painted toy. The two pairs of shoes bear on different
    // pegs. Turn the toy round to find the old willow key under the tail.
    static void PegLion(FHandwork& W,const FFinish& Lacquer)
    {
        const FFinish Oak(0x774323), Ebony(0x211927), Ink(0x110E18,.33f,.06f),Ivory(0xF4DDB3),
            Copper(0xD99C44,.51f,.53f),Blue(0x116069),Leaf(0x4FBDB0),Pearl(0xFFF5D2,.245f,.16f);
        const auto Face=FQuat(FVector::YAxisVector,-UE_DOUBLE_HALF_PI);
        W.Turn({0.,0.,0.},{{0.,0.,.0},{10.44,4.5,.0},{11.2,5.,.31},{11.2,5.,1.06},
            {10.65,4.53,1.33},{0.,0.,1.33}},Oak,40);
        W.Turn({0.,0.,.44},{{11.37,5.11,.0},{11.37,5.11,.32}},Copper,40);
        for(double A:{-1.,1.})
        {
            const double X=5.14*A,Z=A>0.?3.62:5.43;
            W.Rod({X,0.,.95},{X,0.,Z},1.42,1.32,Lacquer,20);
            W.Rod({X,0.,Z-.83},{X,0.,Z-.49},1.57,1.57,Copper,24);
            W.Rod({X,0.,Z-.43},{X,0.,Z},2.69,2.72,Ebony,24);
            for(double S:{1.,-1.})
            {
                FVector P(X,S*1.247,Z+.467);
                W.Oval(P,{1.594,.783,.487},Ink,16,7);
                W.Oval(P-FVector(.08,0.,.33),{1.67,.827,.18},Ivory,16,6);
                W.Rod(P,P+FVector(.917,.481*S,4.15),.68,1.13,Blue,14);
                for(int I=0;I<4;++I)
                {
                    W.Oval(P+FVector(.117+.193*I,.09*S*I,.876+.709*I),{.89+.125*I,.92+.09*I,.534},
                        I%2?Lacquer:Ivory,12,5);
                }
            }
        }
        for(int I=0;I<15;++I)
        {
            const double F=I/14.,X=7.6-11.33*F;
            const double Z=8.29+3.12*F+1.521*FMath::Sin(F*UE_DOUBLE_PI);
            const auto& Hue=I%5==0?Blue:I%5==1?Ivory:I%5==2?Copper:Lacquer;
            W.Oval({X,.0,Z},{2.417,2.89,3.031},Hue,21,10);
            for(const double S:{-1.,1.})
            {
                W.Oval({X+.64,S*2.418,Z-1.236},{1.348,.781,1.683},Hue,10,6,FQuat(FVector::YAxisVector,-.48));
                W.Oval({X+1.02,S*2.937,Z-.711},FVector(.311),I%3?Copper:Leaf);
            }
        }
        W.Wire({{7.89,0.,8.613},{9.68,0.,10.431},{9.722,0.,11.817},{8.751,0.,12.909}},.55,Oak,12);
        W.Oval({8.37,0.,12.95},FVector(1.379),Ivory,20,8);
        W.Hoop({8.37,0.,12.95},1.386,.145,Copper,22);
        W.Rod({7.491,0.,7.22},{10.608,0.,7.22},.537,.441,Copper);
        W.Oval({10.867,0.,7.22},{.395,1.47,.435},Blue);
        W.Oval({-5.733,0.,13.069},{4.351,5.589,4.981},Lacquer,32,16);
        for(int I=0;I<27;++I)
        {
            const double Q=Rad(I/27.);
            W.Oval({-4.47,5.052*FMath::Cos(Q),13.131+4.64*FMath::Sin(Q)},
                {1.87,.945,.939},I%5?Ivory:Copper,14,6);
        }
        for(double S:{-1.,1.})
        {
            W.Oval({-5.333,5.455*S,16.384},{1.069,1.321,2.112},Ivory,18,9,FQuat(FVector::XAxisVector,-.741*S));
            W.Oval({-5.944,5.779*S,16.846},{.739,1.22,1.154},Blue,16,7);
            FVector Eye(-8.807,2.891*S,14.07);
            W.Oval(Eye,FVector(2.127),Ivory,26,14);
            W.Hoop(Eye-FVector(1.513,0.,0.),1.663,.247,Copper,32,Face);
            W.Oval(Eye-FVector(1.816,0.,0.),{.656,1.406,1.421},Blue,24,12);
            W.Oval(Eye+FVector(-2.207,-.079*S,.151),FVector(.956),Ink,24,10);
            W.Oval(Eye+FVector(-3.051,-.28,.56),FVector(.261),Pearl);
            for(int I=0;I<8;++I)
            {
                const double T=I/7.;
                W.Oval(Eye+FVector(-.94+.731*T,S*(-1.696+4.04*T),1.425+1.21*FMath::Sin(2.742*T)),
                    FVector(.821-.205*T),Ivory,13,6);
            }
            W.Oval({-8.886,3.71*S,11.372},{1.23,1.75,1.578},Ivory,18,8);
            W.Hoop({-9.682,3.776*S,11.391},.95,.203,Lacquer,19,Face);
            W.Oval({-10.148,3.776*S,11.391},FVector(.512),Copper);
        }
        W.Oval({-9.394,0.,10.01},{2.614,3.613,1.238},Ebony,20,10);
        W.Oval({-10.071,0.,10.982},{2.411,3.51,.869},Ivory,21,8);
        W.Oval({-10.017,0.,9.193},{2.284,3.776,.855},Lacquer,21,8);
        W.Oval({-11.394,0.,12.011},{1.438,1.821,1.084},Lacquer,22,10);
        for(double S:{-1.,1.})W.Oval({-12.739,S*.626,12.201},{.203,.421,.212},Ink);
        W.Hoop({-7.825,0.,17.022},1.01,.207,Copper,20,Face);
        W.Oval({-8.256,0.,17.048},{.557,.948,.909},Leaf,16,8);
        W.Rod({-5.712,0.,16.35},{-4.734,0.,19.549},1.154,.139,Copper,18);
        for(int I=-7;I<=7;++I)
        {
            FVector P(-11.017+.034*I*I,.426*I,8.91);
            W.Rod(P,P+FVector(.772,.127*I,-2.727+.023*I*I),.239,.098,I%4?Ivory:Copper,6);
        }
    }

    void Animal(FHandwork& W,const FBianArticle& A)
    {
        const FFinish Metal(A.Dye,.147f,.329f),Eye(0x2F2322),Pearl(0xEEDFBA,.213f,.249f),Edge(0xD79652,.411f,.26f);
        if(A.Form==TEXT("Lion"))PegLion(W,Metal);
        else if(A.Form==TEXT("Horse"))Foal(W,Metal);
        else if(A.Form==TEXT("Dancer"))Swirl(W,Metal);
        else
        {
            const bool Duck=A.Form==TEXT("Duck");
            W.Oval({0.,0.,0.},{10.,5.46,6.312},Metal,34,15);
            if(Duck)
            {
                W.Turn({0.,0.,-6.21},{{0.,0.,-1.181},{5.261,3.9,-1.181},{4.271,3.07,.0},
                    {5.31,4.042,1.79},{.0,.0,1.79}},Eye,24);
                W.Oval({-6.811,.0,3.91},{3.231,3.321,5.71},Metal,24,12,FQuat(FVector::YAxisVector,-.222));
                W.Oval({-6.411,.0,8.728},{3.614,3.38,3.687},Metal,30,15);
                W.Oval({-2.731,.0,8.16},{3.39,2.311,.86},Edge,16,9,FQuat(FVector::YAxisVector,.436));
                W.Oval({8.912,.0,1.879},{4.61,3.411,1.89},Metal,23,9,FQuat(FVector::YAxisVector,-.451));
                W.Hoop({.0,.0,4.191},4.64,.134,Edge,30);
            }
            else
            {
                W.Oval({-9.441,.0,-.831},{1.191,2.322,1.253},Edge);
                for(int I=0;I<9;I++)W.Oval({-1.811+.841*I,.0,5.671},{.82,.631,1.966-.089*I},Edge,12,6,FQuat(FVector::YAxisVector,.517));
                for(double D:{-1.,1.})
                {
                    W.Oval({11.13,.0,D*2.572},{5.31,1.871,2.16},Metal,18,8,FQuat(FVector::YAxisVector,-D*.611));
                    W.Oval({13.986,1.339,3.498*D},{.611,.18,.641},Eye);
                }
            }
            for(double S:{-1.,1.})
            {
                const FVector C=Duck?FVector(-5.221,3.077*S,9.41):FVector(-7.079,3.728*S,1.441);
                W.Oval(C,{1.168,.39,1.125},Pearl);
                W.Oval(C+FVector(0.,.37*S,.0),FVector(.61),Eye);
                W.Oval(C+FVector(.166,.861*S,.22),FVector(.177),Pearl);
                if(Duck)
                {
                    W.Oval({1.633,4.88*S,.21},{7.623,1.465,3.912},Metal,24,10,FQuat(FVector::YAxisVector,-.186));
                    for(int I=0;I<6;I++)for(int J=0;J<3;J++)
                    {
                        const FVector P(-2.12+I*1.611,5.915*S,-1.943+J*1.69+I*.13);
                        W.Oval(P,{1.97,.412,.987},Metal.Tone(.64f+.18f*J),13,6,FQuat(FVector::YAxisVector,-.371));
                        W.Oval(P+FVector(.03,.469*S,.0),{.327,.159,.213},Eye);
                    }
                }
                else
                {
                    W.Oval({1.173,S*5.412,-1.817},{3.697,.761,1.51},Pearl,21,8,FQuat(FVector::YAxisVector,.457));
                    for(int K=0;K<8;K++)
                    {
                        const double X=-4.78+K*1.38;
                        W.Oval({X,5.286*S*FMath::Sqrt(1.-X*X/106.),1.614+.61*FMath::Sin(K*.91)},
                            {1.188,.485,1.44},K%2?Metal:Edge,14,7);
                    }
                }
            }
        }
    }
}
