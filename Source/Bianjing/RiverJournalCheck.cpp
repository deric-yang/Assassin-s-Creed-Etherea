#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverCurios.h"
#include "InputKeyEventArgs.h"
#include "Misc/Crc.h"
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

void ARiverProbe::JournalRoute(float Dt)
{
    auto& J=P->Eaves->Journal;
    if(!J.bReady || !J.bIsolated || J.Ware.Num()!=54 || J.Tales.Num()!=6)
    {
        Finish(false,TEXT("Journal not isolated or missing authored entries"));return;
    }
    if(Seconds<1.2f)return;
    if(Name.Contains(TEXT("Traces"))){JournalTraces(Dt);return;}
    if(Name.Contains(TEXT("Verses"))){JournalVerses(Dt);return;}
    if(Name.Contains(TEXT("Ground"))){JournalGround();return;}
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
        if(!GUsingNullRHI && (!J.Mannequin->IsVisible() || J.Profile!=A.Key)){Finish(false,A.Key);return;}
        if(Long || Index==2 || A.Key==TEXT("BoatSong") || A.Key==TEXT("Roll") || A.Key==TEXT("Splice") ||
            A.Key==TEXT("EarCup") || A.Key==TEXT("Firefly") || A.Key==TEXT("Puppet") || A.Key==TEXT("ClayPrint"))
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
            Finish(Lessons.Num()==54 && !J.bMenu && (GUsingNullRHI || J.Captures>107),TEXT("Real controller, every article, turntable and categories"));return;
        }
        Key(EKeys::Down);
        RouteStep=10;return;
    }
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
