#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverRevels.h"
#include "RiverCourt.h"
#include "RiverLights.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#if !UE_BUILD_SHIPPING
#include "ProceduralMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#endif

void ARiverProbe::PeonyRoute()
{
    if(!Name.Contains(TEXT("Run")))P->StrideOff();
    bRound=Name.Contains(TEXT("Court")) || Name.Contains(TEXT("All"));
    bProgramme=Name.Contains(TEXT("Show")) || Name.Contains(TEXT("All"));
    bMainShow=bProgramme;
    bStory=Name.Contains(TEXT("Story"));
    const FString Seat=bProgramme?TEXT("watch"):TEXT("");
    Add(-16.25,0.,0,TEXT("Quay"));
    Add(-16.25,-34.0,0,TEXT("Spring"));
    Add(-16.25,-62.,0,TEXT("Turn"));
    Add(0,-62.,3.5,TEXT("Reed"));
    Add(17.73,-62.,0,TEXT("East"));
    if(Name.Contains(TEXT("Box")))
    {
        Add(21.76,-62.,0,TEXT("Flights"));
        Add(21.76,-64.85,0,TEXT("Foot"));
        Add(21.76,-69.32,2.115,TEXT("Climb"));
        Add(21.76,-74.85,4.23,TEXT("Landing"));
        Add(24.91,-74.85,4.23,TEXT("Eaves"));
        Add(24.91,-70.28,4.23,TEXT("Rope"));
        Add(24.91,-64.82,4.23,TEXT("Return"));
        Add(35.80,-64.82,4.23,TEXT("Gallery"));
        Add(35.8,-65.69,4.23,TEXT("House"),Seat);
        Add(35.8,-64.82,4.23);
        Add(46.69,-64.82,4.23,TEXT("Balcony"));
        Add(46.69,-74.85,4.23,TEXT("Circle"));
        Add(49.84,-74.85,4.23,TEXT("Exit"));
        Add(49.84,-69.32,2.115,TEXT("Flags"));
        Add(49.84,-62.,0,TEXT("Pitches"));
    }
    else if(Name.Contains(TEXT("Loop")))
    {
        Add(18.52,-62.,0,TEXT("Canal"));
        Add(18.52,-86.75,0,TEXT("North"));
        Add(35.8,-86.75,0,TEXT("Doors"));
        Add(52.1,-86.75,0,TEXT("Orchestra"));
        Add(52.1,-61.24,0,TEXT("Yard"));
        Add(45.18,-61.24,0,TEXT("Tea"));
    }
    else if(!bRound || bProgramme)
    {
        Add(27.83,-61.29,0,TEXT("Drums"));
        Add(35.80,-61.29,0,TEXT("Before"));
        Add(35.80,-65.9,0,TEXT("Entrance"));
        Add(35.80,-70.39,0,TEXT("Play"),Seat);
        Add(35.80,-72.87,0,TEXT("Bow"));
        Add(44.05,-72.87,0,TEXT("Copper"));
        // The reserved chair in the show pavilion fills the old
        // gap between two pillars. Take the open aisle under the east box.
        Add(46.69,-71.40,0,TEXT("BoxAisle"));
        Add(46.69,-64.76,0,TEXT("TurnAtStall"));
        Add(44.05,-64.76,0,TEXT("BehindSeats"));
        Add(44.05,-63.04,0,TEXT("Choir"));
        Add(44.05,-61.29,0,TEXT("Return"));
    }
    // Enter between the rose pennant and the first bench. A reed
    // cup display now stands directly in the old path to the field.
    Add(28.18,-61.29,0,TEXT("Cuju"));
    Add(28.18,-55.63,.064,TEXT("Pennant"));
    Add(26.29,-51.95,.064,TEXT("Field"),bRound?TEXT("shoot"):TEXT(""));
    Add(28.08,-51.95,.064,TEXT("Ball"));
    Add(31.76,-48.94,.064,TEXT("Wing"));
    Add(37.24,-48.94,.064,TEXT("Web"));
    Add(46.4,-48.94,.064,TEXT("Corner"));
    Add(46.4,-51.95,.064,TEXT("Partner"));
    Add(49.36,-51.95,.064,TEXT("Outer"));
    Add(51.95,-51.95);
    bProgramme=bProgramme || bStory;
    if(Name.Contains(TEXT("Shade")) || bStory)
    {
        Add(51.95,-43.961,0,TEXT("Willows"));
        Add(43.68,-43.961,0,TEXT("Leather"));
        Add(35.478,-43.961,0,TEXT("Shadow"),bStory?TEXT("watch"):TEXT(""));
        Add(30.28,-43.961,0,TEXT("Silk"));
        Add(30.28,-37.288,0,TEXT("WingPass"));
        Add(39.84,-37.288,0,TEXT("RearWalk"));
        Add(39.84,-43.943,0,TEXT("EnterAgain"));
        Add(26.648,-43.943,0,TEXT("Barley"));
        Add(23.481,-43.943,0,TEXT("ShadeEnd"));
        Add(23.481,-36.1,0,TEXT("HomeTurn"));
    }
    else Add(51.95,-36.1,0,TEXT("Oil"));
    Add(17.28,-36.1,0,TEXT("Tavern"));
    Add(17.28,0.,0,TEXT("South"));
    Add(0,0,4.55,TEXT("Bridge"));
    Add(-16.45,0);Add(-31,-1.5,0,TEXT("Home"));
}

