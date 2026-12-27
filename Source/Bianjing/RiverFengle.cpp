#include "RiverFengle.h"
#include "RiverDoorway.h"
#include "Components/CapsuleComponent.h"
#include "RiverBanquet.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSeason.h"
#include "RiverSound.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

bool FRiverFengle::Talk(ARiverEaves& H,int32 Which)
{
    if(!H.People.IsValidIndex(H.Focal) || !H.People[H.Focal].UpperFloor)return false;
    const auto& Speaker=H.People[H.Focal];
    const auto Role=Speaker.Service;
    const bool Enter=Which==INDEX_NONE;
    auto& J=H.Journal;
    H.Choices.Reset();H.Aside.Reset();H.Highlight=0;
    auto Speak=[&](int32 N)
    {
        Line=N;
        H.Speech=River::Banquet::Reading(H,N);
    };
    auto Ask=[&](const TCHAR* Q){H.Choices.Emplace(Q);};
    auto Stamp=[&](int32 Flags)
    {
        if((J.Fengle&Flags)==Flags)return;
        J.Fengle|=Flags;
        J.Persist();
    };
    auto Pay=[&](int32 Cash,int32 Record)
    {
        if(J.Change<Cash)return false;
        J.Change-=Cash;
        J.Fengle|=Record;
        ++Bills;
        J.Persist();
        if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        return true;
    };
    auto Movie=[&](int32 N,EScene Shot){Speak(N);Cue(H,Shot,N);};
    if(Enter)
    {
        const FString Key=H.Recital.Lines.FindRef(H.Speech);
        Line=FCString::Atoi(*Key.Mid(1));
    }
    if(Enter && (Role=="RougeHost" || Role=="RougePear" || Role=="RougePeony"))PrepareBed(H);
    if(Role=="SpringBird")
    {
        if(Enter)
        {
            Ask(TEXT("请你们合演《百鸟朝春》"));
            Ask(TEXT("你和鼓师怎么传话？"));
            H.Aside=TEXT("正台　·　青鸾领舞　流莺执扇　陶青击鼓");
        }
        else if(Which==0)Movie(227,EScene::Dance);
        else {Speak(228);Ask(TEXT("让我看一场合舞。"));}
    }
    else if(Role=="SpringSong")
    {
        if(Enter)
        {
            if(J.Fengle&Paid)
            {
                Speak(268);
                Ask(TEXT("想听琥珀写的《水灯》。"));
                Ask(TEXT("想听《百鸟朝春》的开场。"));
            }
            else Ask(TEXT("想听，烦你起个头。"));
        }
        else Movie(((Line==268 && !Which) || Line==269)?269:229,EScene::Dance);
    }
    else if(Role=="SpringPulse")
    {
        if(Enter)Ask(TEXT("我也试试，教我听鼓。"));
        else Movie(230,EScene::Sticks);
    }
    else if(Role=="SpringSwift")
    {
        if(Enter)Ask(TEXT("你慢慢转，我看着。"));
        else Movie(231,EScene::Sleeve);
    }
    else if(Role=="RougeHost")
    {
        if(Enter)
        {
            Ask(TEXT("今晚哪位姑娘留客？"));
            Ask(TEXT("留宿要多少？"));
            Ask(TEXT("只想听曲，往哪边走？"));
        }
        else if(Line==215)
        {
            if(Which==2)Speak(258);
            else
            {
                Speak(Which?233:232);
                Ask(Which?TEXT("她们的屋子在哪儿？"):TEXT("留宿要多少？"));
            }
        }
        else Speak(Line==232?233:232);
        H.Aside=FString::Printf(TEXT("绛绡院　·　梨雪阁与绫香阁　　身上 %d 文"),J.Change);
    }
    else if(Role=="RougePear" || Role=="RougePeony")
    {
        const bool Pear=Role=="RougePear";
        const int32 Terms=Pear?234:238;
        const int32 Stay=Pear?StayedPear:StayedRose;
        if(Enter)
        {
            if(J.Fengle&Stay)Speak(Pear?237:241);
            Ask(Pear?TEXT("今晚能请你陪我吗？"):TEXT("想和你一起过夜。"));
            Ask(Pear?TEXT("只聊聊。你在攒钱做什么？"):TEXT("只坐坐。为什么天一亮就关门？"));
        }
        else if(Line==Terms)
        {
            if(Which || !Pay(2,Stay))
            {
                Speak(Pear?255:256);
                if(J.Change<2)H.Aside=TEXT("身上的钱不够。今晚不留宿。");
            }
            else Movie(Pear?235:239,Pear?EScene::Pear:EScene::Rose);
            return true;
        }
        else if(Which==1)
        {
            Speak(Pear?236:240);
            Ask(TEXT("我想留下，陪你到天亮。"));
        }
        else
        {
            Speak(Terms);
            if(J.Change>=2)
            {
                Ask(TEXT("交两文，放下床帐，留宿到天亮。"));
                Ask(TEXT("改日再来。"));
            }
            else
            {
                H.Aside=TEXT("留宿要两文。和琥珀谈谈她的词，或去街上赚些钱。");
                return true;
            }
        }
        H.Aside=FString::Printf(TEXT("绛绡院　·　%s　　身上 %d 文"),Pear?TEXT("梨雪阁"):TEXT("绫香阁"),J.Change);
    }
    else if(Role=="RougeLap")
    {
        if(Enter)Ask(TEXT("他为什么躲在这里？"));
        else {Speak(242);H.Aside=TEXT("换到榻的另一边，听许四郎自己说。");}
    }
    else if(Role=="RougeVisitor")
    {
        if(Enter)Ask(TEXT("出了什么事，连家都不敢回？"));
        else Speak(243);
    }
    else if(Role=="RougeReader")
    {
        if(Enter)
        {
            if(J.Fengle&Signed)Speak(260);
            else if(J.Fengle&HeardPoet)
            {
                Speak(244);
                if(J.Fengle&HeardAmber)Ask(TEXT("琥珀说，把名字还给她。"));
                else H.Aside=TEXT("听听桌子另一头的琥珀怎么说。");
            }
            else Ask(TEXT("那这是谁的词？"));
        }
        else if(Line==220)
        {
            Speak(244);Stamp(HeardPoet);
            if(J.Fengle&HeardAmber)Ask(TEXT("把名字改回来，我替你回话。"));
            else H.Aside=TEXT("三层　·　到桌子另一头问琥珀。");
        }
        else if(Line==244 && (J.Fengle&HeardAmber))
        {
            Speak(246);Stamp(Signed);
            H.Aside=TEXT("把温生的答复捎给琥珀。");
        }
    }
    else if(Role=="RougeWine")
    {
        if(Enter)
        {
            if(J.Fengle&Paid)Speak(259);
            else if(J.Fengle&Signed)Ask(TEXT("温生答应署你的名字了。"));
            else if(J.Fengle&HeardAmber)
            {
                Speak(245);
                H.Aside=TEXT("到桌子另一头，找温生说理。");
            }
            else Ask(TEXT("那张纸怎么得罪了你？"));
        }
        else if((J.Fengle&Signed) && !(J.Fengle&Paid))
        {
            Speak(247);
            J.Change=FMath::Min(3000,J.Change+2);
            Stamp(Paid);
            H.Aside=TEXT("词有其主　·　琥珀的谢礼　两文");
        }
        else
        {
            Speak(245);Stamp(HeardAmber);
            H.Aside=TEXT("到桌子另一头，找温生说理。");
        }
    }
    else if(Role=="MistKeeper")
    {
        if(Enter)
        {
            Ask(TEXT("我想泡个澡。"));Ask(TEXT("能不能先试试水温？"));
            Ask(bTowel?TEXT("还衣牌，取回衣裳和刀剑。"):TEXT("先寄放刀剑，借身浴衣。"));
        }
        else if(Line==222 && Which==2)
        {
            bTowel=!bTowel;
            Speak(bTowel?266:267);
            H.Aside=bTowel?TEXT("寄衣　·　离开汤院会自动取回衣物。"):TEXT("衣物已经取回。");
            return true;
        }
        else if(Line==248)
        {
            if(Which==2 || !Pay(1,0))Speak(257);
            else
            {
                bTowel=true;
                Movie(Which?250:249,Which?EScene::Flower:EScene::Herb);
            }
            return true;
        }
        else if(Which || J.Change<1)
        {
            Speak(257);
            H.Aside=TEXT("往里过了煮水间，在热池旁找小泉。");
            return true;
        }
        else
        {
            Speak(248);Ask(TEXT("取菖蒲，泡草药汤　·　一文"));
            Ask(TEXT("撒桃花，泡花汤　·　一文"));Ask(TEXT("先去热池边试试。"));
        }
        H.Aside=FString::Printf(TEXT("云津汤院　·　含净巾、木屐　　身上 %d 文"),J.Change);
    }
    else if(Role=="MistPour")
    {
        if(Enter)Ask(TEXT("劳驾，再添些热水。"));
        else Movie(251,EScene::Flume);
    }
    else if(Role=="MistFlower")
    {
        if(Enter)Ask(TEXT("怎么才能把香气带走？"));
        else Speak(254);
    }
    else if(Role=="MistBask")
    {
        if(Enter)Ask(TEXT("常来这里泡汤？"));
        else Speak(252);
    }
    else if(Role=="MistCloth")
    {
        if(Enter)Ask(TEXT("怎么知道穿错了？"));
        else Speak(253);
    }
    return true;
}


