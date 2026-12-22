#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverAtlas.h"
#include "RiverCrowd.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

// Isolate legacy errand tests from the discovery flow. Never used in the
// fresh-session, persisted-album or actual eight-lookout tests.
void ARiverProbe::SurveyFixture(int32 Page)
{
    if(!P->bMap)return;
    auto& S=P->Scroll;
    S.Clear=FRiverScroll::All;
    S.Arrange(*P,S.Clear);
    S.Turn(*P,Page,false);
    Trait(TEXT("survey_fixture"));
}

void ARiverProbe::ViewScroll(float Dt)
{
    ++Frame;
    Seconds+=Dt;
    auto* PC=CastChecked<APlayerController>(P->GetController());
    auto& S=P->Scroll;
    auto Fail=[&](){Finish(false,FString::Printf(TEXT("Handscroll step %d failed"),Index));};
    if(P->bTitle)
    {
        if(!Index && P->TitleTime>1.31f){Snap(TEXT("Title"));++Index;}
        if(Seconds>24)Fail();
        return;
    }
    HaltTime+=Dt;
    if(Index==0)Index=1;
    if(Seconds>59 || P->Resets!=StartResets){Fail();return;}
    auto Next=[&](float At,const TCHAR* Plate)
    {
        if(HaltTime<At)return false;
        if(*Plate)Snap(Plate);
        ++Index;HaltTime=0;
        return true;
    };
    auto Site=[&](int32 I){return S.Now.Paper(S.Landmark(*P,I));};
    auto Sample=[&](int32 I)
    {
        // Use the same hit / release path as a player without changing
        // the desktop pointer during offscreen and packaged tests.
        S.bOnPaper=true;
        S.Pointer=Site(I);
        P->PointAt();P->PickUp();
    };
    auto Place=[&](double X,double Y,double Z,double Yaw){
        const auto Facing=FRotator(0,Yaw,0);
        P->SetActorLocationAndRotation(FVector(X,Y,Z),Facing,false,nullptr,ETeleportType::TeleportPhysics);
        P->GetCharacterMovement()->StopMovementImmediately();
        P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        PC->SetControlRotation(FRotator(-10,Yaw,0));
        if(P->Crowd)P->Crowd->ClearHearing();
    };
    switch(Index)
    {
    case 1:Next(.33f,TEXT("FirstStroke"));break;
    case 2:Next(.89f,TEXT("Tea"));break;
    case 3:if(Next(.45f,TEXT("")))P->ShowMap();break;
    case 4:Next(.55f,TEXT("Overview"));break;
    case 5:
        if(HaltTime<.12f)return;
        for(int I=1;I<ARiverRunner::ChartPages;++I)
        {
            S.bOnPaper=true;S.Pointer=Site(I);
            if((S.Hit(*P)==I)!=S.CanShow(I))
            {
                UE_LOG(LogTemp,Warning,TEXT("BIAN brush site %d hit %d"),I,S.Hit(*P)); Fail();return;
            }
        }
        Sample(13);Next(0,TEXT(""));break;
    case 6:if(!P->bMap || P->ChartPage!=13)Fail();else Next(.67f,TEXT("HighWatch"));break;
    case 7:
        if(!Next(.1f,TEXT("")))return;
        Sample(13);
        if(P->Bookmark!=13){Fail();return;}
        S.bOnPaper=true;S.Pointer=Site(13);P->ZoomIn();P->ZoomIn();
        break;
    case 8:if(S.Goal.Zoom<2.12)Fail();else Next(.58f,TEXT("Near"));break;
    case 9:
        if(!Next(.15f,TEXT("")))return;
        P->ClearUI();
        break;
    case 10:
        if(!Next(.67f,TEXT("")))return;
        if(!P->bMap || S.Now.Zoom>1.05 || P->bClear){Fail();return;}
        P->Recenter();Sample(5);
        if(P->ChartPage!=5)Fail();
        break;
    case 11:Next(.72f,TEXT("Gate"));break;
    case 12:
        if(!Next(.1f,TEXT("")))return;
        P->ShowHelp();
        if(!P->bHelp || P->bMap || PC->bShowMouseCursor)Fail();
        break;
    case 13:Next(.48f,TEXT("Keys"));break;
    case 14:
        if(!Next(.14f,TEXT("")))return;
        P->ShowMap();P->Recenter();P->Use();P->Leave();
        if(P->bHelp || P->bMap || P->Bookmark || PC->bShowMouseCursor){Fail();return;}
        Place(20.,-115.,521.,0.);
        break;
    case 15:Next(2.01f,TEXT("Arch"));break;
    case 16:
        if(Next(2.04f,TEXT("")))Place(3580.,-6670.,92.16,-90.);
        break;
    case 17:Next(1.85f,TEXT("Opera"));break;
    case 18:
        if(Next(2.12f,TEXT("")))Place(974.,2170.,184.,180.);
        break;
    case 19:Next(2.15f,TEXT("Bank"));break;
    default:
        if(HaltTime>.46f)Finish(true,TEXT("Margins, site hits, pin, zoom, close, districts"));
    }
}
