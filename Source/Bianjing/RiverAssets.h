#pragma once
#include "CoreMinimal.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/FileHelper.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"

namespace River
{
    // The six pitch contacts use the whole shell's material slots.
    // Brick can be first even when the player is on top of a tiled slope.
    inline bool IsCourtPitch(FName Tile)
    {
        static const FName Ridges[]={
            TEXT("SM_PitchInkCourt"),TEXT("SM_PitchFeltCourt"),TEXT("SM_PitchBrewCourt"),
            TEXT("SM_PitchMealCourt"),TEXT("SM_PitchFlaxCourt"),TEXT("SM_PitchKilnCourt")};
        for(FName Ridge:Ridges)if(Tile==Ridge)return true;
        return false;
    }

    inline bool IsPantile(const UStaticMeshComponent* Piece)
    {
        if(!Piece || !Piece->GetStaticMesh())return false;
        const FName MeshName=Piece->GetStaticMesh()->GetFName();
        if(MeshName==TEXT("SM_SlopeContact") || IsCourtPitch(MeshName))return true;
        const auto* Finish=Piece->GetMaterial(0);
        return Finish && Finish->GetFName()==TEXT("M_Tile");
    }

    template<class T>
    T* Asset(const FString& Subpath)
    {
        const FString Package=TEXT("/Game/River/")+Subpath;
        if(!FPackageName::DoesPackageExist(Package))return nullptr;
        return LoadObject<T>(nullptr,*(Package+TEXT(".")+FPaths::GetCleanFilename(Package)));
    }

    inline TSharedPtr<FJsonObject> Read(const FString& Key)
    {
        FString Body;
        TSharedPtr<FJsonObject> Data;
        if(FFileHelper::LoadFileToString(Body,*(FPaths::ProjectContentDir()/TEXT("River/Data")/(Key+TEXT(".json")))))
        {
            auto Reader=TJsonReaderFactory<>::Create(Body);
            FJsonSerializer::Deserialize(Reader,Data);
        }
        return Data;
    }

    template<class T>
    T* Movable(AActor* Owner,USceneComponent* Parent,FName Socket=NAME_None)
    {
        T* C=NewObject<T>(Owner);
        Owner->AddInstanceComponent(C);
        C->SetupAttachment(Parent,Socket);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetGenerateOverlapEvents(false);
        C->SetCanEverAffectNavigation(false);
        C->SetReceivesDecals(false);
        C->RegisterComponent();
        return C;
    }
    inline UStaticMeshComponent* Item(AActor* Owner,USceneComponent* Parent,const FString& Name,FName Socket=NAME_None)
    {
        UStaticMesh* M=Asset<UStaticMesh>(TEXT("Kit/SM_")+Name);
        if(!M)return nullptr;
        UStaticMeshComponent* C=Movable<UStaticMeshComponent>(Owner,Parent,Socket);
        C->SetStaticMesh(M);
        return C;
    }
}
