#include "RiverAtlas.h"
#include "RiverSpire.h"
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
        E.Lines={TEXT("两岸各有两处石阶，"),TEXT("下到水边，按 E 点灯，"),TEXT("轻轻推入河心。"),
                 E.bComplete?TEXT("在灯阶按 E 可再看鹤归。"):TEXT("待四灯齐，白鹤自来。"),E.bComplete?TEXT("四盏河灯已随波而去。"):FString(TEXT("下一处　　"))+Next};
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
        E.bComplete=P.bSurveyed && P.bDove;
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
        E.bComplete=P.Lookout && P.Lookout->Descents>0;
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
        E.Kind=TEXT("陶市灯会");
        E.Title=TEXT("鳌山灯市");
        E.bActive=P.Mountain && P.Mountain->bBuilt;
        E.bComplete=P.Mountain && P.Mountain->Shows>0;
        E.Destination=FVector(113.825,36.,0.);
        E.Trail={{-31.,-1.5},{-16.25,-1.5},{16.,-1.5},{20.,-2.85},{47.,-2.85},{55.,0.},
                 {95.5,0.},{95.5,18.19},{102.516,18.19},{102.516,36.},{113.825,36.}};
        E.Lines={TEXT("穿过东水门，"),TEXT("在绢市往南拐。"),
            TEXT("走到两方荷池中间，"),TEXT("或到楼上绞车旁，按 E 开灯。"),
            E.bComplete?TEXT("六匹走马掠过瓦顶。"):TEXT("按空格可边走边看。")};
        break;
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
    {
        const int32 I=Page-River::SutraPage;
        const auto& C=River::Courts[I];
        E.Title=River::CourtName(I);
        E.Kind=I==0?TEXT("苇桥以北"):I==1?TEXT("作坊南巷"):TEXT("茶行以西");
        E.bComplete=P.Votive && P.Votive->Has(I);
        E.Destination=C.World(561.,0.,River::GalleryZ)*.01;
        const auto Gate=C.World(C.Length,C.Offset)*.01;
        if(I==0)E.Trail={{-31.,-1.5},{-20.5,-5.},{-18.5,-6.17},{-16.,-29.67},{-17.17,-54.5}};
        else if(I==1)E.Trail={{-31.,-1.5},{-18.36,-.67},{18.5,0.},{44.,-3.17},{63.33,4.33},
            {63.,6.17},{62.67,6.67},{62.83,9.33},{65.5,19.83},{66.83,36.5},{64.83,64.17},{99.5,68.33}};
        else E.Trail={{-31.,-1.5},{-48.17,-3.33},{-52.83,-11.17}};
        E.Trail.Add(FVector2D(Gate));
        E.Trail.Add(FVector2D(C.World(1620.,0.))*.01);
        E.Trail.Add(FVector2D(E.Destination));
        E.Lines={I==0?TEXT("苇桥西去，过桑畦向北。"):I==1?TEXT("穿城门，沿东墙下的长巷往南。"):TEXT("茶行尽头，绕到铺子背后。"),
                 TEXT("跨过山门，拾级入塔。"),TEXT("佛龛左后方有木梯，"),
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
    default:E.bActive=false;break;
    }
    return E;
}
