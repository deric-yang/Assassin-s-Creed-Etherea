    if(Op==TEXT("answer") || Op==TEXT("mark") || Op==TEXT("join") ||
       Op==TEXT("leave") || Op==TEXT("putdown") || Op==TEXT("result"))
    {
        if(!P->Fair || !P->Fair->Troupe || !P->Fair->Troupe->Ready)
        {Finish(false,TEXT("Cannot see the high poles"));return;}
        const auto& D=P->Fair->Troupe->Lesson;
        using FDrum=FRiverTroupe::FGalleryDrum;
        auto Tap=[&](const FKey& K)
        {
            P->EnableInput(PC);
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
        };
        if(MarkSeconds>14.){Finish(false,TEXT("No landing or return"));return;}
        if(Op==TEXT("join"))
        {
            if(P->Mode!=ERunnerMove::Free || !D.CanPlay(*P) || P->Fair->Spot(*P)!=ELaneGame::Answer)
            {Finish(false,TEXT("No drum on the rail"));return;}
            Tap(EKeys::E);Trait(TEXT("took_batons"));Next();return;
        }
        if(Op==TEXT("putdown"))
        {
            if(P->Mode!=ERunnerMove::Free || D.Active)return;
            for(const auto& B:D.Batons)
            {
                if(B.bOut || !B.Mesh || !B.Mesh->GetComponentTransform().Equals(B.Rack,.1))
                {Finish(false,TEXT("Baton left in a hand"));return;}
            }
            Trait(TEXT("returned_batons"));Next();return;
        }
        if(P->Fair->Game!=ELaneGame::Answer || !D.Active || P->Mode!=ERunnerMove::Market)
        {
            if(MarkSeconds<.2f)return;
            Finish(false,TEXT("Failed to take gallery drum"));return;
        }
        if(Op==TEXT("leave"))
        {
            Tap(EKeys::E);
            Trait(TEXT("interrupted_drum"));Next();return;
        }
        if(Op==TEXT("result"))
        {
            if(D.Running() || D.Now-D.Landing[3]<1.54f)return;
            if(D.Correct!=int32(Value(2)) || D.Perfect!=int32(Value(3)) ||
               D.Heard!=int32(Value(4)) || int32(D.Gift)!=int32(Value(5)))
            {
                Finish(false,FString::Printf(TEXT("Scores %d clean %d sounds %d gift %d"),
                    D.Correct,D.Perfect,D.Heard,int32(D.Gift)));return;
            }
            Trait(TEXT("drum_rounds"));
            Trait(TEXT("drum_answers"),D.Correct);Trait(TEXT("baton_sounds"),D.Heard);
            Trait(TEXT("prize_drums"),D.Gift?1:0);
            Peak(TEXT("best_streak"),D.Best);
            Next();return;
        }
        const int32 Turn=int32(Value(2));
        if(Turn<0 || Turn>=FDrum::Passes){Finish(false,TEXT("Wrong count"));return;}
        const double Gap=D.Now-D.Landing[Turn];
        if(Gap<Value(3))return;
        if(Gap-Value(3)>.15){Finish(false,TEXT("Missed test beat"));return;}
        if(Op==TEXT("answer"))
        {
            if(D.Front!=Turn || !D.Running()){Finish(false,TEXT("Drum skipped a landing"));return;}
            for(const auto& B:D.Batons)if(!B.bOut || !B.Mesh || B.Mesh->GetAttachParent()!=P->GetMesh())
            {Finish(false,TEXT("No grip on guest batons"));return;}
            Tap(Value(4)>0?EKeys::Gamepad_FaceButton_Bottom:EKeys::SpaceBar);
            Trait(TEXT("baton_keys"));
        }
        else if(Line.Num()>4)
        {
            const auto Expected=Line[4]==TEXT("early")?FDrum::Early:Line[4]==TEXT("late")?FDrum::Late:
                Line[4]==TEXT("silent")?FDrum::Silent:Line[4]==TEXT("clean")?FDrum::Clean:FDrum::Good;
            if(D.Marks[Turn]!=Expected){Finish(false,TEXT("Wrong timing feedback"));return;}
            const double Slip=D.React-D.Landing[Turn];
            if(Slip<-.002 || Slip>Dt+.006)
            {Finish(false,TEXT("Beat detached from moving rear performer"));return;}
            Peak(TEXT("tail_sync_ms"),Slip*1000.);
            Trait(TEXT("checked_beats"));
        }
        Next();return;
    }
