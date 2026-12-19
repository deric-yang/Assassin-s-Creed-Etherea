#pragma once
#include "CoreMinimal.h"

// Game thread supplies the target in component space. The proxy owns a
// plain copy for evaluation and never follows a pointer to a scene actor.
struct FRiverContact
{
    FVector Target=FVector::ZeroVector;
    FVector Hinge=FVector::ZeroVector;
    FVector Pad=FVector::ZeroVector;
    FQuat Attitude=FQuat::Identity;
    float Weight=0.f;
    bool bAim=false,bArc=false;

    void Lead(FVector Location,FVector Plane,FQuat Rotation,float Strength,bool bViaArc=false,FVector Contact=FVector::ZeroVector)
    {
        Target=Location;Hinge=Plane;Attitude=Rotation;Pad=Contact;
        Weight=Strength;bAim=true;bArc=bViaArc;
    }
    void Grip(FVector Location,FVector Offset,float Strength)
    {
        Target=Location;Pad=Offset;
        Weight=Strength;bAim=false;bArc=false;
    }
};
