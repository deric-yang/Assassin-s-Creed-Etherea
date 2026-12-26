#include "RiverJournal.h"
#include "RiverAssets.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverMode.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverVeil.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "ProceduralMeshComponent.h"

// The trial view is a second camera, not a temporary change to campaign
// equipment. Only it sees the borrowed coat or blade. Keep the veil, hair,
// idle pose, wetness and the light around the player in the current district.
void FRiverJournal::FoldMirror()
{
    if(!bFitting)return;
    bFitting=false;
    TrialItem.Reset();
    if(DressForm)DressForm->SetVisibility(false);
    if(TrialCoat)
    {
        TrialCoat->SetComponentTickEnabled(false);
        TrialCoat->SetVisibility(false);
        if(TrialCoat->LeftShoulder)TrialCoat->LeftShoulder->SetVisibility(false);
        if(TrialCoat->RightShoulder)TrialCoat->RightShoulder->SetVisibility(false);
    }
    if(TrialBlade)TrialBlade->SetVisibility(false);
    if(Lens)
    {
        Lens->ClearShowOnlyComponents();
        if(Mannequin)
        {
            Lens->ShowOnlyComponent(Mannequin);
            for(USceneComponent* Child:Mannequin->GetAttachChildren())
                if(auto* Piece=Cast<UPrimitiveComponent>(Child))Lens->ShowOnlyComponent(Piece);
        }
        Lens->SetWorldLocationAndRotation(FVector(0.,184.,-24621.),FRotator(0.,-90.,0.));
    }
    Profile.Reset();
    bDirty=true;
}
void FRiverJournal::InMirror(ARiverEaves& H,const FBianArticle& Article)
{
    auto& P=*H.Player;
    auto* Live=P.GetMesh();
    auto& Steel=*P.Steel.Get();
    const bool IsRobe=Article.Kind==0;
    if(TrialItem!=Article.Key)
    {
        if(Mannequin)Mannequin->SetVisibility(false);
        auto OnlyHere=[](UPrimitiveComponent* Part)
        {
            Part->SetCastShadow(false);
            Part->SetVisibleInSceneCaptureOnly(true);
            Part->SetLightingChannels(true,true,false);
            Part->SetCanEverAffectNavigation(false);
        };
        if(IsRobe && !DressForm)
        {
            DressForm=River::Movable<USkeletalMeshComponent>(&P,Live);
            OnlyHere(DressForm);
            DressForm->SetSkeletalMeshAsset(Live->GetSkeletalMeshAsset());
            DressForm->SetLeaderPoseComponent(Live);
            DressForm->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            TrialCoat=River::Movable<URiverRobe>(&P,DressForm);
            OnlyHere(TrialCoat);
            TrialCoat->DressForm=DressForm;
            TrialCoat->Fit();
        }
        if(DressForm)
        {
            DressForm->SetVisibility(IsRobe);
            TrialCoat->bDisplayTrain=IsRobe && Article.Key!=TEXT("Reed");
            TrialCoat->SetComponentTickEnabled(IsRobe);
            TrialCoat->SetVisibility(TrialCoat->bDisplayTrain);
            if(IsRobe)
            {
                TrialCoat->Tailor(Article.Key);
                if(P.Veil)DressForm->SetCustomPrimitiveDataFloat(9,float(P.Veil->StyleId));
            }
            const bool Trims=IsRobe && TrialCoat->Swatch!=0;
            if(TrialCoat->LeftShoulder)TrialCoat->LeftShoulder->SetVisibility(Trims);
            if(TrialCoat->RightShoulder)TrialCoat->RightShoulder->SetVisibility(Trims);
        }
        if(!IsRobe)
        {
            River::FHandwork Edge;
            River::Temper(Edge,Article.Key);
            if(!TrialBlade)
            {
                TrialBlade=Edge.Make(&P,Steel.Sword);
                OnlyHere(TrialBlade);
            }
            else Edge.Apply(TrialBlade);
        }
        if(TrialBlade)TrialBlade->SetVisibility(!IsRobe);
        Lens->ClearShowOnlyComponents();
        auto ShowPart=[&](UPrimitiveComponent* Part){if(Part)Lens->ShowOnlyComponent(Part);};
        ShowPart(IsRobe?DressForm:Live);
        auto* Train=IsRobe?TrialCoat:P.Robe.Get();
        if(Train)
        {
            ShowPart(Train);
            ShowPart(Train->LeftShoulder);
            ShowPart(Train->RightShoulder);
        }
        if(P.Veil)
        {
            ShowPart(P.Veil);ShowPart(P.Veil->Bracer());ShowPart(P.Veil->Fleck());
        }
        ShowPart(Steel.Sling());
        ShowPart(IsRobe?Steel.Sword.Get():TrialBlade);
        TrialItem=Article.Key;
    }
    // With a full-length view the vertical drag changes elevation. As the
    // view tightens, the same drag pans along the body, including the hem.
    const double Flip=FMath::SmoothStep(.0,1.,Turned);
    const double Detail=FMath::SmoothStep(1.,2.35,Zoom);
    const double Move=FMath::Clamp(-Tilt/53.,-1.,1.);
    const FVector Centre=P.GetActorLocation()+FVector(0.,0.,.7+65.8*Move*Detail);
    const double Spin=P.GetActorRotation().Yaw-Yaw+180.*Flip;
    const FVector Watch=FRotator((8.1*Move+3.4)*(1.-Detail*.63),Spin,0.).Vector();
    Lens->SetWorldLocationAndRotation(Centre+Watch*364.,(-Watch).Rotation());
    Lens->FOVAngle=float(FMath::RadiansToDegrees(2.*FMath::Atan(.314/Zoom)));
    Lens->CaptureScene();
    Profile=Article.Key;
    NextMirror=Time+.032f;
    ++Captures;
}
