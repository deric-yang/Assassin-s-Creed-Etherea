#include "RiverPool.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Camera/CameraTypes.h"

const FVector FRiverPool::Step(1354.,-2714.,92.35);

UStaticMeshComponent* FRiverPool::Peg(const TCHAR* Asset,const TCHAR* Bone,FVector Offset)
{
    auto* Body=Fair->Guest->GetMesh();
    const FName Socket(Bone);
    const int32 Id=Body->GetBoneIndex(Socket);
    if(Id==INDEX_NONE)return nullptr;
    auto* Part=River::Item(Fair,Body,Asset,Socket);
    if(!Part)return nullptr;
    const auto Bind=Body->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Id);
    const FTransform Local(FQuat(FVector::ForwardVector,UE_PI),Bind.GetLocation()+Offset);
    Part->SetRelativeTransform(Local.GetRelativeTransform(Bind));
    Part->SetVisibility(false);
    Part->SetCastShadow(false);
    return Part;
}

bool FRiverPool::Open(ARiverFair& Show)
{
    Fair=&Show;
    if(!Show.Guest || !Show.Guest->bWanderer)return false;
    auto* M=Cast<URiverMotion>(Show.Guest->GetMesh()->GetAnimInstance());
    if(!M)return false;
    M->LoadLibrary(TEXT("FerryRunner"),{"Scatter","Unfold"});
    if(!M->Ready("Unfold") || !M->Ready("Scatter"))return false;
    auto Data=River::Read(TEXT("Marsh"));
    if(!Data)return false;
    const auto Read=[&](const TCHAR* Key)
    {
        const auto& Row=Data->GetArrayField(Key);
        return FVector(Row[0]->AsNumber(),Row[1]->AsNumber(),Row[2]->AsNumber());
    };
    Pad=Read(TEXT("pad"));
    Tray=Read(TEXT("tray"));
    Where=Read(TEXT("where"));
    Reach=Data->GetNumberField(TEXT("at"))/60.;
    Release=Data->GetNumberField(TEXT("send"))/60.;
    Take=Data->GetNumberField(TEXT("end"))/60.;
    Lift=Data->GetNumberField(TEXT("lift"))/60.;
    Leaf=Peg(TEXT("MarshFold"),TEXT("hand_l"),Tray);
    Grain=Peg(TEXT("Ration"),TEXT("hand_l"),Tray);
    Morsel=Peg(TEXT("Chaff"),TEXT("hand_r"),Pad);
    return Leaf && Grain && Morsel && Carp.Open(Show);
}

bool FRiverPool::Spot(const ARiverRunner& P) const
{
    return Fair->Reachable(P,Step,179.,-.08) && P.GetActorLocation().X>=1306. &&
        FVector::DotProduct((FRiverShoal::Origin-P.GetActorLocation()).GetSafeNormal2D(),P.GetControlRotation().Vector())>.21;
}

void FRiverPool::Enter(ARiverRunner& P)
{
    Fair->Arrange(P,ELaneGame::Bait,Step,180.f,11.7);
    Clock=Fold=Rhythm=Side=0.;
    Now=Since=-7.;
    Next=Lift+.148;
    bOut=bSent=bQueued=bPicked=bComplete=false;
    Pickups=Casts=0;
    Fed=Carp.Eaten;
    Prior=Dest=FRiverShoal::Origin;
    CloseTime=-7.;
    ++Offered;
}

void FRiverPool::Press(ARiverRunner& P)
{
    if(!bOut || !bSent || bQueued || Casts>=3 || P.MoveDuration-P.MoveTime<1.394f)return;
    bQueued=true;
    Side=FMath::Clamp(double(P.Traverse?P.Traverse->Stick.Y:.0),-1.,1.);
    Next=FMath::Max(Clock+.115,Since+3.372);
    P.MoveDuration=FMath::Max(P.MoveDuration,float(P.MoveTime+Next-Clock+7.839));
}

