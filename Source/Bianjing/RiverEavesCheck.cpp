#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverRobe.h"
#include "RiverVeil.h"
#include "Misc/FileHelper.h"
#if WITH_EDITOR
#include "RiverLaneSteps.h"
#endif
#include "RiverRitual.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "RiverSurvey.h"
#include "RiverDistrict.h"
#include "RiverGarden.h"
#include "RiverWayfare.h"
#include "Components/CapsuleComponent.h"
#include "RiverSpire.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "RiverAssets.h"
#include "Sound/SoundBase.h"
#include "GameFramework/CharacterMovementComponent.h"
void ARiverProbe::EavesShow(float Dt)
{
    if(!P->Eaves){Finish(false,TEXT("Eaves unavailable"));return;}
    auto& Hall=*P->Eaves;
    if(Name.Contains(TEXT("Strollers")))
#include "RiverStrollCheck.inl"
    if(Name.Contains(TEXT("Earshot"))){HearNeighbours();return;}
    if(Name.Contains(TEXT("QuietRooms"))){QuietRooms(Dt);return;}
    if(Name.Contains(TEXT("EastWind"))){ScoreRoute(Dt);return;}
    if(Name.Contains(TEXT("Cabinet"))){PrimerProof(Dt);return;}
    if(Name.Contains(TEXT("Intervals"))){HearWheel(Dt);return;}
    if(Name.Contains(TEXT("Footings")))
    {
        if(Seconds<1.5f)return;
        struct FLedge {const TCHAR* Mesh;FVector Places[3];};
        static const FLedge Checks[]={
            #include "RiverFootings.inl"
        };
        // Check what the pawn actually touches. An old box, a duplicate
        // in the map or the HISM default collision setting can all mask it.
        FCollisionQueryParams Query(SCENE_QUERY_STAT(MeasureLedges),false,P);
        int32 Correct=0;
        for(const auto& Block:Checks)
            for(const auto& StandOn:Block.Places)
            {
                const FVector Position=StandOn*100.;
                FHitResult Hit;
                const bool Solid=GetWorld()->LineTraceSingleByChannel(Hit,Position+FVector(0.,0.,48.),
                        Position-FVector(0.,0.,54.),ECC_Pawn,Query);
                auto* Wall=Cast<UStaticMeshComponent>(Hit.GetComponent());
                const FString Actual=Wall?GetNameSafe(Wall->GetStaticMesh()):TEXT("air");
                const double Delta=Solid?FMath::Abs(Hit.ImpactPoint.Z-Position.Z):102.;
                Peak(TEXT("ledge_cm"),Delta);
                if(Actual==Block.Mesh && Delta<.75)++Correct;
                else UE_LOG(LogTemp,Warning,TEXT("BIAN footing %s %s -> %s %.3f"),
                    Block.Mesh,*Position.ToCompactString(),*Actual,Delta);
            }
        Peak(TEXT("ledges"),Correct);
        Finish(Correct==18 && UE_ARRAY_COUNT(Checks)==6,TEXT("Measured GLB faces on the six masonry aprons"));return;
    }
    if(Name.Contains(TEXT("Recital")))
    {
        auto& R=Hall.Recital;
        auto& J=Hall.Journal;
        auto StageCue=[&](int32 Stage){RouteStep=Stage;MarkSeconds=Seconds;};
        const bool Hear=FParse::Param(FCommandLine::Get(),TEXT("RecitalTest"));
        if(!RouteAction)
        {
            if(R.Seconds.Num()!=927 || R.Porches.Num()!=83 || R.Lines.Num()!=260 || R.Poses.Num()!=927 ||
               !J.bReady || !J.bIsolated || J.Tales[0].Cast.Num()<2)
            {Finish(false,TEXT("Visitor index or anchors unavailable"));return;}
            if(Name.Contains(TEXT("Assets")))
            {
                for(const auto& Entry:R.Seconds)
                {
                    auto* S=River::Asset<USoundBase>(TEXT("Visitors/VO_")+Entry.Key);
                    if(!S || S->IsLooping() || FMath::Abs(S->GetDuration()-Entry.Value)>.115f)
                    {
                        UE_LOG(LogTemp,Warning,TEXT("BIAN bad wave %s"),*Entry.Key);
                        Finish(false,TEXT("Dialogue duration or loop differs"));return;
                    }
                    Trait(TEXT("recital_assets"));
                }
            }
            // Count actual identities. A sample total does not detect a voiceless
            // pilgrim if that pilgrim's recording was mapped onto a neighbour.
            TSet<int32> OnStage,InStreet;
            for(const auto& Station:Hall.Sites)
            {
                if(Station.Person==INDEX_NONE)continue;
                if(!Hall.People.IsValidIndex(Station.Person))
                {Finish(false,TEXT("Dangling conversation"));return;}
                OnStage.Add(Station.Person);
                if(Station.Work!=ERiverVisit::Tutor && Station.Work!=ERiverVisit::Rumour &&
                   !R.Seconds.Contains(R.Lines.FindRef(Station.Story)))
                {
                    UE_LOG(LogTemp,Warning,TEXT("BIAN inspect opening %s person %d"),*Station.Tag,Station.Person);
                    Finish(false,TEXT("Missing first words"));return;
                }
            }
            for(const auto& Por:R.Porches)
            {
                if(!Hall.People.IsValidIndex(Por.Person) || !R.Seconds.Contains(Por.Key) ||
                    InStreet.Contains(Por.Person) || OnStage.Contains(Por.Person))
                {Finish(false,TEXT("Misplaced courtyard recording"));return;}
                InStreet.Add(Por.Person);
            }
            int32 Extras=0;
            for(int32 Who=0;Who<Hall.People.Num();++Who)
            {
                const auto& N=Hall.People[Who];
                if(N.bCrowdOnly)
                {
                    if(OnStage.Contains(Who) || InStreet.Contains(Who))
                    {Finish(false,TEXT("Speaking actor marked as background"));return;}
                    ++Extras;
                    continue;
                }
                if(!OnStage.Contains(Who) && !InStreet.Contains(Who))
                    UE_LOG(LogTemp,Warning,TEXT("BIAN no recording for %d %s %s %s"),Who,*N.Type,*N.Job,*N.At.ToCompactString());
            }
            Trait(TEXT("cast_spoken"),OnStage.Num());
            Trait(TEXT("voices_assigned"),OnStage.Num()+InStreet.Num());
            Trait(TEXT("passers_by"),Extras);
            if(OnStage.Num()+InStreet.Num()+Extras!=Hall.People.Num())
            {Finish(false,TEXT("Incomplete voice cast"));return;}
            Trait(TEXT("conversations"),R.Lines.Num());
            Trait(TEXT("porches"),R.Porches.Num());
            Trait(TEXT("indexed"),R.Seconds.Num());
            for(auto& T:J.Tales)
                for(const auto& S:T.Scenes)for(const auto& V:S.Value.Lines)
                {
                    if(!R.Seconds.Contains(V.Value.Voice)){Finish(false,TEXT("Missing story voice"));return;}
                    Lessons.Add(V.Value.Voice);
                    Trait(TEXT("readings"));
                }
            RouteAction=1;
        }
        if(Index==6)
        {
            Peak(TEXT("expressions"),R.Fitted);
            Peak(TEXT("full_face_masks"),R.FixedVisages);
            Peak(TEXT("voiced_frames"),R.Vowels);
            Peak(TEXT("visemes"),R.Poses.Num());
            Peak(TEXT("recital_requests"),R.Requests);
            Peak(TEXT("readings_unique"),Lessons.Num());
            Peak(TEXT("started"),R.Started);
            Peak(TEXT("unprompted"),R.Calls);
            Peak(TEXT("missing_waves"),R.Missing);
            Finish(!R.Missing && R.Fitted>9 && R.Fitted+R.FixedVisages==Hall.Loaded && R.Vowels>55 && (!Hear || (R.Calls>=2 && R.Started==R.Requests)) &&
                 P->Resets==StartResets && Lessons.Num()==241 && R.Requests==(Hear?10:8) &&
                 Traits.FindRef(TEXT("questions_read"))==4 && Traits.FindRef(TEXT("answers_read"))==4,
                 TEXT("Chant, lecture, pupil, family and bystanders in reach"));return;
        }
        const float Elapsed=Seconds-MarkSeconds;
        const bool Background=Index<2;
        const auto* Place=Background?nullptr:(Index<4?
            Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==(Index==2?TEXT("Lecturer"):TEXT("Mother"));}):
            &Hall.Sites[J.Tales[0].Cast[5-Index].Site]);
        if(!RouteStep)
        {
            if(Background)
            {
                if(!Hear){++Index;return;}
                const auto& N=Hall.People[R.Porches[Index?22:65].Person];
                Stand(N.At+FVector(0.,Index?-133.:95.,.5),Index?90.:-90.);
            }
            else
            {
                if(!Place){Finish(false,TEXT("Missing station"));return;}
                Stand(Place->Mark-FRotator(0.,Place->Face,0.).Vector()*34.,Place->Face);
            }
            StageCue(1);return;
        }
        const FString Stem=FString::Printf(TEXT("Listener%d"),Index);
        if(Background)
        {
            if(Elapsed>24.){Finish(false,TEXT("Did not hear the neighbours"));return;}
            if(R.Calls==Index+1 && !R.Caption.IsEmpty() && R.Last.StartsWith(TEXT("P")))
            {
                Plate(0,Stem);
                if(Elapsed>2.2 && WetTaken.Contains(Stem))StageCue(2);
            }
            if(RouteStep==2 && R.Caption.IsEmpty()){++Index;RouteStep=0;}
            return;
        }
        if(RouteStep==1)
        {
            if(Elapsed<.54f)return;
            P->Use();
            if(Hall.Selected==INDEX_NONE || &Hall.Sites[Hall.Selected]!=Place)
            {Finish(false,TEXT("Did not open speaker"));return;}
            StageCue(2);return;
        }
        if(RouteStep==4)
        {
            if(Elapsed>2.f){Finish(false,TEXT("Failed to clear speaker"));return;}
            if(P->Mode==ERunnerMove::Free && R.Last.IsEmpty()){++Index;RouteStep=0;}
            return;
        }
        if(Elapsed<.94f)return;
        const FString Expected=Index==2?Hall.Tutor.Read().Recording:
            (Index==3?R.Lines.FindRef(Hall.Speech):J.Recording);
        if(Expected.IsEmpty() || R.Last!=Expected || !R.Caption.IsEmpty())
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN wrong speaker %d %d expected %s heard %s"),Index,RouteStep,*Expected,*R.Last);
            Finish(false,TEXT("Reply and audio out of step"));return;
        }
        if(Elapsed<1.54f)
        {
            Plate(0,Stem+(RouteStep==2?TEXT("Before"):TEXT("After")));
            return;
        }
        if(Name.Contains(TEXT("Uncut")) && Elapsed<R.Length(Expected)+.768f)return;
        if(RouteStep==2)
        {
            Trait(TEXT("questions_read"));
            P->ResponseOne();
            if(Hall.Clicks!=Index-1){Finish(false,TEXT("No reply"));return;}
            StageCue(3);
        }
        else{Trait(TEXT("answers_read"));P->Use();StageCue(4);}
        return;
    }
    if(Name.Contains(TEXT("Reeds"))){JournalRoute(Dt);return;}
    if(Name.Contains(TEXT("Balcony")))
    {
        // Sample what the player actually sees, including the return from
        // an early dismissal. Chart starts facing east. A player arriving
        // by the stairs can be looking in an entirely different direction.
        struct FHeading{float Yaw,Pitch,Leave;};
        constexpr FHeading Views[]={{0,-12,0},{43,-12,0},{104,-16,0},{-85,-10,0},
            {-138,-9,0},{167,-13,.96f},{-44,-21,5.72f},{127,-12,7.89f}};
        const bool Gate=Name.Contains(TEXT("GateTurn"));
        // A mouse delta takes the real Tilt -> PlayerController -> camera manager path.
        // SetControlRotation alone can leave negative pitch signed indefinitely.
        const bool Mouse=Gate && Name.Contains(TEXT("Mouse"));
        const bool Witness=Mouse && Name.Contains(TEXT("Witness"));
        if(Mouse && !Name.Contains(TEXT("Keys")))
        {Finish(false,TEXT("Use the Keys route for bound mouse input"));return;}
        const bool Limits=Mouse && Name.Contains(TEXT("Limits"));
        // The camera manager clamps the pitch after mouse processing. Check the
        // two stops in opposite headings, the yaw seam, and three return times.
        constexpr FHeading Stops[]={{0,51,0},{0,-67,0},{179.9f,51,0},{-179.9f,-67,0},
            {-.1f,51,0},{180,-67,.72f},{-75,51,4.78f},{105,-67,21.61f}};
        static_assert(UE_ARRAY_COUNT(Stops)==UE_ARRAY_COUNT(Views));
        constexpr FHeading Sweeps[]={{150,-12,0},{0,-13,0},{104,-24,0},{-85,-17,0},
            {-174,-49,0},{22,-19,.91f},{-149,-16,15.52f},{170,-14,23.36f}};
        static_assert(UE_ARRAY_COUNT(Sweeps)==UE_ARRAY_COUNT(Views));
        const bool Sun=Name.Contains(TEXT("Gilded"));
        const bool HallTop=Name.Contains(TEXT("LanternSea"));
        const int32 Unlocked=Sun?10:HallTop?11:6;
        const TCHAR* Balcony=Sun?TEXT("Gilded"):HallTop?TEXT("LanternSea"):TEXT("Reading");
        const FMeeting* Spot=Hall.Sites.FindByPredicate([Balcony](const FMeeting& M){return M.Tag==Balcony;});
        auto* PC=Cast<APlayerController>(P->GetController());
        auto* View=PC?PC->PlayerCameraManager.Get():nullptr;
        if(!Spot || !View){Finish(false,TEXT("Overlook unavailable"));return;}
        if(Index>=UE_ARRAY_COUNT(Views))
        {
            Finish((Gate?P->bSurveyed && !Traits.Contains(TEXT("inverted")):(Sun?Hall.bGilded:HallTop?Hall.bFeast:Hall.bBench) && Hall.Visits==Index && !Traits.Contains(TEXT("inverted"))) && Traits.FindRef(TEXT("departures"))==3. &&
                Traits.FindRef(TEXT("balcony_views"))>100.,Gate?TEXT("Gate lookout, turn and return"):TEXT("Balcony, approach and early return"));return;
        }
        // Enter just off the marker from both directions. In particular
        // cross both jade standards at the height of the hanging silk.
        const bool Oblique=(Sun || HallTop) && Name.Contains(TEXT("Oblique"));
        constexpr FHeading Side[]={{41,-14,0},{-46,-18,0},{78,-51,0},{-77,43,0},
            {1,-52,0},{-36,-18,1.92f},{56,-24,4.23f},{-179.8f,-29,8.48f}};
        static_assert(UE_ARRAY_COUNT(Side)==UE_ARRAY_COUNT(Views));
        const FHeading& H=Oblique?Side[Index]:Limits?Stops[Index]:(Mouse?Sweeps[Index]:Views[Index]);
        if(!RouteStep)
        {
            if(Gate)Stand(FVector(Index==2?5132.:Index==3?4835.:4900.,Index==3?65.:0.,1063.),H.Yaw);
            else if(Oblique)Stand(Spot->Mark+FVector(42.,(Index%2==0?-73.:73.),0.),Spot->Face);
            else Stand(Spot->Mark,Spot->Face);
            // Begin within reach of the stop so the delta must actually land
            // there. A discarded mouse event should fail this test.
            VistaFrame=0;
            const float StartPitch=Limits?H.Pitch-FMath::Sign(H.Pitch)*1.25f:H.Pitch;
            PC->SetControlRotation(FRotator(StartPitch,H.Yaw,0.));
            if(Mouse)
            {
                auto* GC=GetWorld()->GetGameViewport();
                PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                    EKeys::MouseY,Limits?(H.Pitch>0.f?36.f:-36.f):2.5f,Dt,1,FPlatformTime::Cycles64()));
            }
            HaltTime=0;
            MarkSeconds=Seconds;RouteStep=1;return;
        }
        // A cold debug placement skips both the climb and the loading
        // painting. Wait here only for the street, then sample the whole
        // camera move from the first player input.
        if(!Gate && RouteStep==1 && !URiverDistrict::Arrival(*P,P->GetActorLocation()))
        {
            if((HaltTime+=Dt)>14.f){Finish(false,TEXT("Balcony did not stream"));return;}
            Peak(TEXT("balcony_stream"),HaltTime);
            MarkSeconds=Seconds;
            return;
        }
        const float T=Seconds-MarkSeconds;
        if(T>(Gate?49.f:23.f)){Finish(false,TEXT("Unable to leave balcony"));return;}
        if(T>.35f)
        {
            const FVector Eye=View->GetCameraLocation();
            const FRotator Dir=View->GetCameraRotation();
            if(WindowCSV.IsEmpty())WindowCSV=TEXT("index,clock,fov,pitch,yaw,roll,x,y,z,active\n");
            WindowCSV+=FString::Printf(TEXT("%d,%.6f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%d\n"),
                Index,T,double(View->GetFOVAngle()),Dir.Pitch,Dir.Yaw,Dir.Roll,Eye.X*.01,Eye.Y*.01,Eye.Z*.01,
                int32(P->Mode==(Gate?ERunnerMove::Vista:ERunnerMove::Courtyard)));
            Trait(TEXT("balcony_views"));
            if(!Gate)
            {
                Peak(TEXT("roll"),FMath::Abs(FRotator::NormalizeAxis(Dir.Roll)));
                Peak(TEXT("tilt"),FMath::Abs(FRotator::NormalizeAxis(Dir.Pitch)));
                if(Dir.Quaternion().GetAxisZ().Z<=0.)Trait(TEXT("inverted"));
                if(Name.Contains(TEXT("Stills")) && (!Index || HallTop || Sun || Index==2 || Index==3 || Index>=5))
                {
                    const double Spacing=!Index?.347:Index>=5?.353:(HallTop || Sun)?.241:.592;
                    if(T>=.386+Spacing*VistaFrame)
                    {
                        if(!Index || T<3.64 || (Index>=5 && RouteStep==3))
                            Snap(FString::Printf(TEXT("Rail%d_%02d"),Index,VistaFrame));
                        ++VistaFrame;
                    }
                }
            }
            if(Gate)
            {
                Peak(TEXT("roll"),FMath::Abs(FRotator::NormalizeAxis(Dir.Roll)));
                Peak(TEXT("tilt"),FMath::Abs(FRotator::NormalizeAxis(Dir.Pitch)));
                if(Dir.Quaternion().GetAxisZ().Z<=0.)Trait(TEXT("inverted"));
                if(Mouse && Index==0 && Name.Contains(TEXT("Stills")))
                {
                    constexpr float Plates[]={ .52f,1.2f,1.7f,2.35f,3.31f,4.62f,6.05f,8.25f,10.9f,12.2f,14.23f,16.35f,18.54f,20.12f,22.32f,24.08f,26.16f,28.04f,30.85f,33.6f,35.79f,37.48f};
                    if(VistaFrame<UE_ARRAY_COUNT(Plates) && T>=Plates[VistaFrame])
                        Snap(FString::Printf(TEXT("Gate%02d"),VistaFrame++));
                }
                if(Limits && Index==6 && Name.Contains(TEXT("Stills")))
                {
                    constexpr float Edge[]={.52f,.76f,.92f,1.043f,1.09f,1.127f,1.166f,1.26f,1.4f,1.72f,2.1f,3.47f,4.91f,5.89f};
                    if(VistaFrame<UE_ARRAY_COUNT(Edge) && T>=Edge[VistaFrame])
                        Snap(FString::Printf(TEXT("Beam%02d"),VistaFrame++));
                }
                if(Witness && T>4.9f)
                {
                    Finish(!Traits.Contains(TEXT("inverted")),TEXT("Mouse approach at the gate"));
                    return;
                }
            }
        }
        if(RouteStep==1 && T>.69f)
        {
            if(Mouse)
            {
                const double Raw=PC->GetControlRotation().Pitch;
                UE_LOG(LogTemp,Display,TEXT("BIAN gate approach %d raw %.6f view %.6f"),Index,Raw,View->GetCameraRotation().Pitch);
                if(Limits)
                {
                    const double Signed=FRotator::NormalizeAxis(Raw);
                    if(FMath::Abs(Signed-H.Pitch)>.1 || FMath::Abs(View->GetCameraRotation().Pitch-H.Pitch)>.2)
                    {Finish(false,TEXT("The lookout did not start at the pitch limit"));return;}
                    Trait(H.Pitch>0.f?TEXT("gate_lookup"):TEXT("gate_lookdown"));
                }
                if(H.Pitch<0.f && Raw<=180.){Finish(false,TEXT("Tilt input did not enter wrapped range"));return;}
                Trait(TEXT("mouse_pitch"));
            }
            P->Use();
            if(Gate?P->Mode!=ERunnerMove::Vista:(Hall.Current()!=ERiverVisit::Overlook || &Hall.Sites[Hall.Selected]!=Spot))
            {Finish(false,TEXT("Wrong lookout"));return;}
            RouteStep=2;return;
        }
        if(RouteStep==2 && H.Leave>0.f && (Gate?P->MoveTime:Hall.Act)>=H.Leave)
        {
            if(Gate)
            {
                if(Index==6)P->Spring();else P->Use();
            }
            else Hall.Depart();
            Trait(TEXT("departures"));RouteStep=3;
        }
        if(RouteStep>=2 && P->Mode==ERunnerMove::Free)
        {
            if(!Index && !Traits.Contains(TEXT("handover")))
            {
                if(!P->bMap || P->Scroll.OpeningView!=FRiverScroll::Vista(Gate?0:Unlocked))
                {Finish(false,TEXT("Chart did not open at the unlocked lookout"));return;}
                P->Leave();
                Trait(TEXT("handover"));
            }
            if(P->bMap){Finish(false,TEXT("Unexpected repeat chart"));return;}
            // Keep measuring through the hand-off back to the shoulder camera.
            if(!Gate || (HaltTime+=Dt)>.56f){++Index;RouteStep=0;}
        }
        return;
    }
    if(Name.Contains(TEXT("Meadow"))){SpringShow(Dt);return;}
    if(Name.Contains(TEXT("Harvest"))){HarvestShow(Dt);return;}
    if(Name.Contains(TEXT("Chimes")))
    {
        // Start in the northern alley, then drive the player between the two
        // sides of the lane. Only the single first placement uses Stand().
        const bool Close=Name.Contains(TEXT("Close"));
        struct FCue{double X,Y;const TCHAR* Tag;};
        constexpr FCue AirStops[]={{108.55,-64.91,TEXT("Glaze")},{108.55,-67.83,nullptr},
            {91.54,-68.06,TEXT("Cups")},{107.35,-67.71,nullptr},{108.55,-64.91,TEXT("Glaze")},
            {110.21,-67.63,nullptr},{121.11,-68.41,nullptr},{127.05,-68.08,TEXT("Carousel")}};
        auto& Shop=Hall.Chimes;
        if(Index>=UE_ARRAY_COUNT(AirStops))
        {
            Peak(TEXT("visits"),Hall.Visits);
            Peak(TEXT("strikes"),Shop.Strikes);
            Peak(TEXT("listen"),Shop.Prompts);
            Peak(TEXT("lateness"),Shop.Error);
            Peak(TEXT("broken_phrases"),Shop.Missed);
            Peak(TEXT("wheel_degrees"),Shop.Wheel);
            Peak(TEXT("closed"),Shop.Returned?1.:0.);
            const bool Cleared=Shop.Returned && Shop.Completed==1 && Shop.Strikes==6 &&
                Shop.Missed==1 && Shop.Prompts>=8 && Shop.Error<1.1*Dt && !Traits.FindRef(TEXT("wrong_palm")) &&
                Traits.FindRef(TEXT("paired_hands"))>60 && Traits.FindRef(TEXT("chime_grip_cm"))<.3 &&
                Traits.FindRef(TEXT("rod_angle"))<4.;
            Finish(Cleared && P->Resets==StartResets && !P->Blocked,TEXT("Four notes, a glazed horse and a moving lantern"));
            return;
        }
        const auto& Leg=AirStops[Index];
        const auto* Place=Leg.Tag?Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Leg.Tag;}):nullptr;
        const FVector Stop=FVector(Leg.X,Leg.Y,0.)*100.;
        if(Leg.Tag && !Place){Finish(false,TEXT("Missing chime stall"));return;}
        if(!RouteStep)
        {
            if(Close && !Place){++Index;return;}
            if(!Index || Close)Stand(Stop,Place->Face);
            MarkSeconds=Seconds;
            Last=P->GetActorLocation();
            RouteAction=0;HaltTime=0.f;RouteStep=1;
            return;
        }
        const double T=Seconds-MarkSeconds;
        const FVector Here=P->GetActorLocation();
        if(RouteStep==1)
        {
            const FVector Gap=Stop-Here;
            const double Left=Gap.Size2D();
            if(T>16. || HaltTime>2.)
            {
                UE_LOG(LogTemp,Display,TEXT("BIAN chime leg %d blocked at %s want %s"),Index,*Here.ToCompactString(),*Stop.ToCompactString());
                Finish(false,TEXT("Cannot walk to the next lamp"));return;
            }
            if(P->GetController())
            {
                const double Yaw=Place && Left<195.?Place->Face:Gap.Rotation().Yaw;
                P->GetController()->SetControlRotation(FMath::RInterpTo(P->GetController()->GetControlRotation(),FRotator(-9.,Yaw,0.),Dt,6.f));
            }
            if(FVector::Dist2D(Here,Last)>8.){HaltTime=0.f;Last=Here;}else HaltTime+=Dt;
            if(Left>19. && !Close)
            {
                const FVector Dir=(Gap-P->GetVelocity()*.095).GetSafeNormal2D();
                P->AddMovementInput(Dir,FMath::Clamp(Left/143.,.27,1.));
                return;
            }
            if(!Place){++Index;RouteStep=0;return;}
            if(T<.65 || P->GetVelocity().Size2D()>7.)return;
            P->Use();
            if(Hall.Current()!=Place->Work)
            {Finish(false,TEXT("Unable to start playing"));return;}
            RouteStep=2;MarkSeconds=Seconds;return;
        }
        if(RouteStep==3)
        {
            if(P->Mode==ERunnerMove::Free){++Index;RouteStep=0;}
            else if(T>2.)Finish(false,TEXT("Unable to put down the mallets"));
            return;
        }
        if(Hall.Current()!=Place->Work){Finish(false,TEXT("Lost stall"));return;}
        auto Tap=[&](int Which)
        {
            if(Which==0)P->ResponseOne();else if(Which==1)P->ResponseTwo();else P->ResponseThree();
            ++RouteAction;
        };
        const FString Cue=FString::Printf(TEXT("%s%d"),Leg.Tag,Index);
        if(T>1.34)Plate(0,Cue+TEXT("At"));
        if(Index==2)
        {
            // Deliberately miss one, complete a phrase, then improvise.
            if(T>3.44+RouteAction*.586 && RouteAction<6)
                Tap(RouteAction==0?(Shop.Note(0)+1)%3:RouteAction==5?2:Shop.Note(RouteAction-1));
            if(T>4.19)Plate(0,TEXT("Tap"));
            if(T>6.36)Plate(0,TEXT("Air"));
            const auto* Skin=P->GetMesh();
            auto* M=Cast<URiverMotion>(Skin->GetAnimInstance());
            if(M && T>1.2)
            {
                const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
                for(int I=0;I<2;++I)
                {
                    const auto& Aim=M->Hands[I];
                    if(Aim.Weight<.9999f || !Aim.bArc)continue;
                    const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                    const auto Hand=Skin->GetSocketTransform(Bone,RTS_Component);
                    const FQuat Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
                    const auto Actual=Hand.TransformPosition(Bind.RotateVector(Aim.Pad));
                    const FVector In=Hand.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector));
                    const auto ActualAxis=Hand.TransformVectorNoScale(Bind.RotateVector(FVector::RightVector));
                    const auto Desired=Aim.Attitude.RotateVector(FVector::RightVector);
                    if(ActualAxis.ContainsNaN() || Desired.ContainsNaN()){Finish(false,TEXT("Invalid grip"));return;}
                    Peak(TEXT("rod_angle"),FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(ActualAxis.Dot(Desired),-1.,1.))));
                    if(In.X*(I?1.:-1.)<.39)Trait(TEXT("wrong_palm"));
                    Peak(TEXT("chime_grip_cm"),FVector::Dist(Actual,Aim.Target+Aim.Attitude.RotateVector(Aim.Pad)));
                    Trait(TEXT("paired_hands"));
                }
            }
            if(T<7.39)return;
        }
        else if(Index==7)
        {
            if(!RouteAction && T>1.46)Tap(0);
            if(RouteAction==1 && T>3.71)Tap(1);
            if(T>4.32)Plate(0,TEXT("Silhouette"));
            if(T<5.61)return;
        }
        else
        {
            if(!RouteAction && T>1.35)Tap(0);
            if(T>2.31)Plate(0,Cue+TEXT("Kiln"));
            if(T<(Index?3.14:4.24+Hall.Recital.Length(TEXT("D070"))))return;
        }
        P->Use();RouteStep=3;MarkSeconds=Seconds;return;
    }
    if(Name.Contains(TEXT("Guests")))
    {
        if(Seconds<.23f)return;
        FCollisionQueryParams Test(SCENE_QUERY_STAT(EavesPilgrimSpace),false,P);
        Test.AddIgnoredActor(&Hall);
        for(int32 Seat=0;Seat<Hall.People.Num();++Seat)
        {
            const auto& Guest=Hall.People[Seat];
            const int32 Intervals=FMath::CeilToInt(Guest.Path.Size()/12.);
            bool Obstructed=false,Floating=false;
            for(int32 J=0;J<=Intervals;++J)
            {
                FVector At=Guest.At+Guest.Path*(double(J)/FMath::Max(1,Intervals));
                // Check for a real stool under each seated reader and
                // test the free space above the cushion. Their feet are
                // further forward, on the same reed mat as the readers
                // who are standing, beside the desk's cross rail.
                if(Guest.Seated)
                {
                    const bool Dinner=!Guest.Service.IsNone();
                    Trait(Dinner?TEXT("dinner_stools"):TEXT("stools"));
                    FHitResult Cushion;
                    if(!GetWorld()->LineTraceSingleByChannel(Cushion,At+FVector(0.,0.,69.),At-FVector(0.,0.,8.),ECC_Pawn,Test)
                        || FMath::Abs(Cushion.ImpactPoint.Z-At.Z-(Dinner?49.5*Guest.Size:36.7))>1.3 ||
                        GetWorld()->OverlapBlockingTestByChannel(At+FVector(0.,0.,Dinner?112.:99.),FQuat::Identity,ECC_Pawn,
                            FCollisionShape::MakeCapsule(19.f,57.f),Test))
                    {
                        UE_LOG(LogTemp,Display,TEXT("BIAN bad seat %d %s at %s height %f"),Seat,*Guest.Type,
                            *At.ToCompactString(),Cushion.ImpactPoint.Z-At.Z);
                        Obstructed=true;
                    }
                    const FRotator Facing(0.,Guest.Angle,0.);
                    for(double K:{-1.,1.})
                    {
                        const auto Check=[&](FVector Offset,FCollisionShape Shape)
                        {
                            return GetWorld()->OverlapBlockingTestByChannel(At+Facing.RotateVector(Offset),
                                Facing.Quaternion(),ECC_Pawn,Shape,Test);
                        };
                        if(Check({45.,17.*K,31.},FCollisionShape::MakeCapsule(11.3f,27.f)) ||
                           Check({50.,17.*K,9.},FCollisionShape::MakeBox(FVector(22.,9.,6.))) ||
                           // The dinner cushion is 12.8 cm higher and extends
                           // under the thigh. Sample the exposed knee, keeping
                           // the lean student's longer check at the low stool.
                           (Dinner?Check({38.,15.*K,51.},FCollisionShape::MakeBox(FVector(17.,12.,11.))):
                               Check({25.,15.*K,51.},FCollisionShape::MakeBox(FVector(25.,12.,11.)))))
                        {
                            UE_LOG(LogTemp,Display,TEXT("BIAN leg or shoe at seat %d %s"),Seat,*Guest.Type);
                            Obstructed=true;
                        }
                        Trait(Dinner?TEXT("dinner_feet"):TEXT("reading_feet"));
                    }
                    At+=Facing.Vector()*43.;
                }
                // Sample a 38 cm centre section at least 9 cm above
                // the soles. Also check the supporting surface itself.
                FHitResult Ground;
                bool Floor=GetWorld()->LineTraceSingleByChannel(Ground,At+FVector(0.,0.,36.),At-FVector(0.,0.,75.),ECC_Pawn,Test);
                if(!Floor || FMath::Abs(Ground.ImpactPoint.Z-At.Z)>12.)
                {
                    if(!Floating)UE_LOG(LogTemp,Display,TEXT("BIAN ground %d %s %s at %s ground %s"),
                        Seat,*Guest.Type,*Guest.Job,*At.ToCompactString(),*Ground.ImpactPoint.ToCompactString());
                    Floating=true;
                }
                if(!Guest.Seated && GetWorld()->OverlapBlockingTestByChannel(At+FVector(0.,0.,84.),FQuat::Identity,ECC_Pawn,
                    FCollisionShape::MakeCapsule(19.f,75.f),Test))
                {
                    if(!Obstructed)UE_LOG(LogTemp,Display,TEXT("BIAN wall %d %s %s at %s"),
                        Seat,*Guest.Type,*Guest.Job,*At.ToCompactString());
                    Obstructed=true;
                }
                Trait(TEXT("samples"));
            }
            if(Floating)Trait(TEXT("ungrounded"));
            if(Obstructed)Trait(TEXT("occluded"));
            if(Intervals)Trait(TEXT("routes"));
            Trait(TEXT("guests"));
        }
        Finish(Hall.People.Num()>=60 && Traits.FindRef(TEXT("stools"))==5. && Traits.FindRef(TEXT("dinner_stools"))==134. && !Traits.FindRef(TEXT("ungrounded")) && !Traits.FindRef(TEXT("occluded")),
               TEXT("Space and ground under the students, monks, guests, servers and street cast"));
        return;
    }
    if(Name.Contains(TEXT("Title")))
    {
        const bool Early=Name.Contains(TEXT("TitleEarly"));
        if(P->bTitle)
        {
            if(Early && !P->bEnterEarly && P->TitleTime>.46f)P->Leave();
            if(P->TitleTime>.52f)Plate(0,TEXT("Brush"));
            if(P->TitleTime>1.57f)Plate(0,TEXT("Front"));
            if(P->TitleTime>2.95f)Plate(0,TEXT("Title"));
            if(P->TitleFade>.57f)Plate(0,TEXT("In"));
            return;
        }
        if(!RouteStep){RouteStep=1;MarkSeconds=Seconds;}
        if(Seconds-MarkSeconds>1.1f)Plate(0,TEXT("Street"));
        if(Seconds-MarkSeconds>1.3f)Finish(P->TitleTime>=(Early?.67f:3.31f) && (!Early || P->bEnterEarly) &&
            !P->bClear && !GUsingNullRHI && P->GetMesh() && P->GetMesh()->GetSceneProxy(),
            TEXT("Ink and river title, dissolve to real street"));return;
    }
    if(Name.Contains(TEXT("Slate")))
    {
        // A fast, isolated layout and input check. The continuous Chart
        // journey below additionally verifies real discovery progression.
        auto& S=P->Scroll;
        auto Reject=[&](const TCHAR* Why)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN roof chart fault %d %d %d"),RouteStep,S.FocusRoof,S.RoofPin);
            Finish(false,Why);
        };
        auto Choose=[&](int32 I)
        {
            S.bOnPaper=true;
            const auto& Row=S.Walks()[I];
            S.Pointer=S.Now.Paper(Row.Ink[Row.Ink.Num()/2]);
            P->PointAt();
            P->PickUp();
        };
        if(Frame==1)
        {
            Stand({-3400.,-900.,505.},90.);
            P->ShowMap();
            if(!P->bMap || S.Clear){Reject(TEXT("Unexpected old discovery"));return;}
            P->SaveView();
            if(!S.bRoofPage || !S.Reachable.IsEmpty()){Reject(TEXT("Roofs showed through fog"));return;}
        }
        if(RouteStep==0 && Seconds>=1.24f)
        {
            Plate(0,TEXT("Veiled"));RouteStep=1;return;
        }
        if(RouteStep==1 && Seconds>=1.56f)
        {
            P->SaveView();
            if(S.bRoofPage){Reject(TEXT("Lost underlying map"));return;}
            S.Arrange(*P,S.All);S.Arrange(*P,S.All);
            P->SaveView();
            if(S.Reachable.Num()!=37 || S.RoofPin!=INDEX_NONE){Reject(TEXT("Crossing inventory"));return;}
            S.FocusOnRoof(13);RouteStep=2;
        }
        if(RouteStep==2 && Seconds>=2.91f)
        {
            Plate(0,TEXT("Beam"));
            RouteStep=3;return;
        }
        if(RouteStep==3 && Seconds>=3.18f)
        {
            P->NextPlace();if(S.FocusRoof!=14){Reject(TEXT("Forward"));return;}
            Choose(14);
            if(S.RoofPin!=14 || !S.HighMark().bActive || P->Bookmark){Reject(TEXT("Rope pin"));return;}
            Trait(TEXT("high_pin"));RouteStep=4;
        }
        if(RouteStep==4 && Seconds>=4.46f)
        {
            Plate(0,TEXT("Rope"));RouteStep=5;return;
        }
        if(RouteStep==5 && Seconds>=4.91f)
        {
            P->Use();
            if(S.RoofPin!=INDEX_NONE){Reject(TEXT("Clear pin"));return;}
            Choose(29);
            if(S.FocusRoof!=29){Reject(TEXT("Roof opening hit test"));return;}
            S.ZoomBy(2.,S.Goal.Paper(S.Site(S.Walks()[29].A)));
            P->Use();RouteStep=6;
        }
        if(RouteStep==6 && Seconds>=6.36f)
        {
            Plate(0,TEXT("Aperture"));RouteStep=7;return;
        }
        if(RouteStep==7 && Seconds>=6.61f)
        {
            P->ClearUI();
            RouteStep=8;
        }
        if(RouteStep==8 && Seconds>=7.45f)
        {
            Plate(0,TEXT("Full"));RouteStep=9;return;
        }
        if(RouteStep==9 && Seconds>=7.76f)
        {
            P->PreviousPlace();
            if(S.FocusRoof!=28){Reject(TEXT("Reverse"));return;}
            P->Recenter();
            if(S.FocusRoof!=S.NearestRoof(*P)){Reject(TEXT("Nearest"));return;}
            P->Leave();
            if(!P->bMap || S.bRoofPage || S.Goal.Zoom!=1.){Reject(TEXT("Restore previous view"));return;}
            P->ShowMap();RouteStep=10;
        }
        if(RouteStep==10 && Seconds>=8.86f)
        {
            Plate(0,TEXT("Beacon"));RouteStep=11;return;
        }
        if(RouteStep==11 && Seconds>=9.22f)
            Finish(!P->bMap && S.RoofPin==29 && S.HighMark().bActive && S.RoofArrival==S.Walks()[29].A,
                TEXT("Street chart, bilaterally surveyed roofs and skylight beacon"));
        return;
    }
    if(Name.Contains(TEXT("Chart")))
    {
        auto& Paper=P->Scroll;
        const bool BareTest=Name.Contains(TEXT("Bare")) || FParse::Param(FCommandLine::Get(),TEXT("HoldSilk"));
        const float T=Seconds-MarkSeconds;
        const auto Next=[&](int N){RouteStep=N;MarkSeconds=Seconds;};
        auto Fail=[&](const TCHAR* Detail)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN map row %d pass %d mask %d mode %d at %s"),
                RouteStep,Index,Paper.Clear,int(P->Mode),*P->GetActorLocation().ToCompactString());
            Finish(false,Detail);
        };
        if(Seconds>40.*Paper.Views){Fail(TEXT("No return from map or lookout"));return;}
        auto Tap=[&](int I){
            Paper.bOnPaper=true;
            Paper.Pointer=Paper.Now.Paper(Paper.Landmark(*P,I));
            P->PointAt();P->PickUp();
        };
        auto Inspect=[&]()
        {
            if(!P->bMap || Paper.Entries.Num()!=P->ChartPages || Paper.Clear!=Paper.Unveiled(*P))return false;
            const FVector Feet=P->GetActorLocation()*.01;
            const auto Nearby=Paper.Suggest(Feet,0);
            if(!Nearby || !Paper.CanShow(Nearby) || Paper.Aside(*P).IsEmpty())return false;
            if(!Index && Paper.ViewIndex(Nearby)<0)return false;
            if(Index==Paper.Views && Nearby!=50)return false;
            Trait(TEXT("local_hints"));
            int32 Shown=0;
            for(int32 I=1;I<P->ChartPages;++I)
            {
                const auto A=Paper.Landmark(*P,I);
                const auto Pin=Paper.Site(Paper.Entries[I].Destination);
                const int32 View=Paper.ViewIndex(I);
                const int32 Owner=Paper.District(Pin);
                if(Index==0)UE_LOG(LogTemp,Display,TEXT("BIAN index %d region %d at %.0f %.0f expected %d"),I,Owner,Pin.X,Pin.Y,View);
                if(View>=0 && Owner!=View)Trait(TEXT("wrong_region"));
                if(I>=57 && (!Paper.Entries[I].bActive || Paper.Entries[I].Destination.IsNearlyZero() ||
                    Paper.Entries[I].Lines.Num()<3 || Paper.Entries[I].Title.IsEmpty()))return false;
                if(I>=53 && I<=56 && Owner!=(I%2?8:9))Trait(TEXT("wrong_outskirts"));
                if(Paper.Visible[I]!=(View>=0 || Paper.Known(Pin)))return false;
                const int32 Suggested=Paper.Suggest(Feet,I);
                if(!Paper.CanShow(Suggested) || (Paper.CanShow(I) && Paper.Entries[I].bActive && Suggested!=I))return false;
                if(!Paper.CanShow(I) && Nearby!=Suggested)return false;
                Trait(TEXT("checked_hints"));
                if(Paper.Visible[I])++Shown;
                Paper.bOnPaper=true;
                Paper.Pointer=Paper.Now.Paper(A);
                const int32 Hit=Paper.Hit(*P);
                if(Hit==I && !Paper.CanShow(I))return false;
                if(Paper.CanShow(I) && Hit!=I)
                {
                    UE_LOG(LogTemp,Warning,TEXT("BIAN seal %d under %d at %.0f %.0f"),I,Hit,A.X,A.Y);
                    Trait(TEXT("covered"));
                }
                if(!Paper.CanShow(I))
                {
                    Paper.Turn(*P,I);
                    if(P->ChartPage!=0)return false;
                    Trait(TEXT("hidden_turns"));
                }
            }
            if(Index==0 && Shown!=Paper.Views)return false;
            if(Index==Paper.Views && Shown!=P->ChartPages-1)return false;
            int32 Old=0;
            for(int32 J=0;J<=Shown;++J)
            {
                P->NextPlace();
                if(!Paper.CanShow(P->ChartPage) || (J<Shown && Old>=P->ChartPage))return false;
                Old=P->ChartPage;
            }
            if(P->ChartPage)return false;
            for(int32 J=0;J<=Shown;++J){P->PreviousPlace();if(!Paper.CanShow(P->ChartPage))return false;}
            if(P->ChartPage)return false;
            if(!Paper.Clouds.IsEmpty())
            {
                double Covered=0.;
                for(const auto& Node:Paper.Clouds)Covered+=Paper.Fog(Node);
                const double F=Covered/Paper.Clouds.Num();
                Trait(*FString::Printf(TEXT("covered%d"),Index),F);
                if(Index<Paper.Views && (F>.998 || F<.01))return false;
                if(Index==Paper.Views && F>.002)return false;
            }
            // Toggle the live layer at every step, including the untouched
            // map. Check the independent areas, both ends and the fibres
            // in between. A hidden link cannot be turned to or pinned.
            const auto Street=Paper.Goal;
            P->SaveView();
            if(!Paper.bRoofPage || !Paper.Walks().Num())return false;
            int32 Links=0;
            for(int32 I=0;I<Paper.Walks().Num();++I)
            {
                const auto& Road=Paper.Walks()[I];
                bool Known=Paper.Known(Paper.Site(Road.A)) && Paper.Known(Paper.Site(Road.B));
                for(const auto& Dot:Road.Ink)Known&=Paper.Known(Dot);
                const bool Offered=Paper.Reachable.Contains(I);
                if(!Known && Offered)return false;
                if(!Offered)
                {
                    const int32 OldFocus=Paper.FocusRoof;
                    Paper.FocusOnRoof(I);
                    if(OldFocus!=Paper.FocusRoof)return false;
                    Trait(TEXT("hidden_roads"));
                }
                else ++Links;
                Trait(TEXT("trace_checks"));
            }
            if(!Index && Links)return false;
            if(Index==Paper.Views && Links!=37)return false;
            Peak(TEXT("roof_routes"),Links);
            const int32 Selected=Paper.FocusRoof;
            for(int32 Step=0;Step<Links;++Step)
            {
                if(!Paper.CanTrace(Paper.FocusRoof))return false;
                P->NextPlace();
                if(Paper.FocusRoof==Selected && Step<Links-1)return false;
            }
            if(Paper.FocusRoof!=Selected)return false;
            for(int32 Step=0;Step<Links;++Step)P->PreviousPlace();
            if(Paper.FocusRoof!=Selected)return false;
            P->SaveView();
            if(!P->bMap || Paper.bRoofPage || Paper.Goal.Zoom!=Street.Zoom ||
                !Paper.Goal.Centre.Equals(Street.Centre,.01))return false;
            Peak(TEXT("pages"),Shown);
            return true;
        };
        // Walk the normal input paths in an order which opens disjoint pieces
        // first. The test never writes the discovery bits.
        constexpr int32 Places[]={0,5,7,3,6,1,4,2,10,11,9,8};
        static_assert(UE_ARRAY_COUNT(Places)==FRiverScroll::Views);
        const bool Travel=Name.Contains(TEXT("Wayfare"));
        if(Travel && RouteStep>=20)
        {
            auto Key=[&](FKey Which)
            {
                auto* PC=CastChecked<APlayerController>(P->GetController());
                auto* GC=GetWorld()->GetGameViewport();
                for(bool Down:{true,false})PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,
                    FInputDeviceId::CreateFromInternalId(0),Which,Down?IE_Pressed:IE_Released,
                    Down?1.f:0.f,false,FPlatformTime::Cycles64()));
            };
            const int32 Who=Places[Index];
            const int32 Where=Paper.Vista(Who);
            auto* Trip=URiverWayfare::Current(*P);
            if(RouteStep==20)
            {
                if(T<.31f)return;
                if(Trip || !P->bMap || Paper.Clear!=Paper.All || URiverWayfare::Request(*P,30))
                {Fail(TEXT("Unexpected travel on shop or closed map"));return;}
                Tap(Where);
                Trip=URiverWayfare::Current(*P);
                if(!Trip || Trip->Page!=Where || Trip->Moving() ||
                   Trip->Button({1600.,900.},{915.,530.})!=1 || Trip->Button({1600.,900.},{686.,530.})!=-1 ||
                   Trip->Button({1600.,900.},{799.,530.})!=0)
                {Fail(TEXT("No destination after clicking stamp"));return;}
                Next(21);return;
            }
            if(RouteStep==21)
            {
                if(!Trip || Trip->Moving()){Fail(TEXT("Premature travel"));return;}
                if(T>.12f && !Index)Plate(0,TEXT("Ask"));
                if(T<.21f)return;
                if(Index%2)Key(EKeys::Escape);
                else {Key(EKeys::Left);Key(EKeys::Enter);}
                if(URiverWayfare::Current(*P) || !P->bMap)
                {Fail(TEXT("Cancellation left the map"));return;}
                Trait(TEXT("cancellations"));
                if(Index%2){Paper.Turn(*P,Where);Key(EKeys::G);}
                else Tap(Where);
                Trip=URiverWayfare::Current(*P);
                if(!Trip || Trip->Page!=Where || Trip->Moving())
                {Fail(TEXT("Bad reopened dialogue"));return;}
                Key(Index%2?EKeys::Gamepad_FaceButton_Bottom:EKeys::E);
                if(!Trip->Moving() || Trip->Destination!=Paper.Entries[Where].Title ||
                    Trip->Fact.IsEmpty() || Trip->Source.IsEmpty() || (!GUsingNullRHI && !Trip->Picture))
                {Fail(TEXT("Missing painting or note"));return;}
                Next(22);return;
            }
            if(RouteStep==22)
            {
                if(Trip)
                {
                    if(!Trip->Failure.IsEmpty()){Fail(*Trip->Failure);return;}
                    if(T>.81f)
                    {
                        if(!Trip->Arrived() || Trip->Page!=Where || Trip->Departures!=Index+1)
                        {Fail(TEXT("Cut did not land at darkness"));return;}
                        Plate(0,FString::Printf(TEXT("Art%d"),Who));
                        if(Index<9 && T-Dt<=.81f)Key(EKeys::SpaceBar);
                    }
                    if(Trip->Arrived() && Trip->Curtain()<.99f && !URiverDistrict::Arrival(*P,P->GetActorLocation()))
                    {Fail(TEXT("Premature view of an unloaded landing"));return;}
                    if(T>14.91f)Fail(TEXT("Map never closed"));
                    return;
                }
                if(P->bMap){Fail(TEXT("Left map open"));return;}
                Next(23);return;
            }
            if(T<.45f)return;
            FVector Target=FAtlasEntry::Find(*P,Where).Destination*100.;
            FVector At=P->GetActorLocation()-FVector(0.,0.,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
            Peak(TEXT("landing_z_cm"),FMath::Abs(At.Z-Target.Z));
            Peak(TEXT("landing_xy_cm"),FVector::Dist2D(At,Target));
            if(!P->GetCharacterMovement()->IsMovingOnGround() || (At-Target).Size()>103. ||
                P->Mode!=ERunnerMove::Free || Paper.Unveiled(*P)!=Paper.All)
            {Fail(TEXT("Lift, fall or discovery drift at destination"));return;}
            Plate(0,FString::Printf(TEXT("Land%d"),Who));
            if(T<.61f)return;
            Trait(TEXT("landings"));
            if(++Index==Paper.Views)
            {
                Finish(Traits.FindRef(TEXT("cancellations"))==Paper.Views &&
                    Traits.FindRef(TEXT("landings"))==Paper.Views && Traits.FindRef(TEXT("opened_without_key"))==Paper.Views &&
                    Traits.FindRef(TEXT("denied"))==Paper.Views,TEXT("All twelve unlocked journeys and returned control"));
                return;
            }
            P->ShowMap();P->Recenter();Next(20);return;
        }
        if(!RouteStep)
        {
            if(Seconds<1.61f)return;
            if(Paper.Unveiled(*P)){Fail(TEXT("Not veiled at launch"));return;}
            P->ShowMap();Next(1);return;
        }
        if(RouteStep==1)
        {
            if(T<1.85f)return;
            if(!Inspect()){Fail(TEXT("Hidden page leak or navigation fault"));return;}
            Plate(0,FString::Printf(TEXT("Atlas%d"),Index));
            if(Travel && Index==Paper.Views){Index=0;Next(20);return;}
            if(Travel)
            {
                if(URiverWayfare::Request(*P,Paper.Vista(Places[Index])))
                {Fail(TEXT("Travel allowed on unopened stamp"));return;}
                Trait(TEXT("denied"));
            }
            Next(2);return;
        }
        if(RouteStep==2)
        {
            if(BareTest && (!Index || Index==5 || Index==Paper.Views))
            {
                const float End=Index==Paper.Views?5.68f:1.914f;
                const auto Once=[&](float At){return T>=At && T-Dt<At;};
                const auto Hold=[&](bool Down)
                {
                    auto* PC=CastChecked<APlayerController>(P->GetController());
                    auto* GC=GetWorld()->GetGameViewport();
                    PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                        Index==5?EKeys::Gamepad_LeftTrigger:EKeys::RightMouseButton,
                        Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
                };
                if(Once(.32f))Hold(true);
                if(Once(.59f))
                {
                    const int32 K=Index==Paper.Views?30:Paper.Vista(Places[Index]);
                    Tap(K);P->NextPlace();P->Use();P->SaveView();
                    if(!Paper.bBare || Paper.bRoofPage || P->bLeaning || !P->bMap || P->Bookmark || P->ChartPage ||
                       Paper.Leaf!=INDEX_NONE || Paper.Clear!=Paper.Unveiled(*P) || Paper.Hit(*P))
                    {
                        UE_LOG(LogTemp,Warning,TEXT("BIAN hold input bare=%d roof=%d lean=%d map=%d pin=%d page=%d leaf=%d visible=%d hit=%d"),
                            int(Paper.bBare),int(Paper.bRoofPage),int(P->bLeaning),int(P->bMap),int(P->Bookmark),
                            int(P->ChartPage),int(Paper.Leaf),int(Paper.Unveiled(*P)),int(Paper.Hit(*P)));
                        Fail(TEXT("Input leaked while holding the painting open"));return;
                    }
                    Trait(TEXT("bare_checks"));
                    Plate(0,FString::Printf(TEXT("Bare%d"),Index));
                }
                if(Index==5)
                {
                    if(Once(.82f))Paper.ZoomBy(1.4,Paper.Now.Size*.5);
                    if(Once(1.27f))
                    {
                        if(Paper.Now.Zoom<1.22){Fail(TEXT("Unable to zoom with seals hidden"));return;}
                        P->Recenter();
                    }
                }
                if(Once(End))Hold(false);
                if(T<End+.29f)return;
                if(Paper.bBare || P->bLeaning){Fail(TEXT("Missing index after release"));return;}
            }
            if(T<.24f)return;
            const auto Pick=Index==Paper.Views?int32(30):Paper.Vista(Places[Index]);
            Tap(Pick);
            if(P->ChartPage!=Pick){Fail(TEXT("Lookout stamp click"));return;}
            Next(3);return;
        }
        if(RouteStep==3)
        {
            if(T<1.05f)return;
            if(!Index || Index>=8 || Index==3 || Index==5)Plate(0,FString::Printf(TEXT("Close%d"),Index));
            if(T<1.28f)return;
            if(Index==Paper.Views){Next(8);return;}
            const int32 Pick=Paper.Vista(Places[Index]);
            Tap(Pick);
            if(P->Bookmark!=Pick){Fail(TEXT("Bookmark failed"));return;}
            P->Use();
            const auto Entry=Paper.Entries[Pick];
            P->Recenter();P->ShowMap();
            if(P->Bookmark || P->bMap){Fail(TEXT("Close map"));return;}
            const int32 K=Places[Index];
            if(K>=2 && K<6)
            {
                const auto& Tower=River::Courts[K-2];
                Stand(Tower.World(502.,54.,River::GalleryZ),Tower.Yaw-28.);
            }
            else Stand(Entry.Destination*100.,0.);
            Next(4);return;
        }
        if(RouteStep==4)
        {
            if(T<.54f)return;
            P->Use();Next(5);return;
        }
        if(RouteStep==5)
        {
            if(T<1.18f)return;
            if(P->Mode!=ERunnerMove::Free)return;
            int32 Expected=0;
            for(int I=0;I<=Index;++I)Expected|=1<<Places[I];
            if(!P->bMap || P->ChartPage || Paper.Clear!=Expected || Paper.Prior!=(Expected^(1<<Places[Index])) ||
               Paper.Unveiled(*P)!=Expected || Paper.OpeningView!=Paper.Vista(Places[Index]) || Paper.Now.Zoom<1.7)
            {Fail(TEXT("Automatic opening, focus or district after lookout"));return;}
            Trait(TEXT("opened_without_key"));
            ++Index;
            Next(6);return;
        }
        if(RouteStep==6)
        {
            if(!P->bMap){Fail(TEXT("Premature chart closing"));return;}
            if(Index==1 || Index==2 || Index==7 || Index==9)
            {
                if(T>=.09f)Plate(0,FString::Printf(TEXT("Veiled%d"),Index));
                if(T>=.65f)Plate(0,FString::Printf(TEXT("Unfurl%d"),Index));
                if(T>=1.16f)Plate(0,FString::Printf(TEXT("Part%d"),Index));
                if(T>=2.21f)Plate(0,FString::Printf(TEXT("Clear%d"),Index));
            }
            if(T>=1.04f && Traits.FindRef(TEXT("tested_clouds"))<Index)
            {
                int Left=0,Right=0;
                for(const auto& Node:Paper.Clouds)
                {
                    const float Shift=Paper.Drift(Node);
                    Left+=Shift<-1.f;
                    Right+=Shift>1.f;
                    if(Paper.Fog(Node)+.001f<Node.After || Paper.Fog(Node)>Node.Before+.001f ||
                       (Node.After>.9999f && FMath::Abs(Shift)>.02f))
                    {Fail(TEXT("Cloud leaked into adjacent district"));return;}
                }
                if(!Left || !Right){Fail(TEXT("Cloud did not part in both directions"));return;}
                Trait(TEXT("tested_clouds"));
            }
            if(T>=4.04f)
            {
                if(Paper.Now.Zoom>1.01 || Paper.OpeningView!=INDEX_NONE)
                {Fail(TEXT("Unfurl did not restore overview"));return;}
                for(const auto& Node:Paper.Clouds)
                    if(FMath::Abs(Paper.Fog(Node)-Node.After)>.001f || Paper.Drift(Node)!=0.f)
                    {Fail(TEXT("Cloud edge moved after reveal"));return;}
                RouteStep=1;
            }
            return;
        }
        if(RouteStep==8)
        {
            if(T<.22f)return;
            Paper.ZoomBy(1.53,Paper.Now.Paper(Paper.Marks[30]));Next(9);return;
        }
        if(T<1.)return;
        Plate(0,TEXT("College"));
        if(T<1.35f)return;
        P->Recenter();P->ShowMap();P->ShowMap();
        const bool Saved=Paper.Prior==Paper.All && Paper.Clear==Paper.All;
        P->ShowMap();
        const bool Ink=!BareTest || Traits.FindRef(TEXT("bare_checks"))==3.;
        Finish(Saved && Ink && !P->bMap && !Traits.FindRef(TEXT("wrong_region")) && !Traits.FindRef(TEXT("covered")),
            TEXT("Ten real overlooks, two-way page filtering and chart registration"));return;
    }
    if(Name.Contains(TEXT("Front")))
    {
        if(Frame==1)Stand({20.,-115.,428.8},89.f);
        const auto Once=[&](float At){return Seconds>=At && Seconds-Dt<At;};
        if(Once(1.42f) || Once(1.86f) || Once(2.31f))P->PointAt();
        const auto Here=P->GetActorLocation();
        if(Seconds<4.1f)
        {
            const auto Target=Here+FVector(0.,0.,11.);
            Scope(Target+FVector(84.,304.,-24.),Target,63.f);
            Plate(1.343f,TEXT("Before"));
            for(int I=0;I<15;++I)Plate(1.59f+.117f*I,FString::Printf(TEXT("Sword%02d"),I));
        }
        else if(Seconds<5.7f)
        {
            Scope({-671.,2811.,295.},{111.,0.,337.},78.f);
            Plate(5.44f,TEXT("Rainbow"));
        }
        else if(Seconds<7.5f)
        {
            Scope({1110.,2184.,621.},{-163.,-200.,323.},88.f);
            Plate(7.32f,TEXT("River"));
        }
        else
        {
            Scope({-101.,-3217.,174.},{-71.,-30.,336.},77.f);
            Plate(9.15f,TEXT("Market"));
            if(Seconds>9.6f)Finish(!GUsingNullRHI,TEXT("Bridge and cloak frontispiece studies"));
        }
        return;
    }
    if(Name.Contains(TEXT("Survey")))
    {
        // This mode exists only in the developer's offline survey probe.
        // The play camera and its atmospheric settings are not modified.
        using namespace River::Survey;
        if(!Inspection)
        {
            if(auto* VP=GetWorld()->GetGameViewport())
            {
                VP->EngineShowFlags.SetFog(false);
                VP->EngineShowFlags.SetVolumetricFog(false);
                VP->EngineShowFlags.SetAtmosphere(false);
                VP->EngineShowFlags.SetMotionBlur(false);
                VP->EngineShowFlags.SetBloom(false);
                VP->EngineShowFlags.SetDepthOfField(false);
            }
            if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ViewDistanceScale")))C->Set(20.f,ECVF_SetByConsole);
            P->SetActorHiddenInGame(true);
            Scope(100.*(Origin-Heading.Vector()*412.),100.*Origin,60.f);
            auto* Camera=Inspection->GetCameraComponent();
            Camera->SetProjectionMode(ECameraProjectionMode::Orthographic);
            Camera->SetOrthoWidth(float(Extent*100.));
            Camera->SetAutoCalculateOrthoPlanes(false);
            Camera->SetOrthoNearClipPlane(10.f);
            Camera->SetOrthoFarClipPlane(87000.f);
            Camera->SetAspectRatio(float(Ratio));
            Camera->SetConstraintAspectRatio(true);
            Camera->PostProcessSettings.bOverride_AutoExposureBias=true;
            Camera->PostProcessSettings.AutoExposureBias=2.25f;
            Camera->PostProcessBlendWeight=1.f;
            Trait(TEXT("plate_m"),Extent);
            for(FVector Mark: {FVector::ZeroVector,FVector(-163.,-133.,56.),FVector(49.,0.,10.6)})
                Peak(TEXT("error_cm"),FVector2D::Distance(Ground(Paper(Mark)),FVector2D(Mark-Heading.Vector()*(Mark.Z/Heading.Vector().Z)))*100.);
        }
        if(!GUsingNullRHI && Seconds>4.3f && !Traits.Contains(TEXT("projected")))
        {
            auto* PC=CastChecked<APlayerController>(P->GetController());
            int32 W=0,H=0;PC->GetViewportSize(W,H);
            // Project every atlas entry plus the bridge and the two
            // elevations of all four perimeter corners. Check the visible
            // paper independently from the accuracy of the transform.
            TArray<FVector> Points;
            Points.Add(FVector(0.,0.,4.2));
            for(double X:{-185.,185.})for(double Y:{-250.,250.})
                for(double Z:{0.,37.})Points.Add(FVector(X,Y,Z));
            for(int32 I=1;I<P->ChartPages;++I)
            {
                const FVector At=FAtlasEntry::Find(*P,I).Destination;
                if(At.ContainsNaN()){Finish(false,TEXT("Invalid atlas entry"));return;}
                Points.Add(At);
                const FVector2D UV=Paper(At);
                UE_LOG(LogTemp,Display,TEXT("BIAN chart %d world %.2f %.2f %.2f at %.2f %.2f"),I,At.X,At.Y,At.Z,UV.X*100.,UV.Y*100.);
                if(UV.X<.04 || UV.X>.96 || UV.Y<.087 || UV.Y>.913)Trait(TEXT("gutter"));
            }
            for(const auto& V:Points)
            {
                FVector2D Viewport;
                if(!PC->ProjectWorldLocationToScreen(V*100.,Viewport)){Finish(false,TEXT("No viewport"));return;}
                const FVector2D UV=Paper(V);
                if(UV.X<.02 || UV.X>.98 || UV.Y<.02 || UV.Y>.98)Trait(TEXT("off_page"));
                Peak(TEXT("edge"),2.*FMath::Max(FMath::Abs(UV.X-.5),FMath::Abs(UV.Y-.5)));
                const FVector2D Predicted=UV*FVector2D(W,H);
                Peak(TEXT("registration_px"),FVector2D::Distance(Predicted,Viewport));
                Trait(TEXT("projected"));
            }
        }
        if(!GUsingNullRHI && Seconds>10.f && !Traits.Contains(TEXT("street_batches")))
        {
            const auto* D=P->Garden.IsValid()?P->Garden->FindComponentByClass<URiverDistrict>():nullptr;
            if(!D || D->Faults || D->Samples!=D->Active || !D->Active)
            {Finish(false,TEXT("Incomplete street survey"));return;}
            Peak(TEXT("street_batches"),D->Deliveries);
            Peak(TEXT("street_objects"),D->Active);
        }
        Plate(11.4f,TEXT("Survey"));
        if(Seconds>11.9f)Finish(Traits.FindRef(TEXT("projected"))==P->ChartPages+8 &&
            !Traits.FindRef(TEXT("off_page")) && !Traits.FindRef(TEXT("gutter")) &&
            Traits.FindRef(TEXT("registration_px"))<1. && Traits.FindRef(TEXT("error_cm"))<.01,TEXT("Axonometric map of L_Bian"));
        return;
    }
    if(Name.Contains(TEXT("Views")) && !Name.Contains(TEXT("Paths")))
    {
        struct FGlassPlate{const TCHAR* Key;FVector Eye,Target;float Zoom;};
        // A tower study can sit more than a hundred metres from the
        // nearest student. Always verify the visitor load on the room tour.
        static const FGlassPlate Towers[]={
            {TEXT("Belfry0"),{-78.610,-58.730,28.113},{-37.110,-121.730,23.710},66.f},
            {TEXT("Lintel0"),{-39.087,-107.411,1.987},{-37.110,-116.248,5.257},86.f},
            {TEXT("Offering0"),{-37.807,-116.983,4.394},{-37.110,-121.730,4.585},84.f},
            {TEXT("Chime0"),{-40.858,-120.633,35.531},{-37.680,-121.730,35.454},85.f},
            {TEXT("Belfry1"),{63.153,40.783,28.113},{104.653,103.783,23.710},66.f},
            {TEXT("Lintel1"),{102.676,89.464,1.987},{104.653,98.301,5.257},86.f},
            {TEXT("Offering1"),{101.014,100.621,4.272},{104.653,103.783,4.464},67.f},
            {TEXT("Chime1"),{108.401,102.686,35.531},{105.223,103.783,35.454},85.f},
            {TEXT("Belfry2"),{-92.141,-37.826,36.01},{-153.360,-8.966,24.811},72.f},
            {TEXT("Lintel2"),{-139.041,-6.989,1.987},{-147.878,-8.966,5.257},86.f},
            {TEXT("Offering2"),{-148.613,-8.269,4.394},{-153.360,-8.966,4.585},84.f},
            {TEXT("Chime2"),{-152.263,-5.218,35.531},{-153.360,-8.396,35.454},85.f},
            {TEXT("Belfry3"),{-100.000,-174.500,50.213},{-163.000,-133.000,45.810},66.f},
            {TEXT("Lintel3"),{-148.681,-134.977,24.087},{-157.518,-133.000,27.357},86.f},
            {TEXT("Offering3"),{-158.253,-133.697,26.494},{-163.000,-133.000,26.685},84.f},
            {TEXT("Chime3"),{-161.903,-129.252,57.631},{-163.000,-132.430,57.554},85.f},
        };
        static const FGlassPlate Rooms[]={
            {TEXT("Hemline"),{-77.821,-97.886,1.47},{-77.861,-94.738,1.484},81.f},
            {TEXT("Selvage"),{-79.124,-96.313,1.12},{-79.519,-94.738,.951},63.f},
            {TEXT("Bill"),{-63.205,-113.996,2.160},{-64.150,-118.366,1.704},75.f},
            {TEXT("Oath"),{-174.35,-86.891,16.886},{-171.47,-87.433,16.374},72.f},
            {TEXT("Vanity"),{90.940,-3.842,1.729},{90.496,-6.432,0.976},72.f},
            {TEXT("Oar"),{17.768,62.041,1.967},{14.980,61.187,1.163},72.f},
            {TEXT("Pit"),{42.866,-62.789,1.780},{43.542,-66.250,1.035},72.f},
            {TEXT("ReedCup"),{25.778,-55.978,1.728},{24.964,-58.931,1.105},72.f},
            {TEXT("Apricot"),{-72.134,-109.122,2.087},{-78.538,-107.865,2.151},75.f},
            {TEXT("WineHeat"),{-59.624,-112.277,1.696},{-60.906,-113.306,.982},77.f},
            {TEXT("StreamGate"),{-57.616,-107.087,2.241},{-64.332,-111.065,1.133},76.f},
            {TEXT("CupGutter"),{-64.413,-107.63,7.657},{-64.311,-111.864,.716},81.f},
            {TEXT("Egrets"),{-64.314,-110.82,1.686},{-64.086,-113.747,1.238},76.f},
            {TEXT("Quatrain"),{-70.811,-110.667,1.651},{-66.354,-111.39,.844},77.f},
            {TEXT("WordSeat"),{-62.191,-113.349,1.287},{-62.762,-112.119,.546},76.f},
            {TEXT("WineSong"),{-65.486,-109.547,1.196},{-63.713,-112.177,.887},73.f},
            {TEXT("Reaches"),{-59.,-53.,49.},{-131.,-95.,8.},68.f},
            {TEXT("Summit"),{-128.,-115.,32.},{-163.,-134.,36.},66.f},
            {TEXT("Terrace"),{-117.,-37.,5.},{-116.,-49.,7.},75.f},
            {TEXT("Precinct"),{-93.42,-57.75,55.685},{-139.82,-93.78,12.56},71.f},
            {TEXT("Walk"),{-134.,-92.,11.},{-160.,-92.,18.},74.f},
            {TEXT("Devas"),{-114.,-49.,4.72},{-124.,-49.4,5.48},75.f},
            {TEXT("Dragon"),{-116.,-50.,4.5},{-106.,-50.,5.5},68.f},
            {TEXT("Gilt"),{-116.,-86.24,10.98},{-116.,-95.,12.42},64.f},
            {TEXT("Bays"),{-116.,-84.421,11.03},{-116.,-92.342,17.062},85.f},
            {TEXT("MoonWell"),{-115.99,-89.,13.41},{-116.,-89.071,18.852},82.f},
            {TEXT("Overhead"),{-116.,-45.41,4.59},{-116.,-50.17,9.3},74.f},
            {TEXT("MatBorder"),{-116.13,-84.173,10.948},{-116.,-89.101,9.354},72.f},
            {TEXT("GiltWest"),{-121.32,-93.492,10.83},{-116.55,-96.49,12.23},71.f},
            {TEXT("Ravine"),{-132.54,-66.78,24.611},{-162.,-70.21,13.93},67.f},
            {TEXT("FirLine"),{-142.13,-92.07,32.61},{-146.16,-76.48,14.91},72.f},
            {TEXT("CliffPath"),{-148.244,-110.84,38.426},{-176.21,-87.668,18.872},62.f},
            {TEXT("CliffGate"),{-172.24,-96.733,16.994},{-176.,-92.,18.13},94.f},
            {TEXT("Voices"),{-172.642,-92.35,16.853},{-176.,-91.87,17.85},93.f},
            {TEXT("HeadSpring"),{-173.671,-78.93,34.863},{-187.13,-70.487,29.251},72.f},
            {TEXT("Traverse"),{-158.41,-57.935,21.836},{-182.74,-69.768,21.63},69.f},
            {TEXT("Banks"),{-171.274,-69.568,14.213},{-175.431,-69.741,15.23},73.f},
            {TEXT("CloudStair"),{-163.32,-66.49,10.213},{-174.446,-71.327,18.281},87.f},
            {TEXT("EavesWest"),{-163.884,-78.363,20.31},{-183.3,-69.412,23.673},72.f},
            {TEXT("SpringFall"),{-165.961,-64.443,13.295},{-180.971,-69.894,20.113},81.f},
            {TEXT("AmberSpray"),{-171.67,-71.873,15.711},{-178.221,-70.376,16.717},78.f},
            {TEXT("Slope"),{-130.755,-84.448,32.147},{-159.322,-71.346,11.843},64.f},
            {TEXT("Hawsers"),{-178.29,-97.844,16.85},{-183.711,-97.906,17.678},72.f},
            {TEXT("Threshold"),{-177.86,-99.929,16.77},{-180.356,-91.878,17.644},71.f},
            {TEXT("Brocade"),{-180.48,-97.004,16.94},{-180.49,-87.743,18.318},64.f},
            {TEXT("WaterMoon"),{-180.21,-93.69,16.511},{-180.49,-87.694,18.116},88.f},
            {TEXT("Follower"),{-182.246,-91.82,16.878},{-180.433,-87.691,18.772},65.f},
            {TEXT("Caisson"),{-180.341,-90.161,16.168},{-180.33,-90.161,22.26},85.f},
            {TEXT("Rear"),{-182.96,-81.45,16.884},{-180.1,-85.06,17.091},81.f},
            {TEXT("Oil"),{-178.582,-81.37,16.995},{-181.132,-78.83,16.845},69.f},
            {TEXT("Drum"),{-160.5,-88.,16.9},{-165.,-94.,17.35},66.f},
            {TEXT("Weave"),{-114.81,-84.7,10.63},{-118.,-93.46,11.7},77.f},
            {TEXT("WestMusic"),{-123.,-50.,5.21},{-128.,-50.,8.922},62.f},
            {TEXT("EastCrane"),{-109.,-50.,5.6},{-103.66,-50.,8.5},65.f},
            {TEXT("CloudBirds"),{-116.,-49.3,5.176},{-116.,-56.72,8.391},63.f},
            {TEXT("AmberDeer"),{-116.,-50.1,5.283},{-116.,-43.58,8.3},66.f},
            {TEXT("GateStone"),{-111.7,-48.2,7.604},{-116.,-50.,3.19},83.f},
            {TEXT("PoleStar"),{-116.411,-45.46,4.632},{-116.,-54.,5.248},78.f},
            {TEXT("SevenPools"),{-114.977,-87.266,10.38},{-116.,-90.76,10.343},88.f},
            {TEXT("GateRitual"),{-117.17,-44.02,4.6},{-116.,-52.,6.37},78.f},
            {TEXT("ScriptureYard"),{-121.41,-122.66,18.22},{-127.,-124.62,17.6},72.f},
            {TEXT("Books"),{-115.,-129.4,17.75},{-119.1,-138.2,17.38},77.f},
            {TEXT("Refectory"),{-159.,-48.,8.3},{-155.,-54.2,7.85},72.f},
            {TEXT("Pleat"),{-158.006,-52.354,8.266},{-156.208,-54.59,7.933},74.f},
            {TEXT("Cinnamon"),{-156.854,-53.661,8.733},{-156.795,-54.083,7.733},72.f},
            {TEXT("Basin"),{-156.122,-53.745,8.487},{-155.831,-54.116,7.718},59.f},
            {TEXT("Rolls"),{-117.412,-137.117,18.061},{-117.466,-137.731,17.113},66.f},
            {TEXT("Supper"),{-158.265,-48.171,8.353},{-155.712,-46.723,7.783},68.f},
            {TEXT("Account"),{-119.257,-136.242,17.652},{-118.322,-137.706,17.074},68.f},
            {TEXT("Censer"),{-119.,-60.98,4.53},{-120.6,-58.63,4.33},64.f},
            {TEXT("Garden"),{-98.,-86.8,10.95},{-100.14,-81.93,11.64},69.f},
            {TEXT("Grounds"),{-49.,-99.,22.},{-78.,-127.,2.},72.f},
            {TEXT("College"),{-72.,-107.,2.21},{-72.,-125.,4.42},79.f},
            {TEXT("Pupils"),{-72.539,-130.817,3.023},{-71.985,-125.801,2.41},82.f},
            {TEXT("BenchInk"),{-77.324,-124.954,2.608},{-77.739,-125.658,2.096},59.f},
            {TEXT("RiddleTray"),{-66.409,-125.015,2.832},{-65.691,-125.638,2.128},54.f},
            {TEXT("TeacherEye"),{-72.038,-124.874,3.28},{-72.,-130.309,3.592},72.f},
            {TEXT("PineStone"),{-71.207,-132.239,2.952},{-72.439,-141.634,2.718},65.f},
            {TEXT("Strings"),{-89.133,-133.735,2.643},{-91.418,-133.393,2.141},71.f},
            {TEXT("PavilionDoor"),{-90.249,-130.626,2.916},{-91.826,-131.592,2.736},77.f},
            {TEXT("ThroughStudy"),{-86.159,-128.424,2.803},{-89.629,-133.189,2.882},81.f},
            {TEXT("LectureSpan"),{-79.136,-123.187,4.375},{-70.418,-127.586,2.664},87.f},
            {TEXT("QuestionMat"),{-74.984,-131.723,3.217},{-71.822,-127.674,1.381},65.f},
            {TEXT("ReaderMat"),{-73.844,-125.563,2.19},{-75.134,-124.842,2.096},57.f},
            {TEXT("Gloss"),{-70.674,-125.089,2.319},{-68.78,-124.89,2.284},54.f},
            {TEXT("Answer"),{-76.786,-128.563,2.542},{-78.066,-127.39,2.222},64.f},
            {TEXT("DeskRow"),{-71.377,-127.792,2.211},{-68.834,-127.41,2.089},55.f},
            {TEXT("SeatSide"),{-73.958,-127.699,1.667},{-75.17,-127.23,1.742},65.f},
            {TEXT("SeatBack"),{-77.32,-126.209,2.043},{-75.866,-127.311,2.084},66.f},
            {TEXT("Waiting"),{-66.925,-126.841,2.699},{-65.714,-125.057,2.578},75.f},
            {TEXT("Morning"),{-70.,-121.8,3.39},{-74.,-129.,2.77},81.f},
            {TEXT("Lesson"),{-76.46,-130.98,2.74},{-75.19,-125.28,2.41},66.f},
            {TEXT("Chair"),{-73.03,-128.79,2.91},{-71.97,-131.71,2.65},51.f},
            {TEXT("Lamp"),{-58.042,-130.535,1.589},{-58.441,-133.,1.131},72.f},
            {TEXT("Kettle"),{-68.98,-94.84,1.67},{-67.1,-97.71,1.14},60.f},
            {TEXT("Service"),{-67.08,-96.38,1.69},{-64.36,-94.42,1.11},74.f},
            {TEXT("Maxim"),{-77.146,-91.463,1.546},{-77.448,-92.496,1.376},74.f},
            {TEXT("Summer"),{-75.429,-97.15,1.713},{-77.692,-92.964,1.19},69.f},
            {TEXT("Study"),{-87.78,-130.678,2.937},{-89.749,-133.114,2.67},76.f},
            {TEXT("Chess"),{-80.134,-96.587,1.61},{-81.69,-94.734,.739},69.f},
            {TEXT("Plates"),{-76.375,-104.838,1.705},{-79.668,-103.023,.957},69.f},
            {TEXT("Edition"),{-57.873,-128.291,1.639},{-59.264,-123.769,1.411},79.f},
            {TEXT("Bindery"),{-56.114,-128.997,1.707},{-53.91,-133.71,1.743},68.f},
            {TEXT("Press"),{-122.123,-133.173,17.656},{-125.551,-136.223,17.162},76.f},
            {TEXT("Table"),{-151.708,-49.34,8.446},{-155.461,-46.73,7.94},74.f},
            {TEXT("Vespers"),{-119.889,-92.466,10.85},{-127.211,-95.743,11.67},75.f},
            {TEXT("Mallet"),{-125.152,-93.281,10.76},{-127.443,-94.512,10.217},77.f},
            {TEXT("LotBook"),{-119.264,-47.055,4.555},{-122.369,-44.126,4.342},71.f},
            {TEXT("Sandal"),{-117.763,-52.843,4.778},{-121.437,-55.797,4.386},74.f},
            {TEXT("Washday"),{-157.278,-46.162,8.183},{-159.935,-46.16,7.948},79.f},
            {TEXT("Flax"),{-158.653,-47.744,8.478},{-159.933,-46.331,7.866},82.f},
            {TEXT("Dormer"),{-150.981,-47.639,8.537},{-149.068,-44.036,7.851},73.f},
            {TEXT("Patchwork"),{-149.644,-46.339,8.061},{-149.426,-44.026,7.927},75.f},
            {TEXT("Laundry"),{-149.515,-45.424,7.725},{-149.149,-44.05,7.163},52.f},
            {TEXT("Cloak"),{-161.019,-47.535,8.252},{-159.932,-46.291,7.892},75.f},
            {TEXT("FiveTastes"),{-154.194,-46.191,8.213},{-151.554,-46.187,7.977},76.f},
            {TEXT("Slats"),{-150.532,-47.976,8.259},{-151.561,-46.155,7.87},71.f},
            {TEXT("Millet"),{-158.138,-47.633,8.244},{-157.556,-46.863,7.652},61.f},
            {TEXT("Pickles"),{-157.599,-47.227,8.065},{-157.453,-46.9,7.669},69.f},
            {TEXT("Meal"),{-158.116,-44.308,8.753},{-155.609,-46.861,7.691},77.f},
            {TEXT("Silence"),{-156.078,-48.279,8.403},{-159.976,-46.754,7.995},76.f},
            {TEXT("Bedside"),{-160.096,-48.251,8.411},{-162.758,-45.812,7.683},73.f},
            {TEXT("Apothecary"),{-157.413,-52.865,8.425},{-161.424,-55.68,8.156},78.f},
            {TEXT("Daily"),{-158.118,-94.125,16.863},{-157.039,-96.715,16.53},78.f},
            {TEXT("Woodprint"),{-111.398,-134.973,17.518},{-110.673,-137.2,17.119},65.f},
            {TEXT("Palm"),{-123.197,-131.996,17.638},{-125.614,-129.131,17.294},71.f},
            {TEXT("Qin"),{-90.12,-131.75,2.677},{-91.036,-133.893,2.075},68.f},
            {TEXT("Almanac"),{-91.093,-113.59,4.07},{-93.46,-115.394,3.646},64.f},
            {TEXT("Fate"),{68.67,2.37,1.45},{70.,5.61,1.17},69.f},
            {TEXT("Copper"),{89.11,-3.78,1.56},{88.7,-5.21,1.34},64.f},
            {TEXT("Herb"),{-93.,-9.71,1.63},{-94.92,-12.7,1.25},66.f},
            {TEXT("Paper"),{-37.18,-101.,1.68},{-35.34,-104.,1.19},65.f},
            {TEXT("South"),{104.71,84.13,1.61},{106.16,88.09,1.22},72.f},
            {TEXT("Wind"),{-110.78,-8.11,1.49},{-109.,-11.,1.33},69.f}
        };
        const bool Up=Name.Contains(TEXT("Belfry")) || Name.Contains(TEXT("Lintel")) ||
            Name.Contains(TEXT("Chime")) || Name.Contains(TEXT("Offering"));
        // A handscroll for each piece. Visit six named stops within each
        // cue and check the live player at every stop, not just the bounds.
        const auto RoomPlate=[](FStringView Key)->FGlassPlate
        {
            for(const auto& Site:Rooms)if(FStringView(Site.Key)==Key)return Site;
            return {nullptr,{}, {},0.f};
        };
        static const FGlassPlate Music[]={
            // River
            {TEXT("River1"),{-7.28,-24.8,2.5},{1.8,-0.1,3.23},61.f},
            {TEXT("River2"),{8.6,17.3,5.75},{-5.36,-0.4,3.15},72.f},
            {TEXT("River3"),{-5.25,-0.35,6.41},{-24.21,0.1,1.81},75.f},
            {TEXT("River4"),{-5.16,39.37,1.09},{-10.52,44.12,0.33},69.f},
            {TEXT("River5"),{-5.6,15.92,4.82},{9,26.3,1.68},70.f},
            {TEXT("River6"),{1.34,-89.8,5.3},{1,-53.36,1.96},55.f},
            // Street
            {TEXT("Street1"),{-19.23,1.05,1.83},{-36.1,0.07,2.15},74.f},
            {TEXT("Street2"),{40.56,0.4,2.24},{57.27,0.1,5.18},76.f},
            {TEXT("Street3"),{-43.1,-35.85,6.68},{-41.64,-29.4,4.55},86.f},
            {TEXT("Street4"),{68.67,2.37,1.45},{70,5.61,1.17},69.f},
            {TEXT("Street5"),{92.05,0.26,1.93},{92.18,-12.12,2.73},79.f},
            {TEXT("Street6"),{-53.91,31.46,2.52},{-57.28,26.92,1.24},72.f},
            // Fair
            {TEXT("Fair1"),{35.42,-67.56,2.19},{35.77,-77.2,3.48},83.f},
            {TEXT("Fair2"),{28.7,-69.83,3.15},{35.1,-78.24,2.41},62.f},
            {TEXT("Fair3"),{41.62,-70.32,2.84},{35.3,-78.34,2.8},64.f},
            {TEXT("Fair4"),{31.8,-43.85,2.08},{37.13,-52.52,2.24},77.f},
            {TEXT("Fair5"),{47.63,-52.91,2.27},{36.48,-51.94,2.1},77.f},
            {TEXT("Fair6"),{104.74,35.82,2.97},{118.45,35.91,6.9},94.f},
            // Study
            RoomPlate(TEXT("StreamGate")),
            RoomPlate(TEXT("Egrets")),
            RoomPlate(TEXT("Lesson")),
            RoomPlate(TEXT("Lamp")),
            RoomPlate(TEXT("Kettle")),
            RoomPlate(TEXT("Hemline")),
            // Shrine
            RoomPlate(TEXT("Ravine")),
            RoomPlate(TEXT("Devas")),
            RoomPlate(TEXT("Walk")),
            RoomPlate(TEXT("GiltWest")),
            RoomPlate(TEXT("Brocade")),
            RoomPlate(TEXT("AmberSpray")),
            // Field
            {TEXT("Field1"),{-93.11,-198.51,14.09},{-88,-178.22,1.2},69.f},
            {TEXT("Field2"),{-75.7,-201.7,2.06},{-79.6,-187.36,1.59},72.f},
            {TEXT("Field3"),{-143.8,-197.9,3.05},{-154.93,-205.02,2.74},76.f},
            {TEXT("Field4"),{-144.45,193.1,2.03},{-151.4,198.32,1.72},69.f},
            {TEXT("Field5"),{151.21,-185.77,2.37},{162.29,-189.28,1.67},78.f},
            {TEXT("Field6"),{132.32,219.7,1.82},{142.43,226.92,2.6},72.f}
        };
        static_assert(UE_ARRAY_COUNT(Music)==6*6);
        static const FGlassPlate Crags[]={
            {TEXT("Tiles"),{-148.244,-110.84,38.426},{-176.21,-87.668,18.872},62.f},
            {TEXT("Shore"),{-59.,-53.,49.},{-131.,-95.,8.},68.f},
            {TEXT("Shelf"),{-88.61,-123.57,13.4},{-105.58,-129.38,10.47},61.f},
            {TEXT("Crossing"),{-95.63,-116.77,6.71},{-111.82,-123.59,13.9},69.f},
            {TEXT("Cleft"),{-97.16,-129.62,9.63},{-105.9,-139.,8.98},68.f},
            {TEXT("Ledge"),{-98.46,-143.65,12.38},{-103.84,-140.51,12.638},68.f},
            {TEXT("Below"),{-91.27,-69.12,5.04},{-96.48,-86.317,5.659},64.f},
            {TEXT("Wall"),{-132.42,-43.307,4.07},{-149.8,-43.83,6.23},69.f},
            {TEXT("Lofty"),{-168.45,-111.812,35.38},{-155.2,-137.5,28.97},62.f},
            {TEXT("Embankment"),{-140.2,-29.,14.},{-154.4,-40.12,4.806},75.f},
            {TEXT("Piers"),{-138.29,-51.27,6.245},{-144.11,-45.701,5.91},71.f},
            {TEXT("ThresholdRock"),{-113.24,-32.89,3.4},{-111.28,-41.57,2.296},71.f},
            {TEXT("EastShale"),{-96.981,-115.32,9.02},{-107.113,-129.121,9.132},59.f},
            {TEXT("NorthBank"),{-132.3,-54.4,18.7},{-140.73,-77.53,12.46},63.f},
            {TEXT("WesternBrow"),{-161.091,-83.842,20.541},{-209.361,-75.827,45.294},74.f},
            {TEXT("UpperBank"),{-167.236,-59.851,31.787},{-194.562,-65.732,38.341},78.f},
            {TEXT("DistantEaves"),{-190.51,-74.905,49.191},{-224.384,-84.619,53.394},76.f},
            {TEXT("KnollRim"),{-195.527,-110.551,44.197},{-214.883,-107.493,43.839},76.f},
            {TEXT("HillTrain"),{-198.553,-120.034,69.726},{-261.73,-356.98,57.27},71.f},
            {TEXT("EastFold"),{-122.716,-126.676,38.515},{-184.449,-81.137,34.75},68.f},
            {TEXT("Knoll"),{-198.088,-89.267,47.393},{-212.027,-111.564,46.351},78.f},
            {TEXT("FromBell"),{-159.958,-90.331,16.883},{-179.4,-73.397,31.731},77.f},
            {TEXT("FromRock"),{-169.351,-88.582,24.963},{-195.412,-85.173,41.444},83.f},
            {TEXT("Downstream"),{-157.07,-64.94,15.138},{-185.69,-70.069,28.862},70.f},
            {TEXT("Hills"),{-145.17,-74.419,37.918},{-217.111,-96.01,38.8},71.f},
            {TEXT("Scriptorium"),{-71.392,-133.279,3.487},{-77.844,-122.911,7.922},83.f},
            {TEXT("Truss"),{-116.348,-88.213,11.713},{-108.513,-92.207,19.833},75.f},
#include "RiverSurfaceLens.inl"
            {TEXT("DraySide"),{37.76,-3.64,1.318},{39.,0.,.879},69.f},
            {TEXT("DrayTail"),{35.429,.676,1.287},{37.67,0.,.826},72.f},
            {TEXT("DrayHigh"),{39.09,1.14,4.192},{39.,0.,1.166},81.f},
            {TEXT("DrayHub"),{40.684,2.223,.627},{39.935,.877,.614},74.f},
            {TEXT("BronzeShade"),{-164.47,-89.446,16.551},{-165.184,-94.210,17.503},75.f},
            {TEXT("BronzeStamp"),{-164.58,-91.769,16.909},{-165.601,-94.159,16.944},63.f},
            {TEXT("BronzeLoop"),{-165.994,-92.269,18.434},{-165.932,-94.211,18.773},54.f},
            {TEXT("HighBell"),{-165.34,-89.369,17.113},{-163.162,-98.343,22.184},82.f},
            {TEXT("Scholars"),{-54.113,-98.63,19.247},{-82.551,-126.307,6.445},62.f}
        };
        static const FGlassPlate Finds[]={
#include "RiverFieldLens.inl"
        };
        static_assert(UE_ARRAY_COUNT(Finds)==FGleanBook::Leaves);
        const bool Field=Name.Contains(TEXT("FolioViews"));
        const bool Masonry=Name.Contains(TEXT("Masonry"));
        // "CloudStairStudy" spans two room names and contains "airS".
        const bool Album=Name.Contains(TEXT("Airs"),ESearchCase::CaseSensitive);
        const TConstArrayView<FGlassPlate> Tour=Field?MakeArrayView(Finds):Masonry?TConstArrayView<FGlassPlate>(Crags):Album?MakeArrayView(Music):
            (Up?MakeArrayView(Towers):MakeArrayView(Rooms));
        const bool Glide=Name.Contains(TEXT("Glide"));
        const float Hold=Glide?5.5f:(Album?2.83f:2.06f);
        const int32 SlideIndex=int32(Seconds/Hold);
        const bool Solo=Name.Contains(TEXT("Only"));
        int32 I=0,Picked=0;
        for(;I<Tour.Num();++I)
        {
            if(!Tour[I].Key){Finish(false,TEXT("Missing room for district route"));return;}
            if(Solo && !Name.Contains(Tour[I].Key))continue;
            if(Picked++==SlideIndex)break;
        }
        if(I>=Tour.Num())
        {
            Peak(TEXT("plates"),Picked);
            Peak(TEXT("loaded"),Hall.Loaded);
            Peak(TEXT("shrines"),Hall.Images.Num());
            Peak(TEXT("sites"),Hall.Sites.Num());
            if(Album && !Solo && (!P->Sound || Traits.FindRef(TEXT("air_stops"))!=36 ||
                P->Sound->Changes!=Traits.FindRef(TEXT("first_change"))+5.))
            {Finish(false,TEXT("District music changed inside a group of scenes"));return;}
            // A lens confined to a single room never spawns the distant pupils.
            // Full tours must still have brought both populations into range.
            Finish(Picked>0 && Hall.Images.Num()==6 && Hall.Sites.Num()>=80 &&
                (Field || Up || Masonry || Album || Hall.Loaded>(Solo?0:41)),Album?
                TEXT("Six consecutive scenes in each of six musical districts"):
                TEXT("Temple and college photographic survey"));return;
        }
        const auto& C=Tour[I];
        if(I!=PlateRow)
        {
            Stand(100.*C.Eye,C.Target.X>C.Eye.X?0.:180.);
            P->SetActorHiddenInGame(true);
            P->GetCharacterMovement()->DisableMovement();
            PlateRow=I;
        }
        if(Glide)
        {
            // In a filmed inspection, move past the near frame and sight
            // the same far plane from either side. Keep the normal proof fixed.
            const FVector Ray=C.Target-C.Eye;
            const FVector Side=FVector::CrossProduct(FVector::UpVector,Ray).GetSafeNormal();
            const double Alpha=(Seconds-SlideIndex*Hold)/Hold;
            const double Travel=2.*FMath::SmoothStep(.046,1.,Alpha)-1.;
            const double Scale=FMath::Clamp(Ray.Size()*.091,.051,5.171);
            const FVector Drift=Scale*Travel*((I%2==0?1.:-1.)*Side+.427*Ray.GetSafeNormal());
            Scope(100.*(C.Eye+Drift),100.*(C.Target+Drift*.155),C.Zoom);
            Plate(SlideIndex*Hold+1.398f,TEXT("First")+FString(C.Key));
            Plate(SlideIndex*Hold+2.867f,TEXT("Mid")+FString(C.Key));
        }
        else
        {
            Scope(100.*C.Eye,100.*C.Target,C.Zoom);
            if(Name.Contains(TEXT("HoldWeave")))
                Plate(SlideIndex*Hold+.889f,TEXT("First")+FString(C.Key));
        }
        if(Album && Traits.FindRef(TEXT("air_stops"))==SlideIndex && Seconds>SlideIndex*Hold+Hold-.34f)
        {
            if(!P->Sound || P->Sound->Band.Num()!=8 || P->Sound->Refrain!=I/6 ||
                P->Sound->District(C.Eye)!=I/6 || P->Sound->Scores[I/6].Gain<.001f)
            {
                UE_LOG(LogTemp,Warning,TEXT("BIAN music at %s expected %d got %d"),C.Key,I/6,
                    P->Sound?P->Sound->Refrain:-1);
                Finish(false,TEXT("Unheard or misplaced district music"));return;
            }
            if(!SlideIndex)Peak(TEXT("first_change"),P->Sound->Changes);
            Peak(TEXT("air_changes"),P->Sound->Changes-Traits.FindRef(TEXT("first_change")));
            Trait(TEXT("air_stops"));
        }
        if(FStringView(C.Key)==TEXT("Pupils") && Seconds>SlideIndex*Hold+Hold-.29f)
        {
            int32 Seated=0;
            for(const auto& N:Hall.People)if(N.Seated && N.Motion && N.Motion->State=="ReadSeat" &&
                N.Motion->Live && N.Body && N.Body->IsVisible() && (!N.Tool || N.Tool->IsVisible()))++Seated;
            Peak(TEXT("readers"),Seated);
            if(Seated!=5){Finish(false,TEXT("No seated cycle under a pupil"));return;}
        }
        Plate(SlideIndex*Hold+Hold-.21f,C.Key);
        return;
    }
    if(Name.Contains(TEXT("Visit")) || Name.Contains(TEXT("Glass")))
    {
        const bool Mirror=Name.Contains(TEXT("Glass"));
#if WITH_EDITOR
        const bool Greeting=Name.Contains(TEXT("Greetings"));
#else
        constexpr bool Greeting=false;
#endif
        const bool Portraits=Name.Contains(TEXT("Portraits"));
        const bool Full=Greeting || Portraits || Name.Contains(TEXT("All"));
        const bool Dispute=Name.Contains(TEXT("Debate"));
        const bool Solo=Name.Contains(TEXT("Only"));
        struct FOrder{const TCHAR* Key;int32 Option;};
        static const FOrder Tour[]={
            {TEXT("Mirror"),1},{TEXT("Eight"),0},{TEXT("Lecturer"),0},{TEXT("Mother"),0},
            {TEXT("Ember0"),1},{TEXT("Oracle"),1},{TEXT("Lute"),0},{TEXT("Casket"),1},{TEXT("Register"),2},
            {TEXT("Votive"),0},{TEXT("Mother"),0},{TEXT("Bronze"),1},{TEXT("Poem"),0},
            {TEXT("Copy"),1},{TEXT("Poem"),0},{TEXT("Tea"),0},{TEXT("Reading"),-1},
            {TEXT("Herbs"),0},{TEXT("Porter"),0},{TEXT("Herbs"),0},{TEXT("Glider"),0},
            {TEXT("Willow"),-1},{TEXT("Reading"),-1},{TEXT("Wheel"),0},{TEXT("Tablet"),0},{TEXT("Pines"),0},{TEXT("Pilgrim"),1},
            {TEXT("Glaze"),0},{TEXT("Cups"),0},{TEXT("Carousel"),0},
            {TEXT("Turnspit"),0},{TEXT("Castnet"),0},{TEXT("Mender"),0},{TEXT("Reaper"),1},{TEXT("Minnow"),-1},
            {TEXT("Silkworm"),0},{TEXT("Bamboo"),1},{TEXT("Pitchpot"),0},{TEXT("SpringKite"),0},
            {TEXT("LeafDrum"),0},{TEXT("CutProof"),0},{TEXT("Sightline"),1}
        };
        const int32 Count=Full?Hall.Sites.Num():(Mirror?1:int32(UE_ARRAY_COUNT(Tour)));
        if(Index>=Count)
        {
            Peak(TEXT("reflections"),Hall.Reflections);Peak(TEXT("selected"),Hall.Clicks);
            Peak(TEXT("guests"),Hall.People.Num());Peak(TEXT("visits"),Hall.Visits);
            Peak(TEXT("incense"),Hall.Incense);Peak(TEXT("lots"),Hall.Portents);Peak(TEXT("secrets"),Hall.Secrets);
            Peak(TEXT("wardrobe"),Hall.Loaded);
            int32 Missing=0;for(const auto& N:Hall.People)if(N.Missing)++Missing;
            Trait(TEXT("missing"),Missing);
#if WITH_EDITOR
            if(Name.Contains(TEXT("Petal")) && (TreadLog.Num()<20 || !FFileHelper::SaveStringArrayToFile(TreadLog,
                *(RootFolder/TEXT("Catch.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)))
            {Finish(false,TEXT("No record of drawer contact"));return;}
            if(Greeting && (TreadLog.Num()<20 || !FFileHelper::SaveStringArrayToFile(TreadLog,
                *(RootFolder/TEXT("Greeting.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)))
            {Finish(false,TEXT("No record of introductions"));return;}
#endif
            if(Name.Contains(TEXT("LeafDrumHands")) && (TreadLog.Num()<20 || !FFileHelper::SaveStringArrayToFile(TreadLog,
                *(RootFolder/TEXT("Rim.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)))
            {Finish(false,TEXT("No record of wheel contact"));return;}
            if(Portraits && (Traits.FindRef(TEXT("portraits"))!=42 || Traits.FindRef(TEXT("silent_greeting"))))
            {Finish(false,TEXT("Check speaker close-ups and audio"));return;}
            const bool Journeys=Hall.Aid==3 && Hall.Seal==3 && Hall.InkPage==3 && Hall.Petition==3;
            Finish(Hall.Visits>0 && !Missing && (Mirror||Solo||Dispute||Full||Journeys) &&
               (!Mirror || (Hall.Reflections>12 && Hall.Costume==2)) && !Traits.FindRef(TEXT("visit_blocked")) &&
               (!Dispute || Hall.Tutor.Turns>0) && !Traits.FindRef(TEXT("wrong_palm")),TEXT("Approach, listen, respond, release and resume"));return;
        }
        const auto* S=Full?&Hall.Sites[Index]:Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Tour[Index].Key;});
        if(!S){Finish(false,TEXT("Undeclared station"));return;}
        if((Solo && !Name.Contains(S->Tag)) || (Dispute && S->Tag!=TEXT("Lecturer"))){++Index;return;}
        if(Portraits && S->Person==INDEX_NONE){++Index;return;}
        if(Greeting && (S->Person<0 || (S->Work!=ERiverVisit::Talk &&
           S->Work!=ERiverVisit::Prodigal && S->Work!=ERiverVisit::Scribe && S->Work!=ERiverVisit::Towpath)))
        {++Index;return;}
        const FString Title=S->Tag+FString::FromInt(Index);
        auto Stuck=[&](const TCHAR* Why){
            UE_LOG(LogTemp,Display,TEXT("BIAN inaccessible %s %s %s mode=%d at=%s"),*S->Tag,Why,*P->Note,
                  int32(P->Mode),*P->GetActorLocation().ToCompactString());
            Trait(TEXT("visit_blocked"));Trait(*(TEXT("fault_")+S->Tag));++Index;RouteStep=0;
            if(P->Mode!=ERunnerMove::Free)P->EndMove();
        };
        if(!RouteStep)
        {
            Stand(S->Mark-FRotator(0.,S->Face,0.).Vector()*47.,S->Face);
            MarkSeconds=Seconds;RouteStep=1;return;
        }
        const float T=Seconds-MarkSeconds;
        if(RouteStep==1)
        {
            if(T<.67f)return;
            P->Use();
            if(Hall.Current()!=S->Work || !Hall.Sites.IsValidIndex(Hall.Selected) || Hall.Sites[Hall.Selected].Tag!=S->Tag)
            {Stuck(TEXT("unable to enter"));return;}
            RouteStep=2;return;
        }
#if WITH_EDITOR
        if(Greeting)
        {
            const auto& Guest=Hall.People[S->Person];
            if(!Guest.Body || !Guest.Motion){Finish(false,TEXT("No one to greet"));return;}
            const auto* Body=Guest.Body;
            const auto& Turn=Guest.Motion->Greeting;
            const auto Feet=Body->GetComponentLocation();
            const auto Yaw=Body->GetComponentRotation().Yaw+90.;
            const auto Bearing=(S->Mark-Feet).Rotation().Yaw;
            const double Delta=FMath::FindDeltaAngleDegrees(Yaw,Bearing);
            if(TreadLog.IsEmpty())TreadLog.Add(TEXT("name,t,exit,arc,frac,delta,left_x,left_y,left_z,left_knee,left_min,right_x,right_y,right_z,right_knee,right_min"));
            FString Line=FString::Printf(TEXT("%s,%.4f,%.4f,%.4f,%.6f,%.5f"),*S->Tag,double(Hall.Act),RouteStep==5?double(Hall.Act-T):-1.,Turn.X,Turn.Y,Delta);
            const auto Forward=FRotator(0.,Yaw,0.).Vector();
            for(int I:{0,1})
            {
                const FVector Hip=Body->GetSocketLocation(I?"thigh_r":"thigh_l")-Feet;
                const FVector Bend=Body->GetSocketLocation(I?"calf_r":"calf_l")-Feet;
                const FVector Ankle=Body->GetSocketLocation(I?"foot_r":"foot_l")-Feet;
                const auto Point=FMath::ClosestPointOnSegment(Bend,Hip,Ankle);
                const auto Ahead=FVector::DotProduct(Bend-Point,Forward);
                const auto Pair=BianStreet::Soles(Guest.Type,false);
                const auto& Base=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
                auto Skin=[&](FName Bone)
                {
                    return Base.GetBoneAbsoluteTransform(Body->GetBoneIndex(Bone)).Inverse()*Body->GetSocketTransform(Bone);
                };
                const auto Calf=Skin(I?"calf_r":"calf_l"),Foot=Skin(I?"foot_r":"foot_l"),Toe=Skin(I?"ball_r":"ball_l");
                double Bottom=999.;
                for(const auto& V:Pair.Shape[I])
                {
                    const FVector Pin(V.X,V.Y,V.Z);
                    const double H=Foot.TransformPosition(Pin).Z;
                    Bottom=FMath::Min(Bottom,H+(Calf.TransformPosition(Pin).Z-H)*V.Shin+
                        (Toe.TransformPosition(Pin).Z-H)*V.Toe-Feet.Z);
                }
                Line+=FString::Printf(TEXT(",%.4f,%.4f,%.4f,%.4f,%.4f"),Ankle.X,Ankle.Y,Ankle.Z,Ahead,Bottom);
            }
            TreadLog.Add(Line);
            if(RouteStep==2 && Hall.Act>=1.33f && Hall.Act<1.47f)
            {
                Peak(TEXT("facing_delta"),FMath::Abs(Delta));
                if(FMath::Abs(Delta)>32.){Finish(false,TEXT("Speaker looking away"));return;}
            }
            if(Hall.Act>.28f)Plate(0,Title+TEXT("Turn"));
            if(Hall.Act>.64f)Plate(0,Title+TEXT("Meeting"));
            if(Hall.Act>1.32f)Plate(0,Title+TEXT("Facing"));
            if(RouteStep==5 && T>.69f)Plate(0,Title+TEXT("Back"));
        }
#endif
        if(S->Work==ERiverVisit::Cabinet && Name.Contains(TEXT("LeafDrumHands")) &&
           P->Mode==ERunnerMove::Courtyard && Hall.Act>1.16f)
        {
            const auto* Motion=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance());
            if(!Motion){Finish(false,TEXT("No hand solver"));return;}
            const auto& W=Hall.Primer;
            if(TreadLog.IsEmpty())TreadLog.Add(TEXT("time,t,dir,yaw,left,right"));
            TreadLog.Add(FString::Printf(TEXT("%.6f,%.6f,%d,%.5f,%.6f,%.6f"),
                double(Seconds-Dt),W.Elapsed,W.Direction,W.Yaw,double(Motion->Hands[0].Weight),double(Motion->Hands[1].Weight)));
        }
        if(RouteStep==5)
        {
            if(P->Mode==ERunnerMove::Free){if(P->bMap)P->Leave();RouteStep=0;++Index;return;}
            if(T>4.)Stuck(TEXT("unable to leave"));return;
        }
        if(P->Mode!=ERunnerMove::Courtyard){Stuck(TEXT("early return"));return;}
        if(Portraits)
        {
            if(Hall.Act<1.07f)return;
            if(RouteStep==2)
            {
                const auto& R=Hall.Recital;
                if(R.Last.IsEmpty() || !R.Reading(R.Last))
                {
                    Trait(TEXT("silent_greeting"));
                    UE_LOG(LogTemp,Warning,TEXT("BIAN silent greeting %s %s"),*Title,*R.Last);
                }
                Trait(TEXT("portraits"));RouteStep=3;
            }
            Plate(0,Title);
            if(Hall.Act<1.66f)return;
            P->Use();RouteStep=5;MarkSeconds=Seconds;return;
        }
        if(Name.Contains(TEXT("Hands")) && Hall.Act>1.16f)
        {
            const auto* Skin=P->GetMesh();
            const auto* Motion=Cast<URiverMotion>(Skin->GetAnimInstance());
            const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
            if(Motion)for(int I:{0,1})
            {
                const auto& M=Motion->Hands[I];
                if(M.Weight<.9999f || !M.bAim || !M.bArc)continue;
                const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                const auto Hand=Skin->GetSocketTransform(Bone).GetRelativeTransform(Skin->GetComponentTransform());
                const auto Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
                const auto Actual=Hand.TransformPosition(Bind.RotateVector(M.Pad));
                const FVector Expected=M.Target+M.Attitude.RotateVector(M.Pad);
                const auto Error=FVector::Dist(Actual,Expected);
#if WITH_EDITOR
                if(S->Work==ERiverVisit::Secret && Name.Contains(TEXT("Petal")))
                {
                    if(TreadLog.IsEmpty())TreadLog.Add(TEXT("t,hand,seal,err,sx,sy,sz,wx,wy,wz,px,py,pz,cx,cy,cz,mx,my,mz,lx,ly,lz"));
                    FString Row=FString::Printf(TEXT("%.4f,%d,%d,%.4f"),double(Hall.Act),I,Hall.Seal,Error);
                    auto Record=[&](FVector Q){Row+=FString::Printf(TEXT(",%.4f,%.4f,%.4f"),Q.X,Q.Y,Q.Z);};
                    const auto& X=Skin->GetComponentTransform();
                    Record(Skin->GetSocketTransform(I?"upperarm_r":"upperarm_l",RTS_Component).GetLocation());
                    Record(Hand.GetLocation());
                    Record(Actual);
                    Record(Expected);
                    Record(X.InverseTransformPosition(Hall.ThirdPetal->GetComponentTransform().TransformPosition({-9.8,-3.93,.41})));
                    Record(X.InverseTransformPosition(Hall.Uncovered->GetComponentLocation()));
                    TreadLog.Add(Row);
                }
#endif
                const FVector In=Hand.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector));
                double Dot=Hall.Spring.Kind==FRiverSpring::Kite?-In.Z:In.X*(I?1.:-1.);
                if(S->Work==ERiverVisit::Cabinet)
                {
                    const auto& X=Skin->GetComponentTransform();
                    const FVector ToBar=Hall.Primer.Grip()-X.TransformPosition(Actual);
                    Dot=FVector::DotProduct(X.TransformVectorNoScale(In),ToBar.GetSafeNormal());
                }
                Peak(*(S->Tag+TEXT("_cm")),Error);
                Trait(*(S->Tag+TEXT("_pairs")));
                if(S->Work!=ERiverVisit::Secret && S->Work!=ERiverVisit::Harp &&
                   S->Work!=ERiverVisit::Mirror && S->Work!=ERiverVisit::Spinner)
                {
                    Peak(*(S->Tag+TEXT("_turn")),1.-Dot);
                    if(Dot<(S->Work==ERiverVisit::Cabinet?.89:.36))Trait(TEXT("wrong_palm"));
                }
                if(S->Work==ERiverVisit::Prayer && Hall.bRed && Hall.Act>=2.22f && Hall.Act<2.27f)
                    Peak(TEXT("silk_target"),FVector::Dist(Skin->GetComponentTransform().TransformPosition(Actual),
                         River::Ritual::Tie));
            }
            if(S->Work==ERiverVisit::Bell && Hall.Striker && Hall.Act>1.475f && Hall.Act<2.44f)
                Peak(TEXT("striker_cm"),Hall.Striker->GetComponentLocation().X+16308.);
        }
        if(RouteStep==2)
        {
            if(Hall.Act<1.47f || (S->Work==ERiverVisit::Wells && Hall.Listening.Busy()))return;
            if(S->Work==ERiverVisit::Outing && Hall.Spring.Kind==FRiverSpring::Pipes && Hall.Choices.IsEmpty() && Hall.Act<7.f)return;
            if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("Open"));
            int32 Which=Full?(Hall.Choices.Num()?0:-1):Tour[Index].Option;
            // Visiting twice without the intermediate step must offer
            // directions instead of duplicating the quest reward.
            if(Solo && ((S->Work==ERiverVisit::Prodigal && Hall.Petition==1) ||
                        (S->Work==ERiverVisit::Scribe && Hall.InkPage==1) ||
                        (S->Work==ERiverVisit::Medic && Hall.Aid==1)))
            {
                if(!Hall.Choices.IsEmpty() || Hall.Speech.IsEmpty()){Stuck(TEXT("missing reminder"));return;}
                Trait(TEXT("reminder"));Which=-1;
            }
            if(Solo && S->Work==ERiverVisit::Cabinet && Name.Contains(TEXT("Reverse")))Which=1;
            if(Solo && S->Work==ERiverVisit::Prayer)Which=1;
            if(Solo && S->Work==ERiverVisit::Bowl && Name.Contains(TEXT("Boil")))Which=1;
            if(Solo && S->Work==ERiverVisit::Spice && !Name.Contains(TEXT("Smoke")))Which=0;
            if(S->Work==ERiverVisit::Scriptorium)
            {
                if(!Hall.LedgerInk || Hall.Choices.Num()!=(Hall.Seal==2?3:2))
                {Stuck(TEXT("inconsistent archive access"));return;}
                // The third response belongs to the visit after both clues.
                // An isolated visit tests reading the original entry instead.
                if(Solo && Hall.Seal<2)Which=0;
            }
            if(Which>=0)
            {
                const int32 Clicked=Hall.Clicks;
                if(Which==2)P->ResponseThree();else if(Which==1)P->ResponseTwo();else P->ResponseOne();
                if(Clicked==Hall.Clicks){Stuck(TEXT("response ignored"));return;}
            }
            RouteStep=3;return;
        }
        if(Name.Contains(TEXT("Hands")))
        {
            if(Hall.Act>1.89f)Plate(0,Title+TEXT("Reach"));
            if(Hall.Act>2.389f)Plate(0,Title+TEXT("Bind"));
            if(Hall.Act>2.872f)Plate(0,Title+TEXT("Rest"));
        }
        if(Solo && S->Work==ERiverVisit::Cabinet && Name.Contains(TEXT("Withdraw")))
        {
            if(Hall.Primer.Elapsed<.534)return;
            P->Use();RouteStep=5;MarkSeconds=Seconds;return;
        }
        if(Solo && S->Work==ERiverVisit::Bowl)
        {
            if(Hall.Act>=2.57f)Plate(0,TEXT("Sip"));
            if(Hall.Act>=3.27f)Plate(0,TEXT("Lower"));
            if(Hall.Act>=4.7f)Plate(0,TEXT("Hostess"));
            if(Hall.Act<5.1f)return;
        }
        if(Hall.Act<2.21f)return;
        if(RouteStep==3)
        {
            if(S->Work==ERiverVisit::Scriptorium)
            {
                const bool Credited=Hall.Seal==3;
                if(!Hall.LedgerInk || Hall.LedgerInk->IsVisible()!=Credited ||
                    Hall.Journal.Satchel.Contains(TEXT("ClayPrint"))!=Credited)
                {Stuck(TEXT("ink does not agree with the seal"));return;}
                Trait(Credited?TEXT("margin_added"):TEXT("margin_clear"));
            }
            if(Dispute)
            {
                if(!Hall.Tutor.Ready() || Hall.Choices.Num()!=3 || Hall.Tutor.Turns!=1)
                {Stuck(TEXT("Minglun reply unavailable on selection"));return;}
                Peak(TEXT("debate_answers"),Hall.Tutor.Answers());
            }
            if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("Act"));
            RouteStep=4;MarkSeconds=Seconds;return;
        }
        if(S->Work==ERiverVisit::Tutor && (Name.Contains(TEXT("Folio")) || Dispute))
        {
            auto& Book=Hall.Tutor;
            if(RouteStep==4)
            {
                if(T<.49f)return;
                const int32 Clicked=Hall.Clicks;
                const int32 Before=Hall.Highlight;
                P->PreviousPlace();P->ResponseNext();P->ResponseTwo();P->ResponsePick();
                if(!Book.Page() || Book.Page()->Master!=Hall.Speech || Hall.Clicks!=Clicked || Hall.Highlight!=Before || !Book.Ready())
                {Stuck(TEXT("Turning a note asked a question"));return;}
                Trait(TEXT("folio_seen"));
                RouteStep=6;return;
            }
            if(RouteStep==6)
            {
                Plate(MarkSeconds+.89f,TEXT("Folio"));
                if(T<2.04f)return;
                P->NextPlace();
                if(Book.Page() || Hall.Choices.Num()!=3){Stuck(TEXT("Unable to put note aside"));return;}
                P->PreviousPlace();
                P->Leave();
                if(Book.Page() || P->MoveDuration<100.f || !Book.Ready()){Stuck(TEXT("Left chair with open note"));return;}
                Trait(TEXT("folio_closed"));
                RouteStep=7;return;
            }
            if(T<2.91f)return;
        }
        if(Mirror)
        {
            // The player first reaches for the jar. Pigment registers at
            // 0.51 s of each stroke, not when its dialogue choice is pressed.
            if(Hall.Costume && T>.72f && P->Robe && P->Veil)
            {
                const auto& CP=P->GetMesh()->GetCustomPrimitiveData().Data;
                if(!CP.IsValidIndex(9) || CP[8]!=P->Robe->Swatch || CP[9]!=P->Veil->StyleId ||
                   ((T<1.46f || T>2.28f) && CP[9]!=Hall.Costume))
                {Stuck(TEXT("The bronze counter recoloured the garment or dropped its pigment"));return;}
                Trait(TEXT("independent_dyes"));
            }
            Plate(MarkSeconds+1.f,TEXT("Plum"));
            if(T>1.49f && Hall.Costume==1)P->ResponseThree();
            Plate(MarkSeconds+3.11f,TEXT("Kohl"));
            if(T<3.62f)return;
        }
        if(S->Work==ERiverVisit::Overlook && T<4.14f)return;
        if(S->Work==ERiverVisit::Scriptorium && Hall.Seal==3 && Solo)
        {
            Plate(MarkSeconds+1.21f,TEXT("Credit"));
            if(T<4.24f)return;
        }
        if(T<(Full?.14f:1.29f))return;
        if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("After"));
        P->Use();RouteStep=5;MarkSeconds=Seconds;
        return;
    }
    if(Name.Contains(TEXT("Paths")))
    {
        static const auto Plans=River::Read(TEXT("Precincts"));
        if(!Plans){Finish(false,TEXT("Missing survey"));return;}
        const auto& Paths=Plans->GetObjectField(TEXT("routes"));
        TArray<FString> Keys;
        Plans->TryGetStringArrayField(TEXT("names"),Keys);
        const bool Selected=Name.Contains(TEXT("Only"));
        if(Selected)Keys.RemoveAll([&](const FString& S){return !Name.Contains(S);});
        if(Index>=2*Keys.Num())
        {
            Finish(Keys.Num()>0 && !Traits.FindRef(TEXT("route_stops")) && P->Resets==StartResets &&
                Traits.FindRef(TEXT("walks"))==Keys.Num()*2,TEXT("Continuous ascent, reverse traversal and interior loops"));
            return;
        }
        const auto Which=Keys[Index/2];
        const auto& Marks=Paths->GetArrayField(Which);
        const bool Reverse=(Index%2)!=0;
        auto At=[&](int32 I){
            const auto& Q=Marks[Reverse?Marks.Num()-1-I:I]->AsArray();
            return 100.*FVector(Q[0]->AsNumber(),Q[1]->AsNumber(),Q[2]->AsNumber());
        };
        auto* Move=P->GetCharacterMovement();
        if(!MarkSeconds)
        {
            const auto A=At(0);
            Stand(A,(At(1)-A).Rotation().Yaw);P->StrideOn();
            MarkSeconds=Seconds;HaltTime=0.f;Last=A;RouteStep=1;
            return;
        }
        const auto Foot=P->GetActorLocation()-FVector(0,0,92.);
        const auto Go=At(RouteStep);
        const auto Gap=Go-Foot;
        if(Name.Contains(TEXT("Follow")) && P->GetController())
        {
            // Let the real spring arm and camera collision handle the eaves
            // while the route runner turns its gaze around each bend.
            const FVector Lead=At(FMath::Min(RouteStep+1,Marks.Num()-1))-Go;
            const float Early=1.f-FMath::SmoothStep(38.f,195.f,float(Gap.Size2D()));
            FVector Heading=(Go-At(RouteStep-1)).GetSafeNormal2D();
            if(!Lead.IsNearlyZero())Heading=FMath::Lerp(Heading,Lead.GetSafeNormal2D(),.57f*Early);
            const double Slope=(Go-At(RouteStep-1)).GetSafeNormal().Z;
            FRotator Target(-9.+FMath::Clamp(Slope*18.,-9.,9.),Heading.Rotation().Yaw,0.);
            P->GetController()->SetControlRotation(FMath::RInterpTo(P->GetController()->GetControlRotation(),Target,Dt,4.7f));
        }
        if(Name.Contains(TEXT("Views")))
        {
            auto Eye=Foot-(At(RouteStep)-At(RouteStep-1)).GetSafeNormal2D()*310.+FVector(0,0,255.);
            Scope(Eye,Foot+FVector(0,0,95.),79.f);
            if(!Reverse && FVector::Dist2D(Foot,At(RouteStep-1))>126. && !Traits.Contains(Which+FString::FromInt(RouteStep)))
            {
                Plate(Seconds-Dt*.32f,Which+FString::FromInt(RouteStep));
                Trait(*(Which+FString::FromInt(RouteStep)));
            }
        }
        if(FVector::Dist2D(Foot,Last)>11.){HaltTime=0;Last=Foot;}
        else HaltTime+=Dt;
        if(HaltTime>1.53f || Seconds-MarkSeconds>93.f || (Gap.Size2D()<37. && FMath::Abs(Gap.Z)>126.))
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN route blocked %s %d leg %d foot %s goal %s"),
                *Which,int(Reverse),RouteStep,*Foot.ToCompactString(),*Go.ToCompactString());
            Trait(TEXT("route_stops"));
            Trait(*(TEXT("stop_")+Which+FString::FromInt(Index)));
            P->StrideOff();
            ++Index;MarkSeconds=0.;return;
        }
        if(Gap.Size2D()<18.5 && FMath::Abs(Gap.Z)<31.)
        {
            // Feather the throttle before the next landing. Movement remains
            // player-driven including all corner turns and descent.
            Trait(TEXT("waypoints"));Trait(TEXT("route_metres"),.01*FVector::Dist(At(RouteStep-1),Go));
            if(++RouteStep>=Marks.Num())
            {
                MarkSeconds=0.f;++Index;Trait(TEXT("walks"));P->StrideOff();
                return;
            }
        }
        const FVector Delta=At(RouteStep)-Foot;
        Peak(TEXT("elevation_m"),Foot.Z*.01);
        const double Strength=FMath::Clamp(Delta.Size2D()/173.,.258,1.);
        const FVector Aim=(Delta-Move->Velocity*.105).GetSafeNormal2D();
        P->AddMovementInput(Aim,Strength);
        return;
    }
    if(Name.Contains(TEXT("Tutor")))
    {
        auto& T=Hall.Tutor;
        if(!T.IsOpen()){T.Enter();return;}
        const bool Published=Name.Contains(TEXT("Published"));
        if(!T.Ready()){Finish(false,TEXT("Missing local debate"));return;}
        if(Name.Contains(TEXT("Leaves")))
        {
            // Visit every possible four-choice argument from every opening
            // slate. The fifth choice checks all three bridges out of a coda.
            const int32 Page=Index%7, Path=Index/7;
            if(T.Slate()!=Page || T.Answers()!=336 || T.Subjects()!=7)
            {Finish(false,TEXT("Minglun slate failed to rotate"));return;}
            const int32 Slots[]={Path%3,(Path/3)%3,(Path/9)%3,Path/27,(Path/3)%3};
            const FString Question=T.Read().Choices[Slots[RouteStep]];
            const double Before=FPlatformTime::Seconds();
            if(!T.Select(Slots[RouteStep]) || !T.Ready() || T.Question()!=Question || T.Read().Answer.IsEmpty() ||
               T.Read().Recording.IsEmpty() || T.Kept()!=FMath::Min(T.Turns,10) || T.Select(2))
            {Finish(false,TEXT("Missing, doubled or misdirected choice"));return;}
            Peak(TEXT("choice_ms"),(FPlatformTime::Seconds()-Before)*1000.);
            Lessons.Add(T.Read().Recording);
            if(++RouteStep==5)
            {
                T.Leave();++Index;RouteStep=0;
                if(Index==567)
                {
                    Peak(TEXT("paths"),Index);Peak(TEXT("choices"),T.Turns);Peak(TEXT("debate_answers"),Lessons.Num());
                    Finish(Lessons.Num()==336 && T.Turns==2835 && T.CheckLinks(),TEXT("All seven books and codas"));
                }
            }
            return;
        }
        constexpr int32 Limit=12;
        const auto& R=T.Read();
        if(R.Choices.Num()!=3 || R.Choices[0]==R.Choices[1] || R.Choices[0]==R.Choices[2] ||
           R.Choices[1]==R.Choices[2] || T.Kept()!=FMath::Min(T.Turns,10))
        {
            Finish(false,TEXT("Turn count or distinct choices"));return;
        }
        Peak(TEXT("kept"),T.Kept());Peak(TEXT("debate_answers"),T.Answers());
        Peak(TEXT("turns"),T.Turns);Peak(TEXT("openings"),T.Subjects());
        if(Published && T.Turns)UE_LOG(LogTemp,Display,TEXT("BIAN fictional exam %s %s / %s / %s / %s"),
            *R.Title,*R.Answer,*R.Choices[0],*R.Choices[1],*R.Choices[2]);
        if(T.Turns)
        {
            // No answer is pending. Reviewing the oldest entry may not
            // mutate a new exchange or let a button leak through the folio.
            if(T.Turns>=1)
            {
                if(T.Folio()!=T.Turns-T.Kept()+1 || !T.Page() || T.ChangeSubject())
                {Finish(false,TEXT("Folio slipped during a topic change"));return;}
                Trait(TEXT("oldest_kept"));
                T.Browse(0);
            }
            for(int32 I=0;I<T.Kept();++I)
            {
                if(!T.Browse(-1) || !T.Page() || T.Folio()!=T.Turns-I || T.Page()->Student.IsEmpty() || T.Page()->Master.IsEmpty() ||
                   (!I && (T.Page()->Master!=R.Answer || T.Page()->Student!=T.Question())) || T.Select(1))
                {Finish(false,TEXT("Folio order or unintended submission"));return;}
                Trait(TEXT("folio_back"));
            }
            if(T.Browse(-1)){Finish(false,TEXT("An expired exchange is visible"));return;}
            for(int32 I=0;I<T.Kept();++I)
            {
                if(!T.Browse(1)){Finish(false,TEXT("Folio did not advance"));return;}
                Trait(TEXT("folio_forward"));
            }
            if(T.Page() || T.Browse(1)){Finish(false,TEXT("Folio end"));return;}
        }
        if(T.Turns>=Limit)
        {
            const FString Response=R.Answer;
            const int32 Prior=T.Slate();
            T.Browse(-1);T.Leave();
            if(T.Page() || T.Browse(-1) || T.Folio()){Finish(false,TEXT("Folio did not close"));return;}
            T.Enter();
            if(!T.Ready() || T.Slate()==Prior || !T.Browse(-1) || !T.Page() || T.Page()->Master!=Response)
            {Finish(false,TEXT("Could not resume folio with a new opening"));return;}
            T.Browse(0);
            const auto Choices=T.Read().Choices;
            const bool Valid=T.ChangeSubject() && T.Read().Choices!=Choices && T.Kept()==10 &&
                T.CheckLinks() && T.Answers()==336 && T.Subjects()==7;
            T.Leave();
            Finish(Valid,TEXT("A bounded conversation with three choices per step"));return;
        }
        // Use separate sessions for all three opening problems. Keep
        // cycling slots so later checks cover the full input path.
        const int32 Opening=Name.Contains(TEXT("OldBridge"))?1:Name.Contains(TEXT("Fate"))?2:0;
        const int32 Choice=(T.Turns*2+Opening)%3;
        if(!T.Select(Choice) || !T.Ready() || T.Select(0)){Finish(false,TEXT("Input accepted twice"));return;}
        for(int32 I=0;I<T.Kept();++I)T.Browse(-1);
        return;
    }
    Finish(false,TEXT("Unknown courtyard visit"));
}
