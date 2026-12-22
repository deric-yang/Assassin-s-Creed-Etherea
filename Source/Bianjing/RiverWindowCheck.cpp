#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"

// Observe the camera manager after the spring arm and shot selection have
// both run. The shaft guide's requested position is not a sight-line test.
// Tools/loft_lens.py checks these segments against the visible shop GLBs.
void ARiverProbe::MeasureWindow(float Dt,int32 Plot,int32 Side,bool Start)
{
    auto* PC=Cast<APlayerController>(P->GetController());
    auto* Lens=PC?PC->PlayerCameraManager.Get():nullptr;
    if(!Lens){Trait(TEXT("no_lens"));return;}
    const FVector Here=P->GetActorLocation();
    const FVector Head=P->GetMesh()->GetSocketLocation(TEXT("Head"))+FVector(0.,0.,8.);
    const FVector Heart=FMath::Lerp(Here,Head,.56);
    const FVector Eye=Lens->GetCameraLocation();
    const FRotator Look=Lens->GetCameraRotation();
    const FRotationMatrix Axes(Look);
    const double Fov=Lens->GetFOVAngle();
    const double Tan=FMath::Tan(FMath::DegreesToRadians(Fov*.5));
    auto Screen=[&](const FVector& Point)
    {
        const FVector V=Axes.InverseTransformVector(Point-Eye);
        const double Unit=FMath::Max(.01,V.X*Tan);
        return FMath::Max(FMath::Abs(V.Y),FMath::Abs(V.Z)*16./9.)/Unit;
    };
    const double Ndc=Screen(Heart);
    const bool Framed=P->Skylight.Following();
    Trait(TEXT("camera_samples"));
    if(Framed)Trait(TEXT("following_frames"));
    if(!Start && Dt>.001f)
    {
        Peak(TEXT("eye_speed"),FVector::Distance(PrevEye,Eye)*.01/Dt);
        Peak(TEXT("eye_step_cm"),FVector::Distance(PrevEye,Eye));
        Peak(TEXT("eye_pitch_rate"),FMath::Abs(FRotator::NormalizeAxis(Look.Pitch-PrevTilt))/Dt);
    }
    PrevEye=Eye;
    PrevTilt=Look.Pitch;
    Peak(TEXT("heart_ndc"),Ndc);
    if(Ndc>1.)Trait(TEXT("offscreen"));
    if((Eye-Heart).Size()<56.)Trait(TEXT("in_coat"));
    if(WindowCSV.IsEmpty())
        WindowCSV=TEXT("plot,side,frame,seconds,following,fov,pitch,yaw,eye_x,eye_y,eye_z,head_x,head_y,head_z,heart_x,heart_y,heart_z,pelvis_x,pelvis_y,pelvis_z,screen\n");
    WindowCSV+=FString::Printf(TEXT("%d,%d,%d,%.5f,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.6f\n"),
        Plot,Side,Frame,Seconds,int32(Framed),Fov,Look.Pitch,Look.Yaw,
        Eye.X,Eye.Y,Eye.Z,Head.X,Head.Y,Head.Z,Heart.X,Heart.Y,Heart.Z,Here.X,Here.Y,Here.Z,Ndc);
}

