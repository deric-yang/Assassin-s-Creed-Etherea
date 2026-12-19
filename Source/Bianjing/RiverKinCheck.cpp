#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverLaneShow.h"
#include "RiverCrowd.h"
#include "RiverMotion.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Dom/JsonObject.h"

void ARiverProbe::Scope(const FVector& Where,const FVector& Focus,float Field)
{
    if(!Inspection)
    {
        Inspection=GetWorld()->SpawnActor<ACameraActor>();
        auto* PC=CastChecked<APlayerController>(P->GetController());
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(Inspection);
    }
    Inspection->SetActorLocationAndRotation(Where,(Focus-Where).Rotation());
    Inspection->GetCameraComponent()->SetFieldOfView(Field);
}
void ARiverProbe::Stand(const FVector& Ground,float Yaw)
{
    P->GetCharacterMovement()->StopMovementImmediately();
    const FRotator Face(0,Yaw,0);
    P->SetActorLocationAndRotation(Ground+FVector(0.,0.,92.2),Face,false,nullptr,ETeleportType::TeleportPhysics);
    P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    P->GetController()->SetControlRotation(FRotator(-12.,Yaw,0.));
}
void ARiverProbe::Trait(const TCHAR* Key,double Value)
{
    Traits.FindOrAdd(Key)+=Value;
}
void ARiverProbe::Peak(const TCHAR* Key,double Value)
{
    double& V=Traits.FindOrAdd(Key);
    V=FMath::Max(V,Value);
}
void ARiverProbe::FamilyNotes(FJsonObject& Report) const
{
    for(const auto& Metric:Traits)Report.SetNumberField(Metric.Key,Metric.Value);
}
void ARiverProbe::Plate(float T,const FString& Label)
{
    if(Seconds>=T && !WetTaken.Contains(Label))
    {
        WetTaken.Add(Label);
        Snap(Label);
    }
}
namespace
{
    FVector Clasp(const FResident& N)
    {
        const FName Key=N.Link.bLead?TEXT("hand_r"):TEXT("hand_l");
        const auto Hand=N.Body->GetSocketTransform(Key);
        const auto& Bind=N.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        const auto Rest=Bind.GetBoneAbsoluteTransform(N.Body->GetBoneIndex(Key));
        const FQuat Rotate=Hand.GetRotation()*Rest.GetRotation().Inverse();
        return Hand.GetLocation()+Rotate.RotateVector(N.Link.Fit.Offset);
    }
}
void ARiverProbe::Households(float Dt)
{
    auto* C=P->Crowd.Get();
    if(!C || C->Kin.Total!=4 || C->Kin.Voices!=8)
    {
        Finish(false,TEXT("Missing household member or voice"));
        return;
    }
    const int32 Set=Name.StartsWith(TEXT("houseB"))?1:Name.StartsWith(TEXT("houseC"))?2:Name.StartsWith(TEXT("houseD"))?3:0;
    auto& G=C->Kin.Pairs[Set];
    auto& A=C->Locals[G.Member[0]];
    auto& B=C->Locals[G.Member[1]];
    const bool Speak=Name.Contains(TEXT("Talk"));
    const bool Wait=Name.Contains(TEXT("Wait"));
    const bool Camera=!Speak && !Wait;
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        C->bQuiet=true;
        C->ClearHearing(0);
        if(!GUsingNullRHI)
        {
            if(A.Body)A.Body->PrestreamTextures(12.f,true);
            if(B.Body)B.Body->PrestreamTextures(12.f,true);
        }
        if(Camera)
        {
            Stand(FVector(-3790.,440.,0.),0);
            P->SetActorHiddenInGame(true);
        }
        else
        {
            const auto Where=G.At(0.);
            const FVector Face=FRotator(0.,Where.Heading[0],0.).Vector();
            const FVector Right=FVector::CrossProduct(FVector::UpVector,Face);
            const FVector Pad(Where.XY[1],0.);
            const FVector Goal=Wait?FVector(G.At(C->Kin.Hz*(Set==0?1.21:1.38)).XY[1],0.):Pad+Face*93.+Right*96.;
            Stand(Goal,(Pad-Goal).Rotation().Yaw);
        }
        PairCSV=TEXT("frame,sec,age,held,gap,sep,pace0,pace1,state0,state1,speed,visitor0,visitor1,childX,childY,yaw0,yaw1,blocked\n");
    }
    const FVector Mid=.5*(A.Ground+B.Ground);
    const FVector Link=.5*(Clasp(A)+Clasp(B));
    const double Error=FVector::Dist(Clasp(A),Clasp(B));
    const double Gap=FVector::Dist2D(A.Ground,B.Ground);
    const double DA=FVector::Dist2D(A.Ground,P->GetActorLocation());
    const double DB=FVector::Dist2D(B.Ground,P->GetActorLocation());
    if(Camera)
    {
        const FVector Front=FRotator(0,A.Yaw,0).Vector();
        const FVector Right=FVector::CrossProduct(FVector::UpVector,Front);
        const double Wide=FMath::Clamp(Gap*1.19+201.,286.,617.);
        const FVector Focus=FMath::Lerp(Mid,B.Ground,FMath::Clamp((Gap-202.)/420.,0.,1.));
        const bool Detail=Seconds>.695f && Seconds<1.236f;
        if(Detail)Scope(Link+Front*52.+Right*6.+FVector(0.,0.,9.),Link,52.f);
        else if(Gap<135.)Scope(Focus+Front*Wide+Right*74.+FVector(0.,0.,99.),Focus+FVector(0.,0.,83.),64.f);
        else Scope(Focus+FVector(-.22*Wide,.87*Wide,1.12*Wide),Focus+FVector(0.,0.,74.),65.f);
        Plate(.602f,TEXT("Together"));Plate(1.014f,TEXT("Hands"));
        Plate(1.45f,TEXT("Approach"));Plate(3.25f,TEXT("Sprint"));
        Plate(4.33f,TEXT("Pause"));Plate(6.17f,TEXT("Wait"));
        Plate(8.86f,TEXT("Look"));Plate(13.57f,TEXT("Ferry"));
        Plate(17.21f,TEXT("Beyond"));Plate(19.364f,TEXT("Turn"));
        Plate(24.36f,TEXT("Go"));Plate(30.26f,TEXT("Catch"));
        if(G.Laps>0)Plate(0,TEXT("Return"));
    }
    if(Speak && !bIssued && Seconds>.43f)
    {
        bIssued=true;
        P->Use();
    }
    if(Speak)
    {
        if(C->Current==G.Member[0] && C->SpeechTime>.6f && C->Listening>.97f)
        {Trait(TEXT("kin_first"));Plate(0,TEXT("Adult"));}
        if(C->Current==G.Member[1] && C->SpeechTime>.6f && C->Listening>.97f)
        {Trait(TEXT("kin_second"));Plate(0,TEXT("Child"));}
        const bool Close=Name.Contains(TEXT("Near"));
        if(Close && Seconds>1.08f && Seconds<7.1f && C->Listening>.97f)
        {
            if(!P->bLeaning)P->LeanIn();
            if(P->LeanWeight>.989f && C->SpeechTime>.51f && C->Conversant==C->Current)
            {
                const bool Child=C->Current==G.Member[1];
                const FString Tag=Child?TEXT("ChildNear"):TEXT("AdultNear");
                Trait(Child?TEXT("kin_child_near"):TEXT("kin_adult_near"));
                const double Count=Traits.FindRef(Child?TEXT("kin_child_near"):TEXT("kin_adult_near"));
                if(Count>1.)Plate(0,Tag);
                else HaltTime=0.f;
                HaltTime+=Dt;
                if(HaltTime>.72f)Plate(0,Tag+TEXT("Voice"));
            }
            else HaltTime=0.f;
        }
        if(Close && P->bLeaning && Seconds>7.1f)P->LeanBack();
        if(!Close){Plate(1.89f,TEXT("Listen"));Plate(5.15f,TEXT("Answer"));}
        Plate(10.3f,TEXT("Away"));
    }
    else if(Wait)
    {
        if(G.bBlocked && G.Speed<.001)Trait(TEXT("kin_halted"));
        Plate(1.89f,TEXT("Yield"));Plate(4.294f,TEXT("Continue"));
        if(!bIssued && Seconds>2.764f)
        {
            bIssued=true;
            const FVector Face=FRotator(0.,A.Yaw,0.).Vector();
            const FVector Right=FVector::CrossProduct(FVector::UpVector,Face);
            Stand(A.Ground-Right*193.,(B.Ground-A.Ground+Right*193.).Rotation().Yaw);
        }
    }
    if(Frame>=6)
    {
        if(FParse::Param(FCommandLine::Get(),TEXT("RiverBones")) && A.Body->IsVisible() && B.Body->IsVisible())
        {
            SampleBody(A.Body,Dt,A.Serial);
            SampleBody(B.Body,Dt,B.Serial);
        }
        const double W=A.Link.Weight;
        if(W>.999)
        {
            Trait(TEXT("kin_samples"));
            Trait(TEXT("kin_error_sum"),Error);
            Peak(TEXT("kin_max_cm"),Error);
            if(G.Speed>.7 && A.Link.Pace>40)Trait(TEXT("kin_walk"));
        }
        if(W<.001)Trait(TEXT("kin_separate"));
        Peak(TEXT("kin_spread_cm"),Gap);
        Peak(TEXT("kin_speed_cm"),B.Link.Pace);
        PairCSV+=FString::Printf(TEXT("%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%s,%s,%.5f,%.3f,%.3f,%.3f,%.3f,%.2f,%.2f,%d\n"),
            Frame,Seconds,G.Age,W,Error,Gap,A.Link.Pace,B.Link.Pace,*A.Gesture.ToString(),*B.Gesture.ToString(),G.Speed,DA,DB,
            B.Ground.X,B.Ground.Y,A.Yaw,B.Yaw,int32(G.bBlocked));
    }
    if(Seconds>(Speak?11.9:Wait?5.57:G.Steps.Num()/C->Kin.Hz+1.21))
    {
        Trait(TEXT("kin_laps"),G.Laps);
        Trait(TEXT("kin_linked"),G.Joined);
        Trait(TEXT("kin_yields"),G.Stops);
        const bool CloseOK=!Speak || !Name.Contains(TEXT("Near")) ||
            (Traits.FindRef(TEXT("kin_child_near"))>=3 && Traits.FindRef(TEXT("kin_adult_near"))>=3 && P->LeanWeight<.01f);
        const bool Good=CloseOK && Traits.FindRef(TEXT("kin_samples"))>=7 && Traits.FindRef(TEXT("kin_max_cm"))<1.04 &&
            (Speak ? C->Requests==1 && C->Answers==1 && Traits.Contains(TEXT("kin_first")) && Traits.Contains(TEXT("kin_second")) && C->Listening<.01 :
            Wait ? G.Stops>0 && Traits.FindRef(TEXT("kin_halted"))>=3 && G.Speed>.9 && G.Age>2.1 :
            G.Laps>0 && G.Joined>0 && Traits.FindRef(TEXT("kin_walk"))>=14 && Traits.FindRef(TEXT("kin_separate"))>=45);
        Finish(Good,Good?TEXT("Companions kept their places"):TEXT("Review contact, turns, wait or speech"));
    }
}

