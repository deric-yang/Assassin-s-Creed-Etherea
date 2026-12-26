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


// A work sound comes from a real object in the same room. The frequency
// is set by handwork, not by frame rate, footfall distance or camera cuts.
void URiverSound::TradeSounds(const FVector& Q)
{
    if(!P || !CloseWork || Q.X> -191. || Q.X< -263. || Q.Y<65. || Q.Y>139. ||
       Q.Z> -18. || P->Mode!=ERunnerMove::Free || P->bMap || P->bTitle || P->bHelp ||
       (P->Eaves && P->Eaves->Journal.bMenu) || LocalCeiling<.68f)return;
    const double Now=P->GetWorld()->GetTimeSeconds();
    if(Now<NextTrade)return;
    struct FWork
    {
        int32 Cue;
        FVector At;
        double Radius,Gain;
    };
    static const FWork Sources[]={
        {0,{-207.55,78.39,-23.42},5.63,.234},
        {0,{-201.18,95.29,-23.81},5.22,.208},
        {0,{-209.84,101.49,-19.01},6.26,.216},
        {0,{-206.18,128.96,-23.64},4.83,.144},
        {1,{-231.13,83.2,-23.85},6.13,.231},
        {1,{-224.77,93.19,-23.92},5.52,.263},
        {1,{-224.36,101.03,-23.85},6.14,.221},
        {2,{-247.16,104.59,-19.71},6.02,.223},
        {2,{-253.28,99.63,-19.68},5.07,.186},
        {2,{-246.43,125.52,-19.71},6.77,.205},
        {3,{-253.87,83.68,-19.63},6.34,.138},
        {3,{-245.73,78.72,-19.7},5.75,.157},
        {3,{-227.6,104.15,-19.19},5.55,.132}
    };
    const FWork* Chosen=nullptr;
    double Closest=.94;
    for(const auto& Spot:Sources)
    {
        if(FMath::Abs(Spot.At.Z-Q.Z)>1.47 || Crafts[Spot.Cue].Until>Now)continue;
        const double D=FVector::Distance(Spot.At,Q)/Spot.Radius;
        if(D<Closest){Closest=D;Chosen=&Spot;}
    }
    if(!Chosen)return;
    const int32 K=Chosen->Cue;
    static const TCHAR* const Root[]={TEXT("DryFringe"),TEXT("PotRim"),TEXT("WoodKey"),TEXT("ChestLid")};
    auto& Bag=Crafts[K];
    int32 Pool[4],N=0;
    for(int32 I=0;I<4;++I)if(I!=Bag.Previous && I!=Bag.Second)Pool[N++]=I;
    const int32 Index=Pool[CraftRandom.RandRange(0,N-1)];
    const FName PieceName(*FString::Printf(TEXT("%s%d"),Root[K],Index+1));
    auto* Wave=Samples.FindRef(PieceName).Get();
    if(!Wave)return;
    if(Index==Bag.Previous || Index==Bag.Second)++Bag.Repeats;
    Bag.Second=Bag.Previous;
    Bag.Previous=Index;
    Bag.Choices|=1<<Index;
    ++Bag.Count;
    const double Rest[]={11.3,7.5,6.1,16.2};
    Bag.Until=Now+Rest[K]*CraftRandom.FRandRange(.922f,1.37f);
    NextTrade=Now+CraftRandom.FRandRange(3.31f,4.17f);
    const float Power=float(Chosen->Gain*(1.-FMath::SmoothStep(.51,1.,Closest)))*LocalCeiling*CraftRandom.FRandRange(.957f,1.033f);
    const float Pitch=CraftRandom.FRandRange(.965f,1.029f);
    UGameplayStatics::PlaySoundAtLocation(P,Wave,Chosen->At*100.,Power,Pitch,0.f,CloseWork);
    if(bListen)UE_LOG(LogTemp,Display,TEXT("BIAN artisan %s %.4f %.5f %.5f"),*PieceName.ToString(),Now,Pitch,Power);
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
