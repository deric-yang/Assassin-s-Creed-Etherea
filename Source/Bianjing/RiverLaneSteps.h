#pragma once
#include "RiverLimb.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"

// Two supports on the resident's own walking plane. Their authored lane
// supplies the elevation, so no per-citizen scene queries are necessary.
namespace BianStreet
{
struct FShoePin {float X,Y,Z,Toe,Shin;};
struct FPair
{
    TConstArrayView<FShoePin> Shape[2];
};
static constexpr int32 MaxPins=40;
template<size_t NL,size_t NR>
static constexpr FPair MakeSoles(const FShoePin (&L)[NL],const FShoePin (&R)[NR])
{
    static_assert(NL<=MaxPins && NR<=MaxPins);
    return FPair{{TConstArrayView<FShoePin>(L,NL),TConstArrayView<FShoePin>(R,NR)}};
}
#include "RiverShoes.inl"

struct FTrace
{
    FVector Last[MaxPins];
    FVector Nudge=FVector::ZeroVector;
    FQuat Ankle=FQuat::Identity;
    double Flex=0.,Height=0.,Lift=0.;
    bool bValid=false,bFree=false;
};
struct FStep
{
    FRiverLimb Leg;
    FCompactPoseBoneIndex Ball;
    FTransform Base;
    TConstArrayView<FShoePin> Shape;
    FVector Point[MaxPins];
    FVector Floor;
    FVector Pin=FVector::ZeroVector,Want=FVector::ZeroVector;
    double Length=0.,Bottom=0.,Reach=0.,Velocity=0.,Height=0.,Scale=1.;
    int32 Support=0;
    double Level(FVector P) const
    {
        return P.Z-(P.X*Floor.X+P.Y*Floor.Y+Floor.Z);
    }
    double Skin(const FTransform& Lower,const FTransform& Foot,const FTransform& Toes)
    {
        const FTransform Heel=Leg.RefTip.Inverse()*Foot;
        const FTransform Shin=Leg.RefB.Inverse()*Lower;
        const FTransform Toe=Base.Inverse()*Toes;
        double HeightMin=1.e5;
        for(int32 J=0;J<Shape.Num();++J)
        {
            const auto& V=Shape[J];
            const FVector P(V.X,V.Y,V.Z);
            const FVector X=Heel.TransformPosition(P);
            Point[J]=X+(Shin.TransformPosition(P)-X)*V.Shin+(Toe.TransformPosition(P)-X)*V.Toe;
            HeightMin=FMath::Min(HeightMin,Level(Point[J]));
        }
        return HeightMin;
    }
    double Sample(const FCompactPose& Pose)
    {
        const auto Lower=FRiverLimb::Absolute(Pose,Leg.Lower);
        const auto Foot=Pose[Leg.Tip]*Lower;
        return Skin(Lower,Foot,Pose[Ball]*Foot);
    }
    bool Read(FCompactPose& Pose,int32 Side,const FTrace& Trace,const FTransform& World,
              TConstArrayView<FShoePin> Pins,const FVector& Plane,double Dt)
    {
        static const FName Ankles[]={"foot_l","foot_r"};
        static const FName Toes[]={"ball_l","ball_r"};
        if(Pins.IsEmpty() || !Leg.Read(Pose,Ankles[Side]))return false;
        Ball=FRiverLimb::Lookup(Pose,Toes[Side]);if(Ball.GetInt()<0)return false;
        Base=Pose.GetRefPose(Ball)*Leg.RefTip;
        Shape=Pins;
        Floor=Plane;
        Length=Leg.U+Leg.V;
        Scale=FMath::Clamp(Length/76.,.65,1.18);
        Bottom=Skin(Leg.Middle,Leg.End,Pose[Ball]*Leg.End);
        if(Trace.bValid)
        {
            // Use the lowest shared point in both frames. Retaining a
            // heel contact after weight transfers onto the toe causes
            // a very visible backwards shuffle.
            double Nearest=1.e6;
            for(int32 J=0;J<Shape.Num();++J)
            {
                const auto Old=World.InverseTransformPosition(Trace.Last[J]);
                const double Z=Level(Old)+Level(Point[J]);
                if(Z>=Nearest)continue;
                Nearest=Z;
                Support=J;
                Pin=Old-Point[J];
            }
            Pin.Z=0.;
            Reach=Pin.Size2D()/Scale;
            Velocity=(Pin-World.InverseTransformVector(Trace.Nudge)).Size2D()/(Scale*Dt);
        }
        return true;
    }
    void Place(FTrace& T,const FTransform& World,double Dt,bool Stay,bool Lift,double Arc)
    {
        const double Speed=Velocity;
        const double Release=Stay?10.2:11.9;
        // Alternate the moving foot when a stationary pair turns to
        // look at each other. Give the free foot an arc above the ground.
        const bool ReleaseNow=Reach>Release || Bottom>1.73 || Lift;
        if(ReleaseNow || (Speed>174. && !Stay))T.bFree=true;
        else if((Stay || Speed<76.) && Bottom<1.4 && Reach<8.6)T.bFree=false;
        const double Slide=FMath::SmoothStep(70.,162.,Speed);
        double Extra=T.bFree?FMath::Max(Slide,FMath::SmoothStep(1.6,11.5,Reach))*4.37*Scale:.0;
        if(Stay && !T.bFree && Reach<12.)Extra=.0;
        const double Aim=FMath::Max(Extra,Lift?Arc*5.13*Scale:.0);
        const double Rate=FMath::Clamp(.5+T.Flex,.59,1.18);
        const double Settle=Bottom<1.48 && Speed<74. ? 154. : 83.;
        T.Lift=FMath::Clamp(Aim,T.Lift-Dt*Settle*Scale,T.Lift+Dt*126.*FMath::Max(.78,Scale)*Rate);
        Height=FMath::Max(FMath::Max(Bottom,.227),T.Lift);
        const FVector Ease=World.InverseTransformVector(T.Nudge)*FMath::Exp(-Dt*15.8);
        // At heel-off the baked foot already accelerates through the swing.
        // Do not drag it along behind the body until maximum elevation.
        const double Air=T.bFree?FMath::SmoothStep(1.58,2.24,(Height+T.Height)*.5):.0;
        // Keep displacement bounded even when a complete lane loop or
        // visibility change moves a character by several strides.
        const FVector Shift=FMath::Lerp(Pin,Ease,Air).GetClampedToMaxSize2D(44.*Scale);
        Want=Leg.End.GetLocation()+FVector(Shift.X,Shift.Y,Height-Bottom+Shift.X*Floor.X+Shift.Y*Floor.Y);
    }
    double Penalty(const FTrace& T) const
    {
        // Include both the stride and the displacement of the support
        // during a sharp change of heading. A turning child has shorter
        // reach and should put the other foot down earlier.
        const auto BaseOffset=Leg.End.GetLocation()-Leg.Start.GetLocation();
        FVector Rel=BaseOffset+Pin;
        Rel.Z+=.42-Bottom+Pin.X*Floor.X+Pin.Y*Floor.Y;
        const double Miss=FMath::Max(.0,Rel.Size()-Length+.3);
        return 1.31*FMath::Max(.0,Bottom)+FMath::Max(.0,Reach-8.)*.54+Velocity*.008+
            Miss*4.1+(T.Height>1.51?3.81:0.);
    }
    void Ground(FTrace& T)
    {
        Height=FMath::Clamp(Bottom,.227,.53);
        T.bFree=false;
        T.Lift=0.;
        const double Settle=FMath::SmoothStep(2.77,4.16,Height+T.Height);
        const auto D=(Pin*(1.-Settle)).GetClampedToMaxSize2D(44.*Scale);
        Want=Leg.End.GetLocation()+FVector(D.X,D.Y,Height-Bottom+D.X*Floor.X+D.Y*Floor.Y);
    }
    double Radius(double Flex) const
    {
        return FMath::Sqrt(Leg.U*Leg.U+Leg.V*Leg.V+2.*Leg.U*Leg.V*FMath::Cos(Flex));
    }
    double Drop(const FTrace& T,double Dt) const
    {
        const double Max=FMath::Min(Length-.29,Radius(FMath::Max(.0,T.Flex-Dt*13.57)));
        const auto V=Want-Leg.Start.GetLocation();
        return -V.Z-FMath::Sqrt(FMath::Max(1.,Max*Max-V.SizeSquared2D()));
    }
    void Solve(FCompactPose& Pose,FTrace& T,const FTransform& World,double Dt,const FVector& Hip)
    {
        const FVector Thigh=Leg.Start.GetLocation()+Hip;
        const auto End=Leg.End.GetRotation();
        const auto Toward=Leg.Pole();
        const auto To=Want-Thigh;
        if(T.bValid)
        {
            const double Short=Radius(FMath::Min(2.6,T.Flex+Dt*13.9));
            const double Adj=To.Z+FMath::Sqrt(FMath::Max(.0,Short*Short-To.SizeSquared2D()));
            // Keep the toe's take-off arc when shortening the leg would
            // otherwise drag it across the ground. The required lift
            // decreases once the previous footfall is clear.
            const double Minimum=T.bFree?FMath::Max(1.91,3.24-T.Height):.25;
            if(Adj>.0)Want.Z-=FMath::Min(Adj,FMath::Max(.0,Height-Minimum));
        }
        auto Hit=Leg.Solve(Pose,Want,End,Toward,Hip);
        // A soft shoe can be weighted to the shin as well as the
        // foot. Re-skin after IK and account for that change of angle.
        double Actual=Sample(Pose);
        if(Actual<.128 || (Actual<Height-.25 && T.bFree))
        {
            const double Target=T.bFree?FMath::Min(Height,FMath::Max(1.94,3.24-T.Height)):.19;
            Hit=Leg.Solve(Pose,Hit+FVector(0.,0.,FMath::Clamp(Target-Actual,.0,2.43)),End,Toward,Hip);
            Actual=Sample(Pose);
        }
        for(int J=0;J<Shape.Num();++J)T.Last[J]=World.TransformPosition(Point[J]);
        const double Dist=FVector::Distance(Hit,Thigh);
        T.Flex=FMath::Acos(FMath::Clamp((Dist*Dist-Leg.U*Leg.U-Leg.V*Leg.V)/(2.*Leg.U*Leg.V),-1.,1.));
        T.Height=Actual;
        T.Ankle=Pose[Leg.Tip].GetRotation();
        T.bValid=true;
        T.Nudge=World.TransformVector(Hit-Leg.End.GetLocation());
        T.Nudge.Z=0;
    }
};

struct FLane
{
    FPair Shoes;
    FTrace Traces[2];
    FTransform World=FTransform::Identity;
    FVector Plane=FVector::ZeroVector;
    bool bUsed=false,bStill=true,bEnter=false,bLeave=false,bFlight=false;
    double Clasp=0.;
    double Dt=0.,Bend=0.,Blend=1.;
    int32 AirFoot=INDEX_NONE;
    explicit FLane(const URiverMotion& M):Shoes(Soles(M.ShoeName,M.bSmall)) {}
    void Gather(const URiverMotion& M,double Elapsed)
    {
        auto* Mesh=M.GetSkelMeshComponent();
        const bool Valid=Mesh && M.bLane && !Shoes.Shape[0].IsEmpty() && Elapsed>.0001 && Elapsed<.18;
        if(!Valid){bUsed=false;return;}
        const FTransform Now=Mesh->GetComponentTransform();
        const auto Delta=Now.GetLocation()-World.GetLocation();
        if(!bUsed || Delta.SizeSquared()>FMath::Square(46.))
        {
            Traces[0].bValid=Traces[1].bValid=false;
            for(auto& T:Traces){T.Flex=T.Lift=T.Height=.0;T.bFree=false;T.Nudge=FVector::ZeroVector;}
            AirFoot=INDEX_NONE;Bend=0.;
            bStill=!M.bLaneMove;
        }
        bUsed=true;
        if(bStill==M.bLaneMove)
        {
            bEnter=bStill;
            bLeave=!bStill;
            bStill=!bStill;
            AirFoot=INDEX_NONE;
        }
        else if(M.Blend>=1.f){bEnter=bLeave=false;AirFoot=INDEX_NONE;}
        Clasp=FMath::Max(M.Hands[0].Weight,M.Hands[1].Weight);
        bFlight=M.Blend>.95 && (M.State=="Jog" || M.State=="Run" || M.State=="Skitter" || M.State=="Cheer");
        Plane=M.WalkPlane;
        World=Now;
        Blend=M.Blend;
        Dt=Elapsed;
    }
    void Apply(FCompactPose& Pose)
    {
        if(!bUsed)return;
        FStep Feet[2];
        for(int I=0;I<2;++I)
            if(!Feet[I].Read(Pose,I,Traces[I],World,Shoes.Shape[I],Plane,Dt))return;
        if(AirFoot==INDEX_NONE && (bEnter || bLeave))
        {
            const auto Front=[&](int I){return Feet[I].Leg.End.GetLocation().Y;};
            AirFoot=bEnter?(Front(0)<Front(1)?0:1):
                (Traces[0].Height>Traces[1].Height?0:1);
        }
        const double Arc=FMath::Square(FMath::Sin(PI*Blend));
        const bool Rest=bStill && AirFoot==INDEX_NONE;
        double Required=.0;
        for(int I=0;I<2;++I)
        {
            Feet[I].Place(Traces[I],World,Dt,Rest,AirFoot==I && Arc>.03,Arc);
        }
        const bool BothAir=bFlight && Feet[0].Bottom>1.37 && Feet[1].Bottom>1.37;
        if(!BothAir && Feet[0].Height>1.38 && Feet[1].Height>1.38)
        {
            // Bring the free foot down before unloading the support.
            // Only true flight phases of the running clips can have
            // both soles clear of the walking surface.
            const auto Cost=[&](int32 I)
            {
                const auto& Step=Feet[I];
                return Step.Penalty(Traces[I])+(I==AirFoot?2.5:0.);
            };
            const auto Stance=Cost(0)<Cost(1)?0:1;
            Feet[Stance].Ground(Traces[Stance]);
        }
        for(int I=0;I<2;++I)Required=FMath::Max(Required,Feet[I].Drop(Traces[I],Dt));
        const double Reserve=FMath::Lerp(3.87,.06,FMath::SmoothStep(.08,.94,Clasp));
        Bend=FMath::Clamp(Required,FMath::Min(Reserve,FMath::Max(.0,Bend-Dt*48.)),FMath::Min(Reserve,Bend+Dt*41.));
        const FVector Hip(0.,0.,-Bend);
        if(Bend>.001)
        {
            const auto Pelvis=Feet[0].Leg.Parent;
            const auto Parent=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Pelvis));
            Pose[Pelvis].AddToTranslation(Parent.InverseTransformVector(Hip));
        }
        for(int I=0;I<2;++I)Feet[I].Solve(Pose,Traces[I],World,Dt,Hip);
    }
};
}
