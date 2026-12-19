#pragma once

#include "CoreMinimal.h"
#include "Engine/Texture2D.h"

namespace BianScroll
{
    // A square seamless repeat on an indigo ground. Warp and weft, the
    // half-stepped flower repeat and its two lozenges are integral periods.
    // Generated once for this HUD. No texture readback or imported cloth.
    inline UTexture2D* Mount()
    {
        constexpr int32 N=256;
        TArray<FColor> Cloth;
        Cloth.SetNumUninitialized(N*N);
        auto Stroke=[](double D,double Width)
        {
            return 1.-FMath::SmoothStep(Width,Width+.013,FMath::Abs(D));
        };
        auto Petal=[](double R,double A,double Phase)
        {
            return R-.114-.041*FMath::Cos(6.*A+Phase)-.009*FMath::Cos(12.*A+Phase*2.);
        };
        FRandomStream Seed(4347);
        for(int32 J=0;J<N;++J)for(int32 I=0;I<N;++I)
        {
            const double U=(I+.5)/128.,V=(J+.5)/128.;
            const double A=U-FMath::RoundToDouble(U),B=V-FMath::RoundToDouble(V);
            const double Span=FMath::Abs(A)+FMath::Abs(B);
            const bool Small=Span>.5;
            const double X=Small?.5-FMath::Abs(A):A;
            const double Y=Small?.5-FMath::Abs(B):B;
            const double D=FMath::Sqrt(X*X+Y*Y);
            const double R=D*(Small?1.42:1.);
            const double Theta=FMath::Atan2(Y,X);
            const double Flower=Petal(R,Theta,Small?0.:UE_PI);
            const double Inner=Stroke(R-.032,.006);
            const double Leaf=Stroke(Flower,.005)+Stroke(Flower-.058,.005);
            const double Mesh=Stroke(Span-.462,.003)+Stroke(Span-.538,.003);
            const double Loop=Stroke(Span-.5,.009);
            const double SeedHead=Stroke(D-.297,.003)*Stroke(FMath::Sin(4.*Theta),.19);
            const double Dye=(9.*Mesh+7.*Loop+13.*Inner+11.*Leaf+14.*SeedHead);
            const double Glint=FMath::Cos(.19634954*(I+J))*2.+FMath::Cos(.09817477*(I-J))*1.6;
            const double Yarn=((I+2*J)%4<2?1.:-1.)*2.+Seed.FRandRange(-2.5f,2.5f);
            const double Base=Glint+Yarn;
            Cloth[J*N+I]=FColor(30+Base+Dye*1.23,47+Base+Dye*1.063,49+Base+Dye*.648);
        }
        const TConstArrayView64<uint8> Bytes(reinterpret_cast<const uint8*>(Cloth.GetData()),Cloth.Num()*sizeof(FColor));
        auto* Silk=UTexture2D::CreateTransient(N,N,PF_B8G8R8A8,NAME_None,Bytes);
        if(Silk)
        {
            Silk->AddressX=TA_Wrap;
            Silk->AddressY=TA_Wrap;
            Silk->Filter=TF_Bilinear;
            Silk->SRGB=true;
            Silk->UpdateResource();
        }
        return Silk;
    }
}
