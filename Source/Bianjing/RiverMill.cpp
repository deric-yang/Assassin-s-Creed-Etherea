#include "RiverMill.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "EngineUtils.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Controller.h"
#include "Camera/CameraTypes.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

namespace
{
    const FVector Stance(-5372.5,2993.9,135.4);
    const FRotator North(0.,-90.,0.);
    constexpr float Approach=.62f;
    constexpr float PullTime=3.2f;
    constexpr float Shift=86.f;
    constexpr float Draw=29.6f;
}

ARiverMill::ARiverMill()
{
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Mill"));
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
}
void ARiverMill::BeginPlay()
{
    Super::BeginPlay();
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        if(It->ActorHasTag("Race_CornWheel"))Wheel=Part;
        if(It->ActorHasTag("Race_Hoist"))Windlass=Part;
        if(It->ActorHasTag("Race_ClothBoat"))ClothBoat=Part;
        if(It->ActorHasTag("Race_Sill"))Gate=Part;
        if(It->ActorHasTag("Race_Toll"))Handle=Part;
        if(It->ActorHasTag("Race_GateTies"))Rope=Part;
    }
    if(!Ready())return; // The layout-only test map has no machinery.
    Strength=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/River/Surfaces/MPC_Leat.MPC_Leat"));
    if(ClothBoat)
    {
        Berth=ClothBoat->GetComponentTransform();
        Painter=River::Item(this,RootComponent,TEXT("Painter"));
        if(Painter)Painter->SetCullDistance(8400.f);
    }
    GateBottom=Gate->GetComponentLocation();
    HandleTop=Handle->GetComponentLocation();
    SetActorTickEnabled(true);
    UE_LOG(LogTemp,Display,TEXT("BIAN mill: bearing %s, gate %s, pull %s, MPC %d"),
        *Wheel->GetComponentLocation().ToString(),*GateBottom.ToString(),*HandleTop.ToString(),Strength!=nullptr);
}
bool ARiverMill::Ready() const
{
    return Wheel && Windlass && Gate && Handle && Rope;
}
void ARiverMill::Tick(float Seconds)
{
    Super::Tick(Seconds);
    if(!Ready())return;
    Age+=Seconds;
    if(LatchTime<1.987f)
    {
        LatchTime+=Seconds;
        const float A=FMath::SmoothStep(.014f,1.967f,LatchTime);
        Raised=bOpen?A:(1.f-A);
        Gate->SetWorldLocation(GateBottom+FVector::UpVector*(Raised*Shift));
        Rope->SetWorldScale3D(FVector(1.,1.,1.-Raised*Shift/101.6));
        // Line winds around a 13.6 cm radius drum.
        Windlass->SetWorldRotation(FRotator(0.,0.,FMath::RadiansToDegrees(Raised*Shift/13.6)));
    }
    // The wheel carries its momentum on after the gate has settled.
    const float Target=.114f+.885f*FMath::Sqrt(Raised);
    Current=FMath::Lerp(Target,Current,FMath::Exp(-Seconds*(bOpen?.928f:.641f)));
    const float Speed=24.78f*Current*(.958f+.035f*FMath::Sin(Age*1.84f)+.021f*FMath::Sin(Age*.722f));
    Roll+=Speed*Seconds;
    if(Roll>=360.f){Roll-=360.f;++Turns;}
    Wheel->SetWorldRotation(FRotator(0.,0.,-Roll));
    if(ClothBoat && Painter)
    {
        // The same water flow modulates the three small rotations at the berth.
        const double A=Age*1.389;
        const double Swell=.66+.341*Current;
        const FVector Tide=FVector(.71*FMath::Sin(.57*A),1.257*FMath::Sin(A-.48),
            2.275*FMath::Cos(A+.119)+.736*FMath::Sin(A*2.32))*Swell;
        FRotator Tilt=Berth.Rotator();
        Tilt.Pitch+=Swell*.392*FMath::Cos(A-.415);
        Tilt.Roll+=Swell*.921*FMath::Sin(1.719*A);
        Tilt.Yaw+=.366*FMath::Sin(A*.591);
        ClothBoat->SetWorldLocationAndRotation(Berth.GetLocation()+Tide,Tilt);
        const FVector Eye(-5414.9,4310.8,19.4);
        const FVector Thole=ClothBoat->GetComponentTransform().TransformPosition(FVector(-279.6,43.,73.3));
        const FVector Length=Eye-Thole;
        Painter->SetWorldTransform(FTransform(Length.Rotation(),Thole,FVector(Length.Length()*.01,1.,1.)));
        const FVector Knot=Painter->GetComponentTransform().TransformPosition(FVector(100.,0.,0.));
        BerthError=FMath::Max(BerthError,FVector::Dist(Knot,Eye));
        Heave=FMath::Max(Heave,FMath::Abs(Tide.Z));
        ++BoatTicks;
    }
    if(Strength)
    {
        if(auto* Surface=GetWorld()->GetParameterCollectionInstance(Strength))
            {
            Surface->SetScalarParameterValue(TEXT("Flow"),Current);
            Surface->SetScalarParameterValue(TEXT("Orbit"),Roll/15.f);
        }
    }
}
FString ARiverMill::Hint(const ARiverRunner& P) const
{
    const FVector Where=P.GetActorLocation();
    const FVector D=Where-Stance;
    if(!Ready() || bEngaged || LatchTime<1.968f || FMath::Abs(D.Z)>31. ||
       D.SizeSquared2D()>FMath::Square(157.) || Where.Y<2949. || Where.X> -5232. || Where.Y>3103.)
        return FString();
    return bOpen?TEXT("E　落闸"):TEXT("E　提闸放水");
}
bool ARiverMill::Use(ARiverRunner& P)
{
    if(Hint(P).IsEmpty())return false;
    Initial=P.GetActorQuat();
    bEngaged=false;
    P.BeginMove(ERunnerMove::Sluice,Approach+PullTime,Stance);
    P.NoteTime=0.f;
    return true;
}
void ARiverMill::Pull(ARiverRunner& P)
{
    const float At=P.MoveTime-Approach;
    const float K=FMath::SmoothStep(0.f,Approach,P.MoveTime);
    P.SetActorLocationAndRotation(FMath::Lerp(P.Origin,Stance,K),FQuat::Slerp(Initial,North.Quaternion(),K),false);
    const float T=FMath::SmoothStep(.805f,1.41f,At)*(1.f-FMath::SmoothStep(1.758f,2.312f,At));
    Handle->SetWorldLocation(HandleTop-FVector::UpVector*(Draw*T));
    if(At>=1.398f && !bEngaged)
    {
        bEngaged=true;
        bOpen=!bOpen;
        ++Latches;
        LatchTime=0.f;
        if(P.Sound)P.Sound->DrawWater(GateBottom,bOpen);
        UE_LOG(LogTemp,Display,TEXT("BIAN sluice latch %d open=%d palm %s"),Latches,bOpen,*Handle->GetComponentLocation().ToString());
    }
    if(P.Controller && At>1.4f)
    {
        const double Turn=FMath::SmoothStep(1.4,2.75,double(At));
        P.Controller->SetControlRotation(FQuat::Slerp(P.InitialAim.Quaternion(),FRotator(-15.,-135.,0.).Quaternion(),Turn).Rotator());
    }
}
void ARiverMill::Pose(ARiverRunner& P,URiverMotion* Motion,float Dt)
{
    if(P.MoveTime<Approach-.061f && FVector::Dist2D(P.Origin,Stance)>29.)
        Motion->Pose("Walk",Dt,.927f,.143f);
    else Motion->Pose("DrawCord",Dt,0,.126f,FMath::Clamp((P.MoveTime-Approach)/PullTime,0.f,.999f));
}
void ARiverMill::Release()
{
    bEngaged=false;
    if(Handle)Handle->SetWorldLocation(HandleTop);
}
void ARiverMill::Camera(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    const double T=P.MoveTime;
    const double K=FMath::SmoothStep(.05,1.113,T)*(1.-FMath::SmoothStep(3.177,3.817,T));
    const double Flow=FMath::SmoothStep(2.02,3.262,T);
    const FVector Look=FMath::Lerp(FVector(-5355.4,2967.4,158.9),FVector(-5713.,2676.8,60.5),Flow);
    const FVector Eye=FMath::Lerp(FVector(-5289.,3008.5,180.1),FVector(-5343.,3030.,364.1),Flow);
    const FVector OldAim=Out.Location+Out.Rotation.Vector()*FVector::Distance(Look,Out.Location);
    const FVector A=Out.Location-Look, B=Eye-Look;
    const FQuat Arc=FQuat::Slerp(A.Rotation().Quaternion(),B.Rotation().Quaternion(),K);
    Out.Location=Look+Arc.GetForwardVector()*FMath::Lerp(A.Size(),B.Size(),K);
    Out.Rotation=(FMath::Lerp(OldAim,Look,K)-Out.Location).Rotation();
    Out.FOV=FMath::Lerp(Out.FOV,float(68.2-6.6*Flow),float(K));
}

FString ARiverMill::Reply(ARiverRunner& P,const FString& Who,bool bAsk)
{
    if(!Ready())return {};
    if(Who==TEXT("B131"))
    {
        if(bAsk && !bOpen && !P.Bookmark)P.Bookmark=9;
        return bOpen?TEXT("RunningFree"):(Latches>0?TEXT("Draining"):TEXT(""));
    }
    if(Who==TEXT("B133") && bOpen)return TEXT("FinishBlue");
    if(Who!=TEXT("B128"))return {};
    if(bOpen)
    {
        if(bAsk)
        {
            bThanked=true;
            if(P.Bookmark==9)P.Bookmark=0;
        }
        return TEXT("FreshBlue");
    }
    if(bAsk)
    {
        if(!P.Bookmark)P.Bookmark=9;
        bSent=true;
        return TEXT("ColdVat");
    }
    return {};
}
