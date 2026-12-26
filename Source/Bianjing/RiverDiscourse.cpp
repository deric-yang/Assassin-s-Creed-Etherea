#include "RiverEaves.h"
#include "RiverBanquet.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverVeil.h"
#include "RiverSeason.h"
#include "ProceduralMeshComponent.h"

void ARiverEaves::Reply()
{
    if(!Sites.IsValidIndex(Selected))return;
    using V=ERiverVisit;
    const auto& S=Sites[Selected];
    Headline=S.Speaker;
    Speech=S.Story;
    Highlight=0;
    Choices.Reset();
    Aside.Reset();
    switch(S.Work)
    {
        case V::Talk:River::Banquet::Speak(*this);break;
        case V::Outing:Spring.Welcome(*this);break;
        case V::Wells:Listening.Begin(*this);break;
        case V::Vigil:Vigil.Begin(*this);break;
        case V::Cabinet:case V::Imprint:Primer.Page(*this);break;
        case V::Quill:Verse.Welcome(*this);break;
        case V::Music:case V::Kiln:case V::Lantern:
            Chimes.Welcome(*this);break;
        case V::Irrigate:case V::Fishery:case V::Towpath:
            Harvest.Welcome(*this);break;
        case V::Mirror:
            Costume=Player->Veil?Player->Veil->StyleId:0;
            Highlight=Costume;
            Choices={TEXT("清水净面"),TEXT("点一瓣梅花钿"),TEXT("试一笔螺子黛")};
            break;
        case V::Tutor:
            Speech=Tutor.Read().Answer;
            Choices=Tutor.Read().Choices;
            Aside=Tutor.Read().Title;
            break;
        case V::Divination:
            Choices={TEXT("问行舟"),TEXT("问功名"),TEXT("问归人")};
            break;
        case V::Lot:
            Choices={TEXT("摇签筒"),TEXT("为远人求一签"),TEXT("问殿里的旧事")};
            break;
        case V::Incense:
            if(Offered.Contains(S.Tag))Speech=TEXT("香已燃过半寸，细灰落进炉里。");
            Choices={TEXT("为亲人燃香"),TEXT("为行旅燃香"),TEXT("为无名人燃香")};
            break;
        case V::Prayer:
            if(Petition==1)Choices={TEXT("替渡口的阿婆系绡"),TEXT("愿江河无恙"),TEXT("愿故人长安")};
            else Choices={TEXT("读一读风里的祈愿"),TEXT("愿江河无恙"),TEXT("愿故人长安")};
            break;
        case V::Prodigal:
            if(Petition==0)Choices={TEXT("我替您走这一趟"),TEXT("他去了哪里？")};
            if(Petition==1)Speech=TEXT("上面大殿外有棵老树。红绡别系太牢，得叫风捎到他船上去。");
            if(Petition==2)Choices={TEXT("绡已系好，请宽心"),TEXT("您还在等么？")};
            if(Petition==3)Speech=TEXT("我也该回家煮饭了。锅里，多抓一把米。");
            break;
        case V::Harp:
            if(Seal)Speech=TEXT("那根断弦下的小字仍在。朝大殿佛座背后找，莫惊了香客。");
            Choices={TEXT("顺着断弦摸索"),TEXT("辨认底座上的小字")};
            break;
        case V::Secret:
            if(Seal>=2)Speech=TEXT("匣中只余木屑。那张旧愿单上，字迹仍清楚。");
            else Choices={TEXT("叩一叩莲座"),TEXT("试推暗榫")};
            break;
        case V::Bell:
            Choices={TEXT("轻叩一声"),TEXT("为夜渡人撞钟")};break;
        case V::Scribe:
            if(InkPage==1)Speech=TEXT("东边芸窗的砚边还搁着半纸残篇。纸薄，莫下重手。");
            else if(InkPage==2)Choices={TEXT("交还补完的诗笺")};
            else if(InkPage==3)Speech=TEXT("先生把我的坏字圈在墙上了。说是知耻近乎勇。");
            else Choices={TEXT("我替你找回下联"),TEXT("你是从哪里抄的？")};
            break;
        case V::Ink:
            Choices={TEXT("研墨临池"),TEXT("揭开砚边的旧纸")};break;
        case V::Bowl:
            Choices={TEXT("尝一口新茶"),TEXT("听茶博士说茶")};break;
        case V::Scriptorium:
            Choices={TEXT("读功德簿"),TEXT("查山门旧录")};
            if(Seal==2)Choices.Add(TEXT("替无名石匠添一笔"));
            if(Seal==3)Speech=TEXT("你在册页旁注「造像石师，赠子一卷」。翻过一页，有个石姓学生还愿的手印。");
            break;
        case V::Medic:
            if(Aid==0)Choices={TEXT("帮药农找送药人"),TEXT("看看新晒的草药")};
            if(Aid==1)Speech=TEXT("往西走到塔脚，找那位守着车辙的脚夫。");
            if(Aid==2)Choices={TEXT("脚夫说，明早来取")};
            if(Aid==3)Speech=TEXT("这批紫苏总算能赶上早船。");
            break;
        case V::Wander:
            if(Aid==1)Choices={TEXT("替药农捎个口信")};
            else if(Aid>=2)Speech=TEXT("明早挑起药担，我便沿这条路一直走到虹桥。");
            break;
        case V::Spinner:
            Choices={TEXT("试转风轮"),TEXT("听听竹哨")};break;
        case V::Seal:
            Choices={TEXT("拓下塔砖上的字")};break;
        case V::Spice:
            Choices={TEXT("辨香"),TEXT("问香客来处")};break;
        case V::Glasslight:
            Choices={Player->Weather && Player->Weather->bEvening?TEXT("等一场天明"):TEXT("等华灯初上")};
            break;
        case V::Valley:
            Choices={TEXT("顺着风听")};break;
        case V::Crane:
            Choices={TEXT("替孩子放飞纸鹤")};break;
        default:break;
    }
}

