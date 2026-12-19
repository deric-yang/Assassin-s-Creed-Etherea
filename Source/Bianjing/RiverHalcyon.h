#pragma once
#include "CoreMinimal.h"
#include "RiverLenses.h"

class ARiverRunner;
class ARiverTraffic;
class UStaticMeshComponent;
class USkeletalMeshComponent;
class UAudioComponent;
class UMaterialInstanceDynamic;
struct FResident;
struct FMinimalViewInfo;

// Two Kingfishers. Keep both banks, the trapezes and the live cast on a single
// local clock. Taking a seat never reschedules the ferries or the trading lane.
struct FRiverHalcyon : FRiverLenses
{
    struct FBoat
    {
        FVector Keel=FVector::ZeroVector, Body=FVector::ZeroVector, Grip=FVector::ZeroVector;
        UStaticMeshComponent* Hull=nullptr;
        UStaticMeshComponent* Bar=nullptr;
        UStaticMeshComponent* StandIn=nullptr;
        UStaticMeshComponent* Wire[2]={};
        UStaticMeshComponent* Spray=nullptr;
        UStaticMeshComponent* Wing[2]={};
        UStaticMeshComponent* Wake=nullptr;
        UMaterialInstanceDynamic* Crown=nullptr;
        UMaterialInstanceDynamic* Ripple=nullptr;
        FQuat Turn=FQuat::Identity;
        double Trail=0.;
        float Swing=0.f,Flight=0.f,Entry=0.f,Angle=0.f;
    };
    ARiverTraffic* Lane=nullptr;
    FBoat Boats[2];
    TArray<float> Curve;
    int32 Frames=0,Hz=0;
    double Clock=0.,Duration=0.;
    bool bReady=false,bGuided=false,bBlocks=false;
    int32 Tours=0,Done=0,Left=0,Roamed=0,Bank=0;
    int32 Air[2]={},Broke[2]={},Swim[2]={},Caught[2]={};
    TWeakObjectPtr<UAudioComponent> Score[4];
    int32 Lines=0,Lamps=0,Stems=0,Tools=0,Strokes=0,Reeds=0;
    int32 Grips[2]={},Foam[2]={},Kicks[2]={};
    double Gap[2]={},Reed=0.,Tip=0.;
    float FloatVolume=0.f,Hour=0.f;
    bool bPlaying=false;
    double WireError=0.,BarError=0.,Apex[2]={};
    static FRiverHalcyon* Find(const ARiverRunner& P);
    void Init(ARiverTraffic& Owner);
    bool Place(const ARiverRunner& P) const;
    bool Use(ARiverRunner& P);
    void Release(ARiverRunner& P,bool bRoam=false);
    void Step(float Dt);
    void View(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Pose();
    void Proxy(int32 I);
    void Body(int32 I,const float* A);
    bool Decorate(int32 I);
    void Mount(FResident& N);
    void Station(FResident& N) const;
    void Move(FResident& N,float Dt) const;
    void Measure(const ARiverRunner& P);
    void Mix(ARiverRunner& P,float Dt);
    void Silence(float Tail);
};
