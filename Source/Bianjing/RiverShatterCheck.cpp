#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverSteel.h"
#include "RiverGarden.h"

void ARiverProbe::ShatterShow(float Dt)
{
    ARiverSteel* S=P->Steel.Get();
    ARiverGarden* G=P->Garden.Get();
    if(!G || !S){Finish(false,TEXT("Missing garden"));return;}
    const float T=Seconds;
    auto Once=[&](float A){return T>=A && T-Dt<A;};
    if(Frame==1)Stand({-2984.,-187.,0},-90);
    if(Once(.73f) || Once(1.15f) || Once(1.66f))P->PointAt();
    if(Once(4.95f)){Trait(TEXT("before_prune"),G->Pruned);S->Cancel();Stand({-2830.,444.,0},90);}
    if(Once(5.46f) || Once(5.94f))P->PointAt();
    if(Once(8.28f)){S->Cancel();Stand({5181.,-1203.,0},0);}
    if(Once(8.96f))P->PointAt();
    if(Once(11.21f)){S->Cancel();Stand({5146.,-541.,0},0);}
    if(Once(11.81f) || Once(12.24f))P->PointAt();
    if(!Name.Contains("Chase"))
    {
        if(T<4.95f)Scope({-2697,-142,139},{-2981,-348,70},54.f);
        else if(T<8.28f)Scope({-2610,493,147},{-2830,576,73},58.f);
        else if(T<11.21f)Scope({5114,-929,151},{5296,-1214,99},49.f);
        else Scope({5120,-257,132},{5290,-532,101},52.f);
    }
    if(S->IsSharp())
    {
        const auto Tip=S->Point(98.);
        const double L=T<4.95?-Tip.Y:Tip.X;
        if(T<4.95)Peak(TEXT("extension"),L);
        if(T<4.95 && L>345)Peak(TEXT("dip"),100.-Tip.Z);
    }
    constexpr float Times[]={.43f,1.254f,1.358f,1.45f,1.55f,1.69f,1.81f,1.98f,2.19f,2.42f,2.86f,3.09f,3.7f,4.82f,
        5.24f,6.122f,6.276f,6.47f,6.93f,7.68f,9.42f,9.67f,9.821f,10.1f,10.51f,11.41f,12.45f,12.64f,12.82f,13.17f,13.71f};
    for(int I=0;I<UE_ARRAY_COUNT(Times);I++)Plate(Times[I],FString::Printf(TEXT("Hit%02d"),I));
    Peak(TEXT("loose"),G->Loose());
    if(T>14.38f)
    {
        Trait(TEXT("strokes"),S->Strokes);
        Trait(TEXT("hits"),S->Impacts);
        Trait(TEXT("low"),S->LowCuts);
        Trait(TEXT("old"),G->Cleared);
        Trait(TEXT("jars"),G->Jars);
        Trait(TEXT("smashed"),G->Smashed);
        Trait(TEXT("open"),G->Openings());
        Trait(TEXT("beds"),G->Beds);
        Trait(TEXT("pruned"),G->Pruned);
        Trait(TEXT("timber"),G->Timber);
        Trait(TEXT("stone"),G->Masonry);
        Trait(TEXT("pieces"),G->Shed);
        Finish(G->Smashed>0 && G->Openings()==G->Smashed && G->Cleared>=12 && G->Pruned>Traits.FindRef(TEXT("before_prune")) && G->Masonry>0 &&
            G->Timber>0 && S->Strokes==8,TEXT("Glazed stock, leaves, rammed wall and wooden gatepost"));
    }
}
