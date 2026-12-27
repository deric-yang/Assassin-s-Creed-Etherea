#include "RiverMode.h"
#include "RiverTimber.h"
#include "RiverBalcony.h"
#include "RiverVotive.h"
#include "RiverRetrieval.h"
#include "RiverSpire.h"
#include "RiverSteel.h"
#include "RiverGarden.h"
#include "RiverDistrict.h"
#include "RiverLoam.h"
#include "RiverWard.h"
#include "RiverEaves.h"
#include "RiverLights.h"
#include "RiverPassage.h"
#include "RiverTraffic.h"
#include "RiverTraverse.h"
#include "RiverTrain.h"
#include "RiverRobe.h"
#include "RiverVeil.h"
#include "RiverProbe.h"
#include "RiverSound.h"
#include "RiverSeason.h"
#include "RiverMill.h"
#include "RiverWatch.h"
#include "RiverLaneShow.h"
#include "RiverPool.h"
#include "RiverPress.h"
#include "RiverStrings.h"
#include "RiverSupper.h"
#include "RiverMountain.h"
#include "RiverAssets.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/PointLightComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "RiverMotion.h"
#include "Engine/SkeletalMesh.h"
#include "RiverCrowd.h"
#include "RiverCourt.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Engine/World.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Engine/Texture2D.h"
#include "ShaderPipelineCache.h"
#include "PSOPrecache.h"
#include "LocalVertexFactory.h"
#include "ProceduralMeshComponent.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

namespace
{
    // ProceduralMeshComponent draws with FLocalVertexFactory but has no
    // CollectPSOPrecacheData implementation. Loading a material alone leaves
    // the first visible footfall or the first turn towards the stage waiting
    // for the driver. Collect the actual bound states once, including hidden
    // and empty sections, without allocating geometry or adding a draw.
    void PrepareMovingSurfaces(UWorld* World)
    {
#if UE_WITH_PSO_PRECACHING
        if(GUsingNullRHI || !IsComponentPSOPrecachingEnabled())return;
        TSet<TPair<UMaterialInterface*,FPSOPrecacheParams>> Seen;
        FPSOPrecacheVertexFactoryDataList Factories;
        Factories.Emplace(&FLocalVertexFactory::StaticType);
        TArray<FMaterialPSOPrecacheRequestID> Requests;
        const bool bTiming=FParse::Param(FCommandLine::Get(),TEXT("RiverTiming"));
        for(TActorIterator<AActor> Actor(World);Actor;++Actor)
        {
            TInlineComponentArray<UProceduralMeshComponent*> Parts;
            Actor->GetComponents(Parts);
            for(auto* Piece:Parts)
            {
                if(!Piece->IsRegistered())continue;
                FPSOPrecacheParams State;
                Piece->SetupPrecachePSOParams(State);
                // A sleeping shoal already owns both materials, but no
                // mesh sections yet. GetNumMaterials() only counts sections.
                const int32 Slots=FMath::Max(Piece->GetNumOverrideMaterials(),Piece->GetNumMaterials());
                for(int32 I=0;I<Slots;++I)
                {
                    auto* Paint=Piece->GetMaterial(I);
                    if(!Paint)continue;
                    bool bRepeat=false;
                    Seen.Add({Paint,State},&bRepeat);
                    if(bRepeat)continue;
                    Paint->PrecachePSOs(Factories,State,EPSOPrecachePriority::High,Requests);
                    if(bTiming)UE_LOG(LogTemp,Display,TEXT("BIAN moving surface %s"),*Paint->GetName());
                }
            }
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN moving surfaces %d requests %d"),Seen.Num(),Requests.Num());
#endif
    }

    constexpr double Liftoff=9.94;
    constexpr double Circuit=15.94;
    constexpr float GateFlight=float(2.*Liftoff+Circuit);
    // SmoothStep peaks at 1.5 times average velocity. Size the turn for the
    // whole arc, even if already facing west but looking high or steeply down.
    float GateTurn(const FRotator& Aim)
    {
        const double Yaw=FMath::UnwindDegrees(180.-Aim.Yaw);
        const double Pitch=FMath::UnwindDegrees(-16.-Aim.Pitch);
        return FMath::Max(1.48f,float(.043*FMath::Sqrt(Yaw*Yaw+Pitch*Pitch)));
    }

    constexpr double GateBrake=.24;
    double GateClock(double Time,double Exit)
    {
        if(Exit<0.)return Time;
        const double U=FMath::Clamp((Time-Exit)/GateBrake,0.,1.);
        return Exit+GateBrake*U*(1.-.5*U);
    }

    // In centimetres. The western lip of the gate roof is at 50.44 m.
    // Pass under it before rising, then travel around the lookout itself.
    // Both the nodal point and the look direction make a full revolution.
    struct FGateLens
    {
        double Weight,Height,Arc,Heading;
        static double Revolution(double Time)
        {
            // Integrate a short, smooth speed ramp. Most of the turn is at a
            // constant angular speed, without a rush past the outer suburbs.
            const double T=FMath::Clamp(Time,0.,Circuit);
            constexpr double Ease=1.42;
            const double Nearer=FMath::Min(T,Circuit-T);
            const double S=FMath::Min(Nearer/Ease,1.);
            const double Area=Ease*S*S*S*(1.-.5*S)+FMath::Max(0.,Nearer-Ease);
            const double Deg=360.*Area/(Circuit-Ease);
            return T<Circuit*.5?Deg:360.-Deg;
        }
        explicit FGateLens(double Sec)
        {
            const double Hand=FMath::Min(Sec,double(GateFlight)-Sec);
            Weight=FMath::SmoothStep(-.16,2.38,Hand);
            Height=FMath::SmoothStep(1.92,Liftoff,Hand);
            Arc=Revolution(Sec-Liftoff);
            Heading=Arc;
        }
        double Lowering() const
        {
            const double Angle=FMath::Abs(FMath::UnwindDegrees(Heading));
            // Near the beam nearly all travel is vertical. The high side of
            // the orbit gains another 5.62 m. Allow for both in the return time.
            const double Far=.5-.5*FMath::Cos(FMath::DegreesToRadians(Arc));
            const double Seconds=(12.36-4.25*Height+1.71*Far)*Height;
            return FMath::Max3(.08,Seconds,Angle*.0367);
        }
        double Back() const{return Lowering()+FMath::Max(.08,2.12*Weight);}
        void Return(double T)
        {
            const double Lower=Lowering();
            Weight*=1.-FMath::SmoothStep(Lower,Back(),T);
            const double At=1.-FMath::SmoothStep(0.,Lower,T);
            // Hold the plan position on the circle. Return along a chord above
            // the tiles, then drop clear of the eaves. Never interpolate yaw
            // the long way round, even on a skip just before the turn closes.
            Height*=At;
            Heading=FMath::UnwindDegrees(Arc)*At;
        }
        void Apply(const FVector& Here,FMinimalViewInfo& Out)const
        {
            if(Weight<=0.)return;
            const double Theta=FMath::DegreesToRadians(Arc);
            const double A=.5-.5*FMath::Cos(Theta);
            const FVector Low=Here+FVector(-333.,60.,155.);
            const FVector High(5225.+1025.*FMath::Cos(Theta),1025.*FMath::Sin(Theta),3400.+562.*A);
            // Quadratic Bezier. Lift nearly vertically and round the corner
            // above the ridge. This is also safe for the far corner of the deck.
            FVector Eye=FMath::Lerp(Low,High,Height*Height);
            Eye.Z=FMath::Lerp(Low.Z,High.Z,Height*(2.-Height));
            const FRotator Look(-12.6-(14.1+3.9*A)*Height,180.+Heading,0.);
            Out.Location=FMath::Lerp(Out.Location,Eye,Weight);
            Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Look.Quaternion(),Weight).Rotator();
            Out.FOV=FMath::Lerp(Out.FOV,float(71.+18.*Height),float(Weight));
        }
    };
}

ARiverMode::ARiverMode()
{
    PlayerControllerClass=ARiverController::StaticClass();
    DefaultPawnClass=ARiverRunner::StaticClass();
    HUDClass=ARiverHUD::StaticClass();
}

void ARiverMode::StartPlay()
{
    Super::StartPlay();
    UWorld* World=GetWorld();
    ARiverRunner* P=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(World,0));
    // Only the hidden ceramic contact skin. Its last 33 cm go over the
    // convex coping at up to 57.4 degrees. The eave skirts remain vertical.
    for(TActorIterator<AStaticMeshActor> It(World);It;++It)
    {
        auto* Roof=It->GetStaticMeshComponent();
        if(Roof && Roof->GetStaticMesh())
        {
            const FName Tile=Roof->GetStaticMesh()->GetFName();
            if(Tile==TEXT("SM_SlopeContact"))
                Roof->SetWalkableSlopeOverride(FWalkableSlopeOverride(WalkableSlope_Increase,59.f));
            // These roofs roll over a short, raised ridge. The fitted
            // roofs need up to 63 degrees on the last run to the top.
            // Neither walls, the vertical gable returns nor other actors
            // inherit this change to the character's ground contact.
            if(River::IsCourtPitch(Tile))
                Roof->SetWalkableSlopeOverride(FWalkableSlopeOverride(WalkableSlope_Increase,63.f));
        }
        if(P && Roof && Roof->GetStaticMesh())
        {
            const auto Key=Roof->GetStaticMesh()->GetFName();
            if(Key==TEXT("SM_CottonLoft") || Key==TEXT("SM_SundryLoft"))P->Skylight.Register(*Roof);
            else
            {
                // Both stories use the same frame. Party-wall suffixes
                // refer to the rear and do not change the shopfront.
                const FString Label=Key.ToString();
                if(Label.Len()>=10 && (Label.StartsWith(TEXT("SM_Shop1_")) || Label.StartsWith(TEXT("SM_Shop2_"))) &&
                   FChar::IsDigit(Label[9]))
                    P->Skylight.Fronts.Add({Roof->GetComponentTransform(),int32(Label[9]-'0'),Label[7]=='2'});
            }
        }
    }
    if (!P) return;
    if(P->bHeron && !FParse::Param(FCommandLine::Get(),TEXT("NoJian")))
    {
        P->Steel=World->SpawnActor<ARiverSteel>();
        if(P->Steel.IsValid())P->Steel->Equip(P);
        P->Garden=World->SpawnActor<ARiverGarden>();
        if(P->Garden.IsValid())P->Garden->SetOut(*P);
    }
    P->Crowd=World->SpawnActor<ARiverCrowd>();
    if(P->Steel.IsValid())
    {
        P->Ward=World->SpawnActor<ARiverWard>();
        if(P->Ward.IsValid())P->Ward->Muster(*P);
    }
    // The punt reads this frame's shipping positions. It already orders the lane
    // before the passenger, and the crowd is scheduled after both actors.
    P->HangKite();
    P->Weather=World->SpawnActor<ARiverSeason>();
    P->Votive=World->SpawnActor<ARiverVotive>();
    if(P->Votive)P->Votive->Prepare(P);
    P->Lookout=World->SpawnActor<ARiverWatch>();
    if(P->Lookout)P->Lookout->AddTickPrerequisiteActor(P);
    P->Fair=World->SpawnActor<ARiverFair>();
    if(P->Fair)P->Fair->Open(*P);
    P->Eaves=World->SpawnActor<ARiverEaves>();
    if(P->Eaves)P->Eaves->Open(*P);
    P->Mountain=World->SpawnActor<ARiverMountain>();
    if(P->Mountain)
    {
        P->Mountain->AddTickPrerequisiteActor(P);
        if(P->Crowd)P->Crowd->AddTickPrerequisiteActor(P->Mountain);
    }
    P->Mill=World->SpawnActor<ARiverMill>();
    if(P->Mill)P->Mill->AddTickPrerequisiteActor(P);
    P->RiverLights=World->SpawnActor<ARiverLights>();
    if(P->RiverLights)
    {
        P->RiverLights->Shadows.Customer=P;
        P->RiverLights->AddTickPrerequisiteActor(P);
    }
    P->Passage=World->SpawnActor<ARiverPassage>();
    if(P->Passage && P->Crowd)
    {
        P->Passage->Open(P->Crowd->Traffic,*P);
        P->Crowd->AddTickPrerequisiteActor(P);
    }
    // Optional preview entry. The ordinary ferry start and saved journey
    // are left alone, even when the user supplies only the tour flag.
    if(FParse::Param(FCommandLine::Get(),TEXT("FengleTour")) &&
       FParse::Param(FCommandLine::Get(),TEXT("RiverNoSave")))
    {
        const double Height=P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        P->SetActorLocationAndRotation(FVector(6316.,-13460.,758.+Height),FRotator::ZeroRotator,
            false,nullptr,ETeleportType::TeleportPhysics);
        P->GetCharacterMovement()->StopMovementImmediately();
        if(auto* PC=P->GetController())PC->SetControlRotation(FRotator(-6.,4.,0.));
        P->SetNote(TEXT("丰乐楼夜游　·　本次不存档　　进门右手边找迎客郎，按 E 问路"),9.5f);
    }
    // Standalone editor launches can start before the skinned cloth and Nanite
    // surfaces are compiled. Cooked games never compile these editor assets.
    if (!GUsingNullRHI && !FParse::Param(FCommandLine::Get(),TEXT("RiverColdStart")))
    {
        const double Began=FPlatformTime::Seconds();
        int32 Pending=0;
#if WITH_EDITOR
        if(IsRunningGame())
        {
            Pending=FAssetCompilingManager::Get().GetNumRemainingAssets();
            if (Pending)FAssetCompilingManager::Get().FinishAllCompilation();
        }
#endif
        static const TCHAR* Charts[]={TEXT("T_HeronNormal"),TEXT("T_HeronColour"),TEXT("T_HeronORM"),TEXT("T_Brocade"),TEXT("T_Selvedge"),TEXT("T_Scour")};
        for (int32 i=0;i<(P->bHeron?6:3);++i)
        {
            UTexture2D* Texture=River::Asset<UTexture2D>(P->bHeron?FString(TEXT("People/NightHeron/"))+Charts[i]:
                FString::Printf(TEXT("People/FerryRunner/FerryRunnerSurface%d"),i));
            if(!Texture)continue;
            // Keep the three hero textures at hand during the first walk into the market.
            Texture->SetForceMipLevelsToBeResident(19.f);
            Texture->StreamIn(Texture->GetNumMips(),true);
            Texture->WaitForStreaming();
        }
        PrepareMovingSurfaces(World);
        UE_LOG(LogTemp,Display,TEXT("BIAN ready prepared=%d seconds=%.3f"),Pending,FPlatformTime::Seconds()-Began);
    }
    FString Test;
    P->bTitle=!GUsingNullRHI && !P->bClear && !FParse::Param(FCommandLine::Get(),TEXT("NoRiverTitle")) &&
        (!FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Test) || FParse::Param(FCommandLine::Get(),TEXT("RiverTitles")));
    if (FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Test) && !Test.IsEmpty() && Test.Len()<64 &&
        !Test.Contains(TEXT(".")) && FPaths::MakeValidFileName(Test)==Test && FPaths::GetCleanFilename(Test)==Test)
    {
        ARiverProbe* Probe=World->SpawnActor<ARiverProbe>();
        Probe->Init(P,Test);
    }
}

