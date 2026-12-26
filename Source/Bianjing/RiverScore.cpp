#include "RiverSound.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverEaves.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace
{
    enum { Quays, Streets, Fair, College, Temple, Fields, Wine, Masks };
    // An area may contain several named places. Small movements across a lane
    // or around a pavilion must never re-cue an entire composition.
    constexpr const TCHAR* Tunes[]={
        TEXT("Ferry"),TEXT("Bazaar"),TEXT("Peony"),TEXT("Brush"),TEXT("Censer"),TEXT("Kite"),
        TEXT("Stem"),TEXT("Behind")};
    constexpr float WinterGain[]={.436f,.391f,.384f,.426f,.419f,.45f,.457f,.357f};
    static_assert(UE_ARRAY_COUNT(Tunes)==UE_ARRAY_COUNT(WinterGain));
}

int32 URiverSound::District(const FVector& M)
{
    const double X=M.X,Y=M.Y;
    if(X< -166. && M.Z< -4.18)return Masks;
    if(X>=22.15 && X<=128.8 && FMath::Abs(Y+134.6)<32.9)return Wine;
    if(FMath::Abs(Y+134.6)<35.21 && X> -24.1 && X<22.16)return Quays;
    if(X< -97. && Y< -21.43 && Y>=-169.)return Temple;
    if(X>=-97. && X< -49.58 && Y< -89. && Y>=-148.5)return College;
    if(FMath::Abs(Y)>152. || X< -98. || X>151.)return Fields;
    if((X>18.2 && X<54.8 && Y< -35. && Y> -90.2) ||
       (X>102.5 && X<132. && Y>21.8 && Y<50.))return Fair;
    if(FMath::Abs(X)<18.61)return Quays;
    if((Y>77. && (X< -38. || X>78.)) || (X< -51. && Y>33.5) ||
       (X>68. && Y< -77.) || (Y< -100. && X>=-49.58))return Fields;
    return Streets;
}

void URiverSound::OpenScore()
{
    bListen=FParse::Param(FCommandLine::Get(),TEXT("ScoreTest"));
#if WITH_EDITOR
    // For editing across multiple takes, record voices and foley separately
    // from the long music beds. Never enable this during ordinary play.
    bFieldTake=FParse::Param(FCommandLine::Get(),TEXT("RiverTake")) &&
               FParse::Param(FCommandLine::Get(),TEXT("RiverMix")) &&
               FParse::Param(FCommandLine::Get(),TEXT("RiverFieldOnly"));
#endif
    for(const TCHAR* Name:Tunes)
    {
        auto* Clip=River::Asset<USoundBase>(FString(TEXT("Score/SW_"))+Name);
        auto* Chair=Clip && Clip->IsLooping()?UGameplayStatics::CreateSound2D(P,Clip,1.f,1.f,0.f,nullptr,false,false):nullptr;
        if(!Chair || !FMath::IsFinite(Clip->Duration) || Clip->Duration<2.f)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN could not prepare instrument %s"),Name);
            Band.Reset();Scores.Reset();
            return;
        }
        Band.Add(Chair);
        // GetDuration() reports an indefinite sentinel on looping waves.
        // The source's measured duration is needed to wrap a saved cursor.
        Scores.AddDefaulted_GetRef().Duration=Clip->Duration;
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN sound districts %d"),Band.Num());
}

