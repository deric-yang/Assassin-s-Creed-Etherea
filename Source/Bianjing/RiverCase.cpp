#include "RiverJournal.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverSteel.h"
#include "RiverSound.h"
#include "RiverJoinery.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/PointLightComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ProceduralMeshComponent.h"

bool ARiverController::InputKey(const FInputKeyEventArgs& Params)
{
    auto* P=Cast<ARiverRunner>(GetPawn());
    if(P && P->Eaves && P->Eaves->Journal.KeyEvent(*P->Eaves,*this,Params))return true;
    return Super::InputKey(Params);
}

const TCHAR* FRiverJournal::TabName(int Which)const
{
    static const TCHAR* Names[]={TEXT("全部"),TEXT("衣装"),TEXT("兵刃"),TEXT("证物"),TEXT("信札"),TEXT("珍玩"),TEXT("异物")};
    return Names[FMath::Clamp(Which,0,6)];
}

const FBianArticle* FRiverJournal::Selected()const
{
    return Listing.IsValidIndex(Row)?Find(Listing[Row]):nullptr;
}
bool FRiverJournal::Show(ARiverEaves& H,bool History)
{
    if(!bReady || !H.Player || H.Selected!=INDEX_NONE)return false;
    auto& P=*H.Player;
    if(P.bTitle || P.bHelp || P.bMap || P.bFraming || P.bQuitConfirm || P.bWaitingForPrint ||
        P.bAtCover || P.Mode!=ERunnerMove::Free || !P.GetCharacterMovement()->IsMovingOnGround() ||
        (P.Steel.IsValid() && P.Steel->IsBusy()))return false;
    if(P.Steel.IsValid())P.Steel->Cancel();
    P.bLeaning=false;
    P.StrideOff();P.StrollOff();P.Unpress();
    P.GetCharacterMovement()->StopMovementImmediately();
    P.ConsumeMovementInputVector();
    const bool Beginning=!bMenu;
    bDiary=History;bMenu=true;bDrag=bReview=false;
    if(bDiary && Beginning && Tales.IsValidIndex(Trail))Book=Trail;
    Echo.Reset();
    if(bDiary)IndexPages();
    Flash=0.f;
    if(!bDiary)Tab(H,0);
    else if(P.Sound)P.Sound->Cue("Rustle");
    return true;
}
void FRiverJournal::Hide()
{
    bMenu=bDrag=bReview=false;
    Echo.Reset();
    if(Mannequin)Mannequin->SetVisibility(false);
}
// The current route is chronological. Completed endings from other tellings
// follow it, once each. Visiting a leaf never alters the world or pays a gift.
void FRiverJournal::IndexPages()
{
    Featured=INDEX_NONE;Witness=0;Echo.Reset();
    Memories.Reset();Seek=INDEX_NONE;
    if(!Tales.IsValidIndex(Book))return;
    const auto& T=Tales[Book];
    if(Book==Trail)Seek=T.Cast.IndexOfByPredicate([&](const auto& A){return A.Key==Guide;});
    if(Seek<0)Seek=FirstLead(Book);
    Memories=T.Route;
    auto Others=T.Endings.Array();
    Others.Sort();
    for(const FString& Scene:Others)Memories.AddUnique(Scene);
}
const FBianScene* FRiverJournal::Recall()const
{
    if(!bMenu || !bDiary || !Tales.IsValidIndex(Book) || !Memories.IsValidIndex(Featured))return nullptr;
    return Tales[Book].Scenes.Find(Memories[Featured]);
}
void FRiverJournal::Recount(ARiverEaves& H,int Delta)
{
    const auto* D=Recall();
    if(!D || bReview || Tales[Book].Cast.IsEmpty())return;
    auto& Roles=Tales[Book].Cast;
    Witness=(Witness+Roles.Num()+Delta)%Roles.Num();
    const auto& V=D->Lines.FindChecked(Roles[Witness].Key);
    if(Delta)
    {
        Echo.Reset();
        if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
    }
    else if(Echo==V.Voice)Echo.Reset();
    else Echo=V.Voice;
}

