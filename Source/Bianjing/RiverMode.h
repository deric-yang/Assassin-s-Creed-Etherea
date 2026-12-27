#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/HUD.h"
#include "RiverMien.h"
#include "RiverScroll.h"
#include "RiverSkylight.h"
#include "RiverMode.generated.h"

class UCameraComponent;
class ARiverVotive;
class USpringArmComponent;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class ACameraActor;
class ARiverCrowd;
class ARiverSeason;
class ARiverMill;
class ARiverWatch;
class ARiverFair;
class ARiverMountain;
class ARiverLights;
class ARiverPassage;
class UMaterialInstanceDynamic;
class URiverSound;
class URiverMotion;
class URiverTraverse;
class URiverTrain;
class URiverRobe;
class URiverVeil;
class ARiverSteel;
class ARiverWard;
class ARiverGarden;
class ARiverEaves;

UCLASS()
class ARiverController : public APlayerController
{
    GENERATED_BODY()
public:
    virtual bool InputKey(const FInputKeyEventArgs& Params) override;
    virtual void UpdateHiddenComponents(const FVector& ViewLocation,TSet<FPrimitiveComponentId>& Hidden) override;
    static bool TouchesCanopy(const FTransform& Pose,double Width,double Rise,const FVector& Eye,const FVector& Focus,bool bHeld);
    TSet<int32> Shielded;
    int32 CutFrames=0;
    int32 CutStarts=0;
    bool bRevealShield=false;
};

UCLASS()
class ARiverMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ARiverMode();
    virtual void StartPlay() override;
};

enum class ERunnerMove : uint8 { Free, Climb, Vault, Vista, Dive, Recover, Offer, Tea, Passage, Retrieve, ReturnKite, Sluice, Watch, Cuju, Watchtower, Roller, Lantern, Grain, Halcyon, Swim, Wall, Crest, Market, Votive, Courtyard };
enum class ESwallow : uint8 { Loose, Missing, Carried, Safe };

