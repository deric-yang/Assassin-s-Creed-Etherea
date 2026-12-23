#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
class UProceduralMeshComponent;
namespace River { struct FHandwork; }

// Three separate carved wells inside the Abbey. Only the completed
// listening wheel is a lasting possession. The puzzle never consumes it.
struct FRiverListening
{
    static void Carve(River::FHandwork& Work,int32 Design,bool Portable,int32 Chamber=INDEX_NONE);
    static FVector Centre(int32 Index);
    void Open(ARiverEaves& Hall);
    void Begin(ARiverEaves& Hall);
    bool Choose(ARiverEaves& Hall,int32 Button);
    void Step(ARiverEaves& Hall,float Dt);
    void Camera(const ARiverEaves& Hall,FVector& From,FVector& To,float& Fov)const;
    UProceduralMeshComponent* Roundels[3]={};
    int32 Sheet=0;
    double Travel=0.;
    bool bRead=false;
    bool Busy()const{return Travel<Duration;}
private:
    void Describe(ARiverEaves& Hall)const;
    FVector FromCentre=FVector::ZeroVector;
    double Duration=0.,Delay=0.,Entered=0.;
    double Angle[3]={};
    double Kick=10.;
    int32 Last=INDEX_NONE;
    bool bOpen=false;
};
