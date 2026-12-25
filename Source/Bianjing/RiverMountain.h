#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverMountain.generated.h"

class ARiverRunner;
class UMaterialParameterCollection;
class UAudioComponent;
class UPointLightComponent;
struct FMinimalViewInfo;

UCLASS()
class ARiverMountain final : public AActor
{
    GENERATED_BODY()
public:
    ARiverMountain();

    // Metres. The path around the locust tree (95.555, 16.877) is
    // shared by the painted directions and the physical walkthrough.
    static FVector2D PotterTurn() { return {97.44,18.94}; }
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    bool Use(ARiverRunner& P);
    void Release(ARiverRunner& P,bool bOff);
    void Walk(ARiverRunner& P);
    void Reset();
    int32 Place(const ARiverRunner& P) const;
    FString Prompt() const;
    void Camera(const ARiverRunner& P,FMinimalViewInfo& View) const;
    void Measure(const ARiverRunner& P);
    float HandPhase(int32 I) const;
    bool Watching() const {return bDirected;}
    bool Playing() const {return Age>=0.f;}
    bool Quiet() const;
    bool bBuilt=false;
    float Age=-6.f;
    int32 Shows=0,Starts=0,Walks=0,Skips=0,SoundStarts=0,MarketStarts=0,FocusedStems=0,FullGates=0,FullPools=0;
    int32 PalmTests[2]{},LoadedTests[2]{};
    double PalmError[2]{},GripError[2]{},FirstDrop[2]{-1.,-1.},FinalDrop[2]{-1.,-1.};
    bool Valve[2]{},Impact[2]{};
    int32 Count() const {return Cases.Num();}
private:
    UPROPERTY() TObjectPtr<UMaterialParameterCollection> Colour;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Band;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Jet;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Drives;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Axles;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Cases;
    UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Wicks;
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Mix;
    bool bDirected=false,bWandering=false,bManual=false;
    float WaitFor=0.f,Away=0.f,NearTime=0.f;
    double Turns[2]{0.,.195},ShowPhase=0.,Advance=0.;
    void Drive(double Step);
    void Light(float T);
    void Open(ARiverRunner& P,bool bFocus);
    void Stop(bool bImmediate);
    void Blend(const ARiverRunner& P);
};
