#include "RiverProbe.h"

#if WITH_EDITOR
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "Misc/FileHelper.h"

// Independent approaches to the two embankments and both branches of the
// mill race. Advance the actual movement routines against the dressed level.
// Boats are frozen at the same instant here. The eddy* tests record real
// time, moving hulls, skeletal motion and interaction input separately.
void ARiverProbe::ForeshoreChecks(float Dt)
{
    if(!GUsingNullRHI){Finish(false,TEXT("Use NullRHI for bank survey"));return;}
    auto* M=P->GetCharacterMovement();
    auto* T=P->Traverse.Get();
    const FVector Up=FVector::UpVector;
    const double Tide=URiverTraverse::Surface;
    const FCollisionShape Capsule=FCollisionShape::MakeCapsule(33.f,90.f);
    const FCollisionQueryParams Mask(SCENE_QUERY_STAT(RiverForeshore),false,P);
    auto Space=[&](FVector A){return !GetWorld()->OverlapBlockingTestByChannel(A,FQuat::Identity,ECC_Pawn,Capsule,Mask);};
    auto Ray=[&](FHitResult& H,FVector A,FVector B)
    {
        return GetWorld()->LineTraceSingleByChannel(H,A,B,ECC_Pawn,Mask);
    };
    double Interval=137.,Phase=.31;
    int32 Choice=0,Only=-1;
    FParse::Value(FCommandLine::Get(),TEXT("BankStep="),Interval);
    FParse::Value(FCommandLine::Get(),TEXT("BankPhase="),Phase);
    FParse::Value(FCommandLine::Get(),TEXT("BankAction="),Choice);
    FParse::Value(FCommandLine::Get(),TEXT("BankID="),Only);
    Interval=FMath::Clamp(Interval,20.,777.);
    Phase=FMath::Clamp(Phase,.001,.999);
    Dt=FMath::Clamp(Dt,1.f/120.f,1.f/24.f);
    P->bClear=true;P->bTitle=false;P->StrideOff();P->StrollOff();
    int32 Id=0,Starts=0,Landed=0,Grips=0,Holds=0,Covered=0,Open=0,Hulls=0,Miss=0,Slips=0,Bad=0;
    const int32 Resets=P->Resets;
    FString Record=TEXT("id,bank,action,x,y,yaw,result,entry,bank_at,grip_at,head,face,goal,can_land,boat,under,advance,steps,last_x,last_y,last_z,warn,drift,wet\n");
    auto Sample=[&](const TCHAR* Bank,FVector Start,FVector Direction)
    {
        ++Id;
        if(Only!=-1 && Id!=Only)return;
        Start.Z=Tide-2.;
        const FRotator Look=Direction.Rotation();
        FHitResult H;
        const bool OnWater=T->InWater(Start) && Space(Start);
        double When=-1.,FirstBank=-1.,FirstGrip=-1.,Head=5000.,Wall=5000.,Level=-9999.;
        bool Flat=false,Diverted=false,Under=false,Warn=false;
        double Rise=0.,Drift=0.;
        int32 Step=0;
        const int32 Before=T->Entries,Losses=T->Slips,Sails=T->BoatDeflections,Over=T->WallTops+T->Exits;
        auto Mark=[&](const TCHAR* Code)
        {
            const auto End=OnWater?P->GetActorLocation():Start;
            Record+=FString::Printf(TEXT("%d,%s,%d,%.2f,%.2f,%.0f,%s,%.3f,%.3f,%.3f,%.2f,%.2f,%.2f,%d,%d,%d,%.2f,%d,%.2f,%.2f,%.2f,%d,%.2f,%d\n"),
                Id,Bank,Choice,Start.X,Start.Y,Look.Yaw,Code,When,FirstBank,FirstGrip,Head,Wall,Level,
                int32(Flat),int32(Diverted),int32(Under),Rise,Step,End.X,End.Y,End.Z,int32(Warn),Drift,T->Entries-Before);
        };
        if(!OnWater){Mark(TEXT("buried"));return;}
        ++Starts;
        P->StopJumping();
        M->StopMovementImmediately();M->ClearAccumulatedForces();M->SetMovementMode(MOVE_Falling);
        P->SetActorLocationAndRotation(Start,Look,false,nullptr,ETeleportType::TeleportPhysics);
        P->GetController()->SetControlRotation(Look);
        T->Reset();T->Stick=FVector2D(1.,0.);
        T->Advance(Dt);
        if(P->Mode!=ERunnerMove::Swim){++Bad;Mark(TEXT("dry"));return;}
        When=0.;
        bool Asked=false;
        FVector Last=Start;
        double Fixed=0.;
        auto Inspect=[&](FVector At)
        {
            if(Ray(H,At,At+Up*660.))Head=H.Distance-90.;
            const FVector Shoulder=At+Up*24.;
            if(!Ray(H,Shoulder,Shoulder+Direction*172.) || H.bStartPenetrating || FMath::Abs(H.ImpactNormal.Z)>.4)return;
            Wall=H.Distance;
            const FVector Lip=H.ImpactPoint;
            for(double Across:{43.,65.,97.})
            {
                const FVector A=Lip+Direction*Across;
                if(!Ray(H,A+Up*542.,A-Up*24.) || H.bStartPenetrating || H.ImpactNormal.Z<.7)continue;
                Level=H.ImpactPoint.Z;
                const FVector End=H.ImpactPoint+Up*93.;
                const FVector High(At.X,At.Y,End.Z+18.);
                if(Space(End) && !GetWorld()->SweepTestByChannel(At,High,FQuat::Identity,ECC_Pawn,Capsule,Mask)
                    && !GetWorld()->SweepTestByChannel(High,End+Up*18.,FQuat::Identity,ECC_Pawn,Capsule,Mask))
                {Flat=true;break;}
            }
        };
        bool Measured=false;
        const int32 Limit=FMath::CeilToInt(40./Dt);
        for(;Step<Limit;++Step)
        {
            T->Advance(Dt);
            const FVector At=P->GetActorLocation();
            const double Time=Dt*(Step+1);
            Rise=FMath::Max(Rise,At.Z-Start.Z);
            Drift=FMath::Max(Drift,FMath::Abs(FVector::DotProduct(At-Start,FVector::CrossProduct(Up,Direction))));
            Under|=T->bUnder;
            if(FVector::DistSquared(Last,At)>.49){Last=At;Fixed=0.;}
            else Fixed+=Dt;
            if(Only==Id && (Step%5==0 || T->Slips!=Losses))
                UE_LOG(LogTemp,Display,TEXT("BIAN bank %d %.2f %.2f %.2f %.2f mode %d reach %d %d stop %d gap %.1f"),
                    Id,Time,At.X,At.Y,At.Z,int32(P->Mode),int32(T->bGrip),int32(T->bBank),int32(T->FinishingStroke()),T->Facade);
            if(Only==Id && Step%10==9 && Step<44 && P->Mode==ERunnerMove::Swim)
            {
                for(double Height:{30.,60.,72.,81.,88.,97.,125.,160.,199.})
                {
                    const FVector A=At+Up*Height;
                    FHitResult R;
                    if(Ray(R,A,A+Direction*148.))
                        UE_LOG(LogTemp,Display,TEXT("BIAN riser %.3f ht %.0f range %.1f normal %s owner %s"),
                            Time,Height,R.Distance,*R.ImpactNormal.ToCompactString(),*GetNameSafe(R.GetActor()));
                }
                UE_LOG(LogTemp,Display,TEXT("BIAN lip %.3f %s"),Time,*T->LandingLip().ToCompactString());
            }
            if(P->Mode==ERunnerMove::Free || T->Slips>Losses)break;
            if(P->Mode==ERunnerMove::Swim)
            {
                if(T->bBank && FirstBank<0.)FirstBank=Time;
                if(T->bGrip && FirstGrip<0.)FirstGrip=Time;
                if(!Measured && (T->bGrip || Fixed>.27 || (T->bBank && FVector::Dist2D(At,T->LandingLip())<74.)))
                {Measured=true;Inspect(At);}
                if(Time>.56 && !T->FinishingStroke() && T->SwimSpeed>99.)
                {
                    const auto A=At+Up*21.;
                    if(Ray(H,A,A+Direction*105.) && FMath::Abs(H.ImpactNormal.Z)<.33)Warn=true;
                }
                if(!Asked && (T->bGrip || (T->bBank && Choice==2) || (Choice==1 && Fixed>.29 && T->bBank)))
                {
                    if(Choice==1 || (Choice==0 && !T->bBank))T->Use();
                    else if(Choice==2)T->Spring();
                    Asked=P->Mode!=ERunnerMove::Swim;
                    if(P->Mode==ERunnerMove::Wall)++Grips;
                }
            }
            if(Fixed>1.07)break;
        }
        Diverted=T->BoatDeflections>Sails;
        if(!Measured && P->Mode==ERunnerMove::Swim)Inspect(P->GetActorLocation());
        const auto End=P->GetActorLocation();
        if(T->Slips>Losses || P->Resets!=Resets){++Slips;Mark(TEXT("slip"));}
        else if(T->WallTops+T->Exits>Over)
        {
            if(!Space(End) || !Ray(H,End,End-Up*99.) || H.ImpactNormal.Z<.65)
            {++Bad;Mark(TEXT("foot"));}
            else{++Landed;Mark(TEXT("over"));}
        }
        else if(P->Mode==ERunnerMove::Wall){++Holds;Mark(TEXT("hold"));}
        else if(P->Mode==ERunnerMove::Crest || P->Mode==ERunnerMove::Free){++Bad;Mark(TEXT("aborted"));}
        else if(Diverted && Wall>71.){++Hulls;Mark(TEXT("hull"));}
        else if(Flat || (Wall<64. && FirstGrip<0. && Head>100.)){++Miss;Mark(TEXT("miss"));}
        else if(Head<172.){++Covered;Mark(TEXT("roof"));}
        else{++Open;Mark(TEXT("open"));}
        if(P->Mode!=ERunnerMove::Free)P->EndMove();
    };
    for(int32 Side:{-1,1})
    {
        for(double Y=-24760.+Phase*Interval;Y<24760.;Y+=Interval)
            Sample(Side<0?TEXT("west"):TEXT("east"),FVector(Side*653.,Y,0.),FVector(Side,0,0));
        for(double X=-5800.+Phase*Interval;X<-1290.;X+=Interval)
            Sample(Side<0?TEXT("leatN"):TEXT("leatS"),FVector(X,4100.,0.),FVector(0,Side,0));
        for(double Y=1488.+Phase*Interval;Y<3865.;Y+=Interval)
            Sample(Side<0?TEXT("millW"):TEXT("millE"),FVector(-5536.,Y,0.),FVector(Side,0,0));
    }
    for(double X=-5800.+Phase*Interval;X<-5261.;X+=Interval)
        Sample(TEXT("lock"),FVector(X,1835.,0.),FVector(0,-1,0));
    T->Reset();
    const FString Summary=FString::Printf(TEXT("Starts %d ashore %d grab %d hold %d roof %d open %d hull %d miss %d slip %d bad %d"),
        Starts,Landed,Grips,Holds,Covered,Open,Hulls,Miss,Slips,Bad);
    const bool Saved=FFileHelper::SaveStringToFile(Record,*(RootFolder/TEXT("Foreshore.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    Finish(Saved && Starts>0 && !Miss && !Slips && !Bad,Summary);
}
#endif
