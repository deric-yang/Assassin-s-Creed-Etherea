#include "RiverEaves.h"
#include "RiverNight.h"
#include "RiverKeepsakes.h"
#include "RiverRetrieval.h"
#include "RiverJournal.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

bool FRiverJournal::Enabled(const FBianTale& Tale,const FBianQuestion& C)const
{
    if(C.Test.IsEmpty())return true;
    if(C.Test.StartsWith(TEXT("#")))return Satchel.Contains(C.Test.Mid(1));
    if(C.Test.StartsWith(TEXT("!")))return !Tale.Route.Contains(C.Test.Mid(1));
    return Tale.Route.Contains(C.Test);
}

void FRiverJournal::Begin(ARiverEaves& H)
{
    if(!bReady || !H.Sites.IsValidIndex(H.Selected))return;
    bEpilogue=false;
    Colloquy=INDEX_NONE;Recording.Empty();Replies.Reset();
    Receipt.Reset();Obtained=0.f;
    const auto Kind=H.Current();
    if(Kind==ERiverVisit::Trace)Inspect(H,false);
    else if(Kind==ERiverVisit::Rumour)
    {
        Colloquy=Tales.IndexOfByPredicate([&](const auto& T){return T.Part(H.Selected)!=INDEX_NONE;});
        if(!Tales.IsValidIndex(Colloquy))return;
        auto& T=Tales[Colloquy];
        const bool NewVisit=!T.Found();
        if(NewVisit)T.Route.Add(TEXT("start"));
        if(!T.Now().bEnd && Trail!=Colloquy)Direct(H,Colloquy);
        if(NewVisit)Persist();
        Refresh(H);
    }
    else if(Kind==ERiverVisit::Peddler)
    {
        if(!River::Night::Counter(H))Clerk(H);
    }
    else if(Kind==ERiverVisit::Parcel)
    {
        const auto* C=Here(H.Selected);
        if(!C)return;
        const auto* Item=Find(C->Key);
        if(!GUsingNullRHI)
        {
            if(!ParcelLamp)
            {
                ParcelLamp=NewObject<UPointLightComponent>(&H);
                H.AddInstanceComponent(ParcelLamp);
                ParcelLamp->SetupAttachment(H.GetRootComponent());
                ParcelLamp->SetMobility(EComponentMobility::Movable);
                ParcelLamp->SetVisibility(false);
                ParcelLamp->SetCastShadows(false);
                ParcelLamp->SetLightColor(FLinearColor(1.f,.812f,.626f));
                ParcelLamp->SetIntensityUnits(ELightUnits::Candelas);
                ParcelLamp->SetSourceRadius(24.f);
                ParcelLamp->SetAttenuationRadius(153.f);
                ParcelLamp->SetVolumetricScatteringIntensity(.0f);
                ParcelLamp->SetIndirectLightingIntensity(.0f);
                ParcelLamp->SetIntensity(0.f);
                ParcelLamp->RegisterComponent();
            }
            const FVector Bounce=FRotator(0.,C->Facing,0.).RotateVector({-32.,-25.,89.});
            ParcelLamp->SetWorldLocation(C->Origin+Bounce);
            ParcelLamp->SetVisibility(true);
        }
        if(C->bChest)
        {
            H.Speech=RiverFind::Trunk(C->Key).Message;
            H.Choices={TEXT("掀开匣盖")};H.Aside=TEXT("藏珍");
        }
        else
        {
            H.Choices={TEXT("收入行囊")};
            H.Aside=TabName(Item->Kind+1);
        }
    }
}

