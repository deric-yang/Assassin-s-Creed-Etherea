#include "RiverChamber.h"
#include "RiverAssets.h"
#include "RiverFoundry.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "Async/Async.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"
#include "Serialization/MemoryReader.h"
#include "ProceduralMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"

namespace River::Chamber
{
struct FPanel
{
    TArray<int32> Triangles;
    TArray<FVector2D> UV;
    TArray<FColor> Threads;
    TArray<FIntPoint> Selvage;
    TArray<int16> Positions;

    bool Read(FMemoryReader& Reader,int32 Frames)
    {
        int32 Count=0,Indices=0,Seams=0;
        Reader<<Count<<Indices<<Seams;
        const int64 Values=int64(Count)*3*Frames;
        if(Reader.IsError() || Count<3 || Count>8192 || Indices<3 || Indices>12*Count ||
            Indices%3 || Seams<0 || Seams>Count ||
            Reader.TotalSize()-Reader.Tell()<Indices*2+Seams*4+Count*11+Values*2)return false;
        Triangles.Reserve(Indices);
        for(int32 I=0;I<Indices;++I)
        {
            uint16 V=0;
            Reader<<V;
            if(V>=Count)return false;
            Triangles.Add(V);
        }
        for(int32 I=0;I<Seams;++I)
        {
            uint16 A=0,B=0;
            Reader<<A<<B;
            if(A>=Count || B>=Count)return false;
            Selvage.Emplace(A,B);
        }
        UV.SetNumUninitialized(Count);
        for(auto& ST:UV)
        {
            float U=0,V=0;
            Reader<<U<<V;
            if(!FMath::IsFinite(U) || !FMath::IsFinite(V))return false;
            ST=FVector2D(U,V);
        }
        Threads.SetNumUninitialized(Count);
        for(auto& C:Threads){Reader<<C.R<<C.G<<C.B;C.A=255;}
        Positions.SetNumUninitialized(int32(Values));
        Reader.Serialize(Positions.GetData(),Values*2);
        if(Reader.IsError())return false;
        int16* P=Positions.GetData();
        for(int32 I=Count*3;I<Values;++I)
        {
            int32 Coord=int32(P[I])+int32(P[I-Count*3]);
            if(FMath::Abs(Coord)>12000)return false;
            P[I]=int16(Coord);
        }
        return true;
    }
};
struct FSign
{
    FVector2f Fingers;
    FVector Origin;
    FQuat Facing;
};
struct FRoll
{
    int32 Frames=0,Step=0,Object=0;
    float Scale=1.f;
    TArray<FSign> Cues,SecondStick;
    TArray<FPanel> Patterns;

