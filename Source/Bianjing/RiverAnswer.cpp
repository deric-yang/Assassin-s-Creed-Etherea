#include "RiverParade.h"
#include "RiverMode.h"
#include "RiverLaneShow.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraTypes.h"

// A call is the rear shoe touching the next tread. The player answers after
// the call. Judge the command, then play out the actual wind-up before the
// drum sounds. A mistimed first stroke cannot be fixed by button mashing.
using FAnswer=FRiverTroupe::FGalleryDrum;
namespace
{
    constexpr double Window=1.01;
    constexpr double Raise=1.24;
    constexpr double StrikeDelay=FRiverLion::Strike;
    constexpr double LastEcho=3.62;
}

bool FAnswer::CanPlay(const ARiverRunner& P) const
{
    if(!Fair || !Hide || Active || !P.GetCharacterMovement()->IsMovingOnGround())return false;
    const FVector Here=P.GetActorLocation();
    return Here.Y>=Stance.Y-17. && Fair->Reachable(P,Stance,157.,.02) &&
        FVector::DotProduct(P.GetControlRotation().Vector(),(Stand-Here).GetSafeNormal2D())>.3;
}

void FAnswer::Begin(ARiverRunner& P)
{
    // Wait through the approach. The dancers never restart for a visitor.
    using FHall=FRiverTroupe;
    const double Earliest=Now+3.41;
    const double Local=Earliest*FHall::LeadSpeed+FHall::LeadOffset;
    int32 Cycle=FMath::FloorToInt(Local/FRiverLion::Run);
    constexpr double Down[]={FHall::FirstLanding,FHall::SecondLanding};
    int Found=0;
    while(Found<Passes)
    {
        for(const double Phase:Down)
        {
            const double Event=(Cycle*FRiverLion::Run+Phase-FHall::LeadOffset)/FHall::LeadSpeed;
            if(Found<Passes && Event>=Earliest)Landing[Found++]=Event;
        }
        ++Cycle;
    }
    Fair->Arrange(P,ELaneGame::Answer,Stance,-90.f,Landing[Passes-1]-Now+LastEcho);
    P.MoveDuration-=Fair->WalkTime;
    Stroke=Flash=Cheer=React=-100.;
    Front=Heard=Correct=Streak=Best=Perfect=0;
    for(auto& M:Marks)M=Waiting;
    Active=true;
    Locked=Left=Gift=Hit=false;
}

void FAnswer::Strike(ARiverRunner& P)
{
    if(!Running() || Locked || Fair->bQuitting || P.MoveTime<Fair->Opening+FRiverLion::Take ||
       P.MoveDuration-P.MoveTime<1.11 || Now-Stroke<FRiverLion::Stick)return;
    // A practice stroke is audible even before the lion springs.
    Stroke=Now;
    Left=!Left;
    Hit=false;
    if(Until()>Raise || Until()<-Window)return;
    Locked=true;
    const double Gap=Now-Landing[Front];
    Marks[Front]=Gap<-.148?Early:Gap>.504?Late:Gap>=-.043 && Gap<=.286?Clean:Good;
}

void FAnswer::Step(ARiverRunner& P,bool FeetDown,double Moment)
{
    Now=Moment;
    if(!Active)return;
    if(FeetDown && Running() && FMath::Abs(Until())<.24)React=Now;
    if(!Hit && Now-Stroke>=StrikeDelay && Stroke>=0.)
    {
        Hit=true;
        ++Heard;
        if(P.Sound)P.Sound->Theatre(TEXT("LionHide"),Stand+FVector(0,0,94.),Locked?.875f:.51f);
        if(Locked && !Fair->bQuitting && Running())
        {
            Flash=Now;
            if(Marks[Front]==Good || Marks[Front]==Clean)
            {
                if(Marks[Front]==Clean)++Perfect;
                ++Correct;
                Best=FMath::Max(Best,++Streak);
                Cheer=Now;
                if(P.Sound)P.Sound->Theatre(TEXT("LionClash"),Stand+FVector(0,-325,0),
                    Streak>=2?.364f:.231f);
            }
            else Streak=0;
        }
    }
    if(!Running() || Fair->bQuitting || Until()>-Window)return;
    if(!Locked)
    {
        Marks[Front]=Silent;
        Streak=0;
        Flash=Now;
    }
    else if(!Hit)return;
    Locked=false;
    if(++Front!=Passes)return;
    ++Rounds;
    if(Correct<3)return;
    Cheer=Now;
    if(P.Eaves && P.Eaves->Journal.bReady && !P.Eaves->Journal.Satchel.Contains(TEXT("Overstep")) &&
        P.Eaves->Journal.Reward(*P.Eaves,TEXT("Overstep")))
    {
        P.Eaves->Journal.Persist();
        Gift=true;
    }
}

