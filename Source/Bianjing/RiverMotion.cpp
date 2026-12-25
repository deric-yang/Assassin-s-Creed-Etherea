#include "RiverMotion.h"
#include "RiverAssets.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "RiverFooting.h"
#include "RiverLaneSteps.h"
#include "RiverLimb.h"

namespace
{
    void Follow(FCompactPose& Pose,FVector2D Aim)
    {
        if(Aim.SizeSquared()<.02)return;
        const auto& Bones=Pose.GetBoneContainer();
        const auto Index=Bones.GetReferenceSkeleton().FindBoneIndex(TEXT("Head"));
        if(Index==INDEX_NONE)return;
        const auto Head=Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
        if(Head.GetInt()<0)return;
        const auto Neck=Bones.GetParentBoneIndex(Head);
        if(Neck.GetInt()<0)return;
        FQuat Spine=FQuat::Identity;
        for(auto At=Bones.GetParentBoneIndex(Neck);At.GetInt()>=0;At=Bones.GetParentBoneIndex(At))
            Spine=Pose[At].GetRotation()*Spine;
        const FQuat Turn=FQuat(FVector::UpVector,FMath::DegreesToRadians(Aim.X))*
                         FQuat(FVector::ForwardVector,FMath::DegreesToRadians(Aim.Y));
        const auto Swing=[&](FCompactPoseBoneIndex Bone,FQuat Parent,double Weight)
        {
            const FQuat Delta=FQuat::Slerp(FQuat::Identity,Turn,Weight);
            Pose[Bone].SetRotation((Parent.Inverse()*Delta*Parent*Pose[Bone].GetRotation()).GetNormalized());
        };
        Swing(Neck,Spine,.568);
        Swing(Head,Spine*Pose[Neck].GetRotation(),.432);
    }

    // Sculling may put the palm behind the line from shoulder to lamp.
    // A chord between those wrist positions folds the arm against the
    // chest, then snaps it straight. Turn the arm through the arc instead.
    static FQuat SwingForearm(FQuat From,FQuat To,const FVector& Axis,double T)
    {
        FQuat BendA,RollA,BendB,RollB;
        From.ToSwingTwist(Axis,BendA,RollA);
        To.ToSwingTwist(Axis,BendB,RollB);
        const auto Radians=[&](const FQuat& Q)
        {
            return FMath::UnwindRadians(2.*FMath::Atan2(FVector::DotProduct(Axis,FVector(Q.X,Q.Y,Q.Z)),Q.W));
        };
        const double Roll=FMath::Lerp(Radians(RollA),Radians(RollB),T);
        return (FQuat::Slerp(BendA,BendB,T)*FQuat(Axis,Roll)).GetNormalized();
    }
    // Extend the hand around its existing joint. Construct the same
    // rail frame as Worn in the forearm bind space so that pronating the
    // forearm cannot swing the thumb across the deployed edge.
    void ClearBracer(FCompactPose& Pose,float Blend)
    {
        if(Blend<=.0001f)return;
        FRiverLimb Arm;
        if(!Arm.Read(Pose,"hand_l"))return;
        // Keep the exposed rail to the outside of the hip and the split
        // skirt. Sweep the whole arm, leaving elbow flexion undisturbed.
        const FVector Axis=Arm.Root.GetRotation().UnrotateVector(FVector::RightVector);
        const FQuat Sweep(Axis,FMath::DegreesToRadians(-13.15*Blend));
        Pose[Arm.Upper].SetRotation((Sweep*Pose[Arm.Upper].GetRotation()).GetNormalized());
        const auto Along=(Arm.RefTip.GetTranslation()-Arm.RefB.GetTranslation()).GetSafeNormal();
        const auto Base=FRotationMatrix::MakeFromXZ(Along,FVector::UpVector).ToQuat();
        const FQuat Back(FVector::RightVector,-FMath::DegreesToRadians(10.5));
        const auto Local=Arm.RefB.GetRotation().Inverse()*Base*Back*Arm.RefTip.GetRotation();
        Pose[Arm.Tip].SetRotation(FQuat::Slerp(Pose[Arm.Tip].GetRotation(),Local,Blend).GetNormalized());
    }

