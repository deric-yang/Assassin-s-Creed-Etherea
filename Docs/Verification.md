# 《汴水听澜》试玩复核

这里记录 Windows 开发版能重走的路线，操作说明见[游览小引](Walk.txt)。画面、动作测量与运行速度分开看。固定时间步 60 赫兹表示每个模拟步长是 1/60 秒。评估实际帧率时关闭固定时间步。

## 丰乐楼的三种夜生活

供游玩的说明放在[楼上的人和事](Design/Fengle.md)。[随包图册](Fengle.html)分四页，平面图上的红印取自引擎里的地点。图中有为检查房间和手势另找的机位。原图所在的测试和取景名、原图与随包文件的 SHA-256 都可在 `Views/Loft/Lines.js` 核对。正式图册没有使用编辑器校样。

下表来自 Eaves231 的 Windows 开发包，使用显卡离屏渲染，1920×1080，模拟步长 1/24 秒。编号 23102 的 15 次运行记录了 1,762 步、343 张画面、203 次台词核对和 2,103 次主体检查，未报告主体缺失、阻塞或重置。单独检查近景时会直接设定机位或人物起点。连续行走次数另列。

|检查|实测范围|
|---|---|
|Welcome|从正式片头到夜游正门，分别问四条路，开图取消一次，再走到柳妈妈面前。全程 121.97 米，零放置，检查十次箭头状态。未代开地图云雾。|
|Meander|起点放在河岸。其后实走 777.44 米，112 段步行，16 位新角色各说一句，再回一楼。|
|Guided、Screens|在单独的测试进度里检查开雾前后和四页楼内平面图。Guided 起点放置一次，实走 201.81 米。|
|Chambers、Baths|分别看合舞、鼓课、试袖、两间厢房、两种汤浴和添水。检查 56 处演出时点及八次收场，核对付钱、时间、垂帐、换装和水汽。|
|Ledger|380 步，74 次答话，九次钱数检查。两间屋分别婉拒、确认、再来，谢礼只能领一次，余钱用尽后不能继续消费。临时账本核对旧格式、合法进度和八种无效值。|
|Poetry、Rhythm|两段开场念白共十二处时点，核对朗读人、语音与画面旁逐列出现的词句。跟鼓一次中五下，一次只中一下，重复按键不能改写同一拍。|
|Laundry|实走 80.98 米，柜上借还浴衣、沿阶进出热池、离开自动换回旧衣。核对六次衣物状态。|
|Players、Reverse、Roll、Salon|白天与傍晚分别从两头检查 16 位新角色的说话、服装和道具。西阁另外检查原有十人的乐器、执壶、杯盏和座位。|
|Inspectvenue|七处人物放置，36 幅环境图。核对青帘、排场房、房牌、候客榻、月洞床、铜釜、汤池和衣架。|

Roll 在 16 位新人物身上采到 4,336 帧。比较导入后的动作与制作轨迹，六个关节里最大的偏差为 0.518 毫米，出现在燕双的左手。十四人的手掌标记最大偏差为 0.324 毫米，出现在陶青的左手。这个量反映了导入、缩放和绑定误差，不能判断袖边是否偶尔相交或每个指节是否自然。另查看过接鼓、掬水、候客和关帐前后的实机画面。开场词是有录音的念白，配乐沿用原来的乐声，鼓点和喝彩在运行时触发。

第二组 23103 从同一笔钱和同一首词检查前后照应。与 Ledger 顺序相反，Authorship 先听琥珀，再听温生。确认署名、还没回话时，楼下仍只有原来的一首。回去见过琥珀后才有新词，再说一次不重发谢礼。Nightout 在真正的夜游起点从片头开始，不预开雾、不放置主角、不安排定点相机。走了 109 段共 675.77 米，核对 44 次答话和六次钱数。四文起步，重鼓全中，帮琥珀得两文，婉拒一次，留宿花两文，花汤一文。天亮重新下楼，衣物复原，能听见《水灯》，回一楼余三文。两次合计 453 步。这些路线由输入脚本驱动。

```powershell
./Tools/check_fengle.ps1 -Name Eaves231 -Width 1920 -Hz 24 -Include Welcome,Inspectvenue,Chambers,Baths,Rhythm,Poetry,Ledger,Screens,Guided,Laundry,Meander,Reverse,Roll
./Tools/check_fengle.ps1 -Name Eaves231 -Width 1920 -Hz 24 -Include Players -Day
./Tools/boatwalk.ps1 -Name Eaves231 -Include Salon -Render -Hz 24
./Tools/check_fengle.ps1 -Name Eaves231 -Width 1920 -Hz 24 -Include Nightout,Authorship
./Local/py/Scripts/python.exe Tools/fengle_guide.py Distribution/Eaves231/Windows --check
```

### 从压缩包核对试玩入口

这两次进入都用测试旧档，不打开任何玩家目录。第一趟执行解压出的夜游指令，测试副本另加等待退出、独立目录、离屏渲染、日志和自动退出参数。第二趟在相同的独立目录直接启动普通版。另以不绘图的方式核对旧存档携带的故事、藏品、回信和拓印。以下命令假定已有 Windows 打包目录与压缩包。每次用新的标签。

```powershell
$tag = 'Visit' + (Get-Date -Format yyyyMMddHHmmss)
./Local/py/Scripts/python.exe Tools/test_portable.py Eaves231 --temp --tag $tag
./Local/py/Scripts/python.exe Tools/test_fengle_entry.py Eaves231 $tag
./Local/py/Scripts/python.exe Tools/test_continuity.py Eaves231
```


本次解压出的 99 个文件与打包目录逐个匹配。普通版在空档完成片头和书院对话，还从独立测试目录打开过一次没有探针的入口。夜游和回程共享同一份旧版本样档，里面有三幅拓印。夜游显示零幅，退出后四个进度文件的 SHA-256 和修改时间都未变。普通入口重开显示三幅。另一次旧档读取保留了四封来信及四封回信、37 件物品和 21 条结局记录。

本轮游戏压缩包大小为 3,591,202,440 字节，SHA-256 为 `f3558ce2ef5223f92ebe9015f6b9cc79635b5707b93630de7e836387b9f43631`。重新打包的时间戳可能不同，请以同一目录的 `.sha256` 为准。

### 从楼外和楼里检查眺望

先在开着片头和常规着色器预备的版本用 Distance 取 16 个远景。自动测量七个位置的檐下区域，另抽看白塔、城门、转弯和折返的远景。再直接从两处眺望点的正向和斜向起步，分别跑八种进入、返回或中途离开的情况。这里对比的是实际相机和建筑几何。直入机位的测试跳过片头，遇到着色器尚未就绪会等待，不能据此判断正常开场的加载速度。

|固定步长 1/30 秒，1600×900|取样帧|截图|最大秒速（米）|最大角速度（度/秒）|
|---|---:|---:|---:|---:|
|丰乐楼|3,227|159|4.921|35.311|
|丰乐楼斜向|3,217|162|4.921|39.673|
|绮霞台|3,400|165|5.094|37.867|
|绮霞台斜向|3,384|167|5.094|40.799|

23107 四次共 13,228 帧，未测到穿过楼体、近裁相交、正前方遮挡或上下翻转。653 次主体检查无缺失。直接定位的镜头测试不能和初次片头混用。23106 带片头启动后，直入脚本第 0.7 秒就尝试了交互，第 1.17 秒报告没有进入眺望。保留这次失败，另用完整的 Panorama 路线检查片头后的第一次解锁。

```powershell
./Tools/boatwalk.ps1 -Name Eaves231 -Include Distance -Render -Hz 24
$tag = Get-Date -Format yyyyMMddHHmmss
foreach ($site in 'LanternSea','LanternSeaOblique','Gilded','GildedOblique') {
    $probe = "heronEavesBalcony${site}Stills$tag"
    ./Tools/test_game.ps1 -Name Eaves231 -Probe $probe -Quiet -Width 1600 -Height 900 -Hz 30 -Options '-CoreLimit=6 -RiverFoley'
    ./Local/py/Scripts/python.exe Tools/lookout_lens.py --installed Eaves231 $probe --check
}
./Tools/check_fengle.ps1 -Name Eaves231 -Include Panorama -Width 1920 -Hz 30
```

Panorama23108 从夜游片头进入，步行到二楼正台、四楼临河栏杆。首次眺望后打开了舆图。为看清左右散开的顺序，23109 增补了镜头回到肩后至散雾结束之间的取样。在同一趟行走中看到白塔，两盏青灯，自动展开的图，逐渐显露的楼身及地点，最后标记四层汤院并走到兰嫂面前。74 个指令，31 段步行，222.77 米，23 幅画面，无预设起点、开雾指令或自动开图前的手动地图按键。

### 旧宴席与新楼层

23104 的六条路线从原入口走到原宴席，又从另一头返回，另查了夜灯、台词、乐席和楼层图。两条行走路线加起来走了 1,554.33 米，各有 73 段步行。六次共 478 个指令，111 张截图，无阻挡、重置和主体遗漏。旧图的折叠及导路检查覆盖 8 次房间切换和 446 次路标检查。

```powershell
./Tools/boatwalk.ps1 -Name Eaves231 -Render -Hz 24 -Include Banquet,BanquetBack,HighLamps,Song,Silk,Folded
```

**宴席计数。** 试玩包里 Toast23104 的自检在第三步失败。它把在鬼市演出的阿晚也算进酒楼席间的 133 人，实际报了 134。核对 `Diners.json` 后，席间有 67 人交谈、54 人举杯、6 人托盘、5 人抚弦、1 人执扇。修正的是开发测试中的归属判断，人数要求仍是 133，表演和器物不变。打包后才改动这一处，随包的旧自检仍会多算一人，游玩入口不会执行这项检查。

更新代码后，以编辑器的独立游戏模式重跑 Toast23110。133 人计数通过，机位附近最多 101 人、38 人举杯、6 人托盘、6 人持扇或抚弦。核对 660 次杯、91 次盘和 44 次扇的握点，托盘最大倾角 1.72 度，另抽看杯沿、双手和筝弦。共有 31 张截图，未报告主体缺失。

在独立的测试目录中只换用新编译的 Windows 游戏程序，另 98 个文件与试玩包逐个校验一致。Toast23116 顺利跑完 41 步，72 次主体检查无遗漏，人数和场内峰值与上面一致。记录了 616 次杯、91 次盘和 44 次扇。握点只在对应道具最近被渲染时采集，所以两个版本杯的样本数有差别。

```powershell
./Tools/build.ps1
./Tools/boatwalk.ps1 -Render -Hz 24 -Include Toast
```

### 逐帧看酒楼

同一台 Windows 11 笔记本，i7-10870H，RTX 3070 Laptop，Development，DX12 SM6，离屏 1920×1080，游戏进程限六核。保留片头，关闭垂直同步、固定步长和截图回读。读游戏线程上相邻两次采样的实际间隔，统计从第一条操作开始的区间。帧率按帧数除以总时长计算。P95 表示每 100 个间隔中约有 95 个不超过这一数值，单位毫秒。它包含游戏、渲染等待和系统调度等时间，不能单凭这一项推断显卡用时。

以下五对路线核对了机器、光照选项和整份行走指令。每版每条各跑一趟，时间分开，温度和缓存状态可能不同。这次没有看到持续降速。新楼层的完整动线另列，不与旧楼做数值比较。

|旧路线|Eaves230 平均帧率|Eaves231 平均帧率|旧版 P95|新版 P95|新版最长间隔|
|---|---:|---:|---:|---:|---:|
|Banquet|52.82|54.48|23.51|22.73|46.52|
|Listening|55.66|58.79|23.46|22.48|51.90|
|Bowls|53.90|54.63|23.56|22.44|42.97|
|Pale|56.96|60.27|22.87|21.61|66.61|
|Salon|56.58|58.04|22.23|21.34|34.92|

Meander23113 从河岸到四楼再下楼，112 段步行，实走 777.96 米，与 16 位新演员各说一次话。17,419 次采样，平均 54.90 帧，P95 为 22.78 毫秒，P99 为 25.28 毫秒。超过 33.33 毫秒的有 14 次，最长 42.31 毫秒，发生在从大堂往二层走时。下表按下一条操作的编号分段，各处的进出和换层也计在内。不要用这组读数来估算纯室内某一个物件的开销。

|路段|采样数|平均帧率|P95|超过 33.33 毫秒|
|---|---:|---:|---:|---:|
|河岸、大堂、上二层|3075|56.28|22.17|3|
|排场房、正台、回廊|4344|53.07|23.12|5|
|署名与倒酒的雅座|826|56.17|22.89|1|
|绛绡院、候榻、厢房|3222|57.97|21.51|1|
|汤院衣柜、铜釜、柜台|1751|56.37|22.60|0|
|从池阶入水至回廊|1516|54.31|23.31|2|
|栏杆边折返、下楼至宴席|2685|52.09|23.63|2|

在同一机器重测时先在旧包和新包各跑前两组路线，用不同编号保留记录，然后把编号传给 `fengle_pace.py`。下面的对照命令读取本次记录。实测加 `-Timing`，不要同时指定 `-Hz`。

```powershell
./Tools/boatwalk.ps1 -Name Eaves231 -Include Banquet,Listening,Bowls -Timing -Tag 23111
./Tools/boatwalk.ps1 -Name Eaves231 -Include Pale,Salon -Timing -Tag 23112
./Tools/check_fengle.ps1 -Name Eaves231 -Include Meander -Timing -Width 1920 -Tag 23113
./Local/py/Scripts/python.exe Tools/fengle_pace.py Eaves231 23111 23112 --before Eaves230 23011 23012 --meander 23113
```

## 白事巷与丰乐楼

