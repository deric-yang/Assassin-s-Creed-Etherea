#include "RiverMien.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/Parse.h"

namespace
{
    struct FFacePoints
    {
        const TCHAR* Kind;
        FVector Pupil,Lip,Open;
    };
    const FFacePoints Features[]={
#include "RiverFeatures.inl"
    };

    FVector FacePoint(const FResident& N,const FVector& Anchor)
    {
        const FTransform T=N.Body->GetSocketTransform(TEXT("Head"),RTS_Component);
        const FVector Local=T.TransformPosition(N.Expression.HeadBasis.UnrotateVector(Anchor));
        return N.Body->GetComponentTransform().TransformPosition(Local);
    }

    constexpr int32 VoicesPerSecond=60;
    const FName IdentityShapes[]={TEXT("Mandible"),TEXT("Malar"),TEXT("Bridge"),TEXT("Forehead")};
    constexpr int32 Jaw=0, Eyes=4;
    const FName KeyNames[]={TEXT("Part"),TEXT("Round"),TEXT("Spread"),TEXT("Lift"),TEXT("Blink")};
    int32 U16At(const TArray<uint8>& Buffer,int32 Offset)
    {
        return Buffer[Offset]+(int32(Buffer[Offset+1])<<8);
    }
    float Fraction(int32 Person,int32 Count)
    {
        uint32 Value=uint32(Person)*0x9E3779B1u+uint32(Count)*0x85EBCA6Bu;
        Value=(Value^(Value>>16))*0x7FEB352Du;
        return float((Value^(Value>>15))&65535u)/65535.f;
    }
}
void FRiverMien::Load()
{
    if(FParse::Param(FCommandLine::Get(),TEXT("MuteMien")))return;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("River/Data/Mien.bin"))))return;
    if(Bytes.Num()<10 || FMemory::Memcmp(Bytes.GetData(),"VIS1",4)!=0 || U16At(Bytes,4)!=VoicesPerSecond)return;
    TSet<FString> Cast;
    TMap<FString,int32> LinesByName;
    int32 I=8;
    auto NameAt=[&](FString& Line)
    {
        if(I>=Bytes.Num())return false;
        const int32 Len=Bytes[I++];
        if(Len<1 || Len>63 || I+Len>Bytes.Num())return false;
        for(int32 K=0;K<Len;++K)
        {
            const TCHAR Char=TCHAR(Bytes[I++]);
            if(!FChar::IsAlnum(Char) && Char!=TEXT('_'))return false;
            Line.AppendChar(Char);
        }
        return true;
    };
    const int32 Players=U16At(Bytes,6);
    for(int32 K=0;K<Players;++K)
    {
        FString Key;
        if(!NameAt(Key) || Cast.Contains(Key))return;
        Cast.Add(Key);
    }
    if(I+2>Bytes.Num())return;
    const int32 Count=U16At(Bytes,I);I+=2;
    for(int32 K=0;K<Count;++K)
    {
        FString Key;
        if(!NameAt(Key) || LinesByName.Contains(Key) || I+2>Bytes.Num())return;
        const int32 Frames=U16At(Bytes,I);
        if(Frames<2 || I+2+Frames*4>Bytes.Num())return;
        LinesByName.Add(Key,I);
        I+=2+Frames*4;
    }
    if(I!=Bytes.Num())return;
    for(const FString& Key:Cast)if(!LinesByName.Contains(Key))return;
    Guide=MoveTemp(Cast);
    Cues=MoveTemp(LinesByName);
    Data=MoveTemp(Bytes);
    if(FParse::Param(FCommandLine::Get(),TEXT("CommonFace")))return;
    const auto Study=River::Read(TEXT("Likeness"));
    if(!Study)return;
    const auto& Columns=Study->GetArrayField(TEXT("fields"));
    if(Columns.Num()!=4)return;
    for(int32 K=0;K<4;++K)if(Columns[K]->AsString()!=IdentityShapes[K].ToString())return;
    for(const auto& Entry:Study->GetArrayField(TEXT("actors")))
    {
        auto Row=Entry->AsObject();
        const auto& Values=Row->GetArrayField(TEXT("profile"));
        if(Values.Num()!=4)continue;
        FVector4f Weights(0.f,0.f,0.f,0.f);
        for(int32 K=0;K<4;++K)Weights[K]=FMath::Clamp(float(Values[K]->AsNumber()),-1.f,1.f);
        ProfileWeights.Emplace(Row->GetStringField(TEXT("id")),
            TPair<FString,FVector4f>(Row->GetStringField(TEXT("skin")),Weights));
    }
}
USkeletalMesh* FRiverMien::Dress(FResident& N,bool bRod,bool bHands)
{
    if(!Guide.Contains(N.CastKey))return nullptr;
    const int32 CastIndex=FCString::Atoi(*N.CastKey.Mid(1));
    ++Requested;
    const FString Form=N.bFamily?TEXT("Clasp"):N.bChild?TEXT("Sapling"):bRod?TEXT("MienPaperGrip"):
        N.Serial==141?TEXT("MienDrumGrip"):bHands?TEXT("MienToolGrip"):TEXT("Mien");
    auto* Mesh=River::Asset<USkeletalMesh>(TEXT("People/")+N.Kind+TEXT("/")+Form+TEXT("/SK_")+N.Kind+Form);
    if(!N.Expression.Fit(Mesh,N.Serial))return nullptr;
    if(CastIndex>0 && CastIndex<=UE_ARRAY_COUNT(Features))
    {
        const auto& Feature=Features[CastIndex-1];
        if(N.Kind==Feature.Kind)
        {
            N.Expression.Pupil=Feature.Pupil;
            N.Expression.Lip=Feature.Lip;
            N.Expression.Open=Feature.Open;
            N.Expression.bLandmarks=true;
        }
    }
    ++Fitted;
    if(const auto* Look=ProfileWeights.Find(N.CastKey); Look && Look->Key==N.Kind)
    {
        bool bComplete=true;
        for(const auto& Part:IdentityShapes)bComplete&=Mesh->FindMorphTarget(Part)!=nullptr;
        if(bComplete)
        {
            N.Expression.Profile=Look->Value;
            // The four child charts are shorter. Keep the accents used by
            // mien_marks.py without pulling a child's chin into a point.
            if(N.bChild)for(int32 K=0;K<4;++K)N.Expression.Profile[K]*=.47f;
            N.Expression.bIndividual=true;
            ++Formed;
        }
    }
    return Mesh;
}
FVector FResident::EyesWorld() const
{
    if(Body && Expression.bLandmarks && Body->IsVisible())
        return FacePoint(*this,Expression.Pupil);
    return Ground+FVector(0.,0.,Eyes()+6.);
}

