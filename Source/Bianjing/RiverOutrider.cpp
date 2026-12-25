#include "RiverOutrider.h"
#include "RiverWard.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverJoinery.h"
#include "RiverTraffic.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Algo/BinarySearch.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"

using namespace River;

URiverOutrider::URiverOutrider(const FObjectInitializer& Init):Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    PrimaryComponentTick.TickGroup=TG_PostPhysics;
    SetCastShadow(true);
}

bool URiverOutrider::Muster(ARiverWard& Watch)
{
    auto* Mount=Asset<USkeletalMesh>(TEXT("People/Chestnut/SK_Chestnut"));
    auto* Rider=Asset<USkeletalMesh>(TEXT("People/GateClerk/Watch/SK_Watch"));
    if(!Mount || !Rider)return false;
    const auto& Equine=Mount->GetRefSkeleton();
    const auto& Human=Rider->GetRefSkeleton();
    const int32 Back=Equine.FindBoneIndex("Spine_4"),Head=Equine.FindBoneIndex("Head_6");
    if(Back<0 || Head<0 || Human.FindBoneIndex("hand_l")<0 || Human.FindBoneIndex("foot_l")<0 ||
        Human.FindBoneIndex("foot_r")<0 || Human.FindBoneIndex("Head")<0)return false;
    BuildLane();
    FString Probe;
    const bool Fixed=FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe);
    if(!Fixed)
    {
        Change.GenerateNewSeed();
        Pace=Change.FRandRange(182.f,205.f);
        AtPost=Change.FRandRange(1.4f,18.f);
    }
    if(Fixed?Probe.Contains(TEXT("FromNorth")):Change.RandRange(0,1)!=0)
    {
        Leg=1;
        DistanceOnRoad=Goal[0];
    }
    RestHead=Equine.GetBoneAbsoluteTransform(Head).Inverse();
    Horse=Movable<USkeletalMeshComponent>(&Watch,Watch.GetRootComponent());
    Horse->AddTickPrerequisiteActor(&Watch);
    Horse->SetSkeletalMeshAsset(Mount);
    Horse->SetLightingChannels(true,false,true);
    Horse->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Horse->bEnableUpdateRateOptimizations=false;
    Horse->SetAnimInstanceClass(URiverMotion::StaticClass());
    auto* Gait=Cast<URiverMotion>(Horse->GetAnimInstance());
    if(!Gait)return false;
    Gait->LoadLibrary(TEXT("Chestnut"),{"Walk","AtRest"});
    if(!Gait->Ready("Walk") || !Gait->Ready("AtRest"))return false;
    Gait->Pose("AtRest",0.f);
    Place();

    Clerk=Movable<USkeletalMeshComponent>(&Watch,Horse,"Spine_4");
    Clerk->SetSkeletalMeshAsset(Rider);
    Clerk->AddTickPrerequisiteComponent(Horse);
    Clerk->SetLightingChannels(true,false,true);
    // Tools/ward_saddle.py is seated at 92.3 above the rider origin.
    const FTransform Seat(FVector(0.,-11.,57.));
    Clerk->SetRelativeTransform(Seat*Equine.GetBoneAbsoluteTransform(Back).Inverse());
    Clerk->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    Clerk->bEnableUpdateRateOptimizations=false;
    Clerk->SetAnimInstanceClass(URiverMotion::StaticClass());
    Pose=Cast<URiverMotion>(Clerk->GetAnimInstance());
    if(!Pose)return false;
    Pose->LoadLibrary(TEXT("GateClerk"),{"InSaddle","CallRoad"});
    if(!Pose->Ready("InSaddle") || !Pose->Ready("CallRoad"))return false;
    Pose->Pose("InSaddle",0.f);
    Clerk->SetMorphTarget("ShaftL",1.f);
    Clerk->SetMorphTarget("Mandible",.44f);
    Clerk->SetMorphTarget("Malar",-.33f);
    Palm=Human.GetBoneAbsoluteTransform(Human.FindBoneIndex("hand_l")).InverseTransformVector({7.24,-.53,-1.5});
    for(int I=0;I<2;++I)
    {
        const auto Foot=Human.GetBoneAbsoluteTransform(Human.FindBoneIndex(I?"foot_r":"foot_l"));
        Toe[I]=Foot.InverseTransformVector({0.,9.57,-7.65});
    }
    AddTickPrerequisiteComponent(Clerk);
    Body=Movable<UBoxComponent>(&Watch,Horse);
    Body->SetBoxExtent({41.,91.,113.});
    Body->SetRelativeLocation({0.,0.,115.});
    Body->SetCollisionObjectType(ECC_WorldDynamic);
    Body->SetCollisionResponseToAllChannels(ECR_Ignore);
    Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Body->CanCharacterStepUpOn=ECB_No;
    Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    return true;
}

