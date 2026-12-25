#include "RiverParade.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Camera/CameraTypes.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInterface.h"

const FVector FRiverLion::Step(9447.,-594.,92.35);
const float FRiverLion::Face=-74.f;
const FVector FRiverLion::Drum=Step+FRotator(0.,Face,0.).Vector()*60.2-FVector(0,0,92.2);
const FVector FRiverLion::Staves=FVector(9804.,-774.,.15)+FRotator(0.,154.,0.).Vector()*53.1;
const FVector FRiverLion::Focus(9576.,-1045.,.15);

namespace
{
    const FName DanceNames[]={"Arouse","Flourish","LeadSun"};
    FTransform StandAt(int32 Actor)
    {
        if(Actor<=1)return FTransform(FRiverLion::Focus-FVector(0.,132.*Actor,0.));
        if(Actor==2)return FTransform(FRotator(0.,-184.,0.),FVector(9603.,-787.,.15));
        return FTransform(FRotator(0.,64.,0.),FVector(9804.,-774.,.15));
    }
    const FVector Up(0.,0.,1.);
    const FVector Right(0.,1.,0.);
    const FVector JawAxis(1.,0.,0.);
    const FName Palm[]={"hand_l","hand_r"};
    const FName Shin[]={"calf_l","calf_r"};
    const FName Ankle[]={"foot_l","foot_r"};
    const FName Flares[]={"LionHide","LionClash"};
    FVector Grip(int32 Side){return Side==0?FVector(9.8,-1.2,.5):FVector(-9.8,-1.2,.9);}
    FQuat Stave(FVector Direction)
    {
        return FRotationMatrix::MakeFromZ(Direction).ToQuat();
    }
    FTransform Rest(const USkeletalMeshComponent* Mesh,FName Bone)
    {
        const FReferenceSkeleton& Ref=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
        return Ref.GetBoneAbsoluteTransform(Ref.FindBoneIndex(Bone));
    }
    void Dress(UStaticMeshComponent* C,USceneComponent* Parent,FName Bone,const FTransform& InParent)
    {
        C->AttachToComponent(Parent,FAttachmentTransformRules::KeepRelativeTransform,Bone);
        C->SetRelativeTransform(InParent);
    }
    void Grasp(UStaticMeshComponent* C,USkeletalMeshComponent* Body,int32 Side)
    {
        const auto Bone=Rest(Body,Palm[Side]);
        // The handle measurement starts at the wrist in the bind pose.
        const FVector Web=Cast<ARiverRunner>(Body->GetOwner())?FVector(Side==0?7.24:-7.24,-.53,-1.50):Grip(Side);
        const FTransform InBind(Stave(Right),Bone.GetLocation()+Web);
        Dress(C,Body,Palm[Side],InBind.GetRelativeTransform(Bone));
    }
    void DrumBase(ARiverFair& Fair,FVector Origin,double Radius=25.,double Half=47.)
    {
        auto* Guard=River::Movable<UCapsuleComponent>(&Fair,Fair.GetRootComponent());
        Guard->SetCapsuleSize(Radius,Half);
        Guard->SetWorldLocation(Origin+Half*Up);
        Guard->SetCollisionObjectType(Half>50.?ECC_Pawn:ECC_WorldStatic);
        Guard->CanCharacterStepUpOn=ECB_No;
        Guard->SetCollisionResponseToAllChannels(ECR_Ignore);
        Guard->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Guard->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    }
}

void FRiverLion::FStick::Fetch(USkeletalMeshComponent* Body,int32 Side,bool Carry)
{
    if(bOut==Carry || !Mesh)return;
    if(Carry)
    {
        Grasp(Mesh,Body,Side);
    }
    else
    {
        Mesh->AttachToComponent(Mesh->GetOwner()->GetRootComponent(),FAttachmentTransformRules::KeepWorldTransform);
        Mesh->SetWorldTransform(Rack);
    }
    bOut=Carry;
}