    bool Read(const FString& Key)
    {
        TArray<uint8> File;
        if(!FFileHelper::LoadFileToArray(File,*(FPaths::ProjectContentDir()/TEXT("River/Data/Chamber")/(Key+TEXT(".bin")))) || File.Num()<38)
            return false;
        FMemoryReader Head(File);
        uint32 Magic=0,Stamp=0,Check=0;
        int32 Count=0,Length=0;
        Head<<Magic<<Stamp<<Frames<<Step<<Count<<Object<<Length<<Check<<Scale;
        const auto Utf=FTCHARToUTF8(*Key);
        if(Head.IsError() || Magic!=0x534c4b31 || FCrc::MemCrc32(Utf.Get(),Utf.Length())!=Stamp ||
           Count<0 || Count>2 || Frames<60 || Frames>1200 || Step<1 || Step>4 || Frames*Step>1200 ||
           Length<Frames*Step*36 || Length>32*1024*1024 || Object<0 || Object>11 || !(Scale>.01f && Scale<=2.f))return false;
        TArray<uint8> Raw;
        Raw.SetNumUninitialized(Length);
        if(!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Length,File.GetData()+Head.Tell(),File.Num()-Head.Tell()) ||
           FCrc::MemCrc32(Raw.GetData(),Length)!=Check)return false;
        FMemoryReader Reader(Raw);
        Cues.SetNumUninitialized(Frames*Step);
        for(auto& Cue:Cues)
        {
            float X=0,Y=0,Z=0,A=0,B=0,C=0,D=0;
            Reader<<Cue.Fingers.X<<Cue.Fingers.Y<<X<<Y<<Z<<A<<B<<C<<D;
            Cue.Origin=FVector(X,Y,Z);
            Cue.Facing=FQuat(A,B,C,D);
            if(Reader.IsError() || !Cue.Facing.IsNormalized() || Cue.Origin.ContainsNaN() ||
               !(Cue.Fingers.X>=0.f && Cue.Fingers.X<=1.01f && Cue.Fingers.Y>=0.f && Cue.Fingers.Y<=1.01f))return false;
        }
        if(Object==9)
        {
            SecondStick.SetNum(Frames*Step);
            for(auto& Cue:SecondStick)
            {
                float X=0,Y=0,Z=0,A=0,B=0,C=0,D=0;
                Reader<<X<<Y<<Z<<A<<B<<C<<D;
                Cue.Origin=FVector(X,Y,Z);
                Cue.Facing=FQuat(A,B,C,D);
                if(Reader.IsError() || Cue.Origin.ContainsNaN() || !Cue.Facing.IsNormalized())return false;
            }
        }
        Patterns.SetNum(Count);
        for(auto& Pattern:Patterns)if(!Pattern.Read(Reader,Frames))return false;
        return !Reader.IsError() && Reader.Tell()==Reader.TotalSize();
    }
};
using FCache=TSharedPtr<FRoll,ESPMode::ThreadSafe>;
static FCache Unfold(FString Key)
{
    auto Roll=MakeShared<FRoll,ESPMode::ThreadSafe>();
    if(Roll->Read(Key))return Roll;
    UE_LOG(LogTemp,Error,TEXT("BIAN missing or stale chamber roll %s"),*Key);
    return nullptr;
}
struct FStage
{
    TArray<FVector> Position,Normal;
    void Set(UProceduralMeshComponent& Out,int32 Layer,const FPanel& Pattern,int32 A,int32 B,double U)
    {
        const int32 Num=Pattern.UV.Num();
        const bool First=Out.GetProcMeshSection(Layer)==nullptr;
        const int16* Start=Pattern.Positions.GetData()+A*(Num*3);
        const int16* End=Pattern.Positions.GetData()+B*(Num*3);
        Position.SetNumUninitialized(Num);
        Normal.SetNumUninitialized(Num);
        for(int32 I=0;I<Num;++I,Start+=3,End+=3)
        {
            const FVector L(Start[0],Start[1],Start[2]);
            const FVector R(End[0],End[1],End[2]);
            Position[I]=(L+(R-L)*U)*.025;
            Normal[I]=FVector::ZeroVector;
        }
        const auto& Faces=Pattern.Triangles;
        for(int32 I=0;I<Faces.Num();I+=3)
        {
            const int32 X=Faces[I],Y=Faces[I+1],Z=Faces[I+2];
            // Left-handed component space after the glTF axis swap.
            const FVector W=FVector::CrossProduct(Position[Z]-Position[X],Position[Y]-Position[X]);
            Normal[X]+=W;Normal[Y]+=W;Normal[Z]+=W;
        }
        for(const auto& Pair:Pattern.Selvage)
        {
            Normal[Pair.X]+=Normal[Pair.Y];
            Normal[Pair.Y]=Normal[Pair.X];
        }
        for(auto& N:Normal)if(!N.Normalize())N=FVector::UpVector;
        if(First)Out.CreateMeshSection(Layer,Position,Faces,Normal,Pattern.UV,Pattern.Threads,{},false);
        else Out.UpdateMeshSection(Layer,Position,Normal,{},{},{});
    }
};
}
struct FChamberView
{
    River::Chamber::FCache Roll;
    TFuture<River::Chamber::FCache> Loading;
    River::Chamber::FStage Stage;
    UStaticMeshComponent* OtherStick=nullptr;
    UProceduralMeshComponent* Garment=nullptr;
    FVector Foot=FVector::ZeroVector;
    float Scale=1.f;
    double Last=-100.;
    double Wait=0.;
    bool Failed=false;
};