void FAnswer::Withdraw(ARiverRunner& P)
{
    if(!Active || Fair->bQuitting)return;
    Fair->bQuitting=true;
    Fair->EndClock=P.MoveTime;
    const double Lift=FMath::Clamp(double(P.MoveTime-Fair->Opening),0.,FRiverLion::Take);
    const double FinishStroke=FMath::Clamp(Stroke+FRiverLion::Stick-Now,0.,FRiverLion::Stick);
    P.MoveDuration=FMath::Min(P.MoveDuration,P.MoveTime+float(FMath::Max(.71,Lift+FinishStroke+.061)));
}

void FAnswer::Finish(ARiverRunner& P,bool Failed)
{
    for(int32 Side=0;Side<2;++Side)Batons[Side].Fetch(P.GetMesh(),Side,false);
    if(!Failed && !Fair->bQuitting && Front==Passes)
    {
        if(Gift)P.SetNote(TEXT("鼓点合了！小师傅送来一只「两人一心狮」。"),3.61f);
        else if(Correct==Passes)P.SetNote(TEXT("四桩都稳了！楼上楼下都跟着喝彩。"),3.21f);
        else if(Correct==3)P.SetNote(TEXT("三声接得好。下回试试一声也不落？"),3.21f);
        else P.SetNote(TEXT("看红狮落桩，等鼓面亮起「击」字再敲。"),3.21f);
    }
    Active=false;
}

void FAnswer::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    const double Held=FMath::Min(double(P.MoveTime-Fair->Opening),double(P.MoveDuration-P.MoveTime));
    if(Held<FRiverLion::Take)M.Pose("TakeSticks",Dt,0.,.094f,float(FMath::Clamp(Held/FRiverLion::Take,0.,1.)));
    else if(Now-Stroke<FRiverLion::Stick)
        M.Pose(Left?"BeatL":"BeatR",Dt,0.,.04f,float((Now-Stroke)/FRiverLion::Stick));
    else M.Pose("BeatHold",Dt,0.,.075f,.515f);
    for(int32 I=0;I<2;++I)Batons[I].Fetch(P.GetMesh(),I,Held>=34./60.);
    const auto& Lion=Fair->Troupe->Pair[0].Rig;
    const bool Performing=Held>=FRiverLion::Take;
    M.Look(Performing?Lion.Origin.GetLocation()+FVector(0.,-67.,129.):Stand+FVector(0.,0.,94.),
        Performing?.813f:.28f,Dt);
}

void FAnswer::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    const FVector Centre=Fair->Troupe->Pair[0].Rig.Origin.GetLocation();
    // The last landing clears the post and both edge treads stay
    // inside the uprights. See Tools/gallery_window.py for the rail
    // and the lower edge of the retensioned pennants.
    const double Shift=FMath::Clamp((Centre.X-10480.)*.059,-38.,38.);
    const FVector Eye=Stance+FVector(101.,101.,123.65);
    const FVector Target(10465.+Shift,14630.,45.);
    Fair->Cut(P,Out,Eye,Target,71.f,1.6f,1.14f);
}

FString FAnswer::Prompt(const ARiverRunner& P) const
{
    if(P.Mode==ERunnerMove::Free)return TEXT("E　登鼓位，给高桩狮接鼓");
    if(Fair->bQuitting || P.MoveDuration-P.MoveTime<1.12f)return FString();
    if(Front==Passes)return TEXT("E　放下鼓槌");
    return TEXT("红狮落桩，圈合时按空格　　 E　放下鼓槌");
}

const TCHAR* FAnswer::Advice() const
{
    if(Front==Passes)return Perfect==Passes?TEXT("四响同心"):Correct>=3?TEXT("合拍了！"):TEXT("再试一回");
    const int LastMark=Locked && Hit?Front:Front-1;
    if(LastMark>=0 && ((Locked && Hit) || (!Locked && Now-Flash<1.71 && Until()>1.42)))
    {
        switch(Marks[LastMark])
        {
            case Early:return TEXT("早了，再等一等");
            case Late:return TEXT("迟了半拍");
            case Silent:return TEXT("这一声落空了");
            case Good:return TEXT("接住了");
            case Clean:return Streak>=2?TEXT("声声相应"):TEXT("正合拍");
            default:break;
        }
    }
    if(Locked)return TEXT("起槌");
    if(Until()<-.51)return TEXT("收槌");
    if(Now-React<=.51 || Until()<=.075)return TEXT("击鼓");
    if(Until()<=.73)return TEXT("等圈合");
    if(Until()<=2.15)return TEXT("准备");
    return Front?TEXT("再看下一桩"):TEXT("四次落桩，接住三回");
}