FString FRiverPool::Hint(const ARiverRunner& P) const
{
    if(Fair->Game!=ELaneGame::Bait)return TEXT("E　掰些碎饼喂鱼");
    if(!bSent || Clock-Since<.412 || P.MoveDuration-P.MoveTime<1.394f)return FString();
    if(Casts==3)return TEXT("看鱼儿争食　　 E　收起荷叶");
    if(bQueued)return Side<-.22?TEXT("向左撒一把"):Side>.22?TEXT("向右撒一把"):TEXT("再拈一撮");
    return FString::Printf(TEXT("A / D　选边　　空格　再撒一把　　余 %d 份　　E　收起"),3-Casts);
}

void FRiverPool::Close(ARiverRunner& P,bool Failed)
{
    Leaf->SetVisibility(false);
    Grain->SetVisibility(false);
    Morsel->SetVisibility(false);
    bQueued=bOut=bSent=bPicked=false;
    P.GetMesh()->SetMorphTarget(TEXT("PinchR"),0.f);
    Curl=0.f;
    if(!Failed && bComplete)
    {
        ++Portions;
        P.SetNote(TEXT("荷叶空了，水底还跟着一抹金红。"),3.114f);
    }
}

void FRiverPool::Unwrap(ARiverRunner& P)
{
    const bool Closed=Fair->bQuitting;
    const double Interval=Closed?.697:1.356;
    const double Left=P.MoveDuration-P.MoveTime;
    const double S=FMath::Clamp(Left/Interval,0.,1.);
    Rhythm=FMath::Min(FMath::Clamp(Clock/Lift,.0,1.),S);
    Fold=FMath::SmoothStep(.315,.612,Rhythm);
    if(!bOut && Fold>.001 && P.Sound && !Closed)
        P.Sound->Theatre(TEXT("Husk"),P.GetActorLocation()+FVector(-30.,7.,21.),.135f);
    bOut=Fold>.001;
    Leaf->SetVisibility(bOut);
    Grain->SetVisibility(bOut && Casts<3);
    if(bOut)
    {
        Leaf->SetRelativeScale3D(FVector(Fold,Fold,Fold*FMath::Lerp(.324,1.,Fold)));
        Grain->SetRelativeScale3D(FVector(Fold*(1.-.118*Casts),Fold*(1.-.118*Casts),Fold*(1.-.237*Casts)));
    }
}

void FRiverPool::Advance(ARiverRunner& P,float Dt)
{
    Carp.Advance(P,Dt);
    Clock=P.MoveTime-Fair->Opening;
    Unwrap(P);
    if(Fair->bQuitting)
    {
        Curl=FMath::Max(0.f,Curl-Dt*5.6f);
        Morsel->SetVisibility(false);
        return;
    }
    if(Clock>=Next && (Casts==0 || bQueued) && (bSent || Now<0.))
    {
        Now=0.;
        bSent=bQueued=bPicked=false;
    }
    if(Now>=0.)
    {
        const double Limit=!bPicked?Reach:!bSent?Release:Take;
        Now=FMath::Min(Now+Dt,Limit);
        Curl=FMath::SmoothStep(.113,.467,Now)*(1.-FMath::SmoothStep(Release,Release+.141,Now));
        if(!bPicked && Now>=Reach)
        {
            ++Pickups;
            if(P.Sound)P.Sound->Theatre(TEXT("Flake"),Leaf->GetComponentLocation(),.161f);
            bPicked=true;
            Morsel->SetVisibility(true);
        }
        if(bPicked && !bSent && Now>=Release)
        {
            Morsel->SetVisibility(false);
            ++Casts;
            if(Casts==1)CloseTime=Clock;
            Since=Clock;
            bSent=true;
            Prior=Dest;
            Dest=FRiverShoal::Origin+FVector(18.-Casts*8.,Side*(-77.),0.);
            Carp.Scatter(P.GetMesh()->GetComponentTransform().TransformPosition(Where),Dest,Casts);
            if(Casts==3)P.MoveDuration=P.MoveTime+6.118f;
        }
        if(Now>=Take)Now=-1.;
    }
    Mouths=Carp.Eaten-Fed;
    if(Casts==3 && Mouths>=3 && Clock-Since>1.481)bComplete=true;
}

void FRiverPool::Update(ARiverRunner& P,float Dt)
{
    const bool Here=Fair->Game==ELaneGame::Bait;
    if(!Here && (FVector::DistSquared2D(P.GetActorLocation(),FRiverShoal::Origin)<1800.*1800. || Carp.Age-Carp.Start<7.))
        Carp.Advance(P,Dt);
    Carp.Show(P,Here);
}

