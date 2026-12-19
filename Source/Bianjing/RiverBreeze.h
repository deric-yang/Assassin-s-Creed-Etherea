#pragma once
#include "CoreMinimal.h"

class ARiverCrowd;
class ARiverRunner;
class UStaticMeshComponent;
struct FResident;

// Models are components registered on the crowd and parented to the right
// palm. HiddenInGame is independent of the street's visibility culling.
struct FRiverBreeze
{
    struct FToy
    {
        int32 Young=INDEX_NONE,Older=INDEX_NONE;
        UStaticMeshComponent* Shell=nullptr;
        UStaticMeshComponent* Base=nullptr;
        UStaticMeshComponent* Turn=nullptr;
        UStaticMeshComponent* Tip=nullptr;
        UStaticMeshComponent* Eye[2]={nullptr,nullptr};
        bool bReady=false;
    };
    FToy Toys[4];
    int32 Ready=0,Kind=INDEX_NONE,Calls=0,Blows=0,Replies=0,Departures=0;
    double Age=0.,Gust=-1.,End=-1.,Mix=0.,Dip=0.;
    bool bPressed=false,bSaid=false,bPaid=false;
    FVector Target=FVector::ZeroVector;
    void Open(ARiverCrowd& C);
    static int32 Child(int32 I){return 224+2*I;}
    bool Active() const {return Kind!=INDEX_NONE;}
    bool With(int32 I) const;
    int32 Nearby(const ARiverCrowd& C,const ARiverRunner& P) const;
    FString Prompt(const ARiverCrowd& C,const ARiverRunner& P) const;
    bool Begin(ARiverCrowd& C,ARiverRunner& P);
    bool Press();
    void Exit(ARiverCrowd& C);
    void Reset();
    void Step(ARiverCrowd& C,ARiverRunner& P,float Dt);
    void Pose(FResident& N,int32 I) const;
    FVector Look(const FVector& Other,int32 I) const;
    void Frame(const ARiverCrowd& C,FVector& Where,FVector& Aim,double& Span,double Aspect) const;
    double DetailWeight() const;
    FVector Stone() const;
    // An optional polar path for visits that pass a stall or begin
    // directly behind the speakers. Anchored once, even if the pair
    // turn or the visitor releases the interaction early.
    struct FArrival
    {
        FVector Pivot=FVector::ZeroVector;
        double Yaw=0.,Bend=0.,Push=0.,Rise=0.,Power=1.,Time=0.;
        bool On() const { return Time>0.; }
        FVector View(FVector From,FVector To,double T) const;
    } Arrival;
    void PlanArrival(ARiverCrowd& C);
    static double ArcEase(double T);
    static double PostRoom(const FVector& From,const FVector& Face);
    static const TCHAR* Action(int32 I);
    static const TCHAR* Word(int32 I);
private:
    void Play(FToy& Toy);
};
