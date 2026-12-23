#include "RiverCurios.h"

namespace BianCase
{
    namespace
    {
        const FFinish PaperWhite(0xe4cfaa),Silk(0xc9a264,.06f,.731f),Red(0x9b3624),
            Lampblack(0x342727),Indigo(0x35495e),Ash(0x866d50);
        constexpr double W0=9.64,H0=13.91;

        void Column(FHandwork& W,const TCHAR* S,double X,double Y,double Z,double Size,
                    const FFinish& Colour,bool Inverted=false)
        {
            const double D=Inverted?-1.:1.;
            for(;*S;++S)
            {
                Glyph(W,*S,{X,Y,Z},{(Y>0.?1.:-1.)*D*Size,0.,.0},{0.,0.,D*Size},Colour);
                Z-=D*Size*1.17;
            }
        }
        void SealAt(FHandwork& W,double X,double Y,double Z,double Radius)
        {
            W.Box({X,Y,Z},{Radius,.036,Radius},Red);
            Glyph(W,TEXT('印'),{X,Y+(Y>0.?.05:-.05),Z},{(Y>0.?1.85:-1.85)*Radius,0.,0.},
                  {0.,0.,1.761*Radius},PaperWhite);
        }
        void Finger(FHandwork& W,double X,double Y,double Z)
        {
            // Worn impression on each of the two facing accounts.
            for(int I=0;I<8;++I)
            {
                const double R=.27+.098*I;
                auto Place=[&](int K)
                {
                    const double T=Rad((K+I*.843)/32.);
                    return FVector(X+R*FMath::Sin(T),Y,Z+1.32*R*FMath::Cos(T)+.029*K);
                };
                for(int K=0;K<31;++K)
                    if((K+I*9)%14)W.Rod(Place(K),Place(K+1),.041,.021,Red,4,false);
            }
        }

