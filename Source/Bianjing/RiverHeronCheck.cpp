#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverRobe.h"
#include "RiverVeil.h"
#include "RiverSound.h"
#include "RiverSteel.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"

void ARiverProbe::HeronShow(float Dt)
{
    ++Frame;
    Seconds+=Dt;
    if(!P->bHeron || !P->Robe || !P->Robe->GetMaterial(0) ||
       !P->GetMesh()->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("JianR")))
    {
        Finish(false,TEXT("Missing new coat, face or grip"));return;
    }
    if(P->Resets!=StartResets){Finish(false,TEXT("Unexpected return to quay"));return;}
    auto& R=*P->Robe;
    // Exercise each physical pattern in existing input-only traversals.
    // A probe may borrow a garment, but never writes a save or a reward.
    if(Frame==1)
    {
        FString Id;
        if(FParse::Value(FCommandLine::Get(),TEXT("RiverDress="),Id))
        {
            auto* Hall=P->Eaves.Get();
            if(!Hall || !Hall->Journal.bReady){Finish(false,TEXT("Wardrobe unavailable"));return;}
            auto& Journal=Hall->Journal;
            const auto* Piece=Journal.Find(Id);
            if(!Piece || Piece->Kind!=0){Finish(false,TEXT("Unknown coat"));return;}
            Journal.Satchel.Add(Id);
            if(!Journal.Wear(*Hall,Id,false) || !Journal.Equipped(*Piece) || R.Swatch<=0)
            {Finish(false,TEXT("Pattern not fitted"));return;}
            Peak(TEXT("pattern"),R.Swatch);
        }
    }
    if(R.Steps)
    {
        if(Traits.FindRef(TEXT("pattern"))>0.)
        {
            if(R.MaxStrain>.116 || R.Swatch!=Traits.FindRef(TEXT("pattern")) || !P->bNightPost)
            {Finish(false,TEXT("Stretch limit or wrong pattern"));return;}
            if(P->Mode==ERunnerMove::Wall)Trait(TEXT("wall_samples"));
            if(P->Mode==ERunnerMove::Swim)Trait(TEXT("swim_samples"));
            if(P->Mode==ERunnerMove::Crest)Trait(TEXT("crest_samples"));
        }
        Peak(TEXT("coat_motion"),R.WindMotion);
        Peak(TEXT("coat_lee"),R.Trail);
        Peak(TEXT("coat_damp"),R.Wetness);
        for(const FVector& V:R.Surface())if(V.ContainsNaN() || V.SizeSquared()>FMath::Square(145.))
        {Finish(false,TEXT("Unbounded cloth vertex"));return;}
    }
#if !UE_BUILD_SHIPPING
    if(Name.StartsWith(TEXT("heronDawn"))){DawnWalk(Dt);return;}
