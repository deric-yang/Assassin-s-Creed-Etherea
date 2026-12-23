#pragma once
#include "CoreMinimal.h"
#include "RiverSound.generated.h"

class ARiverRunner;
class USoundBase;
class USoundAttenuation;
class UAudioComponent;

UCLASS()
class URiverSound final : public UObject
{
    GENERATED_BODY()
public:
    void Open(ARiverRunner* Player);
    void Mix(float Dt);
    USoundAttenuation* FestivalRange() const {return Playhouse.Get();}
    void Cue(FName Sound);
    void Footfall(const FVector& At,float Speed,bool bLanding);
    void Sweep(const FVector& At,float Power);
    void LowerRamp(const FVector& At);
    void Theatre(FName Key,const FVector& At,float Gain);
    int32 Drums=0,Kicks=0,Reprises=0,Flashes=0,CrowdBursts=0,Net=0;
    void DrawWater(const FVector& At,bool bOpening);
    void MillMix(const FVector& Here,float Duck);
    int32 WheelStrokes=0,StrokeRepeats=0,GateSounds=0;
    float MaxStream=0.f;
    int32 Oars=0,Ramps=0,OarRepeats=0;
    int32 Steps=0, Repeats=0, Boards=0, Events=0;
    int32 RoofSteps=0,BridgeSteps=0,CableSteps=0;
    int32 ClaySteps=0,ShoreSteps=0,StoneSteps=0;
    int32 Playing() const;
    int32 CoveredTicks=0, OpenTicks=0, EdgeTicks=0;
    bool HasRainMap() const { return Heights.Num()==1024*1024; }
    UPROPERTY() TMap<FName,TObjectPtr<USoundBase>> Samples;
private:
    UPROPERTY() TObjectPtr<ARiverRunner> P;
    UPROPERTY() TMap<FName,TObjectPtr<UAudioComponent>> Beds;
    FVector Previous=FVector::ZeroVector;
    FRandomStream Rng{203211};
    FName Last,PreviousTake;
    TMap<FName,FName> Recent,Earlier;
    FRandomStream Show{78192};
    UPROPERTY() TObjectPtr<class USoundAttenuation> Playhouse;
    UPROPERTY() TObjectPtr<class USoundAttenuation> NearWater;
    UPROPERTY() TObjectPtr<UAudioComponent> WhiteWater;
    int32 LastHub=-1,OlderHub=-1;
    int32 PreviousStroke=-1;
    int32 Blade=-1,OldBlade=-1;
    float Span=0,Pace=0,Fade=0,Arrival=0;
    // Uppermost rain-catching surface over each 25 cm square.
    TArray<uint8> Heights,HighRain;
    float Enclosure=0.f;
    bool bFalling=false;
    // These components have their own clock and never count as rain, footsteps
    // or one-shot events. A return trip resumes where the previous fade ended.
    struct FStrain
    {
        float Gain=0.f, Origin=0.f, Duration=0.f, Cursor=0.f, Silent=0.f;
        int32 Starts=0;
    };
    friend class ARiverProbe;
    static int32 District(const FVector& Metres);
    void OpenScore();
    void PlayDistrict(const FVector& Metres,float Elapsed);
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Band;
    TArray<FStrain> Scores;
    int32 Refrain=INDEX_NONE, Approaching=INDEX_NONE, Changes=0;
    float Dwell=0.f, Passage=0.f, Enter=0.f, Ceiling=1.f;
    bool bListen=false;
};
