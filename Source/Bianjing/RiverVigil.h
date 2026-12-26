#pragma once
#include "CoreMinimal.h"

class ARiverEaves;

// The seven families keep a paper letter on the rail beside their flower.
// The current page is transient. The existing journal determines which letters change.
struct FRiverVigil
{
    void Begin(ARiverEaves& Hall);
    bool Choose(ARiverEaves& Hall,int32 Key);
    void Camera(double Now,FVector& From,FVector& To,float& Fov) const;
    static int32 Count(const ARiverEaves& Hall);
    int32 Sheet=INDEX_NONE;
    bool bOpen=false;
private:
    struct FView
    {
        FVector Eye,Focus;
        float Lens;
    };
    FView Last{},Next{};
    int32 Keys[3]={};
    double Start=0.,Duration=1.;
    void Read(ARiverEaves& Hall);
};
