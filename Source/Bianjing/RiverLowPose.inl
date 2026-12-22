// Lower the hips over the planted feet. Split the forward fold across
// the whole back, then bring the eyes level and keep the forearms outside
// the knees. The wrists retain their local pose relative to each forearm.
inline void Tuck(FCompactPose& Pose,double Weight)
{
    if(Weight<=.0001)return;
    const auto Bend=[&](FName Joint,double Radians)
    {
        const auto I=FRiverLimb::Lookup(Pose,Joint);
        if(I.GetInt()<0)return;
        const auto Before=FRiverLimb::Absolute(Pose,Pose.GetParentBoneIndex(I)).GetRotation();
        const auto Offset=FQuat(Before.UnrotateVector(FVector::ForwardVector),Weight*Radians);
        Pose[I].SetRotation((Offset*Pose[I].GetRotation()).GetNormalized());
    };
    Bend("spine_01",-.29);
    Bend("spine_02",-.24);
    Bend("spine_03",-.20);
    Bend("neck_01",.17);
    Bend("Head",.391);
    for(int Side=0;Side<2;Side++)
    {
        FRiverLimb Arm;
        if(!Arm.Read(Pose,Side?"hand_r":"hand_l"))continue;
        const auto Wrist=Pose[Arm.Tip];
        const double Sign=Side?-1.:1.;
        const auto Hand=Arm.Start.GetLocation()+FVector(12.*Sign,Side?-1.:8.,Side?-48.:-42.);
        const auto Hinge=FMath::Lerp(Arm.Pole(true),FVector(.57*Sign,-1.,.05),Weight);
        Arm.Solve(Pose,FMath::Lerp(Arm.End.GetLocation(),Hand,Weight),Arm.End.GetRotation(),Hinge,FVector::ZeroVector,true);
        Pose[Arm.Tip]=Wrist;
    }
}
