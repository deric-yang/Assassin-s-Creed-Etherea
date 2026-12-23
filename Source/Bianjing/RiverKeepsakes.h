#pragma once
#include "CoreMinimal.h"

// The front of each box faces the kneeling visitor (local -X). The
// lateral dimension is larger than the depth and the hinges lie at +X.
namespace River { struct FHandwork; }
class AActor;
class USceneComponent;
namespace RiverFind
{
    struct FTrunk
    {
        const TCHAR *Key,*Title,*Message;
        TCHAR Mark;
        uint32 Wood,Enamel,Strap,Silk;
    };
    const FTrunk& Trunk(const FString& Key);
    void Lacquer(River::FHandwork& Base,River::FHandwork& Lid,const FTrunk& Box);
    void SwordCase(River::FHandwork& Base,River::FHandwork& Lid,const FTrunk& Box);
    void RainCape(River::FHandwork& Piece);
    void ReadingLight(AActor* H,USceneComponent* Parent,const FString& Key);
    void Place(River::FHandwork& Base,const FString& Key);
}
