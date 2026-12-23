#include "RiverCurios.h"

namespace BianCase
{
    static void Lace(FHandwork& W,const FBianArticle& A)
    {
        const FFinish Dye(A.Dye),Silk(0xE7C48B),Dark(0x39292A),Gold(0xD7AB52,.52f,.324f),Ink(0x232127);
        const bool Boot=A.Key==TEXT("SparrowBoots"),Tiger=A.Key==TEXT("BabyShoe");
        for(double S:{-1.,1.})
        {
            const FVector C(4.79*S,0.,0.);
            const double High=Boot?(S<0?12.:16.):4.8;
            const FQuat Roll(FVector::XAxisVector,-.167);
            W.Turn(C,{{.0,.0,.0},{3.54,8.1,.0},{3.882,8.434,.61},{3.86,8.25,1.47},{0.,0.,1.56}},Dark,30);
            W.Oval(C+FVector(0.,.221,1.61),{3.93,8.36,.652},Silk,32,8);
            W.Oval(C+FVector(.0,1.67,3.03),{3.924,6.99,2.437},Dye,24,12);
            W.Oval(C+FVector(0.,7.121,3.65),{2.877,2.162,Tiger?3.26:1.96},Dye,20,9,Roll);
            W.Turn(C+FVector(0.,-3.576,0.),{{3.31,4.32,1.96},{3.391,4.761,3.31},{3.386,4.384,High},
                {3.08,3.94,High+.068},{2.79,3.87,3.612},{0.,0.,3.652}},Dye,26);
            W.Turn(C+FVector(0.,-3.576,0.),{{3.33,4.341,High-.4},{3.56,4.58,High-.328},
                {3.51,4.5,High+.18},{3.16,4.08,High+.31},{2.98,3.98,High+.13}},Boot?Gold:Silk,26);
            W.Oval(C+FVector(0.,-3.576,3.78),{2.98,3.79,.373},Dark,22,7);
            for(int I=0;I<32;++I)
            {
                const double T=Rad(I/32.);
                W.Oval(C+FVector(3.866*FMath::Sin(T),8.28*FMath::Cos(T),1.62),{.179,.183,.113},Dark,6,4);
            }
            if(Boot)
            {
                for(int K=0;K<4;++K)
                {
                    const double H=4.241+K*1.729;
                    for(double D:{-1.,1.})
                        W.Wire({C+FVector(3.271*D,-1.71,H),C+FVector(.97*D,.975,H+.781),
                            C+FVector(-1.58*D,.74,H+1.18),C+FVector(-2.77*D,-.57,H+1.53)},.163,Silk);
                }
                W.Wire({C+FVector(2.,-7.12,8.),C+FVector(1.,-8.011,10.),C+FVector(.0,-8.31,9.),
                    C+FVector(-1.,-8.032,10.37),C+FVector(-2.,-7.18,8.)},.233,Gold);
            }
            else if(Tiger)
            {
                W.Oval(C+FVector(1.53*S,7.24,6.382),{1.38,.97,1.42},Silk,16,7);
                W.Oval(C+FVector(.0,9.12,4.36),{1.149,.327,1.28},Silk);
                W.Oval(C+FVector(-.208*S,9.42,4.44),{.625,.321,.76},Ink);
                W.Oval(C+FVector(-.271*S,9.72,4.81),{.209,.163,.214},Silk);
                W.Oval(C+FVector(-2.63*S,8.17,3.61),{1.94,.92,.987},Dark);
                for(int I=0;I<3;I++)
                {
                    const double Z=3.612-I*.46;
                    W.Rod(C+FVector(-1.78*S,8.97,Z),C+FVector(2.336*S,9.01,Z+.622-I*.48),.074,.048,Silk,7);
                }
            }
            else
            {
                W.Wire({C+FVector(2.021,8.,3.34),C+FVector(.0,10.163,6.926),C+FVector(-2.021,8.,3.34)},.693,Dye);
                Glyph(W,TEXT('好'),C+FVector(0.,0.,-.12),{4.61,.0,.0},{.0,4.2,.0},Silk);
                for(int I=0;I<5;I++)
                    W.Box(C+FVector(3.661*S,.081+I*.81,3.22),{.081,.051,1.381},Ink,Roll);
            }
        }
    }
    static void Football(FHandwork& W,const FFinish& Shade)
    {
        const FFinish Leather(0x693727),Seam(0xF8D791),Green(0x49645F);
        auto P=[&](int I,double T,double V,double R)
        {
            const double Angle=Rad((I+T)/8.),Latitude=FMath::Lerp(-1.329,1.329,V);
            return Polar((R+.391*FMath::Sin(T*UE_DOUBLE_PI))*FMath::Cos(Latitude),Angle,R*FMath::Sin(Latitude));
        };
        for(int I=0;I<8;I++)
        {
            const auto Panel=I%4==0?Green:(I%2?Shade:Leather);
            for(int J=0;J<22;J++)
            {
                const double A=J/22.,B=(J+1)/22.;
                for(int K=0;K<7;K++)
                {
                    const double U=K/7.,V=(K+1)/7.;
                    const auto Origin=P(I,U,A,10.);
                    W.Quad(Origin,P(I,V,A,10.),P(I,V,B,10.),P(I,U,B,10.),Origin,Panel);
                }
                if(J%2==0)
                {
                    const double Slip=I%3==0?.048:I%3==1?0.:-.037;
                    W.Rod(P(I-1,.916,A,10.17),P(I,.087,A+Slip,10.17),.093,.103,Seam,7);
                }
            }
        }
        for(double S:{-1.,1.})
        {
            W.Oval({0.,0.,9.66*S},{2.763,2.763,.494},Leather,20,6);
            W.Hoop({0.,0.,9.832*S},2.456,.141,Seam);
        }
    }
    static void Rope(FHandwork& W,const FFinish& Hemp,double Open)
    {
        // Three-strand cut lashings. One end has a clean diagonal; the
        // other flares into separate fibres where several strokes missed.
        const FFinish Grain(0xDBB679),Dark(0x735133);
        for(double Side:{-1.,1.})
        {
            auto Centre=[&](double U)
            {
                const double T=U*9.09;
                return FVector((3.76+2.41*FMath::Cos(T))*Side,1.417*FMath::Sin(1.68*T)*Side,7.34*FMath::Sin(T*.781)+3.68*(U-.5));
            };
            // Carry the normal plane along the rope. A fixed up vector
            // makes the braid turn inside out at the crown of the loop.
            constexpr int Samples=184,Ring=24;
            TArray<FVector> Lay[3];
            FVector Prev=FVector::ZeroVector,Out=FVector::ZeroVector;
            for(int K=0;K<=Samples;K++)
            {
                const double U=double(K)/Samples;
                const auto Axis=(Centre(U+.001)-Centre(U-.001)).GetSafeNormal();
                Out=K==0?Axis.Cross(FVector::YAxisVector).GetSafeNormal():
                    FQuat::FindBetweenNormals(Prev,Axis).RotateVector(Out);
                const FVector Transverse=Axis.Cross(Out);
                // Unwind the pitch over the last half centimetre so a
                // knife cuts right across all three ends in a single plane.
                for(int I=0;I<3;++I)
                {
                    const double T=Rad(I/3.)+(U>.962?42.328+44.*(U-.962)*(1.-.5*(U-.962)/.038):44.*U)*Side;
                    Lay[I].Add(Centre(U)+.561*(Out*FMath::Cos(T)+Transverse*FMath::Sin(T)));
                }
                Prev=Axis;
            }
            const int32 Start=W.P.Num();
            for(int I=0;I<3;++I)
            {
                const auto& Line=Lay[I];
                const FFinish Straw=(I==1?Dark.Tone(1.46f):I==2?Grain:Hemp).Tone(1.24f);
                const int32 First=W.P.Num();
                FVector Across=FVector::ZeroVector,PreviousTangent=FVector::ZeroVector;
                for(int K=0;K<=Samples;K++)
                {
                    const FVector Tangent=K==Samples?Prev:(Line[K+1]-Line[FMath::Max(0,K-1)]).GetSafeNormal();
                    if(K==0)Across=(Line[0]-Centre(.0)).GetSafeNormal();
                    else Across=FQuat::FindBetweenNormals(PreviousTangent,Tangent).RotateVector(Across);
                    const FVector B=Tangent.Cross(Across).GetSafeNormal();
                    Across=B.Cross(Tangent);
                    PreviousTangent=Tangent;
                    const int32 Row=W.P.Num();
                    for(int J=0;J<Ring;J++)
                    {
                        const double T=Rad(double(J)/Ring)+K*.123;
                        const FVector Normal=Across*FMath::Cos(T)+B*FMath::Sin(T);
                        const double Gauge=(J%3?.596:.577)+.008*FMath::Sin(K*.242+I*7.91+J*5.11);
                        const auto Paint=Straw.Tone((J%3?.996f:.627f)+float((J+I)%4)*.043f);
                        W.Put(Line[K]+Normal*Gauge,Normal,Paint);
                    }
                    if(K>0)for(int J=0;J<Ring;J++)
                    {
                        const int32 C=Row+J,D=Row+(J+1)%Ring;
                        W.Faces.Append({C-Ring,C,D,C-Ring,D,D-Ring});
                    }
                }
                const auto Root=(Line[0]-Line[1]).GetSafeNormal();
                const auto Tip=Line.Last();
                const int32 Last=W.P.Num()-Ring;
                for(int J=0;J<Ring;J++)
                {
                    const int32 Next=(J+1)%Ring;
                    W.Triangle(Line[0],W.P[First+J],W.P[First+Next],Root,Straw);
                    W.Triangle(Tip,W.P[Last+J],W.P[Last+Next],Prev,Side<0.?Dark:Grain.Tone(1.42f));
                }
                const FVector B=Prev.Cross(Out);
                if(Side>0.)
                {
                    for(int J=-2;J<=2;++J)
                    {
                        const auto C=Tip+Prev*.024+Out*(J*.146);
                        W.Rod(C-B*(.312+.016*J),C+B*(.378-.026*J),.019,.012,Dark,5);
                    }
                }
                else for(int Q=0;Q<11;Q++)
                {
                    const auto Offset=Out*FMath::Sin(Rad(Q*.382))+B*FMath::Cos(Rad(Q*.382));
                    const auto Rootlet=Tip+.361*Offset;
                    const auto End=Rootlet+Prev*(.79+.119*Q+.107*I)+Offset*(.36+.033*Q);
                    W.Rod(Rootlet-Prev*.124,End,.195,.05,Q%3==0?Grain:Straw,6);
                    if(Q%2==0)W.Rod(End,End+Prev*.293+Out*.205,.054,.011,Grain,5);
                }
            }
            // Turn the free tails of the two knots towards the light.
            // The binding, central seed and lower bights stay fixed.
            if(Open>0.)
            {
                const auto Heel=Centre(.877);
                for(int J=Start;J<W.P.Num();J++)
                {
                    const double K=Open*FMath::SmoothStep(1.2,6.75,W.P[J].Z);
                    const auto Turn=FQuat(FVector::YAxisVector,K*.418*Side)*FQuat(FVector::XAxisVector,-K*(Side>0.?1.237:.712));
                    W.P[J]=Heel+Turn.RotateVector(W.P[J]-Heel);
                    W.N[J]=Turn.RotateVector(W.N[J]);
                }
            }
        }
        for(int I=0;I<5;I++)W.Rod({-3.,0.,I*.58-1.},{3.,0.,I*.58-1.},.349,.348,I%2?Hemp:Grain);
        W.Oval({1.317,1.099,.0},{.49,.267,1.017},FFinish(0x332a1b),16,8,FQuat(FVector::YAxisVector,.81));
        W.Wire({{.625,1.18,-.64},{1.001,1.374,-.28},{1.622,1.39,.337},{1.955,1.147,.706}},
            .068,Grain,5);
    }
    void Game(FHandwork& W,const FBianArticle& A,double Phase)
    {
        const FFinish Dye(A.Dye,.057f,.638f),Silk(0xDAB374),Rim(0xBD944F,.496f,.344f),Dark(0x422E29);
        if(A.Form==TEXT("Shoes"))Lace(W,A);
        else if(A.Form==TEXT("Knot"))Rope(W,Dye,Phase);
        else if(A.Form==TEXT("Ball"))Football(W,Dye);
        else if(A.Form==TEXT("Comb"))
        {
            W.Oval({0.,0.,0.},{12.412,1.047,2.432},Dye,32,9);
            W.Oval({0.,1.014,.0},{6.944,.124,.891},Rim,28,7);
            for(double Sign:{-1.,1.})
            {
                const int Count=Sign<0.?35:19;
                for(int K=0;K<Count;K++)
                {
                    const double R=(K+.5)/Count*2.-1.;
                    const double X=10.997*R;
                    W.Rod({X,0.,1.054*Sign},{X*1.011,0.,Sign*(6.43-.72*R*R)},10.54/Count,3.46/Count,Dye,9);
                }
                W.Wire({{8.61*Sign,.743,-.6},{10.636*Sign,.698,0.},{8.61*Sign,.743,.6},{8.61*Sign,.743,-.6}},.122,Dark);
            }
        }
        else if(A.Form==TEXT("Whistle"))
        {
            W.Turn({0.,0.,0.},{{.81,.81,-7.},{1.69,1.69,-7.},{1.74,1.74,4.16},{1.29,1.23,5.79},
                {1.42,.82,7.21},{.54,.42,7.21},{.86,.85,-7.}},Dye,24);
            for(int I=0;I<7;I++)
            {
                W.Wire({{-.74,1.619,-5.263+1.241*I},{.56,1.697,-4.76+1.241*I}},.117,Dark);
                W.Hoop({0.,0.,-5.917+.068*I},1.73,.087,Silk);
            }
            W.Hoop({.0,.0,4.21},1.64,.177,Rim);
            W.Oval({0.,1.71,3.14},{.846,.112,.58},Dark,12,5);
            W.Rod({-.516,1.721,4.021},{.167,1.748,4.194},.085,.042,Dark);
        }
        else
        {
            W.Turn({.0,.0,.0},{{.48,.48,-5.41},{1.73,1.73,-5.41},{2.43,2.43,-.421},{3.89,3.89,.143},
                {4.21,4.21,1.521},{3.003,3.003,2.344},{2.311,2.311,3.116},{3.17,3.17,4.491},
                {2.552,2.552,5.441},{.51,.51,5.632},{.48,.48,-5.41}},Dye,28);
            W.Hoop({0.,0.,.811},4.019,.237,Dark);
            W.Hoop({0.,0.,3.02},2.524,.176,Rim);
            W.Hoop({0.,0.,5.615},.79,.143,Silk);
            // A perforated boxwood lip: the names sit above the hole and
            // the former coach's rule fits round its much smaller outlet.
            const FFinish Boxwood(0xe6be78,.07f,.634f);
            W.Turn(FVector::ZeroVector,{{.53,.53,5.622},{2.46,2.46,5.417},{2.317,2.317,5.742},
                {.517,.517,5.742},{.53,.53,5.622}},Boxwood,48);
            W.Turn(FVector::ZeroVector,{{.511,.511,-5.386},{.523,.523,-5.501},{1.689,1.689,-5.501},
                {1.731,1.731,-5.395}},Boxwood,42);
            for(double S:{-1.,1.})
            {
                const bool Under=S<0.;
                const FString Words=Under?TEXT("对着孔认一句自己最怕的话"):TEXT("邓教头石师傅脚夫陈十一屠户樊四");
                const double Z=Under?-5.524:5.768,R=Under?1.108:1.624;
                const double Size=Under?.563:.62;
                for(int J=0;J<Words.Len();J++)
                {
                    const double T=Rad(double(J)/Words.Len());
                    const FVector At(R*FMath::Sin(T),-S*R*FMath::Cos(T),Z);
                    Glyph(W,Words[J],At,{Size,0.,0.},{0.,-Size*S,0.},J?Dark:FFinish(0x922e23));
                }
                W.Hoop({0.,0.,Z},Under?.554:2.235,.061,Rim,44);
                W.Oval({0.,-S*(Under?1.48:2.102),Z},FVector(.061),FFinish(0xb53623),8,5);
            }
            for(int J=0;J<7;++J)
            {
                const double T=.49+J*.154;
                W.Rod(Polar(3.127,T,4.38),Polar(2.891,T,4.961),.087,.122,Dark.Tone(.64f+J*.17f),6);
            }
            for(int K=0;K<12;K++)
            {
                auto T=Rad(K/12.);
                W.Rod(Polar(2.006,T,-4.088),Polar(2.292,T+.219,-1.048),.081,.097,Dark,6);
            }
        }
    }
}
