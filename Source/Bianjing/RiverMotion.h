#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "RiverContact.h"
#include "RiverUtterance.h"
#include "RiverMotion.generated.h"

class UAnimSequence;

// Each actor owns its two playheads. Clips and compressed tracks are shared.
UCLASS(Transient)
class URiverMotion : public UAnimInstance
{
    GENERATED_BODY()
public:
    void LoadLibrary(const FString& Name,const TArray<FName>& Moves);
    void Pose(FName Move,float Dt,float Rate=1.f,float Fade=.17f,float Phase=-1.f);
    // Distances in cm. All travel tracks begin on the same support foot.
    void Travel(float Dt,float Distance,float Speed);
    float Nominal(FName Clip) const;
    float StairPace(float Dt,float Normal);
    float Rise=0.f,Trot=0.f,Stones=0.f;
    float StairWeight() const { return bTravelling?FMath::SmoothStep(.0f,1.f,Stones):0.f; }
    bool bFlow=false,bStrideContact=false,bTravelling=false;
    float NormalizedStep=0.f,StepRate=0.f,CycleMix=0.f,HandRest=0.f,HandTension=0.f;
    float FootOffset=.245f,GaitSpeed=0;
    uint32 Transition=0;
    bool bTraveller=false,bLeftLead=false,bSmall=false;
    // Ground height in mesh space as a function of lateral and forward
    // distance. Set only by street walkers, never mounted or performing.
    FVector WalkPlane=FVector::ZeroVector;
    FString ShoeName;
    bool bLane=false,bLaneMove=false;
    FRiverContact Hands[2];
    FRiverUtterance Reply;
    float WristGuard=0.f;
    // Component yaw/pitch offsets in degrees. The eye material resolves
    // the remaining gaze against the animated head, not the capsule.
    FVector2D Attention=FVector2D::ZeroVector;
    // Only used by a visitor turning from a book or shrine. Signed arc in
    // degrees and fraction of the turn covered, shared with the leg solver.
    FVector2D Greeting=FVector2D::ZeroVector;
    void Look(const FVector& World,float Strength,float Dt);
    TMap<FName,float> Pace;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> CycleB;
    bool Ready(FName Move) const {return Library.FindRef(Move)!=nullptr;}
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
    virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;

    UPROPERTY(Transient) TMap<FName,TObjectPtr<UAnimSequence>> Library;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Live;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Previous;
    float LiveTime=0,OldTime=0,LiveRate=1,OldRate=1,Blend=1,FadeTime=.17f,StartPhase=0;
    FName State;
    bool bCanopy=false;
    float CanopyTime=0.f;
};
