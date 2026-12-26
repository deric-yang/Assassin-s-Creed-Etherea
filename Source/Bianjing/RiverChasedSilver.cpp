#include "RiverCurios.h"

namespace BianCase
{
    static void Coin(FHandwork& W,bool Mould,const FFinish& Green)
    {
        const FFinish Gold(0xEAC588,.63f,.42f),Old(0x665335,.52f,.491f);
        // A round cash with a true square hole. Leave both inner
        // and outer edges solid at the depth visible from the side.
        const double Radius=8.77,Half=1.531;
        const double Depth=Mould?1.08:.412;
        auto Point=[&](double X,double Y,double Z){return FVector(X,Y,Z);};
        auto Edge=[&](int I,bool Inside,double Y)
        {
            const double T=Rad(I/80.);
            const double C=FMath::Cos(T),S=FMath::Sin(T);
            const double R=Inside?Half/FMath::Max(FMath::Abs(S),FMath::Abs(C)):Radius;
            return Point(R*C,Y,R*S);
        };
        for(double S:{-1.,1.})
        {
            const double Y=S*Depth;
            const auto Wash=S>0.?Green:Green.Tone(.781f);
            for(int I=0;I<80;I++)
            {
                W.Quad(Edge(I,true,Y),Edge(I,false,Y),Edge(I+1,false,Y),Edge(I+1,true,Y),{0.,S,0.},Wash);
                if(S<0.)for(bool Inside:{true,false})
                    W.Quad(Edge(I,Inside,Y),Edge(I+1,Inside,Y),Edge(I+1,Inside,-Y),Edge(I,Inside,-Y),
                           Edge(I,Inside,.0)*(Inside?-1.:1.),Old);
            }
            for(double Z:{-1.,1.})
            {
                W.Box({Z*(Half+.194),Y,0.},{.191,.173,Half+.33},Mould?Old:Gold);
                W.Box({.0,Y,Z*(Half+.194)},{Half+.33,.173,.189},Mould?Old:Gold);
            }
            W.Hoop({0.,Y,.0},Radius-.372,.361,Mould?Old:Gold,40,Front());
            if(S>0.)
            {
                const FString Script(TEXT("明日通宝"));
                for(int I=0;I<4;I++)
                {
                    const int X[]={0,0,1,-1},Z[]={1,-1,0,0};
                    const int Stroke=Mould?-1:1;
                    const FVector Centre(4.879*X[I]*Stroke,Y+S*.097,4.941*Z[I]);
                    Glyph(W,Script[I],Centre,{3.907*Stroke,.0,.0},{.0,.0,4.367},Mould?Old:Gold);
                }
            }
            else
            {
                for(double Side:{-1.,1.})for(int I=0;I<30;I++)
                {
                    auto Arc=[&](int K)
                    {
                        const double T=Rad(K/60.-.25);
                        return FVector(Side*(2.347+5.36*FMath::Cos(T)),Y-.096,5.383*FMath::Sin(T));
                    };
                    W.Rod(Arc(I),Arc(I+1),.131,.128,Mould?Old:Gold,5,false);
                }
                SplitMark(W,Y-.112,2.349,9.13,true,Mould,Mould?Old:Gold);
            }
        }
        if(Mould)
        {
            W.Box({.0,.0,10.307},{1.872,.711,1.91},Old);
            W.Hoop({0.,0.,13.08},1.614,.487,Gold,22,Front());
            for(int I=0;I<7;I++)W.Hoop({0.,.0,10.371+I*.262},1.942,.178,Green);
        }
    }
    static void Glass(FHandwork& W,const FFinish& Metal)
    {
        const FFinish Jade(0x67AC91,.362f,.217f),Shine(0xC2C2AE,.796f,.176f),Black(0x493623,.619f,.449f);
        W.Rod({0.,-1.041,.0},{0.,1.042,.0},10.,10.,Metal,60);
        W.Rod({0.,.883,.0},{0.,1.134,.0},9.636,9.279,Shine,60);
        W.Hoop({0.,1.048,.0},9.68,.471,Black,48,Front());
        W.Hoop({0.,1.241,.0},9.817,.218,Metal,48,Front());
        W.Hoop({0.,-1.081,.0},9.469,.372,Black,48,Front());
        W.Hoop({0.,-1.126,.0},8.877,.183,Jade,48,Front());
        W.Hoop({0.,-1.016,.0},3.765,.414,Black,32,Front());
        W.Oval({0.,-1.211,.0},{3.389,1.94,3.389},Metal,32,12);
        W.Hoop({0.,-3.382,.0},1.5,.313,Black,23,FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI));
        for(int K=0;K<12;K++)
        {
            const double T=Rad(K/12.);
            auto At=[&](double R,double D){return FVector(R*FMath::Cos(T+D),-1.284,R*FMath::Sin(T+D));};
            W.Wire({At(4.092,0.),At(6.712,-.218),At(8.631,0.),At(6.712,.218),At(4.092,0.)},.149,Black);
            W.Oval(At(K%2?6.281:6.672,0.),{.779,.398,1.478},K%2?Shine:Jade,13,6,
                FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI-T));
        }
        W.Rod({0.,0.,-9.904},{0.,0.,-21.396},1.717,1.094,Metal,20);
        for(int I=0;I<24;I++)W.Hoop({0.,.0,-11.93-I*.333},1.671-.021*I,.238,I%3?Jade:Black,16);
        W.Oval({0.,0.,-21.733},{1.73,1.73,1.94},Jade,20,10);
    }
    static void BrokenLink(FHandwork& W,const FFinish& Iron)
    {
        const FFinish Bright(0xB2A298,.871f,.259f),Clay(0x63816D,.022f,.881f),Oxide(0x865331,.148f,.708f);
        // The shackle was filed at the top. The left and right cuts were
        // forced apart along different axes and still carry tool marks.
        auto At=[](double T)
        {
            const double K=(T-.5)*2.;
            const double A=.136+T*(UE_DOUBLE_TWO_PI-.272);
            return FVector(8.13*FMath::Sin(A),1.064*K*K*K,9.44*FMath::Cos(A));
        };
        for(int I=0;I<56;++I)
        {
            const FVector A=At(double(I)/56.),B=At(double(I+1)/56.);
            const double Width=1.149+.052*FMath::Sin(I*1.724);
            W.Rod(A,B,Width,Width,Iron.Tone(.97f+.083f*FMath::Sin(I*5.1f)),12,false);
            if(I!=55)W.Oval(B,FVector(Width),Iron,12,6);
            if(I%7==3)
                W.Oval(A+FVector(.12,.986,.061),{.421,.167,.359},Oxide,9,4);
        }
        for(int I=0;I<2;I++)
        {
            const double Sign=I?-1.:1.;
            const FVector P=At(double(I));
            const FVector Q=P-FVector(Sign*.166,.0,.0);
            W.Rod(P,Q,1.171,1.166,Bright,18);
            for(int J=-4;J<=4;++J)
            {
                const double T=.227*J,L=FMath::Sqrt(1.266-T*T)*.936;
                W.Rod(Q+FVector(0.,T-.071*L,-L),Q+FVector(.0,T+.071*L,L),.026,.019,Iron,5);
            }
        }
        for(int I=0;I<8;I++)
            W.Oval(At(.385+.006*I)+FVector(-.52,.746,.436*FMath::Cos(I*1.74)),
                {.466,.369,.524},Clay.Tone(.941f+.146f*FMath::Cos(I*2.f)),8,4);
        W.Hoop({0.,.0,-11.88},3.848,.912,Iron,24,FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI));
        W.Hoop({0.,.0,-16.731},3.166,.836,Oxide,24,Front());
    }

    void Silver(FHandwork& W,const FBianArticle& A)
    {
        const FFinish Alloy(A.Dye,.64f,.384f),Rim(0xD5A853,.593f,.312f),Patina(0x4C5750,.328f,.591f);
        const FFinish Silk(0xAA422F),Brass(0x7B512F,.556f,.39f);
        if(A.Form==TEXT("Link"))BrokenLink(W,Alloy);
        else if(A.Form==TEXT("Coin"))Coin(W,A.Key==TEXT("Tomorrow"),Alloy);
        else if(A.Form==TEXT("Mirror"))Glass(W,Alloy);
        else if(A.Form==TEXT("Bell"))
        {
            W.Turn(FVector::ZeroVector,{{6.61,6.61,-6.14},{6.78,6.78,-5.44},{5.78,5.78,-4.734},
                 {5.171,5.171,2.71},{4.24,4.24,4.931},{2.81,2.81,6.241},{.0,.0,6.661},
                 {.0,.0,5.84},{2.67,2.67,5.487},{4.531,4.531,2.534},{5.106,5.106,-4.99},
                 {5.957,5.957,-6.12},{6.61,6.61,-6.14}},Alloy,40);
            W.Hoop({0.,0.,-4.431},5.653,.241,Rim);
            W.Hoop({0.,0.,.61},5.332,.217,Brass);
            W.Hoop({0.,0.,2.862},5.11,.207,Rim);
            W.Hoop({0.,0.,7.841},2.11,.637,Brass,24,Front());
            for(int K=0;K<16;K++)
            {
                const double T=Rad(K/16.);
                W.Oval(Polar(5.369,T,1.634),FVector(.467),Rim);
                W.Wire({Polar(5.49,T,.004),Polar(5.735,T+.181,-3.77),Polar(5.49,T+.372,.006)},.106,Patina);
            }
            W.Rod({0.,0.,5.416},{0.,0.,-5.27},.26,.225,Brass);
            W.Oval({0.,0.,-5.726},{1.136,1.136,1.704},Rim);
        }
        else if(A.Form==TEXT("Weight"))
        {
            W.Turn({0.,0.,0.},{{0.,0.,-6.634},{5.419,5.419,-6.634},{6.611,6.611,-4.911},
                {4.503,4.503,3.54},{3.111,3.111,4.743},{.0,.0,4.947}},Alloy,8);
            W.Box({0.,.0,-6.68},{3.77,1.88,.112},FFinish(0xDAB87E),FQuat(FVector::ZAxisVector,-.23));
            W.Hoop({0.,0.,5.87},2.265,.792,Brass,17,Front());
            W.Hoop({0.,0.,-4.95},6.266,.341,Patina,8);
            Glyph(W,TEXT('两'),{2.117,5.816,-.83},{2.983,-1.236,.0},{-.151,-.603,3.199},Rim);
        }
        else
        {
            const FFinish Cracks(0x342D2A);
            // A curled lip, boss, two tie-points and visible fissure.
            W.Turn(FVector::ZeroVector,{{.0,.0,-1.873},{4.271,4.271,-1.646},
                {5.771,5.771,-.351},{13.611,13.611,.277},{15.92,15.92,.147},{16.21,16.21,-1.916},
                {16.463,16.463,-2.241},{16.731,16.731,-1.776},{16.35,16.35,.413},
                {13.404,13.404,.81},{6.378,6.378,.234},{5.07,5.07,-1.01},{.0,.0,-1.38}},Alloy,56,Front());
            W.Hoop({0.,.47,.0},10.82,.094,Brass,48,Front());
            W.Hoop({0.,.626,.0},12.64,.139,Rim,48,Front());
            W.Oval({0.,.21,.0},{5.71,2.24,5.71},Rim,36,12);
            W.Wire({{16.29,.568,-1.111},{14.681,.811,-2.162},{13.03,.841,-1.227},
                {11.44,.697,-2.567},{8.12,.61,-2.61}},.173,Cracks);
            W.Wire({{-9.7,.5,12.6},{-6.116,.0,20.73},{.0,.1,21.89},{5.726,.0,20.01},{9.7,.5,12.61}},.574,Silk);
            for(double S:{-1.,1.})W.Hoop({9.701*S,.0,12.61},1.11,.32,Patina,12,FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI));
        }
    }
}
