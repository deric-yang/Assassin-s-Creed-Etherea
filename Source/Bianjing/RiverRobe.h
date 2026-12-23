#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "RiverRobe.generated.h"

// A sewn coat in centimetres. Particles integrate in world space. Only the
// final render vertices are relative to the moving origin at the belt.
UCLASS()
class URiverRobe final : public UProceduralMeshComponent
{
    GENERATED_BODY()
public:
    explicit URiverRobe(const FObjectInitializer& Init);
    void Fit();
    void Tailor(const FString& Style);
    // While trying on a piece, only the cabinet camera sees this follower.
    // Never write trial dyes to the real wearer or persist the selection.
    UPROPERTY(Transient) TObjectPtr<class USkeletalMeshComponent> DressForm;
    bool bDisplayTrain=false;
    int32 Swatch=0;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> LeftShoulder;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> RightShoulder;
    virtual void TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn) override;
    // Transient soil only. Embroidery wear, old stains and repairs live in the material.
    void SoilBoot(int32 Foot,float Drive,bool bWet);
    float Mud[2]={},Skirt[2]={},Moisture=0.f;
    int32 Steps=0,Rebases=0;
    double MaxStrain=0.,MaxReach=0.,Wetness=0.,Trail=0.,WindMotion=0.;
    TConstArrayView<FVector> Surface() const {return Vertices;}
    FVector Hem(int32 Section) const;
private:
    struct FFit
    {
        FTransform Waist,Upper[2];
        FVector Elbow[2];
        FVector Hilt=FVector::ZeroVector,Tip=FVector::ZeroVector;
        double WristGuard=0.;
        FVector Hip[2],Knee[2],Shin[2],Toe[2];
        void Read(const class USkeletalMeshComponent* Mesh);
        void Interpolate(const FFit& A,const FFit& B,double T);
    };
    struct FPleat
    {
        FVector At,Last,Rest,Goal,Out;
        double Free=0.,S=0.,U=0.;
        int32 Piece=0;
    };
    struct FStitch
    {
        int32 A,B;
        double Distance,Stiffness;
    };
    FFit Prior;
    TArray<FPleat> Points;
    TArray<FStitch> Stitches;
    TArray<int32> Offsets,Tri;
    TArray<FVector> Vertices,Normals;
    TArray<FVector2D> Tex;
    TArray<FLinearColor> Colors;
    TArray<FProcMeshTangent> Tangents;
    double Time=0.,LastStep=0.,Tuck=0.,Climbing=0.,Immersion=0.;
    bool bPlaced=false,bDrawn=false;
    void Integrate(const FFit& Pose,double Dt,bool bReset,const struct FRiverHemFloor& SurfaceFloor);
    void Recut();
    void Drape(const FFit& Pose);
};
