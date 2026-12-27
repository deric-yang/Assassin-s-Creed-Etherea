# 怎样更新汴京舆图

游戏按当前三维场景计算侠客、地点和迷雾的位置。画上的山水街巷由实机轴测图重新绘成。移动玩家或点亮望点时可以即时更新。兴建新区、改动河道或山形后要重新测绘和作画。

## 增建城区

在 Windows 上从 Bianjing 工程根目录执行下列命令。仓库包含当前原画、登记表和引擎纹理。

1. 先走通新街巷。在 `RiverAtlas.cpp` 登记地点，检查 `RiverPilgrims.cpp` 的站位、`RiverMist.cpp` 的分区及望点。城域边界变化时，在 `RiverSurvey.h` 调整取景。执行 `./Tools/build.ps1`。
2. 执行 `./Tools/survey.ps1 -Capture`。测绘镜头单独装入全部地表分区，并检查实例数，排除地下街市。游戏会输出一幅不含地名和玩家标记的正交图，大小为 3072 × 1728 像素。程序取全部地点和九个空间参照点，核对舆图计算与引擎投影结果。最大误差达到一像素就要先查镜头。
3. 查看轴测图。按新布局修改 [绘图说明](../Design/Survey/City.txt) 中的河道、地形和定位点。用刚截的图做图生图，维持画幅、比例、主要桥路和塔院位置，以绢本淡墨和薄设色重绘。地名、印章、光点由游戏后加。把画存为新的 PNG，例如 `QA/CityNext.png`。逐处比对桥、塔、院落及人物所在的河岸。
4. 执行 `./Tools/survey.ps1 -Apply ./QA/CityNext.png`。执行前先把上版底图、画稿、说明和登记表归档到 `Design/Survey/` 下的新目录。脚本会用本次底图和画稿更新工程，导入纹理，运行十二处望点的开雾检查，并将校验值写入 [登记表](../Design/Survey/Registration.json)。查看输出目录中的 `Atlas0.png` 至 `Atlas12.png`、局部图和书院详图。坐标误差只能说明投影是否准确。若画上的路与实景错位，须调整画作或镜头后重测。少量连续偏移可在 `RiverInkRegister.inl` 中按椭圆中心与半径（米）、纸面改变量（折算到 1672 × 941 的统一坐标）逐区校准，改动后重新编译，运行 `./Tools/survey.ps1 -RefreshPins`，复看十二景及路书。新画若已对准，要撤掉旧校准。
5. 运行 `./Tools/survey.ps1 -Verify`。把关卡、原图、绘图说明、登记表与纹理一并提交。打包时也会提醒检查过时的版本。检测覆盖关卡文件、街巷、屋顶、山台、塔院、相机和地点代码。四塔的各层和塔顶、寺院与学舍的屋壳、山壁和新水道即使沿用旧文件名，导入后也会重新校验。小件装饰的影响仍要对照天际线判断。

## 从白塔到水窗

第十二稿的[作画底图](../Design/Survey/TwelfthStudy/Survey.png)收录了 1,073 批、2,767 件地表构件。补齐井口石壁、面具架、牛马石刻与还名龛后，[新轴测图](../SourceAssets/Handscroll/Survey.png)收录了 1,089 批、2,798 件。镜头容纳七十六个地点和九个参照点。白塔旁的石阶和两盏红灯通往借面井。井下街市另绘，行人要从地面入井。河水转弯处，岸边的窗是琉璃坊，远处四层挑廊围着丰乐楼。东边的绮霞台以金环为记。

`python Tools/check_ink_marks.py` 分开检查两件事。先在两米方格上核对校准时的局部面积变化，避免把整条街折回来。再把三十个地面或楼层位置投到画面上，和手工量的地标比对。这张 1672 × 941 画稿上，中心距离平均 3.78 像素，最大 11.22 像素。它们包含了绘图时的构图偏移。换画稿后需要重新量地标。实机打开舆图时，印记还会互相让位，鼠标碰撞与传送需要在游戏里另测。

### 重画后的定位

