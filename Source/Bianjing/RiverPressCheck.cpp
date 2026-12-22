#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverPress.h"
#include "RiverCrowd.h"
#include "RiverLaneShow.h"
#include "RiverTraverse.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    FVector PrintLocator(USkeletalMeshComponent* Mesh,FName Hand,FVector Offset)
    {
        const FTransform Local=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Mesh->GetBoneIndex(Hand));
        const auto Current=Mesh->GetSocketTransform(Hand);
        return Current.GetLocation()+(Current.GetRotation()*Local.GetRotation().Inverse()).RotateVector(Offset);
    }
}

void ARiverProbe::Printshop(float Dt)
{
    auto* F=P->Fair.Get();
    if(!F || !F->Prints || F->BlockPrints.Num()!=3){Finish(false,TEXT("Missing press, samples or hand poses"));return;}
    auto& A=*F->Prints;
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Mid=Name.Contains(TEXT("Mid"));
    const bool Late=Name.Contains(TEXT("Unroll"));
    const bool Stop=Reset || Mid || Late || Name.Contains(TEXT("Leave"));
    const bool Wait=Name.Contains(TEXT("Wait"));
    const bool Quick=Name.Contains(TEXT("Quick"));
    const bool Series=Name.Contains(TEXT("Set"));
    const int Want=Name.Contains(TEXT("Lion"))?1:Name.Contains(TEXT("Lotus"))?2:Series?A.Counted%3:0;
    const int Cuts=Series?3:1;
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        if(Name.Contains(TEXT("Post")))P->ChangeCoat();
        if(Name.Contains(TEXT("Carried")))P->Swallow=ESwallow::Carried;
        Stand(FVector(1621.,1304.,.15),0.f);
        StartDrum=A.Album;
        KeyTaps=0;
    }
    if((bSampleSeams || FParse::Param(FCommandLine::Get(),TEXT("RiverBones"))) && Frame>8)SampleBody(P->GetMesh(),Dt,0);
    if(Name.StartsWith(TEXT("yardPressShelf")))
    {
        // This probe starts from another process' collected impressions. It
        // cannot earn anything here and never opens the shop.
        if(A.Album!=7 || A.Counted!=0 || A.Design!=0)
        {Finish(false,TEXT("Lost ledger across processes"));return;}
        if(Seconds>1.6 && CuesSeen==0)
        {
            P->ShowMap();
            P->ChangeCoat();
            ++CuesSeen;
        }
        if(CuesSeen>=1 && CuesSeen<=3 && Seconds>1.62+CuesSeen*.87)
        {
            if(!P->bMap || P->Scroll.Leaf!=CuesSeen-1)
            {Finish(false,TEXT("Turning restored album"));return;}
            Plate(Seconds,FString::Printf(TEXT("Page%d"),CuesSeen));
            Trait(TEXT("print_leaves"));
            ++CuesSeen;
        }
        if(CuesSeen==2 && P->Scroll.Leaf==0 && Seconds>2.76)P->NextPlace();
        if(CuesSeen==3 && P->Scroll.Leaf==1 && Seconds>3.62)P->NextPlace();
        if(CuesSeen==4 && Seconds>4.62)
        {
            P->Leave();P->ShowMap();
            Trait(TEXT("print_book"),A.Album);
            Finish(!P->bMap && P->Scroll.Leaf==INDEX_NONE && F->Game==ELaneGame::None &&
                P->Mode==ERunnerMove::Free && P->Resets==StartResets,TEXT("Reopened all three impressions from a previous session"));
        }
        return;
    }
    const double Start=Wait?4.36:1.646;
    if(!bIssued)
    {
        Plate(Start-.12,TEXT("Shop"));
        if(Seconds<Start+LastCue)return;
        if(F->Spot(*P)!=ELaneGame::Print || P->Hint().IsEmpty()){Finish(false,TEXT("No printing prompt"));return;}
        P->Use();
        if(F->Game!=ELaneGame::Print){Finish(false,TEXT("Did not walk up to the printing block"));return;}
        bIssued=true;LastPress=-1;
    }
    if(F->Game==ELaneGame::Print && !F->bQuitting)
    {
        const auto T=A.Play;
        if(A.bChoice && A.Design!=Want && !A.bNext)
        {
            const int Turn=(A.Design+1)%3==Want?1:-1;
            P->Traverse->Stick.Y=Turn;
        }
        else P->Traverse->Stick.Y=0.;
        if(A.Waiting() && LastPress!=A.Strokes)
        {
            LastPress=A.Strokes;
            MarkSeconds=Seconds;
        }
        if(A.bChoice && A.Design==Want && Seconds-MarkSeconds>.19)Plate(Seconds,TEXT("Design"));
        if(!A.Strokes && T>13.)Plate(Seconds,TEXT("Settle"));
        if(!A.bNext && A.Strokes<3 && A.Design==Want)
        {
            const bool Now=A.Waiting() && Seconds-MarkSeconds>(Wait?1.92:A.Strokes?.583:.829);
            if(Now || (Quick && T>=26.))
            {
                P->Spring();++KeyTaps;
                if(!A.bNext){Finish(false,TEXT("Stroke input ignored"));return;}
            }
        }
        if(T>=57. && T<308.)
        {
            const FVector Palm=PrintLocator(P->GetMesh(),TEXT("hand_r"),FVector(-7.3,-.3,-7.2));
            Peak(TEXT("print_block_cm"),FVector::Distance(A.BrushFoot,Palm));
            Peak(TEXT("print_grip_gap"),FMath::Abs(1.-P->GetMesh()->GetMorphTarget(TEXT("BlockR"))));
            Trait(TEXT("print_samples"));
        }
        if(T>119.)Plate(Seconds,TEXT("Brush"));
        if(T>147.)Plate(Seconds,TEXT("First"));
        if(T>186.)Plate(Seconds,TEXT("Return"));
        if(T>211.)Plate(Seconds,TEXT("Second"));
        if(T>266.)Plate(Seconds,TEXT("Third"));
        if(T>324.)Plate(Seconds,TEXT("Lift"));
        if(T>380.)Plate(Seconds,TEXT("Peel"));
        if(T>408.)Plate(Seconds,TEXT("Uncurl"));
        if(T>440.)Plate(Seconds,TEXT("Dry"));
        if((Mid && T>=123.) || (Late && T>=402.))
        {
            P->Use();
            bReady=true;
            return;
        }
        if(A.Waiting() && A.Strokes>0)
        {
            const double Stamp=A.Coverage;
            if(A.Strokes==1)Peak(TEXT("print_first"),Stamp);
            else Peak(TEXT("print_second"),Stamp);
            if(Stop && !Late && !Mid && Seconds-MarkSeconds>.324)
            {
                if(Reset)P->ResetToQuay();else P->Use();
                MarkSeconds=Seconds;
                bReady=true;
                return;
            }
        }
        if(T>=361. && !F->bQuitting && P->MoveDuration-P->MoveTime>.77)
        {
            const auto Left=PrintLocator(P->GetMesh(),TEXT("hand_l"),FVector(8.71449,3.72957,-5.71685));
            const auto Right=PrintLocator(P->GetMesh(),TEXT("hand_r"),FVector(-8.87815,3.37326,-5.10460));
            Peak(TEXT("print_left_cm"),FVector::Distance(A.PaperCorner[0],Left));
            Peak(TEXT("print_right_cm"),FVector::Distance(A.PaperCorner[1],Right));
            const double LeftArm=FRiverPress::Step.Y-P->GetMesh()->GetBoneLocation(TEXT("lowerarm_l")).Y;
            const double RightArm=P->GetMesh()->GetBoneLocation(TEXT("lowerarm_r")).Y-FRiverPress::Step.Y;
            Peak(TEXT("print_inward_cm"),FMath::Max(0.,22.-FMath::Min(LeftArm,RightArm)));
            if(FMath::Min(LeftArm,RightArm)<16.){Finish(false,TEXT("Elbow folded into chest lifting the proof"));return;}
            Trait(TEXT("print_grips"));
        }
        if(A.bFiled)
        {
            if(!A.bStored || !A.Has(A.Design) || FRiverPress::ReadKeepsakes()!=A.Album){Finish(false,TEXT("Print could not be filed"));return;}
            Peak(TEXT("print_transfer"),A.Coverage);
            if(A.Play>=A.Finish && !Wait)
            {
                Plate(Seconds,FString::Printf(TEXT("Sheet%d"),A.Design));
                if(P->MoveDuration-P->MoveTime<3.94f)
                {
                    Trait(TEXT("print_sounds"),A.Sounds);
                    Trait(TEXT("print_turns"),A.Changes);
                    P->Use();
                }
            }
        }
    }
    if(F->Game==ELaneGame::Print && F->bQuitting && Stop)
    {
        const double T=P->MoveTime-F->EndClock;
        if(T>.233)Plate(Seconds,TEXT("LetGo"));
        if(T>.468)Plate(Seconds,TEXT("Leave"));
    }
    if(F->Game==ELaneGame::Print && F->bQuitting && A.bFiled)
    {
        const double T=P->MoveTime-F->EndClock;
        if(T>.15)Plate(Seconds,TEXT("Gather"));
        if(T>.45)Plate(Seconds,TEXT("Curl"));
        if(T>.567)Plate(Seconds,TEXT("Turn"));
        if(T>.66)Plate(Seconds,TEXT("Fold"));
        if(T>.758)Plate(Seconds,TEXT("Over"));
        if(T>.88)Plate(Seconds,TEXT("Roll"));
        if(T>1.09)Plate(Seconds,TEXT("Stow"));
        if(T>1.31)Plate(Seconds,TEXT("Release"));
        if(T<1.2)
        {
            const auto Left=PrintLocator(P->GetMesh(),TEXT("hand_l"),FVector(8.71449,3.72957,-5.71685));
            const auto Right=PrintLocator(P->GetMesh(),TEXT("hand_r"),FVector(-8.87815,3.37326,-5.10460));
            Peak(TEXT("print_stow_cm"),FMath::Max(FVector::Distance(A.PaperCorner[0],Left),FVector::Distance(A.PaperCorner[1],Right)));
        }
    }
    if(bIssued && P->Mode==ERunnerMove::Free && !bRound)
    {
        if(Stop && !bReady){Finish(false,TEXT("Interrupted before any stroke"));return;}
        if(!Stop && A.Counted<Cuts)
        {
            if(!Series || !A.bFiled || A.Counted<1){Finish(false,TEXT("Returned without the print"));return;}
            LastCue=Seconds-Start+.625;
            bIssued=false;
            return;
        }
        bRound=true;MarkSeconds=Seconds;
    }
    if(bRound)
    {
        const double Delta=Seconds-MarkSeconds;
        Plate(MarkSeconds+.248f,TEXT("Back"));
        if(!Stop)
        {
            if(Delta>.864 && !bReady){P->ShowMap();SurveyFixture();P->Scroll.Turn(*P,21);bReady=true;}
            if(Delta>1.623)Plate(Seconds,TEXT("PrintRoute"));
            if(Delta>2.29 && CuesSeen==0){P->ChangeCoat();CuesSeen=1;}
            if(Delta>2.85)Plate(Seconds,TEXT("Album"));
            if(Delta>3.28 && CuesSeen==1){P->NextPlace();CuesSeen=2;}
            if(Delta>3.81)Plate(Seconds,TEXT("NextLeaf"));
            if(Delta>4.13 && CuesSeen==2){P->PreviousPlace();CuesSeen=3;}
            if(Delta>4.75 && CuesSeen==3)
            {
                if(!P->bMap || P->Scroll.Leaf!=A.Design){Finish(false,TEXT("Print viewer lost active leaf"));return;}
                P->Leave();
                if(!P->bMap || P->Scroll.Leaf!=INDEX_NONE){Finish(false,TEXT("Did not return to scroll"));return;}
                P->ShowMap();CuesSeen=4;
            }
        }
        if(Delta>(Stop?1.02:5.07))
        {
            Trait(TEXT("print_book"),A.Album);
            Trait(TEXT("print_files"),A.Counted);
            Trait(TEXT("print_inputs"),KeyTaps);
            const bool Returns=!P->bMap && P->Resets==StartResets+(Reset?1:0) && !P->Blocked &&
                F->Game==ELaneGame::None && P->Mode==ERunnerMove::Free && A.Play==0. && A.Coverage==0. &&
                (!Name.Contains(TEXT("Carried")) || P->Swallow==ESwallow::Carried);
            bool OK=Returns && (Stop?A.Album==StartDrum && A.Counted==0 && FRiverPress::ReadKeepsakes()==StartDrum:
                A.Counted==Cuts && A.Has(A.Design) && (!Series || A.Count()==3) && CuesSeen==4 &&
                KeyTaps==Cuts*3 && Traits.FindRef(TEXT("print_transfer"))>.998 &&
                Traits.FindRef(TEXT("print_grips"))>12 && Traits.FindRef(TEXT("print_samples"))>25);
            OK=OK && Traits.FindRef(TEXT("print_block_cm"))<1.5 && Traits.FindRef(TEXT("print_grip_gap"))<.045 &&
                Traits.FindRef(TEXT("print_left_cm"))<.285 && Traits.FindRef(TEXT("print_right_cm"))<.285;
            OK=OK && Traits.FindRef(TEXT("print_stow_cm"))<.32;
            Finish(OK,TEXT("Three hand-driven passes, wet transfer, two-hand peel and keepsake viewer"));return;
        }
    }
    if(Seconds>32.*Cuts+9.)Finish(false,TEXT("Print shop stalled"));
}
