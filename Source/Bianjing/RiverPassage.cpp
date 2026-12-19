#include "RiverPassage.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverTraffic.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "Components/PointLightComponent.h"
#include "Components/BoxComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/CameraTypes.h"
#include "GameFramework/Controller.h"

namespace
{
    constexpr double Deck=67.;
    constexpr float GetOn=3.17f,GetOff=2.86f;
    double Ease(double V,double A,double B){return FMath::SmoothStep(A,B,V);}
    FVector2D Pair(const TSharedPtr<FJsonValue>& V)
    {
        const auto& A=V->AsArray();
        return FVector2D(A[0]->AsNumber(),A[1]->AsNumber())*100.;
    }
}
ARiverPassage::ARiverPassage()
{
    PrimaryActorTick.bCanEverTick=false;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Wherryman")));
    SetActorEnableCollision(false);
}
void ARiverPassage::Open(ARiverTraffic* Routes,ARiverRunner& P)
{
    Lane=Routes;
    auto Plan=River::Read(TEXT("RiverPath"));
    if(!Lane || !Plan || !Plan->HasField(TEXT("passage")))return;
    const auto& Path=Plan->GetObjectField(TEXT("passage"));
    for(int I=0;I<2;++I)
    {
        Berths[I]=Pair(Path->GetArrayField(TEXT("berths"))[I]);
        Bend[I]=100.*Path->GetArrayField(TEXT("bends"))[I]->AsNumber();
        Time[I]=Path->GetArrayField(TEXT("seconds"))[I]->AsNumber();
    }
    for(int I=0;I<4;++I)Zones[I]=Pair(Path->GetArrayField(TEXT("zones"))[I]);
    Mid=100.*Path->GetNumberField(TEXT("stop"));
    Accel=Path->GetNumberField(TEXT("ease"));
    HalfBeam=100.*Path->GetNumberField(TEXT("beam"));
    HalfFlat=100.*Path->GetNumberField(TEXT("end"));
    P.AddTickPrerequisiteActor(Lane);
    Hull=River::Item(this,RootComponent,TEXT("PassageBoat"));
    SeatBoard=River::Item(this,RootComponent,TEXT("PassageSeat"));
    Scull=River::Item(this,RootComponent,TEXT("Scull"));
    auto State=River::Read(TEXT("Punt"));
    if(!Hull || !SeatBoard || !Scull || !State)return;
    const auto& Feet=State->GetArrayField(TEXT("pilot"));
    if(Feet.Num()!=3)return;
    PilotLocal=FTransform(FRotator(0,State->GetNumberField(TEXT("heading")),0),
        FVector(Feet[0]->AsNumber(),Feet[1]->AsNumber(),Feet[2]->AsNumber()));
    for(auto& Sample:State->GetArrayField(TEXT("poses")))
    {
        const auto& A=Sample->AsArray();
        if(A.Num()!=9)return;
        auto Axis=[&](int32 N){return FVector(A[N]->AsNumber(),A[N+1]->AsNumber(),A[N+2]->AsNumber());};
        Arm.Emplace(FRotationMatrix::MakeFromXZ(Axis(3),Axis(6)).ToQuat(),Axis(0));
    }
    if(Arm.Num()<2)return;
    for(int I=0;I<2;++I)
    {
        UStaticMeshComponent* Step=River::Item(this,RootComponent,TEXT("PassageBridge"));
        if(!Step)return;
        Steps.Add(Step);
    }
    for(int I=0;I<4;++I)
    {
        auto* Effect=River::Item(this,RootComponent,I==0?TEXT("Froth"):TEXT("LampRipple"));
        if(!Effect)return;
        Effect->SetCastShadow(false);
        Effect->SetVisibleInRayTracing(false);
        Effect->SetAffectDistanceFieldLighting(false);
        Effect->SetVisibility(false);
        Effect->SetBoundsScale(1.19f);
        if(!I)Froth=Effect;
        else
        {
            Rings.Add(Effect);
            Waves.Add(Effect->CreateDynamicMaterialInstance(0));
            if(!Waves.Last())return;
        }
    }
    BowLight=NewObject<UPointLightComponent>(this);
    AddInstanceComponent(BowLight);
    BowLight->SetupAttachment(Hull);
    BowLight->SetMobility(EComponentMobility::Movable);
    BowLight->SetRelativeLocation(FVector(179.2,-6.8,157.8));
    BowLight->SetCastShadows(false);
    BowLight->SetAttenuationRadius(325);
    BowLight->SetSourceRadius(13);
    BowLight->SetIntensityUnits(ELightUnits::Lumens);
    BowLight->SetLightColor(FLinearColor(1,.295f,.051f));
    BowLight->SetIntensity(73);
    BowLight->RegisterComponent();
    bReady=true;
    OpenDeck();
    Place();
    UE_LOG(LogTemp,Display,TEXT("BIAN ferry ready %d vessels, %s and %s"),Lane->Fleet.Num(),*Shore(0).ToCompactString(),*Shore(1).ToCompactString());
}
void ARiverPassage::OpenDeck()
{
    // Each board follows the same moving frame as its visible mesh.
    // At sea the passage controller owns the rider and the landing
    // stage folds up. Keep those pieces out of character sweeps.
    auto Board=[this](USceneComponent* Parent,FVector At,FVector Radius,double Slope=0.)
    {
        auto* Shape=NewObject<UBoxComponent>(this);
        AddInstanceComponent(Shape);
        Shape->SetupAttachment(Parent);
        Shape->SetMobility(EComponentMobility::Movable);
        Shape->SetRelativeLocationAndRotation(At,FRotator(Slope,0.,0.));
        Shape->SetBoxExtent(Radius,false);
        Shape->SetCollisionObjectType(ECC_WorldDynamic);
        Shape->SetCollisionResponseToAllChannels(ECR_Ignore);
        Shape->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shape->SetGenerateOverlapEvents(false);
        Shape->SetCanEverAffectNavigation(false);
        Shape->CanCharacterStepUpOn=ECB_Yes;
        Shape->RegisterComponent();
        Footboards.Add(Shape);
    };
    Board(Hull,{0.,0.,48.3},{157.,76.,19.});
    for(double End:{-1.,1.})
    {
        Board(Hull,{End*167.,0.,48.3},{12.,62.,19.});
        // The planks rise and narrow at the two ends. The aft oar rest
        // takes a bite out of the port rail.
        Board(Hull,{End*197.5,End>0.?0.:-6.,53.},{23.,End>0.?54.:44.,19.},End*11.7);
        Board(Hull,{End*236.,0.,61.},{20.,33.,19.},End*11.7);
        // The red cap finishes 100.6 cm above the waterline socket.
        // Keep the tight collision strip above it even at the heeling stern.
        Board(Hull,{End*259.8,0.,76.1},{5.38,23.1,25.});
    }
    // The bladesman can pass on either side of the lamp but cannot
    // stand inside the sculler. Do not block a camera looking inward.
    Board(Hull,PilotLocal.GetLocation()+FVector(0.,0.,76.),{18.,16.,74.});
    Board(Hull,{179.,-49.,111.},{4.,4.,43.});
    for(auto& Ramp:Steps)Board(Ramp,{55.,0.,-5.6},{55.,40.,6.4});
    SetActorEnableCollision(true);
}
void ARiverPassage::Footing()
{
    const int32 Fixed=Footboards.Num()-2;
    for(int32 I=0;I<Footboards.Num();++I)
    {
        // Keep the actual pitched boards available to the foot solver
        // during the two short walking parts of the crossing.
        const bool Along=Phase==EPuntPhase::Alongside;
        const bool Crossing=bRiding && (Phase==EPuntPhase::Boarding || Phase==EPuntPhase::Leaving);
        const int32 Pier=Phase==EPuntPhase::Leaving && !bCancel?1-Dock:Dock;
        const bool bWalk=(Along || Crossing) && (I<Fixed || I-Fixed==Pier);
        const auto Desired=bWalk?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision;
        if(Footboards[I]->GetCollisionEnabled()!=Desired)
            Footboards[I]->SetCollisionEnabled(Desired);
    }
}
bool ARiverPassage::OnRamp(const ARiverRunner& P) const
{
    if(Phase!=EPuntPhase::Alongside || !P.GetCharacterMovement()->IsMovingOnGround())return false;
    const auto* Base=Cast<UPrimitiveComponent>(P.GetMovementBaseObject());
    if(Base && Base->GetAttachParent()==Steps[Dock])return true;
    // The capsule can pivot on the last centimetre of quay while
    // its centre and the rider's leading foot are already on the plank.
    const auto& Ramp=RampFrame[Dock];
    const auto Into=Ramp.GetUnitAxis(EAxis::X).GetSafeNormal2D();
    const FVector Feet=P.GetActorLocation()-FVector(0.,0.,92.)-Ramp.GetLocation();
    const double Over=FVector::DotProduct(Into,Feet);
    return Over>2.9 && Over<39. && FMath::Abs(Feet.Y)<40. && Feet.Z<5. && Feet.Z>-39.;
}
bool ARiverPassage::WalkedAboard(const ARiverRunner& P) const
{
    if(Phase!=EPuntPhase::Alongside || !P.GetCharacterMovement()->IsMovingOnGround())return false;
    const auto* Base=Cast<UPrimitiveComponent>(P.GetMovementBaseObject());
    if(!Base || Base->GetOwner()!=this)return false;
    const FVector Pos=Vessel.InverseTransformPosition(P.GetActorLocation());
    return FMath::Abs(Pos.X)<89. && FMath::Abs(Pos.Y)<104.;
}
int32 ARiverPassage::NearDock(const ARiverRunner& P) const
{
    if(!bReady)return INDEX_NONE;
    if(OnRamp(P) || WalkedAboard(P))return Dock;
    for(int I=0;I<2;++I)
    {
        const FVector R=P.GetActorLocation()-Shore(I);
        if(FMath::Abs(R.Z)<19 && FMath::Abs(R.Y)<83 && FMath::Abs(R.X)<113)return I;
    }
    return INDEX_NONE;
}
FVector ARiverPassage::Shore(int At) const
{
    return FVector(At?1004:-1004,Berths[At].Y,56.15);
}
void ARiverPassage::Enter(EPuntPhase Next)
{
    Phase=Next;Beat=0;Began=Lane->Clock;
    if(Next!=EPuntPhase::Yield)WaitFor=0;
    UE_LOG(LogTemp,Display,TEXT("BIAN passenger %d start=%d inbound=%d aboard=%d clock %.3f"),int32(Next),Dock,bInward,bRiding,Began);
}

