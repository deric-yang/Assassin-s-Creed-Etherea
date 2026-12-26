#include "RiverGarden.h"
#include "RiverDistrict.h"
#include "RiverMode.h"
#include "RiverSteel.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "RiverCopse.h"
#include "Engine/StaticMesh.h"
#include "ProceduralMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"

using namespace River;

// Swap only the non-interactive, batched ground cover. In particular,
// SM_Plantain actors in the market remain visitors of Herb() below.
// Keep the installed scenery intact if any replacement failed to load.
namespace
{
void DressTowpath(ARiverGarden* Owner)
{
    struct FDrift
    {
        const TCHAR* Name;
        FVector Pivot;
        UStaticMesh* Model=nullptr;
    };
    FDrift Drifts[]={
        {TEXT("TowNettles"),{1600.,9250.,0.}},
        {TEXT("TowSorrel"), {1600.,11100.,0.}},
        {TEXT("TowFlags"),  {1900.,13100.,0.}}
    };
    for(auto& D:Drifts)
    {
        D.Model=Asset<UStaticMesh>(FString(TEXT("Kit/SM_"))+D.Name);
        if(!D.Model)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN towpath dressing unavailable %s"),D.Name);
            return;
        }
    }

    int32 Lifted=0;
    for(TActorIterator<ARiverCopse> It(Owner->GetWorld());It;++It)
    {
        auto* Clump=Cast<UInstancedStaticMeshComponent>(It->GetRootComponent());
        if(!Clump || Clump->IsCollisionEnabled() || !Clump->GetStaticMesh())continue;
        const FName Key=Clump->GetStaticMesh()->GetFName();
        if(Key!="SM_FenGrass" && Key!="SM_Berm" && Key!="SM_Plantain")continue;
        TArray<int32> Old;
        for(int32 J=Clump->GetInstanceCount()-1;J>=0;--J)
        {
            FTransform X;
            if(!Clump->GetInstanceTransform(J,X,true))continue;
            const FVector P=X.GetTranslation();
            if(P.X>=1200. && P.X<=2200. && P.Y>=8400. && P.Y<=14100. && FMath::Abs(P.Z)<1.)
                Old.Add(J);
        }
        if(!Old.IsEmpty() && Clump->RemoveInstances(Old,true))Lifted+=Old.Num();
    }
    UMaterialInterface* Paver=Asset<UMaterialInterface>(TEXT("Surfaces/M_PilgrimStone"));
    for(const auto& D:Drifts)
    {
        auto* Bank=Movable<UStaticMeshComponent>(Owner,Owner->GetRootComponent());
        Bank->SetWorldLocation(D.Pivot);
        Bank->SetStaticMesh(D.Model);
        if(Paver)
        {
            for(int32 I=0;I<Bank->GetNumMaterials();++I)
                if(auto* M=Bank->GetMaterial(I);M && M->GetFName()=="M_Grey")Bank->SetMaterial(I,Paver);
        }
        Bank->SetCullDistance(7160.f);
        Bank->SetCastShadow(false);
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN towpath dressing %d drifts, %d static clumps replaced"),int32(UE_ARRAY_COUNT(Drifts)),Lifted);
}
}

