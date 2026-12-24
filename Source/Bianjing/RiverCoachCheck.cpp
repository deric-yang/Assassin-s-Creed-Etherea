#include "RiverProbe.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "RiverMode.h"
#include "RiverTraffic.h"
#include "RiverBridle.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/OverlapResult.h"
#include "ProceduralMeshComponent.h"

void ARiverProbe::CoachShow(float Dt)
{
    auto* Traffic=P->Crowd?P->Crowd->Traffic.Get():nullptr;
    if(!Traffic || Traffic->Carts.Num()!=3){Finish(false,TEXT("Incomplete convoy"));return;}
    auto& West=Traffic->Carts[2];
    auto& East=Traffic->Carts[0];
    auto& Pack=Traffic->Carts[1];
    const double T=Seconds;
    const bool Curb=Name.Contains(TEXT("CoachCurb"));
    const bool Circuit=Name.Contains(TEXT("Circuit")) || Curb;
    const bool Full=Circuit && Name.Contains(TEXT("Wards"));
    const bool Salt=Name.Contains(TEXT("Salt"));
    const bool Byway=Name.Contains(TEXT("BywayRoad"));
    auto Once=[&](double At){return T>=At && T-Dt<At;};
    if(Name.Contains(TEXT("CoachVerge")))
    {
        // Stay in the chase view. An inspection camera on the moving
        // salt cart does not use the player's spring arm and collision.
        auto* PC=Cast<APlayerController>(P->GetController());
        if(!PC || !PC->PlayerCameraManager || Inspection)
        {Finish(false,TEXT("Expected player view"));return;}
        const int32 Stop=T<7.5?0:1;
        const double Age=T-7.5*Stop;
        const bool Walk=Name.Contains(TEXT("VergeWalk"));
        if(Frame==1 || Once(7.5))
        {
            if(Walk)Stand(FVector(Stop?11710.:11770.,-3740.,.6),-90.f);
            else Stand(Stop?FVector(11580.,-3760.,.6):FVector(11864.,-3758.,.6),59.f);
        }
        if(Walk && Age>=1.)
        {
            // Walk backwards towards the posts while turning the camera.
            // Reverse out, so the return to a normal-length view is tested.
            const double Limit=Age<4.4?(Stop?-3981.:-4041.):-3740.;
            const double Direction=FMath::Clamp((Limit-P->GetActorLocation().Y)/30.,-1.,1.);
            P->AddMovementInput(FVector::YAxisVector,float(Direction)*.353f);
        }
        const double Turn=FMath::Clamp((Age-1.)/6.,0.,1.);
        PC->SetControlRotation(FRotator(Stop?-13.:-8.,59.+68.*Turn,0.));
        if(Age>=.85 && Age<=7.2)
        {
            if(PC->GetViewTarget()!=P || P->Mode!=ERunnerMove::Free)
            {Finish(false,TEXT("Unexpected view target by the oil shops"));return;}
            const auto& View=PC->PlayerCameraManager->GetCameraCacheView();
            const FVector At=P->GetActorLocation(),Eye=View.Location;
            UE_LOG(LogTemp,Display,TEXT("BIAN verge %d %.6f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f"),
                Stop,Age,At.X,At.Y,At.Z,Eye.X,Eye.Y,Eye.Z,View.Rotation.Yaw,View.Rotation.Pitch,View.FOV);
            Trait(TEXT("verge_samples"));
        }
        for(int32 J=0;J<19;J++)
            if(Once(7.5*Stop+1.12+J*.318))Snap(FString::Printf(TEXT("Verge%d_%02d"),Stop,J));
        if(T>14.85)
            Finish(!P->Resets && Traits.FindRef(TEXT("verge_samples"))>=12./Dt,
                TEXT("Player view across the two oil shop fronts"));
        return;
    }
    if(Circuit)
    {
        for(const auto& N:P->Crowd->Locals)
        {
            if(!N.bLoaded || N.Boat>=0 || !N.WorkSteps.IsEmpty() || N.Cart.bActive)continue;
            FVector& Before=LastWalker.FindOrAdd(N.Serial);
            if(T>1. && !Before.IsNearlyZero() && Dt>0.)
            {
                const double Speed=FVector::Dist2D(Before,N.Ground)/Dt;
                for(const auto& C:Traffic->Carts)
                {
                    if(FVector::DistSquared2D(C.Seat,N.Ground)>FMath::Square(1275.))continue;
                    Peak(TEXT("pedestrian_speed"),Speed);
                    if(Speed>430.)
                    {
                        const FString Key=FString::Printf(TEXT("snap_B%d"),N.Serial);
                        if(!Traits.Contains(Key))
                            UE_LOG(LogTemp,Display,TEXT("BIAN fast step B%d t=%.2f from=%s to=%s axle=%s back=%d arc=%.1f"),
                                N.Serial,T,*Before.ToCompactString(),*N.Ground.ToCompactString(),*C.Seat.ToCompactString(),int(C.bBack),C.Arc);
                        Peak(*Key,Speed);
                        Trait(TEXT("fast_steps"));
                    }
                }
            }
            Before=N.Ground;
        }
        if(West.Seat.X<-12400. && West.bBack)
            Trait(TEXT("arrival_at_pagoda"),Dt);
    }
    for(auto& C:Traffic->Carts)
    {
        if(!C.Tack || !C.Bed || !C.Left || !C.Right || !C.Beast || !C.Animal || !C.Cab ||
          (!C.Motion || !C.Driver || !C.Motion->Ready("Stalls")))
        {Finish(false,TEXT("Missing harness, driver or wheels"));return;}
        if(C.OtherRoad.IsEmpty() || FMath::Abs(C.Total-C.OtherRoad.Last().Distance)<1250.)
        {Finish(false,TEXT("Missing alley itinerary"));return;}
        if(C.Beast->GetBoneIndex("Head_6")==INDEX_NONE){Finish(false,TEXT("Missing poll bone"));return;}
        if(Frame==1)
        {
            const auto End=C.Get(C.Total-.00001),Start=C.Get(0.);
            Peak(TEXT("seam"),FVector2D::Distance(Start.Axle,End.Axle)+
                FMath::Abs(FMath::UnwindRadians(End.Yaw-Start.Yaw))*C.Offset);
        }
        if(Frame==2 && (Full || Byway))
        {
            // Check *all* baked axle samples, including the beginning of
            // each route skipped by its launch phase. The timed circuit
            // below independently checks actual component poses and people.
            FCollisionQueryParams Check(SCENE_QUERY_STAT(InnYard),false,Traffic);
            Check.AddIgnoredActor(P);
            for(const auto* Course:{&C.Road,&C.OtherRoad})
            {
                for(const auto& Mark:*Course)
                {
                    Trait(TEXT("mapped_spurs"));
                    FHitResult Surface;
                    if(!GetWorld()->LineTraceSingleByChannel(Surface,FVector(Mark.Axle,67.),FVector(Mark.Axle,-82.),ECC_Pawn,Check))
                        Trait(TEXT("missing_road"));
                    else
                        Peak(TEXT("road_rise"),FMath::Abs(Surface.ImpactPoint.Z));
                    const FTransform Bed(FRotator(0.,FMath::RadiansToDegrees(Mark.Yaw),0.),FVector(Mark.Axle,.5));
                    const FTransform Horse(FRotator(0.,FMath::RadiansToDegrees(Mark.Bend)-90.,0.),FVector(C.Offset,0.,0.));
                    for(const auto* Box:{C.Cab,C.Tongue,C.Animal})
                    {
                        const auto Pose=Box->GetRelativeTransform()*(Box==C.Animal?Horse*Bed:Bed);
                        const auto Volume=FCollisionShape::MakeBox(Box->GetUnscaledBoxExtent()-FVector(0.,0.,2.));
                        TArray<FOverlapResult> Blocks;
                        if(!GetWorld()->OverlapMultiByChannel(Blocks,Pose.GetLocation(),Pose.GetRotation(),ECC_Pawn,Volume,Check))continue;
                        Trait(TEXT("mapped_overlap"));
                        for(const auto& Hit:Blocks)if(Hit.bBlockingHit && Hit.GetActor())
                        {
                            const FString Key=TEXT("mapped_")+Hit.GetActor()->GetActorNameOrLabel();
                            if(!Traits.Contains(Key))UE_LOG(LogTemp,Display,TEXT("BIAN alley %s near %s"),*Key,*Pose.GetLocation().ToString());
                            Trait(*Key);
                        }
                    }
                }
            }
        }
        if(Circuit && T>.74)
        {
            const UBoxComponent* Volumes[]={C.Cab,C.Tongue,C.Animal};
            for(const auto& N:P->Crowd->Locals)
            {
                if(!N.bLoaded || !N.Body || N.Boat>=0 || FVector::DistSquared2D(C.Seat,N.Ground)>FMath::Square(640.))continue;
                const FVector Foot=N.Ground+FVector(N.Sidestep,0.);
                for(const auto* Box:Volumes)
                {
                    const FVector L=Box->GetComponentTransform().InverseTransformPosition(Foot);
                    const auto E=Box->GetUnscaledBoxExtent();
                    const double H=FMath::Max(FMath::Abs(L.X)-E.X,FMath::Abs(L.Y)-E.Y);
                    if(H>14. || L.Z>E.Z || L.Z<-E.Z-127.)continue;
                    Trait(TEXT("convergence"),Dt);
                    if(N.Body->IsVisible())Trait(TEXT("visible_encroachment"),Dt);
                    Peak(TEXT("depth"),14.-H);
                    const FString Key=FString::Printf(TEXT("overlap_B%d"),N.Serial);
                    if(!Traits.Contains(Key))
                        UE_LOG(LogTemp,Display,TEXT("BIAN cart passage B%d t=%.2f feet=%s axle=%s hitch=%s back=%d arc=%.1f box=%s"),
                            N.Serial,T,*Foot.ToCompactString(),*C.Seat.ToCompactString(),*C.Front.ToCompactString(),
                            int(C.bBack),C.Arc,Box==C.Animal?TEXT("horse"):Box==C.Cab?TEXT("cart"):TEXT("yoke"));
                    Peak(*Key,14.-H);
                    break;
                }
            }
            if(Frame%9==0)
            {
                for(const auto* Box:Volumes)
                {
                    FCollisionQueryParams Queries(SCENE_QUERY_STAT(CarriageCheck),false,Traffic);
                    Queries.AddIgnoredActor(P);
                    TArray<FOverlapResult> Blocks;
                    if(GetWorld()->OverlapMultiByChannel(Blocks,Box->GetComponentLocation(),Box->GetComponentQuat(),ECC_Pawn,
                        FCollisionShape::MakeBox(Box->GetUnscaledBoxExtent()-FVector(0.,0.,2.)),Queries))
                    {
                        Trait(TEXT("blocked_by_static"));
                        for(const auto& B:Blocks)if(B.bBlockingHit && B.GetActor())
                        {
                            const FString Hit=TEXT("block_")+B.GetActor()->GetActorNameOrLabel();
                            if(!Traits.Contains(Hit))UE_LOG(LogTemp,Display,TEXT("BIAN cart obstruction %s at %s axle %s"),*Hit,*Box->GetComponentLocation().ToString(),*C.Seat.ToString());
                            Trait(*Hit);
                        }
                    }
                }
            }
        }
        Peak(TEXT("bend"),FMath::Abs(C.Deflection));
        if(C.Hang>0. && C.Pace>.001)Trait(TEXT("sliding_berth"));
        Peak(TEXT("outside"),FMath::Abs(C.Front.Y-C.Start.Y));
        Peak(TEXT("pace"),C.Pace);
        Peak(TEXT("reach"),FMath::Abs(FVector::Distance(C.Front,C.Seat)-C.Offset));
        if(C.Driver && T>.561)
        {
            if(Salt && FParse::Param(FCommandLine::Get(),TEXT("RiverBones")))
                SampleBody(C.Driver,Dt,&C==&Pack?228:&C==&West?229:227);
            for(int I=0;I<2;++I)
            {
                const auto& Grip=C.Motion->Hands[I];
                const FName Bone=I?"hand_r":"hand_l";
                const auto Rest=C.Driver->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(C.Driver->GetBoneIndex(Bone));
                const auto Socket=C.Driver->GetSocketTransform(Bone,RTS_Component);
                const FVector Pad=I?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
                const FVector At=Socket.TransformPosition(Rest.GetRotation().UnrotateVector(Pad));
                const double Limit=FVector::Distance(At,Grip.Target+Grip.Attitude.RotateVector(Pad));
                Peak(TEXT("target_limit"),Limit);
                if(&C==&Pack)
                {
                    Trait(TEXT("salt_holds"));
                    Peak(TEXT("salt_limit"),Limit);
                }
                const auto* Tack=CastChecked<URiverBridle>(C.Tack);
                Peak(TEXT("rein_error"),FVector::Distance(C.Driver->GetRelativeTransform().TransformPosition(At),Tack->Ends[I]));
            }
        }
    }
    if(Curb)
    {
        // Launch the same silks wagon once while the pair is on the
        // verge and once with both already in the street. In the latter
        // case they have stopped for a moment to look at the lion.
        auto& Kin=P->Crowd->Kin;
        auto* Pair=Kin.Pairs.FindByPredicate([this](const FHandInHand& Group)
        {
            return P->Crowd->Locals[Group.Member[0]].Serial==229;
        });
        if(!Pair){Finish(false,TEXT("Missing lion spectators"));return;}
        const bool Crossing=Name.Contains(TEXT("CurbTalk"));
        if(Frame==1)
        {
            Stand({9423.,375.,.6},-103.);
            Pair->Phase=(Crossing?46.:39.5)*Kin.Hz;
            Pair->Waiting=Crossing?6.f:0.f;
            const double Start=Crossing?8445.:8285.;
            for(const auto& Mark:East.Road)
            {
                if(Mark.Axle.X<Start)continue;
                East.Arc=Mark.Distance;
                break;
            }
            East.Delivery=East.Total;
            East.Hang=East.Pause=0.;
            East.Cruise=East.Pace=East.Speed;
        }
        const auto& A=P->Crowd->Locals[Pair->Member[0]];
        const auto& B=P->Crowd->Locals[Pair->Member[1]];
        const FVector Aim=(A.Ground+B.Ground)*.5+FVector(0.,0.,104.);
        const FVector Bull=FMath::Lerp(East.Front,East.Seat,.42)+FVector(0.,0.,99.);
        Scope({9016.,385.,246.},FMath::Lerp(Aim,Bull,.254),65.f);
        if(T>.31)
        {
            if(Pair->TrafficWait>.01 && Pair->Speed<.03)Trait(TEXT("waiting_on_verge"),Dt);
            if(East.PedestrianWait>.01 && East.Pace<.1)Trait(TEXT("waiting_at_reins"),Dt);
            if(Pair->Speed>.73 && East.Pace>51. && East.Seat.X>9580.)Trait(TEXT("resumed_crossing"),Dt);
        }
        for(int J=0;J<24;++J)Plate(.51f+J,FString::Printf(TEXT("Curb%02d"),J));
        if(T>24.)
        {
            Trait(TEXT("driver_yield"),East.PedestrianWait);
            Trait(TEXT("family_yield"),Pair->TrafficWait);
            Trait(TEXT("seat_x"),East.Seat.X);
            Finish(Traits.FindRef(Crossing?TEXT("waiting_at_reins"):TEXT("waiting_on_verge"))>.41 &&
                   Traits.FindRef(TEXT("resumed_crossing"))>.6 &&
                   !Traits.FindRef(TEXT("depth")) && !Traits.FindRef(TEXT("fast_steps")),
                   TEXT("Silk lane, paired walkers and a returning wagon"));
        }
        return;
    }
    if(Byway)
    {
        // Bring the three test rigs to different bends. Their ordinary
        // clocks, acceleration, steer, hooves, driver and steering reins
        // run from here on. No vehicle is advanced by the spectator lens.
        if(Frame==1)
        {
            const FVector2D Corner[]={{9849.,1781.},{6422.,-3358.},{-7388.,-1311.}};
            for(int32 I=0;I<3;++I)
            {
                auto& C=Traffic->Carts[I];
                if(!C.bBack){Finish(false,TEXT("No turn selected"));return;}
                double Best=DBL_MAX,Gate=0.;
                for(const auto& Spot:C.Road)
                {
                    const double D=FVector2D::DistSquared(Corner[I],Spot.Axle);
                    if(D<Best){Best=D;Gate=Spot.Distance;}
                }
                C.Arc=Gate-C.Speed*(5.25+I*10.);
                C.Delivery=C.Total;
                C.Pace=C.Speed;C.Cruise=C.Speed;
            }
        }
        const int32 I=FMath::Clamp(int32(T*.1),0,2);
        if(Frame==1 || Once(10.) || Once(20.))
        {
            const FVector Places[]={{10419.,2103.,.6},{7324.,-3217.,.6},{-8242.,-1711.,.6}};
            Stand(Places[I],0.f);
        }
        const auto& C=Traffic->Carts[I];
        const FVector Eyes[]={{10333.,2092.,295.},{6957.,-3735.,219.},{-8059.,-1606.,282.}};
        const FVector Focus=FMath::Lerp(C.Seat,C.Front,.58)+FVector(0.,0.,105.);
        Scope(Eyes[I],Focus,66.f);
        if(Frame%30==16)
            UE_LOG(LogTemp,Display,TEXT("BIAN coach lens %d t=%.2f eye=%s aim=%s axle=%s hitch=%s"),I,T,
                *Eyes[I].ToCompactString(),*Focus.ToCompactString(),*C.Seat.ToCompactString(),*C.Front.ToCompactString());
        if(T>.6 && FMath::Abs(C.Deflection)>.31 && C.Pace>35.)Trait(TEXT("driving_bend"),Dt);
        for(int J=0;J<30;++J)Plate(.55f+float(J),FString::Printf(TEXT("Way%02d"),J));
        if(T>29.99)
        {
            Finish(!Traits.FindRef(TEXT("mapped_overlap")) && Traits.FindRef(TEXT("driving_bend"))>3. &&
                Traits.FindRef(TEXT("rein_error"))<.4 && Traits.FindRef(TEXT("mapped_spurs"))>17000. && !Traits.FindRef(TEXT("missing_road")) && Traits.FindRef(TEXT("road_rise"))<5.,
                TEXT("All street envelopes and three delivery turns"));
        }
        return;
    }
    if(Frame==1)Stand(West.Front+FVector(459.,0.,0.),180.f);
    if(T>1. && T<5.1)
    {
        const double Gap=FVector::Dist2D(P->GetActorLocation(),West.Front);
        Peak(TEXT("nose"),500.-Gap);
        if(West.Pace<.001)
        {
            Trait(TEXT("waited"),Dt);
            Peak(TEXT("yield_distance"),Gap-104.);
        }
    }
    if(Once(5.14))Stand({-4310.,317.,.6},-90.f);
    if(T<12.26)
    {
        FVector At=West.Seat;
        if(T<1.47)Scope(At+FVector(734.,384.,173.),At+FVector(159.,0.,108.),53.f);
        else if(T<2.37)Scope(At+FVector(295.,133.,189.),At+FVector(129.,0.,159.),45.f);
        else if(T<5.14)Scope(At+FVector(533.,415.,192.),At+FVector(318.,0.,99.),62.f);
        else if(T<8.22)Scope(At+FVector(227.,-396.,116.),At+FVector(130.,0.,114.),74.f);
        else Scope(At+FVector(619.,251.,211.),At+FVector(137.,0.,97.),52.f);
    }
    else if(T<21.)
    {
        if(Once(12.26))Stand({-3159.,351.,.8},-143.f);
        const FVector At=West.Seat;
        Scope({-3261.,-201.,359.},At+(West.Front-At)*.45+FVector(0,0,94.),67.f);
    }
    else if(T<24.)
    {
        if(Once(21.))Stand(Pack.Seat+FVector(0,547.,0.),-90);
        const FVector Mid=(Pack.Seat+Pack.Front)*.5;
        Scope(Mid+FVector(87.,353.,143.),Mid+FVector(0,0,86.),68.f);
    }
    else
    {
        if(Once(24.))Stand(East.Seat+FVector(0.,579.,0.),-90);
        const FVector Mid=(East.Seat+East.Front)*.5;
        Scope(Mid+FVector(494.,448.,136.),Mid+FVector(0,0,108.),60.f);
    }
    if(Salt && T>=13.)
    {
        const auto& Bed=Pack.Bed->GetComponentTransform();
        if(Once(13.) || Once(21.))Stand(Pack.Seat+FVector(0.,480.,0.),-90.f);
        // Stay on the carriageway side of the projecting timber posts.
        const auto Eye=T<17.4?FVector(437.,359.,158.):T<21.5?FVector(236.,154.,183.):FVector(102.,406.,137.);
        const auto Aim=T<17.4?FVector(137.,0.,108.):T<21.5?FVector(95.,0.,174.):FVector(117.,0.,109.);
        Scope(Bed.TransformPosition(Eye),Bed.TransformPosition(Aim),T<17.4?60.f:T<21.5?53.f:68.f);
    }
    if(Name.Contains(TEXT("Tack")) && T>2.25 && T<12.5)
    {
        auto& Rig=T<7.?West:Pack;
        const auto TF=Rig.Beast->GetComponentTransform();
        const FVector Spot=T<7.?FVector(0.,81.,142.):FVector(0.,74.,96.);
        Scope(TF.TransformPosition(Spot+FVector(-131.,59.,8.)),TF.TransformPosition(Spot),44.f);
    }
    constexpr float Views[]={.6f,1.77f,2.288f,2.77f,3.78f,4.88f,5.99f,6.88f,7.86f,9.44f,11.4f,12.67f,
        13.57f,14.67f,15.67f,16.67f,17.67f,18.67f,19.67f,20.67f,21.57f,22.8f,24.65f,26.78f};
    for(int J=0;J<UE_ARRAY_COUNT(Views);J++)Plate(Views[J],FString::Printf(TEXT("Coach%02d"),J));
    if(Circuit && Once(27.73))Stand({-3108.,0.,.5},0.f);
    if(T>(Full?705.:Circuit?387.:27.68))
    {
        int32 Laps=100;
        double MinAlley=DBL_MAX;
        for(const auto& C:Traffic->Carts)
        {
            Trait(TEXT("berths"),C.Calls);
            Trait(TEXT("driver_yield"),C.PedestrianWait);
            Trait(TEXT("unloading_seconds"),C.Waited);
            Trait(TEXT("laps"),C.Laps);
            Trait(&C==&West?TEXT("laps_dyers"):&C==&East?TEXT("laps_silk"):TEXT("laps_salt"),C.Laps);
            Trait(TEXT("alley_metres"),C.BackLane*.01);
            MinAlley=FMath::Min(MinAlley,C.BackLane);
            Trait(TEXT("turns"),C.Turnouts);
            Trait(TEXT("hoofs"),C.Hoves);
            Laps=FMath::Min(Laps,C.Laps);
        }
        for(const auto& G:P->Crowd->Kin.Pairs)
            Trait(TEXT("family_yield"),G.TrafficWait);
        Trait(TEXT("stops"),West.Stops);
        Trait(TEXT("restarts"),West.Restarts);
        Trait(TEXT("shortest_alley"),MinAlley*.01);
        Finish((!Full || (Laps>=2 && MinAlley>3210. && !Traits.FindRef(TEXT("mapped_overlap")) &&
                !Traits.FindRef(TEXT("missing_road")) && Traits.FindRef(TEXT("road_rise"))<5. && Traits.FindRef(TEXT("arrival_at_pagoda"))>1.)) && West.Stops>0 && West.Restarts>0 && Traits.FindRef(TEXT("waited"))>.53 &&
            Traits.FindRef(TEXT("nose"))<354. && Traits.FindRef(TEXT("bend"))>.79 &&
            Traits.FindRef(TEXT("seam"))<.1 && Traits.FindRef(TEXT("reach"))<.01 &&
            Traits.FindRef(TEXT("salt_holds"))>730 && Traits.FindRef(TEXT("rein_error"))<.4 && Traits.FindRef(TEXT("blocked_by_static"))==0. && Traits.FindRef(TEXT("depth"))<.02 && !Traits.FindRef(TEXT("fast_steps")) && (!Circuit || (Laps>0 && West.Calls>=2 && East.Calls>=2 && Pack.Calls>=2 && !Traits.FindRef(TEXT("sliding_berth")))),
            TEXT("Deliveries through two gates and the dyers lane, hands, stops and clearance"));
    }
}
