#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverWard.generated.h"

class ARiverRunner;
class URiverMotion;
class URiverOutrider;
class USkeletalMeshComponent;
class UProceduralMeshComponent;
class UCapsuleComponent;
struct FResident;

enum class EGateArm : uint8 { Spear,Sword,Lantern,Sabre };
class UPointLightComponent;
class UStaticMeshComponent;
struct FSentry
{
    USkeletalMeshComponent* Body=nullptr;
    URiverMotion* Motion=nullptr;
    UProceduralMeshComponent* Pole=nullptr;
    UCapsuleComponent* Hull=nullptr;
    UProceduralMeshComponent* Shield=nullptr;
    UStaticMeshComponent* Lamp=nullptr;
    UPointLightComponent* Ember=nullptr;
    EGateArm Style=EGateArm::Spear;
    FName Rest="Sentry",March="Patrol",Check="Brace";
    double Sway=0.,Rate=0.,Pace=0.;
    FVector From,To,Here;
    double Facing=0.,Yaw=0.,Beat=0.,Watch=0.,Walk=0.,Turn=0.,Span=0.,Breath=0.,Talk=0.;
    float Pose=0.f,Speed=0.f;
    int32 Way=1,Steps=0;
    bool bRaised=false;
    FVector LastStep=FVector::ZeroVector,Post=FVector::ZeroVector;
    double HomeYaw=0.,Alert=0.;
    int32 Company=INDEX_NONE;
    bool bReturning=false;
};
struct FWatchCompany
{
    FVector Axis=FVector::ZeroVector;
    int32 First=0,Way=1,Turns=0;
    double Travel=0.,Length=0.,Wait=0.,Speed=0.,Pace=0.;
};
struct FFlight
{
    FVector Home,Offset,Seen,Arm;
    double Time=0.,Origin=0.,Delay=0.,Hold=0.,Cover=0.,Tilt=0.,Speed=0.,Motion=0.,Yaw=0.;
    int32 Side=0;
    bool Paired=false,Frozen=false,Counted=false;
    FName Old;
};
UCLASS()
class ARiverWard final : public AActor
{
    GENERATED_BODY()
public:
    ARiverWard();
    friend class ARiverProbe;
    friend class URiverOutrider;
    UPROPERTY(Transient) TObjectPtr<URiverOutrider> Mounted;
    void Muster(ARiverRunner& Hero);
    void Warn();
    void Alarm(const FVector& Store);
    int32 Alarms=0,Incensed=0;
    double Pursuit=0.;
    TArray<FWatchCompany> Companies;
    virtual void Tick(float Dt) override;
    bool Shying(int32 I)const;
    bool React(FResident& N,int32 I,float Dt);
    bool InAlarm()const{return LastDanger>0.;}
    bool FamilyStop(int32 I) const;
    int32 Orders=0,Raised=0,Swings=0,Saw=0,Frightened=0,Voices=0,Escorted=0,Shielded=0;
    double Patrolled=0.,Retreated=0.;
    TArray<FSentry> Sentinels;
    TMap<int32,FFlight> Flights;
private:
    UPROPERTY(Transient) TObjectPtr<ARiverRunner> Player;
    FRandomStream Seed{49206};
    double Clock=0.,LastDanger=0.,NextCall=0.,LastScare=0.;
    int32 Previous=-1,LastFright=-1;
    void Arm(FVector From,double Heading,FVector To=FVector::ZeroVector,EGateArm Style=EGateArm::Spear);
    double NextAlarm=0.,CallDelay=0.;
    int32 WhoCalls=INDEX_NONE;
    void File(const FVector& From,const FVector& To,double HalfWidth,float Speed,double First);
    void MarchFiles(float Dt);
    bool Intercept(FSentry& S,float Dt);
    void Walk(FSentry& S,float Dt,int32 I);
    void Voice(int32 Cue,const FVector& At,const FString& Name);
    bool Clear(const FVector& A,const FVector& B)const;
    void RunAway(FVector At,bool OnDuty);
    void Escape(float Dt);
};
