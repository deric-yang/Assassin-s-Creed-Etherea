#include "RiverJournal.h"
#include "RiverWayfare.h"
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
    if(P && P->bMap && URiverWayfare::Key(*P,Params))return true;
    if(P && P->Eaves && P->Eaves->Journal.KeyEvent(*P->Eaves,*this,Params))return true;
    if(P && P->Eaves && P->Mode==ERunnerMove::Courtyard && Params.Key==EKeys::SpaceBar &&
       Params.Event==IE_Pressed && P->Eaves->Fengle.AnswerDrum(*P->Eaves))return true;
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
namespace
{
    struct FStudyPose
    {
        const TCHAR *Key,*Hands,*Note;
        double Yaw,Tilt,Zoom,Speed;
    };
    const FStudyPose* PoseFor(const FBianArticle* Article)
    {
        if(!Article || (Article->Kind!=2 && Article->Key!=TEXT("ClayPrint") && !Article->Crossing()))return nullptr;
        static const FStudyPose Scenes[]={
            {TEXT("SeamBowl"),TEXT("看碗底"),TEXT("葛大娘后来认出，那孩子在碗底画的圆圈，是她爹那枚钱。"),0.,90.,1.158,1.19},
            {TEXT("FoldGauge"),TEXT("看夹缝"),TEXT("铜钱正卡在红线底下。怪不得两只手接一碗面，春荞仍说当心。"),0.,2.,1.105,1.06},
            {TEXT("PeelWeight"),TEXT("看铜底"),TEXT("掌柜用手比画了三下。最后那一道缺口，是小姑娘自己磨的。"),0.,90.,1.39,1.08},
            {TEXT("FirstFare"),TEXT("看票背"),TEXT("蓉儿把钱缝在了票上。"),177.,0.,1.083,1.24},
            {TEXT("ClayPrint"),TEXT("验掌印"),TEXT("釉里有一弯白月，藏在拇指下方。"),.0,90.,1.369,1.05},
            {TEXT("TwoInks"),TEXT("迎光"),TEXT("正中那篇给考官。拿灯照纸边，从「绣儿」逆时针读。"),2.1,5.1,1.119,1.114},
            {TEXT("Splice"),TEXT("并看断口"),TEXT("一道齐，一道乱。两边都有人下过刀。"),-4.,-2.,1.085,1.064},
            {TEXT("RougeBills"),TEXT("合看双账"),TEXT("胭脂换来的白米，十二笔都记在小遇名下。"),-1.2,-5.,1.18,.887},
            {TEXT("CopperRub"),TEXT("合拢白边"),TEXT("钱眼两边，合成一个反写的「还」。"),0.,-3.6,1.074,1.084},
            {TEXT("ReverseScript"),TEXT("翻到夹页"),TEXT("右页是老旦的词。倒过来，换作女儿唤娘。"),1.3,-3.,1.18,.843},
            {TEXT("GourdCap"),TEXT("翻看塞底"),TEXT("孔边那一圈字比人名更旧。像有人用指腹读了许多年。"),.0,90.,1.612,1.025}
        };
        for(const auto& Scene:Scenes)if(Article->Key==Scene.Key)return &Scene;
        return nullptr;
    }
}

