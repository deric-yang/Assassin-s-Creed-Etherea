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
    float PearlPhase() const;
    USoundAttenuation* FestivalRange() const {return Playhouse.Get();}
    void Cue(FName Sound);
    void Footfall(const FVector& At,float Speed,bool bLanding);
    void Sweep(const FVector& At,float Power);
    void LowerRamp(const FVector& At);
    enum class ETouch : uint8 { Page, Broom, Beads };
    void Contact(ETouch Source,const FVector& At);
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
    UPROPERTY() TObjectPtr<UAudioComponent> PearlWindow;
    bool bHeardPearl=false;
    float PearlBlend=0.f;
    double PearlOrigin=-1.;
    void Bower(const FVector& At,float Dt);
    void OpenScenery();
    void Waterways(const FVector& Here,float Duck);
    UPROPERTY() TObjectPtr<USoundAttenuation> Rapids;
    UPROPERTY() TObjectPtr<USoundAttenuation> CloseWork;
    UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Springs;
    float Flow[4]{};
    float LocalCeiling=1.f;
    int32 Rooms=0;
    struct FSoundBag
    {
        int32 Previous=-1,Second=-1,Count=0,Choices=0,Repeats=0;
        double Until=0.;
    };
    FRandomStream Yard{120187};
    FSoundBag Taps[3];
    FSoundBag Crafts[4];
    FRandomStream CraftRandom{3132721};
    double NextTrade=0.;
    void TradeSounds(const FVector& Q);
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
    float FadeLength=4.86f;
    bool bListen=false,bWheel=false;
#if WITH_EDITOR
    bool bFieldTake=false;
#endif
};
