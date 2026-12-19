#pragma once
#include "CoreMinimal.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

// Additional optical coverage of the static set. See Tools/river_sightfield.py.
// The cells are independent of an actor's physics or navigation channels.
struct FRiverCover
{
    TArray<uint8> Cells;
    TMap<FIntVector,int32> Lookup;
    void Read()
    {
        Lookup.Reset();
        if(!FFileHelper::LoadFileToArray(Cells,*(FPaths::ProjectContentDir()/TEXT("River/Data/Lens.bricks"))) ||
            Cells.Num()<8 || FMemory::Memcmp(Cells.GetData(),"VIS1",4)!=0)return;
        uint32 Count=0;
        FMemory::Memcpy(&Count,Cells.GetData()+4,4);
        if(int64(Count)*76+8!=Cells.Num())return;
        Lookup.Reserve(Count);
        for(int32 I=8;I<Cells.Num();I+=76)
        {
            int32 Key[3];
            FMemory::Memcpy(Key,Cells.GetData()+I,12);
            Lookup.Add(FIntVector(Key[0],Key[1],Key[2]),I+12);
        }
    }
    bool Solid(FVector Point) const
    {
        const FIntVector Index(FMath::FloorToInt(Point.X*.1),FMath::FloorToInt(Point.Y*.1),FMath::FloorToInt(Point.Z*.1));
        const int32* Offset=Lookup.Find(FIntVector(Index.X>>3,Index.Y>>3,Index.Z>>3));
        return Offset && (Cells[*Offset+(Index.X&7)*8+(Index.Y&7)]&(1<<(Index.Z&7)))!=0;
    }
    bool Hidden(FVector Eye,FVector Focus) const
    {
        const FVector Direction=(Focus-Eye).GetSafeNormal();
        const double Range=(Focus-Eye).Size()-16.;
        for(double D=6.;D<Range;D+=5.)
            if(Solid(Eye+D*Direction))return true;
        return false;
    }
    double Cost(FVector Eye,FVector Head,FVector Side) const
    {
        double Score=Hidden(Eye,Head)?230.:0.;
        for(double Offset:{13.,-13.})for(double H:{-15.,8.})
            if(Hidden(Eye,Head+Offset*Side+FVector(0,0,H)))Score+=31.;
        return Score;
    }
};