void ARiverProbe::MarketGames(float Dt)
{
    auto* F=P->Fair.Get();
    if(!F || !F->bBooth || F->Fans.Num()!=5 || !F->Knot)
    {
        Finish(false,TEXT("Missing toy or player track"));return;
    }
    const bool Abort=Name.Contains(TEXT("Leave"));
    const bool Reset=Name.Contains(TEXT("Reset"));
    const bool Once=Name.Contains(TEXT("Once"));
    const float Enter=Name.Contains(TEXT("Late"))?6.12f:1.64f;
    Seconds+=Dt;
    ++Frame;
    if(Frame==1)
    {
        P->Crowd->bQuiet=true;
        P->Crowd->ClearHearing(0);
        Stand(FVector(-3033.,-321.,.1),-83.f);
    }
    Plate(1.36f,TEXT("Stall"));
    if(!bIssued && Seconds>=Enter)
    {
        bIssued=true;
        if(F->Spot(*P)!=ELaneGame::Wheel || P->Hint().IsEmpty())
        {Finish(false,TEXT("No wheel prompt"));return;}
        P->Use();
        if(P->Mode!=ERunnerMove::Market)
        {Finish(false,TEXT("No wheel action"));return;}
    }
    if(F->Game==ELaneGame::Wheel)
    {
        const double T=P->MoveTime-F->TurnTime;
        const double Local=P->MoveTime-F->Opening;
        if(!Abort && !Reset && !Once && F->Touches<3 && F->Touches>0 && T>.672 && !F->bQueued)
            P->Spring();
        if((Abort || Reset) && !bReady && Local>.988)
        {
            bReady=true;
            if(Reset)P->ResetToQuay();
            else P->Use();
        }
        if(T>=.402 && T<=.596 && !F->bQuitting && P->Mode==ERunnerMove::Market)
        {
            const USkeletalMeshComponent* M=P->GetMesh();
            const FName Hand=TEXT("hand_r");
            const auto Tip=M->GetSocketTransform(Hand);
            const auto& Rig=M->GetSkeletalMeshAsset()->GetRefSkeleton();
            const auto Rest=Rig.GetBoneAbsoluteTransform(M->GetBoneIndex(Hand));
            const FVector Finger=Tip.GetLocation()+
                (Tip.GetRotation()*Rest.GetRotation().Inverse()).RotateVector(FVector(-15.952,-.056,-.004));
            const FVector D=Finger-F->Rim;
            const double Gap=FMath::Abs(FVector2D(FVector2D(D.X,D.Z).Size()-7.75,D.Y).Size()-.75);
            Peak(TEXT("finger_gap_cm"),Gap);
            Trait(TEXT("finger_frames"));
            Peak(TEXT("finger_speed"),F->Rate[0]);
            if(Gap>1.6)UE_LOG(LogTemp,Display,TEXT("BIAN wheel miss %.2f t%.3f delta %s"),Gap,T,*D.ToCompactString());
        }
        const float A=Enter+F->Opening;
        Plate(A-.29f,TEXT("Join"));Plate(A+.339f,TEXT("Reed"));
        Plate(A+.906f,TEXT("Finger"));Plate(A+1.364f,TEXT("Return"));
        Plate(A+1.824f,TEXT("Listen"));Plate(A+2.594f,TEXT("Song"));
        Plate(A+3.238f,TEXT("Pin"));Plate(A+3.82f,TEXT("Flower"));
        Plate(A+4.429f,TEXT("Ribbon"));Plate(A+5.249f,TEXT("Box"));
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverBones")))SampleBody(P->GetMesh(),Dt);
    if(bIssued && Seconds>Enter+.426f && P->Mode==ERunnerMove::Free)
    {
        MarkSeconds+=Dt;
        if(MarkSeconds>.32f)Plate(0,TEXT("After"));
        if(MarkSeconds>1.413f)
        {
            Trait(TEXT("wheel_flicks"),F->Spins);
            Trait(TEXT("wheel_cues"),F->Chimes);
            Trait(TEXT("wheel_knots"),F->Presents);
            Trait(TEXT("wheel_rate"),F->Rate[0]);
            const int32 Expected=(Once || Reset || Abort)?1:3;
            const bool OK=P->Resets==StartResets+(Reset?1:0) && !P->Blocked &&
                F->Spins==Expected && F->Chimes==Expected && F->Presents==(Expected==3?1:0) &&
                F->Game==ELaneGame::None && Traits.FindRef(TEXT("finger_frames"))>=Expected*3 &&
                Traits.FindRef(TEXT("finger_gap_cm"))<1.3 && Traits.FindRef(TEXT("finger_speed"))>6.;
            Finish(OK,OK?TEXT("Turned the toy, regained control"):TEXT("Check rim contact, handover or exit"));
        }
    }
    if(Seconds>Enter+13.91f)Finish(false,TEXT("Toy timeout"));
}
