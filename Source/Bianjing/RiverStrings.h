#pragma once
#include "CoreMinimal.h"
class ARiverFair;
class ARiverRunner;
class URiverMotion;
struct FResident;
struct FMinimalViewInfo;

// Joint positions and dimensions are shared with Tools/bian_strings.py.
// The game controller moves the suspension, never the captured pearl.
struct FRiverStrings
{
    static const FVector Step;
    bool Open(ARiverFair& Show);
    void Update(ARiverRunner& P,float Dt);
    bool Spot(const ARiverRunner& P) const;
    void Enter(ARiverRunner& P);
    void Press(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    FString Hint(const ARiverRunner& P) const;
    void Advance(ARiverRunner& P,float Dt);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    bool Perform(FResident& N,float Dt);
    bool Playing() const;
    bool Within() const;
    double Grasp(const ARiverRunner& P) const;
    ARiverFair* Showman=nullptr;
    FVector2D Aim=FVector2D::ZeroVector,Float=FVector2D::ZeroVector;
    FVector Beak=FVector::ZeroVector,Ball=FVector::ZeroVector;
    FVector Mark[2]{};
    double Clock=0.,Round=0.,Flip=0.,Tap=0.,Finish=0.,Distance=0.,Worst=0.;
    int32 Score=0,Miss=0,Tries=0,Turns=0,Sounds=0,Plays=0,Ever=0;
    bool bAim=false,bMove=false,bBite=false,bMarked=false,bEnded=false;
private:
    TArray<UStaticMeshComponent*> Parts;
    FVector2D Speed=FVector2D::ZeroVector,LastAim=FVector2D::ZeroVector,Offset=FVector2D::ZeroVector;
    FVector Origin=FVector::ZeroVector;
    FTransform Control=FTransform::Identity;
    double SinceMiss=0.,OldYaw=0.,Beat=0.;
    FVector2D Target() const;
    void Chime(FName Key,float Level);
    void Draw(bool Player,bool Holding);
    void Station(FVector2D Cursor,FVector2D Pearl,double Yaw,double Nod,double Time,double Tension);
    void Move(int32 Part,FVector Where,FRotator Angle=FRotator::ZeroRotator,FVector Size=FVector::OneVector);
    void Line(int32 Index,FVector From,FVector To);
};
