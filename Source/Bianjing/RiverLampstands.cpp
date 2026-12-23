#include "RiverKeepsakes.h"
#include "RiverAssets.h"
#include "RiverJoinery.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

namespace RiverFind
{
    void ReadingLight(AActor* H,USceneComponent* Parent,const FString& Key)
    {
        const bool Troupe=Key==TEXT("ReverseScript"),Goose=Key==TEXT("MarshBlade");
        const bool Tea=Key==TEXT("SleeveNote"),Scholars=Tea || Key==TEXT("TwoInks");
        if(!Troupe && !Goose && !Scholars)return;
        // At the desks the stand is clamped to the back edge. Let the
        // broad feet of both floor lanterns occupy real space in the lane.
        const FVector Root=Scholars?(Tea?FVector(13.5,-8.87,30.162):FVector(13.615,28.291,30.162)):
            (Troupe?FVector(-1.6,56.68,.0):FVector(-6.46,99.118,.0));
        const double Hinge=Scholars?28.419:65.4;
        const double Bulb=Scholars?6.21:12.47;
        const double Radius=Scholars?3.227:11.815;
        const FVector Z=FVector::ZAxisVector;
        River::FHandwork Frame,Glass;
        const River::FFinish Bronze(0xB6873C,.46f,.347f),Dark(0x301E1A),Bark(0x793219),Paper(0xF6DCA1);
        const River::FFinish Tassel(Tea?0x668E72:0xA52E17);
        Frame.Turn(Root,{{.0,.0,.084},{Radius,Radius,.084},{Radius,Radius,Radius*.192},
            {Radius*.611,Radius*.611,Radius*.416},{Radius*.451,Radius*.451,Radius*.74},
            {Radius*.247,Radius*.247,Radius*.82},{.0,.0,Radius*.82}},Dark,8);
        Frame.Hoop(Root+Z*(Radius*.176),Radius*.944,Radius*.074,Bronze,12);
        Frame.Rod(Root+Z*(Radius*.612),Root+Z*Hinge,.233*Radius,.18*Radius,Bark,9);
        for(double Fraction:{.213,.51,.895})
            Frame.Oval(Root+Z*Hinge*Fraction,FVector(.31*Radius,.31*Radius,.246*Radius),Bronze,10);
        const FVector Hub=Root+Z*(Hinge+1.365*Bulb);
        Glass.Rod(Hub-Z*Bulb*1.34,Hub+Z*Bulb*1.34,.983*Bulb,.983*Bulb,Paper,8);
        for(double S:{-1.,1.})
        {
            Frame.Hoop(Hub+S*Z*Bulb*.95,.975*Bulb,Bulb*.043,Dark,8);
            Frame.Rod(Hub+S*Z*Bulb*1.293,Hub+S*Z*Bulb*1.47,Bulb*1.076,Bulb*1.071,Dark,8);
            Frame.Hoop(Hub+S*Z*Bulb*1.495,1.02*Bulb,Bulb*.039,Bronze,8);
        }
        for(int I=0;I<8;++I)
        {
            const double A=I*UE_DOUBLE_PI*.25;
            const FVector Out(FMath::Cos(A),FMath::Sin(A),.0);
            const FVector Side(-Out.Y,Out.X,0.);
            const FVector At=Hub+Out*Bulb*.972;
            Frame.Rod(At-Z*Bulb*1.39,At+Z*Bulb*1.39,.053*Bulb,.049*Bulb,Bark,6);
            Frame.Wire({At+Z*Bulb*.49,At+Z*Bulb*.09+Side*Bulb*.316-Out*Bulb*.108,
                At-Z*Bulb*.391,At+Z*Bulb*.09-Side*Bulb*.316-Out*Bulb*.108,At+Z*Bulb*.49},.031*Bulb,Dark,6);
            if(I%2==1 || Scholars)continue;
            const FVector Bell=At-Z*Bulb*1.977;
            Frame.Rod(At-Z*Bulb*1.367,Bell,Bulb*.019,Bulb*.021,Bronze,5);
            Frame.Oval(Bell,FVector(Bulb*.112),Bronze);
            Frame.Rod(Bell-Z*Bulb*.066,Bell-Z*Bulb*.787,Bulb*.046,Bulb*.161,Tassel,9);
        }
        Frame.Oval(Hub+Z*Bulb*1.605,FVector(Bulb*.213),Bronze);
        Frame.Hoop(Hub+Z*Bulb*1.996,.313*Bulb,.058*Bulb,Bronze,13,FQuat(FVector::XAxisVector,UE_DOUBLE_HALF_PI));
        Frame.Make(H,Parent);
        auto* Shade=Glass.Make(H,Parent);
        Shade->SetMaterial(0,River::Asset<UMaterialInterface>(Scholars?TEXT("Surfaces/M_HempPaper"):TEXT("Surfaces/M_HoneySilk")));
        Shade->SetCastShadow(false);
        if(!Scholars)
        {
            auto* Body=River::Movable<UBoxComponent>(H,Parent);
            Body->SetBoxExtent(FVector(Radius*.834,Radius*.834,Hub.Z*.59));
            Body->SetRelativeLocation(Root+Z*Hub.Z*.59);
            Body->SetCollisionObjectType(ECC_WorldDynamic);
            Body->SetCollisionResponseToAllChannels(ECR_Ignore);
            Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
            Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        }
        auto* Light=NewObject<UPointLightComponent>(H);
        H->AddInstanceComponent(Light);
        Light->SetupAttachment(Parent);
        Light->SetRelativeLocation(Hub+FVector(Scholars?-6.33:-14.23,.0,.0));
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetCastShadows(false);
        Light->SetLightColor(FLinearColor(1.f,Scholars?.746f:.573f,Scholars?.414f:.293f));
        Light->SetSourceRadius(Scholars?12.f:23.f);
        Light->SetAttenuationRadius(Scholars?142.f:226.f);
        Light->SetIntensity(Scholars?.731f:Goose?4.7f:3.6f);
        Light->SetVolumetricScatteringIntensity(.0f);
        Light->SetIndirectLightingIntensity(.0f);
        Light->RegisterComponent();
    }
}
