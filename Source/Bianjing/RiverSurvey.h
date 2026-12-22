#pragma once
#include "CoreMinimal.h"

// The artist and the HUD use one physical camera. The gate and bridge need
// to stay on their roads when a new hall is added well outside the old town.
namespace River::Survey
{
    inline const FVector Origin(-24.,-13.,0.);
    inline const FRotator Heading(-41.,-70.,0.);
    // The plate was exposed with UE's default MaintainYFOV: 337 m high.
    // Fix both axes explicitly, independent of a LocalPlayer's preference.
    inline constexpr double Ratio=16./9.;
    inline constexpr double Extent=337.*Ratio;
    inline FQuat View(){return Heading.Quaternion();}
    inline FVector2D Paper(const FVector& Metres)
    {
        const FVector C=View().UnrotateVector(Metres-Origin);
        return FVector2D(.5+C.Y/Extent,.5-C.Z*Ratio/Extent);
    }
    inline FVector2D Ground(const FVector2D& Fraction)
    {
        const FVector C=Origin+View().RotateVector({0.,(Fraction.X-.5)*Extent,(.5-Fraction.Y)*Extent/Ratio});
        const FVector Ray=Heading.Vector();
        return FVector2D(C-Ray*(C.Z/Ray.Z));
    }
}
