#pragma once
#include "CoreMinimal.h"
#include "RiverAtlas.h"

class ARiverRunner;

// Logical coordinates on a mounted scroll. World positions are in metres,
// except for the runner. Only the UI uses the axonometric chart projection.
struct FRiverScroll
{
    static constexpr double Width=1672., Height=941.;
    static constexpr int32 Views=8,All=(1<<Views)-1;
    static constexpr int32 U=128,V=72;
    static FVector2D Site(const FVector& World);
    static FVector2D Site(const FVector2D& XY){return Site(FVector(XY,0.));}
    static FVector2D Traveller(const ARiverRunner& R);
    static FVector2D Landmark(const ARiverRunner& R,int32 Page);
    static int32 Vista(int32 Index);
    static int32 ViewIndex(int32 Page);
    static int32 Unveiled(const ARiverRunner& R);
    static int32 District(FVector2D Place);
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
    int32 Clear=0,Prior=0;
    struct FCloud {float Before,After,Delay;};
    TArray<FCloud> Clouds;
    TArray<FVector2D> Marks;
    TArray<FAtlasEntry> Entries;
    TArray<bool> Visible;
    bool CanShow(int32 Page)const{return Page==0 || (Visible.IsValidIndex(Page) && Visible[Page]);}
    bool Known(FVector2D Place)const{return (Clear & (1<<District(Place)))!=0;}
    int32 Adjacent(int32 From,int32 Step)const;
    void Arrange(const ARiverRunner& R,int32 Unlocked);
    void LayMist();
    float Fog(const FCloud& C)const;
    float Reveal(int32 Page)const;
    FVector2D Pointer{800,450},DownAt{},OriginAt{};
    double OpenTime=0.,TurnTime=0.;
    bool bDown=false,bDragging=false,bOnPaper=false;
    int32 Hover=0,Shown=0,Leaf=INDEX_NONE;
    void Prints(ARiverRunner& R,int32 Direction=0,bool bLetters=false);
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