float ARiverPassage::Delay() const
{
    // Projected lane coordinates were swept offline for both directions. A vessel
    // entering after the reserved interval cannot intercept this half of the run.
    const int I=Side();
    const FVector2D Range=Zones[2*I+int(bInward)];
    const double Sign=I?1.:-1.;
    float Wait=0;
    for(const auto& B:Lane->Fleet)
    {
        if(B.Speed*Sign<=0)continue;
        if(Lane->Grain.bReady && &B==&Lane->Fleet[0])
        {
            Wait=FMath::Max(Wait,Lane->Grain.Delay(bInward));
            continue;
        }
        const double Along=B.Location.Y*Sign;
        if(Along>Range.X-.1 && Along<Range.Y)
            Wait=FMath::Max(Wait,static_cast<float>((Range.Y-Along)/FMath::Abs(B.Speed)));
    }
    return Wait;
}
bool ARiverPassage::Use(ARiverRunner& P)
{
    if(!bReady)return false;
    if(bRiding)
    {
        if(!bInward && (Phase==EPuntPhase::Yield || Phase==EPuntPhase::Boarding))
        {
            bCancel=true;
            if(Phase==EPuntPhase::Yield){++Aborts;Enter(EPuntPhase::Leaving);}
        }
        return true;
    }
    const int I=NearDock(P);
    if(I==INDEX_NONE)return false;
    if(Phase!=EPuntPhase::Alongside)return true;
    bCalled=bInward=bCancel=false;Azimuth=Pitch=0;
    Waited=0;
    if(I==Dock)
    {
        bFromRamp=OnRamp(P);
        bFromDeck=!bFromRamp && WalkedAboard(P);
        if(bFromRamp)++RampStarts;
        if(bFromDeck)++DeckStarts;
        WalkIn=(bFromRamp?RampFrame[Dock]:Vessel).InverseTransformPosition(P.GetActorLocation());
        ++Boardings;bRiding=true;
        P.BeginMove(ERunnerMove::Passage,240.f,Shore(1-Dock));
        FootAim=P.GetActorRotation();
        P.NoteTime=0;
    }
    else
    {
        ++Signals;
        P.SetNote(TEXT("艄公应了一声，船就从桥下来。"),3.f);
    }
    Enter(EPuntPhase::Boarding);
    return true;
}
FString ARiverPassage::Prompt(const ARiverRunner& P) const
{
    if(!bReady)return {};
    if(bRiding)
    {
        if(bCancel)return {};
        if(Phase==EPuntPhase::Yield)
        {
            return FString::Printf(TEXT("正给漕船让道　约 %d 秒%s"),FMath::CeilToInt(WaitFor),bInward?TEXT(""):TEXT("　　E　上岸"));
        }
        if(Phase==EPuntPhase::Boarding)return TEXT("E　上岸");
        return {};
    }
    if(P.Mode!=ERunnerMove::Free)return {};
    const int I=NearDock(P);
    if(I==INDEX_NONE)return {};
    if(Phase!=EPuntPhase::Alongside)
    {
        if(Phase==EPuntPhase::Yield)return FString::Printf(TEXT("渡船候行　约 %d 秒"),FMath::CeilToInt(WaitFor));
        return I==Dock?TEXT("渡船载客中"):TEXT("渡船驶来");
    }
    if(Dock!=I)return TEXT("E　唤渡船");
    return Dock?TEXT("E　渡往纸马街"):TEXT("E　渡往东埠");
}
void ARiverPassage::DetachRider()
{
    // Reset returns only the courier. A ferry out on the river completes its run.
    bRiding=false;
    if((Phase==EPuntPhase::Boarding || Phase==EPuntPhase::Yield) && !bInward)
        bCancel=true;
}
void ARiverPassage::Look(float Yaw,float Tilt)
{
    Azimuth=FMath::UnwindDegrees(Azimuth+Yaw);
    Pitch=FMath::Clamp(Pitch+Tilt,-14.f,19.f);
}
float ARiverPassage::Course() const
{
    if(Phase==EPuntPhase::Alongside || Phase==EPuntPhase::Boarding)return 0;
    if(Phase==EPuntPhase::Leaving)return bCancel?0:1;
    const float Half=Phase==EPuntPhase::Yield?0:FMath::Clamp(float(Beat/Time[Side()]),0.f,1.f);
    return (bInward?.5f:0.f)+Half*.5f;
}
void ARiverPassage::Place()
{
    Footing();
    const int I=Side();
    const double Duration=Time[I];
    const double H=Phase==EPuntPhase::Underway?FMath::Clamp(double(Beat),0.,Duration):
        (Phase==EPuntPhase::Leaving && !bCancel?Duration:0.);
    const double S=H<Accel?.5*H*H/Accel:(H>Duration-Accel?Duration-Accel-.5*FMath::Square(Duration-H)/Accel:H-.5*Accel);
    const double F=bInward?1.-S/(Duration-Accel):S/(Duration-Accel);
    const double Y=FMath::Lerp(Berths[I].Y,Mid,F);
    const double U=FMath::Min(1.,FMath::Abs(Y-Berths[I].Y)/Bend[I]);
    const double X=Berths[I].X*(1.-U*U*(3.-2.*U));
    const double Slope=FMath::Abs(Berths[I].X)*6.*U*(1.-U)/Bend[I];
    const double Heading=FMath::RadiansToDegrees(FMath::Atan2(1.,Slope));
    const double Clock=Lane->Clock;
    const double Drift=FMath::Sin(1.463*Clock),Rock=FMath::Sin(1.759*Clock);
    Vessel=FTransform(FRotator(.414*Drift,Heading,1.063*Rock),FVector(X,Y,-184.+2.24*Rock));
    Hull->SetWorldTransform(Vessel);
    Pilot=PilotLocal*Vessel;
    const float UFrame=Stroke*float(Arm.Num()-1);
    const int K=FMath::Clamp(FMath::FloorToInt(UFrame),0,Arm.Num()-2);
    FTransform PoseFrame;
    PoseFrame.Blend(Arm[K],Arm[K+1],UFrame-K);
    Scull->SetWorldTransform(PoseFrame*Vessel);
    const double Travel=Phase==EPuntPhase::Leaving?GetOff-Beat:(Phase==EPuntPhase::Boarding?Beat:GetOn);
    const double Lift=bRiding?Ease(Travel,1.697,2.167):0.;
    SeatBoard->SetWorldTransform(FTransform(FVector(0,0,Deck-39.5*(1.-Lift)))*Vessel);
    for(int J=0;J<Steps.Num();++J)
    {
        const double SideSign=J?1.:-1.;
        const FVector Pivot(SideSign*923.,Berths[J].Y,-36.2);
        const FVector Edge=Vessel.TransformPosition(FVector(0,-SideSign*62.,Deck+2.));
        const double Tilt=(Edge-Pivot).Rotation().Pitch;
        double Closed=1.;
        if(J==Dock && Phase==EPuntPhase::Alongside)Closed=0.;
        if(J==Dock && Phase==EPuntPhase::Boarding && !bCancel)
            Closed=Ease(Beat,bRiding?2.01:.08,bRiding?3.08:.98);
        if(J==Dock && Phase==EPuntPhase::Boarding && bCancel)Closed=0.;
        if(Phase==EPuntPhase::Leaving && J==(bCancel?Dock:1-Dock))Closed=1.-Ease(Beat,0.,.927);
        Steps[J]->SetWorldLocationAndRotation(Pivot,FRotator(FMath::Lerp(Tilt,83.,Closed),J?180:0,0));
        Steps[J]->SetRelativeScale3D(FVector(FMath::Lerp((Edge-Pivot).Size()/110.,1.,Closed),1,1));
        RampFrame[J]=Steps[J]->GetComponentTransform();
    }
}