bool FRiverLion::Open(ARiverFair& Parent)
{
    Fair=&Parent;
    if(!Fair->Guest || !Fair->Guest->bWanderer)return false;
    for(int i=0;i<4;++i)
    {
        FResident* N=Fair->Person(231+i);
        if(!N || !N->Body || !N->Motion)return false;
        Crew[i]=N;
        if(i<3)N->Motion->LoadLibrary(N->Kind,{DanceNames[i]});
        else N->Motion->LoadLibrary(N->Kind,{"BeatHold","BeatR","BeatL"});
        if(!N->Motion->Ready(i<3?DanceNames[i]:FName("BeatR")))return false;
    }
    auto* M=Cast<URiverMotion>(Fair->Guest->GetMesh()->GetAnimInstance());
    if(!M)return false;
    M->LoadLibrary(TEXT("FerryRunner"),{"BeatHold","BeatR","BeatL","TakeSticks"});
    if(!M->Ready("TakeSticks") || !M->Ready("BeatR") || !M->Ready("BeatL"))return false;
    auto Data=River::Read(TEXT("Sun"));
    if(!Data || Data->GetNumberField(TEXT("stride"))!=36)return false;
    for(const auto& Entry:Data->GetArrayField(TEXT("frames")))
    {
        const auto& V=Entry->AsArray();
        if(V.Num()!=36)return false;
        auto Number=[&](int32 I){return V[I]->AsNumber();};
        auto P=[&](int32 I){return FVector(Number(I),Number(I+1),Number(I+2));};
        auto& Key=Sequence.Emplace_GetRef();
        Key.Head=P(0);
        Key.Q=FQuat(Number(3),Number(4),Number(5),Number(6)).GetNormalized();
        Key.High=P(7);
        Key.Low=P(10);
        Key.Mouth=Number(13);Key.Ear=Number(14);Key.Gaze=Number(15);
        Key.Eye[0]=Number(16);Key.Eye[1]=Number(17);
        Key.Rear=P(18);Key.Back=P(21);Key.Belt=P(24);Key.Loop=P(27);
        Key.Staff=P(30);Key.Ball=P(33);
    }
    if(Sequence.Num()!=691)return false;
    TArray<uint8> Roll;
    if(!FFileHelper::LoadFileToArray(Roll,*(FPaths::ProjectContentDir()/TEXT("River/Data/Cloud.bin"))))return false;
    const uint32 Ticket[]={0x524E5553u,uint32(Sequence.Num()),uint32(Rails),5u};
    const int32 Qty=Sequence.Num()*Rails*5;
    if(Roll.Num()!=int32(sizeof(Ticket))+Qty*2 || FMemory::Memcmp(Roll.GetData(),Ticket,sizeof(Ticket)))return false;
    Pattern.SetNumUninitialized(Qty);
    FMemory::Memcpy(Pattern.GetData(),Roll.GetData()+sizeof(Ticket),Qty*2);
    bool Built=true;
    auto Part=[&](const TCHAR* Name,USceneComponent* Base=nullptr)
    {
        auto* C=River::Item(Fair,Base?Base:Fair->GetRootComponent(),Name);
        if(C)C->SetCullDistance(9400.f);
        else Built=false;
        return C;
    };
    Mask=Part(TEXT("SunLion"));
    Jaw=Part(TEXT("LionLip"),Mask);
    Fringe=Part(TEXT("LionFringe"),Jaw);
    Curl=Part(TEXT("LionCurl"));
    Reed=Part(TEXT("PearlReed"),Crew[2]->Body);
    Pearl=Part(TEXT("WheelPearl"),Reed);
    Visitors=Part(TEXT("RedStaves"));Host=Part(TEXT("RedStaves"));
    for(int s=0;s<2;s++)
    {
        Eyes[s]=Part(TEXT("LionMoon"),Mask);
        Lids[s]=Part(TEXT("LionCloud"),Mask);
        Leaves[s]=Part(TEXT("LionLeaf"),Mask);
        for(int i=0;i<2;i++)
        {
            auto* Body=Crew[i]->Body;
            auto* Boot=Part(TEXT("LionBoot"),Body);
            if(!Boot)return false;
            const auto Knee=Rest(Body,Shin[s]);
            const auto Foot=Rest(Body,Ankle[s]);
            const FTransform Bind(Stave(Knee.GetLocation()-Foot.GetLocation()),
                FMath::Lerp(Foot.GetLocation(),Knee.GetLocation(),.423));
            Dress(Boot,Body,Shin[s],Bind.GetRelativeTransform(Knee));
            auto& Hand=StickSet[i][s];
            Hand.Mesh=Part(TEXT("LionStick"));
            if(!Hand.Mesh)return false;
            if(i==0)
            {
                const FTransform Stand(FRotator(0.,Face-90.,0.),Step-92.2*Up);
                const auto& Points=Data->GetObjectField(TEXT("stow"))->GetArrayField(s==0?TEXT("l"):TEXT("r"));
                auto Point=[&](int k){return FVector(Points[k]->AsNumber(),Points[k+1]->AsNumber(),Points[k+2]->AsNumber());};
                Hand.Rack=FTransform(Stave(Point(3)),Point(0))*Stand;
                Hand.Mesh->SetWorldTransform(Hand.Rack);
            }
            else Hand.Fetch(Crew[3]->Body,s,true);
        }
    }
    auto* Brocade=River::Asset<UMaterialInterface>(TEXT("Kit/M_CrimsonCloud"));
    if(!Built || !Brocade)return false;
    Visitors->SetWorldLocation(Drum);
    Host->SetWorldLocation(Staves);
    DrumBase(Parent,Drum);
    DrumBase(Parent,Staves);
    DrumBase(Parent,Focus+Right*34.,54.,103.);
    DrumBase(Parent,Focus-Right*53.,46.,83.);
    DrumBase(Parent,Focus-Right*122.,43.,74.);
    DrumBase(Parent,StandAt(2).GetLocation(),27.,73.);
    DrumBase(Parent,StandAt(3).GetLocation(),28.,84.);
    Grasp(Reed,Crew[2]->Body,1);
    Pearl->SetRelativeLocation(64.*Up);
    Coat=River::Movable<UProceduralMeshComponent>(Fair,Fair->GetRootComponent());
    Coat->SetWorldLocation(Focus);
    Coat->SetCullDistance(9400.f);
    Coat->SetMaterial(0,Brocade);
    Next=6.11;
    Active=true;
    Place(0.,0.);
    UE_LOG(LogTemp,Display,TEXT("BIAN paper lion on two rigs with %d samples and two drummers"),Sequence.Num());
    return true;
}

