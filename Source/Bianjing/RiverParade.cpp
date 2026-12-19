#include "RiverParade.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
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
    Mask->SetWorldTransform(FTransform(Now.Q,Focus+Now.Head));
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
    Pearl->SetRelativeRotation(Twirl);
    Curl->SetWorldLocationAndRotation(StandAt(1).TransformPosition(Now.Belt),
       Rotate(Up,Now.Gaze*1.3+Shake*2.)*Rotate(Right,Now.Ear+Shake)*Rotate(JawAxis,12.+Wiggle));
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
        Vertices.SetNum(N);Normals.SetNum(N);Tex.SetNum(N);Thread.SetNum(N);Tint.Init(FLinearColor::White,N);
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
            Vertices[At]=Point;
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
