    if(Op==TEXT("chamber") || Op==TEXT("craft"))
    {
        const bool Guild=Op==TEXT("craft");
        const FName Artisan=Guild && Line.Num()>3?FName(*Line[3]):NAME_None;
        if(!P->Eaves){Finish(false,TEXT("No house"));return;}
        int32 Bodies=0,Instruments=0,Dressed=0;
        FString Samples;
        for(const auto& N:P->Eaves->People)
        {
            if(Guild?(Artisan.IsNone() || N.Workshop!=Artisan):(!N.bChamber || N.UpperFloor))continue;
            const FName Expected=Guild?N.Workshop:N.Service;
            if(!N.Body || !N.Body->IsVisible() || !N.Motion || !N.Motion->Ready(Expected) ||
               N.Motion->State!=Expected || !N.Motion->Live || N.Missing)
                continue;
            ++Bodies;
            if(N.Vessel && N.Vessel->IsVisible() && N.Vessel->GetStaticMesh())++Instruments;
            for(USceneComponent* Child:N.Body->GetAttachChildren())
            {
                const auto* Cloth=Cast<UProceduralMeshComponent>(Child);
                if(Cloth && Cloth->IsVisible() && Cloth->GetNumSections()==2 &&
                   Cloth->GetMaterial(0) && Cloth->GetMaterial(1))++Dressed;
            }
            if(!GUsingNullRHI && N.Body->WasRecentlyRendered(.087f))
            {
                auto Vector=[](FVector V){return FString::Printf(TEXT(",%.5f,%.5f,%.5f"),V.X,V.Y,V.Z);};
                auto Joint=[&](FName B){return Vector(N.Body->GetSocketTransform(B,RTS_Component).GetLocation());};
                const auto* V=N.Vessel;
                const FTransform Prop=V?V->GetRelativeTransform():FTransform::Identity;
                const FQuat R=Prop.GetRotation();
                FVector Hold=Prop.GetLocation();
                if(V && (Guild || N.Service=="SilkLute"))
                {
                    const FBox Box=V->GetStaticMesh()->GetBoundingBox();
                    Hold=Prop.TransformPosition(FVector(Box.GetCenter().X,Box.GetCenter().Y,Box.Min.Z));
                }
                Samples+=FString::Printf(TEXT("%d,%s,%.7f"),Frame,*N.CueName(),N.Motion->LiveTime)+
                    Joint(TEXT("hand_l"))+Joint(TEXT("hand_r"))+Joint(TEXT("Head"))+
                    Joint(TEXT("foot_l"))+Joint(TEXT("foot_r"))+Joint(TEXT("pelvis"))+Vector(Hold)+
                    FString::Printf(TEXT(",%.7f,%.7f,%.7f,%.7f\n"),R.X,R.Y,R.Z,R.W);
                Trait(Guild?TEXT("live_witness_samples"):TEXT("live_silk_samples"));
            }
        }
        if(!Samples.IsEmpty() && !FFileHelper::SaveStringToFile(Samples,*(RootFolder/TEXT("Cues.csv")),
             FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append))
        {Finish(false,TEXT("Cue sheet write failed"));return;}
        if(Guild)
        {
            if(MarkSeconds<Value(2,2.))return;
            const bool Held=Artisan=="AshCuff" || Artisan=="AshDoor" || Artisan=="AshSkiff";
            if(Bodies!=1 || Instruments!=(Held?1:0))
            {Finish(false,TEXT("Unready mask or case exhibit"));return;}
            Trait(TEXT("witness_checks"));Next();return;
        }
        Peak(TEXT("chamber_guests"),Bodies);
        Peak(TEXT("chamber_hands"),Instruments);
        Peak(TEXT("chamber_costumes"),Dressed);
        if(MarkSeconds<Value(2,2.))return;
        if(Bodies!=10 || Instruments!=5 || Dressed!=9)
        {Finish(false,TEXT("Unready instruments or costumes"));return;}
        Trait(TEXT("chamber_checks"));Next();return;
    }
    if(Op==TEXT("fan"))
    {
        if(!P->Eaves){Finish(false,TEXT("Missing host"));return;}
        const auto& J=P->Eaves->Journal;
        const bool Side=Value(3,0.)>0.;
        if(!J.bMenu || !J.Selected() || J.Selected()->Key!=TEXT("DoubleFan") ||
           J.bTurningOver!=Side || J.Air!=int32(Value(2,INDEX_NONE)) ||
           (!GUsingNullRHI && (!J.Mannequin || J.Profile!=TEXT("DoubleFan"))))
        {Finish(false,TEXT("Wrong face of the song fan"));return;}
        Trait(TEXT("checked_airs"));Next();return;
    }
    if(Op==TEXT("wine"))
    {
        if(!P->Eaves){Finish(false,TEXT("No visitors"));return;}
        int32 Present=0,Seen=0,Cups=0,Trays=0,Players=0;
        for(const auto& N:P->Eaves->People)
        {
            // Banquet jobs use their own service cycle. The masked market
            // assigns a performance to a different job (PearlSong or
            // QuietSeat), and the private rooms have paired checks.
            if(N.Service.IsNone() || N.bChamber || N.Service!=FName(*N.Job))continue;
            ++Present;
            if(N.Missing){Finish(false,TEXT("Absent part in the Five Houses"));return;}
            if(!N.Body || !N.Body->IsVisible())continue;
            if(!N.Motion || !N.Motion->Ready(N.Service) || N.Motion->State!=N.Service ||
               !N.Motion->Live){Finish(false,TEXT("Missing banquet cycle"));return;}
            ++Seen;
            if(N.Service=="Soloist" || N.Service=="Strings")++Players;
            if(N.Service=="Anecdote" || N.Service=="Strings")continue;
            if(N.Service!="Tasting" && !N.Body->GetSkeletalMeshAsset()->GetName().EndsWith(TEXT("MienStem")))
            {Finish(false,TEXT("Open palm on a stem"));return;}
            if(!N.Vessel || !N.Vessel->IsVisible() || !N.Vessel->GetStaticMesh())
            {Finish(false,TEXT("No cup, tray or fan"));return;}
            if(N.Service=="Salute")++Cups;
            if(N.Service=="Tasting")++Trays;
            // Check the world position of each rendered prop against both
            // posed hand sockets. Include low-rate updates at the rear.
            if(GUsingNullRHI || !N.Body->WasRecentlyRendered(.14f))continue;
            const auto Palm=[&](bool Right)
            {
                const FName Bone=Right?"hand_r":"hand_l";
                const auto& Rig=N.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
                const auto Bind=Rig.GetBoneAbsoluteTransform(N.Body->GetBoneIndex(Bone));
                const auto Hand=N.Body->GetSocketTransform(Bone);
                return Hand.TransformPosition(Bind.GetRotation().UnrotateVector(
                    N.Service=="Tasting"?FVector(Right?-8.7:8.7,0.,-3.6):FVector(-9.8,-1.2,.9)));
            };
            const FVector Right=Palm(true);
            const FVector Held=N.Vessel->GetComponentLocation();
            if(N.Service=="Tasting")
            {
                const FVector Left=Palm(false);
                const double Tilt=FMath::Abs(N.Vessel->GetComponentRotation().Pitch);
                Peak(TEXT("tray_inclination"),Tilt);
                Peak(TEXT("tray_bias_cm"),FMath::Abs(FVector::Dist(Left,Held)-FVector::Dist(Right,Held)));
                Peak(TEXT("tray_radial_cm"),FMath::Max(FVector::Dist(Left,Held),FVector::Dist(Right,Held)));
                Peak(TEXT("tray_miss_cm"),FVector::Dist(.5*(Left+Right)+FVector(0.,0.,.87*N.Size),Held));
                Trait(TEXT("tray_samples"));
            }
            else if(N.Service=="Soloist")
            {
                Peak(TEXT("fan_miss_cm"),FVector::Dist(Right,Held));
                Trait(TEXT("fan_samples"));
            }
            else
            {
                Peak(TEXT("cup_miss_cm"),FVector::Dist(Right,Held));
                Trait(TEXT("cup_samples"));
            }
        }
        Peak(TEXT("five_houses"),Present);
        Peak(TEXT("wine_attending"),Seen);
        Peak(TEXT("wine_toasts"),Cups);
        Peak(TEXT("wine_servers"),Trays);
        Peak(TEXT("wine_players"),Players);
        if(MarkSeconds<Value(2,2.))return;
        if(Present!=133 || Seen<Value(3,55.) || Trays<Value(4,2.) || Players!=6)
        {Finish(false,TEXT("Few guests, servers or players within earshot"));return;}
        if(!GUsingNullRHI && (Traits.FindRef(TEXT("cup_miss_cm"))>.31 ||
            Traits.FindRef(TEXT("fan_miss_cm"))>.31 || Traits.FindRef(TEXT("tray_miss_cm"))>.31 ||
            Traits.FindRef(TEXT("tray_radial_cm"))>26.7 || Traits.FindRef(TEXT("tray_inclination"))>7.))
        {Finish(false,TEXT("Grip lost during supper"));return;}
        Next();return;
    }
