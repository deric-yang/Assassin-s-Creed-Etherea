#include "RiverWard.h"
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
        Arm({5567.,Sign*1192.,1061.},Sign*90.,{5567.,Sign*3583.,1061.});
        Arm({5976.,Sign*2938.,1061.},-Sign*90.,{5976.,Sign*961.,1061.});
    }
    Arm({5227.,-3405.,1.},177.);
    Arm({6275.,-3854.,1.},17.);
    UE_LOG(LogTemp,Display,TEXT("BIAN spear watch %d"),Sentinels.Num());
}
void ARiverWard::Arm(FVector From,double Heading,FVector To)
{
    auto* Mesh=Asset<USkeletalMesh>(TEXT("People/GateClerk/Watch/SK_Watch"));
    if(!Mesh)return;
    FSentry& S=Sentinels.AddDefaulted_GetRef();
    S.From=S.Here=From;S.To=To.IsZero()?From:To;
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
    S.Motion->LoadLibrary(TEXT("GateClerk"),{"Sentry","Patrol","Brace"});
    S.Motion->StartPhase=S.Breath;
    S.Motion->Pose("Sentry",0.f);
    S.Body->SetMorphTarget("ShaftR",1.f);
    S.Body->SetMorphTarget("Mandible",Seed.FRandRange(-.48,.58));
    S.Body->SetMorphTarget("Bridge",Seed.FRandRange(-.29,.24));
    S.Body->SetMorphTarget("Malar",Seed.FRandRange(-.42,.57));
    // The unmodified reference hand remains valid with any compressed animation.
    static const FHandwork Pole=LongSpear();
    S.Pole=Pole.Make(this,GetRootComponent());
    S.Pole->AttachToComponent(S.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,"hand_r");
    const auto& Bind=Mesh->GetRefSkeleton();
    const FQuat Rest=Bind.GetBoneAbsoluteTransform(Bind.FindBoneIndex(TEXT("hand_r"))).GetRotation();
    const FQuat Align=FRotationMatrix::MakeFromZX(FVector::YAxisVector,FVector::XAxisVector).ToQuat();
    S.Pole->SetRelativeTransform(FTransform(Rest.Inverse()*Align,Rest.UnrotateVector({-7.24,-.53,-1.5})));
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
    static const FName Keys[]={"Halt1","Halt2","Halt3","Halt4","Fright1","Fright2","Fright3","Fright4","Shield1","Shield2"};
    static const TCHAR* Lines[]={TEXT("住手！闹市之中，速速收剑！"),TEXT("收剑！休要惊扰百姓！"),
        TEXT("站住！把剑收起来！"),TEXT("大胆！城门前岂容动武！"),TEXT("哎呀！快躲开！"),TEXT("当心，有人拔剑了！"),
        TEXT("快让开！快让开！"),TEXT("哎哟！吓死我了！"),TEXT("快，到我身后来！"),TEXT("孩子，快跟紧我！")};
    const bool Guard=Cue<4;
    if(Player->Sound)Player->Sound->Theatre(Keys[Cue],At,Guard?1.06f:.89f);
    auto* C=Player->Crowd.Get();
    if(!C)return;
    C->ClearHearing(.117f);
    C->Speaker=Name;C->Subtitle=Lines[Cue];
    C->SpeechTime=Guard?2.51f:1.97f;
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
        Voice(Cue,Leader.Here+FVector(0,0,151),TEXT("守城军士"));
        Leader.Talk=1.73;
        NextCall=3.91;
        Previous=Cue;++Orders;
    }
    RunAway(At,Best!=INDEX_NONE || NextCall>1.3);
}
void ARiverWard::Walk(FSentry& S,float Dt,int32 I)
{
    const FVector Here=Player->GetActorLocation();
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
    S.Pose=FMath::FInterpConstantTo(S.Pose,Stop?1.f:0.f,Dt,Stop?1.74f:1.24f);
    if(S.Pose>.77f && !S.bRaised)
    {
        S.bRaised=true;
        ++Raised;
        if(Player->Sound)Player->Sound->Theatre("Brace",S.Here+FVector(0,0,101),.47f);
    }
    else if(S.Pose<.28f)S.bRaised=false;
    const double Prior=S.Walk;
    if(S.Span>5. && !Stop && S.Pose<.02f)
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
            S.Hull->SetWorldLocation(S.Here+FVector(0,0,85));
            Patrolled+=FMath::Abs(S.Walk-Prior);
        }
    }
    // At short range the shaft turns broadside into a barrier instead
    // of aiming its point through the approaching traveller.
    const double Sweep=FMath::SmoothStep(.15f,.89f,S.Pose);
    const double Cross=1.-FMath::SmoothStep(153.,242.,Range);
    const double Face=Stop?ToPlayer.Rotation().Yaw+Sweep*(35.45-76.*Cross):S.Facing;
    S.Yaw=FMath::FixedTurn(S.Yaw,Face,(Stop?416.:233.)*Dt);
    if(!Awake)return;
    S.Body->SetWorldLocationAndRotation(S.Here,FRotator(0.,S.Yaw-90.,0.));
    const bool Near=Range<2210.;
    const float Interval=Near?0.f:.078f;
    if(S.Body->GetComponentTickInterval()!=Interval)S.Body->SetComponentTickInterval(Interval);
    const bool Moving=FMath::Abs(Prior-S.Walk)>.011;
    if(S.Pose>.0f)S.Motion->Pose("Brace",Dt,0.f,.14f,S.Pose);
    else if(Moving)S.Motion->Pose("Patrol",Dt,S.Speed/133.f,.18f);
    else S.Motion->Pose("Sentry",Dt,.89f+.21f*S.Breath,.191f);
    const double Cycle=FMath::Fmod(Clock*(.963+.173*S.Breath)+I*1.196,4.37);
    const double Blink=FMath::SmoothStep(.31,.39,Cycle)*(1.-FMath::SmoothStep(.42,.55,Cycle));
    S.Body->SetMorphTarget("Blink",Blink);
    S.Body->SetMorphTarget("ShaftL",FMath::SmoothStep(.515f,.737f,S.Pose));
    S.Body->SetMorphTarget("Part",S.Talk>0.?.57+.337*FMath::Sin(Clock*23.7):0.);
    S.Motion->Look(Here+FVector(0,0,64),Stop?1.f:Range<514. && FMath::Abs(ToPlayer.Z-92.)<141.?.57f:0.f,Dt);
}
void ARiverWard::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Player || Player->bMap || Player->bHelp || Player->bQuitConfirm || Player->bTitle)return;
    Clock+=Dt;LastDanger-=Dt;NextCall-=Dt;LastScare-=Dt;
    for(int32 I=0;I<Sentinels.Num();I++)Walk(Sentinels[I],Dt,I);
    Escape(Dt);
}
