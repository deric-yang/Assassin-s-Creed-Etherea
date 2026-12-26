#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverCurios.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "InputKeyEventArgs.h"
#include "Misc/Crc.h"
#include "Engine/TextureRenderTarget2D.h"
#include "TextureResource.h"
#if !UE_BUILD_SHIPPING
#include "Misc/FileHelper.h"
#include "GameFramework/CharacterMovementComponent.h"
#endif
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
    void CabinetKey(ARiverRunner* Runner,FKey Key)
    {
        if(auto* PC=Cast<ARiverController>(Runner->GetController()))
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
        }
    }
}

// The mesh being registered says nothing about what made it through
// the capture-only camera and the isolated bank of lights. Read the
// same floating-point texture used by the HUD, on probe frames only.
bool ARiverProbe::InspectCase()
{
    if(GUsingNullRHI)return true;
    const auto& H=*P->Eaves;
    const auto& J=H.Journal;
    if(!H.Specimen || !J.Selected() || J.Profile!=J.Selected()->Key ||
        (J.bFitting?J.TrialItem!=J.Profile:(J.StagedAir!=J.Air || !J.Mannequin || !J.Mannequin->IsVisible())))return false;
    auto* Resource=H.Specimen->GameThread_GetRenderTargetResource();
    TArray<FColor> Pixels;
    if(!Resource || !Resource->ReadPixels(Pixels) || Pixels.Num()<1024)return false;
    int Lit=0;
    for(const auto& V:Pixels)if(V.R>17 || V.G>17 || V.B>17)++Lit;
    const double Fraction=double(Lit)/Pixels.Num();
    const bool Visible=Fraction>.001 && Fraction<.95;
    if(!Visible)
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN case lighting mismatch %s air %d samples %d / %d"),
                       *J.Profile,J.Air,Lit,Pixels.Num());
    }
    else
    {
        Trait(TEXT("case_inspections"));
        Peak(TEXT("case_area"),Fraction);
        Peak(TEXT("case_edge"),1.-Fraction);
    }
    return Visible;
}

void ARiverProbe::JournalRoute(float Dt)
{
    auto& J=P->Eaves->Journal;
    if(!J.bReady || !J.bIsolated || J.Ware.Num()!=69 || J.Tales.Num()!=6)
    {
        Finish(false,TEXT("Journal not isolated or missing authored entries"));return;
    }
    if(Seconds<1.2f)return;
#if WITH_EDITOR
    if(Name.Contains(TEXT("Sittings"))){WitnessCheck();return;}
#else
    if(Name.Contains(TEXT("Sittings"))){Finish(false,TEXT("Sittings requires an editor build"));return;}
#endif
#if !UE_BUILD_SHIPPING
    if(Name.Contains(TEXT("Trek"))){JournalTrek(Dt);return;}
#endif
    if(Name.Contains(TEXT("Traces"))){JournalTraces(Dt);return;}
    if(Name.Contains(TEXT("Verses"))){JournalVerses(Dt);return;}
    if(Name.Contains(TEXT("Ground"))){JournalGround();return;}
    if(Name.Contains(TEXT("Glean"))){JournalGlean(Dt);return;}
    if(Name.Contains(TEXT("Fittings"))){JournalFittings(Dt);return;}
    if(Name.Contains(TEXT("Gear"))){JournalGear(Dt);return;}
    if(Name.Contains(TEXT("Gifts"))){JournalGifts(Dt);return;}
    if(Name.Contains(TEXT("History"))){JournalHistory(Dt);return;}
    if(Name.Contains(TEXT("Cast"))){JournalCast(Dt);return;}
    JournalScreen(Dt);
}

// A false start and a repeated poem bookend the matches. The ordinary
// staging check writes all nine poems. The shorter camera pass exercises
// two different leaves and the same save/restore and wardrobe inputs.
void ARiverProbe::JournalVerses(float Dt)
{
    auto& H=*P->Eaves;
    auto& V=H.Verse;
    auto& J=H.Journal;
    auto Fail=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN Rill %d step %d state %d x %.2f mark %s"),Index,RouteStep,
            int32(V.State),V.Travel,*P->GetActorLocation().ToCompactString());
        Finish(false,Why);
    };
    auto Next=[&](int32 State){RouteStep=State;MarkSeconds=Seconds;};
    const float T=Seconds-MarkSeconds;
    const bool Quick=Name.Contains(TEXT("Quick"));
    const int32 Count=Quick?2:9;
    if(!V.Cup.IsValid() || !V.Letter.IsValid() || V.Line.Num()!=97 || V.Ranges.Last()<880. || !J.bIsolated || T>12.f)
    {Fail(TEXT("Missing rill, wrong course, timeout or unprotected file"));return;}
    auto Key=[&](FKey K){CabinetKey(P,K);};
    const auto* Spot=H.Sites.FindByPredicate([](const auto& S){return S.Tag==TEXT("Rill");});
    if(!Spot){Fail(TEXT("Missing visit"));return;}
    if(RouteStep==7)
    {
        if(!J.bMenu || !J.Selected() || J.Page!=5 || J.Selected()->Key!=TEXT("EarCup") || J.LeafVerse<0 ||
           !(J.Verses&(1<<J.LeafVerse))){Fail(TEXT("No saved verse behind the cup"));return;}
        if(T<.477f)return;
        Plate(0,FString::Printf(TEXT("Leaf%d"),J.LeafVerse));
        if(Lessons.Contains(FRiverVerse::Stanza(J.LeafVerse)))
        {
            if(OldReplies!=J.LeafVerse || Lessons.Num()!=Count){Fail(TEXT("Page loop lost a verse"));return;}
            Key(EKeys::B);
            Peak(TEXT("verses"),Lessons.Num());
            Peak(TEXT("articles"),J.Satchel.Num());
            Finish(!J.bMenu,TEXT("Rill, interrupted departure, exchanges, one cup, verse save and leaf loop"));
            return;
        }
        Lessons.Add(FRiverVerse::Stanza(J.LeafVerse));
        Key(EKeys::Enter);Next(7);return;
    }
    if(!RouteStep)
    {
        if(Index==Count+2)
        {
            const FString Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"));
            if(!J.Path.IsEmpty() || J.bWritable || !FPaths::IsUnderDirectory(RootFolder,Dir))
            {Fail(TEXT("Journal path is not isolated"));return;}
            FRiverJournal Check;
            Check.Path=RootFolder/TEXT("Quatrains.json");
            J.Path=Check.Path;J.bWritable=true;
            J.Persist();
            const bool Saved=J.bWritable;
            J.bWritable=false;J.Path.Reset();
            Check.Ware=J.Ware;Check.Tales=J.Tales;
            const int32 Expected=Quick?(1<<4)|(1<<8):511;
            if(!Saved || !Check.Restore() || Check.Verses!=Expected || Check.Verses!=J.Verses || Check.LeafVerse<0 ||
                Check.Satchel.Num()!=5 || !Check.Satchel.Contains(TEXT("EarCup")) || Lessons.Num()!=Count)
            {Fail(TEXT("Ink was missing after reload"));return;}
            J.LeafVerse=Check.LeafVerse;OldReplies=J.LeafVerse;
            Lessons.Reset();
            Key(EKeys::B);Key(EKeys::Left);Key(EKeys::Left);
            Next(7);return;
        }
        Stand(Spot->Mark-FRotator(0.,Spot->Face,0.).Vector()*54.,Spot->Face);
        Next(1);return;
    }
    if(RouteStep==1)
    {
        if(T<.47f)return;
        if(H.Nearest()!=Spot){Fail(TEXT("Rill is unreachable"));return;}
        P->Use();
        if(H.Current()!=ERiverVisit::Quill || H.Choices.Num()!=3 || V.State!=FRiverVerse::First)
        {Fail(TEXT("No opening lines"));return;}
        Next(2);return;
    }
    if(RouteStep==6)
    {
        if(P->Mode!=ERunnerMove::Free || H.Selected!=INDEX_NONE || T<1.12f)return;
        if((!Index && (J.Satchel.Num()!=4 || J.Verses)) || V.State!=FRiverVerse::First || V.Travel>14.)
        {Fail(TEXT("Partial poem was kept or not reset"));return;}
        ++Index;Next(0);return;
    }
    if(H.Current()!=ERiverVisit::Quill || FVector::Dist2D(P->GetActorLocation(),Spot->Mark)>79.)
    {Fail(TEXT("Actor drifted off the writing mark"));return;}
    if(RouteStep==3 || RouteStep==5)
    {
        const double Speed=(V.Travel-Traits.FindRef(TEXT("last_cm")))/FMath::Max(double(Dt),.0001);
        Peak(TEXT("drift_cm_s"),Speed);
        if(Speed>228. || Speed<-.1 || FVector::Distance(V.Cup->GetComponentLocation(),V.Centre)>2.16)
        {Fail(TEXT("Airborne or discontinuous motion"));return;}
        Traits.Add(TEXT("last_cm"),V.Travel);
    }
    auto Respond=[&](int Line)
    {
        if(Line==0)P->ResponseOne();else if(Line==1)P->ResponseTwo();else P->ResponseThree();
        Traits.Add(TEXT("last_cm"),V.Travel);
    };
    const int Id=Quick?(Index==1 || Index>Count?8:4):Index>Count?0:FMath::Max(Index-1,0);
    if(RouteStep==2)
    {
        if(H.Act>1.26f && Index==1)Plate(0,TEXT("Invitation"));
        if(H.Act<1.53f)return;
        Respond(Id/3);
        if(V.State!=FRiverVerse::Drifting || H.Choices.Num()){Fail(TEXT("First exchange"));return;}
        P->ResponsePick();Next(3);return;
    }
    if(RouteStep==3)
    {
        if(!Index && T>.921f){P->Use();Next(6);return;}
        if(Index==1 && T>1.09f)Plate(0,TEXT("Bend"));
        if(V.State==FRiverVerse::Drifting)return;
        if(H.Choices.Num()!=3 || V.State!=FRiverVerse::Third || V.FirstLine!=Id/3)
        {Fail(TEXT("Missing turn"));return;}
        Next(4);return;
    }
    if(RouteStep==4)
    {
        if(Index==1)Plate(0,TEXT("Ink"));
        if(T<.542f)return;
        Respond(Id%3);P->ResponseTwo();
        if(V.State!=FRiverVerse::Returning || H.Choices.Num()){Fail(TEXT("Second exchange"));return;}
        Next(5);return;
    }
    if(Index==1)
    {
        if(T>1.59f)Plate(0,TEXT("Lamp"));
        if(T>3.54f)Plate(0,TEXT("Reach"));
    }
    if(V.State==FRiverVerse::Returning)return;
    if(V.State!=FRiverVerse::Read || !V.Letter->IsVisible() || !H.Speech.StartsWith(FRiverVerse::Stanza(Id)) ||
        !(J.Verses&(1<<Id)) || J.Satchel.Num()!=5 || J.LeafVerse!=Id || J.Reward(H,TEXT("EarCup")))
    {Fail(TEXT("Wrong stanza, duplicate or lost reward"));return;}
    Lessons.Add(FRiverVerse::Stanza(Id));
    if(Index<=Count && T>5.876f)Plate(0,FString::Printf(TEXT("Stanza%d"),Id));
    if(T<6.32f)return;
    P->Use();Next(6);
}