    void ReachHand(FCompactPose& Pose,int32 Index,const FRiverContact& Mark)
    {
        if(Mark.Weight<=.0001f)return;
        static const FName Names[]={TEXT("hand_l"),TEXT("hand_r")};
        FRiverLimb Arm;
        if(!Arm.Read(Pose,Names[Index]))return;
        const FVector Wrist=Arm.End.GetLocation();
        const double Mix=Mark.bArc?1.:FMath::SmoothStep(0.,1.,double(Mark.Weight));
        if(!Mark.bAim)
        {
            const FVector Palm=Arm.End.TransformPosition(Mark.Pad);
            if(FVector::DistSquared(Palm,Mark.Target)>.003)
            {
                Arm.MovePalm(Pose,Wrist+(Mark.Target-Palm)*Mix);
                if(Mix>.999)
                {
                    // Re-evaluate the actual pad after imposing the wrist
                    // limit. The forearm can rotate under a stationary handle.
                    for(int Iter=0;Iter<3;Iter++)
                    {
                        const FTransform Solved=Pose[Arm.Tip]*Pose[Arm.Lower]*Pose[Arm.Upper]*Arm.Root;
                        const FVector Miss=Mark.Target-Solved.TransformPosition(Mark.Pad);
                        if(Miss.SizeSquared()<.001)break;
                        Arm.MovePalm(Pose,Solved.GetLocation()+Miss);
                    }
                }
            }
            return;
        }
        const FQuat Shoulder=Pose[Arm.Upper].GetRotation();
        const FQuat Elbow=Pose[Arm.Lower].GetRotation();
        const FQuat Hand=Pose[Arm.Tip].GetRotation();
        const FVector Goal=FMath::Lerp(Wrist,Mark.Target,Mix);
        FVector Pole=FMath::Lerp(Arm.Pole(true),Mark.Hinge.GetSafeNormal(),Mix);
        if(Mark.bStream)
        {
            const FVector Ray=(Goal-Arm.Start.GetLocation()).GetSafeNormal();
            Pole=FVector(Index?-.38:.38,Ray.Z,-Ray.Y).GetSafeNormal();
        }
        const FQuat Orientation=FQuat::Slerp(Arm.End.GetRotation(),
            Mark.Attitude*Arm.RefTip.GetRotation(),Mix).GetNormalized();
        Arm.Solve(Pose,Goal,Orientation,Pole,FVector::ZeroVector,true);
        // Forearm rotation follows the grasp. Project its twist on the
        // elbow-to-wrist axis before bounding the remaining wrist bend.
        const FTransform Fore=Pose[Arm.Lower]*Pose[Arm.Upper]*Arm.Root;
        const auto Axis=Fore.TransformVectorNoScale(Pose[Arm.Tip].GetTranslation()).GetSafeNormal();
        const auto Twist=Orientation*Pose.GetRefPose(Arm.Tip).GetRotation().Inverse()*Fore.GetRotation().Inverse();
        const double Angle=FMath::UnwindRadians(2.*FMath::Atan2(
            FVector::DotProduct(Axis,FVector(Twist.X,Twist.Y,Twist.Z)),Twist.W));
        const double Roll=FMath::Clamp(Angle,-1.71,1.71);
        Arm.Solve(Pose,Goal,Orientation,Pole,FVector::ZeroVector,true,Roll);
        // A bounded wrist rotates a fingertip off a small target. Move the
        // wrist centre a few millimetres and solve again with the same limits.
        // Pad is measured in the bind space of the open hand.
        if(!Mark.Pad.IsNearlyZero() && Mark.Weight>.73f)
        {
            const FVector Contact=Goal+Mark.Attitude.RotateVector(Mark.Pad);
            const FVector Pad=Arm.RefTip.GetRotation().UnrotateVector(Mark.Pad);
            const double Blend=FMath::SmoothStep(.73,1.,double(Mark.Weight));
            FVector Corrected=Goal;
            const bool Reading=!Mark.ContactHull.IsEmpty();
            for(int32 Pass=0;Pass<(Reading?11:7);++Pass)
            {
                const auto Palm=Pose[Arm.Tip]*Pose[Arm.Lower]*Pose[Arm.Upper]*Arm.Root;
                FVector Miss=Contact-Palm.TransformPosition(Pad);
                if(Reading)
                {
                    // Retain the sliding target along the cover. Along its
                    // normal the first part of the hand to arrive sets the
                    // depth, including after the anatomical wrist limit.
                    const FVector& In=Mark.PaperNormal;
                    const FVector Local=Arm.RefTip.GetRotation().RotateVector(Palm.GetRotation().UnrotateVector(In));
                    const FQuat Sleeve=Palm.GetRotation()*Pose[Arm.Tip].GetRotation().Inverse();
                    const FVector Delta=Arm.RefB.GetRotation().RotateVector(Sleeve.UnrotateVector(In))-Local;
                    double PeakDot=-DBL_MAX;
                    for(const auto& Point:Mark.ContactHull)PeakDot=FMath::Max(PeakDot,Point.Along(Local,Delta));
                    Miss+=In*(Mark.Pad.Dot(Local)-PeakDot);
                }
                if(Miss.SizeSquared()<.0001)break;
                Corrected+=Miss*.734;
                const FVector Target=Goal+(Corrected-Goal).GetClampedToMaxSize((Reading?14.:8.)*Blend);
                Arm.Solve(Pose,Target,Orientation,Pole,FVector::ZeroVector,true,Roll);
            }
        }
        if(Mark.bArc && Mark.Weight<1.f)
        {
            // Interpolate elbow flexion and forearm pronation separately,
            // keeping the lower arm in its anatomical hinge plane.
            const double T=Mark.Weight;
            const FQuat Ref=Pose.GetRefPose(Arm.Lower).GetRotation();
            const FVector Local=Pose[Arm.Tip].GetTranslation().GetSafeNormal();
            Pose[Arm.Upper].SetRotation(FQuat::Slerp(Shoulder,Pose[Arm.Upper].GetRotation(),T).GetNormalized());
            Pose[Arm.Lower].SetRotation((Ref*SwingForearm(Ref.Inverse()*Elbow,
                Ref.Inverse()*Pose[Arm.Lower].GetRotation(),Local,T)).GetNormalized());
            Pose[Arm.Tip].SetRotation(FQuat::Slerp(Hand,Pose[Arm.Tip].GetRotation(),T).GetNormalized());
        }
    }

