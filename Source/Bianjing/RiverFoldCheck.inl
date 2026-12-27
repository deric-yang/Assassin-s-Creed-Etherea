    if(Op==TEXT("folded"))
    {
        namespace Doors=River::Doorway;
        auto& Map=P->Scroll;
        if(!P->bMap || !P->Votive || !P->Eaves || Map.Leaf!=INDEX_NONE)
        {Finish(false,TEXT("Open atlas for plan"));return;}
        const int32 Page=int32(Value(2));
        if(!Doors::Plan(Page)){Finish(false,TEXT("Unknown house page"));return;}
        if(Line.Num()>3)
        {
            // A probe-only discovery. The real switches are checked on
            // the separate lookout, mouse and fog routes.
            P->Votive->Stream[2].bLive=true;
            P->Eaves->bFeast=true;
            Map.Arrange(*P,Map.Unveiled(*P));
            Map.Prior=Map.Clear;
            Map.LayMist();
        }
        const bool bLetters=Page==Doors::Pool && FRiverVigil::Count(*P->Eaves)>0;
        if(!Map.CanShow(Page)){Finish(false,TEXT("House hidden after lookout"));return;}
        if(bLetters && Doors::Lane(P->ChartPage) && P->ChartPage!=Page)
        {
            Map.bOnPaper=true;
            Map.Pointer=Doors::Corner(Map.Margin(*P))+Doors::PondBox().GetCenter();
            if(Map.Hit(*P)!=Page){Finish(false,TEXT("Missing pond seal"));return;}
            Map.Touch(*P,true);Map.Touch(*P,false);
            Trait(TEXT("pond_clicks"));
        }
        else if(Doors::Lane(Page) && Doors::Lane(P->ChartPage) && P->ChartPage!=Page)
        {
            for(const auto& Room:Doors::Rooms())if(Room.Page==Page)
            {
                Map.bOnPaper=true;
                Map.Pointer=Doors::Corner(Map.Margin(*P))+Doors::Box(Room).GetCenter();
                if(Map.Hit(*P)!=Page){Finish(false,TEXT("Folded ink seal"));return;}
                Map.Touch(*P,true);
                Map.Touch(*P,false);
                Trait(TEXT("floor_clicks"));
                break;
            }
        }
        else if(Doors::HousePage(Page) && Doors::HousePage(P->ChartPage) && Page!=P->ChartPage)
        {
            Map.bOnPaper=true;
            Map.Pointer=Doors::Corner(Map.Margin(*P))+Doors::Tab(Page).GetCenter();
            if(Map.Hit(*P)!=Page){Finish(false,TEXT("Wrong hall seal"));return;}
            Map.Touch(*P,true);
            Map.Touch(*P,false);
            Trait(TEXT("house_clicks"));
        }
        else Map.Turn(*P,Page);
        if(P->ChartPage!=Page || !P->bMap)
        {Finish(false,TEXT("Wrong door selected"));return;}
        auto& Description=Map.Entries[Page];
        TArray<FVector> Points;
        Doors::Trace(Page,Points,nullptr,bLetters);
        if(Description.bLetters!=bLetters ||
           (bLetters && (!Doors::Target(Page,true).Equals(Doors::Mail(),.001) ||
            !Description.Lines.Last().Contains(TEXT("家书")))))
        {Finish(false,TEXT("Stale location after departure"));return;}
        if(Points.Num()<6 || !Points.Last().Equals(Doors::Target(Page,bLetters),.001) ||
           !Description.bActive || Description.Title.IsEmpty() ||
           (Doors::Lane(Page) && !Description.Destination.Equals(Doors::Well(),.01)))
        {Finish(false,TEXT("Invalid path on unfolded map"));return;}
        for(int I=0;I+1<Points.Num();++I)
        {
            const auto& A=Points[I];const auto& B=Points[I+1];
            for(float K:{0.f,.382f,.688f})
            {
                const auto Origin=FMath::Lerp(A,B,K);
                auto Step=Doors::Follow(Page,Origin,true,bLetters);
                if(Step.Remaining<=2.)continue;
                if(FVector::DotProduct(B-Origin,Step.Next-Origin)<=-.00001 ||
                   Step.Remaining>500. || FVector::Dist(Origin,Step.Next)<.02)
                {
                    UE_LOG(LogTemp,Warning,TEXT("Unclear direction %d %d %f %s->%s"),Page,I,K,*Origin.ToString(),*Step.Next.ToString());
                    Finish(false,TEXT("Wrong direction on folded map"));return;
                }
                Trait(TEXT("lantern_guides"));
            }
        }
        // The line on a map opened halfway along a route must leave
        // from the floor underfoot and use exactly the guide's next turn.
        for(const auto& Footfall:Points)
        {
            TArray<FVector> Cast;
            Doors::Trace(Page,Cast,&Footfall,bLetters);
            const auto Step=Doors::Follow(Page,Footfall,true,bLetters);
            if(Cast.Num()<2 || !Cast[0].Equals(Footfall,.001) || !Cast[1].Equals(Step.Next,.001) ||
                !Cast.Last().Equals(Step.Goal,.001))
            {Finish(false,TEXT("Stale walking thread"));return;}
            double Remaining=0.;
            for(int32 J=1;J<Cast.Num();++J)Remaining+=FVector::Distance(Cast[J-1],Cast[J]);
            if(FMath::Abs(Remaining-Step.Remaining)>.01)
            {Finish(false,TEXT("Mismatched length on folded map"));return;}
            Trait(TEXT("room_threads"));
        }
        Trait(TEXT("folded_maps"));Next();return;
    }
    if(Op==TEXT("letter"))
    {
        const int32 Sheet=int32(Value(2));
        if(!P->Eaves || P->Mode!=ERunnerMove::Courtyard || P->Eaves->Current()!=ERiverVisit::Vigil)
        {Finish(false,TEXT("Not at the water rail"));return;}
        const auto& E=*P->Eaves;
        if(E.Vigil.Sheet!=Sheet || E.Vigil.bOpen!=(Value(3)>0.) || E.Speech.IsEmpty() ||
            E.Choices.Num()!=(Sheet==0 || Sheet==6?2:3))
        {Finish(false,TEXT("Family letter and flower disagree"));return;}
        Trait(TEXT("family_letters"));
        if(E.Vigil.bOpen)Trait(TEXT("home_letters"));
        Next();return;
    }
    if(Op==TEXT("lake"))
    {
        const auto* Hall=URiverDistrict::Near(*P);
        const int32 Wanted=int32(Value(2));
        if(!Hall || Hall->Faults || Hall->Cover<0)
        {Finish(false,TEXT("Missing lanterns at the water court"));return;}
        if(!GUsingNullRHI && !Hall->WaterVigil(Wanted))
        {
            if(MarkSeconds>16.){Finish(false,TEXT("Cold buds and opened flowers disagree with the window"));return;}
            return;
        }
        Trait(TEXT("lake_checks"));Peak(TEXT("open_lotuses"),Wanted);
        Next();return;
    }
    if(Op==TEXT("effigies"))
    {
        const auto* Hall=URiverDistrict::Near(*P);
        int32 Facing=0;
        double Offset=0.;
        int32 Count=Hall?Hall->Watchers(Facing,Offset):0;
        if(!Hall || Hall->Cover<0 || Hall->Faults)
        {Finish(false,TEXT("Lost the paper archive"));return;}
        if(!GUsingNullRHI)
        {
            if(Count!=12 && MarkSeconds<16.)return;
            Peak(TEXT("facing_east"),Facing);
            Peak(TEXT("effigy_shift_cm"),Offset);
            UE_LOG(LogTemp,Display,TEXT("BIAN paper listeners %d / %d east, foot %.5f cm"),Facing,Count,Offset);
            if(Count!=12 || Facing<Value(2) || Facing>Value(3,12.) || Offset>.06)
            {Finish(false,TEXT("Check the angle of the archive effigies"));return;}
        }
        Trait(TEXT("paper_turns"));Next();return;
    }
    if(Op==TEXT("handwork"))
    {
        if(!P->Sound){Finish(false,TEXT("No sound bank"));return;}
        for(int32 I=0;I<4;++I)
        {
            const auto& Bag=P->Sound->Crafts[I];
            if(Bag.Count<int32(Value(I+2,1.)) || Bag.Repeats ||
               int32(FPlatformMath::CountBits(uint32(Bag.Choices)))<FMath::Min(Bag.Count,3))
            {Finish(false,TEXT("Missing workroom variation"));return;}
            const FString LabelName=FString::Printf(TEXT("workroom_%d"),I);
            Peak(*LabelName,Bag.Count);
        }
        Trait(TEXT("work_checks"));Next();return;
    }
    if(Op==TEXT("shutters"))
    {
        if(!P->bMap){Finish(false,TEXT("No map for address checks"));return;}
        const bool Hidden=Value(2)<1.;
        for(int32 Page=River::Doorway::Paper;Page<=River::Doorway::Bath;++Page)
            if(P->Scroll.CanShow(Page)==Hidden)
            {Finish(false,TEXT("Room fog"));return;}
        Trait(TEXT("folded_fog"));Next();return;
    }
    if(Op==TEXT("doorstep"))
    {
        const int32 Page=int32(Value(2));
        const auto* Hall=URiverDistrict::Near(*P);
        const bool bLetters=P->Eaves && Page==River::Doorway::Pool && FRiverVigil::Count(*P->Eaves)>0;
        const auto Step=River::Doorway::Follow(Page,Foot*.01,Hall && Hall->Cover>=0,bLetters);
        if(P->bMap || P->Bookmark!=Page || Step.NeedMask!=(Value(3)>0.) ||
            (Value(4)>0. && Step.Remaining>Value(4)))
        {Finish(false,TEXT("Missing route to marked room"));return;}
        Trait(TEXT("marked_room"));Next();return;
    }