UCLASS()
class ARiverRunner : public ACharacter
{
    GENERATED_BODY()
public:
    ARiverRunner();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& Out) override;
    virtual void Landed(const FHitResult& Hit) override;

    UPROPERTY() TObjectPtr<URiverTraverse> Traverse;
    bool UsingHands() const {return Mode==ERunnerMove::Wall || Mode==ERunnerMove::Swim || Mode==ERunnerMove::Crest;}
    bool CanLook() const {return Mode==ERunnerMove::Free || UsingHands();}
    void Spring();
    void Unpress();
    void Use();
    ESwallow Swallow=ESwallow::Loose;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Kite;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Rack;
    TArray<FTransform> PickTrack,PassTrack;
    FTransform KiteAnchor,KiteDeparture;
    FRotator SwallowFacing=FRotator::ZeroRotator;
    void KitePose(URiverMotion* Motion,float Dt);
    float ExchangeTime() const{return FMath::Max(MoveTime-.684f,0.f);}
    void HangKite();
    void SettleKite();
    void KiteMotion(float Dt);
    void KiteView(FMinimalViewInfo& Out) const;
    FString KiteReply(const FString& Speaker);
    bool NearKite() const;
    bool TakeKite();
    bool bAdvised=false;
    int32 KiteTransfers=0;
    void ChangeHour();
    bool AtTable() const;
    void TakeTea();
    void TeaTick();
    void TeaFrame(FMinimalViewInfo& Out) const;
    void TeaPose(URiverMotion* M,float Dt);
    void LeaveTable();
    int32 Servings=0,TeaBeat=0;
    bool bStandEarly=false;
    FRotator SeatAim=FRotator::ZeroRotator;
    void ResetToQuay();
    void StrideOn(){ bStride=true; }
    void StrideOff(){ bStride=false; }
    void StrollOn(){ bSlow=true; }
    void StrollOff(){ bSlow=false; }
    void TakeCover();
    void LeaveCover();
    void CoverStep(float Dt);
    float CoverDepth() const { return FMath::SmoothStep(0.f,1.f,LowPose); }
    bool bAtCover=false;
    float LowPose=0.f,ClimbFromLow=0.f;
    float BoomHeight=36.f;
    double PileLift=0.;
    static constexpr int32 ChartPages=80;
    int32 BoxSide() const;
    bool Watch();
    void ShowView(FMinimalViewInfo& Out);
    void StandUp(bool Complete);
    int32 Programmes=0, ShadowPlays=0, Intervals=0, Seat=0, AngleID=-1;
    bool bWasHidden=false;
    int32 ChartPage=0,Bookmark=0;
    FRiverScroll Scroll;
    void PreviousPlace();
    void NextPlace();
    void ShowMap();
    void ShowHelp();
    void ClearUI();
    void Recenter();
    void PointAt();
    void NewDebate();
    void ResponseOne();
    void ResponseTwo();
    void ResponseThree();
    void ResponsePick();
    void ResponsePrev();
    void ResponseNext();
    void PadSword();
    void ReturnBlade();
    void PickUp(){Scroll.Touch(*this,false);}
    void Leave();
    // Keep the live shot separate from the arm used by walking and traversal.
    bool bFraming=false, bOverlay=true, bThirds=false, bSubject=true, bLeaning=false;
    bool bWaitingForPrint=false;
    FVector FrameOrigin=FVector::ZeroVector, FramePoint=FVector::ZeroVector, FrameDrive=FVector::ZeroVector;
    FRotator FrameAngle=FRotator::ZeroRotator;
    float FrameFOV=65, GoalFOV=65, FrameBias=0, FrameDial=0, PrintTime=0;
    FRiverSkylight Skylight;
    float RailYaw=0, PrevRailAim=0;
    void ClearRail(float Dt,FMinimalViewInfo& Out);
    float LeanWeight=0, BaseExposure=-.863f, PrintWait=0;
    FString LastPrint, PrintReceipt;
    int32 Prints=0;
    void FrameView();
    void SaveView();
    void PrintCheck(float Dt);
    void FramingStep(float Dt);
    void Subject();
    void Thirds(){if(bFraming)bThirds=!bThirds;}
    void ZoomIn(){Zoom(.86f);}
    void ZoomOut(){Zoom(1.f/.86f);}
    void Zoom(float Factor);
    void Crane(float V){FrameDrive.Z=V;}
    void Exposure(float V){FrameDial=V;}
    void LeanIn()
    {
        if(bMap){Scroll.ViewPainting(true);return;}
        if(!bFraming && !bHelp && Mode==ERunnerMove::Free)bLeaning=true;
    }
    void LeanBack(){bLeaning=false;Scroll.ViewPainting(false);}
    void MoveFront(float V);
    void MoveSide(float V);
    void LookRight(float V);
    void LookUp(float V);
    void BeginMove(ERunnerMove Mode,float Time,FVector Destination);
    void EndMove(bool bFailed=false);
    bool SeekLedge();
    bool AtOutlook() const;
    void RecallVista();
    void StrawStep();
    void StrawCamera(FMinimalViewInfo& Out) const;
    void StrawPose(URiverMotion& Motion,float Dt);
    void ClearStraw();
    static constexpr float StrawSpan=153.f/60.f;
    UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Chaff;
    TArray<FTransform> Flakes;
    int32 FlyingStraw=0;
    FVector StrawSeat=FVector::ZeroVector;
    float VistaExit=-1.f;
    FString Hint() const;
    void SetNote(const FString& Line,float Duration=3.5f);
    void UpdatePose(float Dt);
    void PostLivery();
    void WearPost(bool bWear);
    void ChangeCoat();
    void ReadLetters();
    bool bNightPost=false, bRegisterShown=true;
    bool bWanderer=false, bHeron=false, bGroundSample=false;
    FVector LastGroundSample=FVector::ZeroVector;
    int32 RegisterSlot=INDEX_NONE;
    FTransform NightBrim=FTransform::Identity,ReedBrim=FTransform::Identity;
    FTransform TravelBrim=FTransform::Identity,BrimPrior=FTransform::Identity;
    bool bSling=false;
    float BrimShift=1.f,ShoulderTime=0.f;
    UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Mantle;
    UPROPERTY(Transient) TObjectPtr<URiverTrain> Train;
    UPROPERTY(Transient) TObjectPtr<URiverRobe> Robe;
    UPROPERTY(Transient) TObjectPtr<URiverVeil> Veil;
    void MoveTies(float Dt);
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> PostTie;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> RainGear;
    FVector TieVelocity=FVector::ZeroVector;
    FVector RibbonScale=FVector::OneVector;
    float PinWeight=0.f;
    UPROPERTY() TObjectPtr<URiverSound> Sound;
    void PadX(float V);
    void PadY(float V);
    UPROPERTY() TObjectPtr<USpringArmComponent> Boom;
    UPROPERTY() TObjectPtr<UCameraComponent> Lens;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> StandIn;
    TWeakObjectPtr<ARiverSteel> Steel;
    TWeakObjectPtr<ARiverWard> Ward;
    TWeakObjectPtr<ARiverGarden> Garden;
    UPROPERTY() TObjectPtr<ARiverCrowd> Crowd;
    UPROPERTY() TObjectPtr<ARiverSeason> Weather;
    UPROPERTY() TObjectPtr<ARiverMill> Mill;
    UPROPERTY() TObjectPtr<ARiverWatch> Lookout;
    UPROPERTY() TObjectPtr<ARiverVotive> Votive;
    UPROPERTY() TObjectPtr<ARiverFair> Fair;
    UPROPERTY() TObjectPtr<ARiverEaves> Eaves;
    UPROPERTY() TObjectPtr<ARiverMountain> Mountain;
    UPROPERTY() TObjectPtr<ARiverLights> RiverLights;
    UPROPERTY() TObjectPtr<ARiverPassage> Passage;
    void AdvanceTitle(float Dt);
    bool bTitle=false;
    float TitleFade=0.f,TitleTime=0.f,Settled=0.f;
    int32 TitleFrames=0, RequiredPipelines=0, PendingPipelines=0;
    float WarmProgress=0.f;
    bool bEnterEarly=false;
    float AirTime=0.f;
    ERunnerMove Mode=ERunnerMove::Free;
    bool bCrossedGallery=false;
    bool bSurveyed=false, bDove=false, bMap=false, bHelp=false, bGuideLeaves=false, bClear=false;
    bool bStride=false,bSlow=false,bQuitConfirm=false;
    FExpression Expression;
    float Clock=0, NoteTime=0,MoveTime=0,MoveDuration=0, MoveLift=0, LandingTime=0, ConfirmTime=0;
    int32 Climbs=0, Vaults=0, Springs=0, Resets=0, Blocked=0, Landings=0;
    FVector Origin=FVector::ZeroVector, Destination=FVector::ZeroVector;
    FRotator InitialAim=FRotator::ZeroRotator;
    FString Note;
};

UCLASS()
class ARiverHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void DrawHUD() override;
    UPROPERTY() TObjectPtr<class UTexture2D> Painting;
    UPROPERTY() TObjectPtr<class UTexture2D> Vapour;
    UPROPERTY() TObjectPtr<class UTexture2D> SwordDance;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> MountSilk;
    UPROPERTY() TObjectPtr<class UTexture2D> Calligraphy;
    UPROPERTY() TObjectPtr<class UTexture2D> RicePaper;
    UPROPERTY() TObjectPtr<class UTexture2D> Leaves;
    UPROPERTY() TObjectPtr<class UTexture2D> UpperPlans;
    FString Glancing,Arrived;
    float Reckoned=0.f,Announced=-10.f;
};
