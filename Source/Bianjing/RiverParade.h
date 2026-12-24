#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

class ARiverRunner;
class ARiverFair;
class URiverMotion;
struct FResident;
struct FMinimalViewInfo;
class UStaticMeshComponent;
class USkeletalMeshComponent;

struct FRiverLion
{
    struct FPulse
    {
        FQuat Q=FQuat::Identity;
        FVector Head{},High{},Low{},Rear{},Back{},Loop{},Belt{},Staff{},Ball{};
        double Mouth=0,Ear=0,Gaze=0,Eye[2]{};
        FPulse Blend(const FPulse& Next,double T) const;
    };
    struct FStick
    {
        UStaticMeshComponent* Mesh=nullptr;
        FTransform Rack;
        bool bOut=false;
        void Fetch(USkeletalMeshComponent* Body,int32 Side,bool Carry);
    };
    using FPart=UStaticMeshComponent*;
    static constexpr double Run=11.5;
    static constexpr double Take=61./60.;
    static constexpr double Stick=43./60.;
    static constexpr double Strike=22./60.;
    static const FVector Step;
    static const FVector Drum;
    static const FVector Staves;
    static const FVector Focus;
    static const float Face;
    ARiverFair* Fair=nullptr;
    FPart Mask=nullptr,Jaw=nullptr,Fringe=nullptr,Curl=nullptr;
    FPart Eyes[2]{},Lids[2]{},Leaves[2]{},Reed=nullptr,Pearl=nullptr;
    FPart Visitors=nullptr,Host=nullptr;
    FStick StickSet[2][2];
    FResident* Crew[4]{};
    UProceduralMeshComponent* Coat=nullptr;
    TArray<FPulse> Sequence;
    // Frame, hoop and the five pattern dimensions (hundredths of a cm).
    static constexpr int32 Rails=41;
    TArray<int16> Pattern;
    int32 HoopKey=0;
    double HoopBias=0.;
    FPulse Now;
    FTransform Origin{Focus};
    FVector TailShift=FVector::ZeroVector;
    int32 Invitations=0,Guests=0,Thumps=0,Played=0,Heard=0,Turns=0,Dances=0,Drumbeats=0;
    double Performance=0.,Previous=0.,ShowTime=0.,StartAt=0.,Age=0.,Gaze=0.,Rattle=0.;
    double Stroke=-2.,LeadTime=0.,Still=0.,Next=0.;
    bool Active=false,bRunning=false,bSeen=false,bYield=false,bQueued=false,bBeat=false,bLeft=false,bShout=false;
    int32 Bar=0;
    FName BeatName;
    double BeatPhase=0.;
    TArray<FVector> Vertices,Normals;
    TArray<FVector2D> Tex;
    FLinearColor Dye=FLinearColor::White;
    TArray<FLinearColor> Tint;
    TArray<int32> Indices;
    TArray<FProcMeshTangent> Thread;
    double Highest=0.,Deepest=1.e5,MaxEdge=0.;
    bool Open(ARiverFair& Parent);
    bool Spot(const ARiverRunner& P) const;
    void Enter(ARiverRunner& P);
    void Advance(ARiverRunner& P,float Dt);
    void Update(ARiverRunner& P,float Dt);
    void Press(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    void Return(ARiverRunner& P);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt);
    bool Perform(FResident& N,float Dt);
    bool Taut(const ARiverRunner& P) const;
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const;
    FString Hint(const ARiverRunner& P) const;
    void BeginDrum(ARiverRunner& P);
    void StartDance(ARiverRunner& P);
    void Music(ARiverRunner& P);
    void Place(double T,double Clock);
    void Drape(double Clock);
};

// The school shares the two body takes and the fitted silk pattern with
// the Wu brothers. Only the locations, head paint and blocking change.
struct FRiverTroupe
{
    struct FPlayer
    {
        USkeletalMeshComponent* Body=nullptr;
        URiverMotion* Motion=nullptr;
        bool Prepare(ARiverFair& Owner,int32 Copy,const TArray<FName>& Moves,FVector Ground,float Heading);
    };
    struct FDouble
    {
        FRiverLion Rig;
        FPlayer Step[2];
    };
    FDouble Pair[3];
    FPlayer Beats[2];
    TArray<FPlayer> Gallery;
    bool Awake=false,Ready=false,Failed=false;
    double Clock=0.;
    double Last=-1.;
    int32 Flights=0,Drums=0;
    float Applause=0.f;
    bool Greeted=false;
    bool Open(ARiverFair& Owner);
    void Update(ARiverFair& Owner,ARiverRunner& P,float Dt);
};