void ARiverEaves::DrawLot(bool Temple,int32 School)
{
    // Solid / split strokes are generated from the same three bits as
    // the physical board at the stall, read from the bottom up.
    struct FSign{const TCHAR* Title;const TCHAR* Image;const TCHAR* Verse;};
    static const FSign Deck[]={
        {TEXT("坤"),TEXT("地"),TEXT("新土埋旧根，迟开未必迟。")},
        {TEXT("震"),TEXT("雷"),TEXT("头声惊宿鸟，次声好开门。")},
        {TEXT("坎"),TEXT("水"),TEXT("有石当江心，且借回流过。")},
        {TEXT("兑"),TEXT("泽"),TEXT("泽上分明月，分来两处圆。")},
        {TEXT("艮"),TEXT("山"),TEXT("到岭歇双脚，回头认来路。")},
        {TEXT("离"),TEXT("火"),TEXT("添油灯愈亮，护焰莫迎风。")},
        {TEXT("巽"),TEXT("风"),TEXT("过隙不闻声，竹林先相告。")},
        {TEXT("乾"),TEXT("天"),TEXT("云散无边际，孤帆识远天。")}
    };
    const int32 Previous=Lot;
    Lot=Previous<0?Chance.RandRange(0,7):(Previous+Chance.RandRange(1,7))%8;
    ++Portents;
    const auto& Sign=Deck[Lot];
    if(Temple)
    {
        Aside=FString::Printf(TEXT("第 %d 签"),Lot+1);
        Speech=FString(Sign.Verse)+(School==0?TEXT("　把竹签放回去吧，莫误了后来人。"):TEXT("　远人行在路上，替他留一盏灯。"));
        return;
    }
    Aside=FString::Printf(TEXT("%s卦　·　象%s"),Sign.Title,Sign.Image);
    static const TCHAR* Notes[]={
        TEXT("若明日开船，渡口先问一问艄公的气色。"),TEXT("可试这一程，须备好回头的船钱。"),
        TEXT("莫只顾榜上那一行字，抬头还有春山。"),TEXT("半卷书，也要从头读到尾。"),
        TEXT("等信的日子，先把欠下的信回了。"),TEXT("归人也在等你，门外那盏灯留到三更。")};
    Speech=FString(Sign.Verse)+TEXT("　")+Notes[School*2+(Lot%2)];
}

