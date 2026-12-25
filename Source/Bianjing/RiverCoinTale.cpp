#include "RiverCurios.h"

namespace BianCase
{
    // A real square piercing. Each of the three small nicks interrupts the
    // rim and catches the light, even when the player turns the coin over.
    static void CrossingCoin(FHandwork& W,FVector C,double R,FQuat Q)
    {
        const FFinish Verdigris(0x336A61,.48f,.439f),Bronze(0xAD6C34,.623f,.38f),Edge(0xE1AC52,.71f,.231f);
        constexpr int K=96;
        auto Unit=[](int J)
        {
            return Polar(1.,J*UE_DOUBLE_TWO_PI/K,0.);
        };
        auto Outer=[&](int J)
        {
            const int File=FMath::Min3(FMath::Abs(J-18),FMath::Abs(J-24),FMath::Abs(J-30));
            return File<1?.785:File==1?.912:1.;
        };
        auto P=[&](int J,int Ring,double H)
        {
            const FVector D=Unit(J);
            const double EdgeLength=FMath::Max(FMath::Abs(D.X),FMath::Abs(D.Y));
            const double S=Ring==0?.258/EdgeLength:Ring==1?.312/EdgeLength:
                           Ring==2?Outer(J)-.067:Outer(J);
            return C+Q.RotateVector(R*(D*S+FVector(0.,0.,H)));
        };
        for(int J=0;J<K;++J)
        {
            const auto Direction=Q.RotateVector(Unit(J));
            for(double D:{-1.,1.})
            {
                const int Wall=D<0.?0:3;
                W.Quad(P(J,Wall,-.068),P(J,Wall,.068),P(J+1,Wall,.068),P(J+1,Wall,-.068),
                    Direction*D,Outer(J)<.98?Verdigris:Bronze);
                for(int B=0;B<3;++B)
                {
                    const double H=.068*D;
                    W.Quad(P(J,B,H),P(J,B+1,H),P(J+1,B+1,H),P(J+1,B,H),Q.GetAxisZ()*D,
                        B==1?(J%31<3?Verdigris:Bronze):Edge);
                }
            }
        }
        for(int I=0;I<4;++I)
        {
            const double A=I*UE_DOUBLE_HALF_PI;
            for(double D:{-1.,1.})
            {
                const auto V=Polar(.598,A,.07*D);
                Glyph(W,TEXT("汴梁通宝")[I],C+R*Q.RotateVector(V),Q.GetAxisX()*(D*.328*R),
                      Q.GetAxisY()*(R*.329),Edge);
            }
        }
    }

