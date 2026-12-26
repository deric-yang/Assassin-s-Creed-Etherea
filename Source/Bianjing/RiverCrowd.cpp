#include "RiverCrowd.h"
#include "RiverEaves.h"
#include "RiverPenny.h"
#include "RiverWard.h"
#include "RiverOutrider.h"
#include "RiverMountain.h"
#include "RiverRevels.h"
#include "RiverCourt.h"
#include "RiverPassage.h"
#include "RiverAssets.h"
#include "RiverSeason.h"
#include "Components/PointLightComponent.h"
#include "RiverMode.h"
#include "RiverLaneShow.h"
#include "RiverParade.h"
#include "RiverMill.h"
#include "RiverMotion.h"
#include "RiverGaits.h"
#include "RiverTraffic.h"
#include "GrainLayout.inl"
#include "GrainBells.inl"
#include "KingfisherCalls.inl"
#include "Components/SkeletalMeshComponent.h"
#include "Camera/CameraTypes.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundAttenuation.h"

namespace
{
    // The closest point on a hairpin can be on the other side of the
    // street. Slide the final step along the actual wagon in that case.
    // Rounded corners avoid a sudden change of side at the back wheel.
    FVector2D ClearWheel(FVector2D Step,const ARiverTraffic& Street,double Radius)
    {
        for(const auto& C:Street.Carts)
        {
            if(FVector2D::DistSquared(Step,FVector2D(C.Seat))>FMath::Square(567.))continue;
            for(const auto* Box:{C.Cab,C.Tongue,C.Animal})
            {
                if(!Box)continue;
                const FTransform& Pose=Box->GetComponentTransform();
                const FVector2D E(Box->GetUnscaledBoxExtent());
                const FVector2D At(Pose.InverseTransformPosition(FVector(Step,0.)));
                FVector2D Offset=At-FVector2D(FMath::Clamp(At.X,-E.X,E.X),FMath::Clamp(At.Y,-E.Y,E.Y));
                const double R=Offset.Size();
                if(R>=Radius)continue;
                if(R>UE_KINDA_SMALL_NUMBER)Offset*=(Radius-R)/R;
                else if(E.X-FMath::Abs(At.X)<E.Y-FMath::Abs(At.Y))
                    Offset.X=(At.X<0.?-1.:1.)*(E.X+Radius)-At.X;
                else Offset.Y=(At.Y<0.?-1.:1.)*(E.Y+Radius)-At.Y;
                Step+=FVector2D(Pose.TransformVector(FVector(Offset,0.)));
            }
        }
        return Step;
    }
    float TimeTo(const FMarketStop& A,const FMarketStop& B,const FResident& N)
    {return FVector2D::Distance(A.XY,B.XY)/N.Speed;}
}
ARiverCrowd::ARiverCrowd()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Market")));
    Speech=CreateDefaultSubobject<UAudioComponent>(TEXT("NearVoice"));
    Speech->SetupAttachment(RootComponent);
    Speech->bAutoActivate=false;
    Speech->bAllowSpatialization=true;
    Speech->bOverrideAttenuation=true;
    Speech->AttenuationOverrides.bAttenuate=true;
    Speech->AttenuationOverrides.bSpatialize=true;
    Speech->AttenuationOverrides.AttenuationShapeExtents=FVector(510,0,0);
    Speech->AttenuationOverrides.FalloffDistance=1130;
}
void ARiverCrowd::BeginPlay()
{
    Super::BeginPlay();
    Mien.Load();
    Screen.Read();
    Reflection=NewObject<UPointLightComponent>(this);
    AddInstanceComponent(Reflection);
    Reflection->SetupAttachment(RootComponent);
    Reflection->SetMobility(EComponentMobility::Movable);
    Reflection->SetLightingChannels(false,false,true);
    Reflection->SetCastShadows(false);
    Reflection->SetSourceRadius(53.f);
    Reflection->SetAttenuationRadius(269.f);
    Reflection->SetVolumetricScatteringIntensity(0.f);
    Reflection->SetIndirectLightingIntensity(0.f);
    Reflection->SetIntensityUnits(ELightUnits::Candelas);
    Reflection->SetIntensity(0.f);
    Reflection->RegisterComponent();
    if(auto* Device=FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(this))
    {
        // Some offline backends advertise 8 directions on a stereo stream.
        // A 3D map built for those directions silently drops the entire voice.
        // Retain physical distance rolloff on every backend, including that one.
        const int32 Active=Device->GetNumDeviceChannels();
        const int32 Mapped=Device->GetChannelArray().Num();
        const bool bPan=Active>1 && Active==Mapped;
        Speech->AttenuationOverrides.bSpatialize=bPan;
        UE_LOG(LogTemp,Display,TEXT("BIAN voice channels=%d directions=%d spatial=%d"),Active,Mapped,bPan);
    }
    Traffic=GetWorld()->SpawnActor<ARiverTraffic>();
    if(Traffic)AddTickPrerequisiteActor(Traffic);
    bQuiet=FParse::Param(FCommandLine::Get(),TEXT("RiverQuiet"));
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverEmpty")))return;
    RainShields=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/River/Surfaces/MPC_Umbrellas.MPC_Umbrellas"));
    if(auto Data=River::Read(TEXT("Responses")))
    {
        for(const auto& Field:Data->Values)
        {
            const FString TagName(Field.Key.ToView());
            auto Row=Field.Value->AsObject();
            USoundBase* Clip=River::Asset<USoundBase>(TEXT("Audio/VO_")+TagName);
            if(!Row || !Clip)continue;
            Replies.Add(TagName,Clip);
            ReplyOwner.Add(TagName,Row->GetStringField(TEXT("owner")));
            ReplyText.Add(TagName,Row->GetStringField(TEXT("subtitle")));
        }
    }
    if(!FParse::Param(FCommandLine::Get(),TEXT("PlainCrowd")))
    {
        if(const auto Fits=River::Read(TEXT("Millinery")))
        {
            for(const auto& Value:Fits->GetArrayField(TEXT("pieces")))
            {
                const auto Pair=Value->AsObject();
                const auto Key=Pair->GetStringField(TEXT("id"));
                const auto Model=Pair->GetStringField(TEXT("model"));
                Millinery.Emplace(Key,TPair<FString,FString>(Model,Pair->GetStringField(TEXT("piece"))));
            }
        }
    }
    auto Workshop=River::Read("Workshop");
    auto Quays=River::Read(TEXT("Landings"));
    TSharedPtr<FJsonObject> Source=River::Read("Riverfolk");
    if(!Source.IsValid()){UE_LOG(LogTemp,Warning,TEXT("BIAN missing Riverfolk data"));return;}
    auto Data=Source->GetArrayField(TEXT("residents"));
    if(const auto Quarters=River::Read(TEXT("Littoral")))
        Data.Append(Quarters->GetArrayField(TEXT("residents")));
    Locals.Reserve(Data.Num());
    TSet<FString> Seen;
    for(const auto& V:Data)
    {
        const auto& Row=V->AsObject();
        FResident N;
        N.Key=Row->GetStringField(TEXT("id"));
        if(Seen.Contains(N.Key))continue;
        Seen.Add(N.Key);
        N.Serial=FCString::Atoi(*N.Key.Mid(1));
        // The face and livery share a cast key. A distinct local performance
        // supplies its own pair of spoken words and timed mouth samples.
        // Tasks, shouts, friendships and player history use the character ID.
        if(!Row->TryGetStringField(TEXT("cast"),N.CastKey))N.CastKey=N.Key;
        if(!Row->TryGetStringField(TEXT("reading"),N.ReadingKey))N.ReadingKey=N.CastKey;
        if(Row->HasField(TEXT("seat")))N.Seat=100.f*Row->GetNumberField(TEXT("seat"));
        N.Personal=Row->GetStringField(TEXT("name"));
        N.Trade=Row->GetStringField(TEXT("trade"));
        N.Words=Row->GetStringField(TEXT("line"));
        N.Kind=Row->GetStringField(TEXT("skin"));
        N.Rhythm=Row->GetStringField(TEXT("rhythm"));
        N.Height=Row->GetNumberField(TEXT("height"));
        N.Width=Row->GetNumberField(TEXT("width"));
        N.Speed=100*Row->GetNumberField(TEXT("speed"));
        N.Timing=Row->GetNumberField(TEXT("timing"));
        N.Dye=Row->GetIntegerField(TEXT("dye"));
        N.Prop=FName(*Row->GetStringField(TEXT("carry")));
        FString Design;
        if(N.Prop=="Umbrella" && Row->TryGetStringField(TEXT("canopy"),Design))N.Canopy=FName(*Design);
        N.Cart.bMarket=N.Prop==TEXT("BambooCart");
        N.Cart.bActive=N.Cart.bMarket || N.Prop==TEXT("PorterCart");
        N.bWatch=Row->GetBoolField(TEXT("bridge"));
        if(Row->HasField(TEXT("pitch")))N.Pitch=FName(*Row->GetStringField(TEXT("pitch")));
        N.bFamily=Row->HasField(TEXT("company")) && Row->GetStringField(TEXT("company"))==TEXT("Family");
        N.bChild=Row->HasField(TEXT("child")) && Row->GetBoolField(TEXT("child"));
        if(N.bChild)N.Stature=Row->GetNumberField(TEXT("stature"));
        if(Row->HasField(TEXT("grade")))
        {
            const auto& Gr=Row->GetObjectField(TEXT("grade"));
            N.GradeAxis=FMath::Clamp(Gr->GetIntegerField(TEXT("axis")),0,1);
            for(const auto& V2:Gr->GetArrayField(TEXT("knots")))
            {
                const auto& K=V2->AsArray();
                N.Grade.Emplace(100*K[0]->AsNumber(),100*K[1]->AsNumber());
            }
        }
        if(Row->HasField(TEXT("partner"))) N.Pair=Row->GetIntegerField(TEXT("partner"))-1;
        if(Row->HasField(TEXT("boat")))N.Boat=Row->GetIntegerField(TEXT("boat"));
        if(N.Boat==14 || (N.Boat>=15 && N.Boat<=16 && Traffic && Traffic->Halcyon.bReady) || (N.Boat>=0 && Traffic && Traffic->Fleet.IsValidIndex(N.Boat)))++Crew;
        for(const auto& Place:Row->GetArrayField(TEXT("places")))
        {
            const auto& A=Place->AsArray();
            FMarketStop S;
            S.XY=FVector2D(A[0]->AsNumber()*100,A[1]->AsNumber()*100);
            S.Hold=A[2]->AsNumber();
            S.Pose=FName(*A[3]->AsString());
            S.Yaw=A[4]->AsNumber();
            N.Stops.Add(S);
        }
        if(!N.Stops.Num())continue;
        for(int32 K=0;K<N.Stops.Num();++K)
            N.Cycle+=N.Stops[K].Hold+TimeTo(N.Stops[K],N.Stops[(K+1)%N.Stops.Num()],N);
        N.Offset=Row->GetNumberField(TEXT("phase"));
        const auto& Shift=N.Serial>=193 ? Quays : Workshop;
        if(Shift && Shift->HasField(N.Key))
        {
            const auto& Job=Shift->GetObjectField(N.Key);
            if(Job->HasField(TEXT("reach")))N.WorkSpan=Job->GetNumberField(TEXT("reach"));
            if(Job->HasField(TEXT("steps")))
                for(const auto& Sample:Job->GetArrayField(TEXT("steps")))
                {
                    const auto& FeetSample=Sample->AsArray();
                    if(FeetSample.Num()!=6)continue;
                    N.WorkSteps.Emplace(FeetSample[0]->AsNumber(),FeetSample[1]->AsNumber(),FeetSample[2]->AsNumber(),FeetSample[3]->AsNumber());
                    N.ContactWeights.Add(FeetSample[4]->AsNumber());
                    N.LoadScale.Add(FeetSample[5]->AsNumber());
                }
            for(const auto& Sample:Job->GetArrayField(TEXT("frames")))
            {
                const auto& Values=Sample->AsArray();
                if(Values.Num()!=9)continue;
                auto At=[&Values](int32 K){return FVector(Values[K]->AsNumber(),Values[K+1]->AsNumber(),Values[K+2]->AsNumber());};
                N.ToolFrames.Emplace(FRotationMatrix::MakeFromXZ(At(3),At(6)).ToQuat(),At(0));
            }
            if(!N.WorkSteps.IsEmpty() && N.WorkSteps.Num()!=N.ToolFrames.Num())
            {
                UE_LOG(LogTemp,Error,TEXT("BIAN %s uneven work timeline"),*N.Key);
                continue;
            }
            if(N.ToolFrames.Num()>1)
            {
                N.Prop=FName(*Job->GetStringField(TEXT("prop")));
                N.WorkClip=FName(*Job->GetStringField(TEXT("clip")));
                N.WorkClock=N.Offset*(N.ToolFrames.Num()-1);
            }
        }
        N.Age=N.Offset*N.Cycle;
        N.Yaw=N.Stops[0].Yaw;
        Schedule(N,Locals.Num(),0,false);
        N.Initial=N.Ground;
        Assemble(N);
        Locals.Add(MoveTemp(N));
    }
    Total=Locals.Num();
    Kin.Start(*this);
    Revels=NewObject<URiverRevels>(this);
    Revels->Open(*this);
    Court=NewObject<URiverCourt>(this);
    Court->Open(*this);
    auto Exchanges=River::Read("Exchanges");
    if(Exchanges)
    {
        for(const auto& First:Locals)
        {
            if(!Locals.IsValidIndex(First.Pair) || !Exchanges->HasField(First.Key))continue;
            const auto& Entry=Exchanges->GetObjectField(First.Key);
            const auto Line=Entry->GetStringField(TEXT("line"));
            const auto& Partner=Locals[First.Pair];
            if(Partner.Key!=Entry->GetStringField(TEXT("answer")))continue;
            if(Line!=TEXT("Primary") && (!Replies.Contains(Line) || ReplyOwner.FindRef(Line)!=Partner.Key))continue;
            NextLine.Add(First.Key,Line);
            ++Duets;
        }
    }
    // The two brothers are always within earshot, even when both
    // faces are hidden. Keep the answer in the costume with its bearer.
    for(auto& N:Locals)if(N.Serial==231 || N.Serial==232)
    {
        const int32 Other=Locals.IndexOfByPredicate([&N](const FResident& R){return R.Serial==463-N.Serial;});
        if(Other!=INDEX_NONE)
        {
            N.Pair=Other;
            NextLine.Add(N.Key,TEXT("Primary"));
        }
    }
    // Only households in earshot carry a reply. Spoken words and cues
    // are the other speaker's primary recording.
    for(const auto& N:Locals)if(N.Link.Group!=INDEX_NONE && Locals.IsValidIndex(N.Pair))
    {
        NextLine.Add(N.Key,TEXT("Primary"));
        ++Kin.Voices;
    }
    Breeze.Open(*this);
    UE_LOG(LogTemp,Display,TEXT("BIAN residents=%d voiced=%d active_skins=%d"),Total,VoiceCount,Activated);
}
void ARiverCrowd::Assemble(FResident& N)
{
    if(!Wardrobe.Contains(N.Kind))
    {
        Wardrobe.Add(N.Kind,River::Asset<USkeletalMesh>(TEXT("People/")+N.Kind+TEXT("/SK_")+N.Kind));
    }
    N.Voice=River::Asset<USoundBase>(TEXT("Audio/VO_")+N.ReadingKey);
    if(N.Voice){AudioPool.Add(N.Voice);++VoiceCount;}
    USkeletalMesh* Skin=Wardrobe.FindRef(N.Kind);
    const bool bRod=!N.Canopy.IsNone();
    const bool bHands=N.Serial==141 || N.Serial==143 || (N.Serial>=231 && N.Serial<=234) || bRod || N.Boat>=15 || !N.WorkClip.IsNone();
    if(auto* Face=Mien.Dress(N,bRod,bHands))Skin=Face;
    else if(N.bFamily || N.bChild)return;
    else if(bHands)
    {
        // Fixed hand shapes avoid per-frame morph buffers when the camera
        // crosses visibility zones. Leave the right hand open for passers-by.
        const FString Form=bRod?TEXT("PaperGrip"):TEXT("ToolGrip");
        if(auto* Hand=River::Asset<USkeletalMesh>(TEXT("People/")+N.Kind+TEXT("/")+Form+TEXT("/SK_")+N.Kind+Form))
            Skin=Hand;
    }
    if(!Skin)return;
    N.Body=River::Movable<USkeletalMeshComponent>(this,RootComponent);
    if(N.Expression.bFace || (N.Serial>=138 && N.Serial<=178) || N.Serial==201 || N.Serial==202 || N.Boat==0 || N.Boat>=15 || !N.WorkClip.IsNone())
        N.Body->AddTickPrerequisiteActor(this);
    N.Body->SetSkeletalMeshAsset(Skin);
    N.Body->SetLightingChannels(true,false,true);
    if(N.Serial>=193 && N.Serial<=200 && !N.WorkClip.IsNone())
    {
        N.QuayBody=River::Movable<UCapsuleComponent>(this,RootComponent);
        N.QuayBody->SetCapsuleSize(27.,79.);
        N.QuayBody->SetCollisionObjectType(ECC_WorldDynamic);
        N.QuayBody->SetCollisionResponseToAllChannels(ECR_Ignore);
        N.QuayBody->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        N.QuayBody->CanCharacterStepUpOn=ECB_No;
        N.QuayBody->SetWorldLocation(N.Ground+FVector(0.,0.,80.));
        N.QuayBody->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    }
    N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0,N.Yaw-90,0));
    N.Body->SetWorldScale3D(FVector(N.Width,N.Width,N.Height));
    if(const auto* Fit=Millinery.Find(N.Key);Fit && Fit->Key==N.Kind)
    {
        const auto& Ref=Skin->GetRefSkeleton();
        const int32 HeadIndex=Ref.FindBoneIndex(TEXT("Head"));
        if(HeadIndex!=INDEX_NONE)
        {
            // Pieces use head-relative vertices and mesh-space bind axes.
            // Preserve the resident's scale. Only remove the bind rotation.
            N.Headpiece=River::Item(this,N.Body,Fit->Value,TEXT("Head"));
            if(N.Headpiece)
            {
                N.Headpiece->SetLightingChannels(true,false,true);
                N.Headpiece->SetRelativeRotation(Ref.GetBoneAbsoluteTransform(HeadIndex).GetRotation().Inverse());
                N.Headpiece->SetCullDistance(Fit->Value.StartsWith(TEXT("Sedge"))?6290.f:3550.f);
                N.Headpiece->SetCastShadow(false);
                ++DressedHeads;
            }
        }
    }
    if(N.Serial==222 && Traffic && Traffic->Halcyon.bReady && !Traffic->Halcyon.bBlocks)
    {
        if(auto* Wrap=River::Item(this,N.Body,TEXT("SedgeMantle"),TEXT("spine_03")))
        {
            Wrap->SetCullDistance(3910.f);
            Wrap->SetCastShadow(false);
            ++Traffic->Halcyon.Reeds;
        }
    }
    N.Body->SetAnimInstanceClass(URiverMotion::StaticClass());
    N.Body->VisibilityBasedAnimTickOption=(N.Serial>=231 && N.Serial<=240) || N.bFamily || N.Serial==201 || N.Serial==202 || N.Boat==0 || N.Boat>=15?
        EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones:EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    N.Body->bEnableUpdateRateOptimizations=false;
    N.Body->SetCastShadow(false);
    if(UMaterialInterface* M=River::Asset<UMaterialInterface>(TEXT("People/Livery/MI_")+N.CastKey))
    {
        N.Body->SetMaterial(0,M);
        ++Liveries;
    }
    N.Motion=Cast<URiverMotion>(N.Body->GetAnimInstance());
    if(N.Motion)
    {
        N.Motion->bSmall=N.bChild;
        if(N.bChild)N.Motion->LoadLibrary(N.Kind,{"Rest","Walk","Talk","Wave","Call","Pause","Nod","Point","Jog","Skitter","Cheer"});
        else N.Motion->LoadLibrary(N.Kind,{"Rest","Walk","Talk","Wave","Call","Pause","Pick","Nod","Point","Carry","Push","Sip"});
        if(!N.bChild && !N.bFamily && N.Stops.Num()>1 && !N.Cart.bActive)
            River::Gaits::Select(*N.Motion,N.Kind,"Lane",N.Prop=="Bundle");
        if(N.Key==TEXT("B51") && LayTable())N.Motion->LoadLibrary(N.Kind,{"Brew"});
        if(N.Serial==201 || N.Serial==202 || N.Serial==214)N.Motion->LoadLibrary(N.Kind,{"Windlass"});
        if(N.Serial==213)N.Motion->LoadLibrary(N.Kind,{"ShoreUp"});
        if(N.Seat>0)N.Motion->LoadLibrary(N.Kind,{"Stalls","Clap"});
        if(N.Boat>=15 && Traffic && Traffic->Halcyon.bReady && !Traffic->Halcyon.bBlocks)
        {
            N.Motion->LoadLibrary(N.Kind,{N.Gesture});
            Traffic->Halcyon.Mount(N);
        }
        if(N.Boat==14)N.Motion->LoadLibrary(N.Kind,{"Scull"});
        if(N.Key==TEXT("B120"))N.Motion->LoadLibrary(N.Kind,{"Receive"});
        if(!N.WorkClip.IsNone())
        {
            N.Motion->LoadLibrary(N.Kind,{N.WorkClip});
            N.Gesture=N.WorkClip;
        }
        N.Motion->bCanopy=bRod;
        N.Motion->StartPhase=N.Offset;
        N.Motion->Pose(N.Gesture,0,N.Timing);
        N.bLoaded=true;
        ++Activated;
    }
    if(!N.Prop.IsNone())
    {
        N.Accessory=River::Item(this,RootComponent,(bRod?N.Canopy:N.Prop).ToString());
        if(N.Accessory)
        {
            N.Accessory->SetWorldLocation(N.Ground);
            N.Accessory->SetCastShadow(N.Cart.bActive || bRod);
            if(N.Serial==197 || N.Serial==199)
            {
                const int32 Pieces=N.Serial==197?2:10;
                for(int32 J=0;J<Pieces;++J)
                {
                    const FString Name=J%2?TEXT("VatRing"):(N.Serial==197?TEXT("OilStream"):TEXT("IndigoDrop"));
                    auto* Piece=River::Item(this,RootComponent,Name);
                    if(!Piece)break;
                    Piece->SetVisibility(false);
                    Piece->SetCastShadow(false);
                    Piece->SetVisibleInRayTracing(false);
                    N.Liquid.Add(Piece);
                }
            }
            if(bRod)
            {
                N.Accessory->AttachToComponent(N.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,TEXT("hand_l"));
                const auto Grip=FRotationMatrix::MakeFromZX(FVector::RightVector,FVector::ForwardVector).ToQuat();
                N.Accessory->SetRelativeTransform(FTransform(Grip,FVector(9.8,-1.2,.5)));
                N.Body->AddTickPrerequisiteActor(this);
                ++ParasolCount;
            }
            if(N.Cart.bActive)
            {
                N.Cart.Left=River::Item(this,N.Accessory,TEXT("Wheel"));
                N.Cart.Right=River::Item(this,N.Accessory,TEXT("Wheel"));
                for(auto* Wheel:{N.Cart.Left,N.Cart.Right})
                {
                    if(!Wheel)continue;
                    Wheel->SetRelativeLocation(FVector(0,Wheel==N.Cart.Left?-47:47,32.2f));
                    Wheel->SetRelativeScale3D(FVector(.581f));
                }
            }
        }
    }
}
double ARiverCrowd::Floor(const FVector2D& P)
{
    if(P.X>-2839 && P.X<-1964.9 && P.Y>639.6 && P.Y<1439.4)return 32.4;
    double L=0,H=0;
    if(FMath::Abs(P.Y)<430){L=1700;H=455;}
    else if(FMath::Abs(P.Y+6200)<240){L=1500;H=350;}
    if(L>0 && FMath::Abs(P.X)<L)
    {
        const double U=(P.X/L+1)*12.0;
        const double I=FMath::FloorToDouble(U);
        return H*(1-FMath::Lerp(FMath::Square(I/12.0-1),FMath::Square((I+1)/12.0-1),U-I));
    }
    return 0;
}
double ARiverCrowd::StepHeight(const FResident& N,const FVector2D& XY)
{
    if(N.Grade.IsEmpty())return Floor(XY);
    const double D=N.GradeAxis?XY.Y:XY.X;
    if(D<=N.Grade[0].X)return N.Grade[0].Y;
    for(int32 I=1;I<N.Grade.Num();++I)
    {
        const FVector2D A=N.Grade[I-1],B=N.Grade[I];
        if(D<=B.X)return FMath::Lerp(A.Y,B.Y,(D-A.X)/FMath::Max(.001,B.X-A.X));
    }
    return N.Grade.Last().Y;
}
void ARiverCrowd::Schedule(FResident& N,int32 I,float Dt,bool bPassing,const URiverOutrider* Mount)
{
    if(N.Boat>=15)
    {
        if(Traffic)Traffic->Halcyon.Station(N);
        return;
    }
    if(N.Boat==14)return;
    if(!N.WorkSteps.IsEmpty())
    {
        // A carrier has authored foot contacts on a sloping plank. Crowd
        // avoidance moves bystanders around it instead of sliding the carrier.
        const float Extent=float(N.WorkSteps.Num()-1);
        const int32 At=FMath::Clamp(FMath::FloorToInt(N.WorkClock),0,N.WorkSteps.Num()-2);
        // Wait before a planted foot would step into a visitor. Leave a wider
        // buffer ahead of the load, and hysteresis to prevent shuffling.
        const double Gap=FVector::Dist2D(N.Ground,Visitor);
        const double WaitRadius=N.bWaitClear?86.:77.;
        bool bPause=false;
        if(Dt>0 && Gap<164. && FMath::Abs(N.Ground.Z+90.-Visitor.Z)<131.)
        {
            for(int32 Look=1;Look<=11;Look+=2)
            {
                const int32 Sample=(At+Look)%(N.WorkSteps.Num()-1);
                const FVector Future(N.WorkSteps[Sample]);
                const double Separation=FVector::Dist2D(Future,Visitor);
                if(Separation<WaitRadius && Separation+.08<Gap){bPause=true;break;}
            }
        }
        if(bPause!=N.bWaitClear)
        {
            if(bPause)++N.Waits;
            else ++N.Resumed;
            N.bWaitClear=bPause;
        }
        if(bPause)N.WorkPause+=Dt;
        N.WorkRate=FMath::FInterpTo(N.WorkRate,bPause?.0f:(N.SpeakLeft>0?.36f:1.f),Dt,bPause?10.f:3.f);
        if(!bPause || (Gap>90. && N.WorkRate>.06f))N.WorkClock+=30.f*Dt*N.WorkRate;
        if(N.WorkClock>=Extent){N.WorkClock=FMath::Fmod(N.WorkClock,Extent);++N.WorkCycles;}
        const int32 K=FMath::Clamp(FMath::FloorToInt(N.WorkClock),0,N.WorkSteps.Num()-2);
        const FVector4 Now=FMath::Lerp(N.WorkSteps[K],N.WorkSteps[K+1],N.WorkClock-K);
        const FVector Next(Now.X,Now.Y,Now.Z);
        if(Dt>0)N.Travel+=FVector::Dist2D(Next,N.Ground);
        N.Ground=Next;
        N.Yaw=Now.W;
        N.bWalking=FVector::Dist2D(FVector(N.WorkSteps[K+1]),FVector(N.WorkSteps[K]))>.12;
        N.Gesture=N.WorkClip;
        return;
    }
    if(N.Cart.bActive && N.Stops.Num()==2)
    {
        WheelMarket(N,Dt);
        return;
    }
    // Advance by distance and authored wait time. Watching and direct conversations suspend the local clock.
    // A stall is a working post. Glance at passing traffic between
    // customers without abandoning the counter for a whole boat cycle.
    const bool bCounter=!N.Pitch.IsNone();
    const double Glance=FMath::Fmod(Clock+N.Offset*11.73,9.7);
    const FVector ToVisitor=Visitor-N.Ground;
    const double Toward=bCounter?FRotator::NormalizeAxis(double(ToVisitor.Rotation().Yaw-N.Stops[0].Yaw)):0.;
    const bool bCustomer=bCounter && ToVisitor.SizeSquared2D()<318.*318. &&
        FMath::Abs(Toward)<81. && FMath::Abs(ToVisitor.Z)<184.;
    const bool bLook=bPassing && N.bWatch && FMath::Abs(N.Ground.X)<1420 &&
        (!bCounter || (Glance<2.65 && !bCustomer && N.SpeakLeft<=0));
    // Neighbours make room for a conversation. Only pedestrians arriving
    // from outside the pair's space should yield. Someone in the middle
    // when a remark starts has to be free to finish crossing.
    if(Conversant==INDEX_NONE || N.SpeakLeft>0 || I==Conversant || N.Pair==Conversant)N.bListeningIn=false;
    else if(!N.bListeningIn && N.bWalking && N.Boat<0 && N.Stops.Num()>1 &&
            FMath::Abs(N.Ground.Z-ListenBase.Z+90.)<108. && FVector::DistSquared2D(N.Ground,ListenBase)<650.*650.)
    {
        const FVector Walk=FRotator(0.,N.Yaw,0.).Vector();
        const FVector A(ListenFrom.X,ListenFrom.Y,N.Ground.Z);
        const FVector B(ListenAt.X,ListenAt.Y,N.Ground.Z);
        const double Gap=FMath::PointDistToSegment(N.Ground,A,B);
        const double Margin=(bDuetView?128.:87.)+(!N.Canopy.IsNone()?46.:0.);
        N.bListeningIn=Gap>=Margin && Gap<=Margin+72. &&
            FMath::PointDistToSegment(N.Ground+Walk*(28.+N.Speed*Dt),A,B)<Margin;
    }
    if(!bLook && N.SpeakLeft<=0 && !N.bListeningIn)N.Age+=Dt;
    float T=FMath::Fmod(N.Age,FMath::Max(.01f,N.Cycle));
    if(Traffic && Traffic->Fleet.IsValidIndex(N.Boat))
    {
        const FCanalBoat& B=Traffic->Fleet[N.Boat];
        if(B.Hull)
        {
            if(N.Serial==213 || N.Serial==214)
            {
                N.Ground=B.Hull->GetComponentTransform().TransformPosition(N.Serial==213?Swift::Front:Swift::Aft);
                N.Yaw=B.Hull->GetComponentRotation().Yaw-(N.Serial==213?58.:0.);
                N.Gesture=N.Serial==213?FName("ShoreUp"):FName("Windlass");
                return;
            }
            const FVector Stern=B.bFerry?FVector(-394,3,75):FVector(-455,3,86);
            N.Ground=B.Hull->GetComponentTransform().TransformPosition(Stern);
            if(N.SpeakLeft<=0)N.Yaw=B.Hull->GetComponentRotation().Yaw;
            const FName Act=(N.SpeakLeft>0 || (B.Speed>0 && B.Location.Y>-2020 && B.Location.Y<550))?
                               FName("Call"):(T<1.9f?FName("Point"):FName("Rest"));
            if(Act!=N.Gesture)++N.StateChanges;
            N.Gesture=Act;
            return;
        }
    }
    FVector2D XY=N.Stops[0].XY;
    float Facing=N.Stops[0].Yaw;
    FName Act="Rest";
    bool bMoving=false;
    for(int32 K=0;K<N.Stops.Num();++K)
    {
        const auto& A=N.Stops[K];
        const auto& B=N.Stops[(K+1)%N.Stops.Num()];
        const float Journey=TimeTo(A,B,N);
        if(T<A.Hold || N.Stops.Num()==1)
        {
            XY=A.XY; Facing=A.Yaw;
            const float H=T/FMath::Max(.05f,A.Hold);
            Act=H<.46f?A.Pose:(H>.79f && (I%7==0 || I%11==0)?FName("Wave"):FName("Rest"));
            if(N.Pair>=0)
            {
                const bool bSpeaking=(int32(Clock/4.6f+FMath::Min(I,N.Pair))%2==0)==(I<N.Pair);
                // A real conversation takes precedence over the silent background loop.
                const bool bListening=Locals.IsValidIndex(N.Pair) && Locals[N.Pair].SpeakLeft>0.f;
                Act=bSpeaking && !bListening?FName("Talk"):FName("Nod");
            }
            break;
        }
        T-=A.Hold;
        if(T<Journey)
        {
            bMoving=true;
            XY=FMath::Lerp(A.XY,B.XY,T/Journey);
            Facing=FMath::RadiansToDegrees(FMath::Atan2(B.XY.Y-A.XY.Y,B.XY.X-A.XY.X));
            Act=N.Prop=="Bundle"?FName("Carry"):FName("Walk");
            break;
        }
        T-=Journey;
    }
    if(bLook)
    {
        Facing=90;
        bMoving=false;
        Act=(I%3==0)?FName("Call"):FName("Point");
        if(N.Prop==TEXT("Bundle"))Act=TEXT("Nod");
        ++Listeners;
    }
    if(bLook && Traffic && Traffic->Grain.bReady && Traffic->Grain.Phase>3.63 && Traffic->Grain.Phase<36.8)
    {
        const auto& B=Traffic->Fleet[0];
        Facing=FRotator::NormalizeAxis(float((B.Location+FVector(0.,324.,0.)-N.Ground).Rotation().Yaw));
        if(N.Serial==215)Act=Traffic->Grain.Phase<7.934?FName("Call"):FName("Point");
        if(N.Serial==216)Act=Traffic->Grain.Phase>27.95?FName("Wave"):FName("Rest");
    }
    if(bCounter)
    {
        const double Centre=N.Stops[0].Yaw;
        if(bCustomer)Facing=Centre+FMath::Clamp(.645*Toward,-31.,31.);
        else if(bLook)
        {
            const double Peek=FMath::SmoothStep(.0,.76,Glance)*(1.-FMath::SmoothStep(1.9,2.65,Glance));
            const double Turn=FRotator::NormalizeAxis(Facing-Centre);
            Facing=Centre+FMath::Clamp(Turn,-42.,42.)*Peek;
            Act=(N.Serial&1)?FName("Nod"):FName("Wave");
        }
    }
    if(N.bListeningIn)
    {
        Facing=(ListenAt-N.Ground).Rotation().Yaw;
        bMoving=false;
        Act="Rest";
    }
    if(N.SpeakLeft>0)
    {
        bMoving=false;
        Act=(N.Serial==1 || N.Serial==215)?FName("Call"):(N.Serial==216?FName("Wave"):FName("Talk"));
    }
    if(Traffic && N.Stops.Num()>1 && !N.bWatch && N.Boat<0 && N.Seat<=0. && !N.bFamily)
    {
        const FVector2D Before(N.Ground);
        bool Yielding=false;
        for(const auto& Coach:Traffic->Carts)
        {
            const FVector2D Divert=Coach.Avoidance(FVector(XY,.9),Before);
            if(Divert.SizeSquared()<=.01)continue;
            XY+=Divert;
            Yielding=true;
        }
        if(Mount)
        {
            const FVector2D Divert=Mount->Avoidance(XY,Before,N.Ground.Z);
            if(Divert.SizeSquared()>.01){XY+=Divert;Yielding=true;}
        }
        // A change of waybill or a tight U-turn must not flip a walker
        // straight across the carriage. Leave the road and return on foot.
        if((Yielding || N.bLeavingRoad) && Dt>0.f && !N.Ground.IsNearlyZero())
        {
            FVector2D Shift=XY-Before;
            const double Allowance=Dt*FMath::Clamp(1.46*N.Speed,196.,275.);
            // Keep the speed limit on the first frame outside the
            // avoidance envelope as well, until back on the original path.
            const bool CatchingUp=Shift.SizeSquared()>FMath::Square(Allowance);
            N.bLeavingRoad=Yielding || CatchingUp;
            if(CatchingUp)
            {
                Shift=Shift.GetSafeNormal()*Allowance;
                XY=Before+Shift;
            }
            XY=ClearWheel(XY,*Traffic,40.);
            Shift=XY-Before;
            if(!N.bListeningIn && N.SpeakLeft<=0.)
            {
                if(Shift.SizeSquared()>FMath::Square(Dt*17.))
                {
                    Facing=FMath::RadiansToDegrees(FMath::Atan2(Shift.Y,Shift.X));
                    if(!bMoving)Act=N.Prop=="Bundle"?FName("Carry"):FName("Walk");
                    bMoving=true;
                }
                else if(bMoving){bMoving=false;Act="Rest";}
            }
        }
    }
    N.bWalking=bMoving;
    if(Act!=N.Gesture)++N.StateChanges;
    N.Gesture=Act;
    const FVector Next(XY.X,XY.Y,StepHeight(N,XY)+.9);
    if(Dt>0)N.Travel+=FVector::Dist2D(Next,N.Ground);
    N.Ground=Next;
    if(bDuetView && Conversant!=INDEX_NONE && (I==Conversant || N.Pair==Conversant))
    {
        const float Turn=FRotator::NormalizeAxis(float((Visitor-Next).Rotation().Yaw)-Facing);
        const double Interest=(I==Conversant?28.:9.)*Listening;
        Facing+=FMath::Clamp(double(Turn)*.434,-Interest,Interest);
    }
    N.Yaw=Dt>0?FMath::FixedTurn(N.Yaw,Facing,Dt*220):Facing;
}
#include "RiverAudience.inl"

