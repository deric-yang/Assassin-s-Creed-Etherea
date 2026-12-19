#include "RiverWings.h"
#include "RiverAssets.h"
#include "RiverLights.h"
#include "RiverMode.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Sound/SoundBase.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

namespace
{
    bool MakeBatch(ARiverLights& Stage,FPaperBatch& Group,const FString& Mesh,int32 Instances)
    {
        auto* Model=River::Asset<UStaticMesh>(TEXT("Kit/SM_")+Mesh);
        if(!Model || Instances<1)return false;
        auto* C=River::Movable<UInstancedStaticMeshComponent>(&Stage,Stage.GetRootComponent());
        C->SetVisibility(false);
        C->SetStaticMesh(Model);
        C->SetCastShadow(false);
        C->SetAffectDistanceFieldLighting(false);
        C->SetVisibleInRayTracing(false);
        C->SetHasPerInstancePrevTransforms(true);
        Group.Paper=C;
        Group.Live.Init(FTransform::Identity,Instances);
        C->AddInstances(Group.Live,false,true,false);
        return C->GetInstanceCount()==Instances;
    }
    void CameraCut(ARiverRunner* Runner)
    {
        if(Runner)if(auto* PC=Cast<APlayerController>(Runner->GetController()))
            if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
}

bool FPaperBatch::Draw()
{
    auto* C=Paper.Get();
    if(!C)return false;
    return C->BatchUpdateInstancesTransforms(0,Live,true,true,false);
}
void FRiverWings::Install(ARiverLights& Stage)
{
    static_assert(sizeof(FPaperKey)==32);
    TArray<uint8> Buffer;
    auto Settings=River::Read(TEXT("RiverWings"));
    if(!Settings || Settings->GetIntegerField(TEXT("version"))!=1 ||
       Settings->GetIntegerField(TEXT("frames"))!=Frames || Settings->GetIntegerField(TEXT("stride"))!=Stride ||
       !FFileHelper::LoadFileToArray(Buffer,*(FPaths::ProjectContentDir()/TEXT("River/Data/RiverWings.bin"))) ||
       Buffer.Num()!=int32(sizeof(FPaperKey))*Frames*Stride)
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing crane keys"));
        return;
    }
    Samples.SetNumUninitialized(Frames*Stride);
    FMemory::Memcpy(Samples.GetData(),Buffer.GetData(),Buffer.Num());
    const auto& Names=Settings->GetArrayField(TEXT("meshes"));
    if(Names.Num()!=Parts)return;
    TMap<FString,int32> Slots;
    for(int32 J=0;J<Parts;++J)
    {
        FString Name=Names[J]->AsString();
        if(!Slots.Contains(Name))Slots.Add(Name,Groups.AddDefaulted());
        auto& Group=Groups[Slots[Name]];
        for(int32 I=0;I<Birds;++I)Group.Indices.Add(I*Parts+J);
    }
    for(const auto& Slot:Slots)
    {
        auto& Group=Groups[Slot.Value];
        if(!MakeBatch(Stage,Group,Slot.Key,Group.Indices.Num()))return;
    }
    for(const auto& Raw:Settings->GetArrayField(TEXT("lights")))
    {
        auto& Row=Raw->AsArray();
        if(Row.Num()!=5)return;
        Lamps.Emplace(100.*Row[0]->AsNumber(),100.*Row[1]->AsNumber(),Row[2]->AsNumber(),Row[3]->AsNumber());
        Wake.Add(Row[4]->AsNumber());
    }
    if(Lamps.Num()!=108 || !MakeBatch(Stage,Water,TEXT("RiverLamp"),Lamps.Num()) ||
       !MakeBatch(Stage,Flecks,TEXT("GildedLeaf"),Birds*18))return;
    for(int32 I=0;I<2;++I)
    {
        auto* C=NewObject<UPointLightComponent>(&Stage);
        Stage.AddInstanceComponent(C);
        C->SetupAttachment(Stage.GetRootComponent());
        C->SetMobility(EComponentMobility::Movable);
        C->SetCastShadows(false);
        C->SetIntensityUnits(ELightUnits::Lumens);
        C->SetIntensity(0.f);
        C->SetAttenuationRadius(341.f);
        C->SetLightColor(I?FLinearColor(.673f,.826f,1.f):FLinearColor(1.f,.657f,.316f));
        C->RegisterComponent();
        Flares.Add(C);
    }
    Stage.CraneScore=River::Asset<USoundBase>(TEXT("Audio/S_RiverWings"));
    Score=Stage.CraneScore;
    bReady=true;
    UE_LOG(LogTemp,Display,TEXT("BIAN lantern flight %d cranes %d parts %d lights %d score"),
           Birds,Parts,Lamps.Num(),int(Score.IsValid()));
}