void ARiverProbe::StoryCheck()
{
    if(!P->RiverLights || !P->IsHidden() || !P->RiverLights->Shadows.bInstalled || !P->RiverLights->Shadows.bVisible ||
       !FMath::IsNearlyEqual(P->MoveDuration,FRiverShadows::Length) || FVector::Dist(P->Origin,P->GetActorLocation())>1.)
    {
        Finish(false,TEXT("Audience left the shadow stage"));
        return;
    }
    const auto& Show=P->RiverLights->Shadows;
    const float Clapper[]={.749f,1.731f,2.957f,3.997f,4.96f,6.626f,8.562f,9.181f,10.243f,11.964f,13.492f,
        14.363f,15.316f,15.987f,16.721f,17.595f,18.747f,19.759f,20.619f,21.866f,22.789f,24.243f,25.102f,26.449f,28.471f};
    for(int32 K=0;K<int32(UE_ARRAY_COUNT(Clapper));K++)
        if(Show.Time>=Clapper[K] && !SeenShadows.Contains(K) && Show.Time-Clapper[K]<.263)
        {
            SeenShadows.Add(K);
            Snap(FString::Printf(TEXT("Shade%02d"),K));
        }
    if(P->MoveTime>29.831f && !StoryBeats)
    {
        StoryBeats=Show.Claps;
        StoryHinges=Show.MaxPivotGap;
        StoryHeight=Show.PassedAt;
        StoryScales=int32(Show.LastRing);
        if(StoryBeats!=30 || Show.Leaps!=3 || Show.Turns!=1 || StoryHinges>.064 || StoryScales<11 ||
           StoryHeight<3.022 || SeenShadows.Num()<24)
        {
            Finish(false,TEXT("Missed the dragon's crossing"));
            return;
        }
    }
    if(Name.Contains(TEXT("Abort")) && P->MoveTime>18.08f)
    {
        if(Name.Contains(TEXT("Keys")))FestivalInput(5);
        else P->Use();
    }
}

