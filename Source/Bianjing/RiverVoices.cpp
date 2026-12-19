#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Sound/SoundBase.h"

// Fixed listening stations. Test expected pairings independently of the
// generated exchange graph. These cuts must not count as traversal.
void ARiverProbe::ConversationSpots()
{
    P->StrideOff();
    if(P->Crowd)P->Crowd->bQuiet=true;
    Add(14.82,-39.49,0,TEXT("B25"),TEXT("B26/DryRice"));
    Add(14.82,-38.51,0,TEXT("B26"),TEXT("B25/ReelStop"));
    Add(20.19,18.71,0,TEXT("B38"),TEXT("B39/FrontLeaf"));
    Add(21.17,18.71,0,TEXT("B39"),TEXT("B38/SofterInk"));
    Add(34.49,-4.61,0,TEXT("B55"),TEXT("B56/SmallFish"));
    Add(35.51,-4.61,0,TEXT("B56"),TEXT("B55/SaltStand"));
    Add(98.58,-33.93,0,TEXT("B95"),TEXT("B96/SplitReed"));
    Add(99.62,-33.93,0,TEXT("B96"),TEXT("B95/SealedJar"));
    Add(85.73,37.81,0,TEXT("B105"),TEXT("B106/PetalThread"));
    Add(86.67,37.81,0,TEXT("B106"),TEXT("B105/SoupBowl"));
    Add(-51.17,-36.39,5.43,TEXT("B118"),TEXT("B119/PasteBrush"));
    Add(-50.19,-36.39,5.43,TEXT("B119"),TEXT("B118/StillAir"));
    Add(-51.35,46.17,0,TEXT("B136"),TEXT("B135/ClothOrder"));
    Add(-52.33,45.82,0,TEXT("B135"),TEXT("B136/Primary"));
}

