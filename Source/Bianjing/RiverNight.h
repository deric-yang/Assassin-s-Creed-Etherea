#pragma once
#include "CoreMinimal.h"
class ARiverEaves;
struct FVisitor;

namespace River::Night
{
    void Gather(ARiverEaves& H);
    bool Dress(ARiverEaves& H,FVisitor& N);
    void Leave(ARiverEaves& H,FVisitor& N,float Dt);
    bool Counter(ARiverEaves& H,int32 Choice=INDEX_NONE);
}
