#pragma once

#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GameFramework/Actor.h"
#include "RiverCopse.generated.h"

// One static draw group for repeated scenery with the same mesh, materials,
// visibility and shadow policy. Stems and boulders use a separate invisible
// group of simple collision volumes. No ticking or startup reconstruction.
UCLASS()
class ARiverCopse final : public AActor
{
    GENERATED_BODY()
public:
    ARiverCopse()
    {
        auto* Plants=CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Plants"));
        SetRootComponent(Plants);
        Plants->SetMobility(EComponentMobility::Static);
        Plants->SetCanEverAffectNavigation(false);
        Plants->SetGenerateOverlapEvents(false);
        PrimaryActorTick.bCanEverTick=false;
    }
};
