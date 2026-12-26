#include "RiverWayfare.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "RiverDistrict.h"
#include "RiverSteel.h"
#include "RiverTraverse.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Texture2D.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Camera/PlayerCameraManager.h"

namespace
{
    struct FMemory {const TCHAR* Caption;const TCHAR* Reference;};
    const FMemory Moments[]={
        {TEXT("虹桥下没有桥墩。工匠把一排排长木交织成拱，给来往的漕船让出水路。"),TEXT("故宫博物院　《清明上河图》上汴水贯木拱虹桥")},
        {TEXT("桥头的高柱上也有故事。仔细看画里的虹桥，柱顶立着一只鹤。"),TEXT("故宫博物院　关于《清明上河图》研究中的几个问题的浅见")},
        {TEXT("汴京有个叫“鬼市子”的早市。五更点灯，卖衣裳和图画，天一亮就散了。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("丰乐楼的五座楼彼此相望。掀开珠帘，走过飞桥，就能去对面串席。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("北山子茶坊里竟有一座“仙洞”和一架“仙桥”。入夜后，仍有人来这里游玩喝茶。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("在会仙楼，哪怕只有两个人对饮，光是装果子和小菜的碟子，就各要摆五只。"),TEXT("孟元老　《东京梦华录》卷四")},
        {TEXT("天还没亮，胡饼店的案板声就传遍了街巷。城里有的大饼店，一家就开着五十多座炉。"),TEXT("孟元老　《东京梦华录》卷四")},
        {TEXT("想买旧衣、书画或玉器，得起个大早。潘楼酒店楼下，五更就聚起了买卖人。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("汴京的酒楼常在门外搭一座彩楼，叫作“欢门”。在闹市里，抬眼就能认出酒家。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("任店的主廊有一百多步长。入夜时，天井两边、楼上楼下的烛光交相辉映。"),TEXT("孟元老　《东京梦华录》卷二")},
        {TEXT("汴京元宵灯山上的瀑布从哪儿来？工匠用辘轳把水送到山顶，先存进木柜，再定时放下来。"),TEXT("孟元老　《东京梦华录》卷六")},
        {TEXT("汴京食店的伙计上菜有绝活。左手托三碗，右臂从手到肩能叠上约二十碗，还得记清每位客人点了什么。"),TEXT("孟元老　《东京梦华录》卷四")}
    };
    constexpr int32 Art[]={0,2,1,2,3,1,1,2,3,0,4,2};
    constexpr int32 Notes[]={0,8,7,9,2,4,1,5,6,3,10,11};
    const TCHAR* const Panels[]={TEXT("Bridge"),TEXT("Hills"),TEXT("Halls"),TEXT("Hollow"),TEXT("Crest")};
    static_assert(UE_ARRAY_COUNT(Art)==FRiverScroll::Views && UE_ARRAY_COUNT(Notes)==FRiverScroll::Views);

    // The marker denotes the standing place, not the top of the landmark.
    // Check the pawn's own channel and actual standing capsule. A blocked
    // location can only move to a neighbour on the same floor.
    bool Standing(ARiverRunner& P,const FVector& Spot,FVector& Where)
    {
        auto* Caps=P.GetCapsuleComponent();
        auto* Move=P.GetCharacterMovement();
        const double H=Caps->GetScaledCapsuleHalfHeight(),R=Caps->GetScaledCapsuleRadius();
        const auto Body=FCollisionShape::MakeCapsule(R,H);
        const auto Channel=Caps->GetCollisionObjectType();
        FCollisionQueryParams Query(SCENE_QUERY_STAT(FlightLanding),false,&P);
        const FCollisionResponseParams Response(Caps->GetCollisionResponseToChannels());
        auto* World=P.GetWorld();
        for(int I=0;I<17;++I)
        {
            const auto Offset=FVector(I==0?0.:I<=8?43.:88.,0.,0.).RotateAngleAxis(45.*I,FVector::UpVector);
            const auto At=Spot+Offset;
            FHitResult Ground;
            if(!World->LineTraceSingleByChannel(Ground,At+FVector(0.,0.,48.),At-FVector(0.,0.,67.),Channel,Query,Response) ||
               !Move->IsWalkable(Ground))continue;
            // On a sloping roof, contact is offset from the centre of the
            // feet. A ray height alone puts the round toe inside a tile.
            FHitResult Contact;
            const FVector Base=Ground.ImpactPoint+FVector(0.,0.,H);
            if(!World->SweepSingleByChannel(Contact,Base+FVector(0.,0.,22.),
               Base-FVector(0.,0.,5.),FQuat::Identity,Channel,Body,Query,Response) ||
               Contact.bStartPenetrating || !Move->IsWalkable(Contact))continue;
            const FVector Supported=Contact.Location+FVector(0.,0.,2.2);
            if(World->OverlapBlockingTestByChannel(Supported,FQuat::Identity,Channel,Body,Query,Response))continue;
            Where=Supported;
            return true;
        }
        return false;
    }
}

URiverWayfare* URiverWayfare::Current(const ARiverRunner& P)
{
    auto* Now=P.FindComponentByClass<URiverWayfare>();
    return Now && Now->Page!=INDEX_NONE?Now:nullptr;
}

bool URiverWayfare::Unlocked(const ARiverRunner& P,int32 Target)
{
    const auto View=FRiverScroll::ViewIndex(Target);
    return View>=0 && (FRiverScroll::Unveiled(P)&(1<<View))!=0;
}

bool URiverWayfare::Request(ARiverRunner& P,int32 Target)
{
    auto& S=P.Scroll;
    if(!P.bMap || S.bBare || S.bRoofPage || S.Leaf!=INDEX_NONE || !S.CanShow(Target) ||
       !S.Entries.IsValidIndex(Target) || !Unlocked(P,Target) || Current(P))return false;
    auto* Trip=P.FindComponentByClass<URiverWayfare>();
    if(!Trip)
    {
        Trip=NewObject<URiverWayfare>(&P);
        P.AddInstanceComponent(Trip);
        Trip->RegisterComponent();
    }
    Trip->Forget();
    Trip->Page=Target;
    Trip->Destination=S.Entries[Target].Title;
    S.bDown=S.bDragging=false;
    S.Hover=0;
    Trip->Aim(P);
    return true;
}

int32 URiverWayfare::Button(const FVector2D& Size,FVector2D Point)const
{
    const FVector2D T=Point-Size*.5;
    if(T.Y<49. || T.Y>111. || FMath::Abs(T.X)<12. || FMath::Abs(T.X)>219.)return 0;
    return T.X>0.?1:-1;
}

void URiverWayfare::Aim(ARiverRunner& P)
{
    Hover=0;
    auto* PC=Cast<APlayerController>(P.GetController());
    int32 W=0,H=0;
    float X=0.f,Y=0.f;
    if(!PC || !PC->GetMousePosition(X,Y))return;
    PC->GetViewportSize(W,H);
    if(W>0 && H>0)
    {
        const double K=1./FMath::Min(W/1600.,H/900.);
        Hover=Button(FVector2D(W*K,H*K),FVector2D(X*K,Y*K));
    }
}

bool URiverWayfare::Key(ARiverRunner& P,const FInputKeyEventArgs& Input)
{
    if(!P.bMap)return false;
    const auto K=Input.Key;
    const bool Accept=K==EKeys::Enter || K==EKeys::E || K==EKeys::Gamepad_FaceButton_Bottom;
    const bool Back=K==EKeys::Escape || K==EKeys::RightMouseButton || K==EKeys::M || K==EKeys::Gamepad_FaceButton_Right;
    auto* Trip=Current(P);
    if(!Trip)
    {
        if(Input.Event!=IE_Pressed || (K!=EKeys::G && K!=EKeys::Gamepad_FaceButton_Top))return false;
        return Request(P,P.ChartPage);
    }
    if(Trip->Moving())
    {
        if(Input.Event==IE_Pressed && (K==EKeys::SpaceBar || Accept || K==EKeys::LeftMouseButton))
            Trip->Finish=FMath::Min(Trip->Finish,FMath::Max(1.64f,Trip->Time+.53f));
        return Input.Event!=IE_Released;
    }
    if(K==EKeys::LeftMouseButton)
    {
        Trip->Aim(P);
        if(Input.Event==IE_Pressed)Trip->Pressed=Trip->Hover;
        if(Input.Event==IE_Released)
        {
            if(Trip->Hover && Trip->Pressed==Trip->Hover)Trip->Choose(P,Trip->Hover>0);
            Trip->Pressed=0;
        }
        return true;
    }
    // Do not latch movement or camera keys released under the dialogue.
    if(Input.Event==IE_Released)return false;
    if(Input.Event!=IE_Pressed)return true;
    if(Back)Trip->Choose(P,false);
    else if(Accept)Trip->Choose(P,Trip->Focus>0);
    else if(K==EKeys::Left || K==EKeys::A || K==EKeys::Gamepad_DPad_Left)Trip->Focus=-1;
    else if(K==EKeys::Right || K==EKeys::D || K==EKeys::Gamepad_DPad_Right)Trip->Focus=1;
    return true;
}

void URiverWayfare::Forget()
{
    Picture=nullptr;
    Time=-1.f;Finish=4.45f;
    Page=INDEX_NONE;Pressed=Hover=0;Focus=1;
    Failure.Reset();bTried=false;Hold=0.f;
}

void URiverWayfare::Choose(ARiverRunner& P,bool Go)
{
    if(Moving() || Page==INDEX_NONE)return;
    if(!Go){Forget();return;}
    if(!Unlocked(P,Page)){Forget();return;}
    const int Index=FRiverScroll::ViewIndex(Page);
    if(NextNote==INDEX_NONE)NextNote=Notes[Index];
    auto Note=Moments[NextNote];
    NextNote=(NextNote+5)%UE_ARRAY_COUNT(Moments);
    Fact=Note.Caption;Source=Note.Reference;
    if(!GUsingNullRHI)Picture=River::Asset<UTexture2D>(FString(TEXT("Wayfare/T_"))+Panels[Art[Index]]);
    URiverDistrict::Arrival(P,FAtlasEntry::Find(P,Page).Destination*100.,true);
    P.Scroll.bDragging=P.Scroll.bDown=false;
    Time=0.f;
    if(auto* PC=Cast<APlayerController>(P.GetController()))PC->SetShowMouseCursor(false);
}

void URiverWayfare::Cross(ARiverRunner& P)
{
    bTried=true;
    if(!Unlocked(P,Page) || !P.bMap || !P.CanLook() || (P.Steel.IsValid() && !P.Steel->CanMove()))
    {
        Failure=TEXT("此刻脱不开身，稍后再试。");return;
    }
    const auto Site=FAtlasEntry::Find(P,Page);
    const auto Spot=Site.Destination*100.;
    FVector Target;
    if(!Site.bComplete || !Standing(P,Spot,Target))
    {
        UE_LOG(LogTemp,Warning,TEXT("BIAN no standing point for %d at %s complete=%d"),Page,*Spot.ToCompactString(),Site.bComplete);
        Failure=TEXT("落脚处被挡住了，请稍后再试。");return;
    }
    const int Index=FRiverScroll::ViewIndex(Page);
    FRotator Yaw=(FVector(0.,0.,Target.Z)-Target).Rotation();
    if(Index==0 || Index==11)Yaw=FRotator(0.,180.,0.);
    if(Index==10)Yaw=FRotator(0.,-176.,0.);
    P.LeaveCover();
    if(P.Traverse)P.Traverse->Reset();
    P.Mode=ERunnerMove::Free;
    P.StopJumping();
    if(P.Crowd)P.Crowd->ClearHearing();
    auto* Walk=P.GetCharacterMovement();
    Walk->StopMovementImmediately();
    P.ConsumeMovementInputVector();
    Walk->SetMovementMode(MOVE_Falling);
    P.SetActorLocationAndRotation(Target,Yaw,false,nullptr,ETeleportType::TeleportPhysics);
    Walk->SetMovementMode(MOVE_Walking);
    P.ShoulderTime=P.AirTime=P.LandingTime=P.LowPose=0.f;
    P.bGroundSample=P.bLeaning=false;
    if(auto* PC=Cast<APlayerController>(P.GetController()))
    {
        PC->SetControlRotation(FRotator(-13.,Yaw.Yaw,0.));
        if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    if(P.Bookmark==Page)P.Bookmark=0;
    ++Departures;
}

float URiverWayfare::Curtain() const
{
    return FMath::SmoothStep(0.f,.356f,Time)*(1.f-FMath::SmoothStep(Finish-.47f,Finish,Time));
}

void URiverWayfare::Advance(ARiverRunner& P,float Dt)
{
    if(!Moving()){Aim(P);return;}
    Time+=FMath::Min(.09f,Dt);
    if(!bTried && Time>=.41f)Cross(P);
    // Even a skipped card stays opaque through a cold cut. Give the
    // render thread a few more frames for the newly installed instances.
    if(Arrived() && !GUsingNullRHI && Time>=Finish-.77f && Hold<9.f &&
       !URiverDistrict::Arrival(P,P.GetActorLocation()))
    {
        Hold+=FMath::Min(Dt,.09f);
        Time=Finish-.77f;
        return;
    }
    if(Time<Finish)return;
    P.SetNote(Arrived()?Destination:Failure,2.36f);
    P.Scroll.Close(P);
}
