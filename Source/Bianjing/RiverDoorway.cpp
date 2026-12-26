#include "RiverDoorway.h"

namespace River::Doorway
{
namespace
{
    constexpr double Bed=-24.92,Loft=-20.61;
    struct FEdge {int32 A,B;double Cost;};
    struct FPath
    {
        TArray<double> Costs;
        TArray<int32> To;
        int32 Stop=0;
    };

    // Measured walking lines from Boatwalk/Wake, Salon and Banquet.
    // The lips and returns of every stair have separate heads. Two paths
    // can coincide in plan yet belong to different storeys.
    struct FNetwork
    {
        TArray<FVector> Nodes;
        TArray<FEdge> Edges;
        TArray<FPath> Paths;
        int32 First=0;
        const FPath& Path(int32 Page,bool bLetters) const
        {
            // The page and the fog region do not change. Once the courier
            // has left, the same page points to the rail beside the pond.
            return Paths[Page-First+int32(Page==Pool && bLetters)];
        }
        int32 Node(const FVector& At)
        {
            int32 Near=Nodes.IndexOfByPredicate([&](const FVector& P){return P.Equals(At,.00001);});
            return Near==INDEX_NONE?Nodes.Add(At):Near;
        }
        void Walk(std::initializer_list<FVector> Via)
        {
            int32 I=INDEX_NONE;
            for(const auto& V:Via)
            {
                const int32 J=Node(V);
                if(I>=0 && I!=J)Edges.Add({I,J,FVector::Dist(Nodes[I],Nodes[J])});
                I=J;
            }
        }
        void Aim(int32 Page,FVector V,bool bLetters=false)
        {
            check(Page+int32(bLetters)==First+Paths.Num());
            FPath& Route=Paths.AddDefaulted_GetRef();
            Route.To.Init(INDEX_NONE,Nodes.Num());
            Route.Costs.Init(DBL_MAX,Nodes.Num());
            Route.Stop=Nodes.Find(V);
            check(Route.Stop!=INDEX_NONE);
            Route.Costs[Route.Stop]=0.;
            // At most five destinations, solved once when opening a plan.
            for(int32 Pass=0;Pass<Nodes.Num();++Pass)
            {
                bool Changed=false;
                for(const auto& E:Edges)
                {
                    const int32 I=Route.Costs[E.A]<Route.Costs[E.B]?E.A:E.B;
                    const int32 J=I==E.A?E.B:E.A;
                    if(Route.Costs[I]+E.Cost+.000001>=Route.Costs[J])continue;
                    Route.Costs[J]=Route.Costs[I]+E.Cost;
                    Route.To[J]=I;
                    Changed=true;
                }
                if(!Changed)break;
            }
            check(!Route.Costs.Contains(DBL_MAX));
        }
        void LanePlan()
        {
            First=Paper;
            Walk({Well(),{-171.7,-14.79,-10.42},{-171.7,-17.51,-10.42},{-174.42,-17.51,-10.42},
                {-199.5,-17.51,-21.66},{-202.55,-17.51,-21.66},{-202.55,-14.35,-21.66},
                {-202.55,-6.35,Bed},{-202.55,4.,Bed},{-206.32,4.,Bed},{-206.32,49.,Bed},{-206.32,57.58,Bed},
                {-206.32,69.03,Bed},{-204.9,69.03,Bed},{-204.9,81.,Bed},{-201.1291,81.0476,Bed}});
            Walk({{-206.32,69.03,Bed},{-227.6,69.03,Bed},{-238.97,69.03,Loft},{-244.81,69.03,Loft},{-249.82,69.03,Loft},
                {-249.82,81.,Loft},{-249.995,89.801,Loft},{-249.82,101.5,Loft},{-249.82,113.46,Loft},{-249.82,126.12,Loft}});
            Walk({{-244.81,69.03,Loft},{-244.81,57.1,Loft},{-243.1,49.,Loft},{-243.1,4.,Loft}});
            for(const double Y:{4.,49.})
                Walk({{-206.32,Y,Bed},{-213.1,Y,Bed},{-218.65,Y,Bed+1.68},{-220.35,Y,Bed+1.68},
                      {-225.9,Y,Bed},{-230.32,Y,Bed},{-239.4,Y,Loft},{-243.1,Y,Loft}});
            Walk({{-230.32,4.,Bed},{-230.32,49.,Bed}});
            Walk({{-249.82,81.,Loft},{-238.97,81.,Loft},{-238.97,69.03,Loft}});
            Walk({{-227.6,69.03,Bed},{-227.6,81.,Bed},{-227.0682,90.5254,Bed},{-227.6,101.5,Bed},{-227.6,113.46,Bed},
                {-218.6,113.46,Bed},{-218.6,126.12,Bed},{-209.6159,126.8594,Bed},{-206.18,126.12,Bed},
                {-206.18,113.46,Bed},{-204.9,113.46,Bed},{-204.9,101.5,Bed},{-204.9,81.,Bed}});
            Walk({{-227.6,113.46,Bed},{-238.97,113.46,Loft},{-249.82,113.46,Loft}});
            Walk({{-227.6,81.,Bed},{-216.044,81.,Bed},{-211.73,81.,Bed},{-204.9,81.,Bed}});
            Walk({{-211.73,81.,Bed},{-211.73,87.28,Bed},{-211.73,96.86,Loft},
                {-211.73,101.5,Loft},{-227.6,101.5,Loft},{-249.82,101.5,Loft}});
            Walk({{-249.82,126.12,Loft},{-255.82,126.12,Loft},{-255.82,136.7,Loft},{-238.967,136.7,Loft},{-238.97,113.46,Loft}});
            Walk({{-218.6,126.12,Bed},{-211.77,126.12,Bed},{-211.77,136.6,Bed},{-193.76,136.6,Bed},
                {-193.76,102.61,Bed},{-204.9,101.5,Bed}});
            Walk({{-218.6,126.12,Bed},Mail()});
            Aim(Paper,{-201.1291,81.0476,Bed});
            Aim(Clay,{-227.0682,90.5254,Bed});
            Aim(Wood,{-249.995,89.801,Loft});
            Aim(Pool,{-209.6159,126.8594,Bed});
            Aim(Pool,Mail(),true);
        }
        void ChamberPlan()
        {
            First=Music;
            Walk({{16.38,-86.71,0.},{16.38,-91.97,0.},{22.13,-95.99,0.},{22.16,-105.,0.},
                {21.42,-120.83,0.},{22.46,-134.6,0.},{24.83,-134.6,0.},{32.69,-134.6,2.52},
                {36.77,-134.6,2.52},{44.63,-134.6,5.04},{49.55,-134.6,5.04},{57.41,-134.6,7.56},
                {74.14,-134.6,7.56},{74.23,-141.62,7.56},{74.23,-147.7,7.56}});
            Walk({{74.14,-134.6,7.56},{89.12,-134.6,7.56},{100.25,-134.6,8.10}});
            for(const double Top:{11.88,16.20,20.52})
                Walk({{74.23,-147.7,Top-4.32},{86.6,-147.7,Top},{86.6,-141.63,Top},
                    {74.23,-141.62,Top},{74.23,-147.7,Top}});
            Walk({{74.23,-147.7,16.20},{74.14,-152.,16.20},{73.833,-154.729,16.2},{66.557,-154.862,16.2},
                {64.049,-154.724,16.373},{63.657,-151.681,16.373}});
            Aim(Music,{74.14,-152.,16.20});
        }
    };
    const FNetwork& Routes(int32 Page)
    {
        static const FNetwork House=[](){FNetwork Graph;Graph.ChamberPlan();return Graph;}();
        static const FNetwork Street=[](){FNetwork Graph;Graph.LanePlan();return Graph;}();
        return Page==Music?House:Street;
    }
}

FVector Target(int32 Page,bool bLetters)
{
    check(Plan(Page));
    const auto& G=Routes(Page);
    return G.Nodes[G.Path(Page,bLetters).Stop];
}

void Trace(int32 Page,TArray<FVector>& Points,const FVector* Start,bool bLetters)
{
    Points.Reset();
    if(!Plan(Page))return;
    const auto& G=Routes(Page);
    const auto& T=G.Path(Page,bLetters);
    int32 First=0;
    if(Start)
    {
        const FStep Along=Follow(Page,*Start,true,bLetters);
        Points.Add(*Start);
        First=G.Nodes.Find(Along.Next);
        check(First!=INDEX_NONE);
    }
    for(int32 I=First;I!=INDEX_NONE && Points.Num()<=G.Nodes.Num();I=T.To[I])
        Points.Add(G.Nodes[I]);
}

FStep Follow(int32 Page,const FVector& Feet,bool Mask,bool bLetters)
{
    if(!Plan(Page))return {};
    if(Lane(Page) && !Mask)return {Well(),Well(),FVector::Dist(Feet,Well()),true};
    const auto& G=Routes(Page);
    const auto& T=G.Path(Page,bLetters);
    const auto Goal=G.Nodes[T.Stop];
    if(FVector::Dist(Feet,Goal)<2.)return {Goal,Goal,FVector::Dist(Feet,Goal),false};
    // Project onto the nearest walk with height weighted to favour the
    // current landing. Never shortcut from one level to the floor below.
    double Best=DBL_MAX;
    int32 At=0;
    const FVector Weight(1.,1.,2.4);
    for(const auto& E:G.Edges)
    {
        const auto A=G.Nodes[E.A],B=G.Nodes[E.B];
        const FVector Hit=FMath::ClosestPointOnSegment(Weight*Feet,Weight*A,Weight*B)/Weight;
        const double DA=T.Costs[E.A]+FVector::Dist(A,Hit),DB=T.Costs[E.B]+FVector::Dist(B,Hit);
        const double Score=(Weight*(Hit-Feet)).Size()+.001*FMath::Min(DA,DB);
        if(Score>=Best)continue;
        Best=Score;
        At=DA<DB?E.A:E.B;
    }
    // A player in the city sees the stair entrance first, even when the
    // upper room is closer in XY. Joining the walk is always voluntary.
    if(Page==Music && Best>12. && Feet.Z<6.3)At=Feet.X>12. && Feet.Y<-102.?G.Nodes.Find(FVector(22.46,-134.6,0.)):0;
    while(T.To[At]!=INDEX_NONE && FVector::Dist(Feet,G.Nodes[At])<1.18)At=T.To[At];
    return {Goal,G.Nodes[At],T.Costs[At]+FVector::Dist(Feet,G.Nodes[At]),false};
}

TConstArrayView<FRoom> Rooms()
{
    static constexpr FRoom Sites[]={
#include "RiverTradeDoors.inl"
    };
    return MakeArrayView(Sites);
}
}
