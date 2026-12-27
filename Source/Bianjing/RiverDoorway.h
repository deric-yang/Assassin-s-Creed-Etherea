#pragma once
#include "CoreMinimal.h"

// A folded plan at an atlas address. The city painting shows the mouth of
// the well. Only these plans use coordinates on the other side of the rock.
namespace River::Doorway
{
    constexpr int32 Paper=72, Clay=73, Wood=74, Pool=75, Music=76, Dance=77, Rouge=78, Bath=79;
    inline bool Lane(int32 Page){return Page>=Paper && Page<=Pool;}
    inline bool HousePage(int32 Page){return Page>=Music && Page<=Bath;}
    inline bool Plan(int32 Page){return Lane(Page) || HousePage(Page);}
    inline FBox2D Tab(int32 Page)
    {
        const double U=(Page-Music)*88.;
        return FBox2D({U,240.},{U+86.,263.});
    }
    inline FVector2D UpperXY(int32 Page,double X,double Y)
    {
        // Data space is metres from the same survey as fengle_survey.py.
        const double T=Y+134.6;
        if(Page==Dance)return {15.+(X-57.82)*5.73,10.+(T+28.56)*3.866};
        if(Page==Rouge)return {15.+(X-85.66)*11.35,10.+(T-1.)*8.42};
        if(Page==Bath)return {15.+(X-69.73)*8.48,10.+(T+16.68)*6.57};
        return {15.+(X-60.)*11.6,10.+(T+26.4)*9.2};
    }
    inline FVector Mail(){return {-220.48,127.47,-24.92};}
    inline FVector Well(){return {-171.7,3.72,-.285};}
    inline bool Under(const FVector& Feet)
    {
        return Feet.X < -168.4 && Feet.Y >= -25. && Feet.Y <= 144. && Feet.Z < -1.24;
    }
    struct FStep
    {
        FVector Goal{},Next{};
        double Remaining=0.;
        bool NeedMask=false;
    };
    FVector Target(int32 Page,bool bLetters=false);
    FStep Follow(int32 Page,const FVector& Feet,bool Mask,bool bLetters=false);
    struct FRoom
    {
        double MinX,MaxX,MinY,MaxY;
        int32 Page;
        const TCHAR* Label;
        bool High;
    };
    // Shared by the brush, the mouse and the inspection route. North is up.
    inline FVector2D Corner(FBox2D Dock){return Dock.Min+FVector2D(21.,117.);}
    inline FVector2D LaneXY(double X,double Y){return FVector2D(13.+(X+262.4)*4.63,7.+(Y-63.15)*2.95);}
    inline FBox2D Box(const FRoom& R){return FBox2D(LaneXY(R.MinX,R.MinY),LaneXY(R.MaxX,R.MaxY));}
    inline FBox2D PondBox(){return FBox2D(LaneXY(-235.2,119.52),LaneXY(-221.48,135.41));}
    TConstArrayView<FRoom> Rooms();
    void Trace(int32 Page,TArray<FVector>& Points,const FVector* Start=nullptr,bool bLetters=false);
}
