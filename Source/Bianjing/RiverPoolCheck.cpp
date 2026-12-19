#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverLaneShow.h"
#include "RiverPool.h"
#include "RiverTraverse.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"

void ARiverProbe::Poolside(float Dt)
{
    auto* F=P->Fair.Get();
    if(!F || !F->Pool){Finish(false,TEXT("Missing shoal, bowl or gestures"));return;}
    auto& S=*F->Pool;
    auto& L=S.Carp;
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Stop=Name.Contains(TEXT("Leave")) || Reset;
    const bool Once=Name.Contains(TEXT("Once"));
    const bool Wait=Name.Contains(TEXT("Wait"));
    const bool Show=FParse::Param(FCommandLine::Get(),TEXT("RiverBones"));
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        Stand(FVector(1480.,-2707.,.15),180.f);
    }
    const float Ready=Wait?4.27f:1.39f;
    Plate(Ready-.16f,TEXT("Gate"));
    if(!bIssued && Seconds>=Ready)
    {
        bIssued=true;
        if(F->Spot(*P)!=ELaneGame::Bait || P->Hint().IsEmpty()){Finish(false,TEXT("Pool prompt missing"));return;}
        P->Use();
        if(F->Game!=ELaneGame::Bait){Finish(false,TEXT("Did not reach the pool"));return;}
    }
    if(F->Game==ELaneGame::Bait)
    {
        const float Zero=Seconds-S.Clock;
        Plate(Zero+.247f,TEXT("Angle"));
        Plate(Zero+.713f,TEXT("Unwrap"));
        Plate(Zero+1.249f,TEXT("Hold"));
        if(S.bOut)Trait(TEXT("pool_open"));
        if(S.Now>.0 && !F->bQuitting)
        {
            if(S.Now==S.Reach)
            {
                const FVector To=S.Leaf->GetComponentLocation()+S.Leaf->GetUpVector()*4.1;
                const FVector Error=S.Morsel->GetComponentLocation()-To;
                Peak(TEXT("pool_pickup_cm"),Error.Size());
                Peak(TEXT("pool_pinched"),S.Curl);
                Trait(TEXT("pool_pickups"));
                if(S.Morsel->IsVisible())Trait(TEXT("pool_food"));
                Plate(Seconds,TEXT("Pinch"));
            }
            if(S.Now==S.Release)
            {
                const FVector To=L.Bites[((L.Fed-1)*7)%L.Kernels].Start;
                const FVector Error=S.Morsel->GetComponentLocation()-To;
                Peak(TEXT("pool_release_cm"),Error.Size());
                Trait(TEXT("pool_casts"));
                Plate(Seconds,TEXT("Free"));
            }
            if(S.Casts==0)
            {
                Plate(Seconds-S.Now+.331f,TEXT("Take"));
                Plate(Seconds-S.Now+.696f,TEXT("Show"));
                Plate(Seconds-S.Now+.921f,TEXT("Draw"));
                Plate(Seconds-S.Now+1.088f,TEXT("Toss"));
                Plate(Seconds-S.Now+1.021f,TEXT("Dip"));
            }
            if(S.Now>=S.Reach+.061 && Stop && !bReady)
            {
                bReady=true;MarkSeconds=Seconds;
                if(Reset)P->ResetToQuay();else P->Use();
            }
        }
        if(S.Casts>0)
        {
            const float Left=Seconds-(S.Clock-S.Since);
            Plate(Left+.171f,TEXT("Fly"));
            Plate(Left+.381f,TEXT("Sail"));
            Plate(Left+.586f,TEXT("Fall"));
            Plate(Left+.901f,TEXT("Spray"));
            Plate(Left+1.083f,TEXT("Water"));
            Plate(Left+1.491f,TEXT("Dart"));
            Plate(Left+2.007f,TEXT("Rings"));
            Plate(Left+3.183f,TEXT("Rush"));
            if(S.Casts==2)Plate(Left+1.911f,TEXT("Left"));
            if(S.Casts==3)
            {
                Plate(Left+1.599f,TEXT("Right"));
                Plate(Left+2.678f,TEXT("Golden"));
                Plate(Left+3.803f,TEXT("Late"));
                Plate(Left+4.722f,TEXT("Home"));
                Plate(Left+5.133f,TEXT("Tail"));
                Plate(Left+5.391f,TEXT("Back"));
            }
            if(L.First>.0)Plate(Seconds-L.Age+L.First,TEXT("First"));
            if(S.bSent && !S.bQueued && !Once && !Stop && S.Casts<3 && S.Clock-S.Since>.826)
            {
                P->Traverse->Stick.Y=S.Casts==1?-1.:1.;
                P->Spring();
                P->Traverse->Stick.Y=0.;
            }
        }
    }
    if(Show && Frame>8)SampleBody(P->GetMesh(),Dt,0);
    if((Stop && bReady && Seconds>MarkSeconds+2.451) ||
       (!Stop && bIssued && P->Mode==ERunnerMove::Free && Seconds>Ready+2.17))
    {
        int Full=0;
        for(int j=0;j<L.Count;++j)
        {
            Full+=L.Fish[j].Meals>0;
            Traits.Add(FString::Printf(TEXT("pool_fish_%d"),j),L.Fish[j].Meals);
        }
        Trait(TEXT("pool_deflections"),L.Deflections);
        Trait(TEXT("pool_blocks_cm"),L.Overlap);
        Trait(TEXT("pool_calls"),L.Swallows);
        Trait(TEXT("pool_served"),Full);
        Trait(TEXT("pool_eaten"),L.Eaten);
        Trait(TEXT("pool_fed"),L.Fed);
        Trait(TEXT("pool_ripples"),L.Splashes);
        Trait(TEXT("pool_leaps"),L.Flashes);
        Trait(TEXT("pool_speed"),L.MaxSpeed);
        Trait(TEXT("pool_breach"),L.MaxRise);
        Trait(TEXT("pool_near_cm"),L.Best);
        Trait(TEXT("pool_mouth_cm"),L.Worst);
        const int Count=Once?1:3;
        bool OK=P->Resets==StartResets+(Reset?1:0) && P->Blocked==0 && F->Game==ELaneGame::None &&
            P->Mode==ERunnerMove::Free && !S.Leaf->IsVisible() && !S.Morsel->IsVisible() && !S.Grain->IsVisible();
        OK=OK && (Stop?S.Casts==0:S.Casts==Count && S.Pickups==Count && L.Fed==Count &&
            L.Eaten>=Count && Full>=2 && L.Worst<2.30 && L.Overlap<.41 && S.Portions==(Once?0:1)) &&
            Traits.FindRef(TEXT("pool_release_cm"))<.61 && Traits.FindRef(TEXT("pool_pickup_cm"))<.96 &&
            Traits.FindRef(TEXT("pool_food"))==(Stop?1:Count);
        Finish(OK,TEXT("Parcel, pinch and ballistic release at the landing, carp feed at surface"));
    }
    else if(Seconds>29.)Finish(false,TEXT("Pool interaction stalled"));
}