void URiverSound::PlayDistrict(const FVector& M,float Dt)
{
    if(Band.IsEmpty())return;
    // The listening wheel borrows these same voices and cursors. Turn
    // away from the specimen and crossfade back to the actual ward.
    const auto* Eaves=P->Eaves.Get();
    const int32 Selection=Eaves && Eaves->Journal.bMenu && !Eaves->Journal.bDiary?
        Eaves->Journal.Air:INDEX_NONE;
    const bool Chosen=Band.IsValidIndex(Selection);
    const bool Returning=bWheel && !Chosen;
    bWheel=Chosen;
    const int32 Goal=Chosen?Selection:District(M);
    if(Approaching!=Goal){Approaching=Goal;Dwell=0.f;}
    Dwell+=Dt;
    // A narrow collar tolerates a short cut across a boundary. A player who
    // actually stops there still hears the new piece after two seconds.
    if(Goal!=Refrain)
    {
        const bool Fringe=District(M+FVector(2.25,0,0))==Refrain || District(M-FVector(2.25,0,0))==Refrain ||
                          District(M+FVector(0,2.25,0))==Refrain || District(M-FVector(0,2.25,0))==Refrain;
        if(Chosen || Returning || Refrain==INDEX_NONE || Dwell>=(Fringe?2.12f:.716f))
        {
            if(Refrain==INDEX_NONE)
            {
                Scores[Goal].Gain=1.f;
                Passage=1.f;
            }
            else
            {
                ++Changes;
                Passage=0.f;
            }
            FadeLength=Chosen || Returning?2.386f:4.86f;
            Refrain=Goal;
            for(auto& Track:Scores)Track.Origin=Track.Gain;
            if(bListen)UE_LOG(LogTemp,Display,TEXT("BIAN tune %s at %.2f %.2f change %d"),Tunes[Goal],M.X,M.Y,Changes);
        }
    }

    // Interpolate on the unit sphere, including mid-fade reversals. Resetting
    // an interrupted fade to one outgoing track would cut off the earlier room.
    Passage=FMath::Min(1.f,Passage+Dt/FadeLength);
    const float Alpha=FMath::SmoothStep(0.f,1.f,Passage);
    const float Theta=FMath::Acos(FMath::Clamp(Scores[Refrain].Origin,0.f,1.f));
    const bool Settled=Theta<.001f || Passage>=1.f;
    const float Led=Settled?1.f:FMath::Sin(Theta*Alpha)/FMath::Sin(Theta);
    const float Behind=Settled?0.f:FMath::Sin(Theta*(1.f-Alpha))/FMath::Sin(Theta);
    Enter=FMath::Min(4.f,Enter+Dt);
    const auto* Company=P->Crowd.Get();
    const bool Reply=(Company && (Company->SpeechTime>0.f || Company->Breeze.Active() || Company->WaitingForReply())) ||
                     (Eaves && Eaves->Recital.Active());
    const auto Mode=P->Mode;
    const bool Rhythm=Mode==ERunnerMove::Grain || Mode==ERunnerMove::Halcyon ||
        Mode==ERunnerMove::Lantern || Mode==ERunnerMove::Watch || Mode==ERunnerMove::Offer ||
        (Eaves && Mode==ERunnerMove::Courtyard && (Eaves->Current()==ERiverVisit::Music || Eaves->Current()==ERiverVisit::Harp));
    const bool Pages=P->bHelp || P->bMap || (Eaves && Eaves->Journal.bMenu);
    float Duck=(Rhythm?.169f:(Reply?.327f:(Mode==ERunnerMove::Courtyard?.492f:
        ((Pages && !Chosen) || Mode==ERunnerMove::Cuju)?.735f:1.f)));
    if(P->bTitle)Duck*=.773f;
    Duck*=1.f-.95f*PearlBlend;
    Ceiling=FMath::FInterpTo(Ceiling,Duck,Dt,Duck<Ceiling?5.17f:1.34f);
    const float Master=Ceiling*FMath::SmoothStep(.33f,3.61f,Enter);
    for(int32 I=0;I<Scores.Num();++I)
    {
        auto& S=Scores[I];
        S.Gain=S.Origin*Behind+(Refrain==I?Led:0.f);
#if WITH_EDITOR
        if(bFieldTake)continue;
#endif
        auto* C=Band[I].Get();
        if(!IsValid(C))continue;
        if(C->IsPlaying())S.Cursor=FMath::Fmod(S.Cursor+Dt,S.Duration);
        if(S.Gain>0.f || Refrain==I)
        {
            S.Silent=0.f;
            const float Level=FMath::Max(.00003f,S.Gain*Master*WinterGain[I]);
            if(!C->IsPlaying())
            {
                ++S.Starts;
                C->FadeIn(.206f,Level,S.Cursor);
                if(bListen)UE_LOG(LogTemp,Display,TEXT("BIAN start %s number %d at %.3f"),Tunes[I],S.Starts,S.Cursor);
            }
            else C->AdjustVolume(.177f,Level);
        }
        else if(C->IsPlaying())
        {
            if(S.Silent==0.f)C->AdjustVolume(.183f,.00001f);
            S.Silent+=Dt;
            if(S.Silent>.449f)C->Stop();
        }
    }
}
