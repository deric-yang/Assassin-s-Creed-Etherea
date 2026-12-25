// Give way first after the patrolman's second order, then watch the
// crossing empty. The long form follows both watch posts and intervening
// traffic, including the turn at each end, with ordinary gameplay time.
auto* M=City->Mounted.Get();
if(!M || !M->Pose || !M->Clerk || !M->Horse || !P->Crowd->Traffic){Finish(false,TEXT("Missing rider"));return;}
const bool LongRide=Name.Contains(TEXT("Route"));
const bool Waylaid=Name.Contains(TEXT("Wheel"));
const bool Reverse=Name.Contains(TEXT("FromNorth"));
if(Frame==1)
{
    if(Reverse)Stand({4911.,592.,1.},90.f);
    else Stand({4928.,Waylaid?-62.:-592.,1.},-90.f);
    Trait(TEXT("distance"),M->Goal[1]);
    const auto* HorsePose=CastChecked<URiverMotion>(M->Horse->GetAnimInstance());
    Trait(TEXT("rider_keys"),M->Pose->Library.FindRef("InSaddle")->GetNumberOfSampledKeys());
    Trait(TEXT("call_keys"),M->Pose->Library.FindRef("CallRoad")->GetNumberOfSampledKeys());
    Trait(TEXT("halt_keys"),HorsePose->Library.FindRef("AtRest")->GetNumberOfSampledKeys());
}
const FVector H=M->Station;
const FVector A=M->Direction;
const FVector R(-A.Y,A.X,0.);
const double D=M->Travel;
const auto Eye=P->GetActorLocation();
auto Nearer=[&](const FVector& V)
{
    const auto Q=V-H;
    return FMath::Max(FMath::Abs(Q|A)-99.,FMath::Abs(Q|R)-38.);
};
if(M->Samples>5)
{
    const auto Chest=M->Horse->GetSocketTransform("Spine_4").InverseTransformPosition(M->Clerk->GetSocketLocation("pelvis"));
    const auto On=M->Horse->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(M->Horse->GetBoneIndex("Spine_4")).TransformPosition(Chest);
    Peak(TEXT("seat"),FVector::Dist(On,FVector(0,-11.,149.3)));
    for(int K=0;K<2;K++)
    {
        const auto Foot=M->GetComponentTransform().InverseTransformPosition(M->Clerk->GetSocketLocation(K?"foot_r":"foot_l"));
        Peak(TEXT("feet"),FVector::Dist(Foot,FVector(-.4,K?40.7:-40.7,79.2)));
    }
    if(M->Contested>.001 && FMath::IsNearlyZero(M->Speed))
    {
        if(!Traits.Contains(TEXT("stilled")))Trait(TEXT("stilled"),M->Contested);
        const auto* Settle=CastChecked<URiverMotion>(M->Horse->GetAnimInstance());
        if(Settle->State=="AtRest" && Settle->Blend>=1.f && !Traits.Contains(TEXT("planted")))
            Trait(TEXT("planted"),M->Contested);
    }
    if(M->Contested>1.07)
    {
        const auto* Breathe=Cast<URiverMotion>(M->Horse->GetAnimInstance());
        if(!Breathe || Breathe->State!="AtRest"){Finish(false,TEXT("A hoof suspended during the halt"));return;}
        const auto Cheek=M->Horse->GetSocketTransform("Head_6").GetLocation();
        if(!Traits.Contains(TEXT("sample_height")))Trait(TEXT("sample_height"),Cheek.Z);
        Peak(TEXT("breath"),FMath::Abs(Cheek.Z-Traits.FindRef(TEXT("sample_height"))));
        int32 K=0;
        for(FName Leg:{"fore_R_3","fore_L_3","hind_R_3","hind_L_3"})
        {
            const auto Tag=TEXT("support")+FString::FromInt(K++);
            if(M->Horse->GetBoneIndex(Leg)==INDEX_NONE){Finish(false,TEXT("Missing support foot"));return;}
            const auto Heel=M->Horse->GetSocketTransform(Leg).GetLocation();
            if(!Traits.Contains(Tag))Trait(*Tag,Heel.Z);
            Peak(TEXT("ankle_vertical"),FMath::Abs(Heel.Z-Traits.FindRef(Tag)));
        }
    }
    if(T<51. && Eye.Z<252.)Peak(TEXT("hull"),32.-Nearer(Eye));
    for(const auto& N:P->Crowd->Locals)
    {
        if(FMath::Abs(N.Ground.Z-H.Z)>172. || !N.Body || !N.Body->IsVisible())continue;
        const double Penetration=25.-Nearer(N.Body->GetComponentLocation());
        if(Penetration>.01 && Penetration>Traits.FindRef(TEXT("pedestrian"))+.25)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN route person %d at %.2f depth %.2f (%s) vs %s"),N.Serial,T,Penetration,
                *N.Ground.ToString(),*H.ToString());
            Peak(TEXT("pedestrian"),Penetration);
        }
    }
    for(const auto& C:P->Crowd->Traffic->Carts)
    {
        if(!C.Bed || FVector::DistSquaredXY(C.Seat,H)>FMath::Square(890.))continue;
        for(const auto* Box:{C.Cab,C.Tongue,C.Animal})
        {
            if(!Box)continue;
            for(double L:{-82.,-40.,0.,40.,82.})
            {
                auto Point=Box->GetComponentTransform().InverseTransformPosition(H+A*L);
                const auto Half=Box->GetUnscaledBoxExtent();
                const double Depth=37.-FMath::Max(FMath::Abs(Point.X)-Half.X,FMath::Abs(Point.Y)-Half.Y);
                Peak(TEXT("coach"),Depth);
            }
        }
    }
    for(const auto& Man:City->Sentinels)if(Man.Here.Z<200.)Peak(TEXT("guard"),27.-Nearer(Man.Here));
    if(Frame%120==3)UE_LOG(LogTemp,Display,TEXT("BIAN ride %.2f d%.1f v%.1f at %s calls%d hold%.2f wait%.2f"),
        T,D,M->Speed,*H.ToString(),M->Commands,M->Contested,M->RoadWait);
}
if(M->Commands && !Traits.Contains(TEXT("warn")))
{
    Trait(TEXT("warn"),T);
    Trait(TEXT("first"),M->LastCue);
}
if(M->Commands==2 && !Traits.Contains(TEXT("answer")))
{
    Trait(TEXT("answer"),T);
    Trait(TEXT("second"),M->LastCue);
    Trait(TEXT("stop"),D);
    Trait(TEXT("gap"),(Eye-H)|A);
    if(Waylaid)
    {
        // Bring a real silk wagon up to the occupied crossing. After this
        // starting mark both drivers must brake and resume on their own.
        auto& C=P->Crowd->Traffic->Carts[0];
        double Pick=1.e9;
        for(const FUSpur& Spur:C.Road)
        {
            const double Off=FVector2D::Distance(Spur.Axle,FVector2D(6110.,161.));
            if(Off<Pick){Pick=Off;C.Arc=Spur.Distance;}
        }
        C.Delivery=C.Total;
        C.Pace=C.Cruise=C.Speed;
        C.Hang=C.Pause=0.;
        C.bBlocked=false;
    }

}
const float Call=Traits.FindRef(TEXT("warn")),Again=Traits.FindRef(TEXT("answer"));
const bool Freed=Traits.Contains(TEXT("left"));
const auto& Silk=P->Crowd->Traffic->Carts[0];
if(Waylaid && Again>0.f && M->HasPassage(Silk) && Silk.Pace<.15)
{
    Trait(TEXT("wagon_hold"),Dt);
    Traits.FindOrAdd(TEXT("parked"))=Silk.Travel;
}
if(Waylaid && Freed && Traits.Contains(TEXT("parked")))Peak(TEXT("wagon_release"),Silk.Travel-Traits.FindRef(TEXT("parked")));
if(M->RoadWait>.15 && Frame%240==3)
{
    const auto Mark=Silk.Get(Silk.Arc);
    UE_LOG(LogTemp,Display,TEXT("BIAN yield %.1f car %.1f %.1f pace%.1f near%.1f blocked %d pause%.1f"),
        T,Mark.Axle.X,Mark.Axle.Y,Silk.Pace,Silk.AcrossGate(H.X,0.),int(Silk.bBlocked),Silk.Hang);
}

