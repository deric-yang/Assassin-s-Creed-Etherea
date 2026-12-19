#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

class ARiverFair;
class ARiverRunner;
class URiverMotion;
class UTexture2D;
class UMaterialInstanceDynamic;
struct FResident;
struct FMinimalViewInfo;

// The brush, ink front, paper and the courier's bone tracks are driven by
// the same time in frames. Stop only at a real hand contact between passes.
struct FRiverPress
{
    static const FVector Step;
    static FString Caption(int32 Which);
    static FString Couple(int32 Which);
    static FString SavePath();
    static int32 ReadKeepsakes();
    bool Open(ARiverFair& Show);
    bool Spot(const ARiverRunner& P) const;
    void Enter(ARiverRunner& P);
    void Press(ARiverRunner& P);
    void Withdraw(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    FString Hint(const ARiverRunner& P) const;
    void Advance(ARiverRunner& P,float Dt);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    bool Perform(FResident& N,float Dt);
    bool Has(int32 Index) const{return Index>=0 && Index<3 && ((1<<Index)&Album)!=0;}
    int32 Count() const{return int32(Has(0))+int32(Has(1))+int32(Has(2));}
    bool Waiting() const;
    ARiverFair* Fair=nullptr;
    UStaticMeshComponent* Brush=nullptr;
    UProceduralMeshComponent* Forme=nullptr;
    UProceduralMeshComponent* Leaf=nullptr;
    UMaterialInstanceDynamic* Carbon=nullptr;
    FVector PaperCorner[2]{};
    FVector BrushFoot=FVector::ZeroVector;
    double Play=0.,Coverage=0.,LookTime=0.,Grip=0.,Pinch=0.;
    bool bNext=false,bPeeling=false,bFiled=false,bStored=false,bChoice=false;
    int32 Design=0,Album=0,Counted=0,Changes=0,Strokes=0,Sounds=0,Picked=0;
    int32 View=0,Finish=0,Stored=0;
private:
    struct FBeat
    {
        FVector Foot;
        double Turn;
        FVector Grip;
    };
    TArray<FBeat> Keys;
    int32 Stops[3]{},Touch[3]{},End[3]{},Set=0,Peel=0;
    int32 Nav=0;
    double AtEnd=0.,WithdrawnAt=0.;
    TArray<float> Onset;
    TArray<FVector> V,Normals;
    TArray<FVector2D> UV;
    TArray<FColor> Ink;
    TArray<FProcMeshTangent> Along;
    void Prepare();
    void Update(bool Force=false);
    void Select(int32 Number);
    void Sound(ARiverRunner& P,FName Key,float Gain);
    void Register();
};
