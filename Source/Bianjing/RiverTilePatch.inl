#pragma once
#include "RiverAssets.h"
#include "Engine/World.h"

namespace BianFooting
{
// Collision strips across the top of the roof. The rows of houses run
// either along or across the river. Anchor the strip to that world axis,
// never to the heading of the player. On a diagonal step or a walk along
// the ridge the heel and toes can be supported by *different* faces.
// The animation thread gets just coefficients, no collision objects.
struct FTilePatch
{
    static constexpr int32 Half=22;
    static constexpr double Interval=5.;
    struct FSample
    {
        double Z=0.,Rise=0.,Along=0.;
        double Edge=0.;
        bool bCut=false;
    };
    FSample Band[2*Half+1];
    FVector Axis;
    double Origin=0.;
    bool bActive=false;
    int First=Half,Last=Half;
    bool Complete() const {return bActive && First==0 && Last==2*Half;}
    bool Covers(double X,double Y) const
    {
        if(!bActive)return false;
        const double D=X*Axis.X+Y*Axis.Y+Origin;
        return D>=(First-Half)*Interval && D<=(Last-Half)*Interval;
    }
    int32 Count=0;
    struct FEdge {double X,Top,Sign;};
    FEdge Riser[4];

    void Read(UWorld* Scene,const FTransform& World,const FCollisionQueryParams& Params,const FHitResult& Floor)
    {
        bActive=false;
        Count=0;
        if(!River::IsPantile(Cast<UStaticMeshComponent>(Floor.GetComponent())))return;
        const FVector Mid=World.GetLocation();
        // A horizontal coping stone has no downhill vector. All of these
        // older beam-supported ridges run parallel to the X axis.
        const auto& Up=Floor.ImpactNormal;
        const bool East=FMath::Abs(Up.X)>FMath::Max(.13,FMath::Abs(double(Up.Y)));
        const FVector Across=East?FVector::ForwardVector:FVector::RightVector;
        const auto Along=FVector::CrossProduct(FVector::UpVector,Across);
        Axis=World.InverseTransformVectorNoScale(Across);
        Origin=FMath::Fmod(FVector::DotProduct(Mid,Across),Interval);
        const FVector Line=Mid-Origin*Across;
        auto Probe=[&](double X,FSample& Sample)
        {
            const auto P=Line+X*Across;
            FHitResult Hit;
            if(!Scene->LineTraceSingleByChannel(Hit,P+FVector(0,0,117.),P-FVector(0,0,185.),ECC_Pawn,Params) ||
               Hit.ImpactNormal.Z<.50 || !River::IsPantile(Cast<UStaticMeshComponent>(Hit.GetComponent())))return false;
            Sample.Z=Hit.ImpactPoint.Z;
            Sample.Rise=-FVector::DotProduct(Hit.ImpactNormal,Across)/Hit.ImpactNormal.Z;
            Sample.Along=-FVector::DotProduct(Hit.ImpactNormal,Along)/Hit.ImpactNormal.Z;
            Sample.bCut=false;
            return true;
        };
        // At a gap or overhanging bridge keep the intact portion,
        // starting at the player's feet. The ordinary two-track survey
        // handles the landing beyond it. A single distant ray striking
        // the next deck must not drop the trailing heel through a tile.
        First=Last=Half;
        if(!Probe(0.,Band[Half]))return;
        while(First>0 && Probe(Interval*(First-Half-1),Band[First-1]) &&
              FMath::Abs(Band[First-1].Z-Band[First].Z)<=31.)--First;
        while(Last<2*Half && Probe(Interval*(Last-Half+1),Band[Last+1]) &&
              FMath::Abs(Band[Last+1].Z-Band[Last].Z)<=31.)++Last;
        if(Last-First<2)return;
        for(int I=First+1;I<=Last;I++)
        {
            auto& Left=Band[I-1];
            auto& Right=Band[I];
            const double Rise=Right.Z-Left.Z;
            if(FMath::Abs(Rise)<Interval*1.68)continue;
            double A=0.,B=Interval;
            for(int J=0;J<8;J++)
            {
                const double C=.5*(A+B);
                FSample At;
                if(!Probe((I-1-Half)*Interval+C,At))return;
                if(FMath::Abs(At.Z-Left.Z)<FMath::Abs(At.Z-Right.Z))A=C;
                else B=C;
            }
            Left.bCut=true;
            Left.Edge=(A+B)*.5-(Rise>0.?.083:-.083);
            if(Count<UE_ARRAY_COUNT(Riser))
                Riser[Count++]={(I-1-Half)*Interval+Left.Edge-Origin,FMath::Max(Left.Z,Right.Z),Rise>0.?1.:-1.};
        }
        bActive=true;
    }
    // The upward roll begins before the toe reaches a vertical
    // coping stone. The exact tile surface remains the hard stop.
    double RollHeight(double X,double Y,double Speed) const
    {
        double Z=-1.e7;
        const double Across=X*Axis.X+Y*Axis.Y;
        const double Slope=1.57-FMath::SmoothStep(159.,600.,Speed)*.54;
        for(int I=0;I<Count;I++)
        {
            const auto& End=Riser[I];
            const double D=(End.X-Across)*End.Sign;
            if(D>0.)Z=FMath::Max(Z,End.Top-D*Slope);
        }
        return Z;
    }
    double Sample(double X,double Y) const
    {
        const double U=FMath::Clamp((X*Axis.X+Y*Axis.Y+Origin)/Interval+Half,double(First),double(Last)-.00001);
        const double V=Y*Axis.X-X*Axis.Y;
        const int I=FMath::FloorToInt(U);
        const auto& A=Band[I];
        const auto& B=Band[I+1];
        const double T=U-I;
        const double Left=A.Z+V*A.Along,Right=B.Z+V*B.Along;
        // Meet the two actual faces inside the interval. Simply joining
        // the sampled heights would clip the very top of a convex ridge.
        if(A.bCut)return T*Interval<=A.Edge?Left+A.Rise*(T*Interval):Right+B.Rise*((T-1.)*Interval);
        const double A0=A.Rise*Interval,B0=B.Rise*Interval;
        if(FMath::Abs(A0-B0)>.002)
        {
            const double Cross=(B.Z-A.Z-B0)/(A0-B0);
            if(Cross>=0. && Cross<=1.)
            {
                const double Delta=T<=Cross?T*A0:B.Z-A.Z+(T-1.)*B0;
                return A.Z+Delta+V*FMath::Lerp(A.Along,B.Along,T);
            }
        }
        return FMath::Lerp(Left,Right,T);
    }
};
}