void URiverOutrider::BuildLane()
{
    // Two watch posts and a single clear crossing. Move along the length of
    // the lane, passing the side stairs, and rein in at the end of each beat.
    auto Append=[&](double X,double Y)
    {
        const FVector V(X,Y,1.);
        const double D=Track.Num()?FVector::Distance(V,Track.Last())+Length.Last():0.;
        Length.Add(D);
        Track.Add(V);
    };
    auto Span=[&](double X,double Y)
    {
        const FVector A=Track.Last();
        const int N=FMath::CeilToInt(FMath::Abs(A.Y-Y)/19.);
        for(int I=1;I<=N;I++)
        {
            const double U=double(I)/N;
            Append(FMath::Lerp(A.X,X,U*U*(3.-2.*U)),FMath::Lerp(A.Y,Y,U));
        }
    };
    auto Turn=[&](double X,double R)
    {
        const double Y=Track.Last().Y;
        for(int I=1;I<=48;I++)
        {
            const double T=UE_DOUBLE_PI*I/48.;
            Append(X-R*FMath::Cos(T),Y+R*FMath::Sin(T));
        }
    };
    Append(5009.,-2960.);
    Span(4864.,-2110.);
    Span(4893.,-1320.);
    Span(4928.,-706.);
    Span(4928.,606.);
    Span(4827.,1360.);
    Span(4827.,3410.);
    Span(4775.,4150.);
    Span(4775.,6150.);
    Turn(4905.,130.);
    Goal[0]=Length.Last();
    Span(4779.,4640.);
    Span(4779.,4150.);
    Span(4827.,3410.);
    Span(4827.,1360.);
    Span(4911.,616.);
    Span(4911.,-712.);
    Span(4893.,-1320.);
    Span(4864.,-2110.);
    Span(4753.,-2960.);
    Turn(4881.,-128.);
    Goal[1]=Length.Last();
    Pace=197.;
    AtPost=1.83;
}

FVector URiverOutrider::Point(double Arc)const
{
    const int K=FMath::Clamp(Algo::LowerBound(Length,Arc),1,Length.Num()-1);
    const double U=FMath::Clamp((Arc-Length[K-1])/(Length[K]-Length[K-1]),0.,1.);
    return FMath::Lerp(Track[K-1],Track[K],U);
}

void URiverOutrider::Place()
{
    Station=Point(DistanceOnRoad);
    Direction=(Point(DistanceOnRoad+26.)-Point(DistanceOnRoad-26.)).GetSafeNormal();
    auto Facing=Direction.Rotation();
    SetWorldLocationAndRotation(Station,Facing);
    Facing.Yaw-=90.;
    Horse->SetWorldLocationAndRotation(Station,Facing);
}

// At either side of the gate road the mounted patrol has to yield to a
// loaded cart. Once in the crossing, an interruption (including the player)
// must not leave the rear half of the horse in the path of a moving wheel.
bool URiverOutrider::Carriages(const ARiverTraffic& Traffic)const
{
    for(const FMarketCart& Cart:Traffic.Carts)
    {
        if(!Cart.Bed || !Cart.Total || FVector::DistSquaredXY(Cart.Seat,Station)>FMath::Square(1690.))continue;
        // A stopped driver may be waiting for a passer-by outside this
        // crossing. Don't yield to a future position he cannot reach.
        const double Look=(Cart.bBlocked || Cart.Hang>0.)?Cart.Pace*Cart.Pace/350.:749.;
        for(double Lead=0.;Lead<=Look;Lead+=42.)
            if(Cart.AcrossGate(Station.X,Lead)<84.)return true;
    }
    return false;
}

bool URiverOutrider::HasPassage(const FMarketCart& Cart)const
{
    if(!bCrossing || FVector::DistSquaredXY(Cart.Seat,Station)>FMath::Square(910.))return false;
    const double Now=Cart.AcrossGate(Station.X,0.);
    for(double Lead:{16.,45.,91.,125.})
    {
        const double Next=Cart.AcrossGate(Station.X,Lead);
        if(Next<93. && Next<Now-.04)return true;
    }
    return false;
}

