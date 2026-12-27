#include "RiverFengle.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"

// Two cut lengths of the same brocade. The lower hem responds to a pulled
// cord a little later than the rings. No world cloth tick or physics bodies.
// All dimensions below are centimetres in the open space behind the original
// valance, in front of the bedding and out of reach of the guest's stool.
struct FFengleScreen
{
    static constexpr int32 Folds=48,Rows=14,Stride=Folds+1,Side=(Rows+1)*Stride;
    TWeakObjectPtr<UProceduralMeshComponent> Cloth;
    TWeakObjectPtr<UPointLightComponent> Lamp;
    TArray<FVector> P,N;
    TArray<FProcMeshTangent> Basis;
    TArray<FVector2D> UV;
    TArray<int32> Tri;
    bool bMade=false;

    explicit FFengleScreen(ARiverEaves& H)
    {
        auto* Silk=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_TwoCurtains"));
        if(!Silk)return;
        Silk->SetForceMipLevelsToBeResident(false,false,25.f);
        auto* C=River::Movable<UProceduralMeshComponent>(&H,H.GetRootComponent());
        C->SetCastShadow(false);
        C->SetMaterial(0,Silk);
        C->SetVisibility(false);
        Cloth=C;
        auto* L=NewObject<UPointLightComponent>(&H);
        H.AddInstanceComponent(L);
        L->SetupAttachment(H.GetRootComponent());
        L->SetMobility(EComponentMobility::Movable);
        L->SetCastShadows(false);
        L->SetIntensityUnits(ELightUnits::Lumens);
        L->SetAttenuationRadius(318.f);
        L->SetSourceRadius(22.f);
        L->SetIndirectLightingIntensity(0.f);
        L->SetVolumetricScatteringIntensity(0.f);
        L->SetVisibility(false);
        L->RegisterComponent();
        Lamp=L;
        P.SetNumUninitialized(Side*2);
        N.SetNumUninitialized(P.Num());
        UV.SetNumUninitialized(P.Num());
        Basis.SetNum(P.Num());
        Tri.Reserve(Folds*Rows*12);
        for(int32 K=0;K<2;++K)
            for(int32 I=0;I<Rows;++I)
                for(int32 J=0;J<Folds;++J)
                {
                    const int32 V=K*Side+Stride*I+J;
                    // Columns run left to right. Rows start at the rail.
                    Tri.Append({V,V+1,V+Stride,V+Stride,V+1,V+Stride+1});
                }
    }

