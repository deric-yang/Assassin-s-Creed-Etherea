#pragma once
#include "RiverLimb.h"
#include "RiverTilePatch.inl"
#include "RiverAssets.h"
#include "RiverPalmer.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "RiverPassage.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"

namespace BianFooting
{
struct FSolePin {float X,Y,Z,Toe;};
struct FEdgePin {float X,Y,Z,Toe,Shin;};
#include "RiverBoots.inl"
namespace Heron {
#include "RiverHeronBoots.inl"
}
// The two skins share ankle joints and motion clips, but their heels,
// toe spring and boot shafts have different contact envelopes.
struct FShoe
{
    TConstArrayView<FSolePin> Hull,Bottom;
    TConstArrayView<FEdgePin> Shaft;
};
static const FShoe CourierShoes[]={{SoleL,GroundL,EdgeL},{SoleR,GroundR,EdgeR}};
static const FShoe HeronShoes[]={{Heron::SoleL,Heron::GroundL,Heron::EdgeL},{Heron::SoleR,Heron::GroundR,Heron::EdgeR}};
static constexpr int32 Samples=128;
static_assert(UE_ARRAY_COUNT(Heron::SoleL)<=Samples && UE_ARRAY_COUNT(Heron::SoleR)<=Samples);
static_assert(UE_ARRAY_COUNT(SoleL)<=Samples && UE_ARRAY_COUNT(SoleR)<=Samples);
static const FName Ankles[]={"foot_l","foot_r"};
static const FName Toes[]={"ball_l","ball_r"};

// Both feet can be on the ramp, yet one heel can be on the quay
// while the other is rolling over the last board onto the boat.
// Freeze the three actual planes on the game thread. They can then
// be evaluated at each sole vertex during a turn on the moving plank.
struct FGangway
{
    bool bActive=false;
    FVector Origin,Forward,Starboard,Start,End,HullNormal,Along;
    double Span=0.,Rise=0.;

