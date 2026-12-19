#pragma once
#include "CoreMinimal.h"
#include "RiverShoal.h"

class ARiverFair;
class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
struct FResident;
struct FMinimalViewInfo;

// One lotus leaf. The left hand supports it. The right index and thumb
// pick off a morsel, release on the forward stroke and return to the waist.
struct FRiverPool
{
    bool Open(ARiverFair& Show);
    bool Spot(const ARiverRunner& P) const;
    void Enter(ARiverRunner& P);
    void Press(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    FString Hint(const ARiverRunner& P) const;
    void Advance(ARiverRunner& P,float Dt);
    void Update(ARiverRunner& P,float Dt);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    bool Interested(const FResident& N) const;
    ARiverFair* Fair=nullptr;
    FRiverShoal Carp;
    UStaticMeshComponent *Leaf=nullptr,*Grain=nullptr,*Morsel=nullptr;
    FVector Pad,Tray,Where,Dest,Prior;
    int32 Casts=0,Pickups=0,Portions=0,Fed=0,Offered=0,Mouths=0;
    double Lift=0.,Reach=0.,Release=0.,Take=0.,Now=-7.,Since=-7.,Next=0.;
    double Clock=0.,Fold=0.,Rhythm=0.,Side=0.,CloseTime=0.;
    float Curl=0.;
    bool bOut=false,bPicked=false,bSent=false,bQueued=false,bComplete=false;
    static const FVector Step;
private:
    UStaticMeshComponent* Peg(const TCHAR* Asset,const TCHAR* Bone,FVector Offset);
    void Unwrap(ARiverRunner& P);
};