#endif
    if(Name.Contains(TEXT("Loft"))){LoftShow(Dt);return;}
    if(Name.Contains(TEXT("Eaves"))){EavesShow(Dt);return;}
    if(Name.Contains(TEXT("Bank"))){RiverbankShow(Dt);return;}
    if(Name.Contains(TEXT("Spire"))){SpireShow(Dt);return;}
    if(Name.Contains(TEXT("Coach"))){CoachShow(Dt);return;}
    if(Name.Contains(TEXT("Ward"))){WardShow(Dt);return;}
    if(Name.Contains(TEXT("Shatter"))){ShatterShow(Dt);return;}
    if(Name.Contains(TEXT("Blade"))){BladeShow(Dt);return;}
    const double T=Seconds;
    if(Name.Contains(TEXT("Cowl")))
    {
        URiverVeil* Cover=P->Veil;
        if(!Cover || !P->Sound || Cover->GetNumSections()!=1)
        {Finish(false,TEXT("Head or wrist missing"));return;}
        const bool Leave=Name.Contains(TEXT("Depart")),Brake=Name.Contains(TEXT("Brake"));
        const bool Running=Leave || Brake || Name.Contains(TEXT("Dash"));
        const bool Rapid=Name.Contains(TEXT("Ripple")),Draw=Name.Contains(TEXT("Exchange")),Jumping=Name.Contains(TEXT("Soar"));
        const bool Midair=Jumping && Name.Contains(TEXT("Flick"));
        const int32 Count=Rapid?6:2;
        if(Frame==1)Stand({-3711.,Running?-10062.:-9975.,.05},90.f);
        if(Running)
        {
            // Start or end a sprint in mid-gesture. No teleport or pose
            // override after the initial mark on the approach to the court.
            if(T>(Leave?2.08:.64) && T<(Brake?2.43:4.41))
            {
                if(T<1.38)P->StrollOn();
                else P->StrollOff();
                if(T>1.414 && T<2.97)P->StrideOn();
                else P->StrideOff();
                P->AddMovementInput(FVector::RightVector,1.f,true);
            }
            Peak(TEXT("wrist_speed"),P->GetVelocity().Size2D());
        }
        if(!BodyCSV.IsEmpty())
        {
            if(WristCSV.IsEmpty())WristCSV=TEXT("frame,travel,relax,close,x,y,z,tipX,tipY,tipZ,sounds,heelX,heelY,heelZ\n");
            auto* Body=P->GetMesh();
            const auto Root=Cover->Hilt(),Tip=Cover->Point(),Heel=Cover->BladeHeel();
            WristCSV+=FString::Printf(TEXT("%d,%.6f,%.6f,%.6f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%d,%.5f,%.5f,%.5f\n"),
                Frame,Cover->Travel,Body->GetMorphTarget("RelaxL"),Body->GetMorphTarget("CloseL"),
                Root.X,Root.Y,Root.Z,Tip.X,Tip.Y,Tip.Z,Cover->Sounds,Heel.X,Heel.Y,Heel.Z);
        }
        const double LengthError=FMath::Abs(FVector::Distance(Cover->Point(),Cover->BladeHeel())-22.13);
        const auto Exit=FMath::Lerp(Cover->Point(),Cover->BladeHeel(),Cover->Travel);
        const double RailError=FVector::Distance(Exit,Cover->Hilt());
        Peak(TEXT("rigid_edge_error_cm"),LengthError);
        Peak(TEXT("wrist_rail_error_cm"),RailError);
        if(LengthError>.001 || RailError>.001){Finish(false,TEXT("Blade left its guide"));return;}
        if(Cover->Travel>.008 && R.GetNumSections())
        {
            const auto* Coat=R.GetProcMeshSection(0);
            const FVector A=Cover->Hilt()-R.GetComponentLocation(),B=Cover->Point()-R.GetComponentLocation();
            const auto V=R.Surface();
            double NearSq=1.e6;
            for(const FVector& U:V)NearSq=FMath::Min(NearSq,double(FMath::PointDistToSegmentSquared(U,A,B)));
            const double Prev=Traits.Contains(TEXT("edge_cloth_cm"))?Traits[TEXT("edge_cloth_cm")]:1.e5;
            Traits.Add(TEXT("edge_cloth_cm"),FMath::Min(Prev,FMath::Sqrt(NearSq)));
            if(NearSq<64.)
            {
                const auto& Ix=Coat->ProcIndexBuffer;
                FVector Hit,Normal;
                for(int I=0;I+2<Ix.Num();I+=3)
                {
                    if(FMath::SegmentTriangleIntersection(A,B,V[Ix[I]],V[Ix[I+1]],V[Ix[I+2]],Hit,Normal))
                    {Trait(TEXT("edge_cuts_coat"));break;}
                }
            }
        }
        if(Midair)
        {
            // Two complete jumps. Trigger the spring by keyboard on the way
            // up and fold it by controller during the second jump.
            const auto* Move=P->GetCharacterMovement();
            auto* PC=CastChecked<APlayerController>(P->GetController());
            auto Tap=[&](FKey Key,bool Down,double When)
            {
                if(T<When || T-Dt>=When)return;
                auto* GC=GetWorld()->GetGameViewport();
                PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                    Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
                Trait(TEXT("air_inputs"));
                if(Down && (Key==EKeys::E || Key==EKeys::Gamepad_FaceButton_Left) && Move->IsFalling())
                    Trait(TEXT("air_requests"));
            };
            Tap(EKeys::SpaceBar,true,1.508);
            Tap(EKeys::E,true,1.643);
            Tap(EKeys::SpaceBar,false,1.712);
            Tap(EKeys::E,false,1.734);
            Tap(EKeys::Gamepad_FaceButton_Bottom,true,3.586);
            Tap(EKeys::Gamepad_FaceButton_Left,true,3.721);
            Tap(EKeys::Gamepad_FaceButton_Bottom,false,3.79);
            Tap(EKeys::Gamepad_FaceButton_Left,false,3.812);
            const double Detents=Traits.FindRef(TEXT("air_clicks"));
            if(Cover->Sounds!=Detents)
            {
                if(!Move->IsFalling() || Cover->Sounds!=Detents+1.)
                {Finish(false,TEXT("A detent sounded outside its jump"));return;}
                Trait(TEXT("air_clicks"));
            }
        }
        else if(Rapid)
        {
            // A second tap at each mark must not interrupt the spring.
            constexpr double Marks[]={1.65,2.06,2.406,2.761,3.137,3.73};
            if(Cover->Changes<Count && T>=Marks[Cover->Changes])
            {
                const int32 Before=Cover->Changes;
                P->Use();P->Use();
                if(Cover->Changes!=Before+1){Finish(false,TEXT("Lost or doubled detent"));return;}
            }
        }
        else
        {
            if(T>=1.65 && !Cover->Changes)P->Use();
            if(T>=3.73 && Cover->Changes==1)P->Use();
        }
        if(T>=2.034 && T-Dt<2.034)
        {
            if(Draw)P->ReturnBlade();
            if(Jumping && !Midair)P->Spring();
        }
        if(Jumping)
        {
            if(!Midair && T>=2.228 && T-Dt<2.228)P->Unpress();
            if(P->GetCharacterMovement()->IsFalling() && Cover->Travel>.99)Trait(TEXT("wrist_in_air"),Dt);
        }
        if(Draw && P->Steel.IsValid() && P->Steel->IsDrawn() && Cover->Travel>.99)Trait(TEXT("wrist_and_sword"),Dt);
        if(T>(Rapid?3.448:2.06) && T<(Rapid?3.663:3.34))
        {
            const double Length=FVector::Dist(Cover->Point(),Cover->Hilt());
            const double Gap=FVector::Distance(Cover->Hilt(),P->GetMesh()->GetSocketLocation("hand_l"));
            Peak(TEXT("wrist_edge_cm"),Length);Peak(TEXT("wrist_gap_cm"),Gap);
            if(Length<21.93 || Length>22.36 || Gap>7.){Finish(false,TEXT("Blade grip moved"));return;}
        }
        const FVector Mask=Cover->Nose();
        if(Midair && !Name.Contains(TEXT("WristStudy")))
        {
            // The review camera tracks the runner along the road, never the
            // height of the wrist. Both jump arcs should fit in this shot.
            auto Aim=P->GetActorLocation();
            // The opening under SutraGate is 474 cm across at this height.
            Aim.Y+=Running?18.5:0.;
            Aim.Z=140.;
            Scope(Aim+FVector(204.,242.,24.),Aim,87.f);
            Plate(1.964f,TEXT("AirOut"));Plate(2.394f,TEXT("AirLand"));
            Plate(3.897f,TEXT("AirReturn"));Plate(4.11f,TEXT("AirIn"));
        }
        else if(T<1.53 || T>4.6)
        {
            const FVector Eye=Mask+FVector(5.4,76.,3.);
            Scope(Eye,Mask,41.f);
        }
        else if(T<2.92 || T>3.52)
        {
            if(Name.Contains(TEXT("WristStudy")))
            {
                // Follow the wrist, not the quick travel of the spring tip.
                const FVector Elbow=P->GetMesh()->GetSocketLocation("lowerarm_l");
                const FVector Along=(P->GetMesh()->GetSocketLocation("hand_l")-Elbow).GetSafeNormal();
                const FVector FocusOn=Cover->Hilt()+Along*1.3;
                const double Pan=FMath::SmoothStep(1.54,2.76,T);
                // The first part shows the silhouette and the clearance at
                // the thumb. Pan towards the chased underside only on hold.
                const double Roll=FMath::SmoothStep(2.12,2.72,T);
                const FVector From=T<2.92?FVector(75.+3.*Pan,16.-34.*Pan,39.-41.*Roll):FVector(76.,21.,35.);
                Scope(FocusOn+From,FocusOn,40.f);
            }
            else
            {
                const auto Aim=Cover->Hilt()*.68+Cover->Point()*.32;
                Scope(Aim+FVector(53.,68.,13.),Aim,44.f);
            }
        }
        else
        {
            const auto Here=P->GetActorLocation();
            Scope(Here+FVector(142.,345.,27.),Here+FVector(0.,0.,-4.),55.f);
        }
        if(Name.Contains(TEXT("WristStudy")))
        {
            Plate(1.597f,TEXT("Tucked"));Plate(1.84f,TEXT("First"));Plate(1.894f,TEXT("Spring"));Plate(1.997f,TEXT("Held"));
            Plate(2.85f,TEXT("Relax"));Plate(3.676f,TEXT("Rest"));Plate(3.997f,TEXT("Retract"));Plate(4.134f,TEXT("Sheathed"));
        }
        if(T>4.6)Cover->Paint(T<5.38?1:2);
        Plate(1.17f,TEXT("Traveller"));Plate(1.472f,TEXT("Near"));Plate(2.18f,TEXT("Snap"));Plate(2.654f,TEXT("LeftHand"));
        Plate(3.32f,TEXT("Open"));Plate(4.253f,TEXT("Closed"));Plate(5.12f,TEXT("Plum"));Plate(5.87f,TEXT("Kohl"));
        if(T>6.12)
        {
            if(!WristCSV.IsEmpty() && !FFileHelper::SaveStringToFile(WristCSV,*(RootFolder/TEXT("Wrist.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            {Finish(false,TEXT("Missing bracer samples"));return;}
            if(Midair && (Traits.FindRef(TEXT("air_requests"))!=2. || Traits.FindRef(TEXT("air_clicks"))!=2. ||
                Traits.FindRef(TEXT("air_inputs"))!=8.))
            {Finish(false,TEXT("Both jumps must operate the bracer in the air"));return;}
            if((Draw && Traits.FindRef(TEXT("wrist_and_sword"))<.2) || (Jumping && Traits.FindRef(TEXT("wrist_in_air"))<.3))
            {Finish(false,TEXT("No overlap between the blade and the second action"));return;}
            if(Running && Traits.FindRef(TEXT("wrist_speed"))<418.)
            {Finish(false,TEXT("No sprint with the bracer"));return;}
            if(Traits.FindRef(TEXT("edge_cuts_coat"))>0. || Traits.FindRef(TEXT("edge_cloth_cm"))<1.5)
            {Finish(false,TEXT("Extended edge swept the sash"));return;}
            Peak(TEXT("veil_steps"),Cover->Steps);Peak(TEXT("veil_flutter_cm"),Cover->Flutter);
            Peak(TEXT("blade_switches"),Cover->Changes);
            Finish(Cover->Steps>450 && Cover->Flutter>.13 && Cover->Flutter<3.51 &&
                Cover->Changes==Count && !Cover->bOut && Cover->Travel==0. && Cover->Sounds==Count &&
                P->Sound->Samples.Contains("SpringBlade3") && P->Sound->Samples.Contains("FoldBlade4"),
                TEXT("Cowl, wrist detents and pigments"));
        }
        return;
    }
    // A clear sight line through a stepped court for comparing hems and faces.
    const bool Court=Name.Contains(TEXT("Court"));
    if(Frame==1 && Court)Stand({-3711.,-10062.,.05},90.f);
    if(Court && T>.5 && T<5.7 && FMath::Abs(P->GetActorLocation().Z-92.2)>7.)
    {Finish(false,TEXT("Portrait must start on the street"));return;}
    const FVector Here=P->GetActorLocation();
    if(Name.Contains(TEXT("Behind")))
    {
        Plate(.97f,TEXT("Chase"));Plate(2.67f,TEXT("Street"));Plate(4.97f,TEXT("Rush"));
        if(T>1.64 && T<5.47)P->AddMovementInput(FVector::ForwardVector,1.f,true);
        if(T>3.3)P->StrideOn();
        if(T>6.21)Finish(R.Steps>144 && R.MaxReach<135.,TEXT("Normal lens and camera boom"));
        return;
    }
    static const float Times[]={1.35f,2.17f,3.07f,3.91f,4.64f,5.29f,5.75f,6.36f,7.11f,7.46f,7.83f,8.38f,9.06f,9.73f,10.27f,11.06f};
    auto Ease=[&](double A,double B){return FMath::SmoothStep(A,B,T);};
    const double Spin=(Court?103.:13.)-86.*Ease(1.95,3.76)-111.*Ease(3.76,5.26)+61.*Ease(5.67,8.37)+48.*Ease(8.43,9.47);
    const double Close=Ease(1.41,2.05)-Ease(2.36,3.08);
    const double Detail=Ease(4.93,5.41)-Ease(5.79,6.55);
    const double Range=307.-168.*Close-43.*Detail+51.*Ease(6.23,8.6);
    const double Up=55.*Close+28.*Detail+1.;
    const auto Focus=Here+FVector(0.,0.,Up);
    const auto Eye=Focus+FRotator(0,Spin,0).Vector()*Range+FVector(0.,0.,7.+11.*Close+42.*Detail);
#if WITH_EDITOR
    if(Court && Name.Contains(TEXT("Thread")))
    {
        // A continuous pass from the torn shoulder to the repaired hem,
        // then follow the first step without moving the simulation clock.
        const double Fall=Ease(2.13,4.96);
        const double Pull=Ease(5.63,8.27);
        const double Sweep=-138.+51.*Ease(.82,4.18)+62.*Ease(4.33,8.43);
        const FVector Target=Here+FVector(-16.*(1.-Ease(1.46,3.08)), -9.-5.*Fall, 47.-100.*Fall+51.*Pull);
        const FVector Camera=Target+FRotator(0,Sweep,0).Vector()*(81.+17.*Fall+283.*Pull)+
            FVector(0.,0.,9.+4.*Fall-15.*Pull);
        Scope(Camera,Target,51.f+5.f*Pull);
    }
    else
#endif
    {
        Scope(Eye,Focus,64.f-3.f*Close);
    }
    if(T>5.77 && T<9.82)
    {
        if(T<6.71)P->StrollOn();
        else P->StrollOff();
        if(T>7.73)P->StrideOn();
        P->AddMovementInput(Court?FVector::RightVector:FVector::ForwardVector,1.f,true);
    }
    for(int I=0;I<UE_ARRAY_COUNT(Times);I++)Plate(Times[I],FString::Printf(TEXT("Angle%02d"),I));
    if(T>11.39)
    {
        const auto* Motion=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance());
        const bool Crossed=!Court || (Here.Y>-8875. && Here.Z>78. && Here.Z<116.);
        Finish(Crossed && Motion && Motion->bFlow && P->Expression.bFace && R.Steps>520 && R.MaxReach>56. && R.MaxReach<135. &&
               Traits.FindRef(TEXT("coat_motion"))>4.,TEXT("Face, garment, slow walk and sprint"));
    }
}