ARiverRunner::ARiverRunner()
{
    PrimaryActorTick.bCanEverTick=true;
    GetCapsuleComponent()->InitCapsuleSize(33,90);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
    GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    // ACharacter restores this class-default translation on uncrouch.
    // Match the height used by the fitted boots, including floor hover.
    GetMesh()->SetRelativeLocationAndRotation(FVector(0,0,-92.2),FRotator(0,-90,0));
    bUseControllerRotationYaw=false;
    UCharacterMovementComponent* C=GetCharacterMovement();
    C->bOrientRotationToMovement=true;
    C->RotationRate=FRotator(0,635,0);
    C->MaxWalkSpeed=333;
    C->GetNavAgentPropertiesRef().bCanCrouch=true;
    C->SetCrouchedHalfHeight(56.f);
    C->MaxAcceleration=2300;
    C->BrakingDecelerationWalking=1900;
    C->GroundFriction=7.0;
    C->AirControl=.51f;
    C->GravityScale=1.55f;
    C->JumpZVelocity=541;
    C->MaxStepHeight=39;
    C->SetWalkableFloorAngle(48);
    Boom=CreateDefaultSubobject<USpringArmComponent>(TEXT("Chase"));
    Boom->SetupAttachment(GetRootComponent());
    Boom->TargetArmLength=359;
    Boom->TargetOffset=FVector(0,0,36);
    Boom->SocketOffset=FVector(0,42,0);
    Boom->bUsePawnControlRotation=true;
    Boom->ProbeSize=12;
    Boom->bEnableCameraLag=true;
    Boom->CameraLagSpeed=16;
    Boom->CameraLagMaxDistance=33;
    Lens=CreateDefaultSubobject<UCameraComponent>(TEXT("Lens"));
    Lens->SetupAttachment(Boom,USpringArmComponent::SocketName);
    Lens->bUsePawnControlRotation=false;
    Lens->FieldOfView=72;
    // A broad patch of reflected sky reveals navy wool without lighting nearby walls.
    auto* Rim=CreateDefaultSubobject<UPointLightComponent>(TEXT("ReflectedSky"));
    Rim->SetupAttachment(GetRootComponent());
    Rim->SetRelativeLocation(FVector(-96,69,134));
    Rim->SetCastShadows(false);
    Rim->SetLightingChannels(false,true,false);
    Rim->SetIntensityUnits(ELightUnits::Candelas);
    Rim->SetIntensity(15.37f);
    Rim->SetLightColor(FLinearColor(.671f,.862f,.987f));
    Rim->SetAttenuationRadius(317);
    Rim->SetSourceRadius(43);
    Rim->SetVolumetricScatteringIntensity(0.f);
    Rim->SetIndirectLightingIntensity(0.f);
    UPointLightComponent* Bounce=CreateDefaultSubobject<UPointLightComponent>(TEXT("SilkBounce"));
    Bounce->SetupAttachment(GetRootComponent());
    Bounce->SetRelativeLocation(FVector(96,-61,91));
    Bounce->SetLightingChannels(false,true,false);
    Bounce->SetIntensityUnits(ELightUnits::Candelas);
    Bounce->SetIntensity(9.71f);
    Bounce->SetLightColor(FLinearColor(.986f,.889f,.798f));
    Bounce->SetAttenuationRadius(282.f);
    Bounce->SetSourceRadius(48.f);
    Bounce->SetCastShadows(false);
    Bounce->SetVolumetricScatteringIntensity(0.f);
    Bounce->SetIndirectLightingIntensity(0.f);
    GetMesh()->SetLightingChannels(true,true,false);
    StandIn=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ScaleStudy"));
    StandIn->SetupAttachment(GetRootComponent());
    StandIn->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    StandIn->SetRelativeScale3D(FVector(.49,.55,1.76));
}
void ARiverRunner::BeginPlay()
{
    Super::BeginPlay();
    if (Controller) Controller->SetControlRotation(FRotator(-10,2,0));
    if(auto* PC=Cast<APlayerController>(Controller))
    {
        PC->SetInputMode(FInputModeGameOnly());
        PC->SetShowMouseCursor(false);
        if(PC->PlayerCameraManager)
        {
            PC->PlayerCameraManager->ViewPitchMin=-67.f;
            PC->PlayerCameraManager->ViewPitchMax=51.f;
        }
    }
    Sound=NewObject<URiverSound>(this);
    Sound->Open(this);
    Traverse=NewObject<URiverTraverse>(this);
    Traverse->Open(this);
    bClear=FParse::Param(FCommandLine::Get(),TEXT("RiverHide"));
    USkeletalMesh* Body=nullptr;
    const bool bMien=!FParse::Param(FCommandLine::Get(),TEXT("MuteMien"));
    if(!FParse::Param(FCommandLine::Get(),TEXT("LegacyGait")))
    {
        if(!FParse::Param(FCommandLine::Get(),TEXT("OldCourier")))
            Body=River::Asset<USkeletalMesh>(TEXT("People/NightHeron/SK_Heron"));
        bHeron=Body!=nullptr;
        if(!Body)Body=River::Asset<USkeletalMesh>(TEXT("People/FerryRunner/Flow/SK_Wanderer"));
        bWanderer=Body!=nullptr;
        if(Body && bMien)Expression.Fit(Body,241);
    }
    if(!Body && bMien)
    {
        auto* Face=River::Asset<USkeletalMesh>(TEXT("People/FerryRunner/Mien/SK_FerryRunnerMien"));
        if(Expression.Fit(Face,241))Body=Face;
    }
    if(!Body)Body=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/River/People/FerryRunner/SK_FerryRunner.SK_FerryRunner"));
    if(Body)
    {
        // The movement component already precedes both the character and its
        // mesh. Also order pose extraction after the authored playhead update.
        GetMesh()->AddTickPrerequisiteActor(this);
        GetMesh()->SetSkeletalMeshAsset(Body);
        GetMesh()->SetAnimInstanceClass(URiverMotion::StaticClass());
        GetMesh()->SetRelativeLocation(FVector(0,0,-92.2));
        GetMesh()->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        if(auto* M=Cast<URiverMotion>(GetMesh()->GetAnimInstance()))
        {
            M->LoadLibrary(TEXT("FerryRunner"),{"Rest","Walk","Jog","Run","Land","Float","Climb","Tuck","Gaze","Dive","Sail","Kneel","Seat","Sit","Stand","Lower","Offer","Reverence","Taste","Gather","Pass","DrawCord","Lift","Drive","Guard","Release","Roller"});
            if(bWanderer)M->LoadLibrary(TEXT("FerryRunner"),{"Soar","Bound","Swim","Tread","Ascend","Traverse","Crown","Vault","Wade","Crawl","Oarside","Springboard","Underbeam","StepAbove","StepBelow","RushAbove","RushBelow","Sheaf"});
            if(bHeron)M->LoadLibrary(TEXT("FerryRunner"),{"CutA","CutB","CutC","LowA","LowB","LowC","Watch","Draw"});
            M->Pose("Rest",0);
        }
        PostLivery();
    }
    else
        StandIn->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder")));
}
void ARiverRunner::SetupPlayerInputComponent(UInputComponent* I)
{
    Super::SetupPlayerInputComponent(I);
    I->BindAxis("Forward",this,&ARiverRunner::MoveFront);
    I->BindAxis("Side",this,&ARiverRunner::MoveSide);
    I->BindAxis("Look",this,&ARiverRunner::LookRight);
    I->BindAxis("PadX",this,&ARiverRunner::PadX);
    I->BindAxis("PadY",this,&ARiverRunner::PadY);
    I->BindAxis("Tilt",this,&ARiverRunner::LookUp);
    I->BindAction("Stride",IE_Pressed,this,&ARiverRunner::StrideOn);
    I->BindAction("Stride",IE_Released,this,&ARiverRunner::StrideOff);
    I->BindAction("Linger",IE_Pressed,this,&ARiverRunner::StrollOn).bConsumeInput=false;
    I->BindAction("Linger",IE_Released,this,&ARiverRunner::StrollOff).bConsumeInput=false;
    for(auto Key:{EKeys::Z,EKeys::Gamepad_LeftShoulder})
    {
        I->BindKey(Key,IE_Pressed,this,&ARiverRunner::TakeCover).bConsumeInput=false;
        I->BindKey(Key,IE_Released,this,&ARiverRunner::LeaveCover).bConsumeInput=false;
    }
    I->BindAction("Spring",IE_Pressed,this,&ARiverRunner::Spring);
    I->BindAction("Spring",IE_Released,this,&ARiverRunner::Unpress);
    I->BindAction("Use",IE_Pressed,this,&ARiverRunner::Use);
    I->BindAction("Restart",IE_Pressed,this,&ARiverRunner::Recenter);
    I->BindKey(EKeys::LeftMouseButton,IE_Pressed,this,&ARiverRunner::PointAt);
    I->BindKey(EKeys::J,IE_Pressed,this,&ARiverRunner::PointAt);
    for(auto K:{EKeys::Y,EKeys::Gamepad_RightShoulder})
        I->BindKey(K,IE_Pressed,this,&ARiverRunner::NewDebate).bConsumeInput=false;
    I->BindKey(EKeys::One,IE_Pressed,this,&ARiverRunner::ResponseOne);
    I->BindKey(EKeys::Two,IE_Pressed,this,&ARiverRunner::ResponseTwo);
    I->BindKey(EKeys::Three,IE_Pressed,this,&ARiverRunner::ResponseThree);
    I->BindKey(EKeys::Enter,IE_Pressed,this,&ARiverRunner::ResponsePick);
    I->BindKey(EKeys::Gamepad_FaceButton_Top,IE_Pressed,this,&ARiverRunner::ResponsePick).bConsumeInput=false;
    for(auto K:{EKeys::Up,EKeys::Gamepad_DPad_Up})
        I->BindKey(K,IE_Pressed,this,&ARiverRunner::ResponsePrev).bConsumeInput=false;
    for(auto K:{EKeys::Down,EKeys::Gamepad_DPad_Down})
        I->BindKey(K,IE_Pressed,this,&ARiverRunner::ResponseNext).bConsumeInput=false;
    I->BindKey(EKeys::Q,IE_Pressed,this,&ARiverRunner::ReturnBlade);
    I->BindKey(EKeys::Gamepad_RightTrigger,IE_Pressed,this,&ARiverRunner::PadSword);
    I->BindKey(EKeys::LeftMouseButton,IE_Released,this,&ARiverRunner::PickUp);
    I->BindAction("Guide",IE_Pressed,this,&ARiverRunner::ShowHelp);
    I->BindAction("Survey",IE_Pressed,this,&ARiverRunner::ShowMap);
    I->BindAction("PreviousPlace",IE_Pressed,this,&ARiverRunner::PreviousPlace);
    I->BindAction("NextPlace",IE_Pressed,this,&ARiverRunner::NextPlace);
    I->BindAction("Clear",IE_Pressed,this,&ARiverRunner::ClearUI);
    I->BindAction("Hour",IE_Pressed,this,&ARiverRunner::ChangeHour);
    I->BindAction("Quit",IE_Pressed,this,&ARiverRunner::Leave);
    I->BindAction("Frame",IE_Pressed,this,&ARiverRunner::FrameView);
    I->BindAction("Shutter",IE_Pressed,this,&ARiverRunner::SaveView);
    I->BindKey(EKeys::L,IE_Pressed,this,&ARiverRunner::ReadLetters);
    I->BindAction("ChangeCoat",IE_Pressed,this,&ARiverRunner::ChangeCoat);
    I->BindAction("KeepSubject",IE_Pressed,this,&ARiverRunner::Subject);
    I->BindAction("Thirds",IE_Pressed,this,&ARiverRunner::Thirds);
    I->BindAction("FocalIn",IE_Pressed,this,&ARiverRunner::ZoomIn);
    I->BindAction("FocalOut",IE_Pressed,this,&ARiverRunner::ZoomOut);
    I->BindAction("LookCloser",IE_Pressed,this,&ARiverRunner::LeanIn);
    I->BindAction("LookCloser",IE_Released,this,&ARiverRunner::LeanBack);
    I->BindAxis("Crane",this,&ARiverRunner::Crane);
    I->BindAxis("Exposure",this,&ARiverRunner::Exposure);
}
void ARiverRunner::ChangeHour()
{
    if(bMap){ReadLetters();return;}
    if (!Weather || bHelp || bMap || (Mode!=ERunnerMove::Free && Mode!=ERunnerMove::Passage)) return;
    Weather->ChangeHour();
    SetNote(Weather->bEvening?TEXT("汴河灯初上"):TEXT("春晓"),2.45f);
}
void ARiverRunner::PadSword()
{
    auto* PC=Cast<APlayerController>(Controller);
    if(!Steel.IsValid() || bFraming || bMap || (PC && PC->IsInputKeyDown(EKeys::Gamepad_LeftTrigger)))
        ChangeCoat();
    else if(PC && PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder))ReturnBlade();
    else PointAt();
}
void ARiverRunner::NewDebate(){if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->NewQuestions();}
void ARiverRunner::ResponseOne(){if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Select(0);}
void ARiverRunner::ResponseTwo(){if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Select(1);}
void ARiverRunner::ResponseThree(){if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Select(2);}
void ARiverRunner::ResponsePick(){if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Pick();}
void ARiverRunner::ResponsePrev()
{
    if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Step(-1);
    else if(Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Supper && Fair->Supper)
        Fair->Supper->Choose(*this,-1);
}
void ARiverRunner::ResponseNext()
{
    if(Eaves && Mode==ERunnerMove::Courtyard)Eaves->Step(1);
    else if(Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Supper && Fair->Supper)
        Fair->Supper->Choose(*this,1);
}
void ARiverRunner::TakeCover()
{
    const auto* Move=GetCharacterMovement();
    if(!bWanderer || Mode!=ERunnerMove::Free || bTitle || bHelp || bMap || bFraming ||
       (Steel.IsValid() && (Steel->IsBusy() || Steel->IsDrawn())) || (Veil && Veil->bOut) ||
       !Move->IsMovingOnGround() || !River::IsPantile(Cast<UStaticMeshComponent>(Move->CurrentFloor.HitResult.GetComponent())))return;
    bAtCover=true;
}
void ARiverRunner::LeaveCover()
{
    if(!bAtCover && !bIsCrouched)return;
    bAtCover=false;
    UnCrouch();
    // Spring, the line grab and the river all use the standing capsule.
    // Restore it before they measure the player in the same input tick.
    if(bIsCrouched)
    {
        GetCharacterMovement()->UnCrouch(false);
        // This synchronous exit happens outside CharacterMovement's
        // deferred update. OnEndCrouch edits relative Z in place. A draw
        // or mantle can then freeze movement for the next dozen frames.
        // Push the new transform now so the rig never inherits the 34 cm
        // rise of the capsule centre.
        GetMesh()->UpdateComponentToWorld();
    }
}
void ARiverRunner::CoverStep(float Dt)
{
    if(!bAtCover && !bIsCrouched && LowPose<=0.f)return;
    auto* Move=GetCharacterMovement();
    if(bAtCover && (bHelp || bMap || bFraming || Mode!=ERunnerMove::Free ||
       !Move->IsMovingOnGround() || !River::IsPantile(Cast<UStaticMeshComponent>(Move->CurrentFloor.HitResult.GetComponent()))))
        LeaveCover();
    const bool Duck=bAtCover && !bLeaning && Move->Velocity.SizeSquared2D()<14.*14.;
    if(Duck)Crouch();else UnCrouch();
    LowPose=FMath::FInterpConstantTo(LowPose,bIsCrouched?1.f:0.f,Dt,Duck?2.68f:3.48f);
}
void ARiverRunner::PointAt()
{
    LeaveCover();
    if(Mode==ERunnerMove::Courtyard){ResponsePick();return;}
    if(bMap){Scroll.Touch(*this,true);return;}
    if(Steel.IsValid())Steel->Attack();
}
void ARiverRunner::ReturnBlade()
{
    LeaveCover();
    if(Steel.IsValid())Steel->Toggle();
}
void ARiverRunner::MoveFront(float V)
{
    if(bAtCover && FMath::Abs(V)>.12f)LeaveCover();
    if(Traverse)Traverse->Stick.X=V;
    if(bFraming){FrameDrive.X=V;return;}
    if(Steel.IsValid() && !Steel->CanMove())return;
    if (Controller && !bTitle && !bHelp && !bMap && Mode==ERunnerMove::Free && V!=0)
        AddMovementInput(FRotator(0,Controller->GetControlRotation().Yaw,0).Vector(),V);
}
void ARiverRunner::MoveSide(float V)
{
    if(bAtCover && FMath::Abs(V)>.12f)LeaveCover();
    if(Traverse)Traverse->Stick.Y=V;
    if(bFraming){FrameDrive.Y=V;return;}
    if(Steel.IsValid() && !Steel->CanMove())return;
    if (Controller && !bTitle && !bHelp && !bMap && Mode==ERunnerMove::Free && V!=0)
        AddMovementInput(FRotator(0,Controller->GetControlRotation().Yaw+90,0).Vector(),V);
}
void ARiverRunner::LookRight(float V)
{
    if(bFraming){FrameAngle.Yaw=FRotator::NormalizeAxis(FrameAngle.Yaw+V*.67f*FrameFOV/65.f);return;}
    if(Mode==ERunnerMove::Passage && Passage){Passage->Look(V*.82f,0);return;}
    if(!bHelp && !bMap && CanLook()) AddControllerYawInput(V*.82f);
}
void ARiverRunner::LookUp(float V)
{
    if(bFraming){FrameAngle.Pitch=FMath::Clamp(FrameAngle.Pitch+V*.64f*FrameFOV/65.f,-88.,88.);return;}
    if(Mode==ERunnerMove::Passage && Passage){Passage->Look(0,V*.78f);return;}
    if(!bHelp && !bMap && CanLook()) AddControllerPitchInput(V*.78f);
}
void ARiverRunner::PadX(float V){ LookRight(V*172.f*GetWorld()->GetDeltaSeconds()); }
void ARiverRunner::PadY(float V){ LookUp(V*115.f*GetWorld()->GetDeltaSeconds()); }
void ARiverRunner::Leave()
{
    if(Mode==ERunnerMove::Courtyard && Eaves)
    {
        if(!Eaves->TurnNote(0))Eaves->Depart();
        return;
    }
    if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court){Crowd->Court->Withdraw(*this);return;}
    if(Mode==ERunnerMove::Market && Fair){Fair->Leave(*this);return;}
    if(Mode==ERunnerMove::Watchtower || Mode==ERunnerMove::Lantern || Mode==ERunnerMove::Grain || Mode==ERunnerMove::Halcyon || Mode==ERunnerMove::Votive){EndMove();return;}
    if(Mode==ERunnerMove::Watch || (Mode==ERunnerMove::Offer && RiverLights && RiverLights->Watching())){EndMove();return;}
    if(bFraming){FrameView();return;}
    if(bTitle){bEnterEarly=true;return;}
    if(bMap)
    {
        if(Scroll.bBare)Scroll.ViewPainting(false);
        else if(Scroll.bRoofPage)Scroll.FlipRoof(*this);
        else if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this);
        else Scroll.Close(*this);
        return;
    }
    if(bHelp){bHelp=false;return;}
    if(Crowd && Crowd->Breeze.Active()){Crowd->Breeze.Exit(*Crowd);return;}
    if(Traverse && Traverse->Wish.LetPass(false))return;
    if(bQuitConfirm){ UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(Controller),EQuitPreference::Quit,false); return; }
    bQuitConfirm=true;
    ConfirmTime=3;
    SetNote(TEXT("再按一次 Esc，辞别汴京。"),3);
}
void ARiverRunner::SetNote(const FString& Line,float Duration){Note=Line;NoteTime=Duration;}
void ARiverRunner::ResetToQuay()
{
    LeaveCover();
    LowPose=0.f;
    if(Steel.IsValid())Steel->Cancel();
    if(bMap)Scroll.Close(*this);
    if(bFraming)FrameView();
    if(Mountain)Mountain->Reset();
    if(Mode==ERunnerMove::Market && Fair)Fair->Close(*this,true);
    if(Mode==ERunnerMove::Courtyard && Eaves)Eaves->Release();
    if(Mode==ERunnerMove::Votive && Votive)Votive->Release();
    if(Traverse)Traverse->Reset();
    if(Mode==ERunnerMove::Halcyon)if(auto* H=FRiverHalcyon::Find(*this))H->Release(*this);
    if(Mode==ERunnerMove::Grain)if(auto* G=FRiverGrain::Find(*this))G->Release(*this);
    if(Mode==ERunnerMove::Watch)StandUp(false);
    if(Lookout && Lookout->InUse(*this))Lookout->Release(*this,true);
    if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court)Crowd->Court->Release(*this,true);
    bLeaning=false;
    if(Crowd)Crowd->ClearHearing();
    if(Mode==ERunnerMove::Tea)LeaveTable();
    if(Mode==ERunnerMove::Sluice && Mill)Mill->Release();
    if(RiverLights)RiverLights->Stop(*this);
    if(Mode==ERunnerMove::Passage && Passage)Passage->DetachRider();
    ClearStraw();
    Mode=ERunnerMove::Free;bHelp=bMap=false;
    SettleKite();
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    // A deliberate return cuts between streets. Restore the supported
    // stance and the hat here, rather than playing a short fall and the
    // entire sling arc after the cut at the quay.
    SetActorLocationAndRotation(FVector(-3100,-150,92.2),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    ShoulderTime=AirTime=0.f;
    bGroundSample=false;
    if(bWanderer && !RainGear.IsEmpty() && (bSling || BrimShift<1.f))
    {
        bSling=false;
        BrimShift=1.f;
        auto* Hat=RainGear[0].Get();
        Hat->AttachToComponent(GetMesh(),FAttachmentTransformRules::SnapToTargetNotIncludingScale,TEXT("Head"));
        Hat->SetRelativeTransform(bNightPost?NightBrim:ReedBrim);
    }
    if(Controller) Controller->SetControlRotation(FRotator(-10,2,0));
    if(auto* PC=Cast<APlayerController>(Controller);PC && PC->PlayerCameraManager)
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    ++Resets;
    SetNote(TEXT("已回到渡头。"));
}
bool ARiverRunner::AtOutlook() const
{
    FVector Q=GetActorLocation();
    return Q.X<5160 && Q.X>4770 && FMath::Abs(Q.Y)<139 && Q.Z>1120 && Q.Z<1220;
}
void ARiverRunner::RecallVista()
{
    if(MoveTime<=.65f || VistaExit>=0.f)return;
    const double AtRest=double(MoveTime)+.5*GateBrake-GateTurn(InitialAim);
    const float Finish=MoveTime+float(GateBrake+FGateLens(AtRest).Back());
    if(Finish>=MoveDuration)return;
    VistaExit=MoveTime;
    MoveDuration=Finish;
}

