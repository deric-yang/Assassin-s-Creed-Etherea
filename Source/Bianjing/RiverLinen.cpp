#include "RiverFengle.h"
#include "RiverAssets.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "Animation/AnimSequence.h"
#include "ProceduralMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"

// All drops and rings share one transient draw on the seated actor. The
// sample clock is the clip clock. Skipping the scene leaves no latent timer,
// emitter, buoyancy tick, physics body or ballistics simulation in the city.
struct FFengleSplash
{
    static constexpr int32 Pearls=28,Sides=18,Impacts=10;
    static constexpr double Surface=88.27;
    TWeakObjectPtr<UProceduralMeshComponent> Mesh;
    TArray<FVector> P,N;
    TArray<FProcMeshTangent> Basis;
    TArray<FVector2D> UV;
    TArray<int32> Tri;
    bool Created=false;

    void Prepare(ARiverEaves& H,USkeletalMeshComponent& Body)
    {
        auto* PearlsMat=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_PoolPearl"));
        if(!PearlsMat)return;
        auto* C=River::Movable<UProceduralMeshComponent>(&H,&Body);
        C->SetCastShadow(false);
        C->SetMaterial(0,PearlsMat);
        C->SetVisibility(false);
        Mesh=C;
        // Crossed ribbons in two meridians. A third ribbon is a broken
        // circle on the water surface for each principal splash.
        const int32 Total=(Pearls*2*3+Impacts*(Sides+1))*3;
        P.Init(FVector::ZeroVector,Total);
        N.Init(FVector::UpVector,Total);
        Basis.Init(FProcMeshTangent(FVector::ForwardVector,false),Total);
        UV.SetNum(Total);
        int32 I=0;
        auto Ribbons=[&](int32 Count,int32 Steps)
        {
            for(int32 K=0;K<Count;++K)
                for(int32 J=0;J<=Steps;++J,I+=3)
                    if(J)for(int32 V=I;V<I+2;++V)Tri.Append({V-3,V-2,V,V-2,V+1,V});
        };
        Ribbons(Pearls*2,2);
        Ribbons(Impacts,Sides);
        check(I==Total);
    }

    static FVector Palm(double S,double T)
    {
        // Match the pad paths in linen_wash.Wash at the instant each
        // pearl leaves the fingers. Centimetres in UE component space.
        auto Hold=[T](double On,double Up,double Down,double Off)
        {return FMath::SmoothStep(On,Up,T)*(1.-FMath::SmoothStep(Down,Off,T));};
        const double Scoop=Hold(2.83,4.711,8.144,10.573);
        const double Rise=Hold(5.119+.072*S,6.469+.065*S,7.475+.084*S,9.219+.24*S);
        const double Dab=Hold(6.46,6.998,7.302,8.135);
        const double Theta=T*UE_DOUBLE_PI*3./7.;
        return FVector(S*(33.9-25.4*Scoop-.9*Rise+(.3+4.2*Rise)*(Scoop-Rise)+.6*Dab+.5*FMath::Cos(Theta)),
            28.4+18.7*Scoop-16.6*Rise-1.9*Dab+(2.315-1.385*S)*Rise+S*.9*FMath::Sin(Theta),
            81.9+.8*Scoop+26.6*Rise+3.1*Dab+1.2*FMath::Sin(Theta));
    }

