#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverSound.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/SkeletalMesh.h"
#include "RiverFooting.h"
#include "RiverScroll.h"
#include "RiverTimber.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverVeil.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "EngineUtils.h"

namespace RiverTileCheck
{
    // Measure the final pose, including the sole, without relying on the
    // movement capsule or the IK solver's own ground samples.
    void CheckBoots(ARiverRunner& Player,int32 Site,int32 Side,double Left,double Clock,TMap<FString,double>& Data,double* Bend,float Dt)
    {
        auto* Skin=Player.GetMesh();
        const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FCollisionQueryParams Filter(SCENE_QUERY_STAT(ShoeTile),false,&Player);
        double Low=1.e4,Clear[2]={1.e4,1.e4};
        int32 Seen=0;
        for(int Foot=0;Foot<2;++Foot)
        {
            const auto Hip=Skin->GetSocketLocation(Foot?TEXT("thigh_r"):TEXT("thigh_l"));
            const auto Knee=Skin->GetSocketLocation(Foot?TEXT("calf_r"):TEXT("calf_l"));
            const auto Heel=Skin->GetSocketLocation(BianFooting::Ankles[Foot]);
            const auto Axis=(Heel-Hip).GetSafeNormal();
            const auto Pole=FVector::VectorPlaneProject(Knee-Hip,Axis);
            const auto Ahead=FVector::VectorPlaneProject(Player.GetActorForwardVector(),Axis);
            if((Pole|Ahead)<-.15 && Ahead.SizeSquared()>.09)
                Data.FindOrAdd(TEXT("knee_backwards"))++;
            const double Cos=(Knee-Hip).GetSafeNormal()|(Heel-Knee).GetSafeNormal();
            const double Flex=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Cos,-1.,1.)));
            auto& High=Data.FindOrAdd(TEXT("knee_bend"));
            auto& Rate=Data.FindOrAdd(TEXT("knee_deg_per_sec"));
            High=FMath::Max(High,Flex);
            if(Bend[Foot]>=0. && Dt>.001f)Rate=FMath::Max(Rate,FMath::Abs(Flex-Bend[Foot])/Dt);
            Bend[Foot]=Flex;
            const auto Deform=[&](FName Bone)
            {
                const auto Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone));
                return Bind.Inverse()*Skin->GetSocketTransform(Bone);
            };
            const auto FootX=Deform(BianFooting::Ankles[Foot]),ToeX=Deform(BianFooting::Toes[Foot]);
            for(const auto& Pin:BianFooting::HeronShoes[Foot].Hull)
            {
                const FVector Bind(Pin.X,Pin.Y,Pin.Z);
                const auto Sole=FMath::Lerp(FootX.TransformPosition(Bind),ToeX.TransformPosition(Bind),Pin.Toe);
                FHitResult Under;
                if(!Player.GetWorld()->LineTraceSingleByChannel(Under,Sole+FVector(0.,0.,65.),Sole-FVector(0.,0.,124.),ECC_Pawn,Filter))continue;
                if(!River::IsPantile(Cast<UStaticMeshComponent>(Under.GetComponent())))continue;
                Low=FMath::Min(Low,Sole.Z-Under.ImpactPoint.Z);
                Clear[Foot]=FMath::Min(Clear[Foot],Sole.Z-Under.ImpactPoint.Z);
                ++Seen;
            }
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("TileDebug")))
            UE_LOG(LogTemp,Display,TEXT("BIAN support %d %d %.3f %6.1f %6.1f %6.1f %6.1f %d"),Site,Side,Clock,Left,
                Player.GetActorLocation().Z,Clear[0],Clear[1],int(Player.GetCharacterMovement()->MovementMode));
        if(Seen<32){Data.FindOrAdd(TEXT("shoe_missing"))++;return;}
        Data.FindOrAdd(TEXT("shoe_frames"))++;
        Data.FindOrAdd(TEXT("shoe_contacts"))+=Seen;
        if(Low<-.95)Data.FindOrAdd(TEXT("tile_through"))++;
        if(Low>6.)Data.FindOrAdd(TEXT("tile_high"))++;
        double& Pen=Data.FindOrAdd(TEXT("sole_through_cm"));
        double& Air=Data.FindOrAdd(TEXT("sole_clear_cm"));
        if(-Low>Pen || Low>Air)
        {
            if(Low<-1. || Low>6.)
                UE_LOG(LogTemp,Display,TEXT("BIAN shoe %d reverse=%d t=%.3f d=%.1f gap=%.3f moving=%.2f at %s"),
                    Site,Side,Clock,Left,Low,Player.GetVelocity().Size2D(),*Player.GetActorLocation().ToCompactString());
            Pen=FMath::Max(Pen,-Low);Air=FMath::Max(Air,Low);
        }
    }
}

