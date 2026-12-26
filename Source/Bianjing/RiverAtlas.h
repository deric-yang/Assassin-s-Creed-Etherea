#pragma once
#include "CoreMinimal.h"
class ARiverRunner;

// Coordinates are in metres, with +Y downstream, as on the paper chart.
// The strokes are survey routes from Tea Road. They are never used for steering.
struct FAtlasEntry
{
    FString Title,Kind,Beacon;
    TArray<FString> Lines;
    TArray<FVector2D> Trail;
    // Optional surveyed elevations along a mountain approach, in metres.
    TArray<double> Heights;
    FVector Destination=FVector::ZeroVector;
    bool bLetters=false;
    bool bComplete=false;
    bool bActive=true;
    static FAtlasEntry Find(const ARiverRunner& P,int32 Page);
};