void ARiverRunner::Use()
{
    LeaveCover();
    if(Mode==ERunnerMove::Vista){RecallVista();return;}
    if(Mode==ERunnerMove::Courtyard && Eaves){Eaves->Depart();return;}
    if(!bMap && Steel.IsValid() && !Steel->CanMove())return;
    if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court){Crowd->Court->Withdraw(*this);return;}
    if(Mode==ERunnerMove::Market && Fair){Fair->Leave(*this);return;}
    if(Mode==ERunnerMove::Watchtower || Mode==ERunnerMove::Lantern || Mode==ERunnerMove::Grain || Mode==ERunnerMove::Halcyon || Mode==ERunnerMove::Votive){EndMove();return;}
    if(Mode==ERunnerMove::Watch || (Mode==ERunnerMove::Offer && RiverLights && RiverLights->Watching())){EndMove();return;}
    if(bFraming)return;
    if(bMap)
    {
        if(Scroll.bBare)return;
        if(Scroll.bRoofPage){Scroll.MarkRoof(*this);return;}
        if(!Scroll.CanShow(ChartPage)){Scroll.Turn(*this,0);return;}
        const int32 Leaf=Scroll.Leaf-FRiverWish::FirstLeaf;
        if(Traverse && Traverse->Wish.HasRead(Leaf) && Crowd && Crowd->Breeze.Toys[Leaf].bReady)
        {
            if(!Scroll.CanShow(FRiverWish::Chart))
            {
                Scroll.Prints(*this);
                SetNote(TEXT("先登高，待灯阶的雾散了再寻人。"),2.f);
                return;
            }
            Traverse->Wish.Follow=Leaf;
            Scroll.RoofPin=INDEX_NONE;
            ChartPage=Bookmark=FRiverWish::Chart;
            Scroll.Close(*this);
            SetNote(FString::Printf(TEXT("循路引，去找%s。"),FRiverWish::Author(Leaf)),1.666f);
            return;
        }
        if(Scroll.Leaf!=INDEX_NONE){Scroll.Prints(*this);return;}
        const bool Return=Traverse && ChartPage==FRiverWish::Chart && Traverse->Wish.Follow!=INDEX_NONE;
        if(Traverse)Traverse->Wish.Follow=INDEX_NONE;
        Scroll.RoofPin=INDEX_NONE;
        Bookmark=(!Return && Bookmark==ChartPage?0:ChartPage);
        return;
    }
    if(Crowd && (Crowd->Breeze.Press() || Crowd->Breeze.Begin(*Crowd,*this)))return;
    if(!bHelp && !bTitle && Traverse && Traverse->Use())return;
    if(Mode==ERunnerMove::Passage && Passage){Passage->Use(*this);return;}
    if(Mode==ERunnerMove::Tea){if(MoveTime<4.96f)bStandEarly=true;return;}
    if (bTitle || bHelp || bMap || Mode!=ERunnerMove::Free) return;
    // Only an unclaimed press reaches here. A ledge release, dive or
    // conversation must never also trigger the wrist spring.
    if(!GetCharacterMovement()->IsMovingOnGround())
    {
        if(Veil && GetCharacterMovement()->IsFalling())Veil->Flick();
        return;
    }
    if(auto* D=URiverDistrict::Near(*this);D && D->Trade(*this))return;
    if(Votive && Votive->Tie())return;
    if(Eaves && Eaves->Visit())return;
    if(auto* H=FRiverHalcyon::Find(*this);H && H->Use(*this))return;
    if(auto* G=FRiverGrain::Find(*this);G && G->Use(*this))return;
    if(Mountain && Mountain->Use(*this))return;
    if(Lookout && Lookout->Survey(*this))return;
    if(AtOutlook())
    {
        const FRotator Aim=Controller?Controller->GetControlRotation():GetActorRotation();
        BeginMove(ERunnerMove::Vista,GateTurn(Aim)+GateFlight,GetActorLocation());
        NoteTime=0; bHelp=bMap=false;
        return;
    }
    if(Passage && Passage->Use(*this))return;
    if(Mill && Mill->Use(*this))return;
    if(Fair && Fair->Enter(*this))return;
    if(AtTable()){TakeTea();return;}
    if(RiverLights && RiverLights->TryLaunch(*this))return;
    if(TakeKite())return;
    if(Watch())return;
    if(Crowd && Crowd->Court && Crowd->Court->Enter(*this))return;
    if(Crowd && Crowd->Talk(this))return;
    if(Veil){Veil->Flick();return;}
    SetNote(TEXT("沿东水门旁的石阶登城。"),3);
}
FString ARiverRunner::Hint() const
{
    if(bAtCover && Mode==ERunnerMove::Free)
    {
        const auto* PC=Cast<APlayerController>(Controller);
        if(PC && PC->IsInputKeyDown(EKeys::Gamepad_LeftShoulder))
            return bLeaning?TEXT("松开左扳机　重新伏低"):TEXT("按住左扳机　探看　　　松开左肩　起身");
        return bLeaning?TEXT("松开右键　重新伏低"):TEXT("按住右键　探看　　　松开 Z　起身");
    }
    if(Crowd)
    {
        if(Crowd->Breeze.Active())return FString();
        const FString Line=Crowd->Breeze.Prompt(*Crowd,*this);
        if(!Line.IsEmpty())return Line;
    }
    if(Traverse && UsingHands())return Traverse->Hint();
    if(Mode==ERunnerMove::Tea && !bStandEarly && MoveTime>1.8f && MoveTime<4.96f)return TEXT("E　起身");
    if(Passage)
    {
        const FString Line=Passage->Prompt(*this);
        if(!Line.IsEmpty())return Line;
    }
    if(Fair && Mode==ERunnerMove::Market)return Fair->Hint(*this);
    if(Mode!=ERunnerMove::Free)return FString();
    if(auto* D=URiverDistrict::Near(*this))
    {
        const auto Ask=D->Hint(*this);
        if(!Ask.IsEmpty())return Ask;
    }
    if(Eaves)
    {
        const FString Nearby=Eaves->Prompt();
        if(!Nearby.IsEmpty())return Nearby;
    }
    if(Votive)
    {
        const auto Caption=Votive->Prompt();
        if(!Caption.IsEmpty())return Caption;
    }
    if(const auto* H=FRiverHalcyon::Find(*this);H && H->Place(*this))return TEXT("E　观水上百戏");
    if(const auto* G=FRiverGrain::Find(*this);G && G->Place(*this))return TEXT("E　候漕船过桥");
    if(Mountain && Mountain->Place(*this))return Mountain->Prompt();
    if(Lookout && Lookout->AtRail(*this))return Lookout->Prompt();
    if(Mill)
    {
        const FString Prompt=Mill->Hint(*this);
        if(!Prompt.IsEmpty())return Prompt;
    }
    if(Fair)
    {
        const auto HintLine=Fair->Hint(*this);
        if(!HintLine.IsEmpty())return HintLine;
    }
    if(AtTable())return TEXT("E　荷池边吃茶");
    if(AtOutlook())return bSurveyed?TEXT("空格　跃向草车　　 E　再看一回"):TEXT("E　登高望汴");
    if(RiverLights)
    {
        FString Offer=RiverLights->Hint(*this);
        if(!Offer.IsEmpty())return Offer;
    }
    if(NearKite())return TEXT("E　收起屋脊上的纸燕");
    if(Crowd && Crowd->Court && Crowd->Court->Offer(*this))return TEXT("E　下场蹴鞠　　三脚为一局");
    if(int32 Spot=BoxSide())return Spot==3?TEXT("E　看影戏"):Spot==2?TEXT("E　楼上看戏"):TEXT("E　看牡丹棚百戏");
    if(Crowd && !Crowd->Prompt.IsEmpty())
    {
        if(Swallow==ESwallow::Carried && Crowd->Locals.IsValidIndex(Crowd->Nearby) &&
           Crowd->Locals[Crowd->Nearby].Key==TEXT("B120"))return TEXT("E　将纸燕交还安宁");
        return Crowd->Prompt;
    }
    const auto* Move=GetCharacterMovement();
    if(bWanderer && Move->IsMovingOnGround() && Move->Velocity.SizeSquared2D()<30.*30. &&
       River::IsPantile(Cast<UStaticMeshComponent>(Move->CurrentFloor.HitResult.GetComponent())) &&
       (!Steel.IsValid() || (!Steel->IsBusy() && !Steel->IsDrawn())) && (!Veil || !Veil->bOut))
    {
        const auto Mid=GetActorLocation();
        FHitResult Hit;
        if(GetWorld()->LineTraceSingleByChannel(Hit,Mid,Mid+GetActorForwardVector()*175.,ECC_Visibility,
                FCollisionQueryParams(SCENE_QUERY_STAT(StockPrompt),false,this)) && River::IsTimberScreen(Hit.GetActor()))
            return TEXT("按住 Z　伏在木垛后");
    }
    return FString();
}
void ARiverRunner::BeginMove(ERunnerMove Next,float Time,FVector End)
{
    LeaveCover();
    if(Sound)
    {
        if(Next==ERunnerMove::Vista)Sound->Cue("Survey");
        if(Next==ERunnerMove::Dive)Sound->Cue("Plunge");
        if(Next==ERunnerMove::Recover)Sound->Cue("Straw");
    }
    if(Veil)Veil->Sheathe();
    Mode=Next;
    MoveTime=0;
    Origin=GetActorLocation();
    Destination=End;
    MoveDuration=Time;
    // After mouse input UE can store a shallow downward look as 348
    // degrees. Keep its signed equivalent before interpolating pitch. A
    // normalization *after* interpolation still swings through the poles.
    InitialAim=(Controller?Controller->GetControlRotation():GetActorRotation()).GetNormalized();
    if(Mode==ERunnerMove::Vista)VistaExit=-1.f;
    if(Next==ERunnerMove::Vista || Next==ERunnerMove::Watchtower || Next==ERunnerMove::Votive ||
        Next==ERunnerMove::Courtyard)Scroll.BeforeLookout=FRiverScroll::Unveiled(*this);
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->SetMovementMode(MOVE_None);
}
void ARiverRunner::EndMove(bool bFailed)
{
    const bool bLookout=Mode==ERunnerMove::Vista || Mode==ERunnerMove::Watchtower ||
        Mode==ERunnerMove::Votive || Mode==ERunnerMove::Courtyard;
    if(Mode==ERunnerMove::Recover || (Mode==ERunnerMove::Dive && bFailed))ClearStraw();
    if(Mode==ERunnerMove::Courtyard && Eaves)Eaves->Release();
    if(Mode==ERunnerMove::Votive && Votive)Votive->Release();
    if(Mode==ERunnerMove::Market && Fair)Fair->Close(*this,bFailed);
    if(Mode==ERunnerMove::Halcyon)if(auto* H=FRiverHalcyon::Find(*this))H->Release(*this);
    if(Mode==ERunnerMove::Grain)if(auto* G=FRiverGrain::Find(*this))G->Release(*this);
    if(Mode==ERunnerMove::Lantern && Mountain)Mountain->Release(*this,bFailed);
    if(Mode==ERunnerMove::Watch)StandUp(!bFailed && MoveTime>=MoveDuration);
    if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court)Crowd->Court->Release(*this,false);
    if(Mode==ERunnerMove::Offer && RiverLights)RiverLights->Stop(*this);
    if(Mode==ERunnerMove::Tea)LeaveTable();
    if(Mode==ERunnerMove::Sluice && Mill)Mill->Release();
    if(Lookout && Lookout->InUse(*this))Lookout->Release(*this,bFailed);
    if(bFailed) ++Blocked;
    else
    {
        if(Mode==ERunnerMove::Climb)++Climbs;
        if(Mode==ERunnerMove::Vault)++Vaults;
        if(Mode==ERunnerMove::Recover)bDove=true;
        if(Mode==ERunnerMove::Vista)
        {
            bSurveyed=true;
            if(Controller && VistaExit<0.f) Controller->SetControlRotation(FRotator(-16,180,0));
            SetNote(TEXT("空格　跃入草车"),4);
        }
        if(Mode==ERunnerMove::Dive)
        {
            BeginMove(ERunnerMove::Recover,StrawSpan,FVector(3579.,0.,92.2));
            return;
        }
    }
    Mode=ERunnerMove::Free;
    auto* Move=GetCharacterMovement();
    // A grounded action ends on its own standing mark. Passing through
    // fall mode first would sink both feet and engage the knee solver
    // abruptly on the next tick. Keep a real drop if there is no floor.
    FFindFloorResult Floor;
    Move->FindFloor(GetActorLocation(),Floor,false);
    const bool Standing=Floor.IsWalkableFloor() && Floor.GetDistanceToFloor()<=3.51f;
    Move->SetMovementMode(Standing?MOVE_Walking:MOVE_Falling);
    if(bLookout && !bFailed && !bMap)Scroll.AfterLookout(*this);
}
bool ARiverRunner::SeekLedge()
{
    const FVector P=GetActorLocation(),Up=FVector::UpVector;
    FVector Fwd=GetLastMovementInputVector().GetSafeNormal2D();
    if(Fwd.IsNearlyZero()) Fwd=GetActorForwardVector().GetSafeNormal2D();
    FHitResult Front,Top,Beyond;
    FCollisionQueryParams Filter(SCENE_QUERY_STAT(Ledge),false,this);
    auto Trace=[&](FHitResult& R,FVector A,FVector B)
    {
        return GetWorld()->LineTraceSingleByChannel(R,A,B,ECC_Visibility,Filter);
    };
    bool bFound=false;
    for(float Z : {-33.f,0.f,23.f,45.f,65.f,84.f})
    {
        if(Trace(Front,P+Z*Up,P+Z*Up+Fwd*124) && FMath::Abs(Front.ImpactNormal.Z)<=.28){bFound=true;break;}
    }
    if(!bFound) { UE_LOG(LogTemp,Verbose,TEXT("No ledge ahead"));return false; }
    // Follow the wall normal on a shallow diagonal. Otherwise a trace that
    // clips one corner of a deep platform can mistake it for a narrow rail.
    const FVector Approach=-Front.ImpactNormal.GetSafeNormal2D();
    if(FVector::DotProduct(Fwd,Approach)>.775)
    {
        const FVector A(P.X,P.Y,Front.ImpactPoint.Z);
        FHitResult Straight;
        if(Trace(Straight,A,A+Approach*127) && Straight.GetComponent()==Front.GetComponent())
        {
            Fwd=Approach;
            Front=Straight;
        }
    }
    const FVector Crest=Front.ImpactPoint+Fwd*45;
    if(!Trace(Top,Crest+Up*168,Crest-Up*26) || Top.ImpactNormal.Z<.75) return false;
    const float Height=Top.ImpactPoint.Z-P.Z+90;
    if(Height<50 || Height>187) return false;
    bool bCross=false;
    FVector End=Top.ImpactPoint+Up*94;
    FVector B=Front.ImpactPoint+Fwd*177;
    FHitResult BackEdge;
    const FVector LastHandhold=Front.ImpactPoint+Fwd*147;
    const bool bDeep=Trace(BackEdge,LastHandhold+Up*162,LastHandhold-Up*84)
        && BackEdge.ImpactPoint.Z>P.Z-63;
    if(Height<120 && !bDeep && Trace(Beyond,B+Up*96,B-Up*108) && Beyond.ImpactNormal.Z>.8 &&
       FMath::Abs(Beyond.ImpactPoint.Z-(P.Z-90))<28 && !Trace(Beyond,P+Up*(Height+7),B+Up*(Height+40)))
    {
        FHitResult Landing;
        if(Trace(Landing,B+Up*96,B-Up*108))
        {
            End=Landing.ImpactPoint+94*Up;
            bCross=true;
        }
    }
    auto ClearAt=[&](const FVector& Point)
    {
        return !GetWorld()->OverlapBlockingTestByChannel(Point,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(32,89),Filter);
    };
    // The landing ray can fall into a slit between crates that the capsule cannot enter.
    if(bCross && !ClearAt(End)){bCross=false; End=Top.ImpactPoint+Up*94;}
    if(!ClearAt(End)) return false;
    SetActorRotation(Fwd.Rotation());
    MoveLift=Height+12;
    ClimbFromLow=bCross?0.f:CoverDepth();
    BeginMove(bCross?ERunnerMove::Vault:ERunnerMove::Climb,bCross?.76f:.58f+Height*.001f+.286f*ClimbFromLow,End);
    return true;
}
void ARiverRunner::Unpress()
{
    if(Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Supper && Fair->Supper)
        Fair->Supper->Release(*this);
    StopJumping();
    if(Traverse)Traverse->LetGo();
}
void ARiverRunner::Spring()
{
    LeaveCover();
    if(Mode==ERunnerMove::Vista){RecallVista();return;}
    if(Mode==ERunnerMove::Courtyard && Eaves){Eaves->Depart();return;}
    if(!bMap && Steel.IsValid() && !Steel->CanMove())return;
    if(Mode==ERunnerMove::Halcyon)
    {
        if(auto* H=FRiverHalcyon::Find(*this))H->Release(*this,true);
        EndMove();return;
    }
    if(Mode==ERunnerMove::Market && Fair){Fair->Press(*this);return;}
    if(Mode==ERunnerMove::Lantern && Mountain){Mountain->Walk(*this);return;}
    if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court){Crowd->Court->Strike(*this);return;}
    if(Mode==ERunnerMove::Watchtower || Mode==ERunnerMove::Lantern || Mode==ERunnerMove::Grain || Mode==ERunnerMove::Halcyon || Mode==ERunnerMove::Votive){EndMove();return;}
    if(Mode==ERunnerMove::Watch || (Mode==ERunnerMove::Offer && RiverLights && RiverLights->Watching())){EndMove();return;}
    if(bFraming)return;
    if(bTitle){bEnterEarly=true;return;}
    if(bHelp || bMap)return;
    if(Crowd && Crowd->Breeze.Press())return;
    if(Traverse && Traverse->Spring())return;
    if(Mode!=ERunnerMove::Free || !GetCharacterMovement()->IsMovingOnGround())return;
    if(Lookout && Lookout->Ride(*this))return;
    if(AtOutlook() && bSurveyed)
    {
        SetActorRotation(FRotator(0,180,0));
        if(Controller)Controller->SetControlRotation(FRotator(-16,180,0));
        BeginMove(ERunnerMove::Dive,100.f/60.f,FVector(3900.,0.,227.6));
        StrawStep();
        NoteTime=0;
    }
    else if(!SeekLedge() && !(Traverse && Traverse->Grab()))
    {
        ++Springs;Jump();
        if(Traverse)Traverse->bPress=true;
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN spring mode=%d at=%s fwd=%s input=%s"),int32(Mode),*GetActorLocation().ToCompactString(),*GetActorForwardVector().ToCompactString(),*GetLastMovementInputVector().ToCompactString());
}
void ARiverRunner::Landed(const FHitResult& Hit)
{
    Super::Landed(Hit);
    ++Landings;
    LandingTime=(AirTime>.18f || GetVelocity().Z< -169.f)?.22f:0.f;
    AirTime=0.f;
    StopJumping();
}
void ARiverRunner::Tick(float Dt)
{
    Super::Tick(Dt);
    if(bMap)Scroll.Pan(*this,Dt);
    if (bTitle)AdvanceTitle(Dt);
    if(!bTitle) Clock+=Dt;
    if(Expression.bFace && !bTitle)
    {
        const bool Listen=Crowd && Crowd->SpeechTime>0 && Crowd->Locals.IsValidIndex(Crowd->Current);
        FVector Goal=FVector::ZeroVector;
        if(Listen)
        {
            const auto& N=Crowd->Locals[Crowd->Current];
            Goal=N.EyesWorld();
        }
        Expression.Courier(GetMesh(),Clock,Goal,Listen && FVector::DistSquared(Goal,GetActorLocation())<FMath::Square(450.));
    }
    if(Passage)Passage->Step(*this,Dt);
    const FVector Here=GetActorLocation();
    if(!bCrossedGallery && Here.Z>786 && Here.Z<831 && FMath::Abs(Here.X+4011)<126 && FMath::Abs(Here.Y+3325)<108)
        bCrossedGallery=true;
    if(!bTitle)NoteTime-=Dt;
    LandingTime-=Dt; ConfirmTime-=Dt;
    if(ConfirmTime<=0)bQuitConfirm=false;
    CoverStep(Dt);
    if(Traverse)Traverse->Advance(Dt);
    if(Steel.IsValid())Steel->Advance(Dt);
    if(GetActorLocation().Z<-650 && !UsingHands() && !URiverDistrict::IsBelow(GetActorLocation()))
        {ResetToQuay();return;}
    UCharacterMovementComponent* C=GetCharacterMovement();
    C->MaxWalkSpeed=bSlow?153:(bStride?626:327);
    // Approaching a raised ridge, the capsule touches the side before its
    // axis reaches the highest tiles. Account for the run under the front
    // of the capsule on a tile slope. Flat roofs and streets retain 39 cm.
    C->MaxStepHeight=39.f;
    C->MaxSimulationTimeStep=.05f;
    if(Mode==ERunnerMove::Free && C->IsMovingOnGround() && C->CurrentFloor.IsWalkableFloor())
    {
        const auto& Ground=C->CurrentFloor.HitResult;
        const double Z=Ground.ImpactNormal.Z;
        const auto* Slope=Cast<UStaticMeshComponent>(Ground.GetComponent());
        // Walking advances along the PREVIOUS tangent, then searches down
        // for the new floor. Over a convex crest at 626 cm/s one 30 Hz
        // step can leave both pitches outside the 39 cm search. Bound this
        // change of height per physics step, even with a low render rate.
        if(Slope && Slope->GetStaticMesh() && River::IsCourtPitch(Slope->GetStaticMesh()->GetFName()))
            C->MaxSimulationTimeStep=1.f/96.f;
        else if(Z>.60 && Z<.969 && River::IsPantile(Slope) && Slope->GetStaticMesh()->GetFName()!=TEXT("SM_SlopeContact"))
        {
            const double Grade=Ground.ImpactNormal.Size2D()/Z;
            const double Radius=GetCapsuleComponent()->GetScaledCapsuleRadius();
            C->MaxStepHeight+=float(FMath::Clamp(Radius*(Grade-.25),0.,16.));
        }
    }
    const bool OnStreet=Mode==ERunnerMove::Free && C->IsMovingOnGround() && FMath::Abs(Here.Z-92.15)<5.2;
    const float Clay=OnStreet?River::Soil(Here):0.f;
    const float Sink=Clay*(.78f+.22f*River::Saturation(Here));
    // Resistance grows towards the wet verge. Gait phase follows travelled
    // distance, so the slowed runner still plants the boot at contact.
    C->MaxWalkSpeed*=1.f-(bSlow?.066f:(bStride?.142f:.103f))*Sink;
    C->MaxAcceleration=2300.f-638.f*Sink;
    C->BrakingDecelerationWalking=1900.f+257.f*Sink;
    C->GroundFriction=7.f-1.02f*Sink;
    if(bWanderer)
        if(auto* Stride=Cast<URiverMotion>(GetMesh()->GetAnimInstance()))
            C->MaxWalkSpeed=Stride->StairPace(Dt,C->MaxWalkSpeed);
    PrintCheck(Dt);
    FramingStep(Dt);
    LeanWeight=FMath::FInterpTo(LeanWeight,bLeaning && !bFraming && !bTitle && !bHelp && !bMap && Mode==ERunnerMove::Free?1.f:0.f,Dt,10.f);
    float Arm=bStride && GetVelocity().Size2D()>345?376:(bSlow?246:303);
    float Field=bStride && GetVelocity().Size2D()>400?79:(bSlow?66:72);
    const bool bGroundView=bWanderer && Mode==ERunnerMove::Free;
    if(bGroundView)
    {
        const float Fast=FMath::SmoothStep(335.f,563.f,float(GetVelocity().Size2D()));
        Arm=FMath::Lerp(bSlow?348.f:359.f,392.f,Fast);
        Field=FMath::Lerp(bSlow?69.f:72.f,78.f,Fast);
    }
    if(bGroundView)
    {
        // Pull in before the outer posts, so orbiting to face the
        // cook cannot place the lens inside a deep wooden reveal.
        if(Here.X>6470. && Here.X<9430. && Here.Z<360.)
        {
            constexpr double Doors[][2]={{7125.,-1150.},{7125.,1150.},{8800.,1260.}};
            for(const auto& Door:Doors)
            {
                const double Wall=FMath::Abs(Here.X-Door[0]),Depth=FMath::Abs(Here.Y-Door[1]);
                const float Room=float((1.-FMath::SmoothStep(368.,551.,Wall))*
                    (1.-FMath::SmoothStep(310.,708.,Depth))*(1.-FMath::SmoothStep(191.,338.,Here.Z)));
                Arm=FMath::Lerp(Arm,209.f,Room);
                Field=FMath::Lerp(Field,79.f,Room);
            }
        }
        const int32 Tower=River::CourtAt(GetActorLocation());
        if(Tower!=INDEX_NONE)
        {
            const FVector Inside=River::Courts[Tower].Local(GetActorLocation());
            const double Room=(1.-FMath::SmoothStep(528.,804.,Inside.Size2D()))*
                (1.-FMath::SmoothStep(River::GalleryZ+3.,River::GalleryZ+91.,Inside.Z));
            Arm=FMath::Lerp(Arm,239.f,float(Room));
            Field=FMath::Lerp(Field,78.f,float(Room));
        }
    }
    if(Mode==ERunnerMove::Swim){Arm=267;Field=bStride?76:69;}
    if(Mode==ERunnerMove::Wall){Arm=334;Field=74;}
    if(Steel.IsValid()){Arm+=13.f*Steel->Lens-8.f*Steel->Kick;Field+=1.85f*Steel->Lens-1.2f*Steel->Kick;}
    // Framing a face at a stall calls for a much tighter lens than
    // looking over the crest of a roof. Keep the sightline over the
    // stack at the normal -12 degree trailing camera pitch.
    Boom->TargetArmLength=FMath::FInterpTo(Boom->TargetArmLength,FMath::Lerp(Arm,bAtCover?231.f:172.f,LeanWeight),Dt,7);
    // Rebase the boom as the capsule changes height. Only the physical
    // bend is eased, so a peek has no one-frame jump in either direction.
    const double Bias=90.-GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight();
    const float Look=Mode==ERunnerMove::Swim?46.f:(Mode==ERunnerMove::Wall || Mode==ERunnerMove::Crest)?13.f:
        FMath::Lerp(bGroundView?36.f:65.f,bAtCover?130.f:63.f,LeanWeight);
    BoomHeight=FMath::FInterpTo(BoomHeight,Look,Dt,8.5f);
    Boom->TargetOffset.Z=BoomHeight+Bias-44.*CoverDepth();
    // Move the whole sweep above the nearby lion-dance ranks. Raising only
    // the socket leaves the short end of the sweep inside the tallest steps.
    // Envelopes bound the high treads in Tools/forks.py (PILES, metres there).
    PileLift=0.;
    if(bGroundView && !bAtCover && !bFraming && Here.X>9510. && Here.X<11700. &&
       Here.Y>13460. && Here.Y<15640. && Here.Z<326. && Here.Z>0.)
    {
        struct FRank { double X,Y,HalfX,HalfY,Top; };
        constexpr FRank Ranks[]={{10484.,14616.,322.,71.,236.},
                                 {10210.,13926.,141.,51.,203.},
                                 {11149.,15160.,121.,65.,172.}};
        for(const FRank& Rank:Ranks)
        {
            const double DX=FMath::Max(0.,FMath::Abs(Here.X-Rank.X)-Rank.HalfX);
            const double DY=FMath::Max(0.,FMath::Abs(Here.Y-Rank.Y)-Rank.HalfY);
            const double Near=1.-FMath::SmoothStep(99.,398.,FMath::Sqrt(DX*DX+DY*DY));
            PileLift=FMath::Max(PileLift,Near*(Rank.Top+23.-128.));
        }
        const double Incline=FMath::Abs(Boom->GetTargetRotation().GetNormalized().Pitch);
        PileLift*=(1.-FMath::SmoothStep(103.,326.,Here.Z))*(1.-FMath::SmoothStep(26.,68.,Incline));
        Boom->TargetOffset.Z+=PileLift;
    }
    Boom->SocketOffset.Y=FMath::FInterpTo(Boom->SocketOffset.Y,42.+(bAtCover?22.:5.7)*LeanWeight,Dt,13.);
    // At each lantern stair the quay rises 171 cm behind the visitor.
    // Lift the trailing eye before the edge shortens the spring arm.
    // Keep the pivot and collision sweep; the player can still turn away.
    Boom->SocketOffset.Z=0.;
    if(RiverLights && bWanderer && !bFraming && !bAtCover &&
       (Mode==ERunnerMove::Free || Mode==ERunnerMove::Offer))
    {
        for(const FWharfLamp& Lamp:RiverLights->Landings)
        {
            const FVector Gap=Here-Lamp.Foot;
            if(FMath::Abs(Gap.Y)>149. || FMath::Abs(Gap.X)>489. || Gap.Z>355. || Gap.Z<22.)continue;
            const double Forward=Gap|Lamp.Toward;
            const FRotator Seeing=Boom->GetTargetRotation().GetNormalized();
            const double Facing=Seeing.Vector().GetSafeNormal2D()|Lamp.Toward;
            const double Ramp=FMath::SmoothStep(-479.,-141.,Forward)*(1.-FMath::SmoothStep(51.,138.,Forward));
            const double Across=1.-FMath::SmoothStep(61.,145.,FMath::Abs(Gap.Y));
            const double Level=FMath::SmoothStep(24.,76.,Gap.Z)*(1.-FMath::SmoothStep(251.,351.,Gap.Z));
            const double Tilt=FMath::SmoothStep(-42.,-17.,Seeing.Pitch)*(1.-FMath::SmoothStep(7.,24.,Seeing.Pitch));
            Boom->SocketOffset.Z=103.*Ramp*Across*Level*Tilt*FMath::SmoothStep(.46,.893,Facing);
            break;
        }
    }
    Lens->FieldOfView=FMath::FInterpTo(Lens->FieldOfView,FMath::Lerp(Field,bAtCover?65.f:58.f,LeanWeight),Dt,6);
    if(Mode!=ERunnerMove::Free && !UsingHands())
    {
        // Give the arm time to fold behind the shoulder. Use the same
        // action clock for the prop, the receiver's hands and the camera.
        float Pace=1.f;
        if(bHeron && Mode==ERunnerMove::Retrieve)
        {
            const float Sec=MoveTime-.487f;
            Pace-=.29f*FMath::SmoothStep(3.06f,3.24f,Sec)*(1.f-FMath::SmoothStep(4.079f,4.26f,Sec));
            Pace-=.49f*FMath::SmoothStep(4.258f,4.418f,Sec)*(1.f-FMath::SmoothStep(4.54f,4.645f,Sec));
        }
        else if(bHeron && Mode==ERunnerMove::ReturnKite)
        {
            const float Sec=MoveTime-.684f;
            Pace-=.44f*FMath::SmoothStep(-.025f,.077f,Sec)*(1.f-FMath::SmoothStep(.241f,.362f,Sec));
            Pace-=.29f*FMath::SmoothStep(.611f,.799f,Sec)*(1.f-FMath::SmoothStep(1.033f,1.19f,Sec));
        }
        MoveTime+=Dt*Pace;
        const float T=FMath::Clamp(MoveTime/MoveDuration,0.f,1.f);
        if(Mode==ERunnerMove::Courtyard && Eaves)Eaves->ActStep(Dt);
        if(Mode==ERunnerMove::Votive && Votive)Votive->Play(Dt);
        if(Mode==ERunnerMove::Offer && RiverLights)RiverLights->Animate(*this);
        if(Mode==ERunnerMove::Recover)StrawStep();
        if(Mode==ERunnerMove::Market && Fair)Fair->Advance(*this,Dt);
        if(Mode==ERunnerMove::Tea)TeaTick();
        if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court)Crowd->Court->Travel(*this,Dt);
        if(Mode==ERunnerMove::Sluice && Mill)Mill->Pull(*this);
        if(Lookout && Lookout->InUse(*this))Lookout->Step(*this);
        if(Mode==ERunnerMove::Vista)
        {
            // Turn with the shoulder camera before opening up the view.
            const double Pan=FMath::SmoothStep(0.,double(GateTurn(InitialAim)),GateClock(MoveTime,VistaExit));
            const double Turn=FMath::UnwindDegrees(180.-InitialAim.Yaw);
            SetActorRotation(FRotator(0.,FMath::FixedTurn(GetActorRotation().Yaw,180.,174.*Dt),0.));
            if(Controller)Controller->SetControlRotation(FRotator(FMath::Lerp(InitialAim.Pitch,-16.,Pan),
                InitialAim.Yaw+Turn*Pan,0.).GetNormalized());
        }
        if(Mode==ERunnerMove::Climb || Mode==ERunnerMove::Vault || Mode==ERunnerMove::Dive)
        {
            FVector Next=FMath::Lerp(Origin,Destination,T);
            if(Mode==ERunnerMove::Dive)
            {
                Next.Z=Origin.Z+(Destination.Z-Origin.Z)*T*T+4*135*T*(1-T);
            }
            else
            {
                // When pushing out of a deep crouch, extend the legs first.
                // Keep the capsule downhill until it has cleared the edge.
                const float Load=Mode==ERunnerMove::Climb?ClimbFromLow:0.f;
                const float Horiz=FMath::SmoothStep(.31f+.172f*Load,.94f,T);
                Next=FMath::Lerp(Origin,Destination,Horiz);
                const float Peak=Origin.Z+MoveLift;
                Next.Z=FMath::Lerp(Origin.Z,Peak,FMath::SmoothStep(.085f*Load,.34f+.191f*Load,T))
                       +(Destination.Z-Peak)*FMath::SmoothStep(.91f-.119f*Load,1.f,T);
            }
            FHitResult Hit;
            SetActorLocation(Next,true,&Hit);
            if(Hit.bBlockingHit && (GetActorLocation()-Next).Size()>3){EndMove(true);}
        }
        if(T>=1 && Mode!=ERunnerMove::Free) EndMove();
    }
    // Resolve all ball contacts before sampling the courier's leg tracks.
    if(Crowd && Crowd->Court)
    {
        const auto* PC=Cast<APlayerController>(Controller);
        const FVector Eye=PC && PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraLocation():Here;
        Crowd->Court->Step(*this,Eye,Dt);
    }
    // Both hands solve against the moving bamboo loops in this frame.
    KiteMotion(Dt);
    UpdatePose(Dt);
    MoveTies(Dt);
    if(Sound)Sound->Mix(Dt);
}
void ARiverRunner::ClearRail(float Dt,FMinimalViewInfo& Out)
{
    if(!Boom || bFraming || (Mode!=ERunnerMove::Climb && Mode!=ERunnerMove::Vault && Mode!=ERunnerMove::Free))
    {
        RailYaw=0.f;
        return;
    }
    const bool bRising=Mode!=ERunnerMove::Free;
    if(!bRising && FMath::Abs(RailYaw)<.07f){RailYaw=0.f;return;}
    const FVector Pivot=GetActorLocation()+Boom->TargetOffset;
    const FVector Wanted=Boom->GetUnfixedCameraPosition()-Pivot;
    if(Wanted.Size2D()<130. || Wanted.SizeSquared()>FMath::Square(510.))return;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(RiverRail),false,this);
    const FCollisionShape Shape=FCollisionShape::MakeSphere(Boom->ProbeSize);
    auto Clear=[&](const FVector& Point,float Yaw,double Distance)
    {
        const FVector Ray=Wanted.RotateAngleAxis(Yaw,FVector::UpVector).GetClampedToMaxSize(Distance);
        return !GetWorld()->SweepTestByChannel(Point,Point+Ray,FQuat::Identity,ECC_Camera,Shape,Query);
    };
    // Use the mantle endpoint before the camera strikes a rail. Probe only
    // towards the direction of the step. Never feed this back to player input.
    const FVector Forward=Destination-Origin;
    const float Course=FRotator::NormalizeAxis(Forward.Rotation().Yaw-Out.Rotation.Yaw);
    const float Side=Course<0.f?-1.f:1.f;
    float Turn=0;
    if(bRising && FMath::Abs(Course)>16.f)
    {
        const FVector Next=FMath::Lerp(Pivot,Destination+Boom->TargetOffset,.949);
        if(!Clear(Next,0,184.) || !Clear(Pivot,0,146.))
        {
            for(int i=1;i<=9;++i)
            {
                const float Deg=Side*i*7.f;
                if(FMath::Abs(Deg)>FMath::Abs(Course)+6.f)break;
                if(Clear(Next,Deg,260.) && Clear(Pivot,Deg,211.))
                {
                    // Leave a further shoulder's width for narrow cloth and posts.
                    const float Margin=Side*FMath::Min(18.f,FMath::Max(0.f,FMath::Abs(Course)-FMath::Abs(Deg)));
                    Turn=Clear(Next,Deg+Margin,270.) && Clear(Pivot,Deg+Margin,239.)?Deg+Margin:Deg;
                    break;
                }
            }
        }
    }
    // Blend the orbit back into a manual pan, subtracting the part of
    // the pan already made by assistance. Avoid looking past the next ledge.
    const float Delta=FRotator::NormalizeAxis(Out.Rotation.Yaw-PrevRailAim);
    PrevRailAim=Out.Rotation.Yaw;
    const float Manual=(RailYaw*Delta>0.f && !bRising)?FMath::Abs(Delta)*.614f:0.f;
    const float Step=Turn==0.f?Dt*91.f+Manual:Dt*166.f;
    const float NextYaw=RailYaw+FMath::Clamp(Turn-RailYaw,-Step,Step);
    // Do not release on the landing frame while the control axis still
    // points across the rail. The unassisted shoulder can take over once clear.
    if(Turn!=0.f || (Clear(Pivot,NextYaw,222.) && Clear(Pivot,0,185.)) || !Clear(Pivot,RailYaw,189.))RailYaw=NextYaw;
    if(FMath::Abs(RailYaw)<.07f)return;
    FVector Ray=Wanted.RotateAngleAxis(RailYaw,FVector::UpVector);
    FHitResult Hit;
    if(GetWorld()->SweepSingleByChannel(Hit,Pivot,Pivot+Ray,FQuat::Identity,ECC_Camera,Shape,Query))
    {
        if(Hit.bStartPenetrating || Hit.Distance<118.)return;
        Ray=Hit.Location-Pivot;
    }
    Out.Location=Pivot+Ray;
    Out.Rotation.Yaw+=RailYaw;
}

