#pragma once

#include "CoreMinimal.h"
class ARiverEaves;
class UMaterialParameterCollection;
class UProceduralMeshComponent;
class URiverMotion;

// Local X goes out onto the water, +Y is the operator's right. Both
// stations use metre marks in the survey and centimetres in scene space.
struct FRiverHarvest
{
    void Open(ARiverEaves& Hall);
    void Tick(ARiverEaves& Hall,float Dt);
    void Welcome(ARiverEaves& Hall);
    bool Select(ARiverEaves& Hall,int32 Option);
    void Close(const ARiverEaves& Hall);
    void Hands(const ARiverEaves& Hall,URiverMotion& M,float Weight);
    void Camera(const ARiverEaves& Hall,FVector& From,FVector& To,float& Lens)const;
    static FVector Handhold(bool North,int I,float Stroke);
    // Journey state survives leaving the two mechanisms.
    bool Watered=false,Released=false,Returned=false;
    int32 Pulls=0,Misses=0,Hauls=0,Showers=0,Report=0;
    float Water=0.f,Lift=0.f,Turn=0.f,Pour=0.f,Quick=0.f;
    float Crank[2]={0,0};
    bool InTime=false;
    float Press=0.f;
    FVector Step=FVector::ZeroVector,Foot=FVector::ZeroVector,Follow=FVector::ZeroVector,Trail=FVector::ZeroVector;
private:
    TWeakObjectPtr<UMaterialParameterCollection> Furrow;
    friend class ARiverProbe;
    void Crop(ARiverEaves& Hall,float Dt);
    bool Started=false,WasActive=false;
    // All components are instance components owned by ARiverEaves.
    UProceduralMeshComponent* Handle[2]={};
    UProceduralMeshComponent* Grip[2]={};
    void Animate();
    UProceduralMeshComponent* Rotor=nullptr;
    UProceduralMeshComponent* Spout=nullptr;
    UProceduralMeshComponent* Sheet=nullptr;
    UProceduralMeshComponent* Foam=nullptr;
    UProceduralMeshComponent* Basket=nullptr;
    UProceduralMeshComponent* Whistle=nullptr;
    UProceduralMeshComponent* Rig=nullptr;
    UProceduralMeshComponent* Catch[4]={};
    UProceduralMeshComponent* Float[4]={};
    UProceduralMeshComponent* Thread=nullptr;
    enum class Reach:uint8{Fishing,Raising,Inspect,Lowering};
    Reach Stage=Reach::Fishing;
    float Time=0.f,Speed=4.f,Stir=-20.f,Dawn=-20.f,Show=-20.f;
    float Last[2]={-9.f,-9.f};
    float Fall=0.f,BeatAt=0.f,SignTime=-20.f;
    float Dropped=-20.f,Surge=-20.f,Panel=-20.f;
    int32 Primed=0;
    bool Landed=false,Priming=false,Bedded=false;
    void Pass(ARiverEaves& Hall,float Dt);
    void Reel(ARiverEaves& Hall,float Dt);
    void Raise(ARiverEaves& Hall,bool CatchIt);
    void Lower();
    void Splash(ARiverEaves& Hall,bool North,FVector P,float Size,bool Large=false);
    void DrawNet(float Travel);
    void DrawTrough();
};
