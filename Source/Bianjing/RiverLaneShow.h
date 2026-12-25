#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverLaneShow.generated.h"

class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
struct FResident;
struct FMinimalViewInfo;
struct FRiverLion;
struct FRiverTroupe;
struct FRiverSchool;
struct FRiverPool;
struct FRiverPress;
struct FRiverStrings;
struct FRiverSupper;
class UTexture2D;

// These actors, unlike instances of street furniture, share a clock with
// the visitor, the people in the crowd and a playhead on the visitor's rig.
enum class ELaneGame:uint8 { None, Wheel, Dance, Kick, Bait, Print, String, Answer, Supper };

UCLASS()
class ARiverFair final: public AActor
{
    GENERATED_BODY()
public:
    ARiverFair();
    void Open(ARiverRunner& Player);
    virtual void Tick(float Dt) override;
    ELaneGame Spot(const ARiverRunner& P) const;
    bool Enter(ARiverRunner& P);
    void Press(ARiverRunner& P);
    bool Taut(const ARiverRunner& P) const;
    void Leave(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    FString Hint(const ARiverRunner& P) const;
    void Advance(ARiverRunner& P,float Dt);
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    bool Perform(FResident& N,float Dt);
    void Speak(ARiverRunner& P,int32 Who);
    FResident* Person(int32 Serial) const;
    void Arrange(ARiverRunner& P,ELaneGame Which,FVector Stance,float Face,double Duration);
    void Cut(const ARiverRunner& P,FMinimalViewInfo& Out,FVector Eye,FVector Target,float Angle,
             float Ramp=1.24f,float Exit=.84f) const;
    bool Reachable(const ARiverRunner& P,FVector Goal,double Radius,double Facing=-.12) const;
    ELaneGame Game=ELaneGame::None;
    TSharedPtr<FRiverLion> Lion;
    TSharedPtr<FRiverTroupe> Troupe;
    TSharedPtr<FRiverSchool> School;
    TSharedPtr<FRiverPool> Pool;
    TSharedPtr<FRiverPress> Prints;
    TSharedPtr<FRiverStrings> Strings;
    TSharedPtr<FRiverSupper> Supper;
    UPROPERTY() TArray<TObjectPtr<UTexture2D>> BlockPrints;
    UPROPERTY() TObjectPtr<ARiverRunner> Guest;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Tray;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Fans;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Knot;
    float WalkTime=0,StartYaw=0,FinalYaw=0;
    float Opening=0,EndClock=0;
    bool bQuitting=false;
    int32 Spins=0,Touches=0,Clicks=0,Chimes=0,Presents=0;
    bool bBooth=false,bKnot=false;
    FQuat Rosette=FQuat::Identity;
    double Flutter=0.;
    double TurnTime=0.,LastPush=0.,Fly=0.,StartAngle=0.;
    double Angle[5]{},Rate[5]{};
    bool bLaunched=false,bTapped=false,bQueued=false;
    static const FVector Base;
    static const FVector Rim;
    static const FVector Step;
private:
    void BuildBooth(ARiverRunner& P);
    void Wind(float Dt);
    void Vane(ARiverRunner& P);
    void Pin();
};
