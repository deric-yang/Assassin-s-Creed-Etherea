#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverShadows.h"
#include "RiverWings.h"
#include "RiverDrift.h"
#include "RiverLights.generated.h"

class ARiverRunner;
class UPointLightComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
struct FMinimalViewInfo;

struct FWharfLamp
{
    FVector Foot=FVector::ZeroVector;
    FVector Toward=FVector::ForwardVector;
    FString Place,Pattern;
    double HeldAge=-1.;
    UStaticMeshComponent* Lamp=nullptr;
    UPointLightComponent* Glow=nullptr;
    UStaticMeshComponent* Ring=nullptr;
    UMaterialInstanceDynamic* Wave=nullptr;
    bool bLifted=false,bContact=false;
    double Started=-1;
    bool bLaunched=false;
    FVector Position(double At) const;
    FRiverBob Current;
};

struct FLanternLine
{
    TWeakObjectPtr<UStaticMeshComponent> Fish,Hanger;
    FRotator Rest=FRotator::ZeroRotator;
    FVector Top=FVector::ZeroVector;
    FVector Bridle=FVector::ZeroVector;
    double Length=0.,Side=0.;
};

struct FGateLamp
{
    UStaticMeshComponent* Frame=nullptr;
    FVector Pivot=FVector::ZeroVector;
    double Length=0.,Radius=0.,Angle=0.,Velocity=0.,Seed=0.,Hand=0.;
};

UCLASS()
class ARiverLights : public AActor
{
    GENERATED_BODY()
public:
    ARiverLights();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    int32 Nearest(const ARiverRunner& Runner) const;
    FString Hint(const ARiverRunner& Runner) const;
    bool TryLaunch(ARiverRunner& Runner);
    void Stop(ARiverRunner& Runner);
    void Animate(ARiverRunner& Runner);
    void Frame(const ARiverRunner& Runner,FMinimalViewInfo& View) const;
    TArray<FWharfLamp> Landings;
    double Clock=0;
    int32 Active=INDEX_NONE;
    int32 Count=0;
    FRiverShadows Shadows;
    FRiverWings Wings;
    UPROPERTY() TObjectPtr<class USoundBase> CraneScore;
    bool bRepeat=false;
    bool Watching() const {return Active!=INDEX_NONE && Wings.bWatching;}
    void Rig();
    void Sway();
    void DrumRoll();
    int32 Encores=0;
    double LastRoll=-30.,MaxKnotError=0.,MaxDraw=0.;
    TArray<FLanternLine> Carp;
    TArray<FGateLamp> Gate;
    void StringGate();
    void BrushLamps(float Dt);
    int32 LanternTouches=0;
    double NearestLight=10000.,MaximumSwing=0.;
    UPROPERTY() TObjectPtr<UPointLightComponent> Jewel;
    FRotator Facing=FRotator::ZeroRotator;
};