1. 以左上角为原点，在统一到 1672 × 941 的新画上量出塔基、桥面、商铺、灯洞、楼层等位置。先用游戏里同一处的坐标配对，在 [check_ink_marks.py](../Tools/check_ink_marks.py) 更新画稿的 SHA-256 和 `LANDMARKS`。误差限按地点大小设定。不要用拟合输出倒填测量值。
2. 可用 [fit_ink.py](../Tools/fit_ink.py) 预估位移。制图机使用 NumPy 2.5.4 和 SciPy 1.18.1。游戏与游览手册不需要这两个库。先用旧表或调整过范围的表作底，输出到一个新文件。例子重做本稿。

   ```powershell
   ./Local/py/Scripts/python.exe Tools/fit_ink.py QA/NextRegister.inl --basis Design/Survey/TwelfthStudy/Basis.inl
   ```

3. 更换画稿时加上 `--sheet QA/CityNext.png`。工具同时约束印记距离、街道朝向和拉伸程度。若有超差，先比对原画和底图，检查控制区域的中心与范围。最后仍要用两米网格核验全图。核对后把结果换入校准表，按上文重新编译并导入新画。在地图上从借面井走到白塔，沿两座桥过河，放大丰乐楼，观察金线会不会突然回头。

## 白事巷与小春台

白事巷有两座入口，低街入素雪纸扎铺，拾阶向西进万年棺材铺。中间的冥器铺后院挨着青泥窑，继续走是后池。丰乐楼的小春台在三层西阁，走回廊，绕回西侧，穿花屏进门。

揭开白塔和丰乐楼一带的云雾后，翻到相应铺面或楼层，会展开一页小图。白事巷图中可以直接点三家铺名或寄魂堂，按 **E** 设路引。从地面去鬼市要先到井边借面。进入巷内，金线随脚下的路改画。遇到朱印，尖朝上就上阶，朝下就下阶。青泥窑楼上是封泥库，糊作间楼上是留样阁。上了楼再看小图，屋名会跟着楼层变。 [白事巷的院落和支线路线](Design/WhiteAlley.md)另记各院落的入口、楼层和在场人物。

[院落和楼层底稿](../Design/Survey/FoldedPlan.png)由 [folded_survey.py](../Tools/folded_survey.py) 按游戏内的屋界、梯口、走廊、舞台与茶席位置测绘。[合页画稿](../SourceAssets/Handscroll/TwoLeaves.png)用 OpenAI ImageGen 在底稿上绘制。[两页的记录](../Design/Survey/TwoLeaves.json)保存说明与校验值。原点和楼层判定在 [RiverDoorway.h](../Source/Bianjing/RiverDoorway.h)，步行线路在 [RiverDoorway.cpp](../Source/Bianjing/RiverDoorway.cpp)。改铺面后用 `./Local/py/Scripts/python.exe Tools/quarter_plan.py --carry` 从室内布置表更新印记，用 `./Local/py/Scripts/python.exe Tools/folded_survey.py QA/PlanNext.png` 另存底稿。如需重绘，更新两幅图和记录，再用 `./Tools/ue.ps1 -Script import_folds.py` 导入。重编后用 `./Tools/boatwalk.ps1 -Include Folded -Render` 核对指引、楼梯、铺名点击与未开雾状态。

## 丰乐楼的四张楼内图

登上临水一侧的望点，开雾后在丰乐楼处翻开楼内图。按地址分为三层西花厅、二层正台、三层东绛绡院、四层云津汤院。三层两翼隔着天井，分图略有重叠。先看画面上的方位标和楼层，再选页签、按 **E**。金线会沿走廊转到正确的一段楼梯，抵达目的地后按 **E** 和当地人交谈。问门口迎客郎也能走这四条路。他只临时指路，离开、抵达或开图后恢复原先的标记，尚未探索的地方仍有云雾。

这次对照五栋相连楼阁的[正交测绘记录](../Design/Survey/TwelfthStudy/Halls.json)，逐条校对了新增的室内布置。城图上的楼阁外轮廓和望点没有移动。楼内图使用[实测底稿](../Design/Survey/FourHalls.png)和[对应的画稿](../SourceAssets/Handscroll/FourHalls.png)。重新测量可用 `./Local/py/Scripts/python.exe Tools/fengle_survey.py QA/HallsNext.png`，比较[定稿时的布置](../Design/Survey/FourHallsAsBuilt.png)，再核对[差异记录](../Design/Survey/FourHalls.json)。[画面投影](../Source/Bianjing/RiverDoorway.h)与[楼内步道](../Source/Bianjing/RiverDoorway.cpp)共用地址。用 `./Tools/check_fengle.ps1 -Include Guided,Welcome` 分别检查已解雾和未解雾的走法。仍需用全城的十二轮开雾试验检查图钉的可见性。

