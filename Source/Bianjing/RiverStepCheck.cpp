#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverFooting.h"
#include "RiverTrain.h"
#include "RiverRobe.h"
#include "RiverPassage.h"
#include "RiverCrowd.h"
#include "RiverSteel.h"
#include "ProceduralMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "Engine/World.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"

namespace
{
    const FName ReportedBones[]={
        "root","pelvis","spine_01","spine_02","spine_03","neck_01","Head",
        "clavicle_l","upperarm_l","lowerarm_l","hand_l","clavicle_r","upperarm_r","lowerarm_r","hand_r",
        "thigh_l","calf_l","foot_l","ball_l","thigh_r","calf_r","foot_r","ball_r"
    };
}

#if !UE_BUILD_SHIPPING
// Local diagnostic only. Preserve the exact state of stowed hat, silk
// ends, pleats and fingers alongside the corresponding final skin pose.
void ARiverProbe::SampleSeams(float Dt)
{
    if(P->Robe)
    {
        const auto* Coat=P->Robe.Get();
        const auto Base=Coat->GetComponentLocation();
        SeamData.Append({float(Frame),Seconds,Dt,float(Coat->IsVisible()),float(Coat->Wetness),float(Coat->Trail),float(Coat->WindMotion)});
        for(const FVector& V:Coat->Surface())
            SeamData.Append({float(V.X+Base.X),float(V.Y+Base.Y),float(V.Z+Base.Z)});
        ++SeamRows;
        return;
    }
    if(!P->Train || P->RainGear.IsEmpty() || !P->RainGear[0])return;
    const auto* Brim=P->RainGear[0].Get();
    const auto Hat=Brim->GetComponentTransform();
    const auto Origin=P->Train->GetComponentLocation();
    auto Write=[&](double Value){SeamData.Add(float(Value));};
    auto Vec=[&](const FVector& V){Write(V.X);Write(V.Y);Write(V.Z);};
    Write(Frame);Write(Seconds);Write(Dt);
    Write(Brim->IsVisible());Write(P->Train->IsVisible());Write(P->bRegisterShown);
    Vec(Hat.GetLocation());
    const auto Q=Hat.GetRotation();
    Write(Q.X);Write(Q.Y);Write(Q.Z);Write(Q.W);
    Vec(Hat.GetScale3D());
    for(const auto* Tag:{TEXT("RelaxL"),TEXT("CloseL"),TEXT("MalletL"),
                         TEXT("RelaxR"),TEXT("CloseR"),TEXT("MalletR"),TEXT("PinchR"),
                         TEXT("BlockR"),TEXT("CornerR"),TEXT("CornerL")})
        Write(P->GetMesh()->GetMorphTarget(Tag));
    for(const FVector& Point:P->Train->RenderedSeams())Vec(Point+Origin);
    ++SeamRows;
}
#endif