[游览小引](Walk.txt)写了入口。这一节记录重走方法和判据。[白事巷的院落](Design/WhiteAlley.md)标出两侧来路、上街与下街、将来可用的证人位置。

```powershell
./Tools/boatwalk.ps1 -Name InkEaves -Include Distance -Render -Hz 20
./Tools/boatwalk.ps1 -Name InkEaves -Include Salon,Silk -Render -Hz 30
./Tools/boatwalk.ps1 -Name InkEaves -Include Aperture,Pale,Antler,Archive -Render -Hz 24
./Tools/boatwalk.ps1 -Name InkEaves -Include Workrooms,Workshop,Family,Echo,Wake -Render -Hz 24
./Tools/boatwalk.ps1 -Name InkEaves -Include Folded,Yards,YardsBack -Render -Hz 24
./Tools/boatwalk.ps1 -Name InkEaves -Include Banquet,Bowls,Listening -Timing
```

每一项都从单独的进程起步。记录在 `QA/Standalone/InkEaves/Saved/Checks` 下。按实际包名替换 InkEaves。只跑一个项目时可用 `-Include` 选它，若要重复使用，换一个数字标签。固定帧率的路线用来对照动作和图像。测实时帧时保留片头，用 `-Timing` 关闭截屏和固定步长，读 `Pace.json`。

|地点|特别留意|
|---|---|
|丰乐楼远景|从白塔、寺院、东水门、绮霞台和南侧高处连切十六个机位。旧版可见孤立的屋面和灯笼，下方透出整片浓雾。看 `WhiteCrop`、`Above` 和 `Back`。打开地图前首次进场、离开井下回到高处也要看。|
|三层西阁|从楼梯口穿花屏，看看两位舞者各自收袖的时间。复看弹弦、茶壶、酒杯、折扇、并坐时的视线和席间距离。[手位复核](../Tools/silk_contact.py)按骨骼与器物局部坐标量手腕和握持点，手指和薄纱边缘须再看图。|
|借面井与石桥|从地面一直走下去，戴面具后沿水看崖侧的白塔，再回到有守卫的路口。光束随时辰变化。抬头要有石壁、天光、松枝和塔身。|
|白事巷|穿白灯笼下的门，穿过三座作坊院，从后阶绕回。再单走一遍柏木行的前后两道阶梯。留样阁复走必须验证走过后纸人才转身。|
|作坊声响|逐处听纸料、陶器、木器和箱盖。中途进地图，留意作坊声是否停止。地图收起后回到摊前再听。|
|七封信|做决定之前先到后池。从三家铺子听完不同的证言，分两次独立游历完成两种结局。分别重读柜上七封信，核对灯数与本地存取后的后续。|
|两张小图|未开雾时，点选和翻页都应受限。开雾后选屋，经过前门、二楼木廊和后阶时，留意路线、现身楼层和印记是否一起变化。|

### Eaves227 实机记录

以下来自工作机上的 Windows 开发版分发目录。使用独立进度，DX12，限定六核。括号中的数字是本次检查标签。只测量表中列出的路径。

- **远景**　白天 1600 × 900，20 Hz。`Distance22713` 在片头退尽后录下 16 个视角，7 个可量取位置的亮度差为 −6.7 至 +0.3。已看完整取景，寺院机位会看到近景屋檐，西侧会遇上塔刹。加载记录显示 47 批外壳、45 种网格先就绪。室内陈设仍可分批进场。
- **眺望**　`Gilded22715`、`LanternSea22716` 各走 8 种情形。正门另用 1920 × 1080、30 Hz 的 `heronEavesBalconyGateTurnMouseKeysStills22710`。5 段完整环绕各走满一周，3 段中途退出。8,017 帧中没有倒转、近距侵入或遮断，最高角速度约 33.8 度每秒。
- **小春台**　`Salon22702`、`Silk22702` 在 30 Hz 下复看衣袖、奉茶、斟酒、双人舞、折扇、倚坐、吹管和琵琶。十人手腕轨迹与烘焙样本差值均在 0.01 厘米内。五件手持物，九套纱衣。晚间走过 30 段，10 段对白和人物一一对应。数值描述播放一致性，指尖、表情和服饰另看实机。
- **借面井和白事巷**　`Aperture22703` 查门槛、远塔和天光。`Pale22717` 从井口往返约 805 米，111 步指令，66 段步行。黑甲、面具与门扇同看。`Archive22707` 复走留样阁，检查九次纸人朝向。`Workrooms22708` 看到四组作坊声音轮换。舆图停留约 23 秒，没有再触发这四种新声响。
- **空棺过水**　`Family22708` 先读信。`Workshop22708` 复查证人手中的物证。`Echo22709` 和 `Wake22709` 分别匹配 30 和 21 段对白，各查过两次归舟窗、三次存取结果、九次读信状态。回访后分别有四户和七户得到消息。
- **舆图**　`Folded22703` 检过八次局部图，走了约 336 米。`heronEavesChartWayfareKeysHUD22704` 逐处开启 12 区，往返时看到了行旅画与到达画面。使用单独进程，约 314 秒模拟时间。
- **支线通路**　`Yards22718`、`YardsBack22718` 各用 83 个落脚点，连接相邻实测脚点的折线约 827 米，经过 [42 个室内门洞和两处入口](Design/Passages.svg)。这里每趟只在借面后调到街口一次。东墙、木行背面和西门外有多处路面很难看清。折线只能定位通过的门，不能代表角色的每一帧。

记录两次测试本身的问题。首次 `Distance22701` 关闭片头又不等渲染管线，九次取样未检测到主角。`Distance22712` 保留片头，第一张却拍到了封面。延长首段等待并在脚本中检查第一帧的先后关系后，`22713` 的 33 次主角检查均有显示。两个高台的固定机位检查若加 `-RiverTitles`，脚本会在片头期间发出按键，首次操作被用来提前入城。两组分别在 `22705`、`22706` 中止。高台定点复测使用其默认起步方式。带片头的正常入城、跳车和地图传送另跑。

### Eaves228　井口、后巷和三种灯

工作机用编辑器的游戏进程复核，固定步长 24 Hz。Eaves227 的分发文件和旧截图保留作比较。上个版本另从有空格的中文路径解包验证，普通入口以独立目录启动，旧存档复核到四处灯笺和回音、37 件物品、21 项结局状态。没有覆盖玩家的存档。

- `Entry22801` 从石阶上方望向南端，能看见坡面从墙中穿出、下沿悬空。按既有两层坡面边缘的采样高度补上断面，在旧石阶上盖的内端摆还名龛。`Entry22802` 还露着截断的栏杆，一处回望被松枝挡住。`Entry22804` 的 35 个动作含井口借面、下到转弯处、原路上来、离井后自动还面。七段步行约 72.5 米，另看了 22 个画面。龛在坡顶，近摄用的是观察镜头。敞口石阶上能看见龛和挂着白狐面的中柱。
- `Hinge22802` 进井前试走一次无面阻挡，借面后在井口转了 24 个角度。`Guides22802` 夜里看三种灯，从东面探到木行和西门，约 277 米。复看灯脚的衔接、鸮额和鼠眼的亮度，保留原有 32 盏局部光源的上限。原始三盏灯与两尊石兽的生成记录见[器物出处](Design/Credits229.md)。
- `Yards22802` 和 `YardsBack22802` 分别行进 846.62 和 846.35 米。按实测脚点连线分别为 827.19 和 826.93 米，门、街口和层高均通过核对。逆向路线也用另一套步点取景。正向 21 个门口画面中，同旧版相比，第 12、16、36 号画面两侧低亮度采样占比分别从 81%、91%、95% 降到 2%、不足 1%、3%。这是角色两侧的画面样本，里边也有衣服和墙。没有测照度或通行成功率。
- [亮度读数](../Tools/guide_measure.py)取画面纵向 58% 至 86.5% 之间、横向 5% 至 29.6% 与 63% 至 92.3% 两块区域，统计灰度不大于 8 的像素。另复测白塔在月桥、楼栏等处的可见线，54 条中 31 条畅通。余下是既有屋檐和山壁的遮挡，四个观塔位置各保留至少六层。几何检测使用制作端的原始数据，仍须看游戏中实际的天光、雾和远景切换。

### 白事巷与图录复查

Eaves229 的 `Entry22927`、`Hinge22927` 和 `Guides22927` 分别拍下 22、31、21 张图。复看借面柜、南侧坡面、进井与归还面具、东面窄巷和西墙。对照走完院落的 `Yards22918` 和 `YardsBack22918`，两趟记录 846.62 米、846.35 米。复查 21 张正向、23 张反向的门口画面，原先暗区较大的正向第 12、16、36 张降到 1.9%、0.0%、2.7%。反向过第 12 道门时由 19.9% 升到 25.9%，需和角色转身、门前的近景一起看。两向没有一张取样区过半低于阈值。

`Distance22912` 在固定步长下片头尚未退尽，开头五幅截到了片头。此次作废。改为先检查片头记录，再测楼身亮度。`Distance22913` 的 16 个机位按次序到齐，7 次差值在 −6.7 至 +0.3。已复看首尾、三层、楼间回廊和隔河远望。对照页使用后一次的原图。

[实机图录工具](../Tools/lantern_album.py)只收有图形输出、报告通过、宽高为 16 比 9 的原始截屏。Eaves229 初版 45 页含 8 处拖动对照。首次制作和重新打包各需保留原始实机目录。《灯下行记》有五卷。按 M 打开[院落图](Design/Passages.svg)，按键盘或点房名可去相应页面。图中给今后写支线的人留出了两层门口的尺寸与高程。

### 灯下的两处望点

早期[镜头检查](../Tools/lookout_lens.py)只对照了书楼的几何。补入灯市、丰乐楼和悬灯的摆放与三角面后，复算 `LanternSeaMouseKeysStills22906` 发现 5 个穿入青灯的采样段、15 次近裁检查异常和 5 次正前方遮挡，几项有重合。丰乐楼回落时最高每秒 9.443 米，绮霞台最高 11.452 米。修正见[两灯之间的机位](../Source/Bianjing/RiverBalcony.h)。青灯和栏杆位置未改。靠近挑台时收窄镜头横向活动范围，越过灯架便恢复正常。转向所需时间跟起始朝向和俯仰角有关，及早收镜也能更快回到肩后。

编辑器 `-game` 首次 24 赫兹在挑台加载阶段未通过，在拍摄前就停止了。另以 40 赫兹、1408 × 792 逐条重走。每处各试通常起点与偏离起点的斜向观察，各 8 种朝向含 3 次提前收镜。四条路线 `230B` 共 17,638 次采样。最高每秒 5.094 米、40.801°，没有检出穿面、近裁九线相交、前方 75 厘米遮挡或倒置。以相邻位置和视线量测，未涵盖所有自由视角。工具检查上限仍为每秒 5.7 米和 43°。

另有一次和楼体无关的失配。绮云对面原来的客人有举杯动作，却缺同一套闭合指节和面部控制，五次试走记录了 `SK_SilkDyer Part`。该席改用已有的 Matron 持杯版本。重出座次时，仅第 248 人的模型改变。现在 `./Local/py/Scripts/python.exe Tools/wine_party.py --check` 对照 265 人的座次，查 63 位举杯者和 1 位执扇者的 11 组模型、动作与握持资料。编辑器、独立试玩的检查脚本也会报出缺失的握持、表情和手持器物。此项只证明所列资源可用，近景仍需看图。

### Windows 试玩包里的环望和行旅

Eaves230 在 DX12 下跑，关闭垂直同步。以下是固定步长的实机采样。速度取相邻两帧之差，表中前四次为 1600 × 900，东门楼为 1920 × 1080。镜头接触检查看 [lookout_lens.py](../Tools/lookout_lens.py)。

|地点和路线尾码|模拟 Hz|帧数|最快平移（米/秒）|最快转向（度/秒）|
|---|---:|---:|---:|---:|
|绮霞台 GildedMouseKeysStills23005|24|2,728|5.094|37.865|
|丰乐楼 LanternSeaMouseKeysStills23006|24|2,586|4.921|35.314|
|绮霞台 GildedObliqueStills23014|30|3,384|5.094|40.799|
|丰乐楼 LanternSeaObliqueStills23015|30|3,217|4.921|39.673|
|东门楼 GateTurnMouseKeysStills23010|30|8,017|5.386|33.793|

合计 19,932 帧。所查几何上，穿面、近裁相交、前方 75 厘米受阻和倒置都是零。重看两处望点偏角起步和东门楼转一圈的 22 张图。丰乐楼第七趟刚开始的 `Rail6_00` 画面里可以看清主角和两盏灯。图录第五卷可拖动对照。测不同的屋檐、灯饰或自由镜头之前要重新选几何。

`Distance23012` 取 16 张远景，比对七次楼体与雾，`WhiteCrop` +0.3、`Above` −6.3、`Last` −6.7、`Late` −6.7、`Back` −5.0、`West` −3.0、`Lost` −5.0。此组专看楼体，十六幅都已复看。另跑带片头的 `heronEavesChartWayfareKeysHUD23004`，约 323 模拟秒。复看十二处抵达画面和两处揭雾前中后。镜头轨迹、远景取样与舆图操作是三组独立检查。

在工程目录复测一处望点，以下用新尾码 901。改测斜向起步时，改用表中对应名称与步长。

```powershell
$trial = 'heronEavesBalconyGildedMouseKeysStills901'
./Tools/test_game.ps1 -Name Eaves230 -Probe $trial -Width 1600 -Height 900 -Hz 24 -Timeout 1200 -Quiet -Options '-RiverQuiet -CoreLimit=6 -RiverFoley'
./Local/py/Scripts/python.exe Tools/lookout_lens.py --installed Eaves230 $trial --check
./Tools/test_game.ps1 -Name Eaves230 -Probe heronEavesChartWayfareKeysHUD901 -Width 1600 -Height 900 -Hz 24 -Timeout 1200 -Quiet -Options '-RiverQuiet -CoreLimit=6 -RiverFoley -RiverTitles'
```

