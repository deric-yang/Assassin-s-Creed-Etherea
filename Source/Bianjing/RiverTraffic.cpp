#include "RiverTraffic.h"
#include "RiverBend.h"
#include "RiverMode.h"
#include "RiverWish.h"
#include "RiverSeason.h"
#include "RiverAssets.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"

namespace
{
    UStaticMeshComponent* Spray(ARiverTraffic* Owner,const TCHAR* Name)
    {
        UStaticMeshComponent* C=River::Item(Owner,Owner->GetRootComponent(),Name);
        if(C)
        {
            C->SetCastShadow(false);
            C->SetBoundsScale(1.16f);
            C->SetVisibleInRayTracing(false);
            C->SetAffectDistanceFieldLighting(false);
        }
        return C;
    }
}

void FCanalBoat::Waterline(float Bow,float After,float Hour)
{
    if(!Shoulder || !Stream)return;
    Shoulder->SetWorldLocationAndRotation(FVector(Location.X,Location.Y,-185.),FRotator(0,X<0?-90:90,0));
    auto Apply=[&](FName Key,float Input,float& Last)
    {
        if(FMath::IsNearlyEqual(Input,Last,.0001f))return;
        Last=Input;
        Stream->SetScalarParameterValue(Key,Input);
    };
    Apply(TEXT("Velocity"),Bow,BowDrive);
    Apply(TEXT("Spent"),After,SternDrive);
    Apply(TEXT("Evening"),Hour,Evening);
    const bool bOn=Bow>.066f || After>.066f;
    if(Shoulder->IsVisible()!=bOn)Shoulder->SetVisibility(bOn);
}
ARiverTraffic::ARiverTraffic()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("River")));
}
void ARiverTraffic::BeginPlay()
{
    Super::BeginPlay();
    // Two separated channels. Wrap points are beyond both ends of the playable banks.
    const TSharedPtr<FJsonObject> Canal=River::Read(TEXT("RiverPath"));
    const TArray<TSharedPtr<FJsonValue>>* Moorings=nullptr;
    const TArray<TSharedPtr<FJsonValue>>* Berths=nullptr;
    if(Canal)
    {
        Canal->TryGetArrayField(TEXT("moorings_cm"),Moorings);
        Canal->TryGetArrayField(TEXT("moored_hulls"),Berths);
    }
    if(!Moorings || Moorings->Num()!=6 || !Berths || Berths->Num()!=6)
    {
        UE_LOG(LogTemp,Error,TEXT("Missing Bian mooring positions"));
        return;
    }
    for(int32 I=0;I<14;I++)
    {
        const float Side=(I%2==0)?1.f:-1.f;
        FCanalBoat B;
        B.X=(I<8?315:775)*Side;
        B.Origin=I<8?(-3290+((I/2)*7010)+I%2*2390):float((*Moorings)[I-8]->AsNumber());
        B.Speed=I<8?Side*(Side>0?182.f:148.f):0.f;
        const FString Hull=I<8?FString((I%3==1)?TEXT("Ferry"):TEXT("Barge")):(*Berths)[I-8]->AsString();
        const bool Skiff=Hull==TEXT("FishingDory") || Hull==TEXT("WickerBoat");
        B.Scale=I<8?((I%4==3)?.82f:1.f):(Skiff?1.f:.79f);
        B.bFerry=Hull==TEXT("Ferry");
        if(I<8)
        {
            B.Wake=Spray(this,TEXT("Froth"));
            const double Sz=B.Scale*(B.bFerry?.871:1.);
            if(B.Wake)B.Wake->SetWorldScale3D(FVector(Sz,Sz,1));
            B.Shoulder=Spray(this,TEXT("TideRill"));
            if(B.Shoulder)
            {
                B.Shoulder->SetWorldScale3D(FVector(B.Scale*(B.bFerry?.89:1.),B.Scale*(B.bFerry?.84:1.),1.));
                B.Shoulder->SetBoundsScale(1.38f);
                B.Shoulder->SetCullDistance(7310.f);
                B.Stream=B.Shoulder->CreateDynamicMaterialInstance(0);
                if(B.Stream)
                {
                    B.Stream->SetScalarParameterValue(TEXT("Heading"),Side);
                    ++Streams;
                }
            }
        }
        const bool bSwift=!I && !FRiverGrain::StudyRig();
        B.Hull=River::Item(this,RootComponent,bSwift?FString(TEXT("Tidegrain")):Hull);
        if(B.Hull)
        {
            B.Hull->SetWorldScale3D(FVector(B.Scale));
            if(Skiff)
            {
                B.Hitch=FVector(Side*878.1,B.Origin+Side*126.4,-124.);
                B.Painter=River::Item(this,RootComponent,"Painter");
            }
            else if(!bSwift)
            {
                B.Mast=River::Item(this,B.Hull,"Mast");
                if(B.Mast)B.Mast->SetRelativeLocation(FVector(119,0,80));
            }
        }
        if(!I)Grain.Init(*this,B);
        Fleet.Add(B);
    }
    FRandomStream Rng(112600);
    const TArray<TSharedPtr<FJsonValue>>* Lanterns=nullptr;
    int32 Morning=42;
    if(Canal)Canal->TryGetNumberField(TEXT("morning_lights"),Morning);
    if(Canal && Canal->TryGetArrayField(TEXT("lanterns"),Lanterns))
    for(int32 I=0;I<Lanterns->Num();++I)
    {
        const auto& Row=(*Lanterns)[I]->AsArray();
        if(Row.Num()!=3)continue;
        FFloatingLight L;
        L.At=FVector(Row[0]->AsNumber(),Row[1]->AsNumber(),-182);
        L.Wish=FRiverWish::Index(I);
        L.Cup=River::Item(this,RootComponent,L.Wish==INDEX_NONE?TEXT("RiverLamp"):FRiverWish::Model(L.Wish));
        L.Phase=Row[2]->AsNumber();
        if(L.Cup)
        {
            L.Bearing=Rng.FRandRange(-180,180);
            if(I>=Morning)
            {
                L.Dusk=Rng.FRandRange(.20f,.707f);
                L.Size=0;
                L.Cup->SetVisibility(false);
            }
            L.Cup->SetCastShadow(false);
            if(I<10)
            {
                auto* Glow=NewObject<UPointLightComponent>(this);
                AddInstanceComponent(Glow);
                Glow->SetupAttachment(L.Cup);
                Glow->SetRelativeLocation(FVector(0,0,32));
                Glow->SetMobility(EComponentMobility::Movable);
                Glow->SetIntensityUnits(ELightUnits::Lumens);
                Glow->SetIntensity(65);
                Glow->SetLightColor(FLinearColor(1,.37f,.092f));
                Glow->SetAttenuationRadius(162);
                Glow->SetCastShadows(false);
                Glow->RegisterComponent();
            }
        }
        Lights.Add(L);
    }
    FString Case;
    const bool Checking=FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Case);
    if(!Checking)RoadSeed.GenerateNewSeed();
    const auto Routes=River::Read("Harness");
    Caravan(Routes,TEXT("Silk"),true,103.3f,31.f);
    Caravan(Routes,TEXT("Salt"),false,88.7f,69.f);
    Caravan(Routes,TEXT("Dyers"),true,99.8f,30.95f);
    // Over-sample rain only for paired, fixed-rate occlusion checks.
    int32 SprayCount=1;
