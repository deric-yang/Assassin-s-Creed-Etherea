#pragma once

#include "CoreMinimal.h"
#include "RiverCourt.generated.h"

class ARiverCrowd;
class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
struct FResident;
struct FMinimalViewInfo;

enum class EBallPlay : uint8 { Rally, Gather, Serve, Keep, Shoot, Rebound, Return, Close };

struct FCourtFlight
{
    int32 From=173,To=174;
    EBallPlay Play=EBallPlay::Rally;
    FVector Start=FVector::ZeroVector,End=FVector::ZeroVector;
    double Age=0,Span=1,TestAt=2;
    bool bChecked=false,bDrive=false,bAttempt=false;
    double Left() const {return Span-Age;}
    FVector At(double Elapsed) const;
};

UCLASS()
class URiverCourt final : public UObject
{
    GENERATED_BODY()
public:
    void Open(ARiverCrowd& Owner);
    void Step(ARiverRunner& P,const FVector& View,float Dt);
    void Animate(FResident& N,float Dt);
    bool Support(const FResident& N) const;
    bool Offer(const ARiverRunner& P) const;
    bool Enter(ARiverRunner& P);
    void Strike(ARiverRunner& P);
    void Withdraw(ARiverRunner& P,bool bScore=false);
    void Release(ARiverRunner& P,bool bReset);
    void Travel(ARiverRunner& P,float Dt);
    void Camera(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    void Player(ARiverRunner& P,URiverMotion* M,float Dt) const;
    FResident* Find(int32 Key) const;
    FVector Foot(int32 Serial) const;
    FVector Position(int32 Serial) const;
    bool Ready() const {return bComplete;}
    bool CanStrike() const {return bActive && !bLeaving && !bDone && !bLocked && !bAfterTouch && Flight.Play==EBallPlay::Keep;}
    bool IsPlayer(int32 Serial) const {return Serial>=173 && Serial<=178;}
    double TargetPhase() const {return 1.-.212/Flight.Span;}
    double Window() const {return Shots==0?.177:(Shots==1?.151:.126);}
    double Bead() const {return bLocked?LockedAt:Flight.Age/Flight.Span;}
    int32 Attempts=0,Matches=0,LeftEarly=0,Best=0,Goals=0,Bounces=0,MatchesWon=0;
    int32 Tally=0,Shots=0,Score=0,Keeps=0,Rallies=0,Toes=0,Handovers=0;
    int32 ScoreSilks=0;
    bool bActive=false,bVisible=false,bLocked=false,bLeaving=false,bDone=false;
    bool bHit=false,bSettled=false,bAfterTouch=false;
    double ResultAge=30.,MissCm=0.,PulseAge=30.;
    double ExitTime=0.,Delay=0.,StrideTime=0.,Clock=0.,MaxStep=0.;
    FVector BallAt=FVector::ZeroVector;
    FCourtFlight Flight;
    UPROPERTY() TObjectPtr<ARiverCrowd> Crowd;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Ball;
private:
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Silks;
    bool bComplete=false;
    double Remainder=0;
    double LockedAt=0,FinalAge=0,CrowdAge=30.,SparkAge[3]={8.,8.,8.};
    double SideStep=0,Unload=0,TimeOff=0;
    float TurnIn=0;
    FVector StepOut=FVector::ZeroVector;
    FRotator Before=FRotator::ZeroRotator;
    int32 LastScore=0,Relay=0,LastContact=0;
    TMap<int32,int32> Players;
    FQuat Turn=FQuat::Identity;
    FVector Axis=FVector::RightVector;
    void Send(int32 From,int32 To,EBallPlay Play,double Seconds,bool Drive=false);
    void Volley(ARiverRunner& P);
    void Resolve(ARiverRunner& P);
    void Exchange(ARiverRunner& P);
    void Rally(int32 From);
    void UpdateSilks();
    void PlayCue(ARiverRunner& P,FName Cue,FVector World,float Gain);
    void Call(ARiverRunner& P,int32 Serial);
    void Tempo(URiverMotion* M,int32 Serial,float Dt) const;
};
