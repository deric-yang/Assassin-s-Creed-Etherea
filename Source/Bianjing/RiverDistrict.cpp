#include "RiverDistrict.h"
#include "RiverBend.h"
#include "RiverFoundry.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverGarden.h"
#include "Engine/AssetManager.h"
#include "Components/BoxComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"

namespace
{
    // A view from the south bank can put the main roof more than 320 m
    // from the lens. Keep the whole silhouette together in surface views.
    // Only Nanite architecture belongs here. Chairs, screens, tableware,
    // the diners and their lights keep their individual neighbourhoods.
    bool FiveHouses(const FString& Key,double Range)
    {
        if(Key.StartsWith(TEXT("Song")))
            return Range>=140. || Key==TEXT("SongLanternRow") ||
                   Key==TEXT("SongPortal") || Key==TEXT("SongFootlights");
        if(!Key.StartsWith(TEXT("Fete")))return false;
        return Key.EndsWith(TEXT("Top")) || Key==TEXT("FeteWatch") || Key==TEXT("FeteArch") ||
               Key==TEXT("FeteTea") || Key==TEXT("FeteFruit") || Key==TEXT("FeteDawn") ||
               Key==TEXT("FeteSunset") || Key==TEXT("FeteMoon");
    }
}

URiverDistrict::URiverDistrict()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickInterval=.117f;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}

void URiverDistrict::Open(AActor& Host,ARiverRunner& P)
{
    auto* D=NewObject<URiverDistrict>(&Host);
    Host.AddInstanceComponent(D);
    D->Runner=&P;
    D->RegisterComponent();
    D->Banks();
    D->ReadTable();
    if(GUsingNullRHI)
    {
        return;
    }
    D->Rampart();
    struct FHousePart
    {
        const TCHAR* Key;
        FVector At;
        double Facing;
        FVector Scale;
        double Height,Distance;
    };
    static const FHousePart Lots[]={
#include "RiverReturnLots.inl"
    };
    for(const auto& Lot:Lots)
        D->Bay(Lot.Key,Lot.At,Lot.Facing,Lot.Distance,Lot.Height,Lot.Scale);
    D->Indices.Empty();
    FString Probe;
    if(FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe) && Probe.StartsWith(TEXT("heronEavesSurvey")))
    {
        // The proof camera sits over four hundred metres away. Include
        // every above-ground batch, independently of the surveyor's feet.
        D->SetComponentTickEnabled(false);
        D->Samples=0;
        for(auto& Cell:D->Cells)
        {
            if(Cell.Interior==1)continue;
            Cell.Reach=98200.;
            D->Samples+=Cell.Transforms.Num();
            D->Install(Cell,Cast<UStaticMesh>(Cell.Source.TryLoad()));
        }
    }
    else
    {
        // Resolve the silhouettes as one batch while the opening card is
        // still up. A request at the first playable tick can be behind all
        // the local street and crowd work even at high loading priority.
        TArray<FSoftObjectPath> Shells;
        for(const auto& Cell:D->Cells)if(Cell.bSkyline)Shells.AddUnique(Cell.Source);
        const int32 Wanted=Shells.Num();
        const auto Lease=UAssetManager::GetStreamableManager().RequestSyncLoad(
            MoveTemp(Shells),false,TEXT("Riverfront roof lines"));
        int32 Built=0;
        for(auto& Cell:D->Cells)if(Cell.bSkyline)
        {
            D->Install(Cell,Cast<UStaticMesh>(Cell.Source.ResolveObject()));
            if(Cell.Live.IsValid())++Built;
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN skyline before play %d batches %d meshes loaded=%d"),
               Built,Wanted,Lease && Lease->HasLoadCompleted());
        D->Survey(0.f);
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN close surfaces %d placements across %d mesh batches"),D->Samples,D->Cells.Num());
}

