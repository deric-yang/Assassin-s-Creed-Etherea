#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "RiverCurrent.generated.h"

class ARiverRunner;
class ARiverTraffic;
class UMaterialInstanceDynamic;
class UTexture2D;
class UProceduralMeshComponent;

// All lengths are centimetres. The free surface near the observer is a
// persistent world-aligned field. Away from shore the spectral swells
// rendered by the material are independent of this local perturbation.
UCLASS()
class URiverCurrent final : public UActorComponent
{
    GENERATED_BODY()
public:
    URiverCurrent();
    void Bind(UMaterialInstanceDynamic* Sheet);
    void Disturb(const FVector& At,float Energy,FVector Direction=FVector::ZeroVector,bool bPlunge=false);
    float HeightAt(FVector Where) const;
    virtual void TickComponent(float DeltaTime,ELevelTick TickType,FActorComponentTickFunction* ThisTickFunction) override;
    int32 Cells=0,Surfaces=0,Bursts=0,Generated=0,Rebounds=0,Uploads=0,Steps=0,Reframes=0,BoatPairs=0,Swimmer=0;
    float Crest=0.f,PeakRoll=0.f,PeakFoam=0.f,HighestDrop=0.f;
    int32 Saturated=0;
private:
    UPROPERTY(Transient) TObjectPtr<UTexture2D> Atlas;
    UPROPERTY(Transient) TObjectPtr<UTexture2D> Wicks;
    float GlowAge=1.f;
    int32 GlowTests=0;
    void FloatLight(float Dt);
    UPROPERTY(Transient) TArray<TObjectPtr<UMaterialInstanceDynamic>> Bound;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Spray;
    UPROPERTY(Transient) TObjectPtr<ARiverRunner> Rider;
    UPROPERTY(Transient) TObjectPtr<ARiverTraffic> Boats;
    static constexpr int32 NX=240,NY=320,CellCount=NX*NY;
    static constexpr int32 Pitch=12;
    static constexpr double Quantum=1./60.;
    struct FDisturbance
    {
        FVector Location,Velocity;
        float Power;
        bool bEntry;
    };
    struct FBead
    {
        FVector At,Velocity;
        float Size,Life,Spin;
    };
    TArray<FDisturbance> Q;
    TArray<FBead> Beads;
    TArray<float> Prev,Now,Air,Next,AirNext,Leak;
    TArray<uint8> Wet;
    FIntPoint Centre{0,0};
    FRandomStream Jitter{4601823};
    double Time=0.,Remaining=0.,UploadAge=0.;
    bool bReady=false,bActive=false,bShifted=false,bVessels=false;
    void Open();
    void Track(FVector Position);
    void Push(FVector At,float Radius,float HeightSpeed,float Amount);
    void Launch(const FDisturbance& Event);
    void Afloat(float Dt);
    void Hulls(FVector At);
    void Integrate();
    void Publish();
    void SetFrame();
    void CrestSheet(const FDisturbance& Event);
    struct FSplash
    {
        FVector Origin,Carry;
        float Age,Angle,Size;
        bool bEntry;
    };
    TArray<FSplash> Sheets;
};