    void Sample(const ARiverPassage* Ferry,const FTransform& World,bool Riding)
    {
        bActive=false;
        if(!Ferry || !Ferry->bReady || (!Riding && Ferry->Phase!=EPuntPhase::Alongside))return;
        const int EndDock=Ferry->Phase==EPuntPhase::Leaving && !Ferry->bCancel?1-Ferry->Dock:Ferry->Dock;
        const auto Ramp=Ferry->Ramp(EndDock);
        Origin=World.GetLocation();
        Start=Ramp.GetLocation();
        End=Ramp.TransformPosition(FVector(110.,0.,0.));
        Along=(End-Start).GetSafeNormal2D();
        const auto From=Origin-Start;
        const double D=FVector::DotProduct(From,Along);
        if(!Riding && (D<-77. || D>229. || FMath::Abs(From.Y)>32. || From.Z>44. || From.Z<-123.))return;
        Span=FVector::Dist2D(End,Start);
        if(Span<41.)return;
        Rise=(End.Z-Start.Z)/Span;
        HullNormal=Ferry->Vessel.GetUnitAxis(EAxis::Z);
        Forward=World.GetUnitAxis(EAxis::Y);
        Starboard=World.GetUnitAxis(EAxis::X);
        bActive=true;
    }
    double Height(double X,double Y) const
    {
        const auto P=Origin+Starboard*X+Forward*Y;
        const double D=FVector::DotProduct(P-Start,Along);
        if(D<.0)return -35.91;
        // End lies two cm off the boards along the boat normal.
        const double Hull=End.Z+((End.X-P.X)*HullNormal.X+(End.Y-P.Y)*HullNormal.Y-2.)/HullNormal.Z;
        // Six 18.5 mm cross battens lie closer than one boot length.
        // Use their common tangent. It meets the quay over the hinges
        // and lets a planted heel roll across the break in grade.
        const double Cleats=1.93*FMath::Sqrt(1.+Rise*Rise);
        const double Ramp=FMath::Min(-35.91,Start.Z+Rise*D+Cleats);
        return FMath::Max(Hull+.14,FMath::Lerp(Ramp,Hull+.14,FMath::SmoothStep(Span-1.,Span+4.5,D)));
    }
};


struct FSupport
{
    FGangway Gangway;
    FTilePatch Tile;
    FVector LastAnkle=FVector::ZeroVector;
    bool bWasOnTile=false;
    double Run=0.;
    // World plane sampled on the main thread. Retain the contact point
    // on the actual skin, including the roll from heel to forefoot.
    static constexpr int32 Radius=16;
    static constexpr double Span=6.;
    double Profile[2*Radius+1]{};
    double Grid=0.;
    double Edge[2*Radius]{};
    bool bFlat=true;
    double Height(double Forward) const
    {
        if(Gangway.bActive)return Gangway.Height(LaneX,Forward);
        if(Tile.Covers(LaneX,Forward))return Tile.Sample(LaneX,Forward);
        if(bFlat)return Profile[Radius];
        const double X=FMath::Clamp((Forward+Grid)/Span+Radius,0.,double(2*Radius)-.001);
        const int32 J=FMath::FloorToInt(X);
        const double Delta=Profile[J+1]-Profile[J];
        const double T=X-J;
        if(FMath::Abs(Delta)>7.)
        {
            const double Dist=Forward-Edge[J];
            return Dist>0.?Profile[J+1]:Profile[J];
        }
        return FMath::Lerp(Profile[J],Profile[J+1],T);
    }
    void Survey(UWorld* Scene,const FTransform& World,const FCollisionQueryParams& Params,double TrackX,double Perch,double StepHeight)
    {
        LaneX=TrackX;
        if(Gangway.bActive || Tile.Complete())
        {
            bFlat=false;
            Grid=0.;
            for(int J=-Radius;J<=Radius;++J)Profile[J+Radius]=Height(Span*J);
            return;
        }
        // On the last few centimetres of a ledge the capsule rolls
        // around the corner. Its bottom can sink below the visible rail
        // by almost one radius. A missed ray is empty air, not a tread
        // magically following the capsule down.
        const double Base=World.GetLocation().Z+Perch;
        // Keep samples fixed in world space as the capsule slides over
        // a riser. A moving grid made a supported toe alternate treads.
        Grid=FMath::Fmod(FVector::DotProduct(World.GetLocation(),World.GetUnitAxis(EAxis::Y)),Span);
        const auto Read=[&](double J)
        {
            if(Tile.Covers(TrackX,J*Span-Grid))return Tile.Sample(TrackX,J*Span-Grid);
            FVector P=World.TransformPosition(FVector(TrackX,J*Span-Grid,0.));
            FHitResult Hit;
            const bool bHit=Scene->LineTraceSingleByChannel(Hit,P+FVector(0,0,66),P-FVector(0,0,69),ECC_Pawn,Params);
            if(bHit && (Hit.ImpactNormal.Z>.666 || (Hit.ImpactNormal.Z>.50 &&
                River::IsPantile(Cast<UStaticMeshComponent>(Hit.GetComponent())))))return double(Hit.ImpactPoint.Z);
            return Base;
        };
        Profile[Radius]=Read(0);
        bFlat=!Tile.bActive;
        for(int32 J:{-16,-12,-6,6,12,16})
        {
            Profile[Radius+J]=Read(J);
            if(FMath::Abs(Profile[Radius+J]-Profile[Radius])>.21)bFlat=false;
        }
        if(bFlat)return;
        for(int32 Side:{-1,1})
        {
            for(int32 I=1;I<=Radius;I++)
            {
                const int32 J=Radius+I*Side;
                if(I!=6 && I!=12 && I!=16)Profile[J]=Read(I*Side);
                // Use the same rise limit as the movement capsule. Filtering
                // the top of a narrow sill as a wall makes both soles snap
                // to its height on the frame the centre ray crosses it.
                if(FMath::Abs(Profile[J]-Profile[J-Side])>StepHeight+.32)
                    Profile[J]=Profile[J-Side];
            }
        }
        for(int32 J=0;J<2*Radius;J++)
        {
            if(FMath::Abs(Profile[J]-Profile[J+1])<7.)continue;
            double A=J-Radius,B=A+1.;
            for(int32 I=0;I<5;I++)
            {
                const double Center=.5*(A+B);
                const double H=Read(Center);
                if(FMath::Abs(H-Profile[J])<FMath::Abs(H-Profile[J+1]))A=Center;
                else B=Center;
            }
            // One centimetre towards the lower tread for toe and heel roll.
            Edge[J]=.5*(A+B)*Span-Grid+(Profile[J+1]>Profile[J]?-1.:1.);
        }
    }
    bool bGrade=false;
    double SideGrade=0.,LaneX=0.;
    bool Rolling() const
    {
        if(bFlat || Tile.bActive)return true;
        for(int J=0;J<2*Radius;++J)
            if(FMath::Abs(Profile[J+1]-Profile[J])>Span*.78)return false;
        return true;
    }
    void TiltPlane(double X,double Across,bool Smooth)
    {
        bGrade=Smooth;
        SideGrade=Smooth?Across:.0;
        LaneX=X;
        if(Smooth && bFlat)
        {
            const double H=Height(.0);
            for(double& V:Profile)V=H;
            bFlat=false;
        }
    }
    double Surface(const FVector& P) const
    {
        if(Gangway.bActive)return Gangway.Height(P.X,P.Y);
        if(Tile.Covers(P.X,P.Y))return Tile.Sample(P.X,P.Y);
        return Height(P.Y)+SideGrade*(P.X-LaneX);
    }
    double Tread(double Heel,double Toe) const
    {
        if(bFlat)return 0.;
        double Nudge=0.;
        for(int32 J=0;J<2*Radius;++J)
        {
            if(FMath::Abs(Profile[J]-Profile[J+1])<7.)continue;
            const double Rim=Edge[J];
            if(Rim<Heel-1.7 || Rim>Toe+1.7)continue;
            const double Back=Rim-Toe-1.7;
            const double Front=Rim-Heel+1.7;
            Nudge=FMath::Abs(Back)<Front?Back:Front;
        }
        return FMath::Clamp(Nudge,-11.8,11.8);
    }
    FVector Previous[Samples];
    FVector Offset=FVector::ZeroVector;
    FQuat Ankle=FQuat::Identity;
    float FloorLift=0;
    double Depth=100.;
    double LastHeight=0.,Flex=0.,Outward=0.;
    bool bTransfer=false;
    bool bAnchored=false,bLoaded=false;
    void Reset()
    {
        bWasOnTile=false;
        bAnchored=bLoaded=bTransfer=false; Depth=100.;Flex=LastHeight=Outward=0.;
        FloorLift=0.f;Offset=FVector::ZeroVector;
    }
};

struct FBoot
{
    FRiverLimb Leg;
    FVector Sole[Samples];
    int32 Count=0;
    double Bottom=1.e6;
    double Reserve=0.,Above=0.;
    bool bAscending=false;
    FVector Want,Move;
    FQuat Angle;
    int BootSide=0;
    const FShoe* Shoe=nullptr;
    FTransform SkinFoot,SkinToe;
    bool Read(FCompactPose& Pose,int32 Side,const FTransform& World,const FShoe& Cut)
    {
        if(!Leg.Read(Pose,Ankles[Side]))return false;
        const auto Toe=FRiverLimb::Lookup(Pose,Toes[Side]);
        if(Toe.GetInt()<0)return false;
        const FTransform Tip=Pose[Toe]*Leg.End;
        const auto Base=Pose.GetRefPose(Toe)*Leg.RefTip;
        BootSide=Side;
        Shoe=&Cut;
        const auto Points=Shoe->Hull;
        const auto FootToWorld=Leg.RefTip.Inverse()*Leg.End*World;
        const auto ToeToWorld=Base.Inverse()*Tip*World;
        SkinFoot=FootToWorld;SkinToe=ToeToWorld;
        Count=Points.Num();
        Angle=Leg.End.GetRotation();
        for(int32 I=0;I<Count;I++)
        {
            const auto& V=Points[I];
            const FVector Origin(V.X,V.Y,V.Z);
            Sole[I]=FMath::Lerp(FootToWorld.TransformPosition(Origin),ToeToWorld.TransformPosition(Origin),V.Toe);
            Bottom=FMath::Min(Bottom,Sole[I].Z-World.GetLocation().Z);
        }
        return true;
    }
    void FindTarget(FSupport& Pin,const FTransform& World,float Dt,float Arc,bool bAtRest,bool bSwinging,double Step)
    {
        const FVector Advance=World.TransformVectorNoScale(FVector(0.,Step,0.));
        for(int32 I=0;I<Count;++I)Sole[I]+=Advance;
        double Low=World.GetLocation().Z+Bottom;
        if(Pin.bGrade)
        {
            // Survey under the foot, where two ramp pieces may meet.
            // Preserve the captured heel/toe roll relative to the incline.
            const auto Ankle=Leg.End.GetLocation()+FVector(0.,Step,0.);
            const auto Y=Ankle.Y+6.5;
            double Pitch=(Pin.Height(Y+15.)-Pin.Height(Y-15.))/30.;
            double Across=Pin.SideGrade;
            if(Pin.Gangway.bActive || Pin.Tile.bActive)
            {
                const auto Last=World.InverseTransformVectorNoScale(Pin.Offset);
                const double X=Ankle.X+Last.X;
                const double Centre=Y+Last.Y;
                auto Height=[&](double I,double J){return Pin.Surface(FVector(X+I,Centre+J,0.));};
                if(Pin.Tile.bActive)
                {
                    // Fit the incline over the whole footprint. In flight
                    // widen the patch as the ball of the foot travels over
                    // the crown, avoiding a one-frame reversal at the edge.
                    const double Span=19.+23.*FMath::SmoothStep(204.,609.,Pin.Run)*FMath::SmoothStep(.0,6.,Bottom);
                    double Moment=0.;
                    Pitch=Across=0.;
                    for(int I=1;I<=9;I++)
                    {
                        const double D=Span*(I/9.);
                        const double W=D*(1.-D*D/(Span*Span));
                        Moment+=2.*W*D;
                        Pitch+=W*(Height(0.,D)-Height(0.,-D));
                        Across+=W*(Height(D,0.)-Height(-D,0.));
                    }
                    Pitch=FMath::Clamp(Pitch/Moment,-.86,.86);
                    Across=FMath::Clamp(Across/Moment,-.62,.62);
                }
                else
                {
                    Pitch=(Height(0.,16.)-Height(0.,-16.))/32.;
                    Across=(Height(14.,0.)-Height(-14.,0.))/28.;
                }
            }
            const auto Facing=FVector(-Across,-Pitch,1.).GetSafeNormal();
            const auto Rot=FQuat::FindBetweenNormals(FVector::UpVector,Facing);
            const auto Adapt=FQuat::Slerp(FQuat::Identity,Rot,.93-.38*FMath::SmoothStep(6.,26.,Bottom));
            Angle=(Adapt*Angle).GetNormalized();
            const auto Axis=World.GetRotation()*Adapt*World.GetRotation().Inverse();
            const auto Hinge=World.TransformPositionNoScale(Ankle);
            Low=1.e6;
            for(int I=0;I<Count;++I)
            {
                Sole[I]=Hinge+Axis.RotateVector(Sole[I]-Hinge);
                Low=FMath::Min(Sole[I].Z,Low);
            }
        }
        double Mid=1.e5;
        int32 Support=0;
        for(int32 I=0;I<Count;++I)
        {
            auto Depth=[&](const FVector& P){return Pin.bGrade?P.Z-Pin.Surface(World.InverseTransformPositionNoScale(P)):P.Z;};
            const double Level=Pin.bLoaded?.5*(Depth(Pin.Previous[I])+Depth(Sole[I])):Depth(Sole[I]);
            if(Level<Mid){Mid=Level;Support=I;}
        }
        const auto Raw=Pin.bLoaded?Pin.Previous[Support]-Sole[Support]:FVector::ZeroVector;
        FVector Delta(Raw.X,Raw.Y,0.);
        const float Rate=FMath::Max(.002f,Dt);
        const double Velocity=(Delta-Pin.Offset).Size2D()/Rate;
        // During the take-off foot's transfer there is no support to
        // preserve. A low, fast-moving boot needs clearance, not a lock.
        const double Reach=Delta.Size2D();
        const bool bRelease=bSwinging || Bottom>2.21 || Arc>1.43 || Reach>23.5 || Pin.bTransfer;
        const bool bHold=Pin.bAnchored && !bRelease;
        const bool bCatch=Pin.bLoaded && !bRelease && !Pin.bAnchored && Bottom<1.55 && (Velocity<135. || (bAtRest && Velocity<246.));
        if(bHold || bCatch)
        {
            const auto Target=Delta.GetClampedToMaxSize2D(23.5);
            Pin.Offset=Target;
            if(!Pin.bFlat && !Pin.Gangway.bActive && !Pin.Tile.bActive && Pin.Profile[FSupport::Radius-12]-Pin.Profile[FSupport::Radius+12]>7.)
            {
                // On descent, the heel of a rolling boot must clear the
                // previous tread, even if the toe is already on the next one.
                const FVector Ahead=World.GetUnitAxis(EAxis::Y);
                double Rear=1000.;
                for(int32 I=0;I<Count;++I)if(Sole[I].Z-Low<16.3)
                    Rear=FMath::Min(Rear,World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset).Y);
                double Shift=0.;
                for(int32 I=0;I<2*FSupport::Radius;++I)
                {
                    if(Pin.Profile[I]-Pin.Profile[I+1]<7.)continue;
                    const double Need=Pin.Edge[I]+.45-Rear;
                    if(Need>.0 && Need<6.45)Shift=FMath::Max(Shift,Need);
                }
                Pin.Offset+=Ahead*Shift;
            }
        }
        else
        {
            FVector Adjust=FVector::ZeroVector;
            if(!Pin.bFlat && !Pin.Gangway.bActive && !Pin.Tile.bActive && Bottom<17.)
            {
                double First=1000.,Last=-1000.;
                for(int32 I=0;I<Count;++I)
                {
                    if(Sole[I].Z-Low>6.1)continue;
                    const double Y=World.InverseTransformPositionNoScale(Sole[I]).Y;
                    First=FMath::Min(First,Y);Last=FMath::Max(Last,Y);
                }
                const double StepTo=Pin.Tread(First,Last);
                Adjust=World.GetUnitAxis(EAxis::Y)*(StepTo*(1.-FMath::SmoothStep(4.,17.,Bottom)));
            }
            Pin.Offset=FMath::Lerp(Adjust,Pin.Offset,FMath::Exp(-Rate*(bSwinging?24.f:18.f)));
            if(Pin.Offset.SizeSquared()<.0001)Pin.Offset=FVector::ZeroVector;
        }
        if(!Pin.bFlat && !Pin.Gangway.bActive && !Pin.Tile.bActive && !bHold && !bCatch && Pin.bLoaded && Bottom<12.)
        {
            // As a descending foot leaves its stair, a rotating heel
            // should clear that edge ahead rather than popping up on it.
            const auto DeltaY=FVector::DotProduct(Pin.Offset,World.GetUnitAxis(EAxis::Y));
            const auto Rear=Leg.End.GetLocation().Y+Step+DeltaY;
            for(int32 I=0;I<2*FSupport::Radius;++I)
            {
                if(Pin.Profile[I]-Pin.Profile[I+1]<7.)continue;
                if(FMath::Abs(Pin.Profile[I+1]-Pin.Depth)>2.7)continue;
                if(Rear<Pin.Edge[I]+5. || Rear>Pin.Edge[I]+16.)continue;
                double Shift=.0;
                for(int32 J=0;J<Count;++J)
                {
                    if(Sole[J].Z-Low>15.9-Bottom)continue;
                    const double Y=World.InverseTransformPositionNoScale(Sole[J]).Y+DeltaY;
                    Shift=FMath::Max(Shift,Pin.Edge[I]+.119-Y);
                }
                if(Shift<3.88)Pin.Offset+=World.GetUnitAxis(EAxis::Y)*Shift;
            }
        }
        Pin.bAnchored=bHold || bCatch;
        float Lift=0.f;
        if(!bAtRest && !Pin.bAnchored && Pin.bLoaded && Bottom<5.)
        {
            Lift=4.31f*FMath::SmoothStep(42.f,306.f,float(Velocity))*(1.f-FMath::SmoothStep(.2f,5.f,float(Bottom)));
        }
        if(!bRelease && Pin.bAnchored)
            Lift=bAtRest?0.f:3.36f*FMath::SmoothStep(11.f,21.f,float(Reach));
        // A hurried turn or a second press can ask the supporting foot
        // to release just before it is about to lift. Unload it first.
        // After a turn the same boot can be the next one to land.
        // Don't carry a release all the way across its next stance just
        // because the capture and the turn differ by a few centimetres.
        const bool CanLand=Pin.bFlat && Pin.LastHeight>=3.08 && !bSwinging &&
            Bottom<2.71 && Reach<12.69 && Velocity<284.;
        if(Pin.bTransfer && (Bottom>4. || Arc>3. || Reach<.49 || CanLand)) Pin.bTransfer=false;
        if(!Pin.bTransfer && Pin.bLoaded && Bottom<2.65 && Arc<3. && Reach<42. &&
          (Reach>(bAtRest?13.4:17.2) || (bRelease && (Delta-Pin.Offset).Size2D()>1.1 && Pin.LastHeight<2.4)))
            Pin.bTransfer=true;
        if(Pin.bTransfer)Lift=FMath::Max(Lift,3.49f);
        Pin.FloorLift=FMath::FInterpConstantTo(Pin.FloorLift,Lift,Rate,Pin.Flex>0. && Pin.Flex<.377?77.f:124.f);
        const double Clearance=FMath::Max(FMath::Max(double(Arc),double(Pin.FloorLift)),FMath::Max(.151,Bottom));
        if(Pin.bLoaded && !Pin.bAnchored && Reach<36. && (Pin.bFlat || Pin.bGrade))
        {
            // On smooth slopes the same trailing contact rule applies
            // in the horizontal plane. Keep vertical motion on the ramp.
            const double Load=FMath::SmoothStep(1.62,3.38,(Clearance+Pin.LastHeight)*.5);
            Pin.Offset=FMath::Lerp(Delta,Pin.Offset,Load);
        }
        Pin.LastHeight=Clearance;
        // At a riser the capsule may already be on the upper tread while
        // the supporting sole remains below it. Evaluate both points against
        // the local profile. Anticipate a rising edge with the swing toe.
        double Floor=Pin.Profile[FSupport::Radius];
        double Plane=Floor;
        if(!Pin.bFlat)
        {
            const FVector Forward=World.GetUnitAxis(EAxis::Y);
            const double Ahead=Pin.bLoaded?FVector::DotProduct(Sole[Support]+Pin.Offset-Pin.Previous[Support],Forward)/Rate:0.;
            double Lead=FMath::Clamp(Ahead*.076,0.,33.);
            if(!Pin.bAnchored && !Pin.bGrade && Ahead>0.)
            {
                for(int J=FSupport::Radius-1;J<FSupport::Radius+12;++J)
                {
                    if(Pin.Profile[J+1]-Pin.Profile[J]<29.)continue;
                    Lead=FMath::Clamp(Ahead*.103,0.,46.);
                    break;
                }
            }
            const double Y0=Leg.End.GetLocation().Y+Step+FVector::DotProduct(Pin.Offset,Forward);
            // During swing the capture describes the foot's height above
            // a ramp. Evaluate that ramp at the ankle and allow the riser
            // to consume part of the clearance, instead of adding its full
            // height each time the tip of the toe crosses an edge.
            double Ramp=0.;
            for(int32 I=-10;I<=10;++I)Ramp+=Pin.Height(Y0+I*2.);
            Ramp/=21.;
            Plane=Floor-65.;
            double Future=Plane;
            for(int32 I=0;I<Count;++I)
            {
                const double Y=World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset).Y;
                const double Rise=Pin.Height(Y);
                const double Depth=Sole[I].Z-Low;
                Plane=FMath::Max(Plane,Rise-Depth);
                if(!Pin.bAnchored && Lead>1.)
                {
                    for(int32 J=1;J<=6;++J)
                    {
                        const double U=J/6.;
                        const double Up=Pin.Height(Y+Lead*U);
                        Future=FMath::Max(Future,Rise+(Up-Rise)*(1.-FMath::SmoothStep(.0,1.,U))-Depth);
                    }
                }
            }
            const double Weight=Pin.bAnchored?.0:FMath::SmoothStep(.48,4.97,Clearance);
            const double Field=FMath::Max(Ramp,Future-FMath::Min(7.,Clearance*.52));
            Floor=FMath::Max(Plane+.151-Clearance,FMath::Lerp(Plane,Field,Weight));
        }
        if(!Pin.bFlat && !Pin.Gangway.bActive && !Pin.Tile.bActive && !Pin.bGrade && Pin.bAnchored && Pin.bLoaded && FMath::Abs(Pin.Depth-Floor)>2.3)
        {
            // At the rounded stair nose the raised toe can overhang a
            // vertical face while the weight is still on this heel. Test
            // the real vertices against the supporting plane, with no
            // velocity look-ahead while the planted boot rolls.
            double Still=Pin.Depth;
            FVector Forward=World.GetUnitAxis(EAxis::Y);
            double Back=0.;
            for(int32 I=0;I<Count;++I)
            {
                const double Y=World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset).Y;
                const double Rise=Pin.Height(Y);
                const double Need=Rise-(Sole[I].Z-Low);
                if(Need<=Pin.Depth+.5)continue;
                const double Height=Pin.Height(Y-3.21);
                if(Height<Pin.Depth+1.7)
                {
                    double Retreat=0.;
                    for(int32 J=0;J<12;++J)
                    {
                        Retreat+=.281;
                        if(Pin.Height(Y-Retreat)<Pin.Depth+1.7)break;
                    }
                    Back=FMath::Max(Back,Retreat);
                }
                else Still=FMath::Max(Still,Need);
            }
            if(Still<Pin.Depth+.536 && Floor>Pin.Depth)
            {
                Pin.Offset-=Forward*Back;
                Floor=Pin.Depth;
            }
        }
        if(!Pin.bGrade && bHold && Velocity<55. && FMath::Abs(Floor-Pin.Depth)<1.5)Floor=Pin.Depth;
        // On a descent the swinging ankle can pass several treads in
        // one step. Following the downward pace of the capsule leaves
        // that ankle trapped against the hip. Follow the projected
        // grade at boot speed while airborne, never on a loaded heel.
        double Descent=309.;
        if(Pin.bLoaded && !Pin.bFlat && !Pin.bAnchored && !Pin.bGrade)
        {
            const double Fall=FMath::Clamp((Pin.Height(-42.)-Pin.Height(42.))/84.,.0,.91);
            const double Run=FVector::DotProduct(Sole[Support]+Pin.Offset-Pin.Previous[Support],World.GetUnitAxis(EAxis::Y))/Rate;
            Descent+=FMath::Clamp(Run*Fall*.80,.0,519.)*FMath::SmoothStep(2.1,8.6,Clearance);
        }
        const double Next=Pin.bLoaded?FMath::Clamp(Floor,Pin.Depth-Rate*Descent,Pin.Depth+Rate*388.):Floor;
        double Board=Next;
        if(!Pin.bFlat)
        {
            double Real=Floor-100.;
            for(int32 I=0;I<Count;++I)
            {
                const auto P=World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset);
                const double Skin=Pin.Surface(P)-(Sole[I].Z-Low);
                Real=FMath::Max(Real,Skin);
            }
            if(Pin.Gangway.bActive || Pin.Tile.bActive)
            {
                // At the hinge the loaded point can be inside the convex
                // footprint, well away from heel and toe. The simple hull
                // still drives contact tracking. Its height must also
                // clear every interior vertex on this bend.
                const auto Full=Shoe->Bottom;
                const auto DeltaQ=(Angle*Leg.End.GetRotation().Inverse()).GetNormalized();
                const auto Rotate=World.GetRotation()*DeltaQ*World.GetRotation().Inverse();
                const auto Ankle=World.TransformPosition(Leg.End.GetLocation());
                for(const auto& V:Full)
                {
                    const FVector Orig(V.X,V.Y,V.Z);
                    const auto Rest=FMath::Lerp(SkinFoot.TransformPosition(Orig),SkinToe.TransformPosition(Orig),V.Toe);
                    const auto P=Ankle+Advance+Rotate.RotateVector(Rest-Ankle)+Pin.Offset;
                    Real=FMath::Max(Real,Pin.Surface(World.InverseTransformPositionNoScale(P))-(P.Z-Low));
                }
            }
            Plane=Real;
            // Forward boot speed is much higher than capsule speed in
            // swing. A vertical rate cap suitable for treads can put
            // the leading toe under a ramp before it gets to land.
            Board=Pin.bGrade?Real:FMath::Max(Next,FMath::Min(Next+2.1,Real+.151-Clearance));
            if(!Pin.bGrade && !Pin.bAnchored && Clearance>4. && Real-Next>5.)
            {
                // A tall but narrow wooden cap may be under the toe for
                // a single frame. Use the clearance measured at that toe.
                Board=FMath::Max(Board,FMath::Min(Next+7.9,Real+.128-Clearance));
            }
            if(Descent>309.)Board=FMath::Max(Board,FMath::Min(Pin.Depth-Rate*309.,Real+.151-Clearance));
        }
        if(Pin.Tile.bActive && Pin.bWasOnTile && Pin.bLoaded)
        {
            // Lead a swinging boot toward the next high tile. Carry
            // that lift into the descent instead of dropping an entire
            // coping block as soon as the heel crosses its sharp edge.
            const FVector Base=World.TransformPosition(Leg.End.GetLocation())+Advance+Pin.Offset;
            const auto VelocityXY=World.InverseTransformVectorNoScale((Base-Pin.LastAnkle)/Rate).GetClampedToMaxSize2D(1640.);
            const double Pace=FMath::SmoothStep(173.,600.,Pin.Run);
            const double RiseRate=318.+Pace*250.;
            double Lead=.0;
            if(!Pin.bAnchored && VelocityXY.SizeSquared2D()>90.*90.)
            {
                for(int I=0;I<Count;I+=4)
                {
                    const auto P=World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset);
                    for(int J=1;J<=6;J++)
                    {
                        const double T=.012*J;
                        auto NextSole=P+VelocityXY*T;
                        const double Under=Pin.Surface(NextSole)-(Sole[I].Z-Low);
                        Lead=FMath::Max(Lead,(Under-Plane-RiseRate*T)*(1.-FMath::SmoothStep(.048,.077,T)));
                    }
                }
            }
            // Let the crown consume the air already under a swinging
            // boot. Adding its full height to the capture would raise a
            // high trailing heel twice, then snap it down over the edge.
            const double Y=Leg.End.GetLocation().Y+Step+World.InverseTransformVectorNoScale(Pin.Offset).Y;
            const double ReachY=Y*(.84-.24*Pace);
            double Tangent=0.;
            for(int I=-8;I<=8;I++)Tangent+=Pin.Height(ReachY+I*(4.+Pace*3.));
            Tangent/=17.;
            const double Credit=FMath::Clamp(Clearance-1.96,0.,55.);
            const double Offer=FMath::Lerp(Plane,FMath::Min(Tangent,Plane),FMath::SmoothStep(1.54,6.,Clearance));
            double Target=FMath::Max(Offer,Plane+Lead-Credit);
            const double Approach=Pin.Run*FMath::Abs(Pin.Tile.Axis.Y);
            if(Pin.Tile.Count && Approach>124.)
            {
                double RampTop=Plane;
                for(int I=0;I<Count;I++)
                {
                    const auto Point=World.InverseTransformPositionNoScale(Sole[I]+Pin.Offset);
                    RampTop=FMath::Max(RampTop,Pin.Tile.RollHeight(Point.X,Point.Y,Approach)-(Sole[I].Z-Low));
                }
                const double Shift=FMath::SmoothStep(124.,456.,Approach);
                Target=FMath::Lerp(Target,FMath::Max(Target,RampTop-Credit),Shift);
            }
            const double Trail=Pin.LastAnkle.Z-(Base.Z+Target+Clearance-Low)-Rate*(335.+Pace*328.);
            Board=Target+FMath::Clamp(Trail,0.,37.);
            Plane=FMath::Max(Plane,Target-2.55);
        }
        Pin.Depth=Board;
        Move=Pin.Offset;
        Move.Z=Board+Clearance-Low;
        // At a sudden restart the old supporting knee can be nearly
        // straight. Use the spare air underneath a releasing boot before
        // asking that knee to absorb the whole transition in one frame.
        // Never borrow from a plant, or let the sole re-contact the lane.
        Reserve=(Pin.bFlat || Pin.bGrade)?(Pin.bAnchored?.0:FMath::Clamp(Clearance-2.02,.0,1.94)):
            FMath::Max(.0,Board+Clearance-Plane-(Pin.bAnchored?.81:.185));
        Above=Board+Clearance-Plane;
        bAscending=Pin.Profile[FSupport::Radius+10]-Pin.Profile[FSupport::Radius-10]>7.;
        Want=Leg.End.GetLocation()+World.InverseTransformVectorNoScale(Move+Advance);
    }
    // At the crest the ankle can meet its anatomical limit before
    // the intended pitch. Check that *actual* orientation, even if the
    // ankle target was achievable, before loading the heel.
    double HeelLift(const FCompactPose& Pose,const FSupport& Pin,const FTransform& World) const
    {
        const auto Toe=FRiverLimb::Lookup(Pose,Toes[BootSide]);
        const auto Heel=FRiverLimb::Absolute(Pose,Leg.Tip);
        const auto Flat=Leg.RefTip.Inverse()*Heel;
        const auto Fore=(Pose.GetRefPose(Toe)*Leg.RefTip).Inverse()*Pose[Toe]*Heel;
        double Lift=0.;
        for(const auto& V:Shoe->Hull)
        {
            const FVector Bind(V.X,V.Y,V.Z);
            const auto P=FMath::Lerp(Flat.TransformPosition(Bind),Fore.TransformPosition(Bind),V.Toe);
            Lift=FMath::Max(Lift,Pin.Surface(P)+.141-P.Z-World.GetLocation().Z);
        }
        return Lift;
    }
    // The supporting hull models the shoe, while the top of the boot
    // deforms with the shin. Test the latter after bending the knee.
    FVector Gaiter(const FCompactPose& Pose,int32 Side,const FSupport& Pin,const FTransform& World) const
    {
        if(Pin.bFlat || Pin.Gangway.bActive || Pin.Tile.bActive)return FVector::ZeroVector;
        bool bSteps=false;
        for(int32 I=0;I<2*FSupport::Radius;++I)
            bSteps|=FMath::Abs(Pin.Profile[I]-Pin.Profile[I+1])>7.;
        if(!bSteps)return FVector::ZeroVector;
        const auto Toe=FRiverLimb::Lookup(Pose,Toes[Side]);
        const auto Lower=FRiverLimb::Absolute(Pose,Leg.Lower);
        const auto Foot=Pose[Leg.Tip]*Lower;
        const auto Heel=Leg.RefTip.Inverse()*Foot;
        const auto Calf=Leg.RefB.Inverse()*Lower;
        const auto Base=Pose.GetRefPose(Toe)*Leg.RefTip;
        const auto Tip=Base.Inverse()*Pose[Toe]*Foot;
        const auto Trace=Shoe->Shaft;
        FVector Result=FVector::ZeroVector;
        for(const auto& V:Trace)
        {
            const FVector At(V.X,V.Y,V.Z);
            const auto P=Heel.TransformPosition(At)*(1.-V.Shin-V.Toe)+
                         Calf.TransformPosition(At)*V.Shin+Tip.TransformPosition(At)*V.Toe;
            const double BottomZ=P.Z+World.GetLocation().Z;
            const double Error=FMath::Min(Pin.Height(P.Y-.611),Pin.Height(P.Y+.611))+.113-BottomZ;
            if(Error<.0)continue;
            double SideStep=0.;
            if(Error>.575)
            {
                for(double D:{.438,.867,1.32,1.88,2.44,3.12})
                {
                    if(Pin.Height(P.Y+D+.611)<BottomZ-.061){SideStep=D;break;}
                    if(Pin.Height(P.Y-D-.611)<BottomZ-.061){SideStep=-D;break;}
                }
            }
            if(SideStep!=.0)
            {
                if(FMath::Abs(Result.Y)<FMath::Abs(SideStep))Result.Y=SideStep;
            }
            else Result.Z=FMath::Min(2.53,FMath::Max(Result.Z,Error));
        }
        return Result;
    }
    // Quick changes in push-off can turn an unloaded ankle very sharply
    // relative to the shin, even when the shin itself looks smooth. Roll
    // into the swing at a bounded rate. The planted heel and the local
    // stair profile take priority over this correction.
    void Roll(FCompactPose& Pose,FSupport& Pin,const FTransform& World,const FVector& Goal,
              const FVector& Advance,float Dt)
    {
        const FQuat Given=Pose[Leg.Tip].GetRotation();
        const FQuat Old=Pin.Ankle;
        Pin.Ankle=Given;
        if(!Pin.bLoaded || Pin.bAnchored || Dt<.001f || Above<1.46)return;
        const double Travel=Old.AngularDistance(Given);
        const double Free=Dt*FMath::DegreesToRadians(716.);
        if(Travel<=Free)return;
        const double Knee=Dt*FMath::DegreesToRadians(225.);
        const double Soft=Free+Knee*(1.-FMath::Exp(-(Travel-Free)/Knee));
        const auto Lower=FRiverLimb::Absolute(Pose,Leg.Lower);
        const FQuat From=World.GetRotation()*Angle;
        const auto Pivot=World.TransformPosition(Goal);
        const double Reach=FMath::Min(1.-Soft/Travel,FMath::DegreesToRadians(12.)/Travel);
        // Test the actual hull. If a toe would ground before its footfall,
        // yield to contact rather than displacing the planted foot.
        for(double T=Reach;T>.0015;T*=.5)
        {
            const auto Turn=FQuat::Slerp(Given,Old,T).GetNormalized();
            const auto Delta=(World.GetRotation()*Lower.GetRotation()*Turn*From.Inverse()).GetNormalized();
            bool Clear=true;
            FVector New[Samples];
            for(int J=0;J<Count;++J)
            {
                New[J]=Pivot+Delta.RotateVector(Sole[J]+Advance-Pivot);
                const double Height=Pin.Surface(World.InverseTransformPositionNoScale(New[J]));
                if(New[J].Z-Height<1.6){Clear=false;break;}
            }
            if(Clear)
            {
                Pose[Leg.Tip].SetRotation(Turn);
                Pin.Ankle=Turn;
                for(int J=0;J<Count;++J)Sole[J]=New[J]-Advance;
                break;
            }
        }
    }
    void Save(FSupport& Pin,FVector Actual)
    {
        for(int32 I=0;I<Count;I++)Pin.Previous[I]=Sole[I]+Actual;
        Pin.bLoaded=true;
        Pin.Offset=FVector(Actual.X,Actual.Y,0.);
    }
};