void ARiverProbe::WindowCheck(float Dt)
{
    static const auto Book=River::Read(TEXT("Lofts"));
    if(!Book){Finish(false,TEXT("Missing loft catalogue"));return;}
    const auto& Holes=Book->GetArrayField(TEXT("pits"));
    if(Holes.IsEmpty() || Holes.Num()!=P->Skylight.Shops.Num())
    {
        Finish(false,TEXT("Loft instances do not match roof openings"));return;
    }
    const bool Wide=Name.Contains(TEXT("Sweep"));
    const bool Over=Name.Contains(TEXT("Clear"));
    const bool Dash=Over || Name.Contains(TEXT("Dash"));
    const bool Leap=Over || Name.Contains(TEXT("Leap"));
    const bool Study=Name.Contains(TEXT("Study"));
    const bool Control=Name.Contains(TEXT("Control"));
    const int32 Count=Over?2:(Wide?4:1);
    const int32 Total=Holes.Num()*Count;
    if(Index>=Total)
    {
        const bool OK=Traits.FindRef(Over?TEXT("cleared_tiles"):TEXT("landed_inside"))==Total && !Traits.FindRef(TEXT("lost_drop")) &&
            !Traits.FindRef(TEXT("no_lens")) && !Traits.FindRef(TEXT("stalled_lens")) && P->Resets==StartResets &&
            (!Leap || Traits.FindRef(TEXT("jumped"))==Total);
        Finish(OK && (Control || (Traits.FindRef(TEXT("guided_drops"))==(Over?0:Total) && !Traits.FindRef(TEXT("offscreen")) &&
            !Traits.FindRef(TEXT("in_coat")))),Over?TEXT("Leap across the opening without a dive"):TEXT("Walk-in, fall and return to the chase camera"));
        return;
    }
    auto* Move=P->GetCharacterMovement();
    auto* Controller=P->GetController();
    const int32 I=Index/Count;
    const int32 Side=Count>1?Index%Count:I%4;
    const auto& Data=Holes[I]->AsArray();
    const int32 Plot=int32(Data[0]->AsNumber());
    const FVector Pin(Data[1]->AsNumber()*100.,Data[2]->AsNumber()*100.,Data[3]->AsNumber()*100.);
    const auto* House=P->Skylight.Shops.FindByPredicate([&](const FTransform& M)
    {
        return FVector::Dist2D(M.TransformPosition(FVector(-206.5,1.,0.)),Pin)<144.;
    });
    if(!House){Finish(false,TEXT("No visual shell on plot"));return;}
    const FVector Middle=House->TransformPosition({-206.5,1.,0.});
    const FVector Forward=House->GetUnitAxis(EAxis::X);
    const FVector Lateral=House->GetUnitAxis(EAxis::Y);
    const FVector Approaches[]={-Lateral,Lateral,Forward,-Forward};
    const FVector Drive=Approaches[Side];
    const FVector Sideways=FVector::UpVector.Cross(Drive);
    const FVector Target=Middle+Sideways*(Name.Contains(TEXT("Skew"))?(Index%2?58.:-58.):0.);
    const bool Pan=Name.Contains(TEXT("Pan"));
    const double Yaw=Drive.Rotation().Yaw+(Pan?(Side%2?44.:-55.):0.);
    const double Pitch=Pan?(Side%2?-55.:9.):(Side==0?-34.:-12.);
    if(!MarkSeconds)
    {
        FHitResult Hit;
        // On the dye shop the eave overlaps the adjacent taller shop.
        // Start only where a standing capsule can actually be placed.
        const FCollisionQueryParams Test(SCENE_QUERY_STAT(SkylightStart),false,P);
        bool bFound=false;
        for(double Approach=Side==2?209.:246.;Approach>=141.;Approach-=5.)
        {
            const FVector From=Target-Drive*Approach;
            if(!GetWorld()->LineTraceSingleByChannel(Hit,From+FVector(0.,0.,804.),From+FVector(0.,0.,292.),ECC_Pawn,Test))continue;
            const FVector Body=Hit.ImpactPoint+FVector(0.,0.,97.);
            if(GetWorld()->OverlapBlockingTestByChannel(Body,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34.f,84.f),Test))continue;
            if(Approach<(Side==2?209.:246.))Trait(TEXT("short_strip"));
            bFound=true;break;
        }
        if(!bFound)
        {
            Finish(false,TEXT("No solid tile to enter from"));return;
        }
        P->Skylight.Leave();
        P->Skylight.bCompare=Control;
        Stand(Hit.ImpactPoint,Drive.Rotation().Yaw);
        Controller->SetControlRotation(FRotator(Pitch,Yaw,0.));
        if(Dash)P->StrideOn();else P->StrideOff();
        MarkSeconds=Seconds;HaltTime=0.f;RouteStep=0;RouteAction=0;
        return;
    }
    const double Time=Seconds-MarkSeconds;
    if(Time<.4)return;
    const FVector Here=P->GetActorLocation();
    MeasureWindow(Dt,Plot,Side,RouteAction++==0);
    if(P->Skylight.Following() && RouteStep==0)
    {
        Trait(TEXT("guided_drops"));RouteStep=1;
    }
    const FVector Error=(Target-Here)*FVector(1.,1.,0.);
    if(!HaltTime)
    {
        const double Launch=Over?.632:.535;
        if(Leap && Time>=Launch && Time-Dt<Launch)
        {
            const auto Before=P->Springs;
            P->Spring();
            if(P->Springs>Before)Trait(TEXT("jumped"));
        }
        if(Leap && Time>=Launch+.092 && Time-Dt<Launch+.092)P->Unpress();
        if(Name.Contains(TEXT("Turn")))
        {
            const double Look=FMath::SmoothStep(.63,1.76,Time);
            Controller->SetControlRotation(FRotator(Pitch+15.*Look,Yaw-97.*Look,0.));
        }
        const FVector Destination=Over?Error+Drive*224.:Error;
        if(Destination.Size2D()>3.)P->AddMovementInput((Destination-Move->Velocity*.092).GetSafeNormal2D(),
            FMath::Clamp(Destination.Size2D()/(Dash?123.:96.),.196,1.));
        if(Over && Move->IsMovingOnGround() && Here.Z>422. && (Error|Drive)<-158.)
        {
            Trait(TEXT("cleared_tiles"));
            HaltTime=Seconds;P->StrideOff();
        }
        if(!Over && Move->IsMovingOnGround() && Here.Z<160.)
        {
            Trait(TEXT("landed_inside"));
            HaltTime=Seconds;P->StrideOff();
        }
        if(Study && Here.Z<475. && Move->IsFalling())
        {
            const int32 Height=FMath::Clamp(FMath::FloorToInt((475.-Here.Z)/77.),0,4);
            const FString Stamp=FString::Printf(TEXT("Well%02d_%d"),Index,Height);
            if(!Traits.Contains(Stamp)){Plate(Seconds-.35f*Dt,Stamp);Trait(*Stamp);}
        }
    }
    else if(Seconds-HaltTime>.87)
    {
        if(P->Skylight.Following())Trait(TEXT("stalled_lens"));
        ++Index;MarkSeconds=0.f;
        return;
    }
    if(Time>4.5)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN lost aperture plot=%d side=%d %s"),Plot,Side,*Here.ToString());
        Trait(TEXT("lost_drop"));++Index;MarkSeconds=0.f;
    }
}