void FRiverFengle::Evening(ARiverEaves& H,bool Dusk)
{
    auto* Weather=H.Player->Weather.Get();
    if(Weather && Weather->bEvening!=Dusk)Weather->ChangeHour();
}

void FRiverFengle::Cue(ARiverEaves& H,EScene Show,int32 Spoken)
{
    Scene=Show;
    Last=Spoken;
    bDawn=false;
    const FString Name=FString::Printf(TEXT("D%03d"),Spoken);
    // The fan prologue is the performance. Begin the shot on its first breath.
    Elapsed=Verse()?0.f:-FMath::Max(.67f,H.Recital.Length(Name)+.21f);
    switch(Show)
    {
        case EScene::Dance:case EScene::Sleeve:Length=17.82f;break;
        case EScene::Sticks:Length=9.92f;break;
        case EScene::Pear:case EScene::Rose:Length=13.7f;break;
        case EScene::Herb:case EScene::Flower:Length=14.3f;break;
        case EScene::Flume:Length=8.8f;break;
        default:Length=0.f;break;
    }
    if(Night())
    {
        H.Aside=TEXT("付了两文　·　今夜留宿，天明离阁");
    }
    if(Bath())H.Aside=TEXT("付了一文　·　请收好衣物与木屐");
}

// Five accented contacts on the drummer's own clock. One attempt per
// accent and a quiet zone between beats, even on repeated mouse clicks.
void FRiverFengle::Lesson(double Age)
{
    First=Elapsed+float(FMath::CeilToDouble(Age+2.16)-Age);
    Played=Perfect=Struck=0;
    Marked=-3.f;
    Offset=0.f;
}
bool FRiverFengle::AnswerDrum(ARiverEaves& H)
{
    if(Scene!=EScene::Sticks || !Curtain())return false;
    const float T=Elapsed-First;
    if(T<-.46f || T>=4.46f)return true;
    const int32 Index=FMath::Clamp(FMath::RoundToInt(T),0,4);
    const int32 Bit=1<<Index;
    if(Played&Bit)return true;
    Played|=Bit;
    Offset=T-Index;
    Marked=Elapsed;
    if(FMath::Abs(Offset)<.179f)
    {
        Struck|=Bit;
        if(FMath::Abs(Offset)<.093f)Perfect|=Bit;
    }
    if(H.Player && H.Player->Sound)
        H.Player->Sound->Theatre("PlayDrum",H.Player->GetActorLocation(),(Struck&Bit)?.302f:.146f);
    return true;
}

