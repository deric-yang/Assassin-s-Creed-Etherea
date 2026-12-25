#pragma once
#include "CoreMinimal.h"
#include "RiverSpring.h"

class ARiverRunner;
class ARiverFair;
class URiverMotion;
class UStaticMeshComponent;
class UProceduralMeshComponent;
struct FMinimalViewInfo;

// In one scene the serving pieces must stay where they were left while the
// other two counters continue to be dressed. Idle counters never tick.
struct FRiverSupper
{
    enum ECounter : int8 { Away=-1, Inn, Wheat, Medicine, Total };
    enum EStep : uint8 { Approach, Ready, Tipping, Pulling, Fold, Shift, Righting, Reset, Wrapping, Served, Stop };
    ECounter At=Away;
    EStep Step=Approach;
    bool Open(ARiverFair& Show);
    ECounter Find(const ARiverRunner& P)const;
    FString Prompt(const ARiverRunner& P)const;
    void Begin(ARiverRunner& P);
    void Press(ARiverRunner& P);
    void Release(ARiverRunner& P);
    void Choose(ARiverRunner& P,int32 Change);
    void Advance(ARiverRunner& P,float Dt);
    void Pose(ARiverRunner& P,URiverMotion& M,float Dt)const;
    FRiverSpring::Fingers Grip(const URiverMotion& M)const;
    void Frame(const ARiverRunner& P,FMinimalViewInfo& Out)const;
    void Leave(ARiverRunner& P);
    void Close(ARiverRunner& P,bool Failed);
    FVector Mark(ECounter K)const;
    double Angle(ECounter K)const;
    FVector World(FVector Point)const;
    bool Active()const{return At!=Away;}
    double Since()const{return FMath::Max(0.,T-Stamp);}
    bool Balanced()const;
    bool Enough()const;
    static constexpr double Lower=.62,Upper=.84;
    static constexpr int32 Capacity=6;
    double T=0.,Fill=0.,Draw=0.,Tilt=0.;
    int32 FoldCount=0,Need=0,Load=0;
    int32 Finished[Total]{},Awards=0,Quits=0,Spills=0,Short=0,Unlevel=0,Motions=0;
    bool Broad=true,NewFind=false;
    FString Feedback;
    double Until=0.;
    FVector Touch(int32 Hand)const;
    double Lift()const;

private:
    using FBlock=UStaticMeshComponent*;
    ARiverFair* Host=nullptr;
    FTransform Desk[Total];
    FBlock Kettle=nullptr,Broth=nullptr,Bowls[2][2]{};
    FBlock Beam=nullptr,Platters[2]{},Mass[Capacity]{},Peels[Capacity]{},Parcel=nullptr;
    UProceduralMeshComponent* Stream=nullptr;
    UProceduralMeshComponent* Dough=nullptr;
    UProceduralMeshComponent* Heat=nullptr;
    double Stamp=0.,BeginDraw=0.,BeginFill=0.,Rate=0.,LastSound=-10.,StopLift=0.,StopRoll=0.;
    int32 Delta=0,Queued=0;
    bool Tap=false,EndAtRest=false;
    bool WasServed=false;
    void Next(EStep S){Step=S;Stamp=T;}
    void Say(const FString& Text,double Duration=1.85);
    void Set(ECounter K);
    void Serve(ARiverRunner& P);
    void Change(ARiverRunner& P,int32 Sign);
    void Animate();
    void Pour();
    void Stretch();
    void Weigh();
    void Warm();
    void Sound(ARiverRunner& P,FName Key,float Gain);
    double Roll()const;
    FVector DoughEnd(int32 Side)const;
    FVector Tray(int32 Side)const;
    FVector Peg(int32 Index,bool Spice)const;
    FVector Travelling()const;
    FTransform Jug()const;
};
