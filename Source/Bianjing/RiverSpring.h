#pragma once

#include "CoreMinimal.h"

class ARiverEaves;
class URiverMotion;
class UProceduralMeshComponent;
class ARiverProbe;

// Four independent pastimes. The silken line, reed whistle and gold
// medallion travel with the player for the rest of the current outing.
struct FRiverSpring
{
    enum Stop : int32 { Reel, Pipes, Pitch, Kite, Count };
    void Open(ARiverEaves& Hall);
    void Welcome(ARiverEaves& Hall);
    void Tick(ARiverEaves& Hall,float Dt);
    bool Select(ARiverEaves& Hall,int Choice);
    void Close();
    void Hands(ARiverEaves& Hall,URiverMotion& Motion,float Weight);
    void Camera(const ARiverEaves& Hall,FVector& From,FVector& To,float& Lens)const;
    bool Won[Count]={};
    FTransform Frames[Count];
    static FTransform Frame(int I);
    int32 Kind=INDEX_NONE,Turns=0,Calls=0,Hits=0,Shots=0,Height=0,Tunes=0;
    int32 Drops=0,Slips=0;
    float FloatHeight=0.f,SpeakAfter=0.f;
    struct Fingers
    {
        float Left=0.f,Right=0.f,Thread=0.f,Arrow=0.f;
    };
    Fingers Grip(const URiverMotion& Body,float T)const;
private:
    friend class ARiverProbe;
    void Build(ARiverEaves& Hall);
    void DrawReel(float Act);
    void DrawPipe(float Act);
    void DrawArrow(float Act);
    void DrawKite(float Act);
    void Rest(int32 Place);
    void FlyCord(FVector Tie,float Act);
    void Flight(int I,double U);
    double Slack(float T)const;
    double Drift()const;
    int Wind(float T)const;
    float Rise(float T)const;
    int Singer()const;
    static FVector ArrowPath(double U,double Off);
    FVector Tip(float T)const;
    FVector Palm(int Side,float T)const;
    FVector Tail[2][18]={};
    FVector Past[2][18]={};
    float LastFrame=-1.f;
    bool bLine=false,bHold=false,bSpent=false,bDraw=false;
    float Action=-31.f,Call=-31.f,SoundAt=-31.f,LastSong=-31.f,LastSway=0.f;
    double Angle=0.,Offset=0.;
    int32 Turn=0,Answers=0,Tone=0,Round=0,Course=0;
    int32 Given=0;
    float VistaTime=0.f;
    FVector Paper=FVector::ZeroVector;
    FQuat Turned=FQuat::Identity;
    // The components are registered, and owned by the hall.
    UProceduralMeshComponent *Spindle=nullptr,*Crank=nullptr,*Threads=nullptr,*Bobbin=nullptr;
    UProceduralMeshComponent *Plugs[3]={},*Fan=nullptr,*Bird[3]={},*Plume[3][2]={};
    UProceduralMeshComponent *Shaft=nullptr,*Target=nullptr,*Roll=nullptr,*Sail=nullptr,*Wire=nullptr,*Braid=nullptr;
    UProceduralMeshComponent *Knot=nullptr,*Hoop=nullptr,*Tassel=nullptr;
};
