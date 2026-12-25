#pragma once

#include "CoreMinimal.h"
#include "Async/Future.h"
#include "GameFramework/Actor.h"
#include "RiverProbe.generated.h"

class ARiverRunner;
class FJsonObject;
class ACameraActor;
struct FRiverMark
{
    FVector Goal;
    FString Label;
    FString Action;
};

UCLASS()
class ARiverProbe : public AActor
{
    GENERATED_BODY()
public:
    ARiverProbe();
    void Init(ARiverRunner* Runner, const FString& Case);
    virtual void Tick(float Dt) override;
private:
    void Snap(const FString& Label);
    void Finish(bool bPassed,const FString& Why);
    void Add(double X,double Y,double Z=0,const FString& Label=TEXT(""),const FString& Action=TEXT(""));
    UPROPERTY() TObjectPtr<ARiverRunner> P;
    UPROPERTY() TObjectPtr<ACameraActor> Inspection;
#if !UE_BUILD_SHIPPING
    void JournalTrek(float Dt);
#endif
#if WITH_EDITOR
    void WitnessCheck();
    void PrepareTake();
    void WritePicture(class FViewport* In);
    bool StopTake();
    FDelegateHandle TakeCall;
    TUniquePtr<FArchive> TakeFile;
    TArray<FColor> FilmFrame;
    FIntPoint Dimensions=FIntPoint::ZeroValue;
    FString PictureIndex;
    uint64 LastImage=MAX_uint64;
    int32 Pictures=0;
    double TakeStart=0.,TakeLength=215.,TakeStep=0.,FirstImage=0.;
    bool bBadFrame=false;
#endif
    void UpdateMix(float Dt);
    bool FinishMix();
    bool bOfflineMix=false,bMixBegan=false;
    double MixClock=0;
    FString MixMarks;
    void Study(float Dt);
    void Controls(float Dt);
    void ConversationSpots();
    void PeonyRoute();
    void WatchCheck();
    void StoryCheck();
    TSet<int32> SeenShadows;
    int32 StoryBeats=0,StoryScales=0;
    double StoryHinges=0.,StoryHeight=0.;
    bool bStory=false,bMainShow=false;
    void CourtCheck(float Dt);
    bool CourtResult() const;
    bool bRound=false;
    TSet<FString> CourtCues,Lessons;
    int32 LastPress=-1,KeyTaps=0;
    void FestivalInput(int32 Action);
    int32 PendingKey=0;
    FVector PrevShoe=FVector::ZeroVector;
    double MaxShoe=0;
    int32 Measured=0;
    int32 StartDrum=0,StartFlares=0,StartTurn=0;
    TSet<int32> SeenPlays;
    bool bProgramme=false;
    int32 CuesSeen=0;
    void Conversations(float Dt);
    void Portraits(float Dt);
    void ViewScroll(float Dt);
    void SurveyFixture(int32 Page=0);
    void StreetBook(float Dt);
    void Households(float Dt);
    void BreezeVisit(float Dt);
    // Book and input continuity of a lantern visit.
    int32 LeafStep=0,OldReplies=0;
    void MarketGames(float Dt);
    void Courtyard(float Dt);
    void Schoolyard(float Dt);
    void Poolside(float Dt);
    void Printshop(float Dt);
    void Stringshow(float Dt);
    FVector LastBoot[10]{};
    double TileBend[2]={-1.,-1.};
    double LastCue=0.;
    TMap<FString,double> Traits;
    FString PairCSV;
    void Plate(float T,const FString& Label);
    void Scope(const FVector& Where,const FVector& Focus,float Field);
    void Stand(const FVector& Ground,float Yaw);
    void Trait(const TCHAR* Key,double Value=1.);
    void Peak(const TCHAR* Key,double Value);
    void StartChannel();
    void Channel(float Dt);
    void Latch(float Dt);
    void ChannelReport(FJsonObject& J);
    TSet<FString> WetTaken;
    FString WetCSV,Flotilla;
    void GaugeFleet();
    FVector FirstSwim=FVector::ZeroVector;
    double LowWet=1e5,MaxWetShift=0.;
#if WITH_EDITOR
    void FacadeChecks(float Dt);
    void ForeshoreChecks(float Dt);
#endif
    void StartRunway();
    void HeronShow(float Dt);
#if !UE_BUILD_SHIPPING
    void DawnWalk(float Dt);
    TArray<FString> DawnOrder;
#endif
    void LoftShow(float Dt);
    void WindowCheck(float Dt);
    void MeasureWindow(float Dt,int32 Plot,int32 Side,bool Start);
    FString WindowCSV;
    FVector PrevEye=FVector::ZeroVector;
    double PrevTilt=0.;
    void ShelterCheck(float Dt);
    TArray<TWeakObjectPtr<AActor>> Screens;
    void ScoreRoute(float Dt);
    void QuietRooms(float Dt);
    void HearNeighbours();
    void EavesShow(float Dt);
    void PrimerProof(float Dt);
    void HearWheel(float Dt);
    bool InspectCase();
    void JournalRoute(float Dt);
    void JournalGround();
    void JournalGlean(float Dt);
    void JournalCast(float Dt);
    void JournalTraces(float Dt);
    void JournalHistory(float Dt);
    void JournalGifts(float Dt);
    void JournalScreen(float Dt);
    void JournalVerses(float Dt);
    void JournalGear(float Dt);
    void JournalFittings(float Dt);
    void HarvestShow(float Dt);
    void SpringShow(float Dt);
    void BladeShow(float Dt);
    void ShatterShow(float Dt);
    void WardShow(float Dt);
    TMap<int32,FVector> LastWalker;
    void CoachShow(float Dt);
    void RiverbankShow(float Dt);
    void SpireShow(float Dt);
    void Runway(float Dt);
    void SampleBody(class USkeletalMeshComponent* Mesh, float Dt, int32 Id=0);
    FString BodyCSV,WristCSV;
#if !UE_BUILD_SHIPPING
    bool bSampleSeams=false;
    int32 SeamRows=0;
    TArray<float> SeamData;
    void SampleSeams(float Dt);
    bool bSampleRibbons=false;
    int32 SilkRows=0;
    TArray<float> SilkData;
    bool SampleRibbons(float Dt);
#endif
    TMap<int32,TArray<FQuat>> BodyBases;
    TMap<int32,TArray<int32>> BodyIds;
    TArray<int32> Sitters;
    float HighJaw=0.f,HeadSlip=0.f;
    float BufferJaw=0.f,MinFitError=2.f,RequestedError=2.f;
    int32 AppliedFits=0;
    int32 FitsSeen=0;
    void FrameInputs(float Dt);
    void CoatInputs(float Dt);
    float MaxCoatSlip=0;
    int32 CoatChecks=0,StowedFrames=0;
    FVector TripodStart=FVector::ZeroVector, OriginSpot=FVector::ZeroVector;
    bool Interrupt(float Dt);
    float ExitDelay=-1;
    bool bResetKey=false;
    void MarketTest(float Dt);
    void PaperCheck(float Dt);
    void LandingCheck(float Dt);
    void KingfisherRoute();
    void KingfisherFrames();
    bool KingfisherPass() const;
    void KingfisherData(FJsonObject& Report) const;
    int32 QuayFrames=0,QuayHands=0,QuayStops=0,QuaySteps=0;
    double QuayHandError=0., QuayHandTotal=0.;
    double VotiveError=0.,VotiveTotal=0.;
    int32 VotiveSamples=0;
    int32 SightHold=0;
    FTransform FixedCanopy;
    FVector FixedEye=FVector::ZeroVector;
    TArray<FString> TreadLog;
    int32 UmbrellaSamples=0;
    double MaxHandGap=0,MinHeadRoom=1000,MinPoleGap=1000,LowestTilt=1.;
    float MaxGrip=0,GripSum=0;
    int32 GripSamples=0,Turns=0;
    bool bStoppedCart=false;
    int32 TestCount=0;
    FString MillCalls;
    int32 Frame=0, VistaFrame=0, WingFrame=0, WatchFrame=0, CableFrame=0;
    bool bLeftBank=false;
    TArray<FRiverMark> Route;
    TArray<TSharedPtr<FJsonValue>> Visits;
    TArray<float> FrameDurations;
    // Optional observation from the game thread of a named QA run only.
    FString PaceCSV, RecentPlate;
    bool bObservePace=false;
    int32 PaceRow=0, ActiveFrom=0, PlateRow=-1;
    // Taking wall-clock samples must not advance a waypoint or a choice.
    int32 RouteStep=0, RouteAction=0;
    double PaceEpoch=0., PriorTick=0.;
    void SamplePace(float Dt);
    FDelegateHandle ShotHook;
    TArray<TFuture<bool>> ProofWrites;
    TSet<FString> ProofNames;
    void CheckPictureSubject();
    int32 SubjectChecks=0,SubjectMisses=0;
    float LastShotDt=0.f,PeakShotDt=0.f;
    bool bShotLastFrame=false;
    void CaptureProof(int32 W,int32 H,const TArray<FColor>& Pixels,FString Destination);
    FString Name, RootFolder;
    float Seconds=0, MarkSeconds=0, Distance=0, WarmWait=0, AfterStart=0, MaxHeight=-10000, HaltTime=0;
    int32 Index=0, StartResets=0;
    bool bReady=false,bStop=false,bSnapped=false,bIssued=false,bJumpShot=false;
    FVector Last=FVector::ZeroVector;
};
