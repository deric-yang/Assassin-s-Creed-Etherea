#pragma once
#include "CoreMinimal.h"
struct FVisitor;
struct FRiverContact;
namespace River::Reading
{
    void Support(FRiverContact& Hand,const FString& Role,int32 K,FVector Hinge,FQuat Book,double Touch,double Lift);
    void Show(FVisitor& N,int32 Page,double Turn);
}
