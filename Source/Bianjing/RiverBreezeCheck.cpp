#include "RiverProbe.h"
#include "RiverFootpath.h"
#include "RiverMode.h"
#include "RiverAtlas.h"
#include "RiverCrowd.h"
#include "RiverTraverse.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "InputKeyEventArgs.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"

void ARiverProbe::BreezeVisit(float Dt)
{
    auto* C=P->Crowd.Get();
    if(!C || !P->Traverse || C->Breeze.Ready!=4){Finish(false,TEXT("Palm models or voices missing"));return;}
    auto& Play=C->Breeze;
    auto& Book=P->Traverse->Wish;
    const bool Home=Name.StartsWith(TEXT("eddy")) && Name.Contains(TEXT("Home"));
    const int32 K=Home?Book.LastRead:Name.StartsWith(TEXT("echoB"))?1:Name.StartsWith(TEXT("echoC"))?2:Name.StartsWith(TEXT("echoD"))?3:0;
    if(K<0 || K>=FRiverWish::Count){Finish(false,TEXT("Missing addressee"));return;}
    auto& Toy=Play.Toys[K];
    const auto& N=C->Locals[Toy.Young];
    const auto& Adult=C->Locals[Toy.Older];
    const bool Go=Name.Contains(TEXT("Leave"));
    const bool Spare=Name.Contains(TEXT("Reset"));
    const bool Late=Name.Contains(TEXT("Wait"));
    const bool Early=Name.Contains(TEXT("Early"));
    const bool Mid=Name.Contains(TEXT("Break"));
    const bool Repeat=Name.Contains(TEXT("Again"));
    const bool Quiet=Name.Contains(TEXT("Clean"));
    const bool StepAway=Name.Contains(TEXT("Step"));
    const bool Block=Name.Contains(TEXT("Block"));
    const bool Errand=Name.Contains(TEXT("Errand")) || Block;
    const bool Second=Name.Contains(TEXT("Twice"));
    const bool Join=Name.Contains(TEXT("Joined"));
    const bool Stop=Go || Spare || Late || Mid || StepAway;
    auto& Pair=C->Kin.Pairs[N.Link.Group];
    auto Mark=[&]()
    {
        const double Apart=FVector::Dist2D(Adult.Ground,N.Ground);
        const FAtlasEntry Pin=FAtlasEntry::Find(*P,FRiverWish::Chart);
        Peak(TEXT("breeze_pin_cm"),FVector::Dist2D(Pin.Destination*100.,Apart>202.?Adult.Ground:N.Ground));
        Trait(TEXT("breeze_pins"));
        if(Apart>202.)Trait(TEXT("breeze_away"));
        return Apart;
    };
    const FKey Keys[]={EKeys::M,EKeys::Left,EKeys::Right,EKeys::C,EKeys::E,EKeys::Escape,EKeys::SpaceBar,EKeys::R};
    auto KeyEvent=[&](FKey Key,bool Down)
    {
        auto* PC=CastChecked<APlayerController>(P->GetController());
        auto* GC=GetWorld()->GetGameViewport();
        PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
            Key,Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
        Trait(TEXT("breeze_keys"));
    };
    if(PendingKey){KeyEvent(Keys[PendingKey-1],false);PendingKey=0;}
    auto Type=[&](FKey Key)
    {
        // A headless world does not own an input viewport. Drive its
        // commands directly, and keep those counts out of the keys test.
        if(GUsingNullRHI)
        {
            if(Key==EKeys::M)P->ShowMap();
            else if(Key==EKeys::C)P->ChangeCoat();
            else if(Key==EKeys::Left)P->PreviousPlace();
            else if(Key==EKeys::Right)P->NextPlace();
            else if(Key==EKeys::E)P->Use();
            else if(Key==EKeys::Escape)P->Leave();
            else if(Key==EKeys::SpaceBar)P->Spring();
            else if(Key==EKeys::R)P->Recenter();
            Trait(TEXT("breeze_commands"));
            return;
        }
        for(int32 Id=0;Id<UE_ARRAY_COUNT(Keys);++Id)if(Keys[Id]==Key)PendingKey=Id+1;
        KeyEvent(Key,true);
    };
    Seconds+=Dt;
    HaltTime+=Dt;
    ++Frame;
    auto Next=[this]{++LeafStep;HaltTime=0.f;};
    if(Home)
    {
        const auto Pos=P->GetActorLocation();
        const double Step=FVector::Dist(Last,Pos);
        Distance+=Step;Last=Pos;
        Trait(TEXT("home_walk_m"),Step*.01);
        Peak(TEXT("home_shift_cm"),Step);
        SampleBody(P->GetMesh(),Dt);
        if(P->Blocked || P->Resets!=StartResets || Step>FMath::Max(41.,double(Dt)*777.) || P->Mode!=ERunnerMove::Free)
        {Finish(false,TEXT("Interrupted visit from the river"));return;}
    }
    if(Frame==1 || (Home && PairCSV.IsEmpty()))
    {
        C->bQuiet=true;
        C->ClearHearing(0.f);
        P->bClear=Quiet;
        if(!Book.HasRead(K) || (Repeat && !Book.HasEcho(K))){Finish(false,TEXT("Need an earlier lantern route"));return;}
        OldReplies=Book.EchoMask;
        if(Errand)Pair.Phase=C->Kin.Hz*(K==0?9.42:20.461);
        if(Join)Pair.Phase=Pair.Steps.Num()-C->Kin.Hz*2.46;
        Trait(TEXT("breeze_old"),OldReplies);
        PairCSV=TEXT("frame,t,age,kind,gust,grip,drop,linked,visible,x,y,z,qx,qy,qz,qw,size,drift,tilt,pair_cm,rotation,moving,brow,brow2,focus\n");
        if(!GUsingNullRHI){N.Body->PrestreamTextures(23.f,true);Adult.Body->PrestreamTextures(23.f,true);}
    }
    if(LeafStep>=6 && LeafStep<=9 && N.Body->IsVisible() && Adult.Body->IsVisible() &&
       FParse::Param(FCommandLine::Get(),TEXT("RiverBones")))
    {
        SampleBody(Adult.Body,Dt,Adult.Serial);
        SampleBody(N.Body,Dt,N.Serial);
    }
    if(Seconds>(Home?117.:Errand?46.:34.) || (LeafStep!=8 && LeafStep!=5 &&
        HaltTime>(Home && LeafStep==6?17.82f:Errand && LeafStep==6?11.83f:5.77f)))
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN visit stage=%d mark=%d leaf=%d guide=%d target=%d active=%d choice=%d replies=%d pressed=%d"),
            LeafStep,P->ChartPage,P->Scroll.Leaf,P->Bookmark,Book.Follow,Play.Kind,Play.Nearby(*C,*P),Play.Replies,Play.bPressed);
        Finish(false,TEXT("Visit stalled"));return;
    }
    switch(LeafStep)
    {
        case 0:if(HaltTime>.36f){Type(EKeys::M);Next();}break;
        case 1:if(P->bMap && HaltTime>.18f)
        {
            if(!P->Scroll.CanShow(FRiverWish::Chart))SurveyFixture(FRiverScroll::Vista(4));
            if(P->ChartPage==FRiverWish::Chart){Next();break;}
            Type(EKeys::Left);
            HaltTime=.053f;
        }break;
        case 2:if(HaltTime>.63f){Plate(0,TEXT("LampMap"));Type(EKeys::C);Next();}break;
        case 3:if(HaltTime>.24f && P->Scroll.Leaf!=INDEX_NONE)
        {
            if(P->Scroll.Leaf==FRiverWish::FirstLeaf+K)Next();
            else {Type(EKeys::Right);HaltTime=.069f;}
        }break;
        case 4:
            if(HaltTime>.38f)Plate(0,TEXT("Before"));
            if(HaltTime>.74f){Type(EKeys::E);Next();}
            break;
        case 5:if(!P->bMap && P->Bookmark==FRiverWish::Chart && Book.Follow==K)
        {
            const double Range=Mark();
            if(HaltTime>.39f)Plate(0,TEXT("Trail"));
            if(!Home && Range>=115. && !Errand)Trait(TEXT("pair_away"));
            if(Home)
            {
                const auto Entry=FAtlasEntry::Find(*P,FRiverWish::Chart);
                if(!Entry.bActive || Entry.Trail.Num()<2 || !Entry.Trail[0].Equals(FVector2D(P->GetActorLocation())*.01,.01))
                {Finish(false,TEXT("Lost local map origin"));return;}
                const FVector2D Here(P->GetActorLocation());
                const auto& Trail=Entry.Trail;
                auto* PC=CastChecked<APlayerController>(P->GetController());
                const bool Final=Trail.Num()==2;
                const FVector2D D=Trail[1]*100.-Here;
                Trait(TEXT("home_arrow"));
                if(Pair.bBlocked)Trait(TEXT("home_blocked"));
                if(!Trail.Last().Equals(FVector2D(Entry.Destination),.01))Trait(TEXT("home_aside"));
                const double Len=D.Size();
                const bool Ready=Play.Nearby(*C,*P)==K;
                if(HaltTime<.92 && TestCount==1)break;
                if(HaltTime>47. || Entry.Destination.ContainsNaN())
                {
                    UE_LOG(LogTemp,Error,TEXT("BIAN path %d of %d at %.1f %.1f remaining %.1f %.1f pair %.1f ready=%d"),
                       TestCount,Trail.Num(),Here.X,Here.Y,D.X,D.Y,Range,Ready);
                    Finish(false,TEXT("Lost pedestrian path"));return;
                }
                const bool AimChild=Final || Ready;
                const FVector2D Face=AimChild ? FVector2D(N.Ground)-Here : D;
                const double Yaw=FMath::RadiansToDegrees(FMath::Atan2(Face.Y,Face.X));
                PC->SetControlRotation(FMath::RInterpTo(P->GetControlRotation(),FRotator(-11.,Yaw,0.),Dt,9.f));
                if(Ready && FVector2D::Distance(Here,FVector2D(N.Ground))<179.)
                {
                    P->StrideOff();P->StrollOff();P->MoveFront(0.f);P->MoveSide(0.f);
                    Trait(TEXT("home_arrive"),Seconds);
                    Next();break;
                }
                if(!Final && Trail.Num()!=TestCount && HaltTime>1.34)
                {
                    TestCount=Trail.Num();
                    Plate(0,FString::Printf(TEXT("Bend%02d"),TestCount));
                }
                if(Final && Len<54. && Range>202.)
                {
                    P->StrideOff();P->StrollOff();P->MoveFront(0.f);P->MoveSide(0.f);
                    Plate(0,TEXT("Await"));break;
                }
                const double Remain=RiverPath::Length(Trail);
                if(Remain>4.45 && Len>194.)P->StrideOn();else P->StrideOff();
                if(Remain<2.13 || Len<128.)P->StrollOn();else P->StrollOff();
                const auto Along=FRotator(0.,P->GetControlRotation().Yaw,0.).Vector();
                const auto Side=FVector::CrossProduct(FVector::UpVector,Along);
                const FVector Unit(D.GetSafeNormal(),0.);
                P->MoveFront(float(FVector::DotProduct(Unit,Along)));
                P->MoveSide(float(FVector::DotProduct(Unit,Side)));
                break;
            }
            if(HaltTime>.59f && (Range<115. || Errand))
            {
                const FVector Face=FRotator(0.,N.Yaw,0.).Vector();
                const FVector Right=FVector::CrossProduct(FVector::UpVector,Face);
                const FVector Side=Block?FVector(-3115.,-322.,0.):K==0?FVector(-3380.,-280.,0.):FVector(2100.,-3550.,0.);
                const FVector Goal=Errand?Side:Name.Contains(TEXT("Behind"))?N.Ground-Face*108.+Right*61.:N.Ground+Face*119.+Right*108.;
                Stand(Goal,(N.Ground-Goal).Rotation().Yaw);
                Next();
            }
        }break;
        case 6:
            if(HaltTime>.32f)Plate(0,TEXT("Approach"));
            if(Errand)
            {
                const double Apart=Mark();
                if(Pair.bBlocked && Play.Prompt(*C,*P).Contains(TEXT("让一步")))
                {
                    Trait(TEXT("breeze_blocked"));
                    Plate(0,TEXT("StepAside"));
                    if(Block && Traits.FindRef(TEXT("breeze_blocked"))*Dt>.531 && !Traits.Contains(TEXT("breeze_stepped")))
                    {
                        const FVector Open(-3380.,-280.,0.);
                        Stand(Open,(N.Ground-Open).Rotation().Yaw);
                        Trait(TEXT("breeze_stepped"));
                    }
                }
                if(Apart>202. || (Block && !Traits.Contains(TEXT("breeze_stepped"))))break;
                if(Play.Nearby(*C,*P)==K)Plate(0,TEXT("Regroup"));
            }
            if(Home && HaltTime>.46f && Play.Nearby(*C,*P)!=K)
            {LeafStep=5;HaltTime=0.f;break;}
            if(HaltTime>.46f && Play.Nearby(*C,*P)==K){Type(EKeys::E);Next();}
            break;
        case 7:if(Play.Kind==K){Next();}break;
        case 8:
        {
            const double A=Play.Age,T=Play.Gust;
            if(Play.Active())
            {
                if(!GUsingNullRHI && C->Listening>.18)
                {
                    if(const auto* Cam=CastChecked<APlayerController>(P->GetController())->PlayerCameraManager.Get())
                    {
                        const auto Eye=Cam->GetCameraLocation();
                        auto& Timber=Traits.FindOrAdd(TEXT("breeze_post_cm"),1.e4);
                        Timber=FMath::Min(Timber,FRiverBreeze::PostRoom(Eye,N.EyesWorld()));
                        if(Play.DetailWeight()<.32)
                            Timber=FMath::Min(Timber,FRiverBreeze::PostRoom(Eye,Adult.EyesWorld()));
                    }
                }
                if(!GUsingNullRHI && C->Listening>.025 && C->Listening<.983)
                {
                    if(const auto* Cam=CastChecked<APlayerController>(P->GetController())->PlayerCameraManager.Get())
                    {
                        const auto Q=Cam->GetCameraLocation();
                        const auto Base=P->GetActorLocation();
                        const FVector Shoulder=Base+FVector(0.,0.,52.);
                        const FVector Hat=Base+FVector(0.,0.,78.);
                        const double Dist=FMath::PointDistToSegment(Q,Base-FVector(0.,0.,28.),Hat);
                        const double Clear=FMath::Min(FMath::PointDistToSegment(Shoulder,Q,N.EyesWorld()),FMath::PointDistToSegment(Hat,Q,N.EyesWorld()));
                        double& Near=Traits.FindOrAdd(TEXT("breeze_arm_cm"),1.e4);
                        double& Room=Traits.FindOrAdd(TEXT("breeze_ray_cm"),1.e4);
                        Room=FMath::Min(Room,Clear);
                        Near=FMath::Min(Near,Dist);
                        double& Over=Traits.FindOrAdd(TEXT("breeze_subject_cm"),1.e4);
                        Over=FMath::Min(Over,FVector::Dist2D(Q,N.EyesWorld()));
                        Trait(TEXT("breeze_approach"));
                        if(Name.Contains(TEXT("Dolly")))
                        {
                            const int32 J=FMath::FloorToInt(C->Listening*10.);
                            Plate(0,FString::Printf(TEXT("%s%02d"),Play.End>=0.?TEXT("Out"):TEXT("In"),J));
                            UE_LOG(LogTemp,Display,TEXT("BIAN lens %s %d %.4f %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f"),
                                Play.End>=0.?TEXT("Out"):TEXT("In"),J,A,Dist,Clear,Q.X,Q.Y,Q.Z,Cam->GetFOVAngle(),C->ListenArch.Size(),Cam->GetCameraRotation().Yaw,
                                Cam->GetCameraRotation().Pitch,N.EyesWorld().X,N.EyesWorld().Y,N.EyesWorld().Z);
                        }
                    }
                }
                if(!GUsingNullRHI && C->Listening>.985 && Play.DetailWeight()<.062 && Play.End<.0 && A>.7)
                {
                    const auto* PC=CastChecked<APlayerController>(P->GetController());
                    if(const auto* Cam=PC->PlayerCameraManager.Get())
                    {
                        int32 W=0,H=0;
                        PC->GetViewportSize(W,H);
                        const double Ratio=H>0?double(W)/H:16./9.;
                        const double Tan=FMath::Tan(FMath::DegreesToRadians(.5*Cam->GetFOVAngle()));
                        const auto View=Cam->GetCameraRotation().Quaternion();
                        for(const auto& Eyes:{N.EyesWorld(),Adult.EyesWorld()})
                        {
                            const FVector Pos=View.UnrotateVector(Eyes-Cam->GetCameraLocation());
                            const double D=FMath::Max(.1,Pos.X)*Tan;
                            Peak(TEXT("breeze_pair_x"),(FMath::Abs(Pos.Y)+12.)/D);
                            Peak(TEXT("breeze_crown_y"),(Pos.Z+24.)*Ratio/D);
                        }
                        Trait(TEXT("breeze_pair_frames"));
                    }
                }
                if(!GUsingNullRHI && C->Listening>.985 && Play.End<.0 && A>.7)
                {
                    const auto* PC=CastChecked<APlayerController>(P->GetController());
                    if(const auto* Cam=PC->PlayerCameraManager.Get())
                    {
                        int32 W=0,H=0;
                        PC->GetViewportSize(W,H);
                        const double Ratio=H>0?double(W)/H:16./9.;
                        const double Tan=FMath::Tan(FMath::DegreesToRadians(.5*Cam->GetFOVAngle()));
                        const auto View=Cam->GetCameraRotation().Quaternion();
                        const auto From=Cam->GetCameraLocation();
                        const auto Pos=View.UnrotateVector(N.EyesWorld()-From);
                        const double D=FMath::Max(.1,Pos.X)*Tan;
                        Peak(TEXT("breeze_move_x"),(FMath::Abs(Pos.Y)+9.)/D);
                        Peak(TEXT("breeze_move_y"),(FMath::Abs(Pos.Z)+9.)*Ratio/D);
                        if(Name.Contains(TEXT("Dolly")))
                        {
                            if(A>1.72)Plate(0,TEXT("Travel"));
                            if(A>2.185)Plate(0,TEXT("LookCloser"));
                            if(T>2.095)Plate(0,TEXT("Return"));
                            if(T>3.035)Plate(0,TEXT("Rejoin"));
                            UE_LOG(LogTemp,Display,TEXT("BIAN swing %.4f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.2f"),
                                A,From.X,From.Y,From.Z,Cam->GetFOVAngle(),Cam->GetCameraRotation().Yaw,
                                Cam->GetCameraRotation().Pitch,Pos.Y/D,Pos.Z*Ratio/D);
                        }
                    }
                }
                if(A>.711)Plate(0,TEXT("Family"));
                if(A>1.44)Plate(0,TEXT("Notice"));
                if(A>2.974)Plate(0,TEXT("Palm"));
                if(A>4.34)Plate(0,TEXT("Wait"));
                if(T>.215)Plate(0,TEXT("Puff"));
                if(T>.57)Plate(0,TEXT("Turn"));
                if(T>1.069)Plate(0,TEXT("Blink"));
                if(T>1.446)Plate(0,TEXT("Open"));
                if(T>1.68)Plate(0,TEXT("Smile"));
                if(T>2.56)Plate(0,TEXT("Together"));
                if(Play.bSaid && T>3.606)Plate(0,TEXT("Reply"));
                if(C->Current==Toy.Young && !C->SpokenReply.IsEmpty() && C->SpeechTime>.6)Trait(TEXT("breeze_young"));
                if(C->Current==Toy.Older && !C->SpokenReply.IsEmpty() && C->SpeechTime>.6)Trait(TEXT("breeze_adult"));
                if(StepAway && A>3.03)P->AddMovementInput(-P->GetActorForwardVector(),1.);
                if(Second && !bJumpShot && T>.221){Type(EKeys::E);bJumpShot=true;}
                if(!bIssued && !StepAway && !Late && A>(Go || Spare?3.01:Early?.728:5.238))
                {
                    Type(Go?EKeys::Escape:Spare?EKeys::R:Name.Contains(TEXT("Use"))?EKeys::E:EKeys::SpaceBar);
                    bIssued=true;
                }
                if(Mid && !bJumpShot && T>.707){Type(EKeys::Escape);bJumpShot=true;}
                if(Play.End>.092 && Play.End<.21)Plate(0,TEXT("Lowering"));
                if(Play.End>.404 && Play.End<.64)Plate(0,TEXT("Dropped"));
                // In a world without a viewport the reset command above
                // acts synchronously. Its ordinary key event acts next tick.
                if(Spare && bIssued && !Play.Active()){Next();break;}
                if(Play.Kind!=K){Finish(false,TEXT("Wrong visitor"));return;}
                const FTransform World=Toy.Shell->GetComponentTransform();
                const FVector Center=World.GetLocation();
                const FVector Right=N.Body->GetComponentTransform().TransformPosition(
                    N.Link.Offer.Wrist+N.Link.Offer.Offset+N.Link.Span*Play.Dip*FVector(-.12,-.15,-.208));
                const double Drift=FVector::Dist(Right,Center);
                const double Tilt=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(World.GetUnitAxis(EAxis::Z).Z,-1.,1.)));
                const bool Show=!Toy.Shell->bHiddenInGame;
                if(Show && Play.Mix>=.999 && A>1.61 && Play.End<0.)
                {
                    Trait(TEXT("breeze_hold"));
                    Peak(TEXT("breeze_drift_cm"),Drift);
                    Peak(TEXT("breeze_tilt_deg"),Tilt);
                    if(!GUsingNullRHI && A>2.92 && T<1.72)
                    {
                        const auto* PC=CastChecked<APlayerController>(P->GetController());
                        if(const auto* Cam=PC->PlayerCameraManager.Get())
                        {
                            const FVector Eye=N.EyesWorld();
                            const FVector Prop=World.TransformPosition(FVector(0.,0.,K==0?12.16:K==1?11.:9.));
                            const FVector Origin=Cam->GetCameraLocation();
                            const FQuat ViewQ=Cam->GetCameraRotation().Quaternion();
                            const double Tan=FMath::Tan(FMath::DegreesToRadians(.5*Cam->GetFOVAngle()));
                            int32 W=0,H=0;
                            PC->GetViewportSize(W,H);
                            const double Ratio=H>0?double(W)/H:16./9.;
                            const FVector E=ViewQ.UnrotateVector(Eye-Origin);
                            const FVector D=ViewQ.UnrotateVector(Prop-Origin);
                            const double Room=FMath::Max(FMath::Abs(E.Z*Ratio),FMath::Abs(E.Y))/(FMath::Max(E.X,.1)*Tan);
                            const double Gap=FMath::Abs(D.Y-E.Y*D.X/FMath::Max(E.X,.1));
                            Peak(TEXT("breeze_eye_room"),Room);
                            double& Small=Traits.FindOrAdd(TEXT("breeze_screen_gap"),1.e4);
                            Small=FMath::Min(Small,Gap);
                            Trait(TEXT("breeze_frames"));
                        }
                    }
                }
                const auto Hold=[](const FResident& Who)
                {
                    const FName Bone(Who.Link.bLead?TEXT("hand_r"):TEXT("hand_l"));
                    const FTransform Bind=Who.Body->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Who.Body->GetBoneIndex(Bone));
                    const FTransform Grip=Who.Body->GetSocketTransform(Bone);
                    return Grip.GetLocation()+(Grip.GetRotation()*Bind.GetRotation().Inverse()).RotateVector(Who.Link.Fit.Offset);
                };
                const double Contact=FVector::Dist(Hold(N),Hold(Adult));
                if(N.Link.Weight>.999){Trait(TEXT("kin_samples"));Peak(TEXT("kin_max_cm"),Contact);}
                const FQuat Q=World.GetRotation();
                const double Spin=K==0?Toy.Turn->GetRelativeRotation().Roll:K==2?Toy.Turn->GetRelativeRotation().Yaw:
                    K==1?Toy.Turn->GetRelativeRotation().Roll:Toy.Turn->GetRelativeRotation().Pitch;
                const double Motion=Toy.Tip?Toy.Tip->GetRelativeScale3D().Z:1.;
                const double Lid=K==3?Toy.Eye[0]->GetRelativeScale3D().Z:1.;
                const double Lid2=K==3?Toy.Eye[1]->GetRelativeScale3D().Z:1.;
                if(T>=0. && Show)
                {
                    Peak(TEXT("breeze_turn"),FMath::Abs(Spin));
                    Peak(TEXT("breeze_lift"),Motion);
                    if(K==3 && Lid>.96 && Lid2<.23)Trait(TEXT("breeze_wink"));
                }
                PairCSV+=FString::Printf(TEXT("%d,%.5f,%.5f,%d,%.5f,%.5f,%.5f,%.5f,%d,%.6f,%.6f,%.6f,%.8f,%.8f,%.8f,%.8f,%.5f,%.6f,%.5f,%.6f,%.5f,%.5f,%.4f,%.4f,%.4f\n"),
                    Frame,Seconds,A,K,T,Play.Mix,Play.Dip,N.Link.Weight,int32(Show),Center.X,Center.Y,Center.Z,Q.X,Q.Y,Q.Z,Q.W,
                    World.GetScale3D().X,Drift,Tilt,Contact,Spin,Motion,Lid,Lid2,C->Listening);
                break;
            }
            Next();
            break;
        }
        case 9:
            if(HaltTime>.52)Plate(0,TEXT("Done"));
            if(HaltTime>.963)
            {
                if(Stop)LeafStep=13;
                else {Type(EKeys::M);Next();}
            }
            break;
        case 10:
            if(HaltTime>.5 && P->bMap){SurveyFixture(FRiverWish::Chart);Type(EKeys::C);Next();}
            break;
        case 11:
            if(HaltTime>.26 && P->Scroll.Leaf>=FRiverWish::FirstLeaf)
            {
                if(P->Scroll.Leaf==FRiverWish::FirstLeaf+K)Next();
                else {Type(EKeys::Right);HaltTime=.068f;}
            }
            break;
        case 12:
            if(HaltTime>.49)Plate(0,TEXT("Written"));
            if(HaltTime>.79){Type(EKeys::M);Next();}
            break;
        default:if(!P->bMap)
        {
            Trait(TEXT("breeze_blows"),Play.Blows);
            Trait(TEXT("breeze_adults"),Play.Replies);
            Trait(TEXT("breeze_aborted"),Play.Departures);
            Trait(TEXT("breeze_mask"),Book.EchoMask);
            Trait(TEXT("breeze_saved"),FRiverWish::Echoes());
            const int32 Expected=Stop?OldReplies:(OldReplies|(1<<K));
            const bool Good=(GUsingNullRHI || Traits.FindRef(TEXT("breeze_keys"))>=8.) && Book.EchoMask==Expected && (Stop || FRiverWish::Echoes()==Expected) &&
                Toy.Shell->bHiddenInGame && !Play.Active() && C->Listening<.01f && C->Answerer==INDEX_NONE &&
                (!Home || (Traits.FindRef(TEXT("home_walk_m"))>19. && Traits.Contains(TEXT("home_arrive")))) &&
                Play.Calls==1 && Play.Blows==int32(!Stop || Mid) && Play.Replies==int32(!Stop) &&
                Traits.Contains(TEXT("breeze_young")) && (Stop || Traits.Contains(TEXT("breeze_adult"))) &&
                Traits.FindRef(TEXT("breeze_pins"))>3 && Traits.FindRef(TEXT("breeze_pin_cm"))<.1 &&
                (!Errand || Traits.FindRef(TEXT("breeze_away"))>8) && (!Block || Traits.Contains(TEXT("breeze_stepped"))) &&
                (!Join || Traits.FindRef(TEXT("kin_samples"))>8) &&
                Traits.FindRef(TEXT("breeze_hold"))>8 && (Spare || Play.Departures==int32(Stop));
            Finish(Good,Good?TEXT("Lantern book, visit, salute and reply"):TEXT("Check lantern continuity or interrupted play"));
        }
        break;
    }
}
