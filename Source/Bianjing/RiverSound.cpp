#include "RiverSound.h"
#include "RiverEaves.h"
#include "RiverLoam.h"
#include "RiverGarden.h"
#include "RiverSpire.h"
#include "RiverAssets.h"
#include "RiverCrowd.h"
#include "RiverLights.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "RiverMill.h"
#include "Components/AudioComponent.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Sound/SoundBase.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundAttenuation.h"

namespace
{
    enum class FTread : uint8 { Ground, ClayTile, Boardwalk, Cable, Timber };

    // Each span is defined by the very same pieces used to make the ramps.
    // Inspect the actual floor hit in 3D, not the XY footprint of a bridge.
    FTread DeckAt(const FVector& Point)
    {
        struct FSection
        {
            FVector A,B;
            bool bCord;
        };
        static const auto Crossings=[]()
        {
            TArray<FSection> Out;
            const auto Book=River::Read("Lofts");
            if(!Book)return Out;
            for(const auto& Row:Book->GetArrayField(TEXT("walks")))
            {
                const auto& Walk=Row->AsObject();
                const bool bCord=Walk->GetBoolField(TEXT("rope"));
                FVector Last=FVector::ZeroVector;
                int32 Index=0;
                for(const auto& Value:Walk->GetArrayField(TEXT("points")))
                {
                    const auto& P=Value->AsArray();
                    const FVector Next=FVector(P[0]->AsNumber(),P[1]->AsNumber(),P[2]->AsNumber())*100.;
                    if(Index++)Out.Add(FSection{Last,Next,bCord});
                    Last=Next;
                }
            }
            return Out;
        }();
        for(const auto& Span:Crossings)
        {
            const auto Delta=Point-FMath::ClosestPointOnSegment(Point,Span.A,Span.B);
            if(FMath::Abs(Delta.Z)<6. && Delta.SizeSquared2D()<FMath::Square(Span.bCord?25.:70.))
                return Span.bCord?FTread::Cable:FTread::Boardwalk;
        }
        return FTread::Timber;
    }
    FTread Underfoot(const ARiverRunner& Runner)
    {
        if(Runner.Mode!=ERunnerMove::Free)return FTread::Ground;
        const auto& Floor=Runner.GetCharacterMovement()->CurrentFloor;
        if(!Floor.IsWalkableFloor())return FTread::Ground;
        const auto& Hit=Floor.HitResult;
        const auto* Surface=Cast<UStaticMeshComponent>(Hit.GetComponent());
        if(!Surface || !Surface->GetStaticMesh())return FTread::Ground;
        if(River::IsPantile(Surface))return FTread::ClayTile;
        const UMaterialInterface* Mat=Surface->GetMaterial(0);
        if(!Mat)return FTread::Ground;
        const FName Name=Mat->GetFName();
        if(Name==TEXT("M_DeckWorld") || Name==TEXT("M_Deck"))
            return Hit.ImpactPoint.Z>230.?DeckAt(Hit.ImpactPoint):FTread::Timber;
        if(Name==TEXT("M_TimberWorld") || Name==TEXT("M_Timber"))return FTread::Timber;
        return FTread::Ground;
    }
    const TArray<FName>& StreetSounds()
    {
        static const TArray<FName> Cues={"Bare","Pack","Rise","Turn","Drop","Porcelain","Timber","Chip","Shear","Loam","Shoal","Rein","Hoof","Brace","Ford","Handles","MoonChime","ReedChime","CloudChime","SpringBlade","FoldBlade","ShrineBell","Fortune","Rustle","HeelSet","Minnow","Dove","Finch","Skylark","Reeler","BatWind","PotRim","EarthTap","SparrowWing","GongCup","ShangCup","ZhiCup"};
        return Cues;
    }
}
void URiverSound::Open(ARiverRunner* Player)
{
    P=Player;
    NearWater=NewObject<USoundAttenuation>(this);
    NearWater->Attenuation.bAttenuate=true;
    NearWater->Attenuation.bSpatialize=true;
    if(auto* Device=FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(P))
    {
        const int32 Active=Device->GetNumDeviceChannels();
        const int32 Mapped=Device->GetChannelArray().Num();
        NearWater->Attenuation.bSpatialize=Active>1 && Active==Mapped;
    }
    NearWater->Attenuation.AttenuationShapeExtents=FVector(420.,0.,0.);
    NearWater->Attenuation.FalloffDistance=925.f;
    Playhouse=NewObject<USoundAttenuation>(this);
    Playhouse->Attenuation=NearWater->Attenuation;
    Playhouse->Attenuation.AttenuationShapeExtents=FVector(726.,0.,0.);
    Playhouse->Attenuation.FalloffDistance=2170.f;
    Previous=P->GetActorLocation();
    FFileHelper::LoadFileToArray(Heights,*(FPaths::ProjectContentDir()/TEXT("River/Data/RainHeight.bin")));
    FFileHelper::LoadFileToArray(HighRain,*(FPaths::ProjectContentDir()/TEXT("River/Data/HighRain.bin")));
    UE_LOG(LogTemp,Display,TEXT("BIAN rain heights %d %d"),Heights.Num(),HighRain.Num());
    const TCHAR* Layers[]={TEXT("RoofRain"),TEXT("Canal"),TEXT("Market"),TEXT("Rigging"),TEXT("Eaves"),
        TEXT("Banquet"),TEXT("Sunken"),
        TEXT("Survey"),TEXT("Plunge"),TEXT("Straw"),TEXT("WatchBell"),TEXT("Flywheel"),
        TEXT("FestivalWind"),TEXT("CopperFall"),TEXT("JadeFall"),
        TEXT("RiverSwift"),TEXT("Belay"),TEXT("ArchWake"),
        TEXT("KingfisherReed"),TEXT("KingfisherDrum"),TEXT("AmberCascade"),TEXT("AzureCascade"),
        TEXT("Board1"),TEXT("Board2"),TEXT("Board3"),TEXT("Board4"),
        TEXT("Stone1"),TEXT("Stone2"),TEXT("Stone3"),TEXT("Stone4"),
        TEXT("Tinder"),TEXT("Float"),TEXT("Pour"),TEXT("Cup"),
        TEXT("Oar1"),TEXT("Oar2"),TEXT("Oar3"),TEXT("Oar4"),TEXT("Gangway"),
        TEXT("Race"),TEXT("SluiceUp"),TEXT("SluiceDown"),TEXT("Axle1"),TEXT("Axle2"),TEXT("Axle3"),TEXT("Axle4"),
        TEXT("Warble"),TEXT("PlayDrum1"),TEXT("PlayDrum2"),TEXT("PlayDrum3"),TEXT("PlayDrum4"),TEXT("WoodClap"),TEXT("Gong"),TEXT("Pan"),TEXT("RainBell"),TEXT("Fanfare"),TEXT("Bloom1"),TEXT("Bloom2"),TEXT("Bloom3"),TEXT("Applause1"),TEXT("Applause2"),TEXT("Applause3"),TEXT("Murmur"),TEXT("Volley1"),TEXT("Volley2"),TEXT("Volley3"),TEXT("Volley4"),TEXT("VolleyNet"),TEXT("DustKick"),
        TEXT("LionHide1"),TEXT("LionHide2"),TEXT("LionHide3"),TEXT("LionHide4"),
        TEXT("LionClash1"),TEXT("LionClash2"),TEXT("LionClash3"),TEXT("LionClash4"),
        TEXT("WheelFlower1"),TEXT("WheelFlower2"),TEXT("WheelFlower3"),TEXT("WheelFlower4"),
        TEXT("Husk1"),TEXT("Husk2"),TEXT("Husk3"),TEXT("Husk4"),
        TEXT("Flake1"),TEXT("Flake2"),TEXT("Flake3"),TEXT("Flake4"),
        TEXT("Droplet1"),TEXT("Droplet2"),TEXT("Droplet3"),TEXT("Droplet4"),
        TEXT("Handle1"),TEXT("Handle2"),TEXT("Handle3"),TEXT("Handle4"),
        TEXT("Burnish1"),TEXT("Burnish2"),TEXT("Burnish3"),TEXT("Burnish4"),
        TEXT("PaperPull1"),TEXT("PaperPull2"),TEXT("PaperPull3"),TEXT("PaperPull4"),
        TEXT("SilkPuff1"),TEXT("SilkPuff2"),TEXT("SilkPuff3"),TEXT("SilkPuff4"),
        TEXT("PaperSpoke1"),TEXT("PaperSpoke2"),TEXT("PaperSpoke3"),TEXT("PaperSpoke4"),
        TEXT("SilkJunk1"),TEXT("SilkJunk2"),TEXT("SilkJunk3"),TEXT("SilkJunk4"),
        TEXT("SpringLeaf1"),TEXT("SpringLeaf2"),TEXT("SpringLeaf3"),TEXT("SpringLeaf4"),
        TEXT("KnottedBells1"),TEXT("KnottedBells2"),TEXT("KnottedBells3"),TEXT("KnottedBells4"),
        TEXT("Sip1"),TEXT("Sip2"),TEXT("Sip3"),TEXT("Sip4"),TEXT("PearlWindow")};
    auto Bank=[&](FName Name,int32 Count)
    {
        for(int32 I=1;I<=Count;I++)
        {
            const FString ID=Name.ToString()+FString::FromInt(I);
            if(auto* Wave=River::Asset<USoundBase>(FString(TEXT("Audio/S_"))+ID))Samples.Add(FName(*ID),Wave);
            else UE_LOG(LogTemp,Warning,TEXT("BIAN missing sound %s"),*ID);
        }
    };
    for(const FName Key:StreetSounds())Bank(Key,4);
    Bank("DryFringe",4);Bank("WoodKey",4);Bank("ChestLid",4);
    Bank("PanTile",4);Bank("Footbridge",4);Bank("Hawser",4);
    Bank("Halt",4);Bank("Fright",4);Bank("Shield",2);Bank("Keep",2);Bank("Outrider",4);
    for(int32 I=0;I<UE_ARRAY_COUNT(Layers);++I)
    {
        USoundBase* Clip=River::Asset<USoundBase>(FString(TEXT("Audio/S_"))+Layers[I]);
        if(!Clip)continue;
        Samples.Add(Layers[I],Clip);
        if(I<7)
        {
            // Keep independent loops alive even when no longer near a boat or eave.
            auto* Bed=UGameplayStatics::CreateSound2D(P,Clip,.006f,1.f,0.f,nullptr,false,false);
            if(Bed)
            {
                Beds.Add(Layers[I],Bed);
                if(I<3 || I>=5)
                {
                    Bed->SetLowPassFilterFrequency(19000.f);
                    Bed->SetLowPassFilterEnabled(true);
                }
                const float Intro[]={.321f,.009f,.266f,.004f,.006f,.001f,.001f};
                Bed->FadeIn(2.3f,Intro[I],0.f,EAudioFaderCurve::SCurve);
            }
        }
    }
    if(!Beds.IsEmpty())OpenScenery();
    if(!Beds.IsEmpty() && !FParse::Param(FCommandLine::Get(),TEXT("NoDistrictMusic")))OpenScore();
}
int32 URiverSound::Playing() const
{
    int32 Count=0;
    for(const auto& Pair:Beds)if(IsValid(Pair.Value.Get()) && Pair.Value->IsPlaying())++Count;
    return Count;
}
void URiverSound::Cue(FName Sound)
{
    // Short hand interactions use numbered variations. The unsuffixed
    // family name is never itself a sound asset.
    if(StreetSounds().Contains(Sound) && P)
    {
        ++Events;
        const float Gain=Sound=="Rustle"?.218f:Sound=="Fortune"?.517f:Sound=="ShrineBell"?.54f:.55f;
        Theatre(Sound,P->GetActorLocation()+P->GetActorForwardVector()*35.f,Gain);
        return;
    }
    if(USoundBase* Take=Samples.FindRef(Sound))
    {
        ++Events;
        float Gain=Sound=="Survey"?.71f:(Sound=="Plunge"?.548f:.76f);
        float Pitch=1.f;
        if(Sound=="Tinder" || Sound=="Float" || Sound=="Pour" || Sound=="Cup")
        {
            Gain=Sound=="Tinder"?.484f:Sound=="Float"?.434f:Sound=="Cup"?.355f:.498f;
            Gain*=Rng.FRandRange(.942f,1.056f);
            Pitch=Rng.FRandRange(.941f,1.036f);
        }
        UGameplayStatics::PlaySound2D(P,Take,Gain,Pitch);
    }
}
void URiverSound::Sweep(const FVector& At,float Power)
{
    if(FVector::DistSquared(At,P->GetActorLocation())>1450.*1450.)return;
    const FName Dips[]={"Oar1","Oar2","Oar3","Oar4"};
    int32 Pool[4],Count=0;
    for(int I=0;I<4;++I)
        if(I!=Blade && I!=OldBlade && Samples.Contains(Dips[I]))Pool[Count++]=I;
    if(!Count)return;
    const int32 Which=Pool[Rng.RandRange(0,Count-1)];
    if(Which==Blade || Which==OldBlade)++OarRepeats;
    ++Oars;
    OldBlade=Blade;Blade=Which;
    const float Focus=P->Mode==ERunnerMove::Offer?.196f:1.f;
    const float Gain=Focus*(.084f+.193f*Power)*Rng.FRandRange(.916f,1.053f);
    UGameplayStatics::PlaySoundAtLocation(P,Samples.FindRef(Dips[Which]),At,Gain,Rng.FRandRange(.89f,1.04f),0,NearWater);
}
void URiverSound::LowerRamp(const FVector& At)
{
    if(FVector::DistSquared(At,P->GetActorLocation())>1450.*1450.)return;
    if(USoundBase* CueWave=Samples.FindRef("Gangway"))
    {
        ++Ramps;
        UGameplayStatics::PlaySoundAtLocation(P,CueWave,At,.252f,Rng.FRandRange(.963f,1.039f),0,NearWater);
    }
}
void URiverSound::DrawWater(const FVector& At,bool bOpening)
{
    if(USoundBase* Wave=Samples.FindRef(bOpening?FName("SluiceUp"):FName("SluiceDown")))
    {
        ++GateSounds;
        UGameplayStatics::PlaySoundAtLocation(P,Wave,At,.549f,Rng.FRandRange(.991f,1.012f),0,NearWater);
    }
}