    // Convert only the chain leading to the grip. This runs on the animation
    // worker, after the ordinary pose blend, without touching a world object.
    void GripStave(FCompactPose& Pose,float T)
    {
        const FBoneContainer& Bones=Pose.GetBoneContainer();
        static const FName LeftHand(TEXT("hand_l"));
        const int32 HandIndex=Bones.GetReferenceSkeleton().FindBoneIndex(LeftHand);
        if(HandIndex==INDEX_NONE)return;
        const auto Hand=Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(HandIndex));
        if(Hand.GetInt()<0)return;
        const auto Fore=Bones.GetParentBoneIndex(Hand);
        if(Fore.GetInt()<0)return;
        const auto Upper=Bones.GetParentBoneIndex(Fore);
        if(Upper.GetInt()<0)return;
        FTransform Shoulder=Pose[Upper];
        for(auto Id=Bones.GetParentBoneIndex(Upper);Id.GetInt()>=0;Id=Bones.GetParentBoneIndex(Id))
            Shoulder*=Pose[Id];
        const FTransform Elbow=Pose[Fore]*Shoulder;
        const FTransform Wrist=Pose[Hand]*Elbow;
        const FVector A=Shoulder.GetTranslation();
        const FVector OldUpper=Elbow.GetTranslation()-A;
        const FVector OldFore=Wrist.GetTranslation()-Elbow.GetTranslation();
        const double U=OldUpper.Size(),V=OldFore.Size();
        if(U<2.||V<2.)return;
        // In mesh space +X is the left shoulder and +Y is the forward axis.
        // The reference grip folds in the XZ plane about the local Y shaft.
        const double Wave=FMath::Sin(T),Sway=FMath::Cos(1.38*T+.83);
        const FVector Shaft=FVector(-.109+.022*Wave,-.155+.027*Sway,1.).GetSafeNormal();
        const FQuat Palm=FRotationMatrix::MakeFromYX(Shaft,FVector(-.323,.981,.19)).ToQuat();
        const FVector Grip=FVector(24.46+.123*(A.X-22.)+Wave*1.14,
                                   32.87+.382*A.Y+.731*Sway,
                                   A.Z-12.42+.719*FMath::Sin(T*1.98+.36));
        const FVector Want=Grip-Palm.RotateVector(FVector(9.8,-1.2,.5))-A;
        const FVector D=Want.GetSafeNormal();
        const double Length=FMath::Clamp(Want.Size(),FMath::Abs(U-V)+.13,U+V-.13);
        if(D.IsNearlyZero())return;
        const double Along=(U*U+Length*Length-V*V)/(2.*Length);
        const FVector Down(.517,-.402,-.83);
        const FVector Bend=(Down-D*FVector::DotProduct(Down,D)).GetSafeNormal();
        const FVector Aim1=D*Along+Bend*FMath::Sqrt(FMath::Max(0.,U*U-Along*Along));
        const FVector Aim2=D*Length-Aim1;
        // Do not carry an expressive sleeve twist from a waving arm through
        // a large half-turn. A pole vector defines a stable elbow plane.
        auto Aim=[](FVector Axis,FVector NewAxis,FVector AxisZ)
        {
            FQuat LocalAxes=FRotationMatrix::MakeFromXY(Axis,FVector::RightVector).ToQuat();
            FQuat Goal=FRotationMatrix::MakeFromXZ(NewAxis,AxisZ).ToQuat();
            return (Goal*LocalAxes.Inverse()).GetNormalized();
        };
        const FVector Side=FVector::CrossProduct(Aim1,Aim2).GetSafeNormal();
        const FQuat Parent=Shoulder.GetRotation()*Pose[Upper].GetRotation().Inverse();
        const FQuat One=Aim(Pose[Fore].GetTranslation(),Aim1,Side);
        const FQuat Two=Aim(Pose[Hand].GetTranslation(),Aim2,FVector::CrossProduct(Aim2,Shaft));
        Pose[Upper].SetRotation((Parent.Inverse()*One).GetNormalized());
        Pose[Fore].SetRotation((One.Inverse()*Two).GetNormalized());
        Pose[Hand].SetRotation((Two.Inverse()*Palm).GetNormalized());
    }

    // An elbow hinges and the forearm rolls about its length. A single
    // quaternion crossfade between very different rolls swings the wrist
    // away from the hinge plane (16 degrees on an interrupted rubbing).
    // Transport the old roll along the short arc of the two forearm
    // directions, then interpolate roll about that shared direction.
    // No bone length, IK target or endpoint pose is changed.
    void BlendElbow(FCompactPose& From,FCompactPose& To,FName Hand,double Part)
    {
        const auto Tip=FRiverLimb::Lookup(To,Hand);
        if(Tip.GetInt()<0)return;
        const auto Mid=To.GetParentBoneIndex(Tip);
        if(Mid.GetInt()<0)return;
        const FVector Axis=To.GetRefPose(Tip).GetLocation().GetSafeNormal();
        if(Axis.IsNearlyZero())return;
        const FQuat Start=From[Mid].GetRotation();
        const FQuat Finish=To[Mid].GetRotation();
        const FQuat Arc=FQuat::FindBetweenNormals(Start.RotateVector(Axis),Finish.RotateVector(Axis));
        const FQuat Aligned=Arc.Inverse()*Finish;
        const FQuat Roll=FQuat::Slerp(Start,Aligned,Part);
        const FQuat Together=(FQuat::Slerp(FQuat::Identity,Arc,Part)*Roll).GetNormalized();
        // Write to the two working pose copies to keep curve, attribute
        // and translation blending on the engine path below.
        From[Mid].SetRotation(Together);
        To[Mid].SetRotation(Together);
    }

    double ArmEase(double Time)
    {
        // Keep the landing window in sync with the loading foot. The arms
        // have a longer arc here. A short ease and a steady middle avoid a
        // large angular peak on the first running step after a jump.
        constexpr double Edge=.155;
        const double X=FMath::Clamp(Time,0.,1.);
        const double Start=X*X/(2.*Edge);
        const double End=(1.-X)*(1.-X)/(2.*Edge);
        return X<Edge?Start/(1.-Edge):X>1.-Edge?1.-End/(1.-Edge):(X-.5*Edge)/(1.-Edge);
    }
    // Free-hanging legs take weight a little later than the trolley. Keep the
    // soles where the recorded landing put them while the hips move down.
    void Dismount(FCompactPose& Pose,double T)
    {
        auto Ramp=[&](double A,double B){return FMath::SmoothStep(A,B,T);};
        const double Free=Ramp(.844,1.361)*(1.-Ramp(4.11,4.976));
        const double Brace=Ramp(4.09,4.824)*(1.-Ramp(4.77,5.025));
        const double Load=Ramp(5.005,5.188)*(1.-Ramp(5.19,5.81));
        const double Lift=Ramp(5.56,5.794)*(1.-Ramp(5.794,5.993));
        if(Free+Load+Brace+Lift<.00001)return;
        FRiverLimb Legs[2];
        if(!Legs[0].Read(Pose,"foot_l") || !Legs[1].Read(Pose,"foot_r"))return;
        const auto Hips=FRiverLimb::Lookup(Pose,"pelvis");
        const auto Chest=FRiverLimb::Lookup(Pose,"spine_02");
        if(Hips.GetInt()<0 || Chest.GetInt()<0)return;
        const double Swing=Free*FMath::Sin((T-1.16)*3.44);
        const double Bank=Free*FMath::Sin(T*4.29-.44);
        const FVector Delta(5.2*Bank-1.8*Load,-6.8*Swing-6.32*Load,
                             -3.33*Free+1.9*Swing-1.81*Brace-14.7*Load+.78*Lift);
        const auto Basis=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Hips));
        Pose[Hips].AddToTranslation(Basis.InverseTransformVectorNoScale(Delta));
        const auto Spine=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Chest)).GetRotation();
        const auto Tilt=FQuat(FVector::XAxisVector,.102*Swing-.216*Load-.072*Brace)*
                        FQuat(FVector::YAxisVector,-.079*Bank)*FQuat(FVector::ZAxisVector,.118*Swing-.049*Load);
        Pose[Chest].SetRotation((Spine.Inverse()*Tilt*Spine*Pose[Chest].GetRotation()).GetNormalized());
        for(int I=0;I<2;++I)
        {
            const double D=I?-1.:1.;
            const auto& Limb=Legs[I];
            const auto Kick=FQuat(FVector::XAxisVector,
                .19*Swing+.164*Free*FMath::Sin(4.84*T+.77*D)-.104*Brace);
            const auto Old=Limb.End.GetLocation();
            const auto Arc=Old-Limb.Start.GetLocation();
            const auto SwingFoot=Kick.RotateVector(Arc)-Arc;
            const auto Toe=Old+SwingFoot+FVector(3.*Bank,0.,0.)+Delta*Free;
            FRiverLimb Result;
            if(Result.Read(Pose,I?"foot_r":"foot_l"))
            {
                const FVector Pole=FMath::Lerp(Limb.Pole(),FVector(.165*D,1.,.12),.76*Load);
                Result.Solve(Pose,Toe,Kick*Limb.End.GetRotation(),Pole);
            }
        }
    }
    // The two students at the rear and three praying visitors turn away from
    // what they were doing. The moving foot opens the stance first. The other
    // one keeps its previous world yaw while the body catches up to it.
    // From the kneel, take the right shoulder down and forward towards
    // the catch. The pelvis and both supporting feet remain planted.
    void Incline(FCompactPose& Pose,double Fraction)
    {
        for(FName Bone:{FName("spine_01"),FName("spine_02")})
        {
            const auto Joint=FRiverLimb::Lookup(Pose,Bone);
            if(Joint.GetInt()<0)continue;
            const auto Base=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Joint)).GetRotation();
            const FQuat Lower=FQuat(FVector::XAxisVector,-.167*Fraction)*
                FQuat(FVector::ZAxisVector,-.086*Fraction)*FQuat(FVector::YAxisVector,-.041*Fraction);
            Pose[Joint].SetRotation((Base.Inverse()*Lower*Base*Pose[Joint].GetRotation()).GetNormalized());
        }
    }
