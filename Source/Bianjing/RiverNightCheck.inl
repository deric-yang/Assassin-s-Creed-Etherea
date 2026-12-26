    if(Op==TEXT("barrier") || Op==TEXT("mask") || Op==TEXT("masked"))
    {
        const auto* D=URiverDistrict::Near(*P);
        if(!D || D->Faults>0){Finish(false,TEXT("Well unavailable"));return;}
        if(Op==TEXT("barrier"))
        {
            if(D->Cover>=0 || Foot.Y<172.){Finish(false,TEXT("No check on bare face"));return;}
            if(MarkSeconds<1.26f){P->AddMovementInput(FVector(0.,-1.,0.),1.f,true);return;}
            if(Foot.Y>282.){Finish(false,TEXT("No contact at well"));return;}
            Trait(TEXT("blocked_unmasked"));
        }
        else
        {
            if(D->Cover!=int32(Value(2))){Finish(false,TEXT("Wrong mask on hero"));return;}
            auto Count=[&](const USkeletalMeshComponent* BodyPart,FName Mask)
            {
                int32 Total=0;
                if(!BodyPart)return 0;
                for(const USceneComponent* C:BodyPart->GetAttachChildren())
                {
                    const auto* Piece=Cast<UStaticMeshComponent>(C);
                    if(!Piece || !Piece->GetStaticMesh() || C->GetAttachSocketName()!="head" || !Piece->IsVisible())continue;
                    if(Piece->GetStaticMesh()->GetName()==TEXT("SM_")+Mask.ToString())++Total;
                }
                return Total;
            };
            if(!GUsingNullRHI)
            {
                const FName Styles[]={"RushFox","LotusLark","RedDeacon"};
                int32 Worn=0;
                for(auto K:Styles)Worn+=Count(P->GetMesh(),K);
                if((D->Cover>=0 && (Worn!=1 || Count(P->GetMesh(),Styles[D->Cover])!=1)) ||
                   (D->Cover<0 && Worn)){Finish(false,TEXT("Hero face attachment mismatch"));return;}
                if(Op==TEXT("masked"))
                {
                    int32 Active=0;
                    TSet<FName> Modes;
                    for(const auto& N:P->Eaves->People)
                    {
                        if(!N.Body || !N.Body->IsVisible())continue;
                        if(N.Mask.IsNone() || Count(N.Body,N.Mask)!=1)
                        {Finish(false,TEXT("Guest appeared without a mask"));return;}
                        Modes.Add(N.Mask);
                        ++Active;
                    }
                    if(Active<int32(Value(3,12)) || Modes.Num()<int32(Value(4,4)))
                    {
                        if(MarkSeconds<3.f)return;
                        Finish(false,TEXT("Incomplete masked crowd"));return;
                    }
                    Peak(TEXT("visible_costumes"),double(Active));
                    Peak(TEXT("faces"),double(Modes.Num()));
                }
            }
            Trait(TEXT("cover_checks"));
        }
        Next();return;
    }
    if(Op==TEXT("say") || Op==TEXT("own") || Op==TEXT("wallet"))
    {
        auto& H=*P->Eaves;
        auto& J=H.Journal;
        if(Op==TEXT("say") && Line.Num()>=4)
        {
            const FString* Spoke=H.Recital.Lines.Find(H.Speech);
            if(!H.Sites.IsValidIndex(H.Selected) || H.Sites[H.Selected].Tag!=Line[2] || !Spoke ||
               *Spoke!=Line[3] || (Line.Num()>4 && H.Choices.Num()!=int32(Value(4))))
            {
                UE_LOG(LogTemp,Error,TEXT("BIAN wrong visit %d line %s options %d"),H.Selected,
                    Spoke?**Spoke:TEXT("-"),H.Choices.Num());
                Finish(false,TEXT("Unexpected dialogue branch"));return;
            }
            Trait(TEXT("matched_lines"));
        }
        else if(Op==TEXT("own") && Line.Num()>=3)
        {
            if(J.Satchel.Contains(Line[2])!=(Value(3,1.)>0.)){Finish(false,TEXT("Article mismatch"));return;}
            Trait(TEXT("owned_checks"));
        }
        else if(Op==TEXT("wallet"))
        {
            if(J.Change!=int32(Value(2))){Finish(false,TEXT("Purse mismatch"));return;}
            Trait(TEXT("wallet_checks"));
        }
        else {Finish(false,TEXT("Bad visit check"));return;}
        Next();return;
    }
