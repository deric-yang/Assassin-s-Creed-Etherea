#include "RiverHalcyon.h"
#include "RiverTraffic.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverSeason.h"
#include "KingfisherCalls.inl"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundBase.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/FileHelper.h"
#include "Engine/World.h"

namespace Kingfisher
{
    constexpr int32 Width=17;
    // Bind-local axis from the embouchure to the silk knot. The flute
    // rests across the web of the left hand, oblique to the thumb.
    const FVector FluteAxis=FVector(.647,-.747,-.155).GetSafeNormal();
    constexpr double Shaft=621.,Rope=313.8,Span=42.7;
    // Model axes are fore, port and up, in centimetres. The craft face south.
    const FRotator Heading(0.,90.,0.);
    const FVector Amber(726.7,4674.4,-184.);
    const FVector Azure(-726.7,4621.7,-184.);
    FVector At(const FRiverHalcyon::FBoat& Boat,double X,double Y,double Z)
    {
        return Boat.Keel+FVector(-Y,X,Z);
    }
    FVector At(const FRiverHalcyon::FBoat& Boat,const float* A)
    {
        return At(Boat,100.*A[0],100.*A[1],100.*A[2]);
    }
    void Cut(const ARiverRunner& P)
    {
        if(auto* C=Cast<APlayerController>(P.GetController()))
            if(C->PlayerCameraManager)C->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    UStaticMeshComponent* Block(ARiverTraffic* World,const FRiverHalcyon::FBoat& Boat,
                                 const FVector& Offset,const FVector& Size,bool bRound=false)
    {
        auto* C=River::Movable<UStaticMeshComponent>(World,World->GetRootComponent());
        C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,bRound?
            TEXT("/Engine/BasicShapes/Cylinder.Cylinder"):TEXT("/Engine/BasicShapes/Cube.Cube")));
        C->SetWorldLocationAndRotation(Boat.Keel+Heading.RotateVector(Offset),Heading);
        C->SetWorldScale3D(Size*.01);
        return C;
    }
    void Wire(UStaticMeshComponent* C,const FVector& From,const FVector& To,double WidthCm)
    {
        C->SetWorldLocationAndRotation((From+To)*.5,FRotationMatrix::MakeFromZ(To-From).Rotator());
        C->SetWorldScale3D(FVector(WidthCm,WidthCm,FVector::Distance(From,To))*.01);
    }
}
FRiverHalcyon* FRiverHalcyon::Find(const ARiverRunner& P)
{
    return P.Crowd && P.Crowd->Traffic?&P.Crowd->Traffic->Halcyon:nullptr;
}
void FRiverHalcyon::Proxy(int32 I)
{
    using namespace Kingfisher;
    auto& B=Boats[I];
    B.Hull=Block(Lane,B,{-140.85,0.,24.},{778.3,252.8,120.});
    for(double Side:{-1.,1.})
    {
        Block(Lane,B,{0.,Side*102.,349.},{22.,22.,530.});
        Block(Lane,B,{265.,Side*31.,20.},{7.,7.,142.});
        Block(Lane,B,{-419.,Side*75.,167.},{36.,41.,166.});
    }
    Block(Lane,B,{0.,0.,Shaft},{25.,274.,21.});
    for(int J=0;J<5;++J)Block(Lane,B,{265.,0.,-38.+28.*J},{7.,58.,6.});
    B.Bar=Block(Lane,B,{0.,0.,0.},{5.4,2.*Span+11.,5.4});
    B.StandIn=Block(Lane,B,{0.,0.,0.},{29.,40.,174.},true);
    B.Spray=Block(Lane,B,{0.,0.,0.},{34.,34.,108.},true);
    for(auto& Line:B.Wire)Line=Block(Lane,B,FVector::ZeroVector,FVector(1.),true);
}
void FRiverHalcyon::Init(ARiverTraffic& Owner)
{
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("River/Data/HalcyonPath.bin"))) ||
       Bytes.Num()<16 || FMemory::Memcmp(Bytes.GetData(),"HAL1",4))return;
    int32 D[3];
    FMemory::Memcpy(D,Bytes.GetData()+4,sizeof(D));
    if(D[0]<2 || D[0]>18000 || D[1]<1 || D[1]>480 || D[2]!=Kingfisher::Width ||
       Bytes.Num()!=16+D[0]*2*D[2]*int32(sizeof(float)))return;
    Frames=D[0];Hz=D[1];Duration=double(Frames-1)/Hz;
    Curve.SetNumUninitialized(Frames*2*D[2]);
    FMemory::Memcpy(Curve.GetData(),Bytes.GetData()+16,Bytes.Num()-16);
    if(!ReadLenses(TEXT("HalcyonEyes.bin"),"KIN1",0.,Duration))return;
    Lane=&Owner;
    Boats[0].Keel=Kingfisher::Amber;
    Boats[1].Keel=Kingfisher::Azure;
    bBlocks=FParse::Param(FCommandLine::Get(),TEXT("RiverTrial")) ||
        FParse::Param(FCommandLine::Get(),TEXT("KingfisherBlocks"));
    for(int32 I=0;I<2;++I)
    {
        if(bBlocks)Proxy(I);
        else if(!Decorate(I))
        {
            UE_LOG(LogTemp,Error,TEXT("BIAN failed to load Kingfisher assets"));
            return;
        }
    }
    bReady=true;
    Pose();
    UE_LOG(LogTemp,Display,TEXT("BIAN swings %d samples at %d Hz   study=%d"),Frames,Hz,int32(bBlocks));
}
bool FRiverHalcyon::Place(const ARiverRunner& P) const
{
    const FVector Feet=P.GetActorLocation()-FVector(0.,0.,92.);
    return bReady && FMath::Abs(Feet.Z+36.)<32. &&
        FVector::Dist2D(FVector(FMath::Abs(Feet.X),Feet.Y,0.),FVector(1018.5,5081.9,0.))<146.;
}
bool FRiverHalcyon::Use(ARiverRunner& P)
{
    if(!Place(P))return false;
    Bank=P.GetActorLocation().X>0?0:1;
    P.SetActorRotation(FRotator(0.,Bank?0.:180.,0.));
    P.NoteTime=0;
    if(P.Crowd)P.Crowd->ClearHearing();
    P.BeginMove(ERunnerMove::Halcyon,float(Duration),P.GetActorLocation());
    bGuided=true;
    Clock=0.;
    ++Tours;
    WireError=BarError=Reed=Tip=0.;
    Silence(.067f);
    Stems=Lines=Strokes=0;
    Mix(P,0.f);
    Seen=0;LastLens=INDEX_NONE;
    for(int I=0;I<2;++I)
    {
        Air[I]=Swim[I]=Caught[I]=Broke[I]=0;
        Apex[I]=Gap[I]=0.;
        Grips[I]=Foam[I]=Kicks[I]=0;
        Boats[I].Flight=-100.f;
    }
    Pose();
    Kingfisher::Cut(P);
    return true;
}
void FRiverHalcyon::Release(ARiverRunner& P,bool bRoam)
{
    if(!bGuided)return;
    bGuided=false;
    if(!bRoam)Silence(.23f);
    if(P.Crowd)P.Crowd->ClearHearing(.13f);
    if(P.MoveTime>=P.MoveDuration)++Done;
    else if(bRoam)++Roamed;
    else ++Left;
    if(P.GetController())P.GetController()->SetControlRotation(FRotator(-11.,Bank?-32.:212.,0.));
    Kingfisher::Cut(P);
}
void FRiverHalcyon::Step(float Dt)
{
    if(!bReady)return;
    auto* P=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(Lane,0));
    if(bGuided && P)Clock=FMath::Min(Duration,double(P->MoveTime+Dt));
    else
    {
        if(Clock+Dt>=Duration)Silence(.039f);
        Clock=FMath::Fmod(Clock+Dt,Duration);
    }
    Hour=P && P->Weather?P->Weather->TimeOfDay:0.f;
    if(P && !bBlocks)Mix(*P,Dt);
    Pose();
}
void FRiverHalcyon::Pose()
{
    double U=FMath::Clamp(Clock*Hz,0.,double(Frames-1));
    int32 K=FMath::Min(Frames-2,FMath::FloorToInt(U));
    constexpr int32 N=Kingfisher::Width;
    for(int32 I=0;I<2;++I)
    {
        const float* Base=Curve.GetData()+N*(2*K+I);
        float A[N];
        for(int32 J=0;J<N;++J)A[J]=FMath::Lerp(Base[J],Base[J+N*2],float(U-K));
        Body(I,A);
    }
}
void FRiverHalcyon::Body(int32 I,const float* A)
{
    using namespace Kingfisher;
    auto& B=Boats[I];
    B.Swing=A[0];
    B.Angle=A[7];
    B.Body=At(B,A+4);
    B.Grip=At(B,A+1);
    B.Turn=FRotator(A[7],90.+A[8],0.).Quaternion()*FRotator(0.,-90.,0.).Quaternion();
    const float Prev=B.Flight;
    B.Flight=A[14];B.Entry=A[15];
    if(bBlocks)
    {
        B.Bar->SetWorldLocationAndRotation(B.Grip,FRotator(B.Swing,90.,0.));
        B.StandIn->SetWorldLocationAndRotation(B.Body,FRotator(A[7],90.+A[8],0.));
        for(int32 J=0;J<2;++J)
        {
            const double Side=J?-Span:Span;
            Wire(B.Wire[J],At(B,0.,Side,Shaft),B.Grip+FVector(-Side,0.,0.),2.75);
        }
        const float Life=B.Flight-B.Entry;
        B.Spray->SetVisibility(Life>-.14f && Life<.64f);
        if(B.Spray->IsVisible())
        {
            const float D=FMath::Sin((Life+.14f)*PI/.78f);
            B.Spray->SetWorldScale3D(FVector(.48f+Life,.48f+Life,1.62f*D));
            B.Spray->SetWorldLocation(FVector(B.Keel.X,B.Keel.Y+(I?877.4:901.5),B.Keel.Z+79.*D));
        }
    }
    if(!bBlocks)
    {
        B.Bar->SetWorldLocationAndRotation(B.Grip,FRotator(B.Swing,90.,0.));
        // Hidden counterweights lift the primary feathers at the top of each swing.
        const double Lift=12.+.234*FMath::Abs(B.Swing)+.024*FMath::Abs(A[16])+
            6.4*FMath::Exp(-6.*FMath::Square(B.Flight-B.Entry));
        for(int J=0;J<2;++J)
            B.Wing[J]->SetRelativeRotation(FRotator(0.,0.,J?Lift:-Lift));
        const double Life=Clock-KingfisherCalls::Water[I];
        const bool bShow=Life>-.01 && Life<2.54;
        if(B.Spray->IsVisible()!=bShow)B.Spray->SetVisibility(bShow);
        if(bShow)
        {
            B.Crown->SetScalarParameterValue(TEXT("Event"),float(FMath::Max(0.,Life)));
            B.Crown->SetScalarParameterValue(TEXT("Evening"),Hour);
            B.Crown->SetScalarParameterValue(TEXT("Pulse"),float(FMath::SmoothStep(.0,.047,Life)*(1.-FMath::SmoothStep(1.28,2.54,Life))));
            if(bGuided)++Foam[I];
        }
        const bool bWake=A[13]>.0001f;
        if(B.Wake->IsVisible()!=bWake)B.Wake->SetVisibility(bWake);
        if(bWake)
        {
            B.Wake->SetWorldLocation(FVector(B.Body.X,B.Body.Y,B.Keel.Z));
            B.Ripple->SetScalarParameterValue(TEXT("Event"),float(Life));
            B.Ripple->SetScalarParameterValue(TEXT("Evening"),Hour);
            B.Ripple->SetScalarParameterValue(TEXT("Pulse"),A[13]);
            if(bGuided)++Kicks[I];
        }
    }
    if(bGuided)
    {
        WireError=FMath::Max(WireError,FMath::Abs(FVector::Distance(B.Grip,At(B,0.,0.,Shaft))-Rope));
        BarError=FMath::Max(BarError,FVector::Distance(B.Grip,At(B,A+9)+FVector(24.4,0.,0.)));
        if(B.Flight>0 && B.Flight<B.Entry)
        {
            ++Air[I];
            Apex[I]=FMath::Max(Apex[I],B.Body.Z-B.Keel.Z);
        }
        if(Prev<B.Entry && B.Flight>=B.Entry)++Broke[I];
        if(A[13]>.6f)++Swim[I];
        if(B.Flight>13.83 && B.Flight<15.778)++Caught[I];
    }
}
void FRiverHalcyon::View(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    Direct(P,Clock,Out);
}