// PostUpdateWork records the actual compressed and blended pose, including
// the hand holding the canopy. Rotation is relative to the reference mesh.
// No socket overrides, root extraction or corrections are made by this probe.
void ARiverProbe::SampleBody(USkeletalMeshComponent* Mesh,float Dt,int32 Id)
{
    const auto* M=Mesh ? Cast<URiverMotion>(Mesh->GetAnimInstance()) : nullptr;
    if(!M || !M->Live || !Mesh->GetSkeletalMeshAsset())return;
#if !UE_BUILD_SHIPPING
    if(bSampleSeams && !Id)SampleSeams(Dt);
    // Reconstruct the rendered contact from the skinned shoe and raycast
    // down the loaded scene, independently of the animation's support.
    if(!Id && P->bHeron && (M->State=="Gather" || M->State=="Release"))
    {
        const bool Deep=Mesh->GetSocketLocation("pelvis").Z-Mesh->GetComponentLocation().Z<61.;
        const auto& Ref=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FCollisionQueryParams Filter(SCENE_QUERY_STAT(KneelSole),false,P);
        const bool Debug=FParse::Param(FCommandLine::Get(),TEXT("KneelDebug"));
        const auto Up=FVector::UpVector;
        if(FParse::Param(FCommandLine::Get(),TEXT("KneelStudy")))
        {
            // A probe-only, lock-off lens. The gameplay cameras follow the
            // object, so the near knee and the rear boot can be out of frame.
            const FVector Base=Mesh->GetComponentLocation();
            const FVector F=P->GetActorForwardVector(),R=P->GetActorRightVector();
            const float Time=P->MoveTime;
            const int Phase=Time<1.87f?0:(Time<2.63f?1:(Time<3.39f?2:3));
            const double Side=Phase==1?-1.:1.;
            const bool Dock=P->Mode==ERunnerMove::Offer;
            const double Back=Phase==2?(Dock?72.:-100.):(Phase==3?102.:(Dock?36.:16.));
            const double Rise=Phase==3?80.:(Dock?47.:31.);
            Scope(Base+R*(Side*(Dock?137.:178.))+F*Back+Up*Rise,Base+Up*42.,Dock?73.f:61.f);
            if(Time>.79f)Plate(0,TEXT("SolesA"));
            if(Time>1.29f)Plate(0,TEXT("SolesB"));
            if(Time>1.62f)Plate(0,TEXT("SolesC"));
            if(Time>2.28f)Plate(0,TEXT("SolesD"));
            if(Time>3.01f)Plate(0,TEXT("SolesE"));
            if(Time>3.78f)Plate(0,TEXT("SolesF"));
        }
        for(int I=0;I<2;++I)
        {
            auto Skin=[&](FName Joint)
            {
                return Ref.GetBoneAbsoluteTransform(Mesh->GetBoneIndex(Joint)).Inverse()*Mesh->GetSocketTransform(Joint);
            };
            const auto Leg=Skin(I?"calf_r":"calf_l");
            const auto Foot=Skin(BianFooting::Ankles[I]);
            const auto Toe=Skin(BianFooting::Toes[I]);
            const auto& Shoe=BianFooting::HeronShoes[I];
            int N=0;
            double Low=1.e5,Deck=0.;
            FVector At=FVector::ZeroVector;
            auto Sample=[&](const FVector& Point)
            {
                FHitResult FloorHit;
                const FVector Here(Point.X,Point.Y,Mesh->GetComponentLocation().Z);
                if(!GetWorld()->LineTraceSingleByChannel(FloorHit,Here+38.*Up,Here-80.*Up,ECC_Pawn,Filter))return;
                const double Delta=Point.Z-FloorHit.ImpactPoint.Z;
                if(Delta<Low){Low=Delta;At=Point;Deck=FloorHit.ImpactPoint.Z;}
                ++N;
            };
            for(const auto& V:Shoe.Hull)
            {
                const FVector Bind(V.X,V.Y,V.Z);
                Sample(FMath::Lerp(Foot.TransformPosition(Bind),Toe.TransformPosition(Bind),V.Toe));
            }
            for(const auto& V:Shoe.Shaft)
            {
                const FVector Bind(V.X,V.Y,V.Z);
                const FVector Point=Foot.TransformPosition(Bind)*(1.-V.Shin-V.Toe)+
                    Leg.TransformPosition(Bind)*V.Shin+Toe.TransformPosition(Bind)*V.Toe;
                if(Point.Z-Mesh->GetComponentLocation().Z<Low+5.)Sample(Point);
            }
            if(Debug)UE_LOG(LogTemp,Display,TEXT("BIAN kneel %.4f %s %.4f %d step=%d height=%.3f depth=%.3f low=%.3f pos=%s"),
                Seconds,*M->State.ToString(),M->LiveTime,I,int(Deep),Mesh->GetComponentLocation().Z,Deck,Low,*At.ToCompactString());
            if(!Deep)continue;
            if(N<16){Trait(TEXT("kneel_missing"),1);continue;}
            Trait(TEXT("kneel_pairs"),.5);
            Trait(TEXT("kneel_tests"),N);
            Peak(TEXT("kneel_plane_cm"),Deck-Mesh->GetComponentLocation().Z);
            Peak(I?TEXT("trailing_gap_cm"):TEXT("leading_gap_cm"),Low);
            Peak(TEXT("kneel_depth_cm"),-Low);
            if(Low<-.55 || Low>1.35)Trait(TEXT("kneel_slips"),1.);
        }
    }
    else if(!Id && Inspection && FParse::Param(FCommandLine::Get(),TEXT("KneelStudy")))
    {
        auto* Controller=CastChecked<APlayerController>(P->GetController());
        Controller->SetViewTarget(P);
        Controller->bAutoManageActiveCameraTarget=true;
        Inspection->Destroy();
        Inspection=nullptr;
    }
#endif
    const bool bStreet=P->bHeron || FParse::Param(FCommandLine::Get(),TEXT("StreetBones"));
    const bool bKite=Name.StartsWith(TEXT("paperKite"));
    const bool bBarge=P->Passage && P->Passage->bReady && Name.StartsWith(TEXT("ferry"));
    if(BodyCSV.IsEmpty())
    {
        BodyCSV.Reserve(4*1024*1024);
        BodyCSV=TEXT("frame,time,dt,id,mode,flow,keys,clip,age,blend,weight,step,contact,x,y,z,yaw,speed,vz,floor,grounded,rise,trot");
        for(const auto& B:ReportedBones)
            for(const auto* Col:{TEXT("x"),TEXT("y"),TEXT("z"),TEXT("i"),TEXT("j"),TEXT("k"),TEXT("w")})
                BodyCSV+=TEXT(",")+B.ToString()+TEXT(".")+Col;
        if(bStreet)BodyCSV+=TEXT(",outfit,lane,baseX,baseY,baseZ,angle,width,stature,slopeX,slopeY");
        if(bKite)BodyCSV+=TEXT(",wing.x,wing.y,wing.z,wing.i,wing.j,wing.k,wing.w,jian.x,jian.y,jian.z,jian.i,jian.j,jian.k,jian.w,RelaxL,CloseL,RelaxR,CloseR");
        if(bBarge)BodyCSV+=TEXT(",tide,phase,dock,hx,hy,hz,hyaw,hpitch,hroll,px,py,pz,pyaw,ppitch,proll,span");
        BodyCSV+=TEXT("\n");
    }
    const auto& Comp=Mesh->GetComponentSpaceTransforms();
    auto& Bases=BodyBases.FindOrAdd(Id);
    auto& Ids=BodyIds.FindOrAdd(Id);
    if(Bases.IsEmpty())
    {
        const auto& Ref=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
        for(const FName& Bone:ReportedBones)
        {
            int32 J=Mesh->GetBoneIndex(Bone);
            Ids.Add(J);
            FTransform V=FTransform::Identity;
            while(J!=INDEX_NONE)
            {
                V*=Ref.GetRefBonePose()[J]; J=Ref.GetParentIndex(J);
            }
            Bases.Add(V.GetRotation().Inverse());
        }
    }
    const auto* Walk=P->GetCharacterMovement();
    const FVector At=P->GetActorLocation();
    const auto& G=Walk->CurrentFloor;
    BodyCSV+=FString::Printf(TEXT("%d,%.6f,%.6f,%d,%d,%d,%d,%s,%.6f,%.5f,%.5f,%.6f,%d,%.4f,%.4f,%.4f,%.4f,%.3f,%.3f,%.4f,%d"),
        Frame,Seconds,Dt,Id,int32(P->Mode),int32(M->bFlow),M->Live->GetNumberOfSampledKeys(),*M->State.ToString(),
        M->LiveTime,M->Blend,M->CycleMix,M->NormalizedStep,int32(M->bStrideContact),
        At.X,At.Y,At.Z,P->GetActorRotation().Yaw,P->GetVelocity().Size2D(),P->GetVelocity().Z,
        G.IsWalkableFloor()?G.HitResult.ImpactPoint.Z:-9999.,int32(Walk->IsMovingOnGround()));
    BodyCSV+=FString::Printf(TEXT(",%.6f,%.6f"),M->Rise*M->Stones,M->Trot);
    for(int32 J=0;J<Ids.Num();++J)
    {
        if(!Comp.IsValidIndex(Ids[J])){BodyCSV+=TEXT(",nan,nan,nan,nan,nan,nan,nan");continue;}
        const FTransform B=Comp[Ids[J]]*Mesh->GetComponentTransform();
        const FVector X=B.GetLocation();
        const FQuat Q=(B.GetRotation()*Bases[J]).GetNormalized();
        BodyCSV+=FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.7f,%.7f,%.7f,%.7f"),X.X,X.Y,X.Z,Q.X,Q.Y,Q.Z,Q.W);
    }
    if(bStreet)
    {
        const auto& Basis=Mesh->GetComponentTransform();
        const auto O=Basis.GetLocation(),S=Basis.GetScale3D();
        BodyCSV+=FString::Printf(TEXT(",%s,%d,%.5f,%.5f,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f"),
            *Mesh->GetSkeletalMeshAsset()->GetName(),int32(M->bLane),O.X,O.Y,O.Z,Basis.Rotator().Yaw,
            S.X,S.Z,M->WalkPlane.X,M->WalkPlane.Y);
    }
    if(bKite)
    {
        // Record both props in world space after the final attachment update.
        // Authored animation time alone misses the carry and handoff frames.
        auto Prop=[&](const USceneComponent* Item)
        {
            if(!Item){BodyCSV+=TEXT(",nan,nan,nan,nan,nan,nan,nan");return;}
            const auto L=Item->GetComponentLocation();
            const auto Q=Item->GetComponentQuat();
            BodyCSV+=FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.8f,%.8f,%.8f,%.8f"),L.X,L.Y,L.Z,Q.X,Q.Y,Q.Z,Q.W);
        };
        Prop(P->Kite.Get());
        Prop(P->Steel.IsValid()?P->Steel->Sword.Get():nullptr);
        for(auto Tag:{TEXT("RelaxL"),TEXT("CloseL"),TEXT("RelaxR"),TEXT("CloseR")})
            BodyCSV+=FString::Printf(TEXT(",%.6f"),Mesh->GetMorphTarget(Tag));
    }
    if(bBarge)
    {
        const auto& F=*P->Passage;
        const int Side=F.Phase==EPuntPhase::Leaving && !F.bCancel?1-F.Dock:F.Dock;
        const auto Board=F.Ramp(Side);
        BodyCSV+=FString::Printf(TEXT(",%.6f,%d,%d"),F.Beat,int(F.Phase),Side);
        for(const FTransform& T:{F.Vessel,Board})
        {
            const auto L=T.GetLocation();
            const auto R=T.Rotator();
            BodyCSV+=FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.5f,%.5f,%.5f"),L.X,L.Y,L.Z,R.Yaw,R.Pitch,R.Roll);
        }
        BodyCSV+=FString::Printf(TEXT(",%.6f"),Board.GetScale3D().X);
    }
    BodyCSV+=TEXT("\n");
}