FRiverLion::FPulse FRiverLion::FPulse::Blend(const FPulse& B,double T) const
{
    FPulse R;
    R.Head=FMath::Lerp(Head,B.Head,T);
    R.Q=FQuat::Slerp(Q,B.Q,T);
    R.High=FMath::Lerp(High,B.High,T);
    R.Low=FMath::Lerp(Low,B.Low,T);
    R.Rear=FMath::Lerp(Rear,B.Rear,T);
    R.Back=FMath::Lerp(Back,B.Back,T);
    R.Loop=FMath::Lerp(Loop,B.Loop,T);
    R.Belt=FMath::Lerp(Belt,B.Belt,T);
    R.Staff=FMath::Lerp(Staff,B.Staff,T);
    R.Ball=FMath::Lerp(Ball,B.Ball,T);
    R.Mouth=FMath::Lerp(Mouth,B.Mouth,T);
    R.Ear=FMath::Lerp(Ear,B.Ear,T);
    R.Gaze=FMath::Lerp(Gaze,B.Gaze,T);
    for(int i=0;i<2;++i)R.Eye[i]=FMath::Lerp(Eye[i],B.Eye[i],T);
    return R;
}
void FRiverLion::Place(double T,double Clock)
{
    const int32 I=FMath::Clamp(FMath::FloorToInt(T*60.),0,Sequence.Num()-2);
    HoopKey=I;
    HoopBias=FMath::Clamp(T*60.-I,0.,1.);
    Now=Sequence[I].Blend(Sequence[I+1],HoopBias);
    Mask->SetWorldTransform(FTransform(Now.Q,Now.Head)*Origin);
    auto Rotate=[](FVector V,double Degrees){return FQuat(V,FMath::DegreesToRadians(Degrees));};
    const double Crack=FMath::Sin(Clock*4.7)*1.39;
    const double Shake=bRunning?6.9*FMath::Sin(Clock*16.14):.1;
    const double Wiggle=.262*Now.Ear+Shake+Crack;
    Jaw->SetRelativeLocationAndRotation(FVector(0.,11.1,-19.5),Rotate(JawAxis,-Now.Mouth));
    Fringe->SetRelativeLocationAndRotation(FVector(0.,36.7,-6.3),Rotate(JawAxis,.69*Now.Mouth+Wiggle+.1*Now.Gaze));
    for(int s=0;s<2;++s)
    {
        const double Sign=s==0?1.:-1.;
        const FVector P(22.4*Sign,35.4,12.8);
        const FQuat To=Rotate(Up,Sign*4.7);
        Eyes[s]->SetRelativeLocationAndRotation(P,To*Rotate(Up,Now.Gaze+Crack)*Rotate(JawAxis,3.21+Wiggle*.37));
        const double Rise=FMath::Max(Now.Eye[s],Rattle*(s==0?81.:58.));
        Lids[s]->SetRelativeLocationAndRotation(P,To*Rotate(JawAxis,-87.+Rise*1.21));
        Leaves[s]->SetRelativeLocationAndRotation(FVector(35.1*Sign,2.2,25.7),
            Rotate(Right,Sign*(48.+Now.Ear+Wiggle+Rattle*8.))*Rotate(JawAxis,-9.-Crack*8.));
    }
    const FQuat Twirl=Rotate(Up,Clock*191.3+Now.Ear*2.+Now.Gaze*7.);
    if(Pearl)Pearl->SetRelativeRotation(Twirl);
    Curl->SetWorldLocationAndRotation(Origin.TransformPosition(Now.Belt+TailShift-132.*Right),
       Origin.GetRotation()*Rotate(Up,Now.Gaze*1.3+Shake*2.)*Rotate(Right,Now.Ear+Shake)*Rotate(JawAxis,12.+Wiggle));
    Highest=FMath::Max(Highest,Now.Head.Z);
    Deepest=FMath::Min(Deepest,Now.Head.Z);
    Drape(Clock);
}
void FRiverLion::Drape(double Clock)
{
    // A succession of hoops follows the wooden rim, both backs and
    // the tailbone. Every hoop ends in its own sagging pleated hem.
    constexpr int32 Cap=7,K=Rails-1+2*Cap,L=50,N=(K+1)*(L+1);
    const bool First=Vertices.IsEmpty();
    if(First)
    {
        Vertices.SetNum(N);Normals.SetNum(N);Tex.SetNum(N);Thread.SetNum(N);Tint.Init(Dye,N);
        for(int32 i=0;i<K;i++)for(int32 j=0;j<L;j++)
        {
            const int32 C=i*(L+1)+j;
            Indices.Append({C,C+1,C+1+L,C+1,C+2+L,C+1+L});
        }
    }
    // Upper back, embroidered bands, nearly vertical falls and a
    // turned hem. Sample one common timeline, even on a missed frame.
    const double Energy=bRunning?1.:.217;
    for(int32 i=0;i<=K;i++)
    {
        const int32 Row=FMath::Clamp(i-Cap,0,Rails-1);
        const int32 Slot=(HoopKey*Rails+Row)*5;
        auto Dim=[&](int32 J)
        {
            return .01*FMath::Lerp(double(Pattern[Slot+J]),double(Pattern[Slot+Rails*5+J]),HoopBias);
        };
        const double U=double(i)/K;
        const double X=Dim(0),Y=Dim(1),Top=Dim(2),Span=Dim(3),Foot=Dim(4);
        const double Rim=FMath::Abs(double(i-Cap-Row))/Cap;
        const double Fold=FMath::SmoothStep(0.,1.,Rim);
        const double Seam=i<Cap?1.:-1.;
        const double Flare=FMath::Cos(U*69.8-1.04);
        const double Wind=Energy*FMath::Sin(U*13.8-Clock*7.44);
        const double Height=FMath::Lerp(Top,Foot+4.,Fold);
        for(int32 j=0;j<=L;j++)
        {
            const int At=i*(L+1)+j;
            const double Side=double(j)/L,Amount=2.*Side-1.,V=FMath::Abs(Amount);
            const double Flute=FMath::Cos(7.54*Amount+U*49.7+Wind*.62);
            const double Draw=V*V*(2.28-1.28*V);
            const double Fall=(Height-Foot)*Draw;
            const double RimT=FMath::Clamp(Fall/28.,0.,1.);
            const double Round=FMath::Sqrt(FMath::Max(.0,1.-FMath::Pow(1.-RimT,3.)));
            const double Hem=FMath::SmoothStep(.614,.987,V);
            const double CurlIn=1.-.51*Fold;
            const double Shape=FMath::Lerp(Round,1.-.39*Rim,V*Fold);
            const double Pleat=1.02*Flute+.97*Flare+Hem*(.86+Wind*4.15+2.93*Flare);
            // Leave the hand slots beneath the jaw. Turn the last loops
            // underneath so even an uphill camera sees a hem at the tail.
            FVector Point;
            Point.X=X+(Amount<0.?-1.:1.)*Shape*CurlIn*(Span+Pleat+.61*Wind);
            Point.Y=Y+1.12*Flute*V+Hem*(Wind*2.6+2.06*Flare)
                +Seam*Rim*(23.-Rim*17.+2.1*(1.-V));
            Point.Z=Height-Fall+.98*Flute+Hem*(1.46*Wind+2.86*Flare+1.87);
            Vertices[At]=Point+TailShift*FMath::SmoothStep(.22,.78,U);
            if(First)Tex[At]=FVector2D(U,Side);
        }
    }
    for(int32 i=0;i<=K;++i)for(int32 j=0;j<=L;++j)
    {
        const int32 At=i*(L+1)+j;
        const FVector Long=Vertices[At+(i==K?0:L+1)]-Vertices[At-(i==0?0:L+1)];
        const FVector Cross=Vertices[At+(j==L?0:1)]-Vertices[At-(j==0?0:1)];
        Normals[At]=FVector::CrossProduct(Long,Cross).GetSafeNormal();
        Thread[At]=FProcMeshTangent(Long.GetSafeNormal(),false);
        if(j>0)MaxEdge=FMath::Max(MaxEdge,(Vertices[At]-Vertices[At-1]).Size());
    }
    if(First)Coat->CreateMeshSection_LinearColor(0,Vertices,Indices,Normals,Tex,Tint,Thread,false);
    else Coat->UpdateMeshSection_LinearColor(0,Vertices,Normals,Tex,Tint,Thread);
}