void URiverSound::MillMix(const FVector& Here,float Duck)
{
    if(!P->Mill || !P->Mill->Ready())return;
    const auto& M=*P->Mill;
    const FVector Axle(-5723.6,2684.,6.);
    const FVector Race=Axle+FVector(37.,84.,-178.);
    const int32 Now=M.Turns*8+FMath::FloorToInt(M.Roll/45.f);
    const bool bHit=PreviousStroke>=0 && PreviousStroke!=Now;
    PreviousStroke=Now;
    const float Near=1-FMath::SmoothStep(1040.f,1810.f,float(FVector::Distance(Here,Axle)));
    if(Near<=0.f)
    {
        if(WhiteWater && WhiteWater->IsPlaying())WhiteWater->FadeOut(.45f,0.f);
        WhiteWater=nullptr;
        return;
    }
    const float Power=(.041f+.254f*M.Current)*Duck*Near*(P->Mode==ERunnerMove::Sluice?.573f:1.f);
    MaxStream=FMath::Max(MaxStream,Power);
    if(!IsValid(WhiteWater) || !WhiteWater->IsPlaying())
    {
        if(USoundBase* Wave=Samples.FindRef("Race"))
            WhiteWater=UGameplayStatics::SpawnSoundAtLocation(P,Wave,Race,FRotator::ZeroRotator,
                .016f,.943f,0.f,NearWater,nullptr,true);
    }
    if(IsValid(WhiteWater))
    {
        WhiteWater->SetVolumeMultiplier(Power);
        WhiteWater->SetPitchMultiplier(.836f+.157f*M.Current);
        WhiteWater->SetLowPassFilterEnabled(true);
        WhiteWater->SetLowPassFilterFrequency(FMath::Lerp(13700.f,3070.f,Enclosure));
    }
    if(!bHit || Near<.51f)return;
    const FName SamplesByHub[]={"Axle1","Axle2","Axle3","Axle4"};
    int32 Choices[4],N=0;
    for(int I=0;I<4;++I)
        if(I!=LastHub && I!=OlderHub && Samples.Contains(SamplesByHub[I]))Choices[N++]=I;
    if(!N)return;
    const int32 Pick=Choices[Rng.RandRange(0,N-1)];
    ++WheelStrokes;
    if(Pick==LastHub || Pick==OlderHub)++StrokeRepeats;
    OlderHub=LastHub;LastHub=Pick;
    UGameplayStatics::PlaySoundAtLocation(P,Samples.FindRef(SamplesByHub[Pick]),Axle,
        (.154f+.191f*M.Current)*Duck*Rng.FRandRange(.94f,1.052f),Rng.FRandRange(.81f,.969f),0,NearWater);
}
void URiverSound::Footfall(const FVector& At,float Speed,bool bLanding)
{
    const double X=At.X,Y=At.Y,Z=At.Z;
    const bool bSteps=FMath::Abs(X)>972 && FMath::Abs(X)<1201 &&
        (FMath::Abs(Y-2150)<110 || FMath::Abs(Y+3800)<110);
    const bool bPassage=(X>=-4519 && X<=-3883 && Y>=-3897 && Y<=-3648 && Z>605) ||
        (X>=-4139 && X<=-3883 && Y>=-3650 && Y<=-2645 && Z>693) ||
        (X>=-4379 && X<=-3883 && Y>=-2645 && Y<=-1580 && Z>475);
    const bool bLoft=(X>=-5550 && X<=-4232 && Y>=517 && Y<=3131 && Z>485);
    const bool bDyerWood=bLoft ||
        (X>=-5826 && X<=-4989 && Y>=1888 && Y<=2596 && Z>141 && Z<258) ||
        (X>=-5503 && X<=-5255 && Y>=3583 && Y<=3796 && Z<42) ||
        (X>=-3549 && X<=-3286 && Y>=3655 && Y<=4543) ||
        (X>=-5537 && X<=-5304 && Y>=623 && Y<=1387) ||
        (X>=-4484 && X<=-4253 && Y>=1754 && Y<=2516) ||
        (X>=-5502 && X<=-5257 && Y>=2896 && Y<=3092);
    const bool bTower=(X>3100 && X<4660 && Y>-3128 && Y<-1940 && Z>530) ||
        (X>4450 && X<4730 && Y>-1940 && Y<-641 && Z>310) ||
        (X>1840 && X<2336 && Y>-1438 && Y<-880 && Z>470);
    const int32 Pagoda=River::CourtAt(At);
    const double Above=Pagoda==INDEX_NONE?Z:Z-River::Courts[Pagoda].Foot.Z;
    const bool bGallery=Pagoda!=INDEX_NONE && Above>=352. && Above<=River::GalleryZ+109. &&
        (At-River::Courts[Pagoda].Foot).Size2D()<(Above>River::GalleryZ+65.?687.:553.);
    const FTread Floor=Underfoot(*P);
    const bool bBridge=Floor==FTread::Boardwalk;
    const bool bTile=Floor==FTread::ClayTile;
    const bool bCord=Floor==FTread::Cable;
    const bool bRooftop=bTile || bBridge || bCord;
    const bool bWood=bGallery || bTower || bDyerWood || P->Mode==ERunnerMove::Passage || bPassage || (FMath::Abs(X)<1740 && FMath::Abs(Y)<460) ||
        (FMath::Abs(X)<1540 && FMath::Abs(Y+6200)<251) ||
        (X>=-3530 && X<=-3100 && Y>=-566 && Y<=-394 && Z>158 && Z<389) ||
        (X>1930 && X<4500 && Y>-885 && Y<-550 && Z>158) ||
        (X>4780 && X<5410 && FMath::Abs(Y)<138 && Z>1100) ||
        (X>=-2841 && X<=-1894 && Y>=580 && Y<=1440 && Z>119) ||
        (!bSteps && FMath::Abs(X)>856 && FMath::Abs(X)<1199 && Z<80);
    const bool Timber=!bRooftop && (bWood || Floor==FTread::Timber);
    const FName Tiles[]={"PanTile1","PanTile2","PanTile3","PanTile4"};
    const FName Spans[]={"Footbridge1","Footbridge2","Footbridge3","Footbridge4"};
    const FName Lines[]={"Hawser1","Hawser2","Hawser3","Hawser4"};
    const FName Wood[]={"Board1","Board2","Board3","Board4"};
    const FName Paving[]={"Stone1","Stone2","Stone3","Stone4"};
    const FName Earth[]={"Loam1","Loam2","Loam3","Loam4"};
    const FName Margin[]={"Shoal1","Shoal2","Shoal3","Shoal4"};
    const bool AtRoad=!Timber && !bRooftop && FMath::Abs(Z-92.15)<5.2;
    const float Clay=AtRoad?River::Soil(At):0.f;
    const bool Soft=Clay>.51f;
    const bool Wet=Soft && River::Saturation(At)>.496f;
    const FName* Set=bTile?Tiles:bCord?Lines:bBridge?Spans:Timber?Wood:Wet?Margin:Soft?Earth:Paving;
    if(AtRoad && P->Garden.IsValid())P->Garden->FootMark(bLanding,Speed,Clay,Wet);
    FName Pool[4];
    int32 Count=0;
    for(int32 I=0;I<4;I++)
    {
        if(Set[I]==Last || Set[I]==PreviousTake || !Samples.Contains(Set[I]))continue;
        Pool[Count++]=Set[I];
    }
    if(!Count)return;
    const FName Key=Pool[Rng.RandRange(0,Count-1)];
    if(Last==Key || PreviousTake==Key)++Repeats;
    PreviousTake=Last;Last=Key;
    ++Steps;
    if(bTile)++RoofSteps;
    else if(bBridge)++BridgeSteps;
    else if(bCord)++CableSteps;
    else if(Timber)++Boards;
    else if(Wet)++ShoreSteps;
    else if(Soft)++ClaySteps;
    else ++StoneSteps;
    const float Weight=bLanding?1.18f:FMath::Clamp(Speed/330.f,.69f,1.07f);
    // Match the short contact, not the length of the tail. The four
    // board takes differ by almost 5 dB in their first 50 milliseconds.
    const float Attack=(bRooftop || Soft)?1.f:Timber?(Key=="Board2"?.788f:Key=="Board3"?1.18f:1.f):
        (Key=="Stone1"?.766f:Key=="Stone2"?.94f:1.095f);
    const float Base=bTile?.467f:bBridge?.589f:bCord?.398f:Timber?.925f:Wet?.617f:Soft?.743f:.559f;
    const float Gain=Base*Attack*Weight*Rng.FRandRange(.937f,1.052f);
    const float Pitch=Rng.FRandRange(.942f,1.053f);
#if WITH_EDITOR
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverFoley")))
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN tread %d %s %.6f %.6f %d"),Steps,*Key.ToString(),Pitch,Gain,int32(bLanding));
        if(FParse::Param(FCommandLine::Get(),TEXT("RiverTreadSurvey")))
        {
            const auto& Ground=P->GetCharacterMovement()->CurrentFloor;
            auto* Surface=Cast<UStaticMeshComponent>(Ground.HitResult.GetComponent());
            UE_LOG(LogTemp,Display,TEXT("BIAN tread survey %d %s %s %s %s %d"),Steps,
                *GetNameSafe(Surface?Surface->GetStaticMesh():nullptr),*GetNameSafe(Surface?Surface->GetMaterial(0):nullptr),
                *At.ToCompactString(),*Ground.HitResult.ImpactPoint.ToCompactString(),int32(Ground.IsWalkableFloor()));
        }
    }
