// The trousers below the knee and the turned-up tips of the boots
// have more width than the motion capture markers. Preserve each
// contact point while giving the passing shin its own arc in space.
struct FStrideRoom
{
    static void Place(FBoot (&Boot)[2],const double (&Last)[2],double Dt,double TurnRoom)
    {
        const FVector Gap=Boot[0].Want-Boot[1].Want;
        const double Passing=(1.-FMath::SmoothStep(47.,79.,FMath::Abs(Gap.Y)))*
                             (1.-FMath::SmoothStep(42.,62.,FMath::Abs(Gap.Z)));
        double Free[2],Widen[2];
        for(int32 I=0;I<2;++I)
        {
            const auto& Foot=Boot[I];
            // As during the pivot, a low rolling toe has priority.
            Free[I]=FMath::SmoothStep(1.66,3.64,.5*(Last[I]+Foot.Above));
            const double Sign=I==0?1.:-1.;
            const double Out=Sign*(Foot.Want.X-Foot.Leg.Root.GetLocation().X);
            const double Margin=FMath::Lerp(4.92,(I==0?9.35:8.88),TurnRoom)+FMath::SmoothStep(12.,31.,Foot.Above)*FMath::Lerp(.86,1.6,TurnRoom);
            Widen[I]=Free[I]*FMath::Max(.0,Margin-Out);
        }
        const double Open=FMath::Max(.0,FMath::Lerp(12.83,18.14,TurnRoom)-Gap.X-Widen[0]-Widen[1])*Passing;
        for(int32 I=0;I<2;++I)
        {
            const double Share=Free[I]/FMath::Max(1.,Free[0]+Free[1]);
            const double Rush=1.-FMath::SmoothStep(3.,14.,Gap.X);
            const double Extra=FMath::Min(.41+Dt*(267.+Rush*218.),Widen[I]+Open*Share);
            Boot[I].Want.X+=(I==0?1.:-1.)*Extra;
        }
    }
    static FVector Knee(const FBoot& Boot,FVector Request,FVector Shift,FSupport& Pin,double Dt,double TurnRoom)
    {
        const auto& Leg=Boot.Leg;
        const FVector Axis=Request-(Leg.Start.GetLocation()+Shift);
        const double D=FMath::Clamp(Axis.Size(),24.,Leg.U+Leg.V-.26);
        const double Along=(Leg.U*Leg.U+D*D-Leg.V*Leg.V)/(2.*D);
        const double Radius=FMath::Sqrt(FMath::Max(.01,Leg.U*Leg.U-Along*Along));
        const FVector N=Axis.GetSafeNormal();
        const FVector Bend=FVector::VectorPlaneProject(Leg.Pole(),N).GetSafeNormal();
        const FVector Across=FVector::CrossProduct(N,Bend)*(Boot.BootSide==0?1.:-1.);
        const double Sign=Boot.BootSide==0?1.:-1.;
        const double X0=Leg.Start.GetLocation().X-Leg.Root.GetLocation().X;
        const double Outer=Sign*(X0+Along*N.X+Radius*Bend.X);
        const double Side=Sign*Across.X;
        const double Near=1.-FMath::SmoothStep(10.,24.,FMath::Abs(Request.Y-Leg.Root.GetLocation().Y));
        const double Room=FMath::Lerp(7.71+Near*.64,Boot.BootSide==0?13.5:12.4,TurnRoom);
        const double Need=(Room-Outer)/FMath::Max(1.,Radius*FMath::Max(.65,Side));
        // A quiet outward roll, tapered near extension. Never swap the
        // knee to the opposite side when the ankle passes the body axis.
        const double Turn=FMath::Clamp(Need,.0,.396)*FMath::SmoothStep(.25,.76,Side);
        // Keep a single rate-limited history per leg. Pole angles are
        // especially sensitive to a tiny heel shift near full extension.
        Pin.Outward=Pin.bLoaded?FMath::Clamp(Turn,Pin.Outward-Dt*3.1,Pin.Outward+Dt*3.8):Turn;
        return Bend+Across*Pin.Outward;
    }
};
