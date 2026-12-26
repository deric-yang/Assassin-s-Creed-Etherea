#pragma once
#include "CoreMinimal.h"

class URiverMotion;
class ARiverEaves;
class ARiverRunner;
struct FVisitor;

namespace River::Gaits
{
    // Keep carry props, inverse kinematics and foot slope correction on
    // their normal logical channels. Only swap the clip and distance.
    void Arrivals(ARiverEaves& Street);
    bool Small(FName Gait);
    FString Costume(const FVisitor& N);
    void Pass(FVisitor& N,const ARiverRunner& Player,double T,float Dt,FVector& At,FRotator& Look,FName& Pose,float& Rate);
    void Select(URiverMotion& M,const FString& Kind,FName Take="Lane",bool Bundle=false);
}