FVector2D URiverOutrider::Avoidance(FVector2D Next,FVector2D Before,double Z)const
{
    const FVector2D O(Station),F(Direction),R(-F.Y,F.X),V=Next-O;
    if(Z>211. || Z<-125. || V.SizeSquared()>FMath::Square(572.))return FVector2D::ZeroVector;
    const double Along=V|F,Side=V|R;
    const double Gain=FMath::SmoothStep(-236.,-136.,Along)*(1.-FMath::SmoothStep(178.,287.+Speed,Along));
    const double Prior=(Before-O)|R;
    const bool Keep=FMath::Abs(Prior)>12. && FVector2D::DistSquared(O,Before)<FMath::Square(456.);
    const double Sign=(Keep?Prior:Side)<0.?-1.:1.;
    return R*(Sign*FMath::Max(0.,103.-Sign*Side)*Gain);
}

void URiverOutrider::Signal(ARiverWard& Watch,int32 Type)
{
    // The second rebuke is only heard by somebody who actually stays put.
    int32& Last=Calls[Type];
    Last=Last?3-Last:Change.RandRange(1,2);
    LastCue=12+Type+2*(Last-1);
    Watch.Voice(LastCue,Clerk->GetSocketLocation("Head"),TEXT("巡街骑卒"));
    Reading=Watch.Player->Crowd->SpeechTime;
    Greeting=2.47;
    NextCall=Type?13.8:4.39;
    Watch.NextCall=FMath::Max(Watch.NextCall,Reading);
    if(Type)bCalmed=true;
    else bMet=true;
    ++Commands;
}