void ARiverPassage::CheckGaps()
{
    const FVector A=Vessel.GetLocation();
    const FVector Along=Vessel.GetUnitAxis(EAxis::X);
    const double Width=HalfBeam+FMath::Abs(Along.X)*HalfFlat;
    const double Length=HalfBeam+FMath::Abs(Along.Y)*HalfFlat;
    MinQuay=FMath::Min(MinQuay,static_cast<float>(895.3-FMath::Abs(A.X)-Width));
    for(const auto& B:Lane->Fleet)
    {
        const bool bCustom=Lane->Grain.bReady && &B==&Lane->Fleet[0];
        const double W=bCustom?174.6:B.Speed!=0?171.:132.;
        const double Y=(A.Y-B.Location.Y)*(B.X<0?-1.:1.);
        const double Dy=B.Speed!=0?FMath::Max(Y-(bCustom?841.:637.1),-Y-873.7):FMath::Abs(Y)-705.;
        const double Gap=FMath::Max(FMath::Abs(A.X-B.Location.X)-W-Width,Dy-Length);
        Closest=FMath::Min(Closest,static_cast<float>(Gap));
    }
}
FTransform ARiverPassage::SitPoint() const
{
    const FTransform Local(FRotator(0.,Dock?180.:0.,0.),FVector(Dir()*56.7,0,Deck+92.));
    return Local*Vessel;
}
void ARiverPassage::Seat(ARiverRunner& P)
{
    const FTransform Target=SitPoint();
    const bool Leaving=Phase==EPuntPhase::Leaving;
    const int Station=Leaving && !bCancel?1-Dock:Dock;
    const double S=Station?1.:-1.;
    const FRotator Walk(0.,(Leaving?S:-S)>0.?0.:180.,0.);
    const double Travel=Leaving?GetOff-Beat:(Phase==EPuntPhase::Boarding?Beat:GetOn);
    const FVector Start=Leaving?Shore(Station):P.Origin;
    const FVector Pier(S*923.,Berths[Station].Y,55.8);
    const FVector Step=Vessel.TransformPosition(FVector(0,-S*62.,Deck+93.));
    // The passenger keeps walking past the iron hinge. Match both
    // tangents; stopping there and sprinting down the plank made the
    // downhill stride twice as long as the one on shore.
    const auto Across=FVector(-S,0,0);
    const auto Zero=FVector::ZeroVector;
    const auto Approach=Across*FMath::Clamp(FVector::Dist2D(Start,Pier)/.54,0.,147.);
    const auto Turn=(Target.GetLocation()-Pier).GetSafeNormal2D()*134.;
    FVector Pos;
    if(Travel<.608)
        Pos=FMath::CubicInterp(Start,Zero,Pier,Approach*.608,FMath::Clamp(Travel/.608,0.,1.));
    else if(Travel<1.365)
    {
        const auto Alfa=(Travel-.608)/.757;
        Pos=FMath::CubicInterp(Pier,Approach*.757,Step,Turn*.757,Alfa);
        Pos.Z=FMath::Lerp(Pier.Z,Step.Z,FMath::Clamp((Pos.X-Pier.X)/(Step.X-Pier.X),0.,1.));
    }
    else
    {
        const double T=FMath::Clamp((Travel-1.365)/.573,0.,1.);
        Pos=FMath::CubicInterp(Step,bFromRamp && !Leaving?Zero:Turn*.573,Target.GetLocation(),Zero,T);
    }
    FQuat Pose=FQuat::Slerp(Leaving?Walk.Quaternion():FootAim.Quaternion(),Walk.Quaternion(),Ease(Travel,0.,.413));
    Pose=FQuat::Slerp(Pose,Target.GetRotation(),Ease(Travel,1.098,1.888));
    if(!Leaving && bFromDeck)
    {
        // A foot passenger who came down the ramp need only cross the
        // thwart, never walk back up onto the quay to start this take.
        const double T=Ease(Travel,1.047,1.856);
        Pos=FMath::Lerp(Vessel.TransformPosition(WalkIn),Target.GetLocation(),T);
        Pose=FQuat::Slerp(FootAim.Quaternion(),Target.GetRotation(),Ease(Travel,.259,1.708));
    }
    if(!Leaving && bFromRamp && Travel<1.365)
    {
        // The passenger may press E anywhere between the hinge and
        // the lower end. Resume from that point on the moving plank.
        const double Advance=Ease(Travel,.176,1.365);
        Pos=FMath::Lerp(RampFrame[Dock].TransformPosition(WalkIn),Step,Advance);
        Pos=FMath::Lerp(Pos,Target.GetLocation(),Ease(Travel,1.327,1.938));
    }
    StepLength=float(FVector::Dist2D(P.GetActorLocation(),Pos));
    P.SetActorLocationAndRotation(Pos,Pose,false);
}
void ARiverPassage::Pose(URiverMotion* M,float Dt)
{
    if(Phase==EPuntPhase::Boarding || Phase==EPuntPhase::Leaving)
    {
        const bool Exit=Phase==EPuntPhase::Leaving;
        const float Travel=Exit?GetOff-Beat:Beat;
        if(Travel<1.898f)
        {
            const bool Stationary=!Exit && ((bFromDeck &&
                (Travel<.947f || FVector::Dist2D(WalkIn,FVector(Dir()*56.7,0.,0.))<18.)) ||
                (bFromRamp && Travel<.155f));
            if(Stationary)M->Pose("Rest",Dt,1,.163f);
            else
            {
                // Use the short climbing and descending steps only
                // on the steep part of the passage, not on the deck.
                const bool bCross=Exit || (!bFromRamp && !bFromDeck);
                M->Rise=Exit?1.f:-1.f;
                M->Stones=bCross?.836f*FMath::SmoothStep(.304f,.719f,Travel)*
                    (1.f-FMath::SmoothStep(1.169f,1.532f,Travel)):0.f;
                M->Travel(Dt,StepLength,FMath::Min(154.f,StepLength/FMath::Max(.001f,Dt)));
            }
        }
        else if(Exit)M->Pose("Stand",Dt,0,.13f,FMath::Clamp(Beat/.984f,0.f,.999f));
        else M->Pose("Sit",Dt,0,.156f,FMath::Clamp((Beat-1.898f)/1.272f,0.f,.999f));
    }
    else M->Pose("Seat",Dt,1,.17f);
}

