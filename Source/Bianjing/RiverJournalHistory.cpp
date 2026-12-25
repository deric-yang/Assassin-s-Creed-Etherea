#include "RiverProbe.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverPress.h"
#include "RiverWish.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "InputKeyEventArgs.h"
#include "Engine/Texture2D.h"
#include "Components/StaticMeshComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/StaticMesh.h"

namespace
{
    // Enumerate the manuscript from its live, authored conditions. Keep a path
    // on its first unseen transition, and at least one per ending and condition.
    // For the physical visit choose one route with frequent changes of speaker.
    // Goal records tale, interlocutor and the slot of the visible choice. A
    // negative interlocutor opens a new run, with or without the hidden clue.
    bool Manuscript(FRiverJournal& J,TArray<FRiverMark>& Tour,bool Walk)
    {
        const auto Items=J.Satchel;
        for(int32 I=0;I<J.Tales.Num();++I)
        {
            auto& T=J.Tales[I];
            TArray<FRiverMark> Best;
            int32 Rank=-1;
            if(T.Found())return false;
            TSet<FString> Known;
            for(int32 Seen=0;Seen<2;++Seen)
            {
                if(Seen)J.Satchel.Add(T.Clue);
                TArray<FRiverMark> Steps;
                Steps.Add({FVector(I,-1,Seen),T.Key,T.Clue});
                TSet<FString> Ends;
                T.Route={TEXT("start")};
                TFunction<bool()> Visit=[&]()
                {
                    const auto& S=T.Now();
                    if(S.bEnd)
                    {
                        bool Found=!Ends.Contains(S.Id);
                        Ends.Add(S.Id);
                        bool Waited=false;
                        int32 Turns=0;
                        TSet<int32> Actors;
                        for(int32 K=1;K<Steps.Num();K++)
                        {
                            const auto& Mark=Steps[K];
                            const int Actor=int(Mark.Goal.Y);
                            Actors.Add(Actor);
                            const auto Code=Mark.Label+TEXT("/")+FString::FromInt(Actor)+TEXT("/")+Mark.Action+TEXT("/")+FString::FromInt(int(Mark.Goal.Z));
                            Found|=!Known.Contains(Code);
                            Known.Add(Code);
                            if(Mark.Goal.Z<0)Waited=true;
                            if(Steps[K-1].Goal.Y!=Actor)++Turns;
                        }
                        if(Actors.Num()<2 || Steps.Num()<5)return false;
                        if(Walk)
                        {
                            int Value=Turns*7+Actors.Num()*19+Seen*4+Steps.Num();
                            if(Waited)Value+=T.Key==TEXT("Ferry")?100:-100;
                            else if(Steps.ContainsByPredicate([&](const FRiverMark& M)
                                {return M.Goal.Y>=0 && T.Scenes.FindChecked(M.Label).Seconds>0;}))
                                Value+=T.Key==TEXT("Curtain")?100:0;
                            if(Value>Rank){Rank=Value;Best=Steps;}
                        }
                        else if(Found)Tour.Append(Steps);
                        return true;
                    }
                    bool Moved=false;
                    for(int32 A=0;A<T.Cast.Num();A++)
                    {
                        auto Follow=[&](int32 Option,const FString& K)
                        {
                            if(!T.Scenes.Contains(K) || T.Route.Contains(K))return false;
                            Steps.Add({FVector(I,A,Option),S.Id,K});
                            T.Route.Add(K);
                            Moved=true;
                            if(!Visit())return false;
                            T.Route.Pop();
                            Steps.Pop();
                            return true;
                        };
                        const auto& L=S.Lines.FindChecked(T.Cast[A].Key);
                        int32 Slot=0;
                        for(auto& Q:L.Questions)if(J.Enabled(T,Q) && !Follow(Slot++,Q.Next))return false;
                        if(S.Seconds>0 && S.Lead==T.Cast[A].Key)
                        {
                            if(Steps.Last().Goal.Y!=A || !Follow(-1,S.Expiry))return false;
                            if(!Walk && !Follow(-2,S.Expiry))return false;
                        }
                    }
                    return Moved;
                };
                if(!Visit() || Ends.Num()<2)return false;
                for(const auto& S:T.Scenes)if(Seen && S.Value.bEnd && !Ends.Contains(S.Key))return false;
                T.Route.Reset();
            }
            if(Walk)
            {
                if(Best.IsEmpty())return false;
                Tour.Append(Best);
            }
            J.Satchel=Items;
        }
        return true;
    }

