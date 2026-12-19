#pragma once
#include "CoreMinimal.h"
#include "RiverLenses.h"

class ARiverRunner;
class ARiverTraffic;
class UStaticMeshComponent;
class UAudioComponent;
struct FCanalBoat;
struct FMinimalViewInfo;

// The first occupied berth in the southbound lane. Its normal through service
// includes one long pause under the north rail. The other boats never pause.
struct FRiverGrain : FRiverLenses
{
    ARiverTraffic* Lane=nullptr;
    TArray<float> Curve;
    int32 Frames=0;
    double Loop=0.,First=0.,Start=0.,End=0.,Angle=0.;
    FVector Hinge=FVector::ZeroVector,Iron=FVector::ZeroVector;
    FVector2D Reserved[2];
    UStaticMeshComponent* Staff=nullptr;
    UStaticMeshComponent* Shaft=nullptr;
    UStaticMeshComponent* Cloth=nullptr;
    UStaticMeshComponent* Badge=nullptr;
    UStaticMeshComponent* Wheel=nullptr;
    TArray<UStaticMeshComponent*> Leaves,Yards,Lines;
    double StaveSpan=424.4,Seam=0.,CapSlip=0.,LastTruss=-1.;
    int32 RigSamples=0,Hands[2]{},LockedPegs=0,LinesPlayed=0;
    double Grip[2]{},PegGap=0.,Spread=0.;
    TWeakObjectPtr<UAudioComponent> Score[3];
    int32 Stems=0,DirectedReads=0;
    void Contacts(const ARiverRunner& P);
    int32 Speaker() const;
    float ArmPhase() const;
    float SpentWater() const;
    int32 Lamps=0;
    int32 WakeRest=0,Residual=0,FastWash=0;
    static bool StudyRig();
    double Turns() const{return 2.5*Truss+2.*Fold;}
    void Pleat();
    float Fold=0.f,Truss=0.f,High=0.f,Pace=0.f;
    double Phase=0.;
    FVector Butt=FVector::ZeroVector,Tip=FVector::ZeroVector;
    bool bReady=false,bGuided=false,bBlocks=false;
    int32 Tours=0,Arrived=0,Left=0,Braced=0,Stops=0,Clear=0,Down=0,Reopened=0;
    double Contact=0.,Still=0.,PoleLength=0.,Slip=0.;
    static FRiverGrain* Find(const ARiverRunner& P);
    void Init(ARiverTraffic& Owner,FCanalBoat& B);
    bool Place(const ARiverRunner& P) const;
    bool Use(ARiverRunner& P);
    void Release(ARiverRunner& P);
    void View(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Pose(FCanalBoat& B,double Time);
    float Delay(bool bGoingBack) const;
    void Measure(const FCanalBoat& B);
};
