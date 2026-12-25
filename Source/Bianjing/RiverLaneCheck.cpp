#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverLaneShow.h"
#include "RiverParade.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Controller.h"

namespace
{
    FVector AnchorPoint(USkeletalMeshComponent* M,int32 Side)
    {
        const FName Hand=Side?TEXT("hand_r"):TEXT("hand_l");
        const auto Ref=M->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(M->GetBoneIndex(Hand));
        const auto T=M->GetSocketTransform(Hand);
        const FVector Handle=Cast<ARiverRunner>(M->GetOwner())?FVector(Side?-7.24:7.24,-.53,-1.50):
            Side?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
        return T.GetLocation()+(T.GetRotation()*Ref.GetRotation().Inverse()).RotateVector(Handle);
    }
}

void ARiverProbe::Courtyard(float Dt)
{
    if(Name.StartsWith(TEXT("yardStrings"))){Stringshow(Dt);return;}
    if(Name.StartsWith(TEXT("yardPress"))){Printshop(Dt);return;}
    if(Name.StartsWith(TEXT("yardPool"))){Poolside(Dt);return;}
    if(Name.StartsWith(TEXT("yardSchool"))){Schoolyard(Dt);return;}
    auto* F=P->Fair.Get();
    if(!F || !F->Lion || !F->Lion->Active)
    {
        Finish(false,TEXT("Lion failed to assemble"));return;
    }
    auto& L=*F->Lion;
    const bool Abort=Name.Contains(TEXT("Leave"));
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Stop=Abort || Reset;
    const bool Visit=Name.Contains(TEXT("Walk"));
    const bool Vantage=Name.Contains(TEXT("Study"));
    const bool Listen=Name.Contains(TEXT("Listen"));
    const bool Watch=Visit || Vantage || Listen;
    const bool Show=FParse::Param(FCommandLine::Get(),TEXT("RiverBones"));
    const double Wait=Name.Contains(TEXT("Wait"))?4.6:1.36;
    Seconds+=Dt;++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        Stand(Watch?FVector(9362.,-472.,.17):FVector(9430.,-462.,.17),Watch?-69.f:-79.f);
        if(Vantage)P->SetActorHiddenInGame(true);
        if(Listen)
        {
            const bool East=Name.Contains(TEXT("East"));
            Stand(East?FVector(9706.,-1171.,.17):FVector(9438.,-1053.,.17),East?144.f:6.f);
        }
    }
    if(Listen && !bIssued && Seconds>=1.84)
    {
        bIssued=true;
        P->Use();
    }
    if(Listen)
    {
        Plate(2.89f,TEXT("Call"));
        Plate(4.49f,TEXT("Crouch"));
        Plate(6.52f,TEXT("Answer"));
        Plate(7.61f,TEXT("Rise"));
        if(P->Crowd->Listening>.976f)Trait(TEXT("lion_view"));
    }
    if(!bIssued && !Watch && Seconds>=Wait)
    {
        bIssued=true;
        if(Name.Contains(TEXT("Turn")))
        {
            auto* C=P->GetController();
            if(!C){Finish(false,TEXT("Missing controller"));return;}
            const auto Look=C->GetControlRotation();
            C->SetControlRotation(FRotator(0.,-135.,0.));
            const auto Guest=P->Hint();
            C->SetControlRotation(Look);
            if(!Guest.Contains(TEXT("沈婆婆"))){Finish(false,TEXT("Cannot turn to the witness"));return;}
            Trait(TEXT("lion_witness"));
        }
        if(F->Spot(*P)!=ELaneGame::Dance || P->Hint()!=L.Hint(*P)){Finish(false,TEXT("Drum prompt missing"));return;}
        P->Use();
        if(F->Game!=ELaneGame::Dance){Finish(false,TEXT("Did not join lion dance"));return;}
    }
    if(Vantage)
    {
        const double T=L.Performance;
        const double Angle=-.66+.297*T;
        const FVector At=L.Focus+FVector(0.,-23.,118.);
        const FVector Eye=At+FVector(327.*FMath::Sin(Angle),352.*FMath::Cos(Angle),39.+FMath::Cos(T*1.28)*68.);
        Scope(Eye,At,68.f);
    }
    Plate(float(Wait-.154),TEXT("Sleep"));
    if(F->Game==ELaneGame::Dance)
    {
        const double Time=P->MoveTime-F->Opening;
        const double StrokeTime=P->MoveTime-L.Stroke;
        if(!F->bQuitting && L.Played<(Stop?1:3) && !L.bQueued && Time>.94 && StrokeTime>.54)
            P->Spring();
        if(Stop && !bReady && L.Played==1 && StrokeTime>.427)
        {
            bReady=true;
            if(Reset)P->ResetToQuay();
            else P->Use();
        }
        if(Time>.6 && !F->bQuitting && F->Game==ELaneGame::Dance)
        {
            for(int i=0;i<2;++i)
            {
                const auto& Stick=L.StickSet[0][i];
                const auto Bone=AnchorPoint(P->GetMesh(),i);
                if(!Stick.bOut && P->MoveDuration-P->MoveTime<.61)continue;
                Peak(TEXT("lion_baton_cm"),FVector::Distance(Bone,Stick.Mesh->GetComponentLocation()));
                Trait(TEXT("lion_grip_samples"));
                Peak(TEXT("lion_hand_open"),FMath::Abs(1.-double(P->GetMesh()->GetMorphTarget(i?TEXT("MalletR"):TEXT("MalletL")))));
                if(L.Stroke>=0. && (L.bLeft?i==0:i==1) && StrokeTime<.561)
                {
                    const auto Tip=Stick.Mesh->GetComponentTransform().TransformPosition(FVector(0,0,27.5));
                    const double Gap=Tip.Z-L.Drum.Z-97.2;
                    Peak(TEXT("lion_lift_cm"),Gap);
                    Peak(TEXT("lion_sink_cm"),-Gap);
                    const auto Key=FString::Printf(TEXT("lion_beat_%d"),L.Played+(L.bBeat?0:1));
                    const double Prior=Traits.Contains(Key)?Traits.FindRef(Key):100.;
                    if(FVector2D::Distance(FVector2D(Tip),FVector2D(L.Drum))<28.)Traits.Add(Key,FMath::Min(Prior,FMath::Abs(Gap)));
                }
            }
        }
        const float A=Wait+F->Opening;
        Plate(A+.496f,TEXT("Take"));Plate(A+1.046f,TEXT("Wait"));
        Plate(A+1.214f,TEXT("Lift"));Plate(A+1.391f,TEXT("Strike"));Plate(A+1.59f,TEXT("Bounce"));
        Plate(A+2.10f,TEXT("Left"));Plate(A+2.85f,TEXT("Third"));
    }
    if(!bReady && L.bRunning && (Watch || L.Played>=3))
    {
        bReady=true;
        MarkSeconds=Seconds-L.Performance;
    }
    if(bReady && !Stop)
    {
        const float A=MarkSeconds;
        Plate(A+.264f,TEXT("Stir"));Plate(A+.719f,TEXT("Cloud"));
        Plate(A+1.336f,TEXT("Wink"));Plate(A+2.007f,TEXT("Ball"));
        Plate(A+3.17f,TEXT("Search"));Plate(A+4.159f,TEXT("Toss"));Plate(A+4.761f,TEXT("Compress"));
        Plate(A+5.252f,TEXT("Bound"));Plate(A+5.69f,TEXT("Down"));
        Plate(A+6.36f,TEXT("Pearl"));Plate(A+7.64f,TEXT("Spin"));
        Plate(A+8.898f,TEXT("Leap"));Plate(A+9.872f,TEXT("Rabbit"));
        Plate(A+10.54f,TEXT("Bow"));Plate(A+11.515f,TEXT("Tail"));
        Plate(A+12.682f,TEXT("Stand"));
    }
    if(Frame>9 && (L.bRunning || L.Performance==0.))
    {
        if(Show)
        {
            for(auto* Who:L.Crew)SampleBody(Who->Body,Dt,Who->Serial);
            if(!Watch)SampleBody(P->GetMesh(),Dt);
        }
        Trait(TEXT("lion_samples"));
        for(int i=0;i<2;++i)
        {
            const auto Ball=L.Mask->GetComponentTransform().TransformPosition(FVector(i? -25.7:25.7,11.1,-20.));
            const double Gap=FVector::Dist(AnchorPoint(L.Crew[0]->Body,i),Ball);
            Peak(TEXT("lion_hold_cm"),Gap);
            Peak(TEXT("lion_staff_cm"),FVector::Dist(AnchorPoint(L.Crew[3]->Body,i),L.StickSet[1][i].Mesh->GetComponentLocation()));
        }
        const auto Goal=L.Crew[2]->Body->GetComponentTransform().TransformPosition(L.Now.Ball);
        Peak(TEXT("lion_pearl_cm"),FVector::Dist(Goal,L.Pearl->GetComponentLocation()));
    }
    const bool Ended=(Stop && bReady && Seconds>Wait+4.7) || (!Stop && bReady && Seconds-MarkSeconds>13.87);
    if(Ended && F->Game==ELaneGame::None && P->Mode==ERunnerMove::Free)
    {
        Trait(TEXT("lion_cue"),L.Heard);
        Trait(TEXT("lion_hits"),L.Thumps);
        Trait(TEXT("lion_player"),L.Played);
        Trait(TEXT("lion_host"),L.Drumbeats);
        Trait(TEXT("lion_dances"),L.Dances);
        Trait(TEXT("lion_height_cm"),L.Highest-L.Deepest);
        Trait(TEXT("lion_fold_cm"),L.MaxEdge);
        bool OK=P->Resets==StartResets+(Reset?1:0) && P->Blocked==0 && Traits.FindRef(TEXT("lion_hold_cm"))<1.3 &&
                Traits.FindRef(TEXT("lion_pearl_cm"))<1.45 && Traits.FindRef(TEXT("lion_staff_cm"))<.8 &&
                !L.StickSet[0][0].bOut && !L.StickSet[0][1].bOut;
        if(!Stop)OK=OK && L.Highest-L.Deepest>70. && L.Drumbeats>=13 && L.Dances==1;
        if(Listen)
        {
            Trait(TEXT("lion_replies"),P->Crowd->Answers);
            OK=OK && P->Crowd->Answers==1 && Traits.FindRef(TEXT("lion_view"))>35 &&
                (P->Crowd->LastPair==TEXT("B231/B232") || P->Crowd->LastPair==TEXT("B232/B231"));
        }
        const int32 Count=Watch?0:Stop?1:3;
        if(!Watch)OK=OK && Traits.FindRef(TEXT("lion_baton_cm"))<.8 && Traits.FindRef(TEXT("lion_hand_open"))<.01 && Traits.FindRef(TEXT("lion_lift_cm"))>35. && Traits.FindRef(TEXT("lion_sink_cm"))<.821;
        for(int i=1;i<=Count;++i)
        {
            auto Key=FString::Printf(TEXT("lion_beat_%d"),i);
            if(!Traits.Contains(Key) || Traits.FindRef(Key)>2.34)OK=false;
        }
        OK=OK && L.Thumps==Count && L.Heard==Count;
        Finish(OK,OK?TEXT("Two grips, four performers, two drums"):TEXT("Check skin, prop or rhythm"));
    }
    else if(Seconds>Wait+28.)Finish(false,TEXT("Dance out of time"));
}
