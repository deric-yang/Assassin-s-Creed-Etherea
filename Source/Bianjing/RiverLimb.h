#pragma once
#include "CoreMinimal.h"
#include "BonePose.h"

// Three joints with a prescribed hinge plane. Everything is in component
// space, in centimetres. A marker on the front of the bind leg travels
// with the femur. This avoids guessing the knee side from a world axis.
struct FRiverLimb
{
    FCompactPoseBoneIndex Parent,Upper,Lower,Tip;
    FTransform Root,Start,Middle,End,RefA,RefB,RefTip;
    double U=0.,V=0.;
    static FTransform Absolute(const FCompactPose& Pose,FCompactPoseBoneIndex J,bool bRest=false)
    {
        FTransform Value=FTransform::Identity;
        for(;J.GetInt()>=0;J=Pose.GetParentBoneIndex(J))Value*=bRest?Pose.GetRefPose(J):Pose[J];
        return Value;
    }
    static FCompactPoseBoneIndex Lookup(const FCompactPose& Pose,const FName& Name)
    {
        const FBoneContainer& Bones=Pose.GetBoneContainer();
        const int32 I=Bones.GetReferenceSkeleton().FindBoneIndex(Name);
        if(I<0)return FCompactPoseBoneIndex(INDEX_NONE);
        return Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(I));
    }
    bool Read(const FCompactPose& Pose,const FName& Name)
    {
        Tip=Lookup(Pose,Name);if(Tip.GetInt()<0)return false;
        Lower=Pose.GetParentBoneIndex(Tip);if(Lower.GetInt()<0)return false;
        Upper=Pose.GetParentBoneIndex(Lower);if(Upper.GetInt()<0)return false;
        Parent=Pose.GetParentBoneIndex(Upper);if(Parent.GetInt()<0)return false;
        Root=Absolute(Pose,Parent);
        Start=Pose[Upper]*Root;
        Middle=Pose[Lower]*Start;
        End=Pose[Tip]*Middle;
        RefA=Absolute(Pose,Upper,true);
        RefB=Pose.GetRefPose(Lower)*RefA;
        RefTip=Pose.GetRefPose(Tip)*RefB;
        U=(Middle.GetLocation()-Start.GetLocation()).Size();
        V=(End.GetLocation()-Middle.GetLocation()).Size();
        return U>1. && V>1.;
    }
    // Return a correction to the hinge plane for an outstretched leg.
    FVector Pole(bool bArm=false) const
    {
        const FVector Aim=(End.GetLocation()-Start.GetLocation()).GetSafeNormal();
        const FVector Out=Middle.GetLocation()-Start.GetLocation();
        const FVector Spare=(Start.GetRotation()*RefA.GetRotation().Inverse()).RotateVector(
                   bArm?-FVector::RightVector:FVector::RightVector);
        const FVector Perp=Out-Aim*FVector::DotProduct(Out,Aim);
        const FVector Fallback=(Spare-Aim*FVector::DotProduct(Spare,Aim)).GetSafeNormal();
        return FVector::DotProduct(Perp,Fallback)>0. && Perp.SizeSquared()>.25?Perp.GetSafeNormal():Fallback;
    }
    static FQuat Direction(FVector Offset,FVector NewAxis,FVector Marker,FQuat Rest)
    {
        const auto A=FRotationMatrix::MakeFromXY(Offset,FVector::RightVector).ToQuat();
        const auto B=FRotationMatrix::MakeFromXY(NewAxis,Marker).ToQuat();
        return (B*A.Inverse()*Rest).GetNormalized();
    }
    // Preserve the flexor roll of the sampled wrist when the hand
    // encounters a surface before the end of its authored reach.
    void MovePalm(FCompactPose& Pose,FVector Goal,const FQuat& Tilt=FQuat::Identity,double WristLimit=43.)
    {
        const FVector B=End.GetLocation()-Middle.GetLocation();
        const FVector Unit=B.GetSafeNormal();
        const FVector Axis=(End.GetLocation()-Start.GetLocation()).GetSafeNormal();
        const FVector Toward=Pole(true);
        const FVector Marker=FVector::CrossProduct(-FVector::CrossProduct(Axis,Toward).GetSafeNormal(),B);
        const FQuat Natural=Direction(RefTip.GetLocation()-RefB.GetLocation(),B,Marker,RefB.GetRotation());
        const FQuat Twist=Middle.GetRotation()*Natural.Inverse();
        const double Roll=FMath::UnwindRadians(2.*FMath::Atan2(FVector::DotProduct(Unit,FVector(Twist.X,Twist.Y,Twist.Z)),Twist.W));
        Solve(Pose,Goal,(Tilt*End.GetRotation()).GetNormalized(),Toward,FVector::ZeroVector,true,Roll,WristLimit);
    }
    FVector Solve(FCompactPose& Pose,FVector Goal,FQuat Orientation,FVector Toward,FVector Shift=FVector::ZeroVector,
                  bool bArm=false,double WristRoll=0.,double WristLimit=43.)
    {
        const FVector From=Start.GetLocation()+Shift;
        const FVector Target=Goal-From;
        const FVector Axis=Target.GetSafeNormal();
        const FVector Plane=FVector::CrossProduct(Axis,Toward).GetSafeNormal();
        if(Plane.IsNearlyZero())return End.GetLocation()+Shift;
        const double Min=FMath::Sqrt(U*U+V*V+2.*U*V*FMath::Cos(FMath::DegreesToRadians(bArm?146.:151.)));
        const double Length=FMath::Clamp(Target.Size(),Min,U+V-.26);
        const double Along=(U*U+Length*Length-V*V)/(2.*Length);
        const FVector D=FVector::CrossProduct(Plane,Axis);
        const FVector A=Axis*Along+D*FMath::Sqrt(FMath::Max(0.,U*U-Along*Along));
        const FVector B=Axis*Length-A;
        const FVector Side=bArm?-Plane:Plane;
        FQuat One=Direction(RefB.GetLocation()-RefA.GetLocation(),A,FVector::CrossProduct(Side,A),RefA.GetRotation());
        FQuat Two=Direction(RefTip.GetLocation()-RefB.GetLocation(),B,FVector::CrossProduct(Side,B),RefB.GetRotation());
        if(bArm)Two=(FQuat(B.GetSafeNormal(),WristRoll)*Two).GetNormalized();
        Pose[Upper].SetRotation((Root.GetRotation().Inverse()*One).GetNormalized());
        Pose[Lower].SetRotation((One.Inverse()*Two).GetNormalized());
        FQuat Relative=(Two.Inverse()*Orientation).GetNormalized();
        const FQuat Rest=Pose.GetRefPose(Tip).GetRotation();
        const double MaxTip=FMath::DegreesToRadians(bArm?WristLimit:76.);
        const double Bend=Relative.AngularDistance(Rest);
        if(Bend>MaxTip)Relative=FQuat::Slerp(Rest,Relative,MaxTip/Bend).GetNormalized();
        Pose[Tip].SetRotation(Relative);
        return From+Axis*Length;
    }
};
