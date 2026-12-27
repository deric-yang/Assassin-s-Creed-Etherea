#include "RiverWish.h"
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "RiverTraffic.h"
#include "RiverMotion.h"
#include "RiverCrowd.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"

namespace
{
    struct FPicture
    {
        int32 Lamp;
        const TCHAR *Model,*Caption,*Name,*First,*Second;
    };
    constexpr FPicture Window[]={
        {3,TEXT("PinwheelLamp"),TEXT("纸风车"),TEXT("团儿"),TEXT("想把风车的风"),TEXT("留到夏天给阿娘")},
        {2,TEXT("SoundingLamp"),TEXT("第八条船"),TEXT("九斤"),TEXT("第八条船换我撑"),TEXT("爷爷坐船头")},
        {4,TEXT("SchoolLamp"),TEXT("夹在书里"),TEXT("阿砚"),TEXT("先生莫怪"),TEXT("书里夹了鞠场的草")},
        {1,TEXT("ApricotLamp"),TEXT("绦结狮儿"),TEXT("春杏"),TEXT("等我学会打结"),TEXT("给婆婆编只小狮子")}
    };
    static_assert(UE_ARRAY_COUNT(Window)==FRiverWish::Count);
    constexpr double SurfaceZ=URiverTraverse::Surface;
    double InkStep(double A,double B,double Time){return FMath::SmoothStep(A,B,Time);}
    FVector OnWater(FVector P){P.Z=SurfaceZ+3.;return P;}
}