void ARiverProbe::StartRunway()
{
    P->bClear=true;
    if(Name.Contains(TEXT("Overture")))
    {
        float Lead=3.f;
        FParse::Value(FCommandLine::Get(),TEXT("StreetLead="),Lead);
        Seconds=-FMath::Clamp(Lead,.5f,22.f);
    }
    P->StrideOff();P->StrollOff();
    auto* PC=CastChecked<APlayerController>(P->GetController());
    if(!Name.Contains(TEXT("Street")))
    {
        // Calibration slab is local to this probe. No changes to either map.
        // A component owned by this ticking probe is a moving base.
        // Movement then ticks after the observer and the recorded skeleton
        // is one sample behind its dt. Give the stones an inert owner.
        auto* Stone=GetWorld()->SpawnActor<AActor>();
        AddTickPrerequisiteComponent(P->GetMesh());
        UInstancedStaticMeshComponent* Flags=nullptr;
        if(!GUsingNullRHI)
        {
            Flags=NewObject<UInstancedStaticMeshComponent>(Stone);
            Flags->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
            Flags->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/River/Surfaces/M_RainStone.M_RainStone")));
            Flags->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Flags->SetGenerateOverlapEvents(false);
            Flags->RegisterComponent();
        }
        auto* Plane=NewObject<UBoxComponent>(Stone);
        Plane->SetMobility(EComponentMobility::Static);
        Plane->SetBoxExtent(FVector(6150,3250,100));
        Plane->SetWorldLocation(FVector(0,0,4300));
        Plane->SetCollisionProfileName(TEXT("BlockAll"));
        Plane->RegisterComponent();
        if(Flags)
        {
            for(int I=-52;I<52;++I) for(int J=-3;J<3;++J)
                Flags->AddInstance(FTransform(FQuat::Identity,FVector(120.*I+60.,J*114.-549.,4382.),FVector(1.197,1.137,.36)),true);
        }
        if(Name.Contains(TEXT("Steps")))
        {
            for(int32 I=0;I<32;++I)
            {
                const double Height=(I<16?I+1:32-I)*16.;
                auto* Block=NewObject<UBoxComponent>(Stone);
                Block->SetMobility(EComponentMobility::Static);
                if(Flags)
                    for(int J=-3;J<3;++J)
                        Flags->AddInstance(FTransform(FQuat::Identity,
                            FVector(-2890.+I*42.,J*114.-549.,4400.+Height*.5),FVector(.418,1.137,Height*.01)),true);
                Block->SetBoxExtent(FVector(21.,2200.,Height*.5));
                Block->SetWorldLocation(FVector(-2890+I*42.,0.,4400+Height*.5));
                Block->SetCollisionProfileName(TEXT("BlockAll"));Block->RegisterComponent();
            }
        }
        const FVector Start(-3090,-604,4492.18);
        P->SetActorLocationAndRotation(Start,FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
        P->GetCharacterMovement()->StopMovementImmediately();
        P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
    Last=P->GetActorLocation();
    PC->SetControlRotation(FRotator(-8,0,0));
    if(!GUsingNullRHI && !Name.Contains(TEXT("Behind")))
    {
        Inspection=GetWorld()->SpawnActor<ACameraActor>();
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(Inspection);
    }
}
void ARiverProbe::Runway(float Dt)
{
    const bool Street=Name.Contains(TEXT("Street"));
    if(FApp::UseFixedTimeStep() && Name.Contains(TEXT("Hitch")))
    {
        // Exercise short input bursts on either side of isolated long
        // frames. Only change the clock in this dedicated probe process.
        const double Base=1./60.;
        const double Gap=Frame%59==24?.085:Frame%67==4?.056:.0;
        const double Step=Gap>.0?Gap:Frame%59==25?.006:Base*(1.+.19*FMath::Sin(Frame*1.24));
        GetWorld()->GetWorldSettings()->SetTimeDilation(Step/FMath::Max(.001,FApp::GetFixedDeltaTime()));
        if(Frame>10)
        {
            Peak(TEXT("hitch_dt_ms"),Dt*1000.);
            if(Dt<.008)Trait(TEXT("hitch_short_frames"));
            if(Dt>.07)Trait(TEXT("hitch_long_frames"));
        }
        if(Frame==180 && (Traits.FindRef(TEXT("hitch_short_frames"))<1. || Traits.FindRef(TEXT("hitch_long_frames"))<1.))
        {Finish(false,TEXT("No actual time step variation"));return;}
    }
    const FVector Pos=P->GetActorLocation();
    if(Inspection)
    {
        // A test-only uninterrupted tracking camera. No change to the
        // controls, FOV or arm in the actual playable view.
        const bool bVista=Street && Name.Contains(TEXT("Vista"));
        const bool bTraverse=Street && Name.Contains(TEXT("Silhouette"));
        if(Name.Contains(TEXT("Ribbon")))
        {
            // Track left of the stall, swing out as the river appears
            // and drift back inside the canopy before the last leap.
            const auto S=[&](double A,double B){return FMath::SmoothStep(A,B,double(Seconds));};
            const double Sweep=S(1.55,6.85),Rise=S(4.47,8.97),Turn=S(8.57,11.84);
            const double Fly=S(11.91,14.41),Settle=S(14.53,16.48);
            const double Trail=Name.Contains(TEXT("Trail"))?29.*S(8.66,10.93)*(1.-S(12.09,14.44)):0.;
            const double Spin=195.-49.*Sweep-42.*Rise+32.*Turn-17.*Fly-9.*Settle+Trail;
            const double Dolly=367.-29.*Sweep+46.*Rise-56.*Turn-16.*Fly+34.*Settle;
            const double Lift=63.-65.*Sweep+18.*Rise+50.*Turn-58.*Fly+4.*Settle;
            const double Leap=S(13.71,14.39)*(1.-S(14.52,15.17));
            const FVector Target=Pos+FVector(53.+11.*Sweep-21.*Rise-38.*Turn-23.*Fly,9.,2.-17.*Leap);
            const FVector Eye=Pos+FRotator(0,Spin,0).Vector()*Dolly+FVector(0.,0.,Lift-23.*Leap);
            Inspection->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
            Inspection->GetCameraComponent()->FieldOfView=64.+5.*Sweep-1.*Rise+6.*Turn+3.*Fly-5.*Settle;
        }
        else if(bVista || bTraverse)
        {
            const double T=Seconds;
            const auto Ease=[&](double A,double B){ return FMath::SmoothStep(A,B,T); };
            const double Entry=Ease(.1,5.1),Cross=Ease(4.,8.96);
            const double Glance=Ease(8.8,11.8),Return=Ease(11.59,14.64);
            const double Fly=Ease(13.54,14.28)*(1.-Ease(14.47,15.21));
            const double Spin=bVista?
                173.-25.*Entry-41.*Cross+37.*Glance-28.*Return:
                85.+18.*Entry-13.*Cross+32.*Glance-24.*Return;
            const FVector Bearing=FRotator(0.,Spin,0.).Vector();
            const double Range=326.+27.*Entry+24.*Cross-53.*Glance+67.*Return;
            const double Lift=bVista?40.-43.*Entry+30.*Cross+22.*Glance-66.*Return:
                -4.+16.*Entry-35.*Cross+59.*Glance-61.*Return;
            const FVector Target=Pos+FVector((bVista?41.:12.)+26.*Entry-25.*Cross-17.*Glance-32.*Return,0.,5.-18.*Fly);
            const FVector Eye=Pos+Range*Bearing+FVector(0.,0.,Lift-21.*Fly);
            Inspection->SetActorLocationAndRotation(Eye,(Target-Eye).Rotation());
            Inspection->GetCameraComponent()->FieldOfView=(bVista?69.f:65.f)-5.*Entry+
                4.*Cross+4.*Glance-5.*Return;
        }
        else
        {
            const double Azimuth=Name.Contains(TEXT("Back"))?154.:(Name.Contains(TEXT("Face"))?34.:84.);
            const FVector Eye=Pos+FRotator(0,Azimuth,0).Vector()*523.+FVector(0,0,23);
            Inspection->SetActorLocationAndRotation(Eye,(Pos+FVector(0,0,5)-Eye).Rotation());
            Inspection->GetCameraComponent()->FieldOfView=43.7f;
        }
    }
    ++Frame;
    Seconds+=Dt;Distance+=FVector::Dist2D(Pos,Last); Last=Pos;
    if(Seconds<.32f)return;
    SampleBody(P->GetMesh(),Dt);
    if(P->Resets!=StartResets || (Pos.Z<4250. && !Street))
    {
        Finish(false,TEXT("Left calibration route"));return;
    }
    if(P->Crowd && Name.Contains(TEXT("Cast")))
    {
        for(const auto& N:P->Crowd->Locals)
            if(N.Body && N.Body->IsVisible() && FVector::Dist(N.Body->GetComponentLocation(),Pos)<1200)
                SampleBody(N.Body,Dt,N.Serial);
    }
    const float S=Seconds;
    if(Name.Contains(TEXT("Tack")))
    {
        // No yaw or transforms are set here. Every switchback passes
        // through input, acceleration, friction and the normal pose graph.
        constexpr float At[]={.965f,2.203f,3.498f,4.65f,6.116f,7.511f,8.25f,9.45f,
                              10.213f,11.318f,12.41f,13.318f,14.731f,16.113f,17.452f,18.213f,19.223f,20.46f};
        constexpr float Aim[]={0.f,164.f,0.f,-174.f,0.f,168.f,13.f,101.f,176.f,66.f,
                               -86.f,88.f,-82.f,92.f,-89.f,94.f,10.f,0.f};
        constexpr int32 Speed[]={3,2,3,3,3,1,2,3,3,2,2,1,1,2,0,3,2,0};
        int32 Id=-1;
        while(Id+1<UE_ARRAY_COUNT(At) && S>=At[Id+1])++Id;
        if(Id>=0)
        {
            const int32 Pace=Speed[Id]==0?0:Name.Contains(TEXT("Jog"))?2:
                Name.Contains(TEXT("Slow"))?1:Name.Contains(TEXT("Rush"))?3:Speed[Id];
            if(Pace==3)P->StrideOn();else P->StrideOff();
            if(Pace==1)P->StrollOn();else P->StrollOff();
            if(Pace>0)
            {
                const float Bearing=Aim[Id]*(Name.Contains(TEXT("Mirror"))?-1.f:1.f);
                P->AddMovementInput(FRotator(0.,Bearing,0.).Vector(),1.f,true);
            }
            if(!GUsingNullRHI && Id>0 && Id<17)
            {
                const int32 Tick=FMath::FloorToInt((S-At[Id])/.068f);
                if(Tick<7)Plate(0,FString::Printf(TEXT("Turn%02d_%d"),Id,Tick));
            }
            if(S>21.316f)Finish(!BodyCSV.IsEmpty() && Distance>1980.,TEXT("Alternating turns, left and right"));
        }
        return;
    }
    const float Marks[]={.72f,1.23f,1.46f,1.72f,1.941f,2.276f,3.22f,4.22f,4.394f,4.589f,4.753f,5.281f,6.883f,7.012f,7.167f,7.319f,7.821f,8.526f,9.565f,10.173f,12.196f,12.503f,13.46f,14.2f,14.5f,14.831f,15.6f};
    if(Index<UE_ARRAY_COUNT(Marks) && S>=Marks[Index])
    {
        if(!GUsingNullRHI)Snap(FString::Printf(TEXT("Stride%02d"),Index));
        ++Index;
    }
    if(Name.Contains(TEXT("StepsLane")))
    {
        const bool Swift=Name.Contains(TEXT("Dash"));
        const bool Slow=Name.Contains(TEXT("Walk"));
        if(Swift)P->StrideOn();else P->StrideOff();
        if(Slow)P->StrollOn();else P->StrollOff();
        if(S>.951f && Pos.X<-1425.)P->AddMovementInput(FVector::ForwardVector,1.f,true);
        if(Pos.X>=-1425. && P->GetVelocity().Size2D()<.5)
        {
            if(!bReady){bReady=true;MarkSeconds=Seconds;}
            if(Seconds>MarkSeconds+.531)Finish(Distance>1659. && !BodyCSV.IsEmpty(),TEXT("Continuous stairs crossed, boots at rest"));
        }
        if(S>22.)Finish(false,TEXT("Stair lane timed out"));
        return;
    }
    if(Name.Contains(TEXT("Shuffle")))
    {
        // Frequent release/re-press, including one-frame rests, uneven
        // stops and reversals during a stride. Drive actual movement input.
        struct FTrip {double End;float Azimuth;int8 Speed;};
        constexpr FTrip Series[]={
            {1.03,0,0},{1.82,0,1},{1.96,0,0},{2.57,9,2},{2.77,9,0},
            {3.18,-22,1},{3.32,-22,0},{4.26,20,2},{4.42,20,0},
            {5.18,0,3},{5.38,0,0},{6.13,0,2},{6.34,0,0},{6.72,38,1},
            {6.91,0,0},{7.32,16,1},{7.44,0,0},{8.37,-15,2},{8.61,0,0},
            {9.31,23,3},{9.55,0,0},{9.79,0,2},{10.01,0,0},{10.647,0,2},
            {10.823,0,0},{11.31,5,1},{11.43,0,0},{12.14,0,2},
            {12.391,0,0},{13.514,0,3},{13.995,0,0},{14.332,0,3},
            {14.613,0,0},{14.948,0,1},{15.03,0,0},{15.71,0,2},
            {16.317,0,0},{17.649,0,1},{18.55,0,0},{18.81,0,2},
            {18.99,0,0},{19.42,0,3},{19.577,0,0},{19.916,0,1},
            {20.375,0,3},{21.37,164,2},{21.536,164,0},{21.982,173,1},
            {22.255,173,0},{23.31,180,3},{24.09,180,0}};
        for(const auto& Part:Series)
        {
            if(S>=Part.End)continue;
            if(Part.Speed==3)P->StrideOn();else P->StrideOff();
            if(Part.Speed==1)P->StrollOn();else P->StrollOff();
            if(Part.Speed>0)P->AddMovementInput(FRotator(0.,Part.Azimuth,0.).Vector(),1.f,true);
            return;
        }
        Finish(!BodyCSV.IsEmpty() && Distance>2980.,TEXT("Repeated partial starts and rolls into rest"));
        return;
    }
    if(S<3.715f || (S>11.2f && S<12.84f))P->StrollOn();else P->StrollOff();
    if(S>6.237f && S<10.765f)P->StrideOn();else P->StrideOff();
    if((S>=.961f && S<9.396f) || (S>=10.13f && S<12.58f) || (S>=13.075f && S<15.364f))
    {
        const double Yaw=S>11.76f?180.:(S>11.05f?90.:0.);
        P->AddMovementInput(FRotator(0,Yaw,0).Vector(),1.f,true);
    }
    if(S>14.011 && !bJumpShot){bJumpShot=true;P->Spring();}
    if(Name.Contains(TEXT("Jumps")))
    {
        if(S>16.20 && !bIssued){bIssued=true;P->Spring();}
        if(S>17.414 && S<19.615)
        {
            P->StrideOn();
            P->AddMovementInput(FVector(-1.,0.,0.),1.f,true);
            if(S>18.417 && !bSnapped){bSnapped=true;P->Spring();}
        }
        if(S<20.421)return;
    }
    if(S>=16.026f)
    {
        const auto* M=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance());
        const bool Old=FParse::Param(FCommandLine::Get(),TEXT("LegacyGait"));
        Finish(M && M->bFlow!=Old && (Street || Distance>3534.f) && !BodyCSV.IsEmpty(),TEXT("Actual poses recorded for stance analysis"));
    }
}