#include "RiverManners.inl"

    void Answer(FCompactPose& Pose,const FVector2D& Turn)
    {
        const double Arc=Turn.X,Along=Turn.Y;
        if(Along<=.0001 || Along>=.9999 || FMath::Abs(Arc)<.001)return;
        const int32 Steps=FMath::Clamp(FMath::CeilToInt(FMath::Abs(Arc)/43.),2,4);
        const int32 Lead=Arc>0.?1:0;
        const double T=Along*Steps;
        FRiverLimb Feet[2];
        if(!Feet[0].Read(Pose,"foot_l") || !Feet[1].Read(Pose,"foot_r"))return;
        const auto Hip=FRiverLimb::Lookup(Pose,"pelvis");
        if(Hip.GetInt()<0)return;
        const double Settle=FMath::SmoothStep(.0,.64,T)*FMath::SmoothStep(.0,.64,Steps-T);
        const double Weight=FMath::Sin(T*UE_DOUBLE_PI)*(Lead?1.:-1.);
        const FVector Balance(2.3*Weight*Settle,0.,-2.06*Settle-.74*Weight*Weight);
        const auto Base=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Hip));
        Pose[Hip].AddToTranslation(Base.InverseTransformVectorNoScale(Balance));
        for(int32 I:{0,1})
        {
            double Planted=0.,Lift=0.;
            for(int32 Beat=I==Lead?0:1;Beat<Steps;Beat+=2)
            {
                const double U=FMath::SmoothStep(.014,.986,T-Beat);
                Planted=FMath::Lerp(Planted,FMath::Min(double(Steps),Beat+1.5),U);
                Lift+=4.*U*(1.-U);
            }
            const double Relative=FMath::DegreesToRadians(Arc/Steps*(Planted-T));
            const auto& Foot=Feet[I];
            const FQuat Open(FVector::ZAxisVector,Relative);
            const FVector Position=Open.RotateVector(Foot.End.GetLocation())+
                FVector((I?-1.:1.)*.68*Lift,.88*Lift,4.96*Lift);
            const FVector Ahead=FQuat(FVector::ZAxisVector,.62*Relative).RotateVector(
                FVector(I?-.12:.12,1.,.08));
            const auto Pole=FMath::Lerp(Foot.Pole(),Ahead,.86*Settle);
            FRiverLimb Leg;
            if(Leg.Read(Pose,I?"foot_r":"foot_l"))
                Leg.Solve(Pose,Position,Open*Foot.End.GetRotation(),Pole);
        }
    }
    struct FRiverPoseProxy final : FAnimInstanceProxy
    {
        explicit FRiverPoseProxy(URiverMotion* Owner):FAnimInstanceProxy(Owner){}
        UAnimSequence* A=nullptr;
        TArray<FTransform> Rendered,Source,Planted;
        bool bHero=false,bSnapshot=false,bInterrupted=false;
        uint32 Edited=0;
        TUniquePtr<BianFooting::FSolver> Solver;
        TUniquePtr<BianStreet::FLane> Lane;
        UAnimSequence* B=nullptr;
        UAnimSequence* Mate=nullptr;
        UAnimSequence *Stone[2][2]{};
        float North=.0f;
        float Rise=.0f,Rush=.0f,Beat=.0f;
        double TM=0.;
        float W=0.f;
        double TA=0,TB=0;
        float Weight=1;
        double ArmPart=1.;
        float CanopyTime=0,LineTime=-1.f;
        FRiverContact Hands[2];
        FRiverUtterance Reply;
        float WristGuard=0.f;
        FVector2D Attention=FVector2D::ZeroVector;
        FVector2D Greeting=FVector2D::ZeroVector;
        bool bCanopy=false;
        virtual void PreUpdate(UAnimInstance* Instance,float Dt) override
        {
            FAnimInstanceProxy::PreUpdate(Instance,Dt);
            const auto* M=CastChecked<URiverMotion>(Instance);
            A=M->Live; B=M->Previous;
            bHero=M->bTraveller;
            if(bHero)
            {
                if(!Solver)Solver=MakeUnique<BianFooting::FSolver>();
                Solver->Gather(M,Dt);
            }
            if(!bHero && M->bLane && !Lane)Lane=MakeUnique<BianStreet::FLane>(*M);
            if(Lane)Lane->Gather(*M,Dt);
            bSnapshot=M->Transition!=Edited;
            if(bSnapshot)bInterrupted=bHero || (B && Weight<.999f);
            Edited=M->Transition;
            Mate=M->CycleB;
            W=M->CycleMix;
            Rise=M->StairWeight();
            if(Rise>.0005f)
            {
                Rush=M->Trot;Beat=M->NormalizedStep;
                North=FMath::SmoothStep(-1.f,1.f,M->Rise);
                Stone[0][0]=M->Library.FindRef("StepBelow");
                Stone[0][1]=M->Library.FindRef("RushBelow");
                Stone[1][0]=M->Library.FindRef("StepAbove");
                Stone[1][1]=M->Library.FindRef("RushAbove");
            }
            if(Mate)TM=M->NormalizedStep*Mate->GetPlayLength();
            Hands[0]=M->Hands[0];Hands[1]=M->Hands[1];WristGuard=M->WristGuard;
            Greeting=M->Greeting;
            Reply=M->Reply;
            Attention=M->Attention;
            bCanopy=M->bCanopy;
            CanopyTime=M->CanopyTime;
            LineTime=bHero && M->State=="Roller"?M->LiveTime:-1.f;
            TA=M->LiveTime;TB=M->OldTime;
            Weight=FMath::SmoothStep(0.f,1.f,M->Blend);
            const bool Landing=bHero && M->bTravelling && B &&
                (B==M->Library.FindRef("Soar") || B==M->Library.FindRef("Sail") || B==M->Library.FindRef("Bound"));
            ArmPart=Landing?ArmEase(M->Blend):double(Weight);
        }
        virtual bool Evaluate(FPoseContext& Output) override
        {
            Output.ResetToRefPose();
            if(A)
            {
                FAnimationPoseData OutPose(Output);
                A->GetAnimationPose(OutPose,FAnimExtractContext(TA));
                if(Mate && W>.001f)
                {
                    FPoseContext Extra(Output);
                    Extra.ResetToRefPose();
                    FAnimationPoseData Frame(Extra);
                    Mate->GetAnimationPose(Frame,FAnimExtractContext(TM));
                    FAnimationRuntime::BlendTwoPosesTogetherInPlace(OutPose,Frame,1.f-W);
                }
                if(Rise>.0005f)
                {
                    // Cross the landing in the same stride. Cadence is
                    // independent of the sign of the grade.
                    FPoseContext StonePose(Output);
                    StonePose.ResetToRefPose();
                    FAnimationPoseData Preview(StonePose);
                    float Total=.0f;
                    for(int32 Face=0;Face<2;++Face)
                    for(int32 Fast=0;Fast<2;++Fast)
                    {
                        const float Share=(Face?North:1.f-North)*(Fast?Rush:1.f-Rush);
                        UAnimSequence* Track=Stone[Face][Fast];
                        if(Share<.0005f || !Track)continue;
                        const auto Phase=FAnimExtractContext(double(Beat*Track->GetPlayLength()));
                        if(Total==.0f)Track->GetAnimationPose(Preview,Phase);
                        else
                        {
                            FPoseContext Extra(Output);
                            Extra.ResetToRefPose();
                            FAnimationPoseData Second(Extra);
                            Track->GetAnimationPose(Second,Phase);
                            FAnimationRuntime::BlendTwoPosesTogetherInPlace(Preview,Second,Total/(Total+Share));
                        }
                        Total+=Share;
                    }
                    if(Total>.0f)FAnimationRuntime::BlendTwoPosesTogetherInPlace(OutPose,Preview,1.f-Rise);
                }
                if(B && Weight<.999f)
                {
                    FPoseContext Other(Output);
                    Other.ResetToRefPose();
                    FAnimationPoseData OtherPose(Other);
                    // Preserve the last actual blend: picking just one old clip
                    // drops the secondary stride during a stop or mid-turn.
                    if(bSnapshot && bInterrupted)
                    {
                        // Just past a ledge the support height continues to
                        // ease out in the solver. Do not snapshot it into
                        // the airborne pose or it is applied twice.
                        // A kneeling pose only moves the two legs. Carry both
                        // real placements into the first standing step or the
                        // feet will jump back to the width of the source take.
                        const bool KeepPins=Solver && (!Solver->bWorking || Solver->bAfterKneel) && Solver->PerchHeight<=0.;
                        Source=KeepPins && !Planted.IsEmpty()?Planted:Rendered;
                    }
                    if(bInterrupted && Source.Num()==Output.Pose.GetNumBones())
                    {
                        for(FCompactPoseBoneIndex J:Other.Pose.ForEachBoneIndex())Other.Pose[J]=Source[J.GetInt()];
                    }
                    else B->GetAnimationPose(OtherPose,FAnimExtractContext(TB));
                    BlendElbow(Other.Pose,Output.Pose,TEXT("hand_l"),ArmPart);
                    BlendElbow(Other.Pose,Output.Pose,TEXT("hand_r"),ArmPart);
                    FAnimationRuntime::BlendTwoPosesTogetherInPlace(OutPose,OtherPose,Weight);
                }
                // A short rest or a second request can interrupt a blended
                // action. Retain the blend before contact, otherwise the
                // last correction would run twice on the following frame.
                if(!bHero && B && Weight<.999f)
                {
                    Rendered.SetNumUninitialized(Output.Pose.GetNumBones());
                    for(FCompactPoseBoneIndex J:Output.Pose.ForEachBoneIndex())Rendered[J.GetInt()]=Output.Pose[J];
                }
                if(Lane)Lane->Apply(Output.Pose);
                if(Greeting.X!=0.)Answer(Output.Pose,Greeting);
                if(Hands[1].LeanIn>0.f)Incline(Output.Pose,Hands[1].LeanIn);
                if(!bHero && Reply.Speaker!=0)Market::Speak(Output.Pose,Reply);
                Follow(Output.Pose,Attention);
                if(bCanopy)GripStave(Output.Pose,CanopyTime);
                if(LineTime>=0.f)Dismount(Output.Pose,LineTime);
                ReachHand(Output.Pose,0,Hands[0]);ReachHand(Output.Pose,1,Hands[1]);
                if(bHero)
                {
                    Rendered.SetNumUninitialized(Output.Pose.GetNumBones());
                    for(FCompactPoseBoneIndex J:Output.Pose.ForEachBoneIndex())Rendered[J.GetInt()]=Output.Pose[J];
                    if(Solver)Solver->Apply(Output.Pose,bSnapshot);
                    Planted.SetNumUninitialized(Output.Pose.GetNumBones());
                    for(FCompactPoseBoneIndex J:Output.Pose.ForEachBoneIndex())Planted[J.GetInt()]=Output.Pose[J];
                }
                // The sweep is relative to the current pose. Never store it
                // in the source of a transition or a stop will apply it twice.
                ClearBracer(Output.Pose,WristGuard);
            }
            return true;
        }
    };
    float Advance(float Time,float Dt,const UAnimSequence* Clip)
    {
        return Clip ? FMath::Fmod(Time+Dt,FMath::Max(.001f,Clip->GetPlayLength())) : 0.f;
    }
    bool IsStride(FName Move)
    {
        return Move=="Walk" || Move=="Jog" || Move=="Run" || Move=="Push" || Move=="Carry" || Move=="Skitter" || Move=="Cheer";
    }
}