void FRiverJournal::Refresh(ARiverEaves& H)
{
    if(!Tales.IsValidIndex(Colloquy))return;
    const auto& T=Tales[Colloquy];
    const int32 N=T.Part(H.Selected);
    if(N==INDEX_NONE)return;
    const auto& A=T.Cast[N];
    const auto& D=T.Now();
    const auto& Part=D.Lines.FindChecked(A.Key);
    H.Headline=A.Name;
    H.Speech=Part.Line;
    H.Aside=D.bEnd?FString(TEXT("终　"))+D.Title:T.Title;
    Recording=Part.Voice;
    H.Highlight=0;H.Choices.Reset();Replies.Reset();
    for(int I=0;I<Part.Questions.Num();++I)
    {
        const auto& C=Part.Questions[I];
        if(!Enabled(T,C))continue;
        H.Choices.Add(C.Text);
        Replies.Add(I);
    }
    ++Narration;
}
void FRiverJournal::Commit(ARiverEaves& H,int32 Index,const FString& Next)
{
    if(!Tales.IsValidIndex(Index))return;
    auto& T=Tales[Index];
    if(!T.Scenes.Contains(Next) || T.Route.Contains(Next) || T.Now().bEnd)return;
    if(!T.Found())T.Route.Add(TEXT("start"));
    T.Route.Add(Next);
    const auto& D=T.Now();
    Duration=D.Seconds*(Charm==TEXT("Tomorrow")?1.5f:1.f);
    Countdown=Duration;
    // Wait for the spoken prompt before taking seconds out of the decision.
    Quiet=0.f;
    for(const auto& Gift:D.Gifts)Reward(H,Gift);
    if(D.bEnd)
    {
        // One purse per story, even if the player retells a different ending.
        if(T.Endings.IsEmpty())
        {
            Change+=3;
            Receipt+=Receipt.IsEmpty()?TEXT("收下三文"):TEXT("　另得三文");
            Obtained=FMath::Max(3.87f,Obtained);
        }
        if(Colloquy==Index && !T.Endings.Contains(D.Id))bEpilogue=true;
        T.Endings.Add(D.Id);
        if(Trail==Index)Trail=INDEX_NONE;
    }
    if(Colloquy==Index)Refresh(H);
    if(Duration>0.f && Colloquy==Index)
        Quiet=FMath::Max(FMath::Clamp(.22f*H.Speech.Len(),2.6f,6.f),H.Recital.Length(Recording)+.38f);
    if(Trail==Index)Guide.Reset();
    Direct(H,Trail);
    Persist();
}

void FRiverJournal::Retell(ARiverEaves& H,int Which)
{
    if(!Tales.IsValidIndex(Which) || !Tales[Which].Now().bEnd || H.Selected!=INDEX_NONE)return;
    auto& T=Tales[Which];
    T.Route={TEXT("start")};
    bReview=false;
    Guide.Reset();
    Direct(H,Which);
    if(bMenu && bDiary && Book==Which)IndexPages();
    Status=TEXT("从头再叙　")+T.Title;
    Flash=2.5f;
    Relocate(H);Persist();
}

