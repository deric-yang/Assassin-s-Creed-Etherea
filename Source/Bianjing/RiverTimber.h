#pragma once
#include "GameFramework/Actor.h"

namespace River
{
    // The roof screens are plain collision boxes under the bundles of
    // boards in trusses.covers(). They retain these local dimensions
    // after cooking, when the editor labels are no longer available.
    inline bool IsTimberScreen(const AActor* A)
    {
        return A && A->GetActorScale3D().Equals(FVector(.968,1.549,1.292),.0005);
    }
}
