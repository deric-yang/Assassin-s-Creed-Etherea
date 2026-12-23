#pragma once
#include "CoreMinimal.h"

// UE centimetres. The bough is the last segment of the low fork in
// bian_precincts.wishes. Both the draped ribbon and reaching hands use it.
namespace River::Ritual
{
    inline const FVector Bough=FMath::Lerp(FVector(-10034.,-8298.,1098.7),
                                          FVector(-10056.,-8333.,1109.7),.68);
    inline const FVector Tie=Bough-FVector(0.,1.,6.2);
    // The five inset petals fit the gap between the two projecting copper
    // rings. The lock slides over its left neighbour before the drawer moves.
    // World +X is the visitor's left at the north back of the lotus dais.
    struct FLotus
    {
        double Unlock,Draw,Lift;
        static constexpr double Radius=298.9;
        static constexpr double Step=.1165;
        static const FVector& Centre()
        {
            static const FVector At(-11600.,-9543.,952.45);
            return At;
        }
        explicit FLotus(double T)
            :Unlock(FMath::SmoothStep(.316,.827,T)),
             Draw(FMath::SmoothStep(.882,1.413,T)),
             Lift(FMath::SmoothStep(1.433,1.913,T)){}
        FTransform Rail(double Index,double R)const
        {
            const FQuat Yaw(FVector::UpVector,Index*Step);
            return FTransform(Yaw,Centre()+Yaw.RotateVector(FVector(0.,-R,0.)));
        }
        FTransform Catch()const{return Rail(Unlock,Radius+4.36);}
        FVector Pin()const{return Catch().TransformPosition(FVector(-9.8,-3.93,.41));}
        FVector Tray()const{return Centre()+FVector(0.,-285.51-35.32*Draw,-.66);}
        FTransform Lid()const
        {
            return FTransform(FQuat(FVector::ForwardVector,-1.853*Lift),Tray()+FVector(0.,7.68,6.76));
        }
    };
    inline constexpr double Impact=.79;
    struct FBell
    {
        FVector Striker;
        FVector Rope;
        explicit FBell(double T,bool Strong)
        {
            // Two 3.89 m hangers. Come off the stop just before impact and
            // let the timber rebound. Length of the diagonal cord is fixed.
            const double B=T-Impact;
            const double Swing=(Strong?52.:29.)*FMath::SmoothStep(.0,.426,T);
            const double D=T>5.19?0.:B<0.?FMath::Lerp(Swing,-43.,FMath::SmoothStep(.426,Impact,T)):
                -43.*FMath::Cos(B*6.8)*FMath::Exp(-B*1.21);
            Striker={-16308.+D,-9421.,2098.-FMath::Sqrt(389.*389.-D*D)};
            const double X=-6.-.64*D,Y=61.-.032*FMath::Max(0.,D);
            Rope=Striker+FVector(X,Y,-FMath::Sqrt(6061.-X*X-Y*Y));
        }
        FVector Grip(int32 I)const{return Rope-FVector(0,0,I?16.:5.);}
    };
}
