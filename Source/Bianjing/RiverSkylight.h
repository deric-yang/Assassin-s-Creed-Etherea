#pragma once

#include "CoreMinimal.h"

class ARiverRunner;
class UStaticMeshComponent;
struct FMinimalViewInfo;

// The same pair of timber shells occurs at several scales and in four
// orientations. Keep the real transforms, including the stretch along the
// street. All measurements inside a shop are in mesh-local centimetres.
struct FRiverSkylight
{
    TArray<FTransform> Shops;
    bool bCompare=false; // control run with the stock boom
    void Register(UStaticMeshComponent& Shell);
    void Guide(const ARiverRunner& R,float Dt,FMinimalViewInfo& Camera);
    bool Following() const {return Active!=INDEX_NONE;}
    void Leave(){Active=INDEX_NONE;}
private:
    int32 Active=INDEX_NONE;
    double Age=0.,Settling=0.,LagZ=0.;
    double Reach=-1.,PredictedPitch=0.,RoofTime=0.;
    FVector PreviousAt=FVector::ZeroVector;
    FVector StartRay=FVector::ZeroVector;
    double StartPitch=0.,StartYaw=0.;
    float StartFov=0.f;
};
