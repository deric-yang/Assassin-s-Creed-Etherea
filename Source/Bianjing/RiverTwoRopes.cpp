#include "RiverJournal.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "Engine/Texture2D.h"
#include "InputCoreTypes.h"

// What is known depends on the speaker. On the 'cable' page the mother
// knows what was in the boy's palm; only Zou has admitted to the cut.
// On a retelling, do not use the bag, old ending count or furthest page.
FRiverFlood::EChapter FRiverFlood::Proof(const FString& Scene,const FString& Speaker)
{
    if(Scene==TEXT("named"))return Page::Names;
    if(Scene==TEXT("break"))return Page::Witness;
    if(Scene==TEXT("keep"))return Page::Winter;
    if(Scene==TEXT("consent"))return Page::Consent;
    if(Scene==TEXT("lantern"))return Page::Notch;
    if(Scene==TEXT("hunger") || Scene==TEXT("knife"))
        return Speaker==TEXT("Zou")?Page::Charcoal:Page::Cut;
    if(Scene==TEXT("cable") || Scene==TEXT("mercy"))
        return Speaker==TEXT("Zou")?Page::Cut:Speaker==TEXT("Jin")?Page::Fibre:Page::Cords;
    if(Scene==TEXT("saved") || Scene==TEXT("remember"))
        return Speaker==TEXT("Fa")?Page::Cords:Page::Child;
    if(Scene==TEXT("child") || Scene==TEXT("ear"))return Page::Child;
    return Page::Notice;
}

const TCHAR* FRiverFlood::Name(int32 Person) const
{
    switch(Person)
    {
        case 0:return Stage==Page::Notice?TEXT("船头的孩子"):TEXT("无闻");
        case 1:return TEXT("金嫂");
        case 2:return TEXT("邹师傅");
        default:
            if(Stage==Page::Names)return TEXT("阿秀和小满");
            if(Stage==Page::Witness)return TEXT("阿秀母女");
            return TEXT("卖瓜母女");
    }
}

const TCHAR* FRiverFlood::Focus() const
{
    switch(Stage)
    {
        case Page::Notice:return TEXT("碑上写着「无一人遇难」。那条小船呢？");
        case Page::Child:return TEXT("金嫂等儿子睡个好觉。无闻等一句准话。");
        case Page::Cords:return TEXT("岸上一根，船尾一根。孩子手里是哪一根？");
        case Page::Fibre:return TEXT("岸绳上缠着红布。无闻手里，也扎过一截红丝。");
        case Page::Cut:return TEXT("无闻没松手。断的是另一根绳。");
        case Page::Charcoal:return TEXT("十二户的炭钱，和母女俩的名字，系在一张纸上。");
        case Page::Notch:return TEXT("绳上有两处刀口。谁也没听见她亲口说为什么。");
        case Page::Consent:return TEXT("这一次，让他自己开门。");
        case Page::Witness:return TEXT("十二户联名改碑，州里把炭钱扣下了。");
        case Page::Winter:return TEXT("灶里生了火。刻碑的人说，明年再来。");
        case Page::Names:return TEXT("碑样添了两个名字。「义士」一栏，空着。");
    }
    return TEXT("");
}

