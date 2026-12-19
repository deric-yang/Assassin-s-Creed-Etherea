#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverMill.generated.h"

class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
class UMaterialParameterCollection;
struct FMinimalViewInfo;

// Drives a real sliding gate, counterweight and moving shaft. The latch commits
// only when the hand has pulled down, so a reset during approach is harmless.
UCLASS()
class ARiverMill : public AActor
{
    GENERATED_BODY()
public:
    ARiverMill();
    virtual void BeginPlay() override;
    virtual void Tick(float Seconds) override;
    bool Ready() const;
    FString Hint(const ARiverRunner& P) const;
    bool Use(ARiverRunner& P);
    void Pull(ARiverRunner& P);
    void Pose(ARiverRunner& P,URiverMotion* Motion,float Dt);
    void Camera(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Release();
    FString Reply(ARiverRunner& P,const FString& Name,bool bAsk);
    bool bSent=false,bThanked=false;
    float Raised=0.f;
    float Current=.114f;
    float Roll=0.f;
    int32 Turns=0;
    int32 Latches=0;
    bool bOpen=false;
    bool bEngaged=false;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Handle;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Wheel;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> ClothBoat;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Painter;
    double BerthError=0,Heave=0;
    int32 BoatTicks=0;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Gate;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Windlass;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Rope;
private:
    FTransform Berth;
    UPROPERTY() TObjectPtr<UMaterialParameterCollection> Strength;
    FVector GateBottom=FVector::ZeroVector;
    FVector HandleTop=FVector::ZeroVector;
    FQuat Initial=FQuat::Identity;
    float LatchTime=9.f;
    float Age=0.f;
};