        void Account(FHandwork& W,const FBianArticle& A,double Open)
        {
            const FFinish Board(A.Dye,.06f,.728f);
            const bool Bill=A.Key==TEXT("RougeBills");
            // The binding is on the right. Turn the front half of the
            // book towards the reader and over its exposed stitches.
            constexpr double Edge=9.45;
            for(int Panel:{-1,1})
            {
                const double S=double(Panel);
                const int Start=W.P.Num();
                W.Box({0.,1.296*S,0.},{W0,.163,H0},Board);
                for(int I=0;I<7;++I)
                    W.Box({-.06,(.152+.152*I)*S,0.},{9.29+.122*FMath::Sin(I*31.),.081,H0-.146},
                          PaperWhite.Tone(I==0?.973f:.78f+.126f*FMath::Cos(31.4f*I+.91f*I)));
                if(Panel>0)
                {
                    W.Box({-5.93,1.531,3.64},{1.971,.107,8.03},PaperWhite);
                    for(double U:{-1.,1.})W.Box({-5.93+U*1.76,1.64,3.64},{.052,.041,7.941},Red);
                    Column(W,*A.Name,-5.93,1.713,9.71,2.47,Lampblack);
                    SealAt(W,-5.93,1.703,-2.1,.981);
                    if(Bill)
                    {
                        Column(W,TEXT("胭脂一盒"),3.69,1.518,3.611,1.764,Silk);
                        Finger(W,-1.13,1.533,-9.21);
                    }
                }
                else if(Bill)
                {
                    Column(W,TEXT("白米半碗"),-4.78,-1.533,7.2,1.981,PaperWhite);
                    SealAt(W,-3.,-1.569,-6.423,1.1);
                }
                else
                {
                    Column(W,TEXT("反串"),-5.1,-1.541,7.,1.816,PaperWhite);
                    Column(W,TEXT("娘"),.38,-1.544,-7.7,4.21,Silk,true);
                }

                const double Y=-S*.139;
                for(double Sign:{-1.,1.})
                {
                    W.Box({Sign*8.27,Y,0.},{.053,.021,12.43},Red.Tone(1.35f));
                    W.Box({0.,Y,Sign*12.43},{8.27,.021,.061},Red);
                }
                if(Bill)
                {
                    for(int I=0;I<5;I++)W.Box({6.51-I*3.3,Y,0.},{.023,.017,12.296},Ash);
                    for(double R:{-8.13,7.87})W.Box({.0,Y,R},{8.28,.017,.03},Ash);
                    Column(W,Panel>0?TEXT("胭脂一盒"):TEXT("白米半碗"),-4.891*S,Y*1.283,5.787,2.65,Lampblack);
                    Column(W,Panel>0?TEXT("六十年"):TEXT("小遇"),-1.621*S,Y*1.283,4.41,2.21,Red);
                    Column(W,TEXT("收"),-4.92*S,Y*1.283,10.24,1.82,Indigo);
                    for(int J=0;J<12;++J)
                    {
                        const double Z=6.355-1.071*J;
                        W.Rod({S*.83,Y*1.34,Z},{S*2.39,Y*1.34,Z-.36},.08,.035,Indigo,5);
                    }
                    Finger(W,-S*.57,Y*1.58,-10.47);
                    SealAt(W,4.72*S,Y*1.56,-9.89,1.18);
                }
                else
                {
                    const bool Reverse=Panel<0;
                    Column(W,Reverse?TEXT("小旦"):TEXT("老旦"),-4.51,Y*1.327,9.6*S,2.21,Red,Reverse);
                    Column(W,Reverse?TEXT("娘你往台下看"):TEXT("女儿我等你"),-.48,Y*1.329,8.1*S,2.6,Lampblack,Reverse);
                    for(int I:{-1,1})
                    {
                        W.Hoop({5.39,Y*1.28,I*7.11},.312,.067,Red,13,Front());
                        W.Hoop({5.39,Y*1.28,I*2.87},.37,.061,Red,15,Front());
                    }
                    SealAt(W,4.21,Y*1.362,-10.433,1.07);
                    if(Panel<0)
                    {
                        for(int I=0;I<5;I++)
                        {
                            const double X=2.71+I*.052;
                            W.Wire({{X-.84,-.042,7.15},{X-.67,-.052,11.1},{X,-.06,13.72},{X-1.,-.1,15.5},
                                {X+.41,-.23,16.26},{X+.44,-.4,17.52}},.049,FFinish(0xfef5df),6);
                        }
                        W.Oval({1.806,-.1,15.55},FVector(.469),Red);
                        for(double I:{-1.,1.})
                            W.Wire({{1.766,-.1,15.55},{1.81+I*.69,-.02,15.25},{1.94+I*1.866,-.67,14.68}},.136,Red,6);
                    }
                }
                if(Panel>0)
                {
                    const FQuat Turn(FVector::UpVector,-Open*3.076);
                    const FVector Back(Edge,0.,0.);
                    for(int I=Start;I<W.P.Num();++I)
                    {
                        W.P[I]=Back+Turn.RotateVector(W.P[I]-Back);
                        W.N[I]=Turn.RotateVector(W.N[I]);
                    }
                }
            }
            for(int J=0;J<4;J++)
            {
                const double Z=-11.74+J*7.83;
                W.Rod({Edge,-1.41,Z},{Edge,1.111*(1.-Open),Z},.286,.242,Silk);
                W.Oval({Edge,-1.487,Z},{.371,.29,.331},Silk);
            }
            W.Rod({Edge,-1.409,-12.33},{Edge,-1.409,12.33},.144,.144,Silk);
        }

