#include "RiverGlean.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "Engine/Texture2D.h"
#include "InputCoreTypes.h"

const FGleanBook::FLeaf FGleanBook::Records[Leaves]={
        {0,TEXT("WellSeal"),TEXT("一寸街"),TEXT("东门犬卧方寸地"),TEXT("睡里还听百货声"),TEXT("东水门外的台基"),TEXT("若把桥头的街市印在纸上，谁来看摊？刻印人便在印鼻上刻了条狗。")},
        {0,TEXT("RougeBills"),TEXT("双面红"),TEXT("两户同开一面镜"),TEXT("一边脂粉一边炊"),TEXT("阿莲铜镜旁的小脚箱"),TEXT("有人挑过最红的一盒胭脂，只在账上添了半碗米。镜子里那人画着红脸，点头作数。")},
        {1,TEXT("ReverseScript"),TEXT("倒着唱"),TEXT("戏棚衣箱春未老"),TEXT("翻身白发唱垂髫"),TEXT("牡丹棚北边的衣箱"),TEXT("一场戏罢，小旦收了两份彩钱，一份托人捎回二十年前，给唱老旦的娘。")},
        {1,TEXT("GourdCap"),TEXT("会叫的木头"),TEXT("球未离靴先喝彩"),TEXT("黄杨眼里住鸣虫"),TEXT("蹴鞠场北看台外"),TEXT("日头落到看台底下，小孩把塞子叩在石阶上。远处有人循声来收摊。")},
        {2,TEXT("CopperRub"),TEXT("半轮月"),TEXT("南埠芦根生两月"),TEXT("折来才够一人还"),TEXT("南埠东岸的苇丛旁"),TEXT("汴水把旧钱磨平了。拓纸一折，两个半月刚好圆。那天最后一班船没有收钱。")},
        {2,TEXT("BankMantle"),TEXT("鱼儿上肩"),TEXT("苇深旧匣藏春雨"),TEXT("百尾银鱼响上肩"),TEXT("下游苇荡的旧船箱"),TEXT("河上有个孩子，生来就爱听雨。赶上晴天，爹便在他的蓑衣背上轻轻撒一把米。")},
        {2,TEXT("BoatSong"),TEXT("歇一声"),TEXT("北郭水车翻月白"),TEXT("船歌唱到第几行"),TEXT("北郭水车北面的木匣"),TEXT("改过三回的船歌，到这一行都空着。撑篙的人看了看水面，朝靠窗的客人欠了欠身。")},
        {3,TEXT("SleeveNote"),TEXT("茶渍"),TEXT("试泉亭后阶前纸"),TEXT("半幅家书半盏茶"),TEXT("试泉亭后面的石级"),TEXT("道旁卖饼的老婆婆每天来听背诗。可惜背到最好的一句，孩子就去换饼了。")},
        {3,TEXT("CraneCup"),TEXT("青天倒"),TEXT("观澜窗下白衣客"),TEXT("杯里浮来七级塔"),TEXT("观澜阁高处的窗下"),TEXT("把盏放在雨里，先接住一座塔，再接住一片天。等鹤落下来，水已经满了。")},
        {3,TEXT("TwoInks"),TEXT("回锋"),TEXT("芸窗纸落东墙下"),TEXT("两色松烟问一枣"),TEXT("书院芸窗外，贴着东墙找"),TEXT("这字原是背着先生写的。墨未干，纸一叠，妹妹看见正面，先生倒看见了背面。")},
        {4,TEXT("PlumVase"),TEXT("只容一枝"),TEXT("云水寮西金补雪"),TEXT("瓶中春色只一枝"),TEXT("云水寮西墙旁"),TEXT("座上有人嫌瓶口小，容不下满园的梅。次日天晴，墙上的花影恰好从瓶口长了出来。")},
        {4,TEXT("TowerPoem"),TEXT("铃舌"),TEXT("含章石槛风偏静"),TEXT("新诗一卷止铃声"),TEXT("含章塔下的石栏边"),TEXT("城里来的人睡得浅。守塔人拿纸条塞住铃舌，风翻了一夜，才把这首诗背熟。")},
        {4,TEXT("Splice"),TEXT("瓜子"),TEXT("闻钟更向西龛去"),TEXT("绳里深埋一粒秋"),TEXT("闻钟阁西，入石窟往侧龛看"),TEXT("印在泥地上的鞋底早干了。瓜子还嵌在绳眼里，两头的人却各记得一场不同的大水。")},
        {4,TEXT("MarshBlade"),TEXT("问水"),TEXT("西廊旧匣横秋水"),TEXT("三雁分飞各一方"),TEXT("闻钟阁西廊的旧匣"),TEXT("在山中问路，守山人拔出剑来。剑上三只雁各指一方。他自己也笑了。")},
        {5,TEXT("Puppet"),TEXT("小胡旋"),TEXT("桑阴匣里何人舞"),TEXT("裙上金铃小似沙"),TEXT("西北桑坞，蚕舍外的木箱"),TEXT("我见过一个学舞的孩子。她把小俑放在碗沿上，一圈圈追着它转，连茶水也转起来。")},
        {5,TEXT("Mallard"),TEXT("回首"),TEXT("西南钟畔凫回首"),TEXT("不见波纹只见烟"),TEXT("西南竹涧，钟棚附近的匣子"),TEXT("掌柜说这只凫从来没下过水。点了香，白烟从翅尖散开，满屋都是水纹。")},
        {5,TEXT("RedFish"),TEXT("放生"),TEXT("燕尾亭边风正好"),TEXT("榆鱼无线也能游"),TEXT("东南郊放纸燕的亭子外"),TEXT("心急的木匠钻到最后一条鱼，偏把孔留了半寸。孩子说，这条放它自己游吧。")},
};

