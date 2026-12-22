#include "RiverScroll.h"
#include "RiverAtlas.h"
#include "RiverTraverse.h"
#include "RiverMode.h"
#include "RiverLaneShow.h"
#include "RiverPress.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

namespace
{
    void Bounds(FRiverScroll::FView& F,const APlayerController& PC)
    {
        int32 X=0,Y=0;PC.GetViewportSize(X,Y);
        if(X>1 && Y>1)F.Size=FVector2D(X,Y)/FMath::Min(X/1600.,Y/900.);
    }
    APlayerController* Owner(const ARiverRunner& R){return Cast<APlayerController>(R.GetController());}
}
FString FRiverScroll::Stamp(int32 Page)
{
    static const TCHAR* const Stamps[]={TEXT("汴"),TEXT("马"),TEXT("茶"),TEXT("灯"),TEXT("廊"),TEXT("门"),TEXT("言"),TEXT("渡"),TEXT("鸢"),
        TEXT("染"),TEXT("戏"),TEXT("鞠"),TEXT("影"),TEXT("钟"),TEXT("翠"),TEXT("漕"),TEXT("市"),
        TEXT("风"),TEXT("鲤"),TEXT("童"),TEXT("狮"),TEXT("笺"),TEXT("鹤"),TEXT("愿"),TEXT("月"),TEXT("潮"),TEXT("云"),TEXT("章"),
        TEXT("阁"),TEXT("风"),TEXT("学"),TEXT("镜"),TEXT("卦"),TEXT("殿"),TEXT("佛"),TEXT("钟"),TEXT("经"),TEXT("绡"),
        TEXT("泉"),TEXT("香"),TEXT("轮"),TEXT("鹤"),TEXT("拓"),TEXT("药"),TEXT("墨"),TEXT("瓷"),TEXT("瓯"),TEXT("影")};
    static_assert(UE_ARRAY_COUNT(Stamps)==ARiverRunner::ChartPages);
    return Stamps[FMath::Clamp(Page,0,int(UE_ARRAY_COUNT(Stamps))-1)];
}
void FRiverScroll::FView::Confine()
{
    const FVector2D Half=Size/(2.*InkScale());
    const FVector2D MaxOffset(FMath::Max(0.,Width*.5-Half.X),FMath::Max(0.,Height*.5-Half.Y));
    Centre.X=Width*.5+FMath::Clamp(Centre.X-Width*.5,-MaxOffset.X,MaxOffset.X);
    Centre.Y=Height*.5+FMath::Clamp(Centre.Y-Height*.5,-MaxOffset.Y,MaxOffset.Y);
}
void FRiverScroll::Open(ARiverRunner& R)
{
    Now=Goal=FView();
    bDown=bDragging=bOnPaper=false;
    OpenTime=TurnTime=0;Hover=Shown=0;
    if(auto* PC=Owner(R))
    {
        Bounds(Now,*PC);Goal=Now;
        if(PC->IsLocalController() && !GUsingNullRHI)
        {
            PC->SetShowMouseCursor(true);
            FInputModeGameAndUI Mode;
            Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
            Mode.SetHideCursorDuringCapture(false);
            PC->SetInputMode(Mode);
        }
    }
    Pointer=Now.Size*.5;
    Arrange(R,Unveiled(R));
    Turn(R,R.ChartPage,false);
}
void FRiverScroll::Close(ARiverRunner& R)
{
    R.bMap=false;
    Leaf=INDEX_NONE;
    bDown=bDragging=bOnPaper=false;
    auto* PC=Owner(R);
    if(PC && PC->IsLocalController() && !GUsingNullRHI)
    {
        PC->SetShowMouseCursor(false);
        PC->SetInputMode(FInputModeGameOnly());
    }
}
void FRiverScroll::ZoomBy(double Ratio,const FVector2D& At)
{
    if(Leaf!=INDEX_NONE)return;
    FVector2D Anchor=Goal.Unroll(At);
    Goal.Zoom=FMath::Clamp(Goal.Zoom*Ratio,1.,2.66);
    Goal.Centre+=Anchor-Goal.Unroll(At);
    Goal.Confine();
}
void FRiverScroll::Turn(ARiverRunner& R,int32 Page,bool bAnimate)
{
    Leaf=INDEX_NONE;
    const int32 K=(Page+ARiverRunner::ChartPages)%ARiverRunner::ChartPages;
    Shown=R.ChartPage=CanShow(K)?K:0;
    TurnTime=0.;
    if(!Shown)
    {
        Goal.Zoom=1.;
        Goal.Centre={Width*.5,Height*.5};
    }
    else
    {
        Goal.Zoom=FMath::Clamp(Goal.Zoom,1.48,2.66);
        Goal.Centre=Landmark(R,Shown)-FVector2D(Goal.Size.X*.07,-Goal.Size.Y*.014)/Goal.InkScale();
    }
    Goal.Confine();
    if(!bAnimate)Now=Goal;
}
void FRiverScroll::Toggle(ARiverRunner& R)
{
    Goal.Zoom=Goal.Zoom>1.02?1.:1.95;
    Goal.Centre=R.ChartPage?Landmark(R,R.ChartPage):Traveller(R);
    Goal.Confine();
}
FBox2D FRiverScroll::Margin(const ARiverRunner& R) const
{
    // Keep a quiet margin for the reader. Pick a corner which leaves the
    // traveller, the chosen building and as many other seals as possible free.
    const bool bDetail=R.ChartPage>0;
    const FVector2D Extent(bDetail?395.:420.,bDetail?351.:180.);
    const FVector2D Actor=Now.Paper(Traveller(R));
    double Best=DBL_MAX;
    FBox2D Result(ForceInit);
    for(int J=0;J<4;++J)
    {
        const bool bRight=(J&1)!=0,bHigh=J>=2;
        const FVector2D TL(bRight?Now.Size.X-Extent.X-41.:41.,bHigh?116.:Now.Size.Y-101.-Extent.Y);
        const FBox2D Candidate(TL,TL+Extent);
        const auto Protected=Candidate.ExpandBy(34.);
        // On the overview an uncovered seal always wins over typography.
        double Score=(bRight?.38:0.)+(bHigh?(bDetail?5.65:.42):0.);
        if(Protected.IsInside(Actor))Score+=200.;
        for(int32 I=1;I<ARiverRunner::ChartPages;++I)
        {
            if(!CanShow(I))continue;
            const auto A=Now.Paper(Landmark(R,I));
            if(Protected.IsInside(A))Score+=R.ChartPage==I?400.:R.Bookmark==I?9.:1.;
            if(R.ChartPage==I && Candidate.ExpandBy(104.).IsInside(A))Score+=6.;
        }
        if(Score<Best){Result=Candidate;Best=Score;}
        if(Best==0.)break;
    }
    return Result;
}
int32 FRiverScroll::Hit(const ARiverRunner& R)const
{
    if(!bOnPaper || Pointer.Y<83 || Pointer.Y>Now.Size.Y-84)return 0;
    const auto Box=Margin(R).ExpandBy(22.);
    int32 Best=0;
    double D=26.;
    for(int32 I=1;I<ARiverRunner::ChartPages;++I)
    {
        if(!CanShow(I))continue;
        const auto A=Now.Paper(Landmark(R,I));
        if(Box.IsInside(A) && R.ChartPage!=I)continue;
        double Dist=FVector2D::Distance(A,Pointer);
        if(Dist<D){D=Dist;Best=I;}
    }
    return Best;
}
void FRiverScroll::Touch(ARiverRunner& R,bool bPress)
{
    if(Leaf!=INDEX_NONE)return;
    if(!R.bMap)return;
    if(bPress)
    {
        bDown=true;bDragging=false;
        DownAt=Pointer;OriginAt=Now.Centre;
        return;
    }
    if(!bDown)return;
    if(!bDragging && bOnPaper)
    {
        const int32 Page=Hit(R);
        if(Page && Page==Shown)R.Use();
        else if(Page)Turn(R,Page);
        else if(Shown)Turn(R,0);
    }
    bDown=bDragging=false;
}
void FRiverScroll::Pan(ARiverRunner& R,float Dt)
{
    auto* PC=Owner(R);
    if(!PC)return;
    if(Shown!=R.ChartPage)Turn(R,R.ChartPage);
    OpenTime+=Dt;TurnTime+=Dt;
    Bounds(Now,*PC);Goal.Size=Now.Size;
    if(Leaf!=INDEX_NONE)return;
    int32 W=0,H=0;
    float MX=0,MY=0;
    PC->GetViewportSize(W,H);
    bOnPaper=!GUsingNullRHI && W>0 && H>0 && PC->GetMousePosition(MX,MY) && MX>=0. && MX<W && MY>=0. && MY<H;
    if(bOnPaper)
    {
        Pointer=FVector2D(MX*Now.Size.X/W,MY*Now.Size.Y/H);
        const FVector2D PanDelta=DownAt-Pointer;
        if(bDown && (bDragging || PanDelta.Size()>5.))
        {
            if(!bDragging)
            {
                bDragging=true;Goal.Zoom=Now.Zoom;
            }
            Goal.Centre=OriginAt+PanDelta/Goal.InkScale();
            Goal.Confine();Now=Goal;
        }
    }
    if(bDown && !PC->IsInputKeyDown(EKeys::LeftMouseButton))bDown=bDragging=false;
    auto Press=[&](const FKey& K){return PC->IsInputKeyDown(K)?1.:0.;};
    FVector2D Drive(Press(EKeys::D)-Press(EKeys::A)+PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX),
            Press(EKeys::S)-Press(EKeys::W)-PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY));
    if(!bDown && Drive.Size()>.19)
    {
        Goal.Zoom=FMath::Max(1.24,Goal.Zoom);
        Goal.Centre+=Drive.GetSafeNormal()*(712.*FMath::Min(double(Dt),.1)/Goal.InkScale());
    }
    Goal.Confine();
    const double F=1.-FMath::Exp(-14.*Dt);
    Now.Zoom=FMath::Lerp(Now.Zoom,Goal.Zoom,F);
    Now.Centre=FMath::Lerp(Now.Centre,Goal.Centre,F);
    Now.Confine();
    Hover=bDragging?0:Hit(R);
}

