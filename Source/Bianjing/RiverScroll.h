#pragma once
#include "CoreMinimal.h"

class ARiverRunner;

// Pixel coordinates in the painter's 1672 x 941 sheet. The irregular grid
// preserves the order of streets on each bank and expands the important lanes.
// Neither distances nor bearings are ever calculated from this illustration.
struct FRiverScroll
{
    static constexpr double Width=1672., Height=941.;
    static FVector2D Site(const FVector2D& World);
    static FVector2D Site(const FVector& V){return Site(FVector2D(V.X,V.Y));}
    static FVector2D Landmark(const ARiverRunner& R,int32 Page);
    static FString Stamp(int32 Page);
    struct FView
    {
        FVector2D Size{1600,900};
        FVector2D Centre{Width*.5,Height*.5};
        double Zoom=1.;
        double InkScale()const{return FMath::Min(Size.X/Width,Size.Y/Height)*Zoom;}
        FVector2D Paper(const FVector2D& Site)const{return .5*Size+(Site-Centre)*InkScale();}
        FVector2D Unroll(const FVector2D& Screen)const{return Centre+(Screen-.5*Size)/InkScale();}
        void Confine();
    };
    FView Now,Goal;
    FVector2D Pointer{800,450},DownAt{},OriginAt{};
    double OpenTime=0.,TurnTime=0.;
    bool bDown=false,bDragging=false,bOnPaper=false;
    int32 Hover=0,Shown=0,Leaf=INDEX_NONE;
    void Prints(ARiverRunner& R,int32 Direction=0);
    void Open(ARiverRunner& R);
    void Close(ARiverRunner& R);
    void Pan(ARiverRunner& R,float Dt);
    void ZoomBy(double Ratio,const FVector2D& At);
    void Turn(ARiverRunner& R,int32 Page,bool bAnimate=true);
    void Toggle(ARiverRunner& R);
    void Touch(ARiverRunner& R,bool bPress);
    FBox2D Margin(const ARiverRunner& R)const;
    int32 Hit(const ARiverRunner& R)const;
};
