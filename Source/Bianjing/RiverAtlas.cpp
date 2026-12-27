#include "RiverAtlas.h"
#include "RiverDoorway.h"
#include "RiverSpire.h"
#include "RiverEaves.h"
#include "RiverVotive.h"
#include "RiverFootpath.h"
#include "RiverMode.h"
#include "RiverLights.h"
#include "RiverCrowd.h"
#include "RiverCourt.h"
#include "RiverPassage.h"
#include "RiverMill.h"
#include "RiverWatch.h"
#include "RiverMountain.h"
#include "RiverGrain.h"
#include "RiverHalcyon.h"
#include "RiverLaneShow.h"
#include "RiverTraverse.h"
#include "RiverSchool.h"
#include "RiverPool.h"
#include "RiverPress.h"
#include "RiverStrings.h"
#include "RiverParade.h"

FAtlasEntry FAtlasEntry::Find(const ARiverRunner& P,int32 Page)
{
    const FVector V=P.GetActorLocation()*.01;
    FAtlasEntry E;
    const auto* Cast=P.Crowd.Get();
    const auto* Lamps=P.RiverLights.Get();
    switch(Page)
    {
    case 1:
        E.Kind=TEXT("汴河西岸");
        E.Title=TEXT("纸马街");
        E.Lines={TEXT("循西岸往北，见红灯笼"),TEXT("便拾级而上。"),
                 TEXT("街尽头有两座纸扎小楼，"),TEXT("楼间立着一匹纸马。"),TEXT("按 E 问问守礼的手艺。")};
        E.Destination=FVector(-55.49,-33.24,5.43);
        E.Trail={{-31,-1.5},{-17.84,-1.5},{-17.84,-9.2},{-15.84,-17},{-15.84,-33.25},{-55.49,-33.24}};
        if(Cast)for(const FResident& Person:Cast->Locals)
            if(Person.Key==TEXT("B117"))E.bComplete=Person.Calls>0;
        break;
    case 2:
        E.Kind=TEXT("茶烟入座");
        E.Title=TEXT("柳荫茶院");
        E.Lines={TEXT("从茶行的蓝布篷下穿过，"),TEXT("右边是通往楼上的木梯。"),
                 TEXT("沿荷池寻到一张矮几，"),TEXT("按 E 坐下吃碗茶。"),TEXT("喝罢从侧门便可到河埠。")};
        E.Destination=FVector(-25.05,12.38,.324);
        E.Trail={{-31,-1.5},{-25.62,-.61},{-25.62,7.099},{-25.05,12.38}};
        E.bComplete=P.Servings>0;
        break;
    case 3:
    {
        E.Kind=TEXT("四处灯阶");
        E.Title=TEXT("放河灯");
        E.Trail={{-31,-1.5},{-16.45,0},{-16.41,21.5},{-9.16,21.5},{-16.41,21.5},{-16.41,0},
                 {16.41,0},{16.41,21.5},{9.16,21.5},{16.41,21.5},{16.41,-38},{9.16,-38},{16.41,-38},
                 {16.41,-62},{-16.41,-62},{-16.41,-38},{-9.16,-38},{-16.41,-38},{-16.41,0}};
        double Best=DBL_MAX;
        FString Next;
        if(Lamps)for(const auto& L:Lamps->Landings)
        {
            FVector Q=L.Foot*.01;
            if(L.bLaunched)continue;
            const double D=FVector::Dist2D(V,Q)+((V.X*Q.X<0)?21:0);
            if(D<Best){Best=D; E.Destination=Q; Next=L.Place;}
        }
        E.bComplete=Best==DBL_MAX;
        E.bActive=!E.bComplete;
        E.Lines={TEXT("两岸各有两处放灯的石阶。"),TEXT("按 E 放下第一盏灯，白鹤便来。"),
                 TEXT("此后放灯，去留由你。"),TEXT("回到放过灯的石阶，按 E 可再观。"),
                 E.bComplete?TEXT("四盏河灯已随波而去。"):FString(TEXT("下一处　　"))+Next};
        break;
    }
    case 4:
        E.Kind=TEXT("染坊屋脊");
        E.Title=TEXT("飞廊");
        E.Trail={{-31,-1.5},{-17.84,-1.5},{-17.84,-9.2},{-15.84,-17},{-15.84,-33.25},
                 {-46.75,-33.25},{-46.75,-37.7},{-40.11,-37.7},{-40.11,-17.62},{-42.69,-17.62},{-42.69,-2.63}};
        E.Destination=FVector(-40.11,-33.21,7.05);
        E.Lines={TEXT("登上纸马街，向右转，"),TEXT("沿窄木梯再上一层。"),TEXT("脚下红灯笼连成一串，"),
                 TEXT("穿过飞廊，循木板往南，"),TEXT("便是瓦匠铺子的屋脊。")};
        E.bComplete=P.bCrossedGallery;
        break;
    case 5:
        E.Kind=TEXT("城垣一望");
        E.Title=TEXT("东水门");
        E.Destination=FVector(49,0,10.6);
        E.Trail={{-31,-1.5},{-18,0},{17.4,0},{33,2.95},{47,2.95},{47.65,36.6},{51.35,36.6},{51.35,13.3},{57.45,13.3},{57.45,0},{49,0}};
        E.Lines={TEXT("过虹桥向东，"),TEXT("进城前右转，沿外侧石阶"),TEXT("登上城墙，走到挑梁上。"),
                 TEXT("按 E 俯瞰汴河两岸，"),TEXT("再纵身跃向运草的车。")};
        E.bComplete=P.bSurveyed;
        break;
    case 6:
    {
        E.Kind=TEXT("巷陌闲谈");
        E.Title=TEXT("汴水人家");
        double Best=DBL_MAX;
        const FResident* Speaker=nullptr;
        int32 Heard=0;
        if(Cast)for(const auto& R:Cast->Locals)
        {
            if(R.Calls>0)++Heard;
            if(R.Boat>=0 || !R.bLoaded || R.Calls>0)continue;
            const FVector Loc=R.Ground*.01;
            double Score=FVector::Dist2D(V,Loc)+FMath::Abs(Loc.Z+.92-V.Z)*3;
            if(Score<Best){Best=Score; Speaker=&R; E.Destination=Loc;}
        }
        E.bActive=Speaker!=nullptr;
        E.bComplete=Cast && Heard==Cast->Total;
        E.Lines={FString::Printf(TEXT("听过的乡音　%d／%d"),Heard,Cast?Cast->Total:0),
            Speaker?FString(TEXT("近旁　"))+Speaker->Personal:TEXT("去岸边等一条过路船吧。"),
            Speaker?Speaker->Trade:TEXT(""),TEXT("走近按 E 攀谈，图上的印"),TEXT("便会移往下一位街坊。")};
        break;
    }
    case 7:
    {
        const auto* Ferry=P.Passage.Get();
        E.Kind=TEXT("一篙过虹");
        E.Title=TEXT("摇橹渡");
        E.bActive=Ferry && Ferry->bReady;
        if(!E.bActive)break;
        const int Bank=V.X>0.?1:0;
        E.Destination=Ferry->Shore(Bank)*.01;
        E.Trail={{-10.04,-31.676},{-7.548,-31.676},{-6.429,-27.09},{-3.774,-22.508},
            {-1.18,-17.92},{0,-13.34},{0,1.33},{1.18,5.523},{3.774,9.716},{6.429,13.91},
            {7.548,18.104},{10.04,18.104}};
        E.Lines={Bank?TEXT("从东埠沿河往南，"):TEXT("沿西岸往北走，"),
            TEXT("到渡口寻一块活络跳板。"),
            TEXT("按 E 招呼艄公或登船。"),TEXT("漕船先过，小舟再行。"),
            TEXT("过桥洞时，抬头看看。")};
        E.bComplete=Ferry->Trips>0;
        break;
    }
    case 8:
    {
        E.Kind=TEXT("风筝铺里的托付");
        E.Title=TEXT("安宁的纸燕");
        E.bActive=P.Kite!=nullptr;
        E.bComplete=P.Swallow==ESwallow::Safe;
        E.Destination=FVector(-55.17,-31.25,5.43);
        if(P.Swallow==ESwallow::Loose || E.bComplete)
        {
            E.Trail={{-31,-1.5},{-17.84,-1.5},{-17.84,-9.2},{-15.84,-17},{-15.84,-33.25},{-51.31,-33.24},{-55.17,-31.25}};
            E.Lines=E.bComplete?TArray<FString>{TEXT("纸燕已回到纸马街。"),TEXT("去竹线轴旁看看吧。"),
                TEXT("安宁已换了根新线，"),TEXT("只等天晴再放一回。"),TEXT("按 E 可再与她说几句。")}:
                TArray<FString>{TEXT("顺着红灯笼登上纸马街，"),TEXT("穿过有顶的过廊，"),
                TEXT("便是扎风筝的摊子。"),TEXT("安宁就在一排线轴旁。"),TEXT("按 E 问问她的难处。")};
            break;
        }
        E.Trail={{-55.17,-31.25},{-51.31,-33.24},{-46.75,-33.25},{-46.75,-37.7},
            {-40.11,-37.7},{-40.11,-17.62},{-42.69,-17.62},{-42.69,-11.27}};
        if(P.Swallow==ESwallow::Missing)
        {
            E.Destination=FVector(-42.69,-11.27,6.17);
            E.Lines={TEXT("登上风筝摊对面的木梯，"),TEXT("沿飞廊往南。"),
                TEXT("踏过一溜窄木板，"),TEXT("上茶行的屋顶。"),TEXT("在屋脊按 E 收下纸燕。")};
        }
        else E.Lines={TEXT("纸燕已背在身后。"),TEXT("沿飞廊原路回纸马街，"),
            TEXT("线轴旁便是安宁。"),TEXT("摊子正对着纸马铺。"),TEXT("按 E 还她一只纸燕。")};
        break;
    }
    case 9:
    {
        E.Kind=TEXT("城南水巷");
        E.Title=TEXT("青蓝染坊");
        const auto* Mill=P.Mill.Get();
        E.bActive=Mill && Mill->Ready();
        E.bComplete=E.bActive && Mill->bOpen;
        if(E.bComplete)
        {
            E.Destination=FVector(-49.23,14.5,.432);
            E.Trail={{-53.725,29.94},{-53.71,30.83},{-49.35,31.13},{-47.5,30.43},{-47.5,14.5},{-49.23,14.5}};
            E.Lines={TEXT("水轮转起来了。"),TEXT("穿过廊子，回到染缸旁。"),
                TEXT("霜娘就在靛蓝布匹下，"),TEXT("问问她这回染得如何。"),
                TEXT("再拉一次绳便可关闸。")};
        }
        else
        {
            E.Destination=FVector(-53.725,29.94,.432);
            E.Trail={{-31.,-1.5},{-32.65,3.9},{-35.4,4.65},{-47.5,4.65},{-47.5,30.43},{-49.35,31.13},{-53.71,30.83},{-53.725,29.94}};
            E.Lines={TEXT("由渡口西行，"),TEXT("看见蓝布便往南拐。"),
                TEXT("穿过染缸和晒布的院子，"),TEXT("在最末一张案前右转。"),
                TEXT("到灯下按 E 拉绳开闸。")};
        }
        break;
    }
    case 10:
        E.Kind=TEXT("北瓦勾栏");
        E.Title=TEXT("牡丹棚");
        E.bActive=true;
        E.bComplete=P.Programmes>P.ShadowPlays;
        E.Destination=FVector(35.8,-70.39,0);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{-16.25,-62.},{17.73,-62.},{35.8,-61.29},{35.8,-70.39}};
        E.Lines={TEXT("过苇桥往东，"),TEXT("循鼓声走进看棚。"),
            TEXT("两侧皆有楼梯通往看台，"),TEXT("正好瞧个走索。"),TEXT("在中道或栏边按 E 观戏。")};
        break;
    case 11:
    {
        E.Kind=TEXT("蹴鞠场");
        E.Title=TEXT("射风流眼");
        const auto* Match=Cast?Cast->Court.Get():nullptr;
        E.bActive=Match && Match->Ready();
        E.bComplete=E.bActive && Match->Matches>0;
        E.Destination=FVector(26.29,-51.95,.064);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{-16.25,-62.},{17.73,-62.},{26.29,-61.29},{26.29,-51.95}};
        E.Lines={TEXT("过苇桥，正对高网。"),TEXT("在红衣球头身后按 E 入场。"),
            TEXT("看准小珠落入金线，"),TEXT("轻按空格，直取风流眼。"),E.bComplete?
            FString::Printf(TEXT("三脚里最多踢中 %d 脚。"),Match->Best):FString(TEXT("一场三脚，不妨慢些。"))};
        break;
    }
    case 12:
        E.Kind=TEXT("灯下影戏");
        E.Title=TEXT("鲤鱼跳龙门");
        E.bActive=Lamps && Lamps->Shadows.bInstalled;
        E.bComplete=P.ShadowPlays>0;
        E.Destination=FVector(35.478,-43.961,0);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{-16.25,-62.},{17.73,-62.},{23.481,-61.29},{23.481,-43.961},{35.478,-43.961}};
        E.Lines={TEXT("过苇桥右转，"),TEXT("走过蹴鞠场，"),
            TEXT("茶摊旁支着一幅白幕。"),TEXT("在巷子当中按 E 看戏。"),
            E.bComplete?TEXT("第三跃，鱼化龙。"):TEXT("留心听那一声拍板。")};
        break;
    case 13:
        E.Kind=TEXT("防火夜巡");
        E.Title=TEXT("望火楼");
        E.bActive=P.Lookout!=nullptr;
        E.bComplete=P.Lookout && P.Lookout->Signalled();
        E.Destination=FVector(31.72,-29.56,13.64);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{20.,-2.84},{48.921,-2.84},
                 {48.921,-33.81},{45.36,-33.81},{45.36,-20.83},{34.48,-20.83},{34.48,-29.55},{31.72,-29.56}};
        E.Lines={TEXT("东水门前左转，"),TEXT("沿石阶登砖楼，"),
            TEXT("也可从桥街铺顶攀上去。"),TEXT("在挑梁按 E 鸣钟。"),
            E.bComplete?TEXT("索道直通河埠。"):TEXT("按空格可沿索滑下。")};
        break;
    case 14:
    {
        const auto* H=FRiverHalcyon::Find(P);
        E.Kind=TEXT("水上百戏");
        E.Title=TEXT("双翠翻波");
        E.bActive=H && H->bReady;
        E.bComplete=E.bActive && H->Done>0;
        E.Destination=FVector(-10.185,50.819,-.36);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{-16.18,49.4},{-10.244,49.4},{-10.185,50.819}};
        E.Lines={TEXT("到虹桥前向南，"),TEXT("循着岸上的杨柳走，"),
            TEXT("拾级而下便是南埠。"),TEXT("在任一彩船旁按 E 观演。"),
            E.bComplete?TEXT("双翠入水，两圈银波。"):TEXT("按空格可边走边看。")};
        break;
    }
    case 15:
    {
        const auto* Boat=FRiverGrain::Find(P);
        E.Kind=TEXT("漕船过桥");
        E.Title=TEXT("一掌之隙");
        E.bActive=Boat && Boat->bReady;
        E.bComplete=E.bActive && Boat->Arrived>0;
        E.Destination=FVector(4.68,-3.46,4.2);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{4.68,-1.5},{4.68,-3.46}};
        E.Lines={TEXT("从西岸登虹桥，"),TEXT("刚过桥顶便往左转，"),
            TEXT("倚着栏杆朝上游看。"),TEXT("按 E 等候运粮的船队。"),
            E.bComplete?TEXT("米袋干干爽爽地过了桥。"):TEXT("留意帆上那只燕子。")};
        break;
    }
    case 16:
    {
        const FVector2D EastBend=ARiverMountain::PotterTurn();
        E.Kind=TEXT("陶市灯会");
        E.Title=TEXT("鳌山灯市");
        E.bActive=P.Mountain && P.Mountain->bBuilt;
        E.bComplete=P.Mountain && P.Mountain->Shows>0;
        E.Destination=FVector(113.825,36.,0.);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{20.,-2.85},{47.,-2.85},{55.,0.},
                 {EastBend.X,0.},EastBend,{102.516,EastBend.Y},{102.516,36.},{113.825,36.}};
        E.Lines={TEXT("穿过东水门，"),TEXT("在绢市往南拐，从槐树东侧过。"),
            TEXT("走到两方荷池中间，"),TEXT("或到楼上绞车旁，按 E 开灯。"),
            E.bComplete?TEXT("六匹走马掠过瓦顶。"):TEXT("按空格可边走边看。")};
        break;
    }
    case 17:
        E.Kind=TEXT("茶行北口");
        E.Title=TEXT("团儿簪花");
        E.bActive=P.Fair && P.Fair->bBooth;
        E.bComplete=E.bActive && P.Fair->bKnot;
        E.Destination=ARiverFair::Step*.01;
        E.Trail={{-31.,-1.5},{-31.,-3.62},{-30.15,-4.45}};
        E.Lines={TEXT("茶行往北几步，"),TEXT("货郎挑来一担五色风车。"),
            TEXT("在摊前按 E 拨动风车，"),TEXT("再按空格，听铃响三回。"),
            E.bComplete?TEXT("团儿鬓边，花开得正好。"):TEXT("瞧，谁家的小丫头来了？")};
        break;
    case 18:
    {
        E.Kind=TEXT("汴河东岸");
        E.Title=TEXT("碎饼引鲤");
        const auto* Pool=P.Fair?P.Fair->Pool.Get():nullptr;
        E.bActive=Pool!=nullptr;
        E.bComplete=Pool && Pool->Portions>0;
        E.Destination=FRiverPool::Step*.01;
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{16.,-16.},{16.,-27.14},{13.54,-27.14}};
        E.Lines={TEXT("下虹桥沿东岸向北走，"),TEXT("在木排埠南，面河按 E。"),
            TEXT("把饼屑朝水花里撒，"),TEXT("按住左或右，空格续一把。"),
            E.bComplete?TEXT("荷叶已空，群鲤还在等。"):TEXT("荷叶盛得下三把碎饼。")};
        break;
    }
    case 19:
    {
        E.Kind=TEXT("木排埠");
        E.Title=TEXT("燕子穿云");
        const auto* School=P.Fair?P.Fair->School.Get():nullptr;
        E.bActive=School && School->bActive;
        E.bComplete=School && School->Victories>0;
        E.Destination=FRiverSchool::Step*.01;
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{16.,-35.86},{21.89,-35.86}};
        E.Lines={TEXT("蹴鞠场往南，灯绳底下，"),TEXT("孩子们给你留了个空当。"),
            TEXT("面向他们按 E 入圈，"),TEXT("来球时按空格，回传三脚。"),
            E.bComplete?TEXT("孩子们要学你的连珠脚。"):TEXT("听声，别让球落地。")};
        break;
    }
    case 20:
    {
        E.Kind=TEXT("绢市街头");
        E.Title=TEXT("三鼓醒狮");
        const auto* Lion=P.Fair?P.Fair->Lion.Get():nullptr;
        E.bActive=Lion!=nullptr;
        E.bComplete=Lion && Lion->Invitations>0;
        E.Destination=FRiverLion::Step*.01;
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{20.,-2.85},{47.,-2.85},{55.,0.},{94.47,0.},{94.47,-5.94}};
        E.Lines={TEXT("过东水门，沿街走到绢市。"),TEXT("看见彩狮，便向北转。"),
            TEXT("在鼓前按 E 接过鼓槌，"),TEXT("按空格，连敲三声。"),
            E.bComplete?TEXT("一双人，一头狮，好个腾身！"):TEXT("第三声响，留神狮子腾空。")};
        if(Cast && Cast->KnowsTroupe())
            E.Lines={TEXT("看过街边这出开场，"),TEXT("还想看狮子跳高桩？"),TEXT("顺东岸往南去双汊埠。"),TEXT("过桥找挂春联的长庆狮馆。"),TEXT("登候潮台，可看清这一带。")};
        break;
    }
    case 21:
    {
        const auto* Shop=P.Fair?P.Fair->Prints.Get():nullptr;
        E.Kind=TEXT("汴河东岸");
        E.Title=TEXT("梨木印笺");
        E.bActive=Shop!=nullptr;
        E.bComplete=Shop && Shop->Count()==3;
        E.Destination=FRiverPress::Step*.01;
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{16.,12.95},{17.42,13.}};
        E.Lines={TEXT("下虹桥往南，靠河第一家。"),TEXT("案上有砚，篷下有灯。"),
            TEXT("朝案前按 E，左右挑画样。"),TEXT("空格擦三回，揭纸收好。"),
            FString::Printf(TEXT("图中按 C 翻看　　已印 %d 张"),Shop?Shop->Count():0)};
        break;
    }
    case 22:
    {
        const auto* Strings=P.Fair?P.Fair->Strings.Get():nullptr;
        E.Kind=TEXT("绢市东头");
        E.Title=TEXT("木鹤衔珠");
        E.bActive=Strings!=nullptr;
        E.bComplete=Strings && Strings->Ever>0;
        E.Destination=FRiverStrings::Step*.01;
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{20.,-2.85},{47.,-2.85},{55.,0.},
            {94.47,0.},{110.05,-.1},{110.05,-3.768}};
        E.Lines={TEXT("过醒狮的鼓，沿街再往东。"),TEXT("绢摊旁的小戏台，按 E 提线。"),
            TEXT("左右挪，前后提放，对准莲珠。"),TEXT("金轮亮时按空格，木鹤便低头。"),
            E.bComplete?TEXT("三珠在案，木鹤也知谢客。"):TEXT("且看它回身再衔一颗。")};
        break;
    }
    case River::SutraPage:
    case River::SutraPage+1:
    case River::SutraPage+2:
    case River::SutraPage+3:
    {
        const int32 I=Page-River::SutraPage;
        const auto& C=River::Courts[I];
        E.Title=River::CourtName(I);
        E.Kind=I==0?TEXT("苇桥以北"):I==1?TEXT("作坊南巷"):I==2?TEXT("茶行以西"):TEXT("鸟瞰　·　山寺绝顶");
        E.bComplete=P.Votive && P.Votive->Has(I);
        E.Destination=C.World(561.,0.,River::GalleryZ)*.01;
        const auto Gate=C.World(C.Length,C.Offset)*.01;
        if(I==0)E.Trail={{-31.,-1.5},{-20.5,-5.},{-18.5,-6.17},{-16.,-29.67},{-17.17,-54.5}};
        else if(I==1)E.Trail={{-31.,-1.5},{-18.36,-.67},{18.5,0.},{44.,-3.17},{63.33,4.33},
            {63.,6.17},{62.67,6.67},{62.83,9.33},{65.5,19.83},{66.83,36.5},{64.83,64.17},{99.5,68.33}};
        else if(I==2)E.Trail={{-31.,-1.5},{-48.17,-3.33},{-52.83,-11.17}};
        else
        {
            // The pagoda stands on a second datum, 22.10 m above the river.
            // Approach along the west gate and the gallery beside the nave.
            constexpr double Hill=22.10;
            const FVector Path[]={
                {-31.,-1.5,0.},{-48.17,-3.33,0.},{-52.83,-11.17,0.},{-73.,-13.726,0.},
                {-116.,-13.726,0.},{-116.,-31.,.012},{-116.,-41.,3.},{-116.,-51.,3.},
                {-116.,-62.,3.},{-116.,-80.,9.2},{-116.,-88.,9.2},{-121.,-88.,9.2},
                {-121.,-92.,9.2},{-133.,-92.,9.2},{-152.,-92.,15.2},{-163.,-92.,15.2},
                {-163.,-101.,15.2},{-163.,-122.,Hill},{-153.,-123.3,Hill},{-146.05,-126.,Hill}
            };
            for(FVector Step:Path){E.Trail.Add(FVector2D(Step));E.Heights.Add(Step.Z);}
            E.Heights.Append({Gate.Z,Gate.Z,E.Destination.Z});
        }
        E.Trail.Add(FVector2D(Gate));
        E.Trail.Add(FVector2D(C.World(1620.,0.))*.01);
        E.Trail.Add(FVector2D(E.Destination));
        E.Lines={I==0?TEXT("苇桥西去，过桑畦向北。"):I==1?TEXT("穿城门，沿东墙下的长巷往南。"):I==2?TEXT("茶行尽头，绕到铺子背后。"):TEXT("从茶行出西门，过天王殿。"),
                 I==3?TEXT("大殿西廊转北，过闻钟阁上山脊。"):TEXT("跨过山门，拾级入塔。"),TEXT("佛龛左后方有木梯，"),
                 TEXT("七层回廊，向城的一面，"),
                 E.bComplete?TEXT("一缕红绡，犹在风里。"):TEXT("按 E 在檐铃下系一缕红绡。")};
        break;
    }
    case FRiverWish::Chart:
    {
        E.Title=TEXT("四家灯笺");
        E.bActive=false;
        if(!P.Traverse)break;
        const auto& Book=P.Traverse->Wish;
        if(P.Bookmark==FRiverWish::Chart && Book.HasRead(Book.Follow) && P.Crowd)
        {
            const int32 K=Book.Follow;
            const auto& Toy=P.Crowd->Breeze.Toys[K];
            if(Toy.bReady)
            {
                // Follow the guardian while a child is off running an errand.
                const auto& A=P.Crowd->Locals[Toy.Young];
                const auto& B=P.Crowd->Locals[Toy.Older];
                const bool Apart=FVector::DistSquared2D(A.Ground,B.Ground)>202.*202.;
                E.bActive=true;
                E.bComplete=Book.HasEcho(K);
                E.Kind=K==0?TEXT("茶行街头"):K==1?TEXT("汴河东岸"):K==2?TEXT("木排埠"):TEXT("绢市街头");
                E.Beacon=Apart?B.Personal+TEXT("　·　候孩子归来"):FString::Printf(TEXT("%s　·　%s"),FRiverWish::Author(K),FRiverBreeze::Word(K));
                E.Destination=(Apart?B.Ground:A.Ground)*.01;
                const FVector2D Way=Apart?RiverPath::WaitFor(K,FVector2D(E.Destination)):FVector2D(E.Destination);
                E.Trail=RiverPath::To(FVector2D(V),Way,false,P.Mode==ERunnerMove::Swim);
                E.Lines={E.Beacon,Apart?TEXT("在路边稍候，别挡住家人的路。"):TEXT("循着路引找写笺的孩子。"),TEXT("家人走近时，按 E 相认。"),
                    FString::Printf(TEXT("空格%s。"),FRiverBreeze::Action(K)),
                    FString::Printf(TEXT("回音　%d ／ 4"),Book.EchoCount())};
                break;
            }
        }
        FVector Light;
        const int32 I=Book.Waypoint(P,Light);
        if(I==INDEX_NONE)break;
        E.bActive=true;
        E.bComplete=Book.ReadCount()==FRiverWish::Count;
        const bool East=Light.X>0.;
        E.Kind=East?TEXT("汴河东岸"):TEXT("汴河西岸");
        E.Kind+=Light.Y<0.?TEXT("　虹桥以北"):TEXT("　虹桥以南");
        E.Beacon=FString::Printf(TEXT("%s的灯　·　%s"),FRiverWish::Author(I),FRiverWish::Title(I));
        E.Destination=Light*.01;
        E.Trail=RiverPath::To(FVector2D(V),FVector2D(E.Destination),true,P.Mode==ERunnerMove::Swim);
        E.Lines={E.bComplete?FString(TEXT("四盏灯都认得了。")):E.Beacon,
            TEXT("游近画灯，按 E 扶住木把。"),TEXT("空格送灯，或再按 E 松手。"),
            Book.ReadCount()?TEXT("翻到灯笺，按 E 寻人。"):TEXT("路引会指向下一盏。"),
            FString::Printf(TEXT("%s　%d ／ %d"),Book.ReadCount()?TEXT("按 C 翻看灯笺　"):TEXT("读过"),Book.ReadCount(),FRiverWish::Count)};
        break;
    }
    // New stops along the lane and downstream. Directions name things seen at
    // the fork. A rumour does not bypass an unopened lookout.
    case 68:case 69:
    {
        const bool Market=Page==68;
        if(!P.Eaves)break;
        const TCHAR* Tag=Market?TEXT("Gilded"):TEXT("LanternSea");
        const auto* S=P.Eaves->Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Tag;});
        if(!S)break;
        E.Title=S->Speaker;
        E.Kind=Market?TEXT("鸟瞰　·　织灯街"):TEXT("鸟瞰　·　汴河北湾");
        E.Destination=S->Mark*.01;
        E.bComplete=Market?P.Eaves->bGilded:P.Eaves->bFeast;
        if(Market)
        {
            E.Lines={TEXT("到鳌山双龙的东边，寻灯串上山。"),TEXT("穿过两道花木，折向南，上大阶。"),
                TEXT("凤凰金轮下，按 E 回望万家灯火。")};
            E.Trail={{131.97,36.},{145.71,36.},{145.71,23.},{159.73,23.},{159.73,31.65},{173.824,31.65}};
        }
        else
        {
            E.Lines={TEXT("从虹桥顺东岸北行，到三叠长阶。"),TEXT("进丰乐楼，登侧梯直上四层。"),
                TEXT("找临河的一对青灯，按 E 凭栏。")};
            E.Trail={{16.38,-86.71},{16.38,-91.97},{22.13,-95.99},{22.16,-105.},{21.42,-120.83},
                {22.46,-134.6},{74.14,-134.6},{74.14,-147.7},{75.01,-147.7},{85.75,-147.7}};
        }
        break;
    }
    case 70:
        E.Title=TEXT("鬼市");
        E.Kind=TEXT("借面井　·　地下长街");
        E.Destination=River::Doorway::Well();
        E.Lines={TEXT("到白塔背后，沿山脚找双灯。"),TEXT("在井口按 E 借面，再按可换。"),TEXT("下石阶过秤门，去找扎纸人。")};
        E.Trail={{-153.,5.93},{-171.68,5.93},{-171.7,3.72}};
        E.bComplete=P.Eaves && (P.Eaves->Journal.Satchel.Contains(TEXT("LarkNote")) ||
            P.Eaves->Journal.Satchel.Contains(TEXT("LarkPass")));
        if(E.bComplete)E.Lines.Add(TEXT("井下母女的旧事，已有了下文。"));
        break;
    case 71:
        E.Title=TEXT("琉璃坊");
        E.Kind=TEXT("曲岸　·　水上连廊");
        E.Destination={6.903,-111.42,3.803};
        E.Lines={TEXT("沿东岸北行，找临水的三层楼。"),TEXT("绕到北侧走外梯，从二层转向河面。"),
            TEXT("在水窗边按 E，等河灯亮起。")};
        E.Trail={{16.38,-86.71},{16.38,-91.97},{15.471,-98.772},{15.52,-116.73},{10.55,-117.27},{11.799,-112.791},{6.903,-111.42}};
        E.bComplete=P.Eaves && P.Eaves->Visited.Contains(TEXT("Glazier"));
        break;
    case 72: case 73: case 74: case 75:
    {
        // All four addresses open through the same well. A fold-out plan
        // below the title carries their actual doors and the player's level.
        struct FTrade
        {
            const TCHAR* Name;
            const TCHAR* Visit;
            const TCHAR* Door;
            const TCHAR* Detail;
        };
        static constexpr FTrade Trades[]={
            {TEXT("素雪纸扎铺"),TEXT("NightHull"),TEXT("过东口，白灯笼下找素娘。"),TEXT("前堂后有糊作间，院内可上留样阁。")},
            {TEXT("九泉冥器铺"),TEXT("NightLink"),TEXT("到低街当中，穿铺面走到院里。"),TEXT("青面陶匠在归舟窗旁等人。")},
            {TEXT("万年棺材铺"),TEXT("NightPlan"),TEXT("往西上石级，罗木匠在厅后。"),TEXT("漆作东门通二层连廊，可走到留样阁。")},
            {TEXT("寄魂堂"),TEXT("NightWolf"),TEXT("从糊作间往里，过横巷到池边。"),TEXT("堂中守着一个戴狼面的人。")}
        };
        const auto& Trade=Trades[Page-72];
        E.Title=Trade.Name;
        E.Kind=TEXT("鬼市　·　白事巷");
        E.bComplete=P.Eaves && P.Eaves->Visited.Contains(Trade.Visit);
        E.Destination=River::Doorway::Well();
        E.Trail={{-153.,5.93},{-171.68,5.93},{-171.7,3.72}};
        E.Lines={River::Doorway::Under(V)?TEXT("两条街都能进，石阶接通高低处。"):
            TEXT("白塔背后借面入井，沿河走到底。"),Trade.Door,Trade.Detail};
        if(!P.Eaves)break;
        const int32 Returned=FRiverVigil::Count(*P.Eaves);
        if(Page==River::Doorway::Clay && Returned)
        {
            E.Lines[2]=Returned==7?TEXT("泥人都被领走了，七盏灯亮着。"):
                TEXT("窗前四盏灯，还有三个泥人。");
        }
        if(Page==River::Doorway::Pool && Returned)
        {
            E.bLetters=true;
            E.bComplete=true;
            E.Title=TEXT("寄魂堂后池");
            E.Lines[1]=TEXT("沈七走了。从堂西门去后池。");
            E.Lines[2]=TEXT("站到七盏纸莲前，按 E 读家书。");
        }
        break;
    }
    case 76: case 77: case 78: case 79:
    {
        struct FRoomPage { const TCHAR* Title;const TCHAR* Floor;const TCHAR* Meet;const TCHAR* A;const TCHAR* B;const TCHAR* C; };
        static constexpr FRoomPage Rooms[]={
            {TEXT("小春台"),TEXT("三层西阁"),TEXT("FeastSilkWelcome"),TEXT("沿东岸上三叠石阶，进丰乐楼。"),
             TEXT("登上三层，沿北廊绕回西边。"),TEXT("穿花屏听琵琶。想留宿，去对面绛绡院。")},
            {TEXT("百鸟朝春"),TEXT("二层歌舞场"),TEXT("FeastSpringBird"),TEXT("北梯上二楼，过彩门，循鼓声往东。"),
             TEXT("邀青鸾领舞，也可听流莺开场。"),TEXT("西北角的排场房里，燕双正试新袖。")},
            {TEXT("绛绡院"),TEXT("三层东南花楼"),TEXT("FeastRougeHost"),TEXT("上三层，沿南廊向东，过桥进院。"),
             TEXT("留宿先问柳妈妈，再同姑娘商量。"),TEXT("来路上，琥珀和温生正为一首词闹别扭。")},
            {TEXT("云津汤院"),TEXT("四层浴堂"),TEXT("FeastMistKeeper"),TEXT("由北梯登顶，找兰嫂领木屐和浴巾。"),
             TEXT("东侧热池有木阶，南廊另有花汤。"),TEXT("先试水温不收钱。出浴后去西边歇脚。")}
        };
        const auto& Room=Rooms[Page-River::Doorway::Music];
        E.Title=Room.Title;
        E.Kind=FString(TEXT("丰乐楼　·　"))+Room.Floor;
        E.Destination=River::Doorway::Target(Page);
        E.bComplete=P.Eaves && P.Eaves->Visited.Contains(Room.Meet);
        E.Lines={Room.A,Room.B,Room.C};
        TArray<FVector> Path;
        River::Doorway::Trace(Page,Path);
        for(const auto& At:Path)E.Trail.Add(FVector2D(At.X,At.Y));
        break;
    }
    case 60:case 61:case 62:case 63:case 64:case 65:case 66:case 67:
    {
        struct FAddress
        {
            const TCHAR* Name;
            const TCHAR* Where;
            FVector Door;
            int32 From,To;
            const TCHAR* First;
            const TCHAR* Second;
            const TCHAR* Third;
            const TCHAR* Met;
        };
        static const FAddress Sites[]={
            {TEXT("双汊埠"),TEXT("芦湾　·　水镇"),{53.95,152.48,0.},252,266,
             TEXT("沿汴河东岸往南，过堤门。"),TEXT("水分两汊，先过两座小桥，"),TEXT("再向东沿石板路去找连廊。"),TEXT("在埠头听过了水边人家的故事。")},
            {TEXT("长庆狮馆"),TEXT("芦湾　·　高桩醒狮"),{94.21,142.34,0.},267,268,
             TEXT("从双汊埠的连廊往东走。"),TEXT("过拱桥，循鼓声穿过红门。"),TEXT("桩场两头上楼，南廊能接鼓。"),TEXT("已和狮馆的人打过招呼。")},
            {TEXT("书肆街"),TEXT("书院　·　文房"),{-46.71,-84.2,.2},247,251,
             TEXT("从月轮塔往西，绕到南面。"),TEXT("顺着卖纸的摊子一直走。"),TEXT("摊后就是书院。"),TEXT("在书摊边和人攀谈过。")},
            {TEXT("汴梁酒家"),TEXT("东水门　·　临街酒肆"),{71.25,-11.32,.326},241,242,
             TEXT("从城门往东走，朝左看。"),TEXT("酒坛堆叠，灶上正热。"),TEXT("进门找葛大娘聊聊。"),TEXT("已进屋和人说过话。")},
            {TEXT("麦香汤饼"),TEXT("东水门　·　面馆"),{71.25,12.2,.326},243,244,
             TEXT("过了城门，沿大街往东。"),TEXT("酒家对面有家面馆。"),TEXT("看面案后谁在忙活。"),TEXT("已和面馆的人说过话。")},
            {TEXT("济生药铺"),TEXT("东水门　·　医药"),{88.,12.6,.326},245,246,
             TEXT("从面馆出来，往东过街角。"),TEXT("进药铺，绕过一排药柜。"),TEXT("问问掌柜和学徒。"),TEXT("已在药铺问过话。")},
            {TEXT("胡炉烤饼"),TEXT("书肆街　·　食肆"),{-63.1,-76.324,.198},269,270,
             TEXT("沿书摊向西走到补伞铺。"),TEXT("回头看，过槐树便是胡炉。"),TEXT("找苏麦娘，问问饼里放了什么。"),TEXT("麦香从胡炉一直飘到伞铺。")},
            {TEXT("槐下面馆"),TEXT("书肆街　·　面馆"),{-36.37,-70.95,.198},271,272,
             TEXT("从书摊往东走，过代书铺。"),TEXT("转身找蓝布棚子，面就晾在门边。"),TEXT("问问安三，谁最爱往面里添醋。"),TEXT("夫子点一碗面，要用半碗醋。")}
        };
        static_assert(60+UE_ARRAY_COUNT(Sites)==68 && ARiverRunner::ChartPages==River::Doorway::Bath+1);
        const auto& Spot=Sites[Page-60];
        E.Title=Spot.Name;E.Kind=Spot.Where;E.Destination=Spot.Door;
        E.bComplete=Cast && Cast->Greeted(Spot.From,Spot.To);
        E.Lines={Spot.First,Spot.Second,Spot.Third};
        if(Page==61 && Cast && Cast->KnowsTroupe())
            E.Lines.Insert(FString(TEXT("绢市来的口信")),0);
        if(Page==61)
        {
            E.bComplete=P.Eaves && P.Eaves->Journal.Satchel.Contains(TEXT("Overstep"));
            E.Lines.Add(E.bComplete?TEXT("行囊里收着两人一心狮。"):TEXT("在楼上看清两双鞋怎样落桩。"));
        }
        else if(E.bComplete)E.Lines.Add(Spot.Met);
        if(Page==60 || Page==61)
        {
            E.Trail={{17.3,127.},{17.3,145.},{17.3,157.},{17.3,163.89},{23.6,165.2},{34.64,164.51},{52.14,164.08},
                {52.36,163.4},{53.94,155.45},{53.95,152.48}};
            if(Page==61)E.Trail.Append({{63.95,152.74},{66.46,149.67},{69.6,146.8},{78.,146.7},{86.7,146.5},{94.05,146.},{94.21,142.34}});
        }
        if(Page==62)E.Trail={{-17.,-79.3},{-30.37,-81.},{-37.11,-81.17},{-46.71,-81.},{-46.71,-84.2}};
        if(Page==66)E.Trail={{-46.71,-81.},{-55.38,-81.},{-63.1,-81.},{-63.1,-76.324}};
        if(Page==67)E.Trail={{-46.71,-81.},{-36.37,-81.},{-36.37,-70.95}};
        if(Page>=63 && Page<=65)E.Trail={{64.3,0.},{Spot.Door.X,0.},{Spot.Door.X,Spot.Door.Y}};
        break;
    }
    default:
    {
        // The visit itself owns the coordinates. Moving a stall also moves its seal,
        // range readout, compass and prompt. Only literary directions live here.
        struct FLegend
        {
            const TCHAR* Tag;
            const TCHAR* Name;
            const TCHAR* Where;
            const TCHAR* First;
            const TCHAR* Second;
            const TCHAR* Third;
        };
        static const FLegend Tales[]={
            {TEXT("Reading"),TEXT("观澜阁"),TEXT("鸟瞰　·　汴水书院"),TEXT("从月轮塔往西进书院。"),TEXT("循书库西侧楼梯，到阁上。"),TEXT("凭栏向东，望见汴河。")},
            {TEXT("Willow"),TEXT("听风脊"),TEXT("鸟瞰　·　西市"),TEXT("从柳荫茶院向南。"),TEXT("攀上临水的青瓦房，"),TEXT("在脊上寻一只红穗风铃。")},
            {TEXT("Lecturer"),TEXT("夫子讲席"),TEXT("汴水书院"),TEXT("学舍往北，拾级入讲堂。"),TEXT("在讲席前向夫子请教，"),TEXT("一问一答，且听君言。")},
            {TEXT("Mirror"),TEXT("阿莲铜镜"),TEXT("东市　·　妆奁"),TEXT("东水门外，循商贩的叫卖声。"),TEXT("镜摊前站定，可描眉点花。"),TEXT("新妆在镜外也留得住。")},
            {TEXT("Eight"),TEXT("问卦摊"),TEXT("东市　·　市卜"),TEXT("过城门，循南侧摊棚。"),TEXT("摇签问个前程，"),TEXT("也可听周先生解卦。")},
            {TEXT("Oracle"),TEXT("天王殿"),TEXT("山寺　·　初入山门"),TEXT("栖云塔东，石阶通往西山。"),TEXT("四天王前，问知客僧借签。"),TEXT("听听过路人都许了什么愿。")},
            {TEXT("Casket"),TEXT("大雄宝殿"),TEXT("山寺　·　莲台"),TEXT("穿过天王殿，循北阶再上。"),TEXT("香烟绕过佛前的莲瓣，"),TEXT("不妨到佛后也看一看。")},
            {TEXT("Bronze"),TEXT("闻钟阁"),TEXT("山寺　·　西岭"),TEXT("云水寮往北，松荫尽处。"),TEXT("拉动撞木，扣钟一声，"),TEXT("或许山下也有人在听。")},
            {TEXT("Register"),TEXT("藏经楼"),TEXT("山寺　·　旧录"),TEXT("从大殿往北，沿石磴登临。"),TEXT("灯下有几页旧寺录，"),TEXT("夹着往年香客的姓名。")},
            {TEXT("Votive"),TEXT("结愿树"),TEXT("山寺　·　红绡"),TEXT("宝殿东侧，枝头红绡如火。"),TEXT("在树下打一个如意结，"),TEXT("留一桩心愿在风里。")},
            {TEXT("Tea"),TEXT("试泉亭"),TEXT("书院　·　品茗"),TEXT("书院南面，有一处小亭。"),TEXT("茶汤清浅，问学归来，"),TEXT("正好歇歇脚。")},
            {TEXT("Pilgrim"),TEXT("云水寮"),TEXT("山寺　·　行脚"),TEXT("离开天王殿，往西走。"),TEXT("典座袖间一缕异香，"),TEXT("且试辨一辨。")},
            {TEXT("Wheel"),TEXT("竹哨风轮"),TEXT("栖云塔下"),TEXT("顺茶行西去，路旁支着风轮。"),TEXT("轻拨竹哨，"),TEXT("山脚下也听得见风声。")},
            {TEXT("Glider"),TEXT("折纸姑娘"),TEXT("月轮塔下"),TEXT("问问往来塔前的姑娘。"),TEXT("她折过许多纸鹤，"),TEXT("可有一只飞进过书院？")},
            {TEXT("Tablet"),TEXT("守塔人"),TEXT("听潮塔下"),TEXT("沿南巷到塔前，"),TEXT("借一纸拓下窑铭，"),TEXT("去问问塔边的老人。")},
            {TEXT("Herbs"),TEXT("晒药人"),TEXT("西郊　·　药香"),TEXT("往栖云塔去，遇见晒药人。"),TEXT("竹筐里的药草，"),TEXT("正缺人捎上一程。")},
            {TEXT("Copy"),TEXT("芸窗"),TEXT("书院　·　临帖"),TEXT("穿过讲堂，到东面的学舍。"),TEXT("案上新添了墨，"),TEXT("研一研，读几行残卷。")},
            {TEXT("Glaze"),TEXT("杨记瓷摊"),TEXT("东城　·　窑师"),TEXT("油市向北进长巷。"),TEXT("找摊上那匹青釉小马，"),TEXT("听窑师说说它的来历。")},
            {TEXT("Cups"),TEXT("竹箸击瓯"),TEXT("东城　·　归马曲"),TEXT("杨记瓷摊往西。"),TEXT("三只瓷瓯，四声小曲。"),TEXT("且凭一双耳朵试试。")},
            {TEXT("Carousel"),TEXT("檐下走马灯"),TEXT("东城　·　灯影"),TEXT("北墙向东走到长巷尽头。"),TEXT("等你敲完《归马》，"),TEXT("灯影里还会多些什么？")},
            {TEXT("Windpost"),TEXT("望禾台"),TEXT("鸟瞰　·　北郭"),TEXT("过苇桥，沿西岸往北出小门。"),TEXT("循水车声到田头，"),TEXT("从木梯折上高台。")},
            {TEXT("Heronpost"),TEXT("候潮台"),TEXT("鸟瞰　·　芦湾"),TEXT("从虹桥东岸沿汴河南去。"),TEXT("穿过堤门，过了渔棚，"),TEXT("往左找临水的木梯。")},
            {TEXT("Turnspit"),TEXT("北郭水车"),TEXT("农事　·　引水"),TEXT("望禾台下，回到西岸木埠。"),TEXT("压下三回木柄，"),TEXT("让河水越过麦地的田埂。")},
            {TEXT("Castnet"),TEXT("芦湾渔罾"),TEXT("渔家　·　起罾"),TEXT("候潮台西南，东岸的挑篙下。"),TEXT("提网前先问补网婆婆，"),TEXT("看住那两枚红浮子。")},
            {TEXT("Minnow"),TEXT("晒网棚"),TEXT("芦湾　·　竹鱼"),TEXT("沿粗缆往回走，到了草屋下。"),TEXT("阿沅丢了一尾会叫的鱼，"),TEXT("也许它还在罾底。")},
            {TEXT("Silkworm"),TEXT("桑坞"),TEXT("田家　·　缫丝"),TEXT("望禾台往西，循畦间的土路上坡。"),TEXT("过一对挑灯，找开着的凉棚。"),TEXT("丝线拉直时，换手缓一缓。")},
            {TEXT("Bamboo"),TEXT("听竹涧"),TEXT("山谷　·　辨音"),TEXT("从芦湾西岸往南，到长篱尽头。"),TEXT("西行过山口，循鸟鸣声进竹林。"),TEXT("试吹三管，寻那只归鸟。")},
            {TEXT("Pitchpot"),TEXT("草市"),TEXT("百戏　·　投壶"),TEXT("北郭东岸，出村后折向东。"),TEXT("穿过两片花田，循彩旗找铜壶。"),TEXT("看准壶口，等手稳了再投。")},
            {TEXT("SpringKite"),TEXT("燕尾坡"),TEXT("芦湾　·　放纸鸢"),TEXT("从候潮台出发，顺东岸一直往南。"),TEXT("绕到青麻田尽头，往东看。"),TEXT("高竿上挂着两只沙燕。")},
            {TEXT("Rill"),TEXT("曲水席"),TEXT("汴水书院　·　联句"),TEXT("循着双鹭屏前的水声，"),TEXT("找到渠首温酒的炉子。"),TEXT("学子们在下游等一句好诗。")},
            {TEXT("Exchange"),TEXT("高行商"),TEXT("油行巷　·　行商"),TEXT("到油行巷寻卖衣裳的挑担人。"),TEXT("身上没带够钱，"),TEXT("不妨先在别处逛逛。")},
            {TEXT("SeekSplice"),TEXT("水月窟"),TEXT("山寺　·　画壁"),TEXT("从闻钟阁往西走。"),TEXT("石阶尽处，窟中人听着水声。"),TEXT("壁画上有两股缆绳。")}
        };
        static_assert(28+UE_ARRAY_COUNT(Tales)==60);
        E.bActive=false;
        if(!P.Eaves || Page<28 || Page>=60)break;
        const auto& L=Tales[Page-28];
        E.Title=L.Name;E.Kind=L.Where;
        const auto* S=P.Eaves->Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==L.Tag;});
        if(!S)break;
        E.Destination=S->Mark*.01;
        E.bActive=true;
        E.bComplete=Page==28?P.Eaves->bBench:Page==29?P.Eaves->bWillow:
            Page==48?P.Eaves->bUpstream:Page==49?P.Eaves->bFisheries:P.Eaves->Visited.Contains(L.Tag);
        E.Lines={L.First,L.Second,L.Third,S->Call.Len()?FString(TEXT("按 E "))+S->Call+TEXT("。"):FString()};
        const auto& Journal=P.Eaves->Journal;
        if(S->Tag==TEXT("Rill"))
        {
            const int32 Poems=FPlatformMath::CountBits64(uint64(Journal.Verses));
            E.bComplete=Poems==9;
            if(Poems)E.Lines={E.bComplete?FString(TEXT("一渠曲水，题成九首。")):FString(TEXT("同一席上，还能题出别的诗。")),TEXT("行囊里翻看照影羽觞。"),
                FString::Printf(TEXT("杯中得诗　%d ／ 9"),Poems)};
        }
        if(S->Tag==TEXT("Exchange"))
        {
            int32 Left=0;
            for(const auto& A:Journal.Ware)if(A.Price>0 && !Journal.Satchel.Contains(A.Key))++Left;
            E.bComplete=!Left;
            E.Lines.Last()=Left?FString::Printf(TEXT("待售　%d 件　　钱囊　%d 文"),Left,Journal.Change):
                FString(TEXT("一担空空，歇脚喝茶。"));
        }
        if(S->Tag==TEXT("SeekSplice"))
        {
            // Keep the cave address even after the witness leaves or
            // someone picks up the object. Never direct E to a lost prop.
            E.bComplete=Journal.Satchel.Contains(TEXT("Splice"));
            E.Lines.Last()=E.bComplete?TEXT("按 N 重读《泥中有耳》。"):TEXT("灯下留着一段旧索。");
        }
        const auto& Gear=P.Eaves->Harvest;
        if(Page==50)E.bComplete=Gear.Watered;
        if(Page==51)E.bComplete=Gear.Released;
        if(Page==52)E.bComplete=Gear.Returned;
        if(Page>=53 && Page<53+FRiverSpring::Count)
        {
            E.bComplete=P.Eaves->Spring.Won[Page-53];
            if(E.bComplete)switch(Page-53)
            {
                case FRiverSpring::Reel:E.Lines={TEXT("三匝合成一股细丝。"),TEXT("到燕尾坡，给纸鸢添一对长穗。")};break;
                case FRiverSpring::Pipes:E.Lines={TEXT("三声归林。"),TEXT("把竹哨系在燕背上，听风替你吹。")};break;
                case FRiverSpring::Pitch:E.Lines={TEXT("铜壶一响，矢已入腹。"),TEXT("把赢来的金箔贴在纸鸢上。")};break;
                case FRiverSpring::Kite:E.Lines={TEXT("燕子上青云。"),TEXT("得了新物件，随时回来再试。")};break;
            }
        }
        if(Page==50 && Gear.Watered)E.Lines={TEXT("水过短桥，麦根已润。"),TEXT("田边的农人还在等你。")};
        if(Page==51 && Gear.Released && Gear.Report<2)
            E.Lines={TEXT("小鱼回了汴河。"),TEXT("下次记得看看网眼里，"),TEXT("还有没有一尾竹鱼。")};
        if((Page==51 || Page==52) && Gear.Report==2)
            E.Lines={TEXT("竹鱼藏着一枚小哨。"),TEXT("循东岸往北，到晒网棚。"),TEXT("按 E 把它还给阿沅。")};
        if((Page==51 || Page==52) && Gear.Returned)
            E.Lines={TEXT("三声清哨，渔舟认岸。"),TEXT("竹鱼回到了阿沅手里。")};
        break;
    }
    }
    return E;
}
