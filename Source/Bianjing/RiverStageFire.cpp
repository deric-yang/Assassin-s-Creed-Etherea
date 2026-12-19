#include "RiverRevels.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"

namespace
{
    constexpr int32 Seeds=176;
    UPointLightComponent* MakeGlow(ARiverCrowd* Owner,float Radius,float Source,bool bShadow)
    {
        auto* L=NewObject<UPointLightComponent>(Owner);
        Owner->AddInstanceComponent(L);
        L->SetupAttachment(Owner->GetRootComponent());
        L->SetMobility(EComponentMobility::Movable);
        L->SetIntensityUnits(ELightUnits::Lumens);
        L->SetIntensity(0.f);
        L->SetAttenuationRadius(Radius);
        L->SetSourceRadius(Source);
        L->SetSoftSourceRadius(Source*1.25f);
        L->SetCastShadows(bShadow);
        L->SetLightColor(FLinearColor(1.f,.156f,.024f));
        L->SetVolumetricScatteringIntensity(.82f);
        L->SetVisibility(false);
        L->RegisterComponent();
        return L;
    }
}
void URiverRevels::Kindle()
{
    auto* Plume=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_PeonyFlare"));
    auto* Dust=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_PeonySpark"));
    auto* Sphere=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    if(!Plume || !Sphere || !Dust){bComplete=false;return;}
    Volume=River::Movable<UStaticMeshComponent>(Crowd,Crowd->GetRootComponent());
    Volume->SetStaticMesh(Sphere);
    Volume->SetCastShadow(false);
    Volume->SetVisibility(false);
    Volume->SetTranslucentSortPriority(2);
    Ember=Volume->CreateDynamicMaterialInstance(0,Plume);
    Core=MakeGlow(Crowd,842,77,true);
    Bounce=MakeGlow(Crowd,852,86,false);
    Sparks=River::Movable<UProceduralMeshComponent>(Crowd,Crowd->GetRootComponent());
    Sparks->SetCastShadow(false);
    Sparks->SetVisibility(false);
    Sparks->SetTranslucentSortPriority(3);
    TArray<int32> Tri;
    for(int32 I=0;I<Seeds;++I)
    {
        int32 K=4*I;
        Tri.Append({K,K+1,K+2,K+2,K+3,K});
        SparkUV.Append({FVector2D(0,0),FVector2D(0,1),FVector2D(1,1),FVector2D(1,0)});
    }
    SparkPos.SetNumZeroed(4*Seeds);
    SparkTint.SetNumZeroed(4*Seeds);
    SparkNorm.Init(FVector::UpVector,4*Seeds);
    TArray<FProcMeshTangent> Tangents;
    Sparks->CreateMeshSection_LinearColor(0,SparkPos,Tri,SparkNorm,SparkUV,SparkTint,Tangents,false);
    Sparks->SetMaterial(0,Dust);
}

