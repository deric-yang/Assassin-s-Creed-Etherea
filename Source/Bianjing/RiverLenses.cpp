#include "RiverLenses.h"
#include "RiverMode.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"

bool FRiverLenses::ReadLenses(const TCHAR* Name,const ANSICHAR* Signature,double Start,double End)
{
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("River/Data")/Name)) ||
        Data.Num()<8 || FMemory::Memcmp(Data.GetData(),Signature,4))return false;
    uint32 Count;
    FMemory::Memcpy(&Count,Data.GetData()+4,4);
    if(!Count || Count>30)return false;
    Plates.Reset(Count);
    int32 At=8;
    double Previous=Start;
    for(uint32 I=0;I<Count;++I)
    {
        if(At+12>Data.Num())return false;
        FEye& Eye=Plates.AddDefaulted_GetRef();
        uint32 N;
        FMemory::Memcpy(&Eye.From,Data.GetData()+At,4);
        FMemory::Memcpy(&Eye.To,Data.GetData()+At+4,4);
        FMemory::Memcpy(&N,Data.GetData()+At+8,4);
        At+=12;
        if(N<2 || N>8192 || At+28*N>uint32(Data.Num()) || !FMath::IsFinite(Eye.To) || !FMath::IsFinite(Eye.From) || Eye.To<=Eye.From || FMath::Abs(Eye.From-Previous)>.001)return false;
        Eye.Track.SetNumUninitialized(7*N);
        FMemory::Memcpy(Eye.Track.GetData(),Data.GetData()+At,28*N);
        for(int32 K=0;K<Eye.Track.Num();++K)
        {
            const float V=Eye.Track[K];
            if(!FMath::IsFinite(V) || (K%7==6 && (V<=1.f || V>=170.f)))return false;
        }
        At+=28*N;
        Previous=Eye.To;
    }
    return FMath::Abs(Previous-End)<.001 && At==Data.Num();
}
void FRiverLenses::Direct(const ARiverRunner& P,double Phase,FMinimalViewInfo& Out) const
{
    int32 J=0;
    while(J+1<Plates.Num() && Phase>=Plates[J].To)++J;
    if(LastLens!=J)
    {
        if(auto* C=Cast<APlayerController>(P.GetController()))
            if(C->PlayerCameraManager)C->PlayerCameraManager->SetGameCameraCutThisFrame();
        LastLens=J;
        Seen|=1u<<J;
    }
    const FEye& Eye=Plates[J];
    const int Last=Eye.Track.Num()/7-1;
    const double S=FMath::Clamp((Phase-Eye.From)/(Eye.To-Eye.From),0.,1.)*Last;
    const int32 K=FMath::Min(FMath::FloorToInt(S),Last-1);
    auto At=[&](int I){return FMath::Lerp(double(Eye.Track[K*7+I]),double(Eye.Track[K*7+7+I]),S-K);};
    Out.Location=FVector(At(0),At(1),At(2));
    Out.Rotation=(FVector(At(3),At(4),At(5))-Out.Location).Rotation();
    Out.FOV=float(At(6));
}
