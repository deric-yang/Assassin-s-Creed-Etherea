#include "RiverSeason.h"
#include "EngineUtils.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PointLight.h"
#include "Engine/SkyLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMeshActor.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

ARiverSeason::ARiverSeason()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
}

void ARiverSeason::BeginPlay()
{
    Super::BeginPlay();
    UWorld* World=GetWorld();
    for (TActorIterator<ADirectionalLight> It(World);It;++It) { Sun=It->GetLightComponent();break; }
    for (TActorIterator<ASkyLight> It(World);It;++It) { Sky=It->GetLightComponent();break; }
    for (TActorIterator<AExponentialHeightFog> It(World);It;++It)
    { Haze=It->FindComponentByClass<UExponentialHeightFogComponent>();break; }
    for (TActorIterator<APostProcessVolume> It(World);It;++It)
        if(It->bUnbound){ Lens=*It;break; }
    for (TActorIterator<AStaticMeshActor> It(World);It;++It)
    {
        if(!It->ActorHasTag(TEXT("RiverSky")))continue;
        Ceiling=It->GetStaticMeshComponent()->CreateDynamicMaterialInstance(0);
        break;
    }
    for (TActorIterator<APointLight> It(World);It;++It)
    {
        ULightComponent* Light=It->GetLightComponent();
        if(!Light || Light->Mobility!=EComponentMobility::Movable) continue;
        Lanterns.Add(Light);
        Strength.Add(Light->Intensity);
    }
    bEvening=FParse::Param(FCommandLine::Get(),TEXT("LampHour"));
    TimeOfDay=bEvening?1.f:0.f;
    SharedWeather=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/River/Surfaces/MPC_Weather.MPC_Weather"));
    // Let the cool air stay on the river. At the height of the pine
    // stands the second saddle should still be visible through the rain.
    if(Haze)Haze->SetFogHeightFalloff(.239f);
    if(bEvening)SetHour(1.f);
    UE_LOG(LogTemp,Display,TEXT("BIAN weather evening=%d sun=%d sky=%d clouds=%d fog=%d lens=%d lampPools=%d"),
        int32(bEvening),!!Sun,!!Sky,!!Ceiling,!!Haze,!!Lens,Lanterns.Num());
}

void ARiverSeason::ChangeHour()
{
    bEvening=!bEvening;
    SetActorTickEnabled(true);
}

void ARiverSeason::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    const float Goal=bEvening?1.f:0.f;
    TimeOfDay=FMath::FInterpConstantTo(TimeOfDay,Goal,DeltaSeconds,.205f);
    SetHour(FMath::SmoothStep(0.f,1.f,TimeOfDay));
    if(TimeOfDay==Goal)
    {
        SetActorTickEnabled(false);
        UE_LOG(LogTemp,Display,TEXT("BIAN weather hour reached %s"),bEvening?TEXT("lamp"):TEXT("day"));
    }
}

void ARiverSeason::SetHour(float A)
{
    auto Colour=[A](FLinearColor Day,FLinearColor Dusk){return FMath::Lerp(Day,Dusk,A);};
    if(SharedWeather)
        if(auto* Values=GetWorld()->GetParameterCollectionInstance(SharedWeather))
            Values->SetScalarParameterValue(TEXT("Hour"),A);
    if(Ceiling) Ceiling->SetScalarParameterValue(TEXT("LampHour"),A);
    if(Sky)
    {
        Sky->SetLightColor(Colour({.749f,.888f,.954f},{.737f,.786f,1.f}));
        Sky->SetIntensity(FMath::Lerp(1.651f,1.338f,A));
    }
    if(Sun)
    {
        Sun->SetIntensity(FMath::Lerp(3.461f,.683f,A));
        Sun->SetLightColor(Colour({1.f,.835f,.634f},{.587f,.653f,.987f}));
    }
    if(Haze)
    {
        Haze->SetFogDensity(FMath::Lerp(.152f,.227f,A));
        Haze->SetFogInscatteringColor(Colour({.421f,.562f,.605f},{.256f,.284f,.434f}));
        Haze->SetDirectionalInscatteringColor(Colour({.133f,.173f,.191f},{.136f,.157f,.238f}));
        Haze->SetVolumetricFogAlbedo(Colour(FLinearColor::FromSRGBColor(FColor(166,184,193)),
                                           FLinearColor::FromSRGBColor(FColor(174,173,204))).ToFColorSRGB());
    }
    if(Lens)
    {
        auto& S=Lens->Settings;
        S.ColorOffset=FMath::Lerp(FVector4(.00211,.00368,.00431,0.),FVector4(.00952,.0107,.01641,0.),double(A));
        S.BloomIntensity=FMath::Lerp(.397f,.592f,A);
        S.AutoExposureBias=FMath::Lerp(-.747f,-.216f,A);
        S.bOverride_ColorGain=true;
        S.ColorGain=FMath::Lerp(FVector4(1.,1.,1.,1.),FVector4(.976,.964,1.052,1.),double(A));
    }
    // Once the hour has settled, the actor goes dormant including all the local lights.
    for(int32 I=0;I<Lanterns.Num();++I)
        if(IsValid(Lanterns[I])) Lanterns[I]->SetIntensity(Strength[I]*(1.f+.172f*A));
}