#if !UE_BUILD_SHIPPING
// Read the submitted procedural mesh, separately from the solver's guide
// curve. The camera, performer and batons are all in the same stage frame.
bool ARiverProbe::SampleRibbons(float Dt)
{
    auto* Show=P->Crowd->Revels.Get();
    const auto* Act=Show->Acts.Find(143);
    const auto* Dancer=Show->Get(143);
    const auto* PC=Cast<APlayerController>(P->GetController());
    auto* CM=PC?PC->PlayerCameraManager.Get():nullptr;
    if(!Act || !Dancer || !Dancer->Body || !CM || Act->Props.Num()!=2)return false;
    auto Point=[&](const FVector& V)
    {
        SilkData.Add(float(V.X));
        SilkData.Add(float(V.Y));
        SilkData.Add(float(V.Z));
    };
    auto Local=[&](const FVector& X){Point(Act->Origin.InverseTransformPosition(X));};
    const FQuat View=Act->Origin.GetRotation().Inverse()*CM->GetCameraRotation().Quaternion();
    const int32 Start=SilkData.Num();
    SilkData.Add(Seconds);
    SilkData.Add(Dt);
    SilkData.Add(Show->Time);
    SilkData.Add(CM->GetFOVAngle());
    Local(CM->GetCameraLocation());
    Point(View.GetAxisX());
    Point(View.GetAxisY());
    Point(View.GetAxisZ());
    Local(Dancer->Body->GetSocketLocation(TEXT("head")));
    Local(Dancer->Body->GetSocketLocation(TEXT("hand_l")));
    Local(Dancer->Body->GetSocketLocation(TEXT("hand_r")));
    for(int32 Part=0;Part<2;++Part)
    {
        const auto* Handle=Act->Props[Part];
        auto* Cloth=Show->RibbonMesh(Part);
        const auto* Sheet=Cloth?Cloth->GetProcMeshSection(0):nullptr;
        if(!Handle || !Sheet || Sheet->ProcVertexBuffer.Num()!=49*5)return false;
        Local(Handle->GetComponentTransform().TransformPosition(FVector(32.,0.,0.)));
        const auto ToStage=Cloth->GetComponentTransform().GetRelativeTransform(Act->Origin);
        for(const auto& Vertex:Sheet->ProcVertexBuffer)Point(ToStage.TransformPosition(Vertex.Position));
    }
    if(SilkData.Num()-Start!=25+2*(3+49*5*3))return false;
    ++SilkRows;
    return true;
}
#endif