void ARiverCrowd::Place(FResident& N,ARiverRunner* P,int32 I,float Dt)
{
    if(!N.Body || !N.Motion)return;
    N.Motion->bLane=false;
    if(N.Serial>=FRiverUtterance::First && N.Serial<=FRiverUtterance::Last)
    {
        const bool Addressing=I==Current && SpokenReply.IsEmpty() && N.Gesture==TEXT("Talk");
        N.Motion->Reply.Update(N.Serial,Clock-N.LastCall,Addressing?N.SpeakLeft:0.f,Dt);
    }
    const FVector Viewer=P->GetActorLocation();
    const float Distance=FMath::Min(FVector::Distance(N.Ground,RenderView),FVector::Distance(N.Ground,Viewer));
    bool bVisible=Distance<9200;
    if(N.Boat>=15 && (!Traffic || !Traffic->Halcyon.bReady || Traffic->Halcyon.bBlocks))bVisible=false;
    if(N.Body->IsVisible()!=bVisible)
    {
        N.Body->SetVisibility(bVisible,true);
        N.Body->SetComponentTickEnabled(bVisible);
        if(N.Accessory)N.Accessory->SetVisibility(bVisible,true);
        if(!bVisible)for(auto* Piece:N.Liquid)Piece->SetVisibility(false);
    }
    if(!bVisible){N.Sidestep=FVector2D::ZeroVector;return;}
    // Count eligible poses independently of the equipment/clip load path.
    if((N.Serial>=127 && N.Serial<=129) || N.Serial==133)
    {
        ++N.WorkInRange;
        N.WorkRangeSeconds+=Dt;
    }
    const bool KeyPlayer=N.Serial==141 || N.Serial==143 || (N.Serial>=231 && N.Serial<=240) || N.bFamily || N.Serial==201 || N.Serial==202 || N.Boat==0 || N.Boat>=15;
    // A newly visible walker must already have supports in world space.
    // Otherwise a turn of the camera can expose the last stance they had
    // before the camera looked away, or even the mesh reference pose.
    const bool bContinuousPose=Distance<1900 || KeyPlayer;
    N.Body->VisibilityBasedAnimTickOption=bContinuousPose?
        EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones:EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    const float Interval=bContinuousPose?0.f:(Distance<3800?.045f:.095f);
    if(N.Body->GetComponentTickInterval()!=Interval)N.Body->SetComponentTickInterval(Interval);
    const bool Shadow=Distance<2050;
    if(N.Body->CastShadow!=Shadow)N.Body->SetCastShadow(Shadow);
    if(N.Headpiece && N.Headpiece->CastShadow!=Shadow)N.Headpiece->SetCastShadow(Shadow);
    if(N.Seat>0 || N.Serial==141 || N.Serial==143)
        for(auto& Hand:N.Motion->Hands)Hand=FRiverContact{};
    if(P->Fair && P->Fair->Perform(N,Dt))return;
    if(P->Ward.IsValid() && P->Ward->React(N,I,Dt))return;
    if(Kin.Place(N,Dt)){Breeze.Pose(N,I);return;}
    if(Court && Court->Ready() && Court->IsPlayer(N.Serial))
    {
        Court->Animate(N,Dt);
        return;
    }
    if(Revels && Revels->Ready() && Revels->Acts.Contains(N.Serial))
    {
        Revels->Perform(N,Dt);
        return;
    }
    if(N.Boat>=15 && Traffic)
    {
        Traffic->Halcyon.Move(N,Dt);
        return;
    }
    if(N.Boat==0 && Traffic && Traffic->Grain.bReady && (N.Serial==213 || N.Serial==214))
    {
        const auto& G=Traffic->Grain;
        const auto* Hull=Traffic->Fleet[0].Hull;
        const FQuat Frame=Hull->GetComponentQuat()*FRotator(0.,N.Serial==213?-148.:-90.,0.).Quaternion();
        N.Body->SetWorldLocationAndRotation(N.Ground,Frame);
        const float Time=N.Serial==213?G.ArmPhase():float(FMath::Frac(G.Turns()*4.));
        N.Motion->Pose(N.Gesture,Dt,0.f,.071f,Time);
        return;
    }
    if(N.Boat==14 && P->Passage && P->Passage->bReady)
    {
        const FTransform& Root=P->Passage->Pilot;
        N.Body->SetWorldLocationAndRotation(N.Ground,Root.GetRotation()*FRotator(0,-90,0).Quaternion());
        N.Motion->Pose("Scull",Dt,0,.08f,P->Passage->Stroke);
        if(N.Accessory)
            N.Accessory->SetWorldLocationAndRotation(N.Body->GetSocketLocation(TEXT("Head"))+
                Root.GetUnitAxis(EAxis::Z)*22.5,Root.GetRotation());
        ++P->Passage->StrokeFrames;
        return;
    }
    FVector2D Repel=FVector2D::ZeroVector;
    if(N.bWalking && !N.Cart.bActive && N.WorkSteps.IsEmpty() && N.CastKey==N.Key)
    {
        const FVector2D Along(FRotator(0,N.Yaw,0).Vector());
        const FVector2D Side(-Along.Y,Along.X);
        auto Avoid=[&](const FVector& Other,float Radius)
        {
            FVector2D Diff(N.Ground-Other);
            float Dist=Diff.Size();
            if(Dist<Radius && FMath::Abs(N.Ground.Z-Other.Z)<110)
            {
                const double Sign=FVector2D::DotProduct(Side,Diff);
                Repel+=Side*((Sign<-.5)?-1:1)*FMath::Min(42.f,(Radius-Dist)*.85f);
            }
        };
        Avoid(Viewer-FVector(0,0,90),118);
        for(int32 J=0;J<Locals.Num();++J)if(J!=I)
        {
            Avoid(Locals[J].Ground,87);
            if(Locals[J].Cart.bActive) Avoid(Locals[J].Cart.Axle,151);
        }
    }
    if(Repel.SizeSquared()>43*43) Repel=Repel.GetSafeNormal()*43.0;
    N.Sidestep=FMath::Vector2DInterpTo(N.Sidestep,Repel,Dt,6.f);
    if(Traffic && N.bLeavingRoad && !N.Sidestep.IsNearlyZero())
    {
        const FVector2D Feet(N.Ground);
        N.Sidestep=ClearWheel(Feet+N.Sidestep,*Traffic,29.)-Feet;
    }
    FVector2D XY=FVector2D(N.Ground)+N.Sidestep;
    const FVector Loc(XY.X,XY.Y,(N.Boat>=0 || !N.WorkSteps.IsEmpty())?N.Ground.Z:StepHeight(N,XY)+.9);
    if((N.Serial==201 || N.Serial==202) && P->Mountain && P->Mountain->bBuilt && N.Motion->Ready("Windlass"))
    {
        N.Body->SetWorldLocationAndRotation(FVector(N.Ground.X,N.Ground.Y,492.9),FRotator(0.,90.,0.));
        N.Motion->Pose("Windlass",Dt,0.f,.108f,P->Mountain->HandPhase(N.Serial-201));
        return;
    }
    if(N.Key==TEXT("B51") && Serve(N,P,Loc,Dt))return;
    if(N.Seat>0 && N.Motion->Ready("Stalls"))
    {
        const FVector Feet=N.Ground+FVector(0,0,N.Seat-50.35f*N.Height-.9f);
        N.Body->SetWorldLocationAndRotation(Feet,FRotator(0,N.Stops[0].Yaw-90,0));
        const bool bCheer=(Revels && Revels->Applause(N)) || (Court && Court->Support(N));
        SeatedResponse(N,Dt,bCheer);
        return;
    }
    if(!N.WorkClip.IsNone() && N.Accessory && N.Motion->Ready(N.WorkClip))
    {
        // Keep the utensil and actor on one playhead. The shop hand finishes the
        // current stroke more slowly when speaking but does not lose either grip.
        const float Drive=P->Mill?P->Mill->Current:0.f;
        const float Pulse=.891f+.121f*FMath::Sin(Clock*.867f+N.Offset*11.42f);
        const bool bVat=N.WorkClip=="Rinse" || N.WorkClip=="BeatDye";
        const float Activity=(bVat?.839f+.375f*Drive:1.f)*Pulse;
        if(N.WorkSteps.IsEmpty())N.WorkRate=FMath::FInterpTo(N.WorkRate,N.SpeakLeft>0?.279f:Activity,Dt,2.43f);
        const float Extent=float(N.ToolFrames.Num()-1);
        if(N.WorkSteps.IsEmpty())N.WorkClock+=30.f*Dt*N.WorkRate;
        if(N.WorkClock>=Extent)
        {
            N.WorkClock=FMath::Fmod(N.WorkClock,Extent);
            ++N.WorkCycles;
        }
        ++N.WorkTicks;
        if(N.WorkSteps.IsEmpty())N.Yaw=N.Stops[0].Yaw;
        const int32 K=FMath::Clamp(FMath::FloorToInt(N.WorkClock),0,N.ToolFrames.Num()-2);
        const FTransform Station(FRotator(0,N.Yaw,0),Loc);
        FTransform Tool;
        Tool.Blend(N.ToolFrames[K],N.ToolFrames[K+1],N.WorkClock-K);
        N.Body->SetWorldLocationAndRotation(Loc,FRotator(0,N.Yaw-90,0));
        N.Motion->Pose(N.WorkClip,Dt,0.f,.156f,N.WorkClock/Extent);
        if(!N.WorkSteps.IsEmpty())
        {
            const float Alpha=N.WorkClock-K;
            const float Load=FMath::Lerp(N.LoadScale[K],N.LoadScale[K+1],Alpha);
            if(N.Accessory->IsVisible()!=(Load>.01f))N.Accessory->SetVisibility(Load>.01f);
            Tool.SetScale3D(FVector(1.,1.,FMath::Max(.01f,Load)));
        }
        N.Accessory->SetWorldTransform(Tool*Station);
        if(N.Serial>=193 && N.Serial<=200 && N.WorkSpan>0.f)
        {
            const float Hold=N.ContactWeights.IsEmpty()?1.f:
                FMath::Lerp(N.ContactWeights[K],N.ContactWeights[K+1],N.WorkClock-K);
            const FTransform& Body=N.Body->GetComponentTransform();
            for(int32 i=0;i<2;++i)
            {
                const FVector Pin=N.Accessory->GetComponentTransform().TransformPosition(FVector(i?N.WorkSpan:-N.WorkSpan,0.,0.));
                const FVector Pad=i?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5);
                N.Motion->Hands[i].Grip(Body.InverseTransformPosition(Pin),Pad,FMath::Clamp(Hold,0.f,1.f));
            }
        }
        if(!N.Liquid.IsEmpty())Pour(N,Station,Extent);
        if(N.Accessory->CastShadow!=Shadow)N.Accessory->SetCastShadow(Shadow);
        return;
    }
    if(N.Key==TEXT("B120") && P->Mode==ERunnerMove::ReturnKite)
    {
        N.Yaw=FMath::FixedTurn(N.Yaw,-97.f,Dt*410.f);
        N.Body->SetWorldLocationAndRotation(Loc,FRotator(0,N.Yaw-90,0));
        N.Motion->Pose("Receive",Dt,0,.241f,P->ExchangeTime()/5.2f);
        return;
    }
    // Directed hails are between the crew and the bridge. Keep their blocking
    // even though the runner remains behind the speakers at the north rail.
    if(N.SpeakLeft>0 && P->Mode!=ERunnerMove::Grain && P->Mode!=ERunnerMove::Halcyon && !(bExchange && I==Current))
        N.Yaw=FMath::FixedTurn(N.Yaw,float((Viewer-Loc).Rotation().Yaw),Dt*490);
    const FRotator Face(0,N.Yaw,0);
    const float Moved=FVector::Dist2D(N.Body->GetComponentLocation(),Loc);
    N.Body->SetWorldLocationAndRotation(Loc,FRotator(0,N.Yaw-90,0));
    float Rate=N.bWalking?(N.Cart.bActive?N.Speed/(N.Cart.bMarket?26.1f:29.5f):
        N.Speed/(N.Gesture=="Carry"?94.f:133.f)):N.Timing;
    if(!N.Canopy.IsNone())N.Motion->CanopyTime=Clock*(1.797f+.51f*N.Timing)+N.Offset*59.812f;
    FName Work=N.Gesture;
    if(N.Serial>=203 && N.Serial<=212 && !N.bWalking && N.SpeakLeft<=0.f && P->Mountain && P->Mountain->Playing())
    {
        const float T=P->Mountain->Age-.135f*(N.Serial%5);
        if(T>5.f && T<8.476f && (N.Serial%3)==0)Work="Point";
        if(T>10.38f && T<13.953f && (N.Serial%3)==1)Work="Call";
        if(T>21.702f && T<26.815f)Work=N.Serial%2?"Nod":"Wave";
        if(T>28.8f && T<31.49f && (N.Serial%3)==2)Work="Talk";
    }
    const bool bTravel=N.Motion->bFlow && N.bWalking && (Work=="Walk" || Work=="Push" || Work=="Carry");
    if(bTravel && Dt>.0001f)
    {
        const float Speed=Moved>Dt*487.f?N.Speed:Moved/Dt;
        Rate=Speed/FMath::Max(1.f,N.Width*N.Motion->Nominal(Work));
    }
    N.Motion->bLane=N.Motion->bFlow && N.Boat<0 && N.WorkSteps.IsEmpty() && !N.Cart.bActive &&
        N.Canopy.IsNone() && Distance<2200. && !FParse::Param(FCommandLine::Get(),TEXT("NoStreetSteps"));
    if(N.Motion->bLane)
    {
        const auto Field=[&](FVector Local)
        {
            const FVector2D D(N.Body->GetComponentTransform().TransformVector(Local*21.));
            return (StepHeight(N,XY+D)-StepHeight(N,XY-D))/(42.*N.Height);
        };
        N.Motion->WalkPlane=FVector(Field(FVector::ForwardVector),Field(FVector::RightVector),0.);
    }
    N.Motion->Pose(Work,Dt,FMath::Clamp(Rate,bTravel?0.f:.62f,bTravel?1.72f:1.48f),.24f);
    if(!N.Canopy.IsNone())
    {
        if(N.Accessory && N.Accessory->CastShadow!=Shadow)N.Accessory->SetCastShadow(Shadow);
        return;
    }
    if(N.Accessory)
    {
        if(N.Cart.bActive)
        {
            N.Accessory->SetWorldLocationAndRotation(N.Cart.Axle,FRotator(0,N.Cart.Heading,0));
            auto Roll=[](double Travel){return FRotator(-FMath::Fmod(FMath::RadiansToDegrees(Travel/32.2),360.),0,0);};
            if(N.Cart.Left)N.Cart.Left->SetRelativeRotation(Roll(N.Cart.LeftTravel));
            if(N.Cart.Right)N.Cart.Right->SetRelativeRotation(Roll(N.Cart.RightTravel));
            return;
        }
        FVector Offset=FVector::ZeroVector;
        if(N.Prop=="Hat")Offset=FVector(0,0,22.5*N.Height);
        if(N.Prop=="Bundle")
        {
            const FVector Hold=(N.Body->GetSocketLocation(TEXT("hand_l"))+N.Body->GetSocketLocation(TEXT("hand_r")))*.5;
            if(N.Gesture==TEXT("Carry"))N.Accessory->SetWorldLocationAndRotation(Hold+Face.RotateVector(FVector(-6,0,0)),Face);
            else N.Accessory->SetWorldLocationAndRotation(N.Body->GetSocketLocation(TEXT("spine_03"))+Face.RotateVector(FVector(-24,0,-23)),Face);
            return;
        }
        if(N.Prop=="Umbrella")Offset=FVector(7,-6,-8);
        if(N.Prop=="Basket")Offset=FVector(0,-12,0);
        if(N.Prop=="Lantern")Offset=FVector(3,-4,-3);
        N.Accessory->SetWorldLocationAndRotation(N.Body->GetSocketLocation(N.Prop=="Hat"?FName("Head"):FName("hand_l"))+Face.RotateVector(Offset),Face);
    }
}
void ARiverCrowd::Call(int32 I,ARiverRunner* P,bool bExplicit,const FString& Reply,bool bAnswer)
{
    if(!Locals.IsValidIndex(I))return;
    if(Locals.IsValidIndex(Current))Locals[Current].SpeakLeft=0;
    Answerer=INDEX_NONE;
    bAddressed=bExplicit;
    auto& N=Locals[I];
    Current=I;
    bExchange=bAnswer || NextLine.Contains(N.Key);
    if(N.bFamily && !bAnswer && Locals.IsValidIndex(N.Pair) &&
       FVector::DistSquared2D(N.Ground,Locals[N.Pair].Ground)>205.*205.)bExchange=false;
    if(!bAnswer && bExchange && Locals.IsValidIndex(N.Pair) && Locals[N.Pair].bLoaded)
        Answerer=N.Pair;
    Speaker=N.Personal+TEXT("　·　")+N.Trade;
    const FString Take=Reply.IsEmpty() && !bExplicit && P->Mill?P->Mill->Reply(*P,N.Key,false):Reply;
    const bool Special=!Take.IsEmpty() && ReplyOwner.FindRef(Take)==N.Key && Replies.Contains(Take);
    USoundBase* Voice=Special?Replies.FindRef(Take).Get():N.Voice;
    Subtitle=Special?ReplyText.FindRef(Take):N.Words;
    if(Special)
        UE_LOG(LogTemp,Display,TEXT("BIAN response %s %s %.3f"),*N.Key,*Take,Clock);
    SpokenReply=Special?Take:FString();
    if(bExplicit)LastReply=SpokenReply;
    const float Duration=Voice?Voice->GetDuration():3.7f;
    SpeechTime=FMath::Max(2.75f,Duration+.25f);
    Cooldown=SpeechTime+(bExplicit?6.f:8.f);
    N.LastCall=Clock;
    N.SpeakLeft=SpeechTime;
    if(Voice)Mien.Start(N,Special?Take:N.ReadingKey,Clock);
    else Mien.Clear();
    ++N.Calls;
    if(Speech->IsPlaying())Speech->Stop();
    if(Voice)
    {
        // An edit can move the listener across the entire canal before the
        // crowd tick knows the new eye. Do not cull an active line on a cut.
        // The far-side cuju captain is up to 23 m from the returning
        // camera. Keep the direction, but carry the call across the court
        // until the line ends. Restore falloff on street conversations.
        const bool CourtCall=P->Mode==ERunnerMove::Cuju && N.Serial>=173 && N.Serial<=179;
        Speech->AttenuationOverrides.bAttenuate=!CourtCall && P->Mode!=ERunnerMove::Halcyon && P->Mode!=ERunnerMove::Grain;
        Speech->SetWorldLocation(N.LipsWorld());
        Speech->SetSound(Voice);
        const float Gain=CourtCall && N.Serial!=173?.705f:(bExplicit?1.f:.86f);
        Speech->SetVolumeMultiplier(P->Mode==ERunnerMove::Halcyon?.975f:P->Mode==ERunnerMove::Grain?.913f:Gain);
        Speech->Play();
    }
    if(bExplicit){P->NoteTime=0;++Requests;LastConversation=N.Key;}
    UE_LOG(LogTemp,Display,TEXT("BIAN voice %s t=%.2f length=%.2f request=%d"),*N.Key,Clock,Duration,bExplicit);
}
bool ARiverCrowd::Talk(ARiverRunner* P)
{
    if(Nearby<0)return false;
    FString Reply=P->KiteReply(Locals[Nearby].Key);
    if(Reply.IsEmpty() && P->Mill)Reply=P->Mill->Reply(*P,Locals[Nearby].Key,true);
    if(Current!=Nearby || SpeechTime<=0 || SpokenReply!=Reply)
        Call(Nearby,P,true,Reply);
    else
    {
        // E during a passing remark should let the sentence finish.
        LastConversation=Locals[Nearby].Key;
        bAddressed=true;
        LastReply=SpokenReply;
        ++Requests;
        P->NoteTime=0;
        Cooldown=SpeechTime+6.f;
        UE_LOG(LogTemp,Display,TEXT("BIAN listen %s %s %.3f"),*LastConversation,*LastReply,Clock);
    }
    const int32 Who=Locals[Nearby].Serial;
    // Listening from the bank must never award the letter. Only the
    // player who actually calls to Hu after seeing the three counters
    // can read how the free crossing began.
    if(P->Eaves && Who==266)
    {
        auto& J=P->Eaves->Journal;
        if(J.bReady && River::Penny::Next(J.Satchel)==River::Penny::Landing &&
            J.Reward(*P->Eaves,TEXT("FirstFare")))
        {
            J.Persist();
            P->SetNote(TEXT("胡二伯递来一封信「明早我撑船」　按 B 在信札里读"),SpeechTime+4.85f);
        }
    }
    if(Who>=241 && Who<=272)SpokenTo.Add(Who);
    bLionInvite=Who>=229 && Who<=234;
    if(P->Mode==ERunnerMove::Free)Listen(P);
    return true;
}
void ARiverCrowd::ClearHearing(float Tail)
{
    Breeze.Reset();
    if(Speech && Tail>0.f && Speech->IsPlaying())Speech->FadeOut(Tail,0.f);
    else if(Speech)Speech->Stop();
    if(Locals.IsValidIndex(Current))Locals[Current].SpeakLeft=0;
    if(Answerer!=INDEX_NONE)++Abandoned;
    Mien.Clear();
    bLionInvite=false;
    Answerer=Current=Conversant=Nearby=INDEX_NONE;
    bExchange=false;
    Subtitle.Reset();
    Speaker.Reset();
    Prompt.Reset();
    Listening=SpeechTime=0;
    if(Reflection)Reflection->SetIntensity(0.f);
    Cooldown=.91f;
}
void ARiverCrowd::GreetBoat(ARiverRunner* P)
{
    for(int32 I=0;I<Locals.Num();++I)
        if(Locals[I].Boat==14 && Locals[I].bLoaded)
        {
            const FString Line=P->Passage->Dock==1?TEXT("Westbound"):(P->Passage->Hails>0?TEXT("LanternBoat"):TEXT(""));
            Call(I,P,true,Line);
            ++P->Passage->Hails;
            return;
        }
}
void ARiverCrowd::Tick(float Dt)
{
    Super::Tick(Dt);
    auto* P=Cast<ARiverRunner>(UGameplayStatics::GetPlayerPawn(this,0));
    if(!P)return;
    const FVector View=P->GetActorLocation();
    // Use the actual camera for render budget and shadow cut-offs. Player-centric
    // hearing, path avoidance and interaction distances remain unchanged.
    RenderView=View;
    Visitor=View;
    if(const auto* PC=Cast<APlayerController>(P->GetController()); PC && PC->PlayerCameraManager)
        RenderView=PC->PlayerCameraManager->GetCameraLocation();
    Clock+=Dt; SpeechTime-=Dt; Cooldown-=Dt;
    // Finish any voiced banter before the directions. Leaving the pair,
    // drawing steel or speaking to a different person cancels the invitation.
    if(bLionInvite && (!Locals.IsValidIndex(Current) || Locals[Current].Serial<229 ||
        Locals[Current].Serial>234 || FVector::Dist2D(View,Locals[Current].Ground)>483. ||
        P->Mode!=ERunnerMove::Free))bLionInvite=false;
    if(bLionInvite && Answerer==INDEX_NONE && SpeechTime<=.236f)
    {
        auto& Teller=Locals[Current];
        bLionInvite=false;
        bHeardChangqing=true;
        Subtitle=Teller.Serial<=230?TEXT("想看狮子跳高桩？沿河往下游走，过了双汊埠的木桥，就是长庆狮馆。"):
            TEXT("咱们在街上只舞个开场。顺着汴河往下游，过双汊埠的木桥，到长庆狮馆看三头狮子一起上场！");
        SpeechTime=Teller.SpeakLeft=5.93f;
        Cooldown=SpeechTime+6.f;
        Mien.Clear();
        UE_LOG(LogTemp,Display,TEXT("BIAN Changqing direction from %s"),*Teller.Key);
    }
    Breeze.Step(*this,*P,Dt);
    if(Conversant!=INDEX_NONE && !Breeze.Active())
    {
        // Explicit interaction only. Do not steer input or take control of locomotion.
        const auto Turn=(P->GetControlRotation()-StartLook).GetNormalized();
        if(Current!=Conversant || (SpeechTime<.49f && Answerer==INDEX_NONE) || P->Mode!=ERunnerMove::Free ||
           P->bHelp || P->bMap || P->GetVelocity().Size2D()>72 ||
           FVector::DistSquared(P->GetActorLocation(),ListenBase)>21*21 ||
           FMath::Abs(Turn.Yaw)>7 || FMath::Abs(Turn.Pitch)>6)
            Conversant=INDEX_NONE;
    }
    const float Pace=Breeze.Active() && Breeze.Arrival.On()?float(1./Breeze.Arrival.Time):Breeze.Active()?
        FMath::Lerp((Conversant==INDEX_NONE?1.493f:1.466f),1.069f,float(FMath::SmoothStep(83.,213.,ListenArch.Size()))) :
        (Conversant==INDEX_NONE?2.44f:1.83f);
    Listening=FMath::FInterpConstantTo(Listening,Conversant==INDEX_NONE?0.f:1.f,Dt,Pace);
    const bool bDive=P->Mode==ERunnerMove::Halcyon && Traffic && Traffic->Halcyon.bGuided;
    const bool bBarge=P->Mode==ERunnerMove::Grain && Traffic && Traffic->Grain.bGuided;
    bool Passing=Traffic && (Traffic->bWarning || (bBarge && Traffic->Grain.Phase<36.8));
    Kin.Advance(*this,*P,Dt);
    Nearby=-1;
    float Best=247;
    int32 Auto=-1,Pilot=-1;
    double BoatDistance=1050;
    float Candidate=454;
    Listeners=0;
    for(int32 I=0; I<Locals.Num();++I)
    {
        auto& N=Locals[I];
        N.SpeakLeft-=Dt;
        if(N.Cart.bActive)
        {
            FVector Local=FRotator(0,N.Cart.Heading,0).UnrotateVector(View-N.Cart.Axle);
            N.Cart.bGiveWay=FMath::Abs(Local.Z-90)<142 && FMath::Abs(Local.Y)<104 && Local.X>0 && Local.X<146;
        }
        if(N.Boat==14 && P->Passage && P->Passage->bReady)
        {
            N.Ground=P->Passage->Pilot.GetLocation();
            N.Yaw=P->Passage->Pilot.Rotator().Yaw;
            N.Gesture="Scull";
            continue;
        }
        if(P->Ward.IsValid() && P->Ward->Shying(I))continue;
        if(N.Link.Group==INDEX_NONE)Schedule(N,I,Dt,Passing,P->Ward.IsValid()?P->Ward->Mounted.Get():nullptr);
        if(N.QuayBody && !N.WorkSteps.IsEmpty())
            N.QuayBody->SetWorldLocation(N.Ground+FVector(0.,0.,80.));
        float D=FVector::Dist2D(View,N.Ground);
        if(!N.bLoaded)continue;
        if(N.Boat>=15)continue;
        if(N.Boat>=0)
        {
            const double Range=FVector::Distance(N.Ground,View);
            if((N.Serial!=213 && N.Serial!=214) && Range<BoatDistance && Clock-N.LastCall>46){BoatDistance=Range;Pilot=I;}
            continue;
        }
        if(FMath::Abs(View.Z-92-N.Ground.Z)>155) continue;
        if(N.CastKey!=N.Key && D<620.f)
        {
            // Sight over a counter is possible, through a solid shop wall is not.
            const FCollisionQueryParams Aisle(SCENE_QUERY_STAT(InsideDoor),false,P);
            if(GetWorld()->LineTraceTestByChannel(View+FVector(0,0,46),N.Ground+FVector(0,0,141),ECC_Camera,Aisle))continue;
        }
        // Use the visible shoulder position. A passer-by stepping aside
        // should not steal a nearby conversation when crossing the prompt.
        if(D<297)
        {
            const FVector2D Offset=FVector2D(N.Ground-View)+N.Sidestep;
            const float Range=Offset.Size();
            float Cost=Range-(N.bWalking?0.f:N.Pair==INDEX_NONE?17.f:66.f);
            // A second worker often stands on the player's side of a
            // counter. Looking across it should reach the proprietor.
            const bool InShop=(N.Serial>=241 && N.Serial<=246) || (N.Serial>=269 && N.Serial<=272);
            if(InShop)
            {
                const FVector2D Sight(P->GetControlRotation().Vector());
                Cost-=93.f*float(FVector2D::DotProduct(Offset.GetSafeNormal(),Sight.GetSafeNormal()));
            }
            if(Range<(InShop?276.f:247.f) && Cost<Best){Best=Cost;Nearby=I;}
        }
        const float Score=D+.6f*FMath::Max(0.f,60.f-(Clock-N.LastCall));
        if(Score<Candidate && Clock-N.LastCall>47 && I!=Current && (N.Serial<173 || N.Serial>179)){Candidate=Score;Auto=I;}
    }
    if(bDive)
    {
        auto& H=Traffic->Halcyon;
        if(H.Lines<int32(UE_ARRAY_COUNT(KingfisherCalls::When)) && H.Clock>=KingfisherCalls::When[H.Lines])
        {
            const int32 Who=KingfisherCalls::Who[H.Lines];
            const int32 ID=Locals.IndexOfByPredicate([Who](const FResident& A){return A.Serial==Who;});
            if(ID!=INDEX_NONE && Locals[ID].bLoaded && Locals[ID].Voice)
            {
                Call(ID,P,false);
                ++H.Lines;
                UE_LOG(LogTemp,Display,TEXT("BIAN two birds B%d t=%.3f"),Who,H.Clock);
            }
        }
    }
    if(bBarge)
    {
        auto& G=Traffic->Grain;
        if(const int32 Who=G.Speaker())
        {
            const int32 ID=Locals.IndexOfByPredicate([Who](const FResident& Actor){return Actor.Serial==Who;});
            if(ID!=INDEX_NONE && Locals[ID].bLoaded && Locals[ID].Voice)
            {
                Call(ID,P,false,SwiftCalls::Reads[G.LinesPlayed]);
                if(!SpokenReply.IsEmpty())++G.DirectedReads;
                ++G.LinesPlayed;
                UE_LOG(LogTemp,Display,TEXT("BIAN Swift hail B%d t=%.3f"),Who,G.Phase);
            }
        }
    }
    if(Revels)Revels->Update(*P,RenderView,Dt);
    for(int32 I=0;I<Locals.Num();++I)Place(Locals[I],P,I,Dt);
    Mien.Advance(Locals,Current,Clock,RenderView,View+FVector(0,0,65));
    CollectRain();
    WatchersMax=FMath::Max(WatchersMax,Listeners);
    if(Answerer!=INDEX_NONE && Locals.IsValidIndex(Current))
    {
        const auto& Next=Locals[Answerer];
        const double Range=FVector::Dist2D(View,Next.Ground);
        if(Range>623. || FMath::Abs(View.Z-Next.Ground.Z-92)>157. || P->Mode!=ERunnerMove::Free ||
           P->bHelp || P->bMap || P->bTitle || (!bAddressed && bQuiet))
        {
            Answerer=INDEX_NONE;
            ++Abandoned;
        }
        else if(SpeechTime<=-.086f)
        {
            const FString Line=NextLine.FindRef(Locals[Current].Key);
            LastPair=Locals[Current].Key+TEXT("/")+Next.Key;
            ++Answers;
            // The reply uses the second speaker's own position, sound and caption.
            if(Conversant==Current && bDuetView)
            {
                ListenThen=ListenGaze;
                ListenSwitch=.58f;
                Conversant=Answerer;
            }
            Call(Answerer,P,false,Line==TEXT("Primary")?FString():Line,true);
        }
    }
    VoicesStep(Dt,P->Weather && P->Weather->bEvening);
    if(SpeechTime<=0){Subtitle.Reset();Speaker.Reset();}
    else if(Locals.IsValidIndex(Current))
    {
        const FVector Mouth=Locals[Current].LipsWorld();
        // In a long lens shot keep the direction and preserve the spoken level.
        Speech->SetWorldLocation(bBarge || bDive?RenderView+(Mouth-RenderView).GetClampedToMaxSize(423.):Mouth);
    }
    Prompt=(Nearby>=0)?TEXT("E　听一听　")+Locals[Nearby].Personal:FString();
    if((!P->Eaves || (!P->Eaves->Recital.Active() && !P->Eaves->Journal.bMenu)) &&
       !Breeze.Active() && !bQuiet && !P->bTitle && !P->bHelp && !P->bMap && P->Clock>3 && Cooldown<=0 && SpeechTime<=0 && P->Mode==ERunnerMove::Free)
    {
        if(Passing && !Locals.IsEmpty() && Locals[0].bLoaded && FVector::Distance(Locals[0].Ground,View)<1220 && Clock-Locals[0].LastCall>39) Auto=0;
        else if(Pilot>=0 && (Passing || Auto<0))Auto=Pilot;
        if(Auto>=0)Call(Auto,P,false);
    }
}