## 小范围校核

### 借面井与背街灯火

从[原稿](../Design/Survey/TwelfthStudy/Survey.png)和[当前实测](../SourceAssets/Handscroll/Survey.png)对看，白塔左上方的入口多了一片树冠和石龛，入井方向、河道、街路和远处的楼群没有变。地图仍用第十二稿。背街灯具在地下，不计入地表测绘。两层院落图上另画有三十盏灯的位置，见[白事巷](Design/WhiteAlley.md)。

[井口复核记录](../Design/Survey/TwelfthStudy/Well.json)保留两次底图、改动的网格与上次井口陈设的指纹。核对时还原旧井口的八行记录、扣去单列的地下引路灯，检查剩下的街坊表能否逐字还原。这个记录只对应这一次补景。以后移动街口、增建楼层或改变山形，仍须从新测绘开始。


街巷和底画都没变，只在现有街道新增人物或印记时，重编后执行 `./Tools/survey.ps1 -RefreshPins`。它会检查十二次开雾、各区能选中的条目和总数。只要地形、相机或画作的校验值改变，这条命令就无法代替重绘。最后仍需执行 `./Tools/survey.ps1 -Verify`。

桑坞、竹涧、草市与燕尾坡共用 `RiverSpring.cpp`。街道坐标和人物动作原本写在一起，所以绣娘原地转身也会触发重测。这种情况下，先保留登记时完整的旧源码、底图和登记表，执行 `-Capture`，逐处检查新旧实景。再运行 `-RefreshPins` 拍十二次开雾。若提示该文件改变，核对后可以执行 `python Tools/ink_index.py --refresh-pins 新的开雾测试名 --prior-cast 旧源码位置`。它核验旧文件指纹、新底图和开雾实测，只接受出演者朝向角的字面量变化。改动坐标、体型、道具、道路或其他底图输入仍需审核布局和重绘。最后运行 `-Verify`。第八稿画成后，桑坞的读书人从面对木板改为面向缫车，保留了[作画时的登记表](../Design/Survey/EighthStudy/Registration.json)。

第九稿有一处铺路修整。渡口步道沿用同一个网格、材质槽和摆放位置，把过亮的素色石板换成磨过的石面。常规建城时由 [dress.py](../Tools/dress.py) 指定。已经测绘好的旧关卡可由 [punt_stone.py](../Tools/punt_stone.py) 单独更换这个材质。保留[此前的登记表](../Design/Survey/NinthStudy/BeforePaving.json)和[编辑器记录](../Design/Survey/NinthStudy/Paving.json)，重新执行 `./Tools/survey.ps1 -Capture`，对照旧图和新底图，进游戏沿河走一遍。确认仅铺装表面变化后，重新拍十二次开雾。用 `python Tools/ink_index.py --refresh-pins 新的开雾测试名 --prior-paving QA/Paving.json` 核对前后关卡指纹、材质替换、地标和新底图，再执行 `./Tools/survey.ps1 -Verify`。此检查只用于这次铺路，不能替代变更布局后的重绘。

《泥中有耳》联名结局中把五个字移到两道绳之间，碑座的位置和外形没动。[改字前的登记表](../Design/Survey/NinthStudy/BeforeLetters.json)与第九稿的登记表比对，除碑上这块网格，其他场景文件、地点和画作校验值均相同。为确认山水、道路和桥梁没有变化，再拍全景，与铺装修整后的底图同幅对照。第九稿归档的底图和开雾记录均为改字后重拍。

### 闻钟阁的三种结局

[翻签前的登记表](../Design/Survey/NinthStudy/BeforeTally.json)保留了初始校验值。更换的是结卷后摆上碑座的三种陈设。闻钟阁、寺外的山道和石座位置都未移动。重新拍摄全城轴测图，核对全部七十四个投影点，沿用第九稿画作。近看木签时的运镜和人物指引也一并核对，重走了十次开雾，检查六十五个地点和三十七条屋顶标记。