void ARiverProbe::WatchCheck()
{
    if(P->Seat==3){StoryCheck();return;}
    auto& A=*P->Crowd->Revels;
    if(!A.Ready() || !A.bVisible || P->Seat!=(Name.Contains(TEXT("Box"))?2:1) ||
       !P->IsHidden() || FVector::Dist(P->Origin,P->GetActorLocation())>1.)
    {
        Finish(false,TEXT("Show lost its audience or cast"));
        return;
    }
    const float T=A.Time;
    if(Name.Contains(TEXT("Baton")))
    {
        // Independent check. Observe the evaluated bones and props rather
        // than the targets assigned earlier in the crowd update.
        const auto* Drum=A.Get(141);
        const auto* Act=A.Acts.Find(141);
        if(!Drum || !Drum->Body || !Act || Act->Props.Num()!=2){Finish(false,TEXT("Drum not set"));return;}
        const bool Seats=Name.Contains(TEXT("Bench"));
        const FVector EyePoint=Act->Origin.TransformPosition(FVector(217.,-151.,175.));
        if(!Seats)Scope(EyePoint,Act->Origin.TransformPosition(FVector(36.,0.,131.)),55.f);
        else Scope(FVector(3003.,-7554.,212.),FVector(3035.,-7063.,128.),64.f);
        if(WindowCSV.IsEmpty())
        {
            WindowCSV.Reserve(4*1024*1024);
            WindowCSV=TEXT("clock,beat,id,side,live,blend,phase,x,y,z,dot,error,tip,joint,reach,shaft\n");
        }
        if(P->MoveTime>.22f)
        for(const auto& N:P->Crowd->Locals)
        {
            if(N.Serial!=141 && (N.Serial<144 || N.Serial>161))continue;
            if(!N.Body || !N.Motion){Finish(false,TEXT("Unseated spectator"));return;}
            const auto& Ref=N.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
            for(int I=0;I<2;++I)
            {
                const bool Beat=N.Serial==141;
                const FName Finger=I?TEXT("hand_r"):TEXT("hand_l");
                const auto Palm=N.Body->GetSocketTransform(Finger);
                const auto Rest=Ref.GetBoneAbsoluteTransform(Ref.FindBoneIndex(Finger));
                const auto Body=N.Body->GetComponentTransform();
                const FVector Web=Beat?FVector(I?-9.8:9.8,-1.2,I?.9:.5):FRiverContact::BowlPad(I);
                const FVector At=Palm.TransformPosition(Rest.GetRotation().UnrotateVector(Web));
                const FVector Local=Body.InverseTransformPosition(At);
                const FVector Normal=Body.GetRotation().UnrotateVector(Palm.GetRotation().RotateVector(
                                  Rest.GetRotation().UnrotateVector(FVector::DownVector)));
                const auto Shoulder=N.Body->GetSocketLocation(I?TEXT("upperarm_r"):TEXT("upperarm_l"));
                const auto Elbow=N.Body->GetSocketLocation(I?TEXT("lowerarm_r"):TEXT("lowerarm_l"));
                const FVector Upper=Elbow-Shoulder,Lower=Palm.GetLocation()-Elbow;
                const double Joint=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector::DotProduct(
                    Upper.GetSafeNormal(),Lower.GetSafeNormal()),-1.,1.)));
                double Error=0.,Tip=0.,Shaft=0.;
                if(Beat)
                {
                    const auto* Stick=Act->Props[I];
                    if(!Stick){Finish(false,TEXT("Missing stick"));return;}
                    Error=FVector::Distance(At,Stick->GetComponentLocation());
                    const FVector Rod(I?-.743144825:.743144825,.669130606,0.);
                    const auto Bore=Palm.GetRotation().RotateVector(Rest.GetRotation().UnrotateVector(Rod));
                    Shaft=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Bore.Dot(Stick->GetForwardVector()),-1.,1.)));
                    Tip=Act->Origin.InverseTransformPosition(
                        Stick->GetComponentTransform().TransformPosition(FVector(43.1,0.,0.))).Z-121.4;
                }
                WindowCSV+=FString::Printf(TEXT("%.5f,%.5f,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.3f,%.3f,%.4f\n"),
                    Seconds,T,N.Serial,I,int32(N.Motion->State=="Clap"),N.Motion->Blend,N.Motion->LiveTime,
                    Local.X,Local.Y,Local.Z,Normal.X*(I?1.:-1.),Error,Tip,Joint,(Upper+Lower).Size(),Shaft);
            }
        }
        const double At=Seats?10.38:2.48;
        if(T>At && T<At+.88)
        {
            const int32 K=FMath::FloorToInt((T-At)*20.);
            const FString Plate=FString::Printf(TEXT("Copper%02d"),K);
            if(!Traits.Contains(Plate))
            {
                Snap(Plate);
                Trait(*Plate);
            }
        }
    }
    if(Name.Contains(TEXT("SilkClose")))
    {
        // Continuous coverage for checking the whole eight-second arm
        // phrase, independent of cuts to the other performers.
        const double X=FMath::Sin(double(P->MoveTime)*.342-.98);
        Scope(FVector(3336.+125.*X,-7303.-35.*X*X,249.+12.*X),
              FVector(3292.,-7647.,233.),66.f);
    }
    const float Clapper[]={.945f,3.48f,5.757f,6.331f,8.26f,9.47f,11.21f,14.1f,16.71f,18.35f,19.98f,21.96f,25.42f,28.836f,29.633f,32.441f,35.918f,38.115f,39.15f};
    // The stage keeps running when a spectator takes a seat. Let the camera
    // cut settle for two frames at 24 Hz, within the 240 ms sample window.
    // Waiting longer than that window can lose a cue right across the join.
    for(int32 N=0;N<int32(UE_ARRAY_COUNT(Clapper));++N)
    {
        if(!SeenPlays.Contains(N) && T>=Clapper[N] && T-Clapper[N]<.24f && P->MoveTime>.08f)
        {
            SeenPlays.Add(N);
            Snap(FString::Printf(TEXT("Stage%02d"),N));
        }
    }
    if(P->MoveTime>39.88f)
    {
        CuesSeen=SeenPlays.Num();
        if(A.DrumHits-StartDrum<157 || A.Flares-StartFlares<4 || A.FullTurns-StartTurn<1 || CuesSeen<17)
        {
            Finish(false,TEXT("Missing beat in the live programme"));
            return;
        }
    }
    if(Name.Contains(TEXT("Abort")) && P->MoveTime>3.77f)
    {
        if(Name.Contains(TEXT("Keys")))FestivalInput(5);
        else P->Use();
    }
}