// Stop positions describe the axle. Pivot through a half-turn with the hands
// on the crossbar. Integrate each rim's signed travel, including the pivot.
void ARiverCrowd::CollectRain()
{
    if(!RainShields)return;
    auto* Shields=GetWorld()->GetParameterCollectionInstance(RainShields);
    if(!Shields)return;
    struct FTop
    {
        FLinearColor Value,Axis;
        double Range;
    };
    TArray<FTop,TInlineAllocator<24>> Tops;
    for(const auto& N:Locals)
    {
        if(N.Canopy.IsNone() || !N.Accessory || !N.Accessory->IsVisible())continue;
        if(FVector::DistSquared(RenderView,N.Ground)>FMath::Square(2120.))continue;
        const FVector Center=N.Accessory->GetComponentTransform().TransformPosition(FVector(0.,0.,98.8));
        const float Radius=N.Canopy=="HoneyRain"?.712f:(N.Canopy=="PeachRain"?.681f:.645f);
        const FVector Normal=N.Accessory->GetComponentTransform().GetUnitAxis(EAxis::Z);
        const float Rise=N.Canopy=="IndigoRain"?.243f:(N.Canopy=="PeachRain"?.224f:.217f);
        Tops.Add({FLinearColor(Center.X*.01,Center.Y*.01,Center.Z*.01,N.Width*Radius),
                  FLinearColor(Normal.X,Normal.Y,Normal.Z,N.Height*Rise),
                  FVector::DistSquared(RenderView,Center)});
    }
    Tops.Sort([](const FTop& A,const FTop& B){return A.Range<B.Range;});
    static const FName Keys[]={TEXT("Top0"),TEXT("Top1"),TEXT("Top2"),TEXT("Top3"),TEXT("Top4"),TEXT("Top5"),TEXT("Top6"),TEXT("Top7")};
    static const FName Axes[]={TEXT("Slant0"),TEXT("Slant1"),TEXT("Slant2"),TEXT("Slant3"),TEXT("Slant4"),TEXT("Slant5"),TEXT("Slant6"),TEXT("Slant7")};
    for(int32 J=0;J<8;++J)
    {
        Shields->SetVectorParameterValue(Keys[J],Tops.IsValidIndex(J)?Tops[J].Value:FLinearColor(0,0,-6,0));
        Shields->SetVectorParameterValue(Axes[J],Tops.IsValidIndex(J)?Tops[J].Axis:FLinearColor(0,0,1,0));
    }
    MaxUmbrellas=FMath::Max(MaxUmbrellas,Tops.Num());
}

