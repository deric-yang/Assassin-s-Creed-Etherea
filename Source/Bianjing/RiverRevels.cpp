#include "RiverRevels.h"
#include "RiverCrowd.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Components/SkeletalMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"

namespace
{
    const FVector Centre(3580.,-7731.,332.);
    const FVector Cable(3580.,-7317.,646.);
    constexpr double Half=937.;
    const FVector Front(3580.,-7195.,152.);
    // Source is a contiguous 30 Hz take. The last sample equals the first.
    void Indices(float Frame,int32 Count,int32& A,int32& B,float& Alpha)
    {
        const float Where=FMath::Fmod(FMath::Fmod(Frame,float(Count))+float(Count),float(Count));
        const int32 J=FMath::FloorToInt(Where);
        A=FMath::Clamp(J,0,Count-1);
        B=A+1;
        Alpha=Where-J;
    }
}

FTransform FShedAct::Sample(int32 Part,float Frame) const
{
    int32 A,B;float T;
    Indices(Frame,Length,A,B,T);
    FTransform Result;
    Result.Blend(Keys[A*Width+Part],Keys[B*Width+Part],T);
    return Result;
}
FVector FShedAct::Position(float Frame) const
{
    int32 A,B;float T;
    Indices(Frame,Length,A,B,T);
    return FMath::Lerp(Walk[A],Walk[B],T);
}
UStaticMeshComponent* URiverRevels::Item(const FString& Asset)
{
    auto* M=River::Item(Crowd,Crowd->GetRootComponent(),Asset);
    if(!M)
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing stage object %s"),*Asset);
        bComplete=false;
        return nullptr;
    }
    M->SetVisibility(false);
    Things.Add(M);
    return M;
}