const TCHAR* FRiverJournal::Riddle()const
{
    if(const auto* V=PoseFor(Selected()))return bStudy?TEXT("复原"):V->Hands;
    return nullptr;
}
const TCHAR* FRiverJournal::Reading()const
{
    if(bTurningOver && Turned>=.721 && Selected())
    {
        const auto& Clue=Selected()->Key;
        if(Clue==TEXT("ClayPrint"))return TEXT("提梁经年磨得发亮。八个孩子按过掌纹，只有这枚做成了印。");
        if(Clue==TEXT("ReverseScript"))return TEXT("「娘，你往台下看。」散了场，她还这么唤她。");
        if(Clue==TEXT("GourdCap"))return TEXT("从朱字起，教头、师傅、脚夫、屠户。谁都等过一声彩。");
        if(Clue==TEXT("CopperRub"))return TEXT("「半文」刻在纸背。谁肯只收半文，就把船撑到对岸？");
        if(Clue==TEXT("TwoInks"))return TEXT("翻回去，才看得清兄长留给妹妹的那一句。");
        if(Clue==TEXT("RougeBills"))return TEXT("账皮外只题货物，两个封面都没写账归谁管。");
        if(Clue==TEXT("Splice"))return TEXT("绳眼里卡着一颗瓜子。哪一头曾系着卖瓜人的船？");
    }
    if(Selected() && Selected()->Key==TEXT("ClayPrint"))return FRiverPrimer::Note(Primer);
    if(const auto* V=PoseFor(Selected()))return V->Note;
    return nullptr;
}
void FRiverJournal::Study(ARiverEaves& H)
{
    const auto* A=Selected();
    const auto* V=PoseFor(A);
    if(!V)return;
    bStudy=!bStudy;bAlign=true;bDirty=true;bDrag=false;bTurningOver=false;
    AlignStart=Fold;
    BeforeStudy=FVector(Yaw,Tilt,Zoom);
    const bool Hard=(A->Crossing() && A->Kind!=3) || A->Form==TEXT("Knot") || A->Form==TEXT("Cap") || A->Key==TEXT("ClayPrint");
    AfterStudy=bStudy?FVector(V->Yaw,V->Tilt,V->Zoom):FVector(Hard?-21.:-5.,A->Key==TEXT("SeamBowl")?-26.:Hard?-13.:-3.,1.);
    if(H.Player->Sound)
        H.Player->Sound->Theatre(Hard?"Handle":"PaperPull",H.Player->GetActorLocation(),.31f);
}
void FRiverJournal::ReadAlong(float Dt)
{
    const double Goal=bTurningOver?1.:0.;
    if(Turned!=Goal)
    {
        Turned=FMath::Clamp(Turned+(bTurningOver?1.:-1.)*Dt*1.818,0.,1.);
        bDirty=true;
    }
    const double End=bStudy?1.:0.;
    if(Fold==End){bAlign=false;return;}
    const auto* V=PoseFor(Selected());
    if(!V)return;
    Fold=FMath::Clamp(Fold+(bStudy?1.:-1.)*Dt*V->Speed,0.,1.);
    if(bAlign)
    {
        // Even a second press midway starts where the object is. A drag
        // cancels the framing, never the underlying movement of the leaf.
        const double U=FMath::SmoothStep(.0,1.,FMath::Abs(Fold-AlignStart)/FMath::Max(1.e-6,FMath::Abs(End-AlignStart)));
        auto Move=[&](double Initial,double Target)
        {return FMath::UnwindDegrees(Initial+FMath::UnwindDegrees(Target-Initial)*U);};
        Yaw=Move(BeforeStudy.X,AfterStudy.X);
        Tilt=Move(BeforeStudy.Y,AfterStudy.Y);
        Zoom=FMath::Lerp(BeforeStudy.Z,AfterStudy.Z,U);
        if(Fold==End)bAlign=false;
    }
    bDirty=true;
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
    if(History)FoldMirror();
    if(History && Air!=INDEX_NONE){Air=INDEX_NONE;Profile.Reset();}
    bDiary=History;bMenu=true;bDrag=bReview=false;
    if(bDiary && Beginning && Tales.IsValidIndex(Trail))Book=Trail;
    Echo.Reset();
    if(bDiary)IndexPages();
    Flash=0.f;
    if(!bDiary)
    {
        // One opening from the receipt goes straight to the new keepsake.
        // Preserve keyboard selection on every subsequent visit.
        if(!NewPassage.IsEmpty() && Satchel.Contains(NewPassage))
        {
            if(const auto* Fresh=Find(NewPassage))
            {
                Page=Fresh->Kind+1;
                Listing.Reset();
                Row=Listing.Add(NewPassage);
            }
            NewPassage.Reset();
        }
        Tab(H,0);
    }
    else if(P.Sound)P.Sound->Cue("Rustle");
    return true;
}
void FRiverJournal::Hide()
{
    FoldMirror();
    if(Air!=INDEX_NONE){Air=INDEX_NONE;Profile.Reset();}
    bMenu=bDrag=bReview=false;
    Glean.bOpen=Glean.bPicture=Glean.bSeal=false;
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
void FRiverJournal::Listen(ARiverEaves& H,int32 Id)
{
    if(Air==Id)return;
    // Keep drawing the previous lit face until Display stages the new bead.
    // Clearing the key here made the wheel disappear on the input frame.
    Air=Id;
    Flash=0.f;bDirty=true;
    if(H.Player->Sound)H.Player->Sound->Cue("Handles");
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
        if(A->Key==TEXT("MoonHares")){Listen(H,(Air+1)%6);return;}
        if(A->Key==TEXT("DoubleFan"))
        {
            // The portrait on the inside of the leaf belongs to the well.
            // Turning it over by hand also selects the first face played.
            if(Air!=INDEX_NONE)bTurningOver=!bTurningOver;
            Listen(H,bTurningOver?7:6);return;
        }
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
    if(Key && K!=EKeys::F9 && K!=EKeys::F11 && K!=EKeys::F12 && K!=EKeys::Tilde && BoatKey(H,K,Press))return true;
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
    if(!bDiary && Press && (K==EKeys::G || K==EKeys::Gamepad_Special_Right))
    {
        FoldMirror();
        if(Glean.bOpen)Glean.Close(H);else Glean.Open(H);
        return true;
    }
    if(Glean.bOpen)
    {
        if(Press && (Sat || Rum || K==EKeys::Tab || K==EKeys::Gamepad_FaceButton_Top))
        {
            Glean.Close(H);
            if(!Sat)Show(H,true);
        }
        else Glean.Input(H,K,Press,Key);
        return true;
    }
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
    if(Press && (K==EKeys::Q || K==EKeys::Gamepad_Special_Left))
    {
        if(const auto* A=Selected())
        {
            if(Turned==0.)
                About=A->Key==TEXT("WellSeal")?ETurn::Stamp:
                    bStudy && A->Key==TEXT("ReverseScript")?ETurn::Role:
                    bStudy && (A->Key==TEXT("GourdCap") || A->Key==TEXT("ClayPrint"))?ETurn::End:ETurn::Over;
            bTurningOver=!bTurningOver;bDrag=false;
            if(A->Key==TEXT("DoubleFan") && Air!=INDEX_NONE)Listen(H,bTurningOver?7:6);
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        return true;
    }
    if(Press && (K==EKeys::R || K==EKeys::Gamepad_FaceButton_Left))
    {
        if(Selected() && Selected()->Kind<2)
        {
            if(bFitting)FoldMirror();
            else bFitting=true;
            Detail(H,true);
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        else if(Selected() && (Selected()->Key==TEXT("MoonHares") || Selected()->Key==TEXT("DoubleFan")))Listen(H,INDEX_NONE);
        else if(Selected() && Selected()->Key==TEXT("WellSeal") && Glean.Count(*this)==Glean.Leaves)
        {
            Glean.Index=0;Glean.Open(H);Glean.Input(H,EKeys::F,true,true);
        }
        else Study(H);
        return true;
    }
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
    if(bFitting && (!A || A->Kind>1))FoldMirror();
    if(Air!=INDEX_NONE && (!A || (A->Key!=TEXT("MoonHares") && A->Key!=TEXT("DoubleFan")) ||
       (A->Key==TEXT("DoubleFan"))!=(Air>=6)))
    {Air=INDEX_NONE;Profile.Reset();}
    if(Reset)
    {
        Zoom=1.;bEnhanced=false;
        bStudy=bAlign=false;Fold=.0;bTurningOver=false;Turned=.0;
        const bool Letter=A && (A->Form==TEXT("Sheet") || A->Form==TEXT("Ledger"));
        Yaw=Letter?-5.:A && A->Kind==1?-22.:-21.;
        Tilt=Letter?-3.:A && A->Kind==1?2.:-13.;
        // Start above the shallow pieces so the motif inside can be seen.
        if(A && A->Key==TEXT("MoonHares")){Tilt=-71.;Yaw=0.;}
        if(A && A->Key==TEXT("DoubleFan"))
        {
            Yaw=-11.;Tilt=0.;About=ETurn::Over;
            if(Air==7){bTurningOver=true;Turned=1.;}
        }
        if(A && A->Key==TEXT("Petal"))Tilt=-43.;
        if(A && A->Key==TEXT("SeamBowl"))Tilt=-26.;
        if(A && A->Key==TEXT("WellSeal")){Tilt=-25.;Yaw=0.;}
        if(bFitting && A)
        {
            Yaw=A->Kind==0?-27.:24.;
            Tilt=-11.;
            bTurningOver=A->Kind==1;
            Turned=bTurningOver?1.:0.;
        }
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
    if(FMath::Abs(Side)+FMath::Abs(Up)+FMath::Abs(Scale-1.)>.00001)bAlign=false;
    Yaw=FMath::UnwindDegrees(Yaw+Side);
    Tilt=bFitting?FMath::Clamp(Tilt+Up,-59.,59.):FMath::UnwindDegrees(Tilt+Up);
    Zoom=FMath::Clamp(Zoom*Scale,.52,3.25);
    if(FMath::Abs(Side)+FMath::Abs(Up)+FMath::Abs(Scale-1.)>.00001)bDirty=true;
}