void URiverDistrict::Bay(const FString& Key,FVector At,double Yaw,double Range,double Height,
                         FVector Scale,bool Shadows,double Pitch,double Roll,uint8 Ash,bool bListener)
{
    if(GUsingNullRHI)return;
    // A batch spans a single material set in a bounded neighbourhood.
    const int32 X=FMath::FloorToInt(At.X/56.);
    const int32 Y=FMath::FloorToInt(At.Y/56.);
    const int32 Z=FMath::FloorToInt((At.Z+12.)/48.);
    const FString Id=FString::Printf(TEXT("%s/%d/%d/%d/%d/%d/%d/%d/%d"),*Key,X,Y,Z,FMath::RoundToInt(Range),Shadows,Height>0.,Inside,Ash);
    int32& CellId=Indices.FindOrAdd(Id,INDEX_NONE);
    if(CellId==INDEX_NONE)
    {
        CellId=Cells.AddDefaulted();
        auto& Cell=Cells[CellId];
        const FString Family=Height>0.?TEXT("Foundry/")+Key+TEXT("/"):FString(TEXT("Kit/"));
        Cell.Source=FSoftObjectPath(TEXT("/Game/River/")+Family+TEXT("SM_")+Key+TEXT(".SM_")+Key);
        Cell.Interior=Inside;
        Cell.Ash=Ash;
        Cell.bOpened=Ash && Key==TEXT("PaleWake");
        Cell.bInPool=Cell.bOpened || (Ash && Key==TEXT("PaleBud"));
        Cell.bShadow=Shadows;
        Cell.bCasting=Height>0.;
        Cell.bIcon=Key==TEXT("JanusLintel") || Key==TEXT("RushFox") ||
            Key==TEXT("LotusLark") || Key==TEXT("RedDeacon");
        Cell.bSkyline=!Inside && !Cell.bCasting && FiveHouses(Key,Range);
        // A camera above the opening can see through to the actual bed.
        // Include the street envelope on either side of the aperture.
        Cell.bWellRoof=Key.StartsWith(TEXT("DuskManor")) || Key.StartsWith(TEXT("DuskFlag")) ||
            Key==TEXT("DuskHouseBridge") || Key==TEXT("DuskFaceGate") ||
            Key==TEXT("DuskStonework") || Key==TEXT("DuskRift") || Key==TEXT("DuskCanal") ||
            Key==TEXT("DuskHighStair") || Key==TEXT("DuskParapet");
        Cell.bShell=Cell.bWellRoof || Key==TEXT("DuskRavine") || Key==TEXT("DuskBed") ||
            (Inside==1 && Key.StartsWith(TEXT("Pale")) && Height<=0. && Range>=80.);
        Cell.Reach=Cell.bWellRoof?FMath::Max(158.f,float(Range))*100.f:Range*100.;
    }
    auto& Cell=Cells[CellId];
    At*=100.;
    Cell.Area+=At;
    Cell.Transforms.Emplace(FRotator(Pitch,Yaw,Roll),At,Height>0.?Scale*(Height*100.):Scale);
    if(bListener)Listeners.Add(FListener{CellId,Cell.Transforms.Num()-1,Cell.Transforms.Last().GetRotation()});
    ++Samples;
}

void URiverDistrict::Install(FCell& Cell,UStaticMesh* Mesh)
{
    if(!Mesh)
    {
        Cell.bMissing=true;
        ++Faults;
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing close surface %s"),*Cell.Source.ToString());
        return;
    }
    auto& Host=*GetOwner();
    TArray<FTransform> Fitted;
    if(Cell.bCasting)
    {
        const FBox Box=Mesh->GetBoundingBox();
        const FVector Foot(Box.GetCenter().X,Box.GetCenter().Y,Box.Min.Z);
        const double H=FMath::Max(Box.GetSize().Z,.01);
        Fitted.Reserve(Cell.Transforms.Num());
        for(const FTransform& T:Cell.Transforms)
        {
            const FVector S=T.GetScale3D()/H;
            Fitted.Emplace(T.GetRotation(),T.GetLocation()-T.GetRotation().RotateVector(Foot*S),S);
        }
    }
    Cell.Live=River::Foundry::Group(&Host,Host.GetRootComponent(),Mesh,
        Cell.bCasting?Fitted:Cell.Transforms,Cell.bSkyline?0.f:Cell.Reach,Cell.bShadow);
    if(Cell.Live.IsValid())
    {
        if(Cell.bIcon)Cell.Live->PrestreamTextures(12.f,true);
        Active+=Cell.Transforms.Num();
        if(Cell.Ash)Tally(Cell,Cell.Live->GetInstanceCount());
        ++Deliveries;
    }
}

