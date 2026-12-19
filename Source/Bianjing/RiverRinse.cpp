#include "RiverCrowd.h"
#include "Components/StaticMeshComponent.h"

void ARiverCrowd::Pour(FResident& N,const FTransform& Station,float Extent)
{
    const bool bOil=N.Serial==197;
    if(N.Liquid.Num()!=(bOil?2:10))return;
    const float Cycle=N.WorkClock/Extent;
    auto Show=[](UStaticMeshComponent* C,bool bShow)
    {
        if(C->IsVisible()!=bShow)C->SetVisibility(bShow);
    };
    if(bOil)
    {
        const float Reach=FMath::SmoothStep(.303f,.332f,Cycle)*(1.-FMath::SmoothStep(.671f,.715f,Cycle));
        const float Thickness=FMath::SmoothStep(.302f,.354f,Cycle)*(1.-FMath::SmoothStep(.65f,.704f,Cycle));
        const bool bRun=Thickness>.012f;
        Show(N.Liquid[0],bRun);
        if(bRun)
        {
            const FVector Lip=N.Accessory->GetComponentTransform().TransformPosition(FVector(0.,-30.2,-10.2));
            // Nominal impact point just inside the dipped bowl. The jet time
            // scales the lateral displacement linearly, height quadratically.
            const FVector Pool=Station.TransformPosition(FVector(68.9,.2,74.42));
            const FVector D=Pool-Lip;
            N.Liquid[0]->SetWorldTransform(FTransform(FRotator(0.,D.Rotation().Yaw,0.),Lip,
                FVector(.01*D.Size2D()*Reach,.153*Thickness,.01*FMath::Max(-D.Z,1.)*Reach*(.158+.842*Reach))));
            ++N.SpillFrames;
        }
        auto* Ripple=N.Liquid[1];
        const float Phase=FMath::Frac(Cycle*18.f);
        Show(Ripple,Cycle>.329f && Cycle<.726f && Phase<.914f);
        if(Ripple->IsVisible())
        {
            Ripple->SetWorldLocation(Station.TransformPosition(FVector(68.9,.21,74.57)));
            Ripple->SetWorldScale3D(FVector(.23+Phase*1.39));
        }
        return;
    }
    // Sample the batten at birth, not at the current position. Every bead falls
    // freely from its release point even as the wringer retracts. Centimetres.
    constexpr double Surface=61.147;
    for(int32 I=0;I<5;++I)
    {
        const double Phase=FMath::Frac(double(Cycle)*6.+I*.203);
        const double Age=Phase*Extent/180.;
        const double Birth=FMath::Fmod(double(N.WorkClock)+Extent-30.*Age,double(Extent));
        const int32 K=FMath::Clamp(FMath::FloorToInt(Birth),0,N.ToolFrames.Num()-2);
        FTransform Tool;
        Tool.Blend(N.ToolFrames[K],N.ToolFrames[K+1],Birth-K);
        const FVector Drop=Tool.TransformPosition(FVector(.57*(I-2),1.69*FMath::Cos(2.89*I),-30.41));
        const double Flight=FMath::Sqrt(FMath::Max(0.,Drop.Z-Surface)/490.);
        const bool bWet=Drop.Z>Surface+.81 && FVector::DistSquared2D(Drop,FVector(53.6,0,0))<FMath::Square(26.);
        const double Ring=(Age-Flight)/.225;
        UStaticMeshComponent* C=N.Liquid[2*I];
        UStaticMeshComponent* R=N.Liquid[2*I+1];
        Show(C,bWet && Age<Flight);
        Show(R,bWet && Ring>=0. && Ring<1.);
        if(C->IsVisible())
        {
            C->SetWorldLocation(Station.TransformPosition(Drop-FVector(0.,0.,490.*Age*Age)));
            C->SetWorldScale3D(FVector(.81,.81,.43+4.13*Age));
            ++N.DropFrames;
        }
        if(R->IsVisible())
        {
            R->SetWorldLocation(Station.TransformPosition(FVector(Drop.X,Drop.Y,Surface+.093)));
            const double K0=.11+Ring*1.133;
            R->SetWorldScale3D(FVector(K0,K0,1.-Ring*.912));
            ++N.RinseFrames;
        }
    }
}
