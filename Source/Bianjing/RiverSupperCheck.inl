    if(Name.Contains(TEXT("Counter")) || Name.Contains(TEXT("Fare")) || Op==TEXT("testfolio"))
    {
        using FMeal=FRiverSupper;
        if(!P->Fair || !P->Fair->Supper || !P->Eaves || !P->Eaves->Journal.bIsolated)
        {Finish(false,TEXT("Incomplete counters or unisolated pockets"));return;}
        const FMeal& S=*P->Fair->Supper;
        const auto& J=P->Eaves->Journal;
        const auto* Rig=P->GetMesh();
        const auto* Motion=Cast<URiverMotion>(Rig->GetAnimInstance());
        if(!Motion){Finish(false,TEXT("No hands to work with"));return;}
        auto Fail=[&](const FString& Why)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN counter issue %s place=%d step=%d t=%.3f hint=%s person=%s"),
                *Why,int32(S.At),int32(S.Step),S.T,*P->Hint(),P->Crowd?*P->Crowd->LastConversation:TEXT("-"));
            Snap(TEXT("AtIssue"));
            if(!TreadLog.IsEmpty())
                FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Hands.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            Finish(false,Why);
        };
        if(Op==TEXT("souvenir") && Line.Num()>=3 && J.Satchel.Contains(Line[2])!=(Value(3,1.)>0.))
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN counter gift id=%s known=%d expected=%.2f ready=%d got=%d items=%d awards=%d done=%d/%d/%d"),
                *Line[2],J.Find(Line[2])!=nullptr,Value(3,1.),J.bReady,J.Satchel.Contains(Line[2]),J.Ware.Num(),
                S.Awards,S.Finished[0],S.Finished[1],S.Finished[2]);
            Fail(TEXT("Unexpected contents in satchel"));return;
        }
        if(S.Active())
        {
            if(S.At==FMeal::Medicine && S.Step==FMeal::Shift)Trait(TEXT("transfer_frames"));
            if(S.At==FMeal::Wheat && S.Step==FMeal::Pulling)Trait(TEXT("pull_frames"));
            if(S.At==FMeal::Inn && S.Step==FMeal::Tipping)Trait(TEXT("pour_frames"));
            if(TreadLog.IsEmpty())
                TreadLog.Add(TEXT("frame,shop,phase,time,segment,hand,weight,held,goal,pad,hinge,thumb,palm,sx,sy,sz,ex,ey,ez,wx,wy,wz,px,py,pz,tx,ty,tz"));
            const auto& Rest=Rig->GetSkeletalMeshAsset()->GetRefSkeleton();
            for(int I:{0,1})
            {
                const auto& M=Motion->Hands[I];
                if(M.Weight<.38f || !M.bAim || !M.bArc)continue;
                const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                const auto L=Rig->GetSocketTransform(Bone,RTS_Component);
                const auto Bind=Rest.GetBoneAbsoluteTransform(Rig->GetBoneIndex(Bone)).GetRotation().Inverse();
                const auto a=Rig->GetSocketTransform(I?TEXT("upperarm_r"):TEXT("upperarm_l"),RTS_Component).GetLocation();
                const auto b=Rig->GetSocketTransform(I?TEXT("lowerarm_r"):TEXT("lowerarm_l"),RTS_Component).GetLocation();
                const auto c=L.GetLocation();
                const auto pad=L.TransformPosition(Bind.RotateVector(M.Pad));
                const auto goal=M.Target+M.Attitude.RotateVector(M.Pad);
                const auto actual=Rig->GetComponentTransform().InverseTransformPosition(S.World(S.Touch(I)));
                const double thumb=L.TransformVectorNoScale(Bind.RotateVector(FVector::RightVector)).Z;
                const double palm=L.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector)).X*(I?1.:-1.);
                const double Bend=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((b-a).GetSafeNormal().Dot((c-b).GetSafeNormal()),-1.,1.)));
                const double Miss=FVector::Dist(goal,pad);
                if(!FMath::IsFinite(Miss) || !FMath::IsFinite(Bend) || a.ContainsNaN() || b.ContainsNaN() || c.ContainsNaN())
                {Fail(TEXT("Invalid counter joint"));return;}
                if(M.Weight>=.9999f)
                {
                    Trait(TEXT("counter_palms"));
                    Peak(TEXT("counter_error"),Miss);
                    Peak(TEXT("counter_bend"),Bend);
                    if(palm<-.01 || thumb<-.17)Trait(TEXT("counter_wrong"));
                }
                FString Record=FString::Printf(TEXT("%llu,%d,%d,%.4f,%.4f,%d,%.4f,%.3f,%.3f,%.3f,%.2f,%.4f,%.4f"),
                    static_cast<unsigned long long>(GFrameCounter),int(S.At),int(S.Step),S.T,S.Since(),I,
                    M.Weight,S.At==FMeal::Medicine?S.Tilt:S.At==FMeal::Wheat?S.Draw:S.Fill,
                    FVector::Dist(actual,goal),Miss,Bend,thumb,palm);
                for(const FVector& V:{a,b,c,pad,actual})Record+=FString::Printf(TEXT(",%.3f,%.3f,%.3f"),V.X,V.Y,V.Z);
                TreadLog.Add(MoveTemp(Record));
            }
        }

        auto Button=[&](FKey K,EInputEvent Event)
        {
            P->EnableInput(PC);
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Event,Event==IE_Pressed?1.f:0.f));
        };
        if(Op==TEXT("hold") || Op==TEXT("lift"))
        {
            if(!S.Active() || (Op==TEXT("hold") && S.Step!=FMeal::Ready))
            {Fail(TEXT("Not ready to take hold"));return;}
            Button(EKeys::SpaceBar,Op==TEXT("hold")?IE_Pressed:IE_Released);
            Next();return;
        }
        if(Op==TEXT("counter"))
        {
            if(S.Find(*P)!=int(Value(2)) || P->Fair->Spot(*P)!=ELaneGame::Supper)
            {Fail(TEXT("Counter out of reach"));return;}
            Button(EKeys::E,IE_Pressed);Button(EKeys::E,IE_Released);
            Next();return;
        }
        if(Op==TEXT("step"))
        {
            if(S.At!=int(Value(2)) || S.Step!=int(Value(3)) ||
               (S.At==FMeal::Medicine && Line.IsValidIndex(4) && S.Load!=int(Value(4))))
            {Fail(TEXT("Unexpected work in progress"));return;}
            Next();return;
        }
        if(Op==TEXT("enquire"))
        {
            if(!P->Crowd || Line.Num()!=3 || P->Crowd->LastConversation!=Line[2] ||
               P->Mode!=ERunnerMove::Free || S.Active())
            {Fail(TEXT("The counter intercepted an enquiry"));return;}
            Trait(TEXT("counter_chats"));
            Next();return;
        }
        if(Op==TEXT("study"))
        {
            if(!J.bMenu || !J.Selected() || (!GUsingNullRHI && J.Profile!=J.Selected()->Key) || !J.bStudy || J.bAlign ||
               J.Fold<.999 || !J.Riddle() || J.Page!=(J.Selected()->Kind+1))
            {Fail(TEXT("Inset is missing"));return;}
            Trait(TEXT("counter_turns"));Next();return;
        }
        if(Op==TEXT("repocket") || Op==TEXT("testfolio"))
        {
            const auto Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"));
            if(J.bWritable || !J.Path.IsEmpty() || !FPaths::IsUnderDirectory(RootFolder,Dir))
            {Fail(TEXT("Unsafe practice folio"));return;}
            auto& Writer=P->Eaves->Journal;
            FRiverJournal Read;
            const bool Cabinet=Op==TEXT("repocket");
            Read.Path=RootFolder/FString::Printf(TEXT("%s%03d.json"),Cabinet?TEXT("Counter"):TEXT("Voyage"),Index);
            if(FPaths::FileExists(Read.Path)){Fail(TEXT("Practice folio exists"));return;}
            Writer.Path=Read.Path;Writer.bWritable=true;Writer.Persist();
            const bool Saved=Writer.bWritable;
            Writer.bWritable=false;
            Writer.Path.Reset();
            Read.Ware=J.Ware;
            Read.Tales=J.Tales;
            if(!Saved || !Read.Restore() || Read.Change!=J.Change || Read.Dress!=J.Dress ||
               Read.Blade!=J.Blade || Read.Charm!=J.Charm || Read.Satchel.Num()!=J.Satchel.Num() ||
               (Cabinet && River::Penny::Next(Read.Satchel)!=int(Value(2))))
            {Fail(TEXT("Lost the thread at a counter"));return;}
            for(const auto& Item:J.Satchel)
                if(!Read.Satchel.Contains(Item)){Fail(TEXT("Lost a counter gift"));return;}
            Trait(Cabinet?TEXT("counter_reloads"):TEXT("folio_checks"));Next();return;
        }
        if(Op==TEXT("fare"))
        {
            if(S.Active() || J.bMenu || S.Finished[0]!=int(Value(2)) || S.Finished[1]!=int(Value(3)) ||
                S.Finished[2]!=int(Value(4)) || S.Awards!=int(Value(5)) || S.Quits!=int(Value(6)))
            {Fail(TEXT("Incorrect counter ledger"));return;}
            Peak(TEXT("counter_gifts"),S.Awards);
            Peak(TEXT("counter_stops"),S.Quits);
            Peak(TEXT("counter_spills"),S.Spills);
            Peak(TEXT("counter_short"),S.Short);
            Peak(TEXT("counter_tips"),S.Unlevel);
            Peak(TEXT("counter_weights"),S.Motions);
            if(TreadLog.Num()<10 || !FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Hands.csv")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            {Fail(TEXT("Missing hand samples"));return;}
            Next();return;
        }
    }