#if !UE_BUILD_SHIPPING
    if(FParse::Param(FCommandLine::Get(),TEXT("RainStress")))SprayCount=12;
#endif
    for(int32 I=0;I<9*SprayCount;I++)Rain.Add(Spray(this,TEXT("Rain")));
    UpdateTraffic();
    Halcyon.Init(*this);
    Weather();
}
void ARiverTraffic::Caravan(const TSharedPtr<FJsonObject>& Routes,const FString& Route,bool bPack,float Speed,float Phase)
{
    FMarketCart Cart;
    Cart.Load(Routes,Route);
    if(!Cart.Total)return;
    FString Probe;
    const bool Fixed=FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe);
    if(Fixed?Probe.Contains(TEXT("CoachByway")):RoadSeed.RandRange(0,1)!=0)Cart.ChangeRoad();
    Cart.Speed=Speed;
    Cart.Phase=Fixed?Phase:RoadSeed.FRandRange(0.f,float(Cart.Total/Speed));
    Cart.Offset=bPack?303.1f:229.8f;
    Cart.Bed=River::Item(this,RootComponent,bPack?"SilkCoach":"SaltCart");
    if(Cart.Bed)
    {
        Cart.Left=River::Item(this,Cart.Bed,"Wheel");
        Cart.Right=River::Item(this,Cart.Bed,"Wheel");
        const double D=bPack?85:61;
        if(Cart.Left)Cart.Left->SetRelativeLocation(FVector(0,-D,55));
        if(Cart.Right)Cart.Right->SetRelativeLocation(FVector(0,D,55));
        FString Type=bPack?TEXT("Chestnut"):TEXT("Miller");
        USkeletalMesh* Mesh=River::Asset<USkeletalMesh>(TEXT("People/")+Type+"/SK_"+Type);
        if(Mesh)
        {
            Cart.Beast=River::Movable<USkeletalMeshComponent>(this,Cart.Bed);
            Cart.Beast->SetSkeletalMeshAsset(Mesh);
            Cart.Beast->SetRelativeLocationAndRotation(FVector(Cart.Offset,0,0),FRotator(0,-90,0));
            UAnimSequence* Walk=River::Asset<UAnimSequence>(TEXT("People/")+Type+"/Moves/"+Type+"Walk");
            if(Walk)Cart.Beast->PlayAnimation(Walk,true);
        }
    }
    Cart.Mount(*this);
    Carts.Add(MoveTemp(Cart));
}
void ARiverTraffic::Tick(float Dt)
{
    Super::Tick(Dt);
    Clock+=Dt;
    Sailing+=Dt;
    if(Grain.bGuided)
    {
        auto* P=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(this,0));
        if(P && P->Mode==ERunnerMove::Grain)Sailing=Grain.Start+FMath::Min(P->MoveDuration,P->MoveTime+Dt);
    }
    UpdateTraffic();
    auto* Rider=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(this,0));
    for(auto& C:Carts)C.Step(*this,Rider,Clock,Dt);
    Halcyon.Step(Dt);
    Weather();
}
void ARiverTraffic::UpdateTraffic()
{
    bool Alert=false;
    for(int32 I=0;I<Fleet.Num();++I)
    {
        FCanalBoat& B=Fleet[I];
        if(!I && Grain.bReady)
        {
            Grain.Pose(B,Sailing);
            const bool bBelow=FMath::Min(FMath::Abs(B.Location.Y),FMath::Abs(B.Location.Y+6200.))<820.;
            if(bBelow && !B.bAtBridge)
            {
                ++Passes;
                if(B.Lean>.98f)++LowMast;
            }
            B.bAtBridge=bBelow;
            Alert=Alert || (Grain.Phase>4.98 && Grain.Phase<29.32);
            continue;
        }
        const double Progress=B.Origin+Sailing*B.Speed;
        const float Y=Progress-28040.*FMath::FloorToDouble((Progress+14020.)/28040.);
        const double Shift=River::Bend::Here(Y)?River::Bend::X(Y,2):0.;
        const double Bearing=(B.X<0?-90.:90.)+River::Bend::Course(Y);
        B.Location=FVector(B.X+Shift+FMath::Sin(.41f*Clock+I)*9,Y,-184+FMath::Sin(Clock*1.8f+I)*4);
        float Clearance=FMath::Min(FMath::Abs(Y),FMath::Abs(Y+6200));
        B.Lean=1-FMath::SmoothStep(1250.f,2580.f,Clearance);
        if(Clearance<820 && !B.bAtBridge)
        {
            ++Passes;
            if(B.Lean>.98f)++LowMast;
        }
        B.bAtBridge=Clearance<820;
        if(B.Speed>0 && Y>-2020 && Y<550) Alert=true;
        if(B.Hull)
        {
            B.Hull->SetWorldLocationAndRotation(B.Location,FRotator(.49f*FMath::Sin(1.03f*Clock+I),Bearing,1.3f*FMath::Sin(Clock*1.44f+I)));
            if(B.Painter)
            {
                const FVector Cleat=B.Hull->GetComponentTransform().TransformPosition(FVector(126.4,-67.4,53.3));
                const FVector Span=B.Hitch-Cleat;
                B.Painter->SetWorldTransform(FTransform(Span.Rotation(),Cleat,FVector(Span.Length()*.01,1.,1.)));
            }
            if(B.Mast) B.Mast->SetRelativeRotation(FRotator(-B.Lean*78,0,0));
            if(B.Wake)B.Wake->SetWorldLocationAndRotation(FVector(B.Location.X,Y,-185.4),FRotator(0,Bearing,0));
        }
    }
    if(Alert && !bWarning)++NearCalls;
    bWarning=Alert;
    const ARiverRunner* Runner=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(this,0));
    const float Hour=Runner && Runner->Weather?Runner->Weather->TimeOfDay:0.f;
    for(int32 I=0;I<Fleet.Num();++I)
    {
        auto& B=Fleet[I];
        if(!B.Stream)continue;
        if(!I && Grain.bReady)
        {
            B.Waterline(.01f*Grain.Pace,Grain.SpentWater(),Hour);
            if(Grain.bGuided)
            {
                if(B.BowDrive<.041f && B.SternDrive>.24f)++Grain.Residual;
                if(!B.Shoulder->IsVisible() && B.BowDrive<.041f && B.SternDrive<.041f)++Grain.WakeRest;
                if(B.Shoulder->IsVisible() && B.BowDrive>2.572f)++Grain.FastWash;
            }
        }
        else B.Waterline(.01f*FMath::Abs(B.Speed),.01f*FMath::Abs(B.Speed),Hour);
    }
    FloatLamps(Runner,Hour);
}
void ARiverTraffic::Weather()
{
    const auto* View=UGameplayStatics::GetPlayerCameraManager(this,0);
    if(!View || Rain.Num()==0)return;
    const FVector Eye=View->GetCameraLocation();
    // The 27 m sheet follows high galleries in three-metre steps. Translate
    // along the rain vector, preserving the world footprint of every drop.
    // Rain and Afterdrop advance their phase by the same vertical offset.
    const int32 Tier=FMath::Max(0,FMath::RoundToInt((Eye.Z-1092.)/300.));
    const FIntVector Grid(FMath::RoundToInt((Eye.X+13.5*Tier)/1800.),
        FMath::RoundToInt((Eye.Y-5.7*Tier)/1800.),Tier);
    if(Grid==Cell)return;
    for(int32 X=Grid.X-1;X<=Grid.X+1;X++)
    for(int32 Y=Grid.Y-1;Y<=Grid.Y+1;Y++)
    {
        const int32 Index=(X%3+3)%3+3*((Y%3+3)%3);
        for(int32 L=0; L<Rain.Num()/9; ++L)
        {
            // Coprime offsets below a half cell keep the camera covered on grid edges.
            const int32 DX=L?((L*757)%1489)-744:0, DY=L?((L*319)%1459)-729:0;
            if(auto* Patch=Rain[Index+9*L])Patch->SetWorldLocation(FVector(X*1800+DX-13.5*Tier,Y*1800+DY+5.7*Tier,300.*Tier));
        }
    }
    Cell=Grid;
}
