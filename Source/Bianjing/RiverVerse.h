#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
class UProceduralMeshComponent;

// The same stone rill drives the mesh, camera and interaction. No invisible
// walk targets or teleporting the player to the next writer.
struct FRiverVerse
{
    enum Phase:int32 {First,Drifting,Third,Returning,Read};
    void Open(ARiverEaves& H);
    void Welcome(ARiverEaves& H);
    bool Choose(ARiverEaves& H,int Which);
    void Tick(ARiverEaves& H);
    void Close();
    void Camera(const ARiverEaves& H,FVector& Eye,FVector& Aim,float& Fov)const;
    static FString Stanza(int Id);
    static FString Title(int Id);
    float Back()const;
    Phase State=First;
    TWeakObjectPtr<UProceduralMeshComponent> Cup,Letter;
    double Travel=0.;
    FVector Centre=FVector::ZeroVector;
    int FirstLine=0,LastLine=0;
    TArray<double> Ranges;
    TArray<FVector> Line;
private:
    float Sent=0.f;
    bool bAdded=false;
    void Rest(float Age);
    void Arrive(ARiverEaves& H);
    double At(int Stop)const;
    FVector ReadPoint(double Distance)const;
};