void ARiverRunner::CalcCamera(float Dt,FMinimalViewInfo& Out)
{
    Super::CalcCamera(Dt,Out);
    // Looking up from the lookout can put the desired shoulder camera
    // below the deck. When the collision probe clears the edge of the last
    // plank it can release over a metre of travel in one frame. Shape the
    // *unobstructed* orbit first. The actual collision arm may still be
    // shorter. Use the same limit before, during and after the turn.
    if(Boom && !bFraming && (Mode==ERunnerMove::Vista || Mode==ERunnerMove::Free))
    {
        const FVector Here=GetActorLocation();
        if(FMath::Abs(Here.Y)<435. && FMath::Abs(Here.X-4980.)<503. && FMath::Abs(Here.Z-1152.)<205.)
        {
            const FVector Pivot=Here+Boom->TargetOffset;
            const FVector Arm=Boom->GetUnfixedCameraPosition()-Pivot;
            if(Arm.Z<0.)
            {
                const double Zone=(1.-FMath::SmoothStep(175.,435.,FMath::Abs(Here.Y)))*
                    (1.-FMath::SmoothStep(226.,503.,FMath::Abs(Here.X-4980.)))*
                    (1.-FMath::SmoothStep(74.,205.,FMath::Abs(Here.Z-1152.)));
                // The top boards sit at 1060 cm. Approach, but never dip
                // below, 1094 cm. Flat and downward views retain full reach.
                const double Drop=FMath::Max(Pivot.Z-1094.,44.);
                const double Scale=1./FMath::Sqrt(1.+FMath::Square(Arm.Z/Drop));
                const double Reach=Arm.Size()*FMath::Lerp(1.,Scale,Zone);
                Out.Location=Pivot+(Out.Location-Pivot).GetClampedToMaxSize(Reach);
            }
        }
    }
    if(PileLift>0. && Boom && Mode==ERunnerMove::Free && !bFraming)
    {
        // Keep the sightline through the normal shoulder even on the
        // highest row. Only change the final view, never controller input.
        const FVector Look=Out.Rotation.Vector()*Boom->TargetArmLength-FVector(0.,0.,PileLift);
        Out.Rotation.Pitch=Look.Rotation().Pitch;
    }
    if(Boom && Boom->SocketOffset.Z>0. && !bFraming &&
       (Mode==ERunnerMove::Free || Mode==ERunnerMove::Offer))
    {
        // Re-aim through the old centre in boom space. This changes only
        // the viewing direction, not the heading used for movement.
        Out.Rotation.Pitch-=FMath::RadiansToDegrees(FMath::Atan2(Boom->SocketOffset.Z,double(FMath::Max(1.f,Boom->TargetArmLength))));
        Out.Rotation.Normalize();
    }
    ClearRail(Dt,Out);
    if(!bFraming && Mode==ERunnerMove::Free)Skylight.Guide(*this,Dt,Out);
    else Skylight.Leave();
    if(bWanderer && Eaves && !bFraming && !bAtCover && !bTitle && !Skylight.Following() &&
       (Mode==ERunnerMove::Courtyard || (Mode==ERunnerMove::Free && FMath::Abs(RailYaw)<.07f &&
        GetCharacterMovement()->IsMovingOnGround())))
        Eaves->FrameApproach(Out,Dt);
    if(FParse::Param(FCommandLine::Get(),TEXT("ShoulderTrace")) && Boom && !bFraming &&
       (Mode==ERunnerMove::Free || Mode==ERunnerMove::Climb || Mode==ERunnerMove::Vault))
    {
        const FVector Target=GetActorLocation()+Boom->TargetOffset;
        const FVector Attempt=Boom->GetUnfixedCameraPosition();
        const double Dist=FVector::Distance(Out.Location,Target);
        if(Dist<196.)
        {
            FHitResult Hit;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(ShoulderTrace),false,this);
            GetWorld()->SweepSingleByChannel(Hit,Target,Attempt,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(Boom->ProbeSize),Query);
            UE_LOG(LogTemp,Display,TEXT("BIAN arm %d %d %.1f From=%s Pivot=%s Wanted=%s Normal=%s Actor=%s"),
                int32(GFrameCounter),int32(Mode),Dist,*Out.Location.ToCompactString(),*Target.ToCompactString(),*Attempt.ToCompactString(),
                *Hit.Normal.ToCompactString(),*GetNameSafe(Hit.GetActor()));
        }
    }
    if(bFraming)
    {
        Out.Location=FramePoint;
        Out.Rotation=FrameAngle;
        Out.FOV=FrameFOV;
        if(!FMath::IsNearlyZero(FrameBias))
        {
            Out.PostProcessBlendWeight=1.f;
            Out.PostProcessSettings.bOverride_AutoExposureBias=true;
            Out.PostProcessSettings.AutoExposureBias=BaseExposure+FrameBias;
        }
        return;
    }
    if(Traverse && UsingHands())Traverse->View(Out,Dt);
    else if(Mode==ERunnerMove::Retrieve || Mode==ERunnerMove::ReturnKite)KiteView(Out);
    else if(Mode==ERunnerMove::Courtyard && Eaves)Eaves->Lens(Out);
    else if(Mode==ERunnerMove::Votive && Votive)Votive->Lens(Out);
    else if(Mode==ERunnerMove::Watch)ShowView(Out);
    else if(Mode==ERunnerMove::Halcyon){if(auto* H=FRiverHalcyon::Find(*this))H->View(*this,Out);}
    else if(Mode==ERunnerMove::Grain){if(auto* G=FRiverGrain::Find(*this))G->View(*this,Out);}
    else if(Mode==ERunnerMove::Lantern && Mountain)Mountain->Camera(*this,Out);
    else if(Mode==ERunnerMove::Cuju && Crowd && Crowd->Court)Crowd->Court->Camera(*this,Out);
    else if(Mode==ERunnerMove::Free && Crowd)
    {
        if(!Skylight.Following() && bWanderer)Crowd->ClearAwning(*this,Dt,Out);
        if(!Skylight.Following() && Fair && Fair->Supper && !Fair->Supper->Active())
            Fair->Supper->Frame(*this,Out);
        Crowd->ListenFrame(*this,Out);
        if(Traverse && GetCharacterMovement()->IsFalling() && GetVelocity().Z<=0. &&
           GetActorLocation().Z<URiverTraverse::Surface+352. && URiverTraverse::InWater(GetActorLocation()))
            Traverse->View(Out,Dt);
    }
    else if(Mode==ERunnerMove::Offer && RiverLights)RiverLights->Frame(*this,Out);
    else if(Mode==ERunnerMove::Market && Fair)Fair->Frame(*this,Out);
    else if(Mode==ERunnerMove::Tea)TeaFrame(Out);
    else if(Mode==ERunnerMove::Sluice && Mill)Mill->Camera(*this,Out);
    else if(Lookout && Lookout->InUse(*this))Lookout->Camera(*this,Out);
    else if(Mode==ERunnerMove::Passage && Passage)Passage->Frame(*this,Out);
    else if(Mode==ERunnerMove::Vista)
    {
        // First pass under the eaves, clear the beam, then rise above
        // the water. Lower the lens before returning under the tiled lip.
        FGateLens Path(GateClock(MoveTime,VistaExit)-GateTurn(InitialAim));
        if(VistaExit>=0.f)Path.Return(double(MoveTime-VistaExit)-GateBrake);
        Path.Apply(GetActorLocation(),Out);
    }
    else if(Mode==ERunnerMove::Dive || Mode==ERunnerMove::Recover)StrawCamera(Out);
    if(Mode==ERunnerMove::Free || (Mode==ERunnerMove::Courtyard && Eaves && Eaves->Current()==ERiverVisit::Overlook))
        River::Balcony::BetweenLamps(GetActorLocation(),Out.Location);