### 狮馆南廊的视线

第九稿沿用了原先的画面构图。修整树篱后重走了水岸，长庆狮馆又添了接鼓的位置。收紧彩旗时保留了两端绳结，旗尖向上收，给最后两根低桩留出视线。书肆街也共用这串旗。可运行 `python Tools/gallery_window.py` 和 `./Tools/boatwalk.ps1 -Include Answer -Render`，对照落脚和鼓槌。

[修整前](../Design/Survey/NinthStudy/BeforeHedges.json)与[收旗前](../Design/Survey/NinthStudy/BeforePennants.json)的登记表保留了原始校验值。收旗前后的场景清单中，只有 `SM_ManeSpan` 改变。街巷、河道、建筑位置和望点都在原处。重新拍摄了全景和十次开雾，核对过实景，保留原画。新增区域或移动建筑时仍要按上面的步骤更新画作。

## 在浏览器中对照

在本地仓库中可直接打开 [Tools/ink_view.html](../Tools/ink_view.html)。要带走单独的文件，从仓库根目录运行 `python Tools/ink_view.py --base-only`，双击 `Distribution/Films/InkStudy.html`。左边是实机轴测图，右边是水墨画稿。拖动中线可对照屋脊、渡口和寺院，放大后拖动图面可移图。画稿为非等比构图，个别檐角和山脊经过取舍。核对印记用游戏输出的注册误差。

在保留了登记表所列实机截图的制作机上，运行 `python Tools/ink_view.py` 生成 `Distribution/Films/BianAtlas.html`。选“登高开雾”，用左右键走完当次记录的十二个望点。初入和每次登高各有一张实际画面。脚本先核对登记表、测试结果、地点计数和遮蔽率。画面取自制作机的独立游历，不会改写玩家的进度。每次采纳新画稿或更新地标后重新执行一次即可。两个文件都可离线使用。

## 赏画

打开舆图后按住鼠标右键或手柄左扳机，暂时收起印记、地名和路引。左键拖动、滚轮缩放和移动键仍可使用。松开后在相同位置恢复。此时不会选中画上隐藏的印记，也不会替玩家登高开雾。

## 寻人和探物

异闻册卷首页按 **Q** 选人，**回车** 循迹。开雾后，舆图用金线和「寻」印标出当事人现在的去处。旧折里仍写着当日的位置。想改找另一个人，回卷首页换人。指引选到的人会和异闻一同保存。城中有一件小镜子，佩在身上时，已开雾地区未收的藏物也会显出金色小印。按住鼠标右键赏画可暂时收起这些印记。

## 飞檐图

- 舆图中按 **F** 或按下左摇杆，查看已开雾的木桥、步索和落口。按左右键换路，**R** 选最近一条，**E** 设路引。再次按 **F** 或 **Esc** 返回原来的街巷图视角。合卷后看上方的路引。第一根缆桩和另一头相差几层时，记得看清上下方。
- 线条取自 [Lofts.json](../Content/River/Data/Lofts.json) 的三维节点，与通行碰撞、落脚取样和 [Blender 木作](../Tools/bian_trusses.py) 共用 [trusses.py](../Tools/trusses.py) 中的测量数据。落口的图标位于瓦面。程序同时检查檐下出口、通道两端和沿途各点的区域，任一处仍有雾便不能点选。
- 增删通道或改变走向时，重新生成木作、碰撞和测绘。核对 [RiverRoofIndex.cpp](../Source/Bianjing/RiverRoofIndex.cpp) 上的数字与通道顺序。只改文字或定位逻辑时，运行 `./Tools/survey.ps1 -RefreshPins`。单独检查键鼠切换可用 `heronEavesSlateHUD`，这条检查模拟开雾状态。十二处望点逐一解锁由 `heronEavesChartHUD` 另测。

## 当前图卷

