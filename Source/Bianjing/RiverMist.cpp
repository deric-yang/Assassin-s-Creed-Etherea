#include "RiverScroll.h"
#include "RiverMode.h"
#include "RiverSurvey.h"
#include "RiverWatch.h"
#include "RiverVotive.h"
#include "RiverEaves.h"
#include "RiverTraverse.h"
#include "Components/CapsuleComponent.h"

// At the taller courts the top of a tower and the foot of its steps project
// several streets apart. Sample the court at both levels. All the seeds are
// metre positions on the same L_Bian survey, never artist-assigned pixels.
namespace
{
    constexpr int32 Outlooks[]={5,13,24,25,26,27,28,29,48,49};
    static_assert(UE_ARRAY_COUNT(Outlooks)==FRiverScroll::Views);
    struct FSeed
    {
        FVector2D XY;
        int32 Bank;
        FSeed(int32 Region,double X,double Y,double Z=0.):XY(FRiverScroll::Site(FVector(X,Y,Z))),Bank(Region){}
    };
    const TArray<FSeed>& Banks()
    {
        static const TArray<FSeed> Sites={
            {0,47,0,10.6},{0,0,0,4.2},{0,19,4},{0,42,33},{0,89,0},{0,72,25},{0,115,16},
            {1,31,-29,13.64},{1,26,-62},{1,78,-57},{1,106,-71},{1,7,-32},
            {2,-37,-121,34},{2,-37,-119},{2,-28,-75},{2,-10,-57},{2,-43,-84},
            {3,105,103,34},{3,108,106},{3,102,58},{3,56,76},{3,13,62},{3,86,96},
            {4,-153,-9,34},{4,-151,-8},{4,-105,-10},{4,-86,7},{4,-114,27},
            {5,-163,-133,56},{5,-163,-133,22},{5,-120,-135,16},{5,-110,-82,9},
            {5,-155,-50,7},{5,-116,-50,3},{5,-163,-93,15},{5,-105,-46,3},{5,-101,-83.5,9.2},
            {6,-91,-112,8},{6,-72,-130,1.25},{6,-62,-112},{6,-87,-134},{6,-72,-96},
            {7,-28,21,9},{7,-31,1},{7,-43,-34,7},{7,-56,-30,5.4},{7,-53,28},{7,-17,-19},
            {7,-16,35},{7,-37,56},
            {8,-28,-180,7.44},{8,-15,-190},{8,24,-148},{8,-83,-211},
            {8,-158,-213},{8,94,-185},{8,161,-185},{8,-121,-235},{8,-11,-156},
            {9,28,180,7.44},{9,15,190},{9,-26,143},{9,-144,179},
            {9,-82,181},{9,115,190},{9,160,192},{9,30,143},{9,-18,119},{9,54,151},{9,94,142},{9,127,145}
        };
        return Sites;
    }
    struct FDistances
    {
        float Ranges[FRiverScroll::Views];
        explicit FDistances(FVector2D A)
        {
            for(float& D:Ranges)D=1.e12f;
            for(const FSeed& P:Banks())
            {
                const FVector2D D=A-P.XY;
                Ranges[P.Bank]=FMath::Min(Ranges[P.Bank],float(D.X*D.X+1.68*D.Y*D.Y));
            }
        }
        float Cover(int32 Mask)const
        {
            if(!Mask)return 1.f;
            if(Mask==FRiverScroll::All)return 0.f;
            float In=1.e12f,Out=1.e12f;
            for(int32 K=0;K<FRiverScroll::Views;++K)
            {
                float& Near=(Mask & (1<<K))?In:Out;
                Near=FMath::Min(Near,Ranges[K]);
            }
            return FMath::SmoothStep(-42.f,44.f,FMath::Sqrt(In)-FMath::Sqrt(Out));
        }
    };
}
FVector2D FRiverScroll::Site(const FVector& World)
{
    // Keep orthographic survey coordinates for the original proof. Fit the
    // finished ink locally so roads, mist, needle and landmarks move together.
    FVector2D At=River::Survey::Paper(World)*FVector2D(Width,Height);
    struct FRegistration { double X,Y,A,B,U,V; };
    static constexpr FRegistration Centres[]={
#include "RiverInkRegister.inl"
    };
    for(const FRegistration& C:Centres)
    {
        const double T=1.-FMath::Square((World.X-C.X)/C.A)-FMath::Square((World.Y-C.Y)/C.B);
        if(T>0.)At+=FVector2D(C.U,C.V)*(T*T*T);
    }
    return At;
}
FVector2D FRiverScroll::Traveller(const ARiverRunner& R)
{
    const FVector Feet=R.GetActorLocation()-FVector(0.,0.,R.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    return Site(Feet*.01);
}
int32 FRiverScroll::Vista(int32 Index)
{
    return Index>=0 && Index<Views?Outlooks[Index]:INDEX_NONE;
}
int32 FRiverScroll::ViewIndex(int32 Page)
{
    for(int32 I=0;I<Views;++I)if(Outlooks[I]==Page)return I;
    return INDEX_NONE;
}
int32 FRiverScroll::Unveiled(const ARiverRunner& R)
{
    int32 Bits=R.bSurveyed?1:0;
    if(R.Lookout && R.Lookout->Signalled())Bits|=2;
    if(R.Votive)for(int32 I=0;I<4;++I)if(R.Votive->Has(I))Bits|=4<<I;
    if(R.Eaves && R.Eaves->bBench)Bits|=64;
    if(R.Eaves && R.Eaves->bWillow)Bits|=128;
    if(R.Eaves && R.Eaves->bUpstream)Bits|=256;
    if(R.Eaves && R.Eaves->bFisheries)Bits|=512;
    return Bits;
}
int32 FRiverScroll::District(FVector2D Place)
{
    const FDistances D(Place);
    int32 Best=0;
    for(int32 I=1;I<Views;++I)if(D.Ranges[I]<D.Ranges[Best])Best=I;
    return Best;
}
int32 FRiverScroll::Adjacent(int32 From,int32 Step)const
{
    const int32 Count=ARiverRunner::ChartPages;
    for(int32 J=1;J<Count;++J)
    {
        const int32 Page=(From+Step*J+Count)%Count;
        if(CanShow(Page))return Page;
    }
    return 0;
}
void FRiverScroll::LayMist()
{
    Clouds.Reset();
    if((!Clear && !Prior) || Prior==All)return;
    Clouds.Reserve((U+1)*(V+1));
    for(int32 Y=0;Y<=V;++Y)for(int32 X=0;X<=U;++X)
    {
        const FVector2D A(X*Width/U,Y*Height/V);
        const auto Noise=[&](double F){return FMath::PerlinNoise2D(FVector2D(A.X*F,A.Y*F*2.5));};
        const float H=Noise(.0051)*26.f+Noise(.0183)*7.f;
        const float G=Noise(.0077)*19.f+Noise(.0264)*6.f;
        const FDistances D(A+FVector2D(G,H));
        float Delay=1.f;
        for(int32 I=0;I<Views;++I)
        {
            const int32 K=Outlooks[I];
            if((Clear & ~Prior) & (1<<I))
                Delay=FMath::Min(Delay,float(FVector2D::Distance(A,Site(Entries[K].Destination)))/521.f);
        }
        Clouds.Add({D.Cover(Prior),D.Cover(Clear),Delay*.72f+.087f*Noise(.0076)});
    }
}
float FRiverScroll::Fog(const FCloud& C)const
{
    const float D=FMath::SmoothStep(.025f,.83f,float(OpenTime)-C.Delay);
    return FMath::Lerp(C.Before,C.After,D);
}
float FRiverScroll::Reveal(int32 Page)const
{
    if(ViewIndex(Page)>=0 || Page==0)return 1.f;
    if(!CanShow(Page))return 0.f;
    if(Prior & (1<<District(Site(Entries[Page].Destination))))return 1.f;
    return FMath::SmoothStep(.52f,1.22f,float(OpenTime));
}
void FRiverScroll::Arrange(const ARiverRunner& R,int32 Unlocked)
{
    Prior=Clear;
    Clear=Unlocked;
    const int32 Count=ARiverRunner::ChartPages;
    Marks.SetNum(Count);
    Entries.SetNum(Count);
    Visible.SetNum(Count);
    for(int32 I=0;I<Count;++I)
    {
        FAtlasEntry& E=Entries[I];
        E=FAtlasEntry::Find(R,I);
        // A completed task can cease to have a moving target.
        if(!E.bActive && I==3)E.Destination={-9.16,21.5,.0};
        if(!E.bActive && I==6)E.Destination={-25.62,-.61,.0};
        Marks[I]=Site(E.Destination);
        Visible[I]=I==0 || ViewIndex(I)>=0 || Known(Marks[I]);
    }
    // Place the lookout seals first. Keep the underlying waypoint untouched.
    // A leader shows the true door when its seal had to move. Dynamic speakers
    // and floating letters get last choice. Work is bounded to one map opening.
    TArray<FVector2D,TInlineAllocator<ARiverRunner::ChartPages>> Placed;
    const auto Feet=Traveller(R);
    const auto Put=[&](int32 I)
    {
        if(!Visible[I])return;
        const auto Pin=Marks[I];
        FVector2D Best=Pin;
        double BestCost=DBL_MAX;
        for(int K=0;K<142;++K)
        {
            const double A=K*2.399963;
            const double D=K?30.+(K-1)/17*16.:0.;
            const auto Candidate=Pin+D*FVector2D(FMath::Cos(A),FMath::Sin(A));
            double Cost=D+K*.021+FMath::Max(0.,54.-FVector2D::Distance(Candidate,Feet))*16.;
            if(Candidate.X<37. || Candidate.Y<109. || Candidate.X>Width-37. || Candidate.Y>Height-111.)Cost+=531.;
            for(const auto& Q:Placed)Cost+=17.*FMath::Max(0.,46.-FVector2D::Distance(Candidate,Q));
            if(Cost<BestCost){BestCost=Cost;Best=Candidate;}
            if(BestCost<D+1.)break;
        }
        Marks[I]=Best;
        Placed.Add(Best);
    };
    for(const int32 I:Outlooks)Put(I);
    for(int32 I=1;I<Count;++I)if(ViewIndex(I)<0 && I!=6 && I!=FRiverWish::Chart)Put(I);
    Put(6);Put(FRiverWish::Chart);
    LayMist();
}
FVector2D FRiverScroll::Landmark(const ARiverRunner& R,int32 Page)
{
    return R.Scroll.Marks.IsValidIndex(Page)?R.Scroll.Marks[Page]:Site(FAtlasEntry::Find(R,Page).Destination);
}
