#pragma once

#include "RiverAssets.h"
#include "Components/InstancedStaticMeshComponent.h"

// Tripo castings keep their own albedo, ORM and tangent normal. Bounds are
// measured after Interchange, so off-centre pivots never move the support.
namespace River::Foundry
{
    inline UStaticMesh* CastMesh(const FString& Key)
    {
        return Asset<UStaticMesh>(TEXT("Foundry/")+Key+TEXT("/SM_")+Key);
    }

    inline FTransform Fit(const UStaticMesh* Mesh,const FVector& Foot,double Height,
                          double Heading=0.,const FVector& Stretch=FVector::OneVector)
    {
        const FBox B=Mesh->GetBoundingBox();
        const FQuat Turn(FVector::UpVector,FMath::DegreesToRadians(Heading));
        const FVector S=Stretch*(Height/FMath::Max(.01,B.GetSize().Z));
        const FVector Base(B.GetCenter().X,B.GetCenter().Y,B.Min.Z);
        return FTransform(Turn,Foot-Turn.RotateVector(Base*S),S);
    }

    // Group by mesh and local cell so an unseen alley does not pull in
    // every use of a shared lantern, rock or sheaf across the city.
    inline UInstancedStaticMeshComponent* Group(AActor* Owner,USceneComponent* Base,
        UStaticMesh* Mesh,const TArray<FTransform>& Poses,float Range,bool Shadows=true)
    {
        if(!Mesh || Poses.IsEmpty())return nullptr;
        auto* Item=Movable<UInstancedStaticMeshComponent>(Owner,Base);
        Item->SetWorldTransform(FTransform(Poses[0].GetLocation()));
        Item->SetCanEverAffectNavigation(false);
        Item->SetStaticMesh(Mesh);
        Item->SetCastShadow(Shadows);
        Item->SetLightingChannels(true,false,true);
        Item->SetCullDistances(int32(Range*.88f),int32(Range));
        Item->AddInstances(Poses,false,true,false);
        return Item;
    }

    inline UStaticMeshComponent* Display(AActor* Owner,USceneComponent* Base,
        const FString& Key,const FVector& Foot,double Height,double Heading=0.,float Range=4600.f,
        const FVector& Stretch=FVector::OneVector)
    {
        UStaticMesh* Mesh=CastMesh(Key);
        if(!Mesh)return nullptr;
        auto* Item=Movable<UStaticMeshComponent>(Owner,Base);
        Item->SetStaticMesh(Mesh);
        Item->SetWorldTransform(Fit(Mesh,Foot,Height,Heading,Stretch));
        Item->SetLightingChannels(true,false,true);
        Item->SetCullDistance(Range);
        return Item;
    }
}
