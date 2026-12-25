#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "RiverOutrider.generated.h"

class ARiverRunner;
class ARiverWard;
class ARiverTraffic;
class URiverMotion;
class UBoxComponent;
class USkeletalMeshComponent;
struct FMarketCart;

// One rider on the inside of the wall. The route advances before locomotion.
// Stirrup straps and reins run after both the horse and rider have evaluated.
UCLASS()
class URiverOutrider final : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    explicit URiverOutrider(const FObjectInitializer& Init);
    bool Muster(ARiverWard& Watch);
    void Advance(ARiverWard& Watch,ARiverRunner& P,float Dt);
    FVector2D Avoidance(FVector2D Next,FVector2D Before,double Z)const;
    bool HasPassage(const FMarketCart& Coach)const;
    virtual void TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn) override;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Clerk;
private:
    friend class ARiverProbe;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Horse;
    UPROPERTY(Transient) TObjectPtr<UBoxComponent> Body;
    UPROPERTY(Transient) TObjectPtr<URiverMotion> Pose;
    FVector Station=FVector::ZeroVector,Direction=FVector::YAxisVector;
    double Speed=0.,DistanceOnRoad=0.,Travel=0.,AtPost=0.,Since=0.,NextBeat=25.,NextCall=0.;
    double Reading=0.,Greeting=0.,Held=0.,Contested=0.,Pace=0.,RoadWait=0.;
    int32 Leg=0,Arrivals=0,Commands=0,Checks=0,Hooves=0,Calls[2]={0,0},LastCue=-1;
    bool bStopped=false,bMet=false,bCalmed=false,bCrossing=false,bSet=false;
    FRandomStream Change{7333};
    void Place();
    FVector Point(double Arc)const;
    void Signal(ARiverWard& Watch,int32 Type);
    void BuildLane();
    bool Carriages(const ARiverTraffic& Traffic)const;
    TArray<FVector> Track;
    TArray<double> Length;
    double Goal[2]{};
    int32 Samples=0;
    FVector Palm=FVector::ZeroVector,Toe[2]{};
    FTransform RestHead;
    double ReinGap=0.,StirrupGap=0.;
};
