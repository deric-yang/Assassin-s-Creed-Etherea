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

    void Animal(FHandwork& W,const FBianArticle& A)
    {
        const FFinish Metal(A.Dye,.147f,.329f),Eye(0x2F2322),Pearl(0xEEDFBA,.213f,.249f),Edge(0xD79652,.411f,.26f);
        if(A.Form==TEXT("Horse"))Foal(W,Metal);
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
