// Included by ARiverProbe::EavesShow. Inspect the real skins, time
// controllers, swept centres and foot support on the main approach.
{
    static const FName Styles[]={"Tipsy","Grace","Spring","Dash"};
    if(Frame==1)Stand({3033.,-342.,1.},0.);
    const float T=Seconds;
    int32 Seen=0;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(LaneThrough),false,P);
    Query.AddIgnoredActor(&Hall);
    for(int32 K=0;K<UE_ARRAY_COUNT(Styles);++K)
    {
        const auto* N=Hall.People.FindByPredicate([&](const FVisitor& V){return V.Gait==Styles[K];});
        if(!N || N->Missing){Finish(false,TEXT("Missing featured gait"));return;}
        if(!N->Body || !N->Motion)continue;
        ++Seen;
        const auto& M=*N->Motion;
        const FString Key=N->Gait.ToString();
        if(!M.Ready(N->Gait) || !M.Ready("Walk") || M.Library.FindRef("Walk")!=M.Library.FindRef(N->Gait) ||
           !N->Expression.bFace || (M.bSmall!=(K>=2)))
        {Finish(false,TEXT("Wrong walk, face or rig"));return;}
        const FVector Here=N->Body->GetComponentLocation();
        if(M.State=="Walk" && M.Blend>.93f)
        {
            Trait(*Key);
            if(T>.81f)
            {
                FHitResult Ground;
                if(!GetWorld()->LineTraceSingleByChannel(Ground,Here+FVector(0.,0.,45.),Here-FVector(0.,0.,65.),ECC_Pawn,Query) ||
                   FMath::Abs(Ground.ImpactPoint.Z-Here.Z)>7.)
                    Trait(TEXT("off_lane"));
                Peak(TEXT("lane_drift"),FMath::Abs(Here.Y-N->At.Y));
                if(K==0)Peak(TEXT("avoid_cm"),FMath::Abs(N->Sidestep));
            }
        }
        if(T>=K*2.67f && T<(K+1)*2.67f)
        {
            const bool Front=T-K*2.67f<1.31f;
            const double H=K<2?94.:62.;
            const double Side=Here.Y<0.?1.:-1.;
            const double Facing=N->Body->GetRightVector().X<0.?-1.:1.;
            const auto Focus=Here+FVector(0.,0.,H);
            Scope(Here+FVector((Front?2.88:.374)*H*Facing,(Front?1.467:3.621)*H*Side,H*1.157),Focus,66.f);
            for(int32 J=0;J<4;++J)Plate(.81f+K*2.67f+.536f*J,Key+FString::FromInt(J));
        }
    }
    if(T>10.73f)
    {
        for(FName Id:Styles)if(Traits.FindRef(Id.ToString())<5){Finish(false,TEXT("Short take"));return;}
        Finish(Seen==4 && !Traits.FindRef(TEXT("off_lane")) && Traits.FindRef(TEXT("avoid_cm"))>15.,
            TEXT("Main street gait, clothes, avoidance and solid ground"));
    }
    return;
}