void ARiverCrowd::WheelMarket(FResident& N,float Dt)
{
    FBarrow& C=N.Cart;
    const bool bStopped=N.SpeakLeft>0 || C.bGiveWay;
    if(!bStopped)N.Age+=Dt;
    float LocalTime=FMath::Fmod(N.Age,N.Cycle);
    const float Leg=TimeTo(N.Stops[0],N.Stops[1],N);
    const bool bReturn=LocalTime>=N.Stops[0].Hold+Leg;
    if(bReturn)LocalTime-=N.Stops[0].Hold+Leg;
    const FMarketStop& A=N.Stops[bReturn?1:0];
    const FMarketStop& B=N.Stops[bReturn?0:1];
    const float U=FMath::Clamp((LocalTime-A.Hold)/Leg,0.f,1.f);
    const float PivotDuration=4.81f;
    const float Turn=FMath::SmoothStep(A.Hold-PivotDuration,A.Hold,LocalTime);
    const float Heading=A.Yaw-(C.bMarket && bReturn?-180.f:180.f)*(1.f-Turn);
    const FVector2D Point=FMath::Lerp(A.XY,B.XY,U);
    const FVector Axle(Point.X,Point.Y,Floor(Point));
    const FVector Ground=Axle-FRotator(0,Heading,0).Vector()*(C.bMarket?138.7:147.6)+FVector(0,0,.9);
    if(Dt>0)
    {
        N.Travel+=FVector::Dist2D(Ground,N.Ground);
        const float Straight=FVector::Dist2D(Axle,C.Axle);
        const float Arc=47.f*FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(C.Heading,Heading));
        C.LeftTravel+=Straight+Arc;
        C.RightTravel+=Straight-Arc;
    }
    C.Axle=Axle;C.Heading=Heading;
    C.bTurning=Turn>0 && Turn<1;
    N.bWalking=!bStopped && (C.bTurning || U>0);
    N.Ground=Ground;
    N.Yaw=Dt>0?FMath::FixedTurn(N.Yaw,Heading,Dt*223):Heading;
    FName Pose=N.bWalking?FName("Push"):FName("Rest");
    if(N.SpeakLeft>0)Pose=TEXT("Talk");
    else if(!N.bWalking && !C.bGiveWay)Pose=A.Pose;
    if(Pose!=N.Gesture)++N.StateChanges;
    N.Gesture=Pose;
}