const TCHAR* FGleanBook::Name(int32 Area)
{
    static const TCHAR* const Names[]={TEXT("桥市"),TEXT("瓦舍"),TEXT("汴河"),TEXT("书院"),TEXT("西山"),TEXT("四郊")};
    static_assert(UE_ARRAY_COUNT(Names)==Regions);
    return Names[Area];
}

int32 FGleanBook::Begin(int32 Area)
{
    for(int32 I=0;I<Leaves;++I)if(Records[I].Section>=Area)return I;
    return Leaves;
}

int32 FGleanBook::Count(const FRiverJournal& J,int32 Area)
{
    int32 N=0;
    for(const auto& A:Records)if((Area==INDEX_NONE || A.Section==Area) && J.Satchel.Contains(A.Key))++N;
    return N;
}

bool FGleanBook::Taken(const FRiverJournal& J)const
{
    return bOpen && J.Satchel.Contains(Records[Index].Key);
}

void FGleanBook::Flip(ARiverEaves& H,bool Active)
{
    bPicture=Active;
    H.GleanView=nullptr;
    if(Active && !GUsingNullRHI)
        H.GleanView=River::Asset<UTexture2D>(FString(TEXT("Scroll/T_Glean_"))+Records[Index].Key);
    Age=0.f;
}

void FGleanBook::Open(ARiverEaves& H)
{
    auto& J=H.Journal;
    if(Index==INDEX_NONE)
    {
        Index=0;
        double Closest=TNumericLimits<double>::Max();
        for(int32 I=0;I<Leaves;++I)
        {
            const auto& A=Records[I];
            if(J.Satchel.Contains(A.Key))continue;
            const auto* Spot=J.Caches.FindByPredicate([&A](const auto& It){return It.Key==A.Key;});
            if(!Spot)continue;
            const double Dist=FVector::DistSquared(Spot->Origin,H.Player->GetActorLocation());
            if(Dist<Closest){Index=I;Closest=Dist;}
        }
    }
    J.bDrag=false;
    J.Flash=0.f;
    if(J.Air!=INDEX_NONE)J.Listen(H,INDEX_NONE);
    bOpen=true;
    if(!H.GleanSilk && !GUsingNullRHI)
        H.GleanSilk=River::Asset<UTexture2D>(TEXT("Scroll/T_Gleanings"));
    Flip(H,false);
    if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
}

void FGleanBook::Close(ARiverEaves& H)
{
    bOpen=false;bSeal=false;
    Flip(H,false);
    if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
}

// Escape first rolls up a detail, then puts the book back on the shelf.
// Inspecting a solved page selects the specimen without using or equipping it.
void FGleanBook::Input(ARiverEaves& H,const FKey& K,bool Press,bool Move)
{
    if(!Move)return;
    auto& J=H.Journal;
    const bool Back=K==EKeys::Escape || K==EKeys::BackSpace || K==EKeys::Gamepad_FaceButton_Right;
    const bool See=K==EKeys::Enter || K==EKeys::E || K==EKeys::Gamepad_FaceButton_Bottom;
    const bool Sign=K==EKeys::F || K==EKeys::Gamepad_RightThumbstick;
    const bool Look=K==EKeys::R || K==EKeys::Gamepad_FaceButton_Left;
    if(bSeal)
    {
        if(Press && (Back || Sign || See))
        {
            bSeal=false;Flip(H,false);
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        return;
    }
    const bool Found=Taken(J);
    if(Press && Back && !bPicture){Close(H);return;}
    if(Press && Sign && Count(J)==Leaves)
    {
        Flip(H,false);bSeal=true;
        if(!GUsingNullRHI)H.GleanView=River::Asset<UTexture2D>(TEXT("Scroll/T_HandCity"));
        if(H.Player->Sound)H.Player->Sound->Cue("Survey");
        return;
    }
    if(Press && See && Found)
    {
        const auto* Article=J.Find(Records[Index].Key);
        if(!Article)return;
        Close(H);
        J.Page=Article->Kind+1;J.Tab(H,0);
        const int32 Pick=J.Listing.Find(Article->Key);
        if(Pick>=0){J.Row=Pick;J.Detail(H,true);}
        return;
    }
    if(Press && (Look || Back || See))
    {
        Flip(H,!bPicture);
    }
    else
    {
        const int32 Area=Records[Index].Section;
        const int32 Start=Begin(Area),Total=Begin(Area+1)-Start;
        if(K==EKeys::A || K==EKeys::Left || K==EKeys::Gamepad_DPad_Left || K==EKeys::Gamepad_LeftShoulder)
            Index=Begin((Area+Regions-1)%Regions);
        else if(K==EKeys::D || K==EKeys::Right || K==EKeys::Gamepad_DPad_Right || K==EKeys::Gamepad_RightShoulder)
            Index=Begin((Area+1)%Regions);
        else if(K==EKeys::W || K==EKeys::Up || K==EKeys::Gamepad_DPad_Up || K==EKeys::MouseScrollUp)
            Index=Start+(Index-Start+Total-1)%Total;
        else if(K==EKeys::S || K==EKeys::Down || K==EKeys::Gamepad_DPad_Down || K==EKeys::MouseScrollDown)
            Index=Start+(Index-Start+1)%Total;
        else return;
        Flip(H,false);
    }
    if(H.Player->Sound && J.Time>J.Linger)
    {
        H.Player->Sound->Cue("Rustle");
        J.Linger=J.Time+.179f;
    }
}
