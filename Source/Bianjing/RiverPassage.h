#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverPassage.generated.h"

class ARiverRunner;
class ARiverTraffic;
class URiverMotion;
class UStaticMeshComponent;
struct FMinimalViewInfo;

enum class EPuntPhase : uint8 { Alongside,Boarding,Yield,Underway,Leaving };

UCLASS()
class ARiverPassage final : public AActor
{
    GENERATED_BODY()
public:
    ARiverPassage();
    void Open(ARiverTraffic* Routes,ARiverRunner& P);
    void Step(ARiverRunner& P,float Dt);
    bool Use(ARiverRunner& P);
    FString Prompt(const ARiverRunner& P) const;
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Pose(URiverMotion* M,float Dt);
    void DetachRider();
    void Look(float Yaw,float Tilt);
    FVector Shore(int At) const;
    FTransform Ramp(int At) const {return RampFrame[At];}
    bool Sailing() const{return Phase==EPuntPhase::Underway;}
    bool bReady=false,bRiding=false,bInward=false,bCancel=false;
    int32 DeckStarts=0,RampStarts=0,Boardings=0,Trips=0,Signals=0,Arrivals=0,Aborts=0,CompletedLegs=0;
    int32 Dock=0;
    EPuntPhase Phase=EPuntPhase::Alongside;
    float Beat=0,WaitFor=0,Waited=0,MaxDelay=0,Closest=100000.f,MinQuay=100000.f;
    FTransform Vessel=FTransform::Identity;
    float Course() const;
    FTransform Pilot=FTransform::Identity;
    float Stroke=.063f;
    int32 Hails=0,StrokeFrames=0;
private:
    UPROPERTY() TObjectPtr<ARiverTraffic> Lane;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Hull;
    UPROPERTY() TArray<TObjectPtr<class UBoxComponent>> Footboards;
    void OpenDeck();
    void Footing();
    bool WalkedAboard(const ARiverRunner& P) const;
    bool OnRamp(const ARiverRunner& P) const;
    bool bFromDeck=false,bFromRamp=false;
    float StepLength=0.f;
    FVector WalkIn=FVector::ZeroVector;
    FTransform RampFrame[2]={FTransform::Identity,FTransform::Identity};
    UPROPERTY() TObjectPtr<UStaticMeshComponent> SeatBoard;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Scull;
    UPROPERTY() TObjectPtr<class UPointLightComponent> BowLight;
    FTransform PilotLocal=FTransform::Identity;
    TArray<FTransform> Arm;
    bool bCalled=false;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Froth;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Rings;
    UPROPERTY() TArray<TObjectPtr<class UMaterialInstanceDynamic>> Waves;
    double Birth[3]={-99.,-99.,-99.};
    int NextRing=0;
    void Wash(ARiverRunner& P,float Before,float Power);
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Steps;
    FVector2D Berths[2]={};
    FVector2D Zones[4]={};
    double Bend[2]={},Time[2]={},Mid=0,Accel=0,HalfBeam=0,HalfFlat=0;
    double Began=0;
    int32 Side() const{return bInward?1-Dock:Dock;}
    float Dir() const{return Dock?-1.f:1.f;}
    int32 NearDock(const ARiverRunner& P) const;
    void Enter(EPuntPhase Next);
    float Delay() const;
    void Place();
    void CheckGaps();
    void Seat(ARiverRunner& P);
    void Finish(ARiverRunner& P);
    FRotator FootAim=FRotator::ZeroRotator;
    float Azimuth=0,Pitch=0;
    FTransform SitPoint() const;
};
