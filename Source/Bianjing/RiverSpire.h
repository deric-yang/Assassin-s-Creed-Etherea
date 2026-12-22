#pragma once
#include "CoreMinimal.h"

namespace River
{
    struct FSutraCourt
    {
        FVector Foot;
        double Yaw;
        double Length;
        double Offset;
        FVector World(double U,double V,double Z=0.) const
        {
            return Foot+FRotator(0,Yaw,0).RotateVector(FVector(U,V,Z));
        }
        FVector Local(const FVector& At)const
        {
            return FRotator(0,Yaw,0).UnrotateVector(At-Foot);
        }
    };
    // Shared by court detection, itinerary and the winding stair fixtures.
    // The collision pieces are authored in metres in Tools/sutra_plan.py.
    inline const FSutraCourt Courts[]={
        {{-3711.,-12173.,0.},90.,3273.,0.},
        {{10465.3,10378.3,0.},-90.,2178.3,-97.},
        {{-15336.,-896.6,0.},0.,8036.,-476.},
        {{-16300.,-13300.,2210.},0.,1700.,0.}
    };
    constexpr double GalleryZ=3388.;
    constexpr int32 SutraPage=24;
    inline int32 CourtAt(const FVector& Point)
    {
        for(int32 I=0;I<UE_ARRAY_COUNT(Courts);++I)
        {
            const FSutraCourt& C=Courts[I];
            const FVector P=C.Local(Point);
            if(P.X>=-1461. && P.X<=C.Length && FMath::Abs(P.Y)<1247.)return I;
        }
        return INDEX_NONE;
    }
    inline const TCHAR* CourtName(int32 I)
    {
        static constexpr const TCHAR* Names[]={TEXT("月轮塔"),TEXT("听潮塔"),TEXT("栖云塔"),TEXT("含章塔")};
        return I>=0 && I<UE_ARRAY_COUNT(Names)?Names[I]:TEXT("");
    }
}
