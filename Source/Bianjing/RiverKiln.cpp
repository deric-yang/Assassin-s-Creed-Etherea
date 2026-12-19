#include "RiverGarden.h"
#include "RiverAssets.h"
#include "Components/CapsuleComponent.h"
#include "ProceduralMeshComponent.h"

using namespace River;

void ARiverGarden::Jar(FVector Ground,double Scale,int32 Type)
{
    constexpr uint32 Enamel[]={0x704737,0x5e3f30,0x9faa8e,0x546a6a};
    FTarget& T=Targets.AddDefaulted_GetRef();
    T.Kind=EWork::Jar;
    T.Base=Ground;
    T.Width=19.4*Scale;
    T.Height=44.7*Scale;
    T.Size=Scale;
    T.Tone=Enamel[Type%4];
    FHandwork H;
    Kiln(H,T,false);
    auto* Model=H.Make(this,GetRootComponent());
    Model->SetWorldLocation(Ground);
    Model->SetCullDistance(4890.f);
    T.Skin=Model;
    auto* Hull=River::Movable<UCapsuleComponent>(this,GetRootComponent());
    Hull->SetCapsuleSize(18.1*Scale,22.35*Scale);
    Hull->SetWorldLocation(Ground+FVector(0,0,T.Height*.5));
    Hull->SetCollisionObjectType(ECC_WorldDynamic);
    Hull->SetCollisionResponseToAllChannels(ECR_Block);
    Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    T.Hull=Hull;
    ++Jars;
}