void URiverRevels::Open(ARiverCrowd& Manager)
{
    Crowd=&Manager;
    auto Table=River::Read(TEXT("Revels"));
    if(!Table)return;
    bComplete=true;
    for(int32 Index=0; Index<Crowd->Locals.Num();Index++)
    {
        auto& N=Crowd->Locals[Index];
        if(!N.Motion || !Table->HasField(N.Key))continue;
        const auto& Row=Table->GetObjectField(N.Key);
        if(Row->GetStringField(TEXT("body"))!=N.Kind)continue;
        FShedAct Act;
        Act.Pose=*Row->GetStringField(TEXT("clip"));
        Act.Resident=Index;
        Act.Origin=FTransform(FRotator(0,N.Stops[0].Yaw,0),N.Initial-FVector(0,0,.9));
        for(const auto& K : Row->GetArrayField(TEXT("items")))
        {
            const FString Tag=K->AsString();
            Act.Props.Add(Tag==TEXT("Breath")?nullptr:Item(Tag));
        }
        Act.Width=Act.Props.Num();
        for(const auto& K : Row->GetArrayField(TEXT("frames")))
        {
            const auto& V=K->AsArray();
            if(V.Num()!=Act.Width*9){bComplete=false;return;}
            auto Axis=[&](int32 I){return FVector(V[I]->AsNumber(),V[I+1]->AsNumber(),V[I+2]->AsNumber());};
            for(int32 J=0;J<Act.Width*9;J+=9)
                Act.Keys.Emplace(FRotationMatrix::MakeFromXZ(Axis(J+3),Axis(J+6)).ToQuat(),Axis(J));
        }
        Act.Length=Row->GetArrayField(TEXT("frames")).Num()-1;
        if(Act.Length<2 || !Act.Width){bComplete=false;return;}
        if(N.Serial==139)
        {
            for(const auto& K: Row->GetArrayField(TEXT("travel")))
            {
                const auto& V=K->AsArray();
                Act.Walk.Emplace(V[0]->AsNumber(),V[1]->AsNumber(),V[2]->AsNumber());
            }
            if(Act.Walk.Num()!=Act.Length+1){bComplete=false;return;}
        }
        if(N.Serial==141)
        {
            if(auto* Drum=Item(TEXT("RedDrum")))
                Drum->SetWorldTransform(FTransform(FVector(Row->GetNumberField(TEXT("barrel")),0.,.0))*Act.Origin);
            for(const auto& K: Row->GetArrayField(TEXT("beats")))Act.Beats.Add(K->AsNumber());
        }
        N.Motion->LoadLibrary(N.Kind,{Act.Pose});
        if(!N.Motion->Ready(Act.Pose)){bComplete=false;continue;}
        N.Body->AddTickPrerequisiteActor(Crowd);
        N.Body->SetBoundsScale(N.Serial==139?2.26f:1.39f);
        Acts.Add(N.Serial,MoveTemp(Act));
    }
    if(Acts.Num()!=5)return;
    for(int32 J=0;J<22;J++)Wire.Add(Item(TEXT("RopeSpan")));
    for(int32 J=0;J<2;J++)
    {
        Glow[J].Body=Item(TEXT("SwingLantern"));
        Ribbon[J].Make(&Manager,J?-1:1);
    }
    Kindle();
    UE_LOG(LogTemp,Display,TEXT("BIAN stage open complete=%d performers=%d props=%d beats=%d"),int32(bComplete),
        Acts.Num(),Things.Num(),Acts.FindChecked(141).Beats.Num());
}
FResident* URiverRevels::Get(int32 Serial) const
{
    if(const auto* A=Acts.Find(Serial))return &Crowd->Locals[A->Resident];
    return nullptr;
}
FTransform URiverRevels::Anchor(const FShedAct& Act) const
{
    if(Act.Walk.IsEmpty())return Act.Origin;
    const bool Back=Time>=20.f;
    const float F=FMath::Fmod(Time,20.f)*30.f;
    const FVector Track=Act.Position(F);
    const double X=Back?-Track.X:Track.X;
    const double Heading=(Back?180.:0.)+Track.Y;
    return FTransform(FRotator(0.,Heading,0.),Cable+FVector(X,0,-Track.Z));
}
FVector URiverRevels::Prop(int32 Serial,int32 Index) const
{
    const auto* A=Acts.Find(Serial);
    return A && A->Props.IsValidIndex(Index) && A->Props[Index]?A->Props[Index]->GetComponentLocation():FVector::ZeroVector;
}
void URiverRevels::SetTime(float NewTime)
{
    Time=FMath::Fmod(NewTime+40.f,40.f);
    Previous=Time;
    bSet=true;
}
bool URiverRevels::Cross(float Marker) const
{
    return (Previous<Time)?(Marker>Previous && Marker<=Time):
        ((Time<Previous) && (Marker>Previous || Marker<=Time));
}
float URiverRevels::Frame(int32 Serial) const
{
    auto* A=Acts.Find(Serial);
    return A?FMath::Fmod(Time*30.f,float(A->Length)):0.f;
}
void URiverRevels::Update(ARiverRunner& P,const FVector& View,float Dt)
{
    if(!Ready())return;
    Eye=View;
    Previous=Time;
    Time=Study>=0 ? Study : FMath::Fmod(Time+Dt,40.f);
    const double Range=FMath::Min(FVector::Distance(View,Centre),FVector::Distance(P.GetActorLocation(),Centre));
    const bool bShow=Range<9350.;
    const bool Cut=!bVisible || bSet || Dt>.122f;
    if(bShow!=bVisible)
    {
        bVisible=bShow;
        for(const auto& C:Things)C->SetVisibility(bShow);
        for(auto& S:Ribbon)if(S.Mesh)S.Mesh->SetVisibility(bShow);
        if(!bShow)Fire(0);
    }
    if(!bVisible)return;
    ++ShowFrames;
    bSet=false;
    for(const auto& KV:Acts)
    {
        const auto& Act=KV.Value;
        const float F=Frame(KV.Key);
        const FTransform T=Anchor(Act);
        for(int32 K=0;K<Act.Width;K++)
        {
            FTransform W=Act.Sample(K,F)*T;
            if(KV.Key==140)W.SetScale3D(FVector(6.8/9.4));
            if(auto* C=Act.Props[K])C->SetWorldTransform(W);
            else if(KV.Key==138)Breath=W;
        }
        if(KV.Key==143)for(auto& S:Ribbon)S.Weave(Act,F);
    }
    MoveCable(Dt,Cut);
    Fire(Dt);
    if(Range<3380 && !P.bTitle)Music(P);
}
void URiverRevels::Perform(FResident& N,float Dt)
{
    const auto& A=Acts.FindChecked(N.Serial);
    const float Phase=Frame(N.Serial)/float(A.Length);
    const FTransform T=Anchor(A);
    N.Ground=T.GetLocation();
    N.Yaw=T.Rotator().Yaw;
    N.Gesture=A.Pose;
    N.Body->SetWorldLocationAndRotation(N.Ground,T.GetRotation()*FRotator(0,-90,0).Quaternion());
    N.Motion->Pose(A.Pose,Dt,0,.053f,Phase);
    if(N.Serial==143)
    {
        // Use the two poses that drive the batons and the ribbon trails.
        // Mirroring the finger direction also mirrors the thumb, never the
        // normal. The animation worker derives the pole from this reach.
        const auto& Body=N.Body->GetComponentTransform();
        for(int I=0;I<2;++I)
        {
            const auto Handle=(A.Sample(I,Frame(143))*T).GetRelativeTransform(Body);
            const double D=I?-1.:1.;
            const FQuat Grip=FRotationMatrix::MakeFromXZ(Handle.GetUnitAxis(EAxis::X)*D,
                Handle.GetUnitAxis(EAxis::Z)).ToQuat();
            const FVector Pad(7.26*D,0.,-1.54);
            auto& Hand=N.Motion->Hands[I];
            Hand.Lead(Handle.GetLocation()-Grip.RotateVector(Pad),FVector::DownVector,Grip,1.f,true,Pad);
            Hand.bStream=true;
        }
    }
}
void URiverRevels::MoveCable(float Dt,bool Cut)
{
    const auto& A=Acts.FindChecked(139);
    const auto T=Anchor(A);
    Position=T.GetLocation();
    const double X=Position.X-Cable.X;
    const double Sag=Cable.Z-Position.Z;
    HighWater=FMath::Max(HighWater,float(Sag));
    auto At=[&](double J)->FVector
    {
        const double S=FMath::Lerp(-Half,Half,J/Wire.Num());
        const double Y=(S<X)?(S+Half)/(Half+X):(Half-S)/(Half-X);
        const double H=FMath::Lerp(Y,1.-S*S/(Half*Half),.315);
        return Cable+FVector(S,0,-Sag*H-3.);
    };
    for(int32 J=0;J<Wire.Num();J++)
    {
        const FVector Start=At(J),End=At(J+1);
        Wire[J]->SetWorldTransform(FTransform((End-Start).Rotation(),Start,FVector((FVector::Dist(End,Start)+.65)*.01,1.,1.)));
    }
    const auto Bar=A.Props[0]->GetComponentTransform();
    for(int32 J=0;J<2;J++)
    {
        FTrailingLamp& Lamp=Glow[J];
        const FVector Hanger=Bar.TransformPosition(FVector(0.,J==0?160.6:-160.6,-4.4));
        // Point-mass pendulum with a moving pivot. Constraint and drag
        // are sub-stepped at 120 Hz to keep the line taut through a turn.
        if(Cut){Lamp.Last=Hanger;Lamp.Offset=FVector(0,0,-48);Lamp.Speed=FVector::ZeroVector;}
        const int32 Steps=FMath::Clamp(FMath::CeilToInt(Dt*120),1,18);
        const double h=Dt/Steps;
        FVector Here=Lamp.Last+Lamp.Offset;
        for(int32 L=0;L<Steps;L++)
        {
            const FVector Pivot=FMath::Lerp(Lamp.Last,Hanger,double(L+1)/Steps);
            const FVector Before=Here;
            Lamp.Speed=(Lamp.Speed-FVector(0,0,981.)*h)*FMath::Exp(-1.49*h);
            Here+=Lamp.Speed*h;
            FVector Unit=(Here-Pivot).GetSafeNormal();
            if(Unit.Z>-.17) Unit=(FVector(Unit.X,Unit.Y,-.176)).GetSafeNormal();
            Here=Pivot+48.*Unit;
            Lamp.Speed=(Here-Before)/FMath::Max(.00001,h);
        }
        Lamp.Last=Hanger;
        Lamp.Offset=Here-Hanger;
        const FQuat R=FRotationMatrix::MakeFromZX(-Lamp.Offset,Bar.GetUnitAxis(EAxis::X)).ToQuat();
        Lamp.Body->SetWorldLocationAndRotation(Hanger,R);
    }
}