void ARiverProbe::ShelterCheck(float Dt)
{
    const bool Study=Name.Contains(TEXT("Study"));
    if(Frame==1)
    {
        // Each tied stock of spare timbers has its own blocker. Derive
        // the stations from the loaded level, including the cooked game.
        for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
        {
            if(!River::IsTimberScreen(*It))continue;
            Screens.Emplace(*It);
        }
        Screens.Sort([](const auto& A,const auto& B){
            const auto X=A->GetActorLocation(),Y=B->GetActorLocation();
            return X.X==Y.X?X.Y<Y.Y:X.X<Y.X;
        });
        Peak(TEXT("screens"),Screens.Num());
        if(Screens.Num()!=19){Finish(false,TEXT("Roof screen count"));return;}
    }
    const bool Interrupt=Name.Contains(TEXT("Cancel"));
    const FKey Departures[]={EKeys::A,EKeys::SpaceBar,EKeys::SpaceBar,EKeys::M,EKeys::E,EKeys::J};
    const int32 Count=Interrupt?int32(UE_ARRAY_COUNT(Departures)):Study?2:Screens.Num();
    if(Index>=Count)
    {
        if(Interrupt)
        {
            if(P->Steel.IsValid())
            {
                Peak(TEXT("draw_error"),P->Steel->LatchError);
                Peak(TEXT("blows"),P->Steel->Started);
            }
            Finish(Traits.FindRef(TEXT("low_start"))==Count && Traits.FindRef(TEXT("released"))==Count &&
                   Traits.FindRef(TEXT("action_taken"))==Count && !P->bMap && !Traits.FindRef(TEXT("lost_action")) &&
                   Traits.FindRef(TEXT("on_stack"))==1 && Traits.FindRef(TEXT("back_on_roof"))==1 &&
                   Traits.FindRef(TEXT("anchor_error_cm"))<.1 && Traits.FindRef(TEXT("peak_head"))<10.5 &&
                   Traits.FindRef(TEXT("blows"))==1,
                   TEXT("Leave low posture with a step, climb, jump, map, sleeve blade and sword"));
            return;
        }
        const bool Seen=Traits.FindRef(TEXT("sheltered"))==Count*6 && Traits.FindRef(TEXT("peeked"))==Count*3 &&
                        Traits.FindRef(TEXT("direct_view"))==Count*3 && !Traits.FindRef(TEXT("no_observer"));
        Finish(Seen && Traits.FindRef(TEXT("stood"))==Count && Traits.FindRef(TEXT("hid"))==Count*2 &&
               !Traits.FindRef(TEXT("through_crate")) && !Traits.FindRef(TEXT("tile_through")) &&
               !Traits.FindRef(TEXT("knee_backwards")) && !Traits.FindRef(TEXT("hem_through")) &&
               Traits.FindRef(TEXT("hem_checks"))==Count*2 && Traits.FindRef(TEXT("hem_strain"))<.15,
               TEXT("Drop into cover, peek and return on a tiled pitch"));
        return;
    }
    auto* Crate=CastChecked<AStaticMeshActor>(Screens[Index].Get());
    const auto Middle=Crate->GetActorLocation();
    FCollisionQueryParams Filter(SCENE_QUERY_STAT(LowTimber),false,P);
    if(!MarkSeconds)
    {
        double Best=1.e6;
        for(double Side:{-1.,1.})
        {
            const FVector At=Middle+Crate->GetActorForwardVector()*(Side*108.);
            FHitResult Hit;
            if(GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0.,0.,95.),At-FVector(0.,0.,249.),ECC_Pawn,Filter)
              && River::IsPantile(Cast<UStaticMeshComponent>(Hit.GetComponent())) && Hit.ImpactPoint.Z<Best)
            {
                Last=Hit.ImpactPoint; Best=Last.Z;
            }
        }
        if(Best>9.e5){Finish(false,TEXT("No tiles below the cover station"));return;}
        Stand(Last,(Middle-Last).Rotation().Yaw+(Interrupt && Index==2?180.f:0.f));
        TileBend[0]=TileBend[1]=-1.;
        MarkSeconds=Seconds;
        return;
    }
    const auto Forward=(Middle-Last).GetSafeNormal2D();
    const auto Side=FVector::CrossProduct(FVector::UpVector,Forward);
    auto* PC=CastChecked<APlayerController>(P->GetController());
    // Measure the eye on the actual facing tiles. A fixed height above
    // the downhill hiding place can put it inside the opposite ridge.
    auto Observer=[&](double Flank,FVector& Eye)
    {
        const auto At=Last+Forward*253.+Side*Flank;
        FHitResult Foot;
        if(!GetWorld()->LineTraceSingleByChannel(Foot,At+FVector(0.,0.,387.),At-FVector(0.,0.,93.),ECC_Pawn,Filter)
            || !River::IsPantile(Cast<UStaticMeshComponent>(Foot.GetComponent())))return false;
        Eye=Foot.ImpactPoint+FVector(0.,0.,162.);
        return true;
    };
    auto Cross=[&](float T){return Seconds-MarkSeconds>=T && Seconds-MarkSeconds-Dt<T;};
    auto Press=[&](FKey Key,bool Down)
    {
        auto* GC=GetWorld()->GetGameViewport();
        PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
            Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
        Trait(TEXT("input_events"));
    };
    const FKey LowKey=Index%2?EKeys::Gamepad_LeftShoulder:EKeys::Z;
    const FKey LookKey=Index%2?EKeys::Gamepad_LeftTrigger:EKeys::RightMouseButton;
    if(Cross(.53f))Press(LowKey,true);
    if(Interrupt)
    {
        const auto Key=Departures[Index];
        const float Local=Seconds-MarkSeconds;
        if(Local>.95f && Local<2.47f)
        {
            const double Z=P->GetMesh()->GetSocketLocation(TEXT("Head")).Z;
            const double Root=P->GetActorLocation().Z-P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-2.2;
            Peak(TEXT("anchor_error_cm"),FMath::Abs(P->GetMesh()->GetComponentLocation().Z-Root));
            if(const auto* Before=Traits.Find(TEXT("previous_head")))
            {
                const double Speed=FMath::Abs(*Before-Z)/Dt*.01;
                const TCHAR* Names[]={TEXT("step_head"),TEXT("climb_head"),TEXT("jump_head"),TEXT("map_head"),
                                      TEXT("flick_head"),TEXT("attack_head")};
                Peak(Names[Index],Speed);
                Peak(TEXT("peak_head"),Speed);
                if(Speed>9.)
                    UE_LOG(LogTemp,Display,TEXT("BIAN rise %d at %.3f head %.2f m/s z=%.1f above root %.1f"),
                            Index,Local,Speed,Z-Last.Z,Z-P->GetActorLocation().Z);
            }
            Traits.FindOrAdd(TEXT("previous_head"))=Z;
            if(Index==1 || Index==2)
            {
                const double DZ=P->GetActorLocation().Z-Last.Z-92.2;
                Peak(Index==1?TEXT("climb_height"):TEXT("jump_height"),DZ);
            }
        }
        else Traits.Remove(TEXT("previous_head"));
        if(Study && Index!=3)
        {
            Scope(Last+Side*476.+Forward*38.+FVector(0.,0.,183.),Last+FVector(0.,0.,161.)+Forward*46.,72.f);
            int32 Still=0;
            for(float At:{1.19f,1.24f,1.29f,1.36f,1.46f,1.58f,1.75f,2.23f})
                Plate(MarkSeconds+At,FString::Printf(TEXT("Exit%dF%d"),Index,Still++));
        }
        if(Cross(1.21f))
        {
            if(P->bIsCrouched && P->CoverDepth()>.99f)Trait(TEXT("low_start"));
            Press(Key,true);
        }
        if(Cross(1.38f))Press(Key,false);
        if(Cross(1.43f))
        {
            if(!P->bIsCrouched && !P->bAtCover &&
               FMath::IsNearlyEqual(P->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight(),90.f))
                Trait(TEXT("released"));
            const bool Taken=Index==0?FVector::Dist2D(P->GetActorLocation(),Last)>9.:
                Index==1?P->Mode==ERunnerMove::Climb:
                Index==2?P->GetCharacterMovement()->IsFalling():
                Index==3?P->bMap:Index==4?P->Veil && P->Veil->bOut:
                P->Steel.IsValid() && (P->Steel->IsBusy() || P->Steel->IsDrawn());
            Trait(Taken?TEXT("action_taken"):TEXT("lost_action"));
            UE_LOG(LogTemp,Display,TEXT("BIAN departure %d result=%d low=%d cap=%.1f value=%.1f"),
                Index,int(Taken),int(P->bAtCover),P->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight(),
                FVector::Dist2D(P->GetActorLocation(),Last));
        }
        if(Cross(1.82f))Press(LowKey,false);
        if(Index==3 || Index==4)
        {
            if(Cross(2.05f))Press(Key,true);
            if(Cross(2.14f))Press(Key,false);
        }
        if(Seconds-MarkSeconds>2.94f)
        {
            if(Index==1 && P->GetCharacterMovement()->IsMovingOnGround() && P->GetActorLocation().Z>Middle.Z+124.)
                Trait(TEXT("on_stack"));
            if(Index==2 && P->GetCharacterMovement()->IsMovingOnGround() && FMath::Abs(P->GetActorLocation().Z-Last.Z-92.)<7.)
                Trait(TEXT("back_on_roof"));
            ++Index;MarkSeconds=0.f;
        }
        return;
    }
    if(Cross(1.57f))Press(LookKey,true);
    if(Cross(2.48f))Press(LookKey,false);
    if(Cross(3.38f))Press(LowKey,false);
    if(Study)
    {
        if(!Name.Contains(TEXT("Follow")) && Index==0)
        {
            const auto At=Last+FVector(0.,0.,98.);
            Scope(At+Side*347.+Forward*71.+FVector(0.,0.,73.),At+Forward*36.,60.f);
        }
        else if(!Name.Contains(TEXT("Follow")))
        {
            FVector Eye;
            if(Observer(-31.,Eye))Scope(Eye,Last+FVector(0.,0.,137.),56.f);
        }
        const TCHAR* Captures[]={TEXT("Ready"),TEXT("Drop"),TEXT("Fold"),TEXT("Hidden"),TEXT("Peek"),TEXT("Ducked"),TEXT("Up")};
        int32 I=0;
        for(float Time:{.47f,.71f,.84f,1.39f,2.22f,3.27f,3.93f})
            Plate(MarkSeconds+Time,FString::Printf(TEXT("Side%d%s"),Index,Captures[I++]));
    }
    const bool Peek=Cross(2.33f),Down=Cross(1.39f)||Cross(3.25f);
    if(Seconds-MarkSeconds>.38f)
    {
        RiverTileCheck::CheckBoots(*P,Index,0,0.,Seconds,Traits,TileBend,Dt);
        // Check the final simulated cloth against collision, independently
        // of the solver's sampled tile band and the movement capsule.
        if(P->Robe && P->Robe->IsVisible())
        {
            const auto Origin=P->Robe->GetComponentLocation();
            const auto Mesh=P->Robe->Surface();
            int32 Samples=0;
            double Gap=1.e5;
            for(const auto& Local:Mesh)
            {
                const FVector V=Origin+Local;
                if(V.Z>Last.Z+44.)continue;
                FHitResult Stone;
                if(GetWorld()->LineTraceSingleByChannel(Stone,V+FVector(0,0,95.),V-FVector(0,0,104.),ECC_Pawn,Filter) &&
                   River::IsPantile(Cast<UStaticMeshComponent>(Stone.GetComponent())))
                {
                    ++Samples;
                    Gap=FMath::Min(Gap,V.Z-Stone.ImpactPoint.Z);
                }
            }
            Trait(TEXT("hem_pins"),Samples);
            Peak(TEXT("hem_strain"),P->Robe->MaxStrain);
            if(Samples>0)
            {
                Peak(TEXT("hem_cut_cm"),FMath::Max(0.,-Gap));
                if(Gap<-.12)Trait(TEXT("hem_through"));
                if(Down)
                {
                    Trait(TEXT("hem_checks"));
                    Peak(TEXT("hem_space_cm"),Gap);
                }
            }
        }
        auto* Body=P->GetMesh();
        for(FName Bone:{FName("Head"),FName("hand_l"),FName("hand_r"),FName("calf_l"),FName("calf_r")})
        {
            const auto Offset=Body->GetSocketLocation(Bone)-Middle;
            const double D=-(Forward|Offset);
            if(D<48.4+(Bone=="Head"?11.:5.) && Offset.Z<69. && FMath::Abs(Side|Offset)<78.)
                Trait(TEXT("through_crate"));
        }
    }
    if(Down || Peek)
    {
        const FVector Face=P->GetMesh()->GetSocketLocation(TEXT("Head"))+FVector(0.,0.,10.);
        int32 Hidden=0;
        for(float Flank:{-1.f,0.f,1.f})
        {
            FVector Eye;
            if(!Observer(Flank*77.,Eye))
            {
                Trait(TEXT("no_observer"));
                UE_LOG(LogTemp,Display,TEXT("BIAN stock Missing %d %.1f"),Index,Flank);continue;
            }
            FHitResult Barrier;
            const bool Blocked=GetWorld()->LineTraceSingleByChannel(Barrier,Eye,Face,ECC_Visibility,Filter);
            if(Blocked && Barrier.GetActor()==Crate)++Hidden;
            else if(!Blocked)Trait(TEXT("direct_view"));
            else Trait(TEXT("side_obstruction"));
            if((Down && (!Blocked || Barrier.GetActor()!=Crate)) || (Peek && Blocked))
                UE_LOG(LogTemp,Display,TEXT("BIAN stock Obstruction %d %.1f z=%.1f hit=%s"),Index,Flank,
                    Eye.Z-Last.Z,*GetNameSafe(Barrier.GetActor()));
        }
        if(Down && P->bIsCrouched && P->CoverDepth()>.997f)Trait(TEXT("hid"));
        if(Down)Trait(TEXT("sheltered"),Hidden);
        if(Peek && !P->bIsCrouched && P->CoverDepth()<.002f)Trait(TEXT("peeked"),3-Hidden);
        if(Study)UE_LOG(LogTemp,Display,TEXT("BIAN stock %d duck=%d cap=%d rays=%d face=%.2f top=%.2f depth=%.3f"),
              Index,int(Down),int(P->bIsCrouched),Hidden,Face.Z-Last.Z,Middle.Z-Last.Z+64.6,P->CoverDepth());
    }
    if(Seconds-MarkSeconds>4.03f)
    {
        if(!P->bIsCrouched && !P->bAtCover && P->CoverDepth()<.002f)Trait(TEXT("stood"));
        ++Index;MarkSeconds=0.f;
    }
}

