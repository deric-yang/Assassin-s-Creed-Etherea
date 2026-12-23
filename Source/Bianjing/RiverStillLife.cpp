#include "RiverJournal.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/PointLightComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ProceduralMeshComponent.h"

void FRiverJournal::Display(ARiverEaves& H)
{
    bDirty=false;
    const auto* A=Selected();
    if(!A || !bMenu || bDiary || GUsingNullRHI)return;
    // The cabinet is isolated both by primitive list and by light channel.
    // It does not need to re-render under a static pointer or a text page.
    const FVector Here(0.,0.,-24621.);
    if(!Lens)
    {
        H.Specimen=NewObject<UTextureRenderTarget2D>(&H);
        H.Specimen->ClearColor=FLinearColor::Black;
        H.Specimen->InitCustomFormat(1024,1024,PF_FloatRGBA,true);
        H.Specimen->UpdateResourceImmediate(true);
        Lens=NewObject<USceneCaptureComponent2D>(&H);
        H.AddInstanceComponent(Lens);
        Lens->SetupAttachment(H.GetRootComponent());
        Lens->SetMobility(EComponentMobility::Movable);
        Lens->bCaptureEveryFrame=false;
        Lens->bCaptureOnMovement=false;
        Lens->PrimitiveRenderMode=ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
        Lens->CaptureSource=SCS_SceneColorHDRNoAlpha;
        Lens->TextureTarget=H.Specimen;
        Lens->RegisterComponent();
        // OnRegister copies the archetype's show flags back to the lens.
        // Suppress the city's atmosphere only after this copy.
        Lens->ShowFlags.SetMotionBlur(false);
        Lens->ShowFlags.SetAtmosphere(false);
        Lens->ShowFlags.SetFog(false);
        Lens->ShowFlags.SetVolumetricFog(false);
        Lens->ShowFlags.SetBloom(false);
        Lens->ShowFlags.SetReflectionEnvironment(false);
        Lens->ShowFlags.SetScreenSpaceReflections(false);
        Lens->ShowFlags.SetDynamicShadows(false);
        Lens->ShowFlags.SetSkyLighting(false);
        Lens->ShowFlags.SetDepthOfField(false);
        Lens->ShowFlags.SetLensFlares(false);
        Lens->ShowFlags.SetEyeAdaptation(false);
        Lens->ShowFlags.SetTemporalAA(false);
        Lens->ShowFlags.SetPostProcessing(false);
        Lens->SetWorldLocationAndRotation(Here+FVector(0.,184.,0.),FRotator(0.,-90.,0.));
        auto Light=[&](FVector Offset,float Intensity,FLinearColor Colour)
        {
            auto* Fill=NewObject<UPointLightComponent>(&H);
            H.AddInstanceComponent(Fill);
            Fill->SetupAttachment(H.GetRootComponent());
            Fill->SetMobility(EComponentMobility::Movable);
            Fill->SetLightingChannels(false,false,true);
            Fill->SetCastShadows(false);
            Fill->SetAttenuationRadius(364.f);
            Fill->SetIntensity(Intensity*9.54f);
            Fill->SetSourceRadius(31.f);
            Fill->SetLightColor(Colour);
            Fill->RegisterComponent();
            Fill->SetWorldLocation(Here+Offset);
        };
        Light({-68.,82.,91.},78.f,{1.f,.852f,.681f});
        Light({82.,62.,-17.},48.f,{.687f,.822f,1.f});
        Light({84.,-91.,63.},177.f,{1.f,.662f,.35f});
        Light({-69.,-31.,-83.},21.f,{.617f,.814f,1.f});
    }
    if(Profile!=A->Key || !Mannequin)
    {
        River::FHandwork Model;
        River::Effigy(*A,Model);
        if(Model.P.IsEmpty())return;
        const FBox Bounds(Model.P);
        // Keep the full diagonal inside the turntable as a bulky piece
        // turns across its corners. Use actual vertices for long, thin items.
        double Radius=1.e-6;
        for(const auto& Point:Model.P)Radius=FMath::Max(Radius,FVector::DistSquared(Point,Bounds.GetCenter()));
        StageSize=FMath::Sqrt(Radius);
        const double Scale=46.9/StageSize;
        const FQuat Angle(FVector::YAxisVector,A->Kind==1?.396:0.);
        for(int I=0;I<Model.P.Num();++I)
        {
            Model.P[I]=Angle.RotateVector((Model.P[I]-Bounds.GetCenter())*Scale);
            Model.N[I]=Angle.RotateVector(Model.N[I]);
        }
        if(!Mannequin)
        {
            Mannequin=Model.Make(&H,H.GetRootComponent());
            Mannequin->SetCastShadow(false);
            Mannequin->SetLightingChannels(false,false,true);
            Mannequin->SetVisibleInSceneCaptureOnly(true);
            Lens->ShowOnlyComponent(Mannequin);
        }
        else Model.Apply(Mannequin);
        Profile=A->Key;
    }
    Mannequin->SetVisibility(true);
    const FQuat Q=FQuat(FVector::XAxisVector,FMath::DegreesToRadians(Tilt))*
        FQuat(FVector::ZAxisVector,FMath::DegreesToRadians(Yaw));
    Mannequin->SetWorldLocationAndRotation(Here,Q);
    Lens->FOVAngle=float(FMath::RadiansToDegrees(2.*FMath::Atan(.31/Zoom)));
    Lens->CaptureScene();
    ++Captures;
}