#endif
    UGameplayStatics::PlaySound2D(P,Samples.FindRef(Key),Gain,Pitch);
}
// Let the mother's choice have a sound in the room. Do not trigger over
// the answer itself. The same performance can be heard on a later visit.
void URiverSound::Bower(const FVector& At,float Dt)
{
    static const FVector Window(-25110.9,405.,-1938.);
    const float Distance=FVector::Distance(At,Window);
    if(Distance>1930.f)
    {
        if(bHeardPearl && IsValid(PearlWindow))PearlWindow->FadeOut(.87f,0.f);
        bHeardPearl=false;
    }
    if(!bHeardPearl && Distance<597.f && P->Mode==ERunnerMove::Free && !P->bMap &&
       P->Eaves && !P->Eaves->Recital.Active() && P->Eaves->Journal.Satchel.Contains(TEXT("LarkPass")))
    {
        if(USoundBase* Sound=Samples.FindRef("PearlWindow"))
        {
            PearlWindow=UGameplayStatics::SpawnSoundAtLocation(P,Sound,Window,FRotator::ZeroRotator,
                .723f,1.f,0.f,Playhouse,nullptr,true);
            bHeardPearl=true;
            PearlOrigin=FPlatformTime::Seconds();
            if(bListen)UE_LOG(LogTemp,Display,TEXT("BIAN pearl window %d duration %.2fs"),IsValid(PearlWindow)?1:0,Sound->Duration);
        }
    }
    const bool Music=IsValid(PearlWindow) && PearlWindow->IsPlaying();
    const float Local=Music?1.f-FMath::SmoothStep(559.f,1530.f,Distance):0.f;
    PearlBlend=FMath::FInterpTo(PearlBlend,Local,Dt,Local>PearlBlend?4.f:1.64f);
    if(Music && bHeardPearl)
    {
        const bool Voice=P->Eaves && P->Eaves->Recital.Active();
        PearlWindow->AdjustVolume(.23f,FMath::Max(.0001f,Local*(Voice?.39f:1.f)));
    }
}

