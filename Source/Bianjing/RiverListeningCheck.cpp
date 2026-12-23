#include "RiverProbe.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "InputKeyEventArgs.h"
#include "Components/AudioComponent.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"

// Real controller, three ceiling pieces, trial and error, exit in transit,
// six complete fades, two interrupted fades and a readable, isolated save.
void ARiverProbe::HearWheel(float Dt)
{
    auto& H=*P->Eaves;
    auto& L=H.Listening;
    auto& J=H.Journal;
    auto* A=P->Sound.Get();
    const bool Score=FParse::Param(FCommandLine::Get(),TEXT("ScoreTest"));
    const double T=Seconds-MarkSeconds;
    const auto* Spot=H.Sites.FindByPredicate([](auto& S){return S.Tag==TEXT("Sightline");});
    auto Fail=[&](const TCHAR* What){
        UE_LOG(LogTemp,Error,TEXT("BIAN wheel %s part %d tick %.4f well %d moving %d menu %d song %d area %d"),
            What,RouteStep,T,L.Sheet,int32(L.Busy()),int32(J.bMenu),J.Air,A?A->Refrain:-1);
        Finish(false,What);
    };
    if(!Spot || !J.bReady || !J.bIsolated || J.bWritable || !J.Path.IsEmpty() || (Score && (!A || A->Scores.Num()!=6)))
    {Fail(TEXT("Unsafe visit or score unavailable"));return;}
    if(P->Resets!=StartResets || T>8.){Fail(TEXT("Unable to resume"));return;}
    auto Next=[&](int To){RouteStep=To;MarkSeconds=Seconds;};
    auto Key=[&](FKey K)
    {
        if(auto* PC=Cast<ARiverController>(P->GetController()))
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
        }
    };
    auto Answer=[&](int Which)
    {
        const int Before=H.Clicks;
        if(Which==0)P->ResponseOne();else if(Which==1)P->ResponseTwo();else P->ResponseThree();
        return H.Clicks==Before+1;
    };
    if(Score && A->Refrain>=0)
    {
        double Power=0.;
        for(auto& S:A->Scores)Power+=S.Gain*S.Gain;
        Peak(TEXT("pod_mix_drift"),FMath::Abs(Power-1.));
        if(FMath::Abs(Power-1.)>.001){Fail(TEXT("Power dip"));return;}
    }
    auto Playing=[&](int Id)
    {
        if(!Score)return true;
        if(A->Refrain!=Id || A->Passage<1.f || A->Scores[Id].Gain!=1.f ||
            !A->Band[Id] || !A->Band[Id]->IsPlaying())return false;
        for(int I=0;I<6;++I)
            if(I!=Id && A->Scores[I].Gain>.0001f)return false;
        return true;
    };
    if(RouteStep==0)
    {
        if(Seconds<.52f)return;
        for(int32 I=0;I<3;++I)
        {
            auto* Piece=L.Roundels[I];
            if(!Piece || !Piece->IsVisible() || !Piece->GetProcMeshSection(0) ||
               FVector::Distance(Piece->GetComponentLocation(),FRiverListening::Centre(I))>.17)
            {Fail(TEXT("Well boss missing"));return;}
            Trait(TEXT("inlay_faces"),Piece->GetProcMeshSection(0)->ProcIndexBuffer.Num()/3.);
        }
        if(J.Satchel.Num()!=4 || J.Air>=0){Fail(TEXT("Unclean case"));return;}
        Stand(Spot->Mark+FVector(.0,49.,.0),Spot->Face);
        Next(1);return;
    }
    if(RouteStep==1 || RouteStep==3 || RouteStep==20)
    {
        if(T<.697 || P->Mode!=ERunnerMove::Free)return;
        if(H.Nearest()!=Spot){Fail(TEXT("Seat occupied"));return;}
        P->Use();
        if(H.Current()!=ERiverVisit::Wells || !L.Busy() || Answer(0))
        {Fail(TEXT("Unlock too early"));return;}
        Next(RouteStep+1);return;
    }
    if(RouteStep==2)
    {
        if(T<1.71)return;
        Plate(0,TEXT("Lift"));
        P->Use();Next(3);return;
    }
    if(RouteStep==4)
    {
        if(T>.98)Plate(0,TEXT("Seat"));
        if(T>2.66)Plate(0,TEXT("Ribs"));
        if(T<4.31 || L.Busy())return;
        if(FVector::Distance(P->GetActorLocation(),Spot->Mark+FVector(.0,.0,92.15))>5. ||
          L.Sheet || L.bRead || H.Choices.Num()!=3){Fail(TEXT("Missing first riddle"));return;}
        Index=0;Next(5);return;
    }
    if(RouteStep==5)
    {
        if(L.Busy() || T<1.181)return;
        if(L.Sheet!=Index || H.Choices.Num()!=3 || !H.Aside.Contains(Index==0?TEXT("西井"):Index==1?TEXT("中井"):TEXT("东井")))
        {Fail(TEXT("Wrong sheet after slide"));return;}
        Plate(0,FString::Printf(TEXT("Well%d"),Index));
        if(T<1.381)return;
        const auto Before=H.Speech;
        if(!Answer(Index) || Answer(Index) || J.Satchel.Num()!=4 || L.Sheet!=Index ||
           H.Speech==Before || L.Busy() || H.Choices.Num()!=3)
        {Fail(TEXT("Invalid answer gained the wheel"));return;}
        Trait(TEXT("corrected_apart"));Next(6);return;
    }
    if(RouteStep==6)
    {
        if(T<1.445)return;
        Plate(0,FString::Printf(TEXT("Avoid%d"),Index));
        if(T<1.71)return;
        if(!Answer((Index+1)%3) || Answer(1)){Fail(TEXT("No correct response"));return;}
        if(++Index<3){Next(5);return;}
        if(!L.bRead || !J.Satchel.Contains(TEXT("MoonHares")) || J.Satchel.Num()!=5 ||
           J.Reward(H,TEXT("MoonHares"))){Fail(TEXT("No unique wheel"));return;}
        Next(7);return;
    }
    if(RouteStep==7)
    {
        if(T<1.531)return;
        Plate(0,TEXT("Copper"));
        if(T<1.746)return;
        if(!Answer(0)){Fail(TEXT("No replay"));return;}
        Next(8);return;
    }
    if(RouteStep==8)
    {
        if(T>2.39)Plate(0,TEXT("Middle"));
        if(T<4.951 || L.Busy())return;
        Plate(0,TEXT("Written"));
        if(!L.bRead || !H.Speech.Contains(TEXT("手记一")) || L.Sheet)
        {Fail(TEXT("Missing first postscript"));return;}
        P->Use();Next(9);return;
    }
    if(RouteStep==9)
    {
        if(T<2.892 || P->Mode!=ERunnerMove::Free)return;
        const auto Path=FPaths::ConvertRelativePathToFull(RootFolder/TEXT("Wheel.json"));
        if(!FPaths::IsUnderDirectory(Path,FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"))))
        {Fail(TEXT("Unsafe test path"));return;}
        J.Path=Path;J.bWritable=true;J.Persist();
        const bool Saved=J.bWritable;
        J.bWritable=false;J.Path.Reset();
        FRiverJournal Trial;Trial.Tales=J.Tales;Trial.Ware=J.Ware;Trial.Path=Path;
        if(!Saved || !Trial.Restore() || !Trial.Satchel.Contains(TEXT("MoonHares")) || Trial.Air!=INDEX_NONE)
        {Fail(TEXT("No save"));return;}
        if(!Playing(4)){Fail(TEXT("No incense score"));return;}
        Key(EKeys::B);Key(EKeys::Left);Key(EKeys::Left);
        if(!J.bMenu || J.Page!=5 || !J.Selected() || J.Selected()->Key!=TEXT("MoonHares"))
        {Fail(TEXT("Not among treasures"));return;}
        Next(10);return;
    }
    if(RouteStep==10)
    {
        if(T<1.138)return;
        Plate(0,TEXT("Treasure"));
        if(T<1.368)return;
        if(!InspectCase())
        {Fail(TEXT("Model missing"));return;}
        Index=0;Key(EKeys::Enter);Next(11);return;
    }
    if(RouteStep==11)
    {
        if(J.Air!=Index){Fail(TEXT("Track did not advance"));return;}
        if(T<3.168)return;
        if(!Playing(Index)){Fail(TEXT("Other track still playing"));return;}
        Plate(0,FString::Printf(TEXT("Air%d"),Index));
        if(T<3.391)return;
        if(!InspectCase()){Fail(TEXT("Unlit tune"));return;}
        Trait(TEXT("winds_heard"));
        if(++Index<6){Key(EKeys::Enter);Next(11);return;}
        Key(EKeys::Q);Next(12);return;
    }
    if(RouteStep==12)
    {
        if(T<1.413)return;
        Plate(0,TEXT("Six"));
        if(T<1.713)return;
        if(!InspectCase() || J.Turned<1. || !Playing(5)){Fail(TEXT("No reverse"));return;}
        Key(EKeys::Enter);Next(13);return;
    }
    if(RouteStep==13)
    {
        if(T<.849)return;
        if(J.Air!=0 || (Score && (A->Refrain!=0 || A->Scores[5].Gain<.079f || A->Scores[0].Gain<.079f)))
        {Fail(TEXT("Cut instead of fade"));return;}
        Key(EKeys::R);Next(14);return;
    }
    if(RouteStep==14)
    {
        if(T<3.167)return;
        if(J.Air!=INDEX_NONE || !Playing(4)){Fail(TEXT("No return on reset"));return;}
        Key(EKeys::Enter);Next(15);return;
    }
    if(RouteStep==15)
    {
        if(T<1.681)return;
        Key(EKeys::Right);Next(16);return;
    }
    if(RouteStep==16)
    {
        if(T<3.112)return;
        if(J.Air!=INDEX_NONE || !Playing(4)){Fail(TEXT("Tune leaked into other tab"));return;}
        Key(EKeys::Left);Key(EKeys::Enter);Next(17);return;
    }
    if(RouteStep==17)
    {
        if(T<3.111)return;
        if(!Playing(0)){Fail(TEXT("No recovery"));return;}
        Key(EKeys::Escape);Next(18);return;
    }
    if(RouteStep==18)
    {
        if(T<3.167)return;
        if(J.bMenu || J.Air!=INDEX_NONE || !Playing(4) || P->bQuitConfirm)
        {Fail(TEXT("Escape leaked"));return;}
        Next(20);return;
    }
    if(RouteStep==21)
    {
        if(L.Busy() || T<3.681)return;
        if(!L.bRead || L.Sheet!=1 || !H.Speech.Contains(TEXT("手记二")) || !Answer(2))
        {Fail(TEXT("No second postscript"));return;}
        Next(22);return;
    }
    if(RouteStep==22)
    {
        if(L.Busy() || T<3.767)return;
        Plate(0,TEXT("Revisit"));
        if(!H.Speech.Contains(TEXT("手记三")) || J.Satchel.Num()!=5)
        {Fail(TEXT("No third postscript"));return;}
        P->Use();Next(23);return;
    }
    if(T<3.1 || P->Mode!=ERunnerMove::Free)return;
    Finish(H.Visits==3 && Traits.FindRef(TEXT("winds_heard"))==6 && Traits.FindRef(TEXT("corrected_apart"))==3 &&
        (!Score || Playing(4)),TEXT("Three carved wells, interrupted reading, saved bronze, all six refrains and recovery"));
}