bool URiverDistrict::Arrival(const ARiverRunner& P,const FVector& Site,bool bPrime)
{
    if(GUsingNullRHI || !P.Garden.IsValid())return true;
    auto* D=P.Garden->FindComponentByClass<URiverDistrict>();
    if(!D)return true;
    // Share the normal cell tickets and lifetime. The nearby landing has
    // priority over the distant silhouette even when leaving the cavern.
    bool bReady=true;
    for(auto& Cell:D->Cells)
    {
        if(Cell.Interior==1 || Cell.Live.IsValid() || Cell.bMissing ||
           (!Cell.bSkyline && Cell.Area.ComputeSquaredDistanceToPoint(Site)>FMath::Square(FMath::Min(4550.f,Cell.Reach))))continue;
        if(!bPrime)return false;
        bReady=false;
        Cell.Idle=0.f;
        if(!Cell.Ticket)
            Cell.Ticket=UAssetManager::GetStreamableManager().RequestAsyncLoad(
                Cell.Source,FStreamableDelegateWithHandle(),FStreamableManager::AsyncLoadHighPriority);
        D->bPending=true;
    }
    return bReady;
}

// The water court and the clay workshop stream independently. Never
// count a bud towards the potter's seven shelves, even while entering.
void URiverDistrict::Tally(const FCell& Cell,int32 Delta)
{
    if(Cell.bInPool)(Cell.bOpened?Lotuses:ClosedBuds)+=Delta;
    else (Cell.bCasting?ClayFigures:LitCups)+=Delta;
}

bool URiverDistrict::WaterVigil(int32 Returned) const
{
    return ClosedBuds==7-Returned && Lotuses==Returned;
}

bool URiverDistrict::Homeward(int32 Returned) const
{
    return ClayFigures==7-Returned && LitCups==Returned;
}

// A sheet of paper with one impossible property. The watcher can turn
// once as a traveller passes. Both the old and new silhouettes must be
// behind the actual camera, including the over-the-shoulder offset.
// Keep its bottom-centre pivot and never move the independent floor box.
void URiverDistrict::Behind(const FVector& Body,const FVector& Eye,const FVector& Look)
{
    const bool Upstairs=FMath::Abs(Body.Z+1975.)<145. &&
        FMath::Abs(Body.Y-10180.)<446. && Body.X>=-21430. && Body.X<=-19480.;
    if(!Upstairs && !bFollowed)return;
    const bool Away=FVector::DistSquared(Body,FVector(-20400.,10180.,-1975.))>FMath::Square(1560.);
    if(!Upstairs && !Away)return;
    bFollowed=false;
    for(auto& Witness:Listeners)
    {
        auto& Batch=Cells[Witness.Cell];
        auto& Pose=Batch.Transforms[Witness.Slot];
        const auto Foot=Pose.GetLocation();
        const bool ShouldTurn=Witness.bTurned?!Away:Upstairs && Body.X>Foot.X+70.;
        if(ShouldTurn!=Witness.bTurned)
        {
            auto* Display=Batch.Live.Get();
            const UStaticMesh* Model=Display?Display->GetStaticMesh():nullptr;
            if(Model)
            {
                const FBox Bounds=Model->GetBoundingBox();
                const FVector Scale=Pose.GetScale3D()/FMath::Max(.01,Bounds.GetSize().Z);
                const FVector Centre=Foot+FVector(0.,0.,Pose.GetScale3D().Z*.5);
                const double Radius=(Scale*Bounds.GetExtent()).Size()+22.;
                if(FVector::DotProduct(Centre-Eye,Look)<-Radius)
                {
                    const double Side=Foot.Y<10180.?-1.:1.;
                    const FQuat Next=ShouldTurn?
                        FQuat(FVector::UpVector,FMath::DegreesToRadians(-Side*24.)):Witness.Original;
                    const FVector Base(Bounds.GetCenter().X,Bounds.GetCenter().Y,Bounds.Min.Z);
                    const FTransform Aligned(Next,Foot-Next.RotateVector(Base*Scale),Scale);
                    if(Display->UpdateInstanceTransform(Witness.Slot,Aligned,true,true,true))
                    {
                        Pose.SetRotation(Next);
                        Witness.bTurned=ShouldTurn;
                    }
                }
            }
            else if(Away)
            {
                Pose.SetRotation(Witness.Original);
                Witness.bTurned=false;
            }
        }
        bFollowed|=Witness.bTurned;
    }
}

