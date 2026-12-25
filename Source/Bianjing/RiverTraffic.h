#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverGrain.h"
#include "RiverHalcyon.h"
#include "RiverDrift.h"
#include "RiverTraffic.generated.h"
class FJsonObject;
class UStaticMeshComponent;
class USkeletalMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
struct FCanalBoat
{
    UStaticMeshComponent* Hull=nullptr;
    UStaticMeshComponent* Mast=nullptr;
    UStaticMeshComponent* Wake=nullptr;
    UStaticMeshComponent* Shoulder=nullptr;
    UMaterialInstanceDynamic* Stream=nullptr;
    float BowDrive=-1.f,SternDrive=-1.f,Evening=-1.f;
    void Waterline(float Bow,float After,float Hour);
    UStaticMeshComponent* Painter=nullptr;
    FVector Hitch=FVector::ZeroVector;
    bool bFerry=false;
    float X=0,Origin=0,Speed=0,Scale=1,Lean=0;
    FVector Location=FVector::ZeroVector;
    bool bAtBridge=false;
};
struct FFloatingLight
{
    UStaticMeshComponent* Cup=nullptr;
    FVector At=FVector::ZeroVector;
    float Phase=0,Bearing=0,Dusk=-1,Size=1;
    int32 Wish=INDEX_NONE;
    FRiverBob Current;
};
class ARiverTraffic;
struct FUSpur
{
    FVector2D Axle,Median,Tangent;
    double Width=0.;
    double Distance=0.,Roll=0.,Yaw=0.,Bend=0.;
};
struct FMarketCart
{
    UStaticMeshComponent* Bed=nullptr;
    UStaticMeshComponent* Left=nullptr;
    UStaticMeshComponent* Right=nullptr;
    USkeletalMeshComponent* Beast=nullptr;
    USkeletalMeshComponent* Driver=nullptr;
    class URiverMotion* Motion=nullptr;
    class UProceduralMeshComponent* Tack=nullptr;
    class UBoxComponent* Cab=nullptr;
    class UBoxComponent* Animal=nullptr;
    class UBoxComponent* Tongue=nullptr;
    FVector Start=FVector::ZeroVector;
    FVector End=FVector::ZeroVector;
    float Speed=0,Phase=0,Offset=0;
    TArray<FUSpur> Road,OtherRoad;
    TArray<double> Berths,OtherBerths;
    // Wheel revolutions follow axle travel. Hooves follow hitch travel.
    double AxleBase=0.,BackLane=0.;
    bool bBack=false;
    void ChangeRoad();
    double Delivery=0.,Waited=0.;
    int32 Calls=0;
    void Load(const TSharedPtr<FJsonObject>& Routes,const FString& Name);
    void SelectBerth(ARiverTraffic& Traffic,double Lead);
    FVector Front=FVector::ZeroVector,Seat=FVector::ZeroVector;
    double Arc=0.,Total=0.,Travel=0.,Pace=0.,Cruise=0.,Pause=0.,Hang=0.,Since=0.,LastHoof=-1.;
    double RadiusY=0.,Direction=0.,Deflection=0.,Height=0.;
    int32 Stops=0,Restarts=0,Hoves=0,Laps=0,Turnouts=0;
    bool bBlocked=false,bWait=false;
    FUSpur Get(double At)const;
    double AcrossGate(double X,double Lead)const;

    void Bridle(ARiverTraffic& Owner,double Seconds,float Dt);
    void Step(ARiverTraffic& Traffic,ARiverRunner* Runner,double Seconds,float Dt);
    void Mount(ARiverTraffic& Owner);
    FVector2D Avoidance(FVector Feet,FVector2D Previous)const;
    bool HoldAtCurb(const FVector2D* Here,const FVector2D* Next)const;
    double PedestrianWait=0.;
};
UCLASS()
class ARiverTraffic : public AActor
{
    GENERATED_BODY()
public:
    ARiverTraffic();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    TArray<FCanalBoat> Fleet;
    TArray<FFloatingLight> Lights;
    TArray<FMarketCart> Carts;
    TArray<UStaticMeshComponent*> Rain;
    FIntVector Cell=FIntVector(MAX_int32,MAX_int32,MAX_int32);
    double Clock=0,Sailing=0;
    FRiverGrain Grain;
    FRiverHalcyon Halcyon;
    int32 Lit=0,Streams=0;
    int32 Passes=0,LowMast=0,NearCalls=0;
    bool bWarning=false;
    void Weather();
    void UpdateTraffic();
    FRandomStream RoadSeed{5419332};
    void FloatLamps(const ARiverRunner* Runner,float Hour);
    double LastDrift=-1.;
    double Furthest=0.,ClosestPair=10000.,FastestLight=0.;
    int32 LampRipples=0;
    FVector LastSwimmer=FVector::ZeroVector;
    void Caravan(const TSharedPtr<FJsonObject>& Routes,const FString& Route,bool bPack,float Speed,float Phase);
};
