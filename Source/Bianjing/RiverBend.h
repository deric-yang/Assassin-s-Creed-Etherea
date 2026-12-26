#pragma once

#include "CoreMinimal.h"

namespace River::Bend
{
    // 50 cm survey intervals. Work in UE centimetres. Index directly
    // because the ripple solver makes thousands of wet tests per move.
    inline constexpr int16 Sections[][3] = {
#include "RiverBendSoundings.inl"
    };
    static_assert(UE_ARRAY_COUNT(Sections)==161);
    inline bool Here(double Y){return Y> -17000. && Y< -9000.;}
    inline double X(double Y,int32 Index)
    {
        const double U=FMath::Clamp((Y+17000.)*.02,0.,160.);
        const int32 I=FMath::Min(159,static_cast<int32>(U));
        return FMath::Lerp(double(Sections[I][Index]),double(Sections[I+1][Index]),U-I);
    }
    inline bool Wet(double East,double South)
    {
        if(!Here(South))return FMath::Abs(East)<=1306. && FMath::Abs(South)<25000.;
        return East>=X(South,0)-6. && East<=X(South,1)+6.;
    }
    inline double Offset(int Sign,double South)
    {
        if(!Here(South))return 0.;
        return X(South,Sign<0?0:1)-Sign*1300.;
    }
    inline double Course(double Y)
    {
        // Smooth a metre of water to keep the gunwale, wake and
        // passengers turning together at the shoulder of the bend.
        return Here(Y)?FMath::RadiansToDegrees(FMath::Atan2(X(Y-112.,2)-X(Y+112.,2),224.)):0.;
    }
}