namespace River::Chamber
{
bool Ready(FVisitor& N,double Range,double Elevation,bool Focus)
{
    // Request the small binary on the stairs, before opening the curtain.
    // A worker only ever sees a filename and CPU data. Keep the component
    // and its last pose on a return, but let the large buffers go.
    if(!Focus && (Range>4170. || FMath::Abs(Elevation)>1860.))
    {
        if(N.Chamber && (Range>5830. || FMath::Abs(Elevation)>2420.))
        {
            N.Chamber->Roll.Reset();
            N.Chamber->Loading=TFuture<FCache>();
            N.Chamber->Stage=FStage();
            N.Chamber->Last=-100.;
        }
        return false;
    }
    if(!N.Chamber)N.Chamber=MakeShared<FChamberView>();
    auto& V=*N.Chamber;
    if(V.Roll)return true;
    if(V.Failed)return false;
    if(!V.Loading.IsValid())
    {
        V.Loading=Async(EAsyncExecution::ThreadPool,[Name=N.CueName()](){return Unfold(Name);});
    }
    if(!V.Loading.IsReady() && !Focus)return false;
    V.Roll=V.Loading.Get();
    V.Loading=TFuture<FCache>();
    V.Failed=!V.Roll;
    return V.Roll.IsValid();
}
void Bind(ARiverEaves& Hall,FVisitor& N)
{
    auto& V=*N.Chamber;
    const auto& Roll=*V.Roll;
    if(Roll.Patterns.Num())
    {
        V.Garment=Movable<UProceduralMeshComponent>(&Hall,N.Body);
        V.Garment->SetLightingChannels(true,false,true);
        V.Garment->SetCastShadow(true);
        V.Garment->SetMaterial(0,Asset<UMaterialInterface>(TEXT("Surfaces/M_SilkSatin")));
        V.Garment->SetMaterial(1,Asset<UMaterialInterface>(TEXT("Surfaces/M_SilkVeil")));
        if(!V.Garment->GetMaterial(0) || !V.Garment->GetMaterial(1) ||
           !N.Body->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("OrchidL")) ||
           !N.Body->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("OrchidR")))
            UE_LOG(LogTemp,Error,TEXT("BIAN chamber costume incomplete %s"),*N.Job);
    }
    if(!N.Workshop.IsNone() &&
       (!N.Body->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("OrchidL")) ||
        !N.Body->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("OrchidR"))))
        UE_LOG(LogTemp,Error,TEXT("BIAN missing witness shapes %s"),*N.CueName());
    if(Roll.Object)
    {
        static const TCHAR* Keys[]={TEXT(""),TEXT("SilkEwer"),TEXT("SilkKettle"),TEXT("SilkFan"),TEXT("BowerHarp"),TEXT("SilkFlute"),
            TEXT("HalfScull"),TEXT("ColdShackle"),TEXT("SecretHatch"),
            TEXT("SpringBaton"),TEXT("SpringFolio"),TEXT("SpringTowel")};
        static_assert(UE_ARRAY_COUNT(Keys)==12);
        V.Scale=Roll.Scale;
        if(Roll.Object==4 || (Roll.Object>=6 && Roll.Object<=8))
        {
            if(auto* Mesh=Foundry::CastMesh(Keys[Roll.Object]))
            {
                N.Vessel=Movable<UStaticMeshComponent>(&Hall,N.Body);
                N.Vessel->SetStaticMesh(Mesh);
                const FBox Bounds=Mesh->GetBoundingBox();
                V.Foot=FVector(Bounds.GetCenter().X,Bounds.GetCenter().Y,Bounds.Min.Z);
                V.Scale*=100.f/FMath::Max(.01f,float(Bounds.GetSize().Z));
            }
        }
        else N.Vessel=Item(&Hall,N.Body,Keys[Roll.Object]);
        if(Roll.Object==9)
        {
            V.OtherStick=Item(&Hall,N.Body,Keys[9]);
            if(V.OtherStick)
            {
                V.OtherStick->SetLightingChannels(true,false,true);
                V.OtherStick->SetCastShadow(false);
            }
            else UE_LOG(LogTemp,Error,TEXT("BIAN second stick missing"));
        }
        if(!N.Vessel){UE_LOG(LogTemp,Error,TEXT("BIAN missing held prop %s"),*N.CueName());}
        else
        {
            N.Vessel->SetLightingChannels(true,false,true);
            N.Vessel->SetCastShadow(false);
        }
    }
}
float Phase(FVisitor& N,double Clock,float Dt,bool Focus)
{
    auto& V=*N.Chamber;
    const double Duration=V.Roll->Cues.Num()/60.;
    // An actor who just inhaled doesn't blow a note through her line.
    // The cue and the pipe share the same phase, including the return.
    if(N.Service=="SilkPipe")
    {
        if(Focus)
        {
            const double Now=FMath::Fmod(Clock+V.Wait+Duration,Duration);
            const double D1=FMath::UnwindDegrees((7.356-Now)*360./Duration)*Duration/360.;
            const double D2=FMath::UnwindDegrees((15.08-Now)*360./Duration)*Duration/360.;
            const double Jump=FMath::Abs(D1)<FMath::Abs(D2)?D1:D2;
            V.Wait+=FMath::Clamp(Jump,-3.8*Dt,3.8*Dt);
            V.Wait=FMath::Fmod(V.Wait,Duration);
        }
        else V.Wait=FMath::FInterpConstantTo(V.Wait,0.,double(Dt),.47);
    }
    if(N.Service=="RougePear")
    {
        // Keep a little life in the book fan. During speech stay around the
        // lowered wrist between the three strokes and her next glance.
        if(Focus)
        {
            const double Now=FMath::Fmod(Clock+V.Wait+Duration,Duration);
            const double Lower=.146+.453*FMath::Sin(Clock*1.568);
            const double Ahead=FMath::UnwindDegrees((Lower-Now)*360./Duration)*Duration/360.;
            V.Wait=FMath::Fmod(V.Wait+FMath::Clamp(Ahead,-3.81*Dt,3.81*Dt),Duration);
        }
        else V.Wait=FMath::FInterpConstantTo(V.Wait,0.,double(Dt),.47);
    }
    return float(FMath::Frac((Clock+V.Wait+Duration)/Duration));
}
void Frame(FVisitor& N,double Range,bool Focus)
{
    auto& V=*N.Chamber;
    const auto& Roll=*V.Roll;
    const double Sample=N.Motion->LiveTime*60.;
    const int32 FrameA=FMath::FloorToInt(Sample)%Roll.Cues.Num();
    const auto& A=Roll.Cues[FrameA];
    const auto& B=Roll.Cues[(FrameA+1)%Roll.Cues.Num()];
    const double U=FMath::Frac(Sample);
    if(N.Vessel)
    {
        FQuat Q=FQuat::Slerp(A.Facing,B.Facing,U);
        const FVector X=FMath::Lerp(A.Origin,B.Origin,U)-Q.RotateVector(V.Foot*V.Scale);
        N.Vessel->SetRelativeTransform(FTransform(Q,X,FVector(V.Scale)));
    }
    if(V.OtherStick && Roll.SecondStick.Num())
    {
        const FSign& Left=Roll.SecondStick[FrameA];
        const FSign& Right=Roll.SecondStick[(FrameA+1)%Roll.SecondStick.Num()];
        V.OtherStick->SetRelativeTransform(FTransform(FQuat::Slerp(Left.Facing,Right.Facing,U),
            FMath::Lerp(Left.Origin,Right.Origin,U),FVector(V.Scale)));
    }
    if((V.Garment || N.UpperFloor || !N.Workshop.IsNone()) && (Focus || Range<983.))
    {
        auto Fingers=FMath::Lerp(A.Fingers,B.Fingers,float(U));
        N.Body->SetMorphTarget(TEXT("OrchidL"),Fingers.X,true);
        N.Body->SetMorphTarget(TEXT("OrchidR"),Fingers.Y,true);
    }
    if(!V.Garment)return;
    // Reuse section topology, colour and texcoords. Only positions and
    // normals change. Avoid ticking hidden upper suites from the street.
    if(!Focus && Range>1480. && FMath::Abs(Sample-V.Last)<3.)return;
    if(FMath::Abs(Sample-V.Last)<.001)return;
    V.Last=Sample;
    const double At=Sample/Roll.Step;
    const int32 I=FMath::FloorToInt(At)%Roll.Frames;
    for(int32 K=0;K<Roll.Patterns.Num();++K)
        V.Stage.Set(*V.Garment,K,Roll.Patterns[K],I,(I+1)%Roll.Frames,FMath::Frac(At));
}
}