if(Again>0.f && !Freed && T>Again+(Waylaid?12.34f:3.87f))
{
    Trait(TEXT("drift"),D-Traits.FindRef(TEXT("stop")));
    Stand({4612.,Reverse?387.:-387.,1.},0.f);
    Trait(TEXT("left"),T);
}
if(T<Call+.25f || !Call)
{
    Scope(H+A*371.-R*215.+FVector(0.,0.,127.),H+FVector(0.,0.,137.),51.f);
    Plate(1.54f,TEXT("Horse"));
    Plate(6.98f,TEXT("Ride"));
}
else if(!Again || T<Again+.3f)
{
    const float To=T-Call;
    if(To<2.45f)
        Scope(H+A*274.+R*137.+FVector(0.,0.,204.),H+FVector(0.,0.,178.),43.f);
    else Scope(H+A*126.-R*325.+FVector(0.,0.,132.),H+A*54.+FVector(0.,0.,114.),53.f);
    Plate(Call+.58f,TEXT("Order"));
    Plate(Call+1.21f,TEXT("Beckon"));
    Plate(Call+3.17f,TEXT("Slow"));
}
else if(!Freed)
{
    if(T<Again+1.82f)
        Scope(Eye+FVector(44.,96.,61.),H+FVector(0.,0.,186.),54.f);
    else Scope(H-A*126.-R*294.+FVector(0.,0.,166.),H+A*41.+FVector(0.,0.,142.),58.f);
    Plate(Again+.84f,TEXT("Rebuke"));
    Plate(Again+1.56f,TEXT("OrderClose"));
    Plate(Again+2.91f,TEXT("Yield"));
}
else
{
    const float Gone=Traits.FindRef(TEXT("left"));
    Scope(H+A*244.-R*(Reverse?113.:231.)+FVector(0.,0.,111.),H+FVector(0.,0.,124.),50.f);
    Plate(Gone+1.71f,TEXT("Restart"));
    Plate(Gone+5.48f,TEXT("Cross"));
    Plate(Gone+10.2f,TEXT("GateRoad"));
    if(T>Gone+3.4f && T<Gone+4.9f)Peak(TEXT("restart"),D-Traits.FindRef(TEXT("stop")));
}
const bool End=LongRide?M->Arrivals>=2:(Freed && (Reverse?-H.Y:H.Y)>1240.);
if(End || T>(LongRide?253.:Reverse?122.:Waylaid?88.:66.))
{
    Trait(TEXT("stops"),M->Checks);
    Trait(TEXT("travel"),D);
    Trait(TEXT("calls"),M->Commands);
    Trait(TEXT("bits"),M->Samples);
    Trait(TEXT("noise"),M->Hooves);
    Trait(TEXT("wait"),M->RoadWait);
    Trait(TEXT("posts"),M->Arrivals);
    const bool Both=Again>Call+3.91f && Freed && int32(Traits.FindRef(TEXT("first")))%2==0 &&
            int32(Traits.FindRef(TEXT("second")))%2==1;
    const bool Clean=Traits.FindRef(TEXT("seat"))<2.8 && Traits.FindRef(TEXT("feet"))<11. &&
        Traits.FindRef(TEXT("hull"))<.6 && Traits.FindRef(TEXT("coach"))<1. &&
        Traits.FindRef(TEXT("guard"))<1. && Traits.FindRef(TEXT("pedestrian"))<2.;
    Trait(TEXT("rein_gap"),M->ReinGap);
    Trait(TEXT("stirrup_gap"),M->StirrupGap);
    const bool Full=Traits.FindRef(TEXT("rider_keys"))>=151 && Traits.FindRef(TEXT("call_keys"))>=151 &&
        Traits.FindRef(TEXT("halt_keys"))>=337;
    const bool Sound=Full && M->ReinGap<.1 && M->StirrupGap<.1 && Traits.FindRef(TEXT("breath"))>1.2 &&
        Traits.FindRef(TEXT("ankle_vertical"))<.48 && Traits.Contains(TEXT("planted")) &&
        Traits.FindRef(TEXT("planted"))-Traits.FindRef(TEXT("stilled"))<.21;
    const bool Safe=!Waylaid || (Traits.FindRef(TEXT("wagon_hold"))>.34 && Traits.FindRef(TEXT("wagon_release"))>123.);
    Finish(End && Both && Clean && Safe && Sound && M->Hooves>=160 && Traits.FindRef(TEXT("drift"))<.3 &&
        Traits.FindRef(TEXT("restart"))>125. && FMath::IsWithinInclusive(Traits.FindRef(TEXT("gap")),143.,230.),
        TEXT("Mounted watch, gate crossing and right of way"));
}
