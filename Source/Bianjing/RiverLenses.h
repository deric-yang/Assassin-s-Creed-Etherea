#pragma once
#include "CoreMinimal.h"

class ARiverRunner;
struct FMinimalViewInfo;

// Each shot owns both endpoints. Cut without interpolating across the edit.
// The Blender review reads these same centimetre keys and horizontal angles.
struct FRiverLenses
{
    struct FEye
    {
        float From=0.f,To=0.f;
        TArray<float> Track;
    };
    TArray<FEye> Plates;
    mutable int32 LastLens=INDEX_NONE;
    mutable uint32 Seen=0;
    bool ReadLenses(const TCHAR* Name,const ANSICHAR* Signature,double Start,double End);
    void Direct(const ARiverRunner& P,double Phase,FMinimalViewInfo& Out) const;
};
