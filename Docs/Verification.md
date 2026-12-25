# 《汴水听澜》试玩复核

这里记录 Windows 开发版能重走的路线，操作说明见[游览小引](Walk.txt)。画面、动作测量与运行速度分开看。固定时间步 60 赫兹表示每个模拟步长是 1/60 秒。评估实际帧率时关闭固定时间步。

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
