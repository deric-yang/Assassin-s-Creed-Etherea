#pragma once
#include "CoreMinimal.h"
#include "RiverAtlas.h"

class ARiverRunner;

// Logical coordinates on a mounted scroll. World positions are in metres,
// except for the runner. Only the UI uses the axonometric chart projection.
struct FRiverScroll
{
    static constexpr double Width=1672., Height=941.;
    static constexpr int32 Views=12,All=(1<<Views)-1;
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
    // Capture discovery at the start of the action. Some bells ring midway
    // through their animation, well before the player regains control.
    int32 BeforeLookout=0,OpeningView=INDEX_NONE;
    void AfterLookout(ARiverRunner& R);
    struct FCloud {float Before,After,Delay,Drift;};
    float Drift(const FCloud& C) const;
    TArray<FCloud> Clouds;
    TArray<FVector2D> Marks;
    TArray<FAtlasEntry> Entries;
    TArray<bool> Visible;
    bool CanShow(int32 Page)const{return Page==0 || (Visible.IsValidIndex(Page) && Visible[Page]);}
    bool Known(FVector2D Place)const{return (Clear & (1<<District(Place)))!=0;}
    int32 Adjacent(int32 From,int32 Step)const;
    int32 Suggest(FVector Feet,int32 Marked)const;
    FString Aside(const ARiverRunner& R)const;
    void Arrange(const ARiverRunner& R,int32 Unlocked);
    void LayMist();
    // A second, surveyed ink layer shares the ordinary map camera and fog.
    // Selection numbers belong to this layer only, never to the atlas.
    struct FWalk
    {
        FString Name;
        FVector A{},B{};
        TArray<FVector2D> Ink;
        int32 Districts=0;
        double Length=0.;
        bool bCord=false,bOpening=false;
        FVector Centre()const{return bOpening?A:(A+B)*.5;}
        bool Seen(int32 Discovered)const{return Districts && (Districts&Discovered)==Districts;}
    };
    static const TArray<FWalk>& Walks();
    TArray<int32> Reachable;
    bool bRoofPage=false;
    int32 FocusRoof=INDEX_NONE,HotRoof=INDEX_NONE,RoofPin=INDEX_NONE;
    FVector RoofArrival=FVector::ZeroVector;
    FView StreetView;
    bool CanTrace(int32 I)const;
    int32 RoofHit()const;
    int32 NearestRoof(const ARiverRunner& R)const;
    void FocusOnRoof(int32 I);
    void StepRoof(int32 Direction);
    void MarkRoof(ARiverRunner& R);
    void FlipRoof(ARiverRunner& R);
    FAtlasEntry HighMark()const;
    float Fog(const FCloud& C)const;
    float Reveal(int32 Page)const;
    FVector2D Pointer{800,450},DownAt{},OriginAt{};
    double OpenTime=0.,TurnTime=0.;
    bool bDown=false,bDragging=false,bOnPaper=false;
    bool bBare=false;
    void ViewPainting(bool Held);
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