void ARiverProbe::LoftShow(float Dt)
{
    if(Name.Contains(TEXT("Window"))){WindowCheck(Dt);return;}
    if(Name.Contains(TEXT("Shelter"))){ShelterCheck(Dt);return;}
    static const auto Book=River::Read("Lofts");
    if(!Book){Finish(false,TEXT("Missing roof survey"));return;}
    const auto& Rows=Book->GetArrayField(TEXT("rows"));
    const auto& Holes=Book->GetArrayField(TEXT("pits"));
    const auto& Walks=Book->GetArrayField(TEXT("walks"));
    auto Pt=[](const TArray<TSharedPtr<FJsonValue>>& V,int I=0)
    {
        return FVector(V[I]->AsNumber(),V[I+1]->AsNumber(),V[I+2]->AsNumber())*100.;
    };
    auto* Move=P->GetCharacterMovement();
    if(Frame==1)
    {
        // A clean vertical ray should meet the authored pitch, including
        // overhangs and hipped returns. A prop on top is allowed.
        FCollisionQueryParams Ignore(SCENE_QUERY_STAT(EaveSurvey),false,P);
        for(const auto& Row:Rows)
        {
            auto& Cells=Row->AsArray();
            const auto Q=Pt(Cells,1);
            FHitResult Hit;
            const bool bHit=GetWorld()->LineTraceSingleByChannel(Hit,Q+FVector(0,0,165.),Q-FVector(0,0,180.),ECC_Pawn,Ignore);
            const double Gap=bHit?Q.Z-Hit.ImpactPoint.Z:333.;
            Peak(TEXT("below_pitch_cm"),Gap);
            if(Gap>7.)
            {
                if(Traits.FindRef(TEXT("missing"))<8.)UE_LOG(LogTemp,Display,TEXT("BIAN pitch %d %s gap %.1f"),int(Cells[0]->AsNumber()),*Q.ToString(),Gap);
                Trait(TEXT("missing"));
            }
            Trait(TEXT("sampled"));
        }
        for(const auto& Point:Book->GetArrayField(TEXT("gables")))
        {
            const auto Q=Pt(Point->AsArray(),1);
            FHitResult Hit;
            const bool bHit=GetWorld()->LineTraceSingleByChannel(Hit,Q+FVector(0,0,70.),Q-FVector(0,0,85.),ECC_Pawn,Ignore);
            const auto* Piece=Cast<UStaticMeshComponent>(Hit.GetComponent());
            const auto* Material=Piece?Piece->GetMaterial(0):nullptr;
            const double Gap=bHit?Q.Z-Hit.ImpactPoint.Z:155.;
            const bool bStone=Material && Material->GetFName()==TEXT("M_Lime");
            const bool bDressed=Material && Material->GetFName()==TEXT("M_Tile");
            if(bStone)Trait(TEXT("exposed_wall"));
            if(Gap>7. || Gap< -19. || !bDressed)
            {
                if(Traits.FindRef(TEXT("verge_miss"))<10.)UE_LOG(LogTemp,Display,
                    TEXT("BIAN gable %d %s %s gap %.1f"),int(Point->AsArray()[0]->AsNumber()),
                    *Q.ToString(),*GetNameSafe(Material),Gap);
                Trait(TEXT("verge_miss"));
            }
            Trait(TEXT("gable_samples"));
            Peak(TEXT("below_gable_cm"),Gap);
            Peak(TEXT("above_gable_cm"),-Gap);
        }
    }
    if(Name.Contains(TEXT("Ridges")))
    {
        // Use the same world survey as the vertical checks. Walk over the
        // ridge from either side, not just to the foot of the facing.
        struct FProfile { int32 Plot; FVector A,B; };
        const bool Few=Name.Contains(TEXT("Few"));
        static const TArray<FProfile> Sections=[&]()
        {
            TArray<FProfile> Plan;
            auto Collect=[&](const auto& Marks,bool Old)
            {
                for(int32 I=0,J=0;I<Marks.Num();I=J)
                {
                    auto First=Marks[I]->AsArray();
                    const int32 Plot=int32(First[0]->AsNumber());
                    J=I+1;
                    while(J<Marks.Num() && int32(Marks[J]->AsArray()[0]->AsNumber())==Plot)++J;
                    if(Few && Plot!=0 && Plot!=19 && Plot!=3 && Plot!=4 && Plot!=7 && Plot!=42 && Plot!=65 && Plot!=75)continue;
                    // Both edge samples are complete even where a central
                    // tile is missing. Bypass the hole by two metres.
                    const auto Near=Pt(Marks[I+1]->AsArray(),1);
                    const auto Far=Pt(Marks[J-2]->AsArray(),1);
                    const auto Across=(Far-Near).GetSafeNormal2D();
                    const bool Pit=Holes.ContainsByPredicate([Plot](const auto& H) {return int32(H->AsArray()[0]->AsNumber())==Plot;});
                    const auto Centre=FMath::Lerp(Near,Far,Old?.5:4.89/9.74)+(Pit?(Pt(First,1)-Near)*.515:FVector::ZeroVector);
                    const auto Along=(Pt(First,1)-Near).GetSafeNormal2D();
                    const auto Crown=FMath::Lerp(Near,Far,Old?.5:4.89/9.74);
                    if(Name.Contains(TEXT("Oblique")))
                    {
                        const auto Route=(Across-Along*.84).GetSafeNormal2D();
                        Plan.Add(FProfile{Plot,Centre-Route*158.,Centre+Route*158.});
                    }
                    else if(Name.Contains(TEXT("Along")))
                    {
                        const auto Lane=Crown+Across*(Old?12.:6.);
                        Plan.Add(FProfile{Plot,Lane-Along*158.,Lane+Along*158.});
                    }
                    else Plan.Add(FProfile{Plot,Centre-Across*158.,Centre+Across*158.});
                }
            };
            Collect(Book->GetArrayField(TEXT("gables")),true);
            Collect(Rows,false);
            return Plan;
        }();
        const bool Reverse=Index%2!=0;
        if(Index>=Sections.Num()*2)
        {
            Peak(TEXT("profiles"),Sections.Num());
            const bool Grounded=Traits.FindRef(TEXT("ridge_samples"))>16.*Sections.Num() &&
                !Traits.FindRef(TEXT("ridge_void")) && !Traits.FindRef(TEXT("ridge_clip")) &&
                !Traits.FindRef(TEXT("knee_backwards")) && !Traits.FindRef(TEXT("tile_through")) &&
                Traits.FindRef(TEXT("shoe_frames"))==Traits.FindRef(TEXT("ridge_samples"));
            Finish(Grounded && Sections.Num()>=(Few?8:65) && !Traits.FindRef(TEXT("missing")) && !Traits.FindRef(TEXT("blocked_ridges")) &&
                Traits.FindRef(TEXT("ridge_out"))==Sections.Num() && Traits.FindRef(TEXT("ridge_back"))==Sections.Num(),
                Grounded?TEXT("Walked the two pitches of each shop"):TEXT("Check the pitched roof, boot and knee traces"));
            return;
        }
        const auto& Line=Sections[Index/2];
        const auto A=Reverse?Line.B:Line.A,B=Reverse?Line.A:Line.B;
        const auto Direction=(B-A).GetSafeNormal2D();
        const bool Sprint=Name.Contains(TEXT("Sprint"));
        if(!MarkSeconds)
        {
            FHitResult Floor;
            if(!GetWorld()->LineTraceSingleByChannel(Floor,A+FVector(0,0,312.),A-FVector(0,0,60.),ECC_Pawn,
               FCollisionQueryParams(SCENE_QUERY_STAT(TileTest),false,P)))
            {Finish(false,TEXT("Missing approach to a ridge"));return;}
            TileBend[0]=TileBend[1]=-1.;
            Stand(Floor.ImpactPoint+FVector(0.,0.,10.),Direction.Rotation().Yaw);
            if(Sprint)P->StrideOn();
            else if(!Reverse)P->StrollOn();
            MarkSeconds=Seconds;HaltTime=0.;Last=A;
            return;
        }
        const FVector Here=P->GetActorLocation();
        const double Left=(B-Here)|Direction;
        const bool Done=Left<12. && Here.Z>A.Z+51.;
        const bool Failed=HaltTime>.73 || Seconds-MarkSeconds>4.5 || Here.Z<A.Z-10.;
        if(!Done && !Failed)
        {
            if(Seconds-MarkSeconds>.14)
            {
                if(Name.Contains(TEXT("RidgeStudy")) && (Line.Plot==0 || Line.Plot==7 || Line.Plot==42))
                {
                    const auto Across=FVector::CrossProduct(FVector::UpVector,Direction);
                    const auto Focus=Here+FVector(0.,0.,-19.);
                    Scope(Focus+Across*341.+Direction*93.+FVector(0.,0.,52.),Focus,58.f);
                    if(Left<257. && Left>57.)
                        Plate(Seconds-.17f*Dt,FString::Printf(TEXT("At%02d%c%d"),Line.Plot,Reverse?'B':'A',
                              FMath::Clamp(FMath::FloorToInt((257.-Left)/40.),0,4)));
                }
                if(Left<260. && Left>64.)
                {
                    FHitResult Surface;
                    const auto Top=Here-FVector(0.,0.,29.);
                    const auto Base=Here-FVector(0.,0.,220.);
                    if(GetWorld()->LineTraceSingleByChannel(Surface,Top,Base,ECC_Pawn,
                        FCollisionQueryParams(SCENE_QUERY_STAT(CrestTest),false,P)))
                    {
                        const double Deep=Surface.ImpactPoint.Z-(Here.Z-90.);
                        Peak(TEXT("ridge_clip_cm"),Deep);
                        Peak(TEXT("ridge_gap_cm"),-Deep);
                        if(Deep>2.)Trait(TEXT("ridge_clip"));
                    }
                    else Trait(TEXT("ridge_void"));
                    Trait(TEXT("ridge_samples"));
                    RiverTileCheck::CheckBoots(*P,Line.Plot,int(Reverse),Left,Seconds,Traits,TileBend,Dt);
                }
                P->AddMovementInput(Direction,1.f,true);
                if(FVector::DistSquared2D(Here,Last)<.042)HaltTime+=Dt;
                else HaltTime=0.;
                Last=Here;
            }
            return;
        }
        if(Done)Trait(Reverse?TEXT("ridge_back"):TEXT("ridge_out"));
        else
        {
            auto& Floor=Move->CurrentFloor.HitResult;
            UE_LOG(LogTemp,Display,TEXT("BIAN stuck on ridge %d reverse=%d at %s over %s height %.1f floor %.1f pitch %.3f"),
                Line.Plot,int(Reverse),*Here.ToCompactString(),*GetNameSafe(Floor.GetComponent()),Move->MaxStepHeight,
                Floor.ImpactPoint.Z,Floor.ImpactNormal.Z);
            Trait(TEXT("blocked_ridges"));
        }
        P->StrollOff();P->StrideOff();
        MarkSeconds=0.f;
        ++Index;
        return;
    }
    if(Name.Contains(TEXT("Cross")))
    {
        // A single trip in the unfixed chase camera. Start on the teahouse,
        // take the plank, cross the ridge, run the hawser and enter the hole
        // from a solid tile. Only the first frame ever positions the pawn.
        const auto Span=[&](int32 I,bool End)
        {
            const auto& Row=Walks[I]->AsObject()->GetArrayField(TEXT("points"));
            return Pt((End?Row.Last():Row[0])->AsArray());
        };
        if(Walks.Num()<15 || Holes.Num()<2 || Holes[1]->AsArray()[0]->AsNumber()!=11 ||
           Walks[13]->AsObject()->GetBoolField(TEXT("rope")) || !Walks[14]->AsObject()->GetBoolField(TEXT("rope")))
        {
            Finish(false,TEXT("Check the Tea Road survey"));return;
        }
        const auto& Well=Holes[1]->AsArray();
        const FVector RoofMarks[]={Span(13,true)+FVector(0.,166.,0.),Span(13,true),Span(13,false),
            {-3242.,-1081.,558.},Span(14,false),Span(14,true),Pt(Well,1),Pt(Well,4)};
        if(Frame==1)
        {
            const FCollisionQueryParams Ignore(SCENE_QUERY_STAT(RoofStart),false,P);
            FHitResult Hit;
            if(!GetWorld()->LineTraceSingleByChannel(Hit,RoofMarks[0]+FVector(0,0,330.),RoofMarks[0]-FVector(0,0,100.),ECC_Pawn,Ignore))
            {
                Finish(false,TEXT("Missing teahouse roof"));return;
            }
            Stand(Hit.ImpactPoint,-90.f);P->StrideOff();
            RouteStep=1;Last=Hit.ImpactPoint;
            return;
        }
        const auto Foot=P->GetActorLocation()-FVector(0.,0.,92.);
        if(RouteStep>=6)MeasureWindow(Dt,11,4,WindowCSV.IsEmpty());
        const auto& Go=RoofMarks[RouteStep];
        const auto Gap=Go-Foot;
        const auto Heading=(Go-RoofMarks[RouteStep-1]).GetSafeNormal2D();
        if(Name.Contains(TEXT("Views")) && !Traits.Contains(TEXT("shot")+FString::FromInt(RouteStep))
            && Gap.Size2D()<108. && (RouteStep<6 || Foot.Z<94.))
        {
            Plate(Seconds-Dt*.21f,FString::Printf(TEXT("Leg%02d"),RouteStep));
            Trait(*(TEXT("shot")+FString::FromInt(RouteStep)));
        }
        if(Seconds<.99)return;
        if(FVector::Dist(Foot,Last)>9.){Last=Foot;HaltTime=0.;}
        else HaltTime+=Dt;
        auto* Head=P->GetController();
        const double Pitch=RouteStep<4?-19.:RouteStep<6?-21.:RouteStep==6?-34.:-11.;
        if(Head)
        {
            const FRotator Current=Head->GetControlRotation();
            FRotator Look=FMath::RInterpTo(Current,FRotator(Pitch,Heading.Rotation().Yaw,0.),Dt,4.591f);
            // For the optional walking take, ease the player's manual
            // turn at the foot of the drop. Keep the rapid turn in QA.
            if(Name.Contains(TEXT("Glide")) && RouteStep==7)
                Look.Yaw=Current.Yaw+FMath::Clamp(FRotator::NormalizeAxis(Look.Yaw-Current.Yaw),-127.*Dt,127.*Dt);
            Head->SetControlRotation(Look);
        }
        if(RouteStep==6)
        {
            Peak(TEXT("drop_cm"),RoofMarks[5].Z-Foot.Z);
            if(Move->IsFalling())Trait(TEXT("descent_seconds"),Dt);
        }
        if((RouteStep<6 && Foot.Z<302.) || HaltTime>1.7 || Seconds>31.)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN broken run leg %d feet %s to %s"),RouteStep,
                *Foot.ToCompactString(),*Go.ToCompactString());
            Finish(false,TEXT("Interrupted before the dyer's doorway"));return;
        }
        const bool Landed=Foot.Z<57. && Move->IsMovingOnGround();
        if(Gap.Size2D()<17. && (RouteStep<6 || Landed))
        {
            Trait(TEXT("travel_m"),FVector::Dist2D(Go,RoofMarks[RouteStep-1])*.01);
            if(RouteStep==2)Trait(TEXT("plank"));
            if(RouteStep==5)Trait(TEXT("line"));
            if(RouteStep==6)Trait(TEXT("inside"));
            if(++RouteStep>=int32(UE_ARRAY_COUNT(RoofMarks)))
            {
                Finish(Traits.FindRef(TEXT("drop_cm"))>390. && Traits.FindRef(TEXT("descent_seconds"))>.34 &&
                    P->Resets==StartResets && Foot.Z<22.,TEXT("Tea Road to the dyer's stall, continuous with no resets"));return;
            }
        }
        const FVector Delta=RoofMarks[RouteStep]-Foot;
        const double Scale=FMath::Clamp(Delta.Size2D()/112.,.219,1.);
        if(Delta.Size2D()>4.)P->AddMovementInput((Delta-Move->Velocity*.092).GetSafeNormal2D(),Scale);
        return;
    }
    const bool Panorama=Name.Contains(TEXT("Views"));
    if(Panorama)
    {
        struct FCut{FVector Eye,Aim;};
        const FCut Cuts[]={
            {{-3174.,1615.,997.},{-3350.,1270.,472.}},{{-3390.,1244.,431.},{-3330.,962.,148.}},
            {{-3408.,1364.,154.},{-3350.,1012.,173.}},{{-3632.,-389.,563.},{-3450.,452.,385.}},
            {{8587.,-970.,1085.},{8881.,461.,622.}},{{10731.,2112.,1374.},{11091.,-556.,602.}},
            {{9210.,-3974.,1013.},{8791.,-4812.,468.}},{{7620.,-619.,981.},{7395.,647.,684.}},
            {{9889.,4708.,1366.},{8616.,3490.,493.}},{{2522.,4366.,706.},{2499.,3350.,367.}},
            {{-3410.,1052.,726.},{-3350.,1270.,472.}} };
        const int32 I=int32(Seconds/1.88f);
        if(I>=UE_ARRAY_COUNT(Cuts)){Finish(!Traits.FindRef(TEXT("missing")),TEXT("Tile and beam photographs"));return;}
        const auto& C=Cuts[I];
        if(I!=Index || Frame==1){Stand({C.Aim.X+271.,C.Aim.Y,0.},90.f);Index=I;}
        Scope(C.Eye,C.Aim,I==2?75.f:62.f);
        Plate(I*1.88f+1.61f,FString::Printf(TEXT("Plot%02d"),I));
        return;
    }
    const int32 N=Holes.Num(),M=Walks.Num();
    if(Index>=N+M*2 || (Index>=N && Name.Contains(TEXT("Pits"))))
    {
        Finish(N>=8 && M>=24 && !Traits.FindRef(TEXT("missing")) && !Traits.FindRef(TEXT("failed")) &&
               !Traits.FindRef(TEXT("verge_miss")) && Traits.FindRef(TEXT("gable_samples"))>=342. &&
               Traits.FindRef(TEXT("inside"))==N && P->Resets==StartResets,TEXT("Surveyed slopes, dropped into shops, walked connected roofs"));
        return;
    }
    const bool Pit=Index<N;
    const bool Returning=Index>=N+M;
    FVector A,B;
    bool Rope=false;
    if(Pit)
    {
        const auto& Row=Holes[Index]->AsArray();
        const auto& Routes=FRiverScroll::Walks();
        if(!Routes.IsValidIndex(M+Index) || !Routes[M+Index].bOpening)
        {
            Finish(false,TEXT("No chart mark over broken roof"));return;
        }
        const auto& Opening=Routes[M+Index];
        A=Opening.A*100.+FVector(0.,0.,100.);
        B=Opening.B*100.;
        if(!MarkSeconds)
        {
            // Check the same marker the player can actually set. Leave
            // room for shoulder movement beyond the 33 cm capsule.
            FHitResult Beam;
            const FVector Down(A.X,A.Y,166.);
            const FCollisionQueryParams Query(SCENE_QUERY_STAT(EntryHeadroom),false,P);
            const bool Blocked=GetWorld()->SweepSingleByChannel(Beam,A,Down,FQuat::Identity,
                ECC_Pawn,FCollisionShape::MakeSphere(47.f),Query);
            double Error=DBL_MAX;
            for(const auto& Shop:P->Skylight.Shops)
                Error=FMath::Min(Error,FVector::Dist2D(A,Shop.TransformPosition({-206.5,1.,0.})));
            if(Blocked || Error>.1 || !B.Equals(Pt(Row,4),.01))
            {
                UE_LOG(LogTemp,Display,TEXT("BIAN opening %d error %.3f, blocking part %s"),Index,Error,*GetNameSafe(Beam.GetComponent()));
                Finish(false,TEXT("Check the break, chart mark and shop threshold"));return;
            }
            Peak(TEXT("mark_error_cm"),Error);
            Trait(TEXT("open_shafts"));
        }
    }
    else
    {
        auto W=Walks[(Index-N)%M]->AsObject();
        const auto& Nodes=W->GetArrayField(TEXT("points"));
        A=Pt(Nodes[0]->AsArray());B=Pt(Nodes.Last()->AsArray());Rope=W->GetBoolField(TEXT("rope"));
        if(Returning)Swap(A,B);
    }
    const FVector Drive=(B-A).GetSafeNormal2D();
    const double Travel=FVector::Dist2D(A,B);
    const int32 I=Index-(Pit?0:N);
    const bool bListen=!Pit && P->Sound && FParse::Param(FCommandLine::Get(),TEXT("RiverFoley"));
    auto Matched=[&](){return Rope?P->Sound->CableSteps:P->Sound->BridgeSteps;};
    if(!MarkSeconds)
    {
        Stand(A,Drive.Rotation().Yaw);
        if(bListen)
        {
            Traits.Add(TEXT("before_crossing"),P->Sound->Steps);
            Traits.Add(TEXT("before_tread"),Matched());
            Traits.Add(TEXT("on_span"),0.);
        }
        MarkSeconds=Seconds;
        if(Pit)Move->SetMovementMode(MOVE_Falling);
        HaltTime=0.;
        Last=A;return;
    }
    const double T=Seconds-MarkSeconds;
    const auto At=P->GetActorLocation();
    const auto Feet=At-FVector(0.,0.,92.);
    const double Along=(Feet-A).Dot(Drive);
    const double Height=Pit?.31*100.:FMath::Lerp(A.Z,B.Z,FMath::Clamp(Along/Travel,0.,1.));
    if(bListen)
    {
        // Only score contacts clear of overlapping ridge tiles at each end.
        const double Padding=FMath::Min(Travel*.24,138.);
        int32 New=P->Sound->Steps-int32(Traits[TEXT("before_crossing")]);
        int32 Right=Matched()-int32(Traits[TEXT("before_tread")]);
        if(New && Along>=Padding && Along<=Travel-Padding)
        {
            Trait(TEXT("on_span"),Right);
            Trait(TEXT("crossing_contacts"),New);
            if(New!=Right)
            {
                Trait(TEXT("wrong_tread"),New-Right);
                UE_LOG(LogTemp,Display,TEXT("BIAN wrong tread %d %s %.1f / %.1f at %s"),
                    I,Rope?TEXT("cord"):TEXT("board"),Along,Travel,*Feet.ToString());
            }
        }
        Traits[TEXT("before_crossing")]=P->Sound->Steps;
        Traits[TEXT("before_tread")]=Matched();
    }
    const bool View=Name.Contains(TEXT("Track"));
    if(View)
    {
        const FVector Side=FVector::UpVector.Cross(Drive);
        if(Pit && T<1.34)Scope(A+FVector(45,21,316.),At,61.f);
        else if(Pit)Scope(At+Drive*93.+FVector(0,0,36.),At+FVector(0,0,8.),83.f);
        else Scope(At-Drive*277.+Side*116.+FVector(0,0,108.),At+Drive*116.,71.f);
        if(I==0 || (!Pit && I<4))Plate(MarkSeconds+(Pit?.53:1.36),FString::Printf(TEXT("Step%d"),Index));
    }
    if(Pit && Name.Contains(TEXT("Pits")))
    {
        const auto Shot=FString::Printf(TEXT("Opening%02d"),I);
        if(T>.5)Plate(0,Shot+TEXT("Above"));
        if(T>1.28)Plate(0,Shot+TEXT("Inside"));
        if(Along>Travel-68.)Plate(0,Shot+TEXT("Outside"));
    }
    if(Pit && T<1.42)
    {
        if(Feet.Z<65. && Move->IsMovingOnGround() && !HaltTime)
        {
            Trait(TEXT("inside"));HaltTime=T;
        }
        return;
    }
    if(T>(Pit?1.43:.38))P->AddMovementInput(Drive,1.);
    const bool Done=Along>Travel-(Pit?19.:17.);
    const bool Off=(!Pit && Feet.Z<Height-99.) || T>Travel/139.+2.46;
    if(Done || Off)
    {
        if(!Done || Off || (Pit && (!HaltTime || Feet.Z>62.)))
        {
            Trait(TEXT("failed"));Trait(*FString::Printf(TEXT("failed_%s%02d"),Pit?TEXT("pit"):TEXT("span"),I));
            UE_LOG(LogTemp,Display,TEXT("BIAN roof interruption %s %d %.2f / %.2f at %s"),Pit?TEXT("pit"):TEXT("walk"),I,Along,Travel,*Feet.ToString());
        }
        else if(Returning)Trait(Rope?TEXT("return_ropes"):TEXT("return_bridges"));
        else Trait(Pit?TEXT("exits"):Rope?TEXT("ropes"):TEXT("bridges"));
        if(bListen)
        {
            if(Traits[TEXT("on_span")]>0.)Trait(Rope?TEXT("heard_cords"):TEXT("heard_planks"));
            else
            {
                Trait(TEXT("missing_tread"));
                UE_LOG(LogTemp,Display,TEXT("BIAN silent crossing %d %s"),I,Rope?TEXT("cord"):TEXT("board"));
            }
            Traits.Remove(TEXT("before_crossing"));
            Traits.Remove(TEXT("before_tread"));
            Traits.Remove(TEXT("on_span"));
        }
        ++Index;MarkSeconds=0.f;
    }
}
