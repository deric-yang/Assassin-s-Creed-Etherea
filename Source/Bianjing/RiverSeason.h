#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverSeason.generated.h"

class UExponentialHeightFogComponent;
class ULightComponent;
class USkyLightComponent;
class UMaterialInstanceDynamic;
class APostProcessVolume;
class UMaterialParameterCollection;

UCLASS()
class ARiverSeason : public AActor
{
    GENERATED_BODY()
public:
    ARiverSeason();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    void ChangeHour();
    void UnderStone(float Blend);
    bool bEvening=false;
    float TimeOfDay=0.f;
private:
    void SetHour(float Blend);
    float Cavern=0.f;
    UPROPERTY() TObjectPtr<ULightComponent> Sun;
    UPROPERTY() TObjectPtr<USkyLightComponent> Sky;
    UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Haze;
    UPROPERTY() TObjectPtr<APostProcessVolume> Lens;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Ceiling;
    UPROPERTY() TObjectPtr<UMaterialParameterCollection> SharedWeather;
    UPROPERTY() TArray<TObjectPtr<ULightComponent>> Lanterns;
    TArray<float> Strength;
};
