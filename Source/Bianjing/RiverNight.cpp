#include "RiverNight.h"
#include "RiverDoorway.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverFoundry.h"
#include "Components/SkeletalMeshComponent.h"

namespace River::Night
{
namespace
{
FVector Point(const FJsonObject& Row,const TCHAR* Field)
{
    const auto& P=Row.GetArrayField(Field);
    return FVector(P[0]->AsNumber(),P[1]->AsNumber(),P[2]->AsNumber())*100.;
}

FString Reading(const ARiverEaves& H,int32 Number)
{
    const FString Id=FString::Printf(TEXT("D%03d"),Number);
    if(const auto* Line=H.Recital.Lines.FindKey(Id))return *Line;
    UE_LOG(LogTemp,Error,TEXT("BIAN missing market voice %s"),*Id);
    return {};
}

void Reserve(ARiverEaves& H,const FJsonObject& Page)
{
    auto* Paper=H.Sites.FindByPredicate([](const FMeeting& S){return S.Tag==TEXT("NightPaper");});
    if(!Paper || !H.People.IsValidIndex(Paper->Person))return;
    auto& N=H.People[Paper->Person];
    const auto& Seat=*Page.GetObjectField(TEXT("audience"));
    N.At=Point(Seat,TEXT("p"));
    N.Angle=Seat.GetNumberField(TEXT("a"));
    N.Seated=true;
    N.Service="QuietSeat";
    if(N.Motion)N.Motion->LoadLibrary(N.Type,{N.Service});
    Paper->Mark=Point(Seat,TEXT("mark"));
    Paper->Face=Seat.GetNumberField(TEXT("face"));
    Paper->Call=TEXT("和帘边的母亲说话");
}
}

void Gather(ARiverEaves& H)
{
    if(!H.Journal.bReady)return;
    const auto Page=Read(TEXT("Masked"));
    if(!Page){UE_LOG(LogTemp,Error,TEXT("BIAN missing market cast"));return;}
    const int32 First=H.People.Num();
    for(const auto& Cell:Page->GetArrayField(TEXT("guests")))
    {
        const auto& Row=*Cell->AsObject();
        auto& N=H.People.AddDefaulted_GetRef();
        N.At=Point(Row,TEXT("p"));
        N.Path=Point(Row,TEXT("path"));
        N.Angle=Row.GetNumberField(TEXT("a"));
        N.Size=Row.GetNumberField(TEXT("h"));
        N.Phase=Row.GetNumberField(TEXT("phase"));
        N.Type=Row.GetStringField(TEXT("body"));
        N.Mask=FName(*Row.GetStringField(TEXT("mask")));
        if(Row.TryGetStringField(TEXT("portrait"),N.Portrait))
        {
            N.Eyes=Row.GetNumberField(TEXT("eyes"))*N.Size;
            N.Mask=NAME_None;
            N.bFixedVisage=true;
        }
        N.bCrowdOnly=!Row.HasField(TEXT("k"));
        FString Craft;
        if(Row.TryGetStringField(TEXT("craft"),Craft))N.Workshop=FName(*Craft);
        FString Walk;
        if(Row.TryGetStringField(TEXT("gait"),Walk))N.Gait=FName(*Walk);
        N.Job=N.At.Z> -300.?TEXT("Porter"):TEXT("Market");
        FString Key;
        if(!Row.TryGetStringField(TEXT("k"),Key))continue;
        if(Key==TEXT("Wolf") && (H.Journal.Satchel.Contains(TEXT("AshCrowd")) ||
            H.Journal.Satchel.Contains(TEXT("AshFlood"))))
        {
            H.People.Pop(EAllowShrinking::No);
            continue;
        }
        if(Key==TEXT("Pearl"))
        {
            N.Seated=true;
            N.Service="PearlSong";
        }
        const bool Clerk=Row.GetBoolField(TEXT("seller"));
        H.Sites.Add({Clerk?ERiverVisit::Peddler:ERiverVisit::Talk,TEXT("Night")+Key,
            Row.GetStringField(TEXT("who")),Row.GetStringField(TEXT("call")),
            Reading(H,Row.GetIntegerField(TEXT("line"))),Point(Row,TEXT("mark")),
            Row.GetNumberField(TEXT("face")),H.People.Num()-1,Key==TEXT("Keeper")?93.:139.});
    }
    H.Sites.Add({ERiverVisit::Vigil,TEXT("LotusMail"),TEXT("后池　·　七盏纸莲"),
        TEXT("读池边的家书"),FString(),Doorway::Mail()*100.,180.,INDEX_NONE,171.});
    if(H.Journal.Satchel.Contains(TEXT("LarkPass")))Reserve(H,*Page);
    UE_LOG(LogTemp,Display,TEXT("BIAN market guests %d"),H.People.Num()-First);
}

void Leave(ARiverEaves& H,FVisitor& N,float Dt)
{
    // The courier leaves the side door, walks under the bridge, then
    // leaves by the white gate. Advance outside the draw radius too.
    static const FVector2D Marks[]={
        {-211.035,126.909},{-214.28,126.12},{-218.74,126.12},
        {-218.74,110.},{-217.42,94.},{-217.42,66.28},{-206.771,66.28},
        {-206.771,12.4},{-206.77,4.},{-202.55,4.},{-202.55,-5.38}};
    auto Gone=[&]()
    {
        N.Departure=0;N.Missing=true;
        if(N.Body)
        {
            N.Body->SetVisibility(false,true);
            N.Body->SetComponentTickEnabled(false);
        }
    };
    const double Distance=FVector::DistSquared(N.At,H.Player->GetActorLocation());
    if(N.Departure>=UE_ARRAY_COUNT(Marks))
    {
        if(Distance>FMath::Square(1117.))Gone();
        return;
    }
    if(N.Departure>4 && Distance>FMath::Square(3100.)){Gone();return;}
    const FVector2D Delta=Marks[N.Departure]*100.-FVector2D(N.At);
    const double Aim=FMath::RadiansToDegrees(FMath::Atan2(Delta.Y,Delta.X));
    N.Angle=FMath::FixedTurn(N.Angle,Aim,double(Dt)*257.);
    const double Align=FMath::Abs(FMath::FindDeltaAngleDegrees(N.Angle,Aim));
    const double Step=Dt*148.*(1.-FMath::SmoothStep(20.,87.,Align));
    N.At+=FVector(Delta.GetSafeNormal()*FMath::Min(Step,Delta.Size()),0.);
    if(Delta.Size()<=Step+.048)++N.Departure;
}

bool Dress(ARiverEaves& H,FVisitor& N)
{
    if(GUsingNullRHI)return true;
    auto* Body=N.Body;
    // Each suit has a different padded back. Fit the sheath between the
    // spine and the braid on the actual ref pose, then use the shared
    // upper-body joint. No per-frame lookup or floating world-space prop.
    const bool Mace=N.Portrait==TEXT("NightWarden") || N.Portrait==TEXT("JackalHelm");
    if(Mace || N.Portrait==TEXT("EbonBlade") || N.Portrait==TEXT("IronOrchid"))
    {
        const FName Socket(TEXT("spine_03"));
        const auto Index=Body->GetBoneIndex(Socket);
        const auto* Style=Mace?TEXT("WolfBack"):TEXT("WhisperDao");
        auto* Blade=Foundry::CastMesh(Style);
        if(!Blade || Index==INDEX_NONE)
        {
            UE_LOG(LogTemp,Error,TEXT("BIAN missing patrol harness %s"),Style);
            return false;
        }
        const bool Captain=N.Portrait==TEXT("IronOrchid");
        const bool Wolf=N.Portrait==TEXT("JackalHelm");
        const double Depth=Captain?17.1:Wolf?29.7:Mace?27.2:24.48;
        const double Length=Captain?81.7:Mace?87.:96.4;
        const FVector Sling(1.7,-Depth,120.24);
        const FVector Direction=FVector(.58,Captain?-.121:Wolf?.075:-.081,1.).GetSafeNormal();
        const FQuat Slant=FQuat::FindBetweenNormals(FVector::UpVector,Direction);
        const FBox Box=Blade->GetBoundingBox();
        const FVector Scale(Length/FMath::Max(.01,Box.GetSize().Z));
        const auto& Skeleton=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FTransform Fit(Slant,Sling-Slant.RotateVector(Box.GetCenter()*Scale),Scale);
        auto* Harness=Movable<UStaticMeshComponent>(&H,Body,Socket);
        Harness->SetStaticMesh(Blade);
        Harness->SetRelativeTransform(Fit*Skeleton.GetBoneAbsoluteTransform(Index).Inverse());
        Harness->SetLightingChannels(true,false,true);
        Harness->SetCastShadow(false);
    }
    if(N.Mask.IsNone())return true;
    const int32 Head=Body->GetBoneIndex(TEXT("head"));
    auto* Mesh=Foundry::CastMesh(N.Mask.ToString());
    if(!Mesh || Head==INDEX_NONE)
    {
        Body->SetVisibility(false,true);
        UE_LOG(LogTemp,Error,TEXT("BIAN no mask %s on %s"),*N.Mask.ToString(),*N.Type);
        return false;
    }
    const auto& Rig=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
    const auto Bind=Rig.GetBoneAbsoluteTransform(Head);
    const auto& E=N.Expression;
    const FVector Eye=E.bLandmarks?Bind.TransformPosition(E.HeadBasis.UnrotateVector(E.Pupil)):
        FVector(0.,10.,N.Eyes/N.Size);
    // Mesh pivots vary. Keep the inside just above the nose, scale the
    // openings around the actual eye line and follow all head movement.
    const bool Rabbit=N.Mask=="LakeHare";
    const bool Plain=N.Mask=="LotusLark" || N.Mask=="RedDeacon";
    const double Tall=Rabbit?36.8:Plain?25.8:28.6;
    const FVector Foot(Eye.X,Eye.Y+2.7,Eye.Z-(Rabbit?13.4:Plain?14.1:12.9));
    const auto Mask=Foundry::Fit(Mesh,Foot,Tall,90.,{.778,1.,1.});
    auto* Piece=Movable<UStaticMeshComponent>(&H,Body,TEXT("head"));
    Piece->SetStaticMesh(Mesh);
    Piece->SetRelativeTransform(Mask*Bind.Inverse());
    Piece->SetLightingChannels(true,false,true);
    Piece->SetCastShadow(false);
    return true;
}

// Replies are verse numbers. Currency, letters, and which scene follows
// the performance are all derived from the existing persistent inventory.
bool Counter(ARiverEaves& H,int32 Choice)
{
    if(!H.Sites.IsValidIndex(H.Selected))return false;
    const auto& Tag=H.Sites[H.Selected].Tag;
    if(!Tag.StartsWith(TEXT("Night")))return false;
    auto& J=H.Journal;
    if(Choice!=INDEX_NONE && !J.Replies.IsValidIndex(Choice))return true;
    int32 Beat=Choice<0?0:J.Replies[Choice];
    J.Replies.Reset();
    H.Choices.Reset();
    H.Highlight=0;
    H.Aside.Reset();
    auto Say=[&](int32 Line){H.Speech=Reading(H,Line);};
    auto Ask=[&](int32 Line,const FString& Text)
    {
        J.Replies.Add(Line);
        H.Choices.Add(Text);
    };
    auto Has=[&](const TCHAR* Id){return J.Satchel.Contains(Id);};
    auto Grant=[&](const TCHAR* Id){if(J.Reward(H,Id))J.Persist();};
    static const struct FTrader
    {
        const TCHAR* Shop;
        const TCHAR* Key;
        int32 First;
        const TCHAR* Ask;
        const TCHAR* After;
    } Shops[]={
        {TEXT("NightSerpent"),TEXT("InkFlask"),121,TEXT("它会让人忘掉什么？"),TEXT("还有谁想买？")},
        {TEXT("NightSmith"),TEXT("WildGoose"),125,TEXT("这刀是怎么断的？"),TEXT("怎么没见刀鞘？")},
        {TEXT("NightFathom"),TEXT("BrokenOath"),129,TEXT("谁把它们当了？"),TEXT("你说，她们会和好吗？")},
        {TEXT("NightFerry"),TEXT("CenserBird"),133,TEXT("怎么让它开口？"),TEXT("再来一壶？")}
    };
    for(const auto& T:Shops)
    {
        if(Tag!=T.Shop)continue;
        const auto* Item=J.Find(T.Key);
        if(!Item)return true;
        if(!Beat)Beat=T.First+(Has(T.Key)?3:0);
        if(Beat==T.First+2 && !Has(T.Key))
        {
            if(J.Change<1 || !J.Reward(H,T.Key))Beat=T.First;
            else {--J.Change;J.Persist();}
        }
        Say(Beat);
        const bool Owned=Has(T.Key);
        if(Beat!=T.First+1)Ask(T.First+1,T.Ask);
        if(Owned && Beat!=T.First+3)Ask(T.First+3,T.After);
        if(!Owned && J.Change>=1)Ask(T.First+2,FString::Printf(TEXT("收下%s　付一文"),*Item->Name));
        H.Aside=FString::Printf(TEXT("%s　　钱囊 %d 文"),Owned?TEXT("已收入行囊"):
            J.Change>0?TEXT("鬼市"):TEXT("还差一文，可在城郊旧匣中找到"),J.Change);
        return true;
    }
    const bool Public=Has(TEXT("AshCrowd")),Private=Has(TEXT("AshFlood"));
    const bool Done=Public || Private;
    if(Tag==TEXT("NightWatch"))
    {
        if(!Beat)Beat=Done?194:184;
        Say(Beat);
        H.Aside=TEXT("乌衣会　·　井下有井下的规矩");
        if(Beat!=185)Ask(185,TEXT("白事巷里都有些什么铺子？"));
        if(Beat!=186 && !Done)Ask(186,TEXT("你们守在这里等谁？"));
        return true;
    }
    const bool Paper=Has(TEXT("AshHull")),Iron=Has(TEXT("AshLink")),Wood=Has(TEXT("AshPlan"));
    auto Guide=[&]()
    {
        H.Aside=!Paper?TEXT("空棺过水　·　去白灯笼下的素雪纸扎铺问问"):
            !Iron?TEXT("空棺过水　·　问隔壁冥器铺院里的青面陶匠"):
            !Wood?TEXT("空棺过水　·　往西上石阶，到棺材铺院里找罗木匠"):
            TEXT("空棺过水　·　沿过道到后池，在寄魂堂里找戴狼面的人");
    };
    struct FWitness
    {
        const TCHAR* Shop;
        const TCHAR* Token;
        int32 First;
        const TCHAR* Ask;
        const TCHAR* Then;
    };
    static const FWitness Trades[]={
        {TEXT("NightHull"),TEXT("AshHull"),172,TEXT("谁定的纸船？"),TEXT("没找到人，怎么就急着办丧事？")},
        {TEXT("NightLink"),TEXT("AshLink"),176,TEXT("泥船夫是给谁做的？"),TEXT("谁把它给砸了？")},
        {TEXT("NightPlan"),TEXT("AshPlan"),180,TEXT("活人会订棺材？"),TEXT("沈七打算拿棺材做什么？")}
    };
    for(const auto& W:Trades)
    {
        if(Tag!=W.Shop)continue;
        const int32 A=W.First;
        if(Done)
        {
            const bool News=(Public && A==172) || (Private && A==180);
            if(News)Say(Public?192:193);
            else Say(A==176?195:A==172?175:183);
            if(A==176)
            {
                H.Aside=Public?TEXT("归舟窗　·　七个泥人都被家人领走了，原处留下七盏灯。"):
                    TEXT("归舟窗　·　只亮了四盏灯。沈七和另两人的泥像还在。");
                return true;
            }
            H.Aside=News?(Public?TEXT("次日　·　借百家之声"):TEXT("次日　·　随潮而去")):
                Public?TEXT("空棺过水　·　向素娘打听码头的消息"):TEXT("空棺过水　·　回去问问罗木匠");
            return true;
        }
        if(!Beat)Beat=A+(Has(W.Token)?3:0);
        Say(Beat);
        H.Aside=TEXT("空棺过水");
        if(Beat==A)Ask(A+1,W.Ask);
        else if(Beat==A+1)Ask(A+2,W.Then);
        else
        {
            if(Beat==A+2)Grant(W.Token);
            Guide();
            if(Beat==A+3)Ask(A,TEXT("从头再跟我说说吧。"));
        }
        return true;
    }
    if(Tag==TEXT("NightWolf"))
    {
        if(!Beat)Beat=187;
        const bool Trust=Paper && Iron && Wood;
        if(!Trust)Guide();
        else H.Aside=TEXT("空棺过水");
        Say(Beat);
        if(Beat==187 && !Trust)Ask(196,TEXT("你这双手，怎么像是划船的？"));
        if(Beat==187 && Trust)Ask(188,TEXT("纸样、铁环、船图我都带来了。沈七？"));
        if(Beat==188)Ask(189,TEXT("她在给你办丧事。你还想瞒多久？"));
        if(Beat==189)
        {
            H.Aside=TEXT("空棺过水　·　这一回，由你拿主意");
            Ask(190,TEXT("告诉你妻子，让她带街坊抬空棺去码头讨说法。"));
            Ask(191,TEXT("瞒住她。你按计划上船，事后我再送信。"));
        }
        if((Beat==190 || Beat==191) && !Done)
        {
            Grant(Beat==190?TEXT("AshCrowd"):TEXT("AshFlood"));
            auto& Spot=H.Sites[H.Selected];
            Spot.Reach=-1.;
            H.People[Spot.Person].Departure=1;
            H.Aside=Beat==190?TEXT("口信已托人捎去　·　回纸扎铺听后续"):TEXT("家书已托付　·　回棺材铺听后续");
        }
        return true;
    }
    if(Tag!=TEXT("NightPearl") && Tag!=TEXT("NightPaper"))return false;
    const bool Mother=Tag==TEXT("NightPaper");
    const bool Letter=Has(TEXT("LarkNote")),Seat=Has(TEXT("LarkPass"));
    if(Seat || Letter)
    {
        Say((Mother?147:142)+(Seat?1:0));
        H.Aside=Seat?TEXT("纸轿与琵琶　·　帘外一席"):TEXT("纸轿与琵琶　·　桂花糖");
        return true;
    }
    H.Aside=TEXT("纸轿与琵琶");
    if(!Beat)Beat=Mother?(Has(TEXT("LarkSilk"))?146:144):(Has(TEXT("LarkSong"))?139:137);
    Say(Beat);
    switch(Beat)
    {
        case 137: Ask(138,TEXT("为什么逃婚？"));break;
        case 138: Ask(139,TEXT("你是怕她又来接你走吗？"));break;
        case 139:
            Grant(TEXT("LarkSong"));
            if(Has(TEXT("LarkSilk")))
            {
                H.Aside=TEXT("那晚是你娘撩的帘子。如今，她把选择留给了你。");
                Ask(140,TEXT("先写封信吧。我替你送。"));
                Ask(141,TEXT("请她隔着帘子听一回。"));
            }
            else H.Aside=TEXT("问问高街尽头纸轿行的扎纸人");
            break;
        case 140: Grant(TEXT("LarkNote"));H.Aside=TEXT("信已送到。回头问问她们的近况。");break;
        case 141:
            Grant(TEXT("LarkPass"));
            if(auto Page=Read(TEXT("Masked")))Reserve(H,*Page);
            H.Aside=TEXT("一曲将起。回头看看珠帘外的人。");
            break;
        case 144: Ask(145,Has(TEXT("BrokenOath"))?TEXT("你们连玉都当了。刀呢？"):TEXT("你当时为什么不拦下那把刀？"));break;
        case 145: Ask(146,TEXT("那为什么还要送一顶轿子？"));break;
        case 146: Grant(TEXT("LarkSilk"));H.Aside=TEXT("去高街另一头的绛珠楼找阿晚");break;
    }
    return true;
}
}