FRiverFlood::FNote FRiverFlood::Entry() const
{
    // Handwritten observations, not extra dialogue attributed to a witness.
    switch(Subject)
    {
        case 0:
            if(Stage==Page::Notice)return {TEXT("喊声从哪儿来"),
                TEXT("十年前发大水，渡船靠了岸，后头那条小船没回来。山上有尊泥佛，凑近它的耳朵，还能听见一个孩子喊「松手」。"),
                TEXT("他在喊谁？为什么十年过去，还能听见？")};
            if(Stage==Page::Child)return {TEXT("他怕自己害了人"),
                TEXT("无闻就是金嫂的儿子。那年他才九岁。醒来时手心破了，船靠了岸，后头那对母女却不见了。"),
                TEXT("他记得自己抓着绳子，却怎么也想不起，最后松没松手。")};
            if(Stage==Page::Cords || Stage==Page::Fibre)return {TEXT("你看他的手"),
                TEXT("岸上扔过来一根绳，渡船后面还有一根拴着小船。无闻记得绳子勒得疼，还记得自己喊过一声「松手」。"),
                TEXT("他抓的是哪根绳？那声「松手」，是冲谁喊的？")};
            if(Stage==Page::Witness)return {TEXT("他终于记起来了"),
                TEXT("「松手！师父，别割！」他想让邹师傅放下刀。自己手里的岸绳，他一直攥到了上岸。如今真相大白，噩梦也跟着回来了。"),
                TEXT("昨晚，他问娘，能不能回家住一晚。")};
            if(Stage==Page::Winter)return {TEXT("手上多了一块红"),
                TEXT("无闻没松过岸绳。可记忆还封在泥里。他在那张写着没人遇难的纸上按了手印。"),
                TEXT("阿婆端来热粥。他两手捧着碗，一口也没喝。")};
            if(Stage==Page::Names)return {TEXT("这一次，由他落笔"),
                TEXT("无闻喊「松手」，是要师父放下刀。他又听到阿秀喊「小满，往娘这边来」。天快亮了，他写下了母女俩的名字。"),
                TEXT("陪他等到天亮的，是门外那盏灯。")};
            if(Stage==Page::Consent)return {TEXT("先在门外等一等"),
                TEXT("他一直握着岸绳，从没松手。十年前大人替他封住记忆。今天他拿着耳泥，自己走到了石阶上。"),
                TEXT("这次，什么时候听、听到哪儿停，该由他自己说。")};
            return {TEXT("十年里，他怪错了人"),
                TEXT("岸上那根绳一直攥在无闻手里。渡船能靠岸，他也出了一份力。断的是船尾那根，和他的手无关。"),
                TEXT("我已经听到答案了。他自己呢？")};
        case 1:
            if(Stage==Page::Notice)return {TEXT("她为什么哭？"),
                TEXT("明天就要刻碑了。金嫂盯着「无一人遇难」那几个字。卖瓜的女人和她女儿，明明都坐在后头的小船上。"),
                TEXT("当时船上那么多人，怎么没人提这母女俩？")};
            if(Stage==Page::Winter)return {TEXT("屋里暖起来了"),
                TEXT("十二户都领了炭。有人给金嫂送来一筐，底下压着些碎碑石。她拿了几块去垫灶脚。"),
                TEXT("儿子问她，卖瓜的娘俩叫什么。她只想得起还欠人家三文钱。")};
            if(Stage==Page::Witness)return {TEXT("这回她留在床边"),
                TEXT("金嫂想起卖瓜人的名字叫阿秀。儿子睡着了还在使劲攥拳，和他九岁那年一样。"),
                TEXT("这次，她没去找人封住儿子的记忆。她坐在旁边，等儿子把手伸过来。")};
            if(Stage==Page::Names)return {TEXT("她翻出了那页瓜账"),
                TEXT("纸上记的是三文欠账，落款却替母女找回了一个名字。金嫂还记起，阿秀总把最甜的那一小块瓜留给无闻。"),
                TEXT("她说，儿子肯说一句，她就坐下听一句。")};
            if(Stage==Page::Fibre)return {TEXT("她把红丝留了十年"),
                TEXT("无闻小时候跟娘学打绳结。洪水那晚，金嫂从儿子手心的伤口里挑出一截红丝，至今还收着。"),
                TEXT("那天只有岸上扔来的绳子缠了红布。可小船又是怎么断开的？")};
            if(Stage==Page::Child || Stage==Page::Cords)return {TEXT("睡着了还在使劲"),
                TEXT("金嫂的儿子无闻活下来了，可他一睡着就攥拳，指甲把手心都掐破了。后来那一刻被封进了泥佛的耳朵里。"),
                TEXT("孩子能睡着了。可他也忘了自己那晚做过什么。")};
            return {TEXT("她只想让儿子睡一晚"),
                TEXT("那晚过后，无闻在梦里还紧攥着绳子。金嫂盼他能睡安稳。谁知道封住那一刻，连他没松手的证据也封住了。"),
                TEXT("现在，十二户都盼着领炭钱。可要领钱，得请他按手印，认下这句「无一人遇难」。")};
        case 2:
            if(Stage==Page::Notice)return {TEXT("大伙儿要给他立碑"),
                TEXT("邹师傅把一船人带回了岸上。十二户人家说他救了大伙儿的命。他自己却总提起那条没回来的小船。"),
                TEXT("一块记功的碑，他为什么迟迟不肯刻？")};
            if(!Known())return {TEXT("只剩他还记得"),
                TEXT("邹师傅把断绳那一刻封进了佛耳。渡船上的人睡踏实了。他守着这团泥，替整船人听了十年的哭声。"),
                TEXT("他还记得船尾出了什么事。该请他亲口说一遍。")};
            if(Stage==Page::Winter)return {TEXT("还得他继续守着"),
                TEXT("他借口碑石开裂，把刻碑的日子拖到了明年。炭钱发了，耳泥还留在窟里。"),
                TEXT("水声里多了一阵劈柴声。还是只有他能听见那一声「松手」。")};
            if(Stage==Page::Witness)return {TEXT("他要在碑上补一句"),
                TEXT("十二户都记起了他怎样割断船尾的绳子。他特意托人写清楚，动刀以前，他答应过要等母女俩上船。"),
                TEXT("要是只刻一句「救了十二户」，还少了谁的故事？")};
            if(Stage==Page::Notch || Stage==Page::Consent || Stage==Page::Names)
                return {TEXT("他也在找一句宽心话"),
                TEXT("邹师傅割了船尾的绳，还在绳子另一头看见一道刀口。他觉得，卖瓜的母亲也想救大船。"),
                TEXT("那是他的猜想。那位母亲再也没机会说，水里那一刀是为了谁。")};
            return {TEXT("答应过，还是动了刀"),
                TEXT("小船灌水，连渡船也在往下沉。邹师傅刚答应等母女俩上来，就怕两船一起翻，割断了船尾的绳子。"),
                Stage==Page::Charcoal?TEXT("现在开封，十二户可以一起作证。可州里查清以前，过冬的炭钱就发不下来。"):
                    TEXT("有人记得他救了一船人。他记得自己没有等。")};
        default:
            if(Stage==Page::Names)return {TEXT("阿秀，小满"),
                TEXT("一份旧瓜账，一声娘喊女儿的小名。无闻把两个名字写在碑样背后，没填「义士」那一栏。"),
                TEXT("这张纸有了第十三户。十二户的炭钱，还在等州里的回音。")};
            if(Stage==Page::Witness)return {TEXT("先记起一个名字"),
                TEXT("金嫂说，母亲叫阿秀。十二户人家愿意一起作证，改掉那句「无一人遇难」。"),
                TEXT("大伙儿得想想，过冬的炭钱没发下来，这个月怎么熬。")};
            if(Stage==Page::Winter)return {TEXT("碑石还没下刀"),
                TEXT("十二户有了炭，刻碑的事拖到了明年。纸上那句话，一个字也没改。"),
                TEXT("明年再问，还有多少人记得她们？")};
            if(Stage==Page::Notch || Stage==Page::Consent)return {TEXT("绳上的第二道刀口"),
                TEXT("金嫂记得，那母亲一只手把女儿托出水面。另一只手在水下。旧绳上确实还有一道刀口。"),
                TEXT("那只手想救谁？没人看得清。先别替她回答。")};
            if(Known())return {TEXT("一直只叫她卖瓜的"),
                TEXT("船尾的绳子一断，小船就被冲走了。那对母女在河边卖过那么多回瓜，船上却没人问过她们叫什么。"),
                TEXT("同一场大水，为什么有人要刻碑留名，有人连个名字都没留下？")};
            return {TEXT("还有一条小船"),
                TEXT("洪水里，金嫂看见卖瓜的母亲和女儿连同小船沉进水里。岸上的碑样写着「无一人遇难」。"),
                TEXT("如果明天就照着刻，往后还有谁会知道她们也在河上？")};
    }
}


