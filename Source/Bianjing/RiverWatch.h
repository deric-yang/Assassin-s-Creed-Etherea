#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverWatch.generated.h"

class ARiverRunner;
class UAudioComponent;
struct FMinimalViewInfo;

UCLASS()
class ARiverWatch final : public AActor
{
    GENERATED_BODY()
public:
    ARiverWatch();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    bool AtRail(const ARiverRunner& P) const;
    bool InUse(const ARiverRunner& P) const;
    FString Prompt() const;
    bool Survey(ARiverRunner& P);
    bool Ride(ARiverRunner& P);
    void Step(ARiverRunner& P);
    void Camera(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Release(ARiverRunner& P,bool bInterrupted);
    void Measure(const ARiverRunner& P);
    int32 Surveys=0,Descents=0,Returns=0,HandSamples=0,Bells=0,Sounds=0;
    double HandError=0.,MaxError=0.,MinSpace=9999.,PeakSpeed=0.;
    bool bBuilt=false;
    double StrikeOffset=-1.,HangError=0.;
    const FVector& Handle(int32 I) const {return Target[I];}
    bool Signalled() const {return bSignalled;}
    bool Stowed() const {return ResetTime<0. && Last<.000001 && FMath::Abs(Slack)<.001 && !RunSound;}
private:
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Bell;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Ram;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Hangers;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Car;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Roller;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Lines;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Grips;
    UPROPERTY() TObjectPtr<UAudioComponent> RunSound;
    FVector Target[2]{};
    double Last=0.,ResetTime=-1.,StartReturn=0.,Slack=0.,RingTime=999.;
    bool bSignalled=false,bLocked=false;
    void Drive(double U,double Rise);
    int32 FootContacts=0;
    bool bManual=false;
    void Chime(double Age);
};
