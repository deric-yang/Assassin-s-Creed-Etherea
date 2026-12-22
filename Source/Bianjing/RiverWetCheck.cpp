#include "RiverProbe.h"
#include "RiverLights.h"
#include "RiverTraffic.h"
#include "RiverCrowd.h"
#include "RiverPassage.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"

void ARiverProbe::StartChannel()
{
    P->bClear=!Name.Contains(TEXT("Hint"));
    P->StrideOff();P->StrollOff();
    auto* PC=CastChecked<APlayerController>(P->GetController());
    if(Name.Contains(TEXT("Home")) && GUsingNullRHI)P->DisableInput(PC);
    const bool East=Name.Contains(TEXT("East"));
    const bool Wall=Name.StartsWith(TEXT("crag"));
    const double S=East?1.:-1.;
    double Y=-2147.,Yaw=East?180.:0.;
    if(Name.Contains(TEXT("Pier")))Y=-3442.;
    if(Name.Contains(TEXT("Shallow")))Y=-3800.;
    if(Name.Contains(TEXT("Mill")) || Name.Contains(TEXT("TowOut")))Y=4095.;
    if(Name.Contains(TEXT("Under")))Y=-6924.;
    if(Name.Contains(TEXT("Wish")))Y=Name.Contains(TEXT("Ship"))?-1541.:Name.Contains(TEXT("Lion"))?737.:Name.Contains(TEXT("Ball"))?746.:-1185.;
    FParse::Value(FCommandLine::Get(),TEXT("LandingY="),Y);
    FVector A(S*1486.,Y,92.16);
    // West towpath over the mouth of the leat. Face the open branch;
    // retain the old east-facing abutment start for the rail diagnostic.
    if(Name.Contains(TEXT("MillTow")))
    {
        A.X=-2012.;Yaw=180.;
    }
    if(Name.Contains(TEXT("Mill")) && !East)
    {
        for(double Level:{18.,55.,85.,123.})
        {
            const FVector Line(A.X,A.Y,Level);
            FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverTow),false,P);
            FHitResult H;
            if(GetWorld()->LineTraceSingleByChannel(H,Line,Line+FRotator(0.,Yaw,0.).Vector()*285.,ECC_Pawn,Params))
                UE_LOG(LogTemp,Display,TEXT("BIAN tow sample %.1f at %s shape %s %s"),Level,
                    *H.ImpactPoint.ToCompactString(),*GetNameSafe(H.GetActor()),*GetNameSafe(H.GetComponent()));
        }
    }
    if(Wall)
    {
        A=FVector(6275.,-5750.,92.16);Yaw=180;
        if(Name.Contains(TEXT("Corner"))){A=FVector(6275.,765.,92.16);}
        if(Name.Contains(TEXT("Tea"))){A=FVector(-2430.,-399.,92.16);Yaw=-90.;}
        if(Name.Contains(TEXT("Side"))){A=FVector(-1790.,-1127.,92.16);Yaw=180.;}
        if(Name.Contains(TEXT("Tower"))){A=FVector(6010.,1025.,1152.16);Yaw=-90.;}
        if(Name.Contains(TEXT("Inner"))){A=FVector(5490.,-558.,1152.16);Yaw=-90.;}
        if(Name.Contains(TEXT("Roof"))){A=FVector(6181.,-256.,1827.16);Yaw=180.;}
        if(Name.Contains(TEXT("Pier"))){A=FVector(6310.,543.,92.16);Yaw=180.;}
        if(Name.Contains(TEXT("Verge"))){A=FVector(-2360.,-1580.,92.16);Yaw=90.;}
        if(Name.Contains(TEXT("Bow"))){A=FVector(3530.,756.,92.16);Yaw=90.;}
        if(Name.Contains(TEXT("West"))){A=FVector(5180.,-2190.,92.16);Yaw=0.;}
    }
    OriginSpot=Last=A;
    FixedEye=FRotator(0,Yaw,0).Vector();
    P->SetActorLocationAndRotation(A,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    P->GetCharacterMovement()->StopMovementImmediately();
    P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    PC->SetControlRotation(FRotator(-12,Yaw,0));
    if(!GUsingNullRHI && Name.Contains(TEXT("Lens")))
    {
        Inspection=GetWorld()->SpawnActor<ACameraActor>();
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(Inspection);
    }
    WetCSV=TEXT("frame,time,mode,x,y,z,yaw,cameraX,cameraY,cameraZ,gap,phase,u,v,speed,rise,side,near,coast,lipX,lipY,lipZ,inX,inY,wish,age,drift,reach,words\n");
}
// Log the exact transforms of nearby moving assets for replay against
// the visible swimmer. Boat origin, heading, roll and pitch all matter.
void ARiverProbe::GaugeFleet()
{
    if(!P->Crowd || !P->Crowd->Traffic)return;
    const auto Pos=P->GetActorLocation();
    auto& River=*P->Crowd->Traffic;
    auto Mark=[&](int32 I,const FString& Label,const FTransform& T)
    {
        const FVector Q=T.GetLocation();
        const FRotator R=T.Rotator();
        const FVector S=T.GetScale3D();
        Flotilla+=FString::Printf(TEXT("%d,%.5f,%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f\n"),
            Frame,Seconds,I,*Label,Q.X,Q.Y,Q.Z,R.Yaw,R.Pitch,R.Roll,S.X,S.Y,S.Z);
    };
    auto Part=[&](int32 I,const UStaticMeshComponent* Mesh)
    {
        if(!Mesh || !Mesh->GetStaticMesh() || !Mesh->IsVisible())return;
        const FString Label=Mesh->GetStaticMesh()->GetName();
        Mark(I,Label.StartsWith(TEXT("SM_"))?Label.Mid(3):Label,Mesh->GetComponentTransform());
    };
    for(int32 I=0;I<River.Fleet.Num();I++)
    {
        const auto& B=River.Fleet[I];
        if(FVector::DistSquared2D(Pos,B.Location)>1370.*1370.)continue;
        Part(I,B.Hull);
        if(!B.Hitch.IsNearlyZero())
        {
            const int32 Side=B.Hitch.X>0?1:-1;
            Mark(I,TEXT("Hitch"),FTransform(FRotator(0.,Side*90.,0.),FVector(Side*890.1,B.Hitch.Y,-185.)));
            Part(I,B.Painter);
        }
    }
    for(int32 I=0;I<River.Lights.Num();I++)
    {
        const auto& L=River.Lights[I];
        if(L.Cup && FVector::DistSquared2D(Pos,L.Cup->GetComponentLocation())<465.*465.)Part(I+100,L.Cup);
    }
    if(P->Passage && P->Passage->bReady && FVector::DistSquared2D(Pos,P->Passage->Vessel.GetLocation())<830.*830.)
        Mark(99,TEXT("PassageBoat"),P->Passage->Vessel);
}