#if !UE_BUILD_SHIPPING
    static const bool TraceWharf=FParse::Param(FCommandLine::Get(),TEXT("WharfTrace"));
    if(TraceWharf && bWanderer && Boom && (Mode==ERunnerMove::Free || Mode==ERunnerMove::Offer))
    {
        const FVector Here=GetActorLocation();
        const FVector Eye=Out.Location;
        const double Arm=FVector::Dist(Here+Boom->TargetOffset,Eye);
        const int32 State=Mode==ERunnerMove::Free?0:((RiverLights && RiverLights->Watching())?2:1);
        UE_LOG(LogTemp,Display,TEXT("BIAN wharf %llu %d %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.3f %.3f"),
            static_cast<unsigned long long>(GFrameCounter),State,Boom->SocketOffset.Z,Arm,
            Here.X,Here.Y,Here.Z,Eye.X,Eye.Y,Eye.Z,Out.Rotation.Yaw,Out.Rotation.Pitch);
    }
#endif
}
void ARiverRunner::UpdatePose(float Dt)
{
    URiverMotion* M=Cast<URiverMotion>(GetMesh()->GetAnimInstance());
    if(!M)return;
    AirTime=Mode==ERunnerMove::Free && GetCharacterMovement()->IsFalling()?AirTime+Dt:0.f;
    const float Speed=GetVelocity().Size2D();
    const float T=MoveTime/FMath::Max(.01f,MoveDuration);
    const FVector Current=GetActorLocation();
    const float Displacement=FVector::Dist2D(Current,LastGroundSample);
    const float Distance=bGroundSample && Displacement<=Dt*900.f+4.f?Displacement:Speed*Dt;
    bGroundSample=(Mode==ERunnerMove::Free && GetCharacterMovement()->IsMovingOnGround());
    LastGroundSample=Current;
    M->Hands[0].Weight=M->Hands[1].Weight=0.f;
    if(Veil && Mode!=ERunnerMove::Free && Veil->bOut)Veil->Sheathe();
    // A second flick can arrive while the wrist is relaxing. Preserve
    // the extension until the new catch has taken the load.
    if(Veil && Veil->bOut)M->WristGuard=FMath::Max(M->WristGuard,Veil->Clearance());
    else M->WristGuard=Veil?Veil->Clearance():0.f;
    if(Mode!=ERunnerMove::Market)M->Look(Current,0.f,Dt);
    const bool Armed=Steel.IsValid() && Steel->Pose(*M,Dt);
    if(!Armed)switch(Mode)
    {
        case ERunnerMove::Swim:
        case ERunnerMove::Wall:
        case ERunnerMove::Crest:
            if(Traverse)Traverse->Pose(*M,Dt);
            break;
        case ERunnerMove::Climb:
        case ERunnerMove::Vault: M->Pose("Climb",Dt,1,.11f+.129f*ClimbFromLow,T);break;
        case ERunnerMove::Passage:
            if(Passage)
            {
                Passage->Pose(M,Dt);
                if(Sound && M->bStrideContact)Sound->Footfall(Current,153.f,false);
            }
            break;
        case ERunnerMove::Cuju:
            if(Crowd && Crowd->Court)Crowd->Court->Player(*this,M,Dt);
            break;
        case ERunnerMove::Market:
            if(Fair)Fair->Pose(*this,*M,Dt);
            break;
        case ERunnerMove::Tea: TeaPose(M,Dt);break;
        case ERunnerMove::Sluice:
            if(Mill)Mill->Pose(*this,M,Dt);
            break;
        case ERunnerMove::Retrieve:
        case ERunnerMove::ReturnKite:
            KitePose(M,Dt);
            break;
        case ERunnerMove::Offer:
            if(MoveTime<.47f) M->Pose("Walk",Dt,.63f,.16f);
            else if(MoveTime>=5.97f || (RiverLights && RiverLights->bRepeat)) M->Pose("Rest",Dt,1,.24f);
            else
            {
                // At the second landing the incoming stride can be sixty cm
                // away from the supporting footprint. Set it down before the
                // palms take the lantern at .766 s, without snapping the hip.
                M->Pose("Release",Dt,1,.287f,FMath::Clamp((MoveTime-.47f)/5.5f,0.f,.999f));
                if(RiverLights && RiverLights->Landings.IsValidIndex(RiverLights->Active))
                {
                    const auto& L=RiverLights->Landings[RiverLights->Active];
                    const double Age=MoveTime;
                    const auto& Body=GetMesh()->GetComponentTransform();
                    const double Release=FMath::SmoothStep(2.145,2.52,Age);
                    const double Rise=FMath::SmoothStep(1.557,2.16,Age);
                    const float Grasp=FMath::SmoothStep(.766f,1.159f,MoveTime)*(1.f-FMath::SmoothStep(2.38f,3.174f,MoveTime));
                    const FVector Centre=Body.InverseTransformPosition(L.Position(0.));
                    for(int I=0;I<2;I++)
                    {
                        // Carry only until the wick clears the tray. The hands
                        // part at release and the lantern drifts on independently.
                        const double D=I?-1.:1.;
                        FVector Target=FVector(D*(20.2+6.3*Release),FMath::Min(Centre.Y,70.3)-6.7-13.2*Release,
                                                FMath::Max(18.35,Centre.Z)+18.3+1.91*Release);
                        M->Hands[I].Cradle(I,Target,FRiverContact::BowlPad(I),Grasp,-.94+.545*Rise,.067,.303);
                    }
                }
            }
            break;
        case ERunnerMove::Courtyard:
            if(Eaves)Eaves->Hands(*M,Dt);
            break;
        case ERunnerMove::Votive:
            if(Votive)Votive->Hands(*M,Dt);
            break;
        case ERunnerMove::Roller:
        {
            M->Pose("Roller",Dt,1,.12f,T);
            if(Lookout)
            {
                const float Contact=FMath::Min((MoveTime-.621f)/.192f,(5.432f-MoveTime)/.237f);
                const auto& World=GetMesh()->GetComponentTransform();
                for(int i=0;i<2;++i)
                {
                    const FVector Pad=i?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
                    M->Hands[i].Grip(World.InverseTransformPosition(Lookout->Handle(i)),Pad,FMath::Clamp(Contact,0.f,1.f));
                }
            }
            break;
        }
        case ERunnerMove::Halcyon:
        case ERunnerMove::Grain:
        case ERunnerMove::Lantern:
        case ERunnerMove::Watchtower:
        case ERunnerMove::Vista: M->Pose("Gaze",Dt,.8f,.36f);break;
        case ERunnerMove::Dive:
        case ERunnerMove::Recover: StrawPose(*M,Dt);break;
        default:
            if(M->bTraveller && (AirTime>.081f || (AirTime>0 && FMath::Abs(GetVelocity().Z)>125)))
            {
                const float Vz=GetVelocity().Z;
                const float Takeoff=FMath::Max(40.f,GetCharacterMovement()->JumpZVelocity);
                const bool bHeld=M->State=="Sail" || M->State=="Soar" || M->State=="Bound" || M->State=="Float";
                // Select the trailing foot once on takeoff. Passing the apex or
                // steering in air must not swap which knee leads.
                FName Next=M->State;
                if(!bHeld)
                {
                    const bool bLiftLeft=M->NormalizedStep>.249f && M->NormalizedStep<.742f;
                    Next=Vz<0?FName("Float"):Speed<139?FName("Bound"):bLiftLeft?FName("Soar"):FName("Sail");
                }
                const bool bDropped=Next=="Float";
                float Phase=FMath::Clamp(bDropped?AirTime/.521f:.5f*(1.f-Vz/Takeoff),0.f,.999f);
                if(Vz<0)
                {
                    // Downward travel can be much longer than a symmetric
                    // jump. Hold the airborne shape until a real landing.
                    FHitResult Floor;
                    const FVector Feet=Current-FVector(0,0,90.);
                    FCollisionQueryParams Trace(SCENE_QUERY_STAT(RiverLand),false,this);
                    const bool bFound=GetWorld()->LineTraceSingleByChannel(Floor,Feet+FVector(0,0,12.),Feet-FVector(0,0,315.),ECC_Pawn,Trace);
                    const float Gap=bFound?FMath::Max(0.f,float(Feet.Z-Floor.ImpactPoint.Z)):320.f;
                    const float Lower=1.f-FMath::SmoothStep(.01f,.228f,Gap/FMath::Max(-Vz,255.f));
                    const float Hold=bDropped?.451f:.736f;
                    Phase=FMath::Lerp(FMath::Min(Phase,Hold),.999f,Lower*FMath::SmoothStep(.015f,.132f,AirTime));
                }
                M->Pose(Next,Dt,0,.174f+.091f*CoverDepth(),Phase);
            }
            else if(AirTime>.109f || (AirTime>0 && FMath::Abs(GetVelocity().Z)>133)) M->Pose("Sail",Dt,.88f,.14f);
            else if(LandingTime>0 && Speed<190) M->Pose("Land",Dt,1,.106f,.70f*(1-LandingTime/.22f));
            else if(M->bFlow && Speed>13.f) M->Travel(Dt,Distance,Speed);
            else if(Speed>440) M->Pose("Run",Dt,FMath::Clamp(Speed/525.f,.86f,1.29f));
            else if(Speed>216) M->Pose("Jog",Dt,FMath::Clamp(Speed/304.f,.82f,1.28f));
            else if(Speed>15) M->Pose("Walk",Dt,FMath::Clamp(Speed/138.f,.56f,1.40f));
            else M->Pose("Rest",Dt,1,.24f);
            break;
    }
    if(Veil)
    {
        if(Armed || Mode!=ERunnerMove::Free || !GetCharacterMovement()->IsMovingOnGround())Veil->Lower();
        else Veil->Gesture(*M);
    }
    if(bWanderer)
    {
        const float Sprint=M->bTravelling?FMath::SmoothStep(144.f,534.f,Speed):0.f;
        const bool bHold=Mode==ERunnerMove::Sluice || Mode==ERunnerMove::ReturnKite || Mode==ERunnerMove::Tea;
        const bool Thread=Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::String && Fair->Strings;
        const bool Baton=Mode==ERunnerMove::Market && Fair &&
            (Fair->Game==ELaneGame::Dance || Fair->Game==ELaneGame::Answer);
        const bool Pour=Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Bait && Fair->Pool;
        const float Pinch=Pour?Fair->Pool->Curl:0.f;
        const float Leaf=Pour?float(Fair->Pool->Fold):0.f;
        const bool Percussion=Mode==ERunnerMove::Courtyard && Eaves && (Eaves->Current()==ERiverVisit::Music ||
            Eaves->Current()==ERiverVisit::Fishery || Eaves->Current()==ERiverVisit::Irrigate);
        const bool Counter=Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Supper && Fair->Supper;
        const auto Station=Counter?Fair->Supper->Grip(*M):Mode==ERunnerMove::Courtyard && Eaves?
            Eaves->Spring.Grip(*M,Eaves->Act):FRiverSpring::Fingers();
        const float Clutch=Percussion?FMath::SmoothStep(.52f,.95f,M->Hands[0].Weight):Thread?float(Fair->Strings->Grasp(*this)):Baton?FMath::SmoothStep(.392f,.566f,FMath::Min(MoveTime-Fair->Opening,MoveDuration-MoveTime)):Station.Left;
        const auto* Printer=Mode==ERunnerMove::Market && Fair && Fair->Game==ELaneGame::Print ? Fair->Prints.Get() : nullptr;
        const float Work=Printer?FMath::SmoothStep(.0f,.48f,FMath::Min(MoveTime-Fair->Opening,MoveDuration-MoveTime)):.0f;
        float Corner=Printer?Work*Printer->Pinch:Mode==ERunnerMove::Votive && Votive?Votive->Grip:0.f;
        if(Mode==ERunnerMove::Courtyard && Eaves && Eaves->Current()==ERiverVisit::Parcel)
            if(const auto* Case=Eaves->Journal.Here(Eaves->Selected);Case && Case->bPaper)
                Corner=float(RiverFind::FHandling(*Case,*Eaves).Corners());
        const float Block=Printer?Work*Printer->Grip:0.f;
        const auto Ritual=Mode==ERunnerMove::Courtyard && Eaves?Eaves->Current():ERiverVisit::None;
        const bool Carry=Mode==ERunnerMove::Offer || Mode==ERunnerMove::Retrieve || Mode==ERunnerMove::ReturnKite ||
            Ritual==ERiverVisit::Prayer || Ritual==ERiverVisit::Incense || Ritual==ERiverVisit::Bowl ||
            Ritual==ERiverVisit::Lot || Ritual==ERiverVisit::Divination || Ritual==ERiverVisit::Bell;
        const float Tension=Carry || Baton || Pour || Printer?0.f:bHold?.445f:M->State=="Underbeam"?.313f:(.665f*Sprint);
        const float Relax=Pour || Baton || M->State=="TurnVane"?0.f:Mode==ERunnerMove::Free?.537f-.413f*Sprint:.184f;
        M->HandTension=FMath::FInterpTo(M->HandTension,Tension,Dt,9.2f);
        M->HandRest=FMath::FInterpTo(M->HandRest,Relax,Dt,10.6f);
        const float LeftRest=Printer?FMath::Lerp(M->HandRest,.237f,Work)*(1.f-Corner):Pour?.56f*Leaf:M->HandRest*(1.f-Clutch)*(1.f-Corner-Station.Thread);
        GetMesh()->SetMorphTarget("RelaxL",FMath::Lerp(LeftRest,.217f,M->WristGuard));
        const float Loose=Printer?.216f*(1.f-FMath::SmoothStep(1.f,34.f,float(Printer->Play))):0.f;
        const float HoldRight=(Counter || Ritual==ERiverVisit::Outing)?Station.Right:Clutch;
        const float Clasp=Traverse?FMath::Max(HoldRight,Traverse->Wish.Fingers()):HoldRight;
        const float OpenPalm=Traverse?1.f-Traverse->Wish.Reach():1.f;
        const float Hold=Steel.IsValid()?Steel->Clasp():0.f;
        if(bHeron)GetMesh()->SetMorphTarget("JianR",Hold);
        GetMesh()->SetMorphTarget("RelaxR",Printer?FMath::Lerp(M->HandRest,Loose,Work):Pour?.38f*(1.f-Pinch)*Leaf:M->HandRest*.975f*(1.f-Clasp)*OpenPalm*(1.f-Hold)*(1.f-Corner-Station.Arrow));
        GetMesh()->SetMorphTarget("BlockR",Block);
        GetMesh()->SetMorphTarget("CornerR",Corner+Station.Arrow);
        GetMesh()->SetMorphTarget("CornerL",Corner+Station.Thread);
        const float Cup=Mode==ERunnerMove::Offer?.453f:Ritual==ERiverVisit::Bell?.817f:
            Ritual==ERiverVisit::Prayer?.56f:Ritual==ERiverVisit::Incense?.52f:.31f;
        const float Contact=FMath::SmoothStep(1.31f,1.48f,MoveTime)*(1.f-FMath::SmoothStep(2.13f,2.37f,MoveTime));
        const float Curl=Mode==ERunnerMove::Offer?Cup*Contact:Cup;
        const float LeftCurl=Counter?.18f*M->Hands[0].Weight*(1.f-Station.Thread):Carry?Curl*M->Hands[0].Weight:Pour?0.f:M->HandTension*(1.f-Clutch);
        GetMesh()->SetMorphTarget("CloseL",FMath::Lerp(LeftCurl,.267f,M->WristGuard));
        GetMesh()->SetMorphTarget("CloseR",Counter?0.f:Carry?Curl*M->Hands[1].Weight:Pour?0.f:M->HandTension*1.04f*(1.f-Clasp)*OpenPalm*(1.f-Hold));
        GetMesh()->SetMorphTarget("MalletL",Clutch);
        GetMesh()->SetMorphTarget("MalletR",Clasp);
        GetMesh()->SetMorphTarget("PinchR",Pinch);
    }
}