int32 URiverDistrict::Watchers(int32& Facing,double& Gap) const
{
    Facing=0;
    Gap=0.;
    int32 Count=0;
    for(const auto& Witness:Listeners)
    {
        const auto& Batch=Cells[Witness.Cell];
        const auto* Display=Batch.Live.Get();
        if(!Display || !Display->GetStaticMesh())continue;
        const FBox Bounds=Display->GetStaticMesh()->GetBoundingBox();
        const FVector Base(Bounds.GetCenter().X,Bounds.GetCenter().Y,Bounds.Min.Z);
        FTransform Current;
        if(!Display->GetInstanceTransform(Witness.Slot,Current,true))continue;
        const auto& Pose=Batch.Transforms[Witness.Slot];
        Gap=FMath::Max(Gap,FVector::Distance(Current.TransformPosition(Base),Pose.GetLocation()));
        if(!Pose.GetRotation().Equals(Current.GetRotation(),.0005))continue;
        if(Current.GetRotation().GetForwardVector().X>.8)++Facing;
        ++Count;
    }
    return Count;
}

void URiverDistrict::Survey(float Dt)
{
    const auto* P=Runner.Get();
    if(!P)return;
    const FVector Foot=P->GetActorLocation();
    FVector Eye=Foot;
    if(const auto* PC=Cast<APlayerController>(P->GetController()))
    {
        FRotator Look;
        PC->GetPlayerViewPoint(Eye,Look);
        if((bFollowed || (Cover>=0 && Foot.X<-19400. && Foot.Y>9600.)) &&
           P->Mode==ERunnerMove::Free && !P->bMap && !P->bTitle && !P->bHelp &&
           (!P->Eaves || !P->Eaves->Journal.bMenu))Behind(Foot,Eye,Look.Vector());
    }
    // Touring cameras and the player can be several streets apart.
    // The verdict and the table can change even on a stationary view.
    // Use the existing journal entries, including after reloading a save.
    if(P->Eaves && (Foot.Z< -400. || Eye.Z< -400.))
    {
        static const FString Crowd=TEXT("AshCrowd"),Flood=TEXT("AshFlood");
        const auto& Bag=P->Eaves->Journal.Satchel;
        const uint8 Stage=Bag.Contains(Crowd)?2:Bag.Contains(Flood)?4:1;
        if(Stage!=Voyage){Voyage=Stage;bPending=true;}
    }
    if(!bPending && Foot.Equals(LastFoot,111.) && Eye.Equals(LastEye,111.))return;
    LastFoot=Foot;LastEye=Eye;
    bPending=false;
    auto& Streams=UAssetManager::GetStreamableManager();
    const bool Cavern=(Foot.X< -16600. && Foot.Z< -265.) || (Eye.X< -16600. && Eye.Z< -275.);
    const bool Approach=FVector::DistSquared(Foot,FVector(-17170.,363.,0.))<FMath::Square(3370.);
    const bool Above=Eye.Z> -265. && FVector::DistSquared(Eye,FVector(-21300.,920.,230.))<FMath::Square(15000.);
    const bool Streets=Foot.Z> -1630. || Eye.Z> -1630.;
    for(auto& Cell:Cells)
    {
        if(Cell.bMissing)continue;
        // Do not evict the skyline in the underground market. A flash
        // back to a rooftop camera needs it before the next streamer tick.
        // The static outer meshes remain subject to frustum/occlusion and
        // Nanite page selection. All interior pieces still stream normally.
        if(Cell.bSkyline && Cell.Live.IsValid())continue;
        const bool Stale=Cell.Ash && (Cell.Ash&Voyage)==0;
        const bool Offstage=Stale || (Cell.Interior==1 && !Cavern && !(Approach && Cell.bIcon) &&
            !(Cell.bWellRoof && (Above || Approach))) || (Cell.Interior==0 && !Streets);
        // The async load window and the renderer's per-instance cull are
        // independent. A wide shot needs both, even with a low view-distance
        // scale. Nanite streams the fine pages only when they matter.
        const double D=Offstage?UE_BIG_NUMBER:Cell.bSkyline?0.:
            FMath::Min(Cell.Area.ComputeSquaredDistanceToPoint(Foot),Cell.Area.ComputeSquaredDistanceToPoint(Eye));
        if(D>FMath::Square(Cell.Reach+2750.))
        {
            if(!Cell.Ticket && !Cell.Live.IsValid())continue;
            Cell.Idle+=Dt;
            if(!Stale && Cell.Idle<4.1f){bPending=true;continue;}
            Cell.Ticket.Reset();
            if(auto* Object=Cell.Live.Get())
            {
                Active-=Cell.Transforms.Num();
                if(Cell.Ash)Tally(Cell,-Object->GetInstanceCount());
                Object->DestroyComponent();
                Cell.Live.Reset();
            }
            continue;
        }
        Cell.Idle=0.f;
        if(Cell.Live.IsValid() || (!Cell.Ticket && D>FMath::Square(Cell.Reach+1420.)))continue;
        if(!Cell.Ticket)
        {
            if(auto* Ready=Cast<UStaticMesh>(Cell.Source.ResolveObject()))
            {
                Install(Cell,Ready);
                continue;
            }
            Cell.Ticket=Streams.RequestAsyncLoad(Cell.Source,FStreamableDelegateWithHandle(),
                Cell.bShell?FStreamableManager::AsyncLoadHighPriority:FStreamableManager::DefaultAsyncLoadPriority);
        }
        if(Cell.Ticket && !Cell.Ticket->HasLoadCompleted() && !Cell.Ticket->WasCanceled())
        {
            bPending=true;
            continue;
        }
        Install(Cell,Cell.Ticket?Cell.Ticket->GetLoadedAsset<UStaticMesh>():nullptr);
        Cell.Ticket.Reset();
    }
}

