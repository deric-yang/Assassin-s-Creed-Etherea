#pragma once
#include "CoreMinimal.h"

class ARiverCrowd;
class ARiverRunner;
struct FResident;

struct FLinkPose
{
    FVector Wrist=FVector::ZeroVector;
    FVector Pole=FVector::ZeroVector;
    FVector Offset=FVector::ZeroVector;
    FQuat Palm=FQuat::Identity;
};
struct FCompanion
{
    FLinkPose Fit,Offer;
    double Span=0.;
    int32 Group=INDEX_NONE;
    float Weight=0.f,Curl=-1.f;
    float Pace=0.f;
    bool bLead=false;
    FVector Sway=FVector::ZeroVector;
};
struct FHandInHand
{
    struct FSample
    {
        FVector2D XY[2];
        double Heading[2];
        FName Action[2];
        float Held;
    };
    int32 Member[2]{};
    TArray<FSample> Steps;
    double Phase=0,Speed=1,Age=0;
    float Waiting=0.f;
    int32 Stops=0,Laps=0,Joined=0;
    bool bBlocked=false;
    double TrafficWait=0.;
    FSample At(double Cursor) const;
};
struct FRiverKin
{
    int32 Total=0,Voices=0;
    double Hz=30.;
    TArray<FHandInHand> Pairs;
    void Start(ARiverCrowd& C);
    void Advance(ARiverCrowd& C,ARiverRunner& P,float Dt);
    bool Place(FResident& N,float Dt) const;
};