FAnimInstanceProxy* URiverMotion::CreateAnimInstanceProxy(){ return new FRiverPoseProxy(this); }
void URiverMotion::DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy){delete static_cast<FRiverPoseProxy*>(Proxy);}
void URiverMotion::LoadLibrary(const FString& Name,const TArray<FName>& Moves)
{
    if(Library.IsEmpty())
    {
        const bool bHero=Name==TEXT("FerryRunner");
        bFlow=bHero ? (GetSkelMeshComponent() && GetSkelMeshComponent()->GetSkeletalMeshAsset() &&
                          (GetSkelMeshComponent()->GetSkeletalMeshAsset()->GetFName()==TEXT("SK_Wanderer") ||
                           GetSkelMeshComponent()->GetSkeletalMeshAsset()->GetFName()==TEXT("SK_Heron"))) :
              !FParse::Param(FCommandLine::Get(),TEXT("LegacyGait")) && Name!=TEXT("Chestnut") && Name!=TEXT("Miller");
        bTraveller=bHero && bFlow;
        if(bSmall)bFlow=true;
        if(bFlow && !bHero)ShoeName=Name;
        if(bFlow)
        {
            static const auto Stocks=River::Read(TEXT("Gaits"));
            static const auto Children=River::Read(TEXT("Children"));
            const auto& Gaits=bSmall?Children:Stocks;
            if(Gaits && Gaits->HasField(Name))
            {
                const auto D=Gaits->GetObjectField(Name);
                for(const auto& I:D->Values)
                    Pace.Add(FName(I.Key.ToView()),I.Value->AsNumber());
            }
        }
    }
    for(FName K : Moves)
    {
        const FString Asset=Name+K.ToString();
        const FString Path=TEXT("/Game/River/People/")+Name+(bSmall?TEXT("/Small/Moves/"):bFlow?TEXT("/Flow/Moves/"):TEXT("/Moves/"))+Asset+TEXT(".")+Asset;
        UAnimSequence* Clip=LoadObject<UAnimSequence>(nullptr,*Path);
        if(Clip)Library.Add(K,Clip);
        else UE_LOG(LogTemp,Warning,TEXT("BIAN missing %s"),*Path);
    }
}
void URiverMotion::Pose(FName Move,float Dt,float Rate,float Fade,float Phase)
{
    bStrideContact=false;
    if(bTravelling && Move=="Rest")bLeftLead=NormalizedStep<.157f || NormalizedStep>.619f;
    else if(Move!="Rest")bLeftLead=false;
    bTravelling=false;CycleB=nullptr;CycleMix=0.f;
    UAnimSequence* Next=Library.FindRef(Move);
    if(!Next)return;
    bLaneMove=bLane && IsStride(Move);
    if(Next!=Live)
    {
        ++Transition;
        Previous=Live;OldTime=LiveTime;OldRate=LiveRate;
        if(bFlow && IsStride(State) && !IsStride(Move))OldRate=0;
        bool bKeep=Previous && IsStride(State) && IsStride(Move);
        LiveTime=bKeep?Next->GetPlayLength()*OldTime/FMath::Max(.001f,Previous->GetPlayLength()):StartPhase*Next->GetPlayLength();
        if(bLaneMove && Previous && !bKeep && Phase<0)
        {
            const auto* Mesh=GetSkelMeshComponent();
            const auto L=Mesh->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
            const auto R=Mesh->GetSocketTransform(TEXT("foot_r"),RTS_Component).GetLocation();
            const bool Left=L.Y>R.Y;
            const double Ahead=Left?L.Y:R.Y;
            const double Scale=bSmall?.77:1.;
            const double Start=FMath::Clamp(-.012-(Ahead+.85)/(139.*Scale),-.171,.135);
            LiveTime=Next->GetPlayLength()*FMath::Fmod(float(Start)+(Left?1.f:.5f),1.f);
        }
        StartPhase=0;
        Live=Next;State=Move;FadeTime=FMath::Max(.01f,Fade);
        Blend=Previous?0.f:1.f;
    }
    Blend=FMath::Min(1.f,Blend+Dt/FadeTime);
    LiveRate=Rate;
    LiveTime=Phase<0?Advance(LiveTime,Dt*Rate,Live):FMath::Clamp(Phase,0.f,.9999f)*Live->GetPlayLength();
    if(Blend>=1.f)Previous=nullptr;
    else OldTime=Advance(OldTime,Dt*OldRate,Previous);
}

