#pragma once
#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"

class ARiverRunner;
class ARiverFair;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;

struct FRiverShoal
{
    static constexpr int32 Count=7;
    static constexpr int32 Kernels=19;
    static const FVector Origin;
    struct FGrain
    {
        UStaticMeshComponent* Part=nullptr;
        FVector Point,Start,End;
        double Sent=0.,Travel=1.;
        bool bActive=false,bLanded=false;
        int32 Hungry=-1;
    };
    struct FFish
    {
        FVector At,Head;
        double Scale=1.,Yaw=0.,Speed=0.,Clock=0.,Phase=0.,Turn=0.,Pitch=0.,Last=-9.,Gap=0.,Jaw=0.;
        int32 Target=-1;
        int32 Meals=0;
        bool bDry=false;
        FVector Nose() const;
    };
    FFish Fish[Count];
    FGrain Bites[Kernels];
    UProceduralMeshComponent* School=nullptr;
    UMaterialInstanceDynamic* Water=nullptr;
    FVector Center;
    double Age=0.,Start=-7.,First=-7.,Last=-7.,WaterClock=0.,Accumulated=0.;
    int32 Fed=0,Eaten=0,Sinks=0,Flashes=0,Splashes=0,Dispersed=0;
    int32 Strong=-1,Strike=-1,Deflections=0,Swallows=0;
    double Overlap=0.,LastSip=-9.,LastSplash=-9.;
    double MaxSpeed=0.,MaxRise=0.,Best=100.,Worst=0.,Nearest=999.;
    bool bVisible=false,bVerso=false;
    bool Open(ARiverFair& Fair);
    void Scatter(FVector Where,FVector Landing,int32 Round);
    void Advance(ARiverRunner& P,double Dt);
    void Show(ARiverRunner& P,bool Watching);
    double Level(const FVector& At) const;
private:
    struct FJoint
    {
        FVector3f P,N;
        float Sweep,Flutter,Lip;
        int32 Bone;
    };
    TArray<FJoint> Template;
    TArray<FVector> Vertices,Normals;
    TArray<int32> Faces;
    TArray<FVector2D> Ink;
    TArray<FLinearColor> Scales;
    TArray<FProcMeshTangent> Thread;
    void Serve(ARiverRunner& P);
    void Roam(ARiverRunner& P,double Dt);
    void Separate();
    void Bend(int32 Index);
    void Skin(ARiverRunner& P,bool FirstFrame);
    void Circle(ARiverRunner& P,FVector Point,float Size,float Noise);
};