    bool ScratchJournal(FRiverJournal& J,const FString& Folder)
    {
        if(!J.bIsolated || J.bWritable || !J.Path.IsEmpty() ||
           !FPaths::IsUnderDirectory(Folder,FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"))))
            return false;
        const auto File=Folder/TEXT("Sample.json");
        J.Path=File;J.bWritable=true;
        J.Persist();
        J.Persist();
        const bool Written=J.bWritable;
        J.Path.Reset();J.bWritable=false;
        if(!Written || !FPaths::FileExists(File+TEXT(".bak")))return false;
        FRiverJournal Reader;
        Reader.Ware=J.Ware;Reader.Tales=J.Tales;Reader.Path=File;
        for(auto& T:Reader.Tales){T.Route.Reset();T.Endings.Reset();}
        if(!Reader.Restore() || Reader.Change!=J.Change || Reader.Satchel.Num()!=J.Satchel.Num() ||
            Reader.Dress!=J.Dress || Reader.Blade!=J.Blade || Reader.Charm!=J.Charm ||
            Reader.Trail!=J.Trail || Reader.Guide!=J.Guide)return false;
        for(auto& Item:J.Satchel)if(!Reader.Satchel.Contains(Item))return false;
        for(int32 I=0;I<J.Tales.Num();++I)
        {
            const auto& T=J.Tales[I];
            const auto& U=Reader.Tales[I];
            if(T.Route!=U.Route || T.Endings.Num()!=U.Endings.Num() || T.Detail().Mesh!=U.Detail().Mesh)return false;
            for(const auto& End:T.Endings)if(!U.Endings.Contains(End))return false;
        }
        const auto Damaged=Folder/(TEXT("Torn-")+FGuid::NewGuid().ToString()+TEXT(".json"));
        const auto Rescue=Damaged+TEXT(".recovered");
        const FString Torn=TEXT("{\"version\":1,\"cash\":-1}");
        Reader.Path=Damaged;
        if(!FFileHelper::SaveStringToFile(Torn,*Reader.Path) || Reader.Restore() ||
           Reader.Change!=J.Change || Reader.Satchel.Num()!=J.Satchel.Num())return false;
        Reader.bWritable=true;
        Reader.OpenFile(Damaged);
        if(Reader.bWritable || Reader.bRecovered)return false;
        const auto Earlier=Damaged+TEXT(".bak");
        if(IFileManager::Get().Copy(*Earlier,*File,false)!=COPY_OK)return false;
        Reader.Change=0;
        Reader.OpenFile(Damaged);
        if(!Reader.bWritable || !Reader.bRecovered || Reader.Path!=Rescue || Reader.Change!=J.Change)return false;
        ++Reader.Change;
        Reader.Persist();
        Reader.Change=0;
        Reader.OpenFile(Damaged);
        FString Unchanged;
        return Reader.bRecovered && Reader.Path==Rescue && Reader.Change==J.Change+1 &&
            FFileHelper::LoadFileToString(Unchanged,*Damaged) && Unchanged==Torn;
    }

    void Answer(ARiverRunner* P,int Slot)
    {
        if(Slot==0)P->ResponseOne();else if(Slot==1)P->ResponseTwo();else if(Slot==2)P->ResponseThree();
    }
}

void ARiverProbe::JournalHistory(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(Name.Contains(TEXT("HistoryClayPages")))
    {
        // Read every page in a temporary menu. Do not synthesise a path or
        // grant any endings: some of these memories are mutually exclusive.
        if(!J.bIsolated || J.bWritable || !J.Tales.IsValidIndex(1) || J.Tales[1].Key!=TEXT("Clay"))
        {Finish(false,TEXT("Isolated Clay folio required"));return;}
        const auto& Story=J.Tales[1];
        if(!RouteAction)
        {
            if(Seconds<.82f)return;
            if(J.Change!=4 || J.Satchel.Num()!=4 || Story.Found() || !Story.Endings.IsEmpty())
            {Finish(false,TEXT("Expected a fresh traveller and an unread folio"));return;}
            if(!J.Show(H,true)){Finish(false,TEXT("Cannot open the ink folio"));return;}
            J.Book=1;J.IndexPages();
            J.Memories.Reset();
            Story.Scenes.GenerateKeyArray(J.Memories);
            J.Memories.Sort();
            RouteAction=1;Index=0;MarkSeconds=Seconds;
        }
        if(Seconds-MarkSeconds<.23f)return;
        if(RouteAction==2)
        {
            const auto* Page=J.Recall();
            if(!Page || J.Echo!=Page->Lines.FindChecked(Story.Cast[J.Witness].Key).Voice)
            {Finish(false,TEXT("Witness line changed mid-page"));return;}
            Snap(FString::Printf(TEXT("Page_%s_%s"),*Page->Id,*Story.Cast[J.Witness].Key));
            Trait(TEXT("clay_pages"));++Index;
            RouteAction=1;MarkSeconds=Seconds;
            return;
        }
        if(Index>=J.Memories.Num()*Story.Cast.Num())
        {
            Trait(TEXT("folio_coins"),J.Change);
            Trait(TEXT("folio_items"),J.Satchel.Num());
            Trait(TEXT("folio_missing"),H.Recital.Missing);
            Finish(Index==42 && J.Change==4 && J.Satchel.Num()==4 && !Story.Found() &&
                   Story.Endings.IsEmpty() && H.Recital.Missing==0,
                   TEXT("The three voices on all fourteen pages of Clay"));
            return;
        }
        if(Index%Story.Cast.Num()==0)J.Tab(H,1);else J.Recount(H,1);
        if(J.Witness!=Index%Story.Cast.Num() || J.Featured!=Index/Story.Cast.Num() || !J.Recall())
        {Finish(false,TEXT("Skipped a witness in the folio"));return;}
        J.Use(H);
        MarkSeconds=Seconds;RouteAction=2;return;
    }
    // Read a copy from an older *test* installation. Neither game may
    // read a player profile or use a real save as a scratch destination.
    if(Name.Contains(TEXT("HistoryCarry")))
    {
        const FString Base=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"));
        if(!J.bIsolated || J.bWritable || !J.Path.IsEmpty() ||
            !FPaths::IsUnderDirectory(RootFolder,Base) ||
            !FPaths::IsUnderDirectory(FPaths::ConvertRelativePathToFull(FRiverWish::SavePath()),RootFolder) ||
            !FPaths::IsUnderDirectory(FPaths::ConvertRelativePathToFull(FRiverPress::SavePath()),RootFolder))
        {Finish(false,TEXT("Missing isolated import folder"));return;}

        FRiverJournal Reader;
        Reader.Ware=J.Ware;
        Reader.Tales=J.Tales;
        Reader.Path=RootFolder/TEXT("Folio")/TEXT("Crossing.json");
        if(!Reader.Restore()){Finish(false,TEXT("Earlier folio not readable"));return;}
        int32 LastLamp=INDEX_NONE;
        const int32 Leaves=FRiverWish::ReadBook(LastLamp);
        const int32 Echo=FRiverWish::Echoes()&Leaves;
        const int32 Prints=FRiverPress::ReadKeepsakes();
        int32 Ends=0;
        for(const auto& Tale:Reader.Tales)Ends+=Tale.Endings.Num();
        Trait(TEXT("carried_goods"),Reader.Satchel.Num());
        Trait(TEXT("carried_outcomes"),Ends);
        Trait(TEXT("kept_leaves"),Leaves);
        Trait(TEXT("kept_replies"),Echo);
        Trait(TEXT("kept_page"),LastLamp+1);
        Trait(TEXT("kept_prints"),Prints);
        Reader.Path=RootFolder/TEXT("After.json");
        Reader.bWritable=true;
        Reader.Persist();
        Finish(Reader.bWritable && Ends>=6 && Reader.Satchel.Num()>4 && Prints && Echo && LastLamp>=0,
            TEXT("Legacy folio, endings, votive leaves, replies and impressions"));
        return;
    }
    if(!RouteAction)
    {
        Route.Reset();
        if(!Manuscript(J,Route,false)){Finish(false,TEXT("The story graph contains an impossible choice"));return;}
        RouteAction=1;
        Index=0;
        return;
    }
    // Optional listening pass uses the actual menu inputs. All conversations
    // are over. The two testimonies concern the same previously earned ending.
    if(RouteAction>=2)
    {
        auto Key=[&](FKey K)
        {
            if(auto* C=Cast<ARiverController>(P->GetController()))
            {
                C->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
                C->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
            }
        };
        const float Wait=Seconds-MarkSeconds;
        if(RouteAction==10 || RouteAction==11)
        {
            if(Wait<.45f)return;
            if(RouteAction==10)
            {
                bool Ready=false;
                while(J.Tales.IsValidIndex(J.Book))
                {
                    while(J.Featured+1<J.Memories.Num())
                    {
                        J.Tab(H,1);
                        if(J.Featured==0 || J.Recall()->bEnd){Ready=true;break;}
                    }
                    if(Ready)break;
                    if(J.Book+1==J.Tales.Num())break;
                    J.Turn(H,1);
                }
                if(!Ready)
                {
                    Key(EKeys::Escape);
                    Finish(Traits.FindRef(TEXT("ending_art"))==21 && Traits.FindRef(TEXT("opening_art"))==6 &&
                        !J.bMenu && !J.Parting.bOpen && J.Change==22 && H.Recital.Missing==0,
                        TEXT("All 21 earned endings and six opening pictures, actor review, balance untouched"));
                    return;
                }
                Key(EKeys::F);
                if(!J.Parting.bLeaf || J.Parting.Book!=J.Book || J.Parting.Caption!=J.Recall()->Id)
                {Finish(false,TEXT("F did not show this leaf"));return;}
                Key(EKeys::Q);
                const auto& T=J.Tales[J.Book];
                if(J.Parting.Face!=1 || J.Echo!=J.Recall()->Lines.FindChecked(T.Cast[1].Key).Voice)
                {Finish(false,TEXT("Wrong storyteller"));return;}
                RouteAction=11;MarkSeconds=Seconds;return;
            }
            const auto& Story=J.Tales[J.Book];
            const auto* Scene=J.Recall();
            const auto Title=FString::Printf(TEXT("%s_%s"),*Story.Key,*Scene->Id);
            if(!GUsingNullRHI && (!H.AfterSilk || !H.AfterSilk->GetResource() ||
                H.AfterSilk->GetName()!=TEXT("T_Leaf")+(Scene->bEnd || J.Book<3?Story.Key:FString(TEXT("First")))))
            {Finish(false,TEXT("Missing album picture ")+Title);return;}
            if(Wait<.94f){Plate(MarkSeconds+.57f,Title);return;}
            Key(EKeys::Escape);
            if(J.Parting.bOpen || !J.bMenu || !J.Echo.IsEmpty() || H.AfterSilk)
            {Finish(false,TEXT("Plate stayed open"));return;}
            Trait(Scene->bEnd?TEXT("ending_art"):TEXT("opening_art"));
            RouteAction=10;MarkSeconds=Seconds;return;
        }
        if(Wait<.98f)return;
        if(RouteAction==2 || RouteAction==3)
        {
            const int Speaker=RouteAction-2;
            const auto* Scene=J.Recall();
            if(!Scene || !Scene->bEnd || J.Featured<J.Tales[0].Route.Num() ||
               J.Witness!=Speaker || J.bReview || !J.Tales[0].Endings.Contains(Scene->Id) ||
               J.Echo!=Scene->Lines.FindChecked(J.Tales[0].Cast[Speaker].Key).Voice ||
               !H.Recital.Reading(J.Echo))
            {Finish(false,TEXT("No remembered testimony"));return;}
            if(Wait<1.19f)
            {
                Plate(MarkSeconds+1.07f,FString::Printf(TEXT("Witness%d"),Speaker));
                return;
            }
            Trait(TEXT("voices_recalled"));
            if(!Speaker)
            {
                Key(EKeys::Q);Key(EKeys::Enter);
            }
            else Key(EKeys::Escape);
            ++RouteAction;MarkSeconds=Seconds;return;
        }
        Finish(!J.bMenu && J.Echo.IsEmpty() && !H.Recital.Active() &&
               J.Tales[0].Route.Num()==1 && J.Tales[0].Endings.Num()==3 && J.Change==22,
               TEXT("Testimonies after retelling, stop on close"));return;
    }
    if(Index==Route.Num())
    {
        int Ends=0,Scenes=0;
        for(const auto& T:J.Tales)
        {
            Ends+=T.Endings.Num();Scenes+=T.Scenes.Num();
            for(const auto& S:T.Scenes)if(!Lessons.Contains(T.Key+TEXT("/")+S.Key))
            {Finish(false,TEXT("Missed scene ")+T.Key+S.Key);return;}
            if(!T.Now().bEnd){Finish(false,TEXT("Unfinished story"));return;}
        }
        Peak(TEXT("outcomes"),Ends);
        Peak(TEXT("scenes"),Scenes);
        Peak(TEXT("moves"),J.Transfers);
        Peak(TEXT("unanswered"),J.Elapsed);
        Peak(TEXT("balance"),J.Change);
        if(Ends!=21 || Scenes!=91 || J.Change!=22 || J.Transfers<18 || Traits.FindRef(TEXT("walkaway"))<2 ||
           Traits.FindRef(TEXT("ran_out"))<2 || H.Selected!=INDEX_NONE || !ScratchJournal(J,RootFolder))
        {Finish(false,TEXT("Ending count, reward, defaults, movement or persistence"));return;}
        if(!J.Show(H,true)){Finish(false,TEXT("Cannot review the journey"));return;}
        for(int32 K=0;K<J.Tales.Num();++K)
        {
            const auto& T=J.Tales[K];
            J.Book=K;J.IndexPages();
            for(int32 Actor=0;Actor<T.Cast.Num();++Actor)
            {
                J.Seek=Actor;J.Use(H);
                const auto& W=T.Cast[Actor];
                if(J.Trail!=K || J.Guide!=W.Key || !J.Destination.Equals(T.Point(W).Stand,.1) ||
                   !J.Destination.Equals(H.Sites[W.Site].Mark,.1) || J.bReview || !T.Now().bEnd)
                {Finish(false,TEXT("A witness was guided back to the cast's old mark"));return;}
                Trait(TEXT("last_locations"));
            }
            J.Use(H);J.IndexPages();
            if(J.Trail!=INDEX_NONE || J.Seek!=INDEX_NONE || J.bReview)
            {Finish(false,TEXT("Following a witness retold their story"));return;}
            for(int32 L=0;L<J.Memories.Num();++L)
            {
                J.Tab(H,1);
                const auto* Leaf=J.Recall();
                if(!Leaf || (L>=T.Route.Num() && !T.Endings.Contains(Leaf->Id)))
                {Finish(false,TEXT("Unseen page entered the folio"));return;}
                if(Leaf->bEnd)Trait(TEXT("recorded_endings"));
                for(const auto& Witness:T.Cast)
                {
                    J.Use(H);
                    if(J.Echo.IsEmpty() || J.Echo!=Leaf->Lines.FindChecked(Witness.Key).Voice || J.bReview)
                    {Finish(false,TEXT("Missing account in a remembered scene"));return;}
                    if(T.Key==TEXT("Clay"))
                    {
                        const FString Echo=J.Echo;
                        const auto Saved=J.Witness;
                        const auto Guide=J.Guide;
                        const auto View=J.Featured;
                        const auto Count=T.Route.Num();
                        auto Press=[&](FKey Key)
                        {
                            if(auto* PC=Cast<ARiverController>(P->GetController()))
                            {
                                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
                                PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
                            }
                        };
                        Press(EKeys::G);
                        if(!J.Flood.Showing() || J.Flood.Heading!=Leaf->Title ||
                            J.Flood.Signed()!=Leaf->bEnd ||
                            (Leaf->Id==TEXT("start") && J.Flood.Stage!=FRiverFlood::Page::Notice) ||
                            (Leaf->Id==TEXT("cable") && J.Flood.Known()!=(Witness.Key==TEXT("Zou"))))
                        {Finish(false,TEXT("Memory mixed with a later ending"));return;}
                        Press(EKeys::Four);Press(EKeys::D);
                        if(J.Flood.Subject!=0){Finish(false,TEXT("Cannot wrap the painting"));return;}
                        Press(EKeys::Escape);
                        if(J.Echo!=Echo || J.Witness!=Saved || J.Featured!=View || J.Guide!=Guide ||
                            J.Flood.Showing() || H.FerrySilk || J.Recall()!=Leaf || T.Route.Num()!=Count)
                        {Finish(false,TEXT("Painting consumed a diary page"));return;}
                        Trait(TEXT("leaf_recalls"));
                    }
                    Trait(TEXT("recorded_accounts"));
                    J.Recount(H,1);
                }
            }
            J.Tab(H,1);
            if(J.Recall() || !J.Echo.IsEmpty()){Finish(false,TEXT("Page loop reached no summary"));return;}
        }
        if(Traits.FindRef(TEXT("recorded_endings"))!=21){Finish(false,TEXT("Unavailable endings"));return;}
        J.Book=0;J.IndexPages();
        if(Name.Contains(TEXT("Afterword")))
        {
            RouteAction=10;MarkSeconds=Seconds;return;
        }
        J.Use(H);
        if(!J.bReview || !J.Tales[0].Now().bEnd){Finish(false,TEXT("Unconfirmed replay"));return;}
        const auto Former=J.Satchel.Num();
        J.Use(H);
        if(J.bReview || J.Tales[0].Route.Num()!=1 || J.Tales[0].Endings.Num()!=3 ||
           !J.Tales[1].Now().bEnd || J.Change!=22 || J.Satchel.Num()!=Former || J.Memories.Num()!=4)
        {Finish(false,TEXT("Lost inventory, book or ending on retelling"));return;}
        if(Name.Contains(TEXT("Recall")))
        {
            J.Tab(H,-1);J.Use(H);
            RouteAction=2;MarkSeconds=Seconds;return;
        }
        Finish(true,TEXT("Visible choices cover every stage, ending and timeout. Save, read, reject damage, replay"));return;
    }
    const auto& M=Route[Index];
    const int I=int(M.Goal.X),A=int(M.Goal.Y),Slot=int(M.Goal.Z);
    auto& T=J.Tales[I];
    auto Blocked=[&](const TCHAR* Part)
    {
        const auto Where=FString::Printf(TEXT("%s %s %s %d -> %s, now at %s"),Part,*T.Key,*M.Label,Slot,*M.Action,*T.Now().Id);
        Finish(false,Where);
    };
    if(A<0)
    {
        if(J.Timed() || H.Selected!=INDEX_NONE || (T.Found() && !T.Now().bEnd)){Blocked(TEXT("Interrupted story"));return;}
        if(T.Found())J.Retell(H,I);
        const TCHAR* const Opening[]={TEXT("CallingCard"),TEXT("Roll"),TEXT("TableMirror"),
            TEXT("Coin"),TEXT("PromptBook"),TEXT("CricketFlask")};
        if(I>=int32(UE_ARRAY_COUNT(Opening)) ||
           !T.Cast.ContainsByPredicate([&](const FBianActor& U){return H.People[U.Guest].Exhibit==Opening[I];}))
        {Blocked(TEXT("Lost opening exhibit"));return;}
        Trait(TEXT("exhibits"));
        if(Slot)J.Satchel.Add(T.Clue);else J.Satchel.Remove(T.Clue);
        Trait(TEXT("routes"));
        ++Index;return;
    }
    if(T.Now().Id!=M.Label){Blocked(TEXT("Wrong entry"));return;}
    const auto& Talk=T.Cast[A];
    if(H.Selected!=Talk.Site)
    {
        if(J.Timed() || H.Selected!=INDEX_NONE){Blocked(TEXT("Wrong speaker at deadline"));return;}
        H.Selected=Talk.Site;
        J.Begin(H);
    }
    const auto& Part=T.Now().Lines.FindChecked(Talk.Key);
    if(J.Colloquy!=I || Part.Voice.IsEmpty() || J.Recording!=Part.Voice || H.Speech!=Part.Line)
    {Blocked(TEXT("Voice or line"));return;}
    Lessons.Add(T.Key+TEXT("/")+M.Label);
    const int32 Length=T.Route.Num();
    if(Slot<0)
    {
        if(!J.Timed() || J.Countdown<=0 || J.Quiet<=0){Blocked(TEXT("Deadline before line"));return;}
        if(Slot==-1)
        {
            // This pass advances several seconds in one call. Audio clocks
            // cannot follow that jump. Ensure an audible line still holds
            // the clock, then finish the cue before simulating elapsed time.
            // JournalCast exercises the uninterrupted spoken version.
            const auto Before=J.Countdown;
            if(H.Recital.Reading(J.Recording))
            {
                J.Update(H,J.Quiet+.04f);
                if(J.Quiet<=0.f || J.Countdown!=Before){Blocked(TEXT("Voice consumed the answer time"));return;}
                Trait(TEXT("voice_hold"));
            }
            H.Recital.Hush();
            J.Update(H,J.Quiet+.04f);
            if(J.Countdown!=Before){Blocked(TEXT("Lost reading time"));return;}
            J.Update(H,J.Duration+.01f);
            Trait(TEXT("ran_out"));
        }
        else {J.Finish(H);Trait(TEXT("walkaway"));}
    }
    else
    {
        H.Act=float(Index+1);
        H.Select(Slot);
        H.Select(0);
        Trait(TEXT("decisions"));
    }
    if(T.Now().Id!=M.Action || T.Route.Num()!=Length+1){Blocked(TEXT("Failed or doubled input"));return;}
    for(auto& Gift:T.Now().Gifts)if(!J.Satchel.Contains(Gift)){Blocked(TEXT("Lost reward"));return;}
    if(!J.Timed())
    {
        J.Leave(H);H.Selected=INDEX_NONE;
        for(const auto& Speaker:T.Cast)
        {
            const auto& Stop=T.Point(Speaker);
            const auto Prop=H.People[Speaker.Guest].Exhibit;
            if(!Prop.IsNone())
            {
                if(T.Now().bEnd){Blocked(TEXT("Exhibit held after resolution"));return;}
                for(const auto& Page:T.Route)
                    if(T.Scenes.FindChecked(Page).Gifts.Contains(Prop.ToString()))
                    {Blocked(TEXT("Evidence still in both hands"));return;}
                if(Prop=="StageGong")Trait(TEXT("gongs"));
            }
            if(!H.Sites[Speaker.Site].Mark.Equals(Stop.Stand,1.) ||
               FMath::Abs(FVector::Distance(H.People[Speaker.Guest].At,Stop.Stand)-Stop.Distance)>.1)
            {Blocked(TEXT("Move"));return;}
        }
        if(!T.Now().bEnd && (J.Trail!=I || J.Objective.IsEmpty())){Blocked(TEXT("Missing objective"));return;}
    }
    Lessons.Add(T.Key+TEXT("/")+T.Now().Id);
    ++Index;
}

// A slower path for images & movement. This one always walks into the
// interaction, uses the player's numbered input, then leaves the camera.
void ARiverProbe::JournalCast(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(!RouteAction)
    {
        Route.Reset();Index=0;RouteAction=1;
        if(!Manuscript(J,Route,true)){Finish(false,TEXT("Could not assemble physical route"));return;}
        return;
    }
    if(Index==Route.Num())
    {
        Peak(TEXT("actors"),CourtCues.Num());
        Peak(TEXT("moves"),J.Transfers);
        Peak(TEXT("unanswered"),J.Elapsed);
        Peak(TEXT("balance"),J.Change);
        Finish(Lessons.Num()==6 && J.Change==22 && J.Elapsed==1 && J.Transfers>=7 &&
            CourtCues.Num()>=12 && Traits.FindRef(TEXT("beat_clock"))>=1 && ScratchJournal(J,RootFolder),
            TEXT("Six walks, actors in new locations, timed answer and silence, persistent endings"));
        return;
    }
    const auto& M=Route[Index];
    const int I=int(M.Goal.X),A=int(M.Goal.Y),Slot=int(M.Goal.Z);
    auto& T=J.Tales[I];
    if(A<0)
    {
        if(Slot)J.Satchel.Add(T.Clue);
        ++Index;
        return;
    }
    auto Fail=[&](const TCHAR* Why)
    {
        const FString Message=FString::Printf(TEXT("%s %s %s %s to %s step=%d actual=%s"),Why,
            *T.Key,*T.Cast[A].Key,*M.Label,*M.Action,RouteStep,*T.Now().Id);
        Finish(false,Message);
    };
    auto Step=[&](int32 N){RouteStep=N;MarkSeconds=Seconds;};
    const auto& Person=T.Cast[A];
    const auto& Meeting=H.Sites[Person.Site];
    const auto Picture=T.Key+TEXT("_")+M.Label;
    const double Elapsed=Seconds-MarkSeconds;
    if(!RouteStep)
    {
        if(T.Now().Id!=M.Label || J.Timed() || H.Selected!=INDEX_NONE)
        {Fail(TEXT("Broken departure"));return;}
        Stand(Meeting.Mark-FRotator(0.,Meeting.Face,0.).Vector()*46.,Meeting.Face);
        Step(1);return;
    }
    if(RouteStep==1)
    {
        if(Elapsed<.51)return;
        if(H.Nearest()!=&Meeting){Fail(TEXT("Cannot approach"));return;}
        P->Use();
        if(H.Selected!=Person.Site || J.Colloquy!=I){Fail(TEXT("Interaction failed"));return;}
        CourtCues.Add(Meeting.Tag);
        Step(2);return;
    }
    if(RouteStep==2)
    {
        if(H.Selected!=Person.Site || P->Mode!=ERunnerMove::Courtyard)
        {Fail(TEXT("Lost contact"));return;}
        if(Slot==-1)
        {
            if(Elapsed>40.){Fail(TEXT("Deadline stalled"));return;}
            if(J.Timed())
            {
                if(J.Countdown<J.Duration*.66f)Plate(0,Picture);
                return;
            }
        }
        else
        {
            if(J.Timed())
            {
                if(Elapsed>40.){Fail(TEXT("No decision window"));return;}
                if(J.Countdown>J.Duration*.81f)return;
                if(!WetTaken.Contains(Picture)){Plate(0,Picture);return;}
                Trait(TEXT("beat_clock"));
            }
            if(Elapsed<1.45)return;
            Plate(0,Picture);
            if(Elapsed<1.64 || !WetTaken.Contains(Picture))return;
            if(T.Now().Id!=M.Label || !H.Choices.IsValidIndex(Slot) || J.Recording.IsEmpty())
            {Fail(TEXT("Unusable line"));return;}
            Answer(P,Slot);
        }
        if(M.Action!=T.Now().Id){Fail(TEXT("Different result"));return;}
        if(J.Timed()){++Index;Step(2);return;}
        Step(3);return;
    }
    if(RouteStep==3)
    {
        if(Elapsed<.7)return;
        Plate(0,Picture+TEXT("After"));
        if(Elapsed<1.)return;
        if(T.Now().bEnd)Lessons.Add(T.Key);
        P->Use();
        Step(4);return;
    }
    if(J.Parting.bOpen && J.Parting.Showing())
    {
        const auto& V=J.Parting;
        if(!T.Now().bEnd || V.Book!=I || V.Caption!=T.Now().Id || T.Cast[V.Face].Site==H.Selected)
        {Fail(TEXT("Wrong ending voice"));return;}
        if(V.Age>1.3f && V.Age<1.57f)
        {
            if(!V.bMoved || !V.bSpoken || V.Veil()<.99f || J.Echo.IsEmpty() ||
               J.Echo!=T.Now().Lines.FindChecked(T.Cast[V.Face].Key).Voice)
            {Fail(TEXT("Faded before coda"));return;}
            Plate(0,T.Key+TEXT("_End"));
        }
        if(!V.bLeaving && V.Age>=1.65f && I%2==0)
        {
            J.PageKey(H,EKeys::E);
            Trait(TEXT("skipped"));
        }
        if(Elapsed>23.){Fail(TEXT("End picture held"));return;}
    }
    else if(Elapsed>3.8 && P->Mode!=ERunnerMove::Free){Fail(TEXT("Release stalled"));return;}
    if(P->Mode==ERunnerMove::Free && H.Selected==INDEX_NONE)
    {
        if(!T.Now().bEnd && J.Trail!=I){Fail(TEXT("Untracked"));return;}
        if(T.Now().bEnd)
        {
            if(H.AfterSilk || !J.Echo.IsEmpty() || J.Parting.bOpen || Elapsed<1.84f)
            {Fail(TEXT("Bad coda release"));return;}
            Trait(TEXT("codas"));
        }
        ++Index;Step(0);
    }
}

// Walk up to each public installation and read it via the same interaction
// used in play. For alternative conclusions replay a real manuscript path,
// then examine the consequence through the same lens and follow its witness.
void ARiverProbe::JournalTraces(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(!RouteAction)
    {
        Route.Reset();
        TArray<FRiverMark> All,Path;
        TSet<FString> Seen;
        if(!Manuscript(J,All,false)){Finish(false,TEXT("No trace paths"));return;}
        for(const auto& M:All)
        {
            auto& T=J.Tales[int(M.Goal.X)];
            if(Name.Contains(TEXT("Only")) && !Name.Contains(T.Key))continue;
            if(M.Goal.Y<0)
            {
                Path.Reset();
                if(!Seen.Contains(T.Key))
                {
                    Route.Add({FVector(M.Goal.X,-2.,0.),T.Key,TEXT("start")});
                    Seen.Add(T.Key);
                }
            }
            Path.Add(M);
            if(M.Goal.Y>=0 && T.Scenes.FindChecked(M.Action).bEnd && !Seen.Contains(T.Key+M.Action))
            {
                Route.Append(Path);
                Seen.Add(T.Key+M.Action);
            }
        }
        RouteAction=Seen.Num();Index=0;RouteStep=0;
        if(!RouteAction){Finish(false,TEXT("No trace selected"));return;}
        return;
    }
    if(Index>=Route.Num())
    {
        Peak(TEXT("readings"),Lessons.Num());Peak(TEXT("balance"),J.Change);
        const bool All=Name.Contains(TEXT("Only")) || (RouteAction==27 && J.Change==22 &&
            Traits.FindRef(TEXT("inspected"))==27 && Traits.FindRef(TEXT("fresh"))==15 &&
            Traits.FindRef(TEXT("upper"))==8);
        Finish(All && Lessons.Num()==RouteAction && ScratchJournal(J,RootFolder),
               TEXT("Read evolving furnishings, inspect inscriptions, seek the witness and restore"));
        return;
    }
    const auto& Record=Route[Index];
    const int32 Which=int(Record.Goal.X);
    auto& T=J.Tales[Which];
    auto& Public=T.Trace;
    const auto Fail=[&](const TCHAR* Why)
    {
        Finish(false,FString::Printf(TEXT("%s %s %s actual=%s motion=%d"),
                               Why,*T.Key,*Record.Action,*T.Now().Id,RouteStep));
    };
    if(!RouteStep)
    {
        if(Record.Goal.Y==-1.)
        {
            if(T.Now().bEnd)
            {
                J.Retell(H,Which);
                if(Public.Showing!=T.Detail().Mesh || T.Now().bEnd)
                {Fail(TEXT("Retelling left the old loose object"));return;}
                Trait(TEXT("fresh"));
            }
            if(Record.Goal.Z)J.Satchel.Add(T.Clue);
            ++Index;return;
        }
        if(Record.Goal.Y>=0.)
        {
            if(T.Now().Id!=Record.Label){Fail(TEXT("Wrong path to conclusion"));return;}
            J.Commit(H,Which,Record.Action);
            if(!T.Now().bEnd){++Index;return;}
            J.Relocate(H);
        }
        if(Public.Showing!=T.Detail().Mesh || !Public.Object || !Public.Object->GetStaticMesh() ||
           !Public.Object->IsVisible() || Public.Object->GetStaticMesh()->GetName()!=TEXT("SM_")+Public.Showing ||
           !Public.Object->GetComponentLocation().Equals(Public.Origin,.5))
        {Fail(TEXT("Visible object did not follow conclusion"));return;}
        const bool bToken=Public.Showing==TEXT("TraceOathKeep");
        if(bToken!=(Public.Tally && Public.Tally->IsVisible()) ||
           (bToken && (!Public.Tally->GetStaticMesh() || Public.Tally->IsCollisionEnabled() ||
                      Public.Tally->GetStaticMesh()->GetFName()!=TEXT("SM_CharcoalTally") ||
                      !Public.Tally->GetRelativeRotation().IsNearlyZero(.2f))))
        {Fail(TEXT("Wrong charcoal token at starting position"));return;}
        if(Public.Plinth>0.)
        {
            const auto Box=Public.Object->GetStaticMesh()->GetBoundingBox();
            if(!Public.Hull || !Public.Hull->IsQueryCollisionEnabled() ||
               FMath::Abs(Public.Hull->GetUnscaledBoxExtent().Z*2.+Public.Plinth-Box.Max.Z)>.1)
            {Fail(TEXT("Wrong upper collision"));return;}
            Trait(TEXT("upper"));
        }
        if(!H.Sites.IsValidIndex(Public.Index) || H.Selected>=0)
        {Fail(TEXT("Failed to initialize reading"));return;}
        const auto& Meeting=H.Sites[Public.Index];
        Stand(Meeting.Mark-FRotator(0.,Meeting.Face,0.).Vector()*47.,Meeting.Face);
        RouteStep=1;MarkSeconds=Seconds;return;
    }
    const auto& Page=T.Detail();
    const auto& Call=H.Sites[Public.Index];
    if(RouteStep==1)
    {
        if(Seconds-MarkSeconds<.63f)return;
        if(H.Nearest()!=&Call){Fail(TEXT("Different meeting is nearer"));return;}
        P->Use();
        if(H.Selected!=Public.Index || H.Speech!=Page.Read || H.Choices.Num()!=2 || H.Choices[0]!=Page.Inspect)
        {Fail(TEXT("Did not enter the right leaf"));return;}
        RouteStep=2;return;
    }
    if(RouteStep==2)
    {
        if(H.Act<1.32f)return;
        Plate(0,Page.Mesh+TEXT("First"));
        if(H.Act<1.61f)return;
        Answer(P,0);
        if(H.Speech!=Page.Close || H.Choices.Num()!=2 || H.InspectDetail!=1 || !J.Recording.IsEmpty())
        {Fail(TEXT("Failed detail choice"));return;}
        RouteStep=3;MarkSeconds=Seconds;return;
    }
    if(RouteStep==3)
    {
        if(Seconds-MarkSeconds<1.453f)return;
        Plate(0,Page.Mesh+TEXT("Close"));
        const double ReadTime=H.Act-H.TraceAt;
        if(T.Key==TEXT("Clay") && T.Now().bEnd)
        {
            if(Public.Showing==TEXT("TraceOathKeep"))
            {
                const auto* Token=Public.Tally;
                if(!Token || !Token->IsVisible() ||
                   !Token->GetComponentLocation().Equals(Public.At(48.95,-2.1,120.6),.06))
                {Fail(TEXT("Pale token lost spindle"));return;}
                const double Arc=FMath::Abs(Token->GetRelativeRotation().Yaw);
                if(ReadTime>=2.52 && ReadTime<=2.75)
                {
                    if(Arc<34. || Arc>147.){Fail(TEXT("Pale token missed turn"));return;}
                    Plate(0,TEXT("TokenTurn"));
                    Trait(TEXT("token_turn"));
                }
                if(ReadTime>3.07 && (Arc<179.9 || Traits.FindRef(TEXT("token_turn"))<=0.))
                {Fail(TEXT("Missing finger print"));return;}
                Peak(TEXT("token_yaw"),Arc);
            }
            if(ReadTime<3.56)return;
            Plate(0,Page.Mesh+TEXT("Last"));
            if(ReadTime<3.81)return;
        }
        else if(Seconds-MarkSeconds<1.73f)return;
        Answer(P,1);
        const auto* Actor=T.Cast.FindByPredicate([&](const FBianActor& A){return A.Key==J.Guide;});
        if(!Actor || J.Trail!=Which || !T.Found() || J.Guide!=Page.Actor || !H.Choices.IsEmpty() ||
           !J.Destination.Equals(T.Point(*Actor).Stand,.1))
        {Fail(TEXT("Wrong witness after inspecting"));return;}
        Lessons.Add(Page.Mesh);
        Trait(TEXT("inspected"));
        RouteStep=4;MarkSeconds=Seconds;return;
    }
    if(RouteStep==4)
    {
        if(Seconds-MarkSeconds<.48f)return;
        if(!T.Now().bEnd)Plate(0,Page.Mesh+TEXT("Guide"));
        if(Seconds-MarkSeconds<.65f)return;
        P->Use();
        RouteStep=5;MarkSeconds=Seconds;return;
    }
    if(Seconds-MarkSeconds>3.){Fail(TEXT("Trace did not release"));return;}
    if(P->Mode==ERunnerMove::Free && H.Selected==INDEX_NONE)
    {
        if(Public.Tally && !Public.Tally->GetRelativeRotation().IsNearlyZero(.1f))
        {Fail(TEXT("Pale token still turned after releasing the lens"));return;}
        if(!ScratchJournal(J,RootFolder)){Fail(TEXT("Restored wrong leaf"));return;}
        ++Index;RouteStep=0;
    }
}