bool FRiverHalcyon::Decorate(int32 I)
{
    using namespace Kingfisher;
    auto& B=Boats[I];
    const FString Bird=I?TEXT("Turquoise"):TEXT("Oriole");
    auto* Root=Lane->GetRootComponent();
    B.Hull=River::Item(Lane,Root,Bird+TEXT("Barge"));
    B.Bar=River::Item(Lane,Root,TEXT("BirdPerch"));
    if(!B.Hull || !B.Bar)return false;
    B.Hull->SetWorldLocationAndRotation(B.Keel,Heading);
    for(int32 J=0;J<2;++J)
    {
        auto* C=River::Item(Lane,B.Hull,Bird+(J?TEXT("Starboard"):TEXT("Port")));
        if(!C)return false;
        C->SetRelativeLocation(FVector(-13.1,J?-19.3:19.3,Shaft+57.1));
        B.Wing[J]=C;
        auto*& Jet=J?B.Wake:B.Spray;
        Jet=River::Item(Lane,Root,J?TEXT("BirdSwim"):TEXT("BirdCrown"));
        if(!Jet)return false;
        Jet->SetWorldLocationAndRotation(At(B,878.,0.,0.),Heading);
        Jet->SetVisibility(false);
        Jet->SetCastShadow(false);
        Jet->SetBoundsScale(2.25f);
        Jet->SetCullDistance(8580.f);
        Jet->SetVisibleInRayTracing(false);
        auto* M=Jet->CreateDynamicMaterialInstance(0);
        if(!M)return false;
        M->SetScalarParameterValue(TEXT("Energy"),I?.533f:1.f);
        M->SetScalarParameterValue(TEXT("Crawl"),float(J));
        if(J)B.Ripple=M;
        else B.Crown=M;
    }
    auto Wick=[&](FVector P,float Power,float Range,bool Jade,bool Bounce=false)
    {
        auto* L=NewObject<UPointLightComponent>(Lane);
        Lane->AddInstanceComponent(L);
        L->SetupAttachment(B.Hull);
        L->SetMobility(EComponentMobility::Movable);
        L->SetRelativeLocation(P);
        L->SetLightColor(Jade?FLinearColor(.324f,.981f,.879f):FLinearColor(1.f,.482f,.168f));
        L->SetCastShadows(false);
        L->SetIntensityUnits(ELightUnits::Lumens);
        L->SetIntensity(Power);
        L->SetSourceRadius(19.f);
        L->SetSoftSourceRadius(36.f);
        L->SetAttenuationRadius(Range);
        if(Bounce)
        {
            // Broad bank light. Pull detail out of wet silhouettes without a
            // false reflection on the river or a second pool inside the fog.
            L->SetLightingChannels(false,false,true);
            L->SetLightColor(Jade?FLinearColor(.984f,.907f,.841f):FLinearColor(1.f,.852f,.715f));
            L->SetVolumetricScatteringIntensity(0.f);
            L->SetIndirectLightingIntensity(0.f);
            L->SetSourceRadius(69.f);
            L->SetSoftSourceRadius(134.f);
        }
        L->MaxDrawDistance=4740.f;
        L->MaxDistanceFadeRange=920.f;
        L->RegisterComponent();
        ++Lamps;
    };
    Wick(FVector(113.,I?-99.:99.,176.),292.,372.,I==1);
    // Re-aim the stern lamp past the musicians' faces. Soft bounce,
    // isolated from the water reflections. Six lights per boat.
    Wick(FVector(-222.,I?86.:-81.,305.),453.,418.,true,true);
    Wick(FVector(78.,I?-71.:71.,564.),386.,436.,I==1);
    Wick(FVector(-62.,I?127.:-127.,664.),173.,261.,false);
    Wick(FVector(815.,289.,496.),I?1570.f:1190.f,724.f,I==1,true);
    Wick(FVector(585.,-252.,264.),I?566.f:444.f,527.f,I!=1,true);
    return true;
}
void FRiverHalcyon::Station(FResident& N) const
{
    if(!bReady || N.Boat<15 || N.Boat>16)return;
    const auto& B=Boats[N.Boat-15];
    N.Ground=N.Serial<=218?B.Body:Kingfisher::At(B,-422.4,0.,84.);
    N.Yaw=90.f;
    N.Gesture=N.Serial<=218?FName(TEXT("Somersault")):(N.Serial==219?FName(TEXT("Rebound")):FName(TEXT("RiverPipe")));
}
void FRiverHalcyon::Mount(FResident& N)
{
    if(bBlocks || !bReady || N.Serial<217 || N.Serial>220 || !N.Body)return;
    // Shield the players on the stern from the sharp split cast by
    // the bridge when the sun crosses it, retaining sky and reflected key.
    N.Body->SetLightingChannels(N.Serial<=218,false,true);
    if(N.Serial<=218)return;
    const bool bDrum=N.Serial==219;
    for(int J=0;J<(bDrum?2:1);++J)
    {
        const FName Socket=J?TEXT("hand_r"):TEXT("hand_l");
        auto* Tool=River::Item(N.Body->GetOwner(),N.Body,bDrum?TEXT("ReboundStick"):TEXT("BlossomPipe"),Socket);
        if(!Tool)continue;
        Tool->SetLightingChannels(false,false,true);
        const FVector Direction=bDrum?FVector::RightVector:Kingfisher::FluteAxis;
        const auto Q=FRotationMatrix::MakeFromXZ(Direction,FVector::UpVector).ToQuat();
        Tool->SetRelativeTransform(FTransform(Q,J?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5)));
        Tool->SetCullDistance(5310.f);
        ++Tools;
    }
}
void FRiverHalcyon::Move(FResident& N,float Dt) const
{
    const int32 I=N.Boat-15;
    N.Body->SetWorldLocationAndRotation(N.Ground,N.Serial<=218?Boats[I].Turn:FQuat::Identity);
    N.Motion->Pose(N.Gesture,Dt,0.f,.013f,float(Clock/Duration));
}
void FRiverHalcyon::Silence(float Tail)
{
    for(auto& Part:Score)
    {
        if(auto* C=Part.Get())C->FadeOut(Tail,0.f);
        Part.Reset();
    }
    bPlaying=false;
    FloatVolume=0.f;
}
void FRiverHalcyon::Mix(ARiverRunner& P,float Dt)
{
    if(!P.Sound || bBlocks)return;
    const FVector At=P.GetActorLocation();
    const double R=FMath::Min(FVector::Dist(At,Boats[0].Keel),FVector::Dist(At,Boats[1].Keel));
    const bool bNear=R<3290. && !P.bTitle && P.Mode==ERunnerMove::Free;
    float Gain=bGuided?1.f:(bNear?.491f*float(1.-FMath::SmoothStep(590.,3240.,R)):0.f);
    if(P.Crowd && P.Crowd->SpeechTime>0 && !bGuided)Gain*=.431f;
    FloatVolume=bGuided?Gain:FMath::FInterpTo(FloatVolume,Gain,Dt,5.73f);
    if(!bGuided && FloatVolume<.0071f)
    {
        if(bPlaying)Silence(.146f);
        return;
    }
    if(!bPlaying && Clock<Duration-.122)
    {
        bPlaying=true;
        for(int I=0;I<4;++I)
        {
            auto* Sample=P.Sound->Samples.FindRef(FName(KingfisherCalls::Music[I])).Get();
            if(!Sample)continue;
            Score[I]=UGameplayStatics::SpawnSound2D(&P,Sample,KingfisherCalls::Gain[I]*FloatVolume,
                1.f,float(Clock),nullptr,false,true);
            if(bGuided && Score[I].IsValid())++Stems;
        }
    }
    else if(!bGuided)
        for(int I=0;I<4;++I)
            if(auto* C=Score[I].Get())C->SetVolumeMultiplier(FloatVolume*KingfisherCalls::Gain[I]);
}
void FRiverHalcyon::Measure(const ARiverRunner& P)
{
    if(!P.Crowd || bBlocks || !bGuided || Clock<.359)return;
    for(const auto& N:P.Crowd->Locals)
    {
        if(N.Boat<15 || N.Boat>16 || !N.Body || !N.Motion || !N.Motion->Ready(N.Gesture))continue;
        const int I=N.Boat-15;
        const auto& B=Boats[I];
        auto Hand=[&](bool bRight)
        {
            auto T=N.Body->GetSocketTransform(bRight?TEXT("hand_r"):TEXT("hand_l"));
            T.SetLocation(T.TransformPosition(bRight?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5)));
            return T;
        };
        if(N.Serial==220)
        {
            const auto L=Hand(false);
            Reed=FMath::Max(Reed,FVector::Distance(L.TransformPosition(Kingfisher::FluteAxis*16.3),Hand(true).GetLocation()));
        }
        else if(N.Serial==219)
        {
            for(int J=0;J<2;++J)
            {
                auto Hit=Hand(J!=0).TransformPosition(FVector(0.,29.6,0.));
                const double Head=Hit.Z-B.Keel.Z-84.-105.3-3.2;
                if(Head<2.25)++Strokes;
                Tip=FMath::Max(Tip,-Head);
            }
        }
        else if(B.Flight<-.056 || B.Flight>13.564)
        {
            for(int J=0;J<2;++J)
            {
                const double Loss=FVector::Distance(Hand(J!=0).GetLocation(),B.Grip+FVector(J?-24.4:24.4,0.,0.));
                if(Loss>Gap[I] && Loss>.75)
                    UE_LOG(LogTemp,Display,TEXT("BIAN rider %d wrist gap %.2f at %.4f"),I,Loss,Clock);
                Gap[I]=FMath::Max(Gap[I],Loss);
                ++Grips[I];
            }
        }
    }
}