void FRiverWings::ShowBirds(bool bShow)
{
    if(bVisible==bShow)return;
    bVisible=bShow;
    for(auto& Group:Groups)if(Group.Paper.IsValid())Group.Paper->SetVisibility(bShow);
    if(Flecks.Paper.IsValid())Flecks.Paper->SetVisibility(bShow);
    if(!bShow)for(auto& Glow:Flares)if(Glow.IsValid())Glow->SetIntensity(0.f);
}
FTransform FRiverWings::Sample(int32 Piece,double At) const
{
    const double K=FMath::Clamp(At*Rate,0.,double(Frames-1));
    const int32 A=FMath::Min(FMath::FloorToInt(K),Frames-2);
    FTransform Value;
    Value.Blend(Samples[A*Stride+Piece].Transform(),Samples[(A+1)*Stride+Piece].Transform(),K-A);
    return Value;
}
void FRiverWings::Begin(ARiverRunner& Watcher,double Time)
{
    if(!bReady)return;
    Guest=&Watcher;
    Epoch=Time;
    if(RibbonEpoch<0.)RibbonEpoch=Time;
    bWatching=true;
    bOpen=true;
    Cut=-1;
    ++Plays;
    BeatMask=0;
    if(auto* A=Playback.Get())A->FadeOut(.327f,0.f);
    if(Score.IsValid())
    {
        Playback=UGameplayStatics::SpawnSound2D(&Watcher,Score.Get(),.65f,1.f);
        if(Playback.IsValid())++CueCount;
    }
    Advance(Time);
    UE_LOG(LogTemp,Display,TEXT("BIAN wings begin %d"),Plays);
}
void FRiverWings::Leave(ARiverRunner& Watcher)
{
    if(!bWatching)return;
    bWatching=false;
    ++Exits;
    if(!bOpen)ShowBirds(false);
    if(auto* A=Playback.Get())A->FadeOut(.689f,0.f);
    CameraCut(&Watcher);
}
void FRiverWings::Lights(double Time)
{
    if(!Water.Paper.IsValid())return;
    Shine=0;
    for(int32 I=0;I<Lamps.Num();++I)
    {
        const auto& L=Lamps[I];
        const double S=Time-Wake[I];
        const double Spin=Time*.856+L.W;
        const double Scale=FMath::SmoothStep(0.,.953,S);
        if(Scale>.993)++Shine;
        const FVector P(L.X+4.*FMath::Sin(.764*Spin),L.Y+8.*FMath::Cos(.623*Spin),
            -182.9+1.872*FMath::Cos(2.321*Spin)-16.*(1.-Scale));
        Water.Live[I]=FTransform(FRotator(4.08*FMath::Sin(Spin),L.W*57.+Time*3.56,2.11*FMath::Cos(1.41*Spin)),
                                  P,FVector(L.Z*FMath::Max(.003,Scale)));
    }
    if(Water.Draw() && !Water.Paper->IsVisible())Water.Paper->SetVisibility(true);
}

void FRiverWings::Flight(float Time)
{
    bool bDrawn=true;
    Seen=0;
    for(auto& Group:Groups)
    {
        for(int32 J=0;J<Group.Indices.Num();++J)
        {
            const int32 I=Group.Indices[J];
            FTransform T=Sample(I,Time);
            if(I%Parts==0 && T.GetScale3D().X>.08)++Seen;
            Group.Live[J]=T;
        }
        bDrawn&=Group.Draw();
    }
    if(bDrawn)++PoseTicks;
    else Seen=0;
    for(int32 I=0;I<Flares.Num();++I)
    {
        if(auto* C=Flares[I].Get())
        {
            const FTransform T=Sample(I*Parts,Time);
            C->SetWorldLocation(T.TransformPosition(FVector(.021,0.,-18.)));
            const double View=FMath::SmoothStep(.009,.58,T.GetScale3D().X);
            C->SetIntensity(float(View*(103.2+18.*FMath::Cos(Time*4.83+I*7.671))));
        }
    }
}

