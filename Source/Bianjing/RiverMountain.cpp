#include "RiverMountain.h"
#include "RiverMountainScore.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverCrowd.h"
#include "RiverSound.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Engine/World.h"
#include "Camera/CameraTypes.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

namespace Lantern
{
    constexpr int Cups=24;
    constexpr double Tau=2.*UE_DOUBLE_PI;
    constexpr double Rail=46.1,Bottom=83.9,Top=794.7,Run=Top-Bottom,Arc=Rail*UE_DOUBLE_PI,Loop=2.*Run+2.*Arc;
    const FVector Plaza(11382.5,3600.,0.),Loft(12271.8,3600.,492.);
    double Sign(int i){return i?1.:-1.;}
    FVector Hub(int i){return FVector(12172.6,3600.+Sign(i)*298.6,607.4);}
    FTransform Pail(int i,double S)
    {
        // The long sides are vertical, the two returns are tangent half circles.
        // The cup opens upwards on the loaded side and tips above the reservoir.
        double D=FMath::Fmod(S,Loop);
        double A=0.,Z=Bottom;
        if(D<Run)Z+=D;
        else if(D<Run+Arc){Z=Top;A=(D-Run)/Rail;}
        else if(D<2.*Run+Arc){Z=Top-(D-Run-Arc);A=UE_DOUBLE_PI;}
        else A=UE_DOUBLE_PI+(D-(2.*Run+Arc))/Rail;
        FVector P(12046.,Hub(i).Y+Rail*FMath::Cos(A),Z+Rail*FMath::Sin(A));
        return FTransform(FQuat(FVector::ForwardVector,A),P);
    }
    float Smooth(float T,float A,float B){return FMath::SmoothStep(A,B,T);}
    float Active(int I,float T)
    {
        float V=0.f;
        for(const auto& G:LanternScore::Gates)
            if(!G.Side || G.Side==Sign(I))
                V+=Smooth(T,G.Begin,G.Begin+.117f)*(1.f-Smooth(T,G.End-.148f,G.End));
        return V;
    }
    void Cut(const ARiverRunner& P)
    {
        const auto* C=Cast<APlayerController>(P.Controller);
        if(C && C->PlayerCameraManager)C->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
}

ARiverMountain::ARiverMountain()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>("Potters"));
}
void ARiverMountain::BeginPlay()
{
    using namespace Lantern;
    Super::BeginPlay();
    auto Make=[this](const TCHAR* K){return River::Item(this,GetRootComponent(),K);};
    Colour=River::Asset<UMaterialParameterCollection>(TEXT("Surfaces/MPC_Mountain"));
    Band=Make(TEXT("FeastRoundel"));
    if(Band)Band->SetWorldLocation(FVector(12034.,3600.,1223.1));
    Jet=Make(TEXT("FeastFlow"));
    if(Jet)
    {
        Jet->SetWorldLocation(FVector(11647.7,3600.,0.));
        Jet->SetCastShadow(false);
        Jet->SetBoundsScale(1.58f);
        Jet->SetVisibility(false);
    }
    bBuilt=Band && Jet && Colour;
    auto Lamp=[this](FVector Where,FLinearColor Tone,float Radius)
    {
        auto* Light=NewObject<UPointLightComponent>(this);
        AddInstanceComponent(Light);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetupAttachment(GetRootComponent());
        Light->SetWorldLocation(Where);
        Light->SetLightColor(Tone);
        Light->SetCastShadows(false);
        Light->SetIntensityUnits(ELightUnits::Lumens);
        Light->SetSourceRadius(14.f);
        Light->SetAttenuationRadius(Radius);
        Light->SetIntensity(0.f);
        Light->RegisterComponent();
        Wicks.Add(Light);
    };
    Lamp(FVector(11903.,3600.,1216.),FLinearColor(1.f,.381f,.115f),473.f);
    for(int i=0;i<2;++i)
    {
        const double D=Sign(i);
        Drives.Add(Make(TEXT("FeastReel")));
        if(Drives[i])Drives[i]->SetWorldLocation(Hub(i));
        bBuilt=bBuilt && Drives[i];
        for(int j=0;j<2;++j)
        {
            auto* Roll=Make(TEXT("FeastRoll"));
            Axles.Add(Roll);
            if(Roll)Roll->SetWorldLocation(FVector(12046.,Hub(i).Y,j?Top:Bottom));
            bBuilt=bBuilt && Roll;
        }
        for(int j=0;j<Cups;++j)
        {
            auto* C=Make(TEXT("FeastBucket"));
            Cases.Add(C);
            bBuilt=bBuilt && C;
        }
        const FLinearColor Tone=i?FLinearColor(.179f,1.f,.735f):FLinearColor(1.f,.205f,.033f);
        Lamp(FVector(11573.,3600.+D*268.,613.),Tone,283.f);
        Lamp(FVector(11606.,3600.+D*294.,102.),Tone,214.f);
        Lamp(FVector(12223.,3600.+D*311.,661.),FLinearColor(1.f,.461f,.169f),205.f);
    }
    Drive(0.);
    Light(-6.f);
}
float ARiverMountain::HandPhase(int32 I) const
{
    return float(FMath::Frac(Turns[I]*4.));
}
void ARiverMountain::Drive(double Step)
{
    using namespace Lantern;
    const double TurnRate=1./10.57+(1./5.6-1./10.57)*Advance;
    ShowPhase=FMath::Fmod(ShowPhase+Step*(.0412+.0799*Advance),1.);
    if(Band)Band->SetWorldRotation(FRotator(0.,360.*ShowPhase,0.));
    for(int i=0;i<2;++i)
    {
        Turns[i]+=Step*(TurnRate+i*(1.-Advance)*.00451);
        const double T=Tau*Turns[i];
        const FQuat Q(FVector::ForwardVector,T);
        if(Drives[i])Drives[i]->SetWorldRotation(Q);
        for(int j=2*i;j<2*i+2;++j)if(Axles[j])Axles[j]->SetWorldRotation(Q);
        for(int j=0;j<Cups;++j)
        {
            auto* C=Cases[i*Cups+j].Get();
            if(C)C->SetWorldTransform(Pail(i,Loop*double(j)/Cups+T*Rail));
        }
    }
}

