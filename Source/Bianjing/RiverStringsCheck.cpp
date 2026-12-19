#include "RiverProbe.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "RiverMode.h"
#include "RiverStrings.h"
#include "RiverCrowd.h"
#include "RiverLaneShow.h"
#include "RiverTraverse.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    FVector ThreadPin(USkeletalMeshComponent* Mesh,FName Hand,FVector Offset)
    {
        const FTransform Local=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Mesh->GetBoneIndex(Hand));
        const auto Current=Mesh->GetSocketTransform(Hand);
        return Current.GetLocation()+(Current.GetRotation()*Local.GetRotation().Inverse()).RotateVector(Offset);
    }
}

void ARiverProbe::Stringshow(float Dt)
{
    auto* F=P->Fair.Get();
    if(!F || !F->Strings){Finish(false,TEXT("Crane missing"));return;}
    auto& A=*F->Strings;
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Stop=Reset || Name.Contains(TEXT("Leave"));
    const bool Hardware=Reset || Name.Contains(TEXT("Keys"));
    // Match the actual axis and button paths when input is enabled.
    // Keep directional keys depressed between frames, release taps once.
    auto Type=[&](int Down)
    {
        auto* PC=CastChecked<APlayerController>(P->GetController());
        auto* GC=GetWorld()->GetGameViewport();
        const FKey Keys[]={EKeys::W,EKeys::S,EKeys::A,EKeys::D,EKeys::SpaceBar,EKeys::E,EKeys::R};
        for(int I=0;I<UE_ARRAY_COUNT(Keys);++I)
        {
            if(!((Down^StartDrum)&(1<<I)))continue;
            const bool On=(Down&(1<<I))!=0;
            PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                Keys[I],On?IE_Pressed:IE_Released,On?1.f:0.f,false,FPlatformTime::Cycles64()));
            Trait(TEXT("string_key_events"));
        }
        StartDrum=Down;
    };
    if(Hardware && (StartDrum&112))Type(0);
    const bool Wait=Name.Contains(TEXT("Wait"));
    const bool Again=Name.Contains(TEXT("Again"));
    const bool Miss=Name.Contains(TEXT("Miss"));
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        if(Name.Contains(TEXT("Post")))P->ChangeCoat();
        if(Name.Contains(TEXT("Carried")))P->Swallow=ESwallow::Carried;
        Stand(FVector(11005.,-254.,.15),-90.f);
        KeyTaps=0;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverBones")) && Frame>8)SampleBody(P->GetMesh(),Dt,0);
    const double Start=Wait?4.56:1.67;
    if(!bIssued)
    {
        Plate(Start-.12,TEXT("Pavilion"));
        if(Seconds<Start+LastCue)return;
        if(F->Spot(*P)!=ELaneGame::String || P->Hint().IsEmpty()){Finish(false,TEXT("No crane prompt"));return;}
        if(Hardware){Type(32);bIssued=true;return;}
        P->Use();
        if(F->Game!=ELaneGame::String){Finish(false,TEXT("Did not enter crane stage"));return;}
        bIssued=true;
    }
    if(F->Game==ELaneGame::String && !F->bQuitting)
    {
        const double T=P->MoveTime-F->Opening;
        if(!Hardware)P->Traverse->Stick=FVector2D::ZeroVector;
        if(T>.27)Plate(Seconds,TEXT("Thread"));
        if(T>.61)Plate(Seconds,TEXT("Take"));
        if(T>1.18)Plate(Seconds,TEXT("Focus"));
        if(A.Playing() && A.Flip<=0. && !A.bMove)
        {
            const auto Difference=A.Float-A.Aim;
            const bool Fail=Miss && A.Tries==0;
            if(Hardware)
            {
                const int V=Difference.Y>1.4?1:Difference.Y<-1.4?2:0;
                const int H=Difference.X>1.84?8:Difference.X<-1.84?4:0;
                if(A.Round>.64 && (Fail || (A.bAim && Difference.Size()<3.4 && A.Round>1.52)))
                {Type(16);++KeyTaps;}
                else Type(A.Round>.55 && !Fail?V|H:0);
                if(A.bAim)Plate(Seconds,FString::Printf(TEXT("Halo%d"),A.Score));
            }
            else
            {
                if(!Fail && A.Round>(Wait?2.7:.55))
                {
                    P->Traverse->Stick=FVector2D(FMath::Clamp(Difference.Y*.223,-1.,1.),FMath::Clamp(Difference.X*.175,-1.,1.));
                }
                if(A.Round>.629 && Fail && !A.Within())
                {
                    P->Spring();++KeyTaps;
                    if(!A.bMove || A.bBite){Finish(false,TEXT("False pickup away from lotus"));return;}
                }
                else if(!Fail && A.bAim && Difference.Size()<1.87 && A.Round>(Wait?4.4:1.916) && (!Miss || A.Round>3.41))
                {
                    P->Spring();++KeyTaps;
                    if(!A.bMove || !A.bBite){Finish(false,TEXT("Failed to pull string on target"));return;}
                }
                else if(A.bAim)Plate(Seconds,FString::Printf(TEXT("Halo%d"),A.Score));
                else if(A.Score==1)Plate(Seconds,TEXT("West"));
            }
        }
        if(T>.601 && A.Grasp(*P)>=.999)
        {
            const auto Left=ThreadPin(P->GetMesh(),TEXT("hand_l"),FVector(7.24,-.53,-1.5));
            const auto Right=ThreadPin(P->GetMesh(),TEXT("hand_r"),FVector(-7.24,-.53,-1.5));
            Peak(TEXT("string_left"),FVector::Distance(A.Mark[0],Left));
            Peak(TEXT("string_right"),FVector::Distance(A.Mark[1],Right));
            Peak(TEXT("string_curl"),FMath::Max(FMath::Abs(1.-P->GetMesh()->GetMorphTarget(TEXT("MalletL"))),
                FMath::Abs(1.-P->GetMesh()->GetMorphTarget(TEXT("MalletR")))));
            Trait(TEXT("string_grips"));
        }
        if(A.bMove && A.bMarked)
        {
            if(A.bBite)
            {
                if(A.Tap<.39)
                {
                    Peak(TEXT("string_beak"),FVector::Distance(A.Beak,A.Ball+FVector(0.,0.,1.79)));
                    Trait(TEXT("string_hits"));
                    Plate(Seconds,FString::Printf(TEXT("Bead%d"),A.Score));
                }
                if(A.Tap>.621)Plate(Seconds,TEXT("Curve"));
                if(A.Tap>.872)Plate(Seconds,TEXT("Held"));
                if(A.Tap>1.17)Plate(Seconds,TEXT("Flight"));
                if(A.Tap>1.43)Plate(Seconds,TEXT("Landed"));
            }
            else Plate(Seconds,TEXT("Miss"));
            if(Stop && A.Tap>.675)
            {
                if(Hardware)Type(Reset?64:32);else P->Use();
                bReady=true;
                return;
            }
        }
        if(A.Flip>.0 && A.Flip<.49)Plate(Seconds,TEXT("Flip"));
        if(A.bEnded)
        {
            if(A.Finish>.115)Plate(Seconds,TEXT("Pearls"));
            if(A.Finish>1.132)Plate(Seconds,TEXT("Bow"));
            if(A.Finish>2.75)Plate(Seconds,TEXT("Curtain"));
            if(!Wait && A.Finish>2.86){if(Hardware)Type(32);else P->Use();}
        }
    }
    if(F->Game==ELaneGame::String && F->bQuitting && P->MoveTime-F->EndClock>.318)
        Plate(Seconds,TEXT("LetGo"));
    if(bIssued && P->Mode==ERunnerMove::Free && !bRound)
    {
        if(Stop && !bReady){Finish(false,TEXT("Left before first pearl"));return;}
        if(!Stop && Again && A.Plays==1)
        {
            if(A.Ever!=1){Finish(false,TEXT("First attempt abandoned"));return;}
            LastCue=Seconds-Start+.974;
            bIssued=false;
            return;
        }
        bRound=true;MarkSeconds=Seconds;
    }
    if(bRound)
    {
        if(Reset)
        {
            Plate(MarkSeconds,TEXT("Cut"));
            Plate(MarkSeconds+.055f,TEXT("AfterCut"));
            Plate(MarkSeconds+.182f,TEXT("Return"));
        }
        Plate(MarkSeconds+.786f,TEXT("Back"));
        if(Seconds-MarkSeconds>1.146)
        {
            Trait(TEXT("string_score"),A.Score);
            Trait(TEXT("string_miss"),A.Miss);
            Trait(TEXT("string_tries"),A.Tries);
            Trait(TEXT("string_path"),A.Distance);
            Trait(TEXT("string_turns"),A.Turns);
            Trait(TEXT("string_sounds"),A.Sounds);
            Trait(TEXT("string_finished"),A.Ever);
            Trait(TEXT("string_taps"),KeyTaps);
            Peak(TEXT("string_worst"),A.Worst);
            const bool Returned=!P->bMap && P->Resets==StartResets+(Reset?1:0) && !P->Blocked &&
                F->Game==ELaneGame::None && P->Mode==ERunnerMove::Free && !A.bMove && !A.bAim &&
                (!Name.Contains(TEXT("Carried")) || P->Swallow==ESwallow::Carried);
            const bool OK=Returned && (Stop?A.Score==0 && A.Ever==0:A.Score==3 && A.Miss==int(Miss) &&
                A.Tries==3+int(Miss) && A.Distance>39. && A.Turns==2 && A.Ever==1+int(Again) &&
                KeyTaps==A.Ever*A.Tries && Traits.FindRef(TEXT("string_hits"))>=3) &&
                A.Worst<.01 && Traits.FindRef(TEXT("string_grips"))>=15 && Traits.FindRef(TEXT("string_curl"))<.04 &&
                Traits.FindRef(TEXT("string_left"))<.45 && Traits.FindRef(TEXT("string_right"))<.45;
            Finish(OK,TEXT("Live marionette, grip, bill contact, rotation and return"));return;
        }
    }
    if(Seconds>54.)Finish(false,FString::Printf(TEXT("Marionette stalled after %d attempts, %d pearls, last error %.1f"),
        A.Tries,A.Score,(A.Float-A.Aim).Size()));
}