    static void SoupMend(FHandwork& W)
    {
        const FFinish Cobalt(0x244949,.118f,.318f),Jade(0x88B5AC,.271f,.248f),White(0xEEE0C3,.19f,.277f);
        const FFinish Dark(0x423325),Gold(0xDB9E47,.78f,.268f);
        const FVector P(0.);
        W.Turn(P,{{0.,0.,.84},{4.,4.,.84},{4.,4.,0.},{4.43,4.43,0.},{4.4,4.4,.94},{5.38,5.38,1.38},
            {6.24,6.24,1.96},{7.2,7.2,2.75},{8.4,8.4,4.06},{9.4,9.4,6.12},{9.86,9.86,7.7},{10.4,10.4,8.32}},White,64);
        W.Turn(P,{{10.4,10.4,8.32},{10.29,10.29,8.59},{9.87,9.87,8.32}},Gold,64);
        W.Turn(P,{{9.87,9.87,8.32},{9.31,9.31,6.83},{7.6,7.6,3.9},{5.8,5.8,2.4},{4.4,4.4,1.9},{0.,0.,1.9}},Jade,64);
        for(auto U:{FVector(9.68,9.68,7.01),FVector(9.49,9.49,6.23),FVector(4.45,4.45,.89)})
            W.Hoop(U.Z*FVector::UpVector,U.X,.091,Cobalt,55);
        W.Hoop({0,0,2.32},5.63,.073,White,44);
        W.Hoop({0,0,5.97},8.78,.062,White,56);
        for(int I=0;I<20;++I)
        {
            const double A=I*UE_DOUBLE_PI/10.;
            W.Wire({Polar(9.19,A-.13,5.57),Polar(8.64,A-.076,4.44),Polar(7.72,A,3.24),
                   Polar(8.64,A+.076,4.44),Polar(9.19,A+.13,5.57)},.072,Cobalt);
            W.Oval(Polar(8.7,A,4.57),{.226,.226,.425},Cobalt,9,4);
        }
        for(double A:{1.33,1.94})
        {
            W.Wire({Polar(4.43,A-.02,.91),Polar(6.26,A+.012,1.96),Polar(7.23,A-.023,2.75),
                Polar(8.42,A+.017,4.06),Polar(9.42,A,6.12),Polar(9.89,A-.019,7.7),
                Polar(10.42,A+.013,8.36),Polar(10.26,A+.013,8.61),Polar(9.85,A+.013,8.31),
                Polar(9.28,A,6.83),Polar(7.58,A-.028,3.9)},.055,Dark);
            for(auto Pair:{FVector2D(6.27,1.96),FVector2D(8.4,4.06),FVector2D(9.45,6.12)})
            {
                const double R=Pair.X,Z=Pair.Y;
                W.Wire({Polar(R-.12,A-.117,Z-.095),Polar(R+.27,A-.097,Z-.095),
                    Polar(R+.27,A+.094,Z+.096),Polar(R-.14,A+.118,Z+.096)},.145,Gold,9);
            }
        }
        CrossingCoin(W,{0.,0.,.669},2.536,FQuat(FVector::XAxisVector,UE_DOUBLE_PI));
    }

