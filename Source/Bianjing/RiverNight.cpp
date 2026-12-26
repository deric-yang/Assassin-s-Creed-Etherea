#include "RiverNight.h"
#include "RiverEaves.h"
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
        FString Walk;
        if(Row.TryGetStringField(TEXT("gait"),Walk))N.Gait=FName(*Walk);
        N.Job=N.At.Z> -300.?TEXT("Porter"):TEXT("Market");
        FString Key;
        if(!Row.TryGetStringField(TEXT("k"),Key))continue;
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
    if(H.Journal.Satchel.Contains(TEXT("LarkPass")))Reserve(H,*Page);
    UE_LOG(LogTemp,Display,TEXT("BIAN market guests %d"),H.People.Num()-First);
}

bool Dress(ARiverEaves& H,FVisitor& N)
{
    if(N.Mask.IsNone() || GUsingNullRHI)return true;
    auto* Body=N.Body;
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