FVector FResident::LipsWorld() const
{
    if(Body && Expression.bLandmarks && Body->IsVisible())
        return FacePoint(*this,Expression.Lip+Expression.Open*Expression.Sent[Jaw]);
    return Ground+FVector(0.,0.,Eyes());
}

void FRiverMien::Start(const FResident& N,const FString& Line,float Now)
{
    Clear();
    if(!N.Expression.bFace)return;
    ++Calls;
    const int32* Found=Cues.Find(Line);
    if(!Found){++Unscored;return;}
    Track=*Found;
    BeganAt=Now;
    ++Lines;
}
void FRiverMien::Advance(TArray<FResident>& People,int32 Current,float Now,const FVector& Eye,const FVector& Courier)
{
    if(!Fitted)return;
    for(int32 I=0;I<People.Num();++I)
    {
        auto& N=People[I];
        auto& Face=N.Expression;
        if(!Face.bFace || !N.Body)continue;
        float Pose[5]={};
        const bool Speaking=I==Current && Track!=INDEX_NONE;
        const bool Near=N.Body->IsVisible() && FVector::DistSquared(Eye,N.Ground)<FMath::Square(1375.);
        if(Face.bIndividual)
        {
            // Return far crowds to a low-cost shared mesh. Only resubmit the
            // static weights on a view change across the distance bands.
            const double Alpha=Speaking?1.:(N.Body->IsVisible()?
                FMath::Clamp((2060.-FVector::Distance(Eye,N.Ground))/607.,0.,1.):0.);
            const int32 Blend=FMath::RoundToInt(Alpha*16.);
            if(Blend!=Face.LastBlend)
            {
                for(int32 K=0;K<4;++K)
                    N.Body->SetMorphTarget(IdentityShapes[K],Face.Profile[K]*float(Blend)/16.f,true);
                Face.LastBlend=Blend;
                ++ProfilesSent;
            }
        }
        if(Near || Speaking)
        {
            if(Speaking)
            {
                const int32 Count=U16At(Data,Track);
                const float Phase=FMath::Max(0.f,Now-BeganAt)*VoicesPerSecond;
                const int32 A=FMath::FloorToInt(Phase);
                if(A>=Count-1)Clear();
                else
                {
                    const int32 K=Track+2+4*A;
                    for(int32 C=0;C<4;++C)
                        Pose[C]=FMath::Lerp(float(Data[K+C]),float(Data[K+C+4]),Phase-A)/255.f;
                    MaxPart=FMath::Max(MaxPart,Pose[Jaw]);
                }
            }
            Pose[Eyes]=Face.Lid(N.Serial,Now);
            if(Pose[Eyes]>.5f && Face.Sent[Eyes]<=.5f)++Blinks;
            if(Near && Now>=Face.NextLook)
            {
                const bool Pair=People.IsValidIndex(N.Pair) && (!N.bWalking || N.bFamily) &&
                    !(N.bFamily && Speaking && FVector::DistSquared2D(N.Ground,People[N.Pair].Ground)>205.*205.);
                const bool Craft=N.WorkSpan>0.f || N.Boat>=0;
                const bool PublicCall=N.Serial==221 || N.Serial==222;
                const bool Visitor=!Craft && !N.bWalking && N.Seat<=0 && !PublicCall &&
                    FVector::DistSquared2D(N.Ground,Courier)<FMath::Square(298.);
                const FVector Target=Pair?People[N.Pair].EyesWorld():
                    (Visitor?Courier:Eye);
                if(Face.Attend(N.Body,N.Serial,Target,Now,Pair || Visitor || (Speaking && PublicCall)))++Glances;
            }
        }
        for(int32 C=0;C<5;++C)
        {
            if(Face.Sent[C]==Pose[C])continue;
            Face.Sent[C]=Pose[C];
            N.Body->SetMorphTarget(KeyNames[C],Pose[C],true);
            ++Updates;
        }
    }
}