    static void Tally(FHandwork& W)
    {
        const FFinish Oak(0x97502D),Wood(0xC48944),Ink(0x3D271D),Tie(0xA42E26),Gold(0xD79037,.55f,.342f);
        W.Box({0.,0.,3.6},{3.31,.64,5.22},Oak);
        W.Box({0.,0.,3.6},{3.16,.711,5.13},Wood);
        for(double D:{-1.,1.})
        {
            const double X=D<0.?-1.89:2.61,R=D<0.?1.42:.67;
            W.Box({X,.0,-5.413},{R,.642,3.806},Wood);
            W.Rod({X,.0,-9.1},{X,.0,-9.64},.601,.476,Oak,12);
            for(int J=0;J<5;++J)W.Box({X,.0,-8.64+J*.362},{R+.052,.665,.064},J?Oak:Gold);
            W.Box({D*3.02,.0,4.83},{.053,.73,3.41},Gold);
            W.Box({0.,D*.722,5.93},{1.83,.044,2.421},Ink);
            Glyph(W,TEXT('面'),{0.,D*.775,5.97},{3.26*D,0,0},{0,0,3.26},Wood);
        }
        const FQuat Face(FVector::XAxisVector,-UE_DOUBLE_HALF_PI);
        CrossingCoin(W,{-.236,.981,.197},2.73,Face);
        for(int J=0;J<3;++J)
        {
            const double Z=.765+.242*J;
            W.Wire({{-3.33,-.71,Z},{3.33,-.71,Z},{3.33,.73,Z},{1.98,1.23,Z},
               {-2.51,1.23,Z},{-3.33,.73,Z},{-3.33,-.71,Z}},.135,Tie,8);
        }
        W.Hoop({.0,.0,9.92},1.31,.197,Gold,22,Face);
        W.Hoop({.0,.0,11.68},.873,.21,Tie,16);
    }
    static void SmallPoise(FHandwork& W)
    {
        const FFinish Copper(0xBE6D32,.748f,.303f),Gold(0xE4A347,.721f,.25f);
        const FFinish Iron(0x554C44,.775f,.371f),Hide(0x714224,.163f,.556f),Madder(0x9E281A),Pith(0xFFC264);
        const FVector O(0.);
        const FQuat Face(FVector::XAxisVector,-UE_DOUBLE_HALF_PI);
        W.Turn(O,{{0.,0.,.71},{4.9,4.9,.71},{5.43,5.43,.19},{6.1,6.1,.19},{6.36,6.36,.8},
            {6.24,6.24,1.37},{5.87,5.87,1.9},{5.23,5.23,8.24},{4.915,4.915,9.38},
            {3.35,3.35,10.26},{.0,.0,10.26}},Iron,12);
        W.Turn(O,{{6.38,6.38,.815},{6.261,6.261,1.378},{5.9,5.9,1.98}},Copper,12);
        W.Hoop({0.,0.,9.31},4.91,.125,Copper,24);
        for(double Z:{9.71,11.23})
            W.Turn({0.,0.,Z},{{1.69,1.69,.0},{2.18,2.18,.15},{2.22,2.22,.49},{1.71,1.71,.67}},Gold,24);
        W.Rod({0.,0.,10.2},{0.,0.,11.85},1.714,1.59,Iron,14);
        W.Hoop({0.,0.,13.82},2.38,.498,Copper,28,Face);
        W.Hoop({0.,0.,15.98},1.12,.187,Madder);
        for(int I=0;I<12;++I)
        {
            const double A=I*UE_DOUBLE_PI/6.;
            W.Rod(Polar(5.88,A,2.19),Polar(5.293,A,8.31),.076,.083,Copper,7);
            W.Oval(Polar(5.731,A+.257,2.38),{.25,.24,.242},Gold);
        }
        CrossingCoin(W,{0.,0.,.443},3.96,FQuat(FVector::XAxisVector,UE_DOUBLE_PI));
        W.Wire({{0.,-.48,16.18},{4.16,-1.1,12.72},{6.51,.63,9.18},{6.88,1.54,7.37}},.141,Madder);
        W.Wire({{6.88,1.54,7.37},{6.21,1.6,4.57},{6.88,1.573,3.84}},.113,Hide);
        for(int I=0;I<36;++I)
        {
            auto Peel=[](double R,double U,double Edge)
            {
                const double A=U*UE_DOUBLE_PI*2.83;
                return FVector(6.45+R*FMath::Cos(A),1.43+R*FMath::Sin(A),
                    7.39-4.62*U+.34*FMath::Sin(2.13*A)+Edge);
            };
            for(double D:{-1.,1.})
            {
                const double U=I/36.,V=(I+1)/36.,R=1.171+D*.093;
                W.Quad(Peel(R,U,-.67),Peel(R,U,.67),Peel(R,V,.67),Peel(R,V,-.67),
                      Polar(D,U*UE_DOUBLE_PI*2.83,0.),D>0.?Copper:Pith);
                W.Quad(Peel(R,U,.67*D),Peel(R,V,.67*D),Peel(1.17,V,.67*D),Peel(1.17,U,.67*D),
                      FVector(0.,0.,D),Pith);
            }
        }
    }

    void CounterPiece(FHandwork& W,const FBianArticle& Item)
    {
        if(Item.Form==TEXT("ServedBowl"))SoupMend(W);
        if(Item.Form==TEXT("SplitTally"))Tally(W);
        if(Item.Form==TEXT("PeelPoise"))SmallPoise(W);
        if(Item.Key==TEXT("FirstFare"))
        {
            Paper(W,Item);
            // Stitched to the reverse so that the last column stays readable.
            CrossingCoin(W,{-4.86,-.591,-7.15},3.29,FQuat(FVector::XAxisVector,UE_DOUBLE_HALF_PI));
            const FFinish Thread(0x9E281A);
            for(double X:{-5.16,-4.67})
                W.Wire({{X,-.31,-7.15},{X,-1.04,-7.15},{X,-1.04,-3.99},
                        {X,-.31,-3.17}},.121,Thread);
        }
    }
}