void ARiverMountain::Light(float T)
{
    using namespace Lantern;
    float Beat=0.f;
    for(const auto& G:LanternScore::Gates)
    {
        const float Lag=T-G.Begin;
        Beat=FMath::Max(Beat,Smooth(Lag,-.094f,.056f)*(1.f-Smooth(Lag,.056f,.472f)));
    }
    const float Gilt=Smooth(T,.183f,4.721f)*(1.f-Smooth(T,29.808f,33.305f));
    if(Colour)
    {
        if(auto* MPC=GetWorld()->GetParameterCollectionInstance(Colour))
        {
            MPC->SetScalarParameterValue(TEXT("Cue"),T);
            MPC->SetScalarParameterValue(TEXT("Gilt"),Gilt);
            MPC->SetScalarParameterValue(TEXT("Beat"),Beat);
        }
    }
    const bool bFlash=T>=0.f && T<31.86f;
    if(Jet && Jet->IsVisible()!=bFlash)Jet->SetVisibility(bFlash);
    Wicks[0]->SetIntensity(52.f+Gilt*128.f+Beat*76.f);
    for(int i=0;i<2;++i)
    {
        const float Tap=Active(i,T);
        const float Pool=Active(i,T-LanternScore::Flight);
        if(Tap>.01f && !Valve[i])++FullGates;
        if(Pool>.01f && !Impact[i])++FullPools;
        Valve[i]=Tap>.01f;
        Impact[i]=Pool>.01f;
        if(Impact[i])
        {
            if(FirstDrop[i]<0.)FirstDrop[i]=T;
            FinalDrop[i]=T;
        }
        const float Shine=Smooth(T,4.97f+.887f*i,5.26f+.887f*i)*(1.f-Smooth(T,30.1f,32.78f));
        Wicks[3*i+1]->SetIntensity(14.f+96.f*Shine+147.f*Tap+Beat*39.f);
        Wicks[3*i+2]->SetIntensity(5.f+233.f*Pool+11.f*Gilt);
        Wicks[3*i+3]->SetIntensity(55.f+29.f*Gilt);
    }
}
void ARiverMountain::Open(ARiverRunner& P,bool bFocus)
{
    if(Playing())Stop(true);
    Age=0.f;
    bDirected=bManual=bFocus;
    bWandering=false;
    if(bFocus)++Starts;
    else ++MarketStarts;
    FullGates=FullPools=0;
    for(int i=0;i<2;++i)
    {
        FirstDrop[i]=FinalDrop[i]=-1.;
        PalmTests[i]=LoadedTests[i]=0;
        PalmError[i]=GripError[i]=0.;
    }
    Light(Age);
    // Keep both bowls spatialised at the mouth of the gate. Camera cuts can
    // cross the upper landing, so use the score as a stable point of reference.
    if(!P.Sound)return;
    const FName Keys[]={"FestivalWind","CopperFall","JadeFall"};
    for(int i=0;i<3;++i)
    {
        USoundBase* Sound=P.Sound->Samples.FindRef(Keys[i]);
        UAudioComponent* Track=nullptr;
        if(Sound)
        {
            if(i==0)Track=UGameplayStatics::SpawnSound2D(this,Sound,bFocus?.554f:.121f,1.f,0.f,nullptr,false,false);
            else Track=UGameplayStatics::SpawnSoundAtLocation(this,Sound,
                FVector(11611.,3600.+Lantern::Sign(i-1)*293.8,142.),FRotator::ZeroRotator,bFocus?.228f:.103f,
                1.f,0.f,P.Sound->FestivalRange(),nullptr,false);
        }
        Mix.Add(Track);
        if(Track){++SoundStarts;if(bFocus)++FocusedStems;}
    }
}
void ARiverMountain::Blend(const ARiverRunner& P)
{
    const float D=float(FVector::Distance(P.GetActorLocation(),Lantern::Plaza));
    const float R=bDirected?1.f:1.f-Lantern::Smooth(D,603.f,3389.f);
    const float Duck=P.Crowd && P.Crowd->SpeechTime>0?.38f:1.f;
    for(int i=0;i<Mix.Num();++i)if(IsValid(Mix[i]))
    {
        const float Weight=i==0?(bDirected?.554f:.297f):(bDirected?.228f:.172f);
        Mix[i]->SetVolumeMultiplier(FMath::Max(.001f,R*Duck*Weight));
    }
}
void ARiverMountain::Stop(bool bImmediate)
{
    for(auto& Track:Mix)if(IsValid(Track))
    {
        if(bImmediate)Track->Stop();
        else Track->FadeOut(.317f,0.f);
        Track->bAutoDestroy=true;
        if(!Track->IsPlaying())Track->DestroyComponent();
    }
    Mix.Empty();
    Age=-6.f;
    bDirected=bWandering=bManual=false;
    Light(Age);
    WaitFor=83.f;
}
void ARiverMountain::Reset()
{
    if(Playing()){if(bManual)++Skips;Stop(true);}
    NearTime=0.f;
}
bool ARiverMountain::Quiet() const
{
    return !Playing() && Mix.IsEmpty() && (!Jet || !Jet->IsVisible()) && !Valve[0] && !Valve[1] && !Impact[0] && !Impact[1];
}
int32 ARiverMountain::Place(const ARiverRunner& P) const
{
    if(!bBuilt)return 0;
    const FVector Feet=P.GetActorLocation()-FVector(0,0,92.);
    if(FMath::Abs(Feet.Z)<41. && FVector::Dist2D(Feet,Lantern::Plaza)<181.)return 1;
    if(FMath::Abs(Feet.Z-492.)<41. && FVector::Dist2D(Feet,Lantern::Loft)<185.)return 2;
    return 0;
}
FString ARiverMountain::Prompt() const
{
    if(Playing())return TEXT("E　重看双龙吐水");
    return Shows>0?TEXT("E　再看鳌山灯市"):TEXT("E　点鳌山灯，唤双龙");
}
bool ARiverMountain::Use(ARiverRunner& P)
{
    const int32 Site=Place(P);
    if(!Site)return false;
    P.SetActorRotation(FRotator(0.,Site==1?0.:180.,0.));
    if(P.Crowd)P.Crowd->ClearHearing();
    P.NoteTime=0.f;
    P.BeginMove(ERunnerMove::Lantern,LanternScore::Length,P.GetActorLocation());
    Open(P,true);
    Lantern::Cut(P);
    return true;
}
void ARiverMountain::Walk(ARiverRunner& P)
{
    if(!bDirected)return;
    bWandering=true;
    ++Walks;
    P.EndMove();
}
void ARiverMountain::Release(ARiverRunner& P,bool bOff)
{
    const bool bFinished=P.MoveTime>=LanternScore::Length && !bOff;
    if(P.Controller)P.Controller->SetControlRotation(FRotator(Place(P)==2?-6.5:11.3,P.GetActorRotation().Yaw,0.));
    Lantern::Cut(P);
    bDirected=false;
    if(bWandering && !bOff){bWandering=false;return;}
    if(bFinished)++Shows;
    else ++Skips;
    Stop(bOff);
}
void ARiverMountain::Tick(float Dt)
{
    using namespace Lantern;
    Super::Tick(Dt);
    auto* P=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(this,0));
    if(!P || !bBuilt)return;
    const double Distance=FVector::Dist2D(P->GetActorLocation(),Plaza);
    WaitFor=FMath::Max(0.f,WaitFor-Dt);
    // Bound the 48 moving parts when the courtyard is beyond the dense mist.
    if(!Playing() && Distance>7530. && !P->bFraming)
    {
        NearTime=0.f;
        Away+=Dt;
        if(Away<.175f)return;
    }
    const float Step=Dt+Away;
    Away=0.f;
    if(!Playing())
    {
        if(WaitFor<=0.f && Distance<2410. && P->Mode==ERunnerMove::Free && !P->bTitle && !P->bMap)NearTime+=Dt;
        else NearTime=0.f;
        if(NearTime>14.73f){Open(*P,false);NearTime=0.f;}
    }
    if(Playing())
    {
        Age=bDirected?P->MoveTime:Age+Dt;
        if(!bDirected && (Age>=LanternScore::Length || Distance>(bManual?6634.:4026.)))
        {
            if(bManual && Age>=LanternScore::Length)++Shows;
            Stop(false);
        }
        else
        {
            Light(Age);
            Blend(*P);
        }
    }
    Advance=FMath::FInterpTo(Advance,Playing()?1.:0.,double(Step),2.1);
    Drive(Step);
}

