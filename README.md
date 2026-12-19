# Assassin-s-Creed-Etherea
刺客信条-宋，基于UE引擎由GPT全程开发的开放世界RPG类游戏

## 汴水听澜

![月轮塔前的侠客](Docs/Views/Court.jpg)

《汴水听澜》是这个仓库里的独立原创试玩工程，项目名为 **Bianjing**。游戏借《清明上河图》的河道与桥市铺开一段虚构的汴京春游。现在可以在街市中自由行走、攀墙、游水、试剑、登塔，沿途还有街坊的小事和十几处可参与的表演与手艺。玩法仍在开发。

### 第一次入城

从茶行走到虹桥头，看看河里的船怎样过桥。按 **T** 入暮，走到桥上放一盏灯。下桥沿泥岸快跑，河水会洗去靴子和外袍沾上的湿泥。过桥到东水门，留意门下的长矛和城头来回走动的卫兵。

| 操作 | 键鼠 |
| --- | --- |
| 移动和环顾 | W A S D 配合鼠标，左 Ctrl 慢行，左 Shift 疾跑或加快游速 |
| 跳跃与攀援 | 空格跳起或抓墙，抓稳后用方向键攀移，E 松手 |
| 游水 | 入深水自动游动，靠岸前进或按空格上岸 |
| 出剑与还剑 | Q，鼠标左键或 J 挥剑，顺势连按可接三式 |
| 交互 | E 跟随画面提示，右键近看 |
| 舆图 | M 展卷，点朱印或左右选景，E 留下路引，滚轮缩放，Tab 切全图 |
| 衣着与视图 | C 切换长短装，H 看指引，Tab 隐藏界面，Esc 返回 |

另见[游览小引与手柄操作](Docs/Walk.txt)。

### 值得绕路的地方

- **西岸瓦舍**　向北过苇桥，找双鲤鱼灯。戏棚里有走索、舞绸和喷火，楼座也能看。到对面蹴鞠场接球，瞄准金线射门。
- **绢市和东水门**　在鼓边借槌为舞狮伴奏。剑会碎陶罐、斩落花叶，劈在木柱和砖石上会留下刻痕与碎屑。建筑主体保持完整。附近的路人会躲避或掩面，卫兵见到挥剑会挺矛喝止。
- **月轮塔、听潮塔、栖云塔**　按 M 选一座塔留下路引。从院门入塔，沿回梯上七层，到檐下系绸听铃。再按 E 可回望来路。

![走出院门时的外袍、剑架与跑动](Docs/Views/Coat.jpg)

衣摆和碎袖分成八片布，随脚步、急停、阵风与入水而改变。左肩和袍脚保留手补的针脚。下图依次是平常、跑过泥岸和游回岸边的袍脚，取自引擎渲染画面。

[看一段约八秒的行装近景](Docs/Views/Weathered.mp4)　镜头从肩甲下的碎布移到袍脚，随后跟上侠客的脚步。

![入水前后与袍脚泥痕](Docs/Views/Hem.jpg)

### 从源码运行

仓库包含 C++、配置、设计数据和导入后的 Unreal 资源。Windows 试玩包如已在本地生成，可直接打开完整的 `Distribution/NightHeron/Windows` 目录中的 `Bianjing.exe`。不要把启动文件单独移出目录。

从仓库构建需要 Windows x64、Unreal Engine 5.8（开发环境 5.8.4）、Visual Studio 2022 的 C++ 游戏开发工具和 Windows SDK。建议用较短的本地路径。以下命令在 PowerShell 里从仓库根目录执行。若引擎安装在其他位置，把第一行改为包含 Engine 子目录的路径。

```powershell
$env:BIAN_UE_ROOT = 'D:/UE_5.8'
./Tools/build.ps1
./Tools/play.ps1 -Width 1920 -Height 1080
```

打包和复核可以分开执行。首轮会编译游戏并烘焙资源。

```powershell
./Tools/package.ps1 -Name NightHeron
./Tools/test_game.ps1 -Name NightHeron -Probe heronWornCourtLocal -Quiet -Hz 60 -Options '-CoreLimit=6 -RiverSeams'
& './Distribution/NightHeron/Windows/Bianjing.exe'
```

如需复核一整组互动，可以在打包后运行下列脚本。默认会用单独的测试目录。第一条复核动作、沾泥与冲洗、剑招和破碎、卫兵、舆图和滑索。第二条会在后台渲染院中近景、河岸和舆图，便于查看画面。去掉 `-Quick` 或 `-Include` 可检查全部路线，详见 [试玩复核](Docs/Verification.md)。

```powershell
./Tools/heron_routes.ps1 -Name NightHeron -Quick
./Tools/heron_routes.ps1 -Name NightHeron -Render -Include heronWornCourt,heronBankRinse,brushAtlas
```

如需分发到另一台 Windows 电脑，用 Python 3.9 或更高版本执行 `python Tools/portable.py NightHeron`。脚本按打包清单生成 `Distribution/NightHeron/Bianjing-Win64.zip` 和相应的 SHA-256 校验文件，排除存档与日志。

- 入口地图为 `/Game/River/Maps/L_Bian`，原型地图可用 `./Tools/play.ps1 -Trial`。
- 运行和打包可直接使用 `Content` 内的资源，无须注册模型或音频服务。部分离线制作脚本另需美术源文件、Blender 和 Python 环境。生成服务回执、个人参考材料、缓存和编译产物未纳入仓库。
- 素材使用范围各有不同，见[制作资料与出处](Docs/REFERENCES.md)、[游戏鸣谢](Docs/WorkshopCredits.txt)及[附带许可](Docs/Licenses)。