void URiverDistrict::TickComponent(float Dt,ELevelTick E,FActorComponentTickFunction* F)
{
    Super::TickComponent(Dt,E,F);
    StepIn(Dt);
    if(!GUsingNullRHI)
    {
        Survey(Dt);
        Shade(Dt);
    }
}

void URiverDistrict::EndPlay(const EEndPlayReason::Type Reason)
{
    for(auto& Cell:Cells)Cell.Ticket.Reset();
    UE_LOG(LogTemp,Display,TEXT("BIAN close surfaces active=%d deliveries=%d faults=%d"),Active,Deliveries,Faults);
    Super::EndPlay(Reason);
}

void URiverDistrict::Rampart()
{
    // Coordinates share the two gate openings and stair landings of
    // Tools/town.py. No hidden wall crosses the oil-yard wicket.
    const auto Row=[&](double A,double B,const TCHAR* BayName)
    {
        const int32 Count=FMath::RoundToInt((B-A)/6.);
        const double Length=(B-A)/Count;
        const FVector Size(1.,Length/6.,1.);
        for(int I=0;I<Count;++I)
        {
            const double Y=A+Length*(I+.5);
            const int32 Pick=FMath::Abs(FMath::RoundToInt(Y*71.3));
            for(int Sign:{-1,1})
            {
                const auto Key=BayName?FString(BayName):FString::Printf(TEXT("Embank%d"),(Pick+I+Sign+1)%3);
                const double X=57.5+Sign*4.;
                const double Facing=Sign==1?0.:180.;
                Bay(Key,{X,Y,0.},Facing,82.,0.,Size);
                if((Pick+I)%3!=0 && !BayName && FMath::Abs(Y)>7. &&
                   !(Sign==-1 && Y>10. && Y<36.) && !(Sign==1 && Y<-18. && Y>-45.))
                    Bay(TEXT("CarvedWeep"),{X+Sign*.151,Y,8.481},Facing,53.,1.31);
            }
        }
    };
    Row(-105.,-39.,nullptr);
    Row(-39.,-33.,TEXT("OilSpan"));
    Row(-33.,-5.3,nullptr);
    Row(-5.3,5.3,TEXT("GateSpan"));
    Row(5.3,105.,nullptr);
    for(int I=0;I<35;++I)
    {
        const double Y=-102.+I*6.;
        Bay(FString::Printf(TEXT("Cartway%d"),(I*7+(I/3))%3),{57.5,Y,10.6},I%2?180.:0.,66.);
    }
    for(int S:{-1,1})
    {
        Bay(TEXT("KilnWatch"),{53.974,1.525*S,10.607},180.,53.,.891);
        Bay(TEXT("KilnWatch"),{52.486,5.128*S,.004},180.,54.,1.342);
        Bay(TEXT("KilnWatch"),{62.477,5.132*S,.004},0.,54.,1.349);
        for(double Y:{-77.37,-64.89,-51.317,21.332,41.229,58.87,74.926})
        {
            const double Side=FMath::Sign(Y)*((FMath::FloorToInt(FMath::Abs(Y))%3)==0?-1.:1.);
            if(Side!=S)continue;
            Bay(TEXT("PicketBrazier"),{57.5+S*3.091,Y,10.616},Y*21.,51.,1.06);
        }
    }
}

