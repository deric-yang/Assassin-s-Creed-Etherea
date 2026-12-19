#pragma once
#include "CoreMinimal.h"

class ARiverRunner;
class UStaticMeshComponent;
struct FMinimalViewInfo;

// Metrical local coordinates. +X goes to the audience's right, +Y downstage.
// The owning lantern actor keeps every movable component alive.
struct FRiverShadows
{
    static constexpr float Length=30.f;
    static constexpr int32 Rings=14;
    FTransform Frame=FTransform::Identity;
    TWeakObjectPtr<ARiverRunner> Customer;
    TArray<UStaticMeshComponent*> Parts;
    double Time=0.,Study=-1.,MaxPivotGap=0.;
    bool bVisible=false,bInstalled=false;
    int32 Leaps=0,Turns=0,Claps=0;
    double PassedAt=0.,LastRing=0.;
    FVector2D Carp=FVector2D::ZeroVector,Snout=FVector2D::ZeroVector;
    void Build(AActor& Host,const FTransform& Stage);
    void Start();
#if WITH_EDITOR
    bool WriteKeys(const FString& Folder);
#endif
    void Update(float Dt);
    void Pose();
    bool InRange(const FVector& Eye) const;
    void View(double At,FMinimalViewInfo& Out,int32& Shot) const;
private:
    void Move(int32 Slot,FVector2D Point,double Plane,double Degrees,double Magnification,double Sign=1.,double Stretch=1.);
    void Staff(int32 Slot,FVector2D Pivot,double Delta,double Sign=1.);
    void Splash();
    void Dragon();
    void Score(double Last,double Now);
};
