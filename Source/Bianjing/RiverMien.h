#pragma once

#include "CoreMinimal.h"
class USkeletalMesh;
class USkeletalMeshComponent;
struct FResident;

struct FExpression
{
    float BlinkAt=0.f;
    int32 Cycle=0;
    bool bFace=false;
    float Sent[5]={};
    FVector4f Profile=FVector4f(0.f,0.f,0.f,0.f);
    bool bIndividual=false;
    int32 LastBlend=0;
    FQuat HeadBasis=FQuat::Identity;
    FVector Pupil=FVector(0,7.8,8.4);
    FVector Lip=FVector::ZeroVector;
    FVector Open=FVector::ZeroVector;
    bool bLandmarks=false;
    FVector2D SentLook=FVector2D::ZeroVector;
    float NextLook=0.f;
    bool Fit(USkeletalMesh* Mesh,int32 Person);
    double Sightline(const USkeletalMesh& Mesh,const FString& Type);
    float Lid(int32 Person,float Now);
    bool Attend(USkeletalMeshComponent* Skin,int32 Person,const FVector& Target,float Now,bool bEngaged);
    void Courier(USkeletalMeshComponent* Skin,float Now,const FVector& Goal,bool bEngaged);
};

// Speech is single-owner, just like the spatial audio bus. Keep one
// small table for the whole district, including conditional replies.
struct FRiverMien
{
    void Load();
    USkeletalMesh* Dress(FResident& N,bool bRod,bool bHands);
    void Start(const FResident& N,const FString& Line,float Now);
    void Clear(){Track=INDEX_NONE;}
    void Advance(TArray<FResident>& People,int32 Current,float Now,const FVector& Eye,const FVector& Courier);
    int32 Glances=0;
    int32 Requested=0,Fitted=0,Calls=0,Lines=0,Blinks=0,Updates=0,Unscored=0;
    int32 Formed=0,ProfilesSent=0;
    float MaxPart=0.f;
    int32 Size() const{return Cues.Num();}
private:
    TSet<FString> Guide;
    TMap<FString,TPair<FString,FVector4f>> ProfileWeights;
    TMap<FString,int32> Cues;
    TArray<uint8> Data;
    int32 Track=INDEX_NONE;
    float BeganAt=0.f;
};
