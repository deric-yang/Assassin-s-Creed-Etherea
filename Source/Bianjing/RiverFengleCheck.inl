    // Test-only witnesses. All visits and payments go through the regular
    // controller. Check the portrait, costume and live cue on the same frame.
    if(Op==TEXT("escort"))
    {
        // No discovery or bookmark is granted on this route. Exercise the
        // normal threshold, dialogue choices, cancel and arrival instead.
        const int32 Page=int32(Value(2));
        if(!P->Eaves || !P->Eaves->Journal.bIsolated || P->Eaves->Journal.bWritable ||
           P->Bookmark || FRiverScroll::Unveiled(*P)!=0 || P->Eaves->Fengle.Guide!=Page)
        {Finish(false,TEXT("Spoken direction or uncharted profile"));return;}
        if(Page)
        {
            const auto Step=River::Doorway::Follow(Page,Foot*.01,false);
            if(Step.NeedMask || Step.Remaining<1. || Step.Remaining>155. ||
               (Step.Next-Foot*.01).Size2D()<.021)
            {Finish(false,TEXT("No first turn"));return;}
        }
        // Shader work can extend a genuine first visit. Observe the first
        // playable seconds rather than guessing how long the title lasts.
        if(Line.Num()>3 && (P->bTitle || P->Clock<2.12f) && MarkSeconds<66.f)return;
        if(Line.Num()>3 && (P->NoteTime<=0 || !P->Note.Contains(TEXT("不存档")) ||
            FVector::Dist(Foot,FVector(6316.,-13460.,756.))>6. ||
            P->bTitle || !FParse::Param(FCommandLine::Get(),TEXT("RiverNoSave")) ||
            !FParse::Param(FCommandLine::Get(),TEXT("FengleTour"))))
        {Finish(false,TEXT("Wrong preview or starting position"));return;}
        if(Line.Num()>3)
        {
            // Leave all three legacy collectibles in memory even after a
            // trip outside the house. Never borrow the player's files.
            if(!FRiverWish::SavePath().IsEmpty() || !FRiverWish::SavePath(true).IsEmpty() ||
               !FRiverPress::SavePath().IsEmpty() || FRiverPress::ReadKeepsakes()!=0 ||
               !P->Eaves->Journal.Path.IsEmpty())
            {Finish(false,TEXT("Tour opened a persistent collection"));return;}
            FRiverWish TestBook;
            TestBook.OpenBook();
            if(TestBook.ReadMask || TestBook.EchoMask){Finish(false,TEXT("Existing leaves in trial"));return;}
            TestBook.Kind=2;
            TestBook.File();
            TestBook.Reply(2);
            if(!TestBook.HasRead(2) || !TestBook.HasEcho(2) || TestBook.bStored || TestBook.bEchoStored)
            {Finish(false,TEXT("Guest leaves must exist in memory only"));return;}
            Trait(TEXT("guest_ledgers"));
        }
        Trait(TEXT("escorts"));Next();return;
    }
    if(Op==TEXT("house") || Op==TEXT("pose"))
    {
        if(!P->Eaves || Line.Num()<5){Finish(false,TEXT("Unknown house"));return;}
        auto& H=*P->Eaves;
        const bool Samples=Op==TEXT("pose");
        const int32 Id=Samples?H.People.IndexOfByPredicate([&](const FVisitor& A)
            {return A.UpperFloor && A.Service==FName(*Line[2]);}):H.Focal;
        if(!H.People.IsValidIndex(Id)){Finish(false,TEXT("Missing performer"));return;}
        auto& N=H.People[Id];
        const bool Visible=N.Body && N.Body->IsVisible() && !N.Missing && N.UpperFloor &&
            N.bChamber && N.Service==FName(*Line[2]) && N.Motion && N.Motion->Ready(N.Service) &&
            N.Motion->State==N.Service && N.Motion->Live;
        if(!Visible)
        {
            if(MarkSeconds<.73)return;
            Finish(false,TEXT("Missing portrait or motion"));return;
        }
        int32 Sections=0;
        const UStaticMeshComponent* Twin=nullptr;
        for(USceneComponent* Child:N.Body->GetAttachChildren())
        {
            if(auto* Layer=Cast<UProceduralMeshComponent>(Child))
            {
                if(Layer->IsVisible())
                    for(int32 K=0;K<Layer->GetNumSections();++K)
                        if(Layer->GetProcMeshSection(K) && Layer->GetProcMeshSection(K)->ProcVertexBuffer.Num() &&
                            Layer->GetMaterial(K))++Sections;
            }
            else if(const auto* Tool=Cast<UStaticMeshComponent>(Child))
            {
                if(Tool!=N.Vessel && N.Vessel && N.Vessel->GetStaticMesh() &&
                   Tool->GetStaticMesh()==N.Vessel->GetStaticMesh() && Tool->IsVisible())Twin=Tool;
            }
        }
        const int32 Items=int32(N.Vessel && N.Vessel->IsVisible() && N.Vessel->GetStaticMesh())+int32(Twin!=nullptr);
        if(Sections!=int32(Value(3)) || Items!=int32(Value(4)))
        {
            if(MarkSeconds<.47)return;
            UE_LOG(LogTemp,Display,TEXT("BIAN wardrobe %s sections %d props %d"),*N.CueName(),Sections,Items);
            Finish(false,TEXT("Incomplete costume or prop"));return;
        }
        if(!Samples)
        {
            if(!GUsingNullRHI && !N.Body->WasRecentlyRendered(.187f))
            {Finish(false,TEXT("Unseen speaker"));return;}
            if(Line.Num()>5 && (!H.Recital.Reading(Line[5]) || H.Recital.Talker!=Id ||
                H.Recital.Track==INDEX_NONE || H.Recital.Missing!=0))
            {Finish(false,TEXT("Unheard speaker or missing lip track"));return;}
            Trait(TEXT("upper_cast"));
            if(Line.Num()>5)Trait(TEXT("upper_replies"));
            Next();return;
        }
        if(!GUsingNullRHI && N.Body->WasRecentlyRendered(.086f))
        {
            auto XYZ=[](FVector V){return FString::Printf(TEXT(",%.5f,%.5f,%.5f"),V.X,V.Y,V.Z);};
            auto Joint=[&](FName B){return XYZ(N.Body->GetSocketTransform(B,RTS_Component).GetLocation());};
            auto Handle=[&](const UStaticMeshComponent* Tool)
            {
                const FTransform Prop=Tool?Tool->GetRelativeTransform():FTransform::Identity;
                const FQuat Q=Prop.GetRotation();
                return XYZ(Prop.GetLocation())+FString::Printf(TEXT(",%.7f,%.7f,%.7f,%.7f"),Q.X,Q.Y,Q.Z,Q.W);
            };
            auto Wrist=[&](FName B)
            {
                const FQuat Q=N.Body->GetSocketTransform(B,RTS_Component).GetRotation();
                return FString::Printf(TEXT(",%.8f,%.8f,%.8f,%.8f"),Q.X,Q.Y,Q.Z,Q.W);
            };
            const FString Row=FString::Printf(TEXT("%d,%s,%.7f"),Frame,*N.CueName(),N.Motion->LiveTime)+
                Joint("hand_l")+Joint("hand_r")+Joint("Head")+Joint("foot_l")+Joint("foot_r")+Joint("pelvis")+
                Handle(N.Vessel)+Handle(Twin)+Wrist("hand_l")+Wrist("hand_r")+TEXT("\n");
            if(!FFileHelper::SaveStringToFile(Row,*(RootFolder/TEXT("Upper.csv")),
                 FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append))
            {Finish(false,TEXT("Could not save a pose"));return;}
            Trait(TEXT("upper_samples"));
        }
        if(MarkSeconds>=Value(5,2.))Next();
        return;
    }
    if(Op==TEXT("garment"))
    {
        if(!P->Eaves || Line.Num()<3){Finish(false,TEXT("No linen counter"));return;}
        const bool Worn=Value(2)>0.;
        if(Worn!=P->Eaves->Fengle.InLinen())
        {
            if(MarkSeconds<3.f)return;
            Finish(false,TEXT("Wrong clothes"));return;
        }
        if(P->Eaves->Fengle.InWater()){Finish(false,TEXT("Bather left in the water"));return;}
        Trait(TEXT("garments"));Next();return;
    }
    if(Op==TEXT("drum"))
    {
        if(!P->Eaves || Line.Num()<6){Finish(false,TEXT("Unknown drum"));return;}
        const auto& Cue=P->Eaves->Fengle;
        if(Cue.Scene!=FRiverFengle::EScene::Sticks || MarkSeconds>31.f)
        {Finish(false,TEXT("Interrupted lesson"));return;}
        if(!Cue.Curtain() || Cue.Elapsed<Cue.First+float(Value(2)))return;
        if(Cue.Elapsed>Cue.First+float(Value(2))+.111f || Cue.Played!=int32(Value(3)) ||
           Cue.Struck!=int32(Value(4)) || Cue.Perfect!=int32(Value(5)))
        {Finish(false,TEXT("Missed the drummer's contact"));return;}
        Trait(TEXT("beat_checks"));
        Next();return;
    }
    if(Op==TEXT("showtime"))
    {
        if(!P->Eaves || !P->Weather || Line.Num()<4){Finish(false,TEXT("No stage"));return;}
        auto& H=*P->Eaves;
        auto& Play=H.Fengle;
        const int32 Kind=int32(Value(2));
        const float Moment=Value(3);
        if(MarkSeconds>64.f || !H.People.IsValidIndex(H.Focal) || !H.People[H.Focal].UpperFloor)
        {Finish(false,TEXT("Interrupted visit"));return;}
        if(Kind==0)
        {
            if(Play.Scene!=FRiverFengle::EScene::Idle)return;
            if(Play.Hanging() || Play.Curtain() || Play.Shows!=int32(Moment) || Play.Bills!=int32(Value(4)))
            {Finish(false,TEXT("Unsettled bill or interrupted scene"));return;}
            Trait(TEXT("settlements"));
            Next();return;
        }
        if(int32(Play.Scene)!=Kind){Finish(false,TEXT("Wrong or ended scene"));return;}
        if(Play.Elapsed<Moment)return;
        if(!Play.Curtain() || Play.Elapsed>Moment+.136f || Play.Caption().IsEmpty() ||
           (Play.Night() && Play.Elapsed>.43f && ((Play.Elapsed<4.86f)!=P->Weather->bEvening)) ||
           (FApp::CanEverRender() && Play.Hanging()!=Play.Night()) ||
           (Play.Night() && Moment>4.6 && Moment<5.99 && Play.Wick()>.045f) ||
           (Moment>2.5 && (Kind==8 || Play.Bath()) && Play.Steam<.98f) ||
           (FApp::CanEverRender() && Moment>5.f && Play.Bath() && (!Play.InWater() || !Play.InLinen())) ||
           (Moment>4.9 && Kind==7 && Play.Scent<.98f) ||
           (Moment>5.2 && Kind==6 && Play.Scent>.02f) ||
           (Line.Num()>4 && FMath::Abs(Play.Shade()-Value(4))>.04))
        {Finish(false,TEXT("Bad cue, hour, scent, steam or dissolve"));return;}
        if(Play.Verse())
        {
            if(Play.Elapsed<10.f && (!H.Recital.Reading(Play.Last==269?TEXT("D269"):TEXT("D229")) ||
                    H.Recital.Track==INDEX_NONE || H.Recital.Talker!=H.Focal))
            {Finish(false,TEXT("Prologue without its live reader"));return;}
            Trait(TEXT("lyric_checks"));
        }
        Peak(TEXT("new_strokes"),Play.Strokes);
        Trait(TEXT("upper_shots"));
        Next();return;
    }
    if(Op==TEXT("loftbook"))
    {
        // A miniature migration test. Never open or overwrite the player's file.
        if(!P->Eaves){Finish(false,TEXT("Missing register"));return;}
        auto& J=P->Eaves->Journal;
        if(!J.bIsolated || J.bWritable || !J.Path.IsEmpty() || J.Fengle!=int32(Value(2)) ||
            J.Change!=int32(Value(3)) || RootFolder.IsEmpty() || RootFolder.Contains(TEXT("..")))
        {Finish(false,TEXT("Wrong journal, purse or scope"));return;}
        const int32 Flags=J.Fengle,Cash=J.Change;
        const FString Page=RootFolder/FString::Printf(TEXT("Fengle_%04d.json"),Index);
        if(FPaths::FileExists(Page)){Finish(false,TEXT("Unexpected register"));return;}
        J.Path=Page;J.bWritable=true;
        J.Persist();
        const bool Written=J.bWritable;
        J.bWritable=false;
        FString Original;
        TSharedPtr<FJsonObject> Fields;
        bool Good=Written && FFileHelper::LoadFileToString(Original,*Page) &&
            FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Original),Fields) &&
            Fields.IsValid() && Fields->HasField(TEXT("fengle"));
        auto Test=[&](double ValueIn,bool Wanted,bool Old=false)
        {
            if(!Good)return;
            if(Old)Fields->RemoveField(TEXT("fengle"));
            else Fields->SetNumberField(TEXT("fengle"),ValueIn);
            FString Changed;
            J.Path=Page+TEXT(".trial");
            Good=FJsonSerializer::Serialize(Fields,TJsonWriterFactory<>::Create(&Changed)) &&
                FFileHelper::SaveStringToFile(Changed,*J.Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) &&
                J.Restore()==Wanted && J.Change==Cash && J.Fengle==(Old?0:Flags);
            if(Good)Trait(TEXT("upper_migrations"));
        };
        if(Good)
        {
            J.Fengle=0;J.Change=Cash+1;
            Good=J.Restore() && J.Fengle==Flags && J.Change==Cash;
            for(double V:{-1.,.5,4.,5.,6.,8.,11.,64.})Test(V,false);
            Test(0.,true,true);
            J.Path=Page;
            Good=Good && J.Restore() && J.Fengle==Flags && J.Change==Cash;
        }
        J.Path.Reset();
        if(!Good){Finish(false,TEXT("Journal schema or round trip"));return;}
        Trait(TEXT("upper_files"));
        Next();return;
    }
