#include "RiverEaves.h"
#include "RiverNight.h"
#include "RiverBanquet.h"
#include "RiverChamber.h"
#include "Components/PointLightComponent.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverMotion.h"
#include "RiverGaits.h"
#include "RiverJoinery.h"
#include "RiverLeaves.h"
#include "RiverSound.h"
#include "RiverTestimony.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"

int32 ARiverEaves::Guest(const FString& Type,const FString& Job,double X,double Y,double Z,double Face,
    double Scale,FVector Path)
{
    auto& P=People.AddDefaulted_GetRef();
    P.At=FVector(X,Y,Z)*100.;P.Angle=Face;P.Type=Type;P.Job=Job;P.Size=Scale;
    P.Phase=Chance.FRandRange(0.f,18.f);
    P.Path=Path*100.;
    return People.Num()-1;
}

void ARiverEaves::Populate()
{
    using V=ERiverVisit;
    // Old kilns behind Oil Street. The three stops can be visited in
    // any order. Leave the middle of the narrow lane open for porters.
    const int32 Potter=Guest(TEXT("Potter"),TEXT("Listen"),108.41,-63.28,0.,-82.,.973);
    Site(V::Kiln,TEXT("Glaze"),TEXT("杨窑师"),TEXT("看窑师的青釉小马"),108.55,-64.44,0.,90.,
        TEXT("碗里装水，竹箸一敲，也是好曲子。我的《归马》只有四声。"),Potter);
    Site(V::Music,TEXT("Cups"),TEXT("三瓯　·　归马"),TEXT("借竹箸敲瓯"),91.54,-68.53,0.,-90.);
    Site(V::Lantern,TEXT("Carousel"),TEXT("走马灯"),TEXT("拨动走马灯"),127.53,-68.08,0.,0.,
        TEXT("灯纸后有六匹小马。灯座上还空着一处，像是缺了什么。"));
    Guest(TEXT("Woodworker"),TEXT("Relay"),86.3,-65.97,0.,.0,1.,{12.63,0.,0.});
    Guest(TEXT("Matron"),TEXT("Listen"),126.48,-66.68,0.,-42.,.979);
    Guest(TEXT("ReedGirl"),TEXT("Listen"),127.48,-66.71,0.,-55.,.809);
    Guest(TEXT("SilkDyer"),TEXT("Listen"),89.76,-68.26,0.,-31.,.936);
    Guest(TEXT("Hauler"),TEXT("Sweep"),115.8,-69.4,0.,70.,.966);
    Guest(TEXT("Merchant"),TEXT("Listen"),106.72,-64.18,0.,24.,1.01);
    const int32 Master=Guest(TEXT("Lecturer"),TEXT("Tutor"),-72.,-131.37,1.25,90);
    Site(V::Tutor,TEXT("Lecturer"),TEXT("夫子"),TEXT("与夫子论辩"),-72.,-128.46,1.25,-90,TEXT(""),Master,182.);
    Site(V::Overlook,TEXT("Willow"),TEXT("听风脊"),TEXT("登高望西市"),-27.52,21.30,8.918,-36.,
        TEXT("柳荫藏着茶院，往北便是纸马街。"),INDEX_NONE,239.);
    Site(V::Overlook,TEXT("Reading"),TEXT("观澜阁"),TEXT("凭栏望汴京"),-90.75,-111.78,7.93,43.,
        TEXT("近处是读书声，远处是橹声。"),INDEX_NONE,328.);
    int J=0;
    for(double Y:{-125.62,-128.04})for(double X:{-78.1,-75.21,-68.79,-65.9})
    {
        const TCHAR* K[]={TEXT("Runner"),TEXT("Traveller"),TEXT("GateClerk"),TEXT("InkMaster"),
           TEXT("Herbalist"),TEXT("InkMaster"),TEXT("Musician"),TEXT("Runner")};
        const double H[]={.941,.96,.97,.94,.97,.96,1.014,.882};
        const bool Sat=J!=0 && J!=3 && J!=7;
        const auto Id=Guest(K[J],J==2 || J==7?TEXT("Listen"):TEXT("Study"),X,Y+(Sat?.905:.804),
            1.25,Sat?-90.:-90.+(-72.-X)*1.7,H[J]);
        People[Id].Seated=Sat;
        if(J==0)Site(V::Scribe,TEXT("Poem"),TEXT("陆简"),TEXT("借阅诗笺"),X,Y+2.14,1.25,-90.,
            TEXT("糟了！先生让我们抄一联诗。我才抄完上联，墨便洒了。"),Id,129.);
        if(J==3)Site(V::Talk,TEXT("Page"),TEXT("季真"),TEXT("问学子在读什么"),X,Y+2.14,1.25,-90.,
            TEXT("先生问，舟行时岸上的树往哪边走？我拿笔在盘里划了半日。"),Id,127.);
        ++J;
    }
    Guest(TEXT("Embroiderer"),TEXT("Study"),-58.91,-133.94,.015,90.,.969);
    Guest(TEXT("Merchant"),TEXT("Study"),-53.84,-125.27,.015,0.,.926);
    Guest(TEXT("InkMaster"),TEXT("Teacher"),-56.22,-121.87,.015,-90.,.973);
    Site(V::Ink,TEXT("Copy"),TEXT("芸窗"),TEXT("研墨翻笺"),-57.82,-131.79,.015,-90.,
        TEXT("几页散纸压在端砚底下，窗外一阵风，把纸边吹了起来。"));
    Site(V::Imprint,TEXT("CutProof"),TEXT("校样架"),TEXT("校印初字帖"),-58.539,-122.624,.015,90.,TEXT(""),INDEX_NONE,132.);
    const auto Don=Guest(TEXT("InkMaster"),TEXT("Teacher"),-89.45,-132.13,1.25,59.,1.022);
    Site(V::Talk,TEXT("Reader"),TEXT("程博士"),TEXT("请教程博士"),-88.63,-130.86,1.25,-122.,
        TEXT("记得住章句，未必解其意。明伦堂的夫子最爱听人当面驳他，去试试。"),Don);
    Guest(TEXT("Herbalist"),TEXT("Study"),-86.73,-133.59,1.25,-19.,.94);
    Guest(TEXT("GateClerk"),TEXT("Relay"),-83.93,-117.16,.015,0.,.96,{5.7,0.,0.});
    Guest(TEXT("Woodworker"),TEXT("Sweep"),-76.67,-111.05,.015,127.,.971);
    Guest(TEXT("Traveller"),TEXT("Study"),-62.596,-112.971,.015,118.,.941);
    Guest(TEXT("SilkDyer"),TEXT("Listen"),-66.752,-113.206,.015,55.,1.);
    Guest(TEXT("Runner"),TEXT("Relay"),-57.93,-112.39,.015,90.,.941,{-1.,8.,0.});
    Guest(TEXT("Matron"),TEXT("Sweep"),-88.57,-110.32,2.45,133.);
    auto Id=Guest(TEXT("Hostess"),TEXT("Host"),-67.14,-98.31,.015,90.,.99);
    Site(V::Bowl,TEXT("Tea"),TEXT("试泉亭"),TEXT("试一盏新茶"),-67.,-95.72,.015,-90.,
        TEXT("这泉是从山上挑下来的。喝完再进学堂，莫让茶凉在壶里。"),Id);
    Guest(TEXT("Baker"),TEXT("Study"),-71.71,-96.52,.015,-8.,.992);

    // Four guardians, the bell, the Buddhist library, and pilgrims who can
    // be met independently of the order in which terraces are discovered.
    Id=Guest(TEXT("Cantor"),TEXT("Beads"),-121.31,-45.17,3.,18.,1.);
    Site(V::Lot,TEXT("Oracle"),TEXT("知客僧"),TEXT("摇签问事"),-119.74,-44.85,3.,-168.,
        TEXT("一支签只管一桩事。你是替自己来，还是替旁人？"),Id);
    Site(V::Harp,TEXT("Lute"),TEXT("持国天王"),TEXT("细看天王的琵琶"),-123.13,-47.41,3.,162.,
        TEXT("琵琶上，最细的弦断在了半腰。"),INDEX_NONE,169.);
    Guest(TEXT("Hauler"),TEXT("Sweep"),-113.51,-44.96,3.,-140.,.957);
    Id=Guest(TEXT("Fisher"),TEXT("Prayer"),-109.63,-52.49,3.,-6.,1.012);
    Site(V::Talk,TEXT("Fisherman"),TEXT("渔户"),TEXT("听渔户许愿"),-109.78,-50.85,3.,-80.,
        TEXT("不求网网都满，只求起雾的时候，岸上有人敲那口钟。"),Id);
    Guest(TEXT("ReedGirl"),TEXT("Prayer"),-110.49,-52.72,3.,-28.,.973);
    Guest(TEXT("Merchant"),TEXT("Relay"),-131.,-52.64,3.,90.,.969,{0,7.,0.});
    Id=Guest(TEXT("Matron"),TEXT("Pilgrim"),-112.87,-42.71,3.,55.,.964);
    Site(V::Prodigal,TEXT("Mother"),TEXT("渡口阿婆"),TEXT("搀住阿婆"),-111.97,-41.46,3.,-125.,
        TEXT("小郎君，我的腿上不去大殿了。可否替我把这根红绡系到上头那棵老树上？"),Id);
    Id=Guest(TEXT("RiverElder"),TEXT("Prayer"),-124.17,-61.62,3.,170.);
    Site(V::Talk,TEXT("Bride"),TEXT("送亲人"),TEXT("问老人所愿"),-123.01,-60.58,3.,-143.,
        TEXT("闺女明日出阁。求她在婆家敢开口，也敢回家来。"),Id);
    Site(V::Prayer,TEXT("Votive"),TEXT("结愿树"),TEXT("往枝头系红绡"),-100.49,-83.68,9.2,90.,
        TEXT("树上有深浅不同的红。最旧的几根，已经褪成了白色。"));
    Guest(TEXT("Embroiderer"),TEXT("Prayer"),-116.61,-89.29,9.2,-86.,1.);
    Id=Guest(TEXT("SilkDyer"),TEXT("Prayer"),-117.83,-89.45,9.2,-78.,1.04);
    Site(V::Wells,TEXT("Sightline"),TEXT("听风轮"),TEXT("仰看莲心"),-116.,-86.997,9.2,-90.,TEXT(""),INDEX_NONE,161.);
    Site(V::Talk,TEXT("Sister"),TEXT("绣娘"),TEXT("听绣娘祈愿"),-118.82,-88.42,9.2,-46.,
        TEXT("愿我妹妹今年看得清针眼。她说，等眼睛好了，也来绣这座莲台。"),Id);
    Guest(TEXT("Cantor"),TEXT("Sutra"),-123.9,-90.98,9.2,56.,1.046);
    Guest(TEXT("Cantor"),TEXT("Beads"),-109.88,-90.98,9.2,118.,.917);
    Guest(TEXT("Runner"),TEXT("Relay"),-106.78,-96.06,9.2,90.,.981,{0.,8.27,0.});
    Site(V::Secret,TEXT("Casket"),TEXT("莲座背面"),TEXT("查探莲座"),-116.,-99.17,9.2,90.,
        TEXT("满座莲纹之间，独有一瓣的铜色发亮。"));
    Guest(TEXT("Potter"),TEXT("Sweep"),-121.02,-97.94,9.2,39.,.988);
    Guest(TEXT("Baker"),TEXT("Relay"),-161.11,-52.64,6.8,90.,.972,{0.,5.65,0.});
    Id=Guest(TEXT("Cantor"),TEXT("Host"),-156.85,-55.36,6.8,90.,.948);
    Site(V::Spice,TEXT("Pilgrim"),TEXT("云水寮　·　典座"),TEXT("分辨香料"),-156.37,-52.95,6.8,-102.,
        TEXT("这炉香是远路来的施主合的，添了几味家乡的草木。"),Id);
    Guest(TEXT("Potter"),TEXT("Pilgrim"),-153.66,-53.06,6.8,-112.);
    Guest(TEXT("Cantor"),TEXT("Sutra"),-150.,-47.9,6.8,-158.,.938);
    Guest(TEXT("InkMaster"),TEXT("Study"),-150.13,-51.32,6.8,121.,.945);
    Site(V::Bell,TEXT("Bronze"),TEXT("闻钟阁"),TEXT("试叩山钟"),-163.14,-93.14,15.2,-90.,
        TEXT("蒲牢衔梁，撞木上还残着一层松脂。"),INDEX_NONE,168.);
    Guest(TEXT("Cantor"),TEXT("Sweep"),-158.28,-89.31,15.2,-115.,1.04);
    Guest(TEXT("Woodworker"),TEXT("Relay"),-171.7,-98.6,15.2,0.,.953,{8.,0.,0.});
    Site(V::Cabinet,TEXT("LeafDrum"),TEXT("八面轮藏"),TEXT("转动八面轮藏"),-120.109,-127.46,16.,180.,TEXT(""),INDEX_NONE,152.);
    Site(V::Scriptorium,TEXT("Register"),TEXT("藏经楼"),TEXT("翻看山寺旧录"),-118.,-136.33,16.,-90.,
        TEXT("廊下漏雨，最旧的一册功德簿上还有一圈水印。"));
    Guest(TEXT("Cantor"),TEXT("Sutra"),-123.,-135.76,16.,34.,1.063);
    Guest(TEXT("InkMaster"),TEXT("Study"),-121.12,-136.61,16.,-78.,.98);
    Guest(TEXT("Hostess"),TEXT("Relay"),-114.78,-132.2,16.,90.,.927,{4.,1.04,0.});
    Guest(TEXT("Matron"),TEXT("Prayer"),-127.27,-123.84,16.,-14.,.989);
    Site(V::Valley,TEXT("Pines"),TEXT("松间石径"),TEXT("听谷中回声"),-153.83,-124.23,22.1,-176.,
        TEXT("风过含章塔，一阵松涛往山下滚去。"));
    Guest(TEXT("Cantor"),TEXT("Beads"),-154.44,-127.23,22.1,36.,.976);
    Guest(TEXT("Herbalist"),TEXT("Pilgrim"),-154.74,-126.53,22.1,-41.,1.048);
    for(int32 I=0;I<Braziers.Num();++I)
    {
        const auto P=Braziers[I]*.01;
        Site(V::Incense,FString::Printf(TEXT("Ember%d"),I),TEXT("香炉"),TEXT("上香祈愿"),
             P.X,P.Y+(I==0 || I==3?-1.41:1.34),P.Z,I==0 || I==3?90.:-90.,TEXT("掌心合拢，迎着山风护住一点火星。"));
    }

    // Along the old approach roads, off the stair and the zip line.
    Id=Guest(TEXT("Herbalist"),TEXT("Host"),-94.,-12.92,0.,90.,.979);
    Site(V::Medic,TEXT("Herbs"),TEXT("晒药人"),TEXT("问路旁的药农"),-94.,-11.44,0.,-90.,
        TEXT("一早摊开的药叶，总算干透了。可惜约好的脚夫没来。"),Id);
    Id=Guest(TEXT("Hauler"),TEXT("Pilgrim"),-136.17,-12.61,0.,81.,1.04);
    Site(V::Wander,TEXT("Porter"),TEXT("西塔脚夫"),TEXT("与脚夫说话"),-135.92,-11.23,0.,-99.,
        TEXT("一早一晚挑两趟货，中间的工夫，正好在这儿歇脚。"),Id);
    Guest(TEXT("Herbalist"),TEXT("Sweep"),-123.68,-6.45,.0,-70.,.979);
    Guest(TEXT("ReedGirl"),TEXT("Listen"),-108.88,-11.41,0.,91.,.844);
    Site(V::Spinner,TEXT("Wheel"),TEXT("竹哨风轮"),TEXT("拨动风轮"),-109.81,-10.06,0.,-90.,
        TEXT("风轮上别着一枚短竹哨，竹节被小手磨得发亮。"));
    Id=Guest(TEXT("SilkDyer"),TEXT("Listen"),-35.41,-104.,0.,154.,.94);
    Site(V::Crane,TEXT("Glider"),TEXT("折纸姑娘"),TEXT("捎一只纸鹤"),-36.73,-103.49,0.,-21.,
        TEXT("昨夜算了又折，折到这一只，终于能在风里站住。"),Id);
    Guest(TEXT("Embroiderer"),TEXT("Study"),-40.01,-97.41,0.,30.,.947);
    Guest(TEXT("Woodworker"),TEXT("Sweep"),-33.19,-110.18,0.,137.,1.);
    Id=Guest(TEXT("GateClerk"),TEXT("Listen"),106.32,87.42,.0,151.,.957);
    Site(V::Seal,TEXT("Tablet"),TEXT("守塔人"),TEXT("拓印窑铭"),105.01,87.99,0.,-23.,
        TEXT("垒塔的人在砖侧留了手记。覆上薄纸，少蘸几滴墨。"),Id);
    Guest(TEXT("Matron"),TEXT("Prayer"),101.24,91.85,0.,44.,.94);
    Guest(TEXT("Fisher"),TEXT("Host"),107.77,93.01,0.,-156.,1.043);
    Guest(TEXT("Merchant"),TEXT("Relay"),109.18,85.86,0.,87.,1.,{0.,3.75,0.});

    Site(V::Overlook,TEXT("Windpost"),TEXT("望禾台"),TEXT("俯看北郭的麦畦"),-28.73,-180.5,7.44,33.,
        TEXT("风从田埂扫过，麦浪一层赶着一层。"),INDEX_NONE,263.);
    Site(V::Overlook,TEXT("Heronpost"),TEXT("候潮台"),TEXT("远眺芦湾的渔火"),28.73,180.5,7.44,-147.,
        TEXT("水边有人在等第一网鱼。"),INDEX_NONE,263.);

    Site(V::Overlook,TEXT("Gilded"),TEXT("绮霞台"),TEXT("回望万家灯火"),173.824,31.65,14.04,-176.,
        TEXT("太阳藏进了城墙，街上却升起了千百个小太阳。"),INDEX_NONE,251.);
    Site(V::Overlook,TEXT("LanternSea"),TEXT("丰乐楼"),TEXT("凭栏俯瞰河湾"),73.377,-134.6,20.52,180.,
        TEXT("满堂欢声里，竟能听见河口船工的一声长哨。"),INDEX_NONE,233.);

    Site(V::Glasslight,TEXT("Glazier"),TEXT("琉璃坊　·　水窗"),TEXT("倚窗等船灯"),6.903,-111.42,3.803,164.359,
        TEXT("窗台上有行小字。\n「你说要看满河的灯。别急，等到黄昏，连月亮也会乘船来。」"),INDEX_NONE,146.);

    // The dyke mouths are deliberately left clear for the spring carts.
    // Marks at the two windlasses sit on the measured 18 cm deck surface.
    Site(V::Irrigate,TEXT("Turnspit"),TEXT("北郭水车"),TEXT("引水入麦畦"),-15.5,-190.,.18,0.);
    Site(V::Fishery,TEXT("Castnet"),TEXT("芦湾渔罾"),TEXT("提罾看鱼"),15.5,190.,.18,180.);
    Id=Guest(TEXT("Matron"),TEXT("Listen"),14.33,188.21,.18,8.,.962);
    Site(V::Towpath,TEXT("Mender"),TEXT("补网婆婆"),TEXT("问婆婆在找什么"),15.57,188.23,.18,180.,
        TEXT("孙女儿弄丢了尾竹鱼。方才篙头一碰，好像落到罾里了。"),Id,126.);
    Id=Guest(TEXT("ReedGirl"),TEXT("Listen"),25.67,157.34,.137,180.,.809);
    Site(V::Towpath,TEXT("Minnow"),TEXT("阿沅"),TEXT("和晒网棚边的阿沅说话"),24.12,157.32,0.,0.,
        TEXT("没有竹哨，我怎么叫爷爷靠岸呢？婆婆说要去渔罾那儿看看。"),Id);
    Id=Guest(TEXT("Hauler"),TEXT("Listen"),-18.26,-181.62,0.,4.,1.02);
    Site(V::Towpath,TEXT("Reaper"),TEXT("种麦人"),TEXT("问问麦田的收成"),-16.92,-181.61,0.,180.,
        TEXT("这些天的雨，浸湿了泥皮，底下还是干的。"),Id);
    Guest(TEXT("Woodworker"),TEXT("Sweep"),-14.88,-192.11,.18,-134.,.963);
    Guest(TEXT("ReedGirl"),TEXT("Listen"),-21.46,-162.06,0.,8.,.901);
    Guest(TEXT("Fisher"),TEXT("Listen"),-12.4,-172.83,-.248,4.,1.02);
    Guest(TEXT("Hostess"),TEXT("Relay"),-15.68,-158.95,0.,101.,.957,{-6.66,35.1,0.});
    Guest(TEXT("Herbalist"),TEXT("Sweep"),-21.47,-109.41,0.,-2.,.98);
    Guest(TEXT("Merchant"),TEXT("Relay"),22.34,-95.81,0.,-90.,1.01,{.378,-38.48,0.});
    Guest(TEXT("GateClerk"),TEXT("Study"),24.24,-121.,.011,167.,.964);
    Guest(TEXT("Embroiderer"),TEXT("Listen"),25.52,-195.6,.137,-24.,.91);
    Guest(TEXT("Merchant"),TEXT("Relay"),16.93,-200.14,0.,-90.,1.,{.0,-36.,0.});
    Guest(TEXT("SilkDyer"),TEXT("Relay"),-16.11,-231.47,0.,91.,.951,{-.2,30.16,0.});
    Guest(TEXT("Fisher"),TEXT("Listen"),12.41,173.28,-.248,-149.,.96);
    Guest(TEXT("Woodworker"),TEXT("Sweep"),23.25,212.87,4.26,-38.,.99);
    Guest(TEXT("Hauler"),TEXT("Relay"),17.63,197.53,0.,89.,.965,{.27,36.42,0.});
    Guest(TEXT("Baker"),TEXT("Relay"),17.5,138.91,0.,-90.,.97,{.31,-27.27,0.});
    Guest(TEXT("Merchant"),TEXT("Listen"),23.99,113.95,.137,169.,1.);
    Guest(TEXT("Fisher"),TEXT("Listen"),-12.36,168.02,-.248,-10.,.964);
    Guest(TEXT("Runner"),TEXT("Relay"),-16.94,90.4,0.,88.,1.037,{-.21,54.26,0.});
    Guest(TEXT("Hostess"),TEXT("Relay"),-16.8,163.86,0.,86.,.98,{-.36,18.7,0.});
    Guest(TEXT("ReedGirl"),TEXT("Listen"),-22.21,195.87,.137,12.,.867);
    Guest(TEXT("Matron"),TEXT("Sweep"),-26.44,193.05,.137,18.,.928);
    Guest(TEXT("Woodworker"),TEXT("Relay"),-16.89,199.31,0.,90.,1.02,{.19,32.9,0.});
}

