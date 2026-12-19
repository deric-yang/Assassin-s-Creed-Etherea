#include "RiverLights.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"

// The top sockets and the two bodies are placed in the same plan as Blender.
// Derive the bridle in local space, so the fish do not slide off their lines.
void ARiverLights::Rig()
{
    TArray<UStaticMeshComponent*> Hangers;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        UStaticMeshComponent* C=It->GetStaticMeshComponent();
        if(It->ActorHasTag("Garden_ShadowStand"))Shadows.Build(*this,C->GetComponentTransform());
        if(It->ActorHasTag("Garden_FishHanger"))Hangers.Add(C);
        const bool Red=It->ActorHasTag("Garden_CopperCarp");
        if(Red || It->ActorHasTag("Garden_ReedCarp"))
        {
            FLanternLine L;
            L.Side=Red?-1.:1.;
            L.Fish=C;
            L.Rest=C->GetComponentRotation();
            Carp.Add(L);
        }
    }
    if(Carp.Num()==0)return;
    int32 Tied=0;
    FVector Center=FVector::ZeroVector;
    for(FLanternLine& L:Carp)
    {
        const FTransform Fish=L.Fish->GetComponentTransform();
        const FVector K=Fish.TransformPosition(FVector(0.,0.,64.7));
        for(UStaticMeshComponent* C:Hangers)
        {
            if(FVector::Distance(C->GetComponentLocation(),K)>.91)continue;
            L.Hanger=C;
            L.Top=C->GetComponentTransform().TransformPosition(FVector(0.,0.,100.));
            L.Length=FVector::Distance(K,L.Top);
            L.Bridle=Fish.GetScale3D()*FVector(0,0,64.7);
            Center+=Fish.GetLocation();
            Tied++;
            break;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN Fish lanterns %d of %d tied"),Tied,Carp.Num());
    if(!Tied)return;
    Jewel=NewObject<UPointLightComponent>(this);
    AddInstanceComponent(Jewel);
    Jewel->SetupAttachment(RootComponent);
    Jewel->SetMobility(EComponentMobility::Movable);
    Jewel->SetCastShadows(false);
    Jewel->SetRelativeLocation(Center/Tied+FVector(-31,0,-38));
    Jewel->SetIntensityUnits(ELightUnits::Lumens);
    Jewel->SetAttenuationRadius(467);
    Jewel->SetLightColor(FLinearColor(1,.484f,.135f));
    Jewel->SetIntensity(48);
    Jewel->RegisterComponent();
    Sway();
}

void ARiverLights::DrumRoll()
{
    LastRoll=Clock;
    ++Encores;
}

void ARiverLights::Sway()
{
    if(!Jewel)return;
    // A short regular pull on the lines and a longer salute to a perfect round.
    const double Since=Clock-LastRoll;
    const bool Win=Since<13.;
    const double T=Win?Since:FMath::Fmod(Clock+1.,28.);
    const double Salute=FMath::SmoothStep(0.,1.21,T)*(1.-FMath::SmoothStep(Win?10.75:4.19,Win?13.:6.,T));
    const double Beat=Win?3.47:2.623;
    const double Spark=Salute*(.604+.396*FMath::Square(FMath::Sin(Beat*T)));
    Jewel->SetIntensity(63+float((Win?642:302)*Spark+13.*FMath::Cos(Clock*2.351)));
    for(const FLanternLine& L:Carp)
    {
        auto* Fish=L.Fish.Get();
        auto* Hanger=L.Hanger.Get();
        if(!Fish || !Hanger)continue;
        const double S=L.Side;
        const double Wave=FMath::Sin(Beat*T+S*1.46);
        const double Pull=Salute*(.5+.5*Wave);
        const double Wind=FMath::Sin(1.479*Clock-.721*S);
        const double Twist=2.64*FMath::Cos(1.152*Clock+.513*S);
        const double Length=L.Length*(1.-.119*Pull);
        const FVector North=FVector(.049*Wind+.044*Pull,.021*S*Wind-.027*Pull*S,1.).GetSafeNormal();
        const FVector Hook=L.Top-Length*North;
        const FRotator Turn=L.Rest+FRotator(.944*Wind-3.078*Salute*Wave, Twist+Pull*4.*S,2.919*Wind+Pull*6.3*S);
        const FVector Pivot=Hook-Turn.RotateVector(L.Bridle);
        Hanger->SetWorldLocationAndRotation(Hook,FQuat::FindBetweenNormals(FVector::UpVector,North));
        Hanger->SetWorldScale3D(FVector(1.,1.,.01*Length));
        Fish->SetWorldLocationAndRotation(Pivot,Turn);
        MaxDraw=FMath::Max(MaxDraw,L.Length-Length);
        const FVector K=Fish->GetComponentTransform().TransformPosition(FVector(0,0,64.7));
        const FVector Upper=Hanger->GetComponentTransform().TransformPosition(FVector(0,0,100.));
        MaxKnotError=FMath::Max3(MaxKnotError,FVector::Distance(K,Hanger->GetComponentLocation()),FVector::Distance(Upper,L.Top));
    }
}