bool FRiverLion::Spot(const ARiverRunner& P) const
{
    return Active && P.GetActorLocation().Y>Drum.Y+44. &&
        Fair->Reachable(P,Step,159.,.13) && FVector::DotProduct(P.GetControlRotation().Vector(),
            (Drum-P.GetActorLocation()).GetSafeNormal2D())>.186;
}
void FRiverLion::Enter(ARiverRunner& P)
{
    Fair->Arrange(P,ELaneGame::Dance,Step,Face,12.09);
    ++Guests;
    Played=0;Stroke=-3.;StartAt=-99.;
    bYield=bQueued=bBeat=bLeft=bShout=false;
    Fair->Speak(P,234);
}
void FRiverLion::Press(ARiverRunner& P)
{
    if(bYield || Fair->bQuitting || P.MoveDuration-P.MoveTime<1.11)return;
    if(P.MoveTime<Fair->Opening+Take-.467 || P.MoveTime-Stroke<.14)return;
    bQueued=true;
    P.MoveDuration=FMath::Max(P.MoveDuration,P.MoveTime+4.489f);
}
void FRiverLion::Close(ARiverRunner& P,bool Failed)
{
    if(!Failed && !Fair->bQuitting && Played<3)P.SetNote(TEXT("还差几声，狮子便醒了。"));
    for(int i=0;i<2;++i)StickSet[0][i].Fetch(P.GetMesh(),i,false);
    bQueued=false;
    bYield=false;
    Still=0.;
}
void FRiverLion::Return(ARiverRunner& P)
{
    if(bYield)return;
    bYield=true;
    bQueued=false;
    Fair->EndClock=P.MoveTime;
    Fair->bQuitting=true;
    const double Withdrawal=FMath::Clamp(P.MoveTime-Fair->Opening,.0,Take);
    const double Remaining=FMath::Clamp(Stroke+Stick-P.MoveTime,.0,Stick);
    P.MoveDuration=FMath::Min(P.MoveDuration,P.MoveTime+float(Withdrawal+.051+Remaining));
}
bool FRiverLion::Taut(const ARiverRunner& P) const
{
    return P.MoveTime-Fair->Opening>=34./60. && P.MoveDuration-P.MoveTime>=34./60.;
}
void FRiverLion::Advance(ARiverRunner& P,float Dt)
{
    if(P.MoveTime<Fair->Opening)return;
    if(bQueued && P.MoveTime>=Fair->Opening+Take && P.MoveTime-Stroke>=Stick-.022)
    {
        bQueued=bBeat=false;
        bLeft=(Played&1)!=0;
        Stroke=P.MoveTime;
    }
    const double Hits=P.MoveTime-Stroke;
    if(!bBeat && Stroke>=0 && Hits>=Strike)
    {
        bBeat=true;
        ++Thumps;
        ++Played;
        Rattle=1.;
        if(P.Sound && P.Sound->Samples.Contains(TEXT("LionHide1")))
        {
            P.Sound->Theatre(Flares[0],Drum+94.*Up,Played==3?.821f:.626f);
            ++Heard;
        }
        if(Played==3)
        {
            ++Invitations;
            if(!bRunning)StartDance(P);
            StartAt=P.MoveTime;
            if(!bYield)
            {
                P.MoveDuration=P.MoveTime+float(Run-Performance)+2.07f;
                bShout=true;
            }
        }
    }
    if(P.MoveDuration-P.MoveTime<1.1)bQueued=false;
}
void FRiverLion::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    const double Phase=FMath::Min(double(P.MoveTime-Fair->Opening),double(P.MoveDuration-P.MoveTime));
    if(Phase<Take)M.Pose("TakeSticks",Dt,0.,.094f,float(FMath::Clamp(Phase/Take,0.,1.)));
    else if(P.MoveTime-Stroke<Stick)M.Pose(bLeft?"BeatL":"BeatR",Dt,0.,.04f,float((P.MoveTime-Stroke)/Stick));
    else M.Pose("BeatHold",Dt,0.,.075f,.515f);
    for(int i=0;i<2;i++)StickSet[0][i].Fetch(P.GetMesh(),i,Taut(P));
    const bool Watch=Played>=3 && P.MoveTime-Stroke>=.658;
    M.Look(Watch?Mask->GetComponentLocation():Drum+94.*Up,Watch?.94f:.263f,Dt);
}
FString FRiverLion::Hint(const ARiverRunner& P) const
{
    if(P.Mode==ERunnerMove::Free)return TEXT("E　借一双鼓槌");
    if(P.MoveTime-Fair->Opening<Take-.469 || P.MoveDuration-P.MoveTime<1.1)return FString();
    if(Played<3)return FString::Printf(TEXT("空格　击鼓　　鼓响 %d / 3　　 E　放下鼓槌"),Played);
    return TEXT("空格　和鼓　　 E　放下鼓槌");
}
void FRiverLion::StartDance(ARiverRunner& P)
{
    bRunning=true;
    Performance=Previous=ShowTime=0.;
    Bar=0;
    ++Dances;
    if(P.Sound)P.Sound->Theatre(Flares[1],Staves+103.*Up,.21f);
}
void FRiverLion::BeginDrum(ARiverRunner& P)
{
    BeatName=(Turns&1)?"BeatL":"BeatR";
    ++Turns;
    LeadTime=Age;BeatPhase=0.;
}
void FRiverLion::Music(ARiverRunner& P)
{
    // Accent the brothers' lifts, arrivals and final handshake with
    // the audience. Niu always has time to complete his previous stroke.
    constexpr double Song[]={.68,1.38,2.13,2.93,3.91,4.81,5.54,6.34,7.12,7.89,8.69,9.46,10.39,11.23};
    const bool Beside=Fair->Game==ELaneGame::Dance;
    const bool Near=FVector::DistSquared(Focus,P.GetActorLocation())<FMath::Square(2150.);
    if(bRunning)
    {
        if(Bar<int(UE_ARRAY_COUNT(Song)) && Performance>=Song[Bar]-Strike)
        {
            BeginDrum(P);++Bar;
        }
        if(P.Sound && Near)
        {
            for(double TickAt:{.58,1.23,3.94,5.5,7.52,9.14,10.51})
                if(Previous<TickAt && Performance>=TickAt)P.Sound->Theatre(Flares[1],Staves+103.*Up,.157f);
        }
    }
    else if(!Beside && Near)
    {
        if(Still>=Next+Bar*.83 && Bar<3)
        {
            BeginDrum(P);++Bar;
        }
    }
    if(!BeatName.IsNone())
    {
        const double T=Age-LeadTime;
        if(T>=Strike && BeatPhase<Strike/Stick)
        {
            if(P.Sound && Near)P.Sound->Theatre(Flares[0],Staves+94.*Up,.507f);
            ++Drumbeats;
            if(!bRunning && !Beside)
            {
                Rattle=1.;
                if(Bar==3)StartDance(P);
            }
        }
        BeatPhase=FMath::Min(T/Stick,1.);
        if(T>=Stick){BeatName=NAME_None;BeatPhase=0.;}
    }
}
void FRiverLion::Update(ARiverRunner& P,float Dt)
{
    if(!Active)return;
    const bool Beside=Fair->Game==ELaneGame::Dance;
    const auto Here=P.GetActorLocation();
    const bool Near=FVector::DistSquared2D(Here,Focus)<FMath::Square(4620.);
    if(!Near && !bRunning && !bSeen)return;
    bSeen=Near;
    Age+=Dt;
    Previous=Performance;
    if(bRunning)
    {
        Performance=FMath::Min(Performance+Dt,Run);
        if(Performance>=Run)
        {
            bRunning=false;
            Next=11.79;Bar=0;
            Still=0.;
        }
        else if(Beside && bShout && Performance<3.2 && P.Crowd && P.Crowd->SpeechTime<=-.08f)
        {
            Fair->Speak(P,231);
            bShout=false;
        }
        else if(Beside && Played>=3 && Performance>=6.8 && Previous<6.8)
        {
            const auto* Child=Fair->Person(230);
            if(Child && FVector::DistSquared2D(Here,Child->Ground)<530.*530.)Fair->Speak(P,230);
            else Fair->Speak(P,232);
        }
    }
    else if(!Beside)Still+=Dt;
    else {Still=0.;Bar=0;}
    Rattle=FMath::Max(.0,Rattle-Dt*2.64);
    Music(P);
    if(Near || bRunning || (Previous<Run && Performance==Run))Place(Performance,Age);
}

