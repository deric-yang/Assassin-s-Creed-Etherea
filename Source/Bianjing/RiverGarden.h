#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverJoinery.h"
#include "RiverGarden.generated.h"

class ARiverRunner;
class UProceduralMeshComponent;
class UShapeComponent;

UCLASS()
class ARiverGarden final : public AActor
{
    GENERATED_BODY()
public:
    ARiverGarden();
    void SetOut(ARiverRunner& Hero);
    bool NearLow(const FVector& Foot,const FVector& Ahead)const;
    int32 Sweep(const FTransform& A,const FTransform& B,int32 Stroke,double ReachCm=99.1);
    virtual void Tick(float Dt) override;
    int32 Stores=0,LostStores=0;
    int32 Jars=0,Beds=0,Cleared=0,Smashed=0,Pruned=0,Masonry=0,Timber=0,Shed=0;
    void FootMark(bool Landing,float Speed,float Soil,bool Wet);
    int32 MudPrints=0,StoneSpray=0,Clods=0,Rinsed=0,LeftFoot=0,RightFoot=0;
    int32 Loose() const{return Bits.Num();}
    int32 Openings() const;
    void Mist(FVector At,FVector Velocity,double Size,double End,uint32 Tone,double Alpha,double Float=24.);
private:
    UPROPERTY(Transient) TObjectPtr<ARiverRunner> Player;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Mosaic;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Air;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Prints;
    static void DrawCards(UProceduralMeshComponent* Part,const River::FHandwork& Batch);
    struct FTrack
    {
        FVector At,Heading;
        float Side,Life,End,Stain,Phase;
    };
    TArray<FTrack> Tracks;
    int32 Film=0,PreviousFoot=-1;
    float TrackAge=3.f;
    FRandomStream Soles{181147};
    void RainOnTracks(float Dt);
    enum class EWork:uint8 { Jar,Herb,Arsenal };
    struct FTarget
    {
        EWork Kind;
        FVector Base;
        double Width,Height,Size;
        uint32 Tone;
        TWeakObjectPtr<AActor> Model;
        TWeakObjectPtr<UProceduralMeshComponent> Skin;
        TWeakObjectPtr<UShapeComponent> Hull;
        bool Gone=false;
        TWeakObjectPtr<class UStaticMeshComponent> Rack;
    };
    struct FChip
    {
        River::FHandwork Shape;
        FVector At,Velocity,Spin;
        FQuat Turn;
        double Life,Floor,Radius;
        float Feather=0.f;
        int32 Bounce=0;
    };
    struct FPuff
    {
        FVector At,Velocity;
        double Size,Life,End,Alpha,Float,Roll;
        FLinearColor Tone;
    };
    TArray<FTarget> Targets;
    TArray<FChip> Bits;
    TArray<FPuff> Puffs;
    TArray<TWeakObjectPtr<UProceduralMeshComponent>> Scratches;
    int32 LastScuff=0,OldCount=-1;
    float Reverb=0.f,Split=0.f;
    FRandomStream Seed{757};
    void StockRampart();
    void ScatterStore(FTarget& T,FVector At,FVector Kick);
    static bool StoreCut(const FTarget& T,const FVector& From,const FVector& To,FVector& Touch);
    void Jar(FVector Ground,double Scale,int32 Type);
    void Kiln(River::FHandwork& Clay,const FTarget& T,bool Broken,FVector Kick=FVector::ZeroVector);
    void Hit(FTarget& T,FVector At,FVector Kick);
    void Scar(const FHitResult& Touch,FVector Velocity);
    void Loosen(FVector At,FVector Velocity,double Floor,uint32 Tone,bool Wood,bool Foliage,int Count);
    void CastOff(River::FHandwork&& Part,FVector At,FVector Velocity,double Floor,double Span,float Feather);
    void UpdateChips(float Dt);
    void UpdateDust(float Dt);
    void Herb(FVector Ground,double Size,AActor* Existing=nullptr,bool Wet=false);
    void WestLedges();
    void FitMargins(const TArray<AActor*>& Hedges);
    void Plantings(const TArray<AActor*>& Plants);
};
