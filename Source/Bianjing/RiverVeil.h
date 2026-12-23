#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "RiverVeil.generated.h"

// The mask and bracer use the final head and forearm poses. The mask's
// stitched top stays with the cheekbones. Its free end lags motion.
UCLASS()
class URiverVeil final : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    URiverVeil(const FObjectInitializer& Init);
    void Cut();
    void Gesture(class URiverMotion& Motion) const;
    void Flick();
    void Sheathe();
    void Lower(){Lift=Present=0.;}
    void Paint(int32 Style);
    UProceduralMeshComponent* Bracer() const{return Rails.Get();}
    UProceduralMeshComponent* Fleck() const{return Edge.Get();}
    virtual void TickComponent(float Dt,ELevelTick Ty,FActorComponentTickFunction* Fn) override;
    int32 Changes=0,StyleId=0,Sounds=0,Steps=0;
    double Travel=0.,Flutter=0.,Strain=0.;
    bool bOut=false;
    float Clearance() const;
    FVector Nose() const;
    FVector Point() const;
    // The fixed muzzle is the root of the exposed section for cloth contact.
    FVector Hilt() const;
    FVector BladeHeel() const;
private:
    struct FThread {int A,B;double Rest,Hold;};
    struct FPin {FVector Rest,Now,Prev;double Free;};
    TArray<FPin> Cloth;
    TArray<FThread> Threads;
    TArray<FVector> V,N;
    TArray<FVector2D> Grain;
    TArray<FProcMeshTangent> Tangents;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Rails;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Edge;
    FTransform Prior=FTransform::Identity;
    double Phase=0.,LastStep=1./120.,Switched=-9.,Start=0.;
    double Windup=0.,Lift=0.,Present=0.;
    bool bSet=false,bShowing=false,bPending=false;
    void Simulate(const FTransform& Face,double H,bool Reset,double Wet);
    void Worn(class USkeletalMeshComponent* Body,double Dt);
    FTransform HeadInv,ArmInv;
};
