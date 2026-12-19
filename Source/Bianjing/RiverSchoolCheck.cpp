#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverLaneShow.h"
#include "RiverSchool.h"
#include "RiverTraverse.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"

void ARiverProbe::Schoolyard(float Dt)
{
    auto* F=P->Fair.Get();
    if(!F || !F->School || !F->School->bActive){Finish(false,TEXT("No courtyard players"));return;}
    auto& S=*F->School;
    const bool Watch=Name.Contains(TEXT("Study"));
    const bool Miss=Name.Contains(TEXT("Miss"));
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Stop=Name.Contains(TEXT("Leave")) || Reset;
    const bool Show=FParse::Param(FCommandLine::Get(),TEXT("RiverBones"));
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        Stand(FVector(2043.,-3585.,.15),0.f);
        if(Watch)P->SetActorHiddenInGame(true);
    }
    if(Watch)
    {
        const FVector At(2440.,-3560.,73.);
        Scope(At+FVector(-463.,81.+Seconds*11.4,22.),At,58.f);
    }
    const float Wait=Name.Contains(TEXT("Wait"))?3.74f:1.481f;
    Plate(Wait-.16f,TEXT("Gate"));
    if(!bIssued && !Watch && Seconds>=Wait)
    {
        bIssued=true;
        if(F->Spot(*P)!=ELaneGame::Kick || P->Hint().IsEmpty()){Finish(false,TEXT("Pass prompt missing"));return;}
        P->Use();
        if(F->Game!=ELaneGame::Kick){Finish(false,TEXT("Did not join"));return;}
    }
    if(F->Game==ELaneGame::Kick)
    {
        if(S.To==4 && S.bJoined && S.Meet-S.Age<.771 && !F->bQuitting)
        {
            if(Stop && !bReady)
            {
                bReady=true;MarkSeconds=Seconds;
                P->Spring();
                if(Reset)P->ResetToQuay();
                else P->Use();
            }
            if(!Stop && (!Miss || S.Misses>0) && !S.bTap)
            {
                const double Side=S.Returns==0?-1.:S.Returns==1?1.:0.;
                P->Traverse->Stick.Y=Side;
                P->Spring();
                P->Traverse->Stick.Y=0.;
            }
        }
        if(S.Receive>0)
        {
            const float Hit=Seconds-(S.Age-S.Receive)+1.229;
            Plate(Hit-.887f,TEXT("Offer"));
            Plate(Hit-.421f,TEXT("Ready"));
            Plate(Hit-.186f,TEXT("Draw"));
            if(S.Latest>0. && S.Age-S.Latest<.004)Plate(Seconds,TEXT("Strike"));
            Plate(Hit+.103f,TEXT("Rise"));
            Plate(Hit+.539f,TEXT("Away"));
            Plate(Hit+.913f,TEXT("Friend"));
            Plate(Hit+1.245f,TEXT("Cross"));
            if(S.Returns>=1 && S.Offers>=2)Plate(Hit-.03f,TEXT("Flank"));
        }
        if(S.Prize>0)
        {
            Plate(Seconds+S.Prize-S.Age+.681f,TEXT("Victory"));
            Plate(Seconds+S.Prize-S.Age+1.658f,TEXT("Cheer"));
        }
        if(S.Dropped>0)Plate(Seconds+S.Dropped-S.Age,TEXT("Miss"));
    }
    const FVector Centre=S.Ball->GetComponentLocation();
    if(Frame>9)
    {
        for(int i=0;i<(Watch?4:5);++i)
        {
            auto* M=i==4?P->GetMesh():S.Crew[i]->Body;
            if(Show)SampleBody(M,Dt,i==4?0:237+i);
            const auto& Turn=S.Turn[i];
            for(int j=0;j<2;++j)
            {
                const FName Foot=j?TEXT("foot_r"):TEXT("foot_l");
                const int32 Id=M->GetBoneIndex(Foot);
                if(Id<0){Finish(false,TEXT("Ankle unavailable"));return;}
                const auto Ref=M->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Id);
                const auto T=M->GetSocketTransform(Foot);
                const auto Point=T.GetLocation()+(T.GetRotation()*Ref.GetRotation().Inverse()).RotateVector(Turn.Toe[j]);
                auto& PrevBoot=LastBoot[i*2+j];
                if(Frame>10 && Turn.Side==j && Turn.Cue>LastCue && Turn.Cue<=S.Age && (i<4 || (S.bCaught && S.From==4)))
                {
                    const double U=(Turn.Cue-LastCue)/(S.Age-LastCue);
                    const FVector Here=FMath::Lerp(PrevBoot,Point-Centre,U);
                    const double Gap=FMath::Abs(Here.Size()-S.Radius);
                    Trait(TEXT("game_samples"));
                    Peak(TEXT("game_gap_cm"),Gap);
                    Peak(i==4?TEXT("game_visitor_cm"):TEXT("game_pupil_cm"),Gap);
                    Trait(i==4?TEXT("game_shots"):TEXT("game_crosses"));
                    const auto Key=FString::Printf(TEXT("game_contact_%i_%i"),i,j);
                    Peak(*Key,Gap);
                }
                PrevBoot=Point-Centre;
            }
        }
        Peak(TEXT("game_floor_cm"),S.Radius-Centre.Z);
        Peak(TEXT("game_height_cm"),Centre.Z);
        LastCue=S.Age;
    }
    if((Watch && Seconds>14.521) || (Stop && bReady && Seconds>MarkSeconds+3.315) ||
       (!Watch && !Stop && bIssued && P->Mode==ERunnerMove::Free && Seconds>Wait+2.17))
    {
        Trait(TEXT("game_touches"),S.Kicks);
        Trait(TEXT("game_plays"),S.Guests);
        Trait(TEXT("game_tries"),S.Offers);
        Trait(TEXT("game_drops"),S.Misses);
        Trait(TEXT("game_rebounds"),S.Bounces);
        Trait(TEXT("game_scored"),S.Returns);
        for(int j=0;j<S.History.Num();++j)Traits.Add(FString::Printf(TEXT("game_to_%d"),j),237.+S.History[j]);
        bool OK=P->Resets==StartResets+(Reset?1:0) && P->Blocked==0 && F->Game==ELaneGame::None &&
            P->Mode==ERunnerMove::Free && S.Guests==(Watch?0:1) && S.Returns==(Watch || Stop?0:3);
        if(!Watch && !Stop)
        {
            OK=OK && S.bWon && S.Misses==(Miss?1:0) && S.Bounces==S.Misses &&
                S.History.Num()==3 && S.History[0]<2 && S.History[1]>=2 && Traits.FindRef(TEXT("game_shots"))==3;
        }
        OK=OK && Traits.FindRef(TEXT("game_crosses"))>=(Stop?2:6) &&
            Traits.FindRef(TEXT("game_floor_cm"))<.1 && Traits.FindRef(TEXT("game_gap_cm"))<.71;
        Finish(OK,TEXT("Street passing, frame-aligned contact at the boot, recovery and release"));
    }
    else if(Seconds>37.)Finish(false,TEXT("Ball game timed out"));
}
