#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverEaves.h"
#include "RiverSteel.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
void HideUniform(const USceneComponent* Part,TSet<FPrimitiveComponentId>& Hidden)
{
    if(const auto* Shape=Cast<UPrimitiveComponent>(Part))Hidden.Add(Shape->GetPrimitiveSceneId());
    for(const USceneComponent* Child:Part->GetAttachChildren())
        if(Child)HideUniform(Child,Hidden);
}

// The guard crossing the rear stair sometimes walked directly through
// the near plane. Restrict the exception to the near part of the follow
// boom. A visitor further away is still allowed to pass in front of us.
void KeepMarketSight(const ARiverEaves& Hall,const FVector& Eye,const FVector& Target,
                     const TSet<int32>& Prior,TSet<int32>& Held,TSet<FPrimitiveComponentId>& Hidden)
{
    const FVector Short=Eye+(Target-Eye).GetClampedToMaxSize(67.);
    for(int32 I=0;I<Hall.People.Num();++I)
    {
        const auto& N=Hall.People[I];
        if(!N.Body || (!N.bFixedVisage && N.Mask.IsNone()) || !N.Body->IsVisible())continue;
        const FVector Foot=N.Body->GetComponentLocation();
        if(FVector::DistSquared2D(Eye,Foot)>FMath::Square(164.))continue;
        // Canopy serials are non-negative. Reserve negative entries only
        // while in the lower market, outside street crowds and rain.
        const int32 Ticket=-1-I;
        const bool Kept=Prior.Contains(Ticket);
        const double Radius=(Kept?56.:43.)*N.Size;
        const FVector Top=Foot+FVector(0.,0.,161.*N.Size);
        FVector Near,OnBody;
        FMath::SegmentDistToSegmentSafe(Eye,Short,Foot+FVector(0.,0.,22.),Top,Near,OnBody);
        if(FVector::DistSquared(Near,OnBody)>FMath::Square(Radius))continue;
        Held.Add(Ticket);
        HideUniform(N.Body,Hidden);
#if !UE_BUILD_SHIPPING
        static const bool Trace=FParse::Param(FCommandLine::Get(),TEXT("RiverNightTrace"));
        if(!Kept && Trace)UE_LOG(LogTemp,Display,TEXT("BIAN market camera passing %s at %.1f cm"),
            *N.Type,FVector::Distance(Near,OnBody));
#endif
    }
}
}


// The chase camera can be below the apex of an approaching umbrella.
// Test the viewing corridor against the moving paper, in the handle's local
// centimetres. Leave the physical canopy and rain mask alone.
bool ARiverController::TouchesCanopy(const FTransform& Pose,double Width,double Rise,const FVector& Eye,const FVector& Focus,bool bHeld)
{
    const FVector A=Pose.InverseTransformPosition(Eye);
    const FVector B=Pose.InverseTransformPosition(Focus);
    const double Margin=bHeld?17.:7.5;
    const double Length=(A-B).Size();
    const int32 Steps=FMath::Clamp(FMath::CeilToInt(Length/9.),2,52);
    for(int32 I=0;I<Steps;++I)
    {
        const double F=double(I)/Steps;
        const FVector At=FMath::Lerp(A,B,F);
        const double R=At.Size2D();
        const double Room=Margin+8.*(1.-F);
        if(R>Width+Room)continue;
        const double H=98.8-Rise*FMath::Clamp(R/Width,0.,1.);
        if(FMath::Abs(At.Z-H)<=Room+3.6)return true;
    }
    return false;
}