void URiverRevels::Fire(float Dt)
{
    if(!Ember || !Volume || !Sparks)return;
    // Read the same marked event in each take, keeping the last direction
    // fixed once the opening movement is over so the haze can rise away.
    const float Age=FMath::Fmod(Time+8.f-160.f/30.f,8.f);
    const int32 Verse=FMath::FloorToInt(FMath::Fmod(Time+40.f-160.f/30.f,40.f)/8.f);
    const float Force=Verse==4?4.28f:(Verse%2?3.47f:2.991f);
    const auto& A=Acts.FindChecked(138);
    const FTransform Jet=A.Sample(0,160.f+30*FMath::Min(Age,1.26f))*A.Origin;
    const auto Origin=Jet.GetLocation();
    const float Seed=Verse*2.781f+1.943f;
    const bool bLit=bVisible && Age<3.86f && FVector::DistSquared(Eye,Origin)<6650.*6650.;
    if(Volume->IsVisible()!=bLit)
    {
        Volume->SetVisibility(bLit);
        Sparks->SetVisibility(bLit);
        Core->SetVisibility(bLit);
        Bounce->SetVisibility(bLit);
    }
    if(!bLit)return;
    const auto Axis=Jet.GetUnitAxis(EAxis::X);
    const auto Pivot=Origin+Axis*(59.*Force)+FVector(0,0,31);
    Volume->SetWorldLocation(Pivot);
    Volume->SetWorldScale3D(FVector(1.57*Force));
    Ember->SetVectorParameterValue(TEXT("SourcePoint"),FLinearColor(Origin.X,Origin.Y,Origin.Z));
    Ember->SetVectorParameterValue(TEXT("Heading"),FLinearColor(Axis.X,Axis.Y,Axis.Z));
    Ember->SetScalarParameterValue(TEXT("Age"),Age);
    Ember->SetScalarParameterValue(TEXT("Reach"),Force);
    Ember->SetScalarParameterValue(TEXT("Salt"),Seed);
    const float Rise=FMath::SmoothStep(.0f,.197f,Age)*(1.f-FMath::SmoothStep(.911f,1.738f,Age));
    const float Flicker=.921f+.071f*FMath::Sin(Age*33.67f)+.135f*FMath::Cos(Age*16.73f+Seed);
    Core->SetWorldLocation(Origin+Axis*FMath::Clamp(Age*462.f,112.f,Force*48.f));
    Bounce->SetWorldLocation(Origin+Axis*FMath::Clamp(Age*553.f,169.f,Force*86.f));
    Core->SetIntensity(359.f*Force*Rise*Flicker);
    Bounce->SetIntensity(260.f*Force*Rise*Flicker);
    Bounce->SetLightColor(FLinearColor(1.f,.124f+.129f*Rise,.012f+.017f*Rise));
    LooseSparks(Age,Force,Seed);
}

void URiverRevels::LooseSparks(float Age,float Size,float Seed)
{
    const auto& A=Acts.FindChecked(138);
    FRandomStream Rand(76211+FMath::RoundToInt(Seed*73.f));
    for(int32 I=0;I<Seeds;I++)
    {
        const float Start=Rand.FRandRange(0.f,1.224f);
        const double Lifespan=Rand.FRandRange(.46f,2.19f);
        const double Power=Rand.FRandRange(1.283f,2.748f);
        const double Width=Rand.FRandRange(.624f,1.471f);
        const double Length=Rand.FRandRange(.291f,.721f);
        const double Curl=Rand.FRandRange(-1.f,1.f);
        const auto V=Rand.VRand();
        const double t=Age-Start;
        const int32 K=I*4;
        if(t<0 || t>Lifespan)
        {
            for(int32 J=0;J<4;J++)SparkPos[K+J]=A.Origin.GetLocation();
            continue;
        }
        const auto F=A.Sample(0,160.f+Start*30.f)*A.Origin;
        const auto Velocity=F.GetUnitAxis(EAxis::X)*Power*Size*100.+V*(127.+81.*Curl);
        // Closed form linear-drag approximation, with a slow updraught
        // and a stronger horizontal gust at the upper edge of the canopy.
        auto At=[&](double q)
        {
            const double travel=(1.-FMath::Exp(-1.863*q))/1.863;
            return F.GetLocation()+Velocity*travel+FVector((29.+11.*Curl)*q*q,
                12.*(FMath::Sin(q*6.+Seed+I)-FMath::Sin(Seed+I)),(46.+41.*Curl)*(q-travel)-42.*q*q);
        };
        const FVector Pt=At(t);
        const FVector Streak=(At(t+.016)-At(t-.016))*Length;
        const FVector Side=FVector::CrossProduct(Eye-Pt,Streak).GetSafeNormal()*Width;
        SparkPos[K]=Pt-Streak-Side;
        SparkPos[K+1]=Pt+Streak-Side;
        SparkPos[K+2]=Pt+Streak+Side;
        SparkPos[K+3]=Pt-Streak+Side;
        const float Life=(1.-t/Lifespan)*FMath::Min(1.,t*26.);
        const FLinearColor Hue(Life,Life*(.19f+.391f*Life),Life*.043f,1.f);
        for(int32 J=0;J<4;J++)SparkTint[K+J]=Hue;
    }
    TArray<FProcMeshTangent> Tangents;
    Sparks->UpdateMeshSection_LinearColor(0,SparkPos,SparkNorm,SparkUV,SparkTint,Tangents);
}
