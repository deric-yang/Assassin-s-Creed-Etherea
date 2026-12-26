#pragma once
#include "CoreMinimal.h"

namespace River::Balcony
{
    // The western terrace and the theatre fly far beyond the railing.
    // A cancelled short pan still returns promptly. Longer flights have
    // time to descend and cross the eave before meeting the shoulder.
    constexpr double End = 10.14;

    inline double Span(double Yaw, double Pitch)
    {
        const double Tilt = FMath::SmoothStep(22.,56.,FMath::Abs(FRotator::NormalizeAxis(Pitch)+12.));
        return FMath::Max(2.85+2.1*Tilt,.043*FMath::Abs(Yaw));
    }

    inline double First(double Duration)
    {
        return FMath::Clamp(Duration-2.62,.59,3.06);
    }

    inline double Back(bool Theatre,double Time,double Yaw,double Pitch)
    {
        const double Distance = FMath::SmoothStep(First(Span(Yaw,Pitch)),End,Time);
        return FMath::Lerp(2.84,Theatre?5.49:6.43,Distance);
    }

    inline void BetweenLamps(const FVector& Hero, FVector& Eye)
    {
        // The twin jade standards are mounted on the west rail at X 72,
        // Y -134.6 +/- 2.36 m. The innermost silk starts 1.58 m off axis.
        // A spring-arm ray only sees the stone base. Guide the final eye
        // through the gap on both sides of the hand-off to a free camera.
        const double X=Eye.X-7200., Y=Eye.Y+13460., Z=Eye.Z-2052.;
        if(X<=-310. || X>=195. || Z<=65. || Z>=390. || FMath::Abs(Y)<=61. || FMath::Abs(Y)>=534.)return;
        const double Near=1.-FMath::SmoothStep(242.,466.,FVector::Dist2D(Hero,FVector(7337.7,-13460.,2052.)));
        if(Near<=0.)return;
        const double Inside=(1.-FMath::SmoothStep(49.,195.,X))*(1.-FMath::SmoothStep(81.,310.,-X));
        const double Shelf=FMath::SmoothStep(65.,140.,Z)*(1.-FMath::SmoothStep(307.,390.,Z));
        const double T=Near*Inside*Shelf*(1.-FMath::SmoothStep(358.,534.,FMath::Abs(Y)));
        // Unit slope on entry, asymptotic at 117.1 cm from the middle.
        // Keep manual yaw and pitch independent of the offset.
        const double Spill=FMath::Abs(Y)-61.;
        Eye.Y-=FMath::Sign(Y)*T*Spill*Spill/(56.1+Spill);
    }
}
