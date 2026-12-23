#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverSteel.generated.h"

class URiverMotion;
class ARiverRunner;
class UProceduralMeshComponent;

// Button presses are buffered independently of notify times. The sweep runs
// after skeletal evaluation using exactly the pose that is drawn on screen.
UCLASS()
class ARiverSteel final : public AActor
{
    GENERATED_BODY()
public:
    ARiverSteel();
    void Equip(ARiverRunner* OwnerRunner);
    void Attack();
    void Toggle();
    void Replace(const FString& Key);
    FString BladeId=TEXT("OldJian");
    double TipCm=99.1,RateFactor=1.;
    void Cancel();
    void Advance(float Dt);
    bool Pose(URiverMotion& Motion,float Dt);
    bool IsBusy() const;
    bool CanMove() const;
    bool IsDrawn()const;
    float Clasp() const;
    int32 Stage() const;
    bool IsSharp() const {return Live;}
    float Playhead() const {return At;}
    FVector Point(double AtCm) const;
    virtual void Tick(float Dt) override;

    int32 Uncovered=0,Returned=0,Started=0,Finished=0,Strokes=0,Combinations=0;
    int32 Impacts=0,HitFrames=0,LowCuts=0;
    double Reached=0.,BladeSpeed=0.,LatchError=0.;
    float Lens=0.f,Kick=0.f;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Sword;
    UProceduralMeshComponent* Sling() const{return Carrier.Get();}
private:
    enum class EPhase:uint8 { Packed,Drawing,Ready,Attacking,Returning };
    EPhase State=EPhase::Packed;
    struct FForm
    {
        FName Name;
        TArray<float> Path;
        float End=0,Chain=0,From=0,To=0;
        float Distance(float AtFrame) const;
    };
    FForm Forms[5];
    FVector Grip,Place,Edge,Axis;
    FTransform Last,Position;
    bool bLow=false,bFit=false,Live=false,bPast=false,bSounded=false,bPutAway=false,bOut=false;
    int32 Active=0,Queue=0;
    float At=0.f,Wait=0.f,StillTime=0.f,Pause=0.f,Age=0.f,Prev=0.f;
    UPROPERTY(Transient) TObjectPtr<ARiverRunner> Player;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Slipstream;
    UPROPERTY(Transient) TObjectPtr<UProceduralMeshComponent> Carrier;
    struct FWake { FVector Start,End; float Stamp; };
    TArray<FWake> Track;
    void Forge();
    void Ribbon();
    void Trace(const FTransform& A,const FTransform& B,float Dt);
    void Swing(int32 Which,float Offset=0.f);
    void Guard();
    void Draw();
    void Sheathe();
    bool Allowed() const;
    void Ring(FName Cue);
};
