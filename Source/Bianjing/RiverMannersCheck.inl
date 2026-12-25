    if(Name.Contains(TEXT("TradeTalk")) && Op==TEXT("say"))
    {
        // Isolate a spoken line from navigation and automatic proximity
        // chatter. CounterTalk separately walks up and uses the actual E key.
        auto* C=P->Crowd.Get();
        const int32 Id=int32(Value(2));
        if(!C || Id<FRiverUtterance::First || Id>FRiverUtterance::Last)
        {Finish(false,TEXT("Unknown speaker"));return;}
        const int32 I=C->Locals.IndexOfByPredicate([&](const FResident& R){return R.Serial==Id;});
        if(!C->Locals.IsValidIndex(I)){Finish(false,TEXT("Missing speaker"));return;}
        auto& R=C->Locals[I];
        if(Start)
        {
            Follow();
            C->ClearHearing();
            C->Cooldown=14.f;
            const double Yaw=R.Yaw+Value(4);
            Stand(R.Ground+FRotator(0,Yaw,0).Vector()*Value(5,135.),Yaw+180.);
            Last=P->GetActorLocation();
            Trait(TEXT("placements"));
            return;
        }
        if(MarkSeconds<.55f)return;
        if(P->Mode!=ERunnerMove::Free || FMath::Abs(P->GetActorLocation().Z-R.Ground.Z-92.)>75.)
        {Finish(false,FString::Printf(TEXT("Invalid player footing at B%d"),Id));return;}
        if(int32(Traits.FindRef(TEXT("trade_cues")))==Index)
        {
            if(!R.bLoaded || !R.Motion || !R.Body || !R.Voice || R.Ground.ContainsNaN())
            {Finish(false,TEXT("All voices and bodies must load"));return;}
            C->Call(I,P,true);
            C->Listen(P);
            Trait(TEXT("trade_cues"));
            return;
        }
        const float T=C->Clock-R.LastCall;
        if(T>Value(3) && T-Dt<=Value(3) && Label!=TEXT("-"))
        {
            if(!GUsingNullRHI)
            {
                if(C->Conversant!=I || C->Listening<.84f)
                {Finish(false,FString::Printf(TEXT("No conversation lens at B%d"),Id));return;}
                Trait(TEXT("trade_portraits"));
            }
            Snap(Label);
        }
        if(Id==243)
        {
            if(T>1.85f && T-Dt<=1.85f)Snap(TEXT("Broad"));
            if(T>2.81f && T-Dt<=2.81f)Snap(TEXT("Thin"));
        }
        if(Id==266)
        {
            if(T>.82f && T-Dt<=.82f)Snap(TEXT("Facing"));
            if(T>2.72f && T-Dt<=2.72f)Snap(TEXT("Custom"));
        }
        if(TreadLog.IsEmpty())
            TreadLog.Add(TEXT("id,frame,time,hand,weight,bend,tx,ty,tz,sx,sy,sz,ex,ey,ez,wx,wy,wz,px,py,pz,qx,qy,qz,vx,vy,vz"));
        const auto* Mesh=R.Body;
        const auto& Rest=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
        const auto& Cue=R.Motion->Reply;
        for(int Hand:{0,1})
        {
            const FName Bone=Hand?TEXT("hand_r"):TEXT("hand_l");
            const FName Sleeve=Hand?TEXT("lowerarm_r"):TEXT("lowerarm_l");
            const FName Upper=Hand?TEXT("upperarm_r"):TEXT("upperarm_l");
            const auto L=Mesh->GetSocketTransform(Bone,RTS_Component);
            const auto A=Mesh->GetSocketTransform(Upper,RTS_Component);
            const auto B=Mesh->GetSocketTransform(Sleeve,RTS_Component);
            const int32 H=Mesh->GetBoneIndex(Bone);
            if(H<0 || Mesh->GetBoneIndex(Sleeve)<0 || Mesh->GetBoneIndex(Upper)<0 || !A.IsValid() || !B.IsValid() || !L.IsValid())
            {Finish(false,TEXT("Invalid street bones"));return;}
            const auto Q=L.GetRotation()*Rest.GetBoneAbsoluteTransform(H).GetRotation().Inverse();
            const auto Crook=A.GetRotation()*Rest.GetBoneAbsoluteTransform(Mesh->GetBoneIndex(Upper)).GetRotation().Inverse();
            const auto Bend=FMath::RadiansToDegrees((B.GetRotation().Inverse()*L.GetRotation()).AngularDistance(Rest.GetRefBonePose()[H].GetRotation()));
            FString Row=FString::Printf(TEXT("%d,%llu,%.5f,%d,%.5f,%.3f"),Id,
                static_cast<unsigned long long>(GFrameCounter),T,Hand,Cue.Envelope,Bend);
            for(const FVector& V:{Crook.RotateVector(-FVector::RightVector),A.GetLocation(),B.GetLocation(),L.GetLocation(),
                L.GetLocation()+Q.RotateVector(FRiverContact::BowlPad(Hand)),Q.RotateVector(-FVector::UpVector),
                Q.RotateVector(FVector::ForwardVector*(Hand?-1.:1.))})
                Row+=FString::Printf(TEXT(",%.4f,%.4f,%.4f"),V.X,V.Y,V.Z);
            TreadLog.Add(MoveTemp(Row));
        }
        if(!GUsingNullRHI && Cue.Envelope>=.98f && C->Listening>.95f && C->Conversant==I)
        {
            int32 ViewX=0,ViewY=0;
            PC->GetViewportSize(ViewX,ViewY);
            if(ViewX>0 && ViewY>0)
            {
                FVector2D Eye,Cap;
                if(!PC->ProjectWorldLocationToScreen(R.EyesWorld(),Eye) ||
                   !PC->ProjectWorldLocationToScreen(R.EyesWorld()+FVector(0.,0.,17.5*R.Height),Cap))
                {Finish(false,TEXT("Speaker turned behind the lens"));return;}
                Trait(TEXT("trade_frames"));
                Peak(TEXT("high_eye"),1.-Eye.Y/ViewY);
                Peak(TEXT("low_eye"),Eye.Y/ViewY);
                Peak(TEXT("high_cap"),1.-Cap.Y/ViewY);
                if(Cap.Y<0.f || Eye.X<.05*ViewX || Eye.X>.95*ViewX)
                    Trait(TEXT("trade_trimmed"));
                if((int32(T*10)%2)==0 && int32(T*10)!=int32((T-Dt)*10))
                {
                    FVector2D Left,Right;
                    PC->ProjectWorldLocationToScreen(Mesh->GetSocketLocation(TEXT("hand_l")),Left);
                    PC->ProjectWorldLocationToScreen(Mesh->GetSocketLocation(TEXT("hand_r")),Right);
                    UE_LOG(LogTemp,Display,TEXT("BIAN trade lens %d %.3f %.4f %.4f %.4f %.4f %.4f %.4f %.4f"),
                        Id,T,Eye.X/ViewX,Eye.Y/ViewY,Cap.Y/ViewY,Left.X/ViewX,Left.Y/ViewY,Right.X/ViewX,Right.Y/ViewY);
                }
            }
        }
        if(T>.59f && R.SpeakLeft>.51f && (Cue.Speaker!=Id || Cue.Envelope<.99f || C->Current!=I))
        {Finish(false,FString::Printf(TEXT("Missing gestures for %d"),Id));return;}
        if(MarkSeconds>10.f){Finish(false,TEXT("Unfinished sentence"));return;}
        if(R.SpeakLeft<=-.19f)
        {
            if(Index+1==DawnOrder.Num() && !FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("VoiceHands.csv")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            {Finish(false,TEXT("No arms log"));return;}
            MarkSeconds=0.f;TestCount=++Index;
        }
        return;
    }
