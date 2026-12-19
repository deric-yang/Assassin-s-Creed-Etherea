#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "RiverBridle.generated.h"

// The leather follows the evaluated palms and cheek bones, including the
// wrist limits. Never rotate a wrist to satisfy a decorative piece of tack.
UCLASS()
class URiverBridle final : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    explicit URiverBridle(const FObjectInitializer& Init);
    virtual void TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn) override;
    FVector Ends[2]{};
    FVector Axes[2]{};
    int32 Index=INDEX_NONE;
    int32 Updates=0;
};
