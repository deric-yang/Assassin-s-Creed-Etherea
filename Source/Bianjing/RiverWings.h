#pragma once

#include "CoreMinimal.h"

class ARiverLights;
class ARiverRunner;
class UInstancedStaticMeshComponent;
class UAudioComponent;
class USoundBase;
class UPointLightComponent;
struct FMinimalViewInfo;

// The frame table has 20 * 14 world transforms and one camera row. The last
// column is scale for birds and a cut number for cameras. Distances in the
// first three columns are centimetres except in the two camera positions.
struct FPaperKey
{
    float M[8];
    FVector V(int32 I=0) const {return FVector(M[I],M[I+1],M[I+2]);}
    FTransform Transform() const {return FTransform(FQuat(M[3],M[4],M[5],M[6]).GetNormalized(),V(),FVector(M[7]));}
};
struct FPaperBatch
{
    TWeakObjectPtr<UInstancedStaticMeshComponent> Paper;
    TArray<int32> Indices;
    TArray<FTransform> Live;
    bool Draw();
};
struct FRiverWings
{
    void Install(ARiverLights& Stage);
    void Begin(ARiverRunner& Watcher,double Time);
    void Advance(double Time);
    void Leave(ARiverRunner& Watcher);
    void Camera(FMinimalViewInfo& View) const;
    void Lights(double Time);
    void Flight(float Time);
    void ShowBirds(bool bShow);
    void ShowWake(float Time);
    FTransform Sample(int32 Piece,double At) const;
    static constexpr int32 Birds=20,Parts=14,Rate=30,Span=38,Stride=Birds*Parts+1,Frames=Span*Rate+1;
    static constexpr float Start=4.58f;
    bool bReady=false,bVisible=false,bWatching=false,bOpen=false;
    double Epoch=-1.,RibbonEpoch=-1.;
    int32 Plays=0,Exits=0,Endings=0,Cut=-1,BeatMask=0,PoseTicks=0,Seen=0,Shine=0;
    int32 CueCount=0;
    float Now=0.f;
    TArray<FPaperKey> Samples;
    TArray<FPaperBatch> Groups;
    TArray<FVector4> Lamps;
    TArray<double> Wake;
    FPaperBatch Water,Flecks;
    TArray<TWeakObjectPtr<UPointLightComponent>> Flares;
    TWeakObjectPtr<ARiverRunner> Guest;
    TWeakObjectPtr<USoundBase> Score;
    TWeakObjectPtr<UAudioComponent> Playback;
};
