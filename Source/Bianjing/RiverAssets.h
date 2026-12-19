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

namespace River
{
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