namespace
{
    FVector PortraitPoint(const FResident& N)
    {
        const FVector Eyes=N.EyesWorld();
        return Eyes+(N.LipsWorld()-Eyes)*.41;
    }
    double PerpendicularRoom(FVector From,FVector To,FVector Obstacle)
    {
        const double Along=FVector::DotProduct(Obstacle-From,(To-From).GetSafeNormal());
        if(Along<1. || Along>FVector::Dist(From,To)-14.)return 300.;
        return FMath::PointDistToSegment(Obstacle,From,To);
    }
}

void ARiverCrowd::Listen(ARiverRunner* P)
{
    if(!Locals.IsValidIndex(Current) || SpeechTime<1.1f || Listening>.04f)return;
    const FResident& N=Locals[Current];
    bKinView=false;
    ListenBegan=Clock;
    if((N.Serial==231 || N.Serial==232) && P->Fair && P->Fair->Lion)
    {
        const auto& Lion=*P->Fair->Lion;
        // Portrait tracking the hidden dancer would put the lens
        // inside the costume. Reveal the brothers as one moving lion.
        const bool Side=P->GetActorLocation().X>FRiverLion::Focus.X;
        ListenFrom=FRiverLion::Focus+(Side?FVector(291.,192.,127.):FVector(-251.,266.,124.));
        ListenAt=FRiverLion::Focus+FVector(0,7.,Side?98.:115.);
        ListenAside=FVector(Side?1.:-1.,0.,0.);
        ListenBase=P->GetActorLocation();
        ListenGaze=ListenThen=Lion.Mask->GetComponentLocation();
        ListenSpan=Side?446.:417.;
        ListenSwitch=0.f;
        bDuetView=bExchange && Locals.IsValidIndex(Answerer);
        StartLook=P->GetControlRotation();
        Conversant=Current;
        ++Framed;
        return;
    }
    const FVector Face=PortraitPoint(N);
    const FVector Pivot=P->GetActorLocation()+FVector(0,0,68);
    const bool Pair=bExchange && Locals.IsValidIndex(Answerer) && Locals[Answerer].Body;
    const FVector Other=Pair?PortraitPoint(Locals[Answerer]):Face;
    const bool Family=Pair && N.bFamily;
    const FVector Middle=FMath::Lerp(Face,Other,Pair?.48:0.);
    const FVector D=(Middle-Pivot).GetSafeNormal2D();
    const FVector Side(-D.Y,D.X,0);
    if(D.IsZero() || FMath::Abs(Middle.Z-Pivot.Z)>121 ||
       FVector::DotProduct(D,P->GetControlRotation().Vector())<-.27)return;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverConversation),false,P);
    Params.AddIgnoredActor(this);
    // In a crowd, use the clear side of the conversation. Measure both
    // sightlines, so the other person's hat cannot mask the reply.
    const auto Straw=[](const FResident& B)
    {
        return B.Kind==TEXT("Runner") || B.Kind==TEXT("Fisher") || B.Prop=="Hat";
    };
    const bool WideBrim=Straw(N) || (Pair && Straw(Locals[Answerer]));
    auto Rod=[&](FVector Camera,const FResident& B,FVector Eyes)
    {
        if(B.Canopy.IsNone() || !B.Accessory)return .0;
        const FTransform T=B.Accessory->GetComponentTransform();
        const FVector Z=T.GetUnitAxis(EAxis::Z);
        const FVector Shaft=T.GetLocation()+Z*((Eyes.Z-T.GetLocation().Z)/FMath::Max(.64,Z.Z));
        // Both shoulders turn toward the visitor to different degrees
        // while a greeting is exchanged. Test the whole path of the shaft.
        const double Turn=FMath::Clamp(FRotator::NormalizeAxis(float((Pivot-B.Ground).Rotation().Yaw)-B.Yaw)*.434,-28.,28.);
        double Clearance=128.;
        for(double Portion:{.0,.47,1.})
        {
            const FVector Tip=B.Ground+FRotator(0,Turn*Portion,0).RotateVector(Shaft-B.Ground);
            Clearance=FMath::Min(Clearance,PerpendicularRoom(Camera,Eyes,Tip));
        }
        return FMath::Max(0.,21.-Clearance)*25.;
    };
    const bool Shop=(N.Serial>=241 && N.Serial<=251) || (N.Serial>=269 && N.Serial<=272);
    double Best=-1.e6;
    for(double Hand:{1.,-1.})for(double Skew:{.96,.62,1.33,1.68,.46})for(double Depth:{1.,.46,.12})
    {
        FVector Camera=Pivot-(Pair?131.:141.)*Depth*D+142.*Skew*Hand*Side;
        Camera.Z=FMath::Lerp(Pivot.Z+12.,Middle.Z,.69)-(WideBrim?45.:0.);
        if(Shop)Camera.Z+=N.Serial==245?48.:19.;
        FHitResult Hit;
        if(GetWorld()->SweepSingleByChannel(Hit,Pivot,Camera,FQuat::Identity,ECC_Camera,
            FCollisionShape::MakeSphere(14),Params))
        {
            if(Hit.bStartPenetrating || Hit.Time<.42f)continue;
            Camera=Hit.Location+Hit.Normal*1.5;
        }
        double Score=(Hand>0?9.:0.)-FMath::Abs(Skew-.95)*22.;
        if(GetWorld()->LineTraceTestByChannel(Camera,Face,ECC_Camera,Params))continue;
        if(Pair && GetWorld()->LineTraceTestByChannel(Camera,Other,ECC_Camera,Params))continue;
        const double Range=FVector::Dist(Camera,Middle);
        if(Range<(Pair?182.:96.))continue;
        if(Shop)
        {
            // Avoid portraits shot through the scales, the kitchen stove
            // or the clothes of the visitor just in front of the counter.
            Score-=Screen.Cost(Camera,Face-FVector(0,0,17.),Side)*.73;
            Score-=Screen.Hidden(Pivot,Camera)?96.:0.;
            Score-=39.*(1.-FVector::DotProduct(D,(Face-Camera).GetSafeNormal2D()));
        }
        Score-=Rod(Camera,N,Face);
        if(Pair)Score-=Rod(Camera,Locals[Answerer],Other);
        Score-=Screen.Cost(Camera,Face,Side);
        if(Pair)Score-=Screen.Cost(Camera,Other,Side);
        Score-=Screen.Cost(Camera,Middle,Side)*.37;
        Score-=Screen.Hidden(Pivot,Camera)?51.:0.;
        Score-=FMath::Abs(Range-(Pair?321.:262.))*.117;
        if(Pair)
        {
            const auto Along=(Other-Face).GetSafeNormal2D();
            const auto View=(Camera-Middle).GetSafeNormal2D();
            Score-=135.*FMath::Abs(FVector::DotProduct(Along,View));
        }
        for(const FVector& Point:{Face,Other})
        {
            const double Clear=PerpendicularRoom(Camera,Point,Pivot);
            Score-=FMath::Max(0.,53.-Clear)*4.1;
            for(const auto& B:Locals)
            {
                if(!B.bLoaded || !B.Body || &N==&B || (Pair && &B==&Locals[Answerer]))continue;
                const FVector Head=B.EyesWorld();
                if(FVector::DistSquared(Head,Middle)>FMath::Square(586.))continue;
                Score-=FMath::Max(0.,45.-PerpendicularRoom(Camera,Point,Head))*4.7;
                Score-=FMath::Max(0.,36.-PerpendicularRoom(Camera,Point,Head-FVector(0,0,39)))*4.1;
                if(!B.Canopy.IsNone())Score-=FMath::Max(0.,66.-PerpendicularRoom(Camera,Point,Head+FVector(0,0,48)))*3.1;
            }
        }
        if(Score<=Best)continue;
        Best=Score;
        ListenFrom=Camera;
        ListenAt=Middle+Side*(Hand*(Pair?3.:10.))-FVector(0,0,Family?5.:Pair?23.:25.);
        ListenAside=Side*Hand;
    }
    if(Best< -9.e5)return;
    // Start fetching face and costume textures on the wide shot,
    // before the player can dolly in on either speaker.
    if(!GUsingNullRHI)
    {
        if(N.Body)N.Body->PrestreamTextures(FMath::Min(12.f,SpeechTime+2.f),true);
        if(Pair)Locals[Answerer].Body->PrestreamTextures(12.f,true);
    }
    Conversant=Current;
    ListenBase=P->GetActorLocation();
    ListenGaze=ListenThen=Face;
    ListenSwitch=0.f;
    bDuetView=Pair;
    ListenSpan=FMath::Max(Pair?186.:167.,FVector::Dist(Face,Other)*1.32+82.);
    bKinView=Family;
    // Keep the speaker's raised hand and the hair knot together, clear of
    // the two subtitle lines. Set this once per encounter, never on a hand
    // position that changes from frame to frame.
    if(!Pair && N.Serial>=FRiverUtterance::First && N.Serial<=FRiverUtterance::Last)
    {
        int32 W=0,H=0;
        if(const auto* PC=Cast<APlayerController>(P->GetController()))PC->GetViewportSize(W,H);
        const double Aspect=H>0?FMath::Max(1.60,double(W)/H):16./9.;
        ListenSpan=FMath::Max(ListenSpan,(WideBrim?119.:112.)*FMath::Max(.98,double(N.Height))*Aspect);
    }
    if(Family)
    {
        // Frame both crowns, the joined hands and the smaller child's
        // reaction before drawing the subtitles under the pair.
        int32 W=0,H=0;
        if(auto* Player=Cast<APlayerController>(P->GetController()))Player->GetViewportSize(W,H);
        const double Aspect=H>0?FMath::Max(1.778,double(W)/H):1.778;
        ListenSpan=FMath::Max(ListenSpan,(FMath::Abs(Face.Z-Other.Z)+78.)*Aspect);
    }
    StartLook=P->GetControlRotation();
    PlanDolly();
    ++Framed;
}