// Preserve one real contact vertex on the last grounded step while the
// body slows to reach a rail, before weight transfers to the other toe.
struct FTakeoff
{
    int32 Load=-1,Sample=0;
    double Age=0.,Heel=0.;
    FVector Pin=FVector::ZeroVector;
    void Begin(const FSupport (&Last)[2],const FShoe* Shoes)
    {
        Load=-1;Age=0.;
        for(int32 S=0;S<2;S++)if(Last[S].bLoaded)
        {
            const auto V=Shoes[S].Hull;
            for(int32 J=0;J<V.Num();++J)
            {
                const auto& Point=Last[S].Previous[J];
                if(Load<0 || Point.Z<Pin.Z){Pin=Point;Load=S;Sample=J;}
            }
        }
    }
    void Plant(FCompactPose& Pose,const FTransform& Bearing,const FShoe* Shoes)
    {
        if(Load<0 || Age>=.306)return;
        for(int32 I=0;I<2;++I)
        {
            FBoot B;
            if(!B.Read(Pose,I,Bearing,Shoes[I]))continue;
            auto& L=B.Leg;
            FVector Contact=FVector::ZeroVector;
            if(I==Load)
            {
                const double Peel=FMath::SmoothStep(.084,.251,Age);
                Contact=Pin-B.Sole[Sample];
                if(Contact.SizeSquared2D()>92.*92.)continue;
                Contact.Z=FMath::Clamp(Pin.Z-Bearing.GetLocation().Z-B.Bottom,-4.,8.);
                Contact*=1.-Peel;
                Contact.Z+=Heel*FMath::SmoothStep(.084,.175,Age)*(1.-FMath::SmoothStep(.175,.299,Age));
            }
            else
            {
                Contact.Z=6.1*FMath::SmoothStep(.018,.129,Age)*(1.-FMath::SmoothStep(.135,.222,Age));
            }
            if(Contact.IsNearlyZero(.018))continue;
            L.Solve(Pose,L.End.GetLocation()+Bearing.InverseTransformVectorNoScale(Contact),B.Angle,L.Pole());
        }
    }
};