void FRiverJournal::Clerk(ARiverEaves& H)
{
    H.Choices.Reset();H.Highlight=0;Replies.Reset();
    for(int I=0;I<Ware.Num();++I)
    {
        const auto& V=Ware[I];
        if(V.Price>0 && !Satchel.Contains(V.Key))
        {
            Replies.Add(I);
            H.Choices.Add(FString::Printf(TEXT("%s　%d 文"),*V.Name,V.Price));
        }
    }
    H.Aside=FString::Printf(TEXT("钱囊　%d 文"),Change);
    if(Replies.IsEmpty())H.Speech=TEXT("这一担货都让你挑去了。空着两只手走路，真有些不惯。");
}
void FRiverJournal::Choose(ARiverEaves& H,int32 Choice)
{
    if(Flood.Showing() || !H.Choices.IsValidIndex(Choice) || Latest==GFrameCounter || H.Act<.46f || H.Act-H.Start<.17f)return;
    Latest=GFrameCounter;
    const int32 Before=Satchel.Num();
    const auto Kind=H.Current();
    if(Kind==ERiverVisit::Trace)
    {
        if(Choice==0 && H.InspectDetail!=0){H.Depart();return;}
        if(H.InspectDetail==0)H.TraceAt=H.Act;
        H.InspectDetail=1;
        Inspect(H,Choice==1);
    }
    else if(Kind==ERiverVisit::Rumour && Tales.IsValidIndex(Colloquy) && Replies.IsValidIndex(Choice))
    {
        auto& T=Tales[Colloquy];
        const int32 N=T.Part(H.Selected);
        if(N==INDEX_NONE)return;
        const auto& Part=T.Now().Lines.FindChecked(T.Cast[N].Key);
        const auto& C=Part.Questions[Replies[Choice]];
        if(!Enabled(T,C))return;
        Commit(H,Colloquy,C.Next);
    }
    else if(Kind==ERiverVisit::Peddler && Replies.IsValidIndex(Choice))
    {
        if(River::Night::Counter(H,Choice))
        {
            ++H.Clicks;H.Start=H.Act;
            if(H.Player->Sound && Satchel.Num()==Before)H.Player->Sound->Cue("Rustle");
            return;
        }
        const auto& W=Ware[Replies[Choice]];
        if(Change<W.Price)
        {
            H.Speech=TEXT("还差几文。城外那些旧匣子里常藏着零钱，路上留心。");
            H.Highlight=Choice;
        }
        else if(W.Price>0 && Reward(H,W.Key))
        {
            Change-=W.Price;
            H.Speech=TEXT("好眼力。收进囊里了，要试只管试。回头莫忘了捎我一句好话。");
            Clerk(H);Persist();
        }
    }
    else if(Kind==ERiverVisit::Parcel)
    {
        const auto* C=Here(H.Selected);
        if(!C || !Reward(H,C->Key))return;
        if(C->bChest)Change+=2;
        const auto* W=Find(C->Key);
        H.Headline=W->Name;H.Aside=C->bChest?TEXT("另得两文"):TEXT("已收入行囊");
        H.Choices.Reset();
        H.Speech=C->bChest?W->Story:W->Story+(W->Effect.IsEmpty()?TEXT(""):TEXT("\n")+W->Effect);
        if(W->Kind==2)Direct(H,Trail);
        Persist();
    }
    else return;
    ++H.Clicks;H.Start=H.Act;
    if(H.Player->Sound && Satchel.Num()==Before)H.Player->Sound->Cue("Rustle");
}

void FRiverJournal::Finish(ARiverEaves& H)
{
    if(Timed() && Tales.IsValidIndex(Colloquy))
    {
        ++Elapsed;
        const auto Expiry=Tales[Colloquy].Now().Expiry;
        Commit(H,Colloquy,Expiry);
    }
}
void FRiverJournal::Leave(ARiverEaves& H)
{
    FoldBoat(H);
    Finish(H);
    EndPainting(H);
    bEpilogue=false;
    if(Tales.IsValidIndex(Colloquy))Relocate(H);
    Colloquy=INDEX_NONE;Recording.Reset();Duration=Countdown=Quiet=0;
    Replies.Reset();Obtained=FMath::Max(Obtained,Receipt.IsEmpty()?0.f:2.2f);
}

int32 FRiverJournal::FirstLead(int32 Which)const
{
    if(!Tales.IsValidIndex(Which))return INDEX_NONE;
    const auto& T=Tales[Which];
    if(T.Now().bEnd)return INDEX_NONE;
    return T.Cast.IndexOfByPredicate([&](const FBianActor& A)
    {
        const auto& R=T.Now().Lines.FindChecked(A.Key);
        return R.Questions.ContainsByPredicate([&](const auto& Q){return Enabled(T,Q);});
    });
}