void ARiverProbe::CourtCheck(float Dt)
{
    auto& C=*P->Crowd->Court;
    auto Save=[&](const FString& K)
    {
        if(!CourtCues.Contains(K)) {CourtCues.Add(K);Snap(K);}
    };
    if(!C.Ready() || !C.bVisible || C.BallAt.ContainsNaN() || C.BallAt.Z<45. || C.BallAt.Z>640. ||
       (C.ScoreSilks!=C.Score && !C.bLeaving))
    {
        Finish(false,TEXT("Lost the ball or the tally"));
        return;
    }
    const auto* Skin=P->GetMesh();
    const FName Ankle=TEXT("foot_r");
    const auto Boot=Skin->GetSocketTransform(Ankle);
    const auto& Bind=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
    const auto Axis=Bind.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Ankle)).GetRotation();
    // Sample of the fitted right instep at Drive's contact key (Tools/boot_surface.py).
    // The replacement ankle is about 50mm higher in the same leather boot.
    const FVector Shoe=Boot.GetLocation()+(Boot.GetRotation()*Axis.Inverse()).RotateVector(FVector(-8.335,15.361,-.868));
    if((C.bLocked && C.Flight.Left()<.147) || (C.Flight.Play==EBallPlay::Shoot && C.Flight.Age<.157))
    {
        if(auto* M=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance()))
        {
            const double Relative=C.bLocked?-C.Flight.Left():C.Flight.Age;
            UE_LOG(LogTemp,Display,TEXT("BIAN instep %+.4f dt=%.4f clip=%s %.4f blend=%.2f foot=%s"),Relative,Dt,*M->State.ToString(),M->LiveTime,M->Blend,*(Shoe-C.Position(173)).ToCompactString());
        }
    }
    if(C.Flight.Play==EBallPlay::Shoot && C.Shots>Measured && !PrevShoe.IsNearlyZero())
    {
        // Test the ball surface against the actual shoe through a sub-frame strike.
        const FVector Instep=FMath::Lerp(PrevShoe,Shoe,1.-C.Flight.Age/Dt);
        const FVector Goal=C.Foot(173);
        const double Error=FMath::Abs(FVector::Distance(Goal,Instep)-12.2);
        MaxShoe=FMath::Max(MaxShoe,Error);
        ++Measured;
        UE_LOG(LogTemp,Display,TEXT("BIAN boot %s target %s offset_cm=%.2f"),*Instep.ToCompactString(),*Goal.ToCompactString(),Error);
    }
    PrevShoe=Shoe;
    if(P->MoveTime>.581)Save(TEXT("Joining"));
    if(C.bSettled && !C.bLeaving && FVector::Dist(P->Destination,P->GetActorLocation())>1.31)
    {
        Finish(false,TEXT("Missed the shooting mark"));
        return;
    }
    if(C.bLeaving)return;
    if(C.Flight.Play==EBallPlay::Serve && C.Flight.Age>.368)Save("Serving");
    if(C.CanStrike())
    {
        const bool Abort=Name.Contains(TEXT("Abort"));
        if(C.Keeps==1)
        {
            if(C.Flight.Age>.11)Save("Lift");
            if(C.Flight.Age>.564)Save("Waiting");
            if(Abort && C.Flight.Age>.772)
            {
                if(Name.Contains(TEXT("Keys")))FestivalInput(6);
                else P->Leave();
            }
            return;
        }
        double Lead=.212;
        if(Name.Contains(TEXT("Wide")))Lead=C.Shots==1?.034:.634;
        else if(Name.Contains(TEXT("Edge")))Lead+=C.Window()*(C.Shots==1?1.32:(C.Shots==0?.831:-.761));
        else if(!Name.Contains(TEXT("Gold")) && C.Shots==1)Lead=.587;
        if(C.Flight.Left()<=Lead+Dt*.471 && LastPress!=C.Shots)
        {
            LastPress=C.Shots;
            if(Name.Contains(TEXT("Keys")))FestivalInput(C.Shots==1?3:4);
            else {P->Spring();P->Spring();}
            if(!Name.Contains(TEXT("Keys")) && !C.bLocked){Finish(false,TEXT("Kick was ignored"));return;}
            Save(FString::Printf(TEXT("Time%d"),C.Shots));
        }
    }
    if(C.Flight.Play==EBallPlay::Shoot)
    {
        const double T=C.Flight.Age;
        auto Print=[&](const TCHAR* Nick){Save(FString::Printf(TEXT("%s%d"),Nick,C.Shots));};
        if(T<.079)Print(TEXT("Boot"));
        if(T>.217 && T<.385)Print(TEXT("Drive"));
        if(T>.485 && T<.754)Print(TEXT("High"));
        if(T>C.Flight.Span*.5-.061 && T<C.Flight.Span*.5+.034)Print(TEXT("Ring"));
        if(T>C.Flight.Span*.5+.164)Print(TEXT("Past"));
    }
    if(C.Flight.Play==EBallPlay::Rebound && C.Flight.Age>.244)Save("Rebound");
    if(C.bDone && C.ResultAge>2.33)Save(TEXT("Final"));
}

