// Included by RiverFooting after both sole hulls have been defined.
// World action is measured only in Gather. The pose task needs no actor.
struct FPivot
{
#include "RiverSwitchback.inl"
    FVector LastFacing=FVector::ZeroVector;
    double PrevSpeed=0.,Bank=0.,BankVelocity=0.,Time=1.,Span=.4,Power=0.;
    double Handed=1.,HipLoad=0.,Trunk=0.,Waist=0.,Shoulder=0.,Gaze=0.,Lift=0.;
    double Catch=.093,Rate=.016,Peel=0.;
    int32 Leg=INDEX_NONE;
    bool bTurning=false;
    double TurnRoom=0.,YawRate=0.;
    void Sample(const FTransform& World,const UCharacterMovementComponent* Walk,float Dt,bool Allowed)
    {
        if(!Allowed || Dt>.145f || !Walk)
        {
            *this=FPivot{};
            return;
        }
        Rate=Dt;
        const double Speed=Walk->Velocity.Size2D();
        const FVector Heading=World.GetUnitAxis(EAxis::Y).GetSafeNormal2D();
        const FVector Intent=Walk->GetCurrentAcceleration().GetSafeNormal2D();
        const auto Arc=[](const FVector& A,const FVector& B)
        {
            return FMath::RadiansToDegrees(FMath::Atan2(A.X*B.Y-B.X*A.Y,FVector::DotProduct(A,B)));
        };
        const double Delta=LastFacing.IsNearlyZero()?0.:Arc(LastFacing,Heading);
        const double Demand=Intent.IsNearlyZero() || LastFacing.IsNearlyZero()?0.:Arc(LastFacing,Intent);
        const double Angle=FMath::Abs(Demand);
        if(!bTurning && Angle>118. && FMath::Abs(Delta)>1.35 && PrevSpeed>79.)
        {
            // Follow the side the capsule actually took, even at 180
            // degrees where the desired orientation has no unique sign.
            Handed=FMath::Sign(Delta);
            Span=FMath::Clamp(Angle/635.+.133,.306,.436);
            Power=.63+.37*FMath::SmoothStep(141.,568.,PrevSpeed);
            Leg=INDEX_NONE;
            Peel=0.;
            Catch=.046+.038*FMath::SmoothStep(90.,540.,PrevSpeed);
            Time=0.;
            bTurning=true;
        }
        // Only splay on a tight cut. A long straight or a gradual bend
        // needs much less room for the free boot to pass the loaded shin.
        YawRate=Delta/FMath::Max(.001,Rate);
        const double Corner=FMath::SmoothStep(82.,362.,FMath::Abs(Delta)/FMath::Max(.001,Rate));
        TurnRoom=FMath::Max(Corner,TurnRoom-Dt*4.28);
        const double Step=FMath::Clamp(Delta/(391.*Dt),-1.,1.);
        const double Target=bTurning?0.:Step*FMath::Lerp(WalkBank,RunBank,FMath::SmoothStep(129.,511.,Speed))
            *FMath::SmoothStep(24.,144.,Speed);
        // A critically damped response for an ongoing running bend.
        const double Decay=FMath::Exp(-Dt*23.);
        const double Tension=BankVelocity+23.*(Bank-Target);
        Bank=Target+((Bank-Target)+Tension*Dt)*Decay;
        BankVelocity=(BankVelocity-23.*Tension*Dt)*Decay;
        Time=FMath::Min(Span,Time+Dt);
        if(Time>=Span){bTurning=false;Leg=INDEX_NONE;}
        constexpr int32 Last=UE_ARRAY_COUNT(Curve)-1;
        const double Phase=Last*(Time/Span);
        const int32 I=FMath::Min(Last-1,FMath::FloorToInt(Phase));
        const auto Value=[&](int32 J){return Power*FMath::Lerp(Curve[I][J],Curve[I+1][J],Phase-I);};
        HipLoad=Value(0);
        Trunk=Bank+Value(1)*Handed;
        Waist=Value(2)*Handed;
        Shoulder=Value(3)*Handed+Bank*.812;
        Gaze=Value(4)*Handed+Bank*.648;
        Lift=Value(5);
        PrevSpeed=Speed;
        LastFacing=Heading;
    }
    void Upper(FCompactPose& Pose) const
    {
        if(!bTurning && FMath::Abs(Bank)<.015)return;
        auto Rotate=[&](FName Name,double Yaw,double Lean)
        {
            const auto Bone=FRiverLimb::Lookup(Pose,Name);
            if(Bone.GetInt()<0)return;
            const auto Parent=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Bone)).GetRotation();
            const FQuat Q=FQuat(FVector::UpVector,FMath::DegreesToRadians(Yaw))*
                          FQuat(FVector::RightVector,FMath::DegreesToRadians(-Lean));
            Pose[Bone].SetRotation((Parent.Inverse()*Q*Parent*Pose[Bone].GetRotation()).GetNormalized());
        };
        Rotate(TEXT("pelvis"),Waist,0.);
        Rotate(TEXT("spine_01"),Shoulder*.31,Trunk*.49);
        Rotate(TEXT("spine_02"),Shoulder*.34,Trunk*.33);
        Rotate(TEXT("spine_03"),Shoulder*.35,Trunk*.18);
        Rotate(TEXT("neck_01"),Gaze*.61,-Trunk*.34);
        Rotate(TEXT("Head"),Gaze*.39,-Trunk*.46);
    }
    void Support(const FBoot (&Boots)[2],const FSupport (&Feet)[2])
    {
        if(!bTurning || Leg!=INDEX_NONE || !Feet[0].bLoaded || !Feet[1].bLoaded)return;
        double Cost=1.e6;
        for(int32 I=0;I<2;++I)
        {
            // During braking a foot ahead of the hip moves to the
            // outside of the turn. A loaded trailing toe moves inside.
            const auto& B=Boots[I];
            const double Sign=(I==0?1.:-1.)*Handed;
            const double Y=B.Leg.End.GetLocation().Y-PrevSpeed*.017;
            const double Cross=FMath::Max(0.,-Y*Sign-5.);
            const double Score=.26*FMath::Abs(Y)+Cross*.79+B.Bottom+Feet[I].LastHeight*.72-
                               (Feet[I].bAnchored?5.:0.);
            if(Score<Cost){Leg=I;Cost=Score;}
        }
    }
    void PivotStep(FBoot& Boot,FSupport& Pin,const FTransform& World,int32 I)
    {
        if(!bTurning || Leg==INDEX_NONE || !Pin.bLoaded || !Pin.bFlat)return;
        double Low=1.e6,Last=1.e6;
        int32 J=0;
        for(int K=0;K<Boot.Count;++K)
        {
            const double H=.5*(Boot.Sole[K].Z+Pin.Previous[K].Z);
            Last=FMath::Min(Last,Pin.Previous[K].Z-Pin.Depth);
            if(H<Low){Low=H;J=K;}
        }
        const FVector Delta=Pin.Previous[J]-Boot.Sole[J];
        const auto Held=Boot.Want+World.InverseTransformVectorNoScale(Delta-Boot.Move);
        const double Sign=I==0?1.:-1.;
        const double Load=FMath::SmoothStep(.0,Catch,Time);
        const double Release=FMath::SmoothStep(Catch+.076,Catch+.145,Time);
        const double Force=1.-FMath::SmoothStep(Catch+.104,Catch+.213,Time);
        const double Fold=FMath::SmoothStep(34.,48.,FVector::Dist2D(Held,Boot.Leg.Start.GetLocation()));
        const double Cross=1.-FMath::SmoothStep(-8.,2.,Held.X*Sign);
        const double Risk=FMath::Max(Fold,Cross);
        // The ordinary tracker sees the unmodified running capture. A
        // pivot needs its own shorter loading interval followed by an
        // explicit heel lift. Glide back to the gait only in the air.
        double Clear=Boot.Above;
        if(I==Leg)
        {
            Clear=FMath::Lerp(Clear,.151,Load*(1.-Release));
            // Never drive the sole back down in the middle of release.
            // Ignore a momentary crossing while the toe rolls under load.
            if(Time>Catch+.025 && (Peel>.02 || Risk>.21))Peel=FMath::Min(1.,Peel+Rate*17.);
            const double Open=FMath::Max(FMath::SmoothStep(0.,1.,Peel),Release);
            Clear=FMath::Max(Clear,Force*5.24*Open);
        }
        else
        {
            const double Free=FMath::SmoothStep(.0,Catch*.98,Time)*(1.-FMath::SmoothStep(Catch+.036,Catch+.142,Time));
            Clear=FMath::Max(Clear,Free*(4.08+Lift*.61));
        }
        Clear=FMath::Max(Clear,(Last-Rate*282.)*Force);
        const double Air=FMath::SmoothStep(1.636,4.12,(Last+Clear)*.5);
        FVector Seek=Boot.Move;
        if(I==Leg && Time<Catch && Last>1.58)
        {
            const auto Local=Boot.Want;
            const auto Offset=FVector(Sign*15.-Local.X,Sign*Handed*5.-Local.Y,0.);
            const double Weight=FMath::SmoothStep(1.58,6.,Last)*FMath::SmoothStep(0.,Catch*.72,Time);
            Seek+=World.TransformVectorNoScale(Offset.GetClampedToMaxSize(17.))*Weight;
        }
        const double D=FMath::Max(0.,6.2-Held.X*Sign);
        if(D>.0 && Clear>1.71 && Force>0.)
        {
            // Separate the knees before releasing the free foot past the
            // body. The offset applies to the swinging boot only.
            const double Room=(6.2-Boot.Want.X*Sign)*Force;
            Seek+=World.TransformVectorNoScale(FVector(Sign*FMath::Max(Room,.0),0.,0.));
        }
        // Only damp the correction on take-off. The running boot
        // itself can travel at more than twice the capsule speed.
        double ReleaseMix=Air;
        if(I==Leg && Time>Catch && Time<Catch+.202 && Last<7.)
        {
            const double Weight=FMath::SmoothStep(Catch+.124,Catch+.202,Time);
            const double PeelSpeed=Rate*FMath::Lerp(574.,1260.,Weight);
            const double Travel=(Seek-Delta).Size2D();
            const double Bound=FMath::Min(1.,PeelSpeed/FMath::Max(.01,Travel));
            ReleaseMix*=FMath::Lerp(Bound,1.,Weight);
        }
        FVector Goal=FMath::Lerp(Delta,Seek,ReleaseMix);
        Goal.Z=Pin.Depth+Clear-World.GetLocation().Z-Boot.Bottom;
        Boot.Want+=World.InverseTransformVectorNoScale(Goal-Boot.Move);
        Boot.Above=Pin.LastHeight=Clear;
        Boot.Reserve=FMath::Min(Boot.Reserve,FMath::Max(0.,Clear-3.14));
        Pin.bAnchored=Clear<1.58;
    }
};