void URiverMotion::Look(const FVector& World,float Strength,float Dt)
{
    FVector2D Want=FVector2D::ZeroVector;
    if(Strength>0)
    {
        const auto* Body=GetSkelMeshComponent();
        const FVector Eye=Body->GetSocketLocation(TEXT("Head"))+FVector(0.,0.,7.);
        const FVector Offset=Body->GetComponentTransform().InverseTransformVectorNoScale(World-Eye);
        const double Yaw=FMath::RadiansToDegrees(FMath::Atan2(-Offset.X,Offset.Y));
        const double Pitch=FMath::RadiansToDegrees(FMath::Atan2(Offset.Z,FMath::Max(16.,Offset.Size2D())));
        const double Gain=Strength*(1.-FMath::SmoothStep(97.,144.,FMath::Abs(Yaw)));
        Want=FVector2D(FMath::Clamp(Yaw*.75,-53.,53.),FMath::Clamp(Pitch*.68,-27.,25.))*Gain;
    }
    const FVector2D Change=Want-Attention;
    const double Distance=Change.Size();
    if(Distance>.01)
        Attention+=Change*FMath::Min(FMath::Min(1.,double(Dt)*8.27),Dt*148./Distance);
    else Attention=Want;
}

float URiverMotion::Nominal(FName K) const
{
    const float* Value=Pace.Find(K);
    return Value?*Value:(K==TEXT("Carry")?94.f:133.f);
}

