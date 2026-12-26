#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/AudioComponent.h"

void ARiverProbe::ScoreRoute(float Dt)
{
    if(!P->Sound || P->Sound->Band.Num()!=8 || !P->Sound->Beds.Contains("Banquet") || !P->Sound->Beds.Contains("Sunken"))
    {
        Finish(false,TEXT("Start with audio enabled and all eight pieces and two room tones installed"));return;
    }
    auto& Sound=*P->Sound;
    struct FCheck { FVector Point; int32 Tune; float Time; };
    static const FCheck Crossings[]={
        {{-31,-1.5,1},1,9.21f},{{-18.2,10.,2.},1,1.2f},{{-21.,11.,2.},1,1.5f},
        {{2.,0.,6.},0,10.f},{{0.,-62.,6.},0,2.3f},
        {{28.,-53.,3.},2,10.f},{{37.,-73.,3.},2,3.4f},{{33.,-41.,3.},2,2.5f},
        {{-72.,-109.,5.},3,11.f},{{-68.,-133.,5.},3,2.3f},
        {{-115.,-53.,7.},4,12.4f},{{-154.,-121.,30.},4,4.f},
        {{120.,208.,3.},5,10.4f},{{-88.,-205.,4.},5,1.42f},
        {{-4.,18.,4.},0,1.53f},{{-32.,-12.,4.},1,1.58f},
        {{0.,30.,4.},0,7.18f},{{-139.,-82.,21.},4,10.43f},
        {{82.95,-134.60,8.54},6,9.75f},{{90.,-127.8,21.47},6,2.23f},
        {{46.,-135.,5.96},6,2.14f},{{-225.,-7.41,-23.94},7,10.36f}};
    const bool Long=Name.Contains(TEXT("Sustain"));
    static const FCheck Hold[]={
        {{39.,-70.,4.},2,101.f},{{-31.,-2.,2.},1,7.72f},{{33.,-46.,4.},2,10.6f}};
    const int32 Count=Long?UE_ARRAY_COUNT(Hold):UE_ARRAY_COUNT(Crossings);
    if(Index==Count)
    {
        int32 Started=0,Active=0;
        for(int32 I=0;I<Sound.Scores.Num();++I)
        {
            const auto& S=Sound.Scores[I];
            if(S.Starts>0)++Started;
            if(Sound.Band[I]->IsPlaying())++Active;
            Peak(*FString::Printf(TEXT("cue_%d_starts"),I),S.Starts);
        }
        Peak(TEXT("tunes"),Started);
        Peak(TEXT("transitions"),Sound.Changes);
        bool Good=Long?(Sound.Scores[2].Starts==2 && Sound.Scores[2].Cursor>19.f &&
            Sound.Scores[2].Cursor<28.f && Sound.Changes==2):
            (Started==8 && Sound.Changes==11 && Sound.Scores[2].Starts==1 && Sound.Scores[0].Starts==2 &&
             Sound.Scores[4].Starts==2 && Traits.FindRef(TEXT("simultaneous"))>=3.);
        Finish(Good && Active==1,TEXT("Regional score, neighbouring places, interrupted fades and reprise"));
        return;
    }
    const auto& A=Long?Hold[Index]:Crossings[Index];
    if(!RouteAction)
    {
        Stand(A.Point*100.,0.);
        P->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
        MarkSeconds=Seconds;RouteAction=1;
    }
    const float At=Seconds-MarkSeconds;
    if(Sound.Refrain!=INDEX_NONE)
    {
        double Power=0.;
        int32 CountPlaying=0;
        for(int32 I=0;I<Sound.Scores.Num();++I)
        {
            const auto& S=Sound.Scores[I];
            if(S.Gain>.001f && !Sound.Band[I]->IsPlaying())
            {Finish(false,TEXT("Missing audible playback"));return;}
            if(S.Gain>.001f)++CountPlaying;
            Power+=S.Gain*S.Gain;
        }
        Peak(TEXT("simultaneous"),CountPlaying);
        Peak(TEXT("power_error"),FMath::Abs(Power-1.));
        if(!FMath::IsFinite(Power) || FMath::Abs(Power-1.)>.002)
        {Finish(false,TEXT("Gain discontinuity"));return;}
    }
    if(At<A.Time)return;
    if(Sound.Refrain!=A.Tune || (A.Time>6. && Sound.Scores[A.Tune].Gain<.995f))
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN route %d tune %d expected %d"),Index,Sound.Refrain,A.Tune);
        Finish(false,TEXT("Unstable regional assignment"));return;
    }
    ++Index;RouteAction=0;
}