#include "RiverLowPose.inl"
#include "RiverPivot.inl"
#include "RiverStrideRoom.inl"
#include "RiverExchange.inl"
#include "RiverKneel.inl"
struct FSolver
{
    FPivot Pivot;
    FExchange Balance;
    FKneelContact Kneel;
    bool bAfterKneel=false;
    FTakeoff Spring;
    const FShoe* Shoes=CourierShoes;
    FSupport Feet[2];
    FWallReach Arms;
    FTransform World=FTransform::Identity;
    bool bAirSample=false,bLanding=false,bDeparted=false,bPassOnFlat=false,bExchange=false;
    bool bWorking=false,bIdle=false,bLeaving=false,bStarting=false,bLeftLead=false;
    float Dt=0,Blend=1,Drop=0,Settle=1;
    double Ground=0.,Hang=0.,LeanIn=0.;
    double PerchHeight=0.,OverhangAge=0.;
    double Fold=0.;
    struct FDeparture
    {
        FQuat Last[3];
        bool bFound=false;
        void Track(FCompactPose& Pose,const FRiverLimb& L,double Tick)
        {
            const FCompactPoseBoneIndex Bone[]={L.Upper,L.Lower,L.Tip};
            for(int32 I=0;I<3;++I)
            {
                auto& Local=Pose[Bone[I]];
                const auto Aim=Local.GetRotation();
                if(bFound && Tick>0.)
                {
                    const double Distance=Last[I].AngularDistance(Aim);
                    const double Budget=Tick*FMath::DegreesToRadians(I==1?804.:748.);
                    if(Distance>Budget)Local.SetRotation(FQuat::Slerp(Last[I],Aim,Budget/Distance));
                }
                Last[I]=Local.GetRotation();
            }
            bFound=true;
        }
    } AirLegs[2];
    int32 Swing=0;
    // Stagger and toe clearance are procedural and therefore absent
    // from the cached pre-IK pose. Resume their last values too when an
    // in-progress stop is interrupted by the next step.
    double Stagger=0.,PreviousStagger=0.;
    float Height[2]{},PreviousHeight[2]{};
    void Release()
    {
        for(auto& F:Feet)F.Reset();
        Balance=FExchange{};
        Height[0]=Height[1]=PreviousHeight[0]=PreviousHeight[1]=0.f;
        Stagger=PreviousStagger=0.;
        Drop=0.f;
    }
    void Gather(const URiverMotion* M,float Elapsed)
    {
        const bool bSupported=bWorking;
        bWorking=false;Hang=LeanIn=0.;Dt=Elapsed;Arms.bNeeded=false;
        bAfterKneel=Kneel.bActive;
        Kneel.bActive=false;
        bDeparted=bAirSample;
        bAirSample=false;bLanding=false;
        if(!M->bTraveller || Elapsed<=0.f || FParse::Param(FCommandLine::Get(),TEXT("NoBoots")))return;
        auto* Mesh=M->GetSkelMeshComponent();
        const auto* Player=Mesh?Cast<ARiverRunner>(Mesh->GetOwner()):nullptr;
        Shoes=Player && Player->bHeron?HeronShoes:CourierShoes;
        Fold=Player?Player->CoverDepth():0.;
        if(Player)Kneel.Sample(*Player,*M,Mesh->GetComponentTransform());
        if(Player && Player->Traverse && ((Player->Mode==ERunnerMove::Wall && M->State=="Underbeam") ||
            (Player->Mode==ERunnerMove::Crest && (M->State=="Crown" || M->State=="Vault"))))
        {
            const double Set=FMath::SmoothStep(0.f,1.f,M->Blend);
            Hang=Player->Traverse->BeamHeight*Set;
            if(Player->Mode==ERunnerMove::Crest)LeanIn=Player->Traverse->StepReach*Set;
        }
        const bool AtBank=Player && Player->Mode==ERunnerMove::Swim && Player->Traverse && Player->Traverse->KeepClear();
        if(Player && (AtBank || Player->Mode==ERunnerMove::Wall || Player->Mode==ERunnerMove::Crest)
           && M->State!="Underbeam" && M->State!="Wade")
        {
            const bool bStep=M->State=="Springboard";
            const bool bOver=Player->Traverse && Player->Mode==ERunnerMove::Crest && (M->State=="Crown" || M->State=="Vault" || bStep);
            const auto& Transform=Mesh->GetComponentTransform();
            Arms.Measure(Mesh->GetWorld(),Transform,Player);
            Arms.bCoping=bOver;
            if(bOver)Arms.Coping(Mesh->GetWorld(),Transform,Player,Player->Traverse->LandingLip(),bStep?0.:M->LiveTime);
        }
        const bool bCatch=Player && ((Player->Mode==ERunnerMove::Wall && Player->MoveTime<.28f) ||
             (Player->Mode==ERunnerMove::Crest && M->State=="Vault"));
        if(bCatch)
        {
            World=Mesh->GetComponentTransform();
            if(bSupported)Spring.Begin(Feet,Shoes);
            else Spring.Age+=Elapsed;
            Spring.Heel=M->State=="Vault"?10.4:7.6;
        }
        else Spring.Load=-1;
        const bool bBoarding=Player && Player->Mode==ERunnerMove::Passage && (M->bTravelling || M->State=="Rest");
        if(!Player || (!bBoarding && Player->Mode!=ERunnerMove::Free)){PerchHeight=0.;return;}
        const auto* C=Player->GetCharacterMovement();
        // A moving deck can give the capsule a few cm/s of upward
        // velocity on departure. This is not a jump. Ease out its last
        // supporting height even when the boat was rising when we left.
        const bool bLeavingDeck=PerchHeight>0. && C && C->IsFalling() && C->Velocity.Z<22.;
        if(PerchHeight>0.)
        {
            if(bLeavingDeck)
            {
                OverhangAge+=Elapsed;
                if(OverhangAge>.217)PerchHeight=0.;
            }
            else PerchHeight=0.;
        }
        if(C && C->IsFalling() && (C->Velocity.Z<-.1 || ((bSupported || bDeparted || bLeavingDeck) && C->Velocity.Z<22.)))
        {
            bAirSample=true;
            World=Mesh->GetComponentTransform();
        }
        if(!C || (!bBoarding && !C->IsMovingOnGround()) || !(M->bTravelling || M->State=="Rest" || M->State=="Land"))return;
        const FTransform Current=Mesh->GetComponentTransform();
        const bool bMoved=!bSupported || FVector::DistSquared(Current.GetLocation(),World.GetLocation())>FMath::Square(130.);
        if(bMoved)
        {
            Release();
        }
        World=Current;
        bWorking=true;bIdle=M->State=="Rest";
        bLeftLead=M->bLeftLead;
        // Ending a conversation or setting the mallets down is a
        // transition back to idle, but contains no unfinished step.
        bLeaving=bIdle && M->Blend<1.f && M->Previous &&
            (M->Previous==M->Library.FindRef("Walk") || M->Previous==M->Library.FindRef("Jog") ||
             M->Previous==M->Library.FindRef("Run"));
        bStarting=M->bTravelling && M->Blend<1.f;
        bLanding=bStarting && M->Previous &&
            (M->Previous==M->Library.FindRef("Soar") || M->Previous==M->Library.FindRef("Sail") ||
             M->Previous==M->Library.FindRef("Bound") || M->Previous==M->Library.FindRef("Float"));
        Blend=M->Blend;
        // A lifted foot can still be well above a sloping bank at the end
        // of the pull-up. Load the sole progressively over the first tenth
        // of a second rather than folding the knee onto the tiles in one frame.
        const bool bCrest=M->Previous && (M->Previous==M->Library.FindRef("Crown") || M->Previous==M->Library.FindRef("Vault") || M->Previous==M->Library.FindRef("Wade"));
        // At the end of a kneel the boot is already on the ridge. Blend
        // back into the standing sole angle as the weight moves to it.
        const bool bRising=bIdle && M->Previous &&
            (M->Previous==M->Library.FindRef("Gather") || M->Previous==M->Library.FindRef("Release"));
        Settle=bCrest?FMath::SmoothStep(.0f,.57f,M->Blend):
            bRising?FMath::SmoothStep(.0f,.25f,M->Blend):1.f;
        FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverFloor),false,Player);
        const FFindFloorResult& Contact=C->CurrentFloor;
        const double Over=Contact.HitResult.ImpactPoint.Z-World.GetLocation().Z;
        if(!bBoarding && Contact.IsWalkableFloor() && Contact.HitResult.ImpactNormal.Z>.964 &&
           Over>.44 && Over<34. && FVector::DistSquared2D(Contact.HitResult.ImpactPoint,World.GetLocation())<36.*36.)
            PerchHeight=Over;
        OverhangAge=0.;
        Feet[0].Tile.Read(Mesh->GetWorld(),World,Params,Contact.HitResult);
        Feet[1].Tile=Feet[0].Tile;
        Feet[1].Run=Feet[0].Run=C->Velocity.Size2D();
        for(int32 I=0;I<2;I++)
        {
            Feet[I].Gangway.Sample(Player->Passage.Get(),World,bBoarding);
            Feet[I].Survey(Mesh->GetWorld(),World,Params,I==0?9.8:-9.8,PerchHeight,C->MaxStepHeight);
        }
        const double Cross=(Feet[0].Height(.0)-Feet[1].Height(.0))/19.6;
        const bool Graded=Feet[0].Gangway.bActive || (( !Feet[0].bFlat || !Feet[1].bFlat || FMath::Abs(Cross)>.02) &&
            Feet[0].Rolling() && Feet[1].Rolling() && FMath::Abs(Cross)<(Feet[0].Tile.bActive?1.7:.76));
        Feet[0].TiltPlane(9.8,Cross,Graded);
        Feet[1].TiltPlane(-9.8,Cross,Graded);
        bPassOnFlat=!bLanding && !bBoarding && !bCrest && !FParse::Param(FCommandLine::Get(),TEXT("NarrowLegs"));
        bExchange=bPassOnFlat && !bMoved && (bIdle || M->State=="Walk" || M->bTravelling) &&
                  !FParse::Param(FCommandLine::Get(),TEXT("NoRiverSwap"));
        Pivot.Sample(World,C,Elapsed,!bMoved && !bBoarding && !bLanding && !bCrest &&
            Feet[0].bFlat && Feet[1].bFlat && !FParse::Param(FCommandLine::Get(),TEXT("NoRiverPivot")));
        double Estimate=0.;
        for(const auto& Foot:Feet)
            for(int32 J=-12;J<=12;J++)Estimate+=Foot.Height(J*2.);
        Estimate/=50.;
        // Ground carried from the takeoff bank can be tens of centimetres
        // below the crest. Never feed that history into the first knee bend.
        Ground=(bMoved || FMath::Abs(Estimate-Ground)>50.)?Estimate:FMath::Clamp(Estimate,Ground-Elapsed*315.,Ground+Elapsed*315.);
    }
    void Apply(FCompactPose& Pose,bool bSnapshot)
    {
        if(!bWorking)
        {
            if(Hang!=0. || LeanIn!=0.)Pose[FCompactPoseBoneIndex(0)].AddToTranslation(FVector(0.,LeanIn,Hang));
            // Release the old support over the early flight. Only the
            // visual root carries the offset, leaving collision and the
            // instant of contact with the water to character movement.
            if(PerchHeight>0.)
            {
                const double Lift=PerchHeight*(1.-FMath::SmoothStep(.0,.217,OverhangAge));
                Pose[FCompactPoseBoneIndex(0)].AddToTranslation(FVector(0.,0.,Lift));
            }
            Arms.Apply(Pose);
            Spring.Plant(Pose,World,Shoes);
            if(Kneel.bActive)Kneel.Apply(Pose,Shoes);
            // Release the loaded hip and knee into the flight pose at
            // a bounded rate. The cap belongs to free fall only. The
            // grounded branch still gives the tread absolute priority.
            if(bAirSample)for(int I=0;I<2;++I)
            {
                FRiverLimb L;
                if(AirLegs[I].bFound && L.Read(Pose,Ankles[I]))
                    AirLegs[I].Track(Pose,L,Dt);
                FBoot Boot;
                if(Boot.Read(Pose,I,World,Shoes[I]))Boot.Save(Feet[I],FVector::ZeroVector);
                else bAirSample=false;
            }
            if(!bAirSample)for(auto& Leg:AirLegs)Leg.bFound=false;
            Release();
            return;
        }
        Pivot.Upper(Pose);
        FBoot Boots[2];
        for(int32 I=0;I<2;I++)if(!Boots[I].Read(Pose,I,World,Shoes[I]))return;
        Pivot.Support(Boots,Feet);
        if(bSnapshot)
        {
            PreviousStagger=Stagger;
            PreviousHeight[0]=Height[0];
            PreviousHeight[1]=Height[1];
            Swing=bLeftLead?1:0;
            if(bLeaving)
            {
                const double A=Boots[0].Leg.End.GetLocation().Y+(bLeftLead?-4.34:11.31);
                const double B=Boots[1].Leg.End.GetLocation().Y+(bLeftLead?11.31:-4.34);
                Swing=FMath::Abs(A)>FMath::Abs(B)?0:1;
            }
        }
        const float Pulse=bStarting || bLeaving?FMath::Square(FMath::Sin(PI*Blend)):0.f;
        const float Phase=FMath::SmoothStep(0.f,1.f,Blend);
        Stagger=FMath::Lerp(PreviousStagger,bIdle && bLeftLead?15.6:0.,double(Phase));
        const float BaseDrop=FMath::Clamp(float(World.GetLocation().Z-Ground),-FMath::Max(26.f,float(PerchHeight)),27.f);
        const bool Uneven=!(Feet[0].bFlat && Feet[1].bFlat);
        const bool GiveRoom=!Uneven && bPassOnFlat && Settle>.999f;
        const double PreviousLow[2]={Feet[0].LastHeight,Feet[1].LastHeight};
        float WantDrop=Uneven?BaseDrop-4.2f:BaseDrop+float(Pivot.HipLoad),Ceiling=BaseDrop+18.f;
        for(int32 I=0;I<2;I++)
        {
            auto& Foot=Boots[I];
            const bool bLift=I==Swing && (bStarting || bLeaving);
            const float Arc=bLift?Pulse*(bStarting?6.6f:8.8f):0.f;
            const float Carried=(1.f-Phase)*PreviousHeight[I];
            Height[I]=Carried+Arc*FMath::Max(.0f,1.f-Carried/8.8f);
            const bool Loading=bLanding && Swing!=I && Blend<.48f;
            auto& Trace=Feet[I];
            if(Loading && bDeparted)
            {
                double HeightAbove=1.e6;
                for(int J=0;J<Foot.Count;++J)
                {
                    const auto Old=Trace.Previous[J];
                    HeightAbove=FMath::Min(HeightAbove,Old.Z-Trace.Surface(World.InverseTransformPositionNoScale(Old)));
                }
                if(HeightAbove<2.31 && HeightAbove>-3.)
                {
                    Trace.bLoaded=Trace.bAnchored=true;
                    Trace.Depth=Trace.Height(0.);
                }
            }
            Foot.FindTarget(Trace,World,Dt,Height[I],bIdle,bLift || Carried>.75f,I==0?Stagger:-Stagger);
            Pivot.PivotStep(Foot,Trace,World,I);
            if(Loading && Foot.Bottom<2.11)Trace.bAnchored=true;
        }
        if(GiveRoom)FStrideRoom::Place(Boots,PreviousLow,Dt,Pivot.TurnRoom);
        if(GiveRoom && bExchange)Balance.Load(Boots,Feet,World,Stagger,Pivot.PrevSpeed,Dt,Pivot.YawRate);
        else Balance=FExchange{};
        for(int32 I=0;I<2;I++)
        {
            auto& Foot=Boots[I];
            const FVector To=Foot.Want-Foot.Leg.Start.GetLocation();
            // Ease into extension at the end of the support arc.
            const double U=Foot.Leg.U,V=Foot.Leg.V;
            const double Minimum=FMath::Max(0.,Feet[I].Flex-Dt*FMath::DegreesToRadians(805.));
            const double Max=FMath::Min(U+V-.38,FMath::Sqrt(U*U+V*V+2.*U*V*FMath::Cos(Minimum)));
            const double Vertical=FMath::Sqrt(FMath::Max(1.,Max*Max-To.SizeSquared2D()));
            WantDrop=FMath::Max(WantDrop,float(-To.Z-Vertical));
            if(Feet[I].bLoaded && Feet[I].Flex>0.)
            {
                const double FlexNext=FMath::Min(2.62,Feet[I].Flex+Dt*FMath::DegreesToRadians(872.));
                const double Short=U*U+V*V+2.*U*V*FMath::Cos(FlexNext);
                Ceiling=FMath::Min(Ceiling,float(-To.Z-FMath::Sqrt(FMath::Max(1.,Short-To.SizeSquared2D()))));
            }
        }
        // Lift the pelvis slightly when the newly loaded knee would
        // otherwise buckle, respecting the opposite leg's reach as well.
        const float Target=FMath::Min(Ceiling-BaseDrop,FMath::Max(.0f,Drop-Dt*107.f));
        Drop=FMath::Clamp(FMath::Max(WantDrop-BaseDrop,Target),Uneven?-4.2f:0.f,18.f);
        const FVector Shift(0.,-12.5*Fold,-(Drop+BaseDrop)*Settle-39.5*Fold);
        if(FMath::Abs(Shift.Z)>.001)
        {
            const auto Pelvis=Boots[0].Leg.Parent;
            const auto Base=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Pelvis));
            Pose[Pelvis].AddToTranslation(Base.InverseTransformVector(Shift));
        }
        for(int32 I=0;I<2;I++)
        {
            auto& Foot=Boots[I];
            auto& L=Foot.Leg;
            FVector Request=FMath::Lerp(L.End.GetLocation()+Shift,Foot.Want,double(Settle));
            if(Feet[I].bLoaded && Foot.Reserve>.0 && Settle>=.999f)
            {
                const double Angle=FMath::Min(2.58,Feet[I].Flex+Dt*FMath::DegreesToRadians(791.));
                const double Short=L.U*L.U+L.V*L.V+2.*L.U*L.V*FMath::Cos(Angle);
                const auto Reach=Request-L.Start.GetLocation()-Shift;
                const double Extend=Reach.Z+FMath::Sqrt(FMath::Max(.0,Short-Reach.SizeSquared2D()));
                double Take=FMath::Clamp(Extend,.0,Foot.Reserve);
                if(!Feet[I].bFlat && Foot.bAscending && Reach.Y<-14. && Take>.0 && Foot.Above-Take<3.1)
                {
                    // Leave enough room for a trailing boot to break contact
                    // before it sweeps forward. The captured support roll can
                    // otherwise become a visible slide when flex is limited.
                    const double Vertical=Reach.Z-FMath::Max(.0,Foot.Above-3.1);
                    const double Aft=FMath::Sqrt(FMath::Max(.0,Short-Reach.X*Reach.X-Vertical*Vertical));
                    Request.Y-=FMath::Clamp(Aft+Reach.Y,.0,6.6);
                    const double NewY=Request.Y-L.Start.GetLocation().Y;
                    const double NewShort=FMath::Max(.0,Short-NewY*NewY-Reach.X*Reach.X);
                    Take=FMath::Clamp(Reach.Z+FMath::Sqrt(NewShort),.0,Foot.Reserve);
                }
                Request.Z-=Take;
            }
            if(Feet[I].Tile.bActive && Feet[I].bWasOnTile && Feet[I].Flex>0. && Settle>=.999f)
            {
                // Do not snap to lockout when the trailing leg leaves a
                // high tile. Spend unneeded air below the heel first; the
                // real contact test below always wins at the last instant.
                const auto Hip=L.Start.GetLocation()+Shift;
                const FVector Limb=Request-Hip;
                const auto SpanFor=[&](double Angle){return FMath::Sqrt(L.U*L.U+L.V*L.V+2.*L.U*L.V*FMath::Cos(Angle));};
                const double Previous=Feet[I].Flex;
                const double Rate=FMath::Lerp(720.,971.,FMath::SmoothStep(282.,608.,Feet[I].Run))*Dt;
                const double Min=SpanFor(FMath::Min(2.448,Previous+FMath::DegreesToRadians(Rate)));
                const double Max=SpanFor(FMath::Max(.272,Previous-FMath::DegreesToRadians(Rate)));
                if(Limb.SizeSquared()<Min*Min)
                {
                    const double Low=Hip.Z-FMath::Sqrt(FMath::Max(.0,Min*Min-Limb.SizeSquared2D()));
                    Request.Z-=FMath::Clamp(Request.Z-Low,0.,FMath::Max(.0,Request.Z-Foot.Want.Z+Foot.Above-.15));
                }
                if(Limb.SizeSquared()>Max*Max)Request=Hip+Limb.GetSafeNormal()*Max;
            }
            if(GiveRoom && bExchange)Request=Balance.Fold(Foot,Feet[I],Request,Shift,World,I,Dt);
            const FQuat Tilt=FQuat::Slerp(L.End.GetRotation(),Foot.Angle,Settle);
            const auto Rest=GiveRoom?FStrideRoom::Knee(Foot,Request,Shift,Feet[I],Dt,Pivot.TurnRoom):L.Pole();
            const auto Toward=FMath::Lerp(Rest,FVector(I==0?.38:-.38,1.,0.),Fold);
            FVector Goal=L.Solve(Pose,Request,Tilt,Toward,Shift);
            if(Settle>=.999f && !Feet[I].bFlat)
            {
                const auto Step=Foot.Gaiter(Pose,I,Feet[I],World);
                if(!Step.IsNearlyZero())Goal=L.Solve(Pose,Goal+Step,Tilt,Toward,Shift);
                if(Feet[I].Tile.bActive)for(int It=0;It<3;It++)
                {
                    const double Lift=Foot.HeelLift(Pose,Feet[I],World);
                    if(Lift<.03)break;
                    Goal=L.Solve(Pose,Goal+FVector(0.,0.,Lift),Tilt,Toward,Shift);
                }
            }
            const double Span=FVector::Distance(Goal,L.Start.GetLocation()+Shift);
            Feet[I].Flex=FMath::Acos(FMath::Clamp((Span*Span-L.U*L.U-L.V*L.V)/(2.*L.U*L.V),-1.,1.));
            const FVector Actual=World.TransformVectorNoScale(Goal-L.End.GetLocation()-FVector(0,I==0?Stagger:-Stagger,0));
            Foot.Roll(Pose,Feet[I],World,Goal,Actual,Dt);
            Foot.Save(Feet[I],Actual-Balance.Residual[I]);
            Feet[I].LastAnkle=World.TransformPosition(Goal);
            Feet[I].bWasOnTile=Feet[I].Tile.bActive;
            AirLegs[I].Track(Pose,L,0.);
        }
        Tuck(Pose,Fold);
    }
};
}
