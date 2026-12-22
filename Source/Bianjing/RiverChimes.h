#pragma once

#include "CoreMinimal.h"

class ARiverEaves;
class UProceduralMeshComponent;
class UPointLightComponent;
class URiverMotion;

// The potter, the three bowls and the paper lantern share one four-note air.
// All prop components are instance components owned by the street actor.
struct FRiverChimes
{
    void Open(ARiverEaves& Hall);
    void Welcome(ARiverEaves& Hall);
    bool Pick(ARiverEaves& Hall,int32 Which);
    void Tick(ARiverEaves& Hall,float Dt);
    void Hands(ARiverEaves& Hall,URiverMotion& Motion,float Weight);
    void Close();
    int32 Note(int32 Step)const;
    bool Solved=false,Heard=false,Returned=false;
    int32 Strikes=0,Prompts=0,Completed=0,Missed=0;
    double Error=0.;
    float Wheel=0.f;
private:
    FString Score(int32 Count)const;
    void Ring(ARiverEaves& Hall,int32 Key,bool Lesson);
    int32 Tune=0,Streak=0,Preview=0,Strike=INDEX_NONE,Spin=1;
    float Time=0.f,Since=-5.f,Next=-5.f,Rate=0.f,Show=0.f;
    float Ripple[3]={-5.f,-5.f,-5.f};
    bool Struck=false,Teaching=false;
    TArray<int32> Pending;
    UProceduralMeshComponent* Batons[2]={};
    UProceduralMeshComponent* Hammers[3]={};
    UProceduralMeshComponent* Dishes[3]={};
    UProceduralMeshComponent* Rings[3]={};
    UProceduralMeshComponent* Band=nullptr;
    UProceduralMeshComponent* Second=nullptr;
    UProceduralMeshComponent* Charm=nullptr;
    UPointLightComponent* Flame=nullptr;
};
