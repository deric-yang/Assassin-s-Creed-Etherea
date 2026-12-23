#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
class URiverMotion;
class UStaticMeshComponent;

// The rotating shelves are ephemeral. Only a verified impression or an
// edition of the booklet can enter the durable register in FRiverJournal.
struct FRiverPrimer
{
    static FVector Pivot();
    static FVector Frame();
    static const TCHAR* Note(int32 Edition);
    void Open(ARiverEaves& Hall);
    void Page(ARiverEaves& Hall) const;
    bool Choose(ARiverEaves& Hall,int32 Which);
    void Tick(ARiverEaves& Hall,float Dt);
    void Camera(const ARiverEaves& Hall,FVector& From,FVector& To,float& Fov) const;
    void Touch(const ARiverEaves& Hall,URiverMotion& Motion,float Reach) const;
    bool Ready() const;
    int32 Leaf=0,Printed=0;
    int32 Direction=0;
    double Yaw=0.,Elapsed=2.;
    float Study=0.f;
    bool bComparing=false;
    FVector Grip() const;
    UStaticMeshComponent *Rotor=nullptr,*Sample=nullptr;
    UStaticMeshComponent *Edition[3]={},*Label[3]={};
private:
    uint64 SampledFrame=MAX_uint64;
    double Origin=0.;
    void Publish(int32 EditionId);
};