void FStageRibbon::Make(ARiverCrowd* Owner,int32 InSide)
{
    Side=InSide;
    Mesh=River::Movable<UProceduralMeshComponent>(Owner,Owner->GetRootComponent());
    Mesh->SetCastShadow(false);
    Mesh->SetVisibility(false);
    Mesh->SetMaterial(0,River::Asset<UMaterialInterface>(Side<0?TEXT("Surfaces/M_VermilionSilk"):TEXT("Surfaces/M_GoldSilk")));
    constexpr int32 Steps=48;
    constexpr int32 Rails=5;
    TArray<int32> Tri;
    TArray<FProcMeshTangent> Tangents;
    Curve.SetNumZeroed(Steps+1);
    for(int32 I=0; I<=Steps;++I)
    {
        for(int32 J=0;J<Rails;++J)
        {
            const int32 K=Edges.Num();
            const float U=I/float(Steps), V=J/float(Rails-1);
            UV.Add(FVector2D(U*3.05,V*.158));
            Edges.Add(FVector(U*305,V*15.8,0));
            Normals.Add(FVector::UpVector);
            Tint.Add(FLinearColor(1.f,V,U,1.f));
            if(I && J)Tri.Append({K-Rails-1,K,K-Rails,K-Rails-1,K-1,K});
        }
    }
    Mesh->CreateMeshSection_LinearColor(0,Edges,Tri,Normals,UV,Tint,Tangents,false);
}
void FStageRibbon::Weave(const FShedAct& Cue,float Frame)
{
    const int32 Part=Side>0?1:0;
    Mesh->SetWorldTransform(Cue.Origin);
    const auto Lead=Cue.Sample(Part,Frame);
    const FVector Head=Lead.TransformPosition(FVector(32.,0.,0.));
    // A delayed sweep of each hand drives the two edges. Integrate by
    // arclength and limit local stretch. The hem drops behind the turn.
    Curve[0]=Head;
    FVector Tangent=Lead.GetUnitAxis(EAxis::X);
    const int32 N=Curve.Num()-1;
    for(int32 I=1;I<=N;++I)
    {
        const double U=I/double(N);
        const auto T=Cue.Sample(Part,Frame-41.7f*U);
        FVector Following=T.TransformPosition(FVector(32.,0.,0.));
        Following+=FVector(63.*U+21.*FMath::Sin(U*10.+Frame*PI/30),Side*38.*U,-(67.*U*U+16.*U));
        Following.Z=FMath::Max(5.,Following.Z);
        FVector Desired=(Following-Curve[I-1]).GetSafeNormal();
        Tangent=FMath::Lerp(Tangent,Desired,.206+.284*FMath::Min(1.,U*7.)).GetSafeNormal();
        FVector P=Curve[I-1]+6.67*Tangent;
        P.Z=FMath::Max(P.Z,6.+9.*U);
        Curve[I]=P;
    }
    FVector Across=Lead.GetUnitAxis(EAxis::Z);
    for(int32 I=0;I<=N;++I)
    {
        const double U=I/double(N);
        Tangent=(Curve[FMath::Min(N,I+1)]-Curve[FMath::Max(0,I-1)]).GetSafeNormal();
        Across=FVector::VectorPlaneProject(Across,Tangent).GetSafeNormal();
        if(Across.IsNearlyZero())Across=FVector::CrossProduct(Tangent,FVector::RightVector).GetSafeNormal();
        Across=FQuat(Tangent,.063*FMath::Cos(10.*U-Frame*PI/30.)+.03*Side).RotateVector(Across);
        const FVector Normal=FVector::CrossProduct(Tangent,Across).GetSafeNormal();
        const double W=FMath::Lerp(2.71,9.8,FMath::Min(1.,U*13.))*(1.-.344*FMath::Pow(U,8.));
        for(int32 J=0;J<5;++J)
        {
            const double V=J*.5-1.;
            const double Crease=.91*FMath::Sin(6.*V+U*7.-Frame*PI/60.);
            Edges[I*5+J]=Curve[I]+Across*(V*W)+Normal*Crease;
            Normals[I*5+J]=(Normal-Across*(Crease*.31)).GetSafeNormal();
        }
    }
    TArray<FProcMeshTangent> Tangents;
    Mesh->UpdateMeshSection_LinearColor(0,Edges,Normals,UV,Tint,Tangents);
}

