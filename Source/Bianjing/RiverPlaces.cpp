#include "RiverSound.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

namespace
{
    // Metres from the survey origin. The voice of the fall comes from the
    // middle plunge, the drip from behind the rock lip, never the camera.
    struct FSpring
    {
        FName Name;
        FVector At;
        float Near,Far,Level,Rate,Skip;
    };
    const FSpring Waters[]={
        {"WhiteSilk",{-177.636,-70.096,17.18},10.f,48.f,.259f,1.f,0.f},
        {"RockDrop",{-181.32,-95.43,15.54},2.37f,14.f,.39f,.981f,0.f},
        {"CupWater",{-60.617,-111.019,1.287},1.93f,12.4f,.28f,1.033f,.73f},
        {"CupWater",{-68.597,-110.4,.646},1.7f,8.7f,.147f,.893f,5.1f}};
    const TCHAR* const Work[]={TEXT("Turning"),TEXT("Besom"),TEXT("Sandalwood")};
    FName Piece(int32 Kind,int32 I)
    {
        return *FString::Printf(TEXT("%s%d"),Work[Kind],I+1);
    }
}
void URiverSound::OpenScenery()
{
    Rapids=NewObject<USoundAttenuation>(this);
    Rapids->Attenuation=NearWater->Attenuation;
    // The four radii are governed by the listener's walk below. Leave
    // additional headroom for a high third-person camera on a bridge.
    Rapids->Attenuation.AttenuationShapeExtents=FVector(4700.,0.,0.);
    Rapids->Attenuation.FalloffDistance=2200.f;
    Rapids->Attenuation.NonSpatializedRadiusStart=130.f;
    Rapids->Attenuation.NonSpatializedRadiusEnd=590.f;
    CloseWork=NewObject<USoundAttenuation>(this);
    CloseWork->Attenuation=NearWater->Attenuation;
    CloseWork->Attenuation.AttenuationShapeExtents=FVector(328.,0.,0.);
    CloseWork->Attenuation.FalloffDistance=891.f;
    CloseWork->Attenuation.NonSpatializedRadiusStart=25.f;
    CloseWork->Attenuation.NonSpatializedRadiusEnd=113.f;
    auto Read=[this](FName Name)
    {
        if(!Samples.Contains(Name))
        {
            auto* W=River::Asset<USoundBase>(FString(TEXT("Audio/S_"))+Name.ToString());
            if(W){Samples.Add(Name,W);++Rooms;}
        }
    };
    Springs.SetNum(UE_ARRAY_COUNT(Waters));
    for(const auto& W:Waters)Read(W.Name);
    for(int32 I=0;I<3;++I)for(int32 J=0;J<4;++J)Read(Piece(I,J));
    UE_LOG(LogTemp,Display,TEXT("BIAN courtyards %d sounds spatial %d"),Rooms,Rapids->Attenuation.bSpatialize?1:0);
}

void URiverSound::Waterways(const FVector& Here,float Duck)
{
    if(Springs.IsEmpty())return;
    const FVector Q=Here*.01;
    const bool Ledger=P->bTitle || (P->Eaves && P->Eaves->Journal.bMenu);
    LocalCeiling=Duck*(Ledger?.39f:1.f);
    const float Cave=(1.f-FMath::SmoothStep(-176.9f,-172.91f,float(Q.X)))*
        FMath::SmoothStep(-104.7f,-101.44f,float(Q.Y))*(1.f-FMath::SmoothStep(-78.31f,-75.f,float(Q.Y)))*
        FMath::SmoothStep(12.7f,15.57f,float(Q.Z))*(1.f-FMath::SmoothStep(21.4f,24.f,float(Q.Z)));
    for(int32 I=0;I<UE_ARRAY_COUNT(Waters);++I)
    {
        const auto& A=Waters[I];
        const float Range=1.f-FMath::SmoothStep(A.Near,A.Far,float(FVector::Distance(Q,A.At)));
        const float Wall=I==1?0.f:FMath::Max(Enclosure*.717f,Cave);
        const float Gain=A.Level*LocalCeiling*Range*(I==1?Cave:1.f-.944f*Wall);
        Flow[I]=Gain;
        auto& C=Springs[I];
        if(Gain<.0001f)
        {
            if(IsValid(C) && C->IsPlaying())C->FadeOut(.421f,0.f);
            C=nullptr;
            continue;
        }
        const bool Fresh=!IsValid(C) || !C->IsPlaying();
        if(Fresh)
        {
            auto* W=Samples.FindRef(A.Name).Get();
            if(!W)continue;
            C=NewObject<UAudioComponent>(P);
            C->bAutoActivate=false;
            C->bAutoDestroy=true;
            C->SetSound(W);
            C->AttenuationSettings=Rapids;
            C->SetPitchMultiplier(A.Rate);
            C->SetWorldLocation(A.At*100.);
            C->RegisterComponent();
            C->SetLowPassFilterEnabled(true);
        }
        C->SetLowPassFilterFrequency(FMath::Lerp(17230.f,1460.f,Wall));
        if(Fresh)C->FadeIn(.408f,Gain,A.Skip);
        else C->AdjustVolume(.267f,Gain);
    }
}

void URiverSound::Contact(ETouch Source,const FVector& At)
{
    if(!CloseWork || !P || P->bTitle || Arrival<2.3f)return;
    const int32 K=int32(Source);
    const float Distance=FVector::Distance(At,P->GetActorLocation());
    const float Limits[]={795.f,942.f,675.f};
    if(Distance>Limits[K])return;
    auto& Bag=Taps[K];
    const double Now=P->GetWorld()->GetTimeSeconds();
    if(Now<Bag.Until)return;
    // Independent bags leave the footsteps, score and combat cue sequence
    // unchanged even if a second reader happens to turn a leaf nearby.
    int32 Pick=Yard.RandRange(0,3);
    while(Pick==Bag.Previous || Pick==Bag.Second)Pick=Yard.RandRange(0,3);
    auto* W=Samples.FindRef(Piece(K,Pick)).Get();
    if(!W)return;
    if(Pick==Bag.Previous || Pick==Bag.Second)++Bag.Repeats;
    Bag.Choices|=1<<Pick;
    Bag.Second=Bag.Previous;
    Bag.Previous=Pick;
    ++Bag.Count;
    const float Pauses[]={.268f,.495f,.376f}, Base[]={.237f,.182f,.245f};
    Bag.Until=Now+Pauses[K];
    const float Gain=(1.f-FMath::SmoothStep(238.f,Limits[K],Distance))*Base[K]*LocalCeiling*Yard.FRandRange(.926f,1.055f);
    const float Pitch=Yard.FRandRange(.956f,1.044f);
    if(bListen && FParse::Param(FCommandLine::Get(),TEXT("RiverMix")))
        UE_LOG(LogTemp,Display,TEXT("BIAN foley %s %llu %.7f %.6f"),*Piece(K,Pick).ToString(),GFrameCounter,Pitch,Gain);
    UGameplayStatics::PlaySoundAtLocation(P,W,At,Gain,Pitch,0.f,CloseWork);
}
