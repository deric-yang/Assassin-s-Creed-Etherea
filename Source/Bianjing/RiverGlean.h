#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
struct FRiverJournal;
struct FKey;

// A leaf records an observation, never an item grant or a journal waypoint.
// Its stamp is earned by finding the real object. Collection itself is saved.
struct FGleanBook
{
    struct FLeaf
    {
        int32 Section;
        const TCHAR *Key,*Title,*First,*Second,*Place,*Note;
    };
    static constexpr int32 Regions=6;
    static constexpr int32 Leaves=17;
    static const FLeaf Records[Leaves];
    static const TCHAR* Name(int32 Area);
    static int32 Count(const FRiverJournal& J,int32 Area=INDEX_NONE);
    static int32 Begin(int32 Area);
    bool Taken(const FRiverJournal& J)const;
    int32 Index=INDEX_NONE;
    float Age=0.f;
    bool bOpen=false,bPicture=false,bSeal=false;
    void Open(ARiverEaves& H);
    void Close(ARiverEaves& H);
    void Input(ARiverEaves& H,const FKey& K,bool Press,bool Move);
private:
    void Flip(ARiverEaves& H,bool Active);
};