    void Pour(double Time)
    {
        auto* C=Mesh.Get();
        if(!C)return;
        if(Time<5.388 || Time>=10.31)
        {
            if(C->IsVisible())C->SetVisibility(false);
            return;
        }
        int32 Idx=0;
        auto Row=[&](FVector Middle,FVector Half,double Alpha)
        {
            for(int32 Side=-1;Side<=1;++Side,++Idx)
            {
                UV[Idx]=FVector2D(.5+.5*Side,Alpha);
                P[Idx]=Middle+Half*Side;
            }
        };
        for(int32 K=0;K<Pearls;++K)
        {
            const int32 J=K/2;
            const double S=K%2?-1.:1.;
            const double At=5.714+.21*J+S*.032+.065*FMath::Sin(K*1.32);
            const double T=FMath::Clamp(Time-At,0.,.35);
            auto A=Palm(S,At);
            A.X+=S*(-1.16+1.55*FMath::Sin(3.4*K));
            A.Y+=1.227*FMath::Sin(2.047*K);
            const FVector V(S*FMath::Cos(K*3.4)*7.,3.6+7.8*FMath::Cos(K*2.425),2.+12.*FMath::Cos(K*4.708));
            auto M=A+V*T;
            M.Z-=490.*T*T;
            const bool Active=Time>=At && M.Z>Surface && T<.34;
            M.Z=FMath::Max(M.Z,Surface);
            const double R=Active?.32+.113*FMath::Cos(2.51*K):0.;
            const auto End=FVector(0,0,R*(2.+32.*T));
            for(int32 B=0;B<2;++B)
            {
                const FVector Half=B?FVector(R,0,0):FVector(0,R,0);
                Row(M-End,Half*.054,.0);
                Row(M,Half,Active?.864:0.);
                Row(M+End,Half*.042,.0);
            }
        }
        for(int32 K=0;K<Impacts;++K)
        {
            const int32 J=K/2;
            const double S=K%2?-1.:1.;
            const double At=J==0?5.56+S*.046:J==4?8.856+S*.171:5.74+J*.678+S*.13;
            const double Age=FMath::Clamp((Time-At)/1.24,0.,1.);
            auto Origin=Palm(S,At-.104);
            Origin.Z=Surface+.07*FMath::Sin(double(K));
            const double R=1.+Age*(J==0 || J==4?29.1:15.5);
            const double Alpha=(.28+.137*FMath::Cos(2.315*K))*(1.-Age)*FMath::SmoothStep(0.,.078,Age);
            for(int32 V=0;V<=Sides;++V)
            {
                const double Angle=2.*UE_DOUBLE_PI*V/Sides;
                const FVector D(FMath::Cos(Angle),FMath::Sin(Angle),0.);
                const double Pulse=FMath::Cos(Angle*3.+K+Age*7.);
                Row(Origin+D*R*(1.+.039*Pulse),D*(.659+.274*Age),Alpha*(1.+.667*Pulse));
            }
        }
        check(Idx==P.Num());
        if(Created)C->UpdateMeshSection(0,P,N,UV,TArray<FColor>(),Basis);
        else C->CreateMeshSection(0,P,Tri,N,UV,TArray<FColor>(),Basis,false);
        Created=true;
        C->SetVisibility(true);
    }
};

// A short loan from the towel counter. Neither the journal nor the player's
// animation instance is swapped. The shirt follows the live courier skeleton.
// A second component using the same mesh can sit on the bench during the
// bath cut. It is never the controlling pawn and has no overlap or collision.
struct FFengleLinen
{
    const FSoftObjectPath Shirt=FSoftObjectPath(TEXT("/Game/River/People/LotusHeron/SK_LotusHeron.SK_LotusHeron"));
    const FSoftObjectPath Clip=FSoftObjectPath(TEXT("/Game/River/People/LotusHeron/LotusHeronWash.LotusHeronWash"));
    TSharedPtr<FStreamableHandle> Stream;
    TWeakObjectPtr<USkeletalMeshComponent> Worn,Seat;
    TWeakObjectPtr<UAnimSequence> Gesture;
    FFengleSplash Splash;
    bool Tried=false;
    float Away=0.f;

    FFengleLinen()
    {
        TArray<FSoftObjectPath> Queue{Shirt,Clip};
        Stream=UAssetManager::GetStreamableManager().RequestAsyncLoad(Queue,FStreamableDelegateWithHandle(),
            FStreamableManager::AsyncLoadHighPriority);
    }

