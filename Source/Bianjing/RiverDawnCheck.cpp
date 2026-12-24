#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "InputKeyEventArgs.h"
#include "RiverTraverse.h"
#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"

#if !UE_BUILD_SHIPPING
// Test room only. Values are metres on disk. A walk never repositions the
// capsule between marks. Survey cameras and their cuts are explicitly named.
void ARiverProbe::DawnWalk(float Dt)
{
    if(Frame==1)
    {
        if(!FFileHelper::LoadFileToStringArray(DawnOrder,*(RootFolder/TEXT("Walk.txt"))) ||
            DawnOrder.IsEmpty() || DawnOrder.Num()>2048)
        {Finish(false,TEXT("No district walk"));return;}
        Last=P->GetActorLocation();
        UE_LOG(LogTemp,Display,TEXT("BIAN dawn begin %d"),DawnOrder.Num());
    }
    if(Index>=DawnOrder.Num())
    {Finish(true,TEXT("District record complete"));return;}
    TArray<FString> Line;
    DawnOrder[Index].ParseIntoArrayWS(Line);
    if(Line.Num()<2){Finish(false,TEXT("Invalid walk row"));return;}
    const auto& Op=Line[0];
    const auto& Label=Line[1];
    for(const TCHAR C:Label)
        if(!FChar::IsAlnum(C) && C!='_' && C!='-')
        {Finish(false,TEXT("Invalid image label"));return;}
    auto Value=[&](int32 I,double Default=0.){return Line.IsValidIndex(I)?FCString::Atod(*Line[I]):Default;};
    auto At=[&](int32 I){return FVector(Value(I),Value(I+1),Value(I+2))*100.;};
    auto* PC=CastChecked<APlayerController>(P->GetController());
    auto* Body=P->GetCharacterMovement();
    const FVector Pos=P->GetActorLocation();
    const FVector Foot=Pos-FVector(0.,0.,92.15);
    const bool Start=MarkSeconds<=0;
    if(Start)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN dawn %.3f #%d %s at %s mode %d"),Seconds,Index,*DawnOrder[Index],*Foot.ToString(),int32(P->Mode));
        if(!GUsingNullRHI && !FParse::Param(FCommandLine::Get(),TEXT("RiverTake")))
            CheckPictureSubject();
    }
    Distance+=FVector::Dist2D(Pos,Last);
    Last=Pos;
    MarkSeconds+=Dt;
    auto Next=[&](){
        if(Label!=TEXT("-"))Snap(Label);
        MarkSeconds=0.f;TestCount=++Index;
    };
    auto Follow=[&](){
        if(Inspection)
        {
            PC->SetViewTarget(P);PC->bAutoManageActiveCameraTarget=true;
            Inspection->Destroy(); Inspection=nullptr;
        }
    };
    if(Op==TEXT("place"))
    {
        Follow();P->StrideOff();P->StrollOff();Stand(At(2),Value(5));
        PC->SetControlRotation(FRotator(Value(6,-11.),Value(5),0.));
        Last=P->GetActorLocation();Trait(TEXT("placements"));Next();return;
    }
    if(Op==TEXT("paddle") || Op==TEXT("shore"))
    {
        Follow();P->StrideOff();P->StrollOff();
        if(!P->Traverse){Finish(false,TEXT("No traversal driver"));return;}
        const bool Swimming=P->Mode==ERunnerMove::Swim;
        const bool OnShore=P->Mode==ERunnerMove::Free && Body->IsMovingOnGround();
        if(Swimming)Trait(TEXT("water_time"),Dt);
        if(P->Mode==ERunnerMove::Climb)Trait(TEXT("climb_time"),Dt);
        const auto Delta=At(2)-Foot;
        const float Gap=Delta.Size2D();
        if(Gap<100.*Value(5,.55) && ((Op==TEXT("paddle") && Swimming) ||
            (Op==TEXT("shore") && OnShore && FMath::Abs(Delta.Z)<35.)))
        {
            Trait(Swimming?TEXT("wet_marks"):TEXT("dry_marks"));
            P->Traverse->Stick=FVector2D::ZeroVector;Next();return;
        }
        if(MarkSeconds>Value(6,17.))
        {
            Snap(TEXT("Obstruction"));
            UE_LOG(LogTemp,Error,TEXT("BIAN blocked %d %s foot %s : %d bank %d grip %d"),Index,*Label,*Foot.ToString(),int32(P->Mode),P->Traverse->bBank,P->Traverse->bGrip);
            Finish(false,TEXT("Did not cross water"));return;
        }
        const FVector Dir=Delta.GetSafeNormal2D();
        PC->SetControlRotation(FRotator(Value(7,-11.),Dir.Rotation().Yaw,0.));
        P->Traverse->Stick=FVector2D(1.,0.);
        if(P->Mode==ERunnerMove::Free)P->AddMovementInput(Dir,.82f,true);
        return;
    }
    if(Op==TEXT("crossings"))
    {
        if(Traits.FindRef(TEXT("on_foot"))!=Value(2) || Traits.FindRef(TEXT("cross_miss")))
        {Finish(false,TEXT("Check traversal of fitted roofs"));return;}
        Next();return;
    }
    if(Op==TEXT("go") || Op==TEXT("run") || Op==TEXT("slow"))
    {
        Follow();
        const FVector Delta=At(2)-Foot;
        const double Gap=Delta.Size2D();
        const bool Survey=Line.Num()>11;
        const auto& Floor=Body->CurrentFloor.HitResult;
        auto* Piece=Survey?Cast<UStaticMeshComponent>(Floor.GetComponent()):nullptr;
        const UStaticMesh* Hull=Piece?Piece->GetStaticMesh():nullptr;
        if(Survey && FParse::Param(FCommandLine::Get(),TEXT("RiverTilesTrace")))
            UE_LOG(LogTemp,Display,TEXT("BIAN trail %d %.3f %.2f %.2f %.2f %.2f %.2f %d %.3f %s"),
                Index,MarkSeconds,Foot.X,Foot.Y,Foot.Z,Body->Velocity.Size2D(),Body->Velocity.Z,
                int32(Body->MovementMode),Floor.ImpactNormal.Z,*GetNameSafe(Hull));
        if((!Survey || (Hull && Hull->GetName()==FString(TEXT("SM_Pitch"))+Line[11])) && Gap<Value(5,.34)*100. && FMath::Abs(Delta.Z)<Value(6,.24)*100. &&
           (Body->IsMovingOnGround() || Value(10)>0.))
        {
            Trait(TEXT("on_foot"));Next();return;
        }
        if(MarkSeconds>Value(7,15.))
        {
            // Every survey leg begins from a new standing start. Finish the
            // remaining plots for diagnostics, then fail the survey as a unit.
            if(Survey)
            {
                UE_LOG(LogTemp,Warning,TEXT("BIAN miss %d %s foot %s toward %s on %s"),Index,*Line[11],
                    *Foot.ToString(),*At(2).ToString(),*GetNameSafe(Hull));
                Trait(TEXT("cross_miss"));Next();return;
            }
            Snap(TEXT("Obstruction"));
            UE_LOG(LogTemp,Error,TEXT("BIAN blocked %d %s foot %s toward %s"),Index,*Label,*Foot.ToString(),*At(2).ToString());
            Finish(false,TEXT("Walk did not reach its mark"));return;
        }
        if(Op==TEXT("run"))P->StrideOn();else P->StrideOff();
        if(Op==TEXT("slow"))P->StrollOn();else P->StrollOff();
        const FVector Dir=Delta.GetSafeNormal2D();
        const FRotator Aim(Value(8,-11.),Value(9,Dir.Rotation().Yaw),0.);
        PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Aim,Dt,5.2f));
        if(Gap>5.)P->AddMovementInput(Dir,1.f,true);
        return;
    }
    if(Op==TEXT("view") || Op==TEXT("travel"))
    {
        const bool Moving=Op==TEXT("travel");
        const double Length=Value(9,.42);
        const double T=FMath::Clamp(MarkSeconds/FMath::Max(.001,Length),0.,1.);
        const double U=Moving ? T*T*(3.-2.*T):0.;
        Scope(FMath::Lerp(At(2),At(10),U),FMath::Lerp(At(5),At(13),U),FMath::Lerp(Value(8,62.),Value(16,62.),U));
        if(MarkSeconds+.00001>=Length)Next();
        return;
    }
    if(Op==TEXT("wait") || Op==TEXT("look"))
    {
        if(Op==TEXT("look"))
        {
            Follow();
            const FRotator Aim(Value(4,-11.),Value(3),0.);
            PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Aim,Dt,Value(5,4.)));
        }
        if(MarkSeconds+.00001>=Value(2,.45))Next();
        return;
    }
    if(Op==TEXT("pitch"))
    {
        const FVector Mark=At(2),Up(0.,0.,Value(6,1.36)*100.);
        FCollisionQueryParams Params(SCENE_QUERY_STAT(BianTileGauge),false,P);
        FHitResult H;
        const bool Hit=GetWorld()->LineTraceSingleByChannel(H,Mark+Up,Mark-Up,ECC_Pawn,Params);
        auto* Block=Hit?Cast<UStaticMeshComponent>(H.GetComponent()):nullptr;
        const UStaticMesh* Pitch=Block?Block->GetStaticMesh():nullptr;
        const double Error=Hit?FMath::Abs(H.ImpactPoint.Z-Mark.Z):Up.Z;
        const bool Model=Pitch && Line.IsValidIndex(5) && Pitch->GetName()==(FString(TEXT("SM_Pitch"))+Line[5]);
        Trait(TEXT("tile_checks"));
        if(!Hit || !Model || Error>Value(7,.069)*100.)
        {
            Trait(TEXT("tile_misses"));
            if(Traits.FindRef(TEXT("tile_misses"))<=36)
                UE_LOG(LogTemp,Warning,TEXT("BIAN pitch miss %d at %s got %s %s wanted %s"),Index,*Mark.ToString(),
                    *H.ImpactPoint.ToString(),*GetNameSafe(Pitch),*Line.Last());
        }
        if(Model)Peak(TEXT("tile_error_cm"),Error);
        if(Hit && H.ImpactNormal.Z<.06)Trait(TEXT("tile_verticals"));
        Next();return;
    }
    if(Op==TEXT("gauge"))
    {
        if(Traits.FindRef(TEXT("tile_checks"))<Value(2,1.) || Traits.FindRef(TEXT("tile_misses")) ||
           Traits.FindRef(TEXT("tile_verticals")))
        {Finish(false,TEXT("Check sloping contact surfaces"));return;}
        Next();return;
    }
    if(Line.Num()<3 && (Op==TEXT("key") || Op==TEXT("souvenir") || Op==TEXT("inspect")))
    {Finish(false,TEXT("Missing control or article name"));return;}
    if(Op==TEXT("key"))
    {
        const FKey Key{FName(*Line[2])};
        if(!Key.IsValid()){Finish(false,TEXT("Invalid control"));return;}
        P->EnableInput(PC);
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
        Next();return;
    }
    if(Op==TEXT("souvenir") || Op==TEXT("inspect"))
    {
        if(!P->Eaves || !P->Eaves->Journal.bIsolated)
        {Finish(false,TEXT("Need a rehearsal satchel"));return;}
        const auto& Bag=P->Eaves->Journal;
        if(Op==TEXT("inspect"))
        {
            if(!Bag.bMenu || !Bag.Selected() || Bag.Selected()->Key!=Line[2])
            {Finish(false,TEXT("Unexpected cabinet item"));return;}
        }
        else if(Bag.Satchel.Contains(Line[2])!=(Value(3,1.)>0.))
        {Finish(false,TEXT("Wrong gift at landing"));return;}
        Trait(TEXT("satchel_checks"));Next();return;
    }
    if(Op==TEXT("spin"))
    {
        if(!P->Eaves || !P->Eaves->Journal.bMenu)
        {Finish(false,TEXT("Nothing on display"));return;}
        const double Duration=FMath::Max(Value(2,1.),.01);
        auto Ease=[&](double Elapsed){
            const double T=FMath::Clamp(Elapsed/Duration,0.,1.);
            return T*T*(3.-2.*T);
        };
        auto& Bag=P->Eaves->Journal;
        const double U=Ease(MarkSeconds)-Ease(MarkSeconds-Dt);
        Bag.Revolve(Value(3)*U,Value(4)*U,FMath::Pow(Value(5,1.),U));
        if(MarkSeconds+.00001>=Duration)Next();
        return;
    }
    if(Op==TEXT("mode"))
    {
        if(int32(P->Mode)!=int32(Value(2))){Finish(false,TEXT("Unexpected player mode"));return;}
        Trait(TEXT("mode_checks"));Next();return;
    }
    if(Op==TEXT("use"))P->Use();
    else if(Op==TEXT("strike"))P->PointAt();
    else if(Op==TEXT("hour"))P->ChangeHour();
    else if(Op==TEXT("home"))Follow();
    else if(Op==TEXT("spring"))P->Spring();
    else if(Op==TEXT("release"))P->Unpress();
    else if(Op==TEXT("map"))P->ShowMap();
    else if(Op==TEXT("one"))P->ResponseOne();
    else if(Op==TEXT("two"))P->ResponseTwo();
    else if(Op==TEXT("three"))P->ResponseThree();
    else if(Op==TEXT("exit"))P->Leave();
    else if(Op==TEXT("lean"))P->LeanIn();
    else if(Op==TEXT("back"))P->LeanBack();
    else {Finish(false,TEXT("Unknown operation"));return;}
    Next();
}
#endif