int32 FRiverFengle::Matches() const
{
    return int32(FPlatformMath::CountBits64(uint64(Struck)));
}

FString FRiverFengle::Verdict() const
{
    if(!Played)return TEXT("听清重音了么？下回试着跟我打五下。");
    if(Struck==31)return Perfect==31?TEXT("五下全中，一丝也不差！"):TEXT("五下全合上了！");
    if(!Struck)return TEXT("两声挨着的轻鼓，让它过去，等重的。");
    return FString::Printf(TEXT("合上 %d 声，再听听重鼓。"),Matches());
}

void FRiverFengle::Close()
{
    HideBed();
    Scene=EScene::Idle;
    Elapsed=-1.f;
    Length=0.f;
    Line=0;
    bDawn=false;
}

void FRiverFengle::End(ARiverEaves& H,bool Skip)
{
    if(Scene==EScene::Idle)return;
    HideBed();
    ++Shows;
    H.Aside.Reset();
    H.Highlight=0;
    H.Choices.Reset();
    if(Night())
    {
        Evening(H,false);
        Line=Scene==EScene::Pear?237:241;
        H.Speech=River::Banquet::Reading(H,Line);
        H.Aside=TEXT("破晓　·　厢房外已经有人开始洒扫。");
    }
    else if(Bath())
    {
        Fountain=FMath::Max(17.f,Fountain);
        Dye=Scene==EScene::Flower?53.f:0.f;
        H.Aside=Scene==EScene::Flower?TEXT("出浴　·　发上还带着桃花香。"):TEXT("出浴　·　身上的疲乏散了。");
    }
    else if(Scene==EScene::Flume)
    {
        Fountain=FMath::Max(24.f,Fountain);
        H.Aside=TEXT("热池添水　·　走木阶下池，沿原路出浴");
    }
    else
    {
        if(Scene==EScene::Dance)
            H.Aside=Last==269?TEXT("水灯　·　琥珀作词，流莺吟诵"):TEXT("百鸟朝春　·　一曲终了");
        if(Scene==EScene::Sticks)
        {
            H.Aside=FString::Printf(TEXT("陶青落槌　·　合拍 %d / 5"),Matches());
            Line=!Played?261:Perfect==31?262:Struck==31?263:!Struck?264:265;
            H.Speech=River::Banquet::Reading(H,Line);
            if(!Skip && Struck==31 && H.Player->Sound)
                H.Player->Sound->Theatre("Applause",{9761.,-13898.,1290.},.285f);
        }
        if(Scene==EScene::Sleeve)H.Aside=TEXT("排场房　·　燕双的双袖掠过了鞋尖。");
        H.Choices.Add(TEXT("再看一遍。"));
    }
    if(!Skip && H.Player->Sound)H.Player->Sound->Cue("Rustle");
    Scene=EScene::Idle;
    Elapsed=-1.f;
    Length=0.f;
}

