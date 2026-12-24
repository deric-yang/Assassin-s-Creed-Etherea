#include "RiverJournal.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverSound.h"
#include "Engine/Texture2D.h"
#include "InputCoreTypes.h"

namespace
{
void OpenSilk(ARiverEaves& H,const FBianTale& T,bool Opening=false)
{
    // Only keep the open sheet alive. The next town can quietly evict it.
    const auto& J=H.Journal;
    const bool Last=Opening && J.Parting.Book>=3;
    if(!GUsingNullRHI)H.AfterSilk=River::Asset<UTexture2D>(TEXT("Scroll/T_Leaf")+(Last?FString(TEXT("First")):T.Key));
    if(H.Player && H.Player->Sound)H.Player->Sound->Cue("Rustle");
}
bool TurnLeaf(const FKey& K)
{
    return K==EKeys::Enter || K==EKeys::E || K==EKeys::SpaceBar ||
           K==EKeys::LeftMouseButton || K==EKeys::Gamepad_FaceButton_Bottom ||
           K==EKeys::Gamepad_FaceButton_Left;
}
}

void FRiverJournal::Fade(ARiverEaves& H)
{
    if(!Tales.IsValidIndex(Colloquy))return;
    auto& T=Tales[Colloquy];
    const auto& D=T.Now();
    const bool Moving=T.Cast.ContainsByPredicate([&](const auto& A)
    {
        const auto& S=H.Sites[A.Site];
        const auto& Next=T.Point(A);
        return !S.Mark.Equals(Next.Stand,1.) || FMath::Abs(FMath::UnwindDegrees(Next.Facing-S.Face))>1.;
    });
    // Revisiting an already settled conversation never replays the finale.
    if(!Moving && !bEpilogue)return;
    Parting={};
    auto& V=Parting;
    V.bOpen=true;
    V.Book=Colloquy;
    V.Life=1.274f;
    if(bEpilogue && D.bEnd)
    {
        V.Caption=D.Id;
        V.Face=T.Cast.IndexOfByPredicate([&](const auto& A){return A.Key==D.Afterword;});
        if(V.Face<0)V.Face=0;
        // The voice heard over the silk belongs to a different witness.
        if(T.Cast[V.Face].Site==H.Selected)V.Face=(V.Face+1)%T.Cast.Num();
        const auto& Word=D.Lines.FindChecked(T.Cast[V.Face].Key);
        V.Life=2.12f+FMath::Max(4.1f,H.Recital.Length(Word.Voice));
        if(!Word.Observation.IsEmpty())V.Life=FMath::Max(V.Life,2.12f+.158f*(Word.Observation.Len()+Word.Line.Len()));
        OpenSilk(H,T);
    }
    H.Player->MoveDuration=H.Exit+V.Life;
}

void FRiverJournal::Reveal(ARiverEaves& H)
{
    auto& V=Parting;
    if(!V.bOpen || V.bLeaf)return;
    V.Age=H.Act-H.Exit;
    if(!V.bMoved && V.Age>=.528f)
    {
        // The camera is already at the shoulder, hidden under opaque ink.
        // Release the old face and lighting before updating any live mark.
        V.bMoved=true;
        H.Focal=INDEX_NONE;
        H.CloseLens();
        Relocate(H);
    }
    if(!V.bSpoken && V.Showing() && V.Age>=1.f && !V.bLeaving)
    {
        V.bSpoken=true;
        const auto& T=Tales[V.Book];
        Echo=T.Now().Lines.FindChecked(T.Cast[V.Face].Key).Voice;
    }
}

void FRiverJournal::EndPainting(ARiverEaves& H)
{
    if(!Parting.bOpen)return;
    Echo.Reset();
    H.AfterSilk=nullptr;
    Parting={};
}

bool FRiverJournal::Review(ARiverEaves& H)
{
    if(!bMenu || !bDiary || bReview || !Tales.IsValidIndex(Book))return false;
    const auto& T=Tales[Book];
    const auto* Leaf=Recall();
    const auto& D=Leaf?*Leaf:T.Now();
    if(D.bEnd && !T.Endings.Contains(D.Id))return false;
    Parting={};
    auto& V=Parting;
    V.bOpen=V.bLeaf=true;
    V.Book=Book;
    V.Caption=D.Id;
    V.Face=Leaf?Witness:T.Cast.IndexOfByPredicate([&](const auto& A){return A.Key==D.Afterword;});
    if(!T.Cast.IsValidIndex(V.Face))V.Face=0;
    Echo.Reset();
    OpenSilk(H,T,!D.bEnd);
    return true;
}

bool FRiverJournal::PageKey(ARiverEaves& H,const FKey& K)
{
    auto& V=Parting;
    const bool Back=K==EKeys::Escape || K==EKeys::BackSpace || K==EKeys::Gamepad_FaceButton_Right ||
        K==EKeys::F || K==EKeys::Gamepad_RightThumbstick || K==EKeys::RightMouseButton;
    if(!V.bLeaf)
    {
        if((Back || TurnLeaf(K)) && V.Showing() && V.Age>.24f && !V.bLeaving)
        {
            V.bLeaving=true;
            Echo.Reset();
            V.Life=FMath::Min(V.Life,FMath::Max(V.Age+.51f,1.274f));
            H.Player->MoveDuration=H.Exit+V.Life;
        }
        return true;
    }
    if(Back || K==EKeys::N || K==EKeys::Tab)
    {
        EndPainting(H);
        if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        return true;
    }
    const int Delta=(K==EKeys::Q || K==EKeys::Gamepad_RightTrigger || K==EKeys::Right || K==EKeys::D ||
        K==EKeys::Gamepad_DPad_Right)?1:(K==EKeys::Gamepad_LeftTrigger || K==EKeys::Left ||
        K==EKeys::A || K==EKeys::Gamepad_DPad_Left)?-1:0;
    if((Delta || TurnLeaf(K)) && Tales[V.Book].Found())
    {
        const auto& T=Tales[V.Book];
        V.Face=(V.Face+Delta+T.Cast.Num())%T.Cast.Num();
        const auto& Word=T.Scenes.FindChecked(V.Caption).Lines.FindChecked(T.Cast[V.Face].Key);
        if(Delta || Echo!=Word.Voice)Echo=Word.Voice;
        else Echo.Reset();
    }
    return true;
}
