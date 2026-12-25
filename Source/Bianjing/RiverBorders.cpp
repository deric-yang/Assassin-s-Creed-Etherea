#include "RiverGarden.h"
#include "RiverLoam.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Engine/StaticMeshActor.h"
#include "Components/InstancedStaticMeshComponent.h"

using namespace River;

namespace
{
FVector Radial(double A){return {FMath::Cos(A),FMath::Sin(A),0.};}
void GroundRing(FHandwork& H,double R,double Top,int32 Sides)
{
    const FFinish Earth(0x53422e,0,.94f),Brick(0x666158,0,.73f);
    const FVector Z=FVector::UpVector;
    H.Rod(-Z*2.,Z*(Top-1.),R-3.,R-2.4,Earth,Sides);
    for(int32 I=0;I<Sides;I++)
    {
        const double A=2.*UE_DOUBLE_PI*I/Sides,B=2.*UE_DOUBLE_PI*(I+.98)/Sides;
        const double Edge=Top+.57*FMath::Cos(I*4.);
        const FVector X=Radial(A),Y=Radial(B),F=Z*Edge;
        const FFinish Paint=Brick.Tone(.87+.11*FMath::Sin(I*81.));
        const double W=R+7.;
        H.Quad(X*W-Z*3.,Y*W-Z*3.,Y*W+F,X*W+F,X,Paint);
        H.Quad(X*W+F,Y*W+F,Y*(W-1.)+F+Z,X*(W-1.)+F+Z,X+Z,Paint.Tone(1.3f));
        H.Quad(X*(W-1.)+F+Z,Y*(W-1.)+F+Z,Y*(R-3.)+F+Z,X*(R-3.)+F+Z,Z,Paint);
        H.Quad(X*(R-3.)+F+Z,Y*(R-3.)+F+Z,Y*(R-3.),X*(R-3.),-X,Paint.Tone(.61f));
    }
}
}

// Set the chips back into the cut below the western terraces. Their heels
// follow the original rock surface. These banks sit outside the paths.
void ARiverGarden::WestLedges()
{
    struct FSlab
    {
        uint8 Kind;
        double X,Y,Z,Turn,SX,SY,SZ;
    };
    static const FSlab Cut[]={
        #include "RiverTalus.inl"
    };
    static const TCHAR* const Shapes[]={TEXT("ScreeStone"),TEXT("Limestone"),TEXT("PloverPine"),TEXT("Shale"),TEXT("RockFern")};
    int32 Placed=0;
    for(int32 Id=0;Id<int32(UE_ARRAY_COUNT(Shapes));++Id)
    {
        auto* Model=Asset<UStaticMesh>(FString(TEXT("Kit/SM_"))+Shapes[Id]);
        if(!Model)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missing terrace piece %s"),Shapes[Id]);
            continue;
        }
        TArray<FTransform> Outcrops;
        for(const FSlab& R:Cut)
        {
            if(R.Kind!=Id)continue;
            Outcrops.Emplace(FRotator(0.,R.Turn,0.),FVector(R.X,R.Y,R.Z)*100.,FVector(R.SX,R.SY,R.SZ));
        }
        if(Outcrops.IsEmpty())continue;
        auto* Parts=Movable<UInstancedStaticMeshComponent>(this,GetRootComponent());
        Parts->SetStaticMesh(Model);
        Parts->AddInstances(Outcrops,false,true,false);
        Placed+=Outcrops.Num();
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN western terrace %d/%d pieces"),Placed,int32(UE_ARRAY_COUNT(Cut)));
}