bool FExpression::Fit(USkeletalMesh* Mesh,int32 Person)
{
    if(!Mesh)return false;
    for(const FName& Key:KeyNames)if(!Mesh->FindMorphTarget(Key))
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing shape %s %s"),*Mesh->GetName(),*Key.ToString());
        return false;
    }
    const auto& Bones=Mesh->GetRefSkeleton();
    int32 Head=Bones.FindBoneIndex(TEXT("Head"));
    if(Head==INDEX_NONE)return false;
    HeadBasis=FQuat::Identity;
    while(Head!=INDEX_NONE)
    {
        HeadBasis=Bones.GetRefBonePose()[Head].GetRotation()*HeadBasis;
        Head=Bones.GetParentIndex(Head);
    }
    HeadBasis.Normalize();
    bFace=true;
    BlinkAt=.81f+3.32f*Fraction(Person,0);
    return true;
}

double FExpression::Sightline(const USkeletalMesh& Mesh,const FString& Type)
{
    // Visitors share meshes with the street cast. Use that mesh's pupil
    // landmark (in the local head basis), before its idle pose is applied.
    static const FFacePoints Guests[]={
#include "RiverGuestFeatures.inl"
    };
    for(const auto& Points:Guests)if(Type==Points.Kind)
    {
        Pupil=Points.Pupil;
        Lip=Points.Lip;
        Open=Points.Open;
        bLandmarks=true;
        break;
    }
    const auto& Bones=Mesh.GetRefSkeleton();
    FTransform Bind=FTransform::Identity;
    for(int32 Bone=Bones.FindBoneIndex(TEXT("Head"));Bone!=INDEX_NONE;Bone=Bones.GetParentIndex(Bone))
        Bind*=Bones.GetRefBonePose()[Bone];
    const auto Mark=bLandmarks?Pupil:FVector(0.,9.,12.);
    return Bind.TransformPosition(HeadBasis.UnrotateVector(Mark)).Z;
}

float FExpression::Lid(int32 Person,float Now)
{
    const float T=Now-BlinkAt;
    if(T>=.213f)
    {
        ++Cycle;
        const float U=Fraction(Person,Cycle);
        BlinkAt=Now+(U<.059f?.257f:1.997f+3.713f*U);
    }
    if(T<=0.f || T>=.213f)return 0.f;
    return FMath::SmoothStep(0.f,.065f,T)*(1.f-FMath::SmoothStep(.092f,.213f,T));
}

bool FExpression::Attend(USkeletalMeshComponent* Skin,int32 Person,const FVector& Target,float Now,bool bEngaged)
{
    // In the reference skeleton the face looks along +Y and the
    // anatomical left is +X. Evaluate the last pose at eye height to
    // compensate for nods while talking or while tracking the listener.
    const int32 Fix=int32(Now*.9587f+Fraction(Person,9));
    const float U=Fraction(Person,Fix+37),V=Fraction(Person,Fix+19);
    FVector2D Look((U-.5f)*.24f,(V-.41f)*.18f);
    if(bEngaged)
    {
        const FTransform Head=Skin->GetSocketTransform(TEXT("Head"));
        FVector Aim=HeadBasis.RotateVector(Head.InverseTransformVectorNoScale(Target-Head.GetLocation()));
        Aim=(Aim-Pupil).GetSafeNormal();
        if(Aim.Y>.48)
        {
            const double Attention=FMath::SmoothStep(.48,.78,Aim.Y);
            const double Drift=U<.084f?.36:1.;
            Look.X+=FMath::Clamp(Aim.X*2.52,-.78,.78)*Attention*Drift;
            Look.Y-=FMath::Clamp((Aim.Z-.053)*3.16,-.84,.84)*Attention*Drift;
        }
    }
    NextLook=Now+(bEngaged?.043f:.172f);
    // A short saccade. Limit frequent writes as many actors can be visible.
    FVector2D Delta=Look-SentLook;
    const double Distance=Delta.Size();
    if(Distance<.052)return false;
    if(Distance>.466)Delta*=.466/Distance;
    SentLook+=Delta;
    Skin->SetCustomPrimitiveDataFloat(0,float(SentLook.X));
    Skin->SetCustomPrimitiveDataFloat(1,float(SentLook.Y));
    return true;
}

void FExpression::Courier(USkeletalMeshComponent* Skin,float Now,const FVector& Goal,bool bEngaged)
{
    if(!bFace || !Skin)return;
    const float Shut=Lid(241,Now);
    if(Sent[Eyes]!=Shut)
    {
        Sent[Eyes]=Shut;
        Skin->SetMorphTarget(KeyNames[Eyes],Shut,true);
    }
    if(Now>=NextLook)Attend(Skin,241,Goal,Now,bEngaged);
}