namespace
{
    using River::FHandwork;
    void PrayerLoop(FHandwork& H)
    {
        const River::FFinish Brass(0xba8746,.56f,.43f),Ink(0x463328);
        for(int32 J=0;J<36;++J)
        {
            const double A=J*2.*UE_DOUBLE_PI/36.;
            const FVector Knot(3.4*FMath::Sin(A),.77*FMath::Cos(A*3.),9.*(FMath::Cos(A)-1.));
            H.Oval(Knot,FVector(.712),J%9?Ink:Brass,7,5);
        }
        H.Rod({0.,0.,-18.},{0.,0.,-25.},.51,1.34,0x983c24);
    }
    UProceduralMeshComponent* HandTool(AActor* In,USkeletalMeshComponent* Body,const FString& Job)
    {
        FHandwork H;
        const River::FFinish Cedar(0x72402b),Fibre(0xd3b072),Paper(0xe9d6a0);
        if(Job==TEXT("Study") || Job==TEXT("Sutra"))
        {
            for(double D:{-1.,1.})
            {
                const FQuat Tilt(FVector::RightVector,-D*.12);
                const FVector Page(D*8.,0.,.95);
                H.Box(Page+FVector(0.,0.,-.88),{8.15,10.4,.13},Job==TEXT("Sutra")?0x913229:0x25475a,Tilt);
                H.Box(Page,{7.99,10.1,.79},Paper,Tilt);
            }
        }
        else if(Job==TEXT("Beads") || Job==TEXT("Prayer"))
        {
            PrayerLoop(H);
        }
        else if(Job==TEXT("Sweep"))
        {
            H.Rod({0,0,16},{0,0,136},1.54,1.24,0x86613a);
            for(int I=0;I<29;++I)
                H.Rod({(I-14)*.955,1.18*FMath::Sin(I+.23),0.},{(I-14)*.147,0.,35.},.593,.41,I%3?Fibre:Cedar,5);
            H.Box({0,0,23.},{5.1,1.56,1.11},0x643828);
            H.Box({0,0,27.},{3.87,1.42,1.11},0x643828);
        }
        else if(Job==TEXT("Relay"))
        {
            H.Turn({0,0,0},{{0,0,-14},{9,9,-14},{13,13,-2},{12,12,6},{6,6,11},{6,6,15},{0,0,15}},0x635041,20);
            H.Hoop({0.,0.,6.},11.86,.58,Fibre);
            H.Turn({0,0,0},{{8,8,12},{8,8,15},{2,2,17},{0,0,17}},0x923320);
        }
        else return nullptr;
        auto* Part=H.Make(In,Body);
        Part->SetLightingChannels(true,false,true);
        return Part;
    }
}

