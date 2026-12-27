#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverTutor.h"
#include "RiverChimes.h"
#include "RiverHarvest.h"
#include "RiverSpring.h"
#include "RiverVerse.h"
#include "RiverPrimer.h"
#include "RiverListening.h"
#include "RiverVigil.h"
#include "RiverJournal.h"
#include "RiverRecital.h"
#include "RiverFengle.h"
#include "RiverMien.h"
#include "RiverEaves.generated.h"

class ARiverRunner;
class USceneCaptureComponent2D;
class UTextureRenderTarget2D;
class UProceduralMeshComponent;
class UStaticMeshComponent;
class USkeletalMeshComponent;
class URiverMotion;
class UPointLightComponent;
struct FMinimalViewInfo;
namespace RiverFind { struct FHandling; }

enum class ERiverVisit : uint8
{
    None, Mirror, Tutor, Divination, Incense, Lot, Prayer, Secret, Bell,
    Overlook, Scribe, August, Prodigal, Talk, Scriptorium, Bowl, Wander, Ink,
    Crane, Harp, Medic, Seal, Spinner, Spice, Valley, Kiln, Music, Lantern,
    Irrigate, Fishery, Towpath, Outing, Rumour, Parcel, Peddler, Quill, Trace, Cabinet, Imprint, Wells, Glasslight, Vigil
};

struct FMeeting
{
    ERiverVisit Work=ERiverVisit::None;
    FString Tag,Speaker,Call,Story;
    FVector Mark=FVector::ZeroVector;
    double Face=0.;
    int32 Person=INDEX_NONE;
    double Reach=154.;
    bool Portrait()const
    {
        using V=ERiverVisit;
        return Work==V::Rumour || Work==V::Peddler || Work==V::Talk ||
            Work==V::Scribe || Work==V::Prodigal || Work==V::Towpath;
    }
};
struct FVisitor
{
    FString Type,Job,Portrait;
    bool bCrowdOnly=false,bFixedVisage=false;
    FName Witness,Exhibit,Crafted,Mask,Gait,Service;
    double Sidestep=0.;
    int32 Departure=0;
    UStaticMeshComponent* Vessel=nullptr;
    FVector At=FVector::ZeroVector,Path=FVector::ZeroVector;
    double Angle=0.,Phase=0.,Size=1.,Eyes=154.;
    USkeletalMeshComponent* Body=nullptr;
    URiverMotion* Motion=nullptr;
    FExpression Expression;
    UProceduralMeshComponent* Tool=nullptr;
    UProceduralMeshComponent* Leaf=nullptr;
    int32 OpenLeaf=INDEX_NONE;
    double Fold=0.;
    bool Missing=false,Seated=false;
    float Flinch=0.f;
    bool bChamber=false;
    int32 UpperFloor=0;
    FName Workshop;
    bool HasCues() const { return bChamber || (bFixedVisage && !Workshop.IsNone()); }
    FString CueName() const { return bChamber?Job:Workshop.ToString(); }
    TSharedPtr<struct FChamberView> Chamber;
};

