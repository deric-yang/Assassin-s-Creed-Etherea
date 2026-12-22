#include "RiverTutor.h"
#include "RiverAssets.h"

bool FRiverTutor::Load()
{
    if(!Openings.IsEmpty())return true;
    const auto Data=River::Read(TEXT("Vellum"));
    if(!Data.IsValid())return false;
    double Version=0;
    if(!Data->TryGetNumberField(TEXT("version"),Version) || Version!=1.)return false;
    TSet<FString> IDs;
    auto Fill=[&](const TCHAR* Name,TArray<FEntry>& Out,bool bIntro)
    {
        const TArray<TSharedPtr<FJsonValue>>* Values=nullptr;
        if(!Data->TryGetArrayField(Name,Values) || Values->IsEmpty() || Values->Num()>4096)return false;
        for(auto& Value:*Values)
        {
            const TSharedPtr<FJsonObject>* Obj;
            if(!Value->TryGetObject(Obj))return false;
            auto& Entry=Out.AddDefaulted_GetRef();
            const TArray<TSharedPtr<FJsonValue>>* Follow=nullptr;
            if(!(*Obj)->TryGetStringField(TEXT("ask"),Entry.Question) || Entry.Question.IsEmpty()!=bIntro ||
               !(*Obj)->TryGetStringField(TEXT("title"),Entry.Title) || Entry.Title.IsEmpty() ||
               !(*Obj)->TryGetStringField(TEXT("id"),Entry.Recording) || Entry.Recording.IsEmpty() ||
               !(*Obj)->TryGetStringField(TEXT("answer"),Entry.Answer) || Entry.Answer.IsEmpty() ||
               !(*Obj)->TryGetArrayField(TEXT("links"),Follow) || Follow->Num()!=3 ||
               IDs.Contains(Entry.Recording))return false;
            IDs.Add(Entry.Recording);
            for(int32 I=0;I!=3;++I)
            {
                double N=0.;
                if(!(*Follow)[I]->TryGetNumber(N) || N<0. || N>=4096. || N!=double(int32(N)))return false;
                Entry.Links[I]=int32(N);
            }
        }
        return true;
    };
    if(!Fill(TEXT("lines"),Library,false) || !Fill(TEXT("openings"),Openings,true) || !CheckLinks())
    {
        Library.Reset();Openings.Reset();return false;
    }
    return true;
}

bool FRiverTutor::CheckLinks() const
{
    TSet<int32> Seen;
    TArray<int32> Pending;
    for(const auto& Intro:Openings)
        for(const int32 K:Intro.Links)Pending.Add(K);
    while(!Pending.IsEmpty())
    {
        const int32 N=Pending.Pop(EAllowShrinking::No);
        if(Seen.Contains(N))continue;
        if(!Library.IsValidIndex(N))return false;
        Seen.Add(N);
        const auto& Entry=Library[N];
        for(const int32 K:Entry.Links)
        {
            if(N==K || !Library.IsValidIndex(K))return false;
            Pending.Add(K);
        }
    }
    auto Valid=[this](const TArray<FEntry>& Entries)
    {
        for(const FEntry& Entry:Entries)
            for(int I=0;I<3;++I)
                if(Library[Entry.Links[I]].Question==Library[Entry.Links[(I+1)%3]].Question)return false;
        return true;
    };
    return !Seen.IsEmpty() && Seen.Num()==Library.Num() && Valid(Library) && Valid(Openings);
}

void FRiverTutor::Display(const FEntry& Entry)
{
    Lines.Title=Entry.Title;
    Lines.Recording=Entry.Recording;
    Lines.Answer=Entry.Answer;
    Lines.Choices.Reset(3);
    for(int I=0;I!=3;++I)
    {
        Next[I]=Entry.Links[I];
        Lines.Choices.Add(Library[Next[I]].Question);
    }
}

void FRiverTutor::Enter()
{
    if(bOpen)return;
    bOpen=true;
    if(!Load())
    {
        UE_LOG(LogTemp,Error,TEXT("Minglun Hall: missing or invalid question book"));
        Lines.Answer=TEXT("书册散了页，待我把线重新穿好。");
        return;
    }
    Opening=(Opening+1)%Openings.Num();
    Display(Openings[Opening]);
}

bool FRiverTutor::ChangeSubject()
{
    if(!Ready() || Reviewing || Latest==GFrameCounter)return false;
    Latest=GFrameCounter;
    Opening=(Opening+1)%Openings.Num();
    Display(Openings[Opening]);
    return true;
}

bool FRiverTutor::Select(int32 Index)
{
    if(!Ready() || Reviewing || Latest==GFrameCounter || !Lines.Choices.IsValidIndex(Index))return false;
    Latest=GFrameCounter;
    const auto& Entry=Library[Next[Index]];
    Asked=Entry.Question;
    if(Logbook.Num()>=10)Logbook.RemoveAt(0,1,EAllowShrinking::No);
    Logbook.Add({Asked,Entry.Answer});
    ++Turns;
    Display(Entry);
    return true;
}

void FRiverTutor::Leave()
{
    Reviewing=0;
    bOpen=false;
}
const FRiverDispute* FRiverTutor::Page() const
{
    const int32 Index=Reviewing-(Turns-Kept()+1);
    return bOpen && Reviewing>0 && Logbook.IsValidIndex(Index)?&Logbook[Index]:nullptr;
}
bool FRiverTutor::Browse(int32 Direction)
{
    if(!bOpen || !Kept())return false;
    const int32 Before=Reviewing;
    if(Direction<0)Reviewing=Reviewing?FMath::Max(Turns-Kept()+1,Reviewing-1):Turns;
    else if(Direction>0 && Reviewing && Reviewing<Turns)++Reviewing;
    else Reviewing=0;
    return Before!=Reviewing;
}
