#pragma once
#include "CoreMinimal.h"

// All times are relative to the first sample of the spoken line, before the
// extra subtitle hold. Only plain values cross into the animation proxy.
struct FRiverUtterance
{
    int32 Speaker=0;
    float Age=0.f,Envelope=0.f;
    static constexpr int32 First=241,Last=268;
    void Update(int32 Person,float Since,float Remaining,float Delta)
    {
        if(Remaining>0.f && Person>=First && Person<=Last && Since>=0.f && Since<5.f)
        {
            Speaker=Person;
            Age=Since;
            Envelope=FMath::Min(FMath::SmoothStep(0.f,.39f,Age),FMath::SmoothStep(0.f,.415f,Remaining));
        }
        else if(Speaker!=0)
        {
            // An interjection can cut the current sentence short. Leave the
            // last wrist target where it was and soften its contribution.
            Envelope=FMath::Max(0.f,Envelope-FMath::Max(0.f,Delta)*4.15f);
            if(Envelope<=0.f)Speaker=0;
        }
    }
};