void FRiverScroll::Prints(ARiverRunner& R,int32 Direction,bool bLetters)
{
    if(!R.bMap)return;
    bDown=bDragging=false;
    if(!Direction && Leaf!=INDEX_NONE)
    {
        Leaf=INDEX_NONE;
        TurnTime=0.;
        return;
    }
    if(R.Traverse && (bLetters || (R.ChartPage==FRiverWish::Chart && Leaf==INDEX_NONE) || Leaf>=FRiverWish::FirstLeaf))
    {
        const auto& Book=R.Traverse->Wish;
        if(!Book.ReadCount())return;
        int32 I=Direction?Leaf-FRiverWish::FirstLeaf:Book.LastRead;
        if(!Direction && !Book.HasRead(I)){I=-1;Direction=1;}
        if(Direction)
            for(int32 K=0;K<FRiverWish::Count;++K)
            {
                I=(I+FRiverWish::Count+Direction)%FRiverWish::Count;
                if(Book.HasRead(I))break;
            }
        Leaf=FRiverWish::FirstLeaf+I;
        TurnTime=0.;
        return;
    }
    auto* Shop=R.Fair?R.Fair->Prints.Get():nullptr;
    if(!Shop || !Shop->Count())
    {
        Turn(R,21);
        return;
    }
    if(Direction==0)
    {
        Leaf=Shop->Design;
        if(!Shop->Has(Leaf))
        {
            Leaf=0;
            while(Leaf<2 && !Shop->Has(Leaf))++Leaf;
        }
    }
    else
    {
        for(int32 I=0;I<3;++I)
        {
            Leaf=(Leaf+3+Direction)%3;
            if(Shop->Has(Leaf))break;
        }
    }
    TurnTime=0.;
}