- [复核底图](../SourceAssets/Handscroll/Survey.png)取自 `heronEavesSurvey20261226231531`。纵向跨度 385 米，宽高比为 16 比 9，横向约 684.444 米。镜头俯角 38°，朝向角 −165°，画上北方朝右略偏上。中心、两层高度的四隅及 76 个地点共 85 处校核，坐标换算与引擎投影最大差 0.00029 像素。绘画的偏移要另看实景。密集处用引线排开重叠的图签，目标保留实景坐标。
- [第一稿](../Design/Survey/FirstStudy/) 曾在虹桥下游多画了一座桥。[第二稿](../Design/Survey/SecondStudy/) 保留了此前的四塔城区。两岸拓建后转动镜头，纳入农田、山口和四处小院。[第三稿](../Design/Survey/ThirdStudy/) 保存了扩建两岸时的版本。[第四稿](../Design/Survey/FourthStudy/) 保存了调整瓦坡、连桥和步索后的版本。[第五稿](../Design/Survey/FifthStudy/) 调整山体、窟室、讲堂、曲水与四塔。[第六稿](../Design/Survey/SixthStudy/) 的月轮塔和书院重叠较多。[第七稿](../Design/Survey/SeventhStudy/) 露出塔后的讲堂。[第八稿](../Design/Survey/EighthFinal/) 记录山寺与崖顶小殿。
- [第九稿](../Design/Survey/NinthFinal/City.png) 用更淡的青灰画山路、用赭红点出戏台与狮馆。左下方的小河穿过双汊埠，石桥旁的空院是长庆狮馆，院心可以看见梅花桩。从月轮塔往虹桥看，书肆街在书院和桥市之间。登高时可借虹桥、东门和河口辨方向。画中街巷有伸缩，图签仍然跟着实景移动。
- [第十稿](../Design/Survey/TenthFinal/City.png) 依据当时的轴测图重绘。南面的重檐望楼和北面的钟楼分守东水门两侧。书肆街新添烤饼和面馆两枚印章，哪一家在跟前，沿图上的引线看。西山坡上补入石阶与树丛。画上的烟、檐和水巷略有夸张，确切的出入口以实景为准。
- [第十一稿](../Design/Survey/EleventhFinal/City.png)画出两岸水窗和山坡上的绮霞台。[第十二稿](../SourceAssets/Handscroll/City.png)重绘洞口的松石和长阶，展开丰乐楼四层挑廊，另添白事巷与小春台的两幅局部图。
- 对照绘画和底图后，在[校准表](../Source/Bianjing/RiverInkRegister.inl)写入中心、半径和墨迹偏移量。六十四处校正覆盖河谷、塔寺、虹桥、两岸村郭、食铺与城楼。游戏将相同的连续变换用于游人、临时人物、雾、道路和印记，北针在玩家身边取向。地图书签仍然去往原来的三维坐标。路书读取同一份数据。[核对脚本](../Tools/map_fit.py) 每两米抽样一次局部面积变化，第十二稿相对正交底图约在 0.524 与 1.746 之间，采样未见反向。
- [云气](../SourceAssets/Handscroll/Clouds.png) 单独绘制，投到考虑地势高低的网格。每次新开游戏，全城重新起雾。已收藏的灯笺和拓印不会揭开地图。未开雾的普通地点无法点选、悬停或翻到。十二个望点仍可辨认。每处望点第一次环望后自动展卷，云气的纹理随画心向左右分开。旧雾与新雾按地区分别计算，已经揭开的街巷始终可见。约两秒半后云气停住，视野退回全卷。玩家可以提前接管移图或收卷。
- 全图上地名、路引和开雾进度分开显示。未指定路引时，优先提示本区的未解锁望点。在已开雾区域参考距离和游览记录推荐地点。距离按原始三维位置计算，画上引线移开的印章不影响推荐。
- `heronEavesChartHUD226a`、补景后的 `heronEavesChartHUD228a` 与补查举杯客人后的 `heronEavesChartHUD20261227001947` 分别逐区登上十二处望点，检查了 988 次路引候选、329 次未开雾翻页。37 条檐路在 13 次开卷时逐条检查，共有 97 次因仍在雾中而隐藏。图上采样遮蔽率从第一处的 97.36% 降至第十一处的 23.77%，再降至零。已复看全图、局部图和书院图。落瓦口的图签指向屋面实洞中心，出门后绕开铺位的指引单独定位。[第十二稿校核记录](../Design/Survey/Registration.json)