void ARiverProbe::Conversations(float Dt)
{
    auto* CastList=P->Crowd.Get();
    if(!CastList || CastList->Duets!=Route.Num() || P->Resets!=StartResets)
    {
        Finish(false,TEXT("Missing exchange graph or invalid floor")); return;
    }
    auto& C=*CastList;
    C.bQuiet=true;
    if(Index==Route.Num())
    {
        int32 Spoken=0;
        for(const auto& N:C.Locals)Spoken+=N.Calls;
        const bool Views=!Name.Contains(TEXT("Near")) || (C.Framed==Route.Num() && WetTaken.Num()==2*Index);
        Finish(Views && C.Answers==Index && Spoken==2*Index && C.Requests==Index && C.Abandoned==0,
            TEXT("Fixed listening stations with player interaction"));
        return;
    }
    const auto& Mark=Route[Index];
    MarkSeconds+=Dt;
    FString Answer,Line;
    Mark.Action.Split(TEXT("/"),&Answer,&Line);
    const auto* First=C.Locals.FindByPredicate([&](const FResident& N){return N.Key==Mark.Label;});
    const auto* Second=C.Locals.FindByPredicate([&](const FResident& N){return N.Key==Answer;});
    if(!First || !Second || MarkSeconds>16 || C.Abandoned>0)
    {
        Finish(false,TEXT("Turn lost at ")+Mark.Label);return;
    }
    if(Frame==0)
    {
        P->GetCharacterMovement()->StopMovementImmediately();
        P->SetActorLocation(Mark.Goal+FVector(0,0,6),false,nullptr,ETeleportType::TeleportPhysics);
        const FRotator Face=((First->Ground+Second->Ground)*.5-Mark.Goal).Rotation();
        P->SetActorRotation(FRotator(0,Face.Yaw,0));
        P->GetController()->SetControlRotation(FRotator(-11.3,Face.Yaw,0));
        Frame=1;
        return;
    }
    if(Frame==1)
    {
        if(MarkSeconds<.79f || !P->GetCharacterMovement()->IsMovingOnGround())return;
        if(!C.Locals.IsValidIndex(C.Nearby) || C.Locals[C.Nearby].Key!=Mark.Label)
        {
            if(MarkSeconds<2.1f)return;
            const FString Heard=C.Locals.IsValidIndex(C.Nearby)?C.Locals[C.Nearby].Key:TEXT("nobody");
            Finish(false,TEXT("Expected ")+Mark.Label+TEXT(", nearest ")+Heard);return;
        }
        P->Use();
        if(!C.WaitingForReply() || C.Requests!=Index+1 || C.LastConversation!=Mark.Label ||
            C.Subtitle!=First->Words || C.Speech->GetSound()!=First->Voice || C.SpeechTime<=0)
        {
            Finish(false,TEXT("Missing first speaker at ")+Mark.Label);return;
        }
        Frame=2;
        HaltTime=0;
        return;
    }
    HaltTime+=Dt;
    if(Name.Contains(TEXT("Near")))
    {
        // Use the real closer-look input. Check both directions in each
        // pair, including the continuing exchange across a change of voice.
        if(Frame==2 && HaltTime>1.126f && !P->bLeaning)P->LeanIn();
        const FString Key=Mark.Label+(Frame==2?TEXT("Near"):TEXT("Return"));
        if(HaltTime>(Frame==2?1.73f:.788f) && !WetTaken.Contains(Key))
        {
            if(C.Listening<.95f || P->LeanWeight<.93f || C.Conversant!=C.Current)
            {
                Finish(false,TEXT("No view for ")+Key);return;
            }
            Snap(Key);WetTaken.Add(Key);
        }
        if(Frame==3 && HaltTime>1.34f && P->bLeaning)P->LeanBack();
    }
    if(Frame==2)
    {
        if(HaltTime>.86f && !bSnapped){Snap(Mark.Label);bSnapped=true;}
        if(C.Answers==Index)return;
        bool Regular=Line==TEXT("Primary");
        USoundBase* Expected=Regular?Second->Voice:C.Replies.FindRef(Line).Get();
        // Check the world-space socket separately from component-space
        // projection. Off-axis scale and the last completed pose can differ.
        if(!Second->Body || !Second->Expression.bLandmarks)
        {
            Finish(false,TEXT("Missing mouth landmark"));return;
        }
        const auto& Face=Second->Expression;
        const auto Head=Second->Body->GetSocketTransform(TEXT("Head"));
        const FVector Offset=Face.HeadBasis.UnrotateVector(Face.Lip+Face.Open*Face.Sent[0]);
        const FVector Reference=Head.GetLocation()+Head.GetRotation().RotateVector(Head.GetScale3D()*Offset);
        const double Error=FVector::Dist(C.Speech->GetComponentLocation(),Reference);
        Peak(TEXT("answer_source_cm"),Error);
        if(C.Answers!=Index+1 || C.LastPair!=Mark.Label+TEXT("/")+Answer ||
           C.WaitingForReply() || !C.Locals.IsValidIndex(C.Current) || C.Locals[C.Current].Key!=Answer ||
           !Expected || C.Speech->GetSound()!=Expected || C.SpeechTime<=0 ||
           C.Subtitle!=(Regular?Second->Words:C.ReplyText.FindRef(Line)) ||
           Error>4.)
        {
            Finish(false,FString::Printf(TEXT("Invalid reply for %s in %s, source error %.3f cm"),*Mark.Label,*C.LastPair,Error));return;
        }
        TSharedPtr<FJsonObject> Turn=MakeShared<FJsonObject>();
        Turn->SetStringField(TEXT("pair"),C.LastPair);
        Turn->SetStringField(TEXT("line"),Line);
        Turn->SetNumberField(TEXT("response_s"),Seconds);
        Turn->SetNumberField(TEXT("delay_s"),HaltTime-First->Voice->GetDuration());
        Turn->SetStringField(TEXT("source_cm"),C.Speech->GetComponentLocation().ToString());
        Visits.Add(MakeShared<FJsonValueObject>(Turn));
        Frame=3;
        HaltTime=0;
        bSnapped=false;
        return;
    }
    if(HaltTime>(Name.Contains(TEXT("Near"))?1.95f:.9f) && !bSnapped){Snap(Mark.Label+TEXT("Answer"));bSnapped=true;}
    if(C.SpeechTime<-.23f)
    {
        MarkSeconds=0; bSnapped=false; Frame=0; ++Index;
    }
}
