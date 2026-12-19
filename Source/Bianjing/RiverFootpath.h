#pragma once
#include "CoreMinimal.h"

// Metres in world space. Use the very same bends for the painted path,
// the small brass arrow and the traversal checks. No autopilot in play.
namespace RiverPath
{
    inline FVector2D WaitFor(int32 K,FVector2D Family)
    {
        // Stay to one side of the adult's return path. The pin on the
        // picture still follows the guardian while the child is away.
        if(K==0)return FVector2D(-29.24,-1.57);
        if(K==2)return FVector2D(21.79,-35.55);
        return Family;
    }
    inline TArray<FVector2D> To(const FVector2D& A,const FVector2D& B,bool Lamp=false,bool Swimming=false)
    {
        TArray<FVector2D> Points;
        Points.Reserve(9);
        Points.Add(A);
        auto Add=[&](double X,double Y)
        {
            const FVector2D P(X,Y);
            if(FVector2D::DistSquared(P,Points.Last())>.79*.79)Points.Add(P);
        };
        const double West=-16.25,East=16.,Bridge=-1.5;
        const bool Left=A.X<0.;
        const bool Cross=Left!=(B.X<0.);
        const bool InStream=Swimming || (FMath::Abs(A.X)<12.55 && FMath::Abs(A.Y-Bridge)>3.8);
        const bool OnDeck=(!InStream && FMath::Abs(A.X)<12.55) ||
            (FMath::Abs(A.Y-Bridge)<1.01 && A.X>West-.9 && A.X<East+.9);
        const bool ByGate=A.X>22.3 && A.Y>-16.8;
        const bool Silk=B.X>47.;
        const bool Tea=B.X<-19.;
        const double Lane=B.X<0.?West:East;
        const bool InMarket=A.X<West+.94 && A.Y>-7.8 && A.Y<5.3;
        const bool NearGate=A.X>East-.94 && A.Y>-4.5 && A.Y<.5;
        if(Lamp && (InStream || (FMath::Abs(A.X)<13.52 && !Cross && !OnDeck)))
        {
            Points.Add(B);
            return Points;
        }
        if(FVector2D::DistSquared(A,B)>4.8*4.8 || Cross || Lamp)
        {
            if(ByGate && !Silk)
            {
                if(A.X>55.8)Add(A.X,0.);
                if(A.X>55.6)Add(55.,0.);
                if(A.X>47.6)Add(47.,-2.85);
                Add(20.,-2.85);
            }
            if(!(Silk && (ByGate || NearGate)) && !(Tea && InMarket))
            {
                if(!OnDeck)
                {
                    const double Home=Left?West:East;
                    // Remain on the river walk until the lane is abreast.
                    // Do not draw a leg back to it after starting the turn.
                    const bool School=B.X>17.5 && B.Y<-33. && B.Y>-39.;
                    const double Branch=School?-35.86:B.Y;
                    if((InMarket && A.X<West-.79) || ByGate)Add(Home,Bridge);
                    else if(Left && A.X<-20. && A.Y>39.)
                    {
                        Add(-47.5,A.Y);
                        Add(-47.5,Bridge);
                    }
                    else if(Cross || Silk || Tea || FMath::Abs(A.Y-Branch)>.86)Add(Home,A.Y);
                    if(Cross || Silk || Tea)Add(Home,Bridge);
                }
                // A runner has already arrived once abreast of this bank.
                // Re-inserting the bridge centre as soon as the first step
                // down the quay exceeds the waypoint radius causes a loop.
                if(Cross || (OnDeck && FMath::Abs(A.X)<FMath::Abs(Lane)-.79))Add(Lane,Bridge);
            }
            if(Silk)
            {
                if(A.X<19.25)Add(20.,-2.85);
                if(A.X<46.22)Add(47.,-2.85);
                if(A.X<54.25)Add(55.,0.);
                if(A.X<86.)Add(92.,0.);
            }
            else if(!Tea)
            {
                const double Y=B.X>17.5 && B.Y<-33. && B.Y>-39. ? -35.86 : B.Y;
                if(Cross || FMath::Abs(A.Y-Y)>.86)Add(Lane,Y);
            }
        }
        if(Points.Num()>1 && FVector2D::DistSquared(B,Points.Last())<.81)Points.Pop();
        Points.Add(B);
        return Points;
    }
    inline double Length(const TArray<FVector2D>& Route)
    {
        double Total=0.;
        for(int32 I=1;I<Route.Num();++I)Total+=FVector2D::Distance(Route[I-1],Route[I]);
        return Total;
    }
}
