#include "RiverJournal.h"
#include "RiverFoundry.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverCurios.h"
#include "RiverMode.h"
#include "RiverSteel.h"
#include "Materials/MaterialInterface.h"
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
            return Fill;
        };
        Light({-68.,82.,91.},78.f,{1.f,.852f,.681f});
        Light({82.,62.,-17.},48.f,{.687f,.822f,1.f});
        Light({84.,-91.,63.},177.f,{1.f,.662f,.35f});
        Light({-69.,-31.,-83.},21.f,{.617f,.814f,1.f});
        ReadLamp=Light({4.,66.,12.},0.f,{1.f,.586f,.233f});
    }
    if(ReadLamp)
    {
        const float Warm=A->Key==TEXT("TwoInks")?float(FMath::SmoothStep(.0,1.,Fold)):0.f;
        ReadLamp->SetIntensity(283.f*Warm);
    }
    if(bFitting)
    {
        if(A->Kind<2 && H.Player && H.Player->Robe && H.Player->Steel.IsValid() && H.Player->Steel->Sword)
        {
            InMirror(H,*A);return;
        }
        FoldMirror();
    }
    const bool Morph=!A->Crossing() && Riddle() && A->Key!=TEXT("GourdCap") && A->Key!=TEXT("ClayPrint");
    const bool Lines=A->Key==TEXT("WellSeal") && Glean.Count(*this)==Glean.Leaves;
    if(Profile!=A->Key || !Mannequin || (Morph && Fold!=Drawn) || StagedAir!=Air || Lines!=bPalmLines)
    {
        River::FHandwork Model;
        if(Morph && Fold>0.)
        {
            const double U=FMath::SmoothStep(0.,1.,Fold);
            if(A->Form==TEXT("Knot"))BianCase::Game(Model,*A,U);
            else BianCase::Paper(Model,*A,U);
        }
        else if(A->Form==TEXT("MoonWheel"))FRiverListening::Carve(Model,1,true,Air);
        else River::Effigy(*A,Model);
        if(Model.P.IsEmpty())return;
        bPalmLines=Lines;
        if(Lines)
        {
            // Raised cinnabar, clear of the two brass letters and their border.
            const River::FFinish Vermilion(0xEA6734,.133f,.37f);
            Model.Wire({{-4.34,3.01,-.361},{-3.1,2.744,-.361},{-.58,2.893,-.361},{.729,3.265,-.361},
                        {2.041,3.867,-.361},{3.916,4.141,-.361}},.109,Vermilion);
            Model.Wire({{-4.192,-3.775,-.361},{-3.159,-3.353,-.361},{-2.42,-3.233,-.361},
                        {-.56,-3.116,-.361},{1.714,-2.81,-.361},{3.88,-2.17,-.361}},.109,Vermilion);
            Model.Wire({{.547,-3.931,-.361},{1.5,-2.841,-.361},{2.864,-2.589,-.361},
                        {4.099,-2.942,-.361}},.078,Vermilion);
        }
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
        if(A->Form==TEXT("Robe") && H.WovenSample)
            Mannequin->SetMaterial(0,H.WovenSample);
        // Keep the same Tripo casting and glaze as on the counter. The
        // hand-shaped silhouette is also the fallback on a missing casting.
        auto* Casting=Mannequin->GetNumChildrenComponents()>0?
            Cast<UStaticMeshComponent>(Mannequin->GetChildComponent(0)):nullptr;
        const bool bMerchant=A->Key==TEXT("InkFlask") || A->Key==TEXT("BrokenOath") || A->Key==TEXT("CenserBird");
        UStaticMesh* Mesh=bMerchant?River::Foundry::CastMesh(A->Key):nullptr;
        if(Mesh)
        {
            if(!Casting)
            {
                Casting=River::Movable<UStaticMeshComponent>(&H,Mannequin);
                Casting->SetCastShadow(false);
                Casting->SetLightingChannels(false,false,true);
                Casting->SetVisibleInSceneCaptureOnly(true);
                Lens->ShowOnlyComponent(Casting);
            }
            Casting->SetStaticMesh(Mesh);
            const FBox Bound=Mesh->GetBoundingBox();
            StageSize=FMath::Max(Bound.GetExtent().Size(),.01);
            const FQuat Spin(FVector::ZAxisVector,UE_DOUBLE_PI*.545);
            const FVector Size(50.2/StageSize);
            Casting->SetRelativeTransform(FTransform(Spin,Spin.RotateVector(-Size*Bound.GetCenter()),Size));
            Casting->SetVisibility(true);
            Mannequin->ClearAllMeshSections();
        }
        else if(Casting)
        {
            Casting->SetVisibility(false);
            Casting->SetStaticMesh(nullptr);
        }
        Profile=A->Key;Drawn=Fold;StagedAir=Air;
    }
    Mannequin->SetVisibility(true);
    const FQuat Q=FQuat(FVector::XAxisVector,FMath::DegreesToRadians(Tilt))*
        FQuat(FVector::ZAxisVector,FMath::DegreesToRadians(Yaw));
    const auto Axis=(About==ETurn::End || About==ETurn::Stamp)?FVector::XAxisVector:
                    About==ETurn::Role?FVector::YAxisVector:FVector::ZAxisVector;
    const double Arc=About==ETurn::Stamp?FMath::DegreesToRadians(115.):UE_DOUBLE_PI;
    const FQuat HalfTurn(Axis,Arc*FMath::SmoothStep(.0,1.,Turned));
    Mannequin->SetWorldLocationAndRotation(Here,HalfTurn*Q);
    Lens->FOVAngle=float(FMath::RadiansToDegrees(2.*FMath::Atan(.31/Zoom)));
    Lens->CaptureScene();
    ++Captures;
}