float URiverSound::PearlPhase() const
{
    // The live device, including under fixed-step capture, advances in
    // real seconds. Give the audio queue one small render buffer of lead.
    if(PearlOrigin<0. || !IsValid(PearlWindow) || !PearlWindow->IsPlaying())return -1.f;
    return FMath::Clamp(float((FPlatformTime::Seconds()-PearlOrigin-.037)/23.25),0.f,1.f);
}

void URiverSound::Mix(float Dt)
{
    const FVector At=P->GetActorLocation();
    const auto* Walk=P->GetCharacterMovement();
    Pace+=Dt;
    const float Dist=FVector::Dist2D(At,Previous);
    Previous=At;
    if(Walk->IsMovingOnGround() && P->Mode==ERunnerMove::Free)
    {
        if(Dist>.1f && Dist<96)Span+=Dist;
        const float Speed=P->GetVelocity().Size2D();
        const float Step=Speed>454?119.f:(Speed>220?87.f:66.f);
        const auto* M=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance());
        const bool bStep=M && M->bTravelling?M->bStrideContact:Span>=Step;
        if(bFalling || (Speed>36 && bStep && Pace>.14f))
        {
            Footfall(At,Speed,bFalling);
            Span=Pace=0;
        }
    }
    else Span=0;
    bFalling=Walk->IsFalling();
    const float OldArrival=Arrival;
    Arrival=FMath::Min(4.f,Arrival+Dt);
    if(OldArrival<2.85f)
    {
        // The first buffer can arrive at different times on each device. Keep
        // the master fade separate from the per-room gain of each layer.
        const float SoftStart=FMath::SmoothStep(.786f,2.827f,Arrival);
        for(const auto& Pair:Beds)
            if(IsValid(Pair.Value.Get()))Pair.Value->SetVolumeMultiplier(.006f+.774f*SoftStart);
    }
    Fade+=Dt;
    if(Fade<.154f)return;
    const float Elapsed=Fade;
    Fade=0.f;
    Bower(At,Elapsed);
    PlayDistrict(At*.01,Elapsed);
    const float X=At.X*.01,Y=At.Y*.01,H=At.Z*.01;
    const float Water=1-FMath::SmoothStep(7.f,29.f,FMath::Abs(X));
    const float Paper=.69f*(1-FMath::SmoothStep(5.1f,16.f,FMath::Abs(Y+33.25f)))*
        (1-FMath::SmoothStep(11.f,22.f,FMath::Abs(X+38.f)));
    // Let the bridge market die away on the banks. Small groups gather
    // at the academy steps, incense court and pitch-pot flags, not on
    // the exposed walkways above them.
    const auto Voices=[X,Y](float CX,float CY,float Range)
    {
        const float D=FMath::Sqrt(FMath::Square(X-CX)+FMath::Square(Y-CY));
        return 1.f-FMath::SmoothStep(Range*.15f,Range,D);
    };
    const float Market=FMath::Max(Paper,(1-FMath::SmoothStep(6.f,31.f,FMath::Abs(Y)))*FMath::SmoothStep(-56.f,-26.f,X)*(1-FMath::SmoothStep(110.f,146.f,X)));
    const float Away=FMath::Max(FMath::SmoothStep(46.f,101.f,FMath::Abs(Y)),FMath::SmoothStep(72.f,116.f,FMath::Abs(X)));
    const float Neighbours=.123f*Voices(-72,-111,21)+.115f*Voices(-111,-49,17)+.344f*Voices(159,-188,38)
        +.135f*Voices(27,181,24)+.109f*Voices(-151,-205,27)+.099f*Voices(139,224,20);
    const float Edge=FMath::Min(FMath::Abs(FMath::Abs(Y)-7.3f),FMath::Abs(FMath::Abs(X)-23.f));
    const bool bTeaRoom=X>-28.48f && X< -19.07f && Y>5.84f && Y<14.48f && H<7.06f;
    const bool bCovered=bTeaRoom || (X>53.5f && X<61.5f && H<6.8f)||(X>24 && X<46 && Y>-8.6f && Y<-5.5f && H<3.25f);
    // Sample the same projected field as the rain material, with a 2.3 m
    // collar around the listener. A single post must not close the mix.
    float Cover=bCovered?1.f:0.f;
    float Drip=1-FMath::SmoothStep(1.f,5.5f,Edge);
    if(HasRainMap())
    {
        const float Ear=H+.631f;
        auto Tap=[&](float DX,float DY)
        {
            // Choose the atlas on the projected ray, just like the drop and its
            // impact. Each of the four spires now has its own measured silhouette.
            const float U=X+DX+Ear*.045f,V=Y+DY-Ear*.019f;
            if(HighRain.Num()==1024*1024 && (U< -69.f || U>156.f || FMath::Abs(V)>94.f))
            {
                const int32 I=FMath::FloorToInt((U+256.f)*2.f);
                const int32 J=FMath::FloorToInt((V+256.f)*2.f);
                if(I>=0 && I<1024 && J>=0 && J<1024)
                    return FMath::SmoothStep(.055f,.41f,float(HighRain[I+J*1024])*(72.f/256.f)-4.f-Ear);
            }
            const int32 I=FMath::FloorToInt((U+96)*4);
            const int32 J=FMath::FloorToInt((V+128)*4);
            if(I<0 || I>=1024 || J<0 || J>=1024)return 0.f;
            return FMath::SmoothStep(.055f,.41f,float(Heights[I+J*1024])*.125f-4.f-Ear);
        };
        float Near=0.f, Far=0.f;
        for(int32 I=0;I<8;I++)
        {
            const float A=I*(UE_PI*.25f);
            const float U=FMath::Cos(A),V=FMath::Sin(A);
            Near+=Tap(.594f*U,.594f*V);
            Far+=Tap(2.34f*U,2.34f*V);
        }
        Cover=Tap(0.f,0.f)*.294f+Near*.068f+Far*.02025f;
        const float Share=(Near+Far)/16.f;
        Drip=4*Share*(1-Share);
    }
    if(Cover>.76f)++CoveredTicks;
    if(Cover<.12f)++OpenTicks;
    if(Drip>.46f)++EdgeTicks;
    Enclosure=FMath::FInterpTo(Enclosure,Cover,Elapsed,3.94f);
    if(Arrival<2.3f)return;
    // Keep the room at the same distance through the pause between
    // the two voices. The pause is where the tiny paper, reed and bell
    // sounds have to be heard. Reopen the room as the lens draws back.
    const auto* Company=P->Crowd.Get();
    const float Visit=Company && Company->Breeze.Active()?FMath::SmoothStep(.0f,.91f,Company->Listening):.0f;
    const float Close=Visit>.001f?Visit*float(Company->Breeze.DetailWeight()):0.f;
    const bool Speaking=(Company && Company->SpeechTime>.0f) || (P->Eaves && P->Eaves->Recital.Active());
    const float Voice=Speaking?.64f:1.f;
    const float Pages=P->Mode==ERunnerMove::Courtyard?.768f:1.f;
    const float Duck=FMath::Min(Voice,1.f-.36f*Visit)*(P->bHelp || P->bMap?.68f:Pages);
    MillMix(At,Duck);
    Waterways(At,Duck*(Speaking?.55f:1.f));
    if(!Speaking && H< -17.f && X< -190.f)TradeSounds(At*.01);
    auto Change=[this,Duck](FName Name,float Gain)
    {
        if(UAudioComponent* C=Beds.FindRef(Name))C->AdjustVolume(.291f,FMath::Max(.001f,Gain*Duck));
    };
    auto Shade=[this](FName Key,float Cutoff)
    {
        if (UAudioComponent* C=Beds.FindRef(Key))C->SetLowPassFilterFrequency(FMath::Lerp(19000.f,Cutoff,Enclosure));
    };
    Shade("RoofRain",3500.f);
    Shade("Canal",3280.f);
    Shade("Market",5100.f);
    const float Arena=P->Mode==ERunnerMove::Halcyon?.517f:P->Mode==ERunnerMove::Grain?.476f:P->Mode==ERunnerMove::Lantern?.546f:P->Mode==ERunnerMove::Cuju?.644f:(P->Mode==ERunnerMove::Watch?.592f:1.f);
    const bool bLamp=P->Mode==ERunnerMove::Offer;
    const auto* Stage=P->RiverLights.Get();
    const bool bFlight=bLamp && Stage && Stage->Watching();
    const float Climb=bFlight?FMath::SmoothStep(2.51f,9.78f,Stage->Wings.Now):0.f;
    // Keep a continuous river bed while the trolley comes to a stop.
    // The two feet land at 5.02 and 5.12, followed by cloth settling.
    const float Touch=P->Mode==ERunnerMove::Roller?
        FMath::SmoothStep(4.18f,4.68f,P->MoveTime)*(1.f-FMath::SmoothStep(5.29f,5.91f,P->MoveTime)):0.f;
    const float Weather=bFlight?.383f:(bLamp?.487f:Arena);
    const float Wharf=P->Mode==ERunnerMove::Halcyon?.37f:P->Mode==ERunnerMove::Grain?.421f:bFlight?FMath::Lerp(.309f,.045f,Climb):(bLamp?.334f:1.f);
    const float Height=FMath::SmoothStep(9.f,30.f,H);
    const float Well=FMath::SmoothStep(3.78f,14.1f,-H)*(1.f-FMath::SmoothStep(-179.f,-161.f,X));
    const float Hall=1.f-FMath::SmoothStep(11.5f,39.6f,FMath::Abs(Y+134.6f));
    const float Window=FMath::SmoothStep(44.36f,75.f,X)*(1.f-FMath::SmoothStep(103.f,128.f,X));
    const float Loft=FMath::SmoothStep(8.6f,26.f,H);
    const float Gallery=Hall*Window*(1.f-.749f*Loft)*
        (1.f-.461f*FMath::SmoothStep(4.82f,22.47f,FMath::Abs(Y+134.6f)));
    if(UAudioComponent* C=Beds.FindRef("Banquet"))
        C->SetLowPassFilterFrequency(FMath::Lerp(1970.f,14400.f,Gallery));
    Change("Banquet",.516f*Gallery+.11f*Voices(88.35f,-133.57f,40.3f)*(1.f-Loft));
    Change("Sunken",.461f*Well*(1.f-.53f*PearlBlend));
    const float Under=1.f-Well*.982f;
    Change("RoofRain",Under*Weather*(1.f-.34f*Touch)*(1.f-.33f*Close)*FMath::Lerp(.321f+.042f*Height,.138f,Enclosure));
    // The deck of the high bridge is almost seven metres above the
    // stream. Keep the current near the ferry and the swimmer's ears.
    const float Below=FMath::Lerp(1.f,.417f,FMath::SmoothStep(1.2f,5.67f,H));
    Change("Canal",Wharf*Arena*(1.f-.63f*Touch)*(1.f-.47f*Visit-.184f*Close)*(.001f+.334f*Water*Below));
    Change("Market",.174f*Well*Voices(-221.f,-13.f,47.f)+.18f*Voices(36.f,-134.6f,35.f)+Wharf*(FMath::Lerp(.036f,.002f,Away)+.304f*(Market+Neighbours))*
        (1-.44f*FMath::SmoothStep(5.f,11.f,H))*(1.f-.78f*Height)*(bTeaRoom?.46f:1.f));
    Change("Rigging",Wharf*(1.f-.29f*Touch)*.166f*Water*Water*FMath::Sqrt(Below)*
        (1.f-.948f*FMath::SmoothStep(62.f,112.f,FMath::Abs(Y))));
    Change("Eaves",Under*Weather*(1.f-.28f*Visit-.38f*Close)*(.004f+.151f*Drip+(bTeaRoom?.043f:.014f)*Enclosure));
}