void ARiverRunner::PostLivery()
{
    if(bHeron)
    {
        Veil=River::Movable<URiverVeil>(this,GetMesh());
        Veil->Cut();
        bRegisterShown=false;
        if(!FParse::Param(FCommandLine::Get(),TEXT("NoTrain")))
        {
            Robe=River::Movable<URiverRobe>(this,GetMesh());
            Robe->Fit();
            WearPost(!FParse::Param(FCommandLine::Get(),TEXT("ReedCoat")));
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN Night Heron coat %d"),!!Robe);
        return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("BareHead")))return;
    auto* Body=GetMesh();
    auto* Skin=Body->GetSkeletalMeshAsset();
    const FReferenceSkeleton& Rig=Skin->GetRefSkeleton();
    if(auto* M=River::Asset<UMaterialInterface>(TEXT("People/FerryRunner/M_PostCoat")))Body->SetMaterial(0,M);
    auto Dress=[&](const TCHAR* Name,FName Joint,const FVector& Origin,FRotator Turn=FRotator::ZeroRotator)
    {
        int32 I=Rig.FindBoneIndex(Joint);
        if(I==INDEX_NONE)return static_cast<UStaticMeshComponent*>(nullptr);
        auto* Mesh=River::Item(this,Body,Name,Joint);
        if(!Mesh)return Mesh;
        // Blender pieces face forward. Map to the imported mesh's reference pose first.
        // This retains both the joint's rest rotation and any scale on the root.
        FTransform Rest=FTransform::Identity;
        while(I!=INDEX_NONE)
        {
            Rest=Rest*Rig.GetRefBonePose()[I];
            I=Rig.GetParentIndex(I);
        }
        const FTransform Desired=FTransform(Turn,Origin)*FTransform(FRotator(0.,90.,0.));
        Mesh->SetRelativeTransform(Desired.GetRelativeTransform(Rest));
        if(Joint==TEXT("Head"))
        {
            ReedBrim=Mesh->GetRelativeTransform();
            const FTransform SmallHat(FRotator(bWanderer?2.6:4.2,0.,.76),FVector(-2.9,0.,bWanderer?171.2:167.8),FVector(.678,.678,.938));
            NightBrim=(SmallHat*FTransform(FRotator(0.,90.,0.))).GetRelativeTransform(Rest);
        }
        Mesh->SetLightingChannels(true,true,false);
        Mesh->SetBoundsScale(1.161f);
        RainGear.Add(Mesh);
        return Mesh;
    };
    Dress(TEXT("RainHat"),TEXT("Head"),FVector(-5.16,0,bWanderer?170.74:167.34),FRotator(6.67,0,.76));
    if(bWanderer)
    {
        int32 Mid=Rig.FindBoneIndex(TEXT("spine_03"));
        FTransform Spine=FTransform::Identity;
        while(Mid!=INDEX_NONE)
        {
            Spine=Spine*Rig.GetRefBonePose()[Mid];
            Mid=Rig.GetParentIndex(Mid);
        }
        const FTransform Sling(FRotator(84,2,8),FVector(-13.1,1.8,126.5),FVector(.623,.623,.718));
        TravelBrim=(Sling*FTransform(FRotator(0.,90.,0.))).GetRelativeTransform(Spine);
    }
    else
    {
        Dress(TEXT("ReedCape"),TEXT("spine_03"),FVector(-1.713,-.216,128.39));
        if(auto* Tie=Dress(TEXT("PostRibbon"),TEXT("spine_03"),FVector(-28.53,1.35,140.37)))
        {
            Tie->SetBoundsScale(2.5f);
            RibbonScale=Tie->GetRelativeScale3D();
            PostTie=Tie->CreateDynamicMaterialInstance(0);
        }
    }
    const TCHAR* Kit=bWanderer?TEXT("People/FerryRunner/Post/SK_Windward"):TEXT("People/FerryRunner/Post/SK_NightPost");
    if(auto* Outfit=River::Asset<USkeletalMesh>(Kit))
    {
        const int32 Index=Outfit->GetMaterials().IndexOfByPredicate([](const auto& Slot)
        {
            return Slot.MaterialSlotName==TEXT("Mat_Register");
        });
        if(Outfit->GetSkeleton()==Skin->GetSkeleton() && Index!=INDEX_NONE && RainGear.Num()==(bWanderer?1:3))
        {
            RegisterSlot=Index;
            Mantle=River::Movable<USkeletalMeshComponent>(this,Body);
            Mantle->SetSkeletalMeshAsset(Outfit);
            Mantle->SetLeaderPoseComponent(Body);
            Mantle->SetLightingChannels(true,true,false);
            Mantle->SetBoundsScale(1.27f);
            Mantle->SetCastShadow(true);
            if(bWanderer && !FParse::Param(FCommandLine::Get(),TEXT("NoTrain")))
            {
                Train=River::Movable<URiverTrain>(this,Body);
                Train->BeginSeams();
            }
            WearPost(!FParse::Param(FCommandLine::Get(),TEXT("ReedCoat")));
        }
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN post coat pieces=%d ties=%d travelling=%d register=%d"),RainGear.Num(),!!PostTie,!!Mantle,RegisterSlot);
}
void ARiverRunner::WearPost(bool bWear)
{
    if(bHeron)
    {
        bNightPost=bWear && !!Robe;
        if(Robe)Robe->SetVisibility(bNightPost);
        return;
    }
    if(RainGear.IsEmpty() || (!Mantle && !bWanderer))return;
    bNightPost=bWear;
    if(Mantle)Mantle->SetVisibility(bWear);
    if(!bSling)RainGear[0]->SetRelativeTransform(bWear?NightBrim:ReedBrim);
    for(int32 J=1;J<RainGear.Num();++J)RainGear[J]->SetVisibility(!bWear);
}
void ARiverRunner::ChangeCoat()
{
    if(bMap){Scroll.Prints(*this);return;}
    if(bTitle || bHelp || bMap || bQuitConfirm || bWaitingForPrint || Mode!=ERunnerMove::Free)return;
    if(Eaves && Eaves->Journal.bReady)Eaves->Journal.Wear(*Eaves,bNightPost?TEXT("Reed"):TEXT("Heron"));
    else WearPost(!bNightPost);
}

void ARiverRunner::MoveTies(float Dt)
{
    const bool bTied=Swallow==ESwallow::Carried && (Mode!=ERunnerMove::ReturnKite || ExchangeTime()<.7f);
    const bool Print=Mode==ERunnerMove::Market && Fair && (Fair->Game==ELaneGame::Print || Fair->Game==ELaneGame::String);
    if(bWanderer && !RainGear.IsEmpty())
    {
        auto* Hat=RainGear[0].Get();
        // A parapet is only one step wide. Keep the hat on its sling
        // through chained pulls, vaults and drops until the player has
        // actually found footing again.
        if(UsingHands() && !bTied)ShoulderTime=.372f;
        else if(Mode!=ERunnerMove::Free || bTied)ShoulderTime=0.f;
        else if(GetCharacterMovement()->IsMovingOnGround())ShoulderTime=FMath::Max(0.f,ShoulderTime-Dt);
        const bool Back=Print || ShoulderTime>0.f;
        if(Back!=bSling)
        {
            bSling=Back;BrimShift=0;
            Hat->AttachToComponent(GetMesh(),FAttachmentTransformRules::KeepWorldTransform,Back?TEXT("spine_03"):TEXT("Head"));
            BrimPrior=Hat->GetRelativeTransform();
        }
        if(BrimShift<1.f)
        {
            BrimShift=FMath::Min(1.f,BrimShift+Dt*3.278f);
            const float E=FMath::SmoothStep(0.f,1.f,BrimShift);
            const FTransform Goal=Back?TravelBrim:(bNightPost?NightBrim:ReedBrim);
            FTransform Played;
            Played.Blend(BrimPrior,Goal,E);
            const FVector SwingOffset=GetMesh()->GetSocketTransform(Hat->GetAttachSocketName()).InverseTransformVector(
                GetActorForwardVector()*(-27.*FMath::Sin(PI*E))+FVector::UpVector*(10.8*FMath::Sin(PI*E)));
            Played.AddToTranslation(SwingOffset);
            Hat->SetRelativeTransform(Played);
        }
    }
    // The swallow has its own back socket. Stow the register for that trip.
    const bool bStow=bTied || (bWanderer && (Print || UsingHands() || bSling || BrimShift<1.f || Mode==ERunnerMove::Tea || Mode==ERunnerMove::Passage));
    if(Mantle && bRegisterShown==bStow)
    {
        bRegisterShown=!bStow;
        Mantle->ShowMaterialSection(RegisterSlot,RegisterSlot,bRegisterShown,0);
    }
    if(!PostTie || bNightPost)return;
    const float NextPin=FMath::FInterpConstantTo(PinWeight,bTied?1.f:0.f,Dt,2.5f);
    if(NextPin!=PinWeight)
    {
        PinWeight=NextPin;
        RainGear.Last()->SetRelativeScale3D(RibbonScale*FVector(1.-.62*PinWeight,1.,1.));
        PostTie->SetScalarParameterValue(TEXT("Pinned"),PinWeight);
    }
    FVector V=GetVelocity();
    if(Mode==ERunnerMove::Climb || Mode==ERunnerMove::Vault || Mode==ERunnerMove::Dive)
        V=(Destination-Origin)/FMath::Max(MoveDuration,.11f);
    const float Wind=FMath::Min(V.Size2D()/565.,1.);
    const FVector Flow=-V.GetSafeNormal2D()*(Wind*36.)+FVector(1.47,-1.39,Wind*17.);
    TieVelocity=FMath::VInterpTo(TieVelocity,Flow,Dt,4.74f);
    PostTie->SetVectorParameterValue(TEXT("Trail"),FLinearColor(TieVelocity.X,TieVelocity.Y,TieVelocity.Z,1.f));
}

void ARiverRunner::AdvanceTitle(float Dt)
{
    // Fade only after a short stable window. The guard bounds the delay if
    // unrelated assets in an editor session continue to stream or compile.
    if(bClear || bMap || bHelp || bQuitConfirm)bEnterEarly=true;
    ++TitleFrames;
    TitleTime+=FMath::Min(.1f,Dt);
    if(TitleFade==0)
    {
        PendingPipelines=FShaderPipelineCache::NumPrecompilesRemaining();
        RequiredPipelines=FMath::Max(RequiredPipelines,PendingPipelines);
        // Other districts may continue warming for some time, but opening
        // the title over a floating veil and weapons is never intentional.
        // Check for an actual render proxy, not merely a loaded skeleton.
        const bool bHeroPresent=!bHeron || (GetMesh() && GetMesh()->GetSceneProxy());
        bool bReady=bHeroPresent && PendingPipelines==0;
#if WITH_EDITOR
        bReady=bReady && FAssetCompilingManager::Get().GetNumRemainingAssets()==0;
#endif
        Settled=bReady ? Settled+FMath::Min(Dt,.1f) : 0.f;
        const float RealProgress=1.f-float(PendingPipelines)/float(FMath::Max(RequiredPipelines,1));
        if (RequiredPipelines>0 && TitleFrames>3)
            WarmProgress=FMath::Max(WarmProgress,bReady?1.f:FMath::Min(.987f,RealProgress));
        // On a cold D3D driver cache, allow compilation to finish on the animated title.
        // The player may enter early once the first scene has settled in memory.
        const float Minimum=bEnterEarly?.68f:3.42f;
        if((TitleTime<Minimum || TitleFrames<16 || Settled<.29f) && TitleTime<(bHeroPresent?20.f:60.f))return;
        UE_LOG(LogTemp,Display,TEXT("BIAN title unlock t=%.2f frame=%d stable=%d subject=%d early=%d"),
            TitleTime,TitleFrames,bReady,bHeroPresent,bEnterEarly);
    }
    TitleFade=FMath::Min(1.f,TitleFade+FMath::Min(Dt,.069f)/.824f);
    if(TitleFade>=1.f)bTitle=false;
}