void FRiverJournal::Direct(ARiverEaves& H,int Which,int32 Person)
{
    // A story can be entered from several different witnesses. Keep an
    // explicit selection for the current scene, even for someone whose
    // version adds colour but has no question. Advancing the plot picks
    // a fresh lead. Repositioning the cast keeps the selected witness.
    if(Which==Trail && Person<0 && Tales.IsValidIndex(Which) && !Guide.IsEmpty())
        Person=Guide==Tales[Which].Trace.Body?Tales[Which].Cast.Num():
            Tales[Which].Cast.IndexOfByPredicate([&](const auto& A){return A.Key==Guide;});
    Objective.Reset();Guide.Reset();Trail=INDEX_NONE;Destination=FVector::ZeroVector;
    if(!Tales.IsValidIndex(Which))return;
    if(Person<0)Person=FirstLead(Which);
    const auto& T=Tales[Which];
    if(Person==T.Cast.Num())
    {
        Trail=Which;Guide=T.Trace.Body;Destination=T.Trace.Stand;
        Objective=T.Title+TEXT("　·　")+T.Trace.Title;
        return;
    }
    if(!T.Cast.IsValidIndex(Person))return;
    const auto& A=T.Cast[Person];
    Guide=A.Key;
    Trail=Which;Destination=T.Point(A).Stand;
    Objective=T.Title+TEXT("　·　")+A.Name;
}
void FRiverJournal::Update(ARiverEaves& H,float Dt)
{
    if(!bReady)return;
    if(Flood.Showing() && !BoatAvailable(H))FoldBoat(H);
    if(ParcelLamp && ParcelLamp->IsVisible())
    {
        if(H.Current()==ERiverVisit::Parcel)
            ParcelLamp->SetIntensity(2.38f*H.Blend());
        else ParcelLamp->SetVisibility(false);
    }
    Time+=Dt;Flash=FMath::Max(0.f,Flash-Dt);
    if(Obtained>0.f && H.Selected==INDEX_NONE && !bMenu)
    {
        Obtained=FMath::Max(0.f,Obtained-Dt);
        if(Obtained<=0.f)Receipt.Empty();
    }
    if(Timed() && Colloquy!=INDEX_NONE && H.Exit<0.f)
    {
        if(Quiet>0.f)Quiet=FMath::Max(H.Recital.Reading(Recording)?.19f:0.f,Quiet-Dt);
        else
        {
            Countdown-=Dt;
            if(Countdown<=0.f)Finish(H);
        }
    }
    if(H.Chimes.Returned && Reward(H,TEXT("Mare")))Persist();
    if(H.Seal==3 && Reward(H,TEXT("ClayPrint")))Persist();
    if(Lamp && Lamp->IsVisible())Lamp->SetIntensity(3184.f+280.f*FMath::Sin(Time*2.91f)+130.f*FMath::Cos(Time*7.4f));
    const auto Hero=H.Player->GetActorLocation();
    for(auto& C:Caches)
    {
        const bool Held=Satchel.Contains(C.Key);
        const bool Viewing=C.Site==H.Selected;
        const double Range=FVector::DistSquared(C.Origin,Hero);
        const bool Close=Range<420.*420.;
        if(!Held && Close && !C.bClose && Charm==TEXT("EarBell") && H.Player->Sound && !H.Player->bTitle)
        {
            H.Player->Sound->Cue("Survey");
            HintAge=1.8f;
        }
        C.bClose=Close;
        RiverFind::FHandling(C,H).Update(C,H);
        if(C.Relic)C.Relic->SetVisibility(C.bChest?(Viewing && C.Raise>.34f):(!Held || Viewing));
        if(C.Shine)
        {
            const bool Gleam=!Held && !Viewing && Range<(Charm==TEXT("MercyJade")?4000000.:356000.);
            C.Shine->SetVisibility(Gleam);
            if(Gleam)
            {
                const double Flow=FMath::Sin(Time*3.3+.834*C.Site);
                C.Shine->SetRelativeLocation({0.,0.,(C.bChest?54.:62.)+3.8*Flow});
                C.Shine->SetRelativeRotation(FRotator(0.,Time*78.,0.));
                C.Shine->SetRelativeScale3D(FVector((Charm==TEXT("MercyJade")?1.54:.67)*(.833+.147*Flow)));
            }
        }
    }
    HintAge=FMath::Max(0.f,HintAge-Dt);
    if(bMenu && Glean.bOpen)Glean.Age+=Dt;
    else if(bMenu && !bDiary)
    {
        ReadAlong(Dt);
        if(bDirty || (bFitting && Time>=NextMirror))Display(H);
    }
}
