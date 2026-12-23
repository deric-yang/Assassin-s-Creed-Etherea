#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "Engine/Texture2D.h"
#include "InputKeyEventArgs.h"

// JournalGifts tests all 17 real pick-ups and the 7 lids. Here the same
// isolated list is filled between visits to each leaf, so both sides of
// every entry can be tested without ever opening the player's save file.
void ARiverProbe::JournalGlean(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    auto& B=J.Glean;
    auto Next=[&](int32 Phase){RouteStep=Phase;MarkSeconds=Seconds;};
    auto Miss=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN glean %d phase %d index %d have %d: %s"),Index,RouteStep,B.Index,B.Count(J),Why);
        Finish(false,Why);
    };
    auto Key=[&](FKey K)
    {
        auto* PC=CastChecked<ARiverController>(P->GetController());
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
    };
    const float T=Seconds-MarkSeconds;
    if(GUsingNullRHI || J.bWritable || !J.Path.IsEmpty() || T>6.f || !J.bIsolated)
    {Miss(TEXT("Requires rendered pictures, an isolated satchel and responsive controls"));return;}
    if(!RouteStep)
    {
        if(B.Count(J) || J.Satchel.Num()!=4 || B.bOpen){Miss(TEXT("Expected a blank book"));return;}
        P->ShowHelp();Next(1);return;
    }
    if(T<.26f)return;
    switch(RouteStep)
    {
        case 1:
            if(!P->bHelp || P->bGuideLeaves){Miss(TEXT("First page"));return;}
            Plate(0,TEXT("Guide"));Next(2);return;
        case 2:P->NextPlace();Next(3);return;
        case 3:
            if(!P->bHelp || !P->bGuideLeaves){Miss(TEXT("Second page"));return;}
            Plate(0,TEXT("Leaves"));Next(4);return;
        case 4:
            P->PreviousPlace();
            if(P->bGuideLeaves){Miss(TEXT("No way back"));return;}
            P->ShowHelp();
            Key(EKeys::B);Key(EKeys::G);
            if(!J.bMenu || !B.bOpen || B.Index<0 || B.Index>=B.Leaves || B.bPicture || B.bSeal)
            {Miss(TEXT("Cannot leaf through the nearest page"));return;}
            Peak(TEXT("first_leaf"),B.Index+1);
            for(int I=0;I<=B.Regions && B.Index!=0;++I)Key(EKeys::Right);
            Next(5);return;
        case 5:
        {
            if(B.Index!=Index || !B.bOpen || !H.GleanSilk || !H.GleanSilk->GetResource() ||
                B.Count(J)!=Index || B.Taken(J) || B.bPicture || B.bSeal || H.GleanView)
            {Miss(TEXT("Missing illustration, unearned stamp or wrong location"));return;}
            Key(EKeys::F);
            if(B.bSeal){Miss(TEXT("Seal appeared early"));return;}
            Plate(0,FString(TEXT("Riddle"))+B.Records[Index].Key);Next(6);return;
        }
        case 6:
            Key(Index%2?EKeys::Gamepad_FaceButton_Left:EKeys::Enter);Next(7);return;
        case 7:
        {
            if(T<.66f)return;
            const FString Item=B.Records[Index].Key;
            if(!B.bPicture || B.bSeal || !H.GleanView || !H.GleanView->GetResource() ||
                H.GleanView->GetName()!=TEXT("T_Glean_")+Item || H.GleanView->GetSizeX()!=1280 ||
                H.GleanView->GetSizeY()!=720 || B.Count(J)!=Index || B.Taken(J))
            {Miss(TEXT("Wrong field view, or opening it gave an item"));return;}
            Trait(TEXT("real_views"));
            Plate(0,TEXT("Hint")+Item);Next(8);return;
        }
        case 8:
            Key(Index%2?EKeys::Escape:EKeys::Gamepad_FaceButton_Right);
            if(!B.bOpen || B.bPicture || H.GleanView || B.Count(J)!=Index)
            {Miss(TEXT("Could not roll up just the view"));return;}
            J.Obtained=0.f;
            if(!J.Reward(H,B.Records[Index].Key) || !B.Taken(J) || B.Count(J)!=Index+1)
            {Miss(TEXT("Acquisition left the page blank"));return;}
            Next(9);return;
        case 9:
            Trait(TEXT("found_notes"));
            Plate(0,FString(TEXT("Found"))+B.Records[Index].Key);Next(10);return;
        case 10:
            Key(Index%2?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);Next(11);return;
        case 11:
        {
            if(T<.43f)return;
            const FString Item=B.Records[Index].Key;
            if(!J.bMenu || J.bDiary || B.bOpen || !J.Selected() || J.Selected()->Key!=Item ||
                J.Equipped(*J.Selected()) || !InspectCase())
            {Miss(TEXT("Selecting the find did not open its model or equipped it"));return;}
            Trait(TEXT("look_only"));
            Plate(0,TEXT("Item")+Item);Next(12);return;
        }
        case 12:
        {
            Key(Index%2?EKeys::G:EKeys::Gamepad_Special_Right);
            if(!B.bOpen || B.Index!=Index){Miss(TEXT("Lost the bookmark"));return;}
            const int32 Area=B.Records[Index].Section;
            if(++Index==B.Leaves)
            {
                Key(EKeys::Gamepad_DPad_Right);
                if(B.Index!=0 || B.Count(J)!=B.Leaves){Miss(TEXT("Could not wrap to the first find"));return;}
                Next(13);return;
            }
            if(B.Records[Index].Section==Area)Key(Index%2?EKeys::Down:EKeys::Gamepad_DPad_Down);
            else Key(Index%2?EKeys::Gamepad_RightShoulder:EKeys::Right);
            Next(5);return;
        }
        case 13:
            Plate(0,TEXT("Full"));Next(14);return;
        case 14:
            Key(EKeys::Enter);Key(EKeys::Q);Next(15);return;
        case 15:
            if(T<.83f)return;
            if(B.bOpen || !J.bPalmLines || J.Turned<.999 || J.Profile!=TEXT("WellSeal") || !InspectCase())
            {Miss(TEXT("The underside is not stamped"));return;}
            Plate(0,TEXT("Imprint"));Next(16);return;
        case 16:
            Key(EKeys::R);Next(17);return;
        case 17:
            if(T<1.41f)return;
            if(!B.bOpen || !B.bSeal || !H.GleanView || !H.GleanView->GetResource() ||
                H.GleanView->GetName()!=TEXT("T_HandCity")){Miss(TEXT("No palm painting"));return;}
            Plate(0,TEXT("Palm"));Next(18);return;
        case 18:
            Key(EKeys::Escape);
            if(!B.bOpen || B.bSeal || H.GleanView){Miss(TEXT("Cannot release the painted page"));return;}
            Key(EKeys::Gamepad_RightThumbstick);
            if(!B.bSeal || !H.GleanView){Miss(TEXT("Sealing from the book failed"));return;}
            Key(EKeys::Gamepad_FaceButton_Bottom);
            Key(EKeys::N);
            if(!J.bMenu || !J.bDiary || B.bOpen || H.GleanView){Miss(TEXT("Cannot open stories"));return;}
            Key(EKeys::B);Key(EKeys::G);Key(EKeys::R);Key(EKeys::G);
            if(!J.bMenu || J.bDiary || B.bOpen || H.GleanView){Miss(TEXT("Lingering field view"));return;}
            Key(EKeys::Escape);
            Peak(TEXT("glean_total"),B.Count(J));
            Finish(!J.bMenu && J.Satchel.Num()==21 && J.Change==4 && J.Blade==TEXT("OldJian"),
                TEXT("Guide, six sections, 17 riddles, pictures, acquisitions, inspections, acrostic and seal"));
            return;
        default:Miss(TEXT("Unexpected page"));
    }
}