void URiverRevels::Music(ARiverRunner& P)
{
    if(!P.Sound)return;
    const float Duck=Crowd->SpeechTime>0?.38f:1.f;
    auto Hit=[&](FName Key,FVector Where,float Gain){P.Sound->Theatre(Key,Where,Duck*Gain);};
    const auto& A=Acts.FindChecked(141);
    const FVector Drum=A.Origin.TransformPosition(FVector(82.,0.,117.));
    for(int32 Cell=0;Cell<10;Cell++)
    {
        const float Start=Cell*4.f;
        for(int32 J=0;J<A.Beats.Num();++J)
        {
            if(!Cross(Start+A.Beats[J]/30.f))continue;
            ++DrumHits;
            const bool bFinal=Cell==7 || Cell==8 || Cell==9;
            float Gain=(J==0 || J==5)?.255f:(J%3==1?.163f:.124f);
            if(!bFinal && J>=10)Gain*=.707f;
            if(bFinal)Gain*=1.263f;
            if(Cell==2 || Cell==6)Gain*=.558f;
            Hit("PlayDrum",Drum,Gain);
        }
        if(Cross(Start+.494f) && (Cell%3)==1)Hit("WoodClap",Drum,.171f);
        if(Cross(Start+1.096f) && Cell%2)Hit("Warble",Centre-FVector(300.,0.,0.),.143f);
    }
    if(Cross(1.24f) || Cross(21.24f))Hit("Fanfare",Centre+FVector(472.,-77.,14.),.167f);
    if(Cross(8.879f) || Cross(28.879f))Hit("Murmur",Front,.207f);
    if(Cross(9.899f) || Cross(29.899f)){Hit("Pan",Drum,.263f);++FullTurns;}
    if(Cross(13.45f) || Cross(33.45f))Hit("Gong",Drum,.256f);
    if(Cross(19.782f) || Cross(39.782f)){Hit("RainBell",Position,.137f);++CablePasses;}
    for(float Start:{5.3333f,13.3333f,21.3333f,29.3333f,37.3333f})
    {
        if(Cross(Start))
        {
            Hit("Bloom",Breath.GetLocation(),Start>36?.576f:.398f);
            ++Flares;
        }
    }
    if(Cross(10.08f) || Cross(22.917f) || Cross(30.07f) || Cross(38.751f))
        Hit("Applause",Front,Cross(38.751f)?.38f:.222f);
}
bool URiverRevels::Applause(const FResident& N) const
{
    if(!bVisible || N.Serial<144 || N.Serial>161)return false;
    const float T=FMath::Fmod(Time-N.Offset*.339f+40.f,40.f);
    for(float Key:{10.04f,22.88f,30.07f,38.77f})
        if(FMath::Fmod(T-Key+40.f,40.f)<(N.Timing*2.17f+(Key>38?.844:0)))return true;
    return false;
}
