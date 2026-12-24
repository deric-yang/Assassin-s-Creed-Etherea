#include "RiverProbe.h"

#if WITH_EDITOR
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"

// This optional path captures the rendered game viewport only. It is excluded
// from packaged games and has no access to the desktop, system audio or a mic.
// The non-real-time audio mixer and the picture advance in game time together.
namespace
{
    // Only raw video frames belong here. The take index, stereo mix, reports
    // and encoded deliverables stay next to the other project captures.
    FString PictureFolder(const FString& Checks,const FString& Tag)
    {
        if(!FParse::Param(FCommandLine::Get(),TEXT("RiverTempFrames")))return Checks;
        const FString Base=FPlatformMisc::GetEnvironmentVariable(TEXT("TEMP"));
        if(Base.IsEmpty() || FPaths::IsRelative(Base))return {};
        return FPaths::ConvertRelativePathToFull(Base/TEXT("BianjingFrames")/Tag);
    }
}

void ARiverProbe::PrepareTake()
{
    const TCHAR* Cmd=FCommandLine::Get();
    if(!FParse::Param(Cmd,TEXT("RiverTake")))return;
    if(!bOfflineMix || !FParse::Param(Cmd,TEXT("UseFixedTimeStep")) ||
       !FParse::Param(Cmd,TEXT("RenderOffscreen")) || GUsingNullRHI ||
       FPaths::MakeValidFileName(Name)!=Name)
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN takes require a named fixed-step offscreen session and the offline river mix"));
        return;
    }
    FParse::Value(Cmd,TEXT("TakeAt="),TakeStart);
    FParse::Value(Cmd,TEXT("TakeFor="),TakeLength);
    TakeStart=FMath::Clamp(TakeStart,0.,358.);
    TakeLength=FMath::Clamp(TakeLength,.1,359.-TakeStart);
    const FString Folder=PictureFolder(RootFolder,Name);
    if(Folder.IsEmpty() || !IFileManager::Get().MakeDirectory(*Folder,true))return;
    FString Target=Folder/TEXT("Picture.bgra");
    // A unique probe name keeps earlier sessions intact.
    if(IFileManager::Get().FileExists(*Target))
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN picture exists, choose another take name"));
        return;
    }
    TakeFile.Reset(IFileManager::Get().CreateFileWriter(*Target,FILEWRITE_NoReplaceExisting));
    if(!TakeFile)return;
    TakeCall=UGameViewportClient::OnViewportRendered().AddUObject(this,&ARiverProbe::WritePicture);
    PictureIndex=TEXT("frame,clock,world,mark,x,y,z,yaw,pitch,fov\n");
}

void ARiverProbe::WritePicture(FViewport* In)
{
    if(!TakeFile || !In || !GetWorld() || !GetWorld()->GetGameViewport() ||
        In!=GetWorld()->GetGameViewport()->Viewport || !bMixBegan || bStop || bBadFrame)return;
    const double Dt=GetWorld()->GetDeltaSeconds();
    const double At=MixClock-Dt;
    if(At+1.e-5<TakeStart || At+1.e-5>=TakeStart+TakeLength)return;
    if(LastImage==GFrameCounter)return;
    CheckPictureSubject();
    if(!Pictures)
    {
        Dimensions=In->GetSizeXY();
        TakeStep=Dt;
        FirstImage=At;
        if(Dimensions.X<160 || Dimensions.Y<90 || Dimensions.X>4096 || Dimensions.Y>2304)
        {
            bBadFrame=true;
            return;
        }
    }
    else if(Dimensions!=In->GetSizeXY() || FMath::Abs(FirstImage+TakeStep*Pictures-At)>.002)
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN picture lost at %.6f expected %.6f"),At,FirstImage+TakeStep*Pictures);
        bBadFrame=true;
        return;
    }
    LastImage=GFrameCounter;
    if(!In->ReadPixels(FilmFrame) || FilmFrame.Num()!=Dimensions.X*Dimensions.Y)
    {
        bBadFrame=true;
        return;
    }
    const int64 Bytes=FilmFrame.Num()*int64(sizeof(FColor));
    if(Pictures%120==0)
    {
        uint64 Total=0,Free=0;
        if(FPlatformMisc::GetDiskTotalAndFreeSpace(PictureFolder(RootFolder,Name),Total,Free) && Free<uint64(Bytes)*128+uint64(12)*1024*1024*1024)
        {
            UE_LOG(LogTemp,Error,TEXT("BIAN insufficient disk reserve for picture sequence"));
            bBadFrame=true;
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN take frame %d at %.3f"),Pictures,At);
    }
    TakeFile->Serialize(FilmFrame.GetData(),Bytes);
    if(TakeFile->IsError()){bBadFrame=true;return;}
    FVector Eye=FVector::ZeroVector;
    FRotator Face=FRotator::ZeroRotator;
    float Focus=0.f;
    if(auto* PC=GetWorld()->GetFirstPlayerController())
    {
        PC->GetPlayerViewPoint(Eye,Face);
        if(PC->PlayerCameraManager)Focus=PC->PlayerCameraManager->GetFOVAngle();
    }
    PictureIndex+=FString::Printf(TEXT("%d,%.7f,%llu,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n"),
        Pictures,At,GFrameCounter,Index,Eye.X*.01,Eye.Y*.01,Eye.Z*.01,Face.Yaw,Face.Pitch,Focus);
    ++Pictures;
}

bool ARiverProbe::StopTake()
{
    if(TakeCall.IsValid())UGameViewportClient::OnViewportRendered().Remove(TakeCall);
    TakeCall.Reset();
    if(!TakeFile)return false;
    const int64 Need=int64(Dimensions.X)*Dimensions.Y*Pictures*4;
    const bool Ok=TakeFile->Tell()==Need && !TakeFile->IsError();
    const bool Closed=TakeFile->Close();
    TakeFile.Reset();
    const bool Marked=FFileHelper::SaveStringToFile(PictureIndex,*(RootFolder/TEXT("Picture.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    return Ok && Closed && Marked && Pictures>0 && !bBadFrame;
}
#endif