// The horizon groups predate the promenade along the wall. Some of their
// crowns were wider than the gap between two pitched courts. Fit the
// same high-detail planting used on the bank to those seven borders.
// This is a single replacement on load, common to the survey and player
// views. The houses, rear walls and playable collision do not move.
void ARiverGarden::FitMargins(const TArray<AActor*>& Hedges)
{
    struct FStem
    {
        double OldX,OldY;
        const TCHAR* Key;
        double X,Y,Turn,SX,SY,SZ,Radius;
    };
    static const FStem BedsAlongWall[]={
        #include "RiverMargins.inl"
    };
    TMap<FName,UStaticMesh*> Kit;
    for(const FStem& Stem:BedsAlongWall)
    {
        const FName Key(Stem.Key);
        if(Kit.Contains(Key))continue;
        auto* AssetMesh=Asset<UStaticMesh>(FString(TEXT("Kit/SM_"))+Stem.Key);
        if(!AssetMesh)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missing garden tree %s, retaining distance groups"),Stem.Key);
            return;
        }
        Kit.Add(Key,AssetMesh);
    }
    TMap<FName,TArray<FTransform>> Groups;
    int32 Borders=0,Plants=0;
    for(auto* Hedge:Hedges)
    {
        const FVector Place=Hedge->GetActorLocation()*.01;
        bool bTrimmed=false;
        for(const FStem& Stem:BedsAlongWall)
        {
            if(FMath::Abs(Place.X-Stem.OldX)>.015 || FMath::Abs(Place.Y-Stem.OldY)>.015)continue;
            const FName Key(Stem.Key);
            const FVector S(Stem.SX,Stem.SY,Stem.SZ);
            const FVector P(100.*Stem.X,100.*Stem.Y,0.);
            Groups.FindOrAdd(Key).Emplace(FRotator(0.,Stem.Turn,0.),P,S);
            FHandwork Bed;
            GroundRing(Bed,Stem.Radius*100.,Key=="Thicket"?9.:16.,18);
            auto* C=Bed.Make(this,GetRootComponent());
            C->SetWorldLocation(P);
            C->SetCullDistance(5640.f);
            ++Plants;
            bTrimmed=true;
        }
        if(!bTrimmed)continue;
        Hedge->SetActorHiddenInGame(true);
        ++Borders;
    }
    for(const auto& Pair:Groups)
    {
        auto* Group=Movable<UInstancedStaticMeshComponent>(this,GetRootComponent());
        Group->SetStaticMesh(Kit.FindChecked(Pair.Key));
        Group->AddInstances(Pair.Value,false,true,false);
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN hedge fit %d patches %d/%d clumps"),Borders,Plants,int32(UE_ARRAY_COUNT(BedsAlongWall)));
}

