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
            if(N.Service.IsNone())continue;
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
        if(Present!=141 || Seen<Value(3,55.) || Trays<Value(4,2.) || Players!=3)
        {Finish(false,TEXT("Few guests, servers or players within earshot"));return;}
        if(!GUsingNullRHI && (Traits.FindRef(TEXT("cup_miss_cm"))>.31 ||
            Traits.FindRef(TEXT("fan_miss_cm"))>.31 || Traits.FindRef(TEXT("tray_miss_cm"))>.31 ||
            Traits.FindRef(TEXT("tray_radial_cm"))>26.7 || Traits.FindRef(TEXT("tray_inclination"))>7.))
        {Finish(false,TEXT("Grip lost during supper"));return;}
        Next();return;
    }
