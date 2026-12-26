#include "RiverWard.h"
#include "RiverOutrider.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverJoinery.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverSteel.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

using namespace River;

namespace
{
FHandwork LongSpear()
{
    FHandwork H;
    const FFinish Iron(0x687076,.87f,.34f),Edge(0xd0d6c9,.95f,.19f),Ash(0x714733,0,.67f),
        Black(0x32211b,.08f,.6f),Brass(0xba914c,.58f,.4f);
    const FVector Z=FVector::UpVector;
    H.Rod(Z*-98.,Z*137.,1.74,1.56,Ash,14);
    H.Turn({},{{.03,.03,-104.},{1.68,1.68,-101.},{1.99,1.99,-99.},{1.85,1.85,-91.},{1.53,1.53,-90.}},Iron);
    for(double Low:{-10.,29.7})
    {
        H.Rod(Z*Low,Z*(Low+19.1),1.722,1.722,Black,12);
        for(int J=0;J<13;++J)
            H.Hoop(Z*(Low+J*1.57),1.712,.073,J==0 || J==12?Brass:FFinish(0x643d28),12);
    }
    H.Turn({},{{1.91,1.91,128.},{1.82,1.82,135.},{2.52,2.52,137.},{1.85,1.85,139.},
        {2.12,2.12,142.},{1.57,1.57,146.},{.92,.92,148.}},Iron);
    for(double Height:{128.,133.,141.,142.})H.Hoop(Z*Height,2.,.37,Brass,14);
    for(int I=0;I<25;I++)
    {
        const double A=I*2.39996;
        const FVector Out(FMath::Cos(A),FMath::Sin(A),0.);
        const FVector Side(-Out.Y,Out.X,0.);
        const FFinish Red=I%3?FFinish(0x972725):FFinish(0x581513);
        const FVector U=Z*140.+Out*2.,V=Z*133.+Out*4.36,W=Z*(122.+FMath::Sin(4.1*I)*4.1)+Out*4.1+Side*2.;
        H.Quad(U-Side*.41,U+Side*.45,V+Side*.94,V-Side,Out,Red,true);
        H.Quad(V-Side,V+Side*.94,W+Side*.08,W-Side*.16,Out,Red,true);
    }
    for(double Sign:{1.,-1.})
    {
        const FVector B(2.96*Sign,0.,151.),A(.37*Sign,0.,144.),C(.053*Sign,0.,174.6);
        for(double Face:{1.,-1.})
        {
            const FVector E(0.,1.08*Face,150.),D(0.,.72*Face,144.),N(0,Face,0);
            const FVector R=B*.758+E*.242;
            H.Quad(D,E,R,A*.82+D*.18,N,Iron);
            H.Quad(A,B,R,A*.82+D*.18,N,Edge);
            H.Triangle(E,C,R,N,Iron);
            H.Triangle(R,C,B,N,Edge);
        }
    }
    return H;
}

FHandwork ShouBlade(bool Heavy)
{
    FHandwork H;
    const FFinish Steel(0x657984,.87f,.238f),Hone(0xdce2dd,.92f,.166f),Back(0x34424c,.82f,.29f),
        Grip(0x321c16,.11f,.593f),Ring(0xcc9a54,.782f,.324f),Scarlet(0x9a3927,.0f,.619f);
    const FVector Z=FVector::UpVector;
    const double Heel=Heavy?-29.8:-14.69,Stop=Heavy?18.:11.2;
    H.Rod(Z*Heel,Z*Stop,1.521,1.533,Grip,14);
    for(double z=Heel+1.6;z<Stop-.95;z+=1.163)H.Hoop(Z*z,1.51,.137,Heavy?Scarlet:Back,13);
    for(double z:{Heel-.144,Heel+1.141,Stop-.684,Stop+.116})H.Hoop(Z*z,1.629,.224,Ring,14);
    H.Rod(Z*(Heel-.486),Z*(Heel+1.),2.161,1.983,Back);
    H.Hoop(Z*(Heel-2.664),2.394,.568,Ring,19,FQuat(FVector::YAxisVector,.5*UE_DOUBLE_PI));
    if(Heavy)
    {
        H.Turn(Z*Stop,{{2.1,2.1,-1.},{5.324,5.324,-.173},{6.231,6.231,.76},{6.17,6.17,1.23},{2.782,2.782,1.99}},Back,24);
        H.Hoop(Z*(Stop+.891),6.13,.376,Ring,22);
        for(int32 j=0;j<10;++j)
        {
            const double A=UE_DOUBLE_PI*.2*j;
            H.Oval({4.29*FMath::Cos(A),4.29*FMath::Sin(A),Stop+1.81},{.47,.47,.299},Ring);
        }
    }
    else
    {
        H.Rod({-7.17,0.,Stop},{7.17,0.,Stop},1.531,1.531,Back,8);
        for(double d:{-1.,1.})
        {
            H.Rod({6.23*d,0.,Stop},{8.78*d,0.,Stop+2.53},1.58,.799,Ring,8);
            H.Oval({0.,1.71*d,Stop},{2.98,1.316,1.478},Ring);
            H.Oval({0.,2.786*d,Stop},{.944,.413,.788},Back);
        }
    }
    H.Rod(Z*(Stop+1.),Z*(Stop+4.29),2.015,1.971,Ring,10);
    // Bevels, fuller, and a continuous sharpened edge. The dao carries
    // a heavier tip and only one cutting side.
    auto Point=[=](double t,double u,double f)
    {
        const double W=(Heavy?(3.221+t*t*1.76):2.18-.659*t)*(1.-.976*FMath::SmoothStep(Heavy?.87:.913,1.,t));
        const double Centre=Heavy?5.993*FMath::Pow(t,2.8):0.;
        return FVector(Centre+u*W,f*(.533-.267*t)*(1.-FMath::Abs(u)*.91),Stop+3.04+t*(Heavy?87.52:75.13));
    };
    for(double d:{-1.,1.})
    {
        const double Line[]={-1.,-.71,-.26,-.057,.057,.26,.71,1.};
        for(int i=0;i<23;++i)for(int j=0;j<7;++j)
        {
            const double a=i/23.,b=(i+1.)/23.;
            const double u=Line[j],v=Line[j+1];
            H.Quad(Point(a,u,d),Point(a,v,d),Point(b,v,d),Point(b,u,d),{0.,d,0.},
                j==0 || (!Heavy && j==6)?Hone:(j==3 || j==6?Back:Steel));
        }
        if(Heavy)for(int j=0;j<3;++j)
        {
            const FVector Hole=Point(.17+.139*j,.389,d);
            H.Oval(Hole,{.427,.163,.53},Ring,8,4);
        }
    }
    return H;
}
FHandwork RoundShield()
{
    const FFinish Wood(0x633a29,0,.719f),Oxide(0x2a3739,.5f,.43f),Red(0x872e24,.17f,.616f),
        Brass(0xcca45a,.725f,.333f),Cord(0xa57c4d,.0f,.792f);
    FHandwork H;
    const FQuat Face=FRotationMatrix::MakeFromZ(FVector::XAxisVector).ToQuat();
    H.Rod({0,0,-11},{0,0,11},1.64,1.64,Wood,12);
    for(double d:{-1.,1.})
        H.Rod({0,0,9.26*d},{9.6,0,11.8*d},1.52,2.93,Oxide,10);
    H.Turn({},{{.2,.2,11.22},{11.,11.,10.775},{21.,21.,8.56},{27.5,27.5,6.6},
               {28.66,28.66,8.37},{22.,22.,10.73},{12.,12.,13.327},{1.,1.,14.4}},Red,40,Face);
    auto Cap=[](double r,double angle,double raise=0.)
    {
        return FVector(14.78-.0074*r*r+raise,r*FMath::Cos(angle),r*FMath::Sin(angle));
    };
    for(int32 i=0;i<32;++i)
    {
        const double a=i*(UE_DOUBLE_PI/16.),b=a+UE_DOUBLE_PI/16.;
        for(double r:{10.,14.,18.})
            H.Quad(Cap(r,a),Cap(r,b),Cap(r+4.,b),Cap(r+4.,a),FVector::XAxisVector,i%2?Wood:Oxide);
        if(i%2==0)
        {
            H.Triangle(Cap(12.,a,.56),Cap(12.,a+.38,.56),Cap(20.8,a+.19,.77),FVector::XAxisVector,Brass);
            H.Oval(Cap(24.97,a,.43),{.838,1.146,1.146},Brass);
        }
        H.Wire({Cap(26.667,a,.071),Cap(28.67,b,.552)},.619,Cord,6);
    }
    for(double r:{9.,11.,22.,22.8,27.,28.})
        H.Hoop(Cap(r,0.,.46)-FVector(0.,r,0.),r,r==28.?1.344:.489,r==28.?Oxide:Brass,38,Face);
    H.Oval({14.,0.,0.},{5.5,8.07,8.07},Oxide,20,10);
    H.Oval({19.45,0.,0.},{.916,2.477,2.477},Brass,14,7);
    return H;
}
FHandwork CarryHook()
{
    FHandwork H;
    const FFinish Ash(0x6f3823,0,.594f),Gold(0xc28845,.587f,.327f);
    H.Rod({0,0,-11.5},{0,0,22.94},1.612,1.32,Ash,12);
    for(double z:{-11.,-6.6,7.1,18.,21.7})H.Hoop({0,0,z},1.5,.268,Gold);
    H.Oval({0,0,21.34},{2.17,2.17,2.29},Gold);
    return H;
}
FHandwork Plume(EGateArm Style)
{
    FHandwork H;
    const FFinish Brass(0xc49751,.636f,.369f),Shade(Style==EGateArm::Sword?0x982e22:Style==EGateArm::Lantern?0xc0863c:0x24504b);
    const FVector Base(-.9,-4.23,174.87);
    H.Rod(Base-FVector(0,0,2.2),Base+FVector(0,0,2.01),2.4,1.5,Brass);
    for(int j=0;j<13;++j)
    {
        const double U=j*2.4;
        const FVector Fan(FMath::Cos(U),FMath::Sin(U),0.);
        const FVector M=Base+FVector(.0,-2.8,7.87)+3.43*Fan;
        const FVector Q=Base+FVector((j%3-1)*1.45,-12.33,7.31)+5.17*Fan;
        const auto Hue=Shade.Tone(.616+.39*(j%3));
        H.Rod(Base,M,.826,1.07,Hue,6);
        H.Rod(M,Q,1.11,.156,Hue,6);
    }
    return H;
}
}
ARiverWard::ARiverWard()
{
    PrimaryActorTick.bCanEverTick=true;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("NightWatch"));
}
void ARiverWard::Muster(ARiverRunner& Hero)
{
    Player=&Hero;
    AddTickPrerequisiteActor(Player);
    if(Player->Crowd)Player->Crowd->AddTickPrerequisiteActor(this);
    for(double Sign:{-1.,1.})
    {
        Arm({5224.,Sign*367.,1.},180.+Sign*16.);
        Arm({6286.,Sign*364.,1.},-Sign*18.);
        Arm({5567.,Sign*1192.,1061.},Sign*90.,{5567.,Sign*3583.,1061.},Sign>0?EGateArm::Spear:EGateArm::Sword);
        Arm({5946.,Sign*2938.,1061.},-Sign*90.,{5946.,Sign*961.,1061.},Sign>0?EGateArm::Lantern:EGateArm::Sabre);
    }
    Arm({5227.,-3405.,1.},177.,{},EGateArm::Sword);
    Arm({6275.,-3854.,1.},17.,{},EGateArm::Lantern);
    Arm({9438.,325.,1.},0.,{9978.,325.,1.},EGateArm::Sword);
    Arm({9092.,-359.,1.},180.,{7919.,-359.,1.},EGateArm::Sabre);
    Arm({6722.,-344.,1.},0.,{7578.,-344.,1.},EGateArm::Lantern);
    Arm({5668.,-643.,1061.},90.,{},EGateArm::Lantern);
    Arm({5814.,604.,1061.},-90.,{},EGateArm::Sword);
    for(double Sign:{-1.,1.})
    {
        Arm({5532.,4696.*Sign,1061.},Sign*32.,{},EGateArm::Sword);
        Arm({5968.,6809.*Sign,1061.},180.-Sign*32.,{},EGateArm::Lantern);
        const double Approach=Sign<0.?-8346.:7665.;
        Arm({5551.,Approach,1061.},-Sign*90.,{},EGateArm::Sabre);
        Arm({5942.,Approach,1061.},-Sign*90.,{},EGateArm::Spear);
    }
    File({5750.,-4108.,1061.},{5750.,-7764.,1061.},112.,112.f,.6);
    File({5750.,3971.,1061.},{5750.,7164.,1061.},112.,119.f,.19);
    File({6877.,352.,1.},{8965.,352.,1.},54.,103.f,.44);
    Mounted=Movable<URiverOutrider>(this,GetRootComponent());
    if(Mounted->Muster(*this))
    {
        auto* Body=Mounted->Clerk.Get();
        const auto& Bind=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        auto* Crest=Plume(EGateArm::Sabre).Make(this,Body);
        Crest->AttachToComponent(Body,FAttachmentTransformRules::SnapToTargetIncludingScale,"Head");
        Crest->SetRelativeTransform(Bind.GetBoneAbsoluteTransform(Bind.FindBoneIndex("Head")).Inverse());
    }
    else
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN missing mounted patrol assets"));
        Mounted=nullptr;
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN gate watch %d"),Sentinels.Num());
}
void ARiverWard::Arm(FVector From,double Heading,FVector To,EGateArm Style)
{
    const bool Lamellar=Style==EGateArm::Sword ||
        (Style==EGateArm::Spear && (Sentinels.Num()==0 || (Sentinels.Num()%2)==0));
    auto* Mesh=Asset<USkeletalMesh>(Lamellar?TEXT("People/ShieldFoot/Armed/SK_ShieldFootArmed"):
                                          TEXT("People/GateClerk/Watch/SK_Watch"));
    if(!Mesh)return;
    FSentry& S=Sentinels.AddDefaulted_GetRef();
    S.LastStep=S.From=S.Here=From;S.To=To.IsZero()?From:To;
    S.Span=(S.From-S.To).Length();
    S.Yaw=S.Facing=Heading;
    S.Breath=Seed.FRandRange(0.f,1.f);
    S.Speed=Seed.FRandRange(106.f,124.f);
    S.Body=Movable<USkeletalMeshComponent>(this,GetRootComponent());
    S.Body->AddTickPrerequisiteActor(this);
    S.Body->SetSkeletalMeshAsset(Mesh);
    S.Body->SetLightingChannels(true,false,true);
    S.Body->SetWorldLocationAndRotation(S.Here,FRotator(0.,Heading-90.,0.));
    S.Body->SetAnimInstanceClass(URiverMotion::StaticClass());
    S.Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    S.Body->bEnableUpdateRateOptimizations=false;
    S.Motion=Cast<URiverMotion>(S.Body->GetAnimInstance());
    if(!S.Motion){Sentinels.Pop();return;}
    S.Style=Style;
    if(Style!=EGateArm::Spear)
    {
        const FString Prefix=Style==EGateArm::Sword?TEXT("Round"):Style==EGateArm::Lantern?TEXT("Lamp"):TEXT("Backsword");
        S.Rest=FName(*(Prefix+TEXT("Idle")));
        S.March=FName(*(Prefix+TEXT("Watch")));
        S.Check=FName(*(Prefix+TEXT("Halt")));
    }
    S.Motion->LoadLibrary(TEXT("GateClerk"),{S.Rest,S.March,S.Check});
    S.Motion->StartPhase=S.Breath;
    S.Motion->Pose(S.Rest,0.f);
    S.Body->SetMorphTarget("ShaftR",1.f);
    S.Body->SetMorphTarget("Mandible",Seed.FRandRange(-.48,.58));
    S.Body->SetMorphTarget("Bridge",Seed.FRandRange(-.29,.24));
    S.Body->SetMorphTarget("Malar",Seed.FRandRange(-.42,.57));
    // The unmodified reference hand remains valid with any compressed animation.
    static const FHandwork Pole=LongSpear();
    static const FHandwork Hanger=CarryHook(),Single=ShouBlade(false),Broad=ShouBlade(true),Boss=RoundShield();
    const auto& Tool=Style==EGateArm::Lantern?Hanger:Style==EGateArm::Sabre?Broad:Style==EGateArm::Sword?Single:Pole;
    S.Pole=Tool.Make(this,GetRootComponent());
    S.Pole->AttachToComponent(S.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,"hand_r");
    const auto& Bind=Mesh->GetRefSkeleton();
    const FQuat Rest=Bind.GetBoneAbsoluteTransform(Bind.FindBoneIndex(TEXT("hand_r"))).GetRotation();
    const FQuat Align=FRotationMatrix::MakeFromZX(FVector::YAxisVector,FVector::XAxisVector).ToQuat();
    S.Pole->SetRelativeTransform(FTransform(Rest.Inverse()*Align,Rest.UnrotateVector({-7.24,-.53,-1.5})));
    if(!Lamellar && Style!=EGateArm::Spear)
    {
        auto* Crest=Plume(Style).Make(this,S.Body);
        Crest->AttachToComponent(S.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,"Head");
        Crest->SetRelativeTransform(Bind.GetBoneAbsoluteTransform(Bind.FindBoneIndex("Head")).Inverse());
    }
    if(Style==EGateArm::Sword)
    {
        S.Shield=Boss.Make(this,GetRootComponent());
        S.Shield->AttachToComponent(S.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,"hand_l");
        const FQuat Other=Bind.GetBoneAbsoluteTransform(Bind.FindBoneIndex(TEXT("hand_l"))).GetRotation();
        S.Shield->SetRelativeTransform(FTransform(Other.Inverse()*Align,Other.UnrotateVector({7.24,-.53,-1.5})));
    }
    if(Style==EGateArm::Lantern)
    {
        S.Lamp=Item(this,S.Pole,TEXT("Lantern"));
        if(S.Lamp)
        {
            S.Lamp->SetRelativeLocation(FVector(0.,0.,21.34));
            S.Lamp->SetRelativeScale3D(FVector(.879));
            S.Lamp->SetAbsolute(false,true,false);
            S.Ember=NewObject<UPointLightComponent>(this);
            AddInstanceComponent(S.Ember);
            S.Ember->SetupAttachment(S.Lamp);
            S.Ember->SetMobility(EComponentMobility::Movable);
            S.Ember->SetRelativeLocation(FVector(0.,0.,-48.));
            S.Ember->SetLightColor(FLinearColor(1.f,.448f,.161f));
            S.Ember->SetIntensityUnits(ELightUnits::Lumens);
            S.Ember->SetIntensity(181.f);
            S.Ember->SetAttenuationRadius(304.f);
            S.Ember->SetCastShadows(false);
            S.Ember->RegisterComponent();
        }
    }
    S.Hull=Movable<UCapsuleComponent>(this,GetRootComponent());
    S.Hull->SetCapsuleSize(28.f,84.f);
    S.Hull->SetWorldLocation(S.Here+FVector(0,0,85));
    S.Hull->SetCollisionObjectType(ECC_WorldDynamic);
    S.Hull->SetCollisionResponseToAllChannels(ECR_Ignore);
    S.Hull->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    S.Hull->CanCharacterStepUpOn=ECB_No;
    S.Hull->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
}
bool ARiverWard::Clear(const FVector& A,const FVector& B)const
{
    FCollisionQueryParams Query(SCENE_QUERY_STAT(WatchEyes),false,Player);
    Query.AddIgnoredActor(this);
    return !GetWorld()->LineTraceTestByChannel(A,B,ECC_Pawn,Query);
}
void ARiverWard::Voice(int32 Cue,const FVector& At,const FString& Name)
{
    static const FName Keys[]={"Halt1","Halt2","Halt3","Halt4","Fright1","Fright2","Fright3","Fright4","Shield1","Shield2",
        "Keep1","Keep2","Outrider1","Outrider2","Outrider3","Outrider4"};
    static const TCHAR* Lines[]={TEXT("住手！闹市之中，速速收剑！"),TEXT("收剑！休要惊扰百姓！"),
        TEXT("站住！把剑收起来！"),TEXT("大胆！城门前岂容动武！"),TEXT("哎呀！快躲开！"),TEXT("当心，有人拔剑了！"),
        TEXT("快让开！快让开！"),TEXT("哎哟！吓死我了！"),TEXT("快，到我身后来！"),TEXT("孩子，快跟紧我！"),
        TEXT("住手！敢砸军械，给我围住他！"),TEXT("有人砸了兵器架！拦住他！"),
        TEXT("都让开！巡街呢，快给我让开！"),TEXT("还愣着干什么？靠边！"),
        TEXT("快让开！没瞧见马过来吗？"),TEXT("好大的架子，还要我下马请你不成？")};
    static constexpr float Duration[]={3.34f,2.58f,3.12f,1.94f,2.28f,3.26f};
    static_assert(UE_ARRAY_COUNT(Keys)==UE_ARRAY_COUNT(Lines) && UE_ARRAY_COUNT(Keys)==UE_ARRAY_COUNT(Duration)+10);
    if(Cue<0 || Cue>=UE_ARRAY_COUNT(Keys))return;
    const bool Guard=Cue<4 || Cue>=10;
    if(Player->Sound)Player->Sound->Theatre(Keys[Cue],At,Cue>=12?1.34f:Guard?1.06f:.89f);
    auto* C=Player->Crowd.Get();
    if(!C)return;
    C->ClearHearing(.117f);
    C->Speaker=Name;C->Subtitle=Lines[Cue];
    C->SpeechTime=Cue>=10?Duration[Cue-10]:Guard?2.51f:1.97f;
    C->Cooldown=C->SpeechTime+3.4f;
    ++Voices;
}
void ARiverWard::Warn()
{
    if(!Player)return;
    ++Swings;
    LastDanger=2.71;
    const FVector At=Player->GetActorLocation();
    int32 Best=INDEX_NONE;
    double Distance=1081.;
    for(int32 I=0;I<Sentinels.Num();I++)
    {
        auto& S=Sentinels[I];
        const FVector Delta=At-S.Here;
        const double D=Delta.Size2D();
        if(D>1056. || FMath::Abs(Delta.Z-92.)>179.)continue;
        const FVector Sight=FRotator(0,S.Yaw,0).Vector();
        if(S.Watch<=0. && Sight.Dot(Delta.GetSafeNormal2D())<.11)continue;
        if(!Clear(S.Here+FVector(0,0,157),At+FVector(0,0,34)))continue;
        ++Saw;
        S.Watch=3.27+I*.037;
        if(D<Distance){Best=I;Distance=D;}
    }
    if(Best!=INDEX_NONE && NextCall<=0.)
    {
        int32 Cue=Seed.RandRange(0,3);
        if(Cue==Previous)Cue=(Cue+Seed.RandRange(1,3))%4;
        FSentry& Leader=Sentinels[Best];
        // On the wall the first few frames of a swing may hit the armoury.
        // Leave time for the impact so the two shouts never play on top of one another.
        if(Leader.Here.Z>800.)
        {
            WhoCalls=Best;
            CallDelay=.481;
        }
        else
        {
            Voice(Cue,Leader.Here+FVector(0,0,151),TEXT("守城军士"));
            Leader.Talk=1.73;
            ++Orders;
        }
        NextCall=3.91;
        Previous=Cue;
    }
    RunAway(At,Best!=INDEX_NONE || NextCall>1.3);
}
void ARiverWard::Walk(FSentry& S,float Dt,int32 I)
{
    const FVector Here=Player->GetActorLocation();
    const bool bDeployment=Intercept(S,Dt);
    const FVector ToPlayer=Here-S.Here;
    const double Range=ToPlayer.Size2D();
    const bool Awake=ToPlayer.SizeSquared()<FMath::Square(6410.);
    if(Awake!=S.Body->IsVisible())
    {
        S.Body->SetVisibility(Awake,true);
        S.Body->SetComponentTickEnabled(Awake);
    }
    S.Watch=FMath::Max(0.,S.Watch-Dt);
    S.Talk=FMath::Max(0.,S.Talk-Dt);
    if(FMath::Abs(ToPlayer.Z-92.)>196. || Range>1240.)S.Watch=0.;
    const bool Stop=S.Watch>0.;
    S.Pose=FMath::FInterpConstantTo(S.Pose,Stop?1.f:0.f,Dt,Stop?1.48f:1.24f);
    // Frames 0-42 enter the stop. Keep the rest of the 60 Hz clip alive
    // while giving orders. Let the lift settle before backing out.
    if(S.Pose>=.99999f)
        S.Beat=FMath::Fmod(S.Beat+Dt*(.913+.164*S.Breath),2.3);
    else if(S.Pose<=.821f)S.Beat=0.;
    if(S.Pose>.77f && !S.bRaised)
    {
        S.bRaised=true;
        ++Raised;
        if(Player->Sound)Player->Sound->Theatre("Brace",S.Here+FVector(0,0,101),.47f);
    }
    else if(S.Pose<.28f)S.bRaised=false;
    const double Prior=S.Walk;
    if(!bDeployment && S.Span>5. && !Stop && S.Pose<.02f)
    {
        const double Heading=(S.To-S.From).Rotation().Yaw;
        if(S.Turn>0.)
        {
            S.Turn-=Dt;
            if(S.Turn<=.85)S.Facing=Heading+(S.Way<0?180.:0.);
        }
        const FVector Direction=(S.To-S.From).GetSafeNormal()*S.Way;
        const double Close=ToPlayer.Dot(Direction);
        const bool Occupied=Close>0. && Close<121. && FMath::Abs(ToPlayer.Z-92.)<126. &&
            (ToPlayer-Direction*Close).SizeSquared2D()<FMath::Square(79.);
        if(!Occupied && S.Turn<=0. && FMath::Abs(FRotator::NormalizeAxis(S.Facing-S.Yaw))<18.)
        {
            S.Walk=FMath::Clamp(S.Walk+Dt*S.Way*S.Speed,0.,S.Span);
            if(S.Walk>=S.Span || S.Walk<=0.){S.Way*=-1;S.Turn=1.74;}
            S.Here=FMath::Lerp(S.From,S.To,S.Walk/S.Span);
            Patrolled+=FMath::Abs(S.Walk-Prior);
        }
    }
    // At short range the shaft turns broadside into a barrier instead
    // of aiming its point through the approaching traveller.
    const double Sweep=FMath::SmoothStep(.15f,.89f,S.Pose);
    const double Cross=1.-FMath::SmoothStep(153.,242.,Range);
    const double Face=Stop?ToPlayer.Rotation().Yaw+(S.Style==EGateArm::Spear?Sweep*(35.45-76.*Cross):0.):S.Facing;
    S.Yaw=FMath::FixedTurn(S.Yaw,Face,(Stop?416.:233.)*Dt);
    const double Travel=FVector::Distance(S.Here,S.LastStep);
    const bool Moving=Travel>.011;
    if(Moving)S.Hull->SetWorldLocation(S.Here+FVector(0,0,85));
    S.LastStep=S.Here;
    if(!Awake)return;
    S.Body->SetWorldLocationAndRotation(S.Here,FRotator(0.,S.Yaw-90.,0.));
    const bool Near=Range<2210.;
    const float Interval=Near?0.f:.078f;
    if(S.Body->GetComponentTickInterval()!=Interval)S.Body->SetComponentTickInterval(Interval);
    const float MarchSpeed=Moving?static_cast<float>(FMath::Min(171.,Travel/FMath::Max(double(Dt),.0001))):0.f;
    if(S.Pose>.0f)
    {
        const double Idle=S.Beat*FMath::SmoothStep(.821f,1.f,S.Pose);
        S.Motion->Pose(S.Check,Dt,0.f,.173f,float((S.Pose*.7+Idle)/3.));
    }
    else if(Moving)S.Motion->Pose(S.March,Dt,MarchSpeed/127.6f,.18f);
    else S.Motion->Pose(S.Rest,Dt,.89f+.21f*S.Breath,.191f);
    if(S.Lamp)
    {
        // The load hangs from the hand, independent of wrist pitch.
        // A damped pendulum catches up on starts, stops and turns.
        const double Speed=MarchSpeed;
        S.Rate-=.035*(Speed-S.Pace);
        S.Pace=Speed;
        const double Drive=(Moving?5.72:1.19)*FMath::Sin(.06183*S.Walk+Clock*.93+S.Breath*9.);
        const int32 Steps=FMath::Max(1,FMath::CeilToInt(Dt*90.));
        const double Delta=FMath::Min(.132,double(Dt))/Steps;
        for(int32 J=0;J<Steps;++J)
        {
            S.Rate+=((Drive-S.Sway)*28.-S.Rate*3.591)*Delta;
            S.Sway+=S.Rate*Delta;
        }
        S.Lamp->SetWorldRotation(FRotator(S.Sway,S.Yaw+7.21*FMath::Sin(Clock*2.14),2.37*FMath::Sin(Clock*2.82)));
        S.Ember->SetIntensity(181.f+11.75f*FMath::Sin(Clock*13.77+I));
    }
    const double Cycle=FMath::Fmod(Clock*(.963+.173*S.Breath)+I*1.196,4.37);
    const double Blink=FMath::SmoothStep(.31,.39,Cycle)*(1.-FMath::SmoothStep(.42,.55,Cycle));
    S.Body->SetMorphTarget("Blink",Blink);
    S.Body->SetMorphTarget("ShaftL",S.Style==EGateArm::Sword?1.f:S.Style==EGateArm::Spear?FMath::SmoothStep(.515f,.737f,S.Pose):0.f);
    S.Body->SetMorphTarget("Part",S.Talk>0.?.57+.337*FMath::Sin(Clock*23.7):0.);
    S.Motion->Look(Here+FVector(0,0,64),Stop?1.f:Range<514. && FMath::Abs(ToPlayer.Z-92.)<141.?.57f:0.f,Dt);
}
void ARiverWard::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Player || Player->bMap || Player->bHelp || Player->bQuitConfirm || Player->bTitle)return;
    Clock+=Dt;LastDanger-=Dt;NextCall-=Dt;LastScare-=Dt;NextAlarm-=Dt;
    if(WhoCalls!=INDEX_NONE && (CallDelay-=Dt)<=0.)
    {
        auto& S=Sentinels[WhoCalls];
        Voice(Previous,S.Here+FVector(0,0,151),TEXT("守城军士"));
        S.Talk=1.73;
        ++Orders;
        WhoCalls=INDEX_NONE;
    }
    MarchFiles(Dt);
    if(Mounted)Mounted->Advance(*this,*Player,Dt);
    for(int32 I=0;I<Sentinels.Num();I++)Walk(Sentinels[I],Dt,I);
    Escape(Dt);
}