float URiverMotion::StairPace(float Dt,float Normal)
{
    if(!bTraveller || !Ready("StepAbove") || !Ready("RushAbove") ||
       !Ready("StepBelow") || !Ready("RushBelow") || FParse::Param(FCommandLine::Get(),TEXT("FlatCycles")))
        return Normal;
    auto* Mesh=GetSkelMeshComponent();
    const auto* P=Mesh?Cast<ARiverRunner>(Mesh->GetOwner()):nullptr;
    if(!P || P->Mode!=ERunnerMove::Free || !P->GetCharacterMovement()->IsMovingOnGround())
    {
        Stones=0.f;Rise=0.f;return Normal;
    }
    // Read the stone ahead of the player in travel direction. Ignore rails,
    // threshold lips and single steps. No stair-volume names are needed.
    const FVector Location=Mesh->GetComponentLocation();
    const FVector Dir=P->GetVelocity().Size2D()>70.?P->GetVelocity().GetSafeNormal2D():P->GetActorForwardVector();
    FCollisionQueryParams Omit(SCENE_QUERY_STAT(StepDetect),false,P);
    int32 Up=0,Down=0;
    double Prev=Location.Z;
    bool bValid=false;
    for(int j=-2;j<=5;++j)
    {
        const FVector X=Location+Dir*(j*22.);
        FHitResult H;
        // Look through a high nosing and two further risers. A 65 cm
        // probe only recognised the descent after the first trailing
        // boot had already crossed the edge of the quay.
        const bool Found=P->GetWorld()->LineTraceSingleByChannel(H,X+FVector(0.,0.,53.),X-FVector(0.,0.,j>0?104.:65.),ECC_Pawn,Omit)
            // Linear grades can rise 8 cm over a single sample on
            // the bridge. They should never switch to the stair clips.
            && H.ImpactNormal.Z>.985;
        if(Found)
        {
            const double D=H.ImpactPoint.Z-Prev;
            if(bValid && FMath::Abs(D)>7.4 && FMath::Abs(D)<29.)
            {
                if(D>0.)++Up;else ++Down;
            }
            Prev=H.ImpactPoint.Z;
        }
        bValid=Found;
    }
    const float Want=Up>=2 && Up>Down?1.f:Down>=2 && Down>Up?-1.f:0.f;
    const bool Full=Up+Down>=2;
    if(Stones<.003f || (Rise==0.f && !Full))Rise=Want;
    if(Full && Want!=0.f)Rise=FMath::FInterpConstantTo(Rise,Want,Dt,7.8f);
    Stones=FMath::FInterpConstantTo(Stones,Full?1.f:.0f,Dt,Full?5.92f:3.93f);
    const float High=Normal<190.f?111.f:Normal>472.f?346.f:238.f;
    return FMath::Lerp(Normal,High,FMath::SmoothStep(0.f,1.f,Stones));
}

