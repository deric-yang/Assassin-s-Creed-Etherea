#pragma once
#include "CoreMinimal.h"

// Local motion relative to each boatman's chosen path. Restoring the
// displacement to zero restores the original surveyed route exactly.
struct FRiverBob
{
    FVector Offset=FVector::ZeroVector;
    FVector Speed=FVector::ZeroVector;
    float Turn=0.f,Rock=0.f;
    double LastWash=-2.;
    FRotator Lean(double Yaw) const
    {
        const double Phase=FMath::DegreesToRadians(Yaw+Turn);
        return FRotator(Rock*FMath::Cos(Phase),Turn,Rock*FMath::Sin(Phase));
    }
};