int32 FRiverWish::Index(int32 I)
{
    for(int32 K=0;K<Count;K++)if(Window[K].Lamp==I)return K;
    return INDEX_NONE;
}
const TCHAR* FRiverWish::Model(int32 I){return Window[I].Model;}
const TCHAR* FRiverWish::Title(int32 I){return Window[I].Caption;}
const TCHAR* FRiverWish::Author(int32 I){return Window[I].Name;}
const TCHAR* FRiverWish::Line(int32 I,int32 N){return N?Window[I].Second:Window[I].First;}
bool FRiverWish::Holds(const FFloatingLight& L) const{return Held() && Kind==L.Wish;}
FFloatingLight* FRiverWish::Find(const ARiverRunner& P,int32 I)
{
    if(I<0 || I>=Count || !P.Crowd || !P.Crowd->Traffic)return nullptr;
    auto& Lamps=P.Crowd->Traffic->Lights;
    const int32 K=Window[I].Lamp;
    if(Lamps.IsValidIndex(K) && Lamps[K].Wish==I && Lamps[K].Cup)return &Lamps[K];
    return nullptr;
}
FString FRiverWish::SavePath(bool bPrevious)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverNoSave")))return {};
    FString Folder=FPaths::ProjectSavedDir();
    FString Probe;
    if(FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe))
    {
        // A replay always writes to its own folder. A continuity test
        // can read an earlier replay's book but never modifies that file.
        if(bPrevious)
        {
            FString Past;
            if(!FParse::Value(FCommandLine::Get(),TEXT("EarlierLeaf="),Past) ||
               (!Past.StartsWith(TEXT("eddy")) && !Past.StartsWith(TEXT("echo"))) || !Past.Contains(TEXT("Wish")) ||
               Past!=FPaths::MakeValidFileName(Past) || Past.Len()>112)return FString();
            Probe=Past;
        }
        Folder=Folder/TEXT("Checks")/FPaths::MakeValidFileName(Probe);
    }
    return Folder/TEXT("SaveGames")/TEXT("VotiveLeaves.txt");
}
int32 FRiverWish::ReadBook(int32& Last,bool bPrevious)
{
    Last=INDEX_NONE;
    FString S;
    const FString Source=SavePath(bPrevious);
    if(Source.IsEmpty() || !FFileHelper::LoadFileToString(S,*Source))return 0;
    S.TrimStartAndEndInline();
    if(!S.StartsWith(TEXT("Reed:")) || S.Len()!=6+Count)return 0;
    int32 Mask=0;
    for(int32 I=0;I<Count;++I)
    {
        if(S[5+I]=='1')Mask|=1<<I;
        else if(S[5+I]!='0')return 0;
    }
    const int32 Page=S[5+Count]-'0';
    if(Page<0 || Page>=Count || !(Mask&(1<<Page)))return 0;
    Last=Page;
    return Mask;
}
void FRiverWish::OpenBook()
{
    ReadMask=ReadBook(LastRead,true);
    EchoMask=Echoes(true)&ReadMask;
}
int32 FRiverWish::EchoCount() const
{
    int32 N=0;
    for(int32 I=0;I<Count;++I)if(HasEcho(I))++N;
    return N;
}
const TCHAR* FRiverWish::Memory(int32 I)
{
    constexpr const TCHAR* Answers[]={
        TEXT("阿娘的袖口，藏着夏天的风。"),TEXT("爷爷坐船头，九斤掌舵。"),
        TEXT("夹在春字下，草儿还青。"),TEXT("小狮子眨了眼，去守婆婆的梦。")};
    static_assert(UE_ARRAY_COUNT(Answers)==Count);
    return I>=0 && I<Count?Answers[I]:TEXT("");
}
int32 FRiverWish::Echoes(bool bPrevious)
{
    const FString Path=SavePath(bPrevious);
    FString Text;
    if(Path.IsEmpty() || !FFileHelper::LoadFileToString(Text,*(FPaths::GetPath(Path)/TEXT("VotiveReplies.txt"))))return 0;
    Text.TrimStartAndEndInline();
    if(Text.Len()!=5+Count || !Text.StartsWith(TEXT("Wind:"),ESearchCase::CaseSensitive))return 0;
    int32 Value=0;
    for(int32 I=0;I<Count;++I)
    {
        if(Text[I+5]=='1')Value|=(1<<I);
        else if(Text[I+5]!='0')return 0;
    }
    return Value;
}
void FRiverWish::Reply(int32 I)
{
    if(!HasRead(I))return;
    EchoMask|=(1<<I);
    const FString Path=SavePath();
    if(Path.IsEmpty()){bEchoStored=false;return;}
    const FString Folder=FPaths::GetPath(Path);
    const FString Name=Folder/TEXT("VotiveReplies.txt");
    const FString Draft=Name+TEXT(".new");
    FString Probe;
    if(!FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe))
    {
        int32 Earlier;
        ReadMask|=ReadBook(Earlier);
        EchoMask|=Echoes()&ReadMask;
    }
    // A continuity check reads a previous route. Copy that book only
    // into the *new* isolated save, so another route can reopen it.
    if(!Probe.IsEmpty() && !IFileManager::Get().FileExists(*Path))
    {
        const FString Seed=SavePath(true);
        bStored=!Seed.IsEmpty() && IFileManager::Get().MakeDirectory(*Folder,true) &&
            IFileManager::Get().Copy(*Path,*Seed,false)==COPY_OK;
    }
    FString Text(TEXT("Wind:"));
    for(int32 K=0;K<Count;++K)Text.AppendChar(HasEcho(K)?'1':'0');
    bEchoStored=bStored && IFileManager::Get().MakeDirectory(*Folder,true)
        && FFileHelper::SaveStringToFile(Text,*Draft,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
        && IFileManager::Get().Move(*Name,*Draft,true,false,false,true);
}
void FRiverWish::File()
{
    if(Kind==LastRead && HasRead(Kind) && bStored)return;
    LastRead=Kind;
    ReadMask|=1<<Kind;
    const auto Path=SavePath();
    if(Path.IsEmpty()){bStored=false;return;}
    const auto Draft=Path+TEXT(".new");
    int32 Other;
    // Keep earlier pages on disk if two local windows are open.
    FString Probe;
    if(!FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Probe))ReadMask|=ReadBook(Other);
    FString S(TEXT("Reed:"));
    for(int32 I=0;I<Count;++I)S.AppendChar(HasRead(I)?'1':'0');
    S.AppendChar('0'+Kind);
    bStored=IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true)
        && FFileHelper::SaveStringToFile(S,*Draft,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
        && IFileManager::Get().Move(*Path,*Draft,true,false,false,true);
}