    void Open(ARiverEaves& H,ARiverRunner& P)
    {
        if(Tried || (Stream && !Stream->HasLoadCompleted()))return;
        Tried=true;
        auto* Live=P.GetMesh();
        auto* Mesh=Cast<USkeletalMesh>(Shirt.ResolveObject());
        auto* Take=Cast<UAnimSequence>(Clip.ResolveObject());
        if(!Mesh || !Live || !Live->GetSkeletalMeshAsset() ||
            Live->GetSkeletalMeshAsset()->GetSkeleton()!=Mesh->GetSkeleton())
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missing compatible LotusHeron"));
            return;
        }
        auto* ShirtBody=River::Movable<USkeletalMeshComponent>(&P,Live);
        ShirtBody->SetVisibility(false);
        ShirtBody->SetSkeletalMeshAsset(Mesh);
        ShirtBody->SetLeaderPoseComponent(Live);
        ShirtBody->SetLightingChannels(true,true,false);
        ShirtBody->SetBoundsScale(1.24f);
        ShirtBody->SetCastShadow(true);
        Worn=ShirtBody;
        if(!Take || Take->GetSkeleton()!=Mesh->GetSkeleton())
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missing compatible LotusHeronWash"));
            return;
        }
        Gesture=Take;
        auto* Rest=River::Movable<USkeletalMeshComponent>(&H,H.GetRootComponent());
        Rest->SetVisibility(false);
        Rest->SetSkeletalMeshAsset(Mesh);
        Rest->SetLightingChannels(true,true,false);
        Rest->SetBoundsScale(1.24f);
        Rest->SetCastShadow(true);
        Rest->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        Rest->SetAnimation(Take);
        Rest->SetComponentTickEnabled(false);
        Rest->AddTickPrerequisiteActor(&H);
        Splash.Prepare(H,*Rest);
        Seat=Rest;
        Stream.Reset();
    }

    static void RestEyes(USkeletalMeshComponent* Body,float T)
    {
        // Close before the palms arrive. A slower blink at the end
        // settles into the recline. CPD values are in face chart units.
        const float Wet=FMath::SmoothStep(5.81f,6.064f,T)*(1.f-FMath::SmoothStep(8.347f,8.813f,T));
        const float Ease=FMath::SmoothStep(10.71f,11.102f,T)*(1.f-FMath::SmoothStep(12.505f,13.18f,T));
        static const FName Blink(TEXT("Blink"));
        Body->SetMorphTarget(Blink,Wet+Ease);
        Body->SetCustomPrimitiveDataFloat(0,-.177f+.691f*FMath::Sin(.97f*T));
        Body->SetCustomPrimitiveDataFloat(1,1.34f*(1.f-FMath::SmoothStep(9.42f,10.453f,T))-.32f);
    }

    void Soak(bool Any,bool Blossom,float Time)
    {
        auto* Rest=Seat.Get();
        if(!Rest || !Gesture.IsValid())return;
        if(Any!=Rest->IsVisible())
        {
            Rest->SetVisibility(Any);
            Rest->SetComponentTickEnabled(Any);
        }
        if(!Any){Splash.Pour(-1.);return;}
        const FVector Position=Blossom?FVector(9983.7,-12446.8,2052.):FVector(10478.4,-13533.,2052.);
        Rest->SetWorldLocationAndRotation(Position,FRotator(0.,Blossom?-191.:66.,0.));
        const float T=FMath::Clamp(Time-.45f,0.f,Gesture->GetPlayLength());
        Rest->SetPosition(T,false);
        RestEyes(Rest,T);
        Splash.Pour(T);
    }

    void Return()
    {
        if(auto* Live=Worn.Get())Live->DestroyComponent();
        if(auto* Spray=Splash.Mesh.Get())Spray->DestroyComponent();
        if(auto* Rest=Seat.Get())Rest->DestroyComponent();
        Stream.Reset();
    }
};

USkeletalMeshComponent* FRiverFengle::Cover() const
{
    return Linen?Linen->Worn.Get():nullptr;
}

bool FRiverFengle::InLinen() const
{
    auto* C=Cover();
    return C && C->IsVisible();
}

bool FRiverFengle::InWater() const
{
    return Linen && Linen->Seat.IsValid() && Linen->Seat->IsVisible();
}

void FRiverFengle::TryLinen(ARiverEaves& H,float Dt)
{
    auto& P=*H.Player;
    if(!P.bHeron || !FApp::CanEverRender())return;
    auto At=P.GetActorLocation();
    At.Y+=13460.;
    At.Z-=92.15;
    const bool Loft=At.X>7100. && At.X<10671. && FMath::Abs(At.Y)<1140. && At.Z>2029. && At.Z<2306.;
    const bool Close=At.X>6540. && At.X<11800. && FMath::Abs(At.Y)<2100. && At.Z>1602. && At.Z<2620.;
    if(!Loft && !Bath())bTowel=false;
    if(!Linen && Close)Linen=MakeShared<FFengleLinen>();
    if(!Linen)return;
    if(!Close && !Bath())
    {
        Linen->Away+=Dt;
        if(Linen->Away>23.f)
        {
            Linen->Return();
            Linen.Reset();
            return;
        }
    }
    else
    {
        Linen->Away=0.f;
        Linen->Open(H,P);
    }
    // Even a visitor who missed the counter at the opposite stair can
    // borrow a clean set at the shoe rack. Return it at either exit.
    if(Loft && At.X>10315. && At.X<10536. && At.Y> -395. && At.Y<596.)bTowel=true;
    if(auto* C=Cover())
    {
        const bool Visible=bTowel && Loft && !P.IsHidden();
        if(Visible!=C->IsVisible())C->SetVisibility(Visible);
    }
    Linen->Soak(Curtain() && Bath() && Elapsed>3.68f && Length-Elapsed>.418f,
        Scene==EScene::Flower,Elapsed);
}