void URiverOutrider::Advance(ARiverWard& Watch,ARiverRunner& P,float Dt)
{
    Since+=Dt;
    Reading-=Dt;
    Greeting-=Dt;
    NextCall-=Dt;
    AtPost-=Dt;
    auto* Town=P.Crowd.Get();
    const FVector Here=P.GetActorLocation();
    const FVector2D V(Here-Station),F(Direction);
    const double Ahead=V|F,Across=FMath::Abs(V.X*F.Y-V.Y*F.X);
    const bool AtRoad=Here.Z<302. && Here.Z>-55.;
    const double Near=AtRoad?V.Size():1.e6;
    const double Remain=Goal[Leg]-DistanceOnRoad;
    // Look through both mouths of the gate. One rider reserves the
    // crossing from first hoof to tail and does not stop to turn on it.
    const double Entry=-Station.Y*(Leg?-1.:1.);
    if(bCrossing && Entry<-491.)bCrossing=false;
    bool Congestion=false;
    if(!bCrossing && Entry<673. && Entry>0. && Town && Town->Traffic)
    {
        Congestion=Carriages(*Town->Traffic);
        if(!Congestion)bCrossing=true;
    }
    const double Pull=Speed*Speed/(2.*231.);
    const bool InFront=AtRoad && Ahead>0. && Across<102.;
    // In tight bends also protect the rider's inside shoulder.
    const bool Bend=Remain<537.;
    const bool WalkUp=InFront && Ahead<181.+Pull;
    const bool Stop=WalkUp || (Bend && Ahead>-24. && Near<161.+Pull);
    if(Congestion)RoadWait+=Dt;
    if(Stop)
    {
        Contested+=Dt;
        Held=.431;
        if(!bStopped)
        {
            ++Checks;
            if(P.Sound)P.Sound->Theatre("Rein",Station+Direction*70.+FVector(0,0,135),.58f);
        }
    }
    else
    {
        Held=FMath::Max(0.,Held-Dt);
        Contested=0.;
    }
    bStopped=Stop;
    if(Near>1380. || Ahead<-265.)
    {
        bMet=bCalmed=false;
    }
    if(Near<849. && Ahead>23. && Across<292. && NextCall<=0. && AtPost<=0. &&
        P.Mode==ERunnerMove::Free && !P.bFraming && !Watch.InAlarm() && Watch.WhoCalls==INDEX_NONE &&
        Town && Town->SpeechTime<=0. && Town->Listening<=.01f && !Town->Breeze.Active() &&
        (!P.Eaves || (!P.Eaves->Recital.Active() && !P.Eaves->Journal.bMenu)) &&
        Watch.Clear(Station+FVector(0,0,199),Here+FVector(0,0,42)))
    {
        if(!bMet)Signal(Watch,0);
        else if(!bCalmed && Contested>=3.1)Signal(Watch,1);
    }

    double Target=FMath::Lerp(89.,Pace,FMath::SmoothStep(428.,617.,Remain));
    Target=FMath::Min(Target,FMath::Sqrt(2.*137.*FMath::Max(0.,Remain)));
    if(Held>0. || Congestion || AtPost>0.)Target=0.;
    const double Next=FMath::FInterpConstantTo(Speed,Target,double(Dt),Stop || Congestion?231.:132.);
    double Step=FMath::Min(Remain,(Speed+Next)*.5*Dt);
    if(Stop)Step=FMath::Min(Step,FMath::Max(0.,Ahead-144.));
    Speed=Next;
    if(Step>0.)
    {
        DistanceOnRoad+=Step;
        Travel+=Step;
        if(Remain-Step<.01)
        {
            DistanceOnRoad=Goal[Leg];
            if(Leg)DistanceOnRoad=0.;
            Leg=1-Leg;
            ++Arrivals;
            Speed=0.;
            AtPost=Change.FRandRange(24.f,61.f);
            Pace=Change.FRandRange(182.f,207.f);
        }
        Place();
        if(Travel>=NextBeat)
        {
            NextBeat+=25.;
            const int I=++Hooves&3;
            if(P.Sound && V.SizeSquared()<FMath::Square(1710.))
            {
                const FVector StepAt=Station+Direction*((I&1)?61.:-37.)+FVector(-Direction.Y,Direction.X,0.)*(I>1?17.:-17.);
                P.Sound->Theatre("Hoof",StepAt,(I&1)?.334f:.411f);
                if(I==0 && (Hooves%60)==4)P.Sound->Theatre("Rein",Station+FVector(0,0,127.),.281f);
            }
        }
    }
    // Do not freeze a raised hoof when the rider is held at the crossing.
    // The stationary pose keeps the bit, head, tail and saddle responsive.
    auto* Gait=CastChecked<URiverMotion>(Horse->GetAnimInstance());
    // Start planting in the last 5 cm of braking so the hocks finish
    // folding as the reins come taut. Ease back into step on departure.
    if(Speed<7.5 || (Target<.01 && Speed<49.))Gait->Pose("AtRest",Dt,1.f,.325f);
    else Gait->Pose("Walk",Dt,0.f,.396f,float(FMath::Frac(Travel/100.)));
    const bool Look=Near<933. && Ahead>0. && Across<347.;
    const FVector Focus=Look?Here+FVector(0,0,47.):Station+Direction*584.+FVector(0,0,187.);
    Pose->Pose(Greeting>0.?"CallRoad":"InSaddle",Dt,1.f,.191f);
    Pose->Look(Focus,Look?.78f:.16f,Dt);
    Clerk->SetMorphTarget("Part",Reading>0.?.56f+.343f*FMath::Sin(Since*23.7):0.f);
    const double Cycle=FMath::Fmod(Since,3.39);
    Clerk->SetMorphTarget("Blink",FMath::SmoothStep(.27,.39,Cycle)*(1.-FMath::SmoothStep(.42,.55,Cycle)));
}

