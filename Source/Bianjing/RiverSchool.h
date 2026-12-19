#pragma once
#include "CoreMinimal.h"

class ARiverFair;
class ARiverRunner;
class URiverMotion;
class UStaticMeshComponent;
struct FResident;
struct FMinimalViewInfo;

// Keep one physical ball in play when joining or leaving a round.
// The start and end of each trajectory are timed to shoe contacts.
struct FRiverSchool
{
    struct FTurn
    {
        FTransform Ground;
        FVector Aim[2],Toe[2];
        double Cue=-6.;
        int32 Side=0;
    };
    ARiverFair* Fair=nullptr;
    FResident* Crew[4]{};
    UStaticMeshComponent* Ball=nullptr;
    FTurn Turn[5];
    TArray<int32> History;
    FQuat Angle=FQuat::Identity;
    FVector Axis=FVector::RightVector;
    FVector Start,End;
    double Carry=0.,Age=0.,Sent=0.,Meet=0.,Radius=9.4,Windup=32./60.,Take=74./60.,Rate=7.;
    double Latest=-6.,Prize=-6.,Dropped=-6.,Receive=-6.;
    int32 From=0,To=0,Next=0,Round=0;
    int32 Kicks=0,Victories=0,Returns=0,Offers=0,Misses=0,Bounces=0,Guests=0;
    bool bActive=false,bJoined=false,bTap=false,bCaught=false,bLost=false,bWon=false;
    bool Open(ARiverFair& Show);
    void Update(ARiverRunner& P,float Dt);
    void Enter(ARiverRunner& P);
    void Advance(ARiverRunner& P,float Dt);
    bool Spot(const ARiverRunner& P) const;
    FString Hint(const ARiverRunner& P) const;
    void Press(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    bool Perform(FResident& N,float Dt);
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    static const FVector Step;
private:
    void Roll(ARiverRunner& P,float Dt);
    void Launch(int32 Receiver,double Hold=0.);
    void Touch(ARiverRunner& P);
    int32 Pick(const ARiverRunner& P) const;
    int32 Child(int32 Kicker);
    bool Play(URiverMotion& M,int32 Actor,float Dt,FName& Movement) const;
    FVector Arc(double T) const;
    FQuat Spin(double T) const;
};
