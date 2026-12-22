#pragma once
#include "CoreMinimal.h"

// UE centimetres. The bough is the last segment of the low fork in
// bian_precincts.wishes. Both the draped ribbon and reaching hands use it.
namespace River::Ritual
{
    inline const FVector Bough=FMath::Lerp(FVector(-10034.,-8298.,1098.7),
                                          FVector(-10056.,-8333.,1109.7),.68);
    inline const FVector Tie=Bough-FVector(0.,1.,6.2);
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