    void Pull(bool bPear,double Time,float Level)
    {
        auto* C=Cloth.Get();
        auto* L=Lamp.Get();
        if(!C || !L)return;
        const bool Dawn=Time>5.;
        // Pull across the rectangular bed. Unroll down the moon gate.
        // Reopen in sunlight, from opposite ends of the slot.
        const FVector Rail=bPear?FVector(10138.9,-11227.,1823.7):FVector(11258.5,-11145.3,1853.6);
        C->SetWorldLocation(Rail);
        const double Width=bPear?92.:111.9;
        const double Height=bPear?152.3:177.1;
        for(int32 K=0;K<2;++K)
        {
            const double S=K==0?-1.:1.;
            const double Delay=K*.13;
            for(int32 I=0;I<=Rows;++I)
            {
                const double T=double(I)/Rows;
                const double Lag=Time-Delay-T*T*.228;
                const double Shut=FMath::SmoothStep(.962,2.762,Lag)*(1.-FMath::SmoothStep(8.27,10.686,Lag));
                const double Fall=FMath::SmoothStep(1.009,3.041,Lag)*(1.-FMath::SmoothStep(8.08,10.392,Lag));
                const double Flow=4.*Shut*(1.-Shut);
                for(int32 J=0;J<=Folds;++J)
                {
                    const double U=double(J)/Folds;
                    const double Edge=K==0?U:1.-U;
                    const int32 V=K*Side+I*Stride+J;
                    const double Ripple=FMath::Sin(12.*UE_DOUBLE_PI*U+T*.71+T*Flow*1.22+Time*.042);
                    const double Pleat=FMath::Sin(18.*UE_DOUBLE_PI*T+.425*U+Flow);
                    const double Flutter=FMath::Sin(Time*5.62+U*2.7+K*2.3-2.1*T);
                    const double Reach=bPear?FMath::Lerp(13.6+7.*T,Width+1.1,Shut):Width+.44;
                    const double X=S*(Width-Reach*Edge);
                    const double Y=K*1.33+T*(.21+Flow*3.1)*Flutter+
                        (bPear?(4.2-Shut*1.28)*Ripple:(2.52*Ripple-1.624*(1.-Fall)*Pleat));
                    const double Depth=bPear?Height:FMath::Lerp(13.5,Height,Fall);
                    const double Z=-T*(Depth+1.17*Ripple+Flow*(3.2*Flutter-5.2));
                    P[V]=FVector(X,Y,Z);
                    UV[V]=FVector2D((bPear?0.:.5)+.0035+.2465*(K+U),.006+.988*T);
                }
            }
        }
        for(int32 K=0;K<2;++K)
            for(int32 I=0;I<=Rows;++I)
                for(int32 J=0;J<=Folds;++J)
                {
                    const int32 V=K*Side+Stride*I+J;
                    const auto X=(P[V+(J<Folds)]-P[V-(J>0)]).GetSafeNormal();
                    const auto Down=P[V+Stride*(I<Rows)]-P[V-Stride*(I>0)];
                    N[V]=(Down^X).GetSafeNormal();
                    Basis[V]=FProcMeshTangent(X,true);
                }
        if(!bMade)C->CreateMeshSection(0,P,Tri,N,UV,TArray<FColor>(),Basis,false);
        else C->UpdateMeshSection(0,P,N,UV,TArray<FColor>(),Basis);
        bMade=true;
        C->SetVisibility(true);
        // A single accent under the eaves changes from wick light to the
        // morning light from the door. The lamp pool also lowers the room.
        L->SetWorldLocation(Rail+(Dawn?FVector(61.,-197.,33.):FVector(73.,-89.,-55.)));
        L->SetLightColor(Dawn?FLinearColor(.661f,.793f,1.f):FLinearColor(1.f,.469f,.189f));
        const float Jitter=1.f+.047f*FMath::Sin(float(Time)*13.f)+.022f*FMath::Sin(float(Time)*21.f);
        L->SetIntensity(Dawn?329.f:223.f*Level*Jitter);
        L->SetVisibility(true);
    }
};

float FRiverFengle::Wick() const
{
    if(!Night() || !Curtain())return 1.f;
    // Never affect a neighbouring window, even when a wick is reused.
    const float Extinguish=Scene==EScene::Rose?2.014f:2.976f;
    return 1.f-.97f*FMath::SmoothStep(Extinguish,Extinguish+.774f,Elapsed)*
        (1.f-FMath::SmoothStep(6.f,7.32f,Elapsed));
}

void FRiverFengle::PrepareBed(ARiverEaves& H)
{
    if(FApp::CanEverRender() && !Screen)Screen=MakeShared<FFengleScreen>(H);
}

void FRiverFengle::Bed(ARiverEaves& H)
{
    if(!FApp::CanEverRender())return;
    if(!Screen)Screen=MakeShared<FFengleScreen>(H);
    Screen->Pull(Scene==EScene::Pear,Elapsed,Wick());
}

void FRiverFengle::HideBed()
{
    if(!Screen)return;
    if(auto* C=Screen->Cloth.Get())C->SetVisibility(false);
    if(auto* L=Screen->Lamp.Get())L->SetVisibility(false);
}

bool FRiverFengle::Hanging() const
{
    return Screen && Screen->Cloth.IsValid() && Screen->Cloth->IsVisible() &&
        Screen->Lamp.IsValid() && Screen->Lamp->IsVisible() && Screen->bMade;
}