void ARiverRunner::ReadLetters()
{
    if(!bMap || !Traverse || !Traverse->Wish.ReadCount())return;
    if(Scroll.Leaf>=0 && Scroll.Leaf<FRiverWish::FirstLeaf)Scroll.Prints(*this);
    Scroll.Prints(*this,0,true);
}

void ARiverRunner::ShowMap()
{
    if(bFraming || !CanLook())return;
    bHelp=bQuitConfirm=bLeaning=false;
    if(bMap)Scroll.Close(*this);
    else
    {
        bMap=true;
        Scroll.Open(*this);
    }
}
void ARiverRunner::ShowHelp()
{
    if(bFraming || !CanLook())return;
    if(bMap)Scroll.Close(*this);
    bLeaning=bQuitConfirm=false;
    bHelp=!bHelp;
}
void ARiverRunner::ClearUI()
{
    if(bFraming){bOverlay=!bOverlay;return;}
    if(bMap){if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this);else Scroll.Toggle(*this);return;}
    bHelp=false;bClear=!bClear;
}
void ARiverRunner::Recenter()
{
    if(bMap)Scroll.Turn(*this,0);
    else if(!bHelp)ResetToQuay();
}
void ARiverRunner::PreviousPlace(){if(bMap){if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this,-1);else Scroll.Turn(*this,Scroll.Adjacent(ChartPage,-1));}}
void ARiverRunner::NextPlace(){if(bMap){if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this,1);else Scroll.Turn(*this,Scroll.Adjacent(ChartPage,1));}}
