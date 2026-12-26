// The host's two-sided silk fan. Face the camera along positive Y.
// A circle of wine cups on the front, night water under a moon on the back.
namespace BianCase
{
static void TwinAir(FHandwork& W)
{
    const FFinish Red(0xB63327,.043f,.365f),Cord(0x6A171E,.031f,.429f);
    const FFinish Black(0x39231D,.084f,.286f),Ink(0x292320,.063f,.50f);
    const FFinish Gold(0xDEAF5C,.529f,.321f),Copper(0x976137,.524f,.32f);
    const FFinish Day(0xEFCF99,.012f,.66f),Night(0x164449,.012f,.61f);
    const FFinish White(0xF2E7C9,.037f,.53f),Cloud(0x549899,.017f,.427f);
    const auto Flip=FQuat(FVector::XAxisVector,UE_HALF_PI);
    W.Rod({0.,0.,-29.},{0.,0.,-10.58},.56,.446,Black,24);
    for(double H:{-28.96,-28.6,-26.63,-20.46,-20.16,-13.47,-13.03})
        W.Rod({0.,0.,H},{0.,0.,H+.174},.604,.621,Gold,20);
    for(int32 I=0;I<23;++I)
    {
        double H=-26.47+.258*I;
        W.Rod({0.,0.,H},{0.,0.,H+.218},.575,.584,I%7==0?Cord:Red,16);
    }
    W.Oval({0.,0.,-29.31},{.623,.623,.498},Gold,18,9);
    W.Oval({0.,0.,-30.32},{.391,.409,.758},Cloud,16,9);
    W.Wire({{0.,0.,-30.82},{.16,.03,-31.42},{.797,.17,-31.96},{1.052,.214,-32.262}},.072,Cord);
    for(int32 I=-5;I<=5;++I)
    {
        double K=I*.155;
        W.Wire({{1.05,.186,-32.38},{1.06+.336*K,K*.064,-33.46},
                {.358+.855*K,.29+K*.13,-35.39},{.591+K,.38+.16*FMath::Sin(I*1.26),-36.86-.41*FMath::Cos(I*1.32)}},
               .096,I%4==0?Cord:Red);
    }
    W.Oval({1.05,.165,-32.48},{.333,.276,.392},Red,14,9);
    W.Hoop({1.05,.165,-32.54},.329,.069,Gold);
    W.Rod({0.,0.,0.},{0.,.104,0.},12.,12.,Day,72);
    W.Rod({0.,0.,0.},{0.,-.107,0.},12.,12.,Night,72,false);
    // Reverse fabric and a doubled raised binding.
    W.Rod({0.,-.018,0.},{0.,-.11,0.},11.922,11.922,Night,72);
    W.Hoop(FVector::ZeroVector,12.,.323,Black,72,Flip);
    W.Hoop(FVector::ZeroVector,11.79,.194,Gold,72,Flip);
    for(double S:{-1.,1.})
    {
        W.Hoop({0.,.104*S,0.},11.22,.049,Copper,64,Flip);
        for(int32 I=0;I<36;++I)
        {
            double T=UE_DOUBLE_PI*I/18.;
            W.Oval({11.456*FMath::Cos(T),S*.128,11.456*FMath::Sin(T)},{.091,.058,.091},I%3==0?Gold:Copper,6,3);
        }
    }
    auto Bough=[&](FVector A,FVector B,double R)
    {
        W.Rod(A,B,R,.65*R,Ink,7);
        W.Oval(B,FVector(R*.76),Ink,8,4);
    };
    auto Flower=[&](FVector C,double R)
    {
        for(int32 I=0;I<5;++I)
        {
            double T=UE_DOUBLE_PI*(.4*I+.061);
            W.Oval(C+FVector(.574*R*FMath::Cos(T),.087,.574*R*FMath::Sin(T)),
                   {.458*R,.081,.439*R},I%2?Cord:Red,11,5);
        }
        W.Oval(C+FVector(0,.19,0),{.308*R,.111,.308*R},Gold,10,6);
    };
    FVector A(-9.162,.17,-6.151);
    int32 J=0;
    for(FVector B:{FVector(-6.14,.169,-4.852),FVector(-3.477,.179,-4.68),
        FVector(-1.591,.18,-2.981),FVector(1.128,.189,-2.027),FVector(3.46,.175,1.02),
        FVector(6.116,.169,1.783),FVector(8.451,.171,4.68)})
    {
        Bough(A,B,.234-.023*J);
        double S=(J%2)?-1.:1.;
        FVector Bud=B+FVector(.64*S,.011,(1.99+.307*FMath::Cos(double(J)))*S);
        Bough(B,Bud,.109-.007*J);
        Flower(Bud,(J%3)?.938:1.207);
        if(J%2==0)Flower(A*.414+B*.586,.581);
        A=B;
        ++J;
    }
    for(int32 I=0;I<3;++I)
    {
        const FVector C(-6.51+2.159*I,.183,2.771+2.14*I);
        W.Oval(C,{.834,.092,1.05},Red,16,7);
        W.Rod(C+FVector(0.,.032,1.103),C+FVector(0.,.029,1.828),.054,.049,Ink,6);
        for(double S:{-1.,1.})
            W.Rod(C+FVector(-.421,.051,S*.954),C+FVector(.421,.051,S*.954),.122,.122,Gold,8);
    }
    W.Oval({-3.91,-.161,5.16},{3.054,.069,3.054},Day,34,9);
    W.Oval({-3.91,-.211,5.16},{2.761,.056,2.761},White,32,7);
    for(int32 I=0;I<5;++I)
    {
        double H=-7.213+I*1.42,Q=FMath::Sqrt(98.-H*H);
        for(int32 K=0;K<6;++K)
        {
            double U=.33333*Q*(K-3),V=U+.322*Q;
            W.Rod({U,-.187,H+.294*FMath::Sin(U+I)},{V,-.187,H+.294*FMath::Sin(V+I)},
                .047,.089,(K==1 && I%2)?Gold:Cloud,6);
        }
    }
    for(int32 I=0;I<4;++I)
    {
        const FVector C(5.116-I*3.398,-.295,-3.56+2.51*FMath::Sin(1.726*I+.41));
        for(int32 K=-2;K<=2;++K)
            W.Oval(C+FVector(.361*K,-.11,FMath::Abs(K)*.026),{.336,.072,.822-.127*FMath::Abs(K)},K%2?Day:Red,9,5,
                FQuat(FVector::YAxisVector,.47*K));
        W.Oval(C+FVector(0.,-.15,-.37),{.986,.092,.177},Gold,12,5);
    }
    W.Wire({{9.17,-.18,5.72},{5.92,-.19,3.361},{4.219,-.173,4.116},{2.314,-.17,2.312},
             {1.331,-.169,2.266},{-.615,-.166,.74}},.082,Cloud,6);
}
}