void ARiverProbe::ChannelReport(FJsonObject& J)
{
    const auto* W=P->Traverse.Get();
    if(P->Crowd && P->Crowd->Traffic)
    {
        const auto& T=*P->Crowd->Traffic;
        J.SetNumberField(TEXT("lantern_waves"),T.LampRipples);
        J.SetNumberField(TEXT("lantern_away"),T.Furthest);
        J.SetNumberField(TEXT("lantern_nearest"),T.ClosestPair);
        J.SetNumberField(TEXT("lantern_speed"),T.FastestLight);
    }
    J.SetNumberField(TEXT("wish_bits"),W->Wish.ReadMask);
    J.SetNumberField(TEXT("wish_last"),W->Wish.LastRead);
    J.SetBoolField(TEXT("wish_filed"),W->Wish.ReadCount()>0 && W->Wish.bStored);
    J.SetNumberField(TEXT("wish_turns"),CuesSeen);
    J.SetNumberField(TEXT("wish_calls"),W->Wish.Times);
    J.SetNumberField(TEXT("wish_sent"),W->Wish.Sent);
    J.SetNumberField(TEXT("wet_grabs"),W->WetGrabs);
    J.SetNumberField(TEXT("wet_returns"),W->WetReturns);
    J.SetNumberField(TEXT("swims"),W->Entries);
    if(W->Entries>0)J.SetStringField(TEXT("water_entry"),FirstSwim.ToCompactString());
    J.SetNumberField(TEXT("swim_m"),W->Swum);
    J.SetNumberField(TEXT("swim_strokes"),W->Breaths);
    J.SetNumberField(TEXT("swim_exit"),W->Exits);
    J.SetNumberField(TEXT("boat_adjust"),W->BoatDeflections);
    J.SetNumberField(TEXT("ripples"),W->Ripples);
    J.SetNumberField(TEXT("grabs"),W->WallGrabs);
    J.SetNumberField(TEXT("tops"),W->WallTops);
    if(P->RiverLights)
    {
        const auto& L=*P->RiverLights;
        J.SetNumberField(TEXT("pins"),L.Gate.Num());
        J.SetNumberField(TEXT("swings"),L.LanternTouches);
        J.SetNumberField(TEXT("pendulum_deg"),FMath::RadiansToDegrees(L.MaximumSwing));
        J.SetNumberField(TEXT("lantern_margin"),L.NearestLight);
    }
    J.SetNumberField(TEXT("corners"),W->Corners);
    J.SetNumberField(TEXT("climb_m"),W->Risen);
    J.SetNumberField(TEXT("across_m"),W->Along);
    J.SetNumberField(TEXT("kicks"),W->Kicks);
    J.SetNumberField(TEXT("blocked_rise"),W->Slips);
    J.SetNumberField(TEXT("bottom"),LowWet);
    J.SetNumberField(TEXT("highest"),MaxHeight);
    J.SetNumberField(TEXT("max_change"),MaxWetShift);
    J.SetStringField(TEXT("end_pos"),P->GetActorLocation().ToCompactString());
    if(!Flotilla.IsEmpty() || FParse::Param(FCommandLine::Get(),TEXT("RiverShoals")))
        FFileHelper::SaveStringToFile(TEXT("frame,t,i,mesh,x,y,z,yaw,pitch,roll,sx,sy,sz\n")+Flotilla,*(RootFolder/TEXT("Fleet.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    FFileHelper::SaveStringToFile(WetCSV,*(RootFolder/TEXT("Channel.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
void ARiverProbe::Channel(float Dt)
{
    if(Index==7 && Name.Contains(TEXT("Home")) && Name.Contains(TEXT("Wish")))
    {
        BreezeVisit(Dt);
        return;
    }
    ++Frame;Seconds+=Dt;
    const auto M=P->Mode;
    auto* W=P->Traverse.Get();
    const auto Pos=P->GetActorLocation();
    const bool Wall=Name.StartsWith(TEXT("crag"));
    const bool Mill=Name.Contains(TEXT("Mill"));
    const bool Under=Name.Contains(TEXT("Under"));
    const bool Fleet=Name.Contains(TEXT("Fleet"));
    const bool Tow=Name.Contains(TEXT("MillTow"));
    const bool Read=Name.Contains(TEXT("Wish"));
    const bool Home=Read && Name.Contains(TEXT("Home"));
    const bool Keys=Home && !GUsingNullRHI && Name.Contains(TEXT("Keys"));
    const bool Early=Name.Contains(TEXT("Leave")) && !Name.Contains(TEXT("Leaves"));
    const bool Soft=Name.Contains(TEXT("Soft"));
    const int32 Page=Name.Contains(TEXT("Ship"))?1:Name.Contains(TEXT("Ball"))?2:Name.Contains(TEXT("Lion"))?3:0;
    const bool Jump=Name.Contains(TEXT("Leap"));
    const bool Rail=Name.Contains(TEXT("TowOut")) || Name.Contains(TEXT("TowIn"));
    const bool Kick=Name.Contains(TEXT("Kick"));
    const bool Corner=Name.Contains(TEXT("Corner"));
    const bool Drop=Name.Contains(TEXT("Drop"));
    const bool Touch=Name.Contains(TEXT("Touch"));
    auto* PC=CastChecked<APlayerController>(P->GetController());
    const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
    // Real player bindings write the axes every frame. A key-driven
    // crossing must send the key state as well as releasing it for the
    // floating lantern. The batch-only world has no input viewport.
    auto Paddle=[&](bool Down)
    {
        if(!Keys || StartDrum==int32(Down))return;
        auto* GC=GetWorld()->GetGameViewport();
        PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
            EKeys::W,Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
        StartDrum=int32(Down);
        Trait(TEXT("home_paddle_keys"));
    };
    if(M!=ERunnerMove::Swim)Paddle(false);
    SampleBody(P->GetMesh(),Dt);
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverShoals")))GaugeFleet();
    if(Inspection)
    {
        const bool bProfile=Name.Contains(TEXT("Profile")) && M!=ERunnerMove::Swim;
        const bool bBerth=Name.Contains(TEXT("Berth"));
        const double Az=bBerth?(Name.Contains(TEXT("Left"))?-94.:98.):bProfile?-112.:Wall?(Name.Contains(TEXT("Edge"))?104.:136.):(Name.Contains(TEXT("Front"))?25.:86.);
        const bool bHigh=Name.Contains(TEXT("High"));
        const double Pitch=bHigh?51.:bBerth?9.:M==ERunnerMove::Swim?21.:7.;
        const bool OnRail=bProfile && Rail && Name.Contains(TEXT("Perch"));
        const double Range=bHigh?434.:bBerth?395.:OnRail?439.:bProfile?371.:Wall?286.:252.;
        const FVector Focus=Pos+(bBerth?P->GetActorForwardVector()*21.+FVector(0,0,M==ERunnerMove::Swim?5.:0.):bProfile?P->GetActorForwardVector()*28.+FVector(0,0,OnRail?13.:-17.):FVector(0,0,M==ERunnerMove::Swim?13.:0.));
        const FVector From=Focus+FRotator(Pitch,P->GetActorRotation().Yaw+Az,0).Vector()*Range;
        Inspection->SetActorLocationAndRotation(From,(Focus-From).Rotation());
        Inspection->GetCameraComponent()->FieldOfView=58;
    }
    WetCSV+=FString::Printf(TEXT("%d,%.4f,%d,%.3f,%.3f,%.3f,%.2f,%.3f,%.3f,%.3f,%.2f,%.5f,%.4f,%.4f,%.2f,%.4f,%.4f,%d,%d,%.4f,%.4f,%.4f,%.6f,%.6f,%d,%.5f,%.5f,%.5f,%.5f\n"),
        Frame,Seconds,int32(M),Pos.X,Pos.Y,Pos.Z,P->GetActorRotation().Yaw,Eye.X,Eye.Y,Eye.Z,
        W->Facade,W->Stroke,W->Stick.X,W->Stick.Y,W->SwimSpeed,W->Risen,W->Along,int32(W->bBank),
        int32(W->FinishingStroke()),W->LandingLip().X,W->LandingLip().Y,W->LandingLip().Z,W->Face.X,W->Face.Y,W->Wish.Kind,
        W->Wish.Age,W->Wish.Drift,W->Wish.Reach(),W->Wish.Words());
    MaxHeight=FMath::Max(MaxHeight,float(Pos.Z));
    LowWet=FMath::Min(LowWet,Pos.Z);
    MaxWetShift=FMath::Max(MaxWetShift,FVector::Dist(Last,Pos));
    Distance+=FVector::Dist(Last,Pos);Last=Pos;
    auto Take=[&](const FString& Key){
        if(!GUsingNullRHI && !WetTaken.Contains(Key)){Snap(Key);WetTaken.Add(Key);}
    };
    if(Seconds<.44f || Frame<34)return;
    if(Name.Contains(TEXT("Pier")) && !Wall && !W->Entries && M==ERunnerMove::Free && P->Passage && P->Passage->bReady)
    {
        const FVector Local=P->Passage->Vessel.InverseTransformPosition(Pos);
        if(Pos.X>-1062.)Take(TEXT("ForeStep"));
        if(Pos.X>-989.)Take(TEXT("Rim"));
        if(Pos.X>-936.)Take(TEXT("CrossRim"));
        if(Pos.X>-883.)Take(TEXT("LiftOff"));
        if(Local.Y<68.)Take(TEXT("DeckEdge"));
        if(Local.Y<23.)Take(TEXT("Slats"));
        if(Local.Y<-12.)Take(TEXT("Load"));
        if(Local.Y<-62.)Take(TEXT("WaterEdge"));
        if(Local.Y<-103.)Take(TEXT("Below"));
        if(Pos.Z<-71.)Take(TEXT("Flank"));
    }
    const bool Shelf=Read && Name.Contains(TEXT("Shelf"));
    const bool Chain=Read && Name.Contains(TEXT("Leaves"));
    const int32 Expected=Shelf?FRiverWish::Count:Chain?Page+1:Early?0:1;
    if(Read && (Shelf || (W->Exits>0 && M==ERunnerMove::Free && HaltTime>.518)) && Index<6 &&
       (Shelf || Name.Contains(TEXT("Book"))))
    {
        if(Seconds>39.){Finish(false,TEXT("Book timed out"));return;}
        if(Index==0)
        {
            int32 NewestLeaf=INDEX_NONE;
            const int32 Stored=FRiverWish::ReadBook(NewestLeaf,Shelf);
            if(W->Wish.ReadCount()!=Expected || (Expected && (Stored!=W->Wish.ReadMask || !W->Wish.bStored ||
                NewestLeaf!=(Shelf?FRiverWish::Count-1:Page))))
            {
                Finish(false,TEXT("Unexpected stored wish"));return;
            }
            P->ShowMap();
            if(!Shelf){SurveyFixture();P->Scroll.Turn(*P,FRiverWish::Chart);}
            CuesSeen=0;++Index;
        }
        else if(Index==1 && P->Scroll.TurnTime>.62)
        {
            Take(TEXT("Book"));++Index;
        }
        else if(Index==2 && P->Scroll.TurnTime>.85)
        {
            if(Shelf)P->ReadLetters();else P->ChangeCoat();
            if(!Expected)
            {
                if(P->Scroll.Leaf!=INDEX_NONE){Finish(false,TEXT("Unseen page revealed"));return;}
                Index=5;
            }
            else Index=3;
        }
        else if(Index==3 && P->Scroll.TurnTime>.413)
        {
            const int32 Which=P->Scroll.Leaf-FRiverWish::FirstLeaf;
            if(!P->bMap || !W->Wish.HasRead(Which) || !W->Letters.IsValidIndex(Which) || !W->Letters[Which] ||
               (Expected>1 && Which!=Expected-CuesSeen-1) || (!CuesSeen && Which!=W->Wish.LastRead))
            {
                Finish(false,TEXT("Bad painted leaf"));return;
            }
            Take(FString::Printf(TEXT("Leaf%d"),Which+1));
            ++CuesSeen;++Index;
        }
        else if(Index==4 && P->Scroll.TurnTime>.678)
        {
            if(Name.Contains(TEXT("Home")))
            {
                if(P->Resets!=StartResets || W->Entries!=1 || W->Exits!=1 || W->Slips || P->Blocked ||
                   W->Swum<12. || W->Wish.Times!=1 || W->Wish.Sent!=1 || !W->Wish.HasRead(Page) || W->Wish.Held())
                {Finish(false,TEXT("Unexpected recovery before the visit"));return;}
                // Keep this pawn, this unsuspended world and its household
                // clock. Remain at the landing and use the open book.
                P->StrideOff();P->StrollOff();
                if(!GUsingNullRHI && !Keys)P->EnableInput(PC);
                Index=7;LeafStep=4;TestCount=1;HaltTime=0.f;
                OriginSpot=Pos;
                Trait(TEXT("home_land"),Seconds);
                Trait(TEXT("home_water_m"),Distance*.01);
            }
            else if(CuesSeen<Expected){P->PreviousPlace();Index=3;}
            else
            {
                P->PreviousPlace();
                if(P->Scroll.Leaf!=W->Wish.LastRead+FRiverWish::FirstLeaf)
                {Finish(false,TEXT("Painted leaf did not wrap"));return;}
                P->NextPlace();P->Leave();
                if(!P->bMap || P->Scroll.Leaf!=INDEX_NONE){Finish(false,TEXT("Unable to close leaf"));return;}
                Index=5;
            }
        }
        else if(Index==5 && P->Scroll.TurnTime>.352)
        {
            Take(TEXT("Return"));P->ShowMap();++Index;
            if(P->bMap || CuesSeen!=Expected){Finish(false,TEXT("Painted leaves incomplete"));return;}
            if(Shelf)Finish(true,TEXT("Four leaves reopened"));
        }
        return;
    }
    if(Read && Name.Contains(TEXT("Book")) && !bReady)
    {
        FVector L;
        if(!P->bMap)
        {
            P->ShowMap();SurveyFixture();
            auto& S=P->Scroll;
            S.bOnPaper=true;
            S.Pointer=S.Now.Paper(S.Landmark(*P,FRiverWish::Chart));
            P->PointAt();P->PickUp();
        }
        if(!P->bMap || P->ChartPage!=FRiverWish::Chart || W->Wish.Waypoint(*P,L)!=Page)
        {
            Finish(false,TEXT("Could not locate lantern on map"));return;
        }
        if(P->Scroll.TurnTime>.517)Take(TEXT("Chart"));
        if(P->Scroll.TurnTime>.724)
        {
            P->Use();
            P->ShowMap();
            if(P->Bookmark!=FRiverWish::Chart || P->bMap){Finish(false,TEXT("Bookmark failed"));return;}
            bReady=true;
        }
        return;
    }
    if(Read && bReady && M==ERunnerMove::Free && !W->Exits)Take(TEXT("Mark"));
    if(Name.StartsWith(TEXT("eddyLatch"))){Latch(Dt);return;}
    if(Tow && Rail && Name.Contains(TEXT("Perch")) && !bLeftBank)
    {
        // The rail is only one boot wide. Photograph each support
        // change at the same world positions irrespective of frame rate.
        const double Step=-2227.-Pos.X;
        if(Step>-1.)Take(TEXT("Sill"));
        if(Step>5.)Take(TEXT("Advance"));
        if(Step>14.)Take(TEXT("Roll"));
        if(Step>25.)Take(TEXT("Breakaway"));
        if(Step>33.)Take(TEXT("Fling"));
        if(Step>43.)Take(TEXT("Extending"));
        if(Step>53.)Take(TEXT("Reach"));
        if(Step>63.)Take(TEXT("Empty"));
        if(Step>74.)Take(TEXT("Yield"));
        if(Step>96.)Take(TEXT("Lift"));
        if(Step>127.)Take(TEXT("Dropping"));
        if(Step>191.)Take(TEXT("Saw"));
    }
    const bool Done=(Wall?(W->WallTops || (W->WallGrabs && (Drop || Kick))):W->Exits) && M==ERunnerMove::Free;
    if(Done)
    {
        W->Stick=FVector2D::ZeroVector;
        HaltTime+=Dt;
        if(HaltTime>.124)Take(Kick?TEXT("Kick"):TEXT("Over"));
        if(Read && Name.Contains(TEXT("Book")) && Index<6)return;
        if(P->GetCharacterMovement()->IsMovingOnGround() && HaltTime>.51)
        {
            // The hop and free fall beyond the rail are in the air,
            // not part of the wet span. Check the two banks separately.
            const bool InSpan=FirstSwim.X<-2241. && FirstSwim.X>-2960. && FirstSwim.Y>3865. &&
                FirstSwim.Y<4335. && Pos.Y>4335. && Pos.X<-4800. && W->Swum>22. && Distance>3520.;
            const bool OutSpan=FirstSwim.X>-1272. && FirstSwim.X<0. && Pos.X>1272. && W->Swum>18.;
            const bool OverRail=W->WallGrabs && W->WallTops && (Tow?InSpan:OutSpan);
            FVector Lantern;
            const bool Turned=!Read || !Name.Contains(TEXT("Book")) || (bReady && P->Bookmark==FRiverWish::Chart &&
                W->Wish.ReadCount()==Expected && (Early || Expected==FRiverWish::Count || W->Wish.Waypoint(*P,Lantern)!=Page));
            const bool Card=!Read || (Turned && W->Wish.Times==1 && W->Wish.Sent==(Early || Soft?0:1)
                && (Early?W->Wish.ReadMask==0:W->Wish.HasRead(Page)) && !W->Wish.Held());
            const bool Reached=Wall ? W->WallGrabs>0 && (Drop || (Kick?W->Kicks>0:W->WallTops>0)) && (!Corner || W->Corners>=2)
                : W->Swum>(Under?21.:Tow?22.:Mill?52.:12.) && W->Breaths>=3 && W->Entries==1 && W->Exits==1 &&
                    (!Mill || Pos.X< (Tow?-4800.:-2320.)) && (!Under || Pos.Y>-5650.) && (!Fleet || W->BoatDeflections>0) &&
                    (!Jump || P->Springs>0) && (!Rail || OverRail) && Card;
            Finish(Reached && !W->Slips && P->Resets==StartResets && !P->Blocked,Reached?TEXT("Back on foot"):TEXT("Missed waypoint"));
            return;
        }
    }
    else if(M==ERunnerMove::Free)
    {
        const double Dist=FVector::Dist2D(OriginSpot,Pos);
        if(Jump || Rail)P->StrideOn();
        W->Stick=FVector2D(1,0);
        P->AddMovementInput(FixedEye,1,true);
        if(!bIssued && ((Wall && Dist>(Name.Contains(TEXT("Roof"))?18.:79.)) || ((Jump || Rail) && Dist>(Tow && Rail?125.:99.))))
        {
            bIssued=true;P->Spring();
        }
        if(bIssued && !Wall && Dist>168.)P->Unpress();
        if(Pos.Z>147)Take(TEXT("Leap"));
    }
    else if(M==ERunnerMove::Wall)
    {
        P->StrideOn();
        const float T=P->MoveTime;
        W->Stick=FVector2D(1,0);
        if(T>.213)Take(TEXT("Reach"));
        if(T>.592)Take(TEXT("High"));
        if(T>1.07)Take(TEXT("Heel"));
        if(T>1.4)Take(TEXT("Hand"));
        if(Name.Contains(TEXT("Roof")))
        {
            if(T>1.67)Take(TEXT("Beam"));
            if(T>2.06)Take(TEXT("ReachBack"));
            if(T>2.71)Take(TEXT("Lintel"));
            if(T>3.02)Take(TEXT("Tuck"));
            if(T>3.92)Take(TEXT("Across"));
            if(T>4.43)Take(TEXT("Lip"));
        }
        if(T>2.45)Take(TEXT("Look"));
        if(T>3.48)Take(TEXT("Wall"));
        if(Corner && T>.55)
        {
            if(W->Corners<1 || (W->Corners==1 && Pos.X>6000 && Pos.Z<235))W->Stick=FVector2D(0,1);
            if((W->Corners==1 && Pos.Z>=462) || (W->Corners==2 && Pos.Y<696))W->Stick=FVector2D(0,-1);
        }
        if(Name.Contains(TEXT("Inner")) && T>.42 && (W->Corners<2 || Pos.X>5495.))
        {
            W->Stick=FVector2D(0,1);
        }
        if(!Name.Contains(TEXT("Inner")) && !Corner && !Kick && !Drop && T>.315 && T<1.05 && !Name.Contains(TEXT("Still")))
        {
            W->Stick=FVector2D(T<.55?-.37:0.,T<.72?1.:0.);
        }
        if(Name.Contains(TEXT("Delay")) && bLeftBank && T<MarkSeconds+1.18f)W->Stick=FVector2D::ZeroVector;
        if(W->bUnder && !bLeftBank){bLeftBank=true;MarkSeconds=T+.29f;}
        if(T>1.7 && (Drop || Kick)){if(Kick)P->Spring();else P->Use();}
    }
    else if(M==ERunnerMove::Swim)
    {
        if(!bLeftBank){FirstSwim=Pos;MarkSeconds=Seconds;bLeftBank=true;}
        const double T=Seconds-MarkSeconds;
        if(Read)
        {
            auto& Card=W->Wish;
            if(!Card.Times && T>.53f && Card.Nearest(*P)==Page)
            {
                Paddle(false);
                W->Stick=FVector2D::ZeroVector;
                Take(TEXT("Found"));
                if(T>.836f)P->Use();
                return;
            }
            if(Card.Held())
            {
                Paddle(false);
                W->Stick=FVector2D::ZeroVector;
                if(Card.Age>.261)Take(TEXT("Turn"));
                if(Card.Age>.552)Take(TEXT("Lean"));
                if(Card.Age>.845)Take(TEXT("Lift"));
                if(Card.Age>1.14)Take(TEXT("Handle"));
                if(Card.Age>1.65)Take(TEXT("Quill"));
                if(Card.Age>2.43)Take(TEXT("Letter"));
                if(Card.Age>3.82)Take(TEXT("Read"));
                if(Card.Age>4.95)Take(TEXT("Watch"));
                if(Card.Drift<0.)
                {
                    const double Cancel=Name.Contains(TEXT("Thumb"))?1.028:Name.Contains(TEXT("Open"))?.796:.454;
                    if(Early && Card.Age>Cancel)P->Leave();
                    else if(Card.Age>5.47){if(Soft)P->Use();else P->Spring();}
                }
                if(Card.Drift>.205)Take(TEXT("SetFree"));
                if(Card.Drift>.453)Take(TEXT("Ease"));
                if(Card.Drift>.787)Take(TEXT("Ride"));
                return;
            }
            if(Card.Times)Take(TEXT("After"));
        }
        if(Name.StartsWith(TEXT("eddyFlux")))
        {
            constexpr double More[]={.059,.154,.226,.305,.363,.447,.495,.566,.78,1.305,1.746,2.485,3.738,4.096,4.343};
            for(int I=0;I<UE_ARRAY_COUNT(More);I++)if(T>More[I])Take(FString::Printf(TEXT("Droplet%02d"),I));
        }
        if(T>.106)Take(TEXT("Splash"));
        if(T>.618)Take(TEXT("Stroke"));
        if(T>1.11)Take(TEXT("Break"));
        if(T>1.698)Take(TEXT("Pause"));
        if(Name.Contains(TEXT("Reeds")))
        {
            if(T>1.026)Take(TEXT("Spread"));
            if(T>1.538)Take(TEXT("Ripples"));
            if(T>2.813)Take(TEXT("StrokeAgain"));
            if(T>5.3)Take(TEXT("Lanes"));
            if(T>7.642)Take(TEXT("HoldSide"));
            if(T>8.56)Take(TEXT("Avoid"));
            if(T>9.24)Take(TEXT("Stern"));
            if(T>10.12)Take(TEXT("Past"));
            if(T>11.4)Take(TEXT("Crossing"));
        }
        if(T>2.18)Take(TEXT("Tread"));
        if(T>3.44)Take(TEXT("Pull"));
        if(T>3.87)Take(TEXT("Drift"));
        if(T>4.31)Take(TEXT("Glide"));
        if(T>6.02)Take(TEXT("Wake"));
        if(W->bBank && T>3.)Take(TEXT("Bank"));
        if(T>3.1 && !Name.Contains(TEXT("Calm")))P->StrideOn();
        if(W->FinishingStroke() && T>3.)Take(TEXT("Coast"));
        if(W->bBank && T>3. && W->SwimSpeed<27.)Take(TEXT("Gather"));
        if(Keys)Paddle(!(T>1.16 && T<2.27));
        else W->Stick=FVector2D((T>1.16 && T<2.27)?0:1,0);
        if(Under && Pos.X>-725 && Index==0)Index=1;
        if(Under && Pos.Y>-5150 && Index==1)Index=2;
        if(Under)
        {
            if(Pos.Y>-6320)Take(TEXT("Reed"));
            PC->SetControlRotation(FRotator(-10.,Index==0?0.:Index==1?90.:180.,0));
        }
        // A loaded boat can divert the 30 Hz crossing by five metres.
        // Steer back toward the middle of the leat after passing its bow.
        // This uses the player's view and forward input, never a warp.
        if(Mill && !Tow && Index==0 && Name.Contains(TEXT("Finish")) && Pos.X<-276.)
        {
            const double Aim=FMath::Atan2(Pos.Y-OriginSpot.Y,172.);
            PC->SetControlRotation(FRotator(-11.,180.+FMath::Clamp(FMath::RadiansToDegrees(Aim),-58.,58.),0));
        }
        if(Mill && Pos.X<-1922.)Take(TEXT("Arch"));
        if(Mill && Pos.X<-3720.)Take(TEXT("House"));
        if(Mill && Pos.X<-5060.)Index=1;
        if(Mill && Index==1)PC->SetControlRotation(FRotator(-11.,90.,0));
        if(Touch && W->bBank && T>3. && (!Mill || Index==1 || !Name.Contains(TEXT("Finish"))))P->Spring();
    }
    else if(M==ERunnerMove::Crest)
    {
        const float T=P->MoveTime/P->MoveDuration;
        if(T>.042f)Take(TEXT("Brace"));
        if(T>.117f)Take(TEXT("Catch"));
        if(Name.Contains(TEXT("Berth")))
        {
            if(T>.167f)Take(TEXT("Ballast"));
            if(T>.249f)Take(TEXT("LeftStep"));
            if(T>.356f)Take(TEXT("Reaching"));
            if(T>.421f)Take(TEXT("Top"));
            if(T>.458f)Take(TEXT("Wrest"));
        }
        if(T>.217f)Take(TEXT("Hold"));
        if(T>.295f)Take(TEXT("Weight"));
        if(T>.399f)Take(TEXT("Arc"));
        if(T>.442f)Take(TEXT("Curl"));
        if(T>.479f)Take(TEXT("Plant"));
        if(T>.507f)Take(TEXT("Haul"));
        if(T>.571f)Take(TEXT("Bend"));
        if(T>.661f)Take(TEXT("Clear"));
        if(T>.786f)Take(TEXT("Land"));
    }
    if(P->Resets>StartResets || W->Slips || P->Blocked || Seconds>(Mill?46.:Under?29.:Corner?27.:Wall?23.:30.))
        Finish(false,TEXT("Lost contact, obstructed, or out of time"));
}
