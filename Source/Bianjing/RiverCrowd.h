#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverMien.h"
#include "RiverCover.h"
#include "RiverKin.h"
#include "RiverBreeze.h"
#include "RiverCrowd.generated.h"

class ARiverRunner;
class URiverRevels;
class URiverCourt;
class ARiverTraffic;
class URiverMotion;
class UAnimSequence;
class USoundBase;
class UAudioComponent;
class UMaterialInterface;
class UStaticMeshComponent;
class USkeletalMeshComponent;

struct FMarketStop
{
    FVector2D XY;
    float Yaw=0,Hold=0;
    FName Pose;
};
struct FBarrow
{
    bool bActive=false,bMarket=false,bTurning=false,bGiveWay=false;
    FVector Axle=FVector::ZeroVector;
    float Heading=0.f,LeftTravel=0.f,RightTravel=0.f;
    UStaticMeshComponent* Left=nullptr;
    UStaticMeshComponent* Right=nullptr;
};
struct FResident
{
    FString Key, CastKey, ReadingKey, Personal, Trade, Words, Kind, Rhythm;
    FName Prop,Canopy,Pitch;
    float Height=1,Width=1,Speed=120,Timing=1,Cycle=0,Age=0,Offset=0;
    float Yaw=0,SpeakLeft=0,LastCall=-1000,FacingTime=0;
    int32 Dye=0,Pair=-1,Boat=-1,Serial=0;
    float Seat=0.f;
    bool bWatch=false, bWalking=false, bLoaded=false;
    bool bListeningIn=false,bLeavingRoad=false;
    FName Gesture;
    FVector Ground=FVector::ZeroVector;
    FVector Initial=FVector::ZeroVector;
    FVector2D Sidestep=FVector2D::ZeroVector;
    TArray<FMarketStop> Stops;
    // Height samples follow the resident's lane. The gallery shares a plan
    // with the flight beneath it and cannot be resolved by XY alone.
    TArray<FVector2D> Grade;
    int32 GradeAxis=0;
    USkeletalMeshComponent* Body=nullptr;
    URiverMotion* Motion=nullptr;
    UStaticMeshComponent* Accessory=nullptr;
    UStaticMeshComponent* Headpiece=nullptr;
    TArray<UStaticMeshComponent*> Liquid;
    int32 SpillFrames=0,DropFrames=0,RinseFrames=0;
    FBarrow Cart;
    FExpression Expression;
    FCompanion Link;
    bool bChild=false,bFamily=false;
    float Stature=1.f;
    double Eyes() const {return (bChild?Stature:Height)*147.;}
    FVector EyesWorld() const;
    FVector LipsWorld() const;
    FName WorkClip;
    float WorkClock=0.f;
    float WorkRate=1.f;
    TArray<FTransform> ToolFrames;
    // Optional 30 Hz world-space tread positions (cm) and unwrapped heading.
    TArray<FVector4> WorkSteps;
    class UCapsuleComponent* QuayBody=nullptr;
    bool bWaitClear=false;
    int32 Waits=0,Resumed=0;
    float WorkPause=0;
    TArray<float> ContactWeights;
    TArray<float> LoadScale;
    float WorkSpan=0;
    int32 WorkCycles=0;
    int32 WorkTicks=0;
    int32 WorkInRange=0;
    float WorkRangeSeconds=0.f;
    USoundBase* Voice=nullptr;
    int32 Calls=0,StateChanges=0;
    float Travel=0;
};
UCLASS()
class ARiverCrowd : public AActor
{
    GENERATED_BODY()
public:
    ARiverCrowd();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    bool Talk(ARiverRunner* P);
    bool KnowsTroupe() const{return bHeardChangqing;}
    bool Greeted(int32 From,int32 To) const
    {
        for(int32 I=From;I<=To;++I)if(SpokenTo.Contains(I))return true;
        return false;
    }
    void ClearAwning(const ARiverRunner& P,float Dt,struct FMinimalViewInfo& Out);
    void ListenFrame(const ARiverRunner& P,struct FMinimalViewInfo& Out) const;
    float Listening=0;
    int32 Framed=0;
    void GreetTea(ARiverRunner* P);
    void GreetBoat(ARiverRunner* P);
    bool LayTable();
    bool Serve(FResident& N,ARiverRunner* P,const FVector& Loc,float Dt);
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Ewer;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Bowl;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Whisked;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Pouring;
    TArray<FTransform> PourTrack,DrinkTrack;
    int32 PourFrames=0, SipFrames=0;
    static double Floor(const FVector2D& XY);
    FString Prompt, Speaker, Subtitle;
    float SpeechTime=0, Cooldown=0, Clock=0;
    int32 Current=-1, Nearby=-1, Activated=0, Total=0, VoiceCount=0, Listeners=0;
    TArray<FResident> Locals;
    FRiverMien Mien;
    FRiverKin Kin;
    FRiverBreeze Breeze;
    friend struct FRiverBreeze;
    TMap<FString,TPair<FString,FString>> Millinery;
    int32 DressedHeads=0;
    UPROPERTY() TObjectPtr<URiverRevels> Revels;
    UPROPERTY() TObjectPtr<URiverCourt> Court;
    friend class URiverCourt;
    friend class ARiverProbe;
    friend class ARiverFair;
    UPROPERTY() TObjectPtr<ARiverTraffic> Traffic;
    UPROPERTY() TObjectPtr<UAudioComponent> Speech;
    UPROPERTY() TArray<TObjectPtr<USoundBase>> AudioPool;
    UPROPERTY() TMap<FString,TObjectPtr<USkeletalMesh>> Wardrobe;
    UPROPERTY() TObjectPtr<class UMaterialParameterCollection> RainShields;
    void CollectRain();
    int32 MaxUmbrellas=0,ParasolCount=0;
    int32 Liveries=0,Crew=0,WatchersMax=0,Requests=0;
    FString LastConversation,LastReply,SpokenReply;
    UPROPERTY() TMap<FString,TObjectPtr<USoundBase>> Replies;
    TMap<FString,FString> ReplyOwner,ReplyText;
    bool bQuiet=false;
    int32 Answers=0,Abandoned=0,Duets=0;
    FString LastPair;
    void ClearHearing(float Tail=0.f);
    bool WaitingForReply() const {return Answerer!=INDEX_NONE;}
private:
    void Listen(ARiverRunner* P);
    void PlanDolly();
    void VoicesStep(float Dt,bool Dusk);
    FRiverCover Screen;
    double PorchLimit=500.;
    double RankPitch=-90.;
    FVector LastPorchPivot=FVector::ZeroVector;
    FRotator LastPorchAim=FRotator::ZeroRotator;
    uint64 PorchFrame=0;
    UPROPERTY() TObjectPtr<class UPointLightComponent> Reflection;
    int32 Conversant=INDEX_NONE;
    bool bDuetView=false;
    bool bKinView=false;
    float ListenBegan=0.f;
    double ListenSpan=177.;
    float ListenSwitch=0.f;
    FVector ListenAside=FVector::ZeroVector;
    FVector ListenGaze=FVector::ZeroVector;
    FVector ListenThen=FVector::ZeroVector;
    int32 Answerer=INDEX_NONE;
    bool bLionInvite=false;
    bool bHeardChangqing=false;
    TSet<int32> SpokenTo;
    bool bExchange=false,bAddressed=false;
    TMap<FString,FString> NextLine;
    FVector RenderView=FVector::ZeroVector;
    FVector Visitor=FVector::ZeroVector;
    FVector ListenFrom=FVector::ZeroVector;
    FVector ListenAt=FVector::ZeroVector;
    FVector ListenBase=FVector::ZeroVector;
    FVector ListenArch=FVector::ZeroVector;
    FRotator StartLook=FRotator::ZeroRotator;
    static double StepHeight(const FResident& N,const FVector2D& XY);
    void Assemble(FResident& N);
    void WheelMarket(FResident& N,float Dt);
    void Schedule(FResident& N,int32 I,float Dt,bool bPassing,const class URiverOutrider* Mount=nullptr);
    void Call(int32 I,ARiverRunner* P,bool bExplicit,const FString& Reply=FString(),bool bAnswer=false);
    void Place(FResident& N,ARiverRunner* P,int32 I,float Dt);
    void Pour(FResident& N,const FTransform& Station,float Extent);
};