UCLASS()
class ARiverEaves final : public AActor
{
    GENERATED_BODY()
public:
    ARiverEaves();
    void Open(ARiverRunner& Hero);
    virtual void Tick(float Dt) override;
    UPROPERTY() TObjectPtr<ARiverRunner> Player;
    FRiverTutor Tutor;
    FRiverJournal Journal;
    FRiverRecital Recital;
    FRiverFengle Fengle;
    UPROPERTY(Transient) TObjectPtr<class UMaterialParameterCollection> Showers;
    UPROPERTY(Transient) TObjectPtr<UTextureRenderTarget2D> Specimen;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInterface> WovenSample;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> AfterSilk;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> FerrySilk;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> GleanSilk;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> GleanView;
    FRiverChimes Chimes;
    FRiverHarvest Harvest;
    FRiverSpring Spring;
    FRiverVerse Verse;
    FRiverPrimer Primer;
    FRiverListening Listening;
    FRiverVigil Vigil;
    TArray<FVisitor> People;
    TArray<FMeeting> Sites;
    int32 Selected=INDEX_NONE;
    int32 Highlight=0,Costume=0,Visits=0,Clicks=0,Incense=0,Portents=0,Secrets=0;
    int32 Aid=0,Inkstone=0,Loaded=0;
    bool bBench=false,bWillow=false,bUpstream=false,bFisheries=false,bGilded=false,bFeast=false;
    TSet<FString> Visited;
    float Chime=0.f,Act=0.f;
    FString Headline,Speech,Aside;
    int32 InkPage=0,Petition=0,Seal=0;
    TArray<FString> Choices;
    ERiverVisit Current()const{return Sites.IsValidIndex(Selected)?Sites[Selected].Work:ERiverVisit::None;}
    const FMeeting* Nearest() const;
    bool Visit();
    FString Prompt() const;
    void Depart();
    void Release();
    void Select(int32 Which);
    void Pick();
    void NewQuestions();
    bool TurnNote(int32 Direction);
    void Step(int32 Delta);
    void ActStep(float Dt);
    void Hands(URiverMotion& Motion,float Dt);
    void FrameApproach(FMinimalViewInfo& Out,float Dt);
    void Lens(FMinimalViewInfo& Out)const;
    float Blend()const;
    void Alarm();
    int32 Focal=INDEX_NONE,Reflections=0;

    UPROPERTY() TObjectPtr<USceneCaptureComponent2D> Eye;
    UPROPERTY() TObjectPtr<UTextureRenderTarget2D> Glass;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Silver;
    UPROPERTY() TObjectPtr<UPointLightComponent> Fill;
    UPROPERTY() TObjectPtr<UPointLightComponent> Window;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Sticks;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Crane;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> ThirdPetal;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Uncovered;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> LacquerLid;
    int32 LockNotes=0;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> LedgerInk;
    float TableApproach=0.f,IncenseSide=0.f,TraceAt=0.f;
    int32 InspectDetail=0;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Smoke;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Wheel;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Glider;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> NewTie;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Augury;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> InkPad;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Cup;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Sash;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Striker;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Hang;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Strip;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Frame;
    bool bChiming=false,bLoud=false,bRed=false;
    float TieAt=-12.f,Coil=0.f,Unseal=-8.f;
    float WheelMotion=0.f,AirTime=-1.f;
    double Spin=0.;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Images;
    UPROPERTY() TMap<FString,TObjectPtr<USkeletalMesh>> Wardrobe;
private:
    friend struct FRiverJournal;
    friend struct RiverFind::FHandling;
    friend struct FRiverRecital;
    friend struct FRiverFengle;
    friend struct FRiverChimes;
    friend struct FRiverHarvest;
    friend struct FRiverSpring;
    friend struct FRiverVerse;
    friend struct FRiverPrimer;
    friend struct FRiverListening;
    float Age=0.f,Start=0.f,Growth=0.f,Exit=-1.f,CaptureAt=0.f;
    int32 Lot=INDEX_NONE;
    FRotator Approach=FRotator::ZeroRotator;
    TArray<uint8> PortraitData;
    double ShoulderRest=0.;
    FVector ShoulderEye=FVector::ZeroVector,ShoulderLook=FVector::ZeroVector;
    uint64 ShoulderFrame=0;
    int32 ShoulderSite=INDEX_NONE;
    FVector Entry=FVector::ZeroVector;
    FRandomStream Chance{81471};
    int32 Guest(const FString& Type,const FString& Job,double X,double Y,double Z,double Angle,
        double Scale=1.,FVector Walk=FVector::ZeroVector);
    void Site(ERiverVisit Kind,const FString& Key,const FString& Name,const FString& Verb,
        double X,double Y,double Z,double Angle,const FString& Line=FString(),int32 Who=INDEX_NONE,double Range=154.);
    float LastMotion=0.f;
    TArray<FVector> Braziers;
    TSet<FString> Offered;
    void Populate();
    void Bazaar();
    void Articles();
    void PeopleStep(float Dt);
    void MakeMirror();
    void Reflect();
    void DrawLot(bool Temple,int32 School);
    void Reply();
    void Ritual();
    void CloseLens();
};
