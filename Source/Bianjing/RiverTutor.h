#pragma once

#include "CoreMinimal.h"
#include "Async/Future.h"

struct FRiverTutorServer;

struct FRiverDispute
{
    FString Student, Master;
};

struct FRiverDiscourse
{
    FString Answer;
    TArray<FString> Choices;
    FString Voice;
    int32 Service=0;
    bool bFresh=false;
};

// Plain game-thread state. Network and local inference retain only a copy of the
// last complete exchanges. Nothing from the conversation is saved to disk.
class FRiverTutor
{
public:
    FRiverTutor();
    ~FRiverTutor();
    FRiverTutor(const FRiverTutor&)=delete;
    FRiverTutor& operator=(const FRiverTutor&)=delete;

    void Enter();
    void Leave();
    bool Select(int32 Index);
    void Tick();
    bool Ready() const { return bOpen && !Flight.IsValid() && Lines.Choices.Num()==3; }
    bool IsOpen() const {return bOpen;}
    const FRiverDiscourse& Read() const {return Lines;}
    const FString& Question() const {return Asked;}
    int32 Kept() const {return Logbook.Num();}
    // The folio is a cursor into the same rolling buffer as inference.
    // Zero means the conversation. Positive numbers name completed turns.
    bool Browse(int32 Direction);
    const FRiverDispute* Page() const;
    int32 Folio() const {return Reviewing;}
    int32 Turns=0;
    int32 Generated=0;
    double Start=0.,FirstSeconds=0.;
    const FString& FirstAnswer() const {return Preview;}
private:
    TArray<FRiverDispute> Logbook;
    int32 Reviewing=0;
    TSharedPtr<FRiverTutorServer,ESPMode::ThreadSafe> Server;
    TFuture<FRiverDiscourse> Flight;
    FRiverDiscourse Lines;
    FString Asked,Preview;
    bool bOpen=false;
    double LastSeen=0.;
    int32 Subject=0;
    int32 Topic=0; // Opening topic only. Exchanges live in Logbook.
};