bool FRiverLion::Perform(FResident& N,float Dt)
{
    if(!Active || N.Serial<231 || N.Serial>234)return false;
    const int Actor=N.Serial-231;
    const FTransform Body=StandAt(Actor);
    N.Ground=Body.GetLocation();
    N.Yaw=Actor<2?90.f:Actor==2?-94.f:154.f;
    N.Body->SetWorldTransform(Body);
    N.Gesture=Actor<3?DanceNames[Actor]:BeatName.IsNone()?FName("BeatHold"):BeatName;
    const float Time=Actor<3?float(Performance/Run):float(BeatPhase);
    N.Motion->Pose(N.Gesture,Dt,0.f,.047f,Time);
    if(Actor>=2)
    {
        const bool Guest=Actor==3 && Fair->Game==ELaneGame::Dance && !bRunning;
        const auto Aim=Guest?Step+60.*Up:Mask->GetComponentLocation();
        N.Motion->Look(Aim,Guest?.87f:.631f,Dt);
    }
    return true;
}

void FRiverLion::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    const double T=Fair->bQuitting?Fair->EndClock:P.MoveTime;
    const double Reveal=FMath::SmoothStep(.017,1.646,T-StartAt)*(Played>=3?1.:0.)*
        (Fair->bQuitting?1.:FMath::SmoothStep(1.07,2.84,double(P.MoveDuration-P.MoveTime)));
    const double Tilt=FMath::SmoothStep(3.07,7.87,Performance);
    const FVector Close=Drum+FVector(-129.,28.,157.);
    const FVector Around=FMath::Lerp(FVector(9384.,-736.,132.),FVector(9314.,-812.,95.),Tilt);
    const FVector Eye=FMath::Lerp(Close,Around,Reveal);
    const FVector Hide=Drum+FVector(-4.,14.,111.);
    const FVector Target=Focus+FVector(Now.Head.X*.31,Now.Head.Y*.49,118.+.235*(Now.Head.Z-131.));
    const double Rise=FMath::SmoothStep(2.86,4.7,Performance)*(1.-FMath::SmoothStep(8.76,10.27,Performance));
    Fair->Cut(P,Out,Eye,FMath::Lerp(Hide,Target,Reveal),float(58.+Reveal*(13.+Rise*14.)),
        Fair->Opening+1.12f,1.f);
}