void FRiverWings::ShowWake(float Time)
{
    // Painted slivers shed around the wrists. Each is tied to the position
    // at emission, so the trail retains the direction of the previous turn.
    for(int32 I=0;I<Birds;++I)
    {
        for(int32 J=0;J<18;++J)
        {
            const int32 N=18*I+J;
            const double Spin=I*5.326+J*8.127;
            const double Life=1.414+.276*FMath::Cos(Spin*1.76);
            const double F=FMath::Frac(Time/Life+.6180339887*N);
            const double Then=Time-Life*F;
            const double Wing=(J%2)?1.:-1.;
            const FTransform Spot=Sample(I*Parts+(J%2?7:5),Then);
            const FVector Drift(-17.*F*F+F*FMath::Cos(Spin+Time)*16.,
                    F*(29.*FMath::Sin(Spin+.671*Time)+11.*Wing),-84.*F*F+21.*F*FMath::Cos(2.*Spin+Time));
            const FVector Place=Spot.TransformPosition(FVector(-16.,Wing*(37.+28.*FMath::Sin(Spin)),.0))+Drift;
            const double Plume=I<2?1.-FMath::SmoothStep(24.3,26.22,Then-I*2.951):.653;
            const double Strength=FMath::SmoothStep(-180.,-139.,Place.Z)*FMath::SmoothStep(-.02,.13,Then)*
                FMath::SmoothStep(.0,.133,F)*(1.-FMath::SmoothStep(.31,.994,F))*Plume;
            const double Scale=FMath::Max(.001,Strength*Spot.GetScale3D().X*(.334+.11*FMath::Cos(Spin)));
            Flecks.Live[N]=FTransform(FRotator(Spin*21.+F*270.,Wing*F*532.,55.*FMath::Cos(Spin+F*8.)),
                              Place,FVector(Scale));
        }
    }
    Flecks.Draw();
}

void FRiverWings::Advance(double Time)
{
    if(!bReady)return;
    if(RibbonEpoch>=0.)Lights(Time-RibbonEpoch);
    if(!bOpen)return;
    Now=FMath::Clamp(float(Time-Epoch),0.f,float(Span));
    const int32 K=FMath::Min(FMath::FloorToInt(Now*Rate),Frames-1);
    const int32 Shot=int32(Samples[K*Stride+Stride-1].M[7]);
    if(Shot!=Cut)
    {
        Cut=Shot;
        if(bWatching)
        {
            CameraCut(Guest.Get());
            if(Cut>=0 && Cut<8)BeatMask|=1<<Cut;
        }
    }
    Flight(Now);
    ShowWake(Now);
    ShowBirds(true);
    if(Now>=Span)
    {
        ++Endings;
        bOpen=false;
        if(!bWatching)ShowBirds(false);
        UE_LOG(LogTemp,Display,TEXT("BIAN wings end %d seen %d lit %d"),Endings,Seen,Shine);
    }
}
void FRiverWings::Camera(FMinimalViewInfo& View) const
{
    const float Frame=Now*Rate;
    const int32 K=FMath::Min(FMath::FloorToInt(Frame),Frames-2);
    const auto& A=Samples[K*Stride+Stride-1];
    const auto& B=Samples[(K+1)*Stride+Stride-1];
    const float T=(A.M[7]==B.M[7]?Frame-K:0.f);
    View.Location=FMath::Lerp(A.V(),B.V(),T)*100.;
    View.Rotation=(FMath::Lerp(A.V(3),B.V(3),T)*100.-View.Location).Rotation();
    View.AspectRatio=16.f/9.f;
    View.bConstrainAspectRatio=true;
    View.FOV=FMath::Lerp(A.M[6],B.M[6],T);
}
