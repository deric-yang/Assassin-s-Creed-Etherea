#include "RiverProbe.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverSteel.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

// A complete visit goes through movement, proximity selection, physical
// interaction and release. Never write to the player's journey.
void ARiverProbe::JournalGifts(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(J.Caches.Num()!=17){Finish(false,TEXT("Wrong number of hiding places"));return;}
    if(Index==J.Caches.Num()+2)
    {
        Peak(TEXT("balance"),J.Change);
        Peak(TEXT("articles"),J.Satchel.Num());
        Finish(J.Satchel.Num()==24 && J.Change==6 && Traits.FindRef(TEXT("chests"))==7. &&
            J.Dress==TEXT("CloudSilk") && J.Blade==TEXT("GoldKnife") && J.Charm==TEXT("Firefly"),
            TEXT("17 one-time pickups, seven hinged boxes, a failed purchase, three sales and equipment"));
        return;
    }
    const bool First=Index==0;
    const auto* C=J.Caches.IsValidIndex(Index-1)?&J.Caches[Index-1]:nullptr;
    const int32 Site=C?C->Site:J.Vendor;
    const auto& Spot=H.Sites[Site];
    const auto Id=C?Spot.Tag:First?FString(TEXT("Poor")):FString(TEXT("Market"));
    auto Miss=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN gift %s %s mark=%s now=%s"),*Id,Why,
            *Spot.Mark.ToCompactString(),*P->GetActorLocation().ToCompactString());
        Finish(false,Id+TEXT(" ")+Why);
    };
    auto Next=[&](){++RouteStep;MarkSeconds=Seconds;};
    const float T=Seconds-MarkSeconds;
    if(!RouteStep)
    {
        Stand(Spot.Mark-FRotator(0.,Spot.Face,0.).Vector()*47.,Spot.Face);
        Next();return;
    }
    if(RouteStep==1)
    {
        if(T<.51f)return;
        if(H.Nearest()!=&Spot){Miss(TEXT("unreachable"));return;}
        OldReplies=J.Change;
        P->Use();
        if(H.Selected!=Site || H.Choices.Num()!=(C?1:3)){Miss(TEXT("interaction"));return;}
        Next();return;
    }
    if(RouteStep==2)
    {
        if(T<1.38f)return;
        Plate(0,Id);
        Next();return;
    }
    if(RouteStep==3)
    {
        if(T<.17f)return;
        P->ResponseOne();P->ResponseOne();
        if(C)
        {
            if(!J.Satchel.Contains(C->Key) || !J.Inactive(Site) || !H.Choices.IsEmpty() || J.Change!=OldReplies+(C->bChest?2:0))
            {Miss(TEXT("incorrect reward"));return;}
            if(C->bChest)Trait(TEXT("chests"));
        }
        else if(First)
        {
            if(H.Choices.Num()!=3 || J.Change!=4 || J.Satchel.Num()!=4 || J.Satchel.Contains(TEXT("CloudSilk")))
            {Miss(TEXT("insufficient funds"));return;}
        }
        else
        {
            if(H.Choices.Num()!=2 || J.Change!=13 || !J.Satchel.Contains(TEXT("CloudSilk")))
            {Miss(TEXT("paid twice"));return;}
        }
        Next();return;
    }
    if(RouteStep==4)
    {
        if(T<1.28f)return;
        if(C)
        {
            if(C->bChest && !GUsingNullRHI && (!C->Lid || !C->Relic || C->Raise<.975f || !C->Relic->IsVisible()))
            {Miss(TEXT("box did not open"));return;}
            P->ResponseOne();
        }
        else if(!First)
        {
            if(H.Choices.Num())
            {
                if(T>2.4f){Miss(TEXT("stalled sale"));return;}
                P->ResponseOne();return;
            }
            if(!J.Receipt.Contains(TEXT("霁雪行衣、赤炉、萤火盏")))
            {Miss(TEXT("Missing parcel in receipt"));return;}
            if(J.Change!=6 || !J.Wear(H,TEXT("CloudSilk")) || !J.Wear(H,TEXT("GoldKnife")) || !J.Wear(H,TEXT("Firefly")))
            {Miss(TEXT("new equipment"));return;}
        }
        Plate(0,Id+TEXT("After"));
        Next();return;
    }
    if(RouteStep==5)
    {
        if(T<.22f)return;
        P->Use();Next();return;
    }
    if(T>3.4f){Miss(TEXT("could not close"));return;}
    if(P->Mode!=ERunnerMove::Free || H.Selected!=INDEX_NONE || T<1.02f)return;
    if(C && (H.Nearest()==&Spot || !J.Inactive(Site) || (C->Relic && C->Relic->IsVisible()) || J.Reward(H,C->Key)))
    {Miss(TEXT("can be collected a second time"));return;}
    RouteStep=0;
    ++Index;
}