第九稿的东门三家铺子增加了能亲手用的汤壶、面案和小秤。[旧底图](../Design/Survey/NinthStudy/BeforeCounters.png)与[旧登记表](../Design/Survey/NinthStudy/BeforeCounters.json)记录改动前的位置。重拍全城底图后，三处铺面之外的测绘文件没有改变。三件旧物与胡二伯的信不另占图签。寻人时可沿原来的铺子与渡口走，当时沿用了第九稿画卷。

## 醒狮馆转角与第十稿复核

醒狮馆的两处梯顶原先各有一段木板盖住侧廊面板。现在托木仍然承重，上层面板止于廊边，转角短栏和楼梯共用柱头。目测可从馆内登两侧楼梯，贴近栏杆转进侧廊，再原路下楼。核对前后的[两处尺寸记录](../Design/Survey/GalleryLandings.json)和[实机路线](../Design/Boatwalk/Seams.txt)。

改动都在檐下。原图的地形、建筑外形、街巷、路标和通行区域没有改变。按原机位重新截取[全城实景](../Design/Survey/TenthFinal/Survey.png)，逐项核对原有的 76 个定位点。第十稿保留，原先作画用的底图和登记表存于[第十稿作画记录](../Design/Survey/TenthStudy/)。

在带有美术源文件的工程中，运行 `./Local/py/Scripts/python.exe Tools/landing_fit.py` 检查两侧楼梯、连廊、沿河铺地与书院平台。用 `./Tools/boatwalk.ps1 -Include Seams,Banks -Render -Hz 30` 检查实机行走。两项检查各自负责面板、扶手位置和实际通行情况，仍要观察转角近景。

`ink_index.py --refresh-pins` 的 `--prior-gallery` 参数只用于这次校核。需要同时对上旧登记表、重测底图、实际导入的模型、碰撞布置以及两个接头范围以外的三角面，还要重新检查十二个望点的开雾。改建街道和增建城区仍按上面的作画步骤执行。

## 图画和题字出处

- 第十二稿依据[井口补景前的实机轴测](../Design/Survey/TwelfthStudy/Survey.png)与[第十一稿](../Design/Survey/EleventhFinal/City.png)使用 OpenAI 图像生成工具重绘。[作画说明](../Design/Survey/City.txt)记录了松石、借面井、绮窗与挑廊的处理。
- 第十一稿使用[新轴测图](../Design/Survey/EleventhFinal/Survey.png)和[第十稿](../Design/Survey/TenthFinal/City.png)两幅参考，以 OpenAI 图像生成工具完成[画作](../Design/Survey/EleventhFinal/City.png)。[绘图说明](../Design/Survey/EleventhFinal/City.txt)记录了新街、堤岸和远山的处理方式。
- 第十稿以[作画时的轴测图](../Design/Survey/TenthStudy/Survey.png)和[上一版原画](../Design/Survey/NinthFinal/City.png)为两张输入，用 OpenAI 图像生成重绘。《[绘图说明](../Design/Survey/TenthFinal/City.txt)》记录了构图和配色。[第九稿归档](../Design/Survey/NinthFinal/)保留了画稿、全城实景、登记表、校准表和绘图说明。
- [第九稿作画时的底图](../Design/Survey/NinthStudy/Survey.png) 来自当时的轴测截图。将[底图缩样](../Design/Survey/NinthStudy/Reference.jpg)和[第八稿](../Design/Survey/EighthFinal/City.png)一同交给 OpenAI 图像生成重绘。之后在远山加栈道、岩层和树丛，重新截图校核。远处小径和隐在林下的檐角都有省略。四塔与桥路的形制、通行处以实景为准。[云气说明](../Design/Survey/Clouds.txt) 单列。
- 片头以本作侠客、出剑瞬间和虹桥为依据。[绘图说明](../Design/Survey/SwordDance.txt) 同目录下的三幅参考图来自 `heronCowlE4c/Near`、`heronEavesFrontE11c/Sword05` 和 `heronEavesFrontE11c/Rainbow`。游戏另行绘制泼墨题名、英文副题和操作提示。
- 字图由 [ink_names.py](../Tools/ink_names.py) 生成。[字体出处](TYPE.md) 按字体列出。Windows 启动画面取自游戏题页的实际渲染帧。