ARiverGarden::ARiverGarden()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostUpdateWork;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Potter"));
}
void ARiverGarden::SetOut(ARiverRunner& Hero)
{
    Player=&Hero;
    if(Player->Steel.IsValid())AddTickPrerequisiteActor(Player->Steel.Get());
    TArray<AStaticMeshActor*> Crocks,Boxes;
    TArray<AActor*> Plants,Hedges;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        UStaticMesh* Mesh=Part?Part->GetStaticMesh():nullptr;
        if(!Mesh)continue;
        const FName Key=Mesh->GetFName();
        if(Key=="SM_Jars")Crocks.Add(*It);
        else if(Key=="SM_Grove0" || Key=="SM_Grove1")Hedges.Add(*It);
        else if(Key=="SM_Plantain" || Key=="SM_Willow0" || Key=="SM_Willow1" || Key=="SM_Thicket" ||
                Key=="SM_Sophora" || Key=="SM_Osier" || Key=="SM_ApricotTree" || Key=="SM_WhitePlum" || Key=="SM_GreyPine")
            Plants.Add(*It);
        else if(Key=="Cube" && !Part->IsVisible() && Part->IsCollisionEnabled())Boxes.Add(*It);
    }
    for(auto* A:Crocks)
    {
        const FTransform X=A->GetActorTransform();
        double H=X.GetScale3D().Z;
        A->SetActorHiddenInGame(true);
        A->SetActorEnableCollision(false);
        // A few of the wharf groups have no cube at all. Never remove a
        // market stall just because its footprint overlaps the goods.
        for(auto* B:Boxes)
        {
            if(!B->GetActorLocation().Equals(X.TransformPosition({0,0,27.5}),.42))continue;
            if(!B->GetActorScale3D().Equals(FVector(.844,1.04,.55)*H,.003))continue;
            B->SetActorEnableCollision(false);
            ++Cleared;
            break;
        }
        Jar(X.TransformPosition({20,20,0}),1.51*H,0);
        Jar(X.TransformPosition({-32.1,-34,0}),1.41*H,1);
        Jar(X.TransformPosition({-33,37,0}),1.07*H,2);
        Jar(X.TransformPosition({28,-45,0}),1.09*H,3);
    }
    // A small seller's stock between the western cloth loft and the tea stall.
    Jar({-2984,-388,.5},1.634,0);
    Jar({-3051,-420,.5},1.18,2);
    Jar({-2954,-457,.5},1.414,3);
    Jar({-3011,-491,.5},1.23,1);
    Herb({-2841,-374,.2},1.18);
    Plantings(Plants);
    FitMargins(Hedges);
    WestLedges();
    DressTowpath(this);
    // Warm both materials while the title is still showing. The first step
    // on the paving and the first muddy print used to force synchronous loads.
    if(!GUsingNullRHI)
    {
        auto Batch=[this](const TCHAR* Surface)
        {
            auto* Part=Movable<UProceduralMeshComponent>(this,GetRootComponent());
            Part->SetAbsolute(true,true,true);
            Part->SetWorldTransform(FTransform::Identity);
            Part->SetCastShadow(false);
            Part->SetVisibleInRayTracing(false);
            Part->SetVisibility(false);
            if(auto* Paint=Asset<UMaterialInterface>(Surface))Part->SetMaterial(0,Paint);
            else UE_LOG(LogTemp,Warning,TEXT("BIAN missing ground surface %s"),Surface);
            return Part;
        };
        Air=Batch(TEXT("Surfaces/M_Suspended"));
        Prints=Batch(TEXT("Surfaces/M_Sole"));
    }
    StockRampart();
    URiverDistrict::Open(*this,Hero);
    UE_LOG(LogTemp,Display,TEXT("BIAN garden pots=%d replaced=%d herbs=%d"),Jars,Cleared,Beds);
}
bool ARiverGarden::NearLow(const FVector& Foot,const FVector& Ahead)const
{
    for(const FTarget& T:Targets)
    {
        if(T.Gone || (T.Kind==EWork::Arsenal && T.Height>128.))continue;
        const FVector D=T.Base-Foot;
        if(FMath::Abs(D.Z)>72. || D.SizeSquared2D()>FMath::Square(241.+T.Width))continue;
        const double Along=Ahead.Dot(D);
        if(Along>5. && Along>D.Size2D()*.63)return true;
    }
    return false;
}
int32 ARiverGarden::Openings() const
{
    int32 Free=0;
    for(const auto& T:Targets)if(T.Gone && T.Kind==EWork::Jar && T.Hull.IsValid() && !T.Hull->IsCollisionEnabled())++Free;
    return Free;
}
int32 ARiverGarden::Sweep(const FTransform& A,const FTransform& B,int32 Stroke,double ReachCm)
{
    if(!Player)return 0;
    const FVector Tip(0,0,ReachCm);
    const FVector Path=B.TransformPositionNoScale(Tip)-A.TransformPositionNoScale(Tip);
    const double Travel=A.GetRotation().AngularDistance(B.GetRotation())*ReachCm+
        FVector::Distance(A.GetLocation(),B.GetLocation());
    if(Travel>321. || Travel<.024)return 0;
    const int32 Steps=FMath::Clamp(FMath::CeilToInt(Travel/5.),1,56);
    FCollisionQueryParams Query(SCENE_QUERY_STAT(EdgeTest),false,Player);
    Query.AddIgnoredActor(this);
    const FVector Push=Path.GetSafeNormal();
    int32 Result=0;
    TArray<int32,TInlineAllocator<24>> Local;
    for(int32 K=0;K<Targets.Num();K++)
    {
        const auto& T=Targets[K];
        if(!T.Gone && FVector::DistSquared2D(T.Base,B.GetLocation())<FMath::Square(138.+T.Width+Travel))Local.Add(K);
    }
    for(int I=0;I<=Steps;I++)
    {
        FTransform X;
        X.Blend(A,B,double(I)/Steps);
        const FVector Start=X.TransformPositionNoScale({0,0,10.4});
        const FVector End=X.TransformPositionNoScale(Tip);
        FHitResult Touch;
        const bool Block=GetWorld()->LineTraceSingleByChannel(Touch,Start,End,ECC_Pawn,Query);
        const FVector Edge=Block?Touch.ImpactPoint:End;
        for(int32 K:Local)
        {
            FTarget& T=Targets[K];
            if(T.Gone || FMath::Min(Start.Z,Edge.Z)>T.Base.Z+T.Height+1.6 ||
               FMath::Max(Start.Z,Edge.Z)<T.Base.Z)continue;
            if(T.Kind==EWork::Arsenal)
            {
                FVector Contact;
                if(StoreCut(T,Start,Edge,Contact)){Hit(T,Contact,Push);++Result;}
                continue;
            }
            // Clip the edge to the actual height of the vessel. The foot,
            // rounded belly and mouth use different radii.
            double Lo=0.,Hi=1.;
            const FVector Delta=Edge-Start;
            if(FMath::Abs(Delta.Z)>.001)
            {
                double U=(T.Base.Z-Start.Z)/Delta.Z,V=U+(T.Height+1.6)/Delta.Z;
                Lo=FMath::Max(0.,FMath::Min(U,V));Hi=FMath::Min(1.,FMath::Max(U,V));
            }
            if(Lo>Hi)continue;
            const FVector D=T.Base-Start;
            const double Closest=FMath::Clamp((D.X*Delta.X+D.Y*Delta.Y)/FMath::Max(.001,Delta.SizeSquared2D()),Lo,Hi);
            const FVector P=Start+Delta*Closest;
            const double Z=(P.Z-T.Base.Z)/T.Height;
            const double R=T.Width*(T.Kind==EWork::Jar?1.-.34*FMath::SmoothStep(.622,.92,Z)-.326*(1.-FMath::SmoothStep(0.,.343,Z)):1.);
            if(FVector::DistSquared2D(P,T.Base)>FMath::Square(R+1.83))continue;
            Hit(T,P,Push);
            ++Result;
        }
        if(Block && LastScuff!=Stroke && FMath::Abs(Touch.ImpactNormal.Z)<.63 && Touch.GetComponent() &&
           Touch.GetComponent()->GetCollisionObjectType()==ECC_WorldStatic)
        {
            LastScuff=Stroke;
            Scar(Touch,Push);
            ++Result;
        }
    }
    return Result;
}
void ARiverGarden::Hit(FTarget& T,FVector At,FVector Kick)
{
    if(T.Hull.IsValid())T.Hull->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    if(T.Model.IsValid())T.Model->SetActorHiddenInGame(true);
    if(T.Skin.IsValid())T.Skin->SetVisibility(false);
    T.Gone=true;
    if(T.Kind==EWork::Arsenal){ScatterStore(T,At,Kick);return;}
    if(T.Kind==EWork::Jar)
    {
        FHandwork H;
        Kiln(H,T,true,Kick);
        ++Smashed;
        if(Player->Sound && Reverb<=0.f)Player->Sound->Theatre("Porcelain",At,.762f);
        Reverb=.074f;
        Loosen(At,Kick,T.Base.Z,0xb48b65,false,false,13);
        for(int I=0;I<7;I++)Mist(At+Seed.VRand()*14.,Kick*57.+Seed.VRand()*55.,Seed.FRandRange(11,26),Seed.FRandRange(.32,.76),0xc69c7b,.27);
    }
    else
    {
        ++Pruned;
        if(Player->Sound && Split<=0.f)Player->Sound->Theatre("Shear",At,.68f);
        Split=.083f;
        Loosen(At,Kick,T.Base.Z,0x78803e,false,true,31);
    }
}
// These two batches contain only identically wound quads. Keep the
// material bound, even when the number of particles changes.
void ARiverGarden::DrawCards(UProceduralMeshComponent* Part,const FHandwork& Batch)
{
    if(!Part)return;
    if(Batch.P.IsEmpty()){Part->SetVisibility(false);return;}
    const TArray<FVector2D> Empty;
    const TArray<FProcMeshTangent> Basis;
    const auto* Section=Part->GetProcMeshSection(0);
    if(Section && Section->ProcVertexBuffer.Num()==Batch.P.Num())
        Part->UpdateMeshSection_LinearColor(0,Batch.P,Batch.N,Batch.Properties,Batch.Grain,Empty,Empty,Batch.Tints,Basis,false);
    else
        Part->CreateMeshSection_LinearColor(0,Batch.P,Batch.Faces,Batch.N,Batch.Properties,Batch.Grain,Empty,Empty,Batch.Tints,Basis,false,false);
    if(!Part->IsVisible())Part->SetVisibility(true);
}
void ARiverGarden::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Player || Player->bMap || Player->bHelp || Player->bQuitConfirm)return;
    Reverb-=Dt;Split-=Dt;
    TrackAge+=Dt;
    if(!Tracks.IsEmpty() || (Prints && Prints->IsVisible()))RainOnTracks(FMath::Min(.1f,Dt));
    if(!Bits.IsEmpty() || OldCount>0)UpdateChips(FMath::Min(.1f,Dt));
    if(!Puffs.IsEmpty() || (Air && Air->IsVisible()))UpdateDust(FMath::Min(.1f,Dt));
}
