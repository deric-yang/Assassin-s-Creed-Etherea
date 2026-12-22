#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverTraffic.h"
#include "RiverBridle.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/OverlapResult.h"
#include "ProceduralMeshComponent.h"

void ARiverProbe::CoachShow(float Dt)
{
    auto* Traffic=P->Crowd?P->Crowd->Traffic.Get():nullptr;
    if(!Traffic || Traffic->Carts.Num()!=3){Finish(false,TEXT("Incomplete convoy"));return;}
    auto& West=Traffic->Carts[2];
    auto& East=Traffic->Carts[0];
    auto& Pack=Traffic->Carts[1];
    const double T=Seconds;
    const bool Circuit=Name.Contains(TEXT("Circuit"));
    auto Once=[&](double At){return T>=At && T-Dt<At;};
    for(auto& C:Traffic->Carts)
    {
        if(!C.Tack || !C.Bed || !C.Left || !C.Right || !C.Beast || !C.Animal || !C.Cab ||
          (C.Offset>250.f && (!C.Motion || !C.Driver || !C.Motion->Ready("Stalls"))))
        {Finish(false,TEXT("Missing harness, driver or wheels"));return;}
        if(C.Beast->GetBoneIndex("Head_6")==INDEX_NONE){Finish(false,TEXT("Missing poll bone"));return;}
        if(Frame==1)
        {
            const auto End=C.Get(C.Total-.00001),Start=C.Get(0.);
            Peak(TEXT("seam"),FVector2D::Distance(Start.Axle,End.Axle)+
                FMath::Abs(FMath::UnwindRadians(End.Yaw-Start.Yaw))*C.Offset);
        }
        if(Circuit && T>.74)
        {
            const UBoxComponent* Volumes[]={C.Cab,C.Tongue,C.Animal};
            for(const auto& N:P->Crowd->Locals)
            {
                if(!N.bLoaded || !N.Body || N.Boat>=0 || FVector::DistSquared2D(C.Seat,N.Ground)>FMath::Square(640.))continue;
                const FVector Foot=N.Ground+FVector(N.Sidestep,0.);
                for(const auto* Box:Volumes)
                {
                    const FVector L=Box->GetComponentTransform().InverseTransformPosition(Foot);
                    const auto E=Box->GetUnscaledBoxExtent();
                    const double H=FMath::Max(FMath::Abs(L.X)-E.X,FMath::Abs(L.Y)-E.Y);
                    if(H>14. || L.Z>E.Z || L.Z<-E.Z-127.)continue;
                    Trait(TEXT("convergence"),Dt);
                    if(N.Body->IsVisible())Trait(TEXT("visible_encroachment"),Dt);
                    Peak(TEXT("depth"),14.-H);
                    const FString Key=FString::Printf(TEXT("overlap_B%d"),N.Serial);
                    Peak(*Key,14.-H);
                    break;
                }
            }
            if(Frame%9==0)
            {
                for(const auto* Box:Volumes)
                {
                    FCollisionQueryParams Queries(SCENE_QUERY_STAT(CarriageCheck),false,Traffic);
                    Queries.AddIgnoredActor(P);
                    TArray<FOverlapResult> Blocks;
                    if(GetWorld()->OverlapMultiByChannel(Blocks,Box->GetComponentLocation(),Box->GetComponentQuat(),ECC_Pawn,
                        FCollisionShape::MakeBox(Box->GetUnscaledBoxExtent()-FVector(0.,0.,2.)),Queries))
                    {
                        Trait(TEXT("blocked_by_static"));
                        for(const auto& B:Blocks)if(B.bBlockingHit && B.GetActor())
                        {
                            const FString Hit=TEXT("block_")+B.GetActor()->GetActorNameOrLabel();
                            if(!Traits.Contains(Hit))UE_LOG(LogTemp,Display,TEXT("BIAN cart obstruction %s at %s axle %s"),*Hit,*Box->GetComponentLocation().ToString(),*C.Seat.ToString());
                            Trait(*Hit);
                        }
                    }
                }
            }
        }
        Peak(TEXT("bend"),FMath::Abs(C.Deflection));
        if(C.Hang>0. && C.Pace>.001)Trait(TEXT("sliding_berth"));
        Peak(TEXT("outside"),FMath::Abs(C.Front.Y-C.Start.Y));
        Peak(TEXT("pace"),C.Pace);
        Peak(TEXT("reach"),FMath::Abs(FVector::Distance(C.Front,C.Seat)-C.Offset));
        if(C.Driver && T>.561)
        {
            for(int I=0;I<2;++I)
            {
                const auto& Grip=C.Motion->Hands[I];
                const FName Bone=I?"hand_r":"hand_l";
                const auto Rest=C.Driver->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(C.Driver->GetBoneIndex(Bone));
                const auto Socket=C.Driver->GetSocketTransform(Bone,RTS_Component);
                const FVector Pad=I?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
                const FVector At=Socket.TransformPosition(Rest.GetRotation().UnrotateVector(Pad));
                Peak(TEXT("target_limit"),FVector::Distance(At,Grip.Target+Grip.Attitude.RotateVector(Pad)));
                const auto* Tack=CastChecked<URiverBridle>(C.Tack);
                Peak(TEXT("rein_error"),FVector::Distance(C.Driver->GetRelativeTransform().TransformPosition(At),Tack->Ends[I]));
            }
        }
    }
    if(Frame==1)Stand(West.Front+FVector(459.,0.,0.),180.f);
    if(T>1. && T<5.1)
    {
        const double Gap=FVector::Dist2D(P->GetActorLocation(),West.Front);
        Peak(TEXT("nose"),500.-Gap);
        if(West.Pace<.001)
        {
            Trait(TEXT("waited"),Dt);
            Peak(TEXT("yield_distance"),Gap-104.);
        }
    }
    if(Once(5.14))Stand({-4310.,317.,.6},-90.f);
    if(T<12.26)
    {
        FVector At=West.Seat;
        if(T<1.47)Scope(At+FVector(734.,384.,173.),At+FVector(159.,0.,108.),53.f);
        else if(T<2.37)Scope(At+FVector(295.,133.,189.),At+FVector(129.,0.,159.),45.f);
        else if(T<5.14)Scope(At+FVector(533.,415.,192.),At+FVector(318.,0.,99.),62.f);
        else if(T<8.22)Scope(At+FVector(227.,-396.,116.),At+FVector(130.,0.,114.),74.f);
        else Scope(At+FVector(619.,251.,211.),At+FVector(137.,0.,97.),52.f);
    }
    else if(T<21.)
    {
        if(Once(12.26))Stand({-3159.,351.,.8},-143.f);
        const FVector At=West.Seat;
        Scope({-3261.,-201.,359.},At+(West.Front-At)*.45+FVector(0,0,94.),67.f);
    }
    else if(T<24.)
    {
        if(Once(21.))Stand(Pack.Seat+FVector(0,547.,0.),-90);
        const FVector Mid=(Pack.Seat+Pack.Front)*.5;
        Scope(Mid+FVector(87.,353.,143.),Mid+FVector(0,0,86.),68.f);
    }
    else
    {
        if(Once(24.))Stand(East.Seat+FVector(0.,579.,0.),-90);
        const FVector Mid=(East.Seat+East.Front)*.5;
        Scope(Mid+FVector(494.,448.,136.),Mid+FVector(0,0,108.),60.f);
    }
    if(Name.Contains(TEXT("Tack")) && T>2.25 && T<12.5)
    {
        auto& Rig=T<7.?West:Pack;
        const auto TF=Rig.Beast->GetComponentTransform();
        const FVector Spot=T<7.?FVector(0.,81.,142.):FVector(0.,74.,96.);
        Scope(TF.TransformPosition(Spot+FVector(-131.,59.,8.)),TF.TransformPosition(Spot),44.f);
    }
    constexpr float Views[]={.6f,1.77f,2.288f,2.77f,3.78f,4.88f,5.99f,6.88f,7.86f,9.44f,11.4f,12.67f,
        13.57f,14.67f,15.67f,16.67f,17.67f,18.67f,19.67f,20.67f,21.57f,22.8f,24.65f,26.78f};
    for(int J=0;J<UE_ARRAY_COUNT(Views);J++)Plate(Views[J],FString::Printf(TEXT("Coach%02d"),J));
    if(Circuit && Once(27.73))Stand({-3108.,0.,.5},0.f);
    if(T>(Circuit?387.:27.68))
    {
        int32 Laps=100;
        for(const auto& C:Traffic->Carts)
        {
            Trait(TEXT("berths"),C.Calls);
            Trait(TEXT("unloading_seconds"),C.Waited);
            Trait(TEXT("laps"),C.Laps);
            Trait(TEXT("turns"),C.Turnouts);
            Trait(TEXT("hoofs"),C.Hoves);
            Laps=FMath::Min(Laps,C.Laps);
        }
        Trait(TEXT("stops"),West.Stops);
        Trait(TEXT("restarts"),West.Restarts);
        Finish(West.Stops>0 && West.Restarts>0 && Traits.FindRef(TEXT("waited"))>.53 &&
            Traits.FindRef(TEXT("nose"))<354. && Traits.FindRef(TEXT("bend"))>.79 &&
            Traits.FindRef(TEXT("seam"))<.1 && Traits.FindRef(TEXT("reach"))<.01 &&
            Traits.FindRef(TEXT("rein_error"))<.4 && Traits.FindRef(TEXT("blocked_by_static"))==0. && Traits.FindRef(TEXT("depth"))<.02 && (!Circuit || (Laps>0 && West.Calls>=2 && East.Calls>=2 && Pack.Calls>=2 && !Traits.FindRef(TEXT("sliding_berth")))),
            TEXT("Deliveries through two gates and the dyers lane, hands, stops and clearance"));
    }
}
