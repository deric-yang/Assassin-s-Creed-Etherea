#pragma once
#include "CoreMinimal.h"

namespace River
{
    // World centimetres. Coverage is planar. Callers classify bridges,
    // wooden decks or elevated routes before consulting the soil.
    float Soil(const FVector& World);
    float Saturation(const FVector& World);
    bool RoadDataReady();
}
