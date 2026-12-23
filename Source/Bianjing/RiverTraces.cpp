#include "RiverJournal.h"
#include "RiverAssets.h"
#include "RiverEaves.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"

const FBianDetail& FBianTale::Detail()const
{
    return Trace.Leaves.FindChecked(Now().bEnd?Now().Id:FString(TEXT("start")));
}

void FBianTrace::Show(ARiverEaves& H,const FBianDetail& Page)
{
    if(Showing==Page.Mesh)return;
    auto* Asset=River::Asset<UStaticMesh>(TEXT("Kit/SM_")+Page.Mesh);
    if(!Asset)
    {
        UE_LOG(LogTemp,Error,TEXT("Missing tale setting %s"),*Page.Mesh);
        return;
    }
    if(!Object)
    {
        Object=River::Movable<UStaticMeshComponent>(&H,H.GetRootComponent());
        Object->SetWorldLocationAndRotation(Origin,Yaw);
        Object->SetCullDistance(4400.f);
        if(Body==TEXT("TraceOath"))
        {
            // Twin lamps on the stone end caps, retained with the pedestal.
            for(double Side : {-1.,1.})
            {
                auto* Wick=NewObject<UPointLightComponent>(&H);
                H.AddInstanceComponent(Wick);
                Wick->SetupAttachment(H.GetRootComponent());
                Wick->SetMobility(EComponentMobility::Movable);
                Wick->SetWorldLocation(At(68.*Side,46.,117.));
                Wick->SetCastShadows(false);
                Wick->SetIntensityUnits(ELightUnits::Lumens);
                Wick->SetLightColor(FLinearColor(1.f,.639f,.315f));
                Wick->SetAttenuationRadius(172.f);
                Wick->SetSourceRadius(13.f);
                Wick->SetIntensity(Side<0.?34.f:22.f);
                Wick->MaxDrawDistance=1650.f;
                Wick->MaxDistanceFadeRange=225.f;
                Wick->RegisterComponent();
            }
        }
    }
    Object->SetStaticMesh(Asset);
    Showing=Page.Mesh;
    Post(H,Page);
    if(Plinth>0.)
    {
        // The stone and mirror may be completely removed. Only the pedestal
        // is baked into the level. Drop the upper shape with the new leaf.
        if(!Hull)
        {
            Hull=River::Movable<UBoxComponent>(&H,H.GetRootComponent());
            Hull->CanCharacterStepUpOn=ECB_Yes;
            Hull->SetCollisionObjectType(ECC_WorldDynamic);
            Hull->SetCollisionResponseToAllChannels(ECR_Ignore);
            for(auto Ch:{ECC_Pawn,ECC_Visibility,ECC_Camera})Hull->SetCollisionResponseToChannel(Ch,ECR_Block);
        }
        FBox Shape=Asset->GetBoundingBox();
        Shape.Min.Z=Plinth;
        if(Shape.Max.Z>Plinth+.5)
        {
            Hull->SetBoxExtent(Shape.GetExtent());
            Hull->SetWorldLocationAndRotation(Origin+Yaw.RotateVector(Shape.GetCenter()),Yaw);
            Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        }
        else Hull->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }
}

void FBianTrace::Frame(const FBianDetail& Page,double Weight,FVector& From,FVector& To,float& Fov)const
{
    // Keep the opened leaf in the left two thirds of the page, with the
    // right-hand margin free for the ink panel. Look over a low surface.
    const bool Right=Yaw.UnrotateVector(Stand-Origin).X>0.;
    const double Shift=Right?-.8:1.;
    const double Reach=.835*Page.Width;
    const FVector Near=Page.Focus+FVector(Page.Width*.168,0.,0.);
    const FVector Eye=Page.Focus+FVector(.122*Page.Width*Shift,
        Reach*FMath::Cos(Page.Elevation),Reach*FMath::Sin(Page.Elevation));
    const FVector WideEye(Shift*Wide*.188,Wide*.688,Height+Wide*.168);
    const FVector WideAim(Wide*.168,0.,Height);
    From=Origin+Yaw.RotateVector(FMath::Lerp(WideEye,Eye,Weight));
    To=Origin+Yaw.RotateVector(FMath::Lerp(WideAim,Near,Weight));
    Fov=FMath::Lerp(71.6f,62.4f,float(Weight));
}

const FBianTale* FRiverJournal::AtTrace(int32 Index)const
{
    if(Index==INDEX_NONE)return nullptr;
    return Tales.FindByPredicate([Index](const FBianTale& T){return T.Trace.Index==Index;});
}

void FRiverJournal::Inspect(ARiverEaves& H,bool FindWitness)
{
    const int32 Which=Tales.IndexOfByPredicate([&](const auto& T){return T.Trace.Index==H.Selected;});
    if(!Tales.IsValidIndex(Which))return;
    auto& T=Tales[Which];
    const auto& Leaf=T.Detail();
    // At the beginning, and after the ending, the object has a particular
    // owner. Between them always suggest a live question, even on a detour.
    int32 Role=T.Cast.IndexOfByPredicate([&](const auto& A){return A.Key==Leaf.Actor;});
    if(!T.Now().bEnd && T.Route.Num()>1)Role=FirstLead(Which);
    if(!T.Cast.IsValidIndex(Role))return;
    const auto& WitnessAt=T.Cast[Role];
    H.Highlight=0;
    H.Aside=T.Now().bEnd?T.Now().Title:T.Title;
    H.Headline=T.Trace.Title;
    H.Choices.Reset();
    if(FindWitness)
    {
        if(!T.Found())T.Route.Add(TEXT("start"));
        Direct(H,Which,Role);
        H.Speech=TEXT("循迹　")+WitnessAt.Name+TEXT("　·　")+T.Point(WitnessAt).Name+
            TEXT("\n")+T.Now().Hint;
        Persist();
        return;
    }
    H.Speech=H.InspectDetail?Leaf.Close:Leaf.Read;
    H.Choices.Add(H.InspectDetail?FString(TEXT("移开目光")):Leaf.Inspect);
    H.Choices.Add(TEXT("寻访")+WitnessAt.Name);
}