int32 FRiverWish::ReadCount() const
{
    int32 Total=0;
    for(int32 I=0;I<Count;++I)if(HasRead(I))++Total;
    return Total;
}
int32 FRiverWish::Waypoint(const ARiverRunner& P,FVector& World) const
{
    // Follow the actual floating lights. A bookmark changes to the next
    // unread picture only after the player has let go.
    int32 Pick=INDEX_NONE;
    double Best=DBL_MAX;
    const FVector Here=P.GetActorLocation();
    for(int32 I=0;I<Count;++I)
    {
        auto* L=Find(P,I);
        if(!L)continue;
        const auto At=L->Cup->GetComponentLocation();
        const double Score=Holds(*L)?-1.:FVector::Dist2D(At,Here)+(HasRead(I)?1.e5:0.);
        if(Score<Best)
        {
            Pick=I;Best=Score;World=At;
        }
    }
    return Pick;
}
bool FRiverWish::Available(const ARiverRunner& P,int32 I)
{
    const auto* L=Find(P,I);
    if(!L)return false;
    const auto A=P.GetActorLocation();
    const auto B=L->Cup->GetComponentLocation();
    if(FVector::DistSquared2D(A,B)>FMath::Square(175.) || FMath::Abs(A.X)<595.)return false;
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RiverPaperOpen),false,&P);
    const auto Hand=FVector(0,0,13.);
    if(P.GetWorld()->LineTraceTestByChannel(A+Hand,B+Hand,ECC_Pawn,Q))return false;
    // A lantern can be near enough to read through a hull. Do not pull
    // it through the timber. Leave swimming available on either side.
    for(const auto& Boat:P.Crowd->Traffic->Fleet)
    {
        if(!Boat.Hull || FVector::DistSquared2D(Boat.Location,A)>FMath::Square(1070.))continue;
        const bool Skiff=!Boat.Hitch.IsNearlyZero();
        const auto F=Boat.Hull->GetForwardVector().GetSafeNormal2D();
        const double Half=(Skiff?241.:536.)*Boat.Scale;
        for(const auto& At:{A,B,FMath::Lerp(A,B,.5)})
        {
            const auto V=At-Boat.Location;
            const auto Axis=FMath::Clamp(FVector::DotProduct(F,V),-Half,Half);
            if((V-F*Axis).SizeSquared2D()<FMath::Square((Skiff?75.:145.)*Boat.Scale+26.))return false;
        }
    }
    return true;
}
int32 FRiverWish::Nearest(const ARiverRunner& P) const
{
    const auto A=P.GetActorLocation();
    const auto Forward=P.GetActorForwardVector();
    if(!P.Traverse || P.Mode!=ERunnerMove::Swim || A.Z>SurfaceZ+21. ||
       P.Traverse->bBank || P.Traverse->bGrip || Held())return INDEX_NONE;
    double Best=1.e6;
    int32 Chosen=INDEX_NONE;
    for(int32 I=0;I<Count;I++)
    {
        if(!Available(P,I))continue;
        const auto To=Find(P,I)->Cup->GetComponentLocation()-A;
        const double Facing=FVector::DotProduct(Forward,To.GetSafeNormal2D());
        const double Score=To.Size2D()-34.*Facing+(HasRead(I)?46.:0.);
        if(Score<Best){Best=Score;Chosen=I;}
    }
    return Chosen;
}
bool FRiverWish::Read(ARiverRunner& P)
{
    if(Held())return LetPass(true);
    const int32 I=Nearest(P);
    const auto* L=Find(P,I);
    if(!L)return false;
    First=L->Cup->GetComponentTransform();
    Lead=OnWater(P.GetActorLocation());
    Course=(First.GetLocation()-Lead).GetSafeNormal2D();
    if(Course.IsNearlyZero())Course=P.GetActorForwardVector();
    Kind=I;
    StartYaw=P.GetActorRotation().Yaw;
    Swing=FMath::FindDeltaAngleDegrees(StartYaw,Course.Rotation().Yaw-16.);
    Side=1.;
    // Keep the near bank out of the lens. The preferred view is over
    // the reaching arm, with enough room on the left for a short poem.
    const auto Right=FVector::CrossProduct(FVector::UpVector,Course);
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RiverPaperSide),false,&P);
    for(double Sign:{1.,-1.})
    {
        const FVector Eye=Lead-Course*69.+Right*(Sign*117.)+FVector(0,0,63.);
        const auto At=Lead+Course*42.+FVector(0,0,14.);
        if(FMath::Abs(Eye.X)<551.)continue;
        if(P.GetWorld()->SweepTestByChannel(At,Eye,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(10.),Q))continue;
        Side=Sign;break;
    }
    Age=0.;Drift=-1.;
    bReturn=bReplied=bLoose=bWet=bFiled=false;
    P.bQuitConfirm=false;
    P.NoteTime=0.f;
    ++Times;
    return true;
}
bool FRiverWish::LetPass(bool bPush)
{
    if(!Held())return false;
    if(Drift<0.)
    {
        bReturn=bPush && Age>=1.30;
        Drift=0.;
    }
    return true;
}
void FRiverWish::Close()
{
    Kind=INDEX_NONE;
    Age=0.;Drift=-1.;
    bReturn=bLoose=bWet=bReplied=false;
}
float FRiverWish::Framing() const
{
    return Held()?InkStep(.035,1.084,Age)*(1.-InkStep(.118,.894,Drift)):0.;
}
float FRiverWish::Words() const
{
    return Held()?InkStep(.963,1.337,Age)*(1.-InkStep(.0,.398,Drift)):0.;
}
float FRiverWish::Lift() const
{
    return Held()?10.8*InkStep(.054,.728,Age)*(1.-InkStep(.22,.845,Drift)):0.;
}
float FRiverWish::Reach() const
{
    return Held()?InkStep(.178,.771,Age)*(1.-InkStep(bReturn?.431:.345,bReturn?.838:.787,Drift)):0.;
}
float FRiverWish::Fold() const
{
    return Held()?InkStep(.741,1.235,Age)*(1.-InkStep(bReturn?.096:.0,bReturn?.456:.376,Drift)):0.;
}
float FRiverWish::Fingers() const
{
    const float T=Fold();
    // Slip the thumb behind the wood before curling the fingertips.
    // This path is measured in the bind space of the right hand.
    return .817*T+.117*InkStep(.785,1.,T);
}
FTransform FRiverWish::Place() const
{
    const double S=Age+FMath::Max(.0,Drift);
    const double Bob=1.09*FMath::Sin(3.13*S);
    const double Roll=2.7*FMath::Cos(2.773*S);
    const double Push=bReturn?3.85*InkStep(.01,.295,Drift)+21.15*InkStep(.35,.788,Drift):0.;
    const auto At=Lead+Course*(87.+Push)+FVector(0,0,Bob);
    const FRotator Level(1.8*FMath::Sin(2.7*S),Course.Rotation().Yaw-20.+Roll*.82,Roll);
    const double Alpha=InkStep(.067,.768,Age);
    const auto Attitude=FQuat::Slerp(First.GetRotation(),Level.Quaternion(),Alpha);
    return FTransform(Attitude,FMath::Lerp(First.GetLocation(),At,Alpha));
}
FVector FRiverWish::Handle() const
{
    return Place().TransformPosition(FVector(-24.1,0.,12.4));
}
void FRiverWish::Step(ARiverRunner& P,float Dt,bool bSteer)
{
    if(!Held())return;
    auto* L=Find(P,Kind);
    if(!L || P.Mode!=ERunnerMove::Swim){Close();return;}
    if((P.bMap || P.bHelp) && Drift<0.)return;
    if(Drift<0.)Age+=Dt;
    else Drift+=Dt;
    if(!bSteer)bLoose=true;
    if((bSteer && bLoose && Age>.498) || Age>16.)LetPass(true);
    if(!bWet && Age>=1.11)
    {
        bWet=true;
        P.Traverse->Lap(Handle(),.45f);
        if(P.Sound)P.Sound->Sweep(Handle(),.319f);
    }
    if(!bFiled && Age>=1.30 && Drift<0.)
    {
        File();
        bFiled=true;
    }
    if(!bReplied && bReturn && Drift>.115)
    {
        bReplied=true;
        ++Sent;
        P.Traverse->Lap(Handle(),.663f);
        if(P.Sound)P.Sound->Sweep(Handle(),.52f);
    }
    // Braking consumes at most a few centimetres after the request.
    // Keep the handle in arm's reach while the traveller finds balance.
    Lead=OnWater(P.GetActorLocation());
    // Traffic advances first to make the hulls available to movement.
    // Publish the held transform again at this frame's hand sample,
    // otherwise the wood trails the fingers by a full render tick.
    L->Cup->SetWorldTransform(Place());
    P.SetActorRotation(FRotator(0.,StartYaw+Swing*InkStep(0.,.669,Age),0.));
    if(Drift>.905)
    {
        L->Current.Speed=Course*(bReturn?71.:17.);
        Close();
    }
}
void FRiverWish::Pose(const ARiverRunner& P,URiverMotion& M,float Dt) const
{
    const auto Root=P.GetMesh()->GetComponentTransform();
    // Anticipate the settled handle while still turning towards the lamp.
    // Chasing its current heading (it can spin nearly half a turn) flips
    // the wrist's pronation even before the hand is close to the wood.
    const FTransform Actual=Place();
    const double Weight=Reach();
    const double Time=Age+FMath::Max(.0,Drift);
    const double CourseYaw=P.GetActorRotation().Yaw+16.;
    const double Roll=2.7*FMath::Cos(2.773*Time);
    const FRotator Level(1.8*FMath::Sin(2.7*Time),CourseYaw-20.+Roll*.82,Roll);
    const FVector Along=FRotator(0.,CourseYaw,0.).Vector();
    const double Fall=InkStep(.566,.767,Age);
    const FQuat Rot=FQuat::Slerp(Level.Quaternion(),Actual.GetRotation(),Fall).GetNormalized();
    const FVector Aim=Lead+Along*87.+FVector(0.,0.,1.09*FMath::Sin(3.13*Time));
    const FVector Bar=FMath::Lerp(Aim,Actual.GetLocation(),Fall)+Rot.RotateVector(FVector(-24.1,0.,12.4));
    // Approach from above the handle and on our side of it. The original
    // measured grip takes over before folding the thumb around the bar.
    const FVector Over=(FVector(0.,0.,10.9)-Along*9.8)*(4.*Weight*(1.-Weight));
    const auto Hand=(Root.GetRotation().Inverse()*Rot*FRotator(18.,0.,0.).Quaternion()*FRotator(0.,180.,0.).Quaternion()).GetNormalized();
    const float T=Fold();
    const double Settle=InkStep(.615,1.,T);
    const double Fore=13.3-7.32*T+1.03*Settle;
    const double Height=7.4-7.32*T+.784*Settle;
    const FVector Pad=Hand.RotateVector(FVector(-Fore,-.51,-Height));
    const FVector Touch=Root.InverseTransformPosition(Bar+Over)-Pad;
    M.Hands[1].Lead(Touch,FVector(-.535,-.391,-.92),Hand,float(Weight),true);
    M.Look(Place().GetLocation()+FVector(0,0,19.),.83*Framing(),Dt);
}
void FRiverWish::View(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    const auto Mix=Framing();
    if(Mix<.001)return;
    const auto Right=FVector::CrossProduct(FVector::UpVector,Course);
    const auto At=OnWater(P.GetActorLocation());
    const auto Shoulder=Right*Side;
    const auto Focus=At+Course*49.+FVector(0,0,20.);
    const auto Aim=Focus-Right*16.;
    auto Eye=Focus-Course*(122.-9.*Mix)+Shoulder*117.+FVector(0,0,52.);
    FCollisionQueryParams Q(SCENE_QUERY_STAT(RiverPaperClose),false,&P);
    FHitResult H;
    if(P.GetWorld()->SweepSingleByChannel(H,Focus,Eye,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(8.),Q))Eye=H.Location;
    // Travel around the head, not through it, for a lamp reached after
    // the traveller has swum past it and turned to look over a shoulder.
    const auto A=Out.Location-Focus,B=Eye-Focus;
    const auto Before=A.Rotation(),After=B.Rotation();
    const float Yaw=Before.Yaw+FMath::FindDeltaAngleDegrees(Before.Yaw,After.Yaw)*Mix;
    const auto Angle=FRotator(FMath::Lerp(Before.Pitch,After.Pitch,Mix),Yaw,0.);
    FVector Final=Focus+Angle.Vector()*FMath::Lerp(A.Size(),B.Size(),Mix);
    if(P.GetWorld()->SweepSingleByChannel(H,Focus,Final,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(8.),Q))Final=H.Location;
    const auto Target=FMath::Lerp(Out.Location+Out.Rotation.Vector()*269.,Aim,double(Mix));
    Out.Location=Final;
    Out.Rotation=(Target-Final).Rotation();
    Out.FOV=FMath::Lerp(Out.FOV,45.6f,Mix);
}
