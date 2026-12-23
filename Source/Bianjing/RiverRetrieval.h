#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
class URiverMotion;
struct FBianCache;
struct FBianArticle;
namespace River{struct FHandwork;}
namespace RiverFind
{
    void Measure(FBianCache& C,const FBianArticle& Item,const River::FHandwork& Piece);
    // Hands, sound, lid, object and camera must all sample the same point
    // in the gesture. UE evaluates the arms before the journal ticks.
    struct FHandling
    {
        FHandling(const FBianCache& Deposit,const ARiverEaves& H);
        const FBianCache& C;
        double Elapsed=-1.,Rise=0.,Lift=0.,Reach=0.,Lean=0.;
        FTransform Move=FTransform::Identity;
        double Corners() const{return FMath::SmoothStep(.24,.959,Reach);}
        FVector Contact(int32 I) const;
        FRotator Angle() const;
        void Arms(URiverMotion& M,const FTransform& Skin,float Kneel) const;
        void Update(FBianCache& Deposit,ARiverEaves& H) const;
    };
}
