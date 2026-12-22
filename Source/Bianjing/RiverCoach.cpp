#include "RiverTraffic.h"
#include "RiverBridle.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverJoinery.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/SkeletalMesh.h"
#include "ProceduralMeshComponent.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Algo/BinarySearch.h"

namespace
{
    FVector2D Bearing(double Yaw){return {FMath::Cos(Yaw),FMath::Sin(Yaw)};}
    FVector2D Across(FVector2D Dir){return {-Dir.Y,Dir.X};}
    FVector2D Hitch(const FUSpur& S,double Offset){return S.Axle+Bearing(S.Yaw)*Offset;}
    UBoxComponent* RoadBlock(AActor* A,USceneComponent* Parent,FVector Extent)
    {
        auto* Box=River::Movable<UBoxComponent>(A,Parent);
        Box->SetBoxExtent(Extent);
        Box->CanCharacterStepUpOn=ECB_No;
        Box->SetCollisionObjectType(ECC_WorldDynamic);
        Box->SetCollisionResponseToAllChannels(ECR_Ignore);
        Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        return Box;
    }
    // Signed clearance to the driver's blind spots, not just the horse's nose.
    double Clearance(FVector2D At,const FUSpur& S,double Pole,bool Big)
    {
        const FVector2D Axis=Bearing(S.Yaw);
        const FVector2D Point=Hitch(S,Pole);
        const FVector2D Face=Bearing(S.Yaw+S.Bend);
        auto Rect=[&](FVector2D O,FVector2D X,double L,double W)
        {
            const FVector2D D=At-O;
            const double A=FMath::Abs((D|X))-L,B=FMath::Abs((D|Across(X)))-W;
            return FMath::Max(A,B)>0. ? FMath::Sqrt(FMath::Square(FMath::Max(0.,A))+FMath::Square(FMath::Max(0.,B))) : FMath::Max(A,B);
        };
        return FMath::Min3(Rect(S.Axle+Axis*(Big?14.:0.),Axis,Big?136.:83.,Big?91.:68.),
            Rect(S.Axle+Axis*Pole*.61,Axis,Pole*.39,Big?56.:44.),
            Rect(Point,Face,Big?103.:86.,Big?39.:31.));
    }
}
void FMarketCart::Load(const TSharedPtr<FJsonObject>& Routes,const FString& Name)
{
    if(!Routes || !Routes->HasField(Name))return;
    const auto& Route=Routes->GetObjectField(Name);
    for(const auto& Stop:Route->GetArrayField(TEXT("stops")))Berths.Add(Stop->AsNumber());
    for(const auto& Raw:Route->GetArrayField(TEXT("rows")))
    {
        const auto& R=Raw->AsArray();
        if(R.Num()!=11)return;
        auto F=[&](int I){return R[I]->AsNumber();};
        FUSpur S;
        S.Axle={F(0),F(1)}; S.Yaw=F(2);S.Bend=F(3);
        S.Roll=F(4);S.Distance=F(5);S.Median={F(6),F(7)};S.Tangent={F(8),F(9)};S.Width=F(10);
        if(!Road.IsEmpty() && Road.Last().Distance>=S.Distance)return;
        Road.Add(S);
    }
    if(Road.Num()<3 || Berths.Num()<2)return;
    Start=FVector(Road[0].Median,0.);
    End=FVector(Road[Road.Num()/2].Median,0.);
    Total=Road.Last().Distance;
}
void FMarketCart::SelectBerth(ARiverTraffic& Traffic,double Lead)
{
    // Skip one or two vendors after unloading. Store distance over all journeys
    // so a slow vehicle cannot lose its appointment across the return bend.
    const double Here=Arc+Laps*Total;
    int32 Index=Algo::LowerBound(Berths,FMath::Fmod(Here+Lead,Total));
    Index+=Traffic.RoadSeed.RandRange(0,2);
    Delivery=Berths[Index%Berths.Num()]+(FMath::FloorToDouble((Here+Lead)/Total)+Index/Berths.Num())*Total;
}
FUSpur FMarketCart::Get(double At)const
{
    const double T=FMath::Fmod(FMath::Max(At,0.),Total);
    const int32 I=FMath::Clamp(Algo::LowerBoundBy(Road,T,&FUSpur::Distance),1,Road.Num()-1);
    const FUSpur& A=Road[I-1];const FUSpur& B=Road[I];
    const double T0=(T-A.Distance)/(B.Distance-A.Distance);
    FUSpur S;
    S.Axle=FMath::Lerp(A.Axle,B.Axle,T0);
    S.Yaw=FMath::Lerp(A.Yaw,B.Yaw,T0);
    S.Roll=FMath::Lerp(A.Roll,B.Roll,T0);
    S.Bend=FMath::Lerp(A.Bend,B.Bend,T0);
    S.Distance=T;
    return S;
}
void FMarketCart::Mount(ARiverTraffic& Owner)
{
    const bool Big=Offset>250.;
    if(!Bed || !Beast)return;
    auto& Rng=Owner.RoadSeed;
    Arc=FMath::Fmod(Phase*Speed,Total);
    SelectBerth(Owner,637.);
    Cruise=Rng.FRandRange(.953f,1.126f)*Speed;
    Pace=Cruise;
    RadiusY=Big?85.:61.;
    Height=Big?121.4:91.;
    if(Big)
    {
        const FString Clerk=Start.X<0.?TEXT("Hauler"):TEXT("Fisher");
        auto* Skin=River::Asset<USkeletalMesh>(TEXT("People/")+Clerk+TEXT("/MienToolGrip/SK_")+Clerk+TEXT("MienToolGrip"));
        if(Skin)
        {
            Driver=River::Movable<USkeletalMeshComponent>(&Owner,Bed);
            Driver->AddTickPrerequisiteActor(&Owner);
            Driver->SetSkeletalMeshAsset(Skin);
            Driver->SetLightingChannels(true,false,true);
            Driver->SetRelativeLocationAndRotation({145.,0.,73.65},FRotator(0.,-90.,0.));
            Driver->SetAnimInstanceClass(URiverMotion::StaticClass());
            Driver->bEnableUpdateRateOptimizations=false;
            Driver->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
            Motion=Cast<URiverMotion>(Driver->GetAnimInstance());
            if(Motion)
            {
                Motion->LoadLibrary(Clerk,{"Stalls"});
                Motion->StartPhase=Rng.FRand();
                Motion->Pose("Stalls",0.f);
            }
        }
    }
    Cab=RoadBlock(&Owner,Bed,Big?FVector(122.,89.,104.):FVector(79.,62.,67.));
    Cab->SetRelativeLocation({0.,0.,Big?123.:76.});
    Tongue=RoadBlock(&Owner,Bed,{Offset*.372,Big?49.:38.,18.});
    Tongue->SetRelativeLocation({Offset*.609,0.,Big?89.:72.});
    Animal=RoadBlock(&Owner,Beast,Big?FVector(36.,88.,69.):FVector(28.,74.,51.));
    Animal->SetRelativeLocation({0.,0.,Big?76.:57.});
    Beast->SetLightingChannels(true,false,true);
    Beast->bEnableUpdateRateOptimizations=false;
    Beast->AddTickPrerequisiteActor(&Owner);
    Beast->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    auto* Leather=River::Movable<URiverBridle>(&Owner,Bed);
    Leather->Index=Owner.Carts.Num();
    Leather->AddTickPrerequisiteComponent(Beast);
    if(Driver)Leather->AddTickPrerequisiteComponent(Driver);
    Tack=Leather;
    Step(Owner,nullptr,0.,0.f);
}
void FMarketCart::Bridle(ARiverTraffic& Owner,double Seconds,float Dt)
{
    using River::FFinish;
    const bool Big=Offset>250.;
    const double HeightScale=Big?1.:.76;
    const double Strength=FMath::Clamp(Pace/Speed,0.,1.);
    const double Drum=UE_DOUBLE_PI*Travel/(Big?100.:83.33);
    const FQuat Q=FRotator(0,FMath::RadiansToDegrees(Deflection),0).Quaternion();
    const FVector Pole(Offset,0,0);
    auto OnAnimal=[&](double X,double Y,double Z)
    {
        return Pole+Q.RotateVector({X*(Big?1.:.823),Y*HeightScale,Z*HeightScale});
    };
    const FName Poll(TEXT("Head_6"));
    const int32 Head=Beast->GetBoneIndex(Poll);
    const auto Nodding=Head==INDEX_NONE ? FTransform::Identity :
        Beast->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Head).Inverse()*
        Beast->GetSocketTransform(Poll,RTS_Component);
    const auto OnCheek=[&](double X,double Y,double Z)
    {
        return Beast->GetRelativeTransform().TransformPosition(Nodding.TransformPosition({-Y,X,Z}));
    };
    River::FHandwork J;
    const FFinish Hide(0x442420,.061f,.746f),Edge(0x996442,.022f,.781f),Oak(0x866147,.047f,.729f);
    const FFinish TackIron(0x362E2D,.49f,.518f),Bell(0xD5A656,.704f,.371f);
    const double Bob=FMath::Sin(Drum*2.)*1.16*Strength;
    // The traces have their own pivot. Keep a thin leather upper line in
    // the palm and the lower load-bearing shafts outside the rear hooves.
    const auto Yoke=[&](double Side){return OnAnimal(27.,44.1*Side,107.+Bob);};
    for(int32 I=0;I<2;++I)
    {
        const double S=I?1.:-1.;
        const FVector Peg(Big?101.4:66.,S*(Big?56.8:44.5),77.1);
        const FVector Collar=Yoke(S);
        const FVector Rear=OnAnimal(-72.,S*47.5,91.+Bob);
        const FVector Ax=FMath::Lerp(Peg,Rear,.546)+FVector(0,S*6,1.);
        J.Rod(Peg,Ax,4.,3.54,Oak,8);
        J.Rod(Ax,Rear,3.54,3.47,Oak,8);
        J.Rod(Rear,Collar,3.51,2.89,Oak,8);
        const FVector Nose=OnAnimal(36.,S*43.2,109.+Bob);
        J.Rod(Collar,Nose,3.1,2.,TackIron,8);
        J.Rod(FMath::Lerp(Rear,Collar,.307),FMath::Lerp(Rear,Collar,.383),3.8,3.83,Hide,9);
        J.Rod(FMath::Lerp(Peg,Ax,.01),FMath::Lerp(Peg,Ax,.28),4.34,4.2,TackIron,9);
        J.Oval(Collar,{4.95,4.95,4.95},Hide,9,5);
        J.Oval(Collar+Q.RotateVector({0.,4.*S,0.}),{2.2,2.1,2.4},Bell,9,5);
        J.Wire({OnAnimal(61,0,104.+Bob),OnAnimal(47.,S*26.,102.+Bob),Collar,
                OnAnimal(13.,S*32.,126.+Bob),OnAnimal(8.,0,139.+Bob)},2.57,Hide);
        J.Wire({OnAnimal(61,0,107.+Bob),OnAnimal(47.,S*26.,105.+Bob),Collar,
                OnAnimal(13.,S*32.,129.+Bob),OnAnimal(8.,0,141.+Bob)},.71,Edge);
        // Small four-point halter. The two adjustable rings follow the
        // cheek, independent of the angle between the shafts and the horse.
        auto C=[&](double X,double Y,double Z,double U,double V,double W)
        {
            return Big?OnCheek(X,Y*S,Z):OnCheek(U,V*S,W);
        };
        const FVector Bit=C(89.4,9.85,129.8,74.,11.8,84.2);
        const FVector Brow=C(76.,13.15,156.8,64.,11.,107.);
        J.Wire({C(102.,0,135.,86.,0,86.),C(99.,6.,135.,84.,7.6,86.),
                C(94.,8.9,133.6,80.,10.,85.5),Bit,C(83.5,5.8,126.2,69.,9.,80.),C(81.,0,125.,66.,0,79.)},1.16,Hide);
        J.Wire({C(66.,0,167.,55.,0,116.),C(68.8,10.,162.,60.,9.,112.),Brow,
                C(82.,13.,144.,71.,12.6,96.),Bit},1.08,Hide);
        J.Wire({Brow,C(86.,12.2,157.,73.,11.,108.),C(90.,8.,158.,78.,7.1,109.),
                C(92.,0.,158.,81.,0.,109.)},.73,Edge);
        J.Hoop(Bit,2.46,.53,Bell,10,Q*FQuat(FVector::XAxisVector,UE_DOUBLE_PI*.5));
        J.Oval(Brow,{1.963,1.97,1.93},Bell,8,4);
        auto* Strap=CastChecked<URiverBridle>(Tack);
        FVector Pull(67.,S*41.,118.);
        FVector Upright=FVector::UpVector;
        if(Motion)
        {
            const FName Bone=I?"hand_r":"hand_l";
            const auto Bind=Driver->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Driver->GetBoneIndex(Bone));
            const FTransform Socket=Driver->GetSocketTransform(Bone,RTS_Component)*Driver->GetRelativeTransform();
            const FVector Pad=I?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
            Pull=Socket.TransformPosition(Bind.GetRotation().UnrotateVector(Pad));
            Upright=Socket.TransformVectorNoScale(Bind.GetRotation().UnrotateVector(FVector::YAxisVector));
            Strap->Ends[I]=Pull;
            Strap->Axes[I]=Upright;
        }
        const FVector Lead=OnAnimal(24.,S*31.,(Big?146.:139.)+Bob);
        const FVector Knot=Motion?Pull+Upright*5.9:Pull;
        FVector From=Knot;
        for(int K=1;K<=18;++K)
        {
            const double U=K/18.;
            FVector To=FMath::Lerp(Knot,Lead,U);
            To.Z-=U*(1.-U)*(39.1+8.2*FMath::Cos(Drum*2.+U*4.+S)*Strength+44.*(1.-Strength));
            To.Y+=S*U*(1.-U)*14.;
            J.Rod(From,To,.771,.771,Hide,5,false);
            From=To;
        }
        J.Rod(Lead,Bit,.771,.65,Hide,6,false);
        if(Motion)
        {
            J.Rod(Pull-Upright*6.4,Knot,1.58,1.58,Hide,10);
            J.Rod(Knot-Upright*.642,Knot,1.66,1.66,Bell,10);
            J.Wire({Pull-Upright*5.97,Pull+FVector(-4.,2.*S,-10.),Pull+FVector(-8.,3.1*S,-16.1+Bob)},.91,Hide,7);
        }
    }
    J.Apply(Tack,CastChecked<URiverBridle>(Tack)->Updates++>0);
}
void FMarketCart::Step(ARiverTraffic& Owner,ARiverRunner* Hero,double Seconds,float Dt)
{
    if(!Bed || !Beast || !Total)return;
    const bool Big=Offset>250.;
    const double Near=Hero?FVector::Dist2D(Hero->GetActorLocation(),Seat):0.;
    const bool Listen=Hero && Hero->Sound && Near<1878. && !Hero->bTitle;
    FUSpur Next=Get(Arc);
    bool Halt=false;
    if(Hero && Near<867. && Hero->GetActorLocation().Z<315. && Hero->GetActorLocation().Z>-54.)
    {
        const FVector2D Eye(Hero->GetActorLocation());
        const double Now=Clearance(Eye,Next,Offset,Big);
        // Account for the vehicle tail swinging out on a tight corner.
        // Permit motion out of an overlap when a player lands beside it.
        for(double Lead:{4.,21.,46.,79.,109.,136.})
        {
            const double Gap=Clearance(Eye,Get(Arc+Lead),Offset,Big);
            if(Gap<57. && Gap<Now-.06){Halt=true;break;}
        }
    }
    if(Halt)Pause=.367;
    else Pause=FMath::Max(0.,Pause-Dt);
    const bool Stop=Halt || Pause>0.;
    if(Stop && !bBlocked)
    {
        ++Stops;
        if(Listen)Hero->Sound->Theatre("Rein",Front+FVector(0,0,Height),.524f);
    }
    if(!Stop && bBlocked)++Restarts;
    bBlocked=Stop;
    Hang=FMath::Max(0.,Hang-Dt);
    const double Bend=FMath::Abs(Next.Bend);
    const bool Turn=Bend>.647;
    if(!Turn && bWait)
    {
        ++Turnouts;
        Cruise=Owner.RoadSeed.FRandRange(.929f,1.168f)*Speed;
    }
    bWait=Turn;
    const double Remain=Delivery-(Arc+Laps*Total);
    double Target=Cruise*(1.-.334*FMath::SmoothStep(.03,.98,Bend));
    if(Remain<205.)Target=FMath::Min(Target,FMath::Sqrt(2.*54.*FMath::Max(0.,Remain)));
    if(Stop || Hang>0.)Target=0.;
    if(Hang>0.)Waited+=Dt;
    double V=FMath::FInterpConstantTo(Pace,Target,double(Dt),Stop?183.:(Target>Pace?68.:79.));
    double Distance=FMath::Max(0.,(Pace+V)*Dt*.5);
    if(Halt)
    {
        const FVector2D Feet(Hero->GetActorLocation());
        const double Gap=Clearance(Feet,Next,Offset,Big);
        const double Forecast=Clearance(Feet,Get(Arc+Distance),Offset,Big);
        if(Forecast<51. && Forecast<Gap){V=0.;Distance=0.;}
    }
    if(!Stop && Hang<=0. && Remain<=Distance+.05)
    {
        Distance=FMath::Max(0.,Remain);
        V=0.;
        Hang=Owner.RoadSeed.FRandRange(6.95f,16.49f);
        ++Calls;
        if(Listen)Hero->Sound->Theatre("Rein",Front+FVector(0,0,Height),.438f);
        SelectBerth(Owner,1131.);
    }
    Pace=V;Travel+=Distance;Arc+=Distance;
    if(Arc>=Total){++Laps;Arc=FMath::Fmod(Arc,Total);}
    Next=Get(Arc);
    Deflection=Next.Bend;
    Direction=FMath::RadiansToDegrees(Next.Yaw);
    Seat=FVector(Next.Axle,.5);
    Front=FVector(Hitch(Next,Offset),.5);
    Bed->SetWorldLocationAndRotation(Seat,FRotator(0,Direction,0));
    const double Roll=Next.Roll+Laps*Road.Last().Roll;
    const double Delta=RadiusY*(Next.Yaw+Laps*2.*UE_DOUBLE_PI);
    auto Spin=[](double Cm){return FRotator(-FMath::Fmod(FMath::RadiansToDegrees(Cm/55.),360.),0,0);};
    if(Left)Left->SetRelativeRotation(Spin(Roll+Delta));
    if(Right)Right->SetRelativeRotation(Spin(Roll-Delta));
    Beast->SetRelativeRotation(FRotator(0,FMath::RadiansToDegrees(Deflection)-90,0));
    // Distance, including acceleration and stops, is the only animation clock.
    const double TurnLength=Big?100.:83.33;
    auto* Walk=Beast->GetSingleNodeInstance();
    Beast->SetPlayRate(0.f);
    if(Walk)Beast->SetPosition(float(FMath::Frac(Travel/TurnLength)*Walk->GetLength()),false);
    const double Beat=FMath::FloorToDouble(Travel*4./TurnLength);
    if(Beat>LastHoof)
    {
        LastHoof=Beat;
        if(Listen)
        {
            const int32 Index=FMath::RoundToInt(Beat)&3;
            // Match the four contact offsets in draught.py.
            const FVector Where=Front+FRotator(0.,Direction+FMath::RadiansToDegrees(Deflection),0.).RotateVector(
                FVector((Index==1||Index==3?52.:-47.)+21.,Index>1?17.:-17.,5.));
            Hero->Sound->Theatre("Hoof",Where,(Big?.385f:.291f)*((Index&1)?.93f:1.f));
        }
        ++Hoves;
    }
    if(Motion)
    {
        Motion->Pose("Stalls",Dt,.84f);
        const FRotator Head(0.,Direction+FMath::RadiansToDegrees(Deflection),0.);
        const FVector Aim=Hang>.73?Seat+Head.RotateVector({223.,-352.,137.}):Front+Head.Vector()*444.+FVector(0,0,108.);
        Motion->Look(Aim,.791f,Dt);
    }
    if(Motion)
    {
        const double Strength=FMath::Clamp(Pace/Speed,0.,1.);
        const double Drum=UE_DOUBLE_PI*Travel/100.;
        const double Bob=FMath::Sin(Drum*2.)*1.16*Strength;
        for(int32 I=0;I<2;++I)
        {
            const double S=I?1.:-1.;
            const FVector Pull(Big?149.2+.94*FMath::Cos(Seconds*1.18)-4.*S*Deflection:67.,
            S*(Big?14.8:41.),Big?159.+.9*FMath::Sin(Seconds*2.319+S)+Bob*.625:118.);
            const FVector Pad=I?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
            const FVector Pin=Driver->GetRelativeTransform().InverseTransformPosition(Pull);
            const FQuat Hold=FRotationMatrix::MakeFromYX(FVector::UpVector,{-.21,-S,0.}).ToQuat();
            Motion->Hands[I].Lead(Pin-Hold.RotateVector(Pad),{-S*.63,-.27,-1.},Hold,1.);
        }
    }
}
FVector2D FMarketCart::Avoidance(FVector Feet)const
{
    if(!Total || Feet.Z>92. || Feet.Z<-36.)return FVector2D::ZeroVector;
    const double Range=FVector::Dist2D(Feet,Seat);
    if(Range>1140.)return FVector2D::ZeroVector;
    const FVector2D At(Feet);
    const auto& Here=Road[FMath::Min(Algo::LowerBoundBy(Road,Arc,&FUSpur::Distance),Road.Num()-1)];
    const bool Big=Offset>250.;
    // Use the foot of the perpendicular on the street, not the current
    // heading of the wagon. On a hairpin the horse faces the other way.
    int32 Near=0;
    double Gap=DBL_MAX;
    for(int32 I=0;I<=Road.Num()/2;I+=5)
    {
        const double G=FVector2D::DistSquared(At,Road[I].Median);
        if(G<Gap){Gap=G;Near=I;}
    }
    const auto& Snap=Road[Near];
    const FVector2D Normal=Across(Snap.Tangent);
    const double Y=(At-Snap.Median)|Normal;
    const double Fan=FMath::Max(((At-FVector2D(End))|FVector2D(1.,0.)),((FVector2D(Start)-At)|FVector2D(1.,0.)));
    const double Curve=FMath::SmoothStep(-379.,-90.,Fan)*(1.-FMath::SmoothStep(347.,651.,Fan));
    const double Edge=Snap.Width+(Big?151.:123.)+(Big?132.:109.)*Curve;
    const double Lateral=FMath::Max(Edge-FMath::Abs(Y),0.);
    const double Gain=1.-FMath::SmoothStep(565.,1140.,Range);
    const double Verge=1.-FMath::SmoothStep(525.,775.,Fan);
    if(FVector2D::DistSquared(Here.Median,Snap.Median)>FMath::Square(1490.))return FVector2D::ZeroVector;
    return Normal*((Y<0.?-1.:1.)*Lateral*Gain*Verge);
}

URiverBridle::URiverBridle(const FObjectInitializer& Init):Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    PrimaryComponentTick.TickGroup=TG_PostPhysics;
    SetCastShadow(true);
}
void URiverBridle::TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,Tick,Fn);
    auto* Traffic=Cast<ARiverTraffic>(GetOwner());
    if(!Traffic || !Traffic->Carts.IsValidIndex(Index))return;
    auto& C=Traffic->Carts[Index];
    C.Bridle(*Traffic,Traffic->Clock,Dt);
}
