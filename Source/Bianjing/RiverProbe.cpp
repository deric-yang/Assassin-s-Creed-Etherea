#include "RiverProbe.h"
#include "RiverSteel.h"
#include "RiverTrain.h"
#include "RiverRobe.h"
#include "EngineUtils.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Audio.h"
#include "HAL/IConsoleManager.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "AudioMixerPlatformNonRealtime.h"
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "RiverCurrent.h"
#include "RiverMill.h"
#include "RiverWatch.h"
#include "RiverMountain.h"
#include "RiverMountainScore.h"
#include "RiverLights.h"
#include "RiverPassage.h"
#include "RiverMotion.h"
#include "RiverRevels.h"
#include "RiverCourt.h"
#include "RiverSound.h"
#include "RiverSeason.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/StaticMeshComponent.h"
#include "RiverCrowd.h"
#include "RiverTraffic.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "ImageUtils.h"
#include "Async/Async.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/KismetSystemLibrary.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
#include "RiverAssets.h"
#include "ShaderPipelineCache.h"
#include "Misc/App.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

ARiverProbe::ARiverProbe()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostUpdateWork;
}
void ARiverProbe::Add(double X,double Y,double Z,const FString& Label,const FString& Action)
{
    Route.Add({FVector(100*X,100*Y,100*Z+92),Label,Action});
}
void ARiverProbe::Init(ARiverRunner* Runner,const FString& Case)
{
    P=Runner; Name=Case;
    bObservePace=FParse::Param(FCommandLine::Get(),TEXT("RiverTiming"));
    if(bObservePace)
    {
        PaceCSV.Reserve(1024*1024);
        PaceCSV=TEXT("row,clock,real_ms,game_ms,route_s,mark,title,pending,mode,x,y,z,camx,camy,camz,pitch,yaw,fov,plate,age\n");
    }
    bOfflineMix=FParse::Param(FCommandLine::Get(),TEXT("RiverMix")) && FParse::Param(FCommandLine::Get(),TEXT("DeterministicAudio"));
    // Most probes drive the pawn directly. The hold-to-view test sends
    // real mouse and trigger events through the normal action bindings.
    const bool bInkInputs=Name.StartsWith(TEXT("heronEavesChart")) &&
        (Name.Contains(TEXT("Bare")) || FParse::Param(FCommandLine::Get(),TEXT("HoldSilk")));
    if(!bInkInputs && !Name.StartsWith(TEXT("input")) && !Name.StartsWith(TEXT("camera")) &&
        !Name.Contains(TEXT("Reset")) && !Name.Contains(TEXT("Keys")) && !Name.StartsWith(TEXT("echo")))
        P->DisableInput(Cast<APlayerController>(P->GetController()));
    RootFolder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks")/Name);
    IFileManager::Get().MakeDirectory(*RootFolder,true);
#if WITH_EDITOR
    if(FParse::Param(FCommandLine::Get(),TEXT("FlatSilk")))
    {
        int32 Count=0;
        const TSet<FName> Wind={TEXT("SM_Lengths"),TEXT("SM_SilkHouse"),TEXT("SM_WindLengths"),TEXT("SM_SampleTable")};
        for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        {
            auto* C=It->GetStaticMeshComponent();
            if(const UStaticMesh* S=C->GetStaticMesh();S && Wind.Contains(S->GetFName()))
            {
                C->SetCastShadow(false);
                ++Count;
            }
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN cloth shadow control %d"),Count);
    }
#endif
#if !UE_BUILD_SHIPPING
    bSampleSeams=FParse::Param(FCommandLine::Get(),TEXT("RiverSeams"));
    bSampleRibbons=Name.Contains(TEXT("SilkHands")) && FParse::Param(FCommandLine::Get(),TEXT("RiverRibbons"));
    if(bSampleSeams && P->Train)AddTickPrerequisiteComponent(P->Train);
    if(P->Robe)AddTickPrerequisiteComponent(P->Robe);
    if(P->Steel.IsValid())AddTickPrerequisiteActor(P->Steel.Get());
#endif
#if WITH_EDITOR
    PrepareTake();
    if(Name.Contains(TEXT("Scribe")) && (!P->RiverLights || !P->RiverLights->Shadows.WriteKeys(RootFolder)))
    {Finish(false,TEXT("Shadow rig sample failed"));return;}
#endif
    StartResets=P->Resets;
    if(Name.StartsWith(TEXT("echo")) || Name.StartsWith(TEXT("house")) || Name.StartsWith(TEXT("booth")) || Name.StartsWith(TEXT("yard")))
    {
        P->StrideOff();
        P->bClear=!(Name.StartsWith(TEXT("echo")) || Name.Contains(TEXT("Talk")) || Name.Contains(TEXT("HUD")));
        return;
    }
    if(Name.StartsWith(TEXT("brush")) || Name.StartsWith(TEXT("gazette"))){P->StrideOff();P->bClear=false;return;}
    if(Name.StartsWith(TEXT("eddy")) || Name.StartsWith(TEXT("crag"))){StartChannel();return;}
#if WITH_EDITOR
    if(Name.StartsWith(TEXT("facade")))return;
#endif
    if(Name.StartsWith(TEXT("heron"))){P->bClear=!Name.Contains(TEXT("HUD"));P->StrideOff();return;}
    if(Name.StartsWith(TEXT("stride"))){ StartRunway();return; }
    if(Name.StartsWith(TEXT("input")) || Name.StartsWith(TEXT("camera"))){P->StrideOff(); P->bClear=false; return;}
    if(Name.StartsWith(TEXT("voices"))){ConversationSpots();return;}
    P->StrideOn();
    if(Name.StartsWith(TEXT("study")) || Name.StartsWith(TEXT("barrow")) || Name.StartsWith(TEXT("parasol")) || Name.StartsWith(TEXT("quayCast")))
    {
        P->bClear=true;
        P->StrideOff();
        if(Name.StartsWith(TEXT("studyMill")))
        {
            if(Name.Contains(TEXT("Flow")) && P->Mill && P->Mill->Ready())
            {
                auto& M=*P->Mill;
                M.bOpen=true;M.Raised=1.f;M.Current=.999f;
                M.Gate->AddWorldOffset(FVector(0,0,86.));
                M.Rope->SetWorldScale3D(FVector(1.,1.,15.6/101.6));
                M.Windlass->SetWorldRotation(FRotator(0.,0.,FMath::RadiansToDegrees(86./13.6)));
            }
            for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
            {
                auto* S=It->GetStaticMeshComponent();
                if(!S || !S->GetStaticMesh() || !S->IsVisible() || It->IsHidden())continue;
                const FBox Region= S->Bounds.GetBox();
                if(!Region.Intersect(FBox(FVector(-5560,4072,-544),FVector(-5520,4113,48))))continue;
                const FString Model=S->GetStaticMesh()->GetName();
                UE_LOG(LogTemp,Display,TEXT("BIAN wet surface %s mat %s region %s"),*Model,*GetNameSafe(S->GetMaterial(0)),*Region.ToString());
                if(Model==TEXT("SM_MillLeat") && Name.Contains(TEXT("DryBed")))S->SetVisibility(false);
            }
        }
        Inspection=GetWorld()->SpawnActor<ACameraActor>();
        auto* PC=CastChecked<APlayerController>(P->GetController());
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(Inspection);
        return;
    }
    Add(-31,-1.5,0,TEXT("Arrival"));
    if(Name.StartsWith(TEXT("halcyon"))){KingfisherRoute();return;}
    if(Name.StartsWith(TEXT("peony"))){PeonyRoute();return;}
    if(Name.StartsWith(TEXT("dyer")))
    {
        if(!Name.Contains(TEXT("Run")))P->StrideOff();
        if(Name.Contains(TEXT("Slow")))P->StrollOn();
        // Follow the dyer's side of the street, clear of the coach turning lane.
        Add(-32.65,3.9);
        Add(-35.4,4.65);
        if(Name.Contains(TEXT("High")))
        {
            Add(-54.204,4.65,0,TEXT("Turn"));
            Add(-54.204,5.53,0,TEXT("Willow"));
            Add(-54.204,15.43,4.152,TEXT("Wind"));
            Add(-51.26,15.43,4.152,TEXT("Pot"));
            Add(-51.26,28.92,4.152,TEXT("Overhang"));
            Add(-44.15,28.92,4.152,TEXT("Cloth"));
            Add(-51.28,28.92,4.152);
            Add(-51.28,7.312,4.152,TEXT("Turnaround"));
            Add(-43.68,7.312,4.152,TEXT("Shuttle"));
            Add(-43.68,16.69,4.152,TEXT("Light"));
            Add(-43.68,25.838,.432,TEXT("Spindle"));
            Add(-47.5,25.835,.432,TEXT("Inner"));
            Add(-47.5,8.16,.432,TEXT("Shade"));
            Add(-47.5,4.65,0,TEXT("West"));
            Add(-35.4,4.65);
            Add(-32.65,3.9);
            Add(-31,-1.50,0,TEXT("Home"));
            return;
        }
        Add(-44.40,4.65,0,TEXT("Face"));
        Add(-47.50,4.65,0,TEXT("Flag"));
        Add(-47.50,7.348,.432,TEXT("Vats"));
        Add(-47.50,10.669,.432,TEXT("Eye"));
        Add(-47.50,14.575,.432,TEXT("Drip"));
        if(Name.Contains(TEXT("Ask")))
        {
            Add(-49.374,14.575,.432,TEXT("Shuang"),TEXT("talk"));
            Add(-47.50,14.575,.432,TEXT("Aisle"));
        }
        Add(-47.50,18.33,.432,TEXT("Spools"));
        if(Name.Contains(TEXT("Back")))
        {
            Add(-47.5,25.832,.432);
            Add(-43.68,25.832,.432,TEXT("Chest"));
            Add(-43.68,15.535,4.152,TEXT("Rail"));
            Add(-54.204,15.535,4.152,TEXT("Canopy"));
            Add(-54.204,5.139,0,TEXT("Eaves"));
            Add(-54.204,4.65);
            Add(-35.4,4.65);
            Add(-32.65,3.9);
            Add(-31,-1.5,0,TEXT("End"));
            return;
        }
        Add(-47.50,19.419,.432);
        Add(-51.23,19.419,.78);
        Add(-51.23,22.446,1.304,TEXT("Wheels"));
        if(Name.Contains(TEXT("Ask")))Add(-55.471,22.446,1.304,TEXT("Keeper"),TEXT("talk"));
        else Add(-56.69,22.446,1.304,TEXT("Door"));
        Add(-51.23,22.446,1.304,TEXT("Drier"));
        Add(-51.23,25.323,.78);
        Add(-47.50,25.323,.432,TEXT("Folding"));
        Add(-47.50,29.926,.432,TEXT("Leaves"));
        Add(-47.50,30.431,.432);
        Add(-49.351,31.127,.432);
        Add(-53.71,30.835,.432,TEXT("Sluice"));
        if(Name.Contains(TEXT("Mill")))
        {
            Add(-53.725,30.166,.432,TEXT("Latch"),TEXT("raise"));
            Add(-53.71,30.835,.432,TEXT("Open"));
        }
        Add(-53.71,37.03,-1.44,TEXT("Reeds"));
        Add(-53.71,30.835,.432,TEXT("Stairs"));
        if(Name.Contains(TEXT("Mill")) && !Name.Contains(TEXT("Flow")))
        {
            Add(-53.725,30.066,.432,TEXT("Stop"),TEXT("lower"));
            Add(-53.71,30.835,.432,TEXT("Closed"));
        }
        Add(-47.5,31.07,.432);
        if(Name.Contains(TEXT("Ask")))
        {
            Add(-47.5,28.491,.432);
            Add(-46.011,28.411,.432,TEXT("Parcel"),TEXT("talk"));
            Add(-47.5,28.491,.432);
            Add(-47.5,14.531,.432);
            Add(-49.369,14.575,.432,TEXT("Thanked"),TEXT("talk"));
            Add(-47.5,14.5,.432);
            Add(-47.5,31.07,.432);
        }
        Add(-47.5,34.315,0,TEXT("Arch"));
        Add(-47.5,41.0,1.166,TEXT("Water"));
        Add(-47.5,48.5,0,TEXT("Street"));
        if(Name.Contains(TEXT("Mooring")))
        {
            Add(-52.47,47.141,0);
            Add(-52.327,45.816,0,TEXT("Mooring"),TEXT("talk"));
            Add(-52.44,47.1,0,TEXT("Knots"));
            Add(-47.5,48.5,0);
        }
        Add(-42.55,47.02);
        Add(-39.935,45.88,0);
        Add(-34.17,45.88,0,TEXT("Crossing"));
        Add(-34.17,41.,.573,TEXT("South"));
        Add(-34.17,36.155,0);
        Add(-31.91,36.155,0);
        Add(-31.91,37.86,0);
        Add(-17.239,37.86,0,TEXT("Quay"));
        Add(-17.239,24.6,0,TEXT("DyersBank"));
        Add(-17.239,12.,0,TEXT("Garden"));
        Add(-17.239,1.829,0,TEXT("Carts"));
        Add(-31.,1.829,0,TEXT("Home"));
        return;
    }
    if(Name.StartsWith(TEXT("paper")))
    {
        if(!Name.Contains(TEXT("Run")))P->StrideOff();
        if(Name.Contains(TEXT("Slow")))P->StrollOn();
        Add(-17.84,-1.5);
        Add(-17.84,-9.2);
        Add(-15.84,-17);
        Add(-15.84,-33.25);
        Add(-22.65,-33.25,0,TEXT("Alley"));
        Add(-27.35,-33.25,0,TEXT("Bottom"));
        Add(-33.28,-33.25,1.53,TEXT("Wreaths"));
        Add(-39.96,-33.24,3.45,TEXT("Span"));
        Add(-46.75,-33.25,5.43,TEXT("Steps"));
        const bool KiteRoute=Name.Contains(TEXT("Kite"));
        if(KiteRoute && !Name.Contains(TEXT("Find")))
        {
            Add(-51.31,-33.24,5.43,TEXT("Stall"));
            Add(-55.10,-32.048,5.43,TEXT("Anning"),TEXT("talk"));
            Add(-55.50,-33.24,5.43,TEXT("Directions"),TEXT("talk"));
            Add(-46.75,-33.25,5.43,TEXT("Ladder"));
        }
        if(Name.Contains(TEXT("Fly")) || KiteRoute)
        {
            Add(-46.75,-37.70,5.43,TEXT("Turn"));
            Add(-40.11,-37.70,7.05,TEXT("Over"));
            Add(-40.11,-33.21,7.05,TEXT("Rails"));
            Add(-40.11,-27.12,7.05,TEXT("Sun"));
            Add(-40.11,-22.43,5.43,TEXT("Loom"));
            Add(-40.11,-17.62,4.01,TEXT("Stile"));
            Add(-42.69,-17.62,4.01);
            Add(-42.69,-14.27,4.25,TEXT("Tilers"));
            Add(-42.69,-11.22,6.04,TEXT("Gable"));
            if(KiteRoute)
            {
                Add(-42.69,-11.27,6.17,TEXT("Swallow"),TEXT("save"));
                Add(-42.69,-14.27,4.25,TEXT("Slope"));
                Add(-42.69,-17.62,4.01,TEXT("Runway"));
                Add(-40.11,-17.62,4.01,TEXT("Crest"));
                Add(-40.11,-22.43,5.43,TEXT("Rise"));
                Add(-40.11,-27.12,7.05,TEXT("Board"));
                Add(-40.11,-33.21,7.05,TEXT("Lanterns"));
                Add(-40.11,-37.70,7.05,TEXT("Way"));
                Add(-46.75,-37.70,5.43,TEXT("Down"));
                Add(-46.75,-33.25,5.43,TEXT("Gate"));
                Add(-51.31,-33.24,5.43,TEXT("Shelter"));
                Add(-55.10,-32.048,5.43,TEXT("Return"),TEXT("talk"));
                Add(-55.10,-32.048,5.43,TEXT("Mended"),TEXT("talk"));
                return;
            }
            Add(-42.69,-7.05,4.12,TEXT("Edge"));
            Add(-42.69,-2.63,0,TEXT("Street"));
        }
        else
        {
            Add(-51.31,-33.24,5.43,TEXT("Paper"));
            Add(-55.50,-33.24,5.43);
            if(Name.Contains(TEXT("Talk")))Add(-55.49,-33.24,5.43,TEXT("Shouli"),TEXT("talk"));
            if(Name.Contains(TEXT("Back")))
            {
                Add(-46.22,-33.24,5.43,TEXT("Fall"));
                Add(-40.10,-33.24,3.45);
                Add(-33.21,-33.24,1.53,TEXT("Inside"));
                Add(-26.15,-33.24,0);
                Add(-15.84,-33.24,0,TEXT("Exit"));
            }
            else
            {
                Add(-55.50,-35.75,5.43,TEXT("Hearth"));
                Add(-55.50,-41.25,3.62,TEXT("Yard"));
                Add(-55.50,-48.25,1.81,TEXT("Salt"));
                Add(-55.50,-55.61,0,TEXT("Flat"));
                Add(-55.50,-58.15);
                Add(-39.32,-58.15,0,TEXT("Pastures"));
                Add(-24.36,-58.15);
                Add(-15.84,-58.15,0,TEXT("Bank"));
                Add(-15.84,-39.10);
                Add(-15.84,-33.25);
            }
            Add(-15.84,-17);
            Add(-17.84,-9.2);
            Add(-17.84,-1.5);
        }
        Add(-31,-1.5,0,TEXT("Home"));
        return;
    }
    if(Name.StartsWith(TEXT("visit")))
    {
        Add(-26.24,-3.07,0,TEXT("Market"),TEXT("talk"));
        Add(-17.1,.6,0,TEXT("Bridgehead"));
        Add(-8,1.4,3.54,TEXT("Baker"));
        Add(-2.56,2.05,4.4,TEXT("Caller"),TEXT("talk"));
        Add(4.1,1.316,4.28,TEXT("Stalls"));
        Add(17.3,0,0,TEXT("GateStreet"));
        return;
    }
    if(Name.StartsWith(TEXT("guide")))
    {
        P->StrideOff();
        Add(-31,-1.5,0,TEXT("Guide"),TEXT("help"));
        Add(-31,-1.5,0,TEXT("Chart"),TEXT("map"));
        if(Name.Contains(TEXT("Pages")))
        {
            for(int32 I=0;I<FRiverScroll::Views;++I)
            {
                Add(-31,-1.5,0,FString::Printf(TEXT("Outlook%d"),I+1),TEXT("next"));
                if(I==0)Add(-31,-1.5,0,TEXT("Marked"),TEXT("book"));
            }
            Add(-31,-1.5,0,TEXT("Summary"),TEXT("next"));
            Add(-31,-1.5,0,TEXT("Again"),TEXT("prev"));
            Add(-31,-1.5,0,TEXT("Back"),TEXT("map"));
        }
        Add(-31,-1.5,0,TEXT("Photo"),TEXT("hide"));
        return;
    }
    if(Name.StartsWith(TEXT("willow")))
    {
        if(!Name.Contains(TEXT("Run"))) P->StrideOff();
        Add(-25.62,-.61);
        Add(-25.62,3.441,0,TEXT("Awning"));
        Add(-25.62,7.099,.324,TEXT("Threshold"));
        Add(-27.33,7.109,.324,TEXT("Newel"));
        Add(-27.33,10.284,2.24,TEXT("Flight"));
        Add(-27.33,13.431,3.754,TEXT("Upstairs"));
        Add(-21.622,13.431,3.754,TEXT("Herons"));
        Add(-21.314,11.37,3.754);
        Add(-21.314,6.921,3.754,TEXT("Balcony"));
        Add(-25.366,6.921,3.754,TEXT("Across"));
        Add(-25.38,13.424,3.754,TEXT("Landing"));
        Add(-27.33,13.431,3.754,TEXT("ReturnStair"));
        Add(-27.33,7.119,.324,TEXT("Below"));
        Add(-25.545,7.115,.324);
        Add(-25.545,10.38,.324,TEXT("Entrance"));
        if(Name.Contains(TEXT("Tea")))
        {
            Add(-25.05,12.381,.324,TEXT("Willow"),TEXT("tea"));
            Add(-25.545,12.387,.324,TEXT("LeaveTable"));
        }
        else Add(-25.545,12.225,.324,TEXT("Willow"));
        Add(-25.545,15.076,0,TEXT("Lotus"));
        Add(-21.23,15.076,0,TEXT("Garden"));
        Add(-21.168,11.606,.324,TEXT("Host"));
        Add(-18.24,11.339,0,TEXT("WaterDoor"));
        Add(-17.697,1.1,0,TEXT("Towpath"));
        Add(-30.764,-1.402,0,TEXT("Return"));
        return;
    }
    if(Name.StartsWith(TEXT("ferry")))
    {
        const bool Call=Name.Contains(TEXT("Call"));
        if(Call)
        {
            Add(-16.4,0);Add(0,0,4.55);Add(16.41,0);
        }
        else Add(-16.41,0);
        auto Embark=[&](int I,const FString& Label,bool Hail=false)
        {
            const FVector W=P->Passage->Shore(I)*.01;
            const double Sign=I?1.:-1.;
            Add(Sign*16.41,W.Y);
            Add(Sign*13.31,W.Y,0,Label+TEXT("Walk"));
            if(Hail)Add(W.X,W.Y,-.36,Label+TEXT("Bell"),TEXT("hail"));
            if(Name.Contains(TEXT("Ramp")))
            {
                Add(W.X,W.Y,-.36,Label+TEXT("Apron"));
                Add(Sign*(Name.Contains(TEXT("High"))?8.88:8.472),W.Y,-.814,Label,TEXT("cross"));
            }
            else if(Name.Contains(TEXT("Deck")))
            {
                Add(W.X,W.Y,-.36,Label+TEXT("Apron"));
                Add(Sign*8.697,W.Y,-.73,Label+TEXT("Plank"));
                Add(Sign*7.548,W.Y,-1.171,Label,TEXT("cross"));
            }
            else Add(W.X,W.Y,-.36,Label,TEXT("cross"));
        };
        auto Exit=[&](int I,const FString& Label)
        {
            const FVector W=P->Passage->Shore(I)*.01;
            const double Sign=I?1.:-1.;
            Add(Sign*13.31,W.Y,0,Label+TEXT("Shore"));
            Add(Sign*16.41,W.Y);
        };
        if(Call){Embark(1,TEXT("Call"),true);Exit(0,TEXT("West"));}
        else
        {
            Embark(0,TEXT("Outbound"));
            if(Name.Contains(TEXT("Abort")))Exit(0,TEXT("West"));
            else
            {
                Exit(1,TEXT("East"));
                if(Name.Contains(TEXT("One")))return;
                Embark(1,TEXT("Inbound"));Exit(0,TEXT("West"));
            }
        }
        Add(-16.41,0);Add(-31,-1.5,0,TEXT("Home"));
        return;
    }
    if(Name.StartsWith(TEXT("quayWork")))
    {
        auto Visit=[&](double Side,double Cut,double To,const TCHAR* Area)
        {
            Add(16.41*Side,Cut);
            Add(To*Side,Cut,-.36,Area);
            Add(16.41*Side,Cut);
        };
        Add(-16.45,.19,.294);
        Visit(-1.,16.85,11.562,TEXT("Winder"));
        Visit(-1.,19.58,11.539,TEXT("Cocoons"));
        Add(-16.45,0,.294); Add(0,0,4.55,TEXT("Rainbow")); Add(16.4,0,.315);
        Add(16.422,24.12);
        Add(12.629,24.12,0,TEXT("Grain"));
        Add(10.118,24.12,-.36,TEXT("Tally"));
        if(Name.StartsWith(TEXT("quayWorkHold")))
        {
            Add(9.813,24.887,-.36,TEXT("Room"),TEXT("yield"));
            Add(9.813,24.12,-.36,TEXT("Aside"));
            Add(12.748,24.12,0,TEXT("Resume"));
            Add(16.412,24.12);
            Add(16.412,3.91,.317);
            return;
        }
        Add(9.32,24.12,-.36,TEXT("Gangway"));
        Add(7.65,24.12,-.845,TEXT("Aboard"));
        Add(7.263,24.149,-.845,TEXT("Hemp"));
        Add(7.63,24.12,-.845);
        Add(9.49,24.12,-.36,TEXT("Shore"));
        Add(13.48,24.12,0,TEXT("Step"));
        Add(16.41,24.12);
        Visit(1.,-33.62,11.56,TEXT("Pottery"));
        Visit(1.,-41.815,11.56,TEXT("Wick"));
        Add(16.41,-62); Add(0,-62,3.5,TEXT("Reed")); Add(-16.41,-62);
        Visit(-1.,-39.776,10.62,TEXT("Trough"));
        Visit(-1.,-34.557,10.579,TEXT("Bolts"));
        Add(-16.45,.22,.294); Add(-31,-1.5,0,TEXT("Home"));
        return;
    }
    if(Name.StartsWith(TEXT("riverwalk")))
    {
        auto Call=[&](double S,double Y,const FString& Key)
        {
            Add(16.41*S,Y);
            Add(13.25*S,Y,0,Key+TEXT("Stairs"));
            Add(9.16*S,Y,-1.712,Key,TEXT("float"));
            Add(12.96*S,Y,0,Key+TEXT("Return"));
            Add(16.41*S,Y);
        };
        Add(-16.45,.19);
        Call(-1,21.5,TEXT("Mulberry"));
        if(Name.StartsWith(TEXT("riverwalkOne")))return;
        if(Name.StartsWith(TEXT("riverwalkFlight")))
        {
            if(Name.Contains(TEXT("Encore")))Call(-1,21.5,TEXT("Encore"));
            return;
        }
        Add(-16.45,0); Add(0,0,4.55,TEXT("Rainbow")); Add(16.4,0);
        Call(1,21.5,TEXT("Granary"));
        if(Name.Contains(TEXT("Encore")))Call(1,21.5,TEXT("Encore"));
        Call(1,-38,TEXT("Oil"));
        Add(16.41,-62); Add(0,-62,3.5,TEXT("Reed")); Add(-16.41,-62);
        Call(-1,-38,TEXT("Dyers"));
        Add(-16.45,.22); Add(-31,-1.5,0,TEXT("Home"));
        return;
    }
    if(Name.StartsWith(TEXT("ridge")))
    {
        Add(-36.38,-3.38);
        Add(-36.18,-4.76);
        Add(-35.78,-4.76,0,TEXT("Yard"),TEXT("climb"));
        Add(-34.13,-4.76,1.13,TEXT("Trestle"),TEXT("climb"));
        Add(-32.12,-5.12,2.36,TEXT("UpperRack"),TEXT("eaves"));
        Add(-32.13,-8.41,4.59,TEXT("Glaze"));
        Add(-32.13,-10.79,5.95,TEXT("Crest"));
        Add(-37.53,-10.88,5.95,TEXT("WestJump"),TEXT("jump"));
        Add(-41.47,-11.23,6.14,TEXT("Hip"));
        Add(-43.80,-11.16,6.14,TEXT("WestGable"));
        Add(-40.61,-11.21,6.14,TEXT("EastJump"),TEXT("jump"));
        Add(-33.50,-10.8,5.95,TEXT("TowerView"));
        Add(-24.26,-10.39,5.70,TEXT("RiverView"));
        Add(-19.87,-10.37,5.70,TEXT("Verge"),TEXT("jump"));
        Add(-15.86,-9.87,0,TEXT("Quayside"));
        Add(-17.85,-.22,0,TEXT("BridgeFoot"));
        return;
    }
    Add(-18,0);
    Add(-1,0,4.55,TEXT("Crown"));
    if(Name.StartsWith(TEXT("grain")))
    {
        Add(4.68,-.37,4.21);
        Add(4.68,-3.46,4.21,TEXT("Iron"),TEXT("barge"));
        Add(4.68,.04,4.21,TEXT("Middle"));
        Add(3.34,3.45,4.37,TEXT("Upstream"));
        if(Name.Contains(TEXT("Again")))
        {
            Add(4.74,1.05,4.2);
            Add(4.68,-3.46,4.21,TEXT("Watching"),TEXT("barge"));
            Add(4.68,-.21,4.21);
        }
        Add(8.72,.21,3.36,TEXT("ArchEast"));
        Add(17.4,0,0,TEXT("GateStreet"));
        Add(17.35,-8.05,0,TEXT("Fenders"));
        Add(14.12,-19.184,0,TEXT("LateBoat"));
        Add(16.84,-8.05);
        Add(17.05,0,0,TEXT("Again"));
        Add(0,0,4.55,TEXT("Return"));
        Add(-17.124,0,0,TEXT("West"));
        return;
    }
    Add(17.4,0,0,TEXT("GateStreet"));
    if(Name.StartsWith(TEXT("mountain")))
    {
        // All three entries use the same trip across the bridge and into the potters' walk.
        Add(33,-2.85);Add(47,-2.85);
        const FVector2D EastBend=ARiverMountain::PotterTurn();
        Add(55,0,0,TEXT("EastGate"));Add(EastBend.X,0,0,TEXT("Hinge"));
        Add(EastBend.X,EastBend.Y,0,TEXT("Porcelain"));
        Add(102.516,EastBend.Y,0,TEXT("Turning"));
        Add(102.516,29.4,0,TEXT("Potters"));Add(102.516,36.,0,TEXT("Lights"));
        const bool bShow=Name.Contains(TEXT("Show"));
        Add(113.825,36.,0,TEXT("Mountain"),bShow && !Name.Contains(TEXT("Steps"))?TEXT("wake"):TEXT(""));
        const int32 Side=Name.Contains(TEXT("Reverse"))?-1:1;
        if(Name.Contains(TEXT("Steps")))
        {
            Add(113.882,36.+Side*8.09,0,TEXT("Foot"));
            Add(115.45,36.+Side*8.09,0,TEXT("Stair"));
            Add(120.25,36.+Side*8.09,2.46,TEXT("Climbing"));
            Add(125.587,36.+Side*8.09,4.92,TEXT("Atop"));
            Add(125.587,36.,4.92,TEXT("Rear"));
            Add(122.718,36.,4.92,TEXT("Winch"),bShow?TEXT("wake"):TEXT(""));
            Add(119.28,36.,4.92,TEXT("WesternWindow"));
            Add(125.657,36.,4.92,TEXT("RearReturn"));
            Add(125.657,36.-Side*8.09,4.92,TEXT("Turn"));
            Add(120.25,36.-Side*8.09,2.46,TEXT("Return"));
            Add(114.352,36.-Side*8.09,0,TEXT("Landing"));
            Add(113.312,36.,0,TEXT("Square"));
        }
        else
        {
            Add(116.52,36.,0,TEXT("Sluices"));
            Add(120.28,36.,0,TEXT("Centre"));
            Add(128.16,36.,0,TEXT("Backcourt"));
            Add(128.16,36.+Side*5.032);
            Add(121.53,36.+Side*5.032,0,TEXT("FirstSide"));
            Add(113.317,36.+Side*5.032);
            Add(113.317,36.-Side*5.032,0,TEXT("PumpSide"));
            Add(121.53,36.-Side*5.032,0,TEXT("OtherSide"));
            Add(128.16,36.-Side*5.032);
            Add(128.16,36.,0,TEXT("Return"));
            Add(113.66,36.,0,TEXT("Again"));
        }
        Add(95.5,36.,0,TEXT("EastPotters"));
        Add(66.225,36.,0,TEXT("Rampart"));
        Add(66.225,0.,0,TEXT("SilkMarket"));
        return;
    }
    if(Name.StartsWith(TEXT("watch")) || Name.StartsWith(TEXT("roof")))
    {
        if(Name.StartsWith(TEXT("watchStairs")))
        {
            Add(20.,-2.84);Add(48.921,-2.84,0,TEXT("BrassLane"));
            Add(48.921,-33.81,0,TEXT("PumpLane"));
            Add(45.36,-33.81,0,TEXT("WardDoor"));
            Add(45.36,-25.64,3.782,TEXT("StoneStair"));
        }
        else
        {
        Add(18.7,-6.7);
        Add(19.04,-6.7,0,TEXT("Planks"),TEXT("climb"));
        Add(20.72,-6.7,1.07,TEXT("Low"),TEXT("climb"));
        Add(22.75,-6.7,2.2,TEXT("High"),TEXT("climb"));
        Add(28.9,-6.7,3.3,TEXT("Gap"),TEXT("jump"));
        Add(36.85,-6.7,3.3,TEXT("NextGap"),TEXT("jump"));
        Add(43.5,-6.7,3.3,TEXT("LastRoof"));
        if(Name.StartsWith(TEXT("roof"))){Add(47,-6.7,0,TEXT("Alley"));return;}
        Add(45.036,-6.91,3.3,TEXT("Turn"));
        Add(46.24,-8.42,3.3);
        Add(46.29,-9.02,3.3,TEXT("Pail"),TEXT("eaves"));
        Add(46.31,-11.08,4.55,TEXT("Bale"),TEXT("eaves"));
        Add(46.38,-14.83,5.91,TEXT("Tackle"),TEXT("jump"));
        Add(46.28,-18.78,5.91,TEXT("Landing"));
        }
        Add(45.36,-20.83,5.91,TEXT("Cradle"));
        Add(40,-20.83,8.064,TEXT("Outside"));
        Add(34.48,-20.83,10.26,TEXT("Sling"));
        Add(34.48,-29.55,13.64,TEXT("Balcony"));
        Add(39.92,-29.50,13.64,TEXT("Drum"));
        if(Name.Contains(TEXT("Line")))
        {
            Add(31.74,-29.55,13.64,TEXT("Alarm"),TEXT("ring"));
            Add(31.72,-29.56,13.64,TEXT("Launch"),TEXT("slide"));
            Add(13.886,-30.64,0,TEXT("Stand"));
            Add(16.28,-34.9,0,TEXT("Quay"),TEXT("reel"));
            return;
        }
        Add(31.74,-29.55,13.64,TEXT("Alarm"));
        Add(34.48,-29.55,13.64);
        if(Name.Contains(TEXT("Tile")))
        {
            Add(34.48,-20.12,10.26,TEXT("SouthJump"),TEXT("jump"));
            Add(34.48,-15.55,8.21,TEXT("Slope"));
            Add(34.48,-12.75,9.77,TEXT("Verge"));
            Add(27.76,-12.75,9.53,TEXT("Eaves"));
            Add(23.736,-12.75,9.50,TEXT("Lip"));
            Add(21.86,-12.75,5.21,TEXT("Hoist"));
            Add(21.97,-6.92,2.2,TEXT("Knot"));
            Add(18.42,-6.64,0,TEXT("Yard"));
        }
        else
        {
            Add(34.48,-20.83,10.26,TEXT("ReturnFlight"));
            Add(45.36,-20.83,5.91,TEXT("ReturnCorner"));
            Add(45.36,-33.81,0,TEXT("Lane"));
        }
    }
    else if(Name.StartsWith(TEXT("rise")))
    {
        Add(33,2.95);Add(47,2.95,0,TEXT("Cart"));
        Add(47.65,36.6,0,TEXT("GateFoot"));
        Add(51.35,36.6);
        Add(51.35,13.3,10.6,TEXT("Top"));
        Add(57.45,13.3,10.6);Add(57.45,0,10.6);
        Add(49,0,10.6,TEXT("Outlook"),TEXT("survey"));
        Add(49,0,10.6,TEXT("Leap"),TEXT("dive"));
        Add(35.79,0,0,TEXT("Straw"));
        Add(34,0,0,TEXT("Return"));
    }
    else if(Name.StartsWith(TEXT("vault")))
    {
        Add(27,3.76,0,TEXT("Counter"),TEXT("vault"));
        Add(27,7.2,0,TEXT("Across"));
    }
    else
    {
        Add(33,-2.85); Add(47,-2.85);
        Add(55,0,0,TEXT("ThroughGate"));
        Add(95.5,0,0,TEXT("InnerStreet")); Add(95.5,-18.15);
        Add(67,-18.15);Add(67,-36,0,TEXT("OilLane"));Add(45.98,-36);
        Add(19.9,-36,0,TEXT("Wharf"));Add(16.7,-36);
        Add(16.7,-62);Add(0,-62,3.5,TEXT("ReedBridge"));Add(-16.25,-62);
        Add(-16.25,0,0,TEXT("SouthQuay"));Add(-31,-1.5,0,TEXT("Home"));
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN begin %s %d marks"),*Name,Route.Num());
}
void ARiverProbe::CheckPictureSubject()
{
    // Photographs that deliberately hide the subject, and the opaque
    // frontispiece, do not require the player to be drawn.
    if(!P || GUsingNullRHI || !P->bHeron || P->IsHidden() || (P->bTitle && P->TitleFade==0.f))return;
    ++SubjectChecks;
    const auto* Body=P->GetMesh();
    if(!Body || !Body->IsVisible() || !Body->GetSceneProxy())
    {
        if(++SubjectMisses==1)
            UE_LOG(LogTemp,Error,TEXT("BIAN %s missing hero render proxy at %.3f"),*Name,Seconds);
    }
}

void ARiverProbe::Snap(const FString& Label)
{
    if(Label.IsEmpty())return;
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverTake")))
        UE_LOG(LogTemp,Display,TEXT("BIAN cue %.6f %d %s"),MixClock,Index,*Label);
    if(FParse::Param(FCommandLine::Get(),TEXT("NoRiverShots")) || GUsingNullRHI) return;
    FString Mips;
    int32 Compiling=0;
#if WITH_EDITOR
    Compiling=FAssetCompilingManager::Get().GetNumRemainingAssets();
#endif
    for(int32 i=0;i<3;i++)
    {
        const auto* T=River::Asset<UTexture2D>(FString::Printf(TEXT("People/FerryRunner/FerryRunnerSurface%d"),i));
        if(T)Mips+=FString::Printf(TEXT(" %d/%d"),T->GetNumResidentMips(),T->GetNumMips());
    }
    // A replay can reach the same mark a second time. Never aim two
    // in-flight encoders at one file, even when the first write is pending.
    FString Plate=Label;
    for(int32 Take=2;ProofNames.Contains(Plate);++Take)
        Plate=FString::Printf(TEXT("%s_%02d"),*Label,Take);
    ProofNames.Add(Plate);
    CheckPictureSubject();
    UE_LOG(LogTemp,Display,TEXT("BIAN shot %s mips%s compiling=%d pso=%u"),*Plate,*Mips,Compiling,FShaderPipelineCache::NumPrecompilesRemaining());
    const FString Destination=RootFolder/(Plate+TEXT(".png"));
    // Only intercept a screenshot requested by this off-screen route. A PNG
    // compressor on the game thread can swallow both edges of a short cue.
    if(ShotHook.IsValid())
    {
        UGameViewportClient::OnScreenshotCaptured().Remove(ShotHook);
        ShotHook.Reset();
    }
    if(!FParse::Param(FCommandLine::Get(),TEXT("SerialProof")))
        ShotHook=UGameViewportClient::OnScreenshotCaptured().AddUObject(
            this,&ARiverProbe::CaptureProof,Destination);
    FScreenshotRequest::RequestScreenshot(Destination,false,false);
    if(bObservePace){RecentPlate=Plate;PlateRow=PaceRow;}
    bShotLastFrame=true;
}
void ARiverProbe::CaptureProof(int32 W,int32 H,const TArray<FColor>& Pixels,FString Destination)
{
    UGameViewportClient::OnScreenshotCaptured().Remove(ShotHook);
    ShotHook.Reset();
    // Copy the viewport's transient buffer before it is released. Background
    // work owns its path and pixels. It never touches the world or a UObject.
    ProofWrites.Add(Async(EAsyncExecution::ThreadPool,
        [W,H,Destination=MoveTemp(Destination),Copy=TArray<FColor>(Pixels)]()
        {
            if(W<=0 || H<=0 || Copy.Num()!=W*H)return false;
            return FImageUtils::SaveImageByExtension(*Destination,FImageView(Copy.GetData(),W,H));
        }));
}
void ARiverProbe::Finish(bool bPassed,const FString& Why)
{
    if(bStop)return;
    bStop=true;
    const FVector F=P->GetActorLocation();
    TSharedRef<FJsonObject> J=MakeShared<FJsonObject>();
    J->SetStringField(TEXT("case"),Name);
    J->SetBoolField(TEXT("null_rhi"),GUsingNullRHI);
    J->SetBoolField(TEXT("fixed_time_step"),FApp::UseFixedTimeStep());
    J->SetNumberField(TEXT("subject_checks"),SubjectChecks);
    J->SetNumberField(TEXT("subject_missing"),SubjectMisses);
    bPassed=bPassed && SubjectMisses==0 &&
        !Traits.FindRef(TEXT("kneel_missing")) && !Traits.FindRef(TEXT("kneel_slips"));
    if(FParse::Param(FCommandLine::Get(),TEXT("KneelStudy")))
        bPassed=bPassed && Traits.FindRef(TEXT("kneel_pairs"))>=32.;
    J->SetNumberField(TEXT("title_frames"),P->TitleFrames);
    J->SetNumberField(TEXT("title_pipeline_peak"),P->RequiredPipelines);
    J->SetNumberField(TEXT("title_pipeline_release"),P->PendingPipelines);
    if(bObservePace)
    {
        J->SetNumberField(TEXT("timing_rows"),PaceRow);
        J->SetNumberField(TEXT("active_from"),ActiveFrom);
        const bool bTimed=FFileHelper::SaveStringToFile(PaceCSV,*(RootFolder/TEXT("FrameTimes.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        bPassed=bPassed && bTimed;
    }
    if(!WindowCSV.IsEmpty())
        bPassed=FFileHelper::SaveStringToFile(WindowCSV,*(RootFolder/TEXT("Window.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) && bPassed;
    if(!PairCSV.IsEmpty())
        bPassed=FFileHelper::SaveStringToFile(PairCSV,*(RootFolder/TEXT("Partners.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) && bPassed;
    if(!WetCSV.IsEmpty())ChannelReport(*J);
    if(P && P->Traverse && P->Traverse->Current)
    {
        const auto& W=*P->Traverse->Current;
        J->SetNumberField(TEXT("flux_steps"),W.Steps);
        J->SetNumberField(TEXT("flux_panels"),W.Surfaces);
        J->SetNumberField(TEXT("flux_contacts"),W.Bursts);
        J->SetNumberField(TEXT("flux_drops"),W.Generated);
        J->SetNumberField(TEXT("flux_returns"),W.Rebounds);
        J->SetNumberField(TEXT("flux_uploads"),W.Uploads);
        J->SetNumberField(TEXT("flux_shifts"),W.Reframes);
        J->SetNumberField(TEXT("flux_bows"),W.BoatPairs);
        J->SetNumberField(TEXT("flux_strokes"),W.Swimmer);
        J->SetNumberField(TEXT("flux_crest_cm"),W.Crest);
        J->SetNumberField(TEXT("flux_slope"),W.PeakRoll);
        J->SetNumberField(TEXT("flux_air"),W.PeakFoam);
        J->SetNumberField(TEXT("flux_apex_cm"),W.HighestDrop);
        J->SetNumberField(TEXT("flux_clip"),W.Saturated);
        if(Name.StartsWith(TEXT("eddyFlux")))
            bPassed=bPassed && W.Steps>210 && W.Swimmer>156 && W.Crest>3. && W.Saturated==0
                && W.Generated>118 && W.Rebounds>17 && W.PeakFoam>.17f && W.HighestDrop>16.
                && (GUsingNullRHI || (W.PeakRoll>.071f && W.Surfaces>32 && W.Uploads>124));
    }
#if !UE_BUILD_SHIPPING
    if(bSampleRibbons)
    {
        const int64 Size=int64(SilkData.Num())*sizeof(float);
        const TArrayView64<const uint8> Bytes(reinterpret_cast<const uint8*>(SilkData.GetData()),Size);
        const bool bSaved=SilkRows>0 && FFileHelper::SaveArrayToFile(Bytes,*(RootFolder/TEXT("Ribbons.bin")));
        J->SetNumberField(TEXT("ribbon_rows"),SilkRows);
        J->SetNumberField(TEXT("ribbon_floats"),SilkRows?SilkData.Num()/SilkRows:0);
        bPassed=bPassed && bSaved;
    }
    if(bSampleSeams)
    {
        const int64 Size=int64(SeamData.Num())*sizeof(float);
        const TArrayView64<const uint8> Bytes(reinterpret_cast<const uint8*>(SeamData.GetData()),Size);
        const bool bSaved=SeamRows>0 && FFileHelper::SaveArrayToFile(Bytes,*(RootFolder/TEXT("Seams.bin")));
        J->SetNumberField(TEXT("seam_samples"),SeamRows);
        J->SetNumberField(TEXT("seam_floats"),SeamRows?SeamData.Num()/SeamRows:0);
        bPassed=bPassed && bSaved;
    }
#endif
    if(!BodyCSV.IsEmpty())
    {
        const bool bSaved=FFileHelper::SaveStringToFile(BodyCSV,*(RootFolder/TEXT("Skeleton.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        bPassed=bPassed && bSaved;
    }
    if(ShotHook.IsValid())
    {
        UGameViewportClient::OnScreenshotCaptured().Remove(ShotHook);
        ShotHook.Reset();
    }
    int32 Written=0;
    for(auto& Proof:ProofWrites)if(Proof.Get())++Written;
    bPassed=bPassed && Written==ProofWrites.Num();
    J->SetNumberField(TEXT("png_jobs"),ProofWrites.Num());
    J->SetNumberField(TEXT("png_saved"),Written);
    J->SetNumberField(TEXT("capture_peak_ms"),1000.*PeakShotDt);
#if WITH_EDITOR
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverTake")))
    {
        const bool Recorded=StopTake();
        J->SetBoolField(TEXT("pictureWritten"),Recorded);
        J->SetNumberField(TEXT("pictureFrames"),Pictures);
        J->SetNumberField(TEXT("pictureWidth"),Dimensions.X);
        J->SetNumberField(TEXT("pictureHeight"),Dimensions.Y);
        J->SetNumberField(TEXT("pictureStep"),TakeStep);
        J->SetNumberField(TEXT("pictureStart"),FirstImage);
        J->SetBoolField(TEXT("fieldOnly"),P && P->Sound && P->Sound->bFieldTake);
        J->SetBoolField(TEXT("tempFrames"),FParse::Param(FCommandLine::Get(),TEXT("RiverTempFrames")));
        bPassed=bPassed && Recorded;
    }
#endif
    if(bOfflineMix)
    {
        const bool bWrote=FinishMix();
        J->SetBoolField(TEXT("mixWritten"),bWrote);
        J->SetNumberField(TEXT("mixClock"),MixClock);
    }
    if(const auto* Motion=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance()))
    {
        J->SetNumberField(TEXT("player_moves"),Motion->Library.Num());
        J->SetStringField(TEXT("player_pose"),Motion->State.ToString());
        J->SetStringField(TEXT("head"),P->GetMesh()->GetSocketLocation("Head").ToCompactString());
    }
    if(P->Sound)
    {
        J->SetNumberField(TEXT("sounds"),P->Sound->Samples.Num());
        J->SetNumberField(TEXT("playing_loops"),P->Sound->Playing());
        J->SetNumberField(TEXT("footsteps"),P->Sound->Steps);
        J->SetNumberField(TEXT("wooden_steps"),P->Sound->Boards);
        J->SetNumberField(TEXT("tile_steps"),P->Sound->RoofSteps);
        J->SetNumberField(TEXT("plank_steps"),P->Sound->BridgeSteps);
        J->SetNumberField(TEXT("cord_steps"),P->Sound->CableSteps);
        J->SetNumberField(TEXT("repeat_last_two"),P->Sound->Repeats);
        J->SetNumberField(TEXT("events"),P->Sound->Events);
        J->SetNumberField(TEXT("dips"),P->Sound->Oars);
        J->SetNumberField(TEXT("ramps"),P->Sound->Ramps);
        J->SetNumberField(TEXT("mill_impulses"),P->Sound->WheelStrokes);
        J->SetNumberField(TEXT("mill_repeats"),P->Sound->StrokeRepeats);
        J->SetNumberField(TEXT("mill_gain"),P->Sound->MaxStream);
        J->SetNumberField(TEXT("gate_sounds"),P->Sound->GateSounds);
        J->SetNumberField(TEXT("oar_repeats"),P->Sound->OarRepeats);
        J->SetBoolField(TEXT("roofMap"),P->Sound->HasRainMap());
        J->SetNumberField(TEXT("openSamples"),P->Sound->OpenTicks);
        J->SetNumberField(TEXT("dripSamples"),P->Sound->EdgeTicks);
        J->SetNumberField(TEXT("coveredSamples"),P->Sound->CoveredTicks);
    }
    if(const ARiverCrowd* C=P->Crowd.Get())
    {
        J->SetNumberField(TEXT("residents"),C->Total);
        J->SetNumberField(TEXT("outfits"),C->Liveries);
        J->SetNumberField(TEXT("head_fits"),C->Millinery.Num());
        J->SetNumberField(TEXT("headpieces"),C->DressedHeads);
        int32 Sockets=0;
        for(const auto& Citizen:C->Locals)
        {
            if(Citizen.Headpiece && Citizen.Headpiece->GetAttachSocketName()==TEXT("Head") &&
                Citizen.Headpiece->GetAttachParent()==Citizen.Body &&
                Citizen.Headpiece->GetRelativeLocation().IsNearlyZero())++Sockets;
        }
        J->SetNumberField(TEXT("head_sockets"),Sockets);
        // Off-camera work is culled by Place(). Independently account for
        // the tool rigs even on short routes outside the active neighbourhood.
        int32 Loadees=0,InRange=0;
        float MaxWorkTime=0.f;
        for(const auto& Worker:C->Locals)
        {
            if(Worker.WorkInRange>4)
            {
                ++InRange;
                J->SetNumberField(TEXT("eligible_")+Worker.Key,Worker.WorkInRange);
                MaxWorkTime=FMath::Max(MaxWorkTime,Worker.WorkRangeSeconds);
            }
            if(Worker.Serial<193 && !Worker.WorkClip.IsNone() && Worker.Accessory && Worker.Motion &&
               Worker.Motion->Ready(Worker.WorkClip) && Worker.Body && Worker.Body->GetSkeletalMeshAsset() &&
               Worker.Body->GetSkeletalMeshAsset()->GetName().EndsWith(TEXT("ToolGrip")))++Loadees;
        }
        J->SetNumberField(TEXT("mill_rigs"),Loadees);
        J->SetNumberField(TEXT("mill_in_range"),InRange);
        J->SetNumberField(TEXT("mill_longest_sec"),MaxWorkTime);
        int32 Stations=0,Cycles=0,Closed=0;
        int32 QuayStaff=0,QuayGrips=0;
        for(const auto& Worker:C->Locals)if(Worker.WorkTicks>4)
        {
            const bool bHands=Worker.Body && Worker.Body->GetSkeletalMeshAsset() &&
                 Worker.Body->GetSkeletalMeshAsset()->GetName().EndsWith(TEXT("ToolGrip"));
            if(Worker.Serial>=193)
            {
                ++QuayStaff;
                if(bHands)++QuayGrips;
                if(Worker.QuayBody && !Worker.WorkSteps.IsEmpty())
                {
                    J->SetNumberField(TEXT("waits_")+Worker.Key,Worker.Waits);
                    J->SetNumberField(TEXT("resumes_")+Worker.Key,Worker.Resumed);
                    J->SetNumberField(TEXT("wait_sec_")+Worker.Key,Worker.WorkPause);
                }
                J->SetNumberField(TEXT("work_")+Worker.Key,Worker.WorkTicks);
                if(Worker.Serial==197)J->SetNumberField(TEXT("oilStreamFrames"),Worker.SpillFrames);
                if(Worker.Serial==199)
                {
                    J->SetNumberField(TEXT("indigoBeads"),Worker.DropFrames);
                    J->SetNumberField(TEXT("indigoRings"),Worker.RinseFrames);
                }
                continue;
            }
            ++Stations;
            Cycles+=Worker.WorkCycles;
            if(bHands)++Closed;
            J->SetNumberField(TEXT("work_")+Worker.Key,Worker.WorkTicks);
        }
        J->SetNumberField(TEXT("quay_staff"),QuayStaff);
        J->SetNumberField(TEXT("quay_grips"),QuayGrips);
        J->SetNumberField(TEXT("mill_staff"),Stations);
        J->SetStringField(TEXT("last_pair"),C->LastPair);
        J->SetNumberField(TEXT("exchanges"),C->Duets);
        J->SetNumberField(TEXT("answers"),C->Answers);
        J->SetNumberField(TEXT("abandoned"),C->Abandoned);
        J->SetNumberField(TEXT("workers_gripping"),Closed);
        J->SetNumberField(TEXT("mill_cycles"),Cycles);
        J->SetNumberField(TEXT("crew"),C->Crew);
        J->SetNumberField(TEXT("responses"),C->Replies.Num());
        J->SetStringField(TEXT("reply"),C->LastReply);
        J->SetStringField(TEXT("mill_contacts"),MillCalls);
        J->SetNumberField(TEXT("swallow"),int(P->Swallow));
        J->SetNumberField(TEXT("transfers"),P->KiteTransfers);
        if(auto* M=P->Mill.Get();M && M->Ready())
        {
            J->SetNumberField(TEXT("sluice"),M->Latches);
            J->SetNumberField(TEXT("moor_ticks"),M->BoatTicks);
            J->SetNumberField(TEXT("eye_cm"),M->BerthError);
            J->SetNumberField(TEXT("heave_cm"),M->Heave);
            J->SetNumberField(TEXT("height"),M->Gate->GetComponentLocation().Z);
            J->SetNumberField(TEXT("pull"),M->Handle->GetComponentLocation().Z);
            J->SetNumberField(TEXT("wheel"),M->Turns*360.f+M->Roll);
            J->SetNumberField(TEXT("flow"),M->Current);
        }
        J->SetBoolField(TEXT("directions"),P->bAdvised);
        J->SetNumberField(TEXT("bridge_reactions"),C->WatchersMax);
        J->SetNumberField(TEXT("requests"),C->Requests);
        J->SetStringField(TEXT("last_conversation"),C->LastConversation);
        J->SetNumberField(TEXT("overShoulder"),C->Framed);
        J->SetNumberField(TEXT("listenWeightAtExit"),C->Listening);
        J->SetNumberField(TEXT("bodies"),C->Activated);
        J->SetNumberField(TEXT("voice_assets"),C->VoiceCount);
        J->SetNumberField(TEXT("mien_requested"),C->Mien.Requested);
        J->SetNumberField(TEXT("mien_fitted"),C->Mien.Fitted);
        J->SetNumberField(TEXT("visages"),C->Mien.Formed);
        J->SetNumberField(TEXT("visage_updates"),C->Mien.ProfilesSent);
        J->SetNumberField(TEXT("mien_calls"),C->Mien.Calls);
        J->SetNumberField(TEXT("mien_lines"),C->Mien.Lines);
        J->SetNumberField(TEXT("mien_blinks"),C->Mien.Blinks);
        J->SetBoolField(TEXT("mien_courier"),P->Expression.bFace);
        J->SetNumberField(TEXT("mien_glances"),C->Mien.Glances);
        J->SetNumberField(TEXT("mien_updates"),C->Mien.Updates);
        J->SetNumberField(TEXT("mien_unscored"),C->Mien.Unscored);
        J->SetNumberField(TEXT("mien_maxpart"),C->Mien.MaxPart);
        J->SetNumberField(TEXT("mien_size"),C->Mien.Size());
        int32 Movers=0,Changes=0,Speakers=0;
        for(const auto& N:C->Locals)
        {
            if(N.Travel>40)++Movers;
            if(N.StateChanges>1)++Changes;
            if(N.Calls>0)++Speakers;
        }
        J->SetNumberField(TEXT("barrows"),C->Locals.FilterByPredicate([](const FResident& N){return N.Cart.bActive && N.Cart.Left && N.Cart.Right && N.Accessory;}).Num());
        J->SetNumberField(TEXT("moving"),Movers);
        J->SetNumberField(TEXT("gesture_changes"),Changes);
        J->SetNumberField(TEXT("speakers"),Speakers);
        if(C->Traffic)
        {
            J->SetNumberField(TEXT("boats"),C->Traffic->Fleet.Num());
            J->SetNumberField(TEXT("lamps"),C->Traffic->Lit);
            J->SetNumberField(TEXT("tiedSkiffs"),C->Traffic->Fleet.FilterByPredicate([](const auto& B){return B.Painter && B.Hull;}).Num());
            J->SetNumberField(TEXT("lampPool"),C->Traffic->Lights.Num());
            J->SetNumberField(TEXT("rain"),C->Traffic->Rain.FilterByPredicate([](const auto* Item){return Item && Item->IsVisible();}).Num());
            J->SetNumberField(TEXT("wakes"),C->Traffic->Fleet.FilterByPredicate([](const auto& B){return B.Wake!=nullptr;}).Num());
            J->SetNumberField(TEXT("teams"),C->Traffic->Carts.FilterByPredicate([](const auto& Cart){return Cart.Beast && Cart.Left && Cart.Right;}).Num());
            J->SetNumberField(TEXT("passages"),C->Traffic->Passes);
            J->SetNumberField(TEXT("mast_lowered"),C->Traffic->LowMast);
            J->SetNumberField(TEXT("alert_events"),C->Traffic->NearCalls);
        }
    }
    if(GripSamples)
    {
        J->SetNumberField(TEXT("grip_samples"),GripSamples);
        J->SetNumberField(TEXT("wrist_to_bar_mean_cm"),GripSum/GripSamples);
        J->SetNumberField(TEXT("wrist_to_bar_max_cm"),MaxGrip);
        J->SetNumberField(TEXT("turns"),Turns);
        J->SetBoolField(TEXT("yielded"),bStoppedCart);
    }
    J->SetNumberField(TEXT("rain_gear"),P->RainGear.Num());
    J->SetNumberField(TEXT("umbrellas"),P->Crowd?P->Crowd->ParasolCount:0);
    J->SetNumberField(TEXT("umbrellas_in_range"),P->Crowd?P->Crowd->MaxUmbrellas:0);
    if(QuayFrames>0)
    {
        J->SetNumberField(TEXT("quay_samples"),QuayFrames);
        J->SetNumberField(TEXT("quay_hands"),QuayHands);
        J->SetNumberField(TEXT("quay_stops"),QuayStops);
        J->SetNumberField(TEXT("quay_treads"),QuaySteps);
        J->SetNumberField(TEXT("quay_peak_cm"),QuayHandError);
        J->SetNumberField(TEXT("quay_mean_cm"),QuayHandTotal/FMath::Max(1,QuayHands));
        if(!TreadLog.IsEmpty())FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Soles.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }
    if(UmbrellaSamples>0)
    {
        J->SetNumberField(TEXT("umbrella_checks"),UmbrellaSamples);
        J->SetNumberField(TEXT("shaft_gap_cm"),MaxHandGap);
        J->SetNumberField(TEXT("head_joint_clearance_cm"),MinHeadRoom);
        J->SetNumberField(TEXT("shaft_head_radius_cm"),MinPoleGap);
        J->SetNumberField(TEXT("umbrella_vertical"),LowestTilt);
    }
    J->SetBoolField(TEXT("post_available"),P->Mantle!=nullptr || P->Robe!=nullptr);
    J->SetBoolField(TEXT("night_heron"),P->bHeron);
    if(P->Robe)
    {
        J->SetNumberField(TEXT("silk_steps"),P->Robe->Steps);
        J->SetNumberField(TEXT("silk_rebases"),P->Robe->Rebases);
        J->SetNumberField(TEXT("silk_span"),P->Robe->MaxReach);
        J->SetNumberField(TEXT("silk_strain"),P->Robe->MaxStrain);
        J->SetNumberField(TEXT("robe_points"),P->Robe->Surface().Num());
    }
    J->SetBoolField(TEXT("post_worn"),P->bNightPost);
    if(P->Train)
    {
        J->SetNumberField(TEXT("silk_steps"),P->Train->Steps);
        J->SetNumberField(TEXT("silk_rebases"),P->Train->Rebases);
        J->SetNumberField(TEXT("silk_span"),P->Train->MaxReach);
        J->SetNumberField(TEXT("silk_strain"),P->Train->MaxStrain);
    }
    J->SetNumberField(TEXT("post_checks"),CoatChecks);
    J->SetNumberField(TEXT("post_socket_max_cm"),MaxCoatSlip);
    J->SetBoolField(TEXT("post_case"),P->Mantle && P->Mantle->IsMaterialSectionShown(P->RegisterSlot,0));
    J->SetNumberField(TEXT("post_stowed"),StowedFrames);
    J->SetBoolField(TEXT("dusk"),P->Weather && P->Weather->bEvening);
    J->SetBoolField(TEXT("pass"),bPassed);
    J->SetStringField(TEXT("result"),Why);
    J->SetStringField(TEXT("utc"),FDateTime::UtcNow().ToIso8601());
    J->SetStringField(TEXT("position_cm"),F.ToCompactString());
    J->SetBoolField(TEXT("null_rhi"),GUsingNullRHI);
    J->SetNumberField(TEXT("metres"),Distance/100);
    J->SetNumberField(TEXT("seconds"),Seconds);
    J->SetNumberField(TEXT("apex_m"),MaxHeight/100);
    J->SetNumberField(TEXT("prints"),P->Prints);
    J->SetNumberField(TEXT("completed"),Index);
    J->SetNumberField(TEXT("marks"),TestCount?TestCount:Route.Num());
    J->SetNumberField(TEXT("resets"),P->Resets-StartResets);
    J->SetNumberField(TEXT("blocked"),P->Blocked);
    J->SetNumberField(TEXT("climbs"),P->Climbs);
    J->SetNumberField(TEXT("vaults"),P->Vaults);
    J->SetNumberField(TEXT("tea"),P->Servings);
    if(P->Crowd && P->Crowd->Court)
    {
        const auto& Court=*P->Crowd->Court;
        J->SetNumberField(TEXT("matches"),Court.Matches);
        J->SetNumberField(TEXT("cuju_goals"),Court.Goals);
        J->SetNumberField(TEXT("net_rebounds"),Court.Bounces);
        J->SetNumberField(TEXT("tallies"),Court.Tally);
        J->SetNumberField(TEXT("silks"),Court.ScoreSilks);
        J->SetNumberField(TEXT("volleys"),Court.Toes);
        J->SetNumberField(TEXT("ball_speed_limit_seen"),Court.MaxStep);
    }
    if(P->RiverLights)
    {
        auto& Wall=*P->RiverLights;
        J->SetNumberField(TEXT("fish_rigs"),Wall.Carp.Num());
        J->SetNumberField(TEXT("shadow_rig"),Wall.Shadows.bInstalled?Wall.Shadows.Parts.Num():0);
        J->SetNumberField(TEXT("shadow_plays"),P->ShadowPlays);
        J->SetNumberField(TEXT("carp_salutes"),Wall.Encores);
        J->SetNumberField(TEXT("max_silk_gap_cm"),Wall.MaxKnotError);
        J->SetNumberField(TEXT("max_silk_draw_cm"),Wall.MaxDraw);
    }
    J->SetNumberField(TEXT("festival_input"),KeyTaps);
    J->SetNumberField(TEXT("shot_foot_error_cm"),MaxShoe);
    J->SetNumberField(TEXT("shot_samples"),Measured);
    J->SetNumberField(TEXT("shows"),P->Programmes);
    J->SetNumberField(TEXT("left_early"),P->Intervals);
    J->SetNumberField(TEXT("programme_samples"),SeenPlays.Num());
    if(bStory)
    {
        J->SetNumberField(TEXT("shadow_samples"),SeenShadows.Num());
        J->SetNumberField(TEXT("shadow_beats"),StoryBeats);
        J->SetNumberField(TEXT("rivetGapCm"),StoryHinges);
        J->SetNumberField(TEXT("peakHeight"),StoryHeight);
        J->SetNumberField(TEXT("openJoints"),StoryScales);
    }
    if(bMainShow && P->Crowd && P->Crowd->Revels)
    {
        auto& A=*P->Crowd->Revels;
        J->SetNumberField(TEXT("drums"),A.DrumHits);
        J->SetNumberField(TEXT("fire_cues"),A.Flares);
        J->SetNumberField(TEXT("high_turns"),A.FullTurns);
    }
    if(auto* Ferry=P->Passage.Get())
    {
        J->SetNumberField(TEXT("ferryDeckStarts"),Ferry->DeckStarts);
        J->SetNumberField(TEXT("ferryRampStarts"),Ferry->RampStarts);
        J->SetNumberField(TEXT("ferryPilot"),Ferry->StrokeFrames);
        J->SetNumberField(TEXT("ferryGreetings"),Ferry->Hails);
        J->SetNumberField(TEXT("ferryCrossings"),Ferry->Trips);
        J->SetNumberField(TEXT("ferrySignals"),Ferry->Signals);
        J->SetNumberField(TEXT("ferryAborts"),Ferry->Aborts);
        J->SetNumberField(TEXT("ferryArrivals"),Ferry->Arrivals);
        J->SetNumberField(TEXT("ferryMaxDelay"),Ferry->MaxDelay);
        J->SetNumberField(TEXT("ferryClose_cm"),Ferry->Closest);
        J->SetNumberField(TEXT("ferryBank_cm"),Ferry->MinQuay);
    }
    if(P->Crowd)
    {
        J->SetNumberField(TEXT("pourFrames"),P->Crowd->PourFrames);
        J->SetNumberField(TEXT("sipFrames"),P->Crowd->SipFrames);
    }
    if(const auto* PC=Cast<ARiverController>(P->Controller))
    {
        J->SetNumberField(TEXT("umbrellas_screened"),PC->CutStarts);
        J->SetNumberField(TEXT("canopy_frames"),PC->CutFrames);
    }
    J->SetNumberField(TEXT("jumps"),P->Springs);
    J->SetBoolField(TEXT("surveyed"),P->bSurveyed);
    KingfisherData(*J);
    if(const auto* G=FRiverGrain::Find(*P))
    {
        J->SetBoolField(TEXT("grain"),G->bReady);
        J->SetBoolField(TEXT("grain_grey"),G->bBlocks);
        J->SetBoolField(TEXT("guided"),G->bGuided);
        J->SetNumberField(TEXT("voyages"),G->Tours);
        J->SetNumberField(TEXT("arrived"),G->Arrived);
        J->SetNumberField(TEXT("quit_rail"),G->Left);
        J->SetNumberField(TEXT("pressed"),G->Braced);
        J->SetNumberField(TEXT("at_rest"),G->Stops);
        J->SetNumberField(TEXT("through"),G->Clear);
        J->SetNumberField(TEXT("lowered"),G->Down);
        J->SetNumberField(TEXT("reopen"),G->Reopened);
        J->SetNumberField(TEXT("brace_cm"),G->Contact);
        J->SetNumberField(TEXT("stave_cm"),G->PoleLength);
        J->SetNumberField(TEXT("drift_cm"),G->Still);
        J->SetNumberField(TEXT("mast_error"),G->Slip);
        J->SetNumberField(TEXT("cloth_leaves"),G->Leaves.Num());
        J->SetNumberField(TEXT("cloth_samples"),G->RigSamples);
        J->SetNumberField(TEXT("hem_gap_cm"),G->Seam);
        J->SetNumberField(TEXT("pike_tip_cm"),G->CapSlip);
        J->SetNumberField(TEXT("pole_grips"),G->Hands[0]);
        J->SetNumberField(TEXT("pole_gap_cm"),G->Grip[0]);
        J->SetNumberField(TEXT("pole_span_cm"),G->Spread);
        J->SetNumberField(TEXT("wheel_grips"),G->Hands[1]);
        J->SetNumberField(TEXT("wheel_gap_cm"),G->Grip[1]);
        J->SetNumberField(TEXT("peg_fits"),G->LockedPegs);
        J->SetNumberField(TEXT("peg_gap_cm"),G->PegGap);
        J->SetNumberField(TEXT("hails"),G->LinesPlayed);
        J->SetNumberField(TEXT("grain_score"),G->Stems);
        J->SetNumberField(TEXT("grain_reads"),G->DirectedReads);
        J->SetNumberField(TEXT("river_plates"),G->Plates.Num());
        J->SetNumberField(TEXT("boat_lights"),G->Lamps);
        J->SetNumberField(TEXT("wake_at_rest"),G->WakeRest);
        J->SetNumberField(TEXT("wake_trail"),G->Residual);
        J->SetNumberField(TEXT("wake_fast"),G->FastWash);
        J->SetNumberField(TEXT("wake_count"),G->Lane?G->Lane->Streams:0);
        J->SetNumberField(TEXT("camera_mask"),double(G->Seen));
    }
    if(auto* L=P->Mountain.Get())
    {
        J->SetBoolField(TEXT("mountain"),L->bBuilt);
        J->SetBoolField(TEXT("still"),L->Quiet());
        J->SetNumberField(TEXT("cups"),L->Count());
        J->SetNumberField(TEXT("mountain_shows"),L->Shows);
        J->SetNumberField(TEXT("shows_started"),L->Starts);
        J->SetNumberField(TEXT("detached"),L->Walks);
        J->SetNumberField(TEXT("stopped"),L->Skips);
        J->SetNumberField(TEXT("valves"),L->FullGates);
        J->SetNumberField(TEXT("arrivals"),L->FullPools);
        J->SetNumberField(TEXT("music"),L->SoundStarts);
        J->SetNumberField(TEXT("market_shows"),L->MarketStarts);
        J->SetNumberField(TEXT("guided_stems"),L->FocusedStems);
        J->SetNumberField(TEXT("feast_frames"),Frame);
        for(int I=0;I<2;++I)
        {
            const FString Side=I?TEXT("jade_"):TEXT("copper_");
            J->SetNumberField(Side+TEXT("start"),L->FirstDrop[I]);
            J->SetNumberField(Side+TEXT("end"),L->FinalDrop[I]);
            J->SetNumberField(Side+TEXT("palm_cm"),L->PalmError[I]);
            J->SetNumberField(Side+TEXT("grip_cm"),L->GripError[I]);
            J->SetNumberField(Side+TEXT("hands"),L->PalmTests[I]);
            J->SetNumberField(Side+TEXT("grips"),L->LoadedTests[I]);
        }
    }
    if(auto* W=P->Lookout.Get())
    {
        J->SetBoolField(TEXT("tackle"),W->bBuilt);
        J->SetNumberField(TEXT("bell"),W->Bells);
        J->SetNumberField(TEXT("strike_cm"),W->StrikeOffset);
        J->SetNumberField(TEXT("hangers_cm"),W->HangError);
        J->SetNumberField(TEXT("watch_surveys"),W->Surveys);
        J->SetNumberField(TEXT("cable_sounds"),W->Sounds);
        J->SetNumberField(TEXT("rides"),W->Descents);
        J->SetNumberField(TEXT("returns"),W->Returns);
        J->SetNumberField(TEXT("grips"),W->HandSamples);
        J->SetNumberField(TEXT("grip_cm"),W->HandError);
        J->SetNumberField(TEXT("fall_cm"),W->MaxError);
        J->SetNumberField(TEXT("clear_cm"),W->MinSpace);
        J->SetNumberField(TEXT("peak_ms"),W->PeakSpeed*.01);
    }
    J->SetBoolField(TEXT("dove"),P->bDove);
    if(P->RiverLights)
    {
        J->SetNumberField(TEXT("offerings"),P->RiverLights->Count);
        J->SetNumberField(TEXT("votive_samples"),VotiveSamples);
        J->SetNumberField(TEXT("votive_max_cm"),VotiveError);
        J->SetNumberField(TEXT("votive_mean_cm"),VotiveTotal/FMath::Max(1,VotiveSamples));
        J->SetNumberField(TEXT("rippleAssets"),P->RiverLights->Landings.FilterByPredicate([](const auto& L){return L.Ring && L.Wave;}).Num());
        J->SetNumberField(TEXT("splashes"),P->RiverLights->Landings.FilterByPredicate([](const auto& L){return L.bContact;}).Num());
        J->SetNumberField(TEXT("stairs"),P->RiverLights->Landings.Num());
        const auto& W=P->RiverLights->Wings;
        J->SetBoolField(TEXT("seededLamps"),false);
        J->SetNumberField(TEXT("cranePlays"),W.Plays);
        J->SetNumberField(TEXT("craneEnds"),W.Endings);
        J->SetNumberField(TEXT("craneExits"),W.Exits);
        J->SetNumberField(TEXT("craneShots"),W.BeatMask);
        J->SetNumberField(TEXT("craneCount"),W.Seen);
        J->SetNumberField(TEXT("craneFrames"),W.PoseTicks);
        J->SetNumberField(TEXT("craneScore"),W.CueCount);
        J->SetNumberField(TEXT("ribbon"),W.Shine);
    }
    J->SetArrayField(TEXT("visited"),Visits);
    if(!FrameDurations.IsEmpty())
    {
        FrameDurations.Sort();
        J->SetNumberField(TEXT("timed_frames"),FrameDurations.Num());
        J->SetNumberField(TEXT("p99_ms"),1000*FrameDurations[int(FrameDurations.Num()*.99)]);
        J->SetNumberField(TEXT("max_ms"),1000*FrameDurations.Last());
        J->SetNumberField(TEXT("p50_ms"),1000*FrameDurations[FrameDurations.Num()/2]);
        J->SetNumberField(TEXT("p95_ms"),1000*FrameDurations[int(FrameDurations.Num()*.95)]);
    }
    // Write per-route metrics last. Never report a successful check if a
    // common statistic would silently replace one of its measurements.
    for(const auto& Metric:Traits)
    {
        if(J->HasField(Metric.Key))
        {
            UE_LOG(LogTemp,Error,TEXT("BIAN %s duplicate metric %s"),*Name,*Metric.Key);
            bPassed=false;
            J->SetStringField(TEXT("duplicate_metric"),Metric.Key);
            J->SetBoolField(TEXT("pass"),false);
            continue;
        }
        J->SetNumberField(Metric.Key,Metric.Value);
    }
    FString Str;
    FJsonSerializer::Serialize(J,TJsonWriterFactory<>::Create(&Str));
    FFileHelper::SaveStringToFile(Str,*(RootFolder/TEXT("report.json")));
    UE_LOG(LogTemp,Display,TEXT("BIAN %s %s index=%d %.2f m %.2f s %s"),*Name,bPassed?TEXT("PASS"):TEXT("FAIL"),Index,Distance*.01,Seconds,*Why);
    UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(P->GetController()),EQuitPreference::Quit,false);
}

void ARiverProbe::SamplePace(float Dt)
{
    const double Now=FPlatformTime::Seconds();
    if(PaceRow==0){PaceEpoch=Now;PriorTick=Now;}
    ++PaceRow;
    const auto* PC=Cast<APlayerController>(P->GetController());
    const APlayerCameraManager* CM=PC ? PC->PlayerCameraManager.Get() : nullptr;
    const FVector At=P->GetActorLocation();
    const FVector Cam=CM ? CM->GetCameraLocation() : FVector::ZeroVector;
    const FRotator R=CM ? CM->GetCameraRotation() : FRotator::ZeroRotator;
    const int32 Pending=GUsingNullRHI ? 0 : int32(FShaderPipelineCache::NumPrecompilesRemaining());
    PaceCSV.Appendf(TEXT("%d,%.6f,%.4f,%.4f,%.5f,%d,%d,%d,%d,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.3f,%.3f,%.3f,%s,%d\n"),
        PaceRow,Now-PaceEpoch,(Now-PriorTick)*1000.,Dt*1000.,Seconds,Index,P->bTitle?1:0,Pending,int32(P->Mode),
        At.X,At.Y,At.Z,Cam.X,Cam.Y,Cam.Z,R.Pitch,R.Yaw,CM ? CM->GetFOVAngle() : 0.f,*RecentPlate,PlateRow<0?-1:PaceRow-PlateRow);
    PriorTick=Now;
}

void ARiverProbe::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!P || bStop)return;
    if(bObservePace) SamplePace(Dt);
    // Advance the deterministic mixer for all routes, including the
    // street, household and open-water checks which return early.
    if(bOfflineMix) UpdateMix(Dt);
#if WITH_EDITOR
    if(Name.StartsWith(TEXT("facade"))){FacadeChecks(Dt);return;}
#endif
    if(FParse::Param(FCommandLine::Get(),TEXT("StreetBones")) && P->Crowd)
    {
        float Radius=1220.f;
        FParse::Value(FCommandLine::Get(),TEXT("StreetRadius="),Radius);
        const auto Focus=P->GetActorLocation();
        for(auto& N:P->Crowd->Locals)
        {
            if(!N.Body || !N.Motion || !N.Motion->bFlow || !N.Body->IsVisible() ||
               N.Serial<=0 || N.Serial>222 || N.Boat>=0 ||
               FVector::DistSquared(N.Body->GetComponentLocation(),Focus)>FMath::Square(Radius)) continue;
            SampleBody(N.Body,Dt,N.Serial);
        }
    }

#if WITH_EDITOR
    // These close cameras are scripted from the first tick, before the
    // normal title warm-up. Finish deferred character materials in place
    // without advancing the scripted clock. Keep cold launches and title
    // tests on the same readiness path as interactive play.
    if(!GUsingNullRHI && !P->bTitle && Frame<=9 && Frame>0 &&
       !FParse::Param(FCommandLine::Get(),TEXT("RiverColdStart")) &&
       (Name.StartsWith(TEXT("echo")) || Name.StartsWith(TEXT("house")) || Name.StartsWith(TEXT("booth")) || Name.StartsWith(TEXT("yard")) ||
        Name.StartsWith(TEXT("heron")) || Name.Contains(TEXT("Overture"))))
    {
        auto& Manager=FAssetCompilingManager::Get();
        if(Manager.GetNumRemainingAssets()>0)Manager.FinishAllCompilation();
    }
#endif
    if(Name.StartsWith(TEXT("echo"))){BreezeVisit(Dt);return;}
    if(Name.StartsWith(TEXT("house"))){Households(Dt);return;}
    if(Name.StartsWith(TEXT("booth"))){MarketGames(Dt);return;}
    if(Name.StartsWith(TEXT("yard"))){Courtyard(Dt);return;}
    if(Name.StartsWith(TEXT("brush"))){ViewScroll(Dt);return;}
    if(Name.StartsWith(TEXT("gazette"))){StreetBook(Dt);return;}
    if(!WetCSV.IsEmpty()){Channel(Dt);return;}
    if(!Name.StartsWith(TEXT("stride")) && (bSampleSeams || FParse::Param(FCommandLine::Get(),TEXT("RiverBones"))))SampleBody(P->GetMesh(),Dt);
    if(Name.StartsWith(TEXT("heron")))
    {
        // These checks return before the legacy walk's warmup and timing.
        // Keep the title in FrameTimes.csv but out of the route quantiles.
        if(bObservePace && (ActiveFrom || (!P->bTitle && PaceRow>1)))
        {
            if(!ActiveFrom)ActiveFrom=PaceRow;
            FrameDurations.Add(Dt);
        }
        HeronShow(Dt);return;
    }
    const bool StageInspection=Name.Contains(TEXT("SilkClose")) || Name.Contains(TEXT("Baton"));
    if(Inspection && StageInspection && P->Mode!=ERunnerMove::Watch)
    {
        auto* PC=CastChecked<APlayerController>(P->GetController());
        PC->SetViewTarget(P);
        PC->bAutoManageActiveCameraTarget=true;
        Inspection->Destroy();
        Inspection=nullptr;
    }
    if(Name.Contains(TEXT("SilkHands")) && P->Mode==ERunnerMove::Watch && P->Crowd && P->Crowd->Revels)
    {
        if(const auto* Dancer=P->Crowd->Revels->Get(143);Dancer && Dancer->Body)
            SampleBody(Dancer->Body,Dt,143);
#if !UE_BUILD_SHIPPING
        if(bSampleRibbons && !SampleRibbons(Dt))
        {
            Finish(false,TEXT("Missing stage silk"));
            return;
        }
#endif
    }
    if(Name.StartsWith(TEXT("stride"))){ Runway(Dt);return; }
    if(Name.Contains(TEXT("ShadeStill")) && P->Crowd)
    {
        auto* PC=CastChecked<ARiverController>(P->GetController());
        if(SightHold || (PC->Shielded.Contains(44) && PC->CutFrames>=14))
        {
            auto* Who=P->Crowd->Locals.FindByPredicate([](const FResident& N){return N.Serial==44;});
            if(!Who || !Who->Accessory || !Who->Body){Finish(false,TEXT("No umbrella"));return;}
            if(!SightHold)
            {
                P->Crowd->SetActorTickEnabled(false);
                Who->Body->SetComponentTickEnabled(false);
                P->GetMesh()->SetComponentTickEnabled(false);
                P->GetCharacterMovement()->StopMovementImmediately();
                P->SetActorTickEnabled(false);
                P->Boom->SetComponentTickEnabled(false);
            }
            ++SightHold;
            if(SightHold==4)
            {
                FixedCanopy=Who->Accessory->GetComponentTransform();
                FixedEye=PC->PlayerCameraManager->GetCameraLocation();
                PC->bRevealShield=true;
            }
            if(SightHold==29)Snap(TEXT("Covered"));
            if(SightHold==32)PC->bRevealShield=false;
            if(SightHold==59)Snap(TEXT("Clear"));
            if(SightHold==65)
            {
                const bool bSame=FixedCanopy.Equals(Who->Accessory->GetComponentTransform(),.001)
                    && FixedEye.Equals(PC->PlayerCameraManager->GetCameraLocation(),.001)
                    && PC->Shielded.Contains(44) && Who->Accessory->IsVisible();
                Finish(bSame,bSame?TEXT("Same eye and umbrella"):TEXT("Sightline changed"));
            }
            return;
        }
        if(Index>=7){Finish(false,TEXT("Umbrella missed"));return;}
    }
    if(Name.Contains(TEXT("ShadeGate")))
    {
        const auto* PC=Cast<ARiverController>(P->GetController());
        if(PC && PC->CutFrames>0 && !PC->Shielded.IsEmpty() && PC->CutFrames%6==2)
        {
            const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
            for(const auto& N:P->Crowd->Locals)
            {
                if(!PC->Shielded.Contains(N.Serial) || !N.Accessory)continue;
                const FVector F=N.Accessory->GetComponentTransform().InverseTransformPosition(Eye);
                const auto Ch=FString::Printf(TEXT("Block%03d"),PC->CutFrames);
                UE_LOG(LogTemp,Display,TEXT("BIAN blocked %s %s eye %.2f,%.2f,%.2f local %.2f,%.2f,%.2f"),
                       *Ch,*N.Key,Eye.X,Eye.Y,Eye.Z,F.X,F.Y,F.Z);
                Snap(Ch);break;
            }
        }
    }
    if(Inspection && Name.StartsWith(TEXT("studyFaces"))){Portraits(Dt);return;}
    if(Inspection && Name.StartsWith(TEXT("barrow"))){MarketTest(Dt);return;}
    if(Inspection && Name.StartsWith(TEXT("parasol"))){PaperCheck(Dt);return;}
    if(Inspection && Name.StartsWith(TEXT("quayCast"))){LandingCheck(Dt);return;}
    if(Inspection && !StageInspection &&
       !FParse::Param(FCommandLine::Get(),TEXT("KneelStudy"))){Study(Dt);return;}
    const FVector Pos=P->GetActorLocation();
    auto* C=P->GetCharacterMovement();
    if(!bReady)
    {
        if(P->bTitle)
        {
            if(P->TitleTime>.88f && Frame==0){Snap(TEXT("Title"));++Frame;}
            else if (P->TitleFade>.44f && Frame==1){Snap(TEXT("Dissolve"));++Frame;}
            return;
        }
        // Wait for the editor to finish rebuilding revised shaders before a timed input run.
#if WITH_EDITOR
        if(!GUsingNullRHI && FAssetCompilingManager::Get().GetNumRemainingAssets()>0 && WarmWait<45.f)
        {
            WarmWait+=FMath::Min(Dt,.10f);
            return;
        }
#endif
        AfterStart+=Dt;
        if(AfterStart < (GUsingNullRHI?.5f:4.f) || !C->IsMovingOnGround())
        {
            if(AfterStart>20)Finish(false,TEXT("No valid floor at start"));
            return;
        }
        Last=Pos; bReady=true;
        ActiveFrom=PaceRow;
    }
    Seconds+=Dt;
    if(bShotLastFrame)
    {
        LastShotDt=Dt;
        PeakShotDt=FMath::Max(PeakShotDt,LastShotDt);
        bShotLastFrame=false;
    }
    FrameDurations.Add(Dt);
    MaxHeight=FMath::Max(MaxHeight,float(Pos.Z-90));
    if(P->Mantle)
    {
        if(!P->bRegisterShown && !P->Mantle->IsMaterialSectionShown(P->RegisterSlot,0))++StowedFrames;
        if(P->bNightPost && FrameDurations.Num()%11==2)
        {
            static const FName Joints[]={TEXT("spine_03"),TEXT("lowerarm_l"),TEXT("calf_r"),TEXT("thigh_l")};
            for(FName Socket:Joints)
            {
                const FVector Here=P->Mantle->GetSocketLocation(Socket);
                const FVector Body=P->GetMesh()->GetSocketLocation(Socket);
                MaxCoatSlip=FMath::Max(MaxCoatSlip,float(FVector::Dist(Here,Body)));
                ++CoatChecks;
            }
        }
    }
    if(Name.StartsWith(TEXT("cameraCoat"))){CoatInputs(Dt);return;}
    if(Name.StartsWith(TEXT("input"))){Controls(Dt);return;}
    if(Name.StartsWith(TEXT("voices"))){Conversations(Dt);return;}
    if(Name.StartsWith(TEXT("camera"))){FrameInputs(Dt);return;}
    if(PendingKey)FestivalInput(-PendingKey);
    if(ExitDelay<0)Distance+=FVector::Dist(Pos,Last);
    Last=Pos;
    if(Name.Contains(TEXT("Reset")) && Interrupt(Dt))return;
    if(P->Resets!=StartResets || P->Blocked!=0){Finish(false,TEXT("Unexpected recovery or blocked sweep"));return;}
    if(!Route.IsValidIndex(Index))
    {
        HaltTime+=Dt;
        if(HaltTime<.6)return;
        if(Name.StartsWith(TEXT("grain")))
        {
            const auto* G=FRiverGrain::Find(*P);
            const int32 Trips=Name.Contains(TEXT("Again"))?2:1;
            const bool Early=Name.Contains(TEXT("Skip")) || Name.Contains(TEXT("Roam"));
            if(!G || !G->bReady || G->bGuided || G->Tours!=Trips || G->Arrived+G->Left!=Trips || G->Left!=int(Early))
            {Finish(false,TEXT("No grain boat at the rail"));return;}
            if(!G->bBlocks && (G->Leaves.Num()!=16 || G->RigSamples<60 || G->Seam>.014 || G->CapSlip>.12))
            {Finish(false,TEXT("Disconnected cloth or pole"));return;}
            if(!G->bBlocks && (G->Hands[0]<120 || G->Hands[1]<120 || G->LockedPegs<40 ||
                G->Grip[0]>1.6 || G->Grip[1]>1.9 || G->PegGap>1.6 || G->Spread>6. || (!Early && (G->LinesPlayed!=6 || G->DirectedReads!=3 || G->Plates.Num()!=17 || G->Seen!=131071u))))
            {Finish(false,TEXT("Crew contact or missing cue"));return;}
            if(!Early && (G->Braced<66 || G->Stops<88 || G->Clear<60 || G->Down<150 || G->Reopened<29 ||
                G->Contact>.18 || G->PoleLength>.12 || G->Still>.05 || G->Slip>.0002))
            {Finish(false,TEXT("Failed stave or folding spar check"));return;}
        }
        if(Name.StartsWith(TEXT("halcyon")) && !KingfisherPass())
        {Finish(false,TEXT("Incomplete water performance"));return;}
        bool bSprings=true;
        if(Name.StartsWith(TEXT("mountain")) && Name.Contains(TEXT("Show")))
        {
            const auto* L=P->Mountain.Get();
            bSprings=L && L->bBuilt && L->Count()==48 && L->Starts==1 && (!Name.Contains(TEXT("Mix")) || (L->FocusedStems==3 && L->SoundStarts==3*(L->Starts+L->MarketStarts)));
            if(bSprings)
            {
                if(Name.Contains(TEXT("Skip")))bSprings=L->Quiet() && L->Skips==1 && !L->Shows;
                else if(Name.Contains(TEXT("Roam")))bSprings=L->Walks==1 && (L->Playing() || L->Shows==1) && !L->Watching();
                else
                {
                    bSprings=L->Quiet() && L->Shows==1 && L->FullGates==12 && L->FullPools==12 && Frame==36;
                    for(int I=0;I<2;++I)
                    {
                        const double Start=LanternScore::Gates[I].Begin+LanternScore::Flight;
                        const double End=29.726+LanternScore::Flight;
                        bSprings=bSprings && L->FirstDrop[I]>=Start && L->FirstDrop[I]<Start+.091 &&
                             L->FinalDrop[I]<=End && L->FinalDrop[I]>End-.091 &&
                             L->PalmTests[I]>335 && L->LoadedTests[I]>153 && L->GripError[I]<1. && L->PalmError[I]<1.7;
                    }
                }
            }
        }
        const bool bFerry=!Name.StartsWith(TEXT("ferry")) || (P->Passage && P->Passage->bReady && P->Passage->Closest>12 && P->Passage->StrokeFrames>10 &&
               P->Passage->MinQuay>12 && P->Passage->Phase==EPuntPhase::Alongside &&
               (!Name.Contains(TEXT("Ramp")) || (P->Passage->RampStarts>0 && P->Passage->RampStarts==P->Passage->Boardings)) &&
               (!Name.Contains(TEXT("Deck")) || (P->Passage->DeckStarts>0 && P->Passage->DeckStarts==P->Passage->Boardings)) &&
               P->Passage->Trips==(Name.Contains(TEXT("Abort"))?0:(Name.Contains(TEXT("One")) || Name.Contains(TEXT("Call"))?1:2)) &&
               P->Passage->Aborts==int(Name.Contains(TEXT("Abort"))) && P->Passage->Signals==int(Name.Contains(TEXT("Call"))));
        const bool bKite=!Name.StartsWith(TEXT("paperKite")) || (P->KiteTransfers==2 && P->Swallow==ESwallow::Safe &&
            (Name.Contains(TEXT("Find")) || P->bAdvised) && P->Crowd && P->Crowd->LastReply==TEXT("Repaired"));
        const auto* M=P->Mill.Get();
        const bool bFlow=Name.Contains(TEXT("Flow"));
        const bool bMill=!Name.StartsWith(TEXT("dyerMill")) || (M && M->Ready() &&
            M->BoatTicks>60 && M->BerthError<.1 && M->Heave>1. && M->Latches==(bFlow?1:2) && M->bOpen==bFlow && (bFlow?M->Current>.95f:M->Current<.17f) &&
            M->Roll+M->Turns*360.f>120.f && !M->bEngaged &&
            FMath::Abs(M->Gate->GetComponentLocation().Z-(bFlow?162.8:76.8))<.12 &&
            FMath::Abs(M->Handle->GetComponentLocation().Z-164.5)<.12 &&
            FMath::Abs(M->Rope->GetComponentScale().Z-(bFlow?15.6/101.6:1.))<.001);
        const bool bAsk=!Name.StartsWith(TEXT("dyerMillFlowAsk")) ||
            (MillCalls==TEXT("B128/ColdVat B131/ B133/FinishBlue B128/FreshBlue ") &&
             M && M->bSent && M->bThanked && !P->Bookmark && P->Crowd && P->Crowd->LastReply==TEXT("FreshBlue"));
        const bool bMooring=!Name.Contains(TEXT("Mooring")) || (P->Crowd && P->Crowd->Duets==14 &&
            (Name.Contains(TEXT("Leave"))?P->Crowd->Abandoned>0:(P->Crowd->Answers>0 && P->Crowd->LastPair==TEXT("B135/B136"))));
        const bool bWatched=!bProgramme || (P->Seat==0 && !P->IsHidden() &&
            (Name.Contains(TEXT("Abort"))?P->Intervals==int32(bMainShow)+int32(bStory) && !P->Programmes:
             P->Programmes==int32(bMainShow)+int32(bStory) && (!bMainShow || CuesSeen>=17) && (!bStory || StoryBeats==30)));
        if(Name.StartsWith(TEXT("quayWorkHold")) && P->Crowd)
        {
            auto* N=P->Crowd->Locals.FindByPredicate([](const auto& R){return R.Serial==193;});
            if(!N || !N->Waits || N->Resumed!=N->Waits || N->WorkPause<.91 || N->WorkRate<.69f)
            {Finish(false,TEXT("The porter did not resume"));return;}
        }
        if(Name.StartsWith(TEXT("riverwalk")))
        {
            if(!P->RiverLights){Finish(false,TEXT("No landings"));return;}
            const auto& W=P->RiverLights->Wings;
            if(W.Plays!=1+int32(Name.Contains(TEXT("Encore"))) || W.Endings<1 || W.Endings>W.Plays || W.Exits!=W.Plays ||
               W.BeatMask!=255 || W.bVisible || W.bWatching || W.Seen!=20 || W.Shine!=108 || W.PoseTicks<200)
            {Finish(false,TEXT("The lamp flight did not complete"));return;}
        }
        const bool bOutcome=CourtResult() && bWatched && !Name.Contains(TEXT("Reset")) && bMooring && bAsk && bMill && bKite && bFerry && (!Name.StartsWith(TEXT("rise"))||(P->bSurveyed && P->bDove && Traits.FindRef(TEXT("charted"))==1. && Traits.FindRef(TEXT("buried"))>=2. && P->Chaff.IsEmpty()))
                         && (!Name.StartsWith(TEXT("riverwalk"))||(P->RiverLights && P->RiverLights->Count==((Name.StartsWith(TEXT("riverwalkOne")) || Name.StartsWith(TEXT("riverwalkFlight")))?1:4)))
                         && (!Name.Contains(TEXT("Tea"))||P->Servings==(Name.Contains(TEXT("Skip"))?0:1))
                         && (!Name.StartsWith(TEXT("paper"))||MaxHeight>(Name.Contains(TEXT("Fly"))?694:533))
                         && (!Name.StartsWith(TEXT("mountain"))||(bSprings && !P->Springs && !P->Climbs &&
                              (Name.Contains(TEXT("Steps"))?MaxHeight>=490:MaxHeight<486)))
                         && (!Name.StartsWith(TEXT("watch"))||(MaxHeight>=1363 &&
                              P->Climbs==(Name.StartsWith(TEXT("watchStairs"))?0:5) &&
                              P->Springs==(Name.StartsWith(TEXT("watchStairs"))?0:3)+(Name.Contains(TEXT("Tile"))?1:0)))
                         && (!Name.StartsWith(TEXT("roof"))||(P->Climbs==3 && P->Springs==2))
                         && (!Name.StartsWith(TEXT("ridge"))||(P->Climbs==3 && P->Springs==3 && MaxHeight>=650))
                         && (!Name.StartsWith(TEXT("vault"))||P->Vaults==1)
                         && (!Name.StartsWith(TEXT("paperTalk"))||(P->Crowd && P->Crowd->Requests==1 && P->Crowd->LastConversation==TEXT("B117") && P->Crowd->Framed==1 && P->Crowd->Listening<.001f))
                         && (!Name.StartsWith(TEXT("watch")) || !Name.Contains(TEXT("Line")) ||
                              (P->Lookout && P->Lookout->Bells==1 && P->Lookout->Surveys==1 && P->Lookout->Descents==1 &&
                               P->Lookout->MaxError<1. && P->Lookout->PeakSpeed>950. && P->Lookout->Returns==1 && P->Lookout->HandSamples>90 &&
                               P->Lookout->HandError<.39 && P->Lookout->MinSpace>185. && WatchFrame==12 && CableFrame==12 &&
                               (!Name.Contains(TEXT("Ready")) || (P->Lookout->bBuilt && P->Lookout->Sounds==2 && P->Lookout->StrikeOffset>=0. &&
                               P->Lookout->StrikeOffset<.02 && P->Lookout->HangError<.01))))
                         && (!Name.StartsWith(TEXT("guidePages")) || (P->ChartPage==FRiverScroll::Vista(FRiverScroll::Views-1) && P->Bookmark==FRiverScroll::Vista(0) && !P->bMap))
                         && (!Name.StartsWith(TEXT("visit"))||(P->Crowd && P->Crowd->Requests==2));
        Finish(bOutcome,bOutcome?TEXT("Continuous route"):TEXT("Missing action"));return;
    }
    auto& Mark=Route[Index];
    // Include the two short spells of free control between shots. End the
    // lens measurement before the driver turns to look back at the cable.
    if(Dt>0.f && (Mark.Action==TEXT("slide") ||
        (Mark.Action==TEXT("ring") && P->MoveTime>.183 && bIssued) ||
        (Mark.Label==TEXT("Stand") && Name.StartsWith(TEXT("watch")))))
    {
        const auto* Player=Cast<APlayerController>(P->GetController());
        if(const auto* Camera=Player?Player->PlayerCameraManager.Get():nullptr)
        {
            const auto& Prev=Camera->GetLastFrameCameraCacheView();
            const auto& Now=Camera->GetCameraCacheView();
            const double Rate=FMath::RadiansToDegrees(Now.Rotation.Quaternion().AngularDistance(Prev.Rotation.Quaternion()))/Dt;
            const double Pace=FVector::Dist(Prev.Location,Now.Location)/Dt*.01;
            const bool Bell=Mark.Action==TEXT("ring");
            const bool Boarding=Mark.Action==TEXT("slide") && P->MoveTime<1.096;
            Trait(TEXT("outlook_frames"));
            Peak(Bell?TEXT("bell_pan"):Boarding?TEXT("grip_pan"):TEXT("cable_pan"),Rate);
            Peak(Bell?TEXT("bell_metres"):Boarding?TEXT("grip_metres"):TEXT("cable_metres"),Pace);
            if(Rate>152. || Pace>24.9)Trait(TEXT("outlook_cut"));
        }
    }
    MarkSeconds+=Dt;
    if(Mark.Action==TEXT("dive") && bIssued && Name.StartsWith(TEXT("rise")))
    {
        const bool Air=P->Mode==ERunnerMove::Dive;
        const double Time=Air?P->MoveTime-100./60.:P->MoveTime;
        const auto* Mesh=P->GetMesh();
        if(const auto* Camera=CastChecked<APlayerController>(P->GetController())->PlayerCameraManager.Get())
        {
            const auto& Live=Camera->GetCameraCacheView();
            if(WindowCSV.IsEmpty())WindowCSV=TEXT("index,clock,fov,pitch,yaw,roll,x,y,z,active,head,hip,palm_l,palm_r,ankle_l,ankle_r,thigh_l,knee_l,straw\n");
            WindowCSV+=FString::Printf(TEXT("0,%.6f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%d"),
                Time,double(Live.FOV),Live.Rotation.Pitch,Live.Rotation.Yaw,Live.Rotation.Roll,
                Live.Location.X*.01,Live.Location.Y*.01,Live.Location.Z*.01,int32(Air));
            for(const FName Bone: {FName("Head"),FName("pelvis"),FName("hand_l"),FName("hand_r"),FName("foot_l"),
               FName("foot_r"),FName("thigh_l"),FName("calf_l")})
                WindowCSV+=FString::Printf(TEXT(",%.4f"),Mesh->GetSocketLocation(Bone).Z);
            int32 Spray=0;
            for(const auto& Bit:P->Chaff)if(Bit && Bit->IsVisible())++Spray;
            WindowCSV+=FString::Printf(TEXT(",%d\n"),Spray);
        }
        if(Time>=.161 && Time<=.404)
        {
            if(Mesh->GetSocketLocation("Head").Z>136. || Mesh->GetSocketLocation("pelvis").Z>126.)
            {Finish(false,TEXT("Body remained above the straw"));return;}
            Trait(TEXT("buried"));
        }
        constexpr double Fall[]={-1.42,-1.176,-.58,-.31,-.106,-.02,.083,.237,.455,.682,.922,1.147,1.415,1.63,
            1.876,2.097,2.27,2.43,2.572,2.737,2.98,3.296};
        for(int I=0;I<UE_ARRAY_COUNT(Fall);++I)
            if(Time>=Fall[I])Plate(0,FString::Printf(TEXT("Hay%02d"),I));
    }
    if(bIssued && P->Mode==ERunnerMove::Free && (Mark.Action==TEXT("ring") || Mark.Action==TEXT("survey")))
    {
        if(!P->bMap || P->Scroll.OpeningView!=FRiverScroll::Vista(Mark.Action==TEXT("survey")?0:1))
        {Finish(false,TEXT("Missing chart after the overlook"));return;}
        const double Page=P->Scroll.OpenTime;
        if(Page>=.15)Plate(0,TEXT("SilkVeil"));
        if(Page>=.63)Plate(0,TEXT("SilkWind"));
        if(Page>=1.18)Plate(0,TEXT("SilkPart"));
        if(Page>=2.19)Plate(0,TEXT("SilkStreet"));
        if(Page<2.52)return;
        P->Leave();
        Trait(TEXT("charted"));
    }
    if(MarkSeconds>(Mark.Action==TEXT("survey") || Mark.Action==TEXT("swing") || Mark.Action==TEXT("barge") || Mark.Action==TEXT("wake") || Mark.Action==TEXT("yield") || Mark.Action==TEXT("cross") || Mark.Action==TEXT("hail") || Mark.Action==TEXT("watch") || Mark.Action==TEXT("float") || Mark.Action==TEXT("shoot")?96:(Mark.Action==TEXT("tea") || Mark.Action==TEXT("ring")?21:16))){Finish(false,TEXT("Timed out toward ")+Mark.Goal.ToCompactString());return;}
    if(P->Mode!=ERunnerMove::Free)
    {
        if(P->Mode==ERunnerMove::Halcyon)
        {
            KingfisherFrames();
            if(P->Crowd && FParse::Param(FCommandLine::Get(),TEXT("RiverBones")))
                for(auto& N:P->Crowd->Locals)
                    if(N.Serial>=217 && N.Serial<=220 && N.Motion && N.Body && N.Body->IsVisible())
                        SampleBody(N.Body,Dt,N.Serial);
        }
        else if(P->Mode==ERunnerMove::Grain)
        {
            const float Z=P->MoveTime;
            if(auto* G=FRiverGrain::Find(*P))
            {
                G->Contacts(*P);
                // Sample early, middle and late on each side of the actual edits.
                if(G->Plates.IsValidIndex(Frame/3))
                {
                    const auto& Eye=G->Plates[Frame/3];
                    if(G->Phase>FMath::Lerp(Eye.From,Eye.To,.106f+.39f*float(Frame%3)))
                    {
                        Snap(FString::Printf(TEXT("Tow%02d"),Frame));
                        ++Frame;
                    }
                }
            }
            if(Name.Contains(TEXT("Skip")) && Z>12.65f)P->Use();
            else if(Name.Contains(TEXT("Roam")) && Z>18.551f)P->Spring();
            return;
        }
        if(P->Mode==ERunnerMove::Lantern && P->Mountain)
        {
            const float Z=P->MoveTime;
            P->Mountain->Measure(*P);
            const float At[]={.294f,1.992f,2.524f,3.476f,4.151f,4.949f,5.586f,6.559f,6.946f,7.541f,8.113f,8.958f,
                9.675f,10.992f,11.869f,12.812f,13.691f,14.623f,15.711f,17.494f,18.986f,19.664f,20.239f,21.056f,
                21.765f,22.966f,23.845f,25.246f,26.029f,27.035f,27.956f,28.562f,29.421f,30.607f,31.732f,33.15f};
            if(Frame<UE_ARRAY_COUNT(At) && Z>At[Frame])
            {
                Snap(FString::Printf(TEXT("Spring%02d"),Frame));
                ++Frame;
            }
            if(Name.Contains(TEXT("Skip")) && Z>8.171f)P->Leave();
            else if(Name.Contains(TEXT("Roam")) && Z>9.142f)P->Spring();
            return;
        }
        if(P->Mode==ERunnerMove::Watch){WatchCheck();return;}
        if(P->Mode==ERunnerMove::Cuju){CourtCheck(Dt);return;}
        if(P->Mode==ERunnerMove::Passage && P->Passage)
        {
            auto& F=*P->Passage;
            if(Name.Contains(TEXT("Abort")) && !F.bCancel && P->MoveTime>1.)P->Use();
            const bool On=F.Phase==EPuntPhase::Boarding;
            const bool End=F.Phase==EPuntPhase::Leaving;
            const float C1=F.Course();
            const float Z=P->MoveTime;
            const bool North=!F.Dock;
            const bool Ready[]={Z>.45f,Z>1.12f,Z>1.89f,Z>2.73f,(!On && Z>3.5f),C1>.121f,C1>.32f,
                C1>(North?.493f:.366f),C1>(North?.597f:.493f),C1>.71f,C1>.881f,End,End && F.Beat>1.14f,End && F.Beat>1.79f,End && F.Beat>2.51f};
            const TCHAR* Marks[]={TEXT("Pier"),TEXT("Ramp"),TEXT("Deck"),TEXT("Lower"),TEXT("Seat"),TEXT("Push"),
                TEXT("Flotilla"),North?TEXT("Still"):TEXT("Arch"),North?TEXT("Arch"):TEXT("Still"),TEXT("Skiff"),TEXT("Crossing"),TEXT("Berth"),TEXT("Stand"),TEXT("Step"),TEXT("Land")};
            if(Frame<UE_ARRAY_COUNT(Ready) && Ready[Frame])
            {
                Snap(Mark.Label+Marks[Frame]);++Frame;
            }
        }
        if(P->Mode==ERunnerMove::Retrieve || P->Mode==ERunnerMove::ReturnKite)
        {
            const bool IsGift=P->Mode==ERunnerMove::ReturnKite;
            const float PickMarks[]={.44f,1.21f,1.73f,2.392f,3.084f,3.55f,3.92f,4.279f,4.779f,5.029f};
            const float GiftMarks[]={.423f,.972f,1.72f,2.12f,2.67f,3.352f,3.798f,4.354f,4.983f,5.617f};
            if(Frame<10 && P->MoveTime>(IsGift?GiftMarks[Frame]:PickMarks[Frame]))
            {
                Snap(Mark.Label+FString::FromInt(Frame));
                ++Frame;
            }
        }
        if(P->Mode==ERunnerMove::Sluice)
        {
            const float At[]={.43f,.92f,1.36f,1.658f,1.923f,2.055f,2.304f,2.693f,3.017f,3.23f,3.593f};
            if(Frame<UE_ARRAY_COUNT(At) && P->MoveTime>=At[Frame])
            {
                Snap(FString::Printf(TEXT("%s%02d"),*Mark.Label,Frame));
                ++Frame;
            }
        }
        if(P->Mode==ERunnerMove::Tea && Frame<11)
        {
            const float T[]={.523f,1.43f,2.39f,3.2f,4.52f,5.55f,6.284f,6.874f,7.668f,9.17f,10.567f};
            const TCHAR* FrameNames[]={TEXT("Turning"),TEXT("Bend"),TEXT("Seat"),TEXT("Raise"),TEXT("Pour"),TEXT("Reach"),TEXT("Bowl"),TEXT("Lift"),TEXT("Sip"),TEXT("Saucer"),TEXT("Stand")};
            if(P->MoveTime>T[Frame])
            {
                if(P->Crowd && P->Crowd->Ewer && P->Crowd->Bowl)
                {
                    for(const auto& N:P->Crowd->Locals)if(N.Key==TEXT("B51") && N.Body && N.Motion)
                    {
                        auto Palm=[](USkeletalMeshComponent* Body,FName Key,FVector Local,UStaticMeshComponent* Prop)
                        {
                            const auto Hand=Body->GetSocketTransform(Key);
                            return Prop->GetComponentTransform().InverseTransformPosition(Hand.TransformPosition(Local));
                        };
                        UE_LOG(LogTemp,Display,TEXT("BIAN tea-grip %s T %.3f body %s size %s pot %s L %s R %s cup %s L %s R %s"),
                           FrameNames[Frame],P->MoveTime,*N.Body->GetComponentLocation().ToCompactString(),*N.Body->GetComponentScale().ToCompactString(),
                           *P->Crowd->Ewer->GetComponentLocation().ToCompactString(),
                           *Palm(N.Body,"hand_l",FVector(9.2,-1.2,.5),P->Crowd->Ewer).ToCompactString(),
                           *Palm(N.Body,"hand_r",FVector(-9.2,-1.2,.9),P->Crowd->Ewer).ToCompactString(),
                           *P->Crowd->Bowl->GetComponentLocation().ToCompactString(),
                           *Palm(P->GetMesh(),"hand_l",FVector(9.8,-1.2,.5),P->Crowd->Bowl).ToCompactString(),
                           *Palm(P->GetMesh(),"hand_r",FVector(-9.8,-1.2,.9),P->Crowd->Bowl).ToCompactString());
                    }
                }
                Snap(FrameNames[Frame]);++Frame;
            }
            if(Name.Contains(TEXT("Skip")) && P->MoveTime>2.44f && !P->bStandEarly)P->Use();
        }
        if(P->Mode==ERunnerMove::Offer && P->RiverLights && !P->RiverLights->bRepeat && P->MoveTime>1.397f && P->MoveTime<2.131f)
        {
            const auto& Bank=*P->RiverLights;
            if(Bank.Landings.IsValidIndex(Bank.Active))
            {
                const auto& Lamp=Bank.Landings[Bank.Active];
                for(int32 S:{-1,1})
                {
                    const FVector Grip=Lamp.Lamp->GetComponentTransform().TransformPosition(FVector(-6.7,S*20.2,18.3));
                    const auto* Skin=P->GetMesh();
                    const FName Bone=S<0?TEXT("hand_l"):TEXT("hand_r");
                    const auto Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone));
                    const FVector Hand=Skin->GetSocketTransform(Bone).TransformPosition(
                        Ref.GetRotation().UnrotateVector(FRiverContact::BowlPad(S>0)));
                    const double Err=FVector::Dist(Grip,Hand);
                    if(Err>1. && Err>VotiveError)
                        UE_LOG(LogTemp,Display,TEXT("BIAN offer %s at %.4f side %d error %.3f %s / %s"),*Lamp.Pattern,P->MoveTime,S,Err,*Grip.ToCompactString(),*Hand.ToCompactString());
                    VotiveTotal+=Err;
                    VotiveError=FMath::Max(VotiveError,Err);
                    ++VotiveSamples;
                }
            }
        }
        if(P->Mode==ERunnerMove::Offer && P->RiverLights && P->RiverLights->Watching())
        {
            const auto& W=P->RiverLights->Wings;
            if((W.Plays==1 && P->RiverLights->Count!=1) || (W.Plays>1 && Mark.Label!=TEXT("Encore")))
            {Finish(false,TEXT("Unrequested repeat or late first flight"));return;}
            const float At[]={0.6f,1.25f,2.26f,3.47f,4.42f,5.1f,6.6f,8.2f,9.1f,10.62f,12.117f,13.955f,15.89f,18.01f,18.981f,21.804f,23.121f,25.51f,26.56f,27.34f,29.82f,30.77f,32.58f,34.51f,36.621f,37.66f};
            if(WingFrame<UE_ARRAY_COUNT(At) && W.Now>At[WingFrame])
            {
                Snap(Mark.Label+FString::Printf(TEXT("Kite%02d"),WingFrame));
                ++WingFrame;
            }
            if(Name.Contains(TEXT("Encore")) && !bLeftBank && W.Now>5.31f)
            {
                P->Use();
                bLeftBank=true;
                if(P->Mode!=ERunnerMove::Free || !W.bOpen || !W.bVisible || W.bWatching)
                {Finish(false,TEXT("Leaving the finale stopped the flight"));return;}
            }
            return;
        }
        if(P->Mode==ERunnerMove::Offer && Frame<7)
        {
            const float T[]={1.488f,1.722f,2.061f,2.637f,2.846f,3.297f,4.11f};
            const TCHAR* FrameNames[]={TEXT("Ears"),TEXT("Wick"),TEXT("Cast"),TEXT("Launch"),TEXT("Splash"),TEXT("Rings"),TEXT("Glow")};
            if(P->MoveTime>T[Frame]){Snap(Mark.Label+FrameNames[Frame]);++Frame;}
        }
        if(P->Mode==ERunnerMove::Watchtower && WatchFrame<12)
        {
            const float T[]={.422f,.81f,1.65f,2.19f,2.763f,3.836f,6.007f,8.692f,11.46f,14.182f,15.29f,16.29f};
            if(P->MoveTime>T[WatchFrame]){Snap(FString::Printf(TEXT("Bell%02d"),WatchFrame));++WatchFrame;}
        }
        if(P->Mode==ERunnerMove::Roller)
        {
            if(P->Lookout)P->Lookout->Measure(*P);
            const float T[]={.42f,.917f,1.335f,1.726f,2.127f,2.821f,3.216f,3.622f,4.274f,4.785f,5.172f,5.625f};
            if(CableFrame<12 && P->MoveTime>T[CableFrame]){Snap(FString::Printf(TEXT("Ride%02d"),CableFrame));++CableFrame;}
        }
        if(P->Mode==ERunnerMove::Vista && VistaFrame<9)
        {
            const float T[]={.54f,1.37f,2.11f,2.82f,3.49f,4.17f,4.87f,5.64f,6.38f};
            const TCHAR* FrameNames[]={TEXT("Lift"),TEXT("Arch"),TEXT("South"),TEXT("Crossing"),TEXT("Panorama"),TEXT("Quarter"),TEXT("North"),TEXT("VistaReturn"),TEXT("Perch")};
            if(P->MoveTime>P->MoveDuration*T[VistaFrame]/6.8f){Snap(FrameNames[VistaFrame]);++VistaFrame;}
        }
        if(P->Mode==ERunnerMove::Dive && !bJumpShot && P->MoveTime>.85){Snap(TEXT("Air"));bJumpShot=true;}
        return;
    }
    const FVector Delta=Mark.Goal-Pos;
    const bool bJump=Mark.Action==TEXT("jump");
    const bool bStep=Mark.Action==TEXT("climb") || Mark.Action==TEXT("vault") || Mark.Action==TEXT("eaves");
    if(!bIssued && Mark.Action==TEXT("yield") && P->Crowd && Delta.Size2D()<48. &&
       FMath::Abs(Delta.Z)<21. && C->IsMovingOnGround())
    {
        // A waiting porter can physically occupy the waypoint. Stop pushing
        // once we have met the actual carrier on the plank. Still require
        // his pause below and his full recovery after we step aside.
        const FResident* Carrier=P->Crowd->Locals.FindByPredicate([](const auto& R){return R.Serial==193;});
        if(Carrier && Carrier->QuayBody && Carrier->bWaitClear && FVector::Dist2D(Carrier->Ground,Pos)<81.)
            bIssued=true;
    }
    if(!bIssued && (Delta.Size2D()>(bStep || Mark.Action=="float" || Name.StartsWith(TEXT("willow")) || Name.StartsWith(TEXT("paper")) || Name.StartsWith(TEXT("ferry")) || Name.StartsWith(TEXT("dyer")) || Name.StartsWith(TEXT("quayWork")) || Name.StartsWith(TEXT("watch"))?12:35) || FMath::Abs(Delta.Z)>(Name.StartsWith(TEXT("quayWork"))?21:72) || !C->IsMovingOnGround()))
    {
        FVector Direction=Delta.GetSafeNormal2D();
        if(Delta.Size2D()>8)
        {
            const float Speed=FMath::Clamp(float(Delta.Size2D())/(bStep?175.f:120.f),.10f,1.f);
            P->AddMovementInput(Direction,bJump?1:Speed);
            if(Delta.Size2D()>60)P->GetController()->SetControlRotation(FMath::RInterpTo(P->GetControlRotation(),FRotator(-10,Direction.Rotation().Yaw,0),Dt,7));
        }
        return;
    }
    if(Mark.Action==TEXT("hail"))
    {
        if(!bIssued){P->Use();bIssued=true;}
        if(!P->Passage || P->Passage->Phase!=EPuntPhase::Alongside)return;
    }
    if(Mark.Action=="yield" && P->Crowd)
    {
        auto* N=P->Crowd->Locals.FindByPredicate([](const auto& R){return R.Serial==193;});
        if(!N || !N->QuayBody){Finish(false,TEXT("No waiting carrier"));return;}
        bIssued=true;
        if(N->WorkPause<.91f || !N->bWaitClear)return;
    }
    const bool bWait=Mark.Action=="next" || Mark.Action=="prev" || Mark.Action=="book" || Mark.Action=="talk" || Mark.Action=="help" || Mark.Action=="map" || Mark.Action=="hide";
    if(bWait)
    {
        HaltTime+=Dt;
        if(HaltTime<.29)return;
        if(!bIssued)
        {
            if(Mark.Action=="next")P->NextPlace();
            if(Mark.Action=="prev")P->PreviousPlace();
            if(Mark.Action=="talk" || Mark.Action=="book")
            {
                Frame=0;P->Use();
                if(P->Crowd && Name.StartsWith(TEXT("dyerMillFlowAsk")))
                    MillCalls+=P->Crowd->LastConversation+TEXT("/")+P->Crowd->LastReply+TEXT(" ");
            }
            if(Mark.Action=="help")P->ShowHelp();
            if(Mark.Action=="map")P->ShowMap();
            if(Mark.Action=="hide")P->ClearUI();
            bIssued=true;
        }
        if(HaltTime<.94)return;
        if(!bSnapped){Snap(Mark.Label);bSnapped=true;}
        if(HaltTime<1.8 || (Mark.Action=="talk" && P->Crowd && (P->Crowd->SpeechTime>0 || P->Crowd->WaitingForReply()) &&
           !(Mark.Label==TEXT("Mooring") && Name.Contains(TEXT("Leave")))))return;
    }
    if(Mark.Action==TEXT("reel"))
    {
        HaltTime+=Dt;
        if(auto* Controller=P->GetController())Controller->SetControlRotation((FVector(3170,-2956,1344)-P->GetActorLocation()).Rotation());
        if(!bSnapped && HaltTime>=1.613f){Snap(TEXT("Haul")); bSnapped=true;}
        if(HaltTime<6.588)return;
        Snap(Mark.Label); bIssued=true;
    }
    if(!bSnapped){Snap(Mark.Label); bSnapped=true;}
    if(!Mark.Action.IsEmpty() && !bIssued)
    {
        if(bStep)
        {
            const FVector Forward=(Name.StartsWith(TEXT("ridgeAngle")) && Mark.Label==TEXT("Yard"))?
                FVector(.90,-.44,0).GetSafeNormal():
                (Mark.Action==TEXT("vault")?FVector::RightVector:(Mark.Action==TEXT("eaves")?-FVector::RightVector:FVector::ForwardVector));
            P->SetActorRotation(Forward.Rotation());
            P->AddMovementInput(Forward,.04f);
            HaltTime+=Dt;
            if(HaltTime<.14f || FVector::DotProduct(P->GetLastMovementInputVector().GetSafeNormal2D(),Forward)<.999)return;
        }
        if(Mark.Action=="raise" || Mark.Action=="lower")
        {
            Frame=0;
            if(!P->Mill || !P->Mill->Ready() || P->Mill->bOpen!=(Mark.Action=="lower") ||
               (Mark.Action=="lower" && P->Mill->Current<.81f))
            {Finish(false,TEXT("Wheel lost momentum or latch missing"));return;}
            P->Use();
            if(P->Mode!=ERunnerMove::Sluice){Finish(false,TEXT("Cannot draw cord"));return;}
        }
        else if(Mark.Action==TEXT("save"))
        {
            Frame=0;P->Use();
            if(P->Mode!=ERunnerMove::Retrieve){Finish(false,TEXT("Out of reach on the roof"));return;}
        }
        else if(Mark.Action==TEXT("cross"))
        {
            Frame=0;P->Use();
            if(P->Mode!=ERunnerMove::Passage){Finish(false,TEXT("Ferry missing at the steps"));return;}
        }
        else if(Mark.Action==TEXT("shoot"))
        {
            if(Name.Contains(TEXT("Keys"))){FestivalInput(1);bIssued=true;return;}
            P->Use();
            if(P->Mode!=ERunnerMove::Cuju){Finish(false,TEXT("Not invited to the court"));return;}
        }
        else if(Mark.Action==TEXT("watch"))
        {
            if(Name.Contains(TEXT("Keys")))FestivalInput(Mark.Label==TEXT("Shadow")?1:2);
            else P->Use();
            if(!Name.Contains(TEXT("Keys")) && P->Mode!=ERunnerMove::Watch){Finish(false,TEXT("No room in the house"));return;}
            auto& A=*P->Crowd->Revels;
            StartDrum=A.DrumHits;StartFlares=A.Flares;StartTurn=A.FullTurns;
        }
        else if(Mark.Action==TEXT("tea"))
        {
            Frame=0; P->Use();
            if(P->Mode!=ERunnerMove::Tea){Finish(false,TEXT("Table out of reach"));return;}
        }
        else if(Mark.Action==TEXT("float"))
        {
            Frame=0;
            WingFrame=0;
            if(Mark.Label==TEXT("Encore") && (!P->RiverLights ||
               !P->RiverLights->Hint(*P).Contains(TEXT("再观"))))
            {Finish(false,TEXT("No encore invitation"));return;}
            P->Use();
            if(P->Mode!=ERunnerMove::Offer){Finish(false,TEXT("No lamp within reach"));return;}
        }
        else if(Mark.Action==TEXT("swing"))
        {
            Frame=0;P->Use();
            if(P->Mode!=ERunnerMove::Halcyon){Finish(false,TEXT("No water performance at the wharf"));return;}
        }
        else if(Mark.Action==TEXT("barge"))
        {
            Frame=0;P->Use();
            if(P->Mode!=ERunnerMove::Grain){Finish(false,TEXT("No grain signal"));return;}
        }
        else if(Mark.Action==TEXT("wake"))
        {
            Frame=0;
            P->Use();
            if(P->Mode!=ERunnerMove::Lantern){Finish(false,TEXT("Lost the lantern mark"));return;}
        }
        else if(Mark.Action==TEXT("ring"))P->Use();
        else if(Mark.Action==TEXT("slide"))P->Spring();
        else if(Mark.Action==TEXT("survey"))P->Use();
        else P->Spring();
        bIssued=true;
        if(!bJump)return;
    }
    TSharedPtr<FJsonObject> V=MakeShared<FJsonObject>();
    V->SetStringField(TEXT("label"),Mark.Label);
    V->SetNumberField(TEXT("at"),Seconds);
    V->SetStringField(TEXT("position_cm"),Pos.ToCompactString());
    Visits.Add(MakeShared<FJsonValueObject>(V));
    UE_LOG(LogTemp,Display,TEXT("BIAN mark %d %s %s t=%.3f"),Index,*Mark.Label,*Pos.ToCompactString(),Seconds);
    ++Index; MarkSeconds=HaltTime=0; bIssued=bSnapped=false;
}

void ARiverProbe::Study(float Dt)
{
    // A repeatable series of framing tests. Positions and focus points in metres.
    struct FView { const TCHAR* Label; FVector At,Target; float Angle; float Moment=-1; };
    const FView RevelStreet[]={
        {TEXT("EastFromBridge"),{18.688,-61.42,1.785},{48.04,-61.35,3.832},67},
        {TEXT("Nuts"),{46.056,-60.394,1.681},{46.851,-63.443,1.19},69},
        {TEXT("Prints"),{24.59,-60.407,1.47},{24.848,-63.653,1.182},72},
        {TEXT("Festival"),{41.324,-60.014,2.988},{52.283,-59.174,4.686},79},
        {TEXT("Bright"),{46.727,-61.747,5.274},{52.1,-61.42,5.39},61},
        {TEXT("Jade"),{46.378,-55.293,5.46},{52.03,-57.26,5.693},59},
        {TEXT("Bowls"),{48.825,-59.855,1.997},{52.913,-59.169,2.436},73},
        {TEXT("Lozenge"),{43.187,-59.183,4.806},{52.42,-59.171,4.768},81},
        {TEXT("PrintDetail"),{24.59,-62.19,1.639},{25.143,-63.31,1.373},63},
        {TEXT("Kernel"),{46.728,-62.177,1.748},{46.378,-63.206,1.166},68},
        {TEXT("FromTea"),{25.96,-69.16,5.831},{49.69,-60.47,4.721},67},
        {TEXT("EastSide"),{51.72,-73.487,1.758},{52.016,-60.232,2.138},64},
        {TEXT("GalleryEnd"),{44.23,-60.961,1.894},{34.8,-64.1,2.949},65},
        {TEXT("OuterNet"),{43.176,-50.623,2.714},{50.188,-59.613,3.394},65},
        {TEXT("BlueEnd"),{49.413,-56.758,2.539},{46.405,-48.492,1.671},68},
        {TEXT("Stores"),{34.15,-45.72,1.811},{35.395,-40.114,2.364},66},
        {TEXT("South"),{52.147,-44.378,1.632},{41.614,-41.233,2.213},69},
        {TEXT("ByWall"),{52.114,-41.784,1.814},{51.215,-58.536,3.421},72},
        {TEXT("PeonyQuarter"),{24.284,-40.218,13.466},{41.831,-66.442,4.79},69}
    };
    const FView Act[]={
        {TEXT("Onset"),{36.714,-72.51,2.51f},{35.79,-76.32,2.623f},51,5.51f},
        {TEXT("Flame"),{35.80,-67.52,1.91f},{35.8,-76.,3.84f},64,38.081f},
        {TEXT("Curtain"),{31.683,-72.088,2.82f},{35.67,-75.86,3.31f},59,37.76f},
        {TEXT("Firework"),{43.686,-69.722,4.324f},{35.81,-75.913,3.712f},61,38.34f},
        {TEXT("Ash"),{35.327,-68.12,2.31f},{35.39,-75.69,3.74f},57,39.262f},
        {TEXT("Embers"),{36.287,-71.223,2.557f},{36.39,-74.162,4.05f},59,15.99f},
        {TEXT("Traverse"),{34.389,-68.838,7.134f},{35.88,-73.17,7.029f},60,8.37f},
        {TEXT("Twist"),{36.179,-66.854,6.829f},{35.88,-73.17,7.627f},57,9.512f},
        {TEXT("Crowd"),{33.501,-73.24,1.476f},{30.85,-71.36,.886f},67,10.982f},
        {TEXT("Streamer"),{34.715,-73.482,2.813f},{32.879,-76.58,2.12f},61,4.379f},
        {TEXT("Roll"),{33.051,-76.644,2.771f},{31.274,-78.158,2.21f},60,2.5f},
        {TEXT("Catch"),{38.174,-74.48,2.483f},{39.537,-76.781,2.412f},52,2.184f},
        {TEXT("Round"),{43.87,-72.111,2.354f},{35.478,-76.881,2.951f},62,14.11f},
        {TEXT("Dip"),{37.096,-71.477,7.131f},{35.81,-73.18,6.624f},47,8.8f},
        {TEXT("Upper"),{35.8,-65.333,5.985f},{35.81,-76.,4.581f},74,30.041f},
        {TEXT("Landing"),{28.273,-70.684,6.117f},{27.45,-73.017,6.912f},57,.33f},
    };
    const FView Peony[]={
        {TEXT("Arcade"),{18.28,-61.56,1.84},{35.8,-64.1,4.14},71},
        {TEXT("PeonyRoof"),{32.76,-43.418,14.47},{35.81,-74.45,3.45},65},
        {TEXT("Under"),{35.80,-61.,1.79},{35.8,-74.51,2.71},69},
        {TEXT("House"),{35.80,-67.64,1.7},{35.8,-77.1,3.89},81},
        {TEXT("Play"),{35.8,-70.71,1.61},{35.8,-76.91,3.07},75},
        {TEXT("Boxes"),{25.853,-73.615,5.86},{34.7,-75.282,2.877},77},
        {TEXT("Curtain"),{38.677,-74.241,2.459},{41.312,-80.02,4.22},67},
        {TEXT("Gallery"),{35.8,-65.767,5.931},{35.8,-77.,3.714},80},
        {TEXT("Landing"),{50.467,-66.47,2.896},{48.17,-73.88,6.17},72},
        {TEXT("Net"),{28.1,-51.93,1.636},{37.24,-51.95,3.174},66},
        {TEXT("Eye"),{35.33,-53.179,4.847},{37.24,-51.95,4.72},67},
        {TEXT("Pitch"),{49.76,-56.87,3.264},{36.08,-52.28,1.73},72},
        {TEXT("Pennants"),{25.86,-55.69,1.447},{26.932,-57.687,2.841},70},
        {TEXT("Loam"),{27.015,-50.903,.715},{28.28,-49.83,.17},57},
        {TEXT("Overview"),{51.988,-46.464,15.171},{34.66,-62.119,1.19},81},
    };
    const FView Views[]={
        {TEXT("Bridgehead"),{-34.03,-.98,2.12},{-8,-.46,.1},72},
        {TEXT("RainStall"),{-29.9,-1.524,1.63},{-26.6,-4.455,1.438},59},
        {TEXT("Ivy"),{-22.414,-3.72,1.52},{-29.,-6.81,2.14},65},
        {TEXT("Bridge"),{-13.79,-17.23,1.82},{1.2,.56,2.81},65},
        {TEXT("Wake"),{10.9,-13.98,1.85},{3.18,-28.13,-1.4},55},
        {TEXT("Quay"),{15.56,-47.13,2.4},{10.42,-34.16,.1},69},
        {TEXT("Weir"),{6.94,-59.,5.6},{-.74,-11.,1.36},57},
        {TEXT("Roofs"),{52.3,-5.3,13.7},{6.87,-2.,7.81},74},
        {TEXT("Market"),{20.23,1.48,1.57},{52.31,-.87,3.51},68},
        {TEXT("Well"),{46.58,27.19,1.64},{50.41,10.,3.9},68},
        {TEXT("Wall"),{64.72,2.26,1.85},{97.48,-.54,.641},66},
        {TEXT("Lamps"),{6.83,-2.32,6.68},{.847,-17.28,-1.7},68},
        {TEXT("Skyline"),{23.45,18.06,31.74},{-26.876,-4.,6.81},69},
        {TEXT("ReedCape"),{-32.271,-1.91,1.698},{-31,-1.46,1.334},46},
        {TEXT("Face"),{-29.74,-.869,1.526},{-31.,-1.5,1.397},47},
        {TEXT("Profile"),{-31.66,-3.51,1.563},{-31.,-1.5,1.037},61},
        {TEXT("Gutter"),{-29.831,-5.181,1.02},{-35.62,-6.416,.522},64},
        {TEXT("Balcony"),{18.686,3.715,2.08},{30.68,8.938,6.831},69},
        {TEXT("SecondLook"),{-34.03,-.98,2.12},{-8,-.46,.1},72}
    };
    const FView Water[]={
        {TEXT("MorningMarket"),{-15.96,15.797,1.69},{-7.7,18.45,-1.044},72},
        {TEXT("Creel"),{-11.979,14.169,1.079},{-10.718,15.277,.114},62},
        {TEXT("Dory"),{-12.431,9.681,.761},{-7.75,11.92,-1.419},58},
        {TEXT("Hitch"),{10.093,-21.18,-.486},{7.709,-21.87,-1.17},62},
        {TEXT("Rushes"),{10.05,-26.46,.162},{6.248,-18.957,-1.58},59},
        {TEXT("Stair"),{13.514,21.45,1.771},{8.74,21.5,-1.281},69},
        {TEXT("Silver"),{-2.56,-4.767,.239},{4.39,-14.776,-1.481},61},
        {TEXT("FromTheEast"),{19.629,26.831,6.314},{-1.851,17.534,-1.071},63},
        {TEXT("Towing"),{-5.477,-41.711,.864},{-7.661,-47.081,-1.02},63},
        {TEXT("MulberryWharf"),{-5.391,19.362,-.773},{-10.057,21.493,-.667},68},
        {TEXT("Lanterns"),{6.856,-6.393,1.467},{.938,-31.514,-1.119},58},
        {TEXT("EastBank"),{8.45,6.771,3.08},{-6.08,28.41,-.87},68}
    };
    const FView Court[]={
        {TEXT("TeaSign"),{-28.177,-.825,1.982},{-23.611,6.599,3.433},72},
        {TEXT("Curtain"),{-25.977,3.817,1.653},{-25.116,10.672,1.63},62},
        {TEXT("LongRoom"),{-25.366,7.183,1.93},{-23.584,13.133,1.609},69},
        {TEXT("Turn"),{-27.864,7.167,2.173},{-26.934,13.154,4.433},60},
        {TEXT("Counter"),{-22.627,10.527,1.909},{-21.482,7.497,1.741},62},
        {TEXT("GroundFloor"),{-20.026,11.473,1.824},{-24.81,11.872,1.617},69},
        {TEXT("Whisk"),{-24.307,12.369,1.318},{-23.965,13.358,1.183},52},
        {TEXT("Wen"),{-24.198,12.405,1.727},{-22.686,12.623,1.483},47},
        {TEXT("PoolDoor"),{-25.703,12.218,1.792},{-25.41,16.497,1.205},64},
        {TEXT("Blossoms"),{-25.436,15.238,1.204},{-25.112,17.508,.42},63},
        {TEXT("LotusPad"),{-25.359,16.083,.748},{-26.343,16.54,.562},55},
        {TEXT("MoonGarden"),{-21.986,16.377,1.724},{-25.842,17.052,1.376},68},
        {TEXT("Eaves"),{-23.131,18.903,1.37},{-23.608,13.875,2.346},77},
        {TEXT("UpperRoom"),{-26.162,13.766,5.213},{-23.706,9.41,4.641},70},
        {TEXT("SouthView"),{-23.459,6.771,5.499},{-12.513,-3.818,1.15},73},
        {TEXT("RoofGrid"),{-15.749,18.887,10.431},{-23.944,11.115,6.782},69}
    };
    const FView WorkingRiver[]={
        {TEXT("Cargo"),{.243,19.691,2.321},{8.53,25.731,.527},66},
        {TEXT("WheatBoat"),{3.122,30.709,.378},{8.287,26.357,.138},70},
        {TEXT("YellowSail"),{14.345,22.572,1.82},{7.691,25.413,.444},64},
        {TEXT("Loaded"),{5.543,24.165,.958},{8.107,24.754,.106},61},
        {TEXT("Scales"),{10.05,25.031,1.126},{11.061,23.167,.848},62},
        {TEXT("Reel"),{-8.227,15.988,1.536},{-10.576,16.879,.662},51},
        {TEXT("Mulberry"),{-.544,19.728,1.771},{-10.811,20.884,1.052},75},
        {TEXT("Cocoons"),{-13.543,20.954,1.705},{-10.41,18.534,.519},54},
        {TEXT("WhiteSilk"),{-6.351,23.381,.914},{-10.851,24.593,1.406},64},
        {TEXT("Dyers"),{-1.492,-40.944,3.861},{-10.651,-39.493,1.318},76},
        {TEXT("Madder"),{-5.532,-39.637,.982},{-10.314,-41.873,1.017},62},
        {TEXT("Clothes"),{-8.291,-44.661,1.536},{-10.84,-41.546,.979},68},
        {TEXT("Purled"),{-8.609,-34.623,1.738},{-10.534,-35.672,.725},55},
        {TEXT("OilSteps"),{.751,-41.612,1.381},{10.571,-38.584,1.021},72},
        {TEXT("OilLights"),{5.024,-41.863,1.112},{10.913,-43.211,1.41},71},
        {TEXT("LightJars"),{13.776,-40.53,1.836},{9.86,-42.672,.598},61},
        {TEXT("Votives"),{13.817,-35.566,2.034},{9.932,-33.511,.587},63},
        {TEXT("RainbowToward"),{.578,3.53,5.84},{3.292,24.153,.16},68},
        {TEXT("ReedToward"),{-.132,-60.327,5.198},{-.626,-38.714,-.072},69}
    };
    const FView Landing[]={
        {TEXT("FromBank"),{-53.022,44.515,1.439},{-50.897,41.591,-.853},72},
        {TEXT("ChildBoat"),{-50.344,44.071,1.695},{-52.88,41.316,-.879},68},
        {TEXT("Landing"),{-53.474,37.341,.216},{-51.687,41.923,-.751},73},
        {TEXT("Bend"),{-52.843,31.144,2.618},{-51.964,43.134,-.374},58},
        {TEXT("Underarch"),{-47.971,41.364,-.383},{-53.17,41.529,-.491},73},
        {TEXT("ByWater"),{-55.449,41.738,-.79},{-48.352,41.273,-.947},65},
        {TEXT("Canopy"),{-54.463,46.621,1.72},{-50.34,41.075,-.93},74},
        {TEXT("String"),{-52.921,43.319,1.006},{-53.803,43.912,.433},77},
        {TEXT("Support"),{-49.805,42.764,2.896},{-54.11,41.05,-.975},74},
        {TEXT("Wharf"),{-55.496,37.84,.896},{-51.903,42.437,-.708},66},
        {TEXT("Cove"),{-55.836,39.118,7.378},{-51.79,41.336,-.417},72},
        {TEXT("Cargo"),{-51.712,39.863,-.022},{-52.536,41.448,-.931},66}
    };
    const FView Fingers[]={
        {TEXT("ClaspA"),{-44.093,13.423,1.981},{-44.405,14.332,1.821},44},
        {TEXT("ClaspB"),{-44.121,14.847,2.032},{-44.44,14.361,1.78},59},
        {TEXT("ClaspC"),{-43.681,14.443,2.097},{-44.48,14.326,1.8},49},
        {TEXT("SpinA"),{-51.335,8.252,1.957},{-50.83,7.62,1.535},55},
        {TEXT("SpinB"),{-51.334,7.046,1.65},{-50.772,7.676,1.524},48},
        {TEXT("SpinC"),{-51.063,7.526,2.172},{-50.827,7.676,1.51},61},
        {TEXT("PaddleA"),{-51.368,15.168,2.184},{-50.969,14.401,1.866},49},
        {TEXT("PaddleB"),{-51.186,13.664,2.284},{-50.98,14.342,1.839},51},
        {TEXT("PaddleC"),{-51.767,14.646,2.31},{-50.969,14.381,1.818},56},
        {TEXT("FoldA"),{-44.221,27.634,1.821},{-44.561,28.4,1.504},57},
        {TEXT("FoldB"),{-44.106,28.455,1.986},{-44.557,28.416,1.466},56},
        {TEXT("FoldC"),{-44.555,29.153,1.81},{-44.545,28.396,1.476},49}
    };
    const FView Hands[]={
        {TEXT("FirstVat"),{-51.672,12.969,2.314},{-50.766,14.432,1.786},65},
        {TEXT("SecondVat"),{-43.769,15.879,2.588},{-44.434,14.274,1.477},67},
        {TEXT("Binder"),{-51.48,6.434,2.1},{-50.654,7.729,1.667},61},
        {TEXT("Sale"),{-49.051,6.293,2.248},{-45.17,7.77,1.707},49},
        {TEXT("Finisher"),{-44.155,29.934,2.088},{-44.692,28.378,1.609},55},
        {TEXT("Balance"),{-50.82,8.913,2.042},{-50.677,7.794,1.687},67},
        {TEXT("Shaft"),{-49.573,12.739,2.298},{-50.822,14.538,1.798},53},
        {TEXT("Pressure"),{-45.521,26.976,2.182},{-44.668,28.426,1.51},51},
        {TEXT("Rinse"),{-45.689,15.948,2.033},{-44.386,14.237,1.651},62},
        {TEXT("Dipped"),{-51.275,15.966,1.965},{-50.928,14.456,1.969},69},
        {TEXT("Upper"),{-48.201,16.814,5.655},{-49.281,13.374,5.512},65},
        {TEXT("Walker"),{-51.822,17.222,5.936},{-50.734,23.137,5.388},62},
        {TEXT("Caller"),{-54.454,22.316,2.794},{-56.716,22.932,2.387},53},
        {TEXT("Curious"),{-49.859,42.013,1.803},{-51.661,44.728,1.227},56},
        {TEXT("Casks"),{-44.458,36.773,1.814},{-37.317,37.72,1.183},59},
        {TEXT("Reel"),{-51.622,7.271,2.390},{-50.61,7.795,1.66},61},
        {TEXT("Green"),{-43.073,13.933,2.291},{-44.721,14.377,1.821},71},
        {TEXT("Woad"),{-51.928,14.598,2.288},{-50.474,14.576,1.827},74}
    };
    const FView Mill[]={
        {TEXT("Washer"),{-53.534,30.893,2.135},{-54.867,37.891,-0.86},65},
        {TEXT("MillStream"),{-55.698,37.715,0.777},{-55.246,41.826,-1.868},74},
        {TEXT("WashSteps"),{-56.789,41.587,-0.47},{-52.743,35.484,-0.389},70},
        {TEXT("Archive"),{-55.339,43.457,1.132},{-55.322,29.93,0.393},55},
        {TEXT("Foam"),{-53.427,27.341,-0.711},{-57.194,26.951,-0.648},66},
        {TEXT("Wheel"),{-53.612,26.018,1.397},{-57.252,26.761,0.432},70},
        {TEXT("Axle"),{-54.814,24.586,2.081},{-57.504,26.441,0.261},74},
        {TEXT("Current"),{-54.682,30.454,1.843},{-56.432,26.593,0.408},76},
        {TEXT("Winch"),{-52.817,31.617,2.05},{-53.471,29.465,1.487},67},
        {TEXT("Loom"),{-50.619,15.342,2.138},{-51.125,13.173,1.537},71},
        {TEXT("Shadow"),{-50.167,24.992,2.258},{-51.892,27.036,1.883},65},
        {TEXT("Filament"),{-47.911,8.319,2.074},{-47.739,14.734,2.226},58},
        {TEXT("Runoff"),{-47.918,8.613,0.665},{-48.249,10.676,0.431},73},
        {TEXT("MillLight"),{-49.366,41.222,2.787},{-56.7,32.2,0.461},73},
        {TEXT("Weir"),{-45.187,35.81,2.979},{-54.303,32.991,0.794},67},
        {TEXT("Dew"),{-55.306,28.931,-0.981},{-57.058,28.465,-1.464},69},
        {TEXT("Bank"),{-56.017,25.961,-1.323},{-57.158,25.351,-1.563},78},
        {TEXT("Scoop"),{-55.114,26.31,-0.993},{-57.012,27.021,-1.181},92}
    };
    const FView Dyers[]={
        {TEXT("DyersLane"),{-44.662,-0.826,1.831},{-47.681,8.973,3.31},70},
        {TEXT("Lintel"),{-46.89,3.936,1.013},{-47.56,10.848,2.633},67},
        {TEXT("ThePassage"),{-47.706,7.05,2.131},{-47.35,17.385,2.093},79},
        {TEXT("Counter"),{-47.931,8.81,1.843},{-51.678,7.136,2.04},64},
        {TEXT("Impacts"),{-47.321,9.504,1.022},{-47.181,12.297,0.952},62},
        {TEXT("Skywell"),{-46.611,10.143,1.713},{-48.243,12.662,6.92},73},
        {TEXT("Lattice"),{-46.141,11.02,2.461},{-43.178,14.723,2.258},60},
        {TEXT("TheCourt"),{-47.407,13.667,2.031},{-47.508,25.54,2.139},73},
        {TEXT("Basin"),{-46.617,18.265,2.164},{-51.473,25.182,3.617},72},
        {TEXT("Spinner"),{-50.268,21.994,2.701},{-57.427,26.49,0.165},70},
        {TEXT("MillDoor"),{-53.446,23.091,2.693},{-58.111,22.14,2.391},61},
        {TEXT("TowardWillow"),{-47.719,25.034,2.061},{-47.42,36.573,2.796},67},
        {TEXT("Washer"),{-53.534,30.893,2.135},{-54.867,37.891,-0.86},65},
        {TEXT("Painted"),{-48.17,29.481,1.691},{-44.292,28.309,2.313},65},
        {TEXT("LittleBridge"),{-36.093,43.328,1.617},{-50.884,39.301,0.53},58},
        {TEXT("UnderArch"),{-42.192,40.22,-0.824},{-46.986,41.567,-0.487},72},
        {TEXT("WheelHouse"),{-47.809,40.597,2.721},{-56.203,26.853,2.21},68},
        {TEXT("Flow"),{-53.808,36.848,0.083},{-56.507,26.662,0.899},59},
        {TEXT("Reels"),{-51.208,29.646,5.792},{-43.621,29.429,5.587},65},
        {TEXT("LookingDown"),{-50.387,23.442,5.818},{-45.649,18.04,2.993},69},
        {TEXT("Glimpse"),{-43.777,6.681,5.885},{-37.23,-6.416,4.166},76},
        {TEXT("NewWater"),{-26.843,53.56,14.113},{-46.692,28.299,2.766},68}
    };
    const FView Paper[]={
        {TEXT("StairStreet"),{-24.63,-33.55,1.47},{-40.4,-32.93,6.14},72},
        {TEXT("Sill"),{-27.62,-32.1,0.67},{-34.217,-33.411,2.18},60},
        {TEXT("Flags"),{-32.59,-33.16,3.01},{-39.58,-35.342,7.64},68},
        {TEXT("Span"),{-36.55,-33.82,4.081},{-42.7,-32.985,5.921},62},
        {TEXT("CounterLight"),{-43.18,-34.26,5.911},{-30.42,-33.291,2.627},57},
        {TEXT("Orchard"),{-45.21,-31.98,7.085},{-55.41,-33.267,7.685},70},
        {TEXT("Offering"),{-51.293,-34.267,6.946},{-56.921,-32.3,6.709},53},
        {TEXT("Horse"),{-54.947,-34.606,6.692},{-56.227,-33.913,6.693},60},
        {TEXT("Brush"),{-55.302,-33.384,7.014},{-56.311,-33.101,6.398},52},
        {TEXT("Pavilion"),{-53.413,-35.939,7.533},{-56.79,-35.663,7.125},68},
        {TEXT("Swallows"),{-52.77,-32.265,7.154},{-55.54,-30.377,7.374},66},
        {TEXT("Madder"),{-31.82,-32.527,2.684},{-33.67,-30.968,2.56},68},
        {TEXT("Threshold"),{-39.93,-32.28,5.108},{-32.64,-34.437,3.914},72},
        {TEXT("PaperLamps"),{-47.21,-37.653,6.617},{-39.964,-37.885,8.177},56},
        {TEXT("Walkway"),{-40.026,-37.984,8.629},{-40.555,-29.688,8.227},69},
        {TEXT("EastWindow"),{-39.772,-32.691,8.801},{-15.58,-34.18,5.003},76},
        {TEXT("RoofLanding"),{-40.163,-26.507,8.415},{-42.06,-11.862,5.25},70},
        {TEXT("Rill"),{-55.89,-36.23,7.076},{-55.256,-49.72,1.429},67},
        {TEXT("InTheYard"),{-54.55,-49.156,3.16},{-56.178,-36.82,7.005},64},
        {TEXT("Above"),{-6.36,-49.19,24.117},{-43.656,-31.88,5.63},49}
    };
    const FView Weather[]={
        {TEXT("Shelter"),{-20.491,11.17,1.692},{-28.071,10.81,1.578},44},
        {TEXT("StairCabinet"),{-23.153,10.52,1.253},{-26.738,11.29,1.046},51},
        {TEXT("Porch"),{-25.411,9.16,1.802},{-25.842,4.045,1.144},59},
        {TEXT("StallCover"),{-22.77,2.837,1.587},{-23.28,4.68,1.576},56},
        {TEXT("EaveDrip"),{-30.726,-4.091,1.114},{-25.715,-6.942,2.298},53},
        {TEXT("BridgeShadow"),{.417,-2.612,.724},{.156,1.146,3.793},43},
        {TEXT("MarketRain"),{-34.03,-.98,2.12},{-8,-.46,.1},72},
        {TEXT("BridgeMist"),{-4.497,-15.471,.526},{-.1,2.21,1.827},60},
        {TEXT("RidgeMist"),{6.83,-2.32,6.68},{.847,-17.28,-1.7},68},
        {TEXT("PaperWell"),{-32.591,-33.956,2.951},{-39.467,-34.967,5.469},64},
        {TEXT("Spray"),{18.034,-10.166,.449},{15.64,-9.644,-.013},64},
        {TEXT("Awning"),{73.136,2.15,1.865},{81.237,5.88,1.797},65}
    };
    const FView RainReach[]={
        {TEXT("LampChamber"),{-180.48,-97.004,16.94},{-180.49,-87.743,18.318},64},
        {TEXT("Moon"),{-180.21,-93.69,16.511},{-180.49,-87.694,18.116},72},
        {TEXT("Gilt"),{-116.,-86.24,10.98},{-116.,-95.,12.42},64},
        {TEXT("Library"),{-77.821,-97.886,1.47},{-77.861,-94.738,1.484},71},
        {TEXT("Cupline"),{-57.616,-107.087,2.241},{-64.332,-111.065,1.133},76},
        {TEXT("Chime"),{-161.903,-129.252,57.631},{-163.,-132.43,57.554},65},
        {TEXT("Tiers"),{-103.,-164.,50.213},{-163.,-133.,45.81},66},
        {TEXT("SpirePath"),{-148.244,-110.84,38.426},{-176.21,-87.668,18.872},62},
        {TEXT("Glen"),{-132.54,-66.78,24.611},{-162.,-70.21,13.93},67},
        {TEXT("Piers"),{-34.03,-.98,2.12},{-8,-.46,.1},72}
    };
    const FView Patter[]={
        {TEXT("WetFlags"),{18.421,-10.041,.67},{16.044,-9.87,.013},54},
        {TEXT("Stone"),{-29.14,.269,.646},{-26.394,.572,.011},49},
        {TEXT("Drumside"),{28.28,-67.991,1.155},{34.91,-70.165,.21},59},
        {TEXT("Pocket"),{-23.153,10.52,1.253},{-26.738,11.29,1.046},51},
        {TEXT("Lip"),{-25.411,9.16,1.802},{-25.842,4.045,1.144},59},
        {TEXT("Jar"),{-22.77,2.837,1.587},{-23.28,4.68,1.576},56},
        {TEXT("Refuge"),{.417,-2.612,.724},{.156,1.146,3.793},43},
        {TEXT("Crossing"),{-34.03,-.98,2.12},{-8,-.46,.1},72},
        {TEXT("Boards"),{-5.682,-1.511,4.621},{1.337,-1.12,3.718},57},
        {TEXT("River"),{2.16,12.886,.76},{-1.125,8.382,-1.861},54},
        {TEXT("Tiled"),{36.27,-33.49,20.01},{38.174,-30.47,17.513},58},
        {TEXT("Timber"),{35.728,-29.533,14.657},{32.471,-29.481,13.723},63},
        {TEXT("Pails"),{35.864,-33.598,1.177},{37.321,-31.958,.482},61},
        {TEXT("Reed"),{-1.174,-63.48,2.646},{.228,-62.06,.272},66}
    };
    if (!Index && !Frame && Name.StartsWith(TEXT("studyPatter")))
    {
        const float Option=Name.Contains(TEXT("Check"))?1.f:(Name.Contains(TEXT("Without"))?2.f:0.f);
        int32 Found=0;
        if(const ARiverCrowd* C=P->Crowd.Get(); C && C->Traffic)
            for(auto* Patch:C->Traffic->Rain)
                if(Patch && Patch->GetNumMaterials()>1)
                    if(auto* Ink=Patch->CreateDynamicMaterialInstance(1))
                    {
                        Ink->SetScalarParameterValue(TEXT("ImpactInspection"),Option);
                        ++Found;
                    }
        if(Found!=9){Finish(false,TEXT("Rain contacts did not load"));return;}
    }
    if (!Index && !Frame && Name.StartsWith(TEXT("studyRainCheck")))
    {
        const bool bCompare=Name.Contains(TEXT("Uncut"));
        int32 Count=0;
        if (const ARiverCrowd* C=P->Crowd.Get(); C && C->Traffic)
        {
            for (auto* Patch : C->Traffic->Rain)
                if (Patch)
                    if (auto* Ink=Patch->CreateDynamicMaterialInstance(0))
                    {
                        Ink->SetScalarParameterValue(TEXT("RainInspection"),bCompare?2.f:1.f);
                        Count++;
                    }
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN coverage diagnostic patches=%d bypass=%d"),Count,int32(bCompare));
    }
    const FView GableEnds[]={
        {TEXT("DyersFish"),{-36.93,-29.88,11.975},{-41.292,-25.978,12.421},47},
        {TEXT("SilkEnd"),{-39.415,-26.974,12.58},{-41.143,-26.007,12.314},59},
        {TEXT("JewelFlower"),{-42.741,-28.651,14.036},{-45.997,-26.124,14.018},51},
        {TEXT("CordLoft"),{-27.83,-39.003,10.288},{-30.685,-40.544,10.695},62},
        {TEXT("Pergola"),{-39.112,-28.144,10.441},{-40.109,-30.027,10.708},49},
        {TEXT("EavesAcross"),{-33.568,-29.632,12.749},{-56.632,-42.766,11.056},58},
        {TEXT("WillowFish"),{-15.719,8.285,9.344},{-20.018,10.127,9.216},49},
        {TEXT("TeaLoft"),{-10.387,2.829,8.24},{-24.126,11.107,8.084},51},
        {TEXT("OilLane"),{110.659,-18.83,7.94},{107.917,-11.273,8.625},56},
        {TEXT("Vents"),{94.981,10.428,8.7},{98.642,11.5,8.781},55},
        {TEXT("Tally"),{21.719,11.749,8.936},{24.516,12.75,9.017},53},
        {TEXT("EastPendant"),{28.985,-10.456,10.327},{32.051,-12.771,8.978},55},
        {TEXT("FishMarket"),{64.84,-44.428,8.365},{68.152,-45.5,8.446},55},
        {TEXT("Paired"),{109.114,-40.754,13.678},{109.633,-45.339,5.083},53},
        {TEXT("TwoEnds"),{-30.451,-12.904,12.597},{-28.762,-9.788,4.628},56},
        {TEXT("CloseCourse"),{109.981,-42.593,8.653},{109.649,-45.414,5.205},61},
        {TEXT("AtTheFoot"),{19.669,-13.457,6.422},{23.529,-12.713,8.553},69},
        {TEXT("WestSurvey"),{-34.533,-31.597,14.29},{-64.651,-27.954,11.628},53},
    };
    const FView Skyline[]={
        {TEXT("Crest"),{39.69,.73,23.155},{-22.44,.415,12.06},78.8f},
        {TEXT("Northern"),{43.69,-24.66,21.583},{-27.95,-8.815,11.62},77.f},
        {TEXT("Southern"),{43.69,24.66,21.583},{-18.63,8.815,11.632},77.f},
        {TEXT("Gallery"),{50.48,.681,13.212},{-10.44,-3.056,3.116},76.f},
        {TEXT("Northbank"),{-39.75,-33.275,8.551},{37.56,-35.732,5.01},55.f},
        {TEXT("Higharch"),{-13.413,-8.513,5.171},{.12,1.363,3.875},63.f},
        {TEXT("Headland"),{2.16,-64.73,4.34},{-8.14,-153.83,3.166},61.f},
        {TEXT("Brewery"),{-.713,1.313,11.37},{-54.08,37.53,7.015},46.f},
        {TEXT("AboveWest"),{-38.31,-29.42,12.152},{-86.38,-1.631,10.81},61.f},
        {TEXT("EastWall"),{34.98,-18.21,8.17},{86.,28.225,12.573},67.f},
        {TEXT("OilWard"),{75.511,17.441,9.52},{102.06,-29.764,4.34},72.f},
        {TEXT("OldGate"),{58.82,14.182,13.915},{108.,-12.415,11.23},61.f}
    };
    const FView ShadowStudy[]={
        {TEXT("Along"),{33.537,-49.218,2.37},{35.481,-41.334,2.866},76,14.406f},
        {TEXT("Crowd"),{41.673,-46.286,2.14},{34.26,-40.64,2.1},78,18.57f},
        {TEXT("Cut"),{35.49,-45.508,2.351},{35.478,-41.267,2.317},72,3.966f},
        {TEXT("Swim"),{36.64,-44.268,2.546},{36.061,-41.226,2.117},61,8.721f},
        {TEXT("Over"),{35.528,-45.516,2.36},{35.424,-41.257,2.321},72,14.349f},
        {TEXT("Foam"),{34.497,-45.491,2.264},{35.117,-41.226,2.168},68,15.921f},
        {TEXT("First"),{35.213,-45.499,2.372},{35.486,-41.224,2.279},71,19.411f},
        {TEXT("Second"),{35.487,-45.568,2.33},{35.478,-41.221,2.237},73,21.947f},
        {TEXT("Third"),{36.63,-45.588,2.591},{35.728,-41.221,2.334},71,23.964f},
        {TEXT("Tea"),{26.243,-46.19,2.431},{26.901,-41.371,1.423},67},
        {TEXT("Bowl"),{25.161,-43.284,1.727},{26.714,-41.277,1.28},68},
        {TEXT("Tools"),{42.496,-46.294,2.346},{43.371,-41.288,1.609},65},
        {TEXT("Hide"),{44.83,-43.778,1.74},{43.009,-41.312,1.558},66},
        {TEXT("Cards"),{39.33,-35.74,2.166},{34.26,-39.06,1.844},75},
        {TEXT("Whole"),{35.221,-51.249,7.515},{35.291,-41.954,1.893},79,20.237f}
    };
    const FView LampsStudy[]={
        {TEXT("Street"),{86.62,36.89,1.842},{119.32,36.,4.72},51},
        {TEXT("Court"),{99.43,35.40,2.22},{120.91,36.,6.44},71},
        {TEXT("Pool"),{112.95,36.1,1.81},{117.9,33.16,3.08},78},
        {TEXT("Well"),{112.56,37.42,1.39},{116.58,38.93,.936},54},
        {TEXT("Sculpture"),{110.53,32.12,5.72},{117.2,33.06,7.1},51},
        {TEXT("Two"),{108.681,36.,2.038},{119.33,36.,5.267},87},
        {TEXT("Three"),{114.213,40.55,1.888},{119.341,33.454,3.976},82},
        {TEXT("Arch"),{125.417,35.421,1.73},{113.183,36.732,1.342},77},
        {TEXT("Stairs"),{112.218,43.119,1.656},{122.55,42.66,4.034},69},
        {TEXT("Gallery"),{125.226,43.997,6.784},{122.976,34.113,6.445},74},
        {TEXT("Pulley"),{121.92,35.817,6.375},{120.36,33.501,6.062},66},
        {TEXT("Window"),{119.133,36.359,6.773},{91.305,35.86,2.062},79},
        {TEXT("Hinge"),{126.308,36.311,6.743},{117.297,36.034,6.653},78},
        {TEXT("Roof"),{111.49,27.59,12.462},{119.88,36.135,7.12},86},
        {TEXT("Silhouette"),{94.931,21.257,7.991},{119.495,35.103,6.111},62}
    };
    const FView KilnStudy[]={
        {TEXT("Rafter"),{38.651,-16.003,22.15},{39.9,-26.61,15.126},62},
        {TEXT("Glaze"),{35.531,-21.795,18.841},{36.064,-24.167,17.858},61},
        {TEXT("Spout"),{33.626,-27.071,17.47},{34.901,-27.985,17.588},46},
        {TEXT("Overlap"),{37.493,-27.439,19.5},{36.613,-27.864,18.017},45},
        {TEXT("Edge"),{34.69,-20.128,18.733},{34.913,-24.875,17.563},59},
        {TEXT("Beacon"),{39.11,-31.72,20.678},{35.99,-27.799,17.915},69},
        {TEXT("WetRidge"),{40.006,-32.87,20.68},{40.381,-22.72,18.675},76},
        {TEXT("Telltale"),{44.191,-25.82,18.537},{44.022,-28.562,17.79},56},
        {TEXT("Downslope"),{44.927,-29.61,19.323},{45.357,-25.728,17.641},59},
        {TEXT("Roofscape"),{39.346,-24.597,20.412},{12.61,-48.175,8.28},77}
    };
    const FView WatchStudy[]={
        {TEXT("BellTower"),{20.535,-43.699,11.726},{39.317,-26.758,12.98},81},
        {TEXT("OilLane"),{44.21,-38.151,2.361},{39.892,-31.16,2.102},67},
        {TEXT("UnderEaves"),{45.7,-34.879,1.798},{44.986,-24.391,5.937},74},
        {TEXT("Pails"),{38.745,-34.503,1.483},{37.325,-31.959,.856},55},
        {TEXT("BurntClay"),{47.282,-23.188,6.63},{44.013,-29.366,11.682},78},
        {TEXT("Cordage"),{45.189,-20.093,7.598},{36.913,-21.465,11.212},67},
        {TEXT("Upper"),{34.012,-19.453,12.21},{34.727,-28.824,15.83},75},
        {TEXT("Desk"),{39.519,-25.70,15.324},{43.161,-27.404,14.558},53},
        {TEXT("Guard"),{43.122,-24.397,15.352},{32.068,-29.562,15.296},72},
        {TEXT("Bronze"),{36.531,-28.529,15.539},{34.51,-30.793,16.075},47},
        {TEXT("Traveller"),{30.553,-31.123,16.31},{31.643,-29.542,16.329},52},
        {TEXT("CrossBar"),{32.102,-30.204,15.418},{1.872,-.121,5.61},81},
        {TEXT("Rafter"),{38.651,-16.003,22.15},{39.9,-26.61,15.126},62},
        {TEXT("Trestle"),{47.913,-4.974,2.37},{45.584,-10.189,4.132},72},
        {TEXT("Sleeves"),{14.726,-7.879,2.889},{20.33,-10.902,3.973},63},
        {TEXT("LowEnd"),{9.495,-34.65,1.245},{17.587,-29.339,3.61},67},
        {TEXT("TheEast"),{-11.414,-39.539,10.938},{30.635,-27.431,10.566},49}
    };
    const FView KeelStudy[]={
        {TEXT("ReedEnter"),{-1.71,-62.,-1.113},{3.177,-65.26,.127},63,-20.f},
        {TEXT("ReedBow"),{4.831,-60.182,-1.193},{3.116,-62.41,-.623},72,-18.9f},
        {TEXT("Gathers"),{-.26,-60.551,.346},{3.187,-61.61,.449},58,-17.6f},
        {TEXT("ReedHold"),{1.12,-57.365,-.244},{3.552,-61.923,.742},65,-16.0f},
        {TEXT("ReedSacks"),{.118,-61.738,.173},{3.215,-61.62,.583},71,-15.6f},
        {TEXT("ReedTruss"),{5.383,-59.53,1.154},{3.639,-61.915,1.127},65,-14.2f},
        {TEXT("ReedSpine"),{6.303,-58.953,1.221},{3.933,-60.734,1.403},53,-13.6f},
        {TEXT("ReedCross"),{5.904,-58.949,1.541},{4.4248,-60.0097,1.8348},49,-12.966667f},
        {TEXT("ReedAbeam"),{6.615,-60.066,1.406},{4.4248,-60.0097,1.8348},57,-12.966667f},
        {TEXT("ReedAft"),{5.494,-58.377,1.123},{3.416,-60.132,1.408},63,-12.5f},
        {TEXT("ReedClear"),{5.344,-59.588,.481},{3.476,-56.515,1.617},77,-11.0f},
        {TEXT("Stem"),{3.447,-21.88,-1.719},{3.17,-23.168,-1.25},69,2.f},
        {TEXT("Bows"),{.488,-23.218,-1.203},{3.1,-24.452,-1.617},72,2.f},
        {TEXT("Flank"),{1.251,-27.396,-1.172},{2.694,-24.6,-1.615},71,2.f},
        {TEXT("SwiftFromAbove"),{.05,-29.23,13.34},{2.423,-29.738,-1.847},65,2.f},
        {TEXT("AtEase"),{8.736,-10.507,5.247},{3.1,-10.082,-.65},72,18.f},
        {TEXT("UnderWay"),{5.314,-.546,-1.237},{3.11,-2.866,-1.09},73,24.f},
        {TEXT("RedWood"),{.445,3.076,-1.062},{3.422,1.662,-.013},74,27.8f},
        {TEXT("FastRun"),{4.81,20.642,-1.21},{3.409,16.167,-1.371},52,32.f},
        {TEXT("FastCrest"),{7.92,16.868,1.974},{3.216,15.089,-1.552},54,32.f},
        {TEXT("Spent"),{4.123,-.25,.335},{3.166,4.492,-1.81},74,32.f},
        {TEXT("SwiftAndPunt"),{-2.518,16.49,10.67},{3.531,17.155,-1.212},65,34.5f},
    };
    const FView MarketReview[]={
#include "RiverMarket.inl"
    };
    auto Series=Name.StartsWith(TEXT("studyMarket"))?MakeArrayView(MarketReview):
        Name.StartsWith(TEXT("studyKeel"))?MakeArrayView(KeelStudy):
        Name.StartsWith(TEXT("studyMountain"))?MakeArrayView(LampsStudy):
        Name.StartsWith(TEXT("studyLoft"))?MakeArrayView(GableEnds):
        Name.StartsWith(TEXT("studyKiln"))?MakeArrayView(KilnStudy):
        Name.StartsWith(TEXT("studyPatter"))?MakeArrayView(Patter):
        Name.StartsWith(TEXT("studyWatch"))?MakeArrayView(WatchStudy):
        Name.StartsWith(TEXT("studyShadow"))?MakeArrayView(ShadowStudy):
        Name.StartsWith(TEXT("studyFair"))?MakeArrayView(RevelStreet):
        Name.StartsWith(TEXT("studyAct"))?MakeArrayView(Act):
        Name.StartsWith(TEXT("studyPeony"))?MakeArrayView(Peony):
        Name.StartsWith(TEXT("studySkyline"))?MakeArrayView(Skyline):
        Name.StartsWith(TEXT("studyWharf"))?MakeArrayView(WorkingRiver):
        Name.StartsWith(TEXT("studyLanding"))?MakeArrayView(Landing):
        Name.StartsWith(TEXT("studyFingers"))?MakeArrayView(Fingers):
        Name.StartsWith(TEXT("studyWork"))?MakeArrayView(Hands):
        Name.StartsWith(TEXT("studyMill"))?MakeArrayView(Mill):
        Name.StartsWith(TEXT("studyDyers"))?MakeArrayView(Dyers):
        Name.StartsWith(TEXT("studyPaper"))?MakeArrayView(Paper):
        (Name.StartsWith(TEXT("studyRain")) && Name.Contains(TEXT("Reach")))?MakeArrayView(RainReach):
        Name.StartsWith(TEXT("studyRain"))?MakeArrayView(Weather):
        Name.StartsWith(TEXT("studyCourt"))?MakeArrayView(Court):
        Name.StartsWith(TEXT("studyWater"))?MakeArrayView(Water):MakeArrayView(Views);
    Seconds+=Dt;
    MarkSeconds+=Dt;
    if(Index>=Series.Num()){Finish(true,TEXT("Static study cameras"));return;}
    const FView& V=Series[Index];
    if(Name.StartsWith(TEXT("studyKeel")))
    {
        auto* G=FRiverGrain::Find(*P);
        if(!G || !G->Lane || !G->bReady || G->Lane->Streams!=8 || G->Lamps!=6)
        {Finish(false,TEXT("No hold at the bridge"));return;}
        // The ship and the camera share a clock for deck clearance photographs.
        // Advance on the following tick into the requested sailing position.
        G->Lane->Sailing=G->Loop+V.Moment-Dt;
    }
    if(!Frame++)
    {
        if(P->RiverLights && Name.StartsWith(TEXT("studyShadow")))P->RiverLights->Shadows.Study=V.Moment;
        else if(P->Crowd && P->Crowd->Revels && V.Moment>=0)
        {
            auto* Show=P->Crowd->Revels.Get();
            Show->SetTime(V.Moment);
            Show->Study=V.Moment;
        }
        Inspection->SetActorLocationAndRotation(V.At*100,(V.Target-V.At).Rotation());
        Inspection->GetCameraComponent()->SetFieldOfView(V.Angle);
        Inspection->GetCameraComponent()->SetConstraintAspectRatio(false);
        if(auto* PC=Cast<APlayerController>(P->GetController()))PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    if(!Index && (Frame==16 || Frame==61 || Frame==132 || Frame==201)) Snap(FString::Printf(TEXT("Opening%03d"),Frame));
    if(MarkSeconds<(Index==0?7.f:1.22f) || Frame<38)return;
    if(Name.StartsWith(TEXT("studyKeel")))
    {
        auto* G=FRiverGrain::Find(*P);
        UE_LOG(LogTemp,Display,TEXT("BIAN inspection %s phase=%.6f position=%s"),
            V.Label,G->Phase,*G->Lane->Fleet[0].Location.ToString());
        if(FMath::Abs(G->Phase-V.Moment)>.001)
        {Finish(false,TEXT("Clock mismatch at Reed Bridge"));return;}
    }
    if(Name.StartsWith(TEXT("studyMarket")))
    {
        const auto* Keeper=P->Crowd?P->Crowd->Locals.FindByPredicate(
            [&](const FResident& R){return R.Pitch==FName(V.Label);}):nullptr;
        if(!Keeper || !Keeper->Body || Keeper->Stops.Num()!=1 || !Keeper->bLoaded)
        {Finish(false,TEXT("Missing seller"));return;}
        const double Error=FMath::Abs(FRotator::NormalizeAxis(Keeper->Yaw-Keeper->Stops[0].Yaw));
        UE_LOG(LogTemp,Display,TEXT("BIAN pitch %s %s yaw=%.2f error=%.2f viewers=%d"),
            V.Label,*Keeper->Key,Keeper->Yaw,Error,P->Crowd->Listeners);
        if(Error>47. && Keeper->SpeakLeft<=0.){Finish(false,TEXT("Seller is facing away"));return;}
    }
    Snap(V.Label);
    Frame=0;MarkSeconds=0;++Index;
}

// Exercise the same APlayerController and mappings used by the packaged game.
// No OS input injection. Wait for the next input stack tick before checking state.
void ARiverProbe::Controls(float Dt)
{
    struct FStep { FKey Key; float Wait; const TCHAR* Caption; };
    static const FStep Steps[]={
        {EKeys::Invalid,.25f,TEXT("Morning")},
        {EKeys::H,.35f,TEXT("Guide")},
        {EKeys::Gamepad_FaceButton_Right,.18f,TEXT("CloseGuide")},
        {EKeys::Gamepad_Special_Left,.32f,TEXT("Chart")},
        {EKeys::M,.2f,TEXT("CloseChart")},
        {EKeys::Tab,.18f,TEXT("Clean")},
        {EKeys::Gamepad_DPad_Up,.18f,TEXT("Restored")},
        {EKeys::T,5.6f,TEXT("LampHour")},
        {EKeys::Gamepad_FaceButton_Top,5.6f,TEXT("Returned")},
        {EKeys::LeftControl,1.f,TEXT("Walk")},
        {EKeys::LeftShift,.65f,TEXT("Run")},
        {EKeys::Gamepad_FaceButton_Bottom,.29f,TEXT("Jump")},
        {EKeys::Invalid,1.f,TEXT("Landed")},
        {EKeys::R,.48f,TEXT("Ferry")}
    };
    TestCount=UE_ARRAY_COUNT(Steps);
    if(Index>=TestCount){Finish(true,TEXT("PlayerController action and axis checks passed"));return;}
    auto* PC=CastChecked<APlayerController>(P->GetController());
    auto Key=[&](const FKey& K,bool bDown){
        if(!K.IsValid())return;
        auto* GC=GetWorld()->GetGameViewport();
        PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
            K,bDown?IE_Pressed:IE_Released,bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    const auto& Step=Steps[Index];
    if(!bIssued)
    {
        Key(Step.Key,true);
        if(Index==9) Key(EKeys::W,true);
        bIssued=true;MarkSeconds=0;
        return;
    }
    if(Index!=13)Distance+=FVector::Dist(P->GetActorLocation(),Last);
    Last=P->GetActorLocation();
    MarkSeconds+=Dt;
    if(MarkSeconds<Step.Wait)return;
    const double Speed=P->GetVelocity().Size2D();
    bool bOk=false;
    switch(Index)
    {
        case 0:bOk=P->Weather && !P->Weather->bEvening && !P->bClear;break;
        case 1:bOk=P->bHelp;break;
        case 2:bOk=!P->bHelp && !P->bQuitConfirm;break;
        case 3:bOk=P->bMap;break;
        case 4:bOk=!P->bMap;break;
        case 5:bOk=P->bClear;break;
        case 6:bOk=!P->bClear;break;
        case 7:bOk=P->Weather->bEvening && P->Weather->TimeOfDay>.995f;break;
        case 8:bOk=!P->Weather->bEvening && P->Weather->TimeOfDay<.005f;break;
        case 9:bOk=P->bSlow && Speed>=130 && Speed<170;break;
        case 10:bOk=!P->bSlow && P->bStride && Speed>=550;break;
        case 11:bOk=P->Springs && P->GetCharacterMovement()->IsFalling();Key(EKeys::W,false);break;
        case 12:bOk=P->GetCharacterMovement()->IsMovingOnGround() && Speed<5;break;
        case 13:bOk=P->Resets==StartResets+1 && FVector::Dist2D(Last,FVector(-3100,-150,0))<10;break;
    }
    Key(Step.Key,false);
    const FString Status=FString::Printf(TEXT("%s | %s | %.2f cm/s | hour %.3f"),Step.Caption,
        bOk?TEXT("pass"):TEXT("FAIL"),Speed,P->Weather?P->Weather->TimeOfDay:-1.f);
    Visits.Add(MakeShared<FJsonValueString>(Status));
    UE_LOG(LogTemp,Display,TEXT("BIAN input %s"),*Status);
    if(Index<2 || Index==3 || Index==7 || Index==8 || Index>8 || !bOk) Snap(Step.Caption);
    if(!bOk){Finish(false,Status);return;}
    ++Index;bIssued=false;
}

// Track both pushers through rolling, rest and reversal. The passenger-facing
// crossbar is built into each cart. Test wrist distance to its axis, not fingertips.
void ARiverProbe::MarketTest(float Dt)
{
    if(!P->Crowd || P->Crowd->Total<116){Finish(false,TEXT("Cast not loaded"));return;}
    TestCount=10;
    if(Index>=TestCount)
    {
        const bool Ok=GripSamples>45 && MaxGrip<17 && Turns==2 && bStoppedCart;
        Finish(Ok,Ok?TEXT("Both carts turn, stop and roll with hands near the rail"):TEXT("Check grip and wheel travel"));
        return;
    }
    P->Crowd->bQuiet=true;
    P->SetActorHiddenInGame(true);
    const bool bStall=Index>=5;
    FResident* Resident=P->Crowd->Locals.FindByPredicate([bStall](const FResident& R){return R.Cart.bActive && R.Cart.bMarket==bStall;});
    if(!Resident || !Resident->Body || !Resident->Accessory || !Resident->Cart.Left || !Resident->Cart.Right)
    {Finish(false,TEXT("Missing handcart visual"));return;}
    FResident& N=*Resident;
    FBarrow& C=N.Cart;
    const int32 Phase=Index%5;
    Seconds+=Dt;
    if(!bIssued)
    {
        N.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        N.Body->SetComponentTickInterval(0);
        N.SpeakLeft=0;
        const float Approach=N.Stops[0].Hold+FVector2D::Distance(N.Stops[0].XY,N.Stops[1].XY)/N.Speed;
        N.Age=Approach-5.43f;
        MarkSeconds=0;Frame=0;
        bIssued=true;
        Inspection->GetCameraComponent()->SetConstraintAspectRatio(false);
        return;
    }
    const FVector Near(bStall?0.:770.,bStall?-430.:0.,92);
    const FVector Forward=FRotator(0,C.Heading,0).Vector();
    const FVector Right=FRotator(0,C.Heading,0).RotateVector(FVector::RightVector);
    const FVector StopPoint=C.Axle+Forward*115+FVector(0,0,92);
    const bool bYield=Phase==1 && MarkSeconds<.41f;
    P->SetActorLocation(bYield?StopPoint:C.Axle+Near,false,nullptr,ETeleportType::TeleportPhysics);
    float Along=Phase==0?-70.f:Phase==1?-91.f:Phase==3?112.f:202.f;
    float Apart=Phase==1?137.f:Phase==4?-197.f:285.f;
    const FVector Eye=C.Axle+Forward*Along+Right*Apart+FVector(0,0,Phase==1?125:156);
    const FVector Target=C.Axle-Forward*69+FVector(0,0,Phase==1?98:77);
    Inspection->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
    Inspection->GetCameraComponent()->SetFieldOfView(Phase==1?52:65);
    if(Frame==0)if(auto* PC=Cast<APlayerController>(P->GetController()))PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    ++Frame;MarkSeconds+=Dt;
    if(bYield && C.bGiveWay && !N.bWalking)bStoppedCart=true;
    if(Phase==0 && MarkSeconds>1.23f && N.Gesture==TEXT("Push") && N.Body->IsVisible())
    {
        for(const FName Joint:{FName("hand_l"),FName("hand_r")})
        {
            const FVector Wrist=N.Accessory->GetComponentTransform().InverseTransformPosition(N.Body->GetSocketLocation(Joint));
            const float D=FVector2D(Wrist.X+71,Wrist.Z-(bStall?104.1:105.8)).Size();
            MaxGrip=FMath::Max(D,MaxGrip);GripSum+=D;++GripSamples;
        }
    }
    static const float Durations[]={3.21f,1.81f,2.13f,4.532f,4.79f};
    if(MarkSeconds<Durations[Phase] || Frame<7)return;
    if(Phase==3 && C.bTurning && FMath::Abs(C.LeftTravel-C.RightTravel)>32)++Turns;
    const FString Label=FString::Printf(TEXT("%s%d"),bStall?TEXT("Pickle"):TEXT("Haul"),Phase);
    const FString Log=FString::Printf(TEXT("%s %s l=%.1f r=%.1f turn=%d wrist=%.2f"),*Label,*N.Gesture.ToString(),
        C.LeftTravel,C.RightTravel,C.bTurning,MaxGrip);
    UE_LOG(LogTemp,Display,TEXT("BIAN barrow %s"),*Log);
    Visits.Add(MakeShared<FJsonValueString>(Log));
    Snap(Label);++Index;MarkSeconds=0;Frame=0;
    if(Phase==4)bIssued=false;
}

void ARiverProbe::UpdateMix(float Dt)
{
    // Only render an explicitly requested offline game mix. Never touch the
    // system output, microphone or audio from other applications.
    Audio::FMixerDevice* Device=FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(this);
    if (!Device) return;
    auto* Backend=Device->GetAudioMixerPlatform();
    if (!Backend || !Backend->IsNonRealtime()) return;
    // Prevent simultaneous mixing on the game and audio threads. Opt into
    // manual advancement at process startup. Do not change the active backend.
    static auto* AutoTick=IConsoleManager::Get().FindConsoleVariable(TEXT("au.nrt.RenderEveryTick"));
    if(!AutoTick || AutoTick->GetInt()!=0)
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN offline capture disabled because the audio device owns tick"));
        bOfflineMix=false;
        return;
    }
    if(!bMixBegan)
    {
        Device->StartRecording(nullptr,64.f);
        bMixBegan=true;
        MixMarks=TEXT("time,frame,x,y,z,mode,marker,steps,events,covered,edge,open\n");
    }
    // A complete walk to the grotto can run past four minutes.
    if (MixClock>360.) return;
    Device->Update(true);
    static_cast<Audio::FMixerPlatformNonRealtime*>(Backend)->RenderAudio(Dt);
    MixClock+=Dt;
    const FVector Q=P->GetActorLocation()*.01;
    if(P->Sound)
    {
        MixMarks+=FString::Printf(TEXT("%.6f,%llu,%.3f,%.3f,%.3f,%d,%d,%d,%d,%d,%d,%d\n"),
            MixClock,GFrameCounter,Q.X,Q.Y,Q.Z,int32(P->Mode),Index,
            P->Sound->Steps,P->Sound->Events,P->Sound->CoveredTicks,P->Sound->EdgeTicks,P->Sound->OpenTicks);
    }
}
bool ARiverProbe::FinishMix()
{
    if (!bMixBegan)return false;
    auto* Device=FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(this);
    if(!Device)return false;
    float Channels=0,Rate=0;
    const auto& Raw=Device->StopRecording(nullptr,Channels,Rate);
    // Manual rendering is over. The backend must service its final release commands.
    if(auto* TickMode=IConsoleManager::Get().FindConsoleVariable(TEXT("au.nrt.RenderEveryTick")))
        TickMode->Set(1,ECVF_SetByConsole);
    if(Raw.Num()==0 || Channels<1 || Rate<1)return false;
    TArray<int16> Wav;
    Wav.SetNumUninitialized(Raw.Num());
    float Peak=0;
    int32 Clipped=0;
    for(int32 I=0;I<Raw.Num();I++)
    {
        const float Sample=FMath::IsFinite(Raw[I])?Raw[I]:0.f;
        if(FMath::Abs(Sample)>=1.f)++Clipped;
        Peak=FMath::Max(Peak,FMath::Abs(Sample));
        Wav[I]=static_cast<int16>(FMath::RoundToInt(32767.f*FMath::Clamp(Sample,-1.f,1.f)));
    }
    TArray<uint8> Bytes;
    SerializeWaveFile(Bytes,reinterpret_cast<const uint8*>(Wav.GetData()),Wav.Num()*sizeof(int16),int32(Channels),int32(Rate));
    UE_LOG(LogTemp,Display,TEXT("BIAN mix samples=%d rate=%.0f channels=%.0f seconds=%.3f expected=%.3f peak=%.5f clipped=%d"),
        Wav.Num(),Rate,Channels,Wav.Num()/(Channels*Rate),MixClock,Peak,Clipped);
    return FFileHelper::SaveArrayToFile(Bytes,*(RootFolder/TEXT("Output.wav"))) &&
        FFileHelper::SaveStringToFile(MixMarks,*(RootFolder/TEXT("Mix.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) && Peak>.0001f;
}

// Exercise the actual R binding on both sides of each irreversible handoff.
// Record the walked distance up to the key press, excluding the spawn teleport.
bool ARiverProbe::Interrupt(float Dt)
{
    auto Key=[&](bool bDown)
    {
        auto* PC=CastChecked<APlayerController>(P->GetController());
        auto* Viewport=GetWorld()->GetGameViewport();
        PC->InputKey(FInputKeyEventArgs(Viewport?Viewport->Viewport:nullptr,
            FInputDeviceId::CreateFromInternalId(0),EKeys::R,bDown?IE_Pressed:IE_Released,
            bDown?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    const bool bAfter=Name.Contains(TEXT("After"));
    const bool bGate=Name.StartsWith(TEXT("dyerMill"));
    const bool bGift=Name.Contains(TEXT("Gift"));
    const bool bLine=Name.StartsWith(TEXT("watch")) && Name.Contains(TEXT("Line"));
    if(ExitDelay<0)
    {
        const ERunnerMove Target=Name.StartsWith(TEXT("halcyon"))?ERunnerMove::Halcyon:Name.StartsWith(TEXT("grain"))?ERunnerMove::Grain:Name.StartsWith(TEXT("mountain"))?ERunnerMove::Lantern:bLine?(bAfter?ERunnerMove::Roller:ERunnerMove::Watchtower):bProgramme?ERunnerMove::Watch:bRound?ERunnerMove::Cuju:bGate?ERunnerMove::Sluice:bGift?ERunnerMove::ReturnKite:ERunnerMove::Retrieve;
        const float When=Name.StartsWith(TEXT("halcyon"))?(bAfter?22.714f:15.08f):Name.StartsWith(TEXT("grain"))?(bAfter?24.871f:12.876f):Name.StartsWith(TEXT("mountain"))?(bAfter?23.6f:6.946f):bLine?3.13f:bRound?(bAfter?9.339f:1.285f):bGate?(bAfter?2.183f:1.837f):bGift?(bAfter?5.263f:3.016f):(bAfter?2.026f:1.557f);
        if(P->Mode!=Target || P->MoveTime<When)return false;
        Snap(TEXT("Break"));
        UE_LOG(LogTemp,Display,TEXT("BIAN interruption %s at %.3f"),*Name,P->MoveTime);
        Key(true);
        ExitDelay=0;
        bResetKey=true;
        return true;
    }
    // Move-origin discontinuity is deliberate and is never counted as travel.
    if(bResetKey){Key(false);bResetKey=false;}
    ExitDelay+=Dt;
    if(ExitDelay<2.91f)return true;
    auto* M=P->Mill.Get();
    bool OK=P->Resets==StartResets+1 && P->Mode==ERunnerMove::Free && !P->Blocked &&
        P->GetCharacterMovement()->IsMovingOnGround() &&
        FVector::Dist2D(P->GetActorLocation(),FVector(-3100,-150,0))<8.;
    if(Name.StartsWith(TEXT("halcyon")))
    {
        const auto* H=FRiverHalcyon::Find(*P);
        OK=OK && H && !H->bGuided && H->Left==1 && !H->Done;
    }
    else if(Name.StartsWith(TEXT("grain")))
    {
        const auto* G=FRiverGrain::Find(*P);
        UE_LOG(LogTemp,Display,TEXT("BIAN rail reset quay=%d guided=%d left=%d arrived=%d"),
              int32(OK),G?int32(G->bGuided):-1,G?G->Left:-1,G?G->Arrived:-1);
        OK=OK && G && !G->bGuided && G->Left==1 && !G->Arrived;
    }
    else if(Name.StartsWith(TEXT("mountain")))OK=OK && P->Mountain && P->Mountain->Quiet() && P->Mountain->Skips==1 && !P->Mountain->Shows;
    else if(bLine)OK=OK && P->Lookout && P->Lookout->Descents==0 && P->Lookout->Surveys==int32(bAfter) &&
        P->Lookout->Bells==1 && P->Lookout->Stowed();
    else if(bRound)OK=OK && P->Crowd && P->Crowd->Court && P->Crowd->Court->LeftEarly==1 &&
           !P->Crowd->Court->bActive && P->Crowd->Court->Handovers==1;
    else if(bProgramme) OK=OK && P->Intervals==1 && !P->IsHidden() && !P->Programmes && P->Seat==0;
    else if(bGate)
    {
        OK=OK && M && M->Ready() && !M->bEngaged && M->bOpen==bAfter && M->Latches==int32(bAfter)
            && FMath::Abs(M->Gate->GetComponentLocation().Z-(bAfter?162.8:76.8))<.12
            && FMath::Abs(M->Handle->GetComponentLocation().Z-164.5)<.12
            && FMath::Abs(M->Rope->GetComponentScale().Z-(bAfter?15.6/101.6:1.))<.001;
    }
    else
    {
        const int Expected=int(bGift)+int(bAfter);
        OK=OK && P->Kite && P->KiteTransfers==Expected;
        if(OK)
        {
            const FVector At=P->Kite->GetComponentLocation();
            if(Expected==1)OK=P->Swallow==ESwallow::Carried && P->Kite->GetAttachParent()==P->GetMesh()
                && P->Kite->GetAttachSocketName()==TEXT("spine_03") && FVector::Dist(At,P->GetActorLocation())<109;
            else if(Expected==2)
            {
                const FRotator Facing(0,83,0);
                const FTransform Court(Facing,FVector(-5517.3,-3084.3,543.)-Facing.Vector()*96.2);
                OK=P->Swallow==ESwallow::Safe && P->Kite->GetComponentTransform().Equals(P->PassTrack.Last()*Court,.002);
            }
            else OK=P->Swallow==ESwallow::Missing && P->Kite->GetComponentTransform().Equals(
                 P->PickTrack[0]*FTransform(FVector(-4269.,-1127.,617.04)),.002);
        }
    }
    Snap(TEXT("Regained"));
    Finish(OK,OK?TEXT("Input interrupt recovered"):TEXT("Input interrupt mismatch"));
    return true;
}

void ARiverProbe::FestivalInput(int32 Action)
{
    const FKey Keys[]={EKeys::Invalid,EKeys::E,EKeys::Gamepad_FaceButton_Left,EKeys::SpaceBar,
        EKeys::Gamepad_FaceButton_Bottom,EKeys::Escape,EKeys::Gamepad_FaceButton_Right};
    auto* PC=CastChecked<APlayerController>(P->GetController());
    auto* GC=GetWorld()->GetGameViewport();
    PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
        Keys[FMath::Abs(Action)],Action>0?IE_Pressed:IE_Released,Action>0?1.f:0.f,false,FPlatformTime::Cycles64()));
    PendingKey=FMath::Max(0,Action);
    if(Action>0)++KeyTaps;
}
