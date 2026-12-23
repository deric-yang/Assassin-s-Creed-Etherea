#include "RiverCurios.h"

namespace BianCase
{
    static void Bowl(FHandwork& W,const FFinish& Glaze,bool Slender)
    {
        const FFinish Gold(0xE7B775,.682f,.285f),Feather(0xEEE6CA,.138f,.311f),Iron(0x46322C);
        if(Slender)
        {
            W.Turn(FVector::ZeroVector,{{0.,0.,.371},{4.011,4.011,.371},{4.121,4.121,0.},
                {4.87,4.87,0.},{5.013,5.013,.431},{4.729,4.729,.99},
                {4.483,4.483,2.016},{4.751,4.751,3.723},{5.773,5.773,6.026},
                {7.201,7.201,9.141},{7.731,7.731,12.217},{7.58,7.58,14.06},{7.226,7.226,15.491},
                {6.638,6.638,16.542},{5.382,5.382,17.61},{2.141,2.141,18.971},{1.384,1.384,19.88},
                {1.187,1.187,21.481},{1.583,1.583,22.989},{2.062,2.062,23.671},
                {1.264,1.264,23.671},{.771,.771,22.12},{.853,.853,19.172},{4.21,4.21,17.38},
                {5.181,5.181,12.327},{.0,.0,3.319}},Glaze,56);
            W.Hoop({.0,.0,23.472},1.872,.19,Gold,32);
            W.Hoop({.0,.0,18.361},3.77,.136,Feather,36);
            W.Hoop({.0,.0,2.661},4.68,.141,Iron,36);
            for(int I=0;I<5;I++)
            {
                const double T=Rad(I/5.);
                W.Wire({Polar(2.071,T,23.46),Polar(1.268,T-.135,21.631),Polar(1.493,T+.115,19.81),
                    Polar(2.319,T,18.99),Polar(5.464,T+.181,17.64),Polar(6.731,T+.069,16.52),
                    Polar(7.394,T+.103,15.221),Polar(7.591,T-.24,14.27)},.081,Gold);
                W.Wire({Polar(5.493,T+.181,17.624),Polar(5.947,T+.43,17.22),Polar(7.17,T+.6,15.82)},
                    .057,Gold);
                for(int K=0;K<5;K++)
                {
                    const double Th=Rad(K/5.);
                    W.Oval(Polar(7.286+.397*FMath::Sin(Th),T+.081*FMath::Cos(Th),15.57-.55*FMath::Sin(Th)),
                        FVector(.442),Feather,12,6);
                }
                W.Oval(Polar(7.421,T,15.551),FVector(.302),Gold);
            }
        }
        else
        {
            W.Turn(FVector::ZeroVector,{{.0,.0,.33},{3.618,3.618,.332},{3.667,3.667,.0},{4.631,4.631,.0},
                {4.423,4.423,1.218},{5.751,5.751,1.706},{7.89,7.89,3.017},{9.541,9.541,5.271},
                {10.427,10.427,7.77},{10.571,10.571,9.626},{10.153,10.153,9.772},
                {9.921,9.921,7.827},{8.981,8.981,5.64},{7.381,7.381,3.824},{4.94,4.94,2.481},
                {2.342,2.342,1.91},{.0,.0,1.881}},Glaze,52);
            W.Hoop({.0,.0,9.681},10.392,.214,Gold,48);
            W.Hoop({.0,.0,1.799},5.933,.148,Feather,40);
            W.Wire({{8.711,.0,4.124},{11.837,.0,5.31},{13.461,.0,9.964},
                {12.73,.0,11.531},{10.473,.0,12.447}},.693,Feather,12);
            W.Oval({10.717,.0,12.566},{1.73,1.21,1.01},Feather,18,9);
            W.Rod({9.54,.0,12.401},{6.013,.0,9.44},.688,.081,Iron,12);
            W.Oval({10.437,.0,13.271},{1.131,.657,.487},FFinish(0x994728));
            for(double S:{-1.,1.})
            {
                W.Oval({10.214,S*1.071,12.677},FVector(.218),Iron);
                for(int I=0;I<5;I++)
                {
                    const double T=Rad(.12+.043*I)*S;
                    W.Wire({Polar(7.54,T,2.91),Polar(9.784,T-.19*S,5.791),Polar(10.462,T-.157*S,7.611),
                        Polar(10.62,T-.013*S,8.716),Polar(9.971,T+.163*S,6.254),Polar(7.54,T,2.91)},.088,Feather);
                }
            }
        }
    }
    static void Stamp(FHandwork& W,const FFinish& Glaze,bool Hand)
    {
        const FFinish Sun(0xD9A862),Ink(0x81251A),Blue(0x373940),Eye(0x191D2B);
        W.Box({.0,.0,2.211},{5.69,5.69,2.22},Glaze);
        W.Box({.0,.0,.211},{5.814,5.814,.278},Ink);
        W.Box({.0,.0,3.927},{5.871,5.871,.231},Sun);
        W.Box({.0,.0,4.391},{5.31,5.31,.311},Glaze);
        W.Box({.0,.0,-.141},{5.391,5.391,.143},Blue);
        if(Hand)
        {
            // A single small left palm, in the same proportions as the
            // relief on leaf six. Positive Y is up when the stamp is inverted.
            auto Point=[](double U,double V,double Depth=-.376){return FVector(U*46.2,V*46.2,Depth);};
            W.Oval(Point(.0,-.019),{2.39,2.146,.158},Sun,30,6);
            W.Oval(Point(-.002,-.039),{2.06,2.10,.162},Sun,28,6);
            for(const auto& F: {FVector4(-.037,.001,-.019,.051),FVector4(-.015,.009,-.008,.072),
                FVector4(.008,.012,.005,.078),FVector4(.032,.008,.016,.067),FVector4(.036,-.033,.042,.033)})
            {
                const FVector D(F.Z,F.W,.0);
                const bool Thumb=F.W<.045;
                W.Oval(Point(F.X+F.Z*.5,F.Y+F.W*.5),{Thumb?.676:.457,D.Size()*23.1+.339,.131},
                    Sun,23,5,FQuat(FVector::ZAxisVector,-FMath::Atan2(F.Z,F.W)));
            }
            W.Wire({Point(-.034,-.014,-.489),Point(-.004,-.005,-.529),Point(.014,-.008,-.523),
                Point(.023,-.019,-.521)},.059,Ink);
            const FFinish Shell(0xF6F4D4,.156f,.326f);
            auto Crescent=[&](double R)
            {
                const double T=2.913+2.827*R;
                return Point(.015+.021*FMath::Cos(T),-.043+.021*FMath::Sin(T),-.542);
            };
            for(int K=0;K<16;++K)
            {
                const double A=K/16.,B=(K+1.)/16.;
                W.Rod(Crescent(A),Crescent(B),.036+.192*FMath::Sin(UE_DOUBLE_PI*A),
                    .036+.192*FMath::Sin(UE_DOUBLE_PI*B),Shell,9);
            }
            W.Oval(Point(-.021,-.042,-.541),{.127,.127,.061},Shell);
            for(int I:{-1,1})
            {
                W.Box({I*4.948,.0,-.326},{.038,4.995,.054},Sun);
                W.Box({.0,I*4.948,-.326},{4.995,.038,.054},Sun);
                W.Box({I*4.722,I*4.719,-.348},{.198,.194,.049},Sun);
                W.Box({I*4.722,-I*4.719,-.348},{.198,.194,.049},Sun);
            }
            W.Hoop({.0,.0,7.07},2.713,1.491,Glaze,24,Front());
            W.Hoop({.0,.0,7.07},2.716,.373,Sun,24,Front());
        }
        else
        {
            for(int I=0;I<25;I++)
            {
                const double T=Rad(I/25.);
                W.Box(Polar(4.486,T,-.316),{.458,.143,.161},Sun,FQuat(FVector::ZAxisVector,T));
            }
            Glyph(W,TEXT('汴'),{-1.72,.0,-.388},{3.296,.0,.0},{.0,3.594,.0},Sun);
            Glyph(W,TEXT('京'),{1.72,.0,-.388},{3.296,.0,.0},{.0,3.594,.0},Sun);
            W.Oval({1.111,-.632,6.31},{4.122,3.173,2.312},Glaze,21,11);
            W.Oval({-2.43,1.796,7.019},{2.548,2.619,2.632},Glaze,21,11);
            W.Oval({-2.618,3.682,6.881},{1.496,1.283,1.338},Sun);
            W.Oval({-2.614,4.863,7.221},{.878,.451,.531},Eye);
            for(double S:{-1.,1.})
            {
                W.Oval({-2.43+1.301*S,3.924,7.909},FVector(.393),Eye);
                W.Oval({-2.43+2.158*S,1.441,8.143},{1.011,.812,1.711},Blue,14,6,FQuat(FVector::YAxisVector,-.611*S));
            }
            W.Wire({{4.872,.0,6.221},{3.644,2.392,6.219},{1.981,3.241,6.842},{1.659,2.817,7.429}},.612,Glaze);
        }
    }

