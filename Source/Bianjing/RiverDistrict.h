#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/StreamableManager.h"
#include "RiverDistrict.generated.h"

class ARiverRunner;
class UInstancedStaticMeshComponent;

// Only the near surfaces are streamed. A traveller can cross any district
// while its first stream is pending. Solids and game state stay independent.
UCLASS(Transient)
class URiverDistrict final : public UActorComponent
{
    GENERATED_BODY()
public:
    URiverDistrict();
    static void Open(AActor& Host,ARiverRunner& P);
    virtual void TickComponent(float Dt,ELevelTick E,FActorComponentTickFunction* F)override;
    virtual void EndPlay(const EEndPlayReason::Type Reason)override;
    // Positions, height and range are in metres. Positive Height requests
    // a casting fitted to the bottom centre. Zero preserves a kit pivot.
    void Bay(const FString& Key,FVector At,double Yaw,double Range,double Height=0.,
             FVector Scale=FVector::OneVector,bool Shadows=true,double Pitch=0.,double Roll=0.,uint8 Ash=0,bool bListener=false);
    static URiverDistrict* Near(const ARiverRunner& P);
    static bool Arrival(const ARiverRunner& P,const FVector& Site,bool bPrime=false);
    static bool IsBelow(FVector P);
    bool Trade(ARiverRunner& P);
    FString Hint(const ARiverRunner& P)const;
    // Ready only when both the resident figures and the lit replacements have streamed.
    bool Homeward(int32 Returned) const;
    bool WaterVigil(int32 Returned) const;
    int32 Watchers(int32& Facing,double& Gap) const;
    int32 Cover=INDEX_NONE;
    int32 Active=0,Faults=0,Deliveries=0,Samples=0;

private:
    struct FCell
    {
        FSoftObjectPath Source;
        FBox Area=FBox(ForceInit);
        TArray<FTransform> Transforms;
        TSharedPtr<FStreamableHandle> Ticket;
        TWeakObjectPtr<UInstancedStaticMeshComponent> Live;
        uint8 Interior=0,Ash=0;
        bool bShadow=true,bCasting=false,bMissing=false,bIcon=false;
        bool bSkyline=false,bWellRoof=false,bShell=false;
        bool bInPool=false,bOpened=false;
        float Reach=0.f,Idle=0.f;
    };
    TWeakObjectPtr<ARiverRunner> Runner;
    TArray<FCell> Cells;
    struct FListener
    {
        int32 Cell=INDEX_NONE,Slot=INDEX_NONE;
        FQuat Original=FQuat::Identity;
        bool bTurned=false;
    };
    TArray<FListener> Listeners;
    bool bFollowed=false;
    void Behind(const FVector& Body,const FVector& Eye,const FVector& Look);
    TMap<FString,int32> Indices;
    FVector LastEye=FVector(UE_BIG_NUMBER);
    FVector LastFoot=FVector(UE_BIG_NUMBER);
    bool bPending=false;
    int32 ClayFigures=0,LitCups=0,ClosedBuds=0,Lotuses=0;
    void Tally(const FCell& Cell,int32 Delta);
    uint8 Voyage=1;
    uint8 Inside=0;
    TWeakObjectPtr<class UBoxComponent> Toll;
    TWeakObjectPtr<class UStaticMeshComponent> Disguise;
    struct FPool
    {
        FVector At;
        FLinearColor Color;
        float Radius,Lumens;
        uint8 Zone,When=0;
    };
    struct FFlame
    {
        TWeakObjectPtr<class UPointLightComponent> Source;
        int32 Branch=INDEX_NONE;
        float Level=0.f;
    };
    TArray<FPool> Lights;
    TArray<FFlame> Flames;
    TWeakObjectPtr<class ARiverSeason> Weather;
    void Shade(float Dt);
    void ReadTable();
    void Survey(float Dt);
    void StepIn(float Dt);
    void Borrow(ARiverRunner& P,int32 Which);
    void Install(FCell& Cell,UStaticMesh* Mesh);
    void Rampart();
    void Banks();
    void Solid(FVector At,FVector Size,double Yaw=0.,double Pitch=0.,bool View=false,FName Tag=NAME_None);
};