void ARiverEaves::Alarm()
{
    for(auto& N:People)
    {
        if(!N.Body || !N.Body->IsVisible() ||
           FVector::Dist(N.Body->GetComponentLocation()+FVector(0,0,88),Player->GetActorLocation())>792.)continue;
        N.Flinch=Chance.FRandRange(1.6f,2.37f);
    }
}

void ARiverEaves::PeopleStep(float Dt)
{
    const FVector Here=Player->GetActorLocation();
    const bool Below=Here.X< -16600. && Here.Z< -426.;
    auto SameStreet=[Below](const FVisitor& N){return Below==(N.At.Z< -1310.);};
    // On arriving in a dense district, dress the person at the player's
    // feet first. The scene list puts distant extras before witnesses.
    // Reserve one slot within the existing three loads per tick, keeping
    // the traversal and the character indices stable.
    int32 First=INDEX_NONE;
    if(Loaded<People.Num())
    {
        double Best=FMath::Square(1200.);
        for(int32 I=0;I<People.Num();++I)
        {
            const auto& N=People[I];
            if(N.Body || N.Missing || !SameStreet(N))continue;
            if(I==Focal){First=I;break;}
            const double Gap=FVector::DistSquared(N.At+.5*N.Path,Here);
            if(Gap<Best){Best=Gap;First=I;}
        }
    }
    int32 Spun=0;
    for(int32 I=0;I<People.Num();++I)
    {
        auto& N=People[I];
        if(N.Departure>0 && I!=Focal)River::Night::Leave(*this,N,Dt);
        if(N.Missing)continue;
        const double Range=FVector::Dist(N.At+.5*N.Path,Here);
        const bool Focus=I==Focal;
        const bool Wine=!N.Service.IsNone();
        const bool Gallery=N.Job==TEXT("Gallery");
        const bool Ready=!N.HasCues() || River::Chamber::Ready(N,Range,Here.Z-N.At.Z,Focus);
        const bool Near=Ready && ((Wine?River::Banquet::InRoom(N,Range,Here.Z-N.At.Z):
            Gallery?(Range<2260. && FMath::Abs(Here.Z-N.At.Z)<815.):
            SameStreet(N) && Range<4130.+N.Path.Size()*.5) || Focus);
        if(!Near)
        {
            if(N.Body && N.Body->IsVisible())
            {
                N.Body->SetVisibility(false,true);
                N.Body->SetComponentTickEnabled(false);
            }
            continue;
        }
        if(!N.Body && Spun<(I<First?2:3))
        {
            ++Spun;
            const bool Model=!N.Portrait.IsEmpty();
            const bool Grip=!Model && (N.Service=="Salute" || N.Service=="Soloist");
            const FString Key=Model?TEXT("Portrait#")+N.Portrait:Grip?N.Type+TEXT("#Stem"):
                N.Gait.IsNone()?N.Type:N.Type+TEXT("#")+N.Gait.ToString();
            auto& Skin=Wardrobe.FindOrAdd(Key);
            if(!Skin)Skin=River::Asset<USkeletalMesh>(Grip?
                TEXT("People/")+N.Type+TEXT("/MienStem/SK_")+N.Type+TEXT("MienStem"):River::Gaits::Costume(N));
            if(!Skin && Grip)
            {
                UE_LOG(LogTemp,Warning,TEXT("BIAN missing grip %s"),*Key);
                Skin=River::Asset<USkeletalMesh>(River::Gaits::Costume(N));
            }
            if(!Skin && !Model && N.Gait.IsNone())Skin=River::Asset<USkeletalMesh>(TEXT("People/")+N.Type+TEXT("/SK_")+N.Type);
            if(!Skin)
            {
                UE_LOG(LogTemp,Error,TEXT("BIAN missing visitor %s"),*Key);
                N.Missing=true;continue;
            }
            N.Body=River::Movable<USkeletalMeshComponent>(this,RootComponent);
            N.Body->AddTickPrerequisiteActor(this);
            N.Body->SetSkeletalMeshAsset(Skin);
            Recital.Dress(N,I);
            if(!River::Night::Dress(*this,N)){N.Missing=true;continue;}
            N.Body->SetWorldScale3D(FVector(N.Size));
            N.Body->SetLightingChannels(true,false,true);
            N.Body->bEnableUpdateRateOptimizations=Wine && N.Seated && !N.bChamber;
            N.Body->VisibilityBasedAnimTickOption=N.HasCues()?EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones:
                EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
            N.Body->SetAnimInstanceClass(URiverMotion::StaticClass());
            N.Motion=Cast<URiverMotion>(N.Body->GetAnimInstance());
            if(!N.Motion){N.Missing=true;continue;}
            if(Wine)River::Banquet::Serve(*this,N);
            else if(!N.Workshop.IsNone())
            {
                N.Motion->LoadLibrary(N.Type,{N.Workshop,"Walk","Rest"});
                if(N.HasCues())River::Chamber::Bind(*this,N);
            }
            else if(River::Gaits::Small(N.Gait))
            {
                N.Motion->bSmall=true;
                N.Motion->LoadLibrary(N.Type,{"Rest","Walk","Pause","Call","Wave","Nod"});
            }
            else if(Gallery)N.Motion->LoadLibrary(N.Type,{"Stalls","Clap"});
            else if(N.Seated)N.Motion->LoadLibrary(N.Type,{"ReadSeat"});
            else N.Motion->LoadLibrary(N.Type,{"Rest","Walk","Talk","Nod","Carry","Pick","Point","Pause","Call"});
            if(!Wine && !N.Path.IsNearlyZero())
                River::Gaits::Select(*N.Motion,N.Type,N.Gait.IsNone()?FName("Lane"):N.Gait);
            if(N.bFixedVisage && !N.Path.IsNearlyZero())
            {
                N.Body->SetMorphTarget(TEXT("OrchidL"),.73f,true);
                N.Body->SetMorphTarget(TEXT("OrchidR"),.64f,true);
            }
            N.Motion->StartPhase=FMath::Frac(N.Phase);
            N.Tool=HandTool(this,N.Body,N.Job);
            ++Loaded;
        }
        if(!N.Body || !N.Motion)continue;
        if(!N.Body->IsVisible())
        {
            N.Body->SetComponentTickEnabled(true);N.Body->SetVisibility(true,true);
        }
        auto& M=*N.Motion;
        M.Hands[0]={};M.Hands[1]={};
        const double T=Age+N.Phase;
        const double Sine=FMath::Sin(T*1.47);
        FVector At=N.At;
        FRotator Look(0.,N.Angle,0.);
        const bool Courier=!N.Path.IsNearlyZero();
        const bool Chant=N.Job==TEXT("Study") || N.Job==TEXT("Sutra");
        const bool Broom=N.Job==TEXT("Sweep"),Beads=N.Job==TEXT("Beads") || N.Job==TEXT("Prayer");
        const bool Lecturer=N.Job==TEXT("Tutor");
        FName Pose="Rest";float Rate=.85f;
        const bool Statement=Focus && !N.Witness.IsNone() && Exit<0.f;
        const float LineTime=Statement?FMath::Max(0.f,Act-(Start<0.f?.247f:Start)):0.f;
        const float Length=Statement?Recital.Length(Journal.Recording):0.f;
        if(Wine)River::Banquet::Attend(N,T,At,Look,Pose,Rate);
        else if(N.Departure>0 && !Focus && N.At.Y> -537.9)
        {
            Pose="Walk";
            Rate=FMath::Clamp(148.f/FMath::Max(46.f,M.Nominal("Walk")*float(N.Size)),.82f,1.32f);
        }
        else if(!N.Workshop.IsNone()){Pose=N.Workshop;Rate=1.f;}
        else if(Courier && !N.Gait.IsNone())River::Gaits::Pass(N,*Player,T,Dt,At,Look,Pose,Rate);
        else if(Courier)
        {
            const double Leg=N.Path.Size()/104.;
            const double P=FMath::Fmod(T,2.*(Leg+2.14));
            const double R=FMath::Fmod(P,Leg+2.14);
            const bool Back=P>=Leg+2.14;
            const double U=FMath::Min(R/Leg,1.);
            At+=(Back?1.-U:U)*N.Path;
            Look.Yaw=N.Path.Rotation().Yaw+(Back?180.:0.)+180.*FMath::SmoothStep(Leg+.61,Leg+1.94,R);
            if(R<Leg){Pose="Walk";Rate=104.f/FMath::Max(M.Nominal(Pose)*float(N.Size),42.f);}
            else Pose="Pause";
        }
        else if(Statement)Pose=River::Testimony::Delivery(N,Speech,LineTime,Length,Rate);
        else if(Focus || Lecturer || N.Job==TEXT("Teacher"))
        {
            const double Cycle=FMath::Fmod(Focus?double(Act):T,8.81);
            if(Focus && Tutor.Page())Pose=Cycle<1.7?"Nod":"Pause";
            else if(Cycle<4.75)Pose="Talk";
            else if(Cycle<6.57)Pose=Focus?"Nod":"Point";
            Rate=Lecturer?.89f:.91f;
        }
        else if(Chant || Beads)Pose=Sine>.65?"Pause":"Rest";
        else if(FMath::Sin(T*.527)>.43)Pose=N.Job==TEXT("Listen")?"Nod":"Talk";
        if(N.Flinch>0)
        {
            N.Flinch-=Dt;
            if(!Wine && N.Workshop.IsNone()){Pose="Call";Rate=.84f;}
        }
        if(Gallery)
        {
            // One group begins applauding before the dancer's last turn.
            // The rest join after her salute, several sit out each refrain.
            const double Cycle=FMath::Fmod(Age+1.462+FMath::Sin(N.Phase)*.517,16.);
            const bool Cheers=Cycle<1.321+.58*FMath::Cos(3.*N.Phase)
                || (Cycle>7.52 && Cycle<8.98 && FMath::Sin(2.*N.Phase)>.19);
            const bool Join=FMath::Cos(FMath::FloorToDouble((Age+1.46)/16.)+N.Phase) > -.712;
            Pose=Cheers && Join?"Clap":"Stalls";
            Rate=1.f+.156f*float(FMath::Sin(3.13*N.Phase));
        }
        else if(N.Seated && !Wine)
        {
            // Look away on an alarm without playing a standing flinch
            // through the top of the table or letting the book vanish.
            Pose="ReadSeat";Rate=.88f+.096f*float(FMath::Cos(N.Phase));
        }
        // Five people have their backs to the player while reading or praying.
        // Let them take a few short steps to face the visitor. Reverse exactly
        // as far as they came if the player leaves before the turn is complete.
        M.Greeting=FVector2D::ZeroVector;
        if(Focus && !N.Seated && !N.bChamber && !Courier &&
           (Current()==ERiverVisit::Scribe || Current()==ERiverVisit::Talk))
        {
            const auto& S=Sites[Selected];
            const auto Facing=S.Mark-At+FRotator(0.,S.Face,0.).RotateVector(FVector(0.,11.,0.));
            const double Arc=FMath::FindDeltaAngleDegrees(N.Angle,Facing.Rotation().Yaw);
            if(FMath::Abs(Arc)>38.)
            {
                auto Rise=[](double X)
                {
                    X=FMath::Clamp(X,0.,1.);
                    constexpr double Edge=.148;
                    if(X<Edge)return X*X/(2.*Edge*(1.-Edge));
                    if(X>1.-Edge)return 1.-(1.-X)*(1.-X)/(2.*Edge*(1.-Edge));
                    return (X-.5*Edge)/(1.-Edge);
                };
                const double Intro=Rise(((Exit>=0.f?Exit:Act)-.043)/1.128);
                const double Return=Exit<0.f?0.:Rise(double(Act-Exit)/1.061);
                M.Greeting={Arc,Intro*(1.-Return)};
                Look.Yaw+=Arc*M.Greeting.Y;
            }
        }
        if(Lecturer && Focus)Look.Yaw-=22.*Blend();
        N.Body->SetWorldLocationAndRotation(At,Look-FRotator(0.,90.,0.));
        N.Body->SetCastShadow(Range<1410.);
        if(Window && Focus && Current()!=ERiverVisit::Mirror)
        {
            const FVector From=FRotator(0.,Sites[Selected].Face,0.).RotateVector(FVector(-76.,49.,47.));
            Window->SetWorldLocation(At+FVector(0.,0.,151.*N.Size)+From);
            Window->SetVisibility(true);
            Window->SetIntensity((Lecturer?2.9f:5.68f)*Blend());
        }
        float WindowPhase=-1.f;
        if(Pose=="PearlSong")
        {
            if(Player->Sound)WindowPhase=Player->Sound->PearlPhase();
            // Rest on the silent tail while waiting for the invitation.
            if(WindowPhase<0.f)WindowPhase=.966f+.031f*float(FMath::Sin(.763*T));
        }
        // Let the man in the wolf mask blend out of his gesture into walking.
        // A prop always travels on the same timeline as its two palms.
        const bool Cued=N.HasCues() && (N.bChamber || Pose==N.Workshop);
        if(Cued)WindowPhase=River::Chamber::Phase(N,N.bChamber?Age:T,Dt,Focus);
        M.Pose(Pose,Dt,Rate,Cued?.01f:.23f,WindowPhase);
        if(Cued)River::Chamber::Frame(N,Range,Focus);
        if(Wine && Range>1050.)continue;
        const bool Respond=Focus || N.Flinch>0 || (Range<(Wine?162.:253.) && !Broom && (!Courier || !N.Gait.IsNone()) && !Chant);
        const FVector WatchAt=At+Look.Vector()*(N.Seated && !Chant?361.:49.)+
            FVector(0,0,N.Size*(N.Seated?(Chant?84.:148.):Chant?113.:Beads?102.:65.));
        FVector Listener=Here+FVector(0,0,63);
        if(Lecturer && Focus)Listener=FMath::Lerp(Listener,At+FVector(121.,166.,161.),double(Blend()));
        if(Statement && Beads && !N.Exhibit.IsNone())
        {
            // A glance at the paper or at his wrist, then back to the visitor.
            const double Hold=FMath::Max(1.72,double(Length)*.64);
            const double Attend=FMath::SmoothStep(.15,.94,double(LineTime))*
                (1.-FMath::SmoothStep(Hold,Hold+1.07,double(LineTime)));
            const auto Detail=N.Body->GetComponentTransform().TransformPosition(FVector(3.,31.,125.));
            Listener=FMath::Lerp(Listener,Detail,.925*Attend);
        }
        Recital.Expression(N,I,Respond?Listener:WatchAt,Respond || Chant || Beads || N.Seated,Range);
        M.Look(Respond?Listener:WatchAt,N.bChamber?0.f:!N.Workshop.IsNone()?(Focus?.19f:0.f):Wine?(Respond?.38f:.06f):Respond?.9f:(Chant || Broom || Beads || N.Seated)?.84f:0.f,Dt);
        if(!N.Witness.IsNone())
        {
            if(Beads && N.Exhibit.IsNone() && !N.Crafted.IsNone() && N.Tool)
            {
                // Reuse the component. A palm marking was attached to the
                // skinned wrist, while the prayer loop is in body space.
                if(!N.Tool->GetAttachSocketName().IsNone())
                    N.Tool->AttachToComponent(N.Body,FAttachmentTransformRules::SnapToTargetIncludingScale);
                FHandwork Prayer;
                PrayerLoop(Prayer);
                Prayer.Apply(N.Tool);
                N.Crafted=NAME_None;
            }
            const float Finish=FMath::Max(1.96f,Length*.66f);
            const float Lift=FMath::SmoothStep(.13f,1.161f,LineTime)*(1.f-FMath::SmoothStep(Finish,Finish+1.13f,LineTime));
            const float Presence=Focus?Blend():0.f;
            const float Reveal=Focus && N.Exhibit=="DoubleMark"?
                FMath::SmoothStep(.98f,2.17f,Exit>=0.f?Exit:Act)*Blend():0.f;
            // Only readers and Jin use a second, articulated prop.
            if(N.Leaf && N.Leaf->IsVisible() && (N.Exhibit!="TabletProof" || N.Flinch>0.f))
                N.Leaf->SetVisibility(false);
            if(River::Testimony::Business(*this,N,Statement?Lift:0.f,Presence,Reveal))
            {
                continue;
            }
        }
        if(N.Tool)
        {
            N.Tool->SetVisibility(N.Seated || N.Flinch<=0.,true);
            if(!N.Seated && N.Flinch>0.)continue;
            FVector Palm(0.,N.Seated?31.5:30.,(N.Seated?87.:Beads?123.:Chant?117.:104.)+
                (N.Seated?1.11:1.86)*Sine);
            const double Width=Beads?2.8:13.2;
            FVector Origin=Palm;
            FQuat Rot=Chant?FQuat(FVector::ForwardVector,.48+.053*Sine):FQuat::Identity;
            // Each prop keeps its own clock while out of sight. Entering a
            // room between strokes cannot replay the previous sound.
            bool Tap=false;
            double Finger=0.,Settle=0.,Peel=0.,Catch=0.;
            if(Chant)
            {
                const double Gap=7.14+FMath::Fmod(N.Phase*2.76,5.73);
                const double Elapsed=FMath::Fmod(T,Gap);
                const double Turn=FMath::SmoothStep(.508,1.494,Elapsed);
                const int32 Sheet=int32(T/Gap)+I*7;
                const bool Far=Range>1120. && !Focus;
                Tap=Elapsed>=.513 && Elapsed-Dt<.513;
                Finger=FMath::SmoothStep(.0,.446,Elapsed)*(1.-FMath::SmoothStep(.778,1.138,Elapsed));
                Peel=FMath::SmoothStep(.446,.586,Elapsed)*(1.-FMath::SmoothStep(.586,.778,Elapsed));
                Settle=FMath::SmoothStep(.993,1.371,Elapsed)*(1.-FMath::SmoothStep(1.652,2.113,Elapsed));
                Catch=FMath::SmoothStep(1.371,1.457,Elapsed)*(1.-FMath::SmoothStep(1.475,1.652,Elapsed));
                Rot=Rot*FQuat(FVector::RightVector,.025*Settle-.024*Finger);
                River::Reading::Show(N,Sheet+int32(Far?Turn>=.5:Turn>=1.),(Far || Turn>=1.)?0.:Turn);
            }
            if(Beads)
            {
                const double Cycle=3.76+.62*FMath::Sin(N.Phase*1.22);
                const double D=FMath::Fmod(T,Cycle);
                double Stroke=FMath::SmoothStep(.03,.46,D)*(1.-FMath::SmoothStep(.573,1.4,D));
                Palm.Z+=1.16*Stroke;
                Origin=Palm;
                Rot=FQuat(FVector::RightVector,.066*FMath::Sin(2.73*T)+.125*Stroke*FMath::Cos(10.6*D));
                Tap=D>=.211 && D-Dt<.211;
                Finger=Stroke;
            }
            if(Broom)
            {
                const double Speed=2.682+.331*FMath::Sin(N.Phase);
                const double Phase=T*Speed;
                const double Arc=-FMath::Cos(Phase);
                const double Pass=FMath::Fmod(Phase,2.*UE_DOUBLE_PI);
                const double Lift=FMath::Max(0.,-FMath::Sin(Phase));
                Origin=FVector(32.*Arc,67.+4.*Sine-6.*Lift,.41+FMath::Abs(Arc)*3.72+7.*Lift);
                Rot=FQuat::FindBetweenNormals(FVector::UpVector,(FVector(1.,24.,123.)-Origin).GetSafeNormal());
                Tap=Pass>=.801 && Pass-Dt*Speed<.801;
            }
            N.Tool->SetRelativeLocationAndRotation(Origin,Rot);
            if(Tap && Player->Sound)
            {
                using ETouch=URiverSound::ETouch;
                Player->Sound->Contact(Chant?ETouch::Page:Broom?ETouch::Broom:ETouch::Beads,N.Tool->GetComponentLocation());
            }
            for(int K:{0,1})
            {
                const double D=K?-1.:1.;
                if(Chant)
                {
                    River::Reading::Support(M.Hands[K],N.Type,K,Origin,Rot,K?Settle:Finger,K?Catch:Peel);
                    continue;
                }
                FVector Pin=Palm+FVector(D*Width,0.,0.);
                if(Beads)Pin+=FVector(-D*Finger*.64,0.,D*Finger*1.21);
                if(Broom)Pin=Origin+Rot.RotateVector(FVector(D*1.85,0.,K?91.:126.));
                M.Hands[K].Cradle(K,Pin,FRiverContact::BowlPad(K),1.f,Beads?.89:.12,.19,.22);
            }
        }
    }
}