bool FRiverTroupe::FPlayer::Prepare(ARiverFair& Owner,int32 Copy,const TArray<FName>& Moves,FVector Ground,float Heading)
{
    FResident* Source=Owner.Person(Copy);
    if(!Source || !Source->Body || !Source->Body->GetSkeletalMeshAsset())return false;
    Body=River::Movable<USkeletalMeshComponent>(&Owner,Owner.GetRootComponent());
    Body->SetSkeletalMeshAsset(Source->Body->GetSkeletalMeshAsset());
    Body->SetMaterial(0,Source->Body->GetMaterial(0));
    Body->SetLightingChannels(true,false,true);
    Body->SetWorldLocationAndRotation(Ground,FRotator(0.,Heading-90.,0.));
    Body->AddTickPrerequisiteActor(&Owner);
    Body->SetCastShadow(false);
    Body->SetCullDistance(8390.f);
    Body->SetAnimInstanceClass(URiverMotion::StaticClass());
    Body->VisibilityBasedAnimTickOption=Copy>=231?EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones:
        EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
    Motion=Cast<URiverMotion>(Body->GetAnimInstance());
    if(!Motion)return false;
    Motion->bSmall=Source->bChild;
    Motion->LoadLibrary(Source->Kind,Moves);
    return Motion->Ready(Moves[0]);
}


// The player shares the instrument model, hand poses and measured baton
// racks of the market drum. All components here belong to this gallery.
const FVector FRiverTroupe::FGalleryDrum::Stance(10677.,15949.,502.35);
const FVector FRiverTroupe::FGalleryDrum::Stand(10677.,15888.8,410.15);

bool FRiverTroupe::FGalleryDrum::Prepare(ARiverFair& Owner)
{
    if(!Owner.Lion || !Owner.Lion->Visitors)return false;
    Fair=&Owner;
    Hide=River::Item(&Owner,Owner.GetRootComponent(),TEXT("RedStaves"));
    if(!Hide)return false;
    Hide->SetWorldLocation(Stand);
    Hide->SetCullDistance(6150.f);
    const FTransform Old(FRotator(0.,FRiverLion::Face,0.),FRiverLion::Step);
    const FTransform Local(FRotator(0.,-90.,0.),Stance);
    for(int32 Side=0;Side<2;++Side)
    {
        auto& Hand=Batons[Side];
        Hand.Mesh=River::Item(&Owner,Owner.GetRootComponent(),TEXT("LionStick"));
        if(!Hand.Mesh)return false;
        Hand.Rack=Owner.Lion->StickSet[0][Side].Rack.GetRelativeTransform(Old)*Local;
        Hand.Mesh->SetWorldTransform(Hand.Rack);
        Hand.Mesh->SetCullDistance(6150.f);
    }
    DrumBase(Owner,Stand);
    return true;
}

