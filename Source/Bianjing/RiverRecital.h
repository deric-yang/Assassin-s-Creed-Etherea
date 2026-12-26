#pragma once
#include "CoreMinimal.h"
class ARiverEaves;
class UAudioComponent;
struct FVisitor;

// One foreground line or one passer-by, never a queue of stale replies.
// A strong reference is held by the playing component until auto-destroy.
struct FRiverRecital
{
    struct FPorch
    {
        FString Key,Name,Text;
        int32 Person=INDEX_NONE;
        float Again=0.f;
    };
    TArray<FPorch> Porches;
    TMap<FString,float> Seconds;
    TMap<FString,FString> Lines;
    int32 Requests=0,Started=0,Missing=0,Calls=0;
    TMap<FString,int32> Poses;
    int32 Fitted=0,FixedVisages=0,Vowels=0;
    void Dress(FVisitor& N,int32 Index);
    void Expression(FVisitor& N,int32 Index,const FVector& Aim,bool Attentive,double Distance);
    FString Last,Caption,Speaker;
    bool Active()const{return Remaining>0.f;}
    bool Reading(const FString& Id)const;
    float Length(const FString& Id)const{return Seconds.FindRef(Id);}
    void Open(ARiverEaves& H);
    void Step(ARiverEaves& H,float Dt);
    void Hush();
private:
    friend class ARiverProbe;
    int32 Visit=-1,Press=-1,Reader=INDEX_NONE;
    float Elapsed=0.f,Remaining=0.f,Next=3.8f;
    TWeakObjectPtr<UAudioComponent> Audio;
    FRandomStream Fortune{136898};
    bool Listen(ARiverEaves& H);
    void Speak(ARiverEaves& H,const FString& Key,int32 At=INDEX_NONE);
    bool bTest=false;
    TMap<FString,TArray<FString>> Styles;
    TMap<FString,int32> Worn;
    TArray<uint8> Frames;
    int32 Track=INDEX_NONE,Talker=INDEX_NONE;
    float Began=0.f;
    void LoadMouths();
};