bool ARiverProbe::CourtResult() const
{
    if(!bRound)return true;
    if(!P->Crowd || !P->Crowd->Court)return false;
    const auto& C=*P->Crowd->Court;
    if(!C.Ready() || P->Mode!=ERunnerMove::Free || C.bActive ||
        C.Handovers!=1 || C.Attempts!=1 || C.Toes<10 || C.MaxStep>1630.)return false;
    if(Name.Contains(TEXT("Keys")) && KeyTaps<(Name.Contains(TEXT("Abort"))?2:4))return false;
    if(Name.Contains(TEXT("Abort")))return C.LeftEarly==1 && !C.Matches && C.Shots==0;
    const int32 Goals=Name.Contains(TEXT("Gold"))?3:Name.Contains(TEXT("Wide"))?0:2;
    if(Name.Contains(TEXT("Carp")))
    {
        const auto* L=P->RiverLights.Get();
        if(!L || L->Carp.Num()!=2 || L->Encores!=int32(Goals==3) ||
            L->MaxKnotError>.01 || L->MaxDraw<8.)return false;
        for(const auto& Rig:L->Carp)if(!Rig.Fish.IsValid() || !Rig.Hanger.IsValid())return false;
    }
    return Measured==3 && MaxShoe<.82 && C.Matches==1 && C.Goals==Goals && C.Bounces==3-Goals && C.Score==Goals &&
        C.ScoreSilks==Goals && C.Tally==(Goals==3?7:Goals?5:0) && C.MatchesWon==int32(Goals==3);
}