    void Shrine(FHandwork& W,const FBianArticle& A)
    {
        const FFinish Glaze(A.Dye,.139f,.273f),White(0xFFF2D3),Red(0x8F3A2B),Gold(0xE3B052,.467f,.341f);
        const FFinish Reed(0x926139),Black(0x2D2632);
        if(A.Form==TEXT("Cup") || A.Form==TEXT("Vase"))Bowl(W,Glaze,A.Form==TEXT("Vase"));
        else if(A.Form==TEXT("Seal"))Stamp(W,Glaze,A.Key==TEXT("ClayPrint"));
        else if(A.Form==TEXT("Jade"))
        {
            W.Turn(FVector::ZeroVector,{{.0,.0,-9.712},{2.131,1.661,-9.511},{4.181,2.987,-8.232},
                {5.416,3.624,-6.153},{5.237,3.484,-3.71},{4.271,2.813,-.392},{1.231,1.246,6.38},
                {.0,.0,7.41}},Glaze,32);
            W.Wire({{-1.231,1.356,4.631},{.588,2.611,1.183},{-1.74,3.145,-1.581},
                {.821,3.683,-4.241},{-.134,3.51,-6.461},{2.144,2.84,-7.794}},.081,White);
            W.Hoop({.0,.0,7.821},1.732,.5,Gold,24,Front());
            W.Hoop({.0,.0,5.181},1.822,.318,Gold,24);
            W.Wire({{.0,.0,8.19},{.0,.0,10.62},{1.621,.0,12.33},{.0,.0,13.818},
                {-1.621,.0,12.33},{.0,.0,10.62}},.484,Red);
        }
        else if(A.Form==TEXT("Flower"))
        {
            W.Wire({{1.,-2.,-12.},{-1.21,-1.,-6.073},{.0,.0,.0},{-1.213,.0,3.411}},.382,FFinish(0x405545));
            W.Oval({3.771,.371,-3.493},{5.662,1.624,.482},FFinish(0x78824E),19,7,FQuat(FVector::YAxisVector,-.333));
            for(int Row=0;Row<3;Row++)for(int K=0;K<6;K++)
            {
                const double T=Rad(K/6.+.092*Row);
                W.Oval(FVector(-1.211,.0,3.434)+Polar(3.67-1.18*Row,T,1.141*Row),
                    {4.234-Row*.918,.42,2.687-Row*.54},(Row==1?White:Glaze),21,9,
                    FQuat(FVector::YAxisVector,T)*FQuat(FVector::ZAxisVector,.17*Row)*FQuat(FVector::XAxisVector,-1.32));
            }
            for(int I=0;I<13;I++)
                W.Oval(Polar(.813,Rad(I/13.),5.477)+FVector(-1.128,2.719,-.112),FVector(.331),Gold);
        }
        else if(A.Form==TEXT("Cage"))
        {
            W.Rod({.0,.0,-8.831},{.0,.0,-7.931},6.171,6.291,Reed,28);
            W.Rod({.0,.0,8.471},{.0,.0,9.541},5.817,5.62,Reed,28);
            for(double H:{-8.423,-6.813,5.773,8.34})W.Hoop({.0,.0,H},6.06,.348,Gold,32);
            for(int K=0;K<16;K++)
            {
                const double T=Rad(K/16.);
                W.Wire({Polar(6.183,T,-8.217),Polar(7.158,T+.088,-.631),Polar(5.713,T+.197,8.991)},.147,Reed);
            }
            W.Hoop({.0,.0,11.17},2.799,.632,Reed,26,Front());
            for(int I=0;I<3;I++)
            {
                auto Centre=Polar(3.214,Rad(I/3.),-4.221+I*3.832);
                W.Oval(Centre,{.623,.641,1.086},Black);
                W.Oval(Centre-FVector(.0,.0,1.),{.717,.73,.917},FFinish(FLinearColor(2.93f,1.711f,.123f),.21f,.15f));
                for(double Side:{-1.,1.})W.Oval(Centre+FVector(.916*Side,.0,.32),
                    {.574,.217,1.413},White,12,6,FQuat(FVector::YAxisVector,-.72*Side));
            }
        }
        else
        {
            W.Turn({.0,.0,.0},{{.0,.0,-4.781},{4.881,4.881,-4.781},{6.092,6.092,-4.331},
                {7.184,7.184,-3.046},{7.649,7.649,.0},{6.628,6.628,.0},
                {6.329,6.329,-2.694},{4.642,4.642,-3.917},{.0,.0,-3.917}},Glaze,40);
            W.Hoop({.0,.0,-.088},7.187,.446,Gold,42);
            W.Oval({-.483,.43,-1.418},{6.251,6.38,.631},FFinish(0xEF9A94),32,10);
            W.Oval({-1.861,-7.192,4.413},{7.729,2.015,7.729},Glaze,42,14);
            W.Hoop({-1.861,-6.37,4.41},6.778,.261,Gold,40,Front());
            W.Oval({-2.19,-5.471,5.313},{2.421,.4,3.074},White);
            W.Oval({-1.641,-5.131,6.838},{2.732,.591,1.84},Black);
            W.Oval({.173,-5.481,8.03},FVector(1.271),Black);
            W.Oval({-3.236,-5.013,4.613},FVector(.427),Red);
        }
    }
}