void ARiverGarden::Kiln(FHandwork& Clay,const FTarget& T,bool Broken,FVector Kick)
{
    // Build both pieces and the unbroken jar from the same turned profile.
    // Each fracture crosses several rows. The cut edges show unglazed clay.
    static constexpr double Z[]={0,2,3.3,11.2,18.4,24,29.1,32.7,35.1,39,42.9,43.7,44.7};
    static constexpr double R[]={12.6,13.1,14.2,17.2,19,19.4,19,17.9,15.8,13,12.8,13.5,12.4};
    constexpr int32 Sides=36,Rows=UE_ARRAY_COUNT(R)-1,Parts=23;
    const double H=T.Size;
    const FFinish Glaze(T.Tone,.061f,.214f),Biscuit(0xac7959,.01f,.81f),
        Lining(0x302820,0,.46f),Rim(0xa18153,.03f,.35f);
    FVector2D Seeds[Parts];
    FRandomStream Noise(FMath::RoundToInt(T.Base.X*9.12+T.Base.Y*19.07));
    if(Broken)
    {
        for(int I=0;I<Parts;I++)
        {
            const int32 Row=I/8;
            Seeds[I]={Sides*(I%8+Noise.FRandRange(.15,.85))/(Row==2?7.:8.),Row*15.+Noise.FRandRange(3.,11.6)};
        }
    }
    auto Cell=[&](int J,int I)->int32
    {
        if(!Broken)return 0;
        double Near=1.e9;
        int32 Best=0;
        double Y=(Z[J]+Z[J+1])*.5;
        for(int K=0;K<Parts;K++)
        {
            const double X=FMath::Abs(I+.5-Seeds[K].X);
            const double L=FMath::Square(FMath::Min(X,Sides-X)*2.83)+FMath::Square(Y-Seeds[K].Y);
            if(L<Near){Near=L;Best=K;}
        }
        return Best;
    };
    auto Point=[&](int J,int I,bool Inside=false)
    {
        const double A=UE_DOUBLE_PI*2.*(I%Sides)/Sides;
        const double Twist=.029*FMath::Sin(3.12*J+4.*A);
        const double Depth=J>=3 && J<=8?FMath::Sin(2.1*J+11.*A)*1.37:0.;
        const double Radius=R[J]-(Inside?1.15:0.);
        return FVector(FMath::Cos(A+Twist)*Radius,FMath::Sin(A+Twist)*Radius,Z[J]+Depth)*H;
    };
    TArray<FHandwork> Pieces;
    if(Broken)Pieces.SetNum(Parts);
    for(int J=0;J<Rows;J++)for(int I=0;I<Sides;I++)
    {
        const int N=Cell(J,I);
        FHandwork& M=Broken?Pieces[N]:Clay;
        const FVector A=Point(J,I),B=Point(J,I+1),C=Point(J+1,I+1),D=Point(J+1,I),
            E=Point(J,I,true),F=Point(J,I+1,true),G=Point(J+1,I+1,true),L=Point(J+1,I,true);
        const FVector Axis=(A+B)*FVector(1.,1.,0.);
        const FVector Out=Axis.GetSafeNormal(),Around(-Out.Y,Out.X,0.);
        const float K=.962f+.058f*FMath::Sin(float(6.*I+J*.3));
        const FFinish Shade=J==0?Biscuit.Tone(.55f):J==1 || J==10?Rim.Tone(.66f):Glaze.Tone(K);
        const int Begin=M.P.Num();
        M.Quad(A,B,C,D,Axis,Shade);
        for(int V=Begin;V<M.P.Num();V++)
        {
            const int RingRow=J+(V>=Begin+2);
            const int Left=FMath::Max(0,RingRow-1),Right=FMath::Min(Rows,RingRow+1);
            M.N[V]=(M.P[V].GetSafeNormal2D()*(Z[Right]-Z[Left])+FVector(0.,0.,R[Left]-R[Right])).GetSafeNormal();
        }
        if(Broken || J>=3)M.Quad(F,E,L,G,-Axis,Lining);
        if(J==Rows-1)M.Quad(D,C,G,L,FVector::UpVector,Rim);
        if(J==0)
        {
            M.Triangle(A,B,FVector::ZeroVector,-FVector::UpVector,Biscuit);
            if(Broken)M.Triangle(E,F,{0,0,H},FVector::UpVector,Lining);
        }
        if(Broken)
        {
            if(N!=Cell(J,(I+Sides-1)%Sides))M.Quad(A,D,L,E,-Around,Biscuit);
            if(N!=Cell(J,(I+1)%Sides))M.Quad(B,C,G,F,Around,Biscuit);
            if(J>0 && N!=Cell(J-1,I))M.Quad(A,B,F,E,-FVector::UpVector,Biscuit);
            if(J+1<Rows && N!=Cell(J+1,I))M.Quad(D,C,G,L,FVector::UpVector,Biscuit);
        }
        if(J==6 || J==8)
        {
            const FVector Raise=Out*.092*H;
            auto Stripe=[&](double U,double V,double W,FFinish Paint)
            {
                M.Quad(FMath::Lerp(A,D,U)+Raise,FMath::Lerp(B,C,V)+Raise,
                    FMath::Lerp(B,C,V+W)+Raise,FMath::Lerp(A,D,U+W)+Raise,Out,Paint);
            };
            if(J==8){Stripe(.33,.33,.145,Rim);Stripe(.6,.6,.047,Rim);}
            else
            {
                Stripe(.14,.14,.069,Rim);
                Stripe((I%2)?.35:.73,(I%2)?.73:.35,.117,Rim.Tone(.81f));
            }
        }
    }
    if(!Broken)
    {
        Clay.Rod({0,0,10.3*H},{0,0,11.7*H},16.1*H,16.1*H,Lining,24);
        return;
    }
    for(FHandwork& M:Pieces)
    {
        if(M.P.Num()<3)continue;
        const FBox Bound(M.P);
        const FVector Mid=Bound.GetCenter();
        for(FVector& P:M.P)P-=Mid;
        const FVector Dir=Mid.GetSafeNormal2D();
        const double Force=FMath::Clamp(.27+Mid.Z/T.Height,.16,1.);
        const FVector Vel=(Kick*Seed.FRandRange(136,331)+Dir*Seed.FRandRange(81,213)+
            FVector(0.,0.,Seed.FRandRange(106,252))+Seed.VRand()*31.)*Force;
        CastOff(MoveTemp(M),T.Base+Mid,Vel,T.Base.Z,Bound.GetExtent().GetAbsMin()+1.,0.f);
    }
}
