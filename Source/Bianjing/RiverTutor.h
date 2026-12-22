#pragma once

#include "CoreMinimal.h"

struct FRiverDispute
{
    FString Student, Master;
};

struct FRiverDiscourse
{
    FString Answer, Title, Recording;
    TArray<FString> Choices;
};

// All answers and all links are authored. There is no request or pending
// state between selecting a question and reading the next three options.
class FRiverTutor
{
public:
    void Enter();
    void Leave();
    bool ChangeSubject();
    bool Select(int32 Index);
    bool Ready() const {return bOpen && Lines.Choices.Num()==3;}
    bool IsOpen() const {return bOpen;}
    const FRiverDiscourse& Read() const {return Lines;}
    const FString& Question() const {return Asked;}
    int32 Kept() const {return Logbook.Num();}
    int32 Subjects() const {return Openings.Num();}
    int32 Slate() const {return Opening;}
    int32 Answers() const {return Library.Num();}
    bool CheckLinks() const;
    // The folio holds ten complete turns, including those on other topics.
    bool Browse(int32 Direction);
    const FRiverDispute* Page() const;
    int32 Folio() const {return Reviewing;}
    int32 Turns=0;
private:
    struct FEntry
    {
        FString Title, Question, Answer, Recording;
        int32 Links[3]{};
    };
    TArray<FEntry> Library,Openings;
    TArray<FRiverDispute> Logbook;
    int32 Reviewing=0,Opening=-1,Next[3]{};
    FRiverDiscourse Lines;
    FString Asked;
    bool bOpen=false;
    uint64 Latest=MAX_uint64;
    bool Load();
    void Display(const FEntry& Entry);
};