void ARiverCrowd::PlanDolly()
{
    // Plan once from the actual view, not once per frame. Changing sides
    // halfway through a move gives a very visible cut when retiring.
    ListenArch=FVector::ZeroVector;
    if(!bKinView || FParse::Param(FCommandLine::Get(),TEXT("StraightDolly")))return;
    const auto Right=FRotator(0.,StartLook.Yaw+90.,0.).Vector();
    const FVector Shot=ListenFrom-RenderView;
    const FVector Side=FVector::CrossProduct(FVector::UpVector,Shot).GetSafeNormal();
    const FVector Vertical=FVector::UpVector;
    const FVector Shoulder=ListenBase+Vertical*52.;
    const FVector Reach=ListenBase+Vertical*70.;
    double Best=1.e8;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(FamilyArc),false,this);
    Params.AddIgnoredActor(UGameplayStatics::GetPlayerPawn(this,0));
    const bool Visit=Breeze.Active();
    const FVector Young=Visit?Locals[Breeze.Toys[Breeze.Kind].Young].EyesWorld():ListenGaze;
    const FVector Adult=Visit?Locals[Breeze.Toys[Breeze.Kind].Older].EyesWorld():ListenAt;
    // Check clearance at both speakers, the centre of the hat brim,
    // and the point where the strap of the scabbard crosses the back.
    for(double Height:{0.,26.,47.,72.,94.,118.,148.})for(double Amount:{0.,43.,-43.,70.,-70.,96.,-96.,125.,-125.,158.,-158.,197.,-197.,241.,-241.})
    {
        const auto Arch=Side*Amount+Vertical*Height;
        double Worst=.0;
        double Cost=Arch.Size()*.080+Height*.123+FMath::Square(Height*.054)-FVector::DotProduct(Arch,Right)*.009;
        for(int32 Step=1;Step<10;++Step)
        {
            const double T=Step*.1;
            FVector At=RenderView+Shot*T+Arch*(4.*T*(1.-T));
            FHitResult Hit;
            if(GetWorld()->SweepSingleByChannel(Hit,ListenBase+Vertical*63.,At,
                FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(10.),Params) && !Hit.bStartPenetrating)
            {
                Cost+=FMath::Min(8.,(At-Hit.Location).Size()*.071);
                At=Hit.Location;
            }
            const double Near=FMath::PointDistToSegment(At,ListenBase-Vertical*27.,Reach);
            double Loss=FMath::Square(FMath::Max(0.,91.-Near))*.51;
            for(const FVector& To:{ListenGaze,ListenAt,ListenAt*2.-ListenGaze})
            {
                // A clear path round the visitor can swing straight past
                // the child's face. Allow room to keep both eyes and hands
                // in the frame for the length of the move, on both banks.
                const bool Speaking=To.Equals(ListenGaze,.1);
                const double Keep=FMath::Min(Speaking?107.:95.,.84*FVector::Dist2D(ListenFrom,To));
                const double Approach=FMath::Max(0.,Keep-FVector::Dist2D(At,To));
                // Penalise a dive toward the pavement. Allow a short lateral
                // portrait over a high arc that loses the storyteller.
                const double Top=FMath::Max(.0,At.Z-To.Z-.52*FVector::Dist2D(At,To)-22.);
                Loss+=FMath::Square(Top)*(Speaking?.047:.011);
                Loss+=FMath::Square(Approach)*.196;
                const double Room=FMath::Min(FMath::PointDistToSegment(Shoulder,At,To),
                    FMath::PointDistToSegment(Reach,At,To));
                Loss+=FMath::Square(FMath::Max(.0,59.-Room))*(Speaking?.46:.133)*FMath::SmoothStep(.0,.46,T);
            }
            if(Visit)
            {
                const double Gap=FMath::Min(FRiverBreeze::PostRoom(At,Young),FRiverBreeze::PostRoom(At,Adult));
                Loss+=FMath::Square(FMath::Max(.0,37.-Gap))*.58;
            }
            Worst=FMath::Max(Worst,Loss);
            Cost+=Loss*.21;
            if(Cost+Worst>=Best)break;
        }
        Cost+=Worst;
        if(Cost<Best){Best=Cost;ListenArch=Arch;}
    }
}