void ARiverController::UpdateHiddenComponents(const FVector& ViewLocation,TSet<FPrimitiveComponentId>& Hidden)
{
    Super::UpdateHiddenComponents(ViewLocation,Hidden);
    const auto* P=Cast<ARiverRunner>(GetPawn());
    // Preserve the player's clothes, blade state and shadow on other
    // views. The loaned linen follows the same skeleton in this view.
    if(P && P->Eaves && P->Eaves->Fengle.InLinen())
    {
        TInlineComponentArray<UPrimitiveComponent*> TravellerLayers(P);
        const auto* Garment=P->Eaves->Fengle.Cover();
        for(const auto* Part:TravellerLayers)if(Part!=Garment)Hidden.Add(Part->GetPrimitiveSceneId());
        if(P->Steel.IsValid())
        {
            TInlineComponentArray<UPrimitiveComponent*> Gear(P->Steel.Get());
            for(const auto* Part:Gear)Hidden.Add(Part->GetPrimitiveSceneId());
        }
    }
    // Looking down from the hanging light above the seven letters, the
    // runner may stand on either side of the desk or walk right up to it.
    // Exclude only the reader and equipment for this view, including the
    // short path through the shoulder. The return needs no visibility reset.
    if(P && GetViewTarget()==P && P->Mode==ERunnerMove::Courtyard && P->Eaves &&
       (P->Eaves->Current()==ERiverVisit::Vigil ||
        (P->Eaves->Current()==ERiverVisit::Talk && P->Eaves->People.IsValidIndex(P->Eaves->Focal)
            && P->Eaves->People[P->Eaves->Focal].UpperFloor)) && P->Eaves->Blend()>.635f)
    {
        TInlineComponentArray<UPrimitiveComponent*> Reader(P);
        for(const auto* Part:Reader)Hidden.Add(Part->GetPrimitiveSceneId());
        if(P->Steel.IsValid())
        {
            TInlineComponentArray<UPrimitiveComponent*> Gear(P->Steel.Get());
            for(const auto* Part:Gear)Hidden.Add(Part->GetPrimitiveSceneId());
        }
    }
    // A letter and a long case are read over the wearer's shoulder.
    // As the eye passes the hilt, clip only the stowed equipment from
    // that eye. Never change the weapon actor, its pose or shadow state.
    if(P && GetViewTarget()==P && P->Mode==ERunnerMove::Courtyard && P->Eaves &&
       P->Eaves->Current()==ERiverVisit::Parcel && P->Eaves->Blend()>.886f &&
       P->Steel.IsValid() && !P->Steel->IsDrawn())
    {
        const FBianCache* Case=P->Eaves->Journal.Here(P->Eaves->Selected);
        if(Case && (Case->bPaper || Case->Key==TEXT("MarshBlade")))
        {
            TInlineComponentArray<UPrimitiveComponent*> Gear(P->Steel.Get());
            for(const auto* Component:Gear)Hidden.Add(Component->GetPrimitiveSceneId());
        }
    }
    if(!P || GetViewTarget()!=P || !P->Crowd || P->bFraming || P->bTitle ||
       (P->Mode!=ERunnerMove::Free && P->Mode!=ERunnerMove::Climb && P->Mode!=ERunnerMove::Vault))
    { Shielded.Reset();return; }
    const FVector Target=P->GetActorLocation()+FVector(0.,0.,41.);
    if((Target-ViewLocation).SizeSquared()>FMath::Square(429.)){Shielded.Reset();return;}
    TSet<int32> Now;
    if(P->Eaves && Target.X< -16600. && Target.Z< -420.)
    {
        KeepMarketSight(*P->Eaves,ViewLocation,Target,Shielded,Now,Hidden);
        Shielded=MoveTemp(Now);
        return;
    }
    for(const FResident& N:P->Crowd->Locals)
    {
        if(N.Canopy.IsNone() || !N.Accessory || !N.Accessory->IsVisible())continue;
        if(FVector::DistSquared2D(N.Ground,Target)>FMath::Square(602.))continue;
        const double R=N.Canopy=="HoneyRain"?71.2:N.Canopy=="PeachRain"?68.1:64.5;
        const double Rise=N.Canopy=="IndigoRain"?24.3:N.Canopy=="PeachRain"?22.4:21.7;
        const bool bHeld=Shielded.Contains(N.Serial);
        if(!TouchesCanopy(N.Accessory->GetComponentTransform(),R,Rise,ViewLocation,Target,bHeld))continue;
        Now.Add(N.Serial);
#if !UE_BUILD_SHIPPING
        static const bool bCompare=FParse::Param(FCommandLine::Get(),TEXT("ShowCanopies"));
        if(!bCompare && !bRevealShield)
#endif
        {
            Hidden.Add(N.Accessory->GetPrimitiveSceneId());
        }
        if(!bHeld)++CutStarts;
    }
    Shielded=MoveTemp(Now);
    if(Shielded.Num())++CutFrames;
}