void ARiverEaves::Select(int32 Which)
{
    if(!Sites.IsValidIndex(Selected) || Exit>=0.f || !Choices.IsValidIndex(Which))return;
    using V=ERiverVisit;
    const auto& S=Sites[Selected];
    if(S.Work==V::Vigil)
    {
        if(Vigil.Choose(*this,Which))
        {
            ++Clicks;Start=Act;
            if(Player->Sound)Player->Sound->Cue("Rustle");
        }
        return;
    }
    if(S.Work==V::Talk && River::Banquet::Speak(*this,Which))
    {
        ++Clicks;Start=Act;
        return;
    }
    if(S.Work==V::Peddler || S.Work==V::Rumour || S.Work==V::Parcel || S.Work==V::Trace)
    {
        Journal.Choose(*this,Which);return;
    }
    if(S.Work==V::Tutor)
    {
        if(!Tutor.Select(Which))return;
        if(Player->Sound)Player->Sound->Cue("Rustle");
        ++Clicks;Start=Act;
        Reply();return;
    }
    if(S.Work==V::Wells)
    {
        if(Listening.Choose(*this,Which)){++Clicks;Start=Act;}
        return;
    }
    if(S.Work==V::Cabinet || S.Work==V::Imprint)
    {
        if(Primer.Choose(*this,Which)){++Clicks;Start=Act;}
        return;
    }
    if(S.Work==V::Quill)
    {
        if(Verse.Choose(*this,Which)){++Clicks;Start=Act;}
        return;
    }
    if(S.Work==V::Outing)
    {
        if(Spring.Select(*this,Which)){++Clicks;Start=Act;}
        return;
    }
    if(S.Work==V::Irrigate || S.Work==V::Fishery || S.Work==V::Towpath)
    {
        if(Harvest.Select(*this,Which)){++Clicks;Start=Act;}
        return;
    }
    if(S.Work==V::Music || S.Work==V::Kiln || S.Work==V::Lantern)
    {
        if(Chimes.Pick(*this,Which)){++Clicks;Highlight=Which;Start=Act;}
        return;
    }
    if((S.Work==V::Prayer || S.Work==V::Bell || S.Work==V::Secret) && Act<.95f)return;
    if(S.Work==V::Mirror && Act-Start<1.36f)return;
    if(Act-Start<(S.Work==V::Bell?2.7f:S.Work==V::Prayer?2.18f:S.Work==V::Divination || S.Work==V::Lot?1.61f:.61f))return;
    ++Clicks;Highlight=Which;Start=Act;
    FName Sound="Rustle";
    const bool A=Which==0,B=Which==1;
    switch(S.Work)
    {
        case V::Mirror:
            Costume=Which;
            Speech=A?TEXT("铜光认得你的本来面目。"):B?TEXT("眉心这一点朱红，倒比花儿还俏。"):TEXT("两笔青黛，眉目就藏不住了。");break;
        case V::Lot:
            if(Which==2){Speech=TEXT("持国天王的琵琶缺了一根弦。老师父说，弦下藏着一位石匠的心事。");Aside.Reset();break;}
            DrawLot(true,Which);Sound="Fortune";break;
        case V::Divination:DrawLot(false,Which);Sound="Fortune";break;
        case V::Incense:
            ++Incense;Offered.Add(S.Tag);
            Speech=A?TEXT("一炷清香，愿家中老幼少病痛。"):B?TEXT("烟往东去，愿行舟夜里都有灯。"):TEXT("无人问津的坟头，也有草木逢春。");
            Aside=TEXT("香烟初起");Growth=4.19f;break;
        case V::Prayer:
            if(!A || Petition==1){bRed=true;TieAt=Age;}
            if(A && Petition==1){Petition=2;Speech=TEXT("红绡上绣着一只船。风过树梢，船也开了。回去告诉阿婆吧。");Choices.Reset();}
            else Speech=A?TEXT("「阿照，娘没怪过你。回家吃饭。」"):B?TEXT("双结压在枝头，愿汴河春水不涨。"):TEXT("风把两角拂到一处，红绡便似合了掌。");
            break;
        case V::Prodigal:
            if(A){Petition=Petition==2?3:1;Speech=Petition==3?TEXT("昨夜有船停在旧渡，船头也系着这么一根红绡。孩子怕我骂他，你说，这傻孩子。"):TEXT("多谢你。红绡替我系在大殿门口的老树上，可好？");Choices.Reset();}
            else Speech=TEXT("他押船运粮，一去两年。欠了船行一笔钱，信也不敢捎回家。");break;
        case V::Harp:
            Seal=FMath::Max(Seal,1);Speech=TEXT("断弦下压着一条竹片。「莲座背阴，第三瓣向左推。」");Aside=TEXT("石匠的竹片");Choices.Reset();break;
        case V::Secret:
            Sound="Fortune";
            if(A)Speech=TEXT("第三瓣莲花后面，回声空空。");
            else if(!Seal)Speech=TEXT("纹丝不动。莲瓣上，刻着一把缺弦的琵琶。");
            else
            {
                Seal=FMath::Max(Seal,2);++Secrets;Choices.Reset();
                Sound=NAME_None;LockNotes=0;Unseal=Age+FMath::Max(0.f,1.371f-Act);
                Speech=TEXT("匣中藏着一页愿单。「凿石十七年，愿吾儿得入书院。」署名只剩一个石字。去藏经楼认一认。");
                Aside=TEXT("莲底残笺");
            }
            break;
        case V::Bell:Chime=Age;bLoud=B;bChiming=true;Sound=NAME_None;Speech=A?TEXT("暮鼓未动，山谷已把这一声送了回来。"):TEXT("云下的船家听见钟声，知道可以认岸了。");break;
        case V::Scribe:
            if(A){InkPage=InkPage==2?3:1;Speech=InkPage==3?TEXT("「一河灯火照归人」。原来先生惦着的是渡口等人的家眷。"):TEXT("我抄到「两岸书声催客棹」，砚台就打翻了。芸窗那边还剩一张底稿。");Choices.Reset();}
            else Speech=TEXT("先生自作的，在东斋芸窗。你可莫说是我打翻了砚台。");break;
        case V::Ink:
            ++Inkstone;
            if(B && InkPage==1)InkPage=2;
            Speech=A?TEXT("笔锋轻提，末一捺刚好收在纸边。"):TEXT("砚底压着半句诗。「一河灯火照归人」。是明伦堂里学子丢的么？");break;
        case V::Bowl:
            InspectDetail=Which+1;
            Speech=A?TEXT("茶汤微苦，回甘时听得见窗外读书声。"):TEXT("水沸如鱼眼时，正好冲开头一盏。再急一分，沫就老了。");break;
        case V::Scriptorium:
            InspectDetail=Which+1;
            if(A)Speech=TEXT("「刻天王像，石姓，携子寓云水寮。所酬尽施作束脩。」这里果然漏了他的名。");
            else if(B)Speech=TEXT("西廊过钟阁，东廊接书院。旧时讲经的人从含章塔下来，必经此处。");
            else {Seal=3;Speech=TEXT("你在册页旁注「造像石师，赠子一卷」。翻过一页，有个石姓学生还愿的手印。");Choices.Reset();}
            break;
        case V::Medic:
            if(A){Aid=Aid==2?3:1;Speech=Aid==3?TEXT("劳你两头走，拿这包紫苏叶熏熏衣裳。"):TEXT("西塔脚下有位挑夫，替我问一声，明早可有空挑药？");Choices.Reset();}
            else Speech=TEXT("紫苏叶背带紫，揉开一股清气。闻见了么？");break;
        case V::Wander:Aid=2;Choices.Reset();Speech=TEXT("明早第一声鸡叫我就到，劳你知会药农。");break;
        case V::Spinner:Speech=A?TEXT("竹篾一旋，檐下的影子追着你的手跑。"):TEXT("巷口来一阵风，竹哨的声音越过了屋脊。");WheelMotion=3.f;break;
        case V::Seal:Speech=TEXT("拓纸上浮出「河清」二字，旁边还有窑工按下的一枚指印。");break;
        case V::Spice:InspectDetail=Which+1;Speech=A?TEXT("桂皮、白芷，再添几片去岁晒的橘皮。"):TEXT("这位施主自陈州来，愿故乡今年少些涝。");break;
        case V::Glasslight:
            if(Player->Weather)
            {
                Player->Weather->ChangeHour();
                const bool Dusk=Player->Weather->bEvening;
                Choices={Dusk?TEXT("等一场天明"):TEXT("等华灯初上")};
                Speech=Dusk?TEXT("楼上的灯一盏盏亮了。风一吹，河里就有了好几条灯街。"):
                    TEXT("天光落在水面，第一船早茶正往城里送。窗台上放着两只空杯。");
                Sound="WatchBell";
            }
            break;
        case V::Valley:Speech=TEXT("钟声从云外转回来，应声的却是山门下的风铎。");Sound="ShrineBell";break;
        case V::Crane:Speech=TEXT("纸鹤顺风兜了一圈，飞过塔檐。");AirTime=Age;break;
        default:break;
    }
    if(!Sound.IsNone() && Player->Sound)Player->Sound->Cue(Sound);
}
