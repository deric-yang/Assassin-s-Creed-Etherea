#include "RiverScroll.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverTraverse.h"
#include "Components/CapsuleComponent.h"

namespace
{
    const TCHAR* const Bridges[]={
        TEXT("内市门前索"),TEXT("绢市长桥"),TEXT("绢市飞索"),TEXT("街尾木桥"),
        TEXT("油巷西桥"),TEXT("油巷斜索"),TEXT("油巷短桥"),TEXT("油巷短索"),
        TEXT("油坊西索"),TEXT("油坊连桥"),TEXT("油坊东索"),TEXT("后院灯索"),
        TEXT("后院架木"),TEXT("茶行过街桥"),TEXT("茶行染坊索"),TEXT("虹桥街长索"),
        TEXT("前仓连桥"),TEXT("后仓长索"),TEXT("染坊东桥"),TEXT("染坊西索"),
        TEXT("绢市北桥"),TEXT("绢市南索"),TEXT("内市上层桥"),TEXT("油坊上层桥"),
        TEXT("后院牵索"),TEXT("后院曲桥"),TEXT("染坊接仓桥"),TEXT("后仓窄桥")};
    FString SkylightName(int32 Plot)
    {
        switch(Plot)
        {
        case 4:return TEXT("内市北铺");
        case 11:return TEXT("临河染坊");
        case 22:return TEXT("油巷瓷铺");
        case 32:return TEXT("虹桥街小铺");
        case 38:return TEXT("内市南铺");
        case 44:return TEXT("东岸染坊");
        case 49:return TEXT("茶行南铺");
        case 60:return TEXT("后院库房");
        case 75:return TEXT("村头瓦舍");
        default:return TEXT("街边小铺");
        }
    }
    FVector FeetOnChart(const ARiverRunner& R)
    {
        return (R.GetActorLocation()-FVector(0.,0.,R.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()))*.01;
    }
}