void FRiverJournal::Tab(ARiverEaves& H,int Delta)
{
    bReview=false;Flash=0.f;
    if(bDiary)
    {
        if(Tales.IsValidIndex(Book))
        {
            const int32 Count=Memories.Num();
            Echo.Reset();Witness=0;
            if(Count>0)
            {
                const int Current=Featured<0?Count:Featured;
                const int Next=(Current+Delta+Count+1)%(Count+1);
                Featured=Next==Count?INDEX_NONE:Next;
            }
        }
    }
    else
    {
        const FString Old=Selected()?Selected()->Key:FString();
        Page=(Page+7+Delta)%7;
        Listing.Reset();
        for(const auto& A:Ware)if(Satchel.Contains(A.Key) && (!Page || Page==A.Kind+1))
            Listing.Add(A.Key);
        Row=FMath::Max(0,Listing.Find(Old));
        Detail(H,true);
    }
    if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
}
void FRiverJournal::Turn(ARiverEaves& H,int Delta)
{
    Flash=0.f;bReview=false;
    if(bDiary)
    {
        Book=(Book+Delta+Tales.Num())%Tales.Num();IndexPages();
    }
    else if(!Listing.IsEmpty())
    {
        Row=(Row+Delta+Listing.Num())%Listing.Num();
        Detail(H,true);
    }
    if(H.Player->Sound && Time>Linger)
    {
        H.Player->Sound->Cue("Rustle");Linger=Time+.225f;
    }
}
void FRiverJournal::Use(ARiverEaves& H)
{
    if(!bMenu)return;
    if(bDiary)
    {
        if(bReview){Retell(H,Book);Featured=INDEX_NONE;return;}
        if(!Tales.IsValidIndex(Book))return;
        if(Recall()){Recount(H,0);return;}
        if(Tales[Book].Now().bEnd && Seek<0)
        {
            bReview=true;Flash=0.f;
            return;
        }
        const bool Same=Trail==Book && Tales[Book].Cast.IsValidIndex(Seek) && Tales[Book].Cast[Seek].Key==Guide;
        Direct(H,Same?INDEX_NONE:Book,Seek);
        Persist();
        Status=Trail!=INDEX_NONE?TEXT("循迹　")+Objective:FString(TEXT("已收起指引"));
        Flash=2.3f;
        if(H.Player->Sound)H.Player->Sound->Cue("Survey");
    }
    else if(const auto* A=Selected())
    {
        if(A->Key==TEXT("EarCup") && Verses)
        {
            for(int32 I=1;I<=9;++I)if(Verses&(1<<((LeafVerse+I)%9)))
            {
                LeafVerse=(LeafVerse+I)%9;break;
            }
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
            return;
        }
        if(A->Kind==2)
        {
            const int Which=Tales.IndexOfByPredicate([A](const auto& T){return T.Clue==A->Key;});
            if(Which!=INDEX_NONE){Book=Which;Show(H,true);return;}
        }
        if(A->Kind==0 || A->Kind==1 || A->Kind==5)
        {
            if(!Wear(H,A->Key))
            {
                Status=TEXT("此刻无法换装，稍候再试");Flash=1.78f;
            }
            return;
        }
        bEnhanced=!bEnhanced;
        Revolve(0.,0.,bEnhanced?1.42/Zoom:1./Zoom);
    }
}
bool FRiverJournal::KeyEvent(ARiverEaves& H,ARiverController& Controller,const FInputKeyEventArgs& Args)
{
    if(!bReady)return false;
    const FKey& K=Args.Key;
    const bool Press=Args.Event==IE_Pressed,Key=Press || Args.Event==IE_Repeat;
    const bool Sat=K==EKeys::B || K==EKeys::I || K==EKeys::Gamepad_LeftThumbstick;
    const bool Rum=K==EKeys::N;
    if(Parting.bOpen && K!=EKeys::F9 && K!=EKeys::F11 && K!=EKeys::F12 && K!=EKeys::Tilde)
    {
        if(Press)PageKey(H,K);
        return Parting.bLeaf || Press || Key; // forward release and axis events in a live scene
    }
    if(!bMenu)
    {
        if(!Press || (!Sat && !Rum) || !Show(H,Rum))return false;
        Controller.FlushPressedKeys();return true;
    }
    if(K==EKeys::F9 || K==EKeys::F11 || K==EKeys::F12 || K==EKeys::Tilde)return false;
    const bool Back=K==EKeys::Escape || K==EKeys::Gamepad_FaceButton_Right || K==EKeys::BackSpace;
    if(Press && Back && bReview){bReview=false;return true;}
    if(Press && (Back || (Sat && !bDiary) || (Rum && bDiary)))
    {
        Hide();Controller.FlushPressedKeys();
        if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        return true;
    }
    if(Press && (Sat || Rum || K==EKeys::Tab || K==EKeys::Gamepad_FaceButton_Top))
    {
        Show(H,!bDiary);return true;
    }
    if(Press && bDiary && !bReview && !Recall() && Tales.IsValidIndex(Book) &&
       (K==EKeys::T || K==EKeys::Gamepad_Special_Left))
    {
        const auto& T=Tales[Book];
        const bool Following=Trail==Book && Guide==T.Trace.Body;
        Direct(H,Following?INDEX_NONE:Book,T.Cast.Num());
        Persist();
        Status=Following?FString(TEXT("已收起指引")):TEXT("循迹　")+T.Trace.Title;
        Flash=2.3f;
        if(H.Player->Sound)H.Player->Sound->Cue("Survey");
        return true;
    }
    if(Press && bDiary && (K==EKeys::F || K==EKeys::Gamepad_RightThumbstick) && Review(H))return true;
    if(Press && (K==EKeys::Enter || K==EKeys::E || K==EKeys::F || K==EKeys::Gamepad_FaceButton_Bottom))
    {
        Use(H);return true;
    }
    if(Press && bDiary && !bReview && (K==EKeys::Q || K==EKeys::Gamepad_LeftTrigger || K==EKeys::Gamepad_RightTrigger))
    {
        const int Step=K==EKeys::Gamepad_LeftTrigger?-1:1;
        if(Recall())Recount(H,Step);
        else if(Tales.IsValidIndex(Book) && !Tales[Book].Cast.IsEmpty())
        {
            const int Count=Tales[Book].Cast.Num();
            Seek=Seek==INDEX_NONE?(Step>0?0:Count-1):(Seek+Count+Step)%Count;
            Flash=0.f;
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        return true;
    }
    if(Press && bDiary && (K==EKeys::R || K==EKeys::Gamepad_FaceButton_Left) && Tales[Book].Now().bEnd)
    {
        Echo.Reset();bReview=!bReview;Flash=0.f;return true;
    }
    if(Key && (K==EKeys::W || K==EKeys::Up || K==EKeys::Gamepad_DPad_Up))Turn(H,-1);
    if(Key && (K==EKeys::S || K==EKeys::Down || K==EKeys::Gamepad_DPad_Down))Turn(H,1);
    if(Key && (K==EKeys::A || K==EKeys::Left || K==EKeys::Gamepad_DPad_Left || K==EKeys::Gamepad_LeftShoulder))Tab(H,-1);
    if(Key && (K==EKeys::D || K==EKeys::Right || K==EKeys::Gamepad_DPad_Right || K==EKeys::Gamepad_RightShoulder))Tab(H,1);
    if(bDiary)return true;
    if(Press && (K==EKeys::RightMouseButton || K==EKeys::Home || K==EKeys::Gamepad_RightThumbstick))Detail(H,true);
    if(K==EKeys::LeftMouseButton)bDrag=Args.Event!=IE_Released;
    if(K==EKeys::MouseX && bDrag)Revolve(-Args.AmountDepressed*.723,0.,1.);
    if(K==EKeys::MouseY && bDrag)Revolve(0.,Args.AmountDepressed*.602,1.);
    if(Key && (K==EKeys::PageUp || K==EKeys::Equals || K==EKeys::MouseScrollUp || K==EKeys::Gamepad_RightTrigger))Revolve(0.,0.,1.146);
    if(Key && (K==EKeys::PageDown || K==EKeys::Hyphen || K==EKeys::MouseScrollDown || K==EKeys::Gamepad_LeftTrigger))Revolve(0.,0.,1./1.146);
    if(Key && K==EKeys::J)Revolve(11.,0.,1.);
    if(Key && K==EKeys::L)Revolve(-11.,0.,1.);
    if(Key && K==EKeys::U)Revolve(0.,9.,1.);
    if(Key && K==EKeys::O)Revolve(0.,-9.,1.);
    if(FMath::Abs(Args.AmountDepressed)>.144f)
    {
        const double Amount=FMath::Clamp(double(Args.DeltaTime),.001,.055)*Args.AmountDepressed;
        if(K==EKeys::Gamepad_RightX)Revolve(-Amount*183.,0.,1.);
        if(K==EKeys::Gamepad_RightY)Revolve(.0,Amount*122.,1.);
    }
    return true;
}

void FRiverJournal::Detail(ARiverEaves& H,bool Reset)
{
    const auto* A=Selected();
    if(Reset)
    {
        Zoom=1.;bEnhanced=false;
        const bool Letter=A && (A->Form==TEXT("Sheet") || A->Form==TEXT("Ledger"));
        Yaw=Letter?-5.:A && A->Kind==1?-22.:-21.;
        Tilt=Letter?-3.:A && A->Kind==1?2.:-13.;
        // Start above the shallow pieces so the motif inside can be seen.
        if(A && A->Key==TEXT("Petal"))Tilt=-43.;
        if(A && A->Key==TEXT("EarCup")){Tilt=-52.;Yaw=-26.;}
        if(A && A->Key==TEXT("CraneCup"))Tilt=-24.;
    }
    if(!A)
    {
        if(Mannequin)Mannequin->SetVisibility(false);
        bDirty=false;return;
    }
    bDirty=true;
}
void FRiverJournal::Revolve(double Side,double Up,double Scale)
{
    if(!Selected())return;
    Yaw=FMath::UnwindDegrees(Yaw+Side);
    Tilt=FMath::UnwindDegrees(Tilt+Up);
    Zoom=FMath::Clamp(Zoom*Scale,.52,3.25);
    if(FMath::Abs(Side)+FMath::Abs(Up)+FMath::Abs(Scale-1.)>.00001)bDirty=true;
}