void FRiverFengle::Stop(ARiverEaves& H)
{
    End(H,true);
}

void FRiverFengle::Step(ARiverEaves& H,float Dt)
{
    if(!H.Player)return;
    // Record the visible stick contacts on the same eight second score
    // as upper_score.py. Avoid burst replay following a slow frame or a cut.
    const FVector Drum(9484.,-14389.,1290.);
    const FVector Pos=H.Player->GetActorLocation();
    if(Guide)
    {
        const FVector Feet=(Pos-FVector(0.,0.,H.Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()))*.01;
        if(H.Player->bMap || Feet.X<57. || Feet.X>124. || FMath::Abs(Feet.Y+134.6)>30. || Feet.Z<4. ||
           FVector::DistSquared(Feet,River::Doorway::Target(Guide))<2.2*2.2)
            Guide=0;
    }
    if(Linen || bTowel || (Pos.X>6400. && Pos.X<11900. && FMath::Abs(Pos.Y+13460.)<2430. && Pos.Z>1512.))
        TryLinen(H,Dt);
    if(H.Player->Sound && FVector::DistSquared(Pos,Drum)<FMath::Square(1591.) && FMath::Abs(Pos.Z-Drum.Z)<725.)
    {
        constexpr int32 Ticks[]={0,2,4,5,6,7,8,10,12,13,14,15,16,18,20,21,22,23,24,26,27,28,29,30};
        const int32 Mark=FMath::FloorToInt(H.Age*4.f);
        if(Mark!=Beat)
        {
            const int32 Cell=Mark%32;
            bool Strike=false;
            for(int32 Hit:Ticks)Strike|=Hit==Cell;
            if(Strike && Beat>=0)
            {
                const float Gain=Cell%4==0?.274f:Cell%2==0?.211f:.158f;
                const float Duck=H.Recital.Active()?.39f:Curtain() && (Scene==EScene::Sticks || Scene==EScene::Dance)?1.27f:.872f;
                H.Player->Sound->Theatre("PlayDrum",Drum,Gain*Duck);
                ++Strokes;
            }
            if(Mark%64==61 && Beat>=0)
                H.Player->Sound->Theatre("Applause",{9761.,-13898.,1290.},H.Recital.Active()?.087f:.228f);
            Beat=Mark;
        }
    }
    else Beat=INDEX_NONE;
    if(Scene!=EScene::Idle)
    {
        const float Before=Elapsed;
        Elapsed+=Dt;
        if(Before<0.f && Elapsed>=0.f)
        {
            if(Scene==EScene::Sticks)Lesson(H.Age);
            if(Scene==EScene::Flume || Bath())
            {
                Fountain=45.f;
                if(Bath())Dye=Scene==EScene::Flower?69.f:0.f;
                if(H.Player->Sound)H.Player->Sound->Cue("Pour");
            }
            if(Night() && H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        if(Night() && Elapsed>=0.f)
        {
            if(Before<.42f && Elapsed>=.42f)Evening(H,true);
            if(Before<1.057f && Elapsed>=1.057f && H.Player->Sound)H.Player->Sound->Cue("Rustle");
            Bed(H);
        }
        if(Before<4.86f && Elapsed>=4.86f && Night())
        {
            Evening(H,false);
            bDawn=true;
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        if(Bath() && H.Player->Sound)
        {
            const FVector Here=Scene==EScene::Flower?FVector(9942.,-12464.,2140.):FVector(10497.,-13491.,2140.);
            if(Before<5.81f && Elapsed>=5.81f)H.Player->Sound->Theatre("Droplet",Here,.49f);
            if(Before<8.794f && Elapsed>=8.794f)H.Player->Sound->Theatre("Droplet",Here,.284f);
        }
        if(Before<10.022f && Elapsed>=10.022f && Night() && H.Player->Sound)
            H.Player->Sound->Theatre("Gong",{10230.,-11696.,1788.},.227f);
        if(Elapsed>=Length)End(H,false);
    }
    if(Fountain>0.f || Dye>0.f || Steam>0.f || Scent>0.f)
    {
        Fountain=FMath::Max(0.f,Fountain-Dt);
        Dye=FMath::Max(0.f,Dye-Dt);
        const float A=FMath::FInterpConstantTo(Steam,Fountain>0.f?1.f:0.f,Dt,.516f);
        const float B=FMath::FInterpConstantTo(Scent,Dye>0.f?1.f:0.f,Dt,.264f);
        if((A!=Steam || B!=Scent) && H.Showers)
            if(auto* Surface=H.GetWorld()->GetParameterCollectionInstance(H.Showers))
            {
                Surface->SetScalarParameterValue("Steam",A);
                Surface->SetScalarParameterValue("Scent",B);
            }
        Steam=A;Scent=B;
    }
}

float FRiverFengle::Weight() const
{
    if(!Curtain())return 0.f;
    return FMath::SmoothStep(.0f,.79f,FMath::Min(Elapsed,Length-Elapsed));
}

float FRiverFengle::Shade() const
{
    if(!Curtain())return 0.f;
    const float Edge=FMath::Min(Elapsed,Length-Elapsed);
    const float Border=FMath::SmoothStep(0.f,.42f,Edge)*(1.f-FMath::SmoothStep(.46f,1.192f,Edge));
    if(Night())return FMath::Max(Border,FMath::SmoothStep(3.28f,4.758f,Elapsed)*(1.f-FMath::SmoothStep(6.953f,9.492f,Elapsed)));
    if(Bath())return FMath::Max(Border,FMath::SmoothStep(2.444f,3.867f,Elapsed)*(1.f-FMath::SmoothStep(4.044f,5.517f,Elapsed)));
    return 0.f;
}

FString FRiverFengle::Caption() const
{
    if(Night() && bDawn && Elapsed<8.114f)return TEXT("一夜过去　·　窗外渐明");
    switch(Scene)
    {
        case EScene::Pear:return TEXT("绛绡院　·　梨雪阁");
        case EScene::Rose:return TEXT("绛绡院　·　绫香阁");
        case EScene::Dance:return Last==269?TEXT("琥珀词　·　水灯"):TEXT("丰乐楼　·　百鸟朝春");
        case EScene::Sticks:return TEXT("陶青　·　双槌催花");
        case EScene::Sleeve:return TEXT("排场房　·　燕双试袖");
        case EScene::Herb:return TEXT("云津汤院　·　菖蒲汤");
        case EScene::Flower:return TEXT("云津汤院　·　桃花浴");
        case EScene::Flume:return TEXT("云津汤院　·　添汤");
        default:return FString();
    }
}

void FRiverFengle::Camera(FVector& Eye,FVector& Target,float& Angle) const
{
    if(!Curtain())return;
    // The two residential scenes cut only behind an opaque curtain. Dance
    // follows one continuous path on the inside edge of the listening deck.
    const bool Cut=Night() || Bath();
    const float W=Cut?(FMath::Min(Elapsed,Length-Elapsed)<.441f?0.f:1.f):Weight();
    if(W==0.f)return;
    FVector From,Look;
    float Fov=66.f;
    auto Lens=[&](FVector A,FVector B,double Height,float Width)
    {
        const FVector Datum(.0,-134.60,Height);
        From=(Datum+A)*100.;
        Look=(Datum+B)*100.;
        Fov=Width;
    };
    const double T=FMath::SmoothStep(0.,1.,double(Elapsed/Length));
    const double R=FMath::Sin(T*UE_DOUBLE_PI);
    const double Greet=FMath::SmoothStep(.1,4.61,double(Elapsed));
    const double Wake=FMath::SmoothStep(8.29,12.64,double(Elapsed));
    switch(Scene)
    {
        case EScene::Dance:
        {
            if(Verse())
            {
                const double O=FMath::SmoothStep(.17,7.91,double(Elapsed));
                const double Turn=FMath::SmoothStep(4.977,14.914,double(Elapsed));
                // Reserve the rightmost quarter for the live verse. Lead both
                // faces until the wider view can contain the whole troupe.
                const double Frame=98.476+(Last==269?.155:.0);
                const double Duet=FMath::SmoothStep(5.81,9.31,double(Elapsed))
                                 *(1.-FMath::SmoothStep(9.517,13.72,double(Elapsed)));
                Lens({99.018+.909*O-.717*Turn,-7.411+.189*O+1.768*Turn,1.547+.169*O+.318*Turn},
                     {100.113-.137*O+(Frame-99.976)*Turn+.069*Duet,-9.457,1.552-.163*O-.146*Turn},
                     11.88,56.f+float(O)*4.f+float(Turn)*26.f+float(Duet)*7.f);
                break;
            }
            const double Sweep=FMath::Cos(UE_DOUBLE_PI*T);
            Lens({97.68+1.31*Sweep,-6.683+.279*R,1.47+.76*R},
                 {97.649-.543*Sweep,-9.469,1.158},11.88,64.f+float(R)*36.f);
            break;
        }
        case EScene::Sticks:
            Lens({95.825-1.802*T,-8.126+.17*R,1.556+.318*R},
                 {94.807,-9.585,1.249},11.88,63.f);
            break;
        case EScene::Sleeve:
            Lens({66.84+.271*R,-18.641-3.12*T,1.532-.334*R},
                 {64.223,-20.211,1.034},11.88,79.f);
            break;
        case EScene::Rose:
            if(!bDawn)
                Lens({108.377+.328*Greet,20.799+.072*Greet,1.533-.032*Greet},
                     {111.464+.655*Greet,22.293+.712*Greet,1.422-.086*Greet},16.20,65.f);
            else
                Lens({108.408+.371*Wake,21.779-.46*Wake,1.64-.185*Wake},
                     {111.764-1.329*Wake,22.015-.872*Wake,1.384-.089*Wake},16.20,62.f);
            break;
        case EScene::Pear:
            if(!bDawn)
                Lens({102.974-.197*Greet,21.065+.136*Greet,1.414-.086*Greet},
                     {101.178-.072*Greet,22.887+.271*Greet,1.126+.065*Greet},16.20,66.f);
            else
                Lens({102.816-.209*Wake,21.64-.484*Wake,1.233+.135*Wake},
                     {101.256,22.923-1.122*Wake,1.258-.17*Wake},16.20,65.f);
            break;
        case EScene::Herb:
        case EScene::Flower:
            if(Elapsed<3.962f && Scene==EScene::Flower)
                Lens({100.451-.531*T,7.498+1.98*T,1.607+.381*T},
                     {98.496,9.784,1.306},20.52,74.f);
            else if(Elapsed<3.962f)
                Lens({103.995,6.235-5.464*T,1.712+1.466*T},
                     {104.235,1.164,.914},20.52,76.f);
            else if(Scene==EScene::Herb)
                Lens({103.021+.422*T,.954-1.431*T,1.725-.357*T},
                     {104.583,-.934+.227*T,1.211+.041*R},20.52,63.f);
            else
                Lens({98.283+1.013*T,8.147+.401*T,1.704-.285*T+.012*FMath::Sin(double(Elapsed)*2.14)},
                     {99.411+.299*T,10.052,1.219},20.52,67.f);
            break;
        case EScene::Flume:
            Lens({102.178+.619*T,-3.118+1.816*T,1.706-.374*T},
                 {104.999,-1.626,1.332},20.52,57.f);
            break;
        default:return;
    }
    Eye=FMath::Lerp(Eye,From,double(W));
    Target=FMath::Lerp(Target,Look,double(W));
    Angle=FMath::Lerp(Angle,Fov,W);
}