void ARiverPassage::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    if(!bReady || !bRiding)return;
    const bool Leaving=Phase==EPuntPhase::Leaving;
    const double Weight=Phase==EPuntPhase::Boarding?Ease(Beat,0.,1.467):(Leaving?1.-Ease(Beat,.73,GetOff):1.);
    const double ViewYaw=Vessel.Rotator().Yaw+(Dock?180.:0.)+Azimuth;
    const FVector Forward=FRotator(0.,ViewYaw,0.).Vector();
    const FVector Right=FVector::CrossProduct(FVector::UpVector,Forward);
    const FVector At=Vessel.TransformPosition(FVector(0,0,Deck+127.));
    const double Standing=1.-(Leaving?Ease(GetOff-Beat,1.57,2.77):(Phase==EPuntPhase::Boarding?Ease(Beat,1.82,3.17):1.));
    const double PastPilot=Ease(FVector::DotProduct(Forward,Vessel.GetUnitAxis(EAxis::X)),-.55,.55);
    const double Sideways=113.+10.*PastPilot;
    FVector Focus=At+Forward*156.+FVector(0,0,Standing*29.+6.);
    const FVector Long=At-Forward*(184.-59.*PastPilot)+Right*Sideways+
        FVector(0,0,(87.-19.*PastPilot)+Pitch*3.41+Standing*28.);
    // Pull inside the gunwale when looking across a passing convoy.
    double Boom=1.;
    for(const auto& Boat:Lane->Fleet)
    {
        if(FMath::Abs(Boat.Location.Y-Long.Y)>1182)continue;
        const double SideSign=Boat.X<0?-1.:1.;
        const double Free=(Boat.Location.X-At.X)*SideSign-180.;
        const double Span=(Long.X-At.X)*SideSign;
        if(Free>0. && Span>Free && Span>1.)Boom=FMath::Min(Boom,FMath::Clamp(Free/Span,.426,1.));
    }
    const double Bank=FMath::Abs(Long.X)-832.;
    if(Bank>0. && FMath::Abs(Long.X)>FMath::Abs(At.X))
        Boom=FMath::Min(Boom,FMath::Clamp(1.-Bank/FMath::Max(1.,FMath::Abs(Long.X-At.X)),.35,1.));
    FVector Eye=FMath::Lerp(At,Long,Boom);
    Eye.Z=Long.Z+FMath::Min(1.-Boom,.55)*124.;
    Eye.Z=FMath::Clamp(Eye.Z,-5.,218.);
    // Keep the ramp and the rider's feet together in the frame while stepping down.
    const double WalkView=Leaving?Ease(Beat,0.,1.164):(Phase==EPuntPhase::Boarding?1.-Ease(Beat,1.381,3.116):0.);
    if(WalkView>0)
    {
        const double BankSide=(Leaving&&!bCancel?1-Dock:Dock)?1.:-1.;
        // Aim between the walking passenger and the landing.
        // The sculler's broad hat should sit to the side of the feet.
        const auto AlongPier=Vessel.GetLocation()+FVector(BankSide*90.,0.,147.);
        const FVector CrossLook=FMath::Lerp(AlongPier,P.GetActorLocation()+FVector(0,0,9.),.74);
        const FVector Across=Vessel.GetLocation()+FVector(-BankSide*266.,-Dir()*174.,357.);
        const FVector A=Eye-At;
        const FVector B=Across-At;
        FRotator Arc=FQuat::Slerp(A.Rotation().Quaternion(),B.Rotation().Quaternion(),WalkView).Rotator();
        Eye=At+Arc.Vector()*FMath::Lerp(A.Size(),B.Size(),WalkView);
        Focus=FMath::Lerp(Focus,CrossLook,WalkView);
    }
    // Travel around the courier. Passing through him on a straight blend also
    // ran the lens through the landing light in the first half of the move.
    const FVector Guide=P.GetActorLocation()+FVector(0,0,44.);
    const FVector OldArm=Out.Location-Guide,NewArm=Eye-Guide;
    const FQuat Swing=FQuat::Slerp(OldArm.Rotation().Quaternion(),NewArm.Rotation().Quaternion(),Weight);
    const double Arch=FMath::Sin(Weight*UE_DOUBLE_PI);
    const FVector OldAim=Out.Location+Out.Rotation.Vector()*OldArm.Size();
    Out.Location=Guide+Swing.GetForwardVector()*FMath::Lerp(OldArm.Size(),NewArm.Size(),Weight)+FVector(0,0,64.*Arch);
    Out.Rotation=(FMath::Lerp(OldAim,Focus,Weight)-Out.Location).Rotation();
    Out.FOV=FMath::Lerp(Out.FOV,static_cast<float>(75.+9.*(1.-Boom)),static_cast<float>(Weight));
}
void ARiverPassage::Finish(ARiverRunner& P)
{
    if(!bCancel){Dock=1-Dock;++Arrivals;}
    if(bRiding)
    {
        if(!bCancel)++Trips;
        P.SetActorLocationAndRotation(Shore(Dock),FRotator(0,Dock?0:180,0),false);
        if(P.Controller)P.Controller->SetControlRotation(FRotator(-9,Dock?0:180,0));
        P.EndMove();
        if(!bCancel)P.SetNote(Dock?TEXT("东埠"):TEXT("纸马街"),2.2f);
    }
    bRiding=bInward=bCancel=false;
    Enter(EPuntPhase::Alongside);
}
void ARiverPassage::Wash(ARiverRunner& P,float Before,float Power)
{
    Froth->SetVisibility(Power>.067f);
    if(Power>.067f)
    {
        const FVector Centre=Vessel.GetLocation();
        Froth->SetWorldLocationAndRotation(FVector(Centre.X,Centre.Y,-185.4),FRotator(0,Vessel.Rotator().Yaw+Dock*180.,0));
        Froth->SetWorldScale3D(FVector(.495,.198+.368*Power,1));
    }
    if(Power>.08f && (Before<.5f)!=(Stroke<.5f))
    {
        // Leave the impulse on the water. The next stroke is a little upstream.
        const FVector Thole=Scull->GetComponentLocation();
        const FVector End=Scull->GetComponentTransform().TransformPosition(FVector(-42.1,-21.2,-156.9));
        const double F=FMath::Clamp((Thole.Z+185.)/FMath::Max(1.,Thole.Z-End.Z),0.,1.);
        const FVector Where=FMath::Lerp(Thole,End,F);
        if(P.Sound)P.Sound->Sweep(Where,Power);
        Birth[NextRing]=Lane->Clock;
        Rings[NextRing]->SetWorldLocation(Where);
        Rings[NextRing]->SetWorldScale3D(FVector(.63,.63,1));
        Rings[NextRing]->SetVisibility(true);
        NextRing=(NextRing+1)%Rings.Num();
    }
    for(int I=0;I<Rings.Num();I++)
    {
        if(!Rings[I]->IsVisible())continue;
        const double Life=(Lane->Clock-Birth[I])*1.316;
        if(Life>2.05)Rings[I]->SetVisibility(false);
        else Waves[I]->SetScalarParameterValue(TEXT("Life"),float(Life));
    }
}
void ARiverPassage::Step(ARiverRunner& P,float Dt)
{
    if(!bReady)return;
    const auto PreviousPhase=Phase;
    Beat=FMath::Max(0.f,float(Lane->Clock-Began));
    if(Phase==EPuntPhase::Boarding && Beat>=(bRiding?GetOn:1.03f))
    {
        if(bCancel){++Aborts;Enter(EPuntPhase::Leaving);}
        else Enter(EPuntPhase::Yield);
    }
    if(Phase==EPuntPhase::Yield)
    {
        WaitFor=Delay();
        if(bCancel || WaitFor<=.00001f)
        {
            MaxDelay=FMath::Max(MaxDelay,Beat);
            Enter(bCancel?EPuntPhase::Leaving:EPuntPhase::Underway);
        }
        else Waited+=Dt;
    }
    if(Phase==EPuntPhase::Underway && Beat>=Time[Side()])
    {
        ++CompletedLegs;
        if(bInward)Enter(EPuntPhase::Leaving);
        else {bInward=true;Enter(EPuntPhase::Yield);}
    }
    if(bRiding && !bCancel && !bCalled && P.Crowd && !bInward &&
       Phase!=EPuntPhase::Leaving && P.MoveTime>1.49f && P.Crowd->SpeechTime<-.14f)
    {
        P.Crowd->GreetBoat(&P);
        bCalled=true;
    }
    // Phase-locked skeleton and sweep. Ease the hands down to a slow drift when alongside.
    const double Power=Sailing()?Ease(Beat,-.13,1.02)*(1.-Ease(Beat,Time[Side()]-.91,Time[Side()]+.13)):0.;
    const float LastStroke=Stroke;
    Stroke=FMath::Frac(Stroke+Dir()*float(.013+.487*Power)*Dt+1.f);
    Place();
    CheckGaps();
    Wash(P,LastStroke,float(Power));
    if(P.Sound && Phase==EPuntPhase::Leaving && PreviousPhase!=Phase && !bCancel)
        P.Sound->LowerRamp(Steps[1-Dock]->GetComponentLocation());
    if(bRiding)
    {
        Seat(P);
        if(Phase==EPuntPhase::Leaving && P.Controller)
        {
            const int To=bCancel?Dock:1-Dock;
            const FRotator DirOut(-9,To?0:180,0);
            P.Controller->SetControlRotation(FQuat::Slerp(P.InitialAim.Quaternion(),DirOut.Quaternion(),Ease(Beat,0.,.63)).Rotator());
        }
    }
    if(Phase==EPuntPhase::Leaving && Beat>=(bRiding?GetOff:1.02f))Finish(P);
}