void ARiverCrowd::VoicesStep(float Dt,bool Dusk)
{
    if(Reflection && (Conversant!=INDEX_NONE || Listening>0.f || Reflection->Intensity>0.f))
    {
        const FVector Toward=(ListenFrom-ListenGaze).GetSafeNormal2D();
        // Soft bounced lantern light, restricted to the figures. The lane
        // stays dark and the light follows the hand-off between speakers.
        const bool Family=Locals.IsValidIndex(Conversant) && Locals[Conversant].bFamily && bDuetView;
        const FVector Face=Family?FMath::Lerp(ListenGaze,ListenAt,.52):ListenGaze;
        FVector Patch=Face+Toward*109.+ListenAside*(Family?17.:28.)+FVector(0.,0.,Family?22.:43.);
        float Strength=Family?(Dusk?4.54f:6.32f):(Dusk?2.36f:2.08f);
        if(const double Weight=Breeze.DetailWeight();Weight>0.)
        {
            const FResident& Child=Locals[Breeze.Toys[Breeze.Kind].Young];
            const FVector Forward=FRotator(0.,Child.Yaw,0.).Vector();
            const FVector Side=FVector::CrossProduct(FVector::UpVector,Forward);
            const FVector Bounce=Child.EyesWorld()+Forward*104.-Side*34.+FVector(0.,0.,7.);
            Patch=FMath::Lerp(Patch,Bounce,Weight);
            Strength=FMath::Lerp(Strength,Dusk?3.8f:7.71f,float(Weight));
        }
        Reflection->SetWorldLocation(Patch);
        Reflection->SetLightColor(Dusk?FLinearColor(1.f,.739f,.533f):FLinearColor(.757f,.913f,1.f));
        Reflection->SetIntensity(Strength*FMath::SmoothStep(0.f,1.f,Listening));
    }
    if(!Locals.IsValidIndex(Conversant))return;
    const FVector Aim=PortraitPoint(Locals[Conversant]);
    const double A=1.-FMath::Exp(-Dt*9.2);
    if(ListenSwitch>0.f)
    {
        ListenSwitch=FMath::Max(0.f,ListenSwitch-Dt);
        ListenGaze=FMath::Lerp(ListenThen,Aim,1.-double(FMath::SmoothStep(0.f,.58f,ListenSwitch)));
    }
    else ListenGaze=FMath::Lerp(ListenGaze,Aim,A);
}
// A player can turn from rest just a few centimetres from the corner of
// a bridge. Prediction alone has no warning in that case. Keep a gradual
// stand-off around each visible cell near the shoulder-to-lens segment.
// Across the image the margin is wider, so the floor and lintels don't
// pull the camera down a whole staircase. This cost is optical only.
static double QuayClearance(const FRiverCover& Screen,const FVector& Pivot,const FVector& Back,double Limit)
{
    const FVector Across=FVector::CrossProduct(Back,FVector::UpVector).GetSafeNormal();
    if(Across.IsNearlyZero())return Limit;
    const FVector High=FVector::CrossProduct(Across,Back);
    // The high gallery is only four and a half metres deep. Even a
    // modest turn puts the side of a column across the long end of the
    // arm. Leave more space there, fading in while still on the stair.
    const double Range=FMath::Max(FMath::Abs(Pivot.X-10450.),FMath::Abs(Pivot.Y-14600.));
    const double Deck=FMath::SmoothStep(325.,529.,Pivot.Z)*(1.-FMath::SmoothStep(590.,744.,Pivot.Z)) *
        FMath::SmoothStep(1050.,1295.,Range)*(1.-FMath::SmoothStep(1670.,1850.,Range));
    const double Margin=FMath::Lerp(2.83,1.73,Deck);
    constexpr double Lift=6.1;
    const double Room=Limit-106.;
    const double Width=16.+Room/Margin,Height=7.+Room/Lift;
    const FVector Pad=Across.GetAbs()*Width+High.GetAbs()*Height;
    const FVector A=Pivot+Back*(59.-Room/4.5);
    const FVector B=Pivot+Back*(Limit+24.);
    const FVector Low=A.ComponentMin(B)-Pad;
    const FVector Top=A.ComponentMax(B)+Pad;
    auto Brick=[](const FVector& V)
    {
        return FIntVector(FMath::FloorToInt(V.X/80.),FMath::FloorToInt(V.Y/80.),FMath::FloorToInt(V.Z/80.));
    };
    const FIntVector First=Brick(Low),Last=Brick(Top);
    for(int32 X=First.X;X<=Last.X;++X)
    for(int32 Y=First.Y;Y<=Last.Y;++Y)
    for(int32 Z=First.Z;Z<=Last.Z;++Z)
    {
        const int32* Page=Screen.Lookup.Find(FIntVector(X,Y,Z));
        if(!Page)continue;
        // 8x8 columns packed into the same 80 cm brick as Screen.Solid.
        const FVector Origin=FVector(X,Y,Z)*80.+FVector(5.)-Pivot;
        for(int32 J=0;J<64;++J)
        {
            uint32 Bits=Screen.Cells[*Page+J];
            if(!Bits)continue;
            const FVector Column=Origin+FVector((J>>3)*10.,(J&7)*10.,0.);
            while(Bits)
            {
                const FVector D=Column+FVector(0.,0.,FPlatformMath::CountTrailingZeros(Bits)*10.);
                Bits&=Bits-1;
                const double Along=FVector::DotProduct(D,Back);
                const double Front=FMath::Max(106.,Along-24.);
                if(Front>=Limit)continue;
                const double H=FMath::Max(0.,FMath::Abs(FVector::DotProduct(D,Across))-16.)*Margin;
                if(Front+H>=Limit)continue;
                const double V=FMath::Max(0.,FMath::Abs(FVector::DotProduct(D,High))-7.)*Lift;
                const double Near=FMath::Max(0.,59.-Along)*4.5;
                const double Cost=H*H+V*V+Near*Near;
                if(Cost<FMath::Square(Limit-Front))Limit=Front+FMath::Sqrt(Cost);
            }
        }
    }
    return Limit;
}

namespace
{
    struct FStageRim
    {
        double X,Y,Z,R;
    };
    constexpr FStageRim Stands[]={
#include "RiverPileLines.inl"
    };

    // Sweep the sightline to the shoulder, not just the physical boom.
    // The space under the drum skins is open; it cannot be treated as
    // a wall, and the performers are moving even when the player stops.
    double ClearRanks(const ARiverRunner& P,const FRiverTroupe& Show,const FVector& Change,
        double DeltaYaw,double LastPitch,double Dt,FMinimalViewInfo& Out)
    {
        const FVector Centre=P.GetActorLocation()+FVector(0.,0.,35.);
        const FVector Offset=Out.Location-Centre;
        const double Range=Offset.Size();
        const double Elevation=Offset.Rotation().Pitch;
        if(Range<100. || Elevation>78. || P.bAtCover || P.bFraming)return -90.;
        const double Near=1.-FMath::SmoothStep(181.,335.,Centre.Z);
        const double Open=FMath::SmoothStep(0.,170.,FMath::Min(
            FMath::Min(Centre.X-9300.,11579.-Centre.X),FMath::Min(Centre.Y-13420.,15780.-Centre.Y)));
        const double Weight=Near*Open*FMath::SmoothStep(-33.,-2.,Elevation);
        if(Weight<.0001)return -90.;
        const bool Follow=LastPitch> -89. && Dt>.0001 && Dt<.125;
        const FVector Stride=Follow?(Change*.33/Dt).GetClampedToMaxSize(211.):FVector::ZeroVector;
        const double Turn=Follow?FMath::Clamp(DeltaYaw*.33/Dt,-53.,53.):0.;
        const FVector Initial=Offset.GetSafeNormal2D();
        double Need=Elevation,Now=Elevation;
        const int32 Steps=Follow?4:0;
        for(int32 I=0;I<=Steps;++I)
        {
            const double U=I*.25;
            const FVector At=Centre+Stride*U;
            const FVector Back=Initial.RotateAngleAxis(Turn*U,FVector::UpVector);
            double Target=Elevation;
            auto Avoid=[&](double X,double Y,double Top,double Radius)
            {
                const double DX=X-At.X,DY=Y-At.Y;
                const double Ahead=DX*Back.X+DY*Back.Y;
                if(Ahead<=-122. || Top+17.<=At.Z)return;
                const double Side=FMath::Abs(DX*Back.Y-DY*Back.X);
                if(Side>=Radius+172.)return;
                const double Gap=FMath::Sqrt(DX*DX+DY*DY)-Radius;
                if(Gap>=430.)return;
                const double Face=FMath::SmoothStep(-122.,43.,Ahead);
                const double Across=1.-FMath::SmoothStep(Radius*.83+13.,Radius+172.,Side);
                const double Forward=1.-FMath::SmoothStep(172.,430.,Gap);
                const double High=FMath::RadiansToDegrees(FMath::Atan2(Top+17.-At.Z,FMath::Max(18.,Gap+1.)));
                Target=FMath::Max(Target,FMath::Lerp(Elevation,FMath::Min(76.,High),Face*Across*Forward*Weight));
            };
            for(const auto& Rim:Stands)Avoid(Rim.X,Rim.Y,Rim.Z,Rim.R);
            for(const auto& Team:Show.Pair)
            {
                const auto& L=Team.Rig;
                const FVector Head=L.Origin.TransformPosition(L.Now.Head);
                const FVector Drapery=L.Origin.TransformPosition(FVector(0.,-49.,FMath::Max(133.,L.Now.Head.Z-6.)));
                const FVector Tail=L.Origin.TransformPosition(L.Now.Belt+L.TailShift+FVector(0.,-132.,0.));
                Avoid(Head.X,Head.Y,Head.Z+53.,57.);
                Avoid(Drapery.X,Drapery.Y,Drapery.Z,53.);
                Avoid(Tail.X,Tail.Y,Tail.Z+40.,46.);
            }
            if(I==0)Now=Target;
            Need=FMath::Max(Need,FMath::Lerp(Target,Elevation,FMath::SmoothStep(0.,1.,U)));
        }
        if(Follow)
        {
            // Look ahead into a turn, but let the previous row ease out
            // behind a runner. Avoid bobbing with the lion head.
            const double Rate=Need>LastPitch?24.:8.;
            const double Step=(Need-LastPitch)*(1.-FMath::Exp(-Rate*Dt));
            Need=FMath::Max(Now-5.,LastPitch+FMath::Clamp(Step,-88.*Dt,126.*Dt));
        }
        const double Raise=Need-Elevation;
        if(Raise>.01)
        {
            const double Span=FMath::Lerp(Range,FMath::Min(302.,Range),FMath::SmoothStep(0.,49.,Raise));
            const double Arc=FMath::DegreesToRadians(Need);
            Out.Location=Centre+Span*(Initial*FMath::Cos(Arc)+FVector::UpVector*FMath::Sin(Arc));
            Out.Rotation.Pitch=FMath::Max(-84.,Out.Rotation.Pitch-Raise);
        }
        return FMath::Max(Need,Elevation);
    }

#if !UE_BUILD_SHIPPING
    // Check actual moving triangles, independent of the three points
    // used by the camera. Trace both views in the same animation sample.
    int32 ClothCover(const FRiverTroupe& Show,const FVector& Eye,const FVector& Here)
    {
        int32 Covered=0;
        for(const auto& Team:Show.Pair)
        {
            const auto& L=Team.Rig;
            if(L.Indices.IsEmpty())continue;
            const FVector From=L.Origin.InverseTransformPosition(Eye);
            const FVector At=L.Origin.InverseTransformPosition(Here);
            FBox Bounds(ForceInit);
            for(const auto& Point:L.Vertices)Bounds+=Point;
            for(int32 K=0;K<3;++K)
            {
                if(Covered&(1<<K))continue;
                const FVector To=At+FVector(0.,0.,19.+25.*K);
                if(!FMath::LineBoxIntersection(Bounds,From,To,To-From))continue;
                FVector Where,Normal;
                for(int32 J=0;J+2<L.Indices.Num();J+=3)
                {
                    if(!FMath::SegmentTriangleIntersection(From,To,L.Vertices[L.Indices[J]],
                        L.Vertices[L.Indices[J+1]],L.Vertices[L.Indices[J+2]],Where,Normal))continue;
                    Covered|=1<<K;
                    break;
                }
            }
        }
        return Covered;
    }
#endif
}