void URiverMotion::Travel(float Dt,float Distance,float Speed)
{
    if(!Ready("Walk") || !Ready("Jog") || !Ready("Run"))return;
    const bool bEnter=!bTravelling;
    const bool bInterrupted=Blend<.984f;
    if(bEnter)
    {
        ++Transition;
        Previous=Live; OldTime=LiveTime; OldRate=LiveRate;
        FadeTime=State=="Rest"?.197f:.133f; Blend=Previous?0.f:1.f;
        // The staggered idle has one foot forward. Enter near that contact.
        if(State=="Rest")
        {
            NormalizedStep=bLeftLead?.953f:.453f;
            if(const USkeletalMeshComponent* Mesh=GetSkelMeshComponent();Mesh && bTraveller)
            {
                // A new press often catches a braking stride before the
                // staggered idle is reached. Match the *rendered* ankle,
                // including its support correction, to the contact curve.
                const auto L=Mesh->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
                const auto R=Mesh->GetSocketTransform(TEXT("foot_r"),RTS_Component).GetLocation();
                if(bInterrupted)
                {
                    const double A=L.Y-3.75*FMath::Max(0.,L.Z-9.);
                    const double B=R.Y-3.75*FMath::Max(0.,R.Z-9.);
                    if(FMath::Abs(A-B)>7.)bLeftLead=A>B;
                }
                const double Ahead=bLeftLead?L.Y:R.Y;
                const double Start=FMath::Clamp(-.012-(Ahead+.85)/182.,-.181,.138);
                NormalizedStep=FMath::Fmod(float(Start)+(bLeftLead?1.f:.5f),1.f);
            }
        }
        else if(State=="Sail" || State=="Float" || State=="Soar" || State=="Land" || State=="Bound")
        {
            // A running leap may land on either foot. Match the visible
            // ankle to the support part of the locomotion cycle. The
            // loading foot must not also get the artificial start arc.
            bLeftLead=State=="Soar" || State=="Bound" || State=="Land";
            double Offset=Speed>475.f?.079:.105;
            if(const auto* Mesh=GetSkelMeshComponent())
            {
                const auto L=Mesh->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
                const auto R=Mesh->GetSocketTransform(TEXT("foot_r"),RTS_Component).GetLocation();
                if(FMath::Abs(L.Z-R.Z)>3. || State=="Float")bLeftLead=L.Z<R.Z;
                const double Cycle=FMath::Lerp(154.,240.,FMath::SmoothStep(153.,327.,double(Speed)))+
                                   115.*FMath::SmoothStep(327.,626.,double(Speed));
                Offset=FMath::Clamp(((bLeftLead?L.Y:R.Y)+1.48)/Cycle,.016,.151);
            }
            NormalizedStep=(bLeftLead?1.f:.5f)-float(Offset);
        }
        GaitSpeed=State=="Rest"?153.f:Speed;
    }
    Blend=FMath::Min(1.f,Blend+Dt/FadeTime);
    if(Blend>=1.f)Previous=nullptr;
    else OldTime=Advance(OldTime,Dt*OldRate,Previous);
    bTravelling=true;
    // Interpolate distance per cycle between recordings. Playback follows
    // the capsule's actual travel even after a low frame rate or collision.
    GaitSpeed=FMath::FInterpConstantTo(GaitSpeed,Speed,Dt,GaitSpeed>340.f?1450.f:955.f);
    const bool Fast=GaitSpeed>=327.f;
    const FName First=Fast?FName("Jog"):FName("Walk");
    const FName Second=Fast?FName("Run"):FName("Jog");
    const float Part=Fast?FMath::SmoothStep(327.f,626.f,GaitSpeed):FMath::SmoothStep(153.f,327.f,GaitSpeed);
    UAnimSequence* One=Library.FindRef(First);
    UAnimSequence* Two=Library.FindRef(Second);
    const float FlatCycle=FMath::Lerp(Nominal(First)*One->GetPlayLength(),Nominal(Second)*Two->GetPlayLength(),Part);
    Trot=FMath::SmoothStep(128.f,234.f,GaitSpeed);
    const float Cycle=FMath::Lerp(FlatCycle,FMath::Lerp(84.f,168.f,Trot),StairWeight());
    const float AdvanceBy=FMath::Clamp(Distance/FMath::Max(1.f,Cycle),0.f,.235f);
    const float FlatEntrance=Fast?FMath::Lerp(.374f,.424f,Part):FMath::Lerp(.237f,.374f,Part);
    const float Entrance=FMath::Lerp(FlatEntrance,FMath::Lerp(.274f,.353f,Trot),StairWeight());
    bStrideContact=!bEnter && FMath::FloorToInt(2.f*(NormalizedStep-FootOffset))<FMath::FloorToInt(2.f*(NormalizedStep+AdvanceBy-Entrance));
    FootOffset=Entrance;
    NormalizedStep=FMath::Fmod(NormalizedStep+AdvanceBy,1.f);
    StepRate=Speed/FMath::Max(1.f,Cycle);
    const bool UseB=Part>.5f;
    Live=UseB?Two:One;
    State=UseB?Second:First;
    LiveTime=Live->GetPlayLength()*NormalizedStep;
    LiveRate=StepRate*Live->GetPlayLength();
    CycleMix=UseB?1.f-Part:Part;
    CycleB=CycleMix>.001f?(UseB?One:Two):nullptr;
}