const TArray<FRiverScroll::FWalk>& FRiverScroll::Walks()
{
    // The bridge survey also drives the Blender geometry, floor tests,
    // collision ramps and footfalls. Do not place a second set by hand.
    static const TArray<FWalk> Paths=[]()
    {
        TArray<FWalk> Out;
        const auto Data=River::Read(TEXT("Lofts"));
        if(!Data)return Out;
        auto World=[](const TArray<TSharedPtr<FJsonValue>>& P,int32 J=0)
        {
            return FVector(P[J]->AsNumber(),P[J+1]->AsNumber(),P[J+2]->AsNumber());
        };
        auto Sample=[](FWalk& Path,const FVector& Q)
        {
            const auto Pin=Site(Q);
            if(!Path.Ink.IsEmpty())
            {
                const auto Since=Path.Ink.Last();
                const int32 N=FMath::Max(1,FMath::CeilToInt(FVector2D::Distance(Since,Pin)));
                for(int32 I=1;I<N;++I)Path.Districts|=1<<District(FMath::Lerp(Since,Pin,double(I)/N));
            }
            Path.Ink.Add(Pin);
            Path.Districts|=1<<District(Pin);
        };
        int32 I=0;
        for(const auto& Row:Data->GetArrayField(TEXT("walks")))
        {
            const auto Bridge=Row->AsObject();
            const auto& Knots=Bridge->GetArrayField(TEXT("points"));
            if(Knots.Num()<2){++I;continue;}
            auto& F=Out.AddDefaulted_GetRef();
            F.bCord=Bridge->GetBoolField(TEXT("rope"));
            F.Name=I<int32(UE_ARRAY_COUNT(Bridges))?Bridges[I]:(F.bCord?TEXT("檐间索"):TEXT("过街桥"));
            F.A=F.B=World(Knots[0]->AsArray());
            for(const auto& Knot:Knots)
            {
                const FVector Q=World(Knot->AsArray());
                F.Length+=FVector::Distance(Q,F.B);
                F.B=Q;
                Sample(F,Q);
            }
            ++I;
        }
        // The end of a path may be off-centre to miss a stall or a shared
        // threshold. Only the exit should use that lateral offset. Rebuild
        // the centre line from each plot's two outer rows of tile samples,
        // so the marker is clear of the projecting rafters at every scale.
        // In trusses.survey the outer rows are at -3.88 and +3.80 m in
        // shop space. CUT runs from -1.32 to +1.34 m. Interpolate in that
        // basis rather than treating the sample bounds as symmetric.
        constexpr double SkirtL=-3.88,SkirtR=3.80;
        constexpr double Across=((1.34-1.32)*.5-SkirtL)/(SkirtR-SkirtL);
        const auto& Tiles=Data->GetArrayField(TEXT("rows"));
        for(const auto& Hole:Data->GetArrayField(TEXT("pits")))
        {
            const auto& Raw=Hole->AsArray();
            auto& F=Out.AddDefaulted_GetRef();
            const int32 Plot=int32(Raw[0]->AsNumber());
            F.Name=SkylightName(Plot);
            F.A=World(Raw,1)-FVector(0.,0.,1.);
            F.B=World(Raw,4);
            const FVector Side=FVector::CrossProduct(FVector::UpVector,(F.B-F.A).GetSafeNormal2D());
            double Left=DBL_MAX,Right=-DBL_MAX;
            for(const auto& Row:Tiles)
            {
                const auto& Cells=Row->AsArray();
                if(int32(Cells[0]->AsNumber())!=Plot)continue;
                const double Y=FVector::DotProduct(World(Cells,1)-F.A,Side);
                Left=FMath::Min(Left,Y);
                Right=FMath::Max(Right,Y);
            }
            if(Left<Right)F.A+=Side*FMath::Lerp(Left,Right,Across);
            F.bOpening=true;
            Sample(F,F.A);
            Sample(F,F.B);
            F.Ink.SetNum(1);
        }
        return Out;
    }();
    return Paths;
}
bool FRiverScroll::CanTrace(int32 I)const
{
    return Walks().IsValidIndex(I) && Walks()[I].Seen(Clear);
}
int32 FRiverScroll::RoofHit()const
{
    if(!bOnPaper || Pointer.Y<92. || Pointer.Y>Now.Size.Y-92.)return INDEX_NONE;
    if(Pointer.X<448. && Pointer.Y>Now.Size.Y-447.)return INDEX_NONE;
    int32 Best=INDEX_NONE;
    double Gap=17.*17.;
    for(int32 I:Reachable)
    {
        const auto& Pen=Walks()[I].Ink;
        auto Last=Now.Paper(Pen[0]);
        for(const auto& Mark:Pen)
        {
            const auto A=Now.Paper(Mark);
            const auto D=A-Last;
            const auto Q=Last+D*FMath::Clamp((Pointer-Last).Dot(D)/FMath::Max(.00001,D.SizeSquared()),0.,1.);
            const double Dist=(Q-Pointer).SizeSquared();
            if(Dist<Gap){Gap=Dist;Best=I;}
            Last=A;
        }
    }
    return Best;
}
int32 FRiverScroll::NearestRoof(const ARiverRunner& R)const
{
    const auto Feet=FeetOnChart(R);
    int32 Which=INDEX_NONE;
    double Best=DBL_MAX;
    for(int32 I:Reachable)
    {
        const auto& Link=Walks()[I];
        const auto Q=Link.bOpening?Link.A:FMath::ClosestPointOnSegment(Feet,Link.A,Link.B);
        const double D=(Q-Feet).SizeSquared();
        if(D<Best){Which=I;Best=D;}
    }
    return Which;
}
void FRiverScroll::FocusOnRoof(int32 I)
{
    if(!bRoofPage || !CanTrace(I))return;
    FocusRoof=I;
    Goal.Zoom=FMath::Clamp(Goal.Zoom,2.96,4.6);
    Goal.Centre=Site(Walks()[I].Centre())-FVector2D(Goal.Size.X*.065,0.)/Goal.InkScale();
    Goal.Confine();
}
void FRiverScroll::StepRoof(int32 Direction)
{
    const int32 N=Reachable.Num();
    if(!N)return;
    int32 J=Reachable.IndexOfByKey(FocusRoof);
    FocusOnRoof(Reachable[(J+N+Direction)%N]);
}
void FRiverScroll::FlipRoof(ARiverRunner& R)
{
    if(!R.bMap || Leaf!=INDEX_NONE)return;
    Hover=0;HotRoof=INDEX_NONE;bDown=bDragging=false;
    bRoofPage=!bRoofPage;
    if(bRoofPage)
    {
        StreetView=Goal;
        Reachable.Reset();
        for(int32 I=0;I<Walks().Num();++I)
            if(CanTrace(I))Reachable.Add(I);
        FocusRoof=INDEX_NONE;
        if(Reachable.Num())FocusOnRoof(CanTrace(RoofPin)?RoofPin:NearestRoof(R));
    }
    else
    {
        const auto Size=Goal.Size;
        Goal=StreetView;
        Goal.Size=Size;
        Goal.Confine();
    }
}
void FRiverScroll::MarkRoof(ARiverRunner& R)
{
    if(!bRoofPage || !CanTrace(FocusRoof))return;
    if(RoofPin==FocusRoof){RoofPin=INDEX_NONE;return;}
    if(R.Traverse)R.Traverse->Wish.Follow=INDEX_NONE;
    R.Bookmark=0;
    RoofPin=FocusRoof;
    const auto& Path=Walks()[RoofPin];
    const auto Feet=FeetOnChart(R);
    RoofArrival=Path.bOpening || (Path.A-Feet).SizeSquared()<=(Path.B-Feet).SizeSquared()?Path.A:Path.B;
}
FAtlasEntry FRiverScroll::HighMark()const
{
    FAtlasEntry Mark;
    Mark.bActive=CanTrace(RoofPin);
    if(Mark.bActive)
    {
        Mark.Title=Walks()[RoofPin].Name;
        Mark.Destination=RoofArrival;
    }
    return Mark;
}