void ARiverGarden::Plantings(const TArray<AActor*>& Plants)
{
    for(auto* A:Plants)
    {
        const FVector P=A->GetActorLocation();
        const FVector Scale=A->GetActorScale3D();
        const FName Key=CastChecked<AStaticMeshActor>(A)->GetStaticMeshComponent()->GetStaticMesh()->GetFName();
        const bool Silt=River::Soil(P)>.704f && FMath::Abs(P.Z)<14.;
        if(Key=="SM_Plantain")
        {
            Herb(P,Scale.Z,A,Silt);
            continue;
        }
        if(Silt || A->ActorHasTag("InsideBed"))continue;
        FHandwork H;
        const bool Canes=Key=="SM_Thicket";
        const double R=A->ActorHasTag("SharedBed")?143.*FMath::Min(1.,Scale.Z*1.5):(Canes?104.*Scale.Z:67.*Scale.Z);
        GroundRing(H,R,Canes?9.:17.,Canes || A->ActorHasTag("SharedBed")?20:15);
        auto* Ring=H.Make(this,GetRootComponent());
        Ring->SetWorldLocation({P.X,P.Y,FMath::Max(P.Z,-.05)});
        Ring->SetCullDistance(Canes?3920.f:5470.f);
    }
}
void ARiverGarden::Herb(FVector Ground,double Size,AActor* Existing,bool Wet)
{
    const FVector Z=FVector::UpVector;
    const int32 Kind=FMath::Abs(FMath::RoundToInt(Ground.Y*.231+Ground.X*.971))%5;
    const FFinish Greens[]={0x526128,0x627039,0x537148,0x456148,0x667132};
    const FFinish Petals[]={0xeee5c9,0xce7b63,0xcc9d41,0x9581a2,0xc98196};
    const FFinish Leaf=Greens[Kind],Flower=Petals[Kind];
    const double Height=Wet?3.:21.;
    FHandwork Kept,Stems;
    FRandomStream R(FMath::RoundToInt(Ground.X-2.37*Ground.Y));
    if(Existing)Existing->SetActorHiddenInGame(true);
    const FVector Pivot=Ground+Z*FMath::Max(0.,.37-Ground.Z);
    if(!Wet)
    {
        const FFinish Stone(Kind<2?0x61594f:0x705043,0,.81f);
        Kept.Turn({},{{18,18,-4},{19,19,2.1},{18,18,3},{24,24,17.2},{25.8,25.8,18},
            {26,26,22},{25,25,22.81},{22,22,22.81},{21,21,15}},Stone,16);
        Kept.Hoop({0,0,20.6},25.9,.59,Stone.Tone(1.74f),16);
        Kept.Rod({0,0,15.},{0,0,21.},21.5,22.,0x3d3122);
    }
    else Kept.Rod({0,0,-3.},{0,0,Height},24.,18.,0x534735,9);
    auto Strip=[&](const FVector& Start,const FVector& Mid,const FVector& End,FVector Side,double Width,FFinish Color,bool Bloom)
    {
        const int32 Steps=Bloom?3:6;
        const FVector Face=(Mid-Start).Cross(Side).GetSafeNormal();
        for(int32 K=0;K<=Steps;++K)
        {
            const double T=double(K)/Steps,U=1.-T;
            const FVector Spine=Start*(U*U)+Mid*(2.*T*U)+End*(T*T);
            const FVector Tangent=(Mid-Start)*U+(End-Mid)*T;
            const FVector Up=Tangent.Cross(Side).GetSafeNormal(UE_SMALL_NUMBER,Face);
            const double Span=Width*(.039+.975*FMath::Pow(FMath::Max(0.,FMath::Sin(T*UE_DOUBLE_PI)),Bloom?.433:.797));
            for(int J=-1;J<=1;J++)
            {
                const int32 I=Stems.P.Num();
                const double Tilt=J*J*(Bloom?.38:-.39+.22*T);
                Stems.Put(Spine+Span*(Side*J+Up*Tilt),(Up-Side*(Tilt*J)).GetSafeNormal(),Color);
                Stems.Properties.Last()={double(J),FMath::Clamp((Spine.Z-Height)/54.,0.,1.)};
                if(J<1 && K>0)Stems.Faces.Append({I-3,I,I+1,I-3,I+1,I-2});
            }
        }
    };
    for(int32 J=0;J<23;J++)
    {
        const double A=J*2.39996,Length=R.FRandRange(15.,38.);
        const FVector Axis=Radial(A),Side=Radial(A+UE_DOUBLE_PI*.5);
        const double W=Kind==3?1.48:R.FRandRange(1.9,5.31);
        const FVector Foot=Z*(Height-1.)+Axis*R.FRandRange(1.,16.);
        const FVector Start=Foot+Axis*2.1+Z*R.FRandRange(3.2,8.7);
        Kept.Rod(Foot,Start,.67,.39,Leaf.Tone(.67f),4,false);
        const FVector Mid=Start+Axis*(Length*.16)+Z*Length*1.05;
        const FVector End=Start+Axis*(Length*.76)+Z*R.FRandRange(Kind==3?10.:-6.,18.)+Side*R.FRandRange(-3.,3.);
        const FFinish Dye=Leaf.Tone(R.FRandRange(.8f,1.67f));
        Strip(Start,Mid,End,Side,W,Dye,false);
        if(J>=7)continue;
        const FVector Bud=Start+Axis*R.FRandRange(3,14)+Z*R.FRandRange(19.,38.);
        const int32 Stem=Stems.P.Num();
        Stems.Rod(Start,Bud,.33,.216,Leaf,4,false);
        for(int K=Stem;K<Stems.P.Num();K++)Stems.Properties[K]={.5,FMath::Clamp((Stems.P[K].Z-Height)/54.,0.,1.)};
        if(Wet || Kind==3)
        {
            Stems.Rod(Bud,Bud+Z*R.FRandRange(6.,14.),1.18,.84,Wet?FFinish(0xa9905a):Flower,6);
            continue;
        }
        for(int K=0;K<7;K++)
        {
            const FVector D=Radial(A+.898*K),N=Z.Cross(D);
            Strip(Bud,Bud+D*1.9+Z*.37,Bud+D*R.FRandRange(3.73,5.32)+Z*R.FRandRange(1.,3.1),N,
                R.FRandRange(1.04,1.7),Flower.Tone(R.FRandRange(.84,1.41)),true);
        }
        Stems.Oval(Bud+Z*1.1,{1.22,1.22,.94},0xce9337,6,3);
    }
    const double Scale=FMath::Max(.619,Size);
    auto* Planter=Kept.Make(this,GetRootComponent());
    Planter->SetWorldTransform(FTransform(FQuat::Identity,Pivot,FVector(Scale)));
    Planter->SetCullDistance(3290.f);
    auto* Head=Stems.Make(this,GetRootComponent());
    Head->SetMaterial(0,Asset<UMaterialInterface>(TEXT("Surfaces/M_Wayside")));
    Head->SetWorldTransform(FTransform(FQuat::Identity,Pivot,FVector(Scale)));
    Head->SetCullDistance(3360.f);
    FTarget& T=Targets.AddDefaulted_GetRef();
    T.Kind=EWork::Herb;
    T.Base=Pivot+Z*Height*Scale;
    T.Width=29.*Scale;
    T.Height=56.*Scale;
    T.Size=Scale;
    T.Skin=Head;
    T.Model=Existing;
    ++Beds;
}
