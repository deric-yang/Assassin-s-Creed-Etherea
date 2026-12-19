#include "RiverLoam.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
    constexpr int LoamSidePixels=2048;
    const TArray<uint8>& RoadDensity()
    {
        static const TArray<uint8> Pixels=[]()
        {
            TArray<uint8> Field;
            FFileHelper::LoadFileToArray(Field,*(FPaths::ProjectContentDir()/TEXT("River/Data/Loam.bin")));
            if(Field.Num()!=LoamSidePixels*LoamSidePixels)
                UE_LOG(LogTemp,Error,TEXT("BIAN towpath cover expected %d bytes, found %d"),LoamSidePixels*LoamSidePixels,Field.Num());
            return Field;
        }();
        return Pixels;
    }
}
bool River::RoadDataReady(){return RoadDensity().Num()==LoamSidePixels*LoamSidePixels;}
float River::Soil(const FVector& World)
{
    if(!RoadDataReady())return 0.f;
    // Exactly the texel centre convention of M_Street's linear sampler.
    const float X=FMath::Clamp(float((World.X/38400.+.5)*LoamSidePixels-.5),.0f,float(LoamSidePixels-1));
    const float Y=FMath::Clamp(float((World.Y/32000.+.5)*LoamSidePixels-.5),.0f,float(LoamSidePixels-1));
    const int I=FMath::Min(int(X),LoamSidePixels-2),J=FMath::Min(int(Y),LoamSidePixels-2);
    const uint8* P=RoadDensity().GetData()+J*LoamSidePixels+I;
    return FMath::BiLerp(float(P[0]),float(P[1]),float(P[LoamSidePixels]),float(P[LoamSidePixels+1]),X-I,Y-J)/255.f;
}
float River::Saturation(const FVector& World)
{
    const double X=FMath::Abs(World.X);
    const double Wet=1.-FMath::SmoothStep(1431.,1632.,X+55.*FMath::Sin(World.Y*.013));
    const double Leat=World.X<-1660. && World.X>-5870.?1.-FMath::SmoothStep(274.,390.,FMath::Abs(World.Y-4100.)):0.;
    return float(FMath::Max(Wet,Leat));
}
