#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverAtlas.h"
#include "RiverLaneShow.h"
#include "RiverSchool.h"
#include "RiverParade.h"
#include "RiverPool.h"
#include "RiverPress.h"
#include "RiverStrings.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

// Follow the actual strokes supplied to the map, including the long
// boulevard section at Silk Market. Use the same game actions as the
// keyboard. Never reset, set the actor transform, or force a win.
void ARiverProbe::StreetBook(float Dt)
{
    const int32 Page=Name.Contains(TEXT("Reed"))?17:Name.Contains(TEXT("Carp"))?18:Name.Contains(TEXT("Class"))?19:Name.Contains(TEXT("Paper"))?21:Name.Contains(TEXT("Crane"))?22:20;
    const ELaneGame Game=Page==17?ELaneGame::Wheel:Page==18?ELaneGame::Bait:Page==19?ELaneGame::Kick:Page==21?ELaneGame::Print:Page==22?ELaneGame::String:ELaneGame::Dance;
    const int32 Repeat=Page==21?3:Name.Contains(TEXT("Again"))?2:1;
    const FAtlasEntry E=FAtlasEntry::Find(*P,Page);
    const FVector Position=P->GetActorLocation();
    auto* F=P->Fair.Get();
    auto* C=P->GetController();
    auto Fail=[&](const TCHAR* Message)
    {
        Finish(false,FString::Printf(TEXT("Book %d at %s (waypoint %d): %s"),Page,*Position.ToCompactString(),TestCount,Message));
    };
    if(!C || !F || !E.bActive || E.Trail.Num()<2){Fail(TEXT("Missing guide"));return;}
    if(!Frame)
    {
        Last=Position;
        Trait(TEXT("page"),Page);
        Trait(TEXT("trail_points"),E.Trail.Num());
        if((E.bComplete && Page!=21) || FVector2D::Distance(FVector2D(Position),E.Trail[0]*100.)>47.)
        {Fail(TEXT("Not on Tea Road"));return;}
    }
    ++Frame;Seconds+=Dt;
    if(Seconds>129.f || P->Resets!=StartResets || P->Blocked)
    {Fail(TEXT("Time, recovery or blocked sweep"));return;}
    if(P->bTitle)return;
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverBones")))SampleBody(P->GetMesh(),Dt);
    if(Page==17 && F->bKnot)Peak(TEXT("petal_radians"),FMath::Abs(F->Flutter));
    const double Covered=FVector::Dist2D(Position,Last);
    if(Covered>91.){Fail(TEXT("Snapped away"));return;}
    Distance+=Covered;
    Last=Position;
    HaltTime+=Dt;
    auto To=[&](int32 Phase){HaltTime=0;Index=Phase;};
    const int32 Rounds=FMath::RoundToInt(Traits.FindRef(TEXT("completed_rounds")));
    auto View=[&](const TCHAR* Label){Snap(FString::Printf(TEXT("%s%d"),Label,Rounds+1));};
    switch(Index)
    {
    case 0:
        if(HaltTime>.84f)
        {
            P->ShowMap();SurveyFixture();
            for(int32 I=0;I<ARiverRunner::ChartPages-Page;++I)P->PreviousPlace();
            To(1);
        }
        return;
    case 1:
        if(P->ChartPage!=Page || !P->bMap){Fail(TEXT("Select page"));return;}
        if(HaltTime>.58f)
        {
            P->Use();
            To(2);
        }
        return;
    case 2:
        if(P->Bookmark!=Page){Fail(TEXT("Mark site"));return;}
        if(HaltTime>.49f)
        {
            Snap(TEXT("Trace"));
            To(3);
        }
        return;
    case 3:
        if(HaltTime>.33f)
        {
            P->ShowMap();
            TestCount=1;
            To(4);
        }
        return;
    case 4:
    {
        if(P->bMap || P->Mode!=ERunnerMove::Free || HaltTime>24.)
        {Fail(TEXT("Walk the route"));return;}
        const bool Final=TestCount==E.Trail.Num()-1;
        FVector2D D=E.Trail[TestCount]*100.-FVector2D(Position);
        const float Range=Final?111.f:32.f;
        if(D.Size()<=Range)
        {
            if(!Final)
            {
                Snap(FString::Printf(TEXT("Bend%d"),TestCount));
                ++TestCount;HaltTime=0.f;
            }
            else
            {
                Trait(TEXT("distance_walked_m"),Distance*.01);
                P->MoveFront(0.f);P->StrideOff();P->StrollOff();
                To(5);
            }
            return;
        }
        if(D.Size()>359.)P->StrideOn();else P->StrideOff();
        if(D.Size()<Range+69.)P->StrollOn();else P->StrollOff();
        const double Yaw=FMath::RadiansToDegrees(FMath::Atan2(D.Y,D.X));
        C->SetControlRotation(FMath::RInterpTo(P->GetControlRotation(),FRotator(-11.,Yaw,0.),Dt,13.f));
        P->MoveFront(FMath::Clamp(1.-FMath::Abs(FRotator::NormalizeAxis(P->GetControlRotation().Yaw-Yaw))/94.,0.,1.));
        return;
    }
    case 5:
        C->SetControlRotation(FMath::RInterpTo(P->GetControlRotation(),
            FRotator(-10.,(Page==19 || Page==21)?0.:Page==18?180.:-90.,0.),Dt,9.f));
        if(HaltTime>.788f)
        {
            if(F->Spot(*P)!=Game || P->Hint().IsEmpty()){Fail(TEXT("No prompt"));return;}
            View(TEXT("Found"));To(6);
        }
        return;
    case 6:
        if(HaltTime>.43f)
        {
            P->Use();
            if(F->Game!=Game || P->Mode!=ERunnerMove::Market){Fail(TEXT("Did not join"));return;}
            bSnapped=false;
            To(7);
        }
        return;
    case 7:
    {
        if(HaltTime>38.f){Fail(TEXT("No finish"));return;}
        if(P->Mode==ERunnerMove::Free)
        {
            const bool Finished=Page==21?F->Prints->Counted==Rounds+1 && F->Prints->Has(Rounds):E.bComplete;
            if(!Finished || F->Game!=ELaneGame::None || P->Bookmark!=Page)
            {Fail(TEXT("Lost completion or pin"));return;}
            To(8);
            return;
        }
        if(F->Game!=Game){Fail(TEXT("Left early"));return;}
        const double T=P->MoveTime-F->Opening;
        if(T>1.18 && !bSnapped){View(TEXT("Join"));bSnapped=true;}
        bool Tap=false;
        int32 Side=0;
        if(!F->bQuitting)
        {
            if(Page==17)Tap=F->Touches>0 && F->Touches<3 && !F->bQueued && P->MoveTime-F->TurnTime>.701f;
            if(Page==18)
            {
                auto& S=*F->Pool;
                Tap=S.bSent && !S.bQueued && S.Casts<3 && S.Clock-S.Since>.913;
                Side=S.Casts==1?1:-1;
            }
            if(Page==19)
            {
                auto& S=*F->School;
                Tap=S.To==4 && S.bJoined && !S.bTap && S.Meet-S.Age<.68;
                Side=S.Returns==1?1:S.Returns==0?0:-1;
            }
            if(Page==21)
            {
                auto& S=*F->Prints;
                if(S.bChoice && S.Design!=Rounds)
                {
                    P->MoveSide((S.Design+1)%3==Rounds?1.:-1.);
                    return;
                }
                P->MoveSide(0.);
                Tap=S.Waiting() && !S.bNext && T>1.68;
                if(S.bFiled && S.Play>=S.Finish && T>10.6)
                {
                    View(TEXT("Proof"));P->Use();return;
                }
            }
            if(Page==22)
            {
                auto& S=*F->Strings;
                const auto D=S.Float-S.Aim;
                const bool Steer=S.Playing() && !S.bMove && S.Flip<=0.;
                P->MoveFront(Steer && FMath::Abs(D.Y)>1.41?FMath::Sign(D.Y):0.);
                P->MoveSide(Steer && FMath::Abs(D.X)>1.85?FMath::Sign(D.X):0.);
                Tap=Steer && S.bAim && S.Round>1.105 && D.Size()<3.85;
                if(Tap)P->MoveFront(0.);
                if(S.bEnded && S.Finish>=1.086)
                {
                    if(S.Miss>0 || S.Score!=3 || S.Turns!=2 || S.Worst>.01){Fail(TEXT("Lost pearl"));return;}
                    View(TEXT("Pearls"));P->Use();return;
                }
            }
            if(Page==20)
            {
                auto& L=*F->Lion;
                Tap=L.Played<3 && !L.bQueued && T>.974 && P->MoveTime-L.Stroke>.57;
            }
        }
        if(Tap){P->MoveSide(Side);P->Spring();P->MoveSide(0.f);Trait(TEXT("taps"));}
        return;
    }
    case 8:
        if(HaltTime>.61f)
        {
            P->ShowMap();SurveyFixture(Page);To(9);
        }
        return;
    case 9:
        if(HaltTime>.719f)
        {
            if(!P->bMap || P->ChartPage!=Page || (!E.bComplete && Page!=21)){Fail(TEXT("Ledger"));return;}
            View(TEXT("Stamp"));
            To(10);
        }
        return;
    case 10:
        if(HaltTime>.613f)
        {
            P->ShowMap();Trait(TEXT("completed_rounds"));
            To(Rounds+1<Repeat?5:11);
        }
        return;
    default:
        if(HaltTime>.731f)
        {
            int32 Earned=Page==17?F->Presents:Page==18?F->Pool->Portions:Page==19?F->School->Victories:Page==21?F->Prints->Counted:Page==22?F->Strings->Ever:F->Lion->Invitations;
            Trait(TEXT("awards"),Earned);
            // One flower per child, not one per visit. Both visits must still
            // produce three physical spins and three bell strikes apiece.
            if(Page==17)
            {
                Trait(TEXT("reed_spins"),F->Spins);
                Trait(TEXT("reed_chimes"),F->Chimes);
                if(F->Spins!=3*Repeat || F->Chimes!=3*Repeat || Traits.FindRef(TEXT("petal_radians"))<.145){Fail(TEXT("Missed wheel"));return;}
            }
            if(P->bMap || P->Mode!=ERunnerMove::Free || !E.bComplete || Earned!=(Page==17?1:Repeat))
            {Fail(TEXT("Completion count"));return;}
            Finish(true,TEXT("Tea Road, pins, pedestrian route, activity and stamp"));
        }
    }
}
