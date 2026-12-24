#pragma once
#include "CoreMinimal.h"
#include "RiverRevels.generated.h"

class ARiverCrowd;
class ARiverRunner;
class URiverSound;
class UProceduralMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
struct FResident;

struct FShedAct
{
    FName Pose;
    int32 Resident=-1;
    int32 Length=0;
    int32 Width=0;
    TArray<FTransform> Keys;
    TArray<FVector> Walk;
    TArray<UStaticMeshComponent*> Props;
    TArray<int32> Beats;
    FTransform Origin=FTransform::Identity;
    FTransform Sample(int32 Part,float Frame) const;
    FVector Position(float Frame) const;
};
struct FTrailingLamp
{
    FVector Last=FVector::ZeroVector;
    FVector Speed=FVector::ZeroVector;
    FVector Offset=FVector(0,0,-48);
    UStaticMeshComponent* Body=nullptr;
};
struct FStageRibbon
{
    UProceduralMeshComponent* Mesh=nullptr;
    int32 Side=1;
    TArray<FVector> Edges,Normals;
    TArray<FVector2D> UV;
    TArray<FVector> Curve;
    TArray<FLinearColor> Tint;
    void Make(ARiverCrowd* Owner,int32 InSide);
    void Weave(const FShedAct& Cue,float Frame);
};

UCLASS()
class URiverRevels final : public UObject
{
    GENERATED_BODY()
public:
    void Open(ARiverCrowd& Manager);
    void Update(ARiverRunner& P,const FVector& View,float Dt);
    void Perform(FResident& N,float Dt);
    bool Applause(const FResident& N) const;
    bool Ready() const {return Acts.Num()==5 && bComplete;}
    float Time=0,Study=-1.f;
    bool bVisible=false,bComplete=false;
    int32 ShowFrames=0, DrumHits=0, CablePasses=0, Flares=0, FullTurns=0, Changes=0;
    float HighWater=0.f;
    FVector Position=FVector::ZeroVector;
    FTransform Breath=FTransform::Identity;
    TMap<int32,FShedAct> Acts;
    FResident* Get(int32 Serial) const;
#if !UE_BUILD_SHIPPING
    UProceduralMeshComponent* RibbonMesh(int32 Part) const
    {
        // The gold handle is the second prop. It owns the first mesh.
        return Part==0?Ribbon[1].Mesh:(Part==1?Ribbon[0].Mesh:nullptr);
    }
#endif
    FTransform Anchor(const FShedAct& Act) const;
    FVector Prop(int32 Serial,int32 Index) const;
    UPROPERTY() TObjectPtr<ARiverCrowd> Crowd;
    float Frame(int32 Serial) const;
    void SetTime(float NewTime);
private:
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Things;
    UStaticMeshComponent* Item(const FString& Asset);
    TArray<UStaticMeshComponent*> Wire;
    FTrailingLamp Glow[2];
    FStageRibbon Ribbon[2];
    int32 BeatIndex=0;
    float Previous=-.001f;
    bool bSet=false;
    void MoveCable(float Dt,bool Cut);
    void Music(ARiverRunner& P);
    bool Cross(float Marker) const;
    void Fire(float Dt);
    void Kindle();
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Volume;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Ember;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Sparks;
    UPROPERTY() TObjectPtr<UPointLightComponent> Core;
    UPROPERTY() TObjectPtr<UPointLightComponent> Bounce;
    TArray<FVector> SparkPos,SparkNorm;
    TArray<FVector2D> SparkUV;
    TArray<FLinearColor> SparkTint;
    FVector Eye=FVector::ZeroVector;
    void LooseSparks(float Age,float Size,float Seed);
};
