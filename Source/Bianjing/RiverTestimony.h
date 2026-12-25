#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
struct FVisitor;
struct FBianTale;

namespace River::Testimony
{
    // The prop belongs to this telling of the tale. On a retelling the
    // player keeps the reward, and the speaker can demonstrate it again.
    FName Exhibit(const FBianTale& Tale,FName Role);
    FName Delivery(const FVisitor& N,const FString& Line,float Time,float Duration,float& Rate);
    bool Business(ARiverEaves& Hall,FVisitor& N,float Emphasis,float Presence,float Reveal);
}
