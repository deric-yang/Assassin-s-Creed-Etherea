#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "RiverWayfare.generated.h"

class ARiverRunner;
class UTexture2D;
struct FInputKeyEventArgs;

// A map transaction belongs to the local traveller. Discovery remains
// authoritative on the actual signal, tower, gate or courtyard actor.
UCLASS(Transient)
class URiverWayfare final : public UActorComponent
{
    GENERATED_BODY()
public:
    static bool Unlocked(const ARiverRunner& P,int32 Page);
    static bool Request(ARiverRunner& P,int32 Page);
    static bool Key(ARiverRunner& P,const FInputKeyEventArgs& Input);
    static URiverWayfare* Current(const ARiverRunner& P);
    void Advance(ARiverRunner& P,float Dt);
    void Choose(ARiverRunner& P,bool Go);
    void Forget();
    int32 Button(const FVector2D& Size,FVector2D Point)const;
    bool Moving() const{return Time>=0.f;}
    bool Arrived() const{return bTried && Failure.IsEmpty();}
    float Curtain() const;
    FString Destination,Fact,Source,Failure;
    UPROPERTY(Transient) TObjectPtr<UTexture2D> Picture;
    int32 Page=INDEX_NONE,Hover=0,Focus=1,Departures=0;
    float Time=-1.f,Finish=4.45f;
private:
    bool bTried=false;
    float Hold=0.f;
    int32 Pressed=0,NextNote=INDEX_NONE;
    void Cross(ARiverRunner& P);
    void Aim(ARiverRunner& P);
};