### 后池的灯和白事巷图

Eaves230 两次从白塔背后下井，在同一地点问相同的三位证人。只在寄魂堂选不同的做法，均走完 64 段、约 518.88 米，匹配 21 段对白、7 项物品检查、3 次存取和 9 个读信状态。另走 `Family23008` 复看选择以前的七封信。两次重访时看[归舟窗与后池](../Tools/yard_lights.py)，还逐封查了七张家书的莲花图。实景以角色面向柜台和池水的方向从左往右排，三处结果一致。

<details>
<summary>展开查看《空棺过水》的结局对照</summary>

- `Wake23009` 为第一种选择。七盏全亮。选择以后，第四封信的署名变成沈七的妻子。
- `Backwater23009` 为第二种选择。第一、二、五、七盏亮。其余三处在归舟窗还能看见原来的泥人。回到池边，吹笛人的妻子、沈七的妻子和补网人的母亲依旧没有等到人。
- 图录中的[家书页](../Tools/lotus_pages.py)取游戏里的实际文字、出现次序和两项选择。默认收起结局。点「游戏原图」能与同一封信的实机截屏核对。

</details>

`Yards23018` 与 `YardsBack23018` 从两端实走 846.62 米、846.35 米，都通过 42 道门和两个街口。正向 21 张、反向 23 张门口取样图里，没有一张的检测区过半低于亮度阈值。回程的第 12 张有 25.8% 暗点，需要结合墙角和角色位置看。六种证人顺序另见[走访实测](Design/WhiteAlley.md#在这条街上走一圈)。

`Salon23002` 日间 30 幅，`Silk23002` 夜间 22 幅。复看小春台、珠帘后并坐的两人、茶酒、袖口、笛与琵琶。十人的手腕位置与烘焙样本相差最大约 0.01 厘米。夜间走了 30 段，十处对白都对应预定人物。数字衡量动作轨迹的一致性，不能据此断定指尖或纱衣从不穿插。

图录共 46 页和 9 处拖动对照，连同《纸莲家书》共 82 张原图。按 M 打开院落图。从「六条走访路线」进巷，选一段路后点「沿路实景」。图录第十六页和走访图后池段都能读信。Windows 上用 Edge 检查了 7 种宽度的翻页、11 个地点的链接、9 种宽度的 324 个路线状态和 1,458 次沿途实景链接。家书按 11 种宽度、3 种进度、2 个地点、7 个位置检查了 462 次。另测连换路线后从木廊去图录、再经院落图回到同一段。检查针对桌面浏览器的排版与操作。

重制图录要保留开发机的实机记录，含 203、227、229 的旧画面。确认 `Tools/lantern_album.py` 中的录制尾码，先更新纸上路线，再运行下列命令。第一次制作使用 `--package`，已有成品时只运行 `--check`。后者在临时目录重排，逐一比对原图、索引、页面和压缩包。

```powershell
./Local/py/Scripts/python.exe Tools/yard_routes.py --check
./Local/py/Scripts/python.exe Tools/lantern_album.py Eaves230 --package
./Local/py/Scripts/python.exe Tools/lantern_album.py Eaves230 --check
```

### 三件物证的先后

在 Eaves230 下按 [六种走法](Design/WhiteAlley.md#在这条街上走一圈)进入三家店。一次用路引选一个结局。要同时查两个结局，另在每个说话位置单独测试。后者使用无画面模式，启动十二个独立进程，尾码 `23003`。可以换新尾码复查。

```powershell
./Tools/boatwalk.ps1 -Name Eaves230 -Tag 803 -Include Testimony -Hz 24
./Local/py/Scripts/python.exe Tools/yard_story.py verify QA/Standalone/Eaves230/Saved/Checks/heronDawnHUDOathWPC2803
```

三家各走一遍之前，先从头一家听到一半就离开。每次听完一家，回访时再问。到了寄魂堂，先放弃选择再回来。十二趟共核对了 408 次对白、660 次物品归属、60 次手记存取、108 次家书状态。没戴面具时，每趟都被拦过一次。每一种顺序下，两种决定分别有七户或四户收到消息。

[手记核对](../Tools/yard_story.py)按听过的对白逐份查验磁盘上的物品。上面 60 份，加上六次徒步各 2 份，`Echo23009`、`Wake23009`、`Backwater23009` 和 `Workshop23008` 各 3 份，合计 84 份。没有缺件或重发，中途反悔不写结局，两种结局物品也没同时出现。另用临时副本逐项试了漏发、提前发、重复、两种结局并存、结局错换和钱数变化，六次都能检出。运行中的手记另写到独立目录并读入第二份手记，不会在每个落盘点重启游戏。启动时带旧存档另测。

### Eaves230 在这台电脑上的速度

i7-10870H、RTX 3070 Laptop 8 GB、Windows DX12，1920 × 1080，开发版限制六核。每条路线独立启动一次，保留开场和游戏界面，关闭垂直同步、固定时间步和截图。沿用本机已有的显卡缓存。只取进场可操作以后的帧，按相邻两帧之间的实际时间计。平均帧率为帧数除以对应秒数，P95 等列的单位为毫秒，最右三列为超过对应时长的帧数。

|路线和尾码|帧数|秒|平均帧率|中位|P95|P99|最慢|33.3 ms|50 ms|100 ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|鬼市访摊 Listening23011|12513|224.81|55.7|17.598|23.459|25.852|43.078|7|0|0|
|丰乐楼来回 Banquet23011|12730|240.99|52.8|18.885|23.506|26.238|48.964|14|0|0|
|堂中切镜 Bowls23011|1211|22.47|53.9|18.365|23.563|26.847|69.964|3|1|0|
|白事巷往返 Pale23012|15251|267.76|57.0|17.105|22.871|25.866|122.474|10|2|1|
|西阁与小春台 Salon23012|4433|78.35|56.6|17.387|22.227|24.335|29.2|0|0|0|
|虹桥与登临 riseHUDPaceTitleTrace23026|3454|74.32|46.5|21.61|26.351|28.903|41.845|8|0|0|

《堂中切镜》固定切换角度。第 12 号指令从挑高大厅仰拍切到楼上过廊，路线时刻 17.443 秒记到 69.964 毫秒，待编译数为 0。同一路线在 Eaves203 和 Eaves227 的 P95 各为 23.111、24.148 毫秒，最长一帧分别 75.680、86.096 毫秒。走动、开地图和转场耗时会有差别。这些是几次单跑，无法据此推断所有设备的表现。

`Pale23011` 中途停止，整趟不计，另起进程重走 `Pale23012`。白事巷往返约 805.6 米，棺材特写切回角色行走时有一帧 122.474 毫秒（第 46 条，89.131 秒）。另一次同路线 `Pale23013`，单独运行，15,484 帧，P95 为 22.545 毫秒，最长 49.830 毫秒，第 46 条中最长 46.996 毫秒。未复现百毫秒以上的停顿，原因未确定。

```powershell
./Tools/boatwalk.ps1 -Name Eaves230 -Include Listening,Banquet,Bowls,Pale,Salon -Timing
./Tools/test_game.ps1 -Name Eaves230 -Probe riseHUDPaceTitleTrace24001 -Width 1920 -Height 1080 -Timeout 1200 -Options '-RiverQuiet -CoreLimit=6 -RiverFoley -RiverTiming -NoRiverShots -RiverTitles'
./Local/py/Scripts/python.exe Tools/pace_review.py Eaves230 riseHUDPaceTitleTrace24001
```

### 上酒时的高足杯

`StemGuest23047` 从三层屏风后走近绮云一桌，取景 24 幅，核对对座客人抬手、转身、敬酒、收杯的过程。小枝会挡住从东侧看到的部分指节，另从杯梗一边看了七张。可用 `./Tools/boatwalk.ps1 -Name Eaves230 -Include StemGuest -Render -Hz 30` 复测。手指贴合和表情需要再看原图，途经三点和图数由脚本核对。

### 远景漏绘怎样复查

[十六个镜头](../Design/Boatwalk/Distance.txt)使用白天固定取景。[检查工具](../Tools/check_skyline.py)核对开局载入记录，检查十六张图是否可读，在其中七张取未受前景遮挡的一段楼身和相邻屋面，比较取样区的 RGB 平均值中位数。旧试包 Eaves203 在 1344 × 756 下楼身比屋面亮 10.3 至 24.0 级，能看到屋顶下的雾。使用相同资源、换用修复后的程序复核，差值为 −6.7 至 +0.2。此处超过 +6 就要回看原图。该阈值只适用于本组机位和这套照明。近处、夜间和被其他建筑遮挡的镜头要另看。切换画质、更新雾或全局光照后需重新评估。

## 在本地重跑

按[构建说明](../README.md#从源码运行)打包后，在 PowerShell 里从工程根目录执行。若打包时换过名称，相应替换 `InkEaves`。

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves
./Tools/heron_routes.ps1 -Name InkEaves -Quick
./Tools/heron_routes.ps1 -Name InkEaves
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesTitleHUD,heronEavesTitleEarlyHUD,heronCowlWristStudy,heronEavesGlassHUD,heronLoftViews,heronEavesSlateHUD,heronEavesChartHUD
```

- 第一组覆盖全套路线，查屋脊、手势、面罩与袖剑、郊野、书院、山寺和舆图。问答使用书札，无须账号。第二组为七项短检查，第三组为完整的十六项市井复核。驴车马车和攀檐在第一组和第三组都会复核。
- 默认关闭图形渲染，声音检查另开音频设备。第四条按指定路线渲染，逐处存图。实况录屏另用录制脚本。测试时可能需要等待上一个进程关完。
- 报告位于 `QA/Standalone/InkEaves/Saved/Checks/路线名QA时间戳/report.json`。截图也在这个目录中，运行日志在 `QA/Standalone/InkEaves`。指定数字参数 `-Tag` 可固定时间戳。重跑同一个后缀会覆盖同名结果。
- 大范围检查会在考察点之间移位，例如 `heronLoftSteps` 逐处布置主角。`heronLoftCross` 则从同一起点连走木桥、瓦脊和步索，再从破洞进入铺子。实机剪辑用的近景机位只在特定检查中启用。
- `-Measure` 是制作环境的额外选项。它用运行时保存的骨骼轨迹和制作时的蒙皮网格复核关节、掌面、持物、袖剑间隙和车夫的坐姿。需要 Python、NumPy、SciPy、trimesh、Pillow 和原始的 `SourceAssets/Characters/<角色>/Prepared/Flow/<角色>.glb`，角色包括 `NightHeron`、`Musician`、`Fisher`、`Woodworker`、`Hauler`。
- 制作环境还可用 `-Lens`。九处屋洞检查近裁、兜帽上方留空、头和胸口处的遮挡。东水门、观澜阁和四处塔顶检查镜头穿模、近裁、朝前 75 厘米的视线及移动与转向速度。各来向单独计数，跨镜跳过的部分不计。需要 NumPy、SciPy、trimesh、embreex 和 `SourceAssets/Architecture` 下的原始网格。网格名见 `Tools/eaves_routes.ps1` 中的 `$Lens` 检查，屋洞、楼阁和四塔共十五份。上述四条命令均可在没有原始网格的仓库副本里运行。
- `cragRoofDelay` 在攀墙、横移、梁下交替和翻檐时保存衣片。`-Measure` 调用 `Tools/robe_bend.py`，读取每帧实际布面，核对腰线下 17 条经线各 10 个弯折点。手臂换力时衣角可以被风托起，检查范围止于腰下的上半片。
- `python Tools/cart_envelope.py --check` 单独检验六条车道。需要制作时的 `SourceAssets/Architecture/kit.json`、沿街的原始 GLB、NumPy、SciPy 和 trimesh。车身、车辕、车轮、车夫和牲口用五个随朝向变化的包围盒近似，水平方向多留四厘米。逐处比对街景实例的三角面，忽略雨丝和飘叶。动画、行人和场景碰撞另在引擎内检查。
- [明伦堂](Academy.md)按 7 卷、每卷 81 条四步路径遍历，再查每一条转题边。下列命令还可复核翻页、换题及席间操作。

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Include heronEavesTutor,heronEavesTutorLeaves,heronEavesVisitDebateHUD
```

- 用 `python Tools/portable.py InkEaves` 生成压缩包之后，可用 `python Tools/test_portable.py InkEaves` 复核这次本机打出的开发版。请留出一份解压目录的空间。它会比对压缩包、当前打包目录与解压后的每个文件，在新的 `QA/试玩 时间戳` 目录下启动游戏，先看片头，再与夫子交谈、翻阅问札并退出。另加 `--temp` 则解压到系统临时目录中的 `BianjingTrials/试玩 时间戳`，可以在与工程不同的卷上复查。两种模式均保留测试目录，控制台会显示具体位置。

### 重采首启渲染管线

首次进入时需要为本机显卡准备渲染管线。新打包的游戏自带本作常用的管线清单。更改渲染设置、材质或引擎版本后，可以在支持 DX12 和 SM6 的电脑上重新采集。先编译编辑器与游戏，再烘焙。以下命令只针对 Windows 开发版。

```powershell
./Tools/build.ps1
./Tools/build.ps1 -Game
./Tools/package.ps1 -Name Slate -Compiled
./Tools/warmup.ps1 -Name Slate -Record -Install
./Tools/package.ps1 -Name InkEaves -Compiled
```

- `-Record` 在后台实际渲染 30 条路线，包含开场过桥、试剑、屋顶、两岸、铜镜、入暮和开图，也经过异闻演出、留物、试装、行囊、讲席和曲水席。这次还包括岩壁、捧物、拾遗笺、检视、轮藏、听风轮、试衣镜、点茶、掌中翻书和塔心悬灯。它会绕开已有的静态清单，按各次运行的日志选取相应记录。同一次烘焙的稳定键在 `Saved/Cooked/Windows/Bianjing/Metadata/PipelineCaches` 中。采集期间勿烘焙其他版本。中间文件和本次清单见 `QA/Pipelines/Slate`，个人游玩目录与显卡驱动缓存不参与打包。
- `-Install` 更新 `Build/Windows/PipelineCaches` 下的源清单。试录一条可用 `./Tools/warmup.ps1 -Name Slate -Record -Include heronBladeChase`。不加 `-Install` 就保留原清单。若已经完整录制过，可用相同的 `-Name` 与 `-Tag` 重新合并。明伦堂的七卷问答与游戏一起打包。
- 核对 `QA/Cook_InkEaves.log` 里的 `Wrote … binary PSOs`，再在实际运行的日志中查 `Opened FPipelineCacheFile` 和 `tasks for precompile`。烘焙和启动两处都需要核对。首启时的进度与显卡驱动、本机缓存、并行度有关。

复查开场和过桥的帧间隔时，避免同时运行其他测试，使用新目录做首启观察。下例用同样的六核限制重复一条路线。去掉固定步长和截图，以游戏获得控制时为分界。报告 `Pace.json` 中的 `wall.ready` 统计可控阶段的真实帧间隔，单位为毫秒。

```powershell
./Tools/test_game.ps1 -Name InkEaves -Probe grainPaceTitleTrace -Width 1920 -Height 1080 -Quiet -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -RiverTiming -NoRiverShots -RiverTitles'
python Tools/pace_review.py InkEaves grainPaceTitleTrace
```

## 东水门到双汊埠

这组复核分别检查动手、找人和存档。先在工程根目录执行。每轮用一个新编号，避免把上次的截图误认为本次结果。

```powershell
./Tools/boatwalk.ps1 -Name InkEaves -Tag 20701 -Include Counter,CounterSkills,CounterBack,CounterTalk,Fare -Hz 30 -Render
./Local/py/Scripts/python.exe Tools/counter_contact.py QA/Standalone/InkEaves/Saved/Checks/heronDawnHUDFare20701 --check
```

| 路线 | 复核内容 |
| --- | --- |
| Counter | 倒汤、抻宽面、称陈皮，在行囊里翻看三件旧物。每次收下后写入单独的测试存档再读回。 |
| CounterSkills | 试着在三处中断。汤有倒少和溢出的情况，细面需要拉开三次，称重过量时可以往回减。重复帮忙不重复收物。 |
| CounterBack | 先去药铺，同一杆秤再用一回。东西没找齐时先见胡二伯，补齐后再去两次。一路共七次读档。 |
| CounterTalk | 分别跟六位店里人和胡二伯说话。只聊天，不会越过三次动手的要求。 |
| Fare | 从东水门起步，走进三家店，过堤门，沿东岸南下，到双汊埠找人。除了起点，脚下的路连续走完。 |

动作检测逐帧比对手掌上的握点与目标，不推断每根手指是否贴合。翻碗、木筹的刻口、砝码的三道痕和回信背面的钱还需要看图。分支路线会直接把角色放到测试位置，不计作穿行验证。

### 独立版首趟过桥

使用一份新打包的 Windows 开发版和独立测试目录，未清理系统及显卡缓存。1920 × 1080，DX12，限制六核。进入游戏前另有程序启动和关卡加载。一次实测从逐帧计时开始，到片头完全淡出为 20.87 秒。淡出时仍有 126 项渲染管线等待处理。

随后 135 米的虹桥路线用时 68.20 秒，采到 3,258 个实际帧间隔，中位数为 20.59 毫秒，95 分位为 29.50 毫秒，最大值为 62.46 毫秒。两帧超过 50 毫秒。这组数值只描述本机的这趟路线，其他街区和不同电脑需另测。

## 书院、山寺与汴梁异闻

读[设计手记](../Design/ThroughTheScreen.md)之前可以先玩六卷异闻。手记中有结局提示。下面只列测试条件和观察，不揭谜底。

### 用同一份试玩包复核新内容

在工程根目录运行。测试在 `QA/Standalone` 下另起进程，剧情用单独的进度，坏档实验只在探针的 `Saved/Checks` 下进行。带 `HUD` 的路线也能在关闭图形时检查操作。要看画面就加 `-Render`。回放与听音路线只能在渲染组中选取。

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesViewsMasonry,heronEavesFootings,heronEavesCabinetHUD,heronEavesIntervalsHUD,heronEavesReedsExamineHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Include heronEavesPaths,heronEavesGuests,heronSpire,heronEavesVisitHandsAll
./Tools/eaves_routes.ps1 -Name InkEaves -Include heronEavesReedsGround,heronEavesReedsWitnessHUD,heronEavesReedsHistory,heronEavesReedsCastHUD,heronEavesReedsTracesHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesViews,heronEavesViewsBelfry,heronEavesViewsAirs,heronEavesChartHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesReedsWitnessHUD,heronEavesReedsHistoryRecallHUD,heronEavesReedsHistoryAfterwordHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesReedsGleanHUD,heronEavesReedsGiftsCatchHUD,heronEavesEarshotHUD,heronEavesVisitPortraitsHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesReedsGiftsHUD,heronEavesReedsVersesHUD,heronEavesReedsGearHUD,heronEavesReedsAlbumHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesReedsFittingsHUD,heronEavesReedsGearNeedleAlbumHUD,heronEavesGlassPoppyHUD
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesRecitalAssetsHUD,heronEavesRecitalAssetsUncut,heronEavesEastWind,heronEavesEastWindSustain,heronEavesQuietRoomsHUD,heronEavesQuietRoomsEcho
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesQuietRoomsReaders,heronSpirePendants
```

| 想看什么 | 复查方法 |
| --- | --- |
| 室内规制 | 先走过台阶、曲廊、门扇、案几和帐边，再查 `Views`。物件分组、字的朝向、主角面前的灯和衣袖遮挡另看近景 |
| 山径与石级 | `ViewsMasonry` 从近至远查山脚、殿顶和林线，`Footings` 另测山路落脚 |
| 初字帖 | `Cabinet` 顺转、倒转、错认、拓下初字、改变三次刊刻选择。查转轮与掌心间距、角速度和存档 |
| 铜轮 | `Intervals` 故意读错三处，绕出再回，检查行囊里的轮、六声试听、恢复现场音乐和重开 |
| 证物 | `Examine` 展开、翻面、转动途中打断、复原和转去异闻。`Album` 另对 56 件物品取两次实际渲染目标，确认有图像可见。形象和文字是否贴合仍需看图 |
| 试衣 | `Fittings` 用同一地点的光照试六件衣装与六把兵刃。看 `Try`、`Turn`、`Loom` 的正反与放大图。退出、切到异闻页或证物时清掉试样。只有回车确认才换装。`GearNeedleAlbum` 查衣摆长度、衣面针脚和装备后的剑招；`GlassPoppy` 穿上两生花换两次妆，检查妆色与衣色是否各自保留 |
| 听课的人 | `Guests` 核对五张矮凳和十只脚的支撑，检查坐着时躯干、腿、脚与桌面的间隙。另看 `ReaderMat`、`SeatSide`、`SeatBack` |
| 四塔 | `heronSpire` 走四遍上楼和回程。`ViewsBelfry` 有每塔的轮廓、门头、供物与檐铃。飞行镜头和看得见的网格另查 `-Lens` |
| 拾取与市价 | `Gifts` 查箱子、零钱、拒绝重复购买、重开。地上藏物的可达性由 `Ground` 另查 |
| 笺上拾遗 | `Glean` 从空袋翻检 17 道谜、揭开实景、取回物件读短记，再去行囊转动它们。回看收齐后的掌印。检查 `Riddle`、`Hint`、`Full`、`Palm` 四组图 |
| 捧物 | `GiftsCatch` 逐次开匣、捧物、收起。看 `After` 组，另查手指到器壁、每只脚到地面的距离。匣子外观不能只查拾取结果 |
| 初见 | `Earshot` 逐人上前，核查人物、说话距离和嘴形。`VisitPortraits` 另拍 42 个开场，看有没有衣物、灯、树枝遮面 |
| 佩带 | `Gear` 在场景里逐件试装、换武器、挥剑。`Album` 在测试中一次借齐全套，上下翻看，检查顶点、法线、三角形、网格差异和实时换面 |
| 联句 | `Verses` 试中途离席、九种组合、重题和重读。看 `Stanza` 和 `Leaf` 两组图。重来只得一件羽觞 |
| 寻人 | `Witness` 从没读过的卷里逐人循迹，检查开雾前后和重新读取。换人时不应改写案情 |
| 分歧 | `History` 枚举可走路径，按对话中实际可选的一项推进。它加快时钟并转移地点。另用 `Cast` 从人物面前开口，查迁移、计时、收画和离席 |
| 物迹 | `Traces` 用编排过的有效分支切换结局，到达六个物件面前按键阅读、细看并寻找当事人，再试备份、读档、重叙。逐张检查 `First`、`Close`，另用 `Cast` 检查故事的中途对话 |
| 重听 | `Recall` 在旧折里换人和停听。`Afterword` 重看六张卷首图和二十一份结卷题记 |
| 路过听见的话 | `RecitalAssets` 查每一条素材及嘴形，还有若干段完整说话和擦肩而过的触发。素材可加载与发音准确分别检查 |
| 区域常曲 | `EastWind` 进出六个区域，打断正在进行的交接，再测同类小地名之间的移动。`Sustain` 跨曲尾后离开、返回。可用 [east_wind_audit.py](../Tools/east_wind_audit.py) 比对离线混音和原声波形，需制作时的音频与 Python 环境 |
| 静处 | `QuietRoomsHUD` 先在书案前等一页，再走到两处水口、扫地人、瀑布、窟里和佛前，最后回到汴河。检查四处发声与退场、推扫帚和拨数珠的触发、动页弧长、纸背上的字与书页印纹。安装包只含导入后的声音。工程中执行 `./Local/py/Scripts/python.exe Tools/ink_field.py --verify` 查版本。保留原声的制作环境还可给 `QuietRoomsEcho` 加 `-Measure`，在录音里找六段流水、三类动作声，检查曲水渠下游的循环接缝 |
| 院墙两边 | `ViewsAirs` 按汴河、街市、瓦舍、书院、山寺、郊野各取六处。逐处核对听到的曲目和非零增益，走完三十六景应恰好换曲五次。另加 `-LampHour` 在灯下重走。离线试听页的制作见[汴京六调](../Design/EastWind.md) |

### 旧试玩与新行囊

```powershell
python Tools/test_continuity.py InkEaves
```

这条命令中的包名指由当前源码重打的目标。运行时会在 `QA/Standalone` 下另建一个新目录，写入[旧试玩测试角色](../Design/Verification/FirstJourney.json)的四份记录。原始记录来自先前的独立压缩包。用一趟异闻、一次画匣、四趟放灯与四次再访分别取得。没有读取真实玩家档案。

检查六卷的已走路径和旧折、行囊中的每件物品、当前衣装和武器、银钱与联句。依次核对四处灯笺、回音、最后翻到的页面和三张刻印。检查顺序时只对集合排序。保存到独立文件后再比较，并确认原件没有被改写。测试用的行囊里有 37 件物品和 21 个已读结局，这些不会发给新玩家。日常续读方法在[游览小引](Walk.txt)的「换版与存档」一节。

### 转轮时的手掌与取物时的脚步

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Measure -Include heronEavesVisitOnlyLeafDrumHands,heronEavesVisitOnlyLeafDrumHandsReverse,heronEavesVisitOnlyLeafDrumHandsWithdraw,heronEavesVisitOnlyLeafDrumHandsReverseWithdraw
./Tools/eaves_routes.ps1 -Name InkEaves -Measure -Include heronEavesVisitHandsAll
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Include heronEavesCabinetHUD
```

- 前两条需要制作用的骨骼源稿和 Python 环境。可去掉 `-Measure` 仅检查安装包中的动作状态、接触姿势和脚下碰撞。第三条拍摄完整的轮藏交互，留意顺拨、回拨和中途收手有无穿过木料。
- 轮藏是单掌压着木把推。原先把这项也当作双掌对捧，另有手套穿入木把和离手过快的问题。现在分别记录骨骼与轮角，[重放工具](../Tools/rim_contact.py)以两者的共同时间重建手套网格，量三角形面和边到木把轴线的距离。木把是十二棱柱，这里使用外切圆柱，间隙与画面上各个平面之间的距离会有差别。
- 在中间包里，右手顺推、左手回拨与两次中断均通过。完整顺拨和回拨各 81 帧，按压各 19 帧，手套到外切圆柱最小间隙约 0.32 和 0.43 毫米。完整交互的十次转动另测到 90 个接触采样，右 63、左 27。相邻帧之间和其他角色的手并不在这组测量内。
- `VisitHandsAll` 经过 90 处交互，采到 19,091 帧。上肢角速度峰值从每秒约 933 度降到 707 度。用[跪姿重放](../Tools/kneel_pose.py)按编排位置逐一核对莲座和 17 个藏物点，查看每次下跪前一帧与站起后一步。共 1,764 帧处在承重期。另在副本中故意漏掉一处和把一处水平挪偏 64 厘米，两次检查都能拦下。

### 检查十七次取物时的转腕

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Measure -Tag 150 -Include heronEavesReedsGiftsCatchHUD
./Local/py/Scripts/python.exe Tools/test_eaves_pose.py QA/Standalone/InkEaves/Saved/Checks/heronEavesReedsGiftsCatchHUDQA150
```

- 原始姿态重放需要本机的主角骨骼源稿。折肘方向、手掌内向分量、拇指朝向按各帧测量。转角只比较同一角色在原时间线上相邻的取物帧。过滤掉其他动作之后，前一次收手和下一次伸手可能刚好面朝相反方向。游戏测试会在两次操作之间把人物放去新的藏处。
- 在 30 赫兹的记录里，十七次各有 96 帧满足动作权重条件，共 1,615 对相邻帧。左右上臂、前臂和手部各自取三者中的最大单帧转角，两侧为 17.28 和 22.70 度。原检查把 738 到 785 帧当成相邻帧，得到 179.57 度的误报。
- [反例检查](../Tools/test_eaves_pose.py)只在临时副本中修改数据。给手腕额外转 90 度、漏一帧、漏一次拾取，三次应分别报转角异常、时间断开和拾取不全。原 23.5 度阈值保留。这些测量不能代替逐帧看手指接触、布料与地面的情况。

### 从零起步，走完一卷

[异闻路书](Walks.md)列有六条完整的地面路线。编辑器游戏模式，固定 30 赫兹，后台绘制并启用对白。六次都从茶行带四件物品出发，经由角色移动、按键交谈和实际交互，以结局后重读现场结束。每卷各测一种结局，共 2,456.32 米、43 站、17 名当事人、34 次决断。包含一次主动在限时中作答、一次等到时尽，以及一次开箱和一次拾取。没有重置。各线均校验目标指引。其余分支覆盖由另列的状态检查完成。

首轮在书院斜切讲堂侧阶、从看台背后接近留物、试图穿过水槽时被挡住。修订了行程稿，从可以通过的台阶下方、看台南面和水槽内侧重走。新铺盖卷挡住了旧行程稿的去路，在云水寮从屏风和凳脚之间往返。东水门内的转弯在两次不同的路线中受阻，最后沿灯柱与车辕之间走，贴门洞北壁过关。按 `heronEavesReedsTrek<卷号>KeysHearHUD128`、`Clay` 的 `128a` 与 `Glass` 的 `128b` 重印，254 个路点，含对白共 1,380.12 模拟秒。最大单帧位移 28.20 厘米以内。另在固定 60 赫兹下关掉绘制与音频使用 `Keys129`，六卷共 2,457.19 米、783.64 秒，最大单帧位移 18.26 厘米。两组都只按脚本驱动移动、交互和选项，不统计成手玩或实时帧率。可用 `Tools/walk_stories.ps1` 重跑。新版路书在断网的 Edge 中逐站开封和翻页，核对 12 秒与 10 秒两处计时、放大、重走和全程，八种宽度从 320 至 1366 像素。窄屏上下滚动阅读。

### 六卷的另一份记录与听读

在 Eaves149 同版工程上又各走一遍。用[有声路书的命令](Walks.md#从行走记录重印)，同一份行程稿接两组步长，检查到的角色行为和结局相同。每组都有 254 个路点、41 次循迹、29 次交谈、19 次人物易位、17 位当事人、两处拾物和 12 次看现场。33 次按键作答中含一次限时，另有一次没有回答。两组都未发生位置重置。每卷选了一条路，其他结局另作状态检查。

| 检查编号 | 编辑器游戏模式 | 总行程 | 单帧最大位移 | 截图 |
| --- | --- | ---: | ---: | ---: |
| `KeysHearHUD145` | 固定每秒 30 步，有画面和配音 | 2,456.85 米 | 28.20 厘米以内 | 91 |
| `Keys146` | 固定每秒 60 步，无画面和声音 | 2,457.60 米 | 18.26 厘米以内 | 0 |

第一组镜摊的启动日志有一条 `FDataflowToolNodeSnapshot::Date` 默认初始化检查错误，同时被自动化测试记录了一次。对应引擎文件 `Plugins/Dataflow/Source/DataflowNodes/Public/Dataflow/DataflowToolNode.h` 以实时时间初始化这个字段。未改引擎。该次仍读到完整的 18 幅镜摊画面和 13 次语音开始记录。第二组未遇到这条错误。

`./Tools/ue.ps1 -Script reed_export.py -Options '-CheckAllVoices'` 按[记录](../Design/Voices/Listening.json)核对了 787 条人声与六首配乐。首次对比时，58 条与母带逐字节相等。其余导出结果共 231,598 个采样向零相差一个单位，声道、采样率和长度一致。复查采用两份各自的校验值。另在有声路书中逐个解码 69 段录音，扣除编码延迟后，与导出的采样相比，归一化相关系数最低约 0.9977。对照游戏中 63 次交谈台词和六次画外音的启动顺序及编号，核对 91 张实机图和六张结局画页。浏览器逐站打开、翻到末幅、合上，抽查连听、暂停、调整进度和窄屏放大。此项只检查所选路线及声音文件的一致性，未逐字听校全部分支。

### 手里的书与身边的声音

读书人用 11 套手型。掌心坐标系取自原始站姿，手背朝向和拇指高度随人物变化。腕部有转角限制。袖口随前臂和手掌共同弯折，手掌会沿书封底部滑到书角、转向侧边再抬起。一次检查只量了接触面，漏掉了面外的书边。下一轮在桑坞看见了挡住镜头的木墙，在近景看见了穿过页角的发丝。已调整朝向、近景机位和托书的几何计算。

- 在有制作用模型的环境可运行 `./Local/py/Scripts/python.exe Tools/reader_touch.py --verify`。当前模型表有 4,018 个采样点。用 `./Tools/play.ps1 -Probe heronEavesQuietRoomsReadersHUD138m -Offscreen -Width 1366 -Height 768 -Hz 24 -Options '-CoreLimit=6 -RiverQuiet -RiverFoley -ScoreTest'` 跑了 20 个读书位置、14,680 次手和书的接触估计。13,062 次掌心趋平时量到有限书封的最大间隙约 1.98 毫米。每人每手独立抽一帧检验首级模型变形后的手掌和袖口接缝，40 份读数最大间隙约 1.06 毫米，没有测到穿透。共采到 691 帧翻页。结果只代表所测动作和采样位置。发行版开发包复测时只查轻量的接触表。
- `heronEavesQuietRoomsLive138g` 用 30 赫兹复查翻书、扫地、拨念珠、石窟、瀑布和上下两个竹管落水点，运行时声源开了空间化。`./Local/py/Scripts/python.exe Tools/place_audit.py heronEavesQuietRoomsMix138h` 在另一份离线混音里匹配到 36 次动作声，也核对了四处水声。两处相连的落水点共用一个循环时钟。录音检查与听者的方向感分开看。

### 从第三人称走进对话

旧的近景复核能看见说话人的眼睛和手里的物件。沿茶行到明伦堂的路连续走，才发现开口前魏校书会被主角的兜帽挡住。贴墙时，镜头跟着后退距离一起失去了原来的侧向偏移。只补近墙镜头时，旧路线的 61 个说话位置在近景里都通过了。再查开口前、推近和离席，3,881 个采样里有 384 个离兜帽中心不到 15 厘米，190 条视线穿过了场景三角面。两项可能重合。

现在走近、面向说话人并停脚时，镜头会朝肩侧让开。站在店铺、窄廊和树下时，镜头除了检测碰撞体，也会查这个站位四周的桌架、帘幕、灯笼与树枝。行人让路的位置和故事结局后的新站位都按地点取样。人物背向对方、奔跑经过、攀援或在屋顶藏身时不启动这次取景。输入方向与角色控制保持不变。

制作机有原始建筑模型、NumPy、SciPy、trimesh 和 embreex 时，可运行下面的检查。仓库已含 [55 处站位的距离表](../Content/River/Data/Portraits.bin)。只有更改建筑或人物站位时才需要重新生成。固定街坊的脚下位置见 `Tools/witness_lens.py` 的 `RESIDENTS`，异闻采用每卷实际的转场位置。去掉第一条命令的 `--check` 会重新取样写入距离表。普通源码构建不运行此步骤。

```powershell
python Tools/portrait_room.py --check
$case = 'heronEavesReedsSittingsArrivalsNeighboursHUD' + (Get-Date -Format 'yyyyMMddHHmmss')
./Tools/play.ps1 -Probe $case -Width 1280 -Height 720 -Offscreen -Hz 30 -Options '-RiverQuiet -RiverFoley -CoreLimit=6 -ShoulderTrace -RecitalTest'
python Tools/witness_lens.py --frames "Saved/Checks/$case" --arrivals
```

每次选定场上站位，按交互键，走完整段近景再离席。每处保留四张图。定格时从相机到眉眼、下巴和肩部检查三十条视线。转场时用活动的眼位检查出框、实景遮挡、兜帽和佩剑。兜帽看头骨上方的一个点，佩剑取初始剑的剑首、握柄与护手外沿近似范围。透明叶片也算实面，其他走动的行人靠看画面复核。这条检查会先把人放在每个谈话处附近。整段从茶行走过去见[异闻路书](Walks.md)。

把命令中的 `NeighboursHUD` 换成 `NeighboursRimPlusHUD` 或 `NeighboursRimMinusHUD`，分别从标记后方 44 厘米、左右各错开 34 厘米走进去。右侧用 1080×810 和 24 赫兹，左侧用 1280×800 和 60 赫兹。进入新街区时，每帧仍最多装配三名来客，其中一位留给离主角最近的来客。人物是否出现仍在落位约 0.37 秒后开始检查。

检查也会标出眼位落在画面上、下端各 16% 区域内的帧。只在同一镜头阶段里计算相邻样本差，不把巡检时的地点切换算作镜头移动。沿途若有超过每秒 8 米的相机位移，或眼位按画幅归一后每秒移动超过 2.5 个单位，保留日志查原因。两条经验界线只用于这批停步交谈镜头。相机离开柱子时避免突然退远，沿墙横移时给镜头的探测球留出一点空间，避免在刚好相切时反复收放。

在同一版编辑器里走了三遍。每遍检查 60 组异闻人物与落脚处的组合，另测一名行商和夫子等 11 名固定对话者。同一人物换了站位会再测。每遍各留 288 张图，下面的数目包括两张图之间的帧。按记录中的帧间隔计算速度，固定步长并不能说明机器实际能跑到多少帧。

| 来向 | 画幅 | 固定步长 | 靠近、开口和离开取样数 | 定格视线数 | 离佩剑最近 | 同段最大镜头速度 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 正面 | 1280×720 | 30 赫兹 | 4,609 | 34,560 | 13.67 厘米 | 6.47 米每秒 |
| 右侧 | 1080×810 | 24 赫兹 | 3,769 | 28,080 | 3.99 厘米 | 7.23 米每秒 |
| 左侧 | 1280×800 | 60 赫兹 | 9,264 | 66,960 | 6.87 厘米 | 7.28 米每秒 |

三遍取样都未检出眼位出框、视线穿过场景、兜帽或佩剑遮挡，也没有触及上述速度界线。左侧靠近邓教头时，早先实测有一帧镜头贴到墙边，前后相邻帧移动最多 50.11 厘米。给镜头探测球留出 1.25 厘米间隙后，按相同步长从同一侧再走，最大移动为 7.39 厘米。另有 61 个对话与拾取地点的静态检测。8,820 次探测中，一处低草在离地不到 22.5 厘米处有两次接触，保留了草丛中的藏物。测试使用初始服装与兵器，没有逐件重走。

### 戏棚和球场的灯牌

到牡丹棚北面的墙下看花枝和绸签。到望火楼下看蹴鞠的记筹，墙上挂有两排木珠。两处各有四种落幕后的模样。手里的异闻册翻回旧折时，街头仍保留当下的陈设。重叙此卷后才复原。

下面的画面检查逐一摆出初景、四种终景，再摆回初景。检查换景后的灯牌是否对应物证，确认纸契和绸签没有新增碰撞。每种保留一张全景和一张细部，共 24 张。在 `-Options` 的字符串内加上 `-LampHour` 可看入夜后的灯色。这个检查直接指定终景，不检验玩家是如何走到这一步的。剧情的实际选择和进度回读由前面的路线另测。

```powershell
$case = 'heronEavesReedsSittingsBills' + (Get-Date -Format 'yyyyMMddHHmmss')
./Tools/play.ps1 -Probe $case -Width 1728 -Height 972 -Offscreen -Hz 30 -Options '-CoreLimit=6 -RiverQuiet -RiverFoley -ShoulderTrace -RecitalTest'
```

### 开发环境的观察

- 在含有制作用 NightHeron 原始模型的环境里执行 `./Tools/play.ps1 -Probe heronEavesReedsGiftsCatchHUD130e -Offscreen -Hz 30 -Width 1440 -Height 810 -Options '-CoreLimit=6 -RiverQuiet -RiverBones'` 和 `./Local/py/Scripts/python.exe Tools/porcelain_grip.py Saved/Checks/heronEavesReedsGiftsCatchHUD130e/Grasp.csv`。两掌分别取 1600、1566 个手套顶点，按腕相对杯瓶的朝向量到回转面的最短距离。鹤首盏、梅瓶各二十六帧，最深约 0.048 厘米。测试不包括装饰性的金边和鹤首。以 24 Hz 和 1080×810 重跑，复查捧物居中、剑匣完整、笺上字不被挡住。
- 采实景用 `./Tools/play.ps1 -Probe heronEavesFolioViews137a -Hz 30 -Width 1280 -Height 720 -Offscreen -NoAudio -Options '-CoreLimit=6 -RiverQuiet'`。原始 17 张彩图、两幅版画与生成说明存放在 `SourceAssets/Prints`。执行 `./Local/py/Scripts/python.exe Tools/glean_album.py --verify` 核对位置、镜头与图片版本。即使位置没有变，布置过周边之后也要复看现场。

- 重新缝制衣料时，运行 `./Tools/ue.ps1 -Script cut_cloth.py -Options '-Complexion -CoreLimit=6'`，在 `heronCowlSoarFlickKeysDash` 与 `heronBankRinse` 运行参数加 `-RiverDress=BankMantle -RiverSeams`。分别换成 `CloudSilk`、`ShadowCoat` 和 `PaintedSleeves`。在相同路段观察袖剑出入、受风、湿泥、入水和攀回堤岸。`silk_strain` 取经向边相对纸样的最大伸长比例。绣样的[图稿](../SourceAssets/Prints/ThreadBook.png)和[绘制说明](../SourceAssets/Prints/ThreadBook.txt)存放在一起。
- `heronEavesReedsTracesHUD104f` 跑完 27 处留物，两组取景各 27 张，重叙 15 次，核对八次局部碰撞变化。回到异闻页可以改找当事人。`heronEavesViewsOnlyHoldWeaveHemlineSelvageBrocadeWeave106a` 同机位复拍，书院束帷的结、穗、立柱与屏画没有可辨平移，垂边局部右移约 5 像素。以 1536×864 比较相隔约一秒的两帧。
- [雨幕与落点](../Tools/shelter.py) 用建模源稿重算当前场景的遮挡，近城和全域两幅各为 4096²，另烘焙听者的低分辨率表。在含有几何源稿的制作环境中运行 `./Local/py/Scripts/python.exe Tools/shelter.py --verify`。挪过建筑或重做山体后先运行 `./Local/py/Scripts/python.exe Tools/shelter.py --both`、`./Tools/ue.ps1 -Script rain_sheet.py -Options '-CoreLimit=6'`、`./Local/py/Scripts/python.exe Tools/check_afterdrop.py`。钟阁高处每升三米沿雨线移一档，雨滴相位也跟着补偿。离视线高度 9 至 11.6 米之间渐隐，防止周期接缝突然显现。
- 用 `./Tools/play.ps1 -Probe studyRainCheckReach106b -Offscreen -NoAudio -Width 1536 -Height 864 -Hz 30 -Options '-CoreLimit=6 -RiverQuiet'` 和 `studyRainCheckReachUncut106b` 同机位拍十处，对照组取消遮挡。运行 `./Local/py/Scripts/python.exe Tools/rain_sight.py 106b`。石窟两处、大殿的绿色标记像素在对照组为 12674、13039、18457，开启遮挡时三处均为零。钟阁里木栏外有雨，钟前留空。此脚本同时抽样环境声使用的遮挡表，不能代替试听。去掉测试着色用 `studyRainReach106b`。

- 试座第一轮发现五席的脚下都有整块桌子碰撞。按桌板、枨子和四腿拆开后，正式图 `heronEavesGuests101a` 中的 125 人、20 条路线、3348 个采样点、五席、十只脚通过，捧书与听讲近景另看。试椅的计算方式和取样见[坐姿记录](../Design/Reading.json)。布边允许在软席上有少量压痕。
- `heronEavesReedsHistory101a` 对应 119 条测试路径、673 次选择、91 折、21 种结局、两处超时、两处催促时离席及 17 个结卷后的当事人位置。这个计数包括重复经过的开头和分支测试。六项异闻各自有独立的状态与结局记录。
- `heronEavesReedsVerses101a` 试过九首和一次重题。沿渠测得行杯距离约 9.29 米。额外简测曾把一首新诗算作重题，现同时核对诗篇逐位记录和翻回首页。常规交互 `heronEavesVisitAll101a` 另完成了 81 次近看、回应与返回。
- 录音抽查见[六部配乐](../Design/EastWind.md)。在 `heronEavesRecitalAssetsUncut95g` 约 94 秒的离线混音中定位十句对白，与原波形的相关系数最低约 0.858。`heronEavesEastWind95h` 约 103 秒覆盖 18 个地点和九次换曲，最低约 0.852。另录了约 120 秒检查循环与重返。录音抽查仍能听到口音和个别读音差异。其后增录至 787 条，未逐条逐字人工听校。

## 观察记录

### 狮馆、两汊与书肆

从城楼下走进酒家，再过街看汤饼和药铺。找街边看舞狮的人打听狮馆。过两条支流后，从观众席的阶梯上二楼，向桩阵看完一轮落桩，再翻开背包看珍玩。在狮头正下方停留或背朝表演都不会收录。进城后沿书摊朝讲堂走，留意店前的陈设和经过门槛时镜头到人物的距离。

```powershell
./Tools/boatwalk.ps1 -Name InkEaves -Render -Include Banks,Branch,Posts,Shoes
./Tools/boatwalk.ps1 -Name InkEaves -Include Gauge,Inner,Outer -Hz 30
./Tools/boatwalk.ps1 -Name InkEaves -Render -Include Crest -Hz 30
./Tools/boatwalk.ps1 -Name InkEaves -Render -Include ClayBreak,ClayKeep,ClayNamed
```

- 每次按时间给测试另起名称，复核过程与玩家的游历分开。后三条故事路线含结局。[故事文本](../Design/Reeds/2_Clay.txt)含具体选项。[支线笔记](../Design/Reeds/Clay.md)梳理三个人的立场、两道刀口和留给试玩者的问题。路径校核见 [reeds.py](../Tools/reeds.py)。朗读沿用角色录音，手记由玩家默读。
- `Gauge` 从每个檐角、坡面、脊心上方向下测玩家碰撞，`Inner` 与 `Outer` 从内外两组房屋的屋檐上分别沿两向跑过屋脊，每段单独设起点。想看画面时选 `Crest`。它在六种屋面上各选一处，去程跑步，回程步行。测高合格仍可能在急转的瓦脊上踏空，三类测试都要做。
- `Branch` 含沿支流游水和上岸，`Posts` 检查两次喝止，`Shoes` 复核二楼观狮与藏品。镜头避开枝叶的占用表由 [river_sightfield.py](../Tools/river_sightfield.py) 在制作机上从原始网格生成。表只为取景服务，角色行走和攀援用关卡碰撞。

### 靠近说话人与独立试玩

这次复核的是含灯牌和近墙取景的 Windows 单人试玩。沿用前一版三十条路线采集的渲染管线。第一次走过虹桥使用新建的游戏目录，未清空系统与显卡缓存。仍是下节同一台笔记本，1920×1080，DX12，限制六核，只跑一遍。以下帧间隔来自游戏线程。

| 记录 | 本次观察 |
| --- | --- |
| 日志起点至片头完全淡出 | 约 38 秒，含引擎与关卡加载 |
| 开始逐帧记录至片头完全淡出 | 20.883 秒，另有 130 条管线在等待，片头中有 4 帧超过 100 毫秒 |
| 从淡出完成至路线开始输入 | 测试等待 3.983 秒，开始输入时有 75 条管线在等待 |
| 操作中的路线 | 15 处，134.96 米，3,314 帧，68.174 秒，约 48.6 帧每秒 |
| 帧间隔中位数、95 与 99 分位 | 20.22、29.63 和 36.76 毫秒 |
| 路线最慢的一帧 | 3.51 秒处，55.22 毫秒。全程共两帧超过 50 毫秒，没有帧超过 100 毫秒 |

按下节的命令替换目录名和路线名。此次标记为 `grainPaceTitleTrace149`。旧记录中的 `ready_clock` 是起步时间。工具现在还列出 `first_street_clock` 和 `wait_before_input_s`，分别表示完全看见街景的时点和自动输入前的等待时间。跳过片头的测试没有这两个数据。

压缩包解到一个带空格和中文名的新目录，通过校验及片头、应答和翻页检查。另一次启动从游戏目录外运行解压后的入口，传入独立用户目录与 `-RenderOffscreen -Seconds=46` 等后台选项，未指定自动路线。能进入主关卡，片头正常结束，市民语音启动，定时退出码为 0。未在第二台机器测试。此前的切换版本检查使用隔离的测试人物，未接触个人存档。

在这次打包的游戏里再跑一次 `heronEavesReedsCastHUD`，保留 98 张图。核到 17 位当事人、22 次移位、六幅尾声、一次抢先作答和一次默不作答。3,403 条肩侧镜头记录都能读到站位表。此处是按测试标记就位后交谈，连续步行和视线复核分别见上文。

### 首次过虹桥（三十条路线的清单）

- 同一台 i7-10870H、笔记本 RTX 3070、DX12，限制六核，1920×1080。独立试玩包从新的游戏缓存目录出发。保留系统与驱动缓存，使用实际时钟，只测了一遍。以下数据只能说明本机这条路线的情况。
- 烘焙时自动滤去一条不支持的管线。启动时打开 386 条，图形 67 条、计算 319 条。日志开始到第一处自动路点约 43 秒，包含引擎、关卡加载和测试等待。逐帧采样的第 20.88 秒片头淡出完毕，自动路线另等 4 秒，第 24.88 秒起步。开始走时尚有 81 项排队。
- 可操作部分经过 15 处路点，共 134.98 米。用时 68.157 秒，3,148 帧，平均约 46.2 帧每秒。游戏线程相邻帧的中位间隔 21.00 毫秒，95 分位 31.47 毫秒，99 分位 40.38 毫秒。第 3.50 秒耗时最长，67.17 毫秒。超过 50 毫秒的共四帧，没有超过 100 毫秒的帧。这一统计不含片头，片头有三帧超过 100 毫秒。
- 换版试验中，旧包的测试角色在新包里读回了 37 件物品、21 个结局、四处灯笺与回音、三张刻印和上次翻到的第四页。另将压缩包解到另一盘符含中文与空格的新目录，核对全部 60 个文件，分别从片头走入街市、在书院问答并合上问札。两次进程均正常退出。尚未在第二台机器或全新 Windows 系统上验证。

复测帧时间时，下面的 `InkEaves` 指用三十条路线清单重打的新目录名。请按实际包名替换。想测首次入城，就先跑这条命令，再测其他路线。

```powershell
./Tools/test_game.ps1 -Name InkEaves -Probe grainPaceTitleTrace148 -Width 1920 -Height 1080 -Quiet -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -RiverTiming -NoRiverShots -RiverTitles'
python Tools/pace_review.py InkEaves grainPaceTitleTrace148
```

### 首次过虹桥（二十条路线的清单）

同一台 i7-10870H、笔记本 RTX 3070、DX12，限制六核，1920×1080。以下均从片头出发，按实际时钟经过 15 个路点，约 135 米。每行只跑一次，分别用空的游戏缓存目录，没有清理系统和驱动缓存。数据来自可操作时段相邻两帧在游戏线程的实际时间差，不能代表其他电脑或其他路线。

| 取样 | 可操作帧 | 中位间隔 | 95 分位 | 99 分位 | 最长帧 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 首次踏地时绑定材质 | 3,265 | 20.66 毫秒 | 29.45 毫秒 | 34.22 毫秒 | 145.53 毫秒 |
| 进场先绑定材质 | 3,117 | 20.99 毫秒 | 31.49 毫秒 | 37.61 毫秒 | 224.57 毫秒 |
| 进场先绑定并提交动态绘制所需的管线 | 3,188 | 20.92 毫秒 | 31.23 毫秒 | 41.35 毫秒 | 71.18 毫秒 |

- 单纯提前读盘没解决起步时的阻塞。引擎跟踪显示，第一团扬尘出现时游戏线程在等半透明物体提交，转向舞狮和舞袖时又有两次各近 100 毫秒的管线创建。带跟踪文件的两次诊断在保存结果后退出码异常，未计入上表。常规运行和单开管线验证都能正常退出。
- 现在从已经注册的动态网格收集真实材质和绘制状态。没有几何分段的也取其覆盖材质，含水下锦鲤。单开 `-ini:Engine:[SystemSettings]:r.PSOPrecache.Validation=2` 的一次复测，片头期间有 31 项晚到或未命中，此后直到走完全程为零。
- 同期录了 20 条路线的稳定管线标识。完成烘焙后，安装包打开 405 条，其中 87 条图形、318 条计算。最后一行实测从记录开始到允许操控约 24.80 秒，仍有 131 项排队。可操作时段 68.19 秒，有五帧超过 50 毫秒，前七秒最高 57.34 毫秒。三次采样的长尾差异较大，尚不能据此推断所有帧都加快了。

在没有使用过的归档名下复测，或注明是重入。要将读数和截图分开，使用下列命令。

```powershell
./Tools/test_game.ps1 -Name InkEaves -Probe grainPaceTitleTrace -Width 1920 -Height 1080 -Quiet -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -RiverTiming -NoRiverShots -RiverTitles'
python Tools/pace_review.py InkEaves grainPaceTitleTrace
```

### 首次过虹桥（十四条路线的清单）

以下是开发机上三次独立目录的记录。使用 i7-10870H、笔记本 RTX 3070、DX12，1920×1080，限制六核。在同一机器上连续测试，没有清空系统驱动缓存。每次从片头出发，经过 15 个路点。因步长取自实际时钟，路线长度在 134.9 至 136.4 米之间。三次都没有重置。

| 设置 | 可操作帧 | 中位帧间隔 | 95 分位 | 最长帧 | 超过 100 毫秒 | 关窗至引擎退出准备 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 引擎默认的全局着色器预准备 | 2,643 | 24.76 毫秒 | 36.25 毫秒 | 386.63 毫秒 | 9 帧 | 23.31 秒 |
| 关闭预先穷举，保留场景请求 | 3,530 | 19.26 毫秒 | 25.39 毫秒 | 161.04 毫秒 | 5 帧 | 0.01 秒 |
| 再加上十四条实机路线的管线清单 | 3,440 | 19.67 毫秒 | 27.76 毫秒 | 142.64 毫秒 | 1 帧 | 0.01 秒 |

这一组的最后一次烘焙从 396 项记录中剔除一项潜在不兼容的管线。开场实际排入 82 项图形、313 项计算。片头等待达到模拟时间的 20 秒上限，从测试时钟开始到允许控制约 24.72 秒，此时仍有 77 项待处理。起步后第 0.34 秒仍有一次明显停顿。这里的退出时间取自窗口销毁和引擎进入退出准备的日志时间差，未计入后续回收。每种设置只跑了一次，不能预测其他机器的首启时间。

### 提前入城和近拍

- 新开一个测试目录，在片头出现约 0.46 秒时由 `heronEavesTitleEarlyHUD` 发出退出键对应的提前入城请求。首次观测在模拟 20.00 秒开始淡出，仍有 319 项管线等待。第二次在 0.68 秒开始淡出，不按键时为 3.43 秒。三次查看了 `In.png` 和 `Street.png`，都能看到主角和茶行。以上为固定步长测试，模拟时间不等于实际等待时间。
- 游戏会在淡出前检查主角模型是否进入渲染场景。若只有其他物件的准备仍未结束，片头仍最多等 20 秒。只有主角未出现时才将等待上限放宽到 60 秒。书院、山寺等远处未进入镜头的物件没有逐项核验。
- 一次不显示片头的独立目录近拍中，场景只画出了面罩、衣片和刀匣。模型骨骼仍在动，单看动作报告未能发现。更新后的脚本让首次绘制等待对应材质。用原设置在另一个新目录复现时，16 张近景均因主角缺失被判失败。按新设置重拍，16 张均有主角。报告里的 `subject_checks` 和 `subject_missing` 分别记录检查次数与缺失次数，只核对主角有可绘制的模型。遮挡、穿插和贴图仍须看图。
- 带 `-RiverTitles`、`-RiverTiming` 或 `-RiverColdStart` 的测试保留正常渲染策略。使用 `-Quiet` 的显卡复核会在检测到独立试玩进程时延后启动。

### 舞绸、放灯和攀墙

用本地浏览器打开[动作选段](Views/Review.html)。慢看“舞绸”时，留意执绸的前臂怎样绕过身体，双臂交接时肘尖指向哪边。看“放河灯”时，可以在灯刚碰水的那一刻暂停，再逐帧看手掌张开。

- 在打包版用 `peonyShowRunSilkHands` 连续测了 2,400 帧。左肘屈曲约 23.59 至 80.06 度，右肘约 16.36 至 75.28 度。两边都未检出反折或越过预定的屈曲平面。
- `riverwalkOnePalms` 取放灯动作中的 322 帧，掌心法线与朝内方向的点积最低为 0.967，拇指朝上的分量最低为 0.711。这里只量持灯的阶段。松手之后手掌会自然分开。
- `cragRoofDelay` 依次取起攀、横移、梁下换力和翻檐共 338 帧，检查 57,460 个腰背弯折点。最急的相邻弯折约 39.51 度，没有测到经线翻到上一行之上的情形。判断下摆是否自然，还要结合实际跟拍画面。

#### 绸带与绸棍

上面的动作选段记录的是较早的绸面。逐帧核对时要把手肘和道具分开看。演员的肘部检验能通过，两条绸带却仍有折回、翻面和脱离绸棍的情况。原来每一段都在追赶绸棍经过的位置，转弯时有一段反过来指向前一段。现在沿绸棍过去的运动方向逐段展开，按弧长控制距离，绸面在转弯时就地调整朝向。靠近棍头的布纹起伏减到零。台下两段近景同时往外让了一点。

在编辑器游戏模式同一支舞的两次跟拍中，按节目时间配对，2,399 帧里 23 根骨骼的坐标和四元数记录相同。每条绸带有 49 道截面，每道 5 个点。下表各取 60 赫兹 2,400 帧，读取已经提交的两条双面网格。关图形另测了 24 和 90 赫兹。画面遮挡和材质观感还要另外看。

| 量到的最大值 | 原绸面 | 新绸面 |
| --- | ---: | ---: |
| 头一道截面中点离棍尖的距离 | 0.91 厘米 | 小于 0.001 厘米 |
| 同一点相邻帧的位移 | 39.87 厘米 | 6.48 厘米 |
| 同一道截面的横向转角，每帧 | 179.98 度 | 11.38 度 |
| 有公共边的两个三角面的法线夹角 | 179.95 度 | 65.06 度 |

在新打的开发版里可按下面的命令重测。名称含 `SilkHands`，加 `-RiverRibbons` 才会采样。要留多份记录，可以把每处的 `SilkHandsReview` 一起换成 `SilkHandsReview2`。用 `SilkHandsSilkCloseReview` 则是连续跟拍。

```powershell
./Tools/test_game.ps1 -Name InkEaves -Probe peonyShowRunSilkHandsReview -Width 1920 -Height 1080 -Quiet -Hz 60 -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -RiverBones -RiverRibbons'
$take = 'QA/Standalone/InkEaves/Saved/Checks/peonyShowRunSilkHandsReview'
./Local/py/Scripts/python.exe Tools/eaves_pose.py --installed InkEaves --check peonyShowRunSilkHandsReview
./Local/py/Scripts/python.exe Tools/ribbon_review.py $take --check
./Local/py/Scripts/python.exe Tools/test_ribbon_review.py $take
```

`separation_cm` 是两条绸之间的保守距离下界。负值只能提示需要细查。近景另按横向视角估算 16∶9 画幅内的顶点占比，从镜头向面部参考点和双手各发一条线段，计数穿过绸面的帧数。面部参考点从头骨位置推算。绸带有时自然掠过演员，检验不要求逐帧都无遮挡。反例只在内存中改动一帧，分别试过偏移握点、翻转绸尾、压扁一个三角面和停住节目时钟。

变帧率下另跑了两次不截屏的演出，分辨率为 1920 × 1080。第二次的节目时长约 39.99 秒，记下了 19 处场面、1,819 帧。每帧游戏步长的第 95 百分位为 26.13 毫秒，最长 33.88 毫秒。左右臂和手的最大单帧转角约 10.34 度。绸面单帧的最大横向转角和位移为 17.65 度、11.73 厘米。按每步实际时长折合 60 赫兹时为 11.39 度、6.46 厘米。这些值来自这次游戏记录，不能推断别处的帧率。

最初两次检查有各自的限制。开启自动截图的一次，最长一步约 129 毫秒，手臂单步转角 28.65 度，未通过 23.5 度上限。关掉截图的第一次，从节目时间 28.838 秒开始，错过了 28.836 秒处的取样窗口，程序记录 18 处，独立检查要求 19 处，故未通过。演出仍持续了 1,808 帧，有 259 次鼓击、8 次火戏。复测应分开看骨架、绸面、场面取样三项。探针在同一帧里先取得尚未递增的行程时间，再读取已经递增的节目时间。变帧率需要按各自的时钟核对连续性。

后来只在自动观戏检查里把入座后的等候由 310 毫秒缩至 80 毫秒，早于首个 240 毫秒取样窗结束。演员、观众席镜头与 19 个场面取样目标都不变。按原先漏记那一场的节目时钟逐帧回放，第一个可用时刻能落在窗口里。改后用编辑器关渲染分别以 24、60 赫兹走完全程，两次均记到 19 处。之前打好的独立试玩包用原检查逻辑。

```powershell
./Tools/test_game.ps1 -Name InkEaves -Probe peonyShowRunSilkHandsLiveReview -Width 1920 -Height 1080 -Quiet -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -RiverBones -RiverRibbons -NoRiverShots'
$live = 'QA/Standalone/InkEaves/Saved/Checks/peonyShowRunSilkHandsLiveReview'
./Local/py/Scripts/python.exe Tools/eaves_pose.py --installed InkEaves --check peonyShowRunSilkHandsLiveReview
./Local/py/Scripts/python.exe Tools/ribbon_review.py $live --live --check
```

### 纸燕、四处放灯和莲座的脚下

编辑器的普通帧率和固定时间步分开检查。这里记录的是 24、30、60、90 赫兹固定步的采样。游戏中用射线测承重面，导出夜鹭骨骼，在制作环境用原蒙皮还原两靴与后膝，不把胶囊中心当作靴底。第一次检查发现第二处放灯和高帧率登脊的进姿沿用过短的混合时间，脚踝峰速分别达到每秒 7.43 和 10.30 米，连走路线原本仍会报通过。

改完后四处渡口和拾纸燕用编辑器回放，莲座用同一版支撑算法的 Windows 隔离包。二十四个完整动作共 6438 帧，4213 帧承重。承重时靴底距测得平面 1.60 至 2.06 毫米，前脚踝漂移最大 0.25 毫米，膝甲最低时压入约 0.39 毫米。跨步峰速每秒 4.371 米，未检出膝反折。数值只针对所测路线的蒙皮与支撑面。保留微小膝甲压力，仍需结合实际遮挡和衣料观看。

```powershell
./Tools/play.ps1 -Probe riverwalkPalmsReview -NoGraphics -NoAudio -Offscreen -Hz 60 -Options '-CoreLimit=6 -RiverBones'
./Local/py/Scripts/python.exe Tools/kneel_pose.py --check riverwalkPalmsReview
```

可将两处名称一起换成 `paperKiteRunPalmsReview` 或 `heronEavesVisitOnlyCasketHandsReview`。显示侧面近景时去掉 `-NoGraphics` 并在 `-Options` 内追加 `-KneelStudy`。

### 左腕和面纱

- `heronCowlSoar` 测带刃起跳。另用 `heronCowlSoarFlickKeys` 在起跳之后发出弹出指令，第二次跳起后收回。实际送入空格、E 和手柄下、左键的按下与释放事件，共八次。两声机簧都必须发生在空中。`heronCowlSoarFlickKeysDash` 在跑动中再测，出刃时速度约 6.26 米/秒。画面采样按手部和衣料网格复算间隙。金属响声的帧差指触发事件，不包含扬声器延迟。
- `heronCowlRipple` 连按检查六次有效动作和机簧防重入。另查急停、起跑，以及右手拔长剑时左手的角度。面纱始终挡住下半张脸，边缘由独立的小片布料随头部运动。

- 左腕的短刃在空心匣中滑行 22.13 厘米。收回时看尖端退回匣口，刃身始终保持原长。按护臂前后两处截面独立裁皮，每道束带的两侧各取 32 个方向，另有金属钉和锁边。弯曲和抬举时，在抬腕和转腕近景里能看见完整的走线。
- 制作机上另以 24、30、60、90 赫兹共 14 组、4,708 帧复核。40 次弹收，手套到伸出钢刃的最小测量间隙约 1.50 厘米。入匣段包围与护臂三角面间的保守下界约 0.72 毫米，完全收回时卡榫离匣底约 1.62 毫米。用 `bracer_fit.py` 在含近景的 15 份抬臂、急停、奔跑、腾空等动作记录上各选 53 个姿势，复算皮带到护臂的最小径向间隙约 1.26 毫米。这里测的是剪裁截面和选中的蒙皮顶点，不能代替逐帧的穿插检查。

![左腕抬起，刀尖离匣，护腕用两道皮带固定](Views/Wrist.jpg)

下面两条制作检查需要 `-RiverBones` 的骨骼记录和原始 GLB。去掉 `--verify` 并只传入近景，可以重新拟合 `RiverVeil.cpp` 中的裁片尺寸。脚本只打印建议值。

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Measure -Tag 42 -Include heronCowlWristStudy,heronCowlSoarFlickKeysDash
python Tools/bracer_fit.py --installed InkEaves --verify heronCowlWristStudyQA42 heronCowlSoarFlickKeysDashQA42
```

### 纸燕和肩上的长剑

- 前倾时掌心向内，拇指在上。站起后右手继续扶住同一根竹骨，将纸燕送到右肩外侧。取下时先接住上一步行走留下的姿态。安宁和主角共用一个交接时钟。
- 制作时曾发现手套在七帧穿过剑身，手掌使用前一帧的握点。30 赫兹下那时右掌偏过竹骨 6.71 厘米。修正后用 24 和 60 赫兹复测。在握紧的样本中，掌心目标与竹骨最大偏差不足一毫米。这是定义的握点之间的距离，无法直接代表每根手指与竹篾的间隙。
- `Tools/kite_guard.py` 按实际手指形变重放左右前臂和手套。60 赫兹这一趟，左、右臂分别有 2,457 和 90 帧足够近，需细看，未发现三角面进入剑身、剑格、柄和背扣的包围盒。这次也抽看了取、背、还三个阶段的实录。手指细节、风筝线和帧间接触仍需肉眼复查。

### 泥中有耳的三份证词

- 让金嫂拿出明早就要刻的碑样，先问「无一人遇难」这句怎么来的。无闻说的是他的手，邹师傅说的是当年他手里的刀。读到最后才知道被水声截断的那句喊话有多容易听错。三家说法与结局边界见[泥中有耳](../Design/Reeds/Clay.md)，含剧透。
- 运行 `./Local/py/Scripts/python.exe Tools/reeds.py --verify`。核过 48 条无断缆、156 条有断缆的选择路径。逐条核对抉择前必经的对白。三种结局保留原来存档的场次与选择标记。全卷六则异闻 258 个说话人页面按回看版面检查断行，最长的一页下沿在 498，进度分隔线在 536。
- 运行 `./Tools/play.ps1 -Probe heronEavesReedsHistoryClayPagesHUD -Offscreen -Hz 24 -Width 1280 -Height 720 -Options '-CoreLimit=6 -RiverQuiet -RiverFoley'`。只在隔离测试的书页索引里逐页展开三人的证词。14 折共 42 页均调出对应语音，起止各有 4 枚钱及 4 件物品，没有开出剧情和结局。取样图中「卖瓜人的刀」「再替他决定一次吗」的最后一行离分隔线最近，约 32 像素。这个用例切页很快，不能用来检验每一句是否播至末尾。
- 另在 1600 × 900、30 赫兹下用 `heronEavesReedsSittingsExhibitsLingerHUD` 运行 13 次近景。用 `Tools/testimony_check.py` 检查该目录的 `Sittings.csv`，掌纹跟随手掌，十种道具的持握采样最大空隙约 1 毫米，最深陷入约 3.3 毫米。抽看碑样、丝线、掌纹与过渡动作。
- 新录 33 段，另有 3 段沿用。发布用句与校订记录分别见 `Tools/clay_readings.py --verify` 和 `Design/Voices/ClayReadings.json`。旧的十二处剪句见 `Design/Voices/ClayEdits.txt`。重新核过 787 条人声、六曲配乐和口型索引。没有改配乐。

### 阁楼和东水门

- 观澜阁先过梁下，再从匾外升高，收镜时反过来。背朝栏杆的玩家有更长的转身时间。旧录像中近裁探测碰到屋面或梁架的帧数为 58。改后在 24、30、60 赫兹下，八种来向与中途退出组合中均未测到穿檐，转头最高约每秒 35 度。
- 东水门先转向汴河，再越过挑梁。按 E 或空格中断时，起身的镜头先减速，越过梁的镜头先降到檐下，再回到肩后。保留原来的茶行登梁、开雾、跃入草车和沿街返回路线。
- 旧版只给控制器设负俯角，测不出鼠标转动后角度换算出的问题。加入一次鼠标纵向输入，实测同一视线在控制器中为 348.273°，在镜头中为 −11.727°。修改前 138 帧里有 15 帧倒置，滚转达到 180°。修订后相同起点的 138 帧没有倒置。再分别测试八种初始角度和八组鼠标输入，30 赫兹合计 6,416 个画面采样，覆盖十次完整环望与六次中途收镜。计入交还控制后的半秒，转向峰值小于每秒 35 度，平移峰值小于每秒 4.84 米，镜头未穿过所检查的城门、挑梁或垛口模型。
- 补测抬头与低头的两个尽头。测试从距极限 1.25° 的位置启步，走鼠标纵向输入、角色绑定和相机管理器，再核对屏幕角度。一次上推后镜头应为 51°，下压后控制器应记作 293°，镜头应为 −67°。包括 ±179.9° 两个朝向，五次完整环望与三次不同时间的主动收镜。
- 只检查倒转会漏掉一次突然拉远。仰角 51°、朝向 −75° 时，肩后镜头从木梁的侧面滑出，碰撞探针突然放开。每秒 30 帧下，在触发前开始计时的 1.100 到 1.133 秒之间，眼点从标高 10.70 米跳到 9.83 米，单帧平移 1.151 米。现在仅在木梁附近限制仰视时的后退距离，仍服从原有遮挡。相同两帧间的位移为 0.008 米，前 1.5 秒最大单帧位移为 0.044 米。
- 编辑器运行的极限角度组在 24、30、60 赫兹分别核对 2,764、3,451、6,902 帧。未检出倒置、穿过木梁或垛口、近裁相交和前方 75 厘米内的遮挡。三组最大滚转 0.0316°，转向最高每秒 34.885°，移动最高每秒 4.839 米。此项几何复核针对城门、挑梁、垛口三类网格。
- 在有原始模型的制作机上，给含此修改的安装包运行 `./Tools/eaves_routes.ps1 -Name 包名 -Include heronEavesBalconyGateTurn,heronEavesBalconyGateTurnMouseKeys,heronEavesBalconyGateTurnMouseLimitsKeys -Render -Lens` 可复核三组数据。鼠标组需要保留名称中的 `Keys`，以免测试框架关闭输入。运行日志按 `BIAN gate approach` 记录八次起始角度。

### 瓦面与镜头

- 选 65 座店屋，每处往返各一次，分别试走、冲刺、斜穿和顺脊。共 520 段、13,390 帧，记录了 3,173,288 个靴面探测射线交点。这四趟的最低靴面点比碰撞面最多低约 1.61 毫米。这个测量对照的是实际碰撞，不能保证靴子完全贴合每道瓦纹。
- 另向下探测 1,053 个瓦坡点与 342 个旧铺山墙边缘点。后者均先碰到瓦面，未直接碰到墙。覆瓦等凸起可比基础坡面高，最大高度差 15.3 厘米。走完 15 座木桥与 13 条步索的往返，再核对遮挡。19 处木垛共试伏低 38 次，114 条观察线被挡住，侧探时有 57 条视线能越过掩体。这些是单人通行及几何遮挡检查，未验证联网竞技。
- 原先从四面入洞的检查都能通过，但照地图标记走，油巷瓷铺有一次落在了洞口边缘。那时绕开门前摊位的横向偏移也移到了屋面路引上。现已分开计算洞心和出店路线。`heronLoftSteps` 按九处标记复核瓦面、落点和通往街巷的出口。`heronLoftStepsPits` 只重走这一段。每次还让半径 47 厘米的球穿过瓦口，以检查标记处的净空。
- 在编辑器中用相同步速重走九个店铺的破洞，每处四个方向。关闭落口引导作对照，记录 4,675 个样本，其中 231 帧看不见胸口，233 帧近裁线碰到店铺网格。引导开启后 36 次进入铺内，这两项均降至零。引导会把镜头收向洞口，落地后逐步回到跟随位置。
- 另测斜冲扭头 36 次、跳起转向 36 次。沿瓦面横跳过洞的 18 次试验都落回对面瓦片，未误切入俯视。手工抽查铺内灯、梁、窗框与角色位置。其他建筑及极端视角仍可能遮挡人物。

### 四处檐铃

- `heronSpirePendants139b` 实拍四塔的二至六层，检查 20 组悬灯。活动部分最大半径约 115.34 厘米，相对中心的最大高差约 137.27 厘米。中轴吊杆另量，最长 316 厘米。重走 `heronSpire139b` 的四座七层塔，100 段上楼、100 段下楼，四处凭栏后均能沿楼梯回到街上。
- 一度误报点灯次序。中止系绸后再次靠近，首声铃在第 7.67 秒，原先第 7.55 秒就开始查灯。改用真正敲铃的时刻，五层逐帧检查。编辑器 24、30、60 步分别测了 763、953、1,909 次。每次都先亮最高层，随后逐层下传，20 组都亮，四处都能重听。24 步暮色实拍查看了月轮塔、含章塔的斜角出檐与云中远眺。固定模拟步长不代表实测帧率。

- 在月轮塔、听潮塔、栖云塔、含章塔分别系绸，之后重回栏边看一遍。从侧面靠近时摄影机向廊内绕柱，再推到手部。转到铃前和转回肩后的速度都算入运动测试。
- 在制作机测 30 赫兹的两组来向，包括距楼阁正向 84 度及背向 177 度进场。八次靠近和回访共 7,264 帧，未测到柱、冠檐及回廊近处遮挡。来回的最大转速为每秒 41.10 度。单看四塔的俯瞰，另测 60 赫兹下最大转速每秒 29.52 度以内，最高移速每秒 3.83 米以内。
- 傍晚取样 1,198 次掐绳动作。近观月轮塔，穿绳、收结和松手可见，交替时近侧手套短暂挡住另一只手的指尖。

### 望火楼滑索

- 望火楼从钟边转到城景，收回肩后时把视线移向滑索。鸣钟到交还控制约 16.5 秒，钟响后可以提前收镜。重录后取 988 帧，回望过程的光轴转速峰值从每秒 87.56 度降到 39.26 度以内。固定时间步每秒六十帧，旧录像中上索瞬间有两帧相差 60.55 度。在这次复核中，上索、滑行、靠岸的最大帧间转角分别为 1.31、0.81、1.81 度。落地时先后脚相隔约 0.10 秒，身体下沉 14.66 厘米，再缓缓回正。先听见踩上泥滩的声音，随后是较轻的第二步和衣料摩擦声。
- 制作机用 `watchGalleryLineReady` 录制从敲钟到落岸的片段，以下命令需要原始网格、前述测量依赖和 `imageio-ffmpeg`。请为这段录像留出 15 GB 空间。451 帧中用钟、柱和梁等五份原始几何检查头、胸、骨盆至摄影机之间的视线。353 帧的滑行和缓冲阶段另查手腕。未发现静态遮挡或手腕出画。抬手近景有 22 帧腰线越过画面上下留白的 3%。动态滑轮、行人等仍要看片。

```powershell
./Tools/record_take.ps1 -Probe watchGalleryLineReadyFilm63 -Start 36.35 -Span 26.32 -Rate 60 -Width 1920 -Height 1080 -Options '-RiverQuiet -RiverFoley -CoreLimit=6 -RiverBones'
python Tools/watch_lens.py watchGalleryLineReadyFilm63 --panorama --check
python Tools/eaves_pose.py watchGalleryLineReadyFilm63 --check
```

### 车路与过街

- 绢车、驴车、染坊马车各有两份送货路线。在车场换路，下一处停靠的位置、停多久和转向后的巡行速度都能变化。驴车穿过城阶下的小门，染坊马车能从西门到栖云塔院。车夫在停靠时会转头看向街边。没有模拟每间铺子的货物装卸。
- 制作机按六条路线的数据检查每段车轴、牵引点的位移。行进方向与车轴前向的最大偏差为 0.473 度，牲口朝向与牵引点位移的最大偏差为 0.356 度。在 266 个沿街物件的约 271 万个三角面中，未测到车辆包围盒与街景相交。用 `heronCoachBywayRoad` 在引擎中另查 17,523 个位置的碰撞与路面高度。
- `heronCoachBywayCircuitWards` 从支路开始，`heronCoachCircuit` 从原路线开始。分别连续模拟 705 秒和 387 秒。检查停靠时滑移、避让玩家后重新起步、行人和车辆之间的间隙、行人路径是否突变。使用固定开场。普通游玩随机选路，不能覆盖所有相遇次序。
- `heronCoachCurb` 和 `heronCoachCurbTalk` 在舞狮场边检查两种相遇次序。前一组范婆婆带着孩子留在路边，后一组二人已走入车道，车夫停住让二人先过。

#### 油巷檐下的镜头

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Lens -Include heronCoachVerge,heronCoachVergeWalk
```

沿街的铺柱、灯笼和招幌会伸到走廊外侧。跟随镜头在它们靠近视野时向主角收拢，移开后恢复。不会改变行人、车马或玩家的碰撞。不同缩放和朝向的铺子各自在本地坐标中计算。

- 制作机检查需要源建筑和上文的射线检测环境。去掉 `-Lens` 可单独检查独立包的两条路线，各保存 38 张截图。测试沿用第三人称相机，站在油巷两处朝铺面方向转镜，俯角和离铺距离不同。后一条在转镜的同时让主角退向柱子或灯笼，再往回走。优先比对 `Verge0_08`、`Verge1_16` 和前后的画面，走动时另看 `Verge0_09` 与 `Verge1_10`。
- `Tools/verge_lens.py` 用实测相机位置、视野和角度，逐帧比对帽顶、背心、镜头前方四角和相邻两帧间的路线。只检查周围固定建筑和物件。移动中的行人和驴车需看实机画面。`heronCoachSalt` 用独立的跟车机位检查车夫和缰绳，无法代替玩家视角。

## 其他市井路线

以下是较早一版的记录，用来对照本次复测。原始测试使用独立存档。

| 观察项 | 路线与实测 |
| --- | --- |
| 破袖、绣片与衣摆 | `heronWornCourt` 留下 16 幅院中画面。跟随机位另查 `heronBehindHUD`。迎风时两侧碎袖各自摆动，袍脚透孔可见后景。 |
| 沾泥与冲洗 | `heronBankRinse` 跑过河岸后，双靴和两侧袍片的共同沾泥值分别约 0.75 和 0.73。游水 4.07 秒后归零。补线、破洞和褪色的鹭纹仍在。 |
| 地表与河面 | `heronBank` 35 次落脚中有 15 步石路、12 步泥地、8 步浅滩。检测到 20 个印痕、120 粒泥屑。`eddyFluxEastMillTouchFinishReeds` 游过约 73 米，划水 26 次，上岸一次。 |
| 挥剑和破碎 | `heronBladeChase` 接到第三式。`heronShatter` 碎罐 4 只，斩断两丛花叶，在木柱、砖石各留下 3 处受击反馈。承重结构保留。 |
| 守卫和行人 | `heronWard` 捕捉到 2 次喝止和 18 名退避者。`heronWardKin` 另查家长护住孩子及复行。马车的让路和拐弯由 `heronCoachCircuit` 复核。 |
| 登楼和攀援 | `heronSpireJourney` 从街道往返三座塔各一次，均抵达最高层。`cragRoofDelay` 测一个挑檐处的攀跃。另查过墙角、桥墩等路线，未逐面覆盖全城。 |
| 舆图和市井 | `brushAtlas` 复核选点、缩放和路引，`dyerMillFlowAskRun` 往返染坊，`watchGalleryLineReady` 复核钟声和滑索声。`peonyBoxAllShadeStoryKeysGoldCarpRun` 有两场表演、三次入球。 |

另用 14 组步态轨迹检查急转、短步、疾跑及不规则帧间隔。13,334 帧中记录 53,336 次膝肘弯曲方向检查，未检出反曲。靴面最低点曾低于地面约 1.1 毫米。重点看实机的急转、低速换脚和临水的台阶，数值只能覆盖已经取样的动作。