void FRiverPool::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    if(Now>=.0 && !Fair->bQuitting && Rhythm>=.999)
        M.Pose("Scatter",Dt,0.f,.077f,float(Now/Take));
    else M.Pose("Unfold",Dt,0.f,.213f,float(Rhythm));
    const double Look=Now>0.?FMath::SmoothStep(.683,1.149,Now):1.;
    const FVector T=P.GetActorLocation()+FVector(-53.,5.,17.);
    M.Look(FMath::Lerp(T,Dest,Look),.33f,Dt);
}

bool FRiverPool::Interested(const FResident& N) const
{
    return (N.Serial==225 || N.Serial==226) && Fair->Game==ELaneGame::Bait && !Fair->bQuitting &&
           FVector::DistSquared2D(N.Ground,Step)<482.*482.;
}

void FRiverPool::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    // One continuous rack down from the crossing hands to the pool. Further
    // casts enter the composition from above without snapping back to land.
    const double Sail=Casts>0?Clock-CloseTime:Now>=.0?Now-Release:-7.;
    const double Dive=FMath::SmoothStep(-.274,1.227,Sail);
    const double Opening=FMath::SmoothStep(.073,1.511,Clock)*(1.-FMath::SmoothStep(.177,1.374,Sail));
    const double Draw=FMath::SmoothStep(-.59,-.203,Sail)*(1.-FMath::SmoothStep(.013,.435,Sail));
    const FVector Detail=Step+FVector(-38.,-2.-9.*Draw,21.-8.*Draw);
    const FVector Close=FMath::Lerp(Step+FVector(-141.,-169.,54.),Detail+FVector(-51.-Draw*6.,-60.-Draw*14.,52.+10.*Draw),Opening);
    const FVector Look=FMath::Lerp(Step+FVector(-17.,0.,39.),Detail,Opening);
    const FVector Hand=P.GetMesh()->GetComponentTransform().TransformPosition(Where);
    const FVector Pool=FRiverShoal::Origin+FVector(8.,0.,0.);
    const double Drift=FMath::Clamp(Sail-1.19,.0,7.);
    const double Follow=FMath::SmoothStep(.082,1.644,Clock-Since);
    const double Y=.422*(FMath::Lerp(Prior.Y,Dest.Y,Follow)-Pool.Y);
    const FVector Pond=Pool+FVector(0.,FMath::Sin(Sail*.58)*8.+Y,0.);
    const FVector Bottom=Pond+FVector(82.-Drift*8.,-107.+Drift*5.,189.-Drift*9.);
    const FVector Eye=FMath::Lerp(Close,Bottom,Dive);
    const FVector Ballistic=Casts==1?Carp.Bites[((Carp.Fed-1)*7)%Carp.Kernels].Point:Hand;
    const FVector Flight=FMath::Lerp(Ballistic,Pond,FMath::SmoothStep(.673,1.081,Sail));
    const FVector Point=FMath::Lerp(Look,Flight,FMath::SmoothStep(-.267,.37,Sail));
    const double In=Fair->bQuitting?Fair->EndClock:P.MoveTime;
    const double W=FMath::SmoothStep(0.,Fair->Opening+.839,In)*
        FMath::SmoothStep(0.,Fair->bQuitting?.697:2.16,double(P.MoveDuration-P.MoveTime));
    if(W<=.00001)return;
    const FVector DefaultAim=Out.Location+Out.Rotation.Vector()*
        FMath::Max(75.,FVector::Dist(P.GetActorLocation()+FVector::UpVector*42.,Out.Location));
    // A straight line back through the embankment would cross the stone
    // coping and the actor. Bend the camera's path out over the water.
    const double Arc=4.*W*(1.-W);
    const FVector Bend(0.,-73.-95.*Dive,18.+192.*Dive);
    Out.Location=FMath::Lerp(Out.Location,Eye,W)+Bend*Arc;
    Out.Rotation=(FMath::Lerp(DefaultAim,Point,W)+FVector(0.,0.,Arc*Dive*65.)-Out.Location).Rotation();
    Out.FOV=FMath::Lerp(Out.FOV,float(53.-Opening*13.417+Dive*13.87+7.4*Draw),float(W));
}