bool FRiverJournal::BoatAvailable(const ARiverEaves& H) const
{
    if(!bReady || bReview || Parting.bOpen || Timed() || Glean.bOpen)return false;
    if(bMenu)
        return bDiary && Tales.IsValidIndex(Book) && Tales[Book].Key==TEXT("Clay") &&
            (Tales[Book].Found() || Recall()!=nullptr);
    return H.Exit<0 && H.Current()==ERiverVisit::Rumour && Tales.IsValidIndex(Colloquy) &&
        Tales[Colloquy].Key==TEXT("Clay") && Tales[Colloquy].Part(H.Selected)!=INDEX_NONE;
}

void FRiverJournal::FoldBoat(ARiverEaves& H)
{
    Flood={};
    H.FerrySilk=nullptr;
}

bool FRiverJournal::BoatKey(ARiverEaves& H,const FKey& K,bool Press)
{
    const bool TurnPage=K==EKeys::G || K==EKeys::Gamepad_Special_Right;
    if(!Flood.Showing())
    {
        if(!Press || !TurnPage || !BoatAvailable(H))return false;
        const auto& T=Tales[bMenu?Book:Colloquy];
        const auto* Prior=bMenu?Recall():nullptr;
        const auto& Scene=Prior?*Prior:T.Now();
        const int Face=bMenu?(Prior?Witness:INDEX_NONE):T.Part(H.Selected);
        const FString Speaker=T.Cast.IsValidIndex(Face)?T.Cast[Face].Key:FString();
        Flood.Stage=FRiverFlood::Proof(Scene.Id,Speaker);
        Flood.Subject=Speaker==TEXT("Fa")?0:Speaker==TEXT("Jin")?1:Speaker==TEXT("Zou")?2:
            Flood.Signed()?3:0;
        Flood.Heading=Scene.Title;
        if(!GUsingNullRHI)H.FerrySilk=River::Asset<UTexture2D>(TEXT("Scroll/T_TwoRopes"));
    }
    else
    {
        // Numbers are tabs while examining the picture. Never let the same
        // press select a reply, dismiss a witness or alter the travel guide.
        if(!Press)return true;
        const int Was=Flood.Subject;
        if(TurnPage || K==EKeys::Escape || K==EKeys::BackSpace || K==EKeys::E ||
            K==EKeys::Enter || K==EKeys::Gamepad_FaceButton_Right || K==EKeys::Gamepad_FaceButton_Bottom)
            FoldBoat(H);
        else if(K==EKeys::A || K==EKeys::Left || K==EKeys::Gamepad_DPad_Left || K==EKeys::Gamepad_LeftShoulder)
            Flood.Subject=(Was+3)%4;
        else if(K==EKeys::D || K==EKeys::Right || K==EKeys::Gamepad_DPad_Right || K==EKeys::Gamepad_RightShoulder)
            Flood.Subject=(Was+1)%4;
        else if(K==EKeys::One || K==EKeys::NumPadOne)Flood.Subject=0;
        else if(K==EKeys::Two || K==EKeys::NumPadTwo)Flood.Subject=1;
        else if(K==EKeys::Three || K==EKeys::NumPadThree)Flood.Subject=2;
        else if(K==EKeys::Four || K==EKeys::NumPadFour)Flood.Subject=3;
        if(Was==Flood.Subject)return true;
    }
    if(H.Player && H.Player->Sound)H.Player->Sound->Cue("Rustle");
    return true;
}