void URiverDistrict::Solid(FVector At,FVector Size,double Yaw,double Pitch,bool View,FName Tag)
{
    auto* H=GetOwner();
    auto* Box=NewObject<UBoxComponent>(H);
    H->AddInstanceComponent(Box);
    // The gardener runs after the player's weapons. A movable support
    // would add it as a tick prerequisite of the very same character.
    // Landscape contacts are fixed in world space for the map lifetime.
    Box->SetMobility(EComponentMobility::Static);
    Box->SetGenerateOverlapEvents(false);
    Box->SetBoxExtent(Size*50.);
    Box->SetCanEverAffectNavigation(false);
    Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Box->SetCollisionObjectType(ECC_WorldStatic);
    Box->SetCollisionResponseToAllChannels(ECR_Ignore);
    Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Box->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
    if(View)Box->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
    if(!Tag.IsNone())Box->ComponentTags.Add(Tag);
    Box->SetWorldLocationAndRotation(At*100.,FRotator(Pitch,Yaw,0.));
    Box->RegisterComponent();
    if(Tag==TEXT("MaskToll"))Toll=Box;
}

void URiverDistrict::Banks()
{
    // At the mouth of the canal, the old mud bank has been excavated.
    int32 L=0;
    for(int S:{-1,1})for(int End:{-1,1})for(double C:{123.,150.,209.,232.})
    {
        if(S>0 && End>0 && C==150.)continue;
        const double Y=End*(C+1.58*S*FMath::Cos(C*1.137));
        const double Offset=River::Bend::Offset(S,100.*Y)*.01;
        const int32 Type=(L+((End+1)/2)+(S+1))%3;
        Bay(FString::Printf(TEXT("InletPath%d"),Type),{Offset+S*13.,Y,0.},S>0?0.:180.,49.);
        for(int Side:{-1,1})
        {
            const double Height=.673+.078*((L+Side+2)%4);
            Bay(TEXT("ReedShelf"),{Offset+S*11.557,Y+Side*4.487,-1.757},L*77.+Side*12.,51.,Height);
            Bay(TEXT("ReedShelf"),{Offset+S*12.747,Y+Side*5.48,-.429},L*177.+Side*28.,56.,.567);
        }
        ++L;
    }
    static constexpr int32 Fork[][5]={
#include "RiverForkLines.inl"
    };
    // Only one short rail between clearings. Keep the four landing
    // flights, all six bridge mouths and the two tips of the island open.
    struct FGuard{int32 Reach,Bank;bool bLight;};
    const FGuard Sections[]={
        {3,1,true},{5,1,false},{8,1,true},{9,1,false},{11,1,true},{13,1,false},
        {4,4,false},{6,4,true},{8,4,false},{11,4,true},{12,4,false},{13,4,true},
        {6,2,false},{10,2,true},{11,2,false},{7,3,true},{8,3,false},{9,3,true}
    };
    for(const FGuard& G:Sections)
    {
        const auto& A=Fork[G.Reach];
        const auto& B=Fork[G.Reach+1];
        const int32 Column=G.Bank;
        const FVector Start(A[0]*.01,A[Column]*.01,0.);
        const FVector Stop(B[0]*.01,B[Column]*.01,0.);
        const FVector Tangent=(Stop-Start).GetSafeNormal();
        const FVector Across=FVector::CrossProduct(Tangent,FVector::UpVector)*(Column%2==0?-1.:1.);
        // Put the lamp east of the angled Gull bridge, clear of its sill.
        const double Along=G.Reach==9 && G.Bank==3?.839:.5;
        const FVector Foot=FMath::Lerp(Start,Stop,Along)+Across*.017;
        const double Angle=Tangent.Rotation().Yaw;
        if(G.bLight)
        {
            const FVector Base=Foot+Across*.095;
            Bay(TEXT("StoneFirefly"),Base+FVector(0.,0.,.027),Angle,67.,1.041);
            Solid(Base+FVector(0.,0.,.49),{.323,.315,.979},Angle);
            Bay(TEXT("ReedShelf"),Foot-Across*.215+FVector(0.,0.,-1.956),Angle+17.,51.,.861);
        }
        else
        {
            Bay(TEXT("WharfParapet"),Foot+FVector(0.,0.,.031),Angle,53.);
            Solid(Foot+FVector(0.,0.,.268),{2.452,.175,.54},Angle);
        }
    }
}