void URiverOutrider::TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,Tick,Fn);
    if(!Clerk || !Pose || !Horse)return;
    const auto* Owner=Cast<ARiverWard>(GetOwner());
    if(!Owner || !Owner->Player)return;
    if(bSet && FVector::DistSquared(Owner->Player->GetActorLocation(),Station)>FMath::Square(6120.) && (GFrameCounter&3))return;
    const FTransform Local=GetComponentTransform().Inverse();
    const auto ToLocal=[&](const FVector& V){return Local.TransformPosition(V);};
    const FTransform Nod=RestHead*Horse->GetSocketTransform("Head_6")*Local;
    const FTransform Hand=Clerk->GetSocketTransform("hand_l");
    const FVector Grip=ToLocal(Hand.TransformPosition(Palm));
    const FVector Knuckle=Grip+FVector(0.,.51,4.41);
    const double Wind=FMath::Sin(Travel*.126)*Speed/195.;
    const FFinish Hide(0x40201D,.04f,.735f),Silk(0xAF3925,.1f,.594f),Iron(0x64544A,.52f,.451f);
    const FFinish Edge(0x956347,.085f,.631f),Bell(0xDFA753,.73f,.356f);
    FHandwork J;
    J.Rod(Grip-FVector(0,.63,5.46),Knuckle,1.4,1.33,Hide,9);
    J.Oval(Knuckle,{1.49,1.49,1.23},Bell,8,4);
    int32 StepAt[2]{};
    for(int I=0;I<2;++I)
    {
        const double S=I?1.:-1.;
        auto C=[&](double X,double Y,double Z){return Nod.TransformPosition({-Y*S,X,Z});};
        const FVector Bit=C(89.4,9.85,129.8),Brow=C(76.,13.15,156.8);
        J.Wire({C(102.,0,135.),C(99.,6.,135.),C(94.,8.9,133.6),Bit,C(83.5,5.8,126.2),C(81.,0,125.)},1.22,Hide);
        J.Wire({C(66.,0.,167.),C(68.8,10.,162.),Brow,C(82.,13.,144.),Bit},1.21,Hide);
        J.Wire({Brow,C(86.,12.2,157.),C(90.,8.,158.),C(92.,0.,158.)},.94,Silk);
        J.Hoop(Bit,2.93,.62,Bell,11,FQuat(FVector::XAxisVector,UE_DOUBLE_PI*.5));
        J.Oval(Brow,{2.28,2.19,2.22},Bell,8,4);
        J.Rod(Brow-FVector(0,0,.72),Brow+FVector(-1.49-Wind,1.59*S,-9.37),.76,2.46,Silk,7);
        // The spare rein doubles under the same left thumb, so the
        // rider can push his right hand out without yanking the bit.
        FVector From=Bit;
        for(int K=1;K<=16;K++)
        {
            const double U=K/16.,Arc=U*(1.-U);
            FVector To=FMath::Lerp(Bit,Knuckle,U);
            To.Z-=Arc*(40.-15.*Speed/208.+4.*Wind);
            To.Y+=Arc*(S*51.+19.);
            J.Rod(From,To,.871,.871,K==2?Bell:Hide,6,false);
            From=To;
        }
        const FTransform Foot=Clerk->GetSocketTransform(I?"foot_r":"foot_l");
        const FVector Step=ToLocal(Foot.TransformPosition(Toe[I]));
        const FVector Outside=Step+FVector(0.,S*7.21,0.);
        const FVector Inside=Step-FVector(0.,S*7.21,0.);
        const FVector Strap=Step+FVector(-3.,1.5*S,15.93);
        const FVector Anchor=FVector(-7.,31.8*S,127.7)+FVector(0.,0.,.8*Wind);
        StepAt[I]=J.P.Num();
        J.Rod(Inside,Outside,1.71,1.71,Iron,9);
        J.Wire({Outside,Outside+FVector(-1.15,.65*S,10.),Strap,Inside+FVector(-1.15,-.65*S,10.),Inside},1.11,Bell,7);
        J.Wire({Strap,Strap+FVector(-4.,.8*S,14.),Anchor,FVector(-13.,S*22.,137.)},1.94,Hide,8);
        J.Oval(Strap,{2.2,1.7,1.9},Bell,8,4);
        J.Wire({FVector(52.,0.,108.),FVector(46.,28.*S,106.),FVector(30.,36.2*S,116.),Anchor},2.14,Silk,8);
        J.Wire({FVector(52.,0.,105.),FVector(46.,28.*S,103.),FVector(30.,36.2*S,113.),Anchor-FVector(0,0,3.)},.94,Edge);
        J.Oval({30.,36.7*S,115.},{2.84,2.67,2.97},Bell,9,5);
    }
    ++Samples;
    J.Apply(this,bSet);
    bSet=true;
    if(Owner->Player->bHeron)
    {
        // Inspect the cap centres that are actually in the mesh section.
        const auto& Vertices=GetProcMeshSection(0)->ProcVertexBuffer;
        auto Cap=[&](int32 K){return GetComponentTransform().TransformPosition(Vertices[K].Position);};
        const auto Hold=FMath::ClosestPointOnSegment(Hand.TransformPosition(Palm),Cap(4),Cap(7));
        ReinGap=FMath::Max(ReinGap,FVector::Distance(Hold,Hand.TransformPosition(Palm)));
        for(int I=0;I<2;++I)
        {
            const auto Tread=(Cap(StepAt[I]+4)+Cap(StepAt[I]+7))*.5;
            const auto Boot=Clerk->GetSocketTransform(I?"foot_r":"foot_l").TransformPosition(Toe[I]);
            StirrupGap=FMath::Max(StirrupGap,FVector::Distance(Tread,Boot));
        }
    }
}