void ARiverMountain::Measure(const ARiverRunner& P)
{
    if(!P.Crowd || !Playing() || Age<.25f)return;
    using namespace Lantern;
    for(const FResident& N:P.Crowd->Locals)
    {
        if(N.Serial<201 || N.Serial>202 || !N.Body || !N.Body->GetSkeletalMeshAsset())continue;
        const int I=N.Serial-201;
        for(int i=0;i<2;++i)
        {
            const FTransform Bone=N.Body->GetSocketTransform(i?TEXT("hand_r"):TEXT("hand_l"));
            const FVector Palm=Bone.TransformPosition(i?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5));
            const double U=FMath::Frac(double(HandPhase(I))+(i?.5:0.));
            const double W=FMath::SmoothStep(.254,.383,U)*(1.-FMath::SmoothStep(.617,.746,U));
            const double Theta=(U-FMath::SmoothStep(.312,.688,U))*Tau*.25;
            const double D=i?-34.6:34.6;
            const FVector Target=Hub(I)+FVector(16.9+15.4*W,D*FMath::Cos(Theta),D*FMath::Sin(Theta));
            const double Error=FVector::Dist(Palm,Target);
            if(Error>PalmError[I] && Error>1. && PalmTests[I]<30)
                UE_LOG(LogTemp,Display,TEXT("BIAN pump B%d t %.3f palm %d %s goal %s error %.2f"),N.Serial,Age,i,*Palm.ToCompactString(),*Target.ToCompactString(),Error);
            PalmError[I]=FMath::Max(PalmError[I],Error);
            ++PalmTests[I];
            if(W<.0001 && Drives[I])
            {
                // Compare contact directly to a transformed peg in the rendered wheel.
                double Gap=999.;
                for(int j=0;j<8;++j)
                {
                    const double A=j*Tau/8.;
                    const FVector Peg=Drives[I]->GetComponentTransform().TransformPosition(FVector(16.9,34.6*FMath::Cos(A),34.6*FMath::Sin(A)));
                    Gap=FMath::Min(Gap,FVector::Dist(Palm,Peg));
                }
                GripError[I]=FMath::Max(GripError[I],Gap);
                ++LoadedTests[I];
            }
        }
    }
}
namespace Lantern
{
    struct FShot
    {
        double In;
        FVector From,To,Subject,End;
        double Fov,EndFov;
    };
    // Survey, reel, revolving silk, then follow the wave from each mouth to the lotus bowls.
    constexpr int Angles=17;
    static const FShot Cuts[Angles]={
        {0.,{98.06,34.02,3.72},{101.02,35.04,3.98},{120.04,36.,6.82},{119.,36.,6.98},73.,76.},
        {2.285,{123.952,40.218,6.073},{123.47,40.394,6.46},{121.531,38.944,6.04},{121.687,38.955,6.122},59.,57.},
        {3.817,{116.596,35.83,12.339},{116.577,36.213,12.487},{119.506,36.,12.412},{119.34,36.,12.246},51.,47.},
        {5.337,{111.32,31.43,5.484},{111.197,32.036,5.369},{117.25,33.15,7.31},{116.98,33.1,6.517},56.,48.},
        {7.361,{111.913,33.281,3.728},{112.371,34.163,1.209},{116.388,33.162,3.268},{116.164,33.122,.93},66.,57.},
        {9.297,{111.361,40.122,5.462},{111.959,40.682,6.528},{117.147,38.986,7.049},{116.98,38.947,6.625},55.,49.},
        {11.583,{112.574,37.488,1.372},{112.797,37.874,1.019},{116.493,38.94,1.047},{116.21,38.929,.892},57.,51.},
        {13.376,{122.756,34.894,6.093},{122.989,34.795,6.482},{121.849,33.037,6.063},{121.871,33.099,6.117},57.,53.},
        {14.997,{107.171,37.231,3.33},{107.007,34.581,3.596},{117.68,35.433,5.038},{117.92,36.794,5.123},71.,69.},
        {17.941,{112.165,43.113,2.206},{112.791,42.366,2.62},{116.483,37.694,4.925},{116.27,37.348,4.089},81.,77.},
        {19.749,{115.854,35.416,11.684},{116.351,36.711,12.71},{119.563,36.174,12.638},{119.598,36.,12.098},54.,46.},
        {21.367,{102.866,36.19,3.151},{101.648,36.016,4.213},{118.73,36.,6.827},{118.76,36.,6.868},82.,81.},
        {23.553,{110.973,27.641,11.307},{109.558,29.463,10.934},{118.89,36.184,5.781},{118.761,36.126,5.29},76.,73.},
        {25.667,{109.973,36.354,1.628},{109.493,35.779,2.18},{117.77,36.01,4.886},{117.45,36.,5.47},86.,87.},
        {27.281,{110.638,30.884,6.554},{111.891,31.509,5.837},{117.024,32.98,6.681},{117.4,33.074,6.526},47.,51.},
        {28.829,{111.984,40.614,5.986},{111.231,40.059,5.74},{116.99,38.918,6.562},{117.223,38.947,6.046},46.,54.},
        {30.311,{101.03,35.892,4.757},{99.605,36.06,4.012},{118.617,36.,6.57},{119.431,36.,6.43},77.,76.37}
    };
}
void ARiverMountain::Camera(const ARiverRunner& P,FMinimalViewInfo& View) const
{
    using namespace Lantern;
    if(FParse::Param(FCommandLine::Get(),TEXT("PoolStudy")))
    {
        View.Location=FVector(10766.,3600.,461.);
        View.Rotation=(FVector(11627.,3600.,385.)-View.Location).Rotation();
        View.FOV=82.f;
        return;
    }
    int k=0;
    while(k<Angles-1 && P.MoveTime>=Cuts[k+1].In)++k;
    const auto& C=Cuts[k];
    const double End=k+1<Angles?Cuts[k+1].In:LanternScore::Length;
    const double Linear=FMath::Clamp((P.MoveTime-C.In)/(End-C.In),0.,1.);
    const double U=FMath::Lerp(Linear,Linear*Linear*(3.-2.*Linear),.413);
    View.Location=100.*FMath::Lerp(C.From,C.To,U);
    View.Rotation=(100.*FMath::Lerp(C.Subject,C.End,U)-View.Location).Rotation();
    View.FOV=float(FMath::Lerp(C.Fov,C.EndFov,U));
    if(P.MoveTime-C.In<GetWorld()->GetDeltaSeconds())Cut(P);
}
