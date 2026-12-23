#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverVotive.generated.h"

class ARiverRunner;
class URiverMotion;
class UProceduralMeshComponent;
struct FMinimalViewInfo;

// One suspended bell and one persistent cloth token at each river lookout.
UCLASS()
class ARiverVotive final: public AActor
{
    GENERATED_BODY()
public:
    ARiverVotive();
    void Prepare(ARiverRunner* OwnerRunner);
    bool Tie();
    FString Prompt() const;
    void Release();
    void Play(float Dt);
    void Hands(URiverMotion& Motion,float Dt);
    void Lens(FMinimalViewInfo& Out) const;
    virtual void Tick(float Dt) override;
    bool Has(int32 I) const;
    float Grip=0.f;
    int32 Tied=0,Voices=0,Seen=0,GripSamples=0;
    double MaxGap=0.,MotionSpan=0.,Extension=0.;
private:
    friend class ARiverProbe;
    void Lanterns(float Dt);
    struct FSpindle
    {
        double Angle=0.,Speed=0.,Lit=0.;
        float Glow=-1.f;
    };
    FSpindle Arbors[20];
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> Shafts;
    UPROPERTY(Transient) TObjectPtr<ARiverRunner> Player;
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> Bells;
    UPROPERTY(Transient) TArray<TObjectPtr<UProceduralMeshComponent>> Ties;
    struct FStreamer
    {
        bool bMade=false,bLive=false;
        FVector Node[2][18]{},Prior[2][18]{};
        double Angle=.0,Speed=.0,Time=.0,Strike=-60.;
    };
    FStreamer Stream[4];
    int32 Court=INDEX_NONE;
    double Age=0.,Begin=0.;
    bool bSecond=false,bRung=false;
    FRotator StartFacing;
    FVector EntryEye=FVector::ZeroVector;
    FVector Grasp(int32 I,double T)const;
    int32 Near() const;
    void Attach(int32 I,FVector A,FVector B,float Dt,bool Held);
    void Chime(int32 I,float Volume);
};
