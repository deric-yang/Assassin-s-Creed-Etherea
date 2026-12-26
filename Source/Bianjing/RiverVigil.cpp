#include "RiverVigil.h"
#include "RiverEaves.h"

namespace
{
struct FLight
{
    FVector Base;
    double Size;
    bool bMissing;
};
const FLight Places[]={
#include "RiverLotusRow.inl"
};

// Left to right when standing on the bank. The same order as the seven
// figures across the potter's counter. Neither a missing crewman's name nor
// his outcome is revealed ahead of the conversation.
struct FLetter
{
    const TCHAR *Hand,*Before,*After,*Still;
};
const FLetter Letters[]={
    {TEXT("掌舵人的儿子"),
     TEXT("爹，我手上的泡都磨成茧了。你答应过，等我能握稳舵，就让我掌一回。"),
     TEXT("今早爹把舵交给我了。刚出湾，他就把手搭上来。爹，你到底让不让我学？"),nullptr},
    {TEXT("纤夫的阿姐"),
     TEXT("娘总说你偏着肩走路，不好看。我也去拉了一天纤。回来没敢让她看。"),
     TEXT("弟弟到家了。我在他衣裳左肩缝了块厚布。他说，姐，你怎么知道是哪边？"),nullptr},
    {TEXT("吹笛人的妻子"),
     TEXT("每回船过桥洞，你都吹三声。今晚桥下有人吹了两声。我在风里等了好久。"),
     TEXT("桥下又响了三声。头一声还没吹完，我就知道是他。"),
     TEXT("有人说他在水里松了手，才让我弟弟爬上了船。弟弟回来了，一直不肯开口。")},
    {TEXT("带着旧鞋的女人"),
     TEXT("河边只捡着一只鞋。做鞋的人说，补一只也得按一双算。我说，那就做一双吧。"),
     TEXT("沈七回来了。他光着脚跑了半条街。倒是我，往码头上走得太急，叫碎瓦划了脚。昨晚是他背我回的家。"),
     TEXT("官府把那张船图收了，说有消息会来敲门。我把新鞋放在门外，他回来就能穿。")},
    {TEXT("舀水人的女儿"),
     TEXT("爹，你的水瓢我拿来当船了。两只蚂蚁坐进去，一只都没掉下来。"),
     TEXT("爹说船舱里进了水，大家拿鞋往外舀。我说以后别忘了带瓢。他说，借你那条船用用。"),nullptr},
    {TEXT("补网人的母亲"),
     TEXT("灶上炖了条鱼。鱼头我吃，鱼尾我吃，中间没刺的那一段，谁也不许动。"),
     TEXT("回来的时候只剩鱼冻了。他把碗舔得干干净净。"),
     TEXT("今天又炖了一条。我知道不能总等着。明天赶早市，再去问问下游来的船。")},
    {TEXT("老船夫的孙女"),
     TEXT("阿公，去年你拿我掉的牙垫了船板。这回我又掉了一颗。船要是漏了，就快回来。"),
     TEXT("阿公说那颗牙顶了大用。我摸了摸他藏钱的小袋子，两颗都在。"),nullptr}
};
static_assert(UE_ARRAY_COUNT(Places)==UE_ARRAY_COUNT(Letters));
}

int32 FRiverVigil::Count(const ARiverEaves& H)
{
    static const FString Crowd=TEXT("AshCrowd"),Flood=TEXT("AshFlood");
    return H.Journal.Satchel.Contains(Crowd)?7:H.Journal.Satchel.Contains(Flood)?4:0;
}

void FRiverVigil::Read(ARiverEaves& H)
{
    H.Choices.Reset();
    H.Highlight=0;
    auto Offer=[&](int32 Index,const TCHAR* Text)
    {
        Keys[H.Choices.Num()]=Index;
        H.Choices.Add(Text);
    };
    const int32 Returned=Count(H);
    if(Sheet==INDEX_NONE)
    {
        bOpen=false;
        Next={{-22171.,12334.,-2115.},{-22833.,12334.,-2481.},117.f};
        H.Headline=TEXT("后池　·　七盏纸莲");
        H.Speech=TEXT("池边压着七封信。旁边刻着一行小字。\n「谁家的船夫回来，就去归舟窗领走他的泥像。替他在池里点一盏灯。」");
        H.Aside=Returned==7?TEXT("七朵莲花都开了。"):Returned==4?TEXT("四盏亮了。还有三家在等。"):TEXT("七盏灯都还没人点。");
        Offer(0,TEXT("读左边第一封"));
        Offer(3,TEXT("读正中那一封"));
        Offer(6,TEXT("读右边第一封"));
        return;
    }
    const auto& Flower=Places[Sheet];
    const auto& Letter=Letters[Sheet];
    check(Flower.bMissing==(Letter.Still!=nullptr));
    bOpen=Returned==7 || (Returned==4 && !Flower.bMissing);
    const FVector Goal=Flower.Base+FVector(0.,-46.,33.*Flower.Size);
    Next={Goal+FVector(217.,0.,67.),Goal,55.f};
    H.Headline=Sheet==3 && Returned?TEXT("沈七的妻子"):Letter.Hand;
    H.Speech=Returned?(bOpen?Letter.After:Letter.Still):Letter.Before;
    H.Aside=FString::Printf(TEXT("池边家书　%d / 7　·　%s"),Sheet+1,bOpen?TEXT("灯已点亮"):TEXT("还在等"));
    if(Sheet<6)Offer(Sheet+1,TEXT("往右读一封"));
    if(Sheet>0)Offer(Sheet-1,TEXT("往左读一封"));
    Offer(INDEX_NONE,TEXT("退后看看七盏灯"));
}

void FRiverVigil::Begin(ARiverEaves& H)
{
    Sheet=INDEX_NONE;
    Read(H);
    // Enter above the rail and follow the line of seven envelopes out
    // across the water. A reader can skip the move with any first choice.
    Last={{-22118.,12672.,-2234.},{-22156.,12672.,-2391.},102.f};
    Start=-1.;
    Duration=1.87;
}

bool FRiverVigil::Choose(ARiverEaves& H,int32 Key)
{
    if(!H.Choices.IsValidIndex(Key) || (Start>=0. && H.Act-Start<.31))return false;
    // A quick second key continues from this frame, including a reversed
    // turn. Never jump to the prior destination to start the next move.
    FView At;
    Camera(H.Act,At.Eye,At.Focus,At.Lens);
    Last=At;
    Sheet=Keys[Key];
    Read(H);
    Start=H.Act;
    Duration=FMath::Clamp(.654+FVector::Dist(Last.Eye,Next.Eye)*.00155,.88,2.42);
    return true;
}

void FRiverVigil::Camera(double Now,FVector& From,FVector& To,float& Fov) const
{
    const double S=FMath::SmoothStep(0.,Duration,Now-(Start<0.?1.634:Start));
    From=FMath::Lerp(Last.Eye,Next.Eye,S);
    To=FMath::Lerp(Last.Focus,Next.Focus,S);
    Fov=FMath::Lerp(Last.Lens,Next.Lens,float(S));
}
