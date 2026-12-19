#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "RiverTrain.generated.h"

// A belt with three separate pleated panels and two light silk ends. The
// contact points below are measured against the animated legs, in cm.
UCLASS()
class URiverTrain final : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    explicit URiverTrain(const FObjectInitializer& Init);
    void BeginSeams();
#if !UE_BUILD_SHIPPING
    // Same final vertices submitted to the procedural mesh this frame.
    TConstArrayView<FVector> RenderedSeams() const {return Vertices;}
#endif
    virtual void TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn) override;
    int32 Steps=0,Rebases=0;
    double MaxStrain=0.,MaxReach=0.;
private:
    struct FKnot {FVector Here=FVector::ZeroVector,Before=FVector::ZeroVector;};
    struct FBody
    {
        FTransform Belt;
        FVector Thigh[2],Knee[2],Ankle[2];
        void Read(const class USkeletalMeshComponent* Mesh);
        void Mix(const FBody& A,const FBody& B,double T);
        FVector Outside(FVector V,double T,double Depth) const;
    };
    static constexpr int32 Pieces=5, Length=12, Width=11;
    static constexpr int32 Rows=Length+1, Columns=Width+1;
    static constexpr int32 N=Rows*Columns;
    FKnot Knot[Pieces][Rows];
    FBody Prior;
    TArray<FVector> Vertices,Normals;
    TArray<FVector2D> Tex;
    TArray<FLinearColor> Color;
    TArray<FProcMeshTangent> Tangents;
    TArray<int32> Tri;
    bool bPlaced=false,bDrawn=false;
    double Time=0.,LastStep=0.,Tuck=0.,Water=0.;
    void Advance(int32 Index,const FBody& Body,double Dt,bool bRebase);
    void Pleats(int32 Index,const FBody& Body);
};