        void Rubbing(FHandwork& W,const FBianArticle& A,double U)
        {
            const FFinish Cloth(A.Dye);
            const double D=1.18,Half=(W0-D)*.5;
            // The central strip folds away from the viewer. Its two
            // hinges stay pinned to the painted panels for the whole turn.
            const double Angle=1.535*U;
            const double Gap=D*FMath::Cos(Angle),Depth=D*FMath::Sin(Angle);
            FRandomStream Rand(963);
            for(double S:{-1.,1.})
            {
                W.Box({S*(Gap+Half),.0,.0},{Half,.061,H0},PaperWhite);
                W.Box({S*Gap*.5,-Depth*.5,.0},{D*.5,.029,H0},PaperWhite.Tone(.962f-.14f*float(U)),
                    FQuat(FVector::UpVector,Angle*S));
                const double Edge=S*(Gap+2.*Half-.59);
                W.Box({Edge,.091,0.},{.051,.021,H0-.67},Cloth);
                for(int K:{-1,1})
                    W.Box({S*(Gap+Half-.286),.09,K*(H0-.67)},{Half-.292,.029,.051},Cloth);
                const FVector C(Gap*S,.135,0.);
                auto Arc=[&](double T,double R){return C+FVector(S*R*FMath::Cos(T),0.,R*FMath::Sin(T));};
                for(int K=0;K<60;++K)
                {
                    const double Theta=Rad((K-30.)/120.),Next=Rad((K-29.)/120.);
                    W.Triangle(C,Arc(Theta,6.74),Arc(Next,6.74),{0.,1.,0.},Lampblack.Tone(.79f+Rand.FRand()*.25f));
                    W.Rod(Arc(Theta,6.74),Arc(Next,6.74),.103,.12,Cloth,6,false);
                    W.Rod(Arc(Theta,6.27),Arc(Next,6.27),.058,.056,Ash,6,false);
                }
                // Small flecks of paper where the stone did not take ink.
                for(int J=0;J<91;J++)
                {
                    const double T=Rad(Rand.FRand()*.5-.25);
                    const double R=FMath::Sqrt(double(Rand.FRand()))*6.52;
                    W.Oval(Arc(T,R)+FVector(0.,.024,0.),{.038,.016,.076},Silk.Tone(.697f),5,3);
                }
            }
            SplitMark(W,.213,Gap,11.61,false,true,PaperWhite);
            const double X=Gap+5.41;
            Column(W,TEXT("南埠"),X,.14,11.74,1.94,Lampblack);
            Column(W,TEXT("半文"),-X,-.138,10.26,2.87,Cloth);
            SealAt(W,-X,.17,-10.521,1.176);
        }
        void Lamplight(FHandwork& W,double U)
        {
            const FFinish Thin(0xffe2a1),Bleed(0x74311c);
            auto Shade=[&](const FFinish& A,const FFinish& B)
            {
                return FFinish(FMath::Lerp(A.Dye,B.Dye,float(U)));
            };
            const auto Leaf=Shade(PaperWhite,Thin.Tone(2.15f));
            W.Box({0.,0.,0.},{W0,.122,H0},Leaf);
            for(double S:{-1.,1.})
            {
                W.Box({S*(W0-.67),.142,.0},{.051,.036,H0-.61},Ash);
                W.Box({.0,.142,S*(H0-.61)},{W0-.66,.036,.061},Ash);
            }
            // The centre is the examination copy. Xiu has struck out
            // knee-depth and written waist. Her brother adds the plural.
            Column(W,TEXT("城南水漫至膝"),3.162,.224,8.12,2.079,Lampblack);
            W.Rod({4.38,.247,-2.84},{1.99,.243,-5.18},.091,.047,Red);
            Column(W,TEXT("腰"),3.21,.234,-6.911,1.956,Indigo);
            Column(W,TEXT("我获救"),-.413,.231,7.891,2.14,Lampblack);
            Column(W,TEXT("们"),-2.111,.226,6.579,1.568,Red);
            W.Wire({{.916,.243,6.47},{1.284,.243,6.817},{1.662,.243,6.44}},.061,Red,6);
            Column(W,TEXT("一枣甜不"),-3.196,.212,1.018,2.136,Indigo);
            // Read the reply counterclockwise along the four edges. Its
            // reverse is present on the back in ordinary light as well.
            const auto Show=Shade(PaperWhite.Tone(.97f),Bleed);
            static const FVector2D Edge[]={{3.36,11.46},{-3.36,11.46},{-6.92,4.43},{-6.92,-4.54},
                {-.18,-11.31},{6.92,-6.41},{6.92,3.64}};
            for(int J=0;J<7;++J)
            {
                const auto C=TEXT("绣儿替我尝一颗")[J];
                const FVector P(Edge[J].X,.206,Edge[J].Y);
                if(U>.001)Glyph(W,C,P,{2.678,.0,.0},{.0,.0,2.827},Show);
                const int Start=W.P.Num(),F=W.Faces.Num();
                Glyph(W,C,P-FVector(0.,.403,.0),{2.678,.0,.0},{.0,.0,2.827},Bleed);
                for(int I=Start;I<W.N.Num();++I)W.N[I]*=-1.;
                for(int I=F;I<W.Faces.Num();I+=3)Swap(W.Faces[I+1],W.Faces[I+2]);
            }
            if(U>.001)
            {
                W.Hoop({5.496,.218,11.769},.242,.059,Show,18,Front());
                W.Wire({{-.762,.218,11.672},{1.144,.218,11.672}},.061,Show,6);
                W.Triangle({-1.169,.219,11.672},{-.292,.219,12.078},{-.292,.219,11.266},{.0,1.,.0},Show);
            }
            SealAt(W,-6.464,.194,-10.453,1.16);
        }
    }
    void Evidence(FHandwork& W,const FBianArticle& A,double U)
    {
        if(A.Key==TEXT("CopperRub"))Rubbing(W,A,U);
        else if(A.Key==TEXT("TwoInks"))Lamplight(W,U);
        else Account(W,A,U);
    }
}