bool FRiverTroupe::Open(ARiverFair& Owner)
{
    if(!Owner.Lion || !Owner.Lion->Active)return false;
    FRiverLion& Original=*Owner.Lion;
    for(int32 Index=0;Index<3;++Index)
    {
        auto& Team=Pair[Index];
        auto& L=Team.Rig;
        L.Fair=&Owner;
        L.Sequence=Original.Sequence;
        L.Pattern=Original.Pattern;
        L.bRunning=true;
        auto Part=[&](const TCHAR* Name,USceneComponent* Parent=nullptr)
        {
            auto* C=River::Item(&Owner,Parent?Parent:Owner.GetRootComponent(),Name);
            if(C)C->SetCullDistance(8390.f);
            return C;
        };
        L.Mask=Part(TEXT("SunLion"));
        if(!L.Mask)return false;
        L.Jaw=Part(TEXT("LionLip"),L.Mask);
        L.Fringe=Part(TEXT("LionFringe"),L.Jaw);
        L.Curl=Part(TEXT("LionCurl"));
        if(!L.Jaw || !L.Fringe || !L.Curl)return false;
        if(Index>0)
        {
            auto* Colour=River::Asset<UMaterialInterface>(Index==1?TEXT("Surfaces/M_DeepCeladon"):TEXT("Surfaces/M_WovenGold"));
            auto* Edge=River::Asset<UMaterialInterface>(Index==1?TEXT("Surfaces/M_Pearl"):TEXT("Surfaces/M_Charred"));
            for(auto* C:{L.Mask,L.Jaw,L.Curl})
                for(int32 J=0;J<C->GetNumMaterials();++J)
                {
                    auto* M=C->GetMaterial(J);
                    if(M && M->GetFName()=="M_RedHide" && Colour)C->SetMaterial(J,Colour);
                    else if(M && M->GetFName()=="M_RoseBrocade" && Edge)C->SetMaterial(J,Edge);
                }
        }
        for(int32 s=0;s<2;++s)
        {
            L.Eyes[s]=Part(TEXT("LionMoon"),L.Mask);
            L.Lids[s]=Part(TEXT("LionCloud"),L.Mask);
            L.Leaves[s]=Part(TEXT("LionLeaf"),L.Mask);
            if(!L.Eyes[s] || !L.Lids[s] || !L.Leaves[s])return false;
            if(!Team.Step[s].Prepare(Owner,231+s,{DanceNames[s]},FVector(10450.,14600.,0.),90.f))return false;
            auto* Body=Team.Step[s].Body;
            for(int32 Leg=0;Leg<2;++Leg)
            {
                auto* Boot=Part(TEXT("LionBoot"),Body);
                if(!Boot)return false;
                const auto Knee=Rest(Body,Shin[Leg]);
                const auto Foot=Rest(Body,Ankle[Leg]);
                const FTransform Bind(Stave(Knee.GetLocation()-Foot.GetLocation()),
                    FMath::Lerp(Foot.GetLocation(),Knee.GetLocation(),.423));
                Dress(Boot,Body,Shin[Leg],Bind.GetRelativeTransform(Knee));
            }
        }
        L.Coat=River::Movable<UProceduralMeshComponent>(&Owner,Owner.GetRootComponent());
        L.Coat->SetCullDistance(8390.f);
        // The cutting and rig are shared. Keep the same team colours
        // visible from the upper rail when the heads turn away.
        if(Index==1)L.Dye=FLinearColor(0.f,1.f,1.f);
        else if(Index==2)L.Dye=FLinearColor(1.f,0.f,1.f);
        L.Coat->SetMaterial(0,Original.Coat->GetMaterial(0));
        L.Active=true;
    }
    for(int i=0;i<2;++i)
    {
        const FVector Stage(i==0?11369.:11363.4,i==0?14324.:14908.8,1.8);
        if(!Beats[i].Prepare(Owner,234,{"BeatR","BeatL","BeatHold"},Stage+FVector(53.1,0.,0.),180.f))return false;
        for(int s=0;s<2;++s)
        {
            auto* Cane=River::Item(&Owner,Beats[i].Body,TEXT("LionStick"));
            if(!Cane)return false;
            Grasp(Cane,Beats[i].Body,s);
            Cane->SetCullDistance(8200.f);
        }
        DrumBase(Owner,Stage+FVector(53.1,0.,0.),24.,72.);
    }
    if(!Lesson.Prepare(Owner))return false;
    // The open floor is 13400 < Y < 15800. Keep the outer rows on the
    // deck side of the two inner rails, with room to point and turn.
    // Stagger pairs between the columns. Both stair landings stay clear.
    // The three children stand with an adult, in front of the rear posts.
    struct FSeat { int32 Id; double X,Y,Z; float Yaw; };
    const FSeat Seats[]={{230,9711,15912,410,-64},{12,9827,15932,410,-61},{5,10331,15918,410,-88},
        {4,11038,15934,410,-115},{17,11154,15911,410,-118},{20,9140,14948,410,-13},
        {10,9912,13286,410,61},{13,10265,13274,410,78},{11,10617,13287,410,102},
        {226,10751,13267,410,106},{26,11774,14317,410,167},{35,11769,14493,410,178},
        {1,9363,14212,2.1,24},{32,9432,14127,2.1,38},{16,9568,15234,2.1,-39},
        {18,10402,15436,2.1,-90},{224,10327,15465,2.1,-72},{37,11463,13858,2.1,147}};
    Gallery.Reserve(UE_ARRAY_COUNT(Seats));
    for(const auto& Q:Seats)
    {
        FPlayer F;
        if(!F.Prepare(Owner,Q.Id,{"Rest","Nod","Wave","Point","Call"},FVector(Q.X,Q.Y,Q.Z),Q.Yaw))continue;
        F.Body->SetCullDistance(5540.f);
        F.Body->SetWorldScale3D(FVector(.92+.021*(Q.Id%6)));
        Gallery.Add(F);
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN Changqing ready, three pairs, two drums, gallery %d"),Gallery.Num());
    return true;
}

namespace
{
    // The original performance lifts its shoes on two flights. Move each
    // performer only during those measured intervals. The rear rig leaves
    // 79 ms later. Its interval also drives the offset of the cloth hoops.
    FVector Tread(const double Local,int32 Cycle)
    {
        constexpr double Heights[]={56.,92.,145.,200.,236.,193.,146.,101.,62.};
        auto Mark=[](int32 Step){return 8-FMath::Abs((Step%16)-8);};
        const double T=FMath::Clamp(Local,0.,FRiverLion::Run);
        const double A=FMath::Clamp((T-5.)/.5,0.,1.);
        const double B=FMath::Clamp((T-8.667)/.433,0.,1.);
        const int32 From=Mark(Cycle*2),Next=Mark(Cycle*2+1),End=Mark(Cycle*2+2);
        const double X=From+(Next-From)*A+(End-Next)*B;
        const double Height=Heights[From]+(Heights[Next]-Heights[From])*A+(Heights[End]-Heights[Next])*B;
        return FVector(9840.+161.*X,14664.,Height+.3);
    }
}
void FRiverTroupe::Update(ARiverFair& Owner,ARiverRunner& P,float Dt)
{
    if(Failed)return;
    const double Squared=FVector::DistSquared2D(P.GetActorLocation(),FVector(10450.,14600.,0.));
    const bool Near=Squared<FMath::Square(9140.);
    if(!Near && !Awake)return;
    if(!Ready)
    {
        Ready=Open(Owner);
        if(!Ready)
        {
            Failed=true;
            UE_LOG(LogTemp,Error,TEXT("BIAN Changqing troupe unavailable"));
            return;
        }
    }
    if(Awake!=Near)
    {
        Awake=Near;
        for(auto& Group:Pair)
        {
            for(auto& Actor:Group.Step)Actor.Body->SetVisibility(Near,true);
            for(USceneComponent* Part:{static_cast<USceneComponent*>(Group.Rig.Mask),
                static_cast<USceneComponent*>(Group.Rig.Curl),static_cast<USceneComponent*>(Group.Rig.Coat)})
                Part->SetVisibility(Near,true);
        }
        for(auto& Drum:Beats)Drum.Body->SetVisibility(Near,true);
        for(auto& Watch:Gallery)Watch.Body->SetVisibility(Near,true);
    }
    if(!Near){Applause=0.f;return;}
    Clock+=Dt;
    for(int32 i=0;i<3;++i)
    {
        auto& Team=Pair[i];
        auto& L=Team.Rig;
        const double Offset=i==0?LeadOffset:i==1?.262:7.307;
        const double Full=Clock*(i==0?LeadSpeed:i==1?.946:1.09)+Offset;
        const double T=FMath::Fmod(Full,FRiverLion::Run);
        L.Origin=FTransform(FRotator(0.,i==0?0.:i==1?40.:-134.,0.),i==0?
            Tread(T,FMath::FloorToInt(Full/FRiverLion::Run)):
            i==1?FVector(10890.,14239.,4.5):FVector(10040.,14980.,4.5));
        if(i==0)
        {
            L.TailShift=Tread(T-.079,FMath::FloorToInt(Full/FRiverLion::Run))-L.Origin.GetLocation();
            const bool BothDown=(Last<FirstLanding && T>=FirstLanding) ||
                (Last<SecondLanding && T>=SecondLanding);
            Lesson.Step(P,BothDown,Clock);
            if(BothDown)++Flights;
            Last=T;
            if(P.Eaves && !P.Eaves->Journal.Satchel.Contains(TEXT("Overstep")))
            {
                const FVector Place=P.GetActorLocation();
                const double X=FMath::Abs(Place.X-10455.),Y=FMath::Abs(Place.Y-14600.);
                const bool Upstairs=X<1600. && Y<1650. && (X>1210. || Y>1190.) &&
                    Place.Z>486. && Place.Z<522. && P.GetCharacterMovement()->IsMovingOnGround();
                const bool Clear=P.Mode==ERunnerMove::Free && !P.bHelp && !P.bMap && !P.bTitle &&
                    !P.bFraming && !P.bQuitConfirm && !P.Eaves->Journal.bMenu && P.Eaves->Journal.bReady;
                if(!Greeted && Clear && FMath::Abs(Place.Y-14600.)<260. &&
                    Place.X>9260. && Place.X<9660. && Place.Z<190. && P.NoteTime<=.031f)
                {
                    Greeted=true;
                    P.SetNote(TEXT("上二楼看狮尾落桩。南廊那面鼓，正等人接呢！"),4.8f);
                }
                // A glance past the school, a covered lens or an open menu
                // cannot earn this. Test the live view, including the pitch.
                const APlayerController* PC=Cast<APlayerController>(P.GetController());
                bool Watching=false;
                if(Upstairs && Clear && PC && PC->GetViewTarget()==&P && PC->PlayerCameraManager)
                {
                    const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
                    const FVector Aim=PC->PlayerCameraManager->GetCameraRotation().Vector();
                    const FVector Centre=L.Origin.GetLocation()+FVector(0.,-66.,94.);
                    const double Dot=FVector::DotProduct(Aim,(Centre-Eye).GetSafeNormal());
                    Watching=Dot>.871 && Aim.Z<.065;
                }
                Applause=Watching?FMath::Min(3.f,Applause+Dt):0.f;
                if(BothDown && Applause>.71f && P.Eaves->Journal.Reward(*P.Eaves,TEXT("Overstep")))
                {
                    P.Eaves->Journal.Persist();
                    UE_LOG(LogTemp,Display,TEXT("BIAN gallery two pairs of shoes after %d landings"),Flights);
                }
            }
        }
        for(int32 s=0;s<2;++s)
        {
            auto& Actor=Team.Step[s];
            const FVector OffsetPos=s?FVector(0.,-132.,0.)+L.TailShift:FVector::ZeroVector;
            Actor.Body->SetWorldTransform(FTransform(OffsetPos)*L.Origin);
            Actor.Motion->Pose(DanceNames[s],Dt,0.f,.021f,float(T/FRiverLion::Run));
        }
        L.Coat->SetWorldTransform(L.Origin);
        L.Place(T,Clock+i*1.941);
    }
    for(int32 i=0;i<2;++i)
    {
        const double Cue=Clock+.375*i;
        const int32 Turn=FMath::FloorToInt(Cue/.96);
        const double Beat=Cue-.96*Turn;
        Beats[i].Motion->Pose(Beat<FRiverLion::Stick?(Turn%2?"BeatL":"BeatR"):"BeatHold",
            Dt,0.f,.054f,FMath::Min(1.f,float(Beat/FRiverLion::Stick)));
        if(Beat>=FRiverLion::Strike && Beat-Dt<FRiverLion::Strike && Squared<FMath::Square(3900.))
        {
            ++Drums;
            if(P.Sound)P.Sound->Theatre(Flares[0],Beats[i].Body->GetComponentLocation()+92.*Up,.367f);
        }
    }
    if(Squared<FMath::Square(5710.))
    {
        const FVector Nose=Pair[0].Rig.Mask->GetComponentLocation();
        for(int32 i=0;i<Gallery.Num();++i)
        {
            auto& Watch=Gallery[i];
            const double Range2=FVector::DistSquared(P.GetActorLocation(),Watch.Body->GetComponentLocation());
            Watch.Motion->bLane=Range2<FMath::Square(2200.);
            const bool bCast=Range2<FMath::Square(Watch.Body->CastShadow?1740.:1480.);
            if(bool(Watch.Body->CastShadow)!=bCast)Watch.Body->SetCastShadow(bCast);
            const double T=FMath::Fmod(Clock+.681*i,5.792+i%5);
            const auto Show=i%3==0?"Wave":i%3==1?"Point":"Nod";
            const double Wait=Clock-Lesson.Cheer-(i%6)*.067;
            const bool Clap=Wait>0. && Wait<1.62 && (Lesson.Streak>=2 || i%3==0);
            Watch.Motion->Pose(Clap?(i%2?"Call":"Wave"):T<1.92?Show:"Rest",Dt,.971f,.287f);
            Watch.Motion->Look(Nose,.798f,Dt);
        }
    }
}