void ARiverProbe::JournalScreen(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    auto Key=[&](FKey K){CabinetKey(P,K);};
    auto Miss=[&](const TCHAR* Why){Finish(false,Why);};
    if(Name.Contains(TEXT("Examine")))
    {
        const float Wait=Seconds-MarkSeconds;
        auto Next=[&](int Step){RouteStep=Step;MarkSeconds=Seconds;};
        if(!RouteStep)
        {
            if(!J.Path.IsEmpty() || J.bWritable){Miss(TEXT("Writable satchel"));return;}
            for(const auto& R:J.Tales)J.Satchel.Add(R.Clue);
            Key(EKeys::B);Key(EKeys::R);
            if(!J.bMenu || J.bDiary || J.bStudy || J.Riddle() || J.Page!=0 || J.Listing.Num()!=10)
            {Miss(TEXT("Plain article responded to an exhibit command"));return;}
            Index=0;Next(1);return;
        }
        if(RouteStep==1 && Name.Contains(TEXT("Only")))
            while(J.Tales.IsValidIndex(Index) && !Name.Contains(J.Tales[Index].Clue))++Index;
        if(Index>=J.Tales.Num())
        {
            Key(EKeys::Escape);
            Peak(TEXT("studies"),Lessons.Num());
            const bool Covered=Name.Contains(TEXT("Only"))?Lessons.Num()>0:Lessons.Num()==J.Tales.Num();
            Finish(Covered && !J.bMenu && J.Path.IsEmpty() && !J.bWritable && J.Satchel.Num()==10,
                TEXT("Handling the evidence, interrupting the turn, restoring, finding the story"));
            return;
        }
        const FString Clue=J.Tales[Index].Clue;
        if(RouteStep==1)
        {
            for(int K=0;K<10 && J.Selected() && J.Selected()->Key!=Clue;++K)Key(EKeys::Down);
            if(!J.Selected() || J.Selected()->Key!=Clue || !J.Riddle() || J.Fold!=0. || J.bStudy || J.bAlign)
            {Miss(TEXT("Wrong exhibit or stale study"));return;}
            Next(2);return;
        }
        if(RouteStep==2)
        {
            if(Wait<.752f)return;
            if(!GUsingNullRHI && J.Profile!=Clue){Miss(TEXT("First view not captured"));return;}
            Plate(0,Clue+TEXT("Before"));
            Next(3);return;
        }
        if(RouteStep==3)
        {
            if(Wait<.26f)return;
            Key(Index%2?EKeys::Gamepad_FaceButton_Left:EKeys::R);
            if(!J.bStudy || !J.bAlign){Miss(TEXT("Study did not start"));return;}
            Next(4);return;
        }
        if(RouteStep==4)
        {
            if(Wait<.49f)return;
            if(J.Fold<=.2 || J.Fold>=.86){Miss(TEXT("No intermediate shape"));return;}
            Plate(0,Clue+TEXT("Bind"));
            Next(5);return;
        }
        if(RouteStep==5)
        {
            if(Wait<.98f)return;
            if(J.Fold!=1. || !J.Reading() || J.bAlign || !J.bStudy ||
                (!GUsingNullRHI && (J.Profile!=Clue || (Clue!=TEXT("GourdCap") && J.Drawn!=1.))))
            {Miss(TEXT("No completed reading"));return;}
            Plate(0,Clue+TEXT("Read"));Next(6);return;
        }
        if(RouteStep==6)
        {
            if(Wait<1.22f)return;
            Key(Index%2?EKeys::Q:EKeys::Gamepad_Special_Left);
            if(!J.bTurningOver){Miss(TEXT("Half-turn key ignored"));return;}
            Next(9);return;
        }
        if(RouteStep==9)
        {
            if(Wait<.742f)return;
            if(J.Turned!=1.){Miss(TEXT("Incomplete half-turn"));return;}
            Plate(0,Clue+TEXT("Over"));
            Next(10);return;
        }
        if(RouteStep==10)
        {
            if(Wait<1.016f)return;
            const double Scale=J.Zoom,Angle=J.Yaw;
            Key(EKeys::MouseScrollUp);Key(EKeys::J);
            if(J.Zoom<=Scale || J.Yaw==Angle || !J.bStudy || J.Fold!=1.)
            {Miss(TEXT("Study locked the turntable"));return;}
            Key(EKeys::R);Next(7);return;
        }
        if(RouteStep==7)
        {
            if(Wait<.34f)return;
            const double Stop=J.Fold;
            if(Stop>=1. || Stop<=.0 || J.bStudy || !J.bAlign)
            {Miss(TEXT("Could not close the leaf"));return;}
            Key(EKeys::R);Key(EKeys::L);
            if(J.bAlign || !J.bStudy || J.Fold!=Stop){Miss(TEXT("Interrupted study snapped"));return;}
            Next(8);return;
        }
        if(Wait<.698f)return;
        if(J.Fold!=1. || J.bAlign || !J.bStudy || J.Turned!=0.){Miss(TEXT("Stopped study never returned"));return;}
        Key(EKeys::RightMouseButton);
        if(J.Fold!=.0 || J.Zoom!=1. || J.bStudy || J.bAlign){Miss(TEXT("Reset left the case open"));return;}
        Key(EKeys::Enter);
        if(!J.bDiary || J.Book!=Index){Miss(TEXT("Opened a different story"));return;}
        Key(EKeys::B);
        if(!J.bMenu || J.bDiary || !J.Selected() || J.Selected()->Key!=Clue)
        {Miss(TEXT("Lost this article after reading"));return;}
        Lessons.Add(Clue);++Index;Next(1);return;
    }
    if(Name.Contains(TEXT("Witness")))
    {
        const float Wait=Seconds-MarkSeconds;
        auto Next=[&](int Step){RouteStep=Step;MarkSeconds=Seconds;};
        if(!RouteStep)
        {
            Key(EKeys::N);
            if(!J.bMenu || !J.bDiary || J.Trail>=0 || !J.Path.IsEmpty() || J.bWritable)
            {Miss(TEXT("The witness journey needs a new isolated folio"));return;}
            Next(1);return;
        }
        if(RouteStep==1)
        {
            if(Wait<.48f)return;
            const auto& T=J.Tales[J.Book];
            if(T.Found() || J.Recall() || !T.Cast.IsValidIndex(J.Seek) || J.Trail==J.Book)
            {Miss(TEXT("Looking at a lead must not start its tale"));return;}
            Key(EKeys::T);
            if(J.Trail!=J.Book || J.Guide!=T.Trace.Body || !J.Destination.Equals(T.Trace.Stand,.1) ||
               T.Found() || !J.Objective.Contains(T.Trace.Title)){Miss(TEXT("Lost trace guide"));return;}
            Key(EKeys::T);
            if(J.Trail>=0 || !J.Guide.IsEmpty()){Miss(TEXT("Could not cancel the trace guide"));return;}
            Trait(TEXT("places"));
            TSet<int32> Seen;
            for(int32 K=0;K<T.Cast.Num();++K)
            {
                Key(EKeys::Q);
                if(!T.Cast.IsValidIndex(J.Seek) || Seen.Contains(J.Seek))
                {Miss(TEXT("Could not visit each name"));return;}
                Seen.Add(J.Seek);
                const auto& A=T.Cast[J.Seek];
                Key(EKeys::Enter);
                if(J.Trail!=J.Book || J.Guide!=A.Key || !J.Destination.Equals(T.Point(A).Stand,.1) ||
                   !J.Objective.Contains(A.Name) || J.Recall() || T.Found())
                {Miss(TEXT("Target, name and active station disagree"));return;}
                Trait(TEXT("leads"));
            }
            if(J.Book==3)
            {
                Key(EKeys::Q);Key(EKeys::Enter);
                if(J.Guide!=TEXT("Shi")){Miss(TEXT("Did not keep the boat passenger"));return;}
                Next(2);return;
            }
            Key(EKeys::Enter);
            if(J.Trail>=0 || !J.Guide.IsEmpty()){Miss(TEXT("Could not cancel the guide"));return;}
            if(J.Book==J.Tales.Num()-1)
            {
                Key(EKeys::N);
                Finish(!J.bMenu && J.Trail<0 && J.Change==4 && J.Satchel.Num()==4 &&
                    Traits.FindRef(TEXT("leads"))==17,TEXT("All opening speakers, old and new ink, a veiled guide, open map and cancellation"));
                return;
            }
            Key(EKeys::Down);Next(1);return;
        }
        if(RouteStep==2)
        {
            if(Wait<.67f)return;
            Plate(0,TEXT("Guide"));
            const auto Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"));
            if(!J.bIsolated || !FPaths::IsUnderDirectory(RootFolder,Dir))
            {Miss(TEXT("Not an isolated journal"));return;}
            J.Path=RootFolder/TEXT("Witness.json");J.bWritable=true;J.Persist();
            FRiverJournal Reader;
            Reader.Ware=J.Ware;Reader.Tales=J.Tales;Reader.Path=J.Path;
            const bool Saved=J.bWritable;
            J.bWritable=false;J.Path.Reset();
            if(!Saved || !Reader.Restore() || Reader.Trail!=3 || Reader.Guide!=TEXT("Shi"))
            {Miss(TEXT("Not tracking the same person after reload"));return;}
            Reader.Direct(H,Reader.Trail);
            if(Reader.Objective!=J.Objective || !Reader.Destination.Equals(J.Destination,.1))
            {Miss(TEXT("Tracking a stale position"));return;}
            Key(EKeys::Escape);Next(3);return;
        }
        if(RouteStep==3)
        {
            if(Wait<.58f)return;
            Plate(0,TEXT("Along"));Next(4);return;
        }
        if(RouteStep==4)
        {
            if(Wait<.34f)return;
            P->ShowMap();
            if(!P->bMap || P->Scroll.Known(FRiverScroll::Site(J.Destination*.01)))
            {Miss(TEXT("Journal lifted the mist"));return;}
            Next(5);return;
        }
        if(Wait<1.52f)return;
        if(RouteStep==5){Plate(0,TEXT("Closed"));Next(6);return;}
        if(RouteStep==6)
        {
            P->Scroll.Arrange(*P,FRiverScroll::All);
            P->Scroll.Arrange(*P,FRiverScroll::All);
            Next(7);return;
        }
        if(RouteStep==7)
        {
            if(!P->Scroll.Known(FRiverScroll::Site(J.Destination*.01)) || J.Guide!=TEXT("Shi"))
            {Miss(TEXT("Lost an unobscured guide"));return;}
            Plate(0,TEXT("Revealed"));Next(8);return;
        }
        if(RouteStep==8)
        {
            P->ShowMap();Key(EKeys::N);
            if(!J.bMenu || !J.bDiary || J.Book!=3 || J.Seek!=1)
            {Miss(TEXT("The folio forgot its guide"));return;}
            Key(EKeys::T);
            J.Path=RootFolder/TEXT("Stand.json");J.bWritable=true;J.Persist();
            FRiverJournal Reader;
            Reader.Ware=J.Ware;Reader.Tales=J.Tales;Reader.Path=J.Path;
            const bool Saved=J.bWritable;
            J.bWritable=false;J.Path.Reset();
            if(!Saved || !Reader.Restore() || Reader.Trail!=3 || Reader.Guide!=J.Tales[3].Trace.Body)
            {Miss(TEXT("Not tracking the same furniture after reload"));return;}
            Reader.Direct(H,Reader.Trail);
            if(!J.Destination.Equals(J.Tales[3].Trace.Stand,.1) || Reader.Objective!=J.Objective ||
                !Reader.Destination.Equals(J.Destination,.1))
            {Miss(TEXT("Guide did not follow the reader's current standing position"));return;}
            Next(9);return;
        }
        if(RouteStep==9){Plate(0,TEXT("Trace"));Next(10);return;}
        if(RouteStep==10){Key(EKeys::Escape);P->ShowMap();Next(11);return;}
        if(RouteStep==11){Plate(0,TEXT("Stand"));Next(12);return;}
        P->ShowMap();Key(EKeys::N);Key(EKeys::T);
        if(J.Trail>=0 || J.Book!=3 || !J.bMenu){Miss(TEXT("Cannot dismiss furniture"));return;}
        Key(EKeys::Down);Next(1);return;
    }
    const bool Long=Name.Contains(TEXT("Album"));
    if(!RouteStep)
    {
        Key(EKeys::B);
        if(!J.bMenu || J.bDiary || J.Listing.Num()!=4 || J.bWritable || !J.Path.IsEmpty())
        {Miss(TEXT("Opening the satchel touched the live profile or has an unexpected item"));return;}
        RouteStep=1;MarkSeconds=Seconds;return;
    }
    const float T=Seconds-MarkSeconds;
    if(T<(RouteStep>=10?.115f:.34f))return;
    MarkSeconds=Seconds;
    if(RouteStep==1)
    {
        Plate(0,TEXT("First"));
        if(!GUsingNullRHI && (!J.Mannequin || J.Captures<1 || !H.Specimen)){Miss(TEXT("No item preview"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==2)
    {
        Key(EKeys::Right);Key(EKeys::Right);Key(EKeys::Down);Key(EKeys::Enter);
        if(!P->Steel.IsValid() || P->Steel->BladeId!=TEXT("ReedDagger") || P->Steel->TipCm>77. || P->Steel->RateFactor<=1.)
        {Miss(TEXT("Short blade failed to equip"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==3)
    {
        Plate(0,TEXT("Scissors"));++RouteStep;return;
    }
    if(RouteStep==4)
    {
        Key(EKeys::MouseScrollUp);Key(EKeys::J);Key(EKeys::O);
        if(J.Zoom<=1. || J.Tilt>=0.){Miss(TEXT("Inspection input failed"));return;}
        Key(EKeys::RightMouseButton);
        if(J.Zoom!=1.){Miss(TEXT("Cabinet failed to reset"));return;}
        Key(EKeys::Right);
        if(J.Selected() || J.Page!=3){Miss(TEXT("Empty tab returned an item"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==5){Plate(0,TEXT("Empty"));++RouteStep;return;}
    if(RouteStep==6)
    {
        Key(EKeys::N);Key(EKeys::Enter);
        if(!J.bDiary || J.Trail!=0 || J.Objective.IsEmpty()){Miss(TEXT("No guide"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==7){Plate(0,TEXT("Stories"));++RouteStep;return;}
    if(RouteStep==8)
    {
        Key(EKeys::Escape);
        if(J.bMenu || P->bQuitConfirm){Miss(TEXT("Input leaked through the menu"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==9)
    {
        Plate(0,TEXT("Tracking"));RouteStep=91;return;
    }
    if(RouteStep==91)
    {
        for(const auto& A:J.Ware)J.Satchel.Add(A.Key);
        Key(EKeys::B);
        Key(EKeys::Left);Key(EKeys::Left);Key(EKeys::Left);
        if(J.Page || J.Listing.Num()!=J.Ware.Num()){Miss(TEXT("Missing entries after a tab change"));return;}
        J.Row=0;J.Detail(H,true);
        Index=0;
        RouteStep=10;return;
    }
    if(RouteStep==10)
    {
        if(!J.Selected() || J.Selected()->Key!=J.Ware[Index].Key){Miss(TEXT("List did not follow input"));return;}
        const auto& A=J.Ware[Index];
        River::FHandwork Mesh;
        River::Effigy(A,Mesh);
        if(Mesh.Faces.Num()<40 || Mesh.P.Num()!=Mesh.N.Num()){Finish(false,A.Key);return;}
        for(auto V:Mesh.P)if(V.ContainsNaN()){Finish(false,A.Key);return;}
        for(int V:Mesh.Faces)if(!Mesh.P.IsValidIndex(V)){Finish(false,A.Key);return;}
        uint32 Hash=FCrc::MemCrc32(Mesh.P.GetData(),Mesh.P.Num()*sizeof(FVector));
        Hash=FCrc::MemCrc32(Mesh.Tints.GetData(),Mesh.Tints.Num()*sizeof(FLinearColor),Hash);
        const auto Fingerprint=FString::Printf(TEXT("%08X"),Hash);
        if(Lessons.Contains(Fingerprint)){Finish(false,TEXT("Repeated specimen ")+A.Key);return;}
        Lessons.Add(Fingerprint);
        if(!InspectCase()){Finish(false,A.Key);return;}
        if(Long || Index==2 || A.Key==TEXT("BoatSong") || A.Key==TEXT("Roll") || A.Key==TEXT("Splice") ||
            A.Key==TEXT("EarCup") || A.Key==TEXT("Overstep") || A.Key==TEXT("Firefly") || A.Key==TEXT("Puppet") || A.Key==TEXT("ClayPrint"))
            Plate(0,TEXT("View")+A.Key);
        Peak(TEXT("largest_model"),Mesh.Faces.Num()/3);
        if(A.Kind==5 && !J.Wear(H,A.Key)){Miss(TEXT("Could not wear charm"));return;}
        if(A.Key==TEXT("Firefly") && !GUsingNullRHI && (!J.Lamp || !J.Lamp->IsVisible())){Miss(TEXT("No firefly"));return;}
        ++RouteStep;return;
    }
    if(RouteStep==11)
    {
        if(J.Selected()->Key==TEXT("EarCup"))
        {
            if(J.Tilt>-42.){Miss(TEXT("Missing the paired egrets"));return;}
            for(int K=0;K<15;++K)Key(EKeys::U);
            if(J.Tilt<73.){Miss(TEXT("The seal beneath the foot is hidden"));return;}
        }
        else for(int K=0;K<16;++K)Key(EKeys::J);
        if(J.Selected()->Form==TEXT("Ledger"))Key(EKeys::MouseScrollUp);
        ++RouteStep;return;
    }
    if(RouteStep==12)
    {
        const auto& A=J.Ware[Index];
        if(!InspectCase()){Finish(false,TEXT("Reverse ")+A.Key);return;}
        if(Long || A.Key==TEXT("BoatSong") || A.Key==TEXT("EarCup") || A.Key==TEXT("Puppet"))Plate(0,TEXT("Back")+A.Key);
        RouteStep=13;return;
    }
    if(RouteStep==13)
    {
        if(++Index==J.Ware.Num())
        {
            Key(EKeys::Escape);
            Peak(TEXT("specimens"),Lessons.Num());
            Peak(TEXT("captures"),J.Captures);
            Finish(Lessons.Num()==J.Ware.Num() && !J.bMenu && (GUsingNullRHI || J.Captures>=2*J.Ware.Num()),TEXT("Real controller, every article, turntable and categories"));return;
        }
        Key(EKeys::Down);
        RouteStep=10;return;
    }
}

void ARiverProbe::JournalFittings(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    auto Key=[&](FKey K){CabinetKey(P,K);};
    auto Next=[&](int Step){MarkSeconds=Seconds;RouteStep=Step;};
    auto Miss=[&](const TCHAR* Why){Finish(false,FString(Why)+TEXT(" ")+FString::FromInt(Index));};
    auto Closed=[&](){
        return !J.bFitting && (!J.DressForm || !J.DressForm->IsVisible()) &&
            (!J.TrialCoat || (!J.TrialCoat->IsVisible() && !J.TrialCoat->IsComponentTickEnabled() &&
                (!J.TrialCoat->LeftShoulder || !J.TrialCoat->LeftShoulder->IsVisible()) &&
                (!J.TrialCoat->RightShoulder || !J.TrialCoat->RightShoulder->IsVisible()))) &&
            (!J.TrialBlade || !J.TrialBlade->IsVisible());
    };
    auto Original=[&](){
        return P->Steel.IsValid() && P->Robe && J.Blade==TEXT("OldJian") && J.Dress==TEXT("Heron") &&
            P->bNightPost && P->Robe->Swatch==0 && P->Steel->BladeId==J.Blade;
    };
    const double Wait=Seconds-MarkSeconds;
    if(RouteStep==0)
    {
        if(!Original() || J.bWritable || !J.Path.IsEmpty()){Miss(TEXT("Need new clothes"));return;}
        for(const auto& A:J.Ware)J.Satchel.Add(A.Key);
        if(Name.Contains(TEXT("Court")))Stand(FVector(-6982.,-10814.,1.5),-90.f);
        Index=0;Next(1);return;
    }
    if(RouteStep==1)
    {
        if(Wait<.7)return;
        Key(EKeys::B);Next(2);return;
    }
    if(RouteStep==2)
    {
        if(Wait<.389)return;
        if(!J.bMenu || !Closed() || !Original() || !InspectCase()){Miss(TEXT("First optical bench"));return;}
        Key(EKeys::R);Next(3);return;
    }
    if(RouteStep>=3 && RouteStep<=5)
    {
        const auto* A=J.Selected();
        if(!A || !Original() || !J.bFitting || A->Key!=J.Ware[Index].Key || A->Kind>1)
        {Miss(TEXT("Trial changed real equipment"));return;}
        if(Wait<.783)return;
        if(!GUsingNullRHI)
        {
            const bool Train=A->Kind==0 && A->Key!=TEXT("Reed");
            if(!J.DressForm || !J.TrialCoat || J.TrialItem!=A->Key || J.TrialCoat->IsVisible()!=Train ||
               J.DressForm->IsVisible()!=(A->Kind==0) || (A->Kind==1 && (!J.TrialBlade || !J.TrialBlade->IsVisible())) ||
               !InspectCase())
            {Miss(TEXT("No trial reflection"));return;}
            if(Train && (J.TrialCoat->MaxStrain>.116 || J.TrialCoat->MaxReach>145.))
            {Miss(TEXT("Tailoring collapsed at the mirror"));return;}
        }
        // UE takes the plate at end of frame, after processing all input.
        // Keep both the item label and its camera still until then.
        if(RouteStep==5 && J.Zoom<2.){Miss(TEXT("Lost the cuff close-up"));return;}
        const TCHAR* Side=RouteStep==3?TEXT("Try"):RouteStep==4?TEXT("Turn"):TEXT("Loom");
        Plate(0,FString(Side)+A->Key);Next(RouteStep+10);return;
    }
    if(RouteStep>=13 && RouteStep<=15)
    {
        if(Wait<.09)return;
        if(RouteStep==13){Key(EKeys::Q);Next(4);return;}
        if(RouteStep==14)
        {
            if(Index==2 || Index==3 || Index==4 || Index==5 || Index==9)
            {
                for(int Step=0;Step<6;++Step)Key(EKeys::MouseScrollUp);
                for(int Step=0;Step<5;++Step)Key(Index==3 || Index==9?EKeys::O:EKeys::U);
                Next(5);return;
            }
        }
        if(RouteStep==15)
        {
            Key(EKeys::RightMouseButton);Trait(TEXT("fitting_details"));
        }
        Trait(TEXT("fittings"));Key(EKeys::Down);++Index;
        if(Index<12)Next(3);else Next(6);
        return;
    }
    if(Wait<.48)return;
    if(RouteStep==6)
    {
        if(!Closed() || !Original() || !InspectCase()){Miss(TEXT("The robe persisted over a story clue"));return;}
        Key(EKeys::Up);Key(EKeys::Gamepad_FaceButton_Left);
        Next(7);return;
    }
    if(RouteStep==7)
    {
        if(!J.bFitting || !Original()){Miss(TEXT("Could not borrow a sword"));return;}
        Key(EKeys::N);
        if(!J.bDiary || !Closed() || !Original()){Miss(TEXT("Left the fitting room with a sword"));return;}
        Key(EKeys::B);Key(EKeys::Right);
        for(int Step=0;Step<3;++Step)Key(EKeys::Down);
        Key(EKeys::R);Next(8);return;
    }
    if(RouteStep==8)
    {
        if(!J.bFitting || !Original() || !J.Selected() || J.Selected()->Key!=TEXT("CloudSilk"))
        {Miss(TEXT("The next mirror"));return;}
        Key(EKeys::Enter);
        if(J.Dress!=TEXT("CloudSilk") || P->Robe->Swatch!=2){Miss(TEXT("Wear on confirmation"));return;}
        Key(EKeys::Down);Next(9);return;
    }
    if(RouteStep==9)
    {
        Key(EKeys::Escape);
        if(!Closed() || P->Robe->Swatch!=2 || J.Dress!=TEXT("CloudSilk") || J.bMenu)
        {Miss(TEXT("Dismissal replaced a confirmed coat"));return;}
        Next(10);return;
    }
    Finish(J.Path.IsEmpty() && !J.bWritable && Traits.FindRef(TEXT("fittings"))==12 &&
           Traits.FindRef(TEXT("fitting_details"))==5 && J.Satchel.Num()==J.Ware.Num() && P->Robe->Swatch==2 &&
           (GUsingNullRHI || Traits.FindRef(TEXT("case_inspections"))>=31),
           TEXT("Try six coats and six blades, zoom, cancel, tab, confirm, exit"));
}

void ARiverProbe::JournalGear(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(!P->Steel.IsValid() || !P->Robe){Finish(false,TEXT("No wardrobe"));return;}
    const auto& A=J.Ware[Index];
    if(RouteStep==0)
    {
        if(A.Kind>1)
        {
            Finish(Index==12 && Traits.FindRef(TEXT("costumes"))==6 && Traits.FindRef(TEXT("blades"))==6,
                TEXT("Check attached gear and time all six attacks"));return;
        }
        Stand(FVector(-6982.,-10814.,1.5),-90.f);
        J.Satchel.Add(A.Key);
        J.Wear(H,TEXT("Heron"),false);
        if(!J.Wear(H,A.Key,false) || !J.Equipped(A)){Finish(false,A.Key);return;}
        if(A.Kind==1 && (!P->Steel->Sword || P->Steel->BladeId!=A.Key || P->Steel->TipCm!=River::BladeLength(A.Key)))
        {Finish(false,TEXT("Sword did not change"));return;}
        MarkSeconds=Seconds;RouteStep=1;
        if(A.Kind==0)Trait(TEXT("costumes"));else Trait(TEXT("blades"));
        return;
    }
    const auto Delta=Seconds-MarkSeconds;
    if(A.Kind==0)
    {
        if(Delta<.82f)return;
        const auto Expected=A.Key!=TEXT("Reed");
        if(P->bNightPost!=Expected || P->Robe->IsVisible()!=Expected || (P->Robe->Swatch>0)!=(Index>=2))
        {Finish(false,A.Key);return;}
        const auto Pos=P->GetActorLocation();
        const bool Rear=Delta>1.48f;
        Scope(Pos+FVector(74.,Rear?262.:-263.,31.),Pos+FVector(.0,.0,-1.),68.);
        if(Delta>1.181f && !Rear)Plate(0,TEXT("Front")+A.Key);
        if(Delta>1.786f)Plate(0,TEXT("Back")+A.Key);
        if(Name.Contains(TEXT("Needle")) && Expected)
        {
            if(Delta>2.01f)
            {
                const auto& Coat=*P->Robe;
                const FVector RearHem=Coat.Hem(0)-Coat.GetComponentLocation();
                if(RearHem.ContainsNaN() || -RearHem.Z<42. || -RearHem.Z>107. || Coat.MaxStrain>.116)
                {Finish(false,TEXT("Invalid drape ")+A.Key);return;}
                Peak(*(TEXT("drop_cm_")+A.Key),-RearHem.Z);
                const auto Point=Coat.GetComponentLocation()+FVector(0.,19.,-31.);
                Scope(Point+FVector(18.,152.,21.),Point,55.f);
                if(Delta>2.51f)Plate(0,TEXT("Sew")+A.Key);
            }
            if(Delta<2.81f)return;
        }
        if(Delta>2.1f){RouteStep=0;++Index;}
        return;
    }
    if(RouteStep==1 && Delta>.29f)
    {
        OldReplies=P->Steel->Finished;
        P->Steel->Attack();
        ++RouteStep;
    }
    if(Delta>.397f)
    {
        if(P->Steel->IsSharp())Plate(0,TEXT("Edge")+A.Key);
        if(P->Steel->Finished>OldReplies)
        {
            Peak(*(TEXT("elapsed_")+A.Key),Delta);
            P->Steel->Cancel();
            RouteStep=0;++Index;
        }
        else if(Delta>3.1f)Finish(false,A.Key);
    }
}

// Editorial walks. Unlike the exhaustive state checks these start with
// nothing but the four opening objects, a closed notebook and the tea shop
// spawn. A direction target is only a stick input, never a new transform.
#if !UE_BUILD_SHIPPING
void ARiverProbe::JournalTrek(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    const int32 I=J.Tales.IndexOfByPredicate([&](const auto& Story)
    {
        return Name.Contains(TEXT("Trek")+Story.Key);
    });
    if(!J.Tales.IsValidIndex(I)){Finish(false,TEXT("Unknown editorial walk"));return;}
    auto& Story=J.Tales[I];
    auto* Camera=P->GetController();
    auto* Motor=P->GetCharacterMovement();
    const FVector Foot=P->GetActorLocation()-FVector(0.,0.,92.);
    const bool bHear=Name.Contains(TEXT("Hear"));
    auto Key=[&](FKey K){CabinetKey(P,K);};
    auto FlushPath=[&]()
    {
        return FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Footpath.csv")),
            FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    };
    if(!RouteAction)
    {
        const FString Path=Name.Contains(TEXT("Proof"))?RootFolder/TEXT("Walk.txt"):
            FPaths::ProjectDir()/TEXT("Design/Walks")/(Story.Key+TEXT(".txt"));
        TArray<FString> Lines;
        if(!Camera || !Motor || !FFileHelper::LoadFileToStringArray(Lines,*Path) ||
           J.Trail!=INDEX_NONE || Story.Found() || J.Satchel.Num()!=4 || J.bMenu ||
           !Foot.Equals(FVector(-3100.,-150.,0.),2.5))
        {Finish(false,TEXT("Need a new tea shop arrival and a known itinerary"));return;}
        Route.Reset();
        for(auto& Line:Lines)
        {
            Line.TrimStartAndEndInline();
            if(Line.IsEmpty() || Line.StartsWith(TEXT("#")))continue;
            TArray<FString> Words;
            Line.ParseIntoArrayWS(Words);
            if(Words.Num()<2){Finish(false,TEXT("Unfinished walk entry"));return;}
            FVector Go=FVector::ZeroVector;
            if(Words[0].IsNumeric())
            {
                if(Words.Num()>3 || !Words[1].IsNumeric() || (Words.Num()==3 && !Words[2].IsNumeric()))
                {Finish(false,TEXT("Bad path coordinates"));return;}
                Go={FCString::Atod(*Words[0]),FCString::Atod(*Words[1]),Words.Num()==3?FCString::Atod(*Words[2]):0.};
                Route.Add({Go*100.,TEXT("to"),Line});
            }
            else Route.Add({Go,Words[0],Line.RightChop(Words[0].Len()+1)});
        }
        // Probes normally suppress ordinary input. Keep the same E and
        // 1–3 bindings as an interactive session even for a short case name.
        P->EnableInput(CastChecked<APlayerController>(Camera));
        TreadLog={TEXT("seconds,index,step,x_m,y_m,z_m,heading,guide,scene")};
        Last=Foot;Index=RouteStep=0;HaltTime=0;MarkSeconds=Seconds;RouteAction=1;
        return;
    }
    if(!Route.IsValidIndex(Index))
    {
        Peak(TEXT("roles"),CourtCues.Num());Peak(TEXT("moves"),J.Transfers);
        Peak(TEXT("earned"),J.Change-4);Peak(TEXT("item_count"),J.Satchel.Num());
        Peak(TEXT("story_length"),Story.Route.Num());
        const bool bPass=FlushPath() && Story.Now().bEnd && CourtCues.Num()==Story.Cast.Num() &&
            Traits.FindRef(TEXT("read_before"))==1 && Traits.FindRef(TEXT("read_after"))==1 &&
            Story.Endings.Num()==1 && J.Change==7+2*Traits.FindRef(TEXT("chests")) && P->Mode==ERunnerMove::Free &&
            H.Selected<0 && !J.Parting.bOpen && !J.bMenu && !J.Timed();
        Finish(bPass,TEXT("Tea shop on foot, trace, witnesses, ending and changed trace"));
        return;
    }
    auto& Leg=Route[Index];
    const float Delta=Seconds-MarkSeconds;
    auto Fail=[&](const FString& Reason)
    {
        FlushPath();
        const auto* Closest=H.Nearest();
        const auto Log=FString::Printf(TEXT("%s (#%d %s %s +%d) at %s toward %s nearest %s scene %s"),
            *Reason,Index,*Leg.Label,*Leg.Action,RouteStep,*Foot.ToCompactString(),*Leg.Goal.ToCompactString(),
            Closest?*Closest->Tag:TEXT("-"),*Story.Now().Id);
        UE_LOG(LogTemp,Display,TEXT("BIAN footpath stopped %s"),*Log);
        Finish(false,Log);
    };
    auto Record=[&]()
    {
        TreadLog.Add(FString::Printf(TEXT("%.3f,%d,%d,%.3f,%.3f,%.3f,%.2f,%s,%s"),
            Seconds,Index,RouteStep,Foot.X*.01,Foot.Y*.01,Foot.Z*.01,
            Camera->GetControlRotation().Yaw,*J.Guide,*Story.Now().Id));
    };
    if(Frame%6==0)Record();
    auto Advance=[&](int32 Step)
    {
        Record();RouteStep=Step;MarkSeconds=Seconds;HaltTime=0.f;
    };
    auto Next=[&]()
    {
        Advance(0);
        UE_LOG(LogTemp,Display,TEXT("BIAN on foot %d %s %s scene=%s time=%.2f"),
            Index,*Leg.Label,*Leg.Action,*Story.Now().Id,Seconds);
        ++Index;
    };
    if(Delta>65.f){Fail(TEXT("Step timeout"));return;}
    const double Travel=FVector::Dist(Foot,Last);
    Last=Foot;
    if(Travel>39.){Fail(TEXT("Movement discontinuity"));return;}
    if(RouteStep<=1)Distance+=Travel;
    Peak(TEXT("max_step_cm"),Travel);
    Peak(TEXT("elevation_m"),Foot.Z*.01);
    const bool bRead=Leg.Label==TEXT("read"),bTake=Leg.Label==TEXT("take");
    const bool bTo=Leg.Label==TEXT("to");
    if(Leg.Label==TEXT("seek"))
    {
        const bool bClue=Leg.Action==TEXT("trace");
        const auto Expected=bClue?Story.Trace.Body:Leg.Action;
        if(!RouteStep)
        {
            Key(EKeys::N);
            if(!J.bMenu || !J.bDiary){Fail(TEXT("Notebook closed"));return;}
            for(int K=0;K<J.Tales.Num() && J.Book!=I;++K)Key(EKeys::Down);
            if(J.Book!=I){Fail(TEXT("Cannot turn to lead"));return;}
            if(Name.Contains(TEXT("Ropes")))
            {
                const int Initial=J.Seek;
                if(!Story.Found() && J.BoatAvailable(H)){Fail(TEXT("Premature painting"));return;}
                if(Story.Found())
                {
                    Key(EKeys::G);
                    if(!J.Flood.Showing() || !J.bDiary ||
                        (Story.Now().Id==TEXT("cable") && J.Flood.Known()))
                    {Fail(TEXT("Summary exposed a later event"));return;}
                    Key(EKeys::Four);Key(EKeys::G);
                    if(J.Flood.Showing() || H.FerrySilk || J.Seek!=Initial || J.Book!=I || !J.bMenu)
                    {Fail(TEXT("Painting changed notebook"));return;}
                    Trait(TEXT("leaf_summaries"));
                }
            }
            if(!bClue)
            {
                auto AtName=[&](){return Story.Cast.IsValidIndex(J.Seek) && Story.Cast[J.Seek].Key==Expected;};
                for(int K=0;K<Story.Cast.Num() && !AtName();++K)Key(EKeys::Q);
                if(!AtName()){Fail(TEXT("Cannot turn to witness"));return;}
            }
            if(J.Trail!=I || J.Guide!=Expected)Key(bClue?EKeys::T:EKeys::Enter);
            if(J.Trail!=I || J.Guide!=Expected){Fail(TEXT("Lost the selected lead"));return;}
            Advance(1);return;
        }
        if(Name.Contains(TEXT("Ropes")) && Name.Contains(TEXT("HUD")) && Delta>.13f)
            Plate(0,TEXT("Diary_")+Story.Now().Id);
        if(Delta<(bHear?1.35f:.19f))return;
        Key(EKeys::N);
        if(J.bMenu || J.Guide!=Expected){Fail(TEXT("Could not follow lead"));return;}
        Trait(TEXT("leads"));Next();return;
    }
    TArray<FString> Parts;
    if(!bTo)Leg.Action.ParseIntoArrayWS(Parts);
    int32 Site=INDEX_NONE;
    if(bRead)Site=Story.Trace.Index;
    else if(bTake)
    {
        if(const auto* Item=J.Caches.FindByPredicate([&](const auto& K){return K.Key==Leg.Action;}))Site=Item->Site;
    }
    else if(!bTo)
    {
        if(Leg.Label!=TEXT("talk") || Parts.Num()<2)
        {Fail(TEXT("Unknown verb"));return;}
        if(const auto* A=Story.Cast.FindByPredicate([&](const auto& K){return K.Key==Parts[0];}))Site=A->Site;
    }
    if(!bTo && !H.Sites.IsValidIndex(Site)){Fail(TEXT("No such meeting"));return;}
    if(!RouteStep)
    {
        if(P->Mode!=ERunnerMove::Free || H.Selected>=0 || J.bMenu || J.Parting.bOpen)
        {Fail(TEXT("Player not free"));return;}
        if(!bTo)
        {
            Leg.Goal=H.Sites[Site].Mark;
            const auto Initial=bRead?Parts[0]:bTake?Story.Now().Id:Parts[1];
            if(Initial!=Story.Now().Id){Fail(TEXT("Manuscript mismatch"));return;}
            if(!bTake && (J.Trail!=I || J.Guide!=(bRead?Story.Trace.Body:Parts[0]) ||
                !Leg.Goal.Equals(J.Destination,.1))){Fail(TEXT("Marker is not at destination"));return;}
        }
        const auto Gap=Leg.Goal-Foot;
        if(Gap.Size2D()<(bTo?18.:21.) && FMath::Abs(Gap.Z)<31.)
        {
            Trait(TEXT("waypoints"));
            if(bTo){Next();return;}
            P->StrideOff();
            Advance(1);return;
        }
        HaltTime=Travel<.65?HaltTime+Dt:0.f;
        if(HaltTime>1.73f || (Gap.Size2D()<14. && FMath::Abs(Gap.Z)>95.))
        {Fail(TEXT("Walk obstructed"));return;}
        P->StrideOn();
        const double Grade=Gap.GetSafeNormal().Z;
        const auto Look=Gap.GetSafeNormal2D().Rotation().Yaw;
        FRotator Aim(-10.+FMath::Clamp(Grade*15.,-9.,10.),Look,0.);
        Camera->SetControlRotation(FMath::RInterpTo(Camera->GetControlRotation(),Aim,Dt,4.35f));
        const FVector Steer=(Gap-Motor->Velocity*.105).GetSafeNormal2D();
        P->AddMovementInput(Steer,FMath::Clamp(Gap.Size2D()/173.,.258,1.));
        return;
    }
    const auto Picture=Story.Key+TEXT("_")+FString::FromInt(Index)+TEXT("_");
    auto Shot=[&](const FString& Label)
    {
        if(Name.Contains(TEXT("HUD")))Plate(0,Picture+Label);
    };
    if(RouteStep==1)
    {
        auto Aim=FRotator(-9.,H.Sites[Site].Face,0.);
        Camera->SetControlRotation(FMath::RInterpTo(Camera->GetControlRotation(),Aim,Dt,5.f));
        if(Delta<(bHear?.89f:.45f))return;
        if(H.Nearest()!=&H.Sites[Site]){Fail(TEXT("Approached wrong interaction"));return;}
        // Notebook keys are handled immediately by InputKey. Gameplay
        // bindings are consumed on the next player input pass.
        Key(EKeys::E);Advance(10);return;
    }
    if(RouteStep==10)
    {
        if(Delta<.14f)return;
        if(H.Selected!=Site || P->Mode!=ERunnerMove::Courtyard){Fail(TEXT("E ignored"));return;}
        if(!bRead && !bTake)
        {
            if(J.Colloquy!=I){Fail(TEXT("Wrong witness"));return;}
            CourtCues.Add(H.Sites[Site].Tag);
        }
        Advance(2);return;
    }
    if(RouteStep==9)
    {
        if(J.Parting.bOpen && J.Parting.Showing() && J.Parting.Age>1.31f && Story.Now().bEnd)Shot(TEXT("Afterword"));
        if(P->Mode!=ERunnerMove::Free || H.Selected>=0 || J.Parting.bOpen)return;
        if(Delta<.71f)return;
        Next();return;
    }
    if(H.Selected!=Site || P->Mode!=ERunnerMove::Courtyard)
    {Fail(TEXT("Interrupted conversation"));return;}
    if(RouteStep==11)
    {
        if(Delta<.14f)return;
        if(bRead?!H.InspectDetail:!J.Satchel.Contains(Leg.Action)){Fail(TEXT("Inspect or take failed"));return;}
        if(bTake && J.Here(Site) && J.Here(Site)->bChest)Trait(TEXT("chests"));
        Advance(3);return;
    }
    if(RouteStep>=12)
    {
        if(Delta<.14f)return;
        FString Slot,To;
        if(!Parts[RouteStep-10].Split(TEXT(":"),&Slot,&To) || Story.Now().Id!=To)
        {Fail(TEXT("Wrong choice outcome"));return;}
        Trait(TEXT("answers_chosen"));Advance(RouteStep-9);return;
    }
    if(bRead || bTake)
    {
        if(Delta<(bHear?1.48f:.935f))return;
        if(RouteStep==2)
        {
            Shot(bRead?TEXT("Trace"):TEXT("Find"));
            Key(EKeys::One);Advance(11);return;
        }
        if(bRead && Story.Key==TEXT("Clay") && Story.Now().bEnd)
        {
            Shot(TEXT("Line"));
            if(H.Act-H.TraceAt<3.64f)return;
            if(Story.Now().Id==TEXT("keep") &&
               (!Story.Trace.Tally || !Story.Trace.Tally->IsVisible() ||
                FMath::Abs(Story.Trace.Tally->GetRelativeRotation().Yaw)<179.9f))
            {Fail(TEXT("Twelfth token did not turn"));return;}
        }
        Shot(bRead?TEXT("Detail"):TEXT("Gift"));
        if(bRead)Trait(Story.Now().bEnd?TEXT("read_after"):TEXT("read_before"));
        else Trait(TEXT("found"));
        Key(EKeys::E);Advance(9);return;
    }
    // Each 'talk' selects a sequence of numbers, e.g. 1:pupil. A zero
    // means listen, wait out the decision and test the resulting silence.
    const int32 Reply=RouteStep;
    const bool bAnswer=Parts.IsValidIndex(Reply);
    FString Number,Result;
    if(bAnswer && !Parts[Reply].Split(TEXT(":"),&Number,&Result))
    {Fail(TEXT("Invalid numbered reply"));return;}
    const bool bWait=bAnswer && Number==TEXT("0");
    if(bWait && !J.Timed() && Story.Now().Id==Result)
    {
        Trait(TEXT("timeouts"));Advance(Reply+1);return;
    }
    const auto& Expected=Story.Now().Lines.FindChecked(Parts[0]);
    if(J.Recording.IsEmpty() || J.Recording!=Expected.Voice || H.Speech!=Expected.Line)
    {Fail(TEXT("Wrong dialogue card"));return;}
    if(Name.Contains(TEXT("Ropes")) && Delta>.32f && !J.Timed())
    {
        const FString Scene=Story.Now().Id;
        const FString Tag=Picture+Scene+TEXT("_Leaf");
        if(!Lessons.Contains(Tag))
        {
            if(!J.Flood.Showing())
            {
                int32 PartIndex=Parts[0]==TEXT("Fa")?0:Parts[0]==TEXT("Jin")?1:2;
                Key(EKeys::G);
                if(J.Flood.Subject!=PartIndex || J.Flood.Heading!=Story.Now().Title ||
                    (!GUsingNullRHI && !H.FerrySilk))
                {Fail(TEXT("Wrong subject on the river"));return;}
                if((Scene==TEXT("start") && J.Flood.Two()) ||
                   (Scene==TEXT("remember") && (J.Flood.Two()!=(Parts[0]==TEXT("Fa")) || J.Flood.Known())) ||
                   (Scene==TEXT("cable") && (!J.Flood.Two() || J.Flood.Known()!=(Parts[0]==TEXT("Zou")))) ||
                   Story.Now().bEnd!=J.Flood.Signed())
                {Fail(TEXT("Wrong line or ending on the river"));return;}
                if(Scene==TEXT("cable") && Parts[0]==TEXT("Jin"))
                {
                    if(J.Flood.Stage!=FRiverFlood::Page::Fibre || !FString(J.Flood.Entry().Body).Contains(TEXT("红丝")))
                    {Fail(TEXT("Mother's thread is missing"));return;}
                    Trait(TEXT("clay_fibre"));
                }
                Trait(TEXT("leaf_opens"));
                Key(EKeys::Gamepad_RightShoulder);
                if(J.Flood.Subject!=(PartIndex+1)%4){Fail(TEXT("Rope shoulder"));return;}
                Key(EKeys::Left);
                if(J.Flood.Subject!=PartIndex){Fail(TEXT("Rope left"));return;}
                return;
            }
            const int TabIndex=int(Traits.FindRef(TEXT("leaf_tabs")))%5;
            if(Delta<.62f)return;
            if(TabIndex<4)
            {
                const FKey TabKeys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
                Key(TabKeys[TabIndex]);
                const auto Note=J.Flood.Entry();
                if(J.Flood.Subject!=TabIndex || !*Note.Head || !*Note.Body || !*Note.Thought ||
                    J.bMenu || Story.Now().Id!=Scene || H.Selected!=Site)
                {Fail(TEXT("Rope numbers answered a question"));return;}
                Trait(TEXT("leaf_tabs"));
                if(Name.Contains(TEXT("HUD")))Plate(0,Tag+FString::FromInt(TabIndex));
                return;
            }
            Key(EKeys::Gamepad_FaceButton_Right);
            if(J.Flood.Showing() || H.FerrySilk || H.Selected!=Site || Story.Now().Id!=Scene)
            {Fail(TEXT("Could not return from the painting"));return;}
            Lessons.Add(Tag);
            Trait(TEXT("leaf_tabs"));
            Key(EKeys::Gamepad_Special_Right);
            if(!J.Flood.Showing()){Fail(TEXT("Rope menu button"));return;}
            Key(EKeys::E);
            Trait(TEXT("leaf_returns"));
            return;
        }
    }
    if(Delta>.98f)Shot(Story.Now().Id);
    if(Delta<1.25f)return;
    if(bHear && Delta<H.Recital.Length(J.Recording)+.74f)return;
    if(bHear && !Expected.Observation.IsEmpty() && !J.Timed() &&
        Delta<.99f+.111f*(Expected.Line.Len()+Expected.Observation.Len()))return;
    if(bWait)
    {
        if(!J.Timed())Fail(TEXT("Expected timed decision"));
        return;
    }
    if(!bAnswer)
    {
        if(J.Timed()){Fail(TEXT("Missing timed choice"));return;}
        Trait(TEXT("talks"));Key(EKeys::E);Advance(9);return;
    }
    const int32 Slot=FCString::Atoi(*Number)-1;
    if(Slot<0 || Slot>2 || !H.Choices.IsValidIndex(Slot)){Fail(TEXT("No matching number"));return;}
    if(J.Timed())
    {
        if(J.Countdown>J.Duration*.83f)return;
        Trait(TEXT("timed_answers"));
    }
    Key(Slot==0?EKeys::One:Slot==1?EKeys::Two:EKeys::Three);
    Advance(Reply+10);
}
#endif
