#pragma once
#include "CoreMinimal.h"
#include "RiverWish.h"
#include "RiverTraverse.generated.h"

class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
struct FMinimalViewInfo;

// Per-player free traversal. The water, ledges and roof lips are sensed
// against the collision used by the live capsule, independent of object names.
UCLASS()
class URiverTraverse final : public UObject
{
    GENERATED_BODY()
public:
    FRiverWish Wish;
    UPROPERTY(Transient) TObjectPtr<class URiverCurrent> Current;
    UPROPERTY() TArray<TObjectPtr<class UTexture2D>> Letters;
    void Open(ARiverRunner* Player);
    void Reset();
    void Advance(float Dt);
    void Pose(URiverMotion& M,float Dt);
    void View(FMinimalViewInfo& Out,float Dt);
    bool Spring();
    bool Grab();
    void LetGo(){bPress=false;}
    void Lap(FVector Where,float Size){Splash(Where,Size,0.f);}
    bool bPress=false;
    float LandingGrip=0;
    float Reach=0;
    double Facade=43.;
    float SideStep=0;
    float UnderPhase=0,UnderWeight=0,WallEye=0;
    double BeamHeight=0.,StepReach=0.;
    bool bSill=false;
    FVector UnderEdge=FVector::ZeroVector;
    bool bUnder=false;
    FVector CornerCentre=FVector::ZeroVector;
    FVector CornerFace=FVector::ZeroVector;
    float Arc=0;
    bool Use();
    FString Hint() const;
    FVector2D Stick=FVector2D::ZeroVector;
    FVector Velocity=FVector::ZeroVector;
    int32 WetGrabs=0,WetReturns=0;
    bool bGrip=false;
    bool KeepClear() const{return !Wish.Held() && (bFending || bShoreward || bBank || bGrip || (bSlipIn && WaterTime<.36f));}
    int32 Entries=0,Breaths=0,Exits=0,WallGrabs=0,WallTops=0,Corners=0,Kicks=0,Slips=0,Ripples=0,BoatDeflections=0;
    double Swum=0.,Risen=0.,Along=0.;
    float SwimSpeed=0,Stroke=0;
    double ExtraRise=0.,LastSpray[4]{};
    FVector LastWet[4]{};
    bool bWet=false,bQuick=false,bGap=false;
    FVector Face=FVector::ForwardVector;
    bool bBank=false;
    bool FinishingStroke() const{return bShoreward;}
    FVector LandingLip() const{return Shore;}
    bool bClose=false;
    static bool InWater(const FVector& Where);
    static constexpr double Surface=-185.;
private:
    friend struct FRiverShoal;
    UPROPERTY() TObjectPtr<ARiverRunner> P;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Wake;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Rings;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Waves;
    double Birth[10]{};
    int32 Next=0;
    float WaterTime=0,Impact=0,ShoreTime=0,Cooldown=0,Scull=0,WashAge=0,Contact=0;
    double SwimStart=0,BoatPitch=0;
    float DriftYaw=0.f,EyeRetreat=1.f;
    double WaterView(const FVector& Head,const FVector& Eye) const;
    FVector Bank=FVector::ZeroVector,Shore=FVector::ZeroVector,Cliff=FVector::ZeroVector;
    bool bKicking=false,bSlipIn=false,bWading=false;
    double TurnStart=0.,TurnSpan=0.;
    float TurnAge=-1.f;
    bool bFromWater=false,bHeld=false,bEddy=false,bShoreward=false,bFending=false;
    FVector Intent() const;
    void Splash(FVector Where,float Scale,float Sound,FVector Force=FVector::ZeroVector);
    void RingsStep(float Dt);
    void Enter();
    bool FindGrip(FHitResult& Hit,FVector Dir,bool bSwimming) const;
    void Paddle(float Dt);
    FVector AvoidHulls(const FVector& From,FVector To,float Dt);
    bool FindBank(FVector Fwd,bool bReach=false);
    bool CanStand(const FVector& End) const;
    void Emerge();
    static constexpr float Brace=.137f;
    float HaulTime(float Elapsed) const;
    void StepOver(float Dt);
    void Scale(float Dt);
    void Release(bool bKick);
    bool Trace(FHitResult& H,const FVector& A,const FVector& B) const;
};