void ARiverCrowd::ClearAwning(const ARiverRunner& P,float Dt,FMinimalViewInfo& Out)
{
    // Most hanging lamps, serving boards and bridge scrolls do not block
    // pawns. Keep them out of the optical path without adding invisible
    // walls. Use the physical boom as the outer limit and ease back out.
    const FVector Here=P.GetActorLocation();
    const bool Quay=Here.Y>12000. && Here.Y<17100. && Here.X>700. && Here.X<13800. && Here.Z<760.;
    const bool Books=Here.Y< -7100. && Here.Y> -11240. && Here.X> -7470. && Here.X< -1830. && Here.Z<410.;
    const bool Kitchens=FMath::Abs(Here.Y)<1870. && FMath::Abs(Here.X-7860.)<1630. && Here.Z<410.;
    // Courtyard branches are outside the ridge but can still cross the
    // boom when the player turns around at the verge. House roofs use
    // invisible pitch contacts as well as full tiled meshes. Retain the
    // shorter arm when stepping off into a gap, then release it smoothly.
    const auto* Walk=P.GetCharacterMovement();
    const bool AtEave=Walk && Here.Z>223. && Here.Z<1800. &&
        (River::IsPantile(Cast<UStaticMeshComponent>(Walk->CurrentFloor.HitResult.GetComponent())) ||
        (Walk->IsFalling() && PorchLimit<498.));
    if(!(Quay || Books || Kitchens || AtEave) || P.bTitle || Screen.Lookup.IsEmpty())
    {
        PorchLimit=500.;
        PorchFrame=0;
        return;
    }

    const FVector Pivot=Here+FVector(0.,0.,45.+P.PileLift);
    const FVector Ray=Out.Location-Pivot;
    const double Length=Ray.Size();
    const bool Track=GFrameCounter!=0 && PorchFrame+1==GFrameCounter && Dt>.0001f && Dt<.125f &&
        FVector::DistSquared(LastPorchPivot,Pivot)<FMath::Square(100.);
    const FVector Change=Pivot-LastPorchPivot;
    const FRotator Turn=(Out.Rotation-LastPorchAim).GetNormalized();
    LastPorchPivot=Pivot;
    LastPorchAim=Out.Rotation;
    PorchFrame=GFrameCounter;
    if(!Track)PorchLimit=500.;
    if(Length<108. || Length>510.)
    {
        // Do not immediately spring back out when the physical arm clears a corner.
        PorchLimit=Length<108.?108.:500.;
        return;
    }
    auto Depth=[&](const FVector& Start,const FVector& Back)
    {
        const FVector Side=FVector::CrossProduct(Back,FVector::UpVector).GetSafeNormal()*9.;
        // Do not treat an isolated thin string as a lamp.
        int32 Streak=0;
        for(double D=59.;D<=Length+8.;D+=5.)
        {
            const FVector Mid=Start+Back*D;
            const bool Hit=Screen.Solid(Mid) ||
                (AtEave && Screen.Solid(Mid+FVector(0.,0.,32.*FMath::Max(0.,1.-D/Length))));
            const bool Wide=Screen.Solid(Mid+Side) || Screen.Solid(Mid-Side);
            Streak=(Hit || Wide)?Streak+1:0;
            if((Hit && Wide) || Streak>=3)
                return FMath::Min(Length,FMath::Max(106.,D-24.));
        }
        return Length;
    };

    const FVector Back=Ray/Length;
    const double Now=Depth(Pivot,Back);
    double Limit=Now;
    // The first solid 10 cm cell used to pull the lens in by up to two metres in one
    // frame. Follow the moving shoulder and pan through a short arc, tightening before
    // a post enters the sightline. Keep both the actual spring arm and depth as hard
    // limits, even for a sudden change of direction. Never change the controller aim.
    if(Track && Now>110. && P.Boom && !AtEave)
    {
        constexpr double Horizon=.292;
        const FVector Travel=(Change*(Horizon/Dt)).GetClampedToMaxSize(179.);
        const double Yaw=FMath::Clamp(Turn.Yaw*Horizon/Dt,-42.,42.);
        const double Pitch=FMath::Clamp(Turn.Pitch*Horizon/Dt,-18.,18.);
        const double Motion=Travel.Size()+Length*FMath::DegreesToRadians(FMath::Abs(Yaw)+FMath::Abs(Pitch));
        const int32 Count=FMath::Clamp(FMath::CeilToInt(Motion/16.),0,12);
        const FVector ArmBase=Here+P.Boom->TargetOffset;
        const FCollisionShape Shape=FCollisionShape::MakeSphere(P.Boom->ProbeSize);
        FCollisionQueryParams Test(SCENE_QUERY_STAT(PorchCorner),false,&P);
        for(int32 I=1;I<=Count;++I)
        {
            const double U=double(I)/(Count+1);
            const double Ease=FMath::SmoothStep(0.,1.,U);
            if(FMath::Lerp(106.,Length,Ease)>=Limit)break;
            const FVector Next=Pivot+Travel*U;
            FRotator Bearing=Back.Rotation();
            Bearing.Yaw+=Yaw*U;
            Bearing.Pitch-=Pitch*U;
            const FVector Way=Bearing.Vector();
            double Ahead=Depth(Next,Way);
            FHitResult Hit;
            const FVector Start=ArmBase+Travel*U;
            if(GetWorld()->SweepSingleByChannel(Hit,Start,Next+Way*Ahead,FQuat::Identity,
                ECC_Camera,Shape,Test) && !Hit.bStartPenetrating)
                Ahead=FMath::Min(Ahead,FMath::Max(106.,FVector::Dist(Next,Hit.Location)));
            Limit=FMath::Min(Limit,FMath::Lerp(Ahead,Length,Ease));
        }
    }
    if(Quay && !AtEave && Limit>106. && Track)
        Limit=QuayClearance(Screen,Pivot,Back,Limit);
    // Only the speculative part of the correction can be rate-limited.
    // A real overlap this frame still wins over both forms of smoothing.
    if(Track)Limit=FMath::Min(Now,FMath::Max(Limit,PorchLimit-1140.*Dt));
    PorchLimit=FMath::Min(Limit,PorchLimit+(Length-PorchLimit)*(1.-FMath::Exp(-5.7*Dt)));
    if(PorchLimit<Length)Out.Location=Pivot+Back*PorchLimit;
#if !UE_BUILD_SHIPPING
    static const bool Trace=FParse::Param(FCommandLine::Get(),TEXT("PorchTrace"));
    if(Trace)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN awning %llu %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.2f %.2f %.1f %.1f %.1f"),
            static_cast<unsigned long long>(GFrameCounter),Length,Now,Limit,PorchLimit,Pivot.X,Pivot.Y,Pivot.Z,
            Out.Rotation.Yaw,Out.Rotation.Pitch,Out.Location.X,Out.Location.Y,Out.Location.Z);
    }
#endif
    // Record the length on the physical arm above. The court may then
    // orbit the eye over a rim. RankTrace checks that final view.
    const auto* Troupe=P.Fair?P.Fair->Troupe.Get():nullptr;
    if(Troupe && Troupe->Ready && Troupe->Awake && FMath::Abs(Here.X-10450.)<1280. &&
       FMath::Abs(Here.Y-14600.)<1220. && Here.Z<315.)
    {
#if !UE_BUILD_SHIPPING
        const FVector Before=Out.Location;
#endif
        RankPitch=ClearRanks(P,*Troupe,Change,Turn.Yaw,Track?RankPitch:-90.,Dt,Out);
#if !UE_BUILD_SHIPPING
        static const bool TestRanks=FParse::Param(FCommandLine::Get(),TEXT("RankTrace"));
        if(TestRanks)
        {
            const FVector& Eye=Out.Location;
            UE_LOG(LogTemp,Display,TEXT("BIAN stageview %llu %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %d %d"),
                static_cast<unsigned long long>(GFrameCounter),Here.X,Here.Y,Here.Z,Before.X,Before.Y,Before.Z,
                Eye.X,Eye.Y,Eye.Z,Out.Rotation.Yaw,Out.Rotation.Pitch,ClothCover(*Troupe,Before,Here),ClothCover(*Troupe,Eye,Here));
        }
#endif
    }
    else RankPitch=-90.;
}

void ARiverCrowd::ListenFrame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    if(Listening<.001f)return;
    const bool Orbit=Breeze.Active() && Breeze.Arrival.On();
    const float Ease=Orbit?float(FRiverBreeze::ArcEase(Listening)):FMath::SmoothStep(0.f,1.f,Listening);
    const double Near=FMath::SmoothStep(.03f,.96f,P.LeanWeight);
    // The shoulder dolly and the tighter look share a sightline. Drawing
    // closer changes the framing continuously, including mid-reply.
    // On the smaller speaker, drift toward the gap between the pair.
    // Use the travelling focus, not the instantaneous speaker ID. Keep
    // the linked wrists above the captions and leave room for a topknot.
    const double Low=bKinView?1.-FMath::SmoothStep(-6.,17.,ListenGaze.Z-ListenAt.Z):0.;
    const FVector Lateral=FVector::CrossProduct(FVector::UpVector,(ListenAt-ListenFrom).GetSafeNormal2D());
    const double Open=Low*FMath::Clamp(FVector::DotProduct(ListenAt-ListenGaze,Lateral)/27.,-1.,1.);
    const double Framing=bKinView?3.1+6.15*Low:4.9;
    const FVector Center=ListenGaze+ListenAside*3.6-FVector(0.,0.,Framing)+Lateral*(Open*2.45);
    const bool Mask=Locals.IsValidIndex(Current) && (Locals[Current].Serial==231 || Locals[Current].Serial==232) && P.Fair && P.Fair->Lion;
    const auto Subject=Mask?P.Fair->Lion->Mask->GetComponentLocation()-FVector(0.,0.,14.):Center;
    // Establish the height difference and hands first. Travel across
    // the pair as each speaker takes over, without cutting during a reply.
    const double In=bKinView?FMath::SmoothStep(.41,2.18,double(Clock-ListenBegan)):0.;
    const double Pass=FMath::Sin(PI*ListenSwitch/.58);
    const double Travel=In*(1.-.64*Pass);
    const FVector Shift=(ListenGaze-ListenAt).GetClampedToMaxSize(66.);
    const FVector Pan=FVector(Shift.X,Shift.Y,Shift.Z*.37)*(.228*Travel);
    FVector Goal=FMath::Lerp(ListenAt+Pan,Subject,Near);
    const FVector Slide=(ListenAt-ListenFrom)*(.065*Travel)+Pan*.48;
    FVector Close=FMath::Lerp(ListenFrom+Slide,Center,.239*Near)+Lateral*(Near*Open*21.);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverShoulder),false,&P);
    Params.AddIgnoredActor(this);
    FHitResult Hit;
    double Portrait=Mask?245.:bDuetView?98.:86.;
    double Extra=1.;
    if(bKinView)
    {
        int32 W=0,H=0;
        if(auto* Player=Cast<APlayerController>(P.GetController()))Player->GetViewportSize(W,H);
        Extra=H>0?FMath::Max(1.,double(W)/H/1.778):1.;
        Portrait=(104.+6.*Low)*Extra;
    }
    double Width=FMath::Lerp(ListenSpan*(1.-.034*Travel),Portrait+40.*Pass,Near);
    Breeze.Frame(*this,Close,Goal,Width,Extra);
    FVector Shot=Orbit?Breeze.Arrival.View(Out.Location,Close,Ease):
        FMath::Lerp(Out.Location,Close,double(Ease))+ListenArch*(4.*Ease*(1.-Ease));
    if(GetWorld()->SweepSingleByChannel(Hit,P.GetActorLocation()+FVector(0,0,63),Shot,
        FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(10),Params) && !Hit.bStartPenetrating)
        Shot=Hit.Location;
    const bool Moving=Breeze.Active() && !ListenArch.IsNearlyZero() && !Orbit;
    if(Moving)
    {
        const auto& Child=Locals[Breeze.Toys[Breeze.Kind].Young];
        // Reframe the child while stepping around the visitor. A blend
        // of endpoint directions can look at the ground midway around.
        const double Across=FMath::SmoothStep(.0f,.36f,Ease)*(1.-FMath::SmoothStep(.72f,1.f,Ease));
        Goal=FMath::Lerp(Goal,Child.EyesWorld()-FVector(0.,0.,12.),Across*.83);
    }
    const double Range=FVector::Dist(Goal,Shot);
    const double Fov=FMath::Clamp(2.*FMath::RadiansToDegrees(FMath::Atan2(Width*.5,Range)),12.,Mask?78.:Breeze.Active()?71.:62.);
    if(Orbit)
    {
        // Relax just the player's initial look offset, not the moving
        // camera direction. A slerp into a travelling target delays the
        // first pan and then overspeeds it as the subject comes around.
        const auto From=(Breeze.Arrival.Pivot-Out.Location).Rotation();
        const auto Offset=(Out.Rotation-From).GetNormalized();
        const float Sight=FMath::SmoothStep(.0f,.64f,Ease);
        const auto Focus=FMath::Lerp(Breeze.Arrival.Pivot,Goal,double(Sight));
        Out.Rotation=((Focus-Shot).Rotation()+Offset*(1.-Sight)).GetNormalized();
    }
    else
    {
        const float Sight=Moving?FMath::SmoothStep(.0f,.48f,Ease):Ease;
        Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Goal-Shot).Rotation().Quaternion(),Sight).Rotator();
    }
    Out.Location=Shot;
    Out.FOV=FMath::Lerp(Out.FOV,float(Fov),Ease);
}
