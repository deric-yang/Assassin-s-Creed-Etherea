// The source kneel raises the forward boot onto a step. A quay
// landing, the stone floor behind the altar and the *top* of a ridge
// support both feet at the same height. Keep the upper body, hand
// contacts and the clock of the source take. Replant below the spine.
struct FKneelContact
{
    bool bActive=false,bRidge=false;
    double Plane=0.,Enter=0.,Blend=0.,Elapsed=0.,LineY=0.;
    FTransform LocalToWorld;
    void Sample(const ARiverRunner& Player,const URiverMotion& Motion,const FTransform& World)
    {
        bRidge=Player.Mode==ERunnerMove::Retrieve;
        bActive=Player.bHeron &&
            ((Motion.State=="Gather" && (bRidge || Player.Mode==ERunnerMove::Courtyard)) ||
             (Motion.State=="Release" && Player.Mode==ERunnerMove::Offer));
        if(!bActive)return;

        // Sample the bearing surface on the game thread. The root moves
        // along the centre of the cap during the approach. Its crown is
        // 29.2 cm wide, with two much lower tile pitches on either side.
        Plane=0.;
        const FVector Here=World.GetLocation();
        const FCollisionQueryParams Query(SCENE_QUERY_STAT(KneelingBoard),false,&Player);
        FHitResult Hit;
        if(Player.GetWorld()->LineTraceSingleByChannel(Hit,Here+FVector(0.,0.,18.),
            Here-FVector(0.,0.,14.),ECC_Pawn,Query) && Hit.ImpactNormal.Z>.965)
            Plane=Hit.ImpactPoint.Z-Here.Z;
        Enter=FMath::SmoothStep(.0f,1.f,Motion.Blend);
        Blend=Motion.Blend;
        Elapsed=Player.MoveTime;
        if(bRidge)
        {
            LineY=Player.Destination.Y;
            LocalToWorld=World;
            Enter*=FMath::SmoothStep(.0,.442,Elapsed);
        }
    }

    void Apply(FCompactPose& Pose,const FShoe* Shoes) const
    {
        FRiverLimb Legs[2];
        if(!Legs[0].Read(Pose,Ankles[0]) || !Legs[1].Read(Pose,Ankles[1]))return;
        FTransform Pelvis=Legs[1].Root;
        const auto Spine=FRiverLimb::Lookup(Pose,"spine_01");
        const double Standing=Legs[1].Start.GetLocation().Z-Plane;
        if(Standing<66. && Spine.GetInt()>=0)
        {
            // Shift onto the bent knee, pivoting at the base of the
            // spine so that both arm chains stay in their original frame.
            const double Press=FMath::SmoothStep(bRidge?55.25:55.45,57.56,Standing)*
                (1.-FMath::SmoothStep(57.56,66.,Standing));
            const FQuat Dip(FVector::RightVector,FMath::DegreesToRadians((bRidge?-10.7:-11.8)*Press));
            const FTransform Back=Pose[Spine]*Pelvis;
            const FVector Joint=Back.GetLocation();
            Pelvis.SetLocation(Joint+Dip.RotateVector(Pelvis.GetLocation()-Joint));
            Pelvis.SetRotation((Dip*Pelvis.GetRotation()).GetNormalized());
            const auto Waist=Legs[1].Parent;
            const auto Base=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(Waist));
            Pose[Waist]=Pelvis.GetRelativeTransform(Base);
            Pose[Spine]=Back.GetRelativeTransform(Pelvis);
        }
        for(int I=0;I<2;++I)
        {
            auto& Leg=Legs[I];
            const auto Toe=FRiverLimb::Lookup(Pose,Toes[I]);
            if(Toe.GetInt()<0)continue;
            // The trailing foot rolls almost onto its instep. Some of
            // the boot leather follows the shin. The contact vertex can
            // migrate from the toe to the shaft as the knee comes down.
            const auto ToeBind=(Pose.GetRefPose(Toe)*Leg.RefTip).Inverse();
            auto Lowest=[&]()
            {
                const FTransform Shin=FRiverLimb::Absolute(Pose,Leg.Lower);
                const auto Foot=Pose[Leg.Tip]*Shin;
                const auto Heel=Leg.RefTip.Inverse()*Foot;
                const auto Tip=ToeBind*Pose[Toe]*Foot;
                const auto Calf=Leg.RefB.Inverse()*Shin;
                double Bottom=1.e5;
                for(const auto& V:Shoes[I].Hull)
                {
                    const FVector Bind(V.X,V.Y,V.Z);
                    const auto Point=FMath::Lerp(Heel.TransformPosition(Bind),Tip.TransformPosition(Bind),V.Toe);
                    Bottom=FMath::Min(Bottom,Point.Z);
                }
                for(const auto& V:Shoes[I].Shaft)
                {
                    const FVector Bind(V.X,V.Y,V.Z);
                    const auto Point=Heel.TransformPosition(Bind)*(1.-V.Shin-V.Toe)+
                        Tip.TransformPosition(Bind)*V.Toe+Calf.TransformPosition(Bind)*V.Shin;
                    Bottom=FMath::Min(Bottom,Point.Z);
                }
                return Bottom;
            };
            const auto Source=Leg.End.GetLocation();
            const double Deep=1.-FMath::SmoothStep(64.,90.,Leg.Start.GetLocation().Z);
            FVector Goal=Source;
            if(bRidge)
            {
                // Stagger the boots along the coping instead of straddling
                // the void. Keep the forward sole still as weight transfers.
                Goal.X=FMath::Lerp(Source.X,I?-3.3:6.4,Enter);
            }
            if(!I)
            {
                Goal.Y=FMath::Lerp(Source.Y,16.14,Enter);
                if(!bRidge)Goal.X=FMath::Lerp(Source.X,23.97,Enter);
            }
            else if(!bRidge)
            {
                // Let the kneecap settle below the weight-bearing hip. The
                // old step was wider than the flat landing stance.
                Goal.X=FMath::Lerp(Source.X,-7.9,Enter);
                Goal.Y-=3.*Deep*Enter;
            }
            const double Low=Lowest(),Floor=Plane+.19;
            const double Swing=I?FMath::Clamp(Low-Floor,.0,7.)*(1.-Deep):0.;
            double Load=Floor+FMath::Lerp(FMath::Max(0.,Low-Floor),Swing,Enter);
            if(bRidge)
            {
                // A boot stepping up from the tiles can still be 30 cm
                // below the crown. Preserve the start of that swing.
                const double Tile=FMath::SmoothStep(14.6,36.,FMath::Abs(LocalToWorld.TransformPosition(Source).Y-LineY));
                Load+=FMath::Min(0.,Low-Floor)*Tile*(1.-FMath::SmoothStep(.0,.93,Blend));
            }
            const double Step=bRidge?FMath::SmoothStep(I?.02:0.,I?.42:.26,Elapsed):Enter;
            Load+=(bRidge?(I?6.:3.):(I?3.4:3.1))*4.*Step*(1.-Step);
            const auto Pole=FMath::Lerp(Leg.Pole(),FVector(I?-.16:.37,1.,0.),Deep*(bRidge?.61:.34));
            const auto Angle=Leg.End.GetRotation();
            Leg.Root=Pelvis;
            Leg.Start=Pose[Leg.Upper]*Pelvis;
            double Error=Load-Low;
            for(int Iter=0;Iter<4;++Iter)
            {
                Goal.Z+=Error;
                Goal=Leg.Solve(Pose,Goal,Angle,Pole);
                Error=Load-Lowest();
                if(FMath::Abs(Error)<.03)break;
            }
        }
    }
};