void URiverSound::Theatre(FName Key,const FVector& At,float Gain)
{
    if(!P || !Playhouse || Gain<=.0001f)return;
    const bool bDrum=Key=="PlayDrum";
    const bool bBall=Key=="Volley";
    const bool bCreek=Key=="Husk" || Key=="Flake" || Key=="Droplet" || Key=="Sip";
    const bool bPrint=Key=="Handle" || Key=="Burnish" || Key=="PaperPull";
    const bool bBlown=Key=="SilkPuff" || Key=="PaperSpoke" || Key=="SilkJunk" || Key=="SpringLeaf" || Key=="KnottedBells";
    const bool Street=StreetSounds().Contains(Key);
    const int32 Choices=(Street || bBlown || bPrint || bDrum || bCreek || bBall || Key=="LionHide" || Key=="LionClash" || Key=="WheelFlower")?4:((Key=="Applause" || Key=="Bloom")?3:1);
    FName Take=Key;
    if(Choices>1)
    {
        FName Pool[4];
        int32 Count=0;
        const FName Prior=Recent.FindRef(Key),Older=Earlier.FindRef(Key);
        for(int32 I=1;I<=Choices;I++)
        {
            const FName Choice(*(Key.ToString()+FString::FromInt(I)));
            if(Choice!=Prior && (Choices<4 || Choice!=Older))Pool[Count++]=Choice;
        }
        Take=Pool[Show.RandRange(0,Count-1)];
        if(Take==Prior)++Reprises;
        Earlier.Add(Key,Prior);
        Recent.Add(Key,Take);
    }
    if(USoundBase* Wave=Samples.FindRef(Take))
    {
        const bool Tuned=Key=="GongCup" || Key=="ShangCup" || Key=="ZhiCup";
        const float Vary=Tuned?.0012f:(bBall || bDrum)?.024f:(Key=="Fanfare"?.004f:.013f);
        if(bDrum)++Drums;
        if(bBall)++Kicks;
        if(Key=="Bloom")++Flashes;
        if(Key=="Applause")++CrowdBursts;
        if(Key=="VolleyNet")++Net;
        const float Vol=Gain*Show.FRandRange(.96f,1.039f);
        const float Pitch=Show.FRandRange(1.f-Vary,1.f+Vary);
        if((Street || Take.ToString().StartsWith(TEXT("Keep")) || Take.ToString().StartsWith(TEXT("Outrider")) ||
            Take.ToString().StartsWith(TEXT("Halt")) || Take.ToString().StartsWith(TEXT("Shield")) || Take.ToString().StartsWith(TEXT("Fright"))) && FParse::Param(FCommandLine::Get(),TEXT("RiverFoley")))
            UE_LOG(LogTemp,Display,TEXT("BIAN street %s %.5f %.6f %.6f"),*Take.ToString(),P->Clock,Pitch,Vol);
        if(bBlown && FParse::Param(FCommandLine::Get(),TEXT("RiverFoley")))
            UE_LOG(LogTemp,Display,TEXT("BIAN toy %s %.5f %.6f %.6f"),*Take.ToString(),P->Clock,Pitch,Vol);
        UGameplayStatics::PlaySoundAtLocation(P,Wave,At,Vol,Pitch,0,Street?NearWater.Get():Playhouse.Get());
    }
}
