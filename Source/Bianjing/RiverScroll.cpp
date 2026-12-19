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
    constexpr double Columns[]={-96,-56,-40,-25,-16,0,16,33,49,58,84,114,177};
    struct FBank
    {
        double Y;
        FVector2D Art[UE_ARRAY_COUNT(Columns)];
    };
    // The diagonal of the eastern wall is unbroken from the reed bridge
    // to the pottery kilns. West of the river the houses step uphill faster.
    const FBank Rows[]={
        {-112,{{18,12},{180,16},{297,17},{395,24},{526,17},{610,14},{710,23},{859,23},{989,18},{1032,19},{1176,22},{1389,21},{1656,25}}},
        {-62, {{18,110},{202,93},{311,121},{398,96},{491,93},{597,97},{705,98},{841,205},{982,155},{1073,141},{1219,146},{1439,152},{1656,111}}},
        {-34, {{19,232},{233,175},{350,219},{408,227},{464,232},{565,242},{686,248},{868,320},{1045,279},{1113,275},{1277,253},{1486,240},{1657,226}}},
        {-12, {{19,349},{166,316},{282,311},{366,344},{415,351},{554,350},{725,362},{895,385},{1054,361},{1154,366},{1314,375},{1516,349},{1658,350}}},
        {0,   {{18,464},{143,427},{231,426},{344,439},{409,436},{556,402},{712,430},{929,439},{1119,442},{1207,461},{1333,430},{1527,428},{1657,440}}},
        {13,  {{18,587},{112,564},{171,587},{251,576},{393,542},{559,548},{753,537},{974,530},{1141,549},{1236,557},{1352,557},{1536,562},{1657,555}}},
        {31,  {{18,765},{188,766},{274,692},{371,663},{450,669},{600,675},{812,646},{1017,635},{1161,631},{1251,639},{1388,634},{1545,629},{1655,636}}},
        {51,  {{18,853},{209,835},{343,788},{431,758},{500,775},{664,791},{917,787},{1077,750},{1208,747},{1304,732},{1419,769},{1537,751},{1655,749}}},
        {112, {{18,920},{244,916},{392,916},{476,913},{565,918},{793,915},{1076,913},{1178,914},{1266,913},{1336,912},{1468,915},{1587,913},{1655,912}}}
    };
    FVector2D Across(const FBank& Row,double X)
    {
        int I=1;
        while(I<UE_ARRAY_COUNT(Columns)-1 && X>Columns[I])++I;
        return FMath::Lerp(Row.Art[I-1],Row.Art[I],FMath::Clamp((X-Columns[I-1])/(Columns[I]-Columns[I-1]),0.,1.));
    }
    void Bounds(FRiverScroll::FView& F,const APlayerController& PC)
    {
        int32 X=0,Y=0;PC.GetViewportSize(X,Y);
        if(X>1 && Y>1)F.Size=FVector2D(X,Y)/FMath::Min(X/1600.,Y/900.);
    }
    APlayerController* Owner(const ARiverRunner& R){return Cast<APlayerController>(R.GetController());}
}
FVector2D FRiverScroll::Site(const FVector2D& World)
{
    // The long west garden occupies the painted foothill. Fan out the two
    // shorter outskirts lanes without moving marks within the central streets.
    const double X=World.X<-72.?-72.+(World.X+72.)*.258:World.X;
    const double Y=World.Y< -62.?-62.+(World.Y+62.)*.631:
        World.Y>51.?51.+(World.Y-51.)*.839:World.Y;
    int I=1;
    while(I<UE_ARRAY_COUNT(Rows)-1 && Y>Rows[I].Y)++I;
    const double Blend=FMath::Clamp((Y-Rows[I-1].Y)/(Rows[I].Y-Rows[I-1].Y),0.,1.);
    return FMath::Lerp(Across(Rows[I-1],X),Across(Rows[I],X),Blend);
}
FVector2D FRiverScroll::Landmark(const ARiverRunner& R,int32 Page)
{
    // In dense yards the stamp sits over the actual building, while the
    // route and the player's silhouette end at the threshold below it.
    switch(Page)
    {
    case 1:return {208,159};
    case 2:return {221,569};
    case 4:return {358,214};
    case 5:return {1187,355};
    case 8:return R.Swallow==ESwallow::Missing?FVector2D(283,309):FVector2D(289,202);
    case 9:return FAtlasEntry::Find(R,9).bComplete?FVector2D(147,614):FVector2D(206,760);
    case 10:return {862,205};
    case 11:return {975,348};
    case 12:return {825,327};
    case 13:return {1045,216};
    case 14:return {677,803};
    case 15:return {566,408};
    case 16:return {1543,592};
    case 17:return {283,361};
    case 18:return {660,276};
    case 19:return {750,259};
    case 20:return {1391,375};
    case 21:return {792,527};
    case 22:return {1500,361};
    case 24:return {340,115};
    case 25:return {1512,817};
    case 26:return {61,344};
    default:break;
    }
    const FAtlasEntry E=FAtlasEntry::Find(R,Page);
    if(!E.bActive && Page==3)return {431,580};
    if(!E.bActive && Page==6)return {346,425};
    const auto Point=Site(E.Destination);
    if(Page==6 || Page==FRiverWish::Chart)
    {
        // Near a floating letter or a speaker the seal needs a leader
        // clear of the traveller's ring. Choose the light first, then
        // place the travelling speaker against that fixed result.
        const auto Origin=Site(R.GetActorLocation()*.01);
        FVector2D Best=Point;
        double Nearest=DBL_MAX;
        TArray<FVector2D,TInlineAllocator<ARiverRunner::ChartPages>> Occupied;
        for(int32 J=1;J<ARiverRunner::ChartPages;++J)
            if(J!=6 && J!=Page)Occupied.Add(Landmark(R,J));
        for(int K=-1;K<32;++K)
        {
            const double Angle=K*2.399963;
            const FVector2D Candidate=K<0?Point:Point+FVector2D(FMath::Cos(Angle),FMath::Sin(Angle))*(K<16?56.:87.);
            const double Penalty=FMath::Max(0.,58.-FVector2D::Distance(Origin,Candidate));
            double Cost=Penalty*16.+FVector2D::Distance(Point,Candidate)+K*.19;
            if(Candidate.X<44 || Candidate.Y<106 || Candidate.X>Width-44 || Candidate.Y>Height-114)Cost+=600;
            for(const FVector2D& Neighbour:Occupied)
                Cost+=9.*FMath::Max(0.,47.-FVector2D::Distance(Neighbour,Candidate));
            if(Cost<Nearest){Best=Candidate;Nearest=Cost;}
            if(Cost<0.)break;
        }
        return Best;
    }
    return Point;
}
FString FRiverScroll::Stamp(int32 Page)
{
    static const TCHAR* const Stamps[]={TEXT("汴"),TEXT("马"),TEXT("茶"),TEXT("灯"),TEXT("廊"),TEXT("门"),TEXT("言"),TEXT("渡"),TEXT("鸢"),
        TEXT("染"),TEXT("戏"),TEXT("鞠"),TEXT("影"),TEXT("钟"),TEXT("翠"),TEXT("漕"),TEXT("市"),
        TEXT("风"),TEXT("鲤"),TEXT("童"),TEXT("狮"),TEXT("笺"),TEXT("鹤"),TEXT("愿"),TEXT("月"),TEXT("潮"),TEXT("云")};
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
    Shown=R.ChartPage=(Page+ARiverRunner::ChartPages)%ARiverRunner::ChartPages;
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
    Goal.Centre=R.ChartPage?Landmark(R,R.ChartPage):Site(R.GetActorLocation()*.01);
    Goal.Confine();
}
FBox2D FRiverScroll::Margin(const ARiverRunner& R) const
{
    // Keep a quiet margin for the reader. Pick a corner which leaves the
    // traveller, the chosen building and as many other seals as possible free.
    const bool bDetail=R.ChartPage>0;
    const FVector2D Extent(bDetail?395.:420.,bDetail?351.:180.);
    const FVector2D Actor=Now.Paper(Site(R.GetActorLocation()*.01));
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

void FRiverScroll::Prints(ARiverRunner& R,int32 Direction)
{
    if(!R.bMap)return;
    bDown=bDragging=false;
    if(!Direction && Leaf!=INDEX_NONE)
    {
        Leaf=INDEX_NONE;
        TurnTime=0.;
        return;
    }
    if((R.ChartPage==FRiverWish::Chart || Leaf>=FRiverWish::FirstLeaf) && R.Traverse)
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
void ARiverRunner::PreviousPlace(){if(bMap){if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this,-1);else Scroll.Turn(*this,ChartPage-1);}}
void ARiverRunner::NextPlace(){if(bMap){if(Scroll.Leaf!=INDEX_NONE)Scroll.Prints(*this,1);else Scroll.Turn(*this,ChartPage+1);}}
