# 异闻路书

每卷从茶行出发，沿途访齐当事人，读一回现场，在事情落定后再去看看。六次行程各选了一种走法。沿路若有别的想法，尽可自己选，人物也许会移到别处。

## 先走哪一卷

| 卷名 | 第一个落脚处 | 路上值得留神的地方 | 站数 | 实走约 |
| --- | --- | --- | ---: | ---: |
| 借名帖 | 书院明伦堂前 | 从月轮塔院门进，在西面绕过水渠，走台阶下方的平地 | 7 | 335 米 |
| 泥中有耳 | 天王殿西阶 | 过殿去云水寮，凳脚和铺盖卷之间能穿行。从闻钟阁往西进窟 | 6 | 458 米 |
| 镜里春 | 东门外磨镜摊 | 灯柱旁留意掉头的绢车。妆奁、脚箱和沈婆婆只隔几步 | 9 | 437 米 |
| 空渡钱 | 茶行南口 | 等船的人分在汴河两岸。先留在西岸，再从虹桥过河 | 6 | 185 米 |
| 三更不散 | 牡丹棚东门 | 沿水槽内侧往北走，过槽头再往东找小兰官 | 7 | 452 米 |
| 半声彩 | 蹴鞠场西门 | 从南面靠近彩棚。绕过东角，继续去看台找小物件 | 8 | 589 米 |

一轮有声复走，六次出发共走了约 2.46 公里。路书标的是试走时的距离。遇到车辕，当街停一停，等它拐过灯柱。

**在游戏里**，按 N 选一卷，Q 换人，回车循迹。要找当时留下的物件，改按 T。离开异闻册，走到近前按 E。结局过后，谁还愿意等你、原地多了些什么，值得再去一趟。读过整卷，想听另一种说法，回到异闻册按 R 再按回车。详见[游览小引](Walk.txt)。

**在浏览器里**，打开随附或依下文生成的 `Distribution/Films/InkPaths.html`。每一站都能重走，左右方向键翻站，点「看全程」能看到这一卷的往返。路书默认合起答法。只想看末尾的结局，翻到最后一站再点「拆封」。舆图全幅可见，与游戏里的雾和存档互不相干。第一次来汴京，想自己找路，可以等通关后再展开。

**在有声版里**，打开 `InkVoices.html`，先照着图走。点「拆封」能翻本站的实机画面。人物开口时有「听原声」，勾着「连听本站」便能听到这一站的最后一句。只想听清一句，取消勾选后拖动进度。合上这一站，声音也就停了。左右键换幅，点大图近看。末次对谈里有画外音，来自另一位当事人。最后一站可重看现场的变化。

两本路书都能断网打开。想自己查案，先别拆封。有声版与游戏使用相同的合成配音。听到的是人物说话的单独声轨，城中人声、脚步和背景曲留在游戏里。

![南埠渡头的卷首](Views/Tomorrow.jpg)

## 带走一份随行册

完整解压 `Bianjing-Fieldbook.zip`，在「汴京随行册」里双击 `翻开.html`。如果系统询问打开方式，请选能播本地视频的浏览器。随行册和游戏可以各自使用，也可以放在不同电脑上。要进城游玩，请用 `Bianjing-Win64.zip` 中的 `Windows/Bianjing.exe`。

十页实景可用左右键翻阅。在「门市」看三家店怎么走，到「狮馆」查哪边上楼。翻到球场，上面的「有声路书」会指向《半声彩》，「汴京六调」会选好瓦舍的《满场花》。翻到山寺，则可听《一龛微雨》或沿路找《泥中有耳》的证人。点各卷左上方的朱印，回到刚才那一页。

「实机选段」也跟着翻页。从书院进去，影片停在明伦堂，点「从此看起」才会播放。从瓦舍进去是《牡丹棚里》。选「走索」再点「只看本类」，可以对照走索人的脚步和台下的戏。换片后再点朱印也能回到原页。

按 **/** 输入「小秋」或「卢绣」，从当事人名字旁边直接读路书、听原声。想听郊野的曲子，可以搜「天尽头」，也可以点「曲目」看六首曲子和三部实机短片。翻书时不会读取游戏进度，路书记录的选择也不会写回游戏。

### 怎样合订

在同一版工程中完成下方的路书和配乐册，另按[舆图的复核方法](Handscroll.md)运行 `python Tools/ink_view.py`。需要 `Distribution/Films` 下的 `InkPaths.html`、`InkVoices.html`、`SixAirs.html`、`BianAtlas.html` 和仓库里的三部实机片。确认当前版已生成带初游路引的 Windows 试玩目录。把示例中的包名换成本机名称。

```powershell
python Tools/fieldbook.py InkEaves
python Tools/fieldbook.py InkEaves --check
```

[合订脚本](../Tools/fieldbook.py)从指定的路引、图版、许可和影片取材。球场与郊野各用一幅配乐册里的日景，另加一篇曲目与短片索引。生成的目录、压缩包和校验文件与 `Windows` 并排。不会改动游戏，也不覆盖已有的随行册。第二条会用原始输入重做各页，逐项核对目录和压缩包。若要收录新画面或新对白，先补齐当次素材，更新相应的数量检查，再合订到新目录。

## 从行走记录重印

供关卡和剧情制作者复核。需要完整源码、可用的 UE 编辑器，另用 Python 3.12 及 `fonttools`、`Pillow`、`imageio-ffmpeg`。字体沿用游戏的马善政毛笔楷书，字集缩减后改名，随页附有许可。下列命令从仓库根目录执行，使用已安装上述依赖的 Python。可传 `-Python` 指定解释器。

```powershell
./Tools/build.ps1
./Tools/walk_stories.ps1 -Hz 30 -Publish
```

默认使用时间作为编号。在编辑器游戏模式内依次启动六次，禁用绘制和声音。用 `-ReadAloud` 启用后台渲染，按对白时长等待并留取画面。去掉 `-Publish` 只检查记录。需要换一个时间步观察时用 `-Hz 60`。不把这两种步长当作实测帧率。本机运行 Windows 试玩版时，有声复走会等试玩进程退出再开始下一卷。

```powershell
./Tools/walk_stories.ps1 -Hz 30 -ReadAloud -Tag 145 -Publish
python Tools/reed_walk.py HearHUD145 --check --readings
```

有声复走会对照[配音清单](../Design/Voices/tales.json)，检查各分支台词的文字和人物。按实际走的路线逐句核对声轨编号、时长与播放启动记录。结局上的画外音若恰好就是最后交谈的人，顺延到下一位见证人。还会检查谈话、查看物证、拾取和开箱时的图片顺序及文件完整性。可以用第二条命令重复检查已有记录。需保留 `QA/play_<检查名>.log` 和对应的 `Saved/Checks` 子目录，编号请按实际情况替换。录音是否念对字、现场能否听清以及人脸是否被挡仍需分别听看。

[行程稿](../Design/Walks)的坐标只给角色指方向。行走时对当前速度作修正，不设置角色位置。每次由茶行四件初始行装起步。路点必须走到，人物和物件要处于交互范围，指引、就近目标和真实按键都要对应。单帧跨越超过 39 厘米则中止检查。停着看书和说话的时间计入用时。

| 行程稿一行 | 动作 |
| --- | --- |
| `16.7 -36` | 往该坐标走。单位米，第三列为可选的高程 |
| `seek trace` | 打开异闻册选卷，改寻本卷现场 |
| `seek Wei` | 选当事人，留下指引，合上异闻册 |
| `talk Wei start 1:pupil` | 走到当事人身边。按 E 开口，核实本折，按数字键 1，核实下一折。可接续多次选择 |
| `take RougeBills` | 靠近所记物件并取得。普通拾取与开箱分别计数 |
| `read start` | 走到现场，交互并细看。结局后以相应折名再读 |

数字 0 表示等候限时选择结束。每六帧和动作切换时在 `Saved/Checks/<检查名>/Footpath.csv` 留样。纸上红线来自这些足迹，采用[舆图](Handscroll.md)相同的轴测相机与高程。里程按实际移动累计，投影后不等比例。路径有时会穿过遮在前面的屋顶或树冠。

导出时会复核通行距离、选择顺序、见证人、拾取、限时、前后留物、舆图登记和地名索引。若仅改过某一卷且其余五卷仍是同一版场景，可用 `python Tools/reed_walk.py HearHUD128 --replace Glass=HearHUD128b --replace Clay=HearHUD128a` 合并相应编号。城的布局或导航画有变动时，应先按[舆图流程](Handscroll.md)复核，再重走六卷。

## 近看「泥中有耳」

先别替无闻作决定。看金嫂的簪子指着哪五个字，再看邹师傅捧的领炭册。听完无闻，回去看看金嫂手里的红线。留下红印的，是通往岸上的救命绳，还是系住小船的缆绳？若已经看过结尾，想在本机检查三个选择，可以用下列独立行程，不动自己的游玩存档。

在项目目录、编辑器已经编译的情况下运行。第二次检查请换一个未用过的编号。

```powershell
./Tools/boatwalk.ps1 -Include ClayRopes,ClayKeep,ClayBreak,ClayNamed -Tag 156981 -Render -Hz 30
./Tools/play.ps1 -Probe heronEavesReedsSittingsExhibitsLingerHUD156981 -Offscreen -Hz 30 -Options '-CoreLimit=6 -RiverFoley -RiverQuiet'
./Local/py/Scripts/python.exe Tools/testimony_check.py Saved/Checks/heronEavesReedsSittingsExhibitsLingerHUD156981
./Local/py/Scripts/python.exe Tools/testimony.py --verify
./Local/py/Scripts/python.exe Tools/rope_scars.py --verify
./Local/py/Scripts/python.exe Tools/tally_clearance.py
./Tools/play.ps1 -Probe heronEavesReedsTracesOnlyClayHUD158981 -Offscreen -Hz 30 -Options '-CoreLimit=6 -RiverFoley -RiverQuiet'
```

第一条在听过无闻后折返找金嫂复核红丝，再走署名结局。第二条先给十二户领炭，第三条当众开封作证，第四条不折返，直接走署名结局。持物检查会记录手心朝向、接触点、簪尖位置与腕角。它用两只手的实测点和物件表面抽检，衣袖、指尖或换镜瞬间仍要看画面。绳印和红线只在对话时出现，不占行囊。

每次结卷后回闻钟阁。选「数一数领炭的木签」时，先看能否数清整排，再等白签绕轴翻过来，背面有朱印和指甲掐痕。离开再看，白签应朝外露出姓名。另两条路分别看绳上是否有两排各六个结，瓜账下两人的话和三枚方孔钱能不能同时看清。间隙检查要用刚生成的两份原始模型，运行时的翻转、归位和重新寻人由最后一条命令验证。

## 听对白和另存六首小曲

在有声复走和路线检查完成后执行。第一条用虚幻编辑器读出工程里的声音，第二条采用与拍照时相同的编号。

```powershell
./Tools/ue.ps1 -Script reed_export.py
python Tools/reed_voices.py HearHUD145
```

[导出脚本](../Tools/reed_export.py)读工程内的 `SoundWave`，将未混音的人声与乐曲写到本机 `Saved/Listening`。它对照配音和配乐清单逐个校验原始采样，只取异闻对白和六首区域音乐。无需另开配音服务。若本机已有对应的制作母带，也可从 `SourceAssets/Audio` 读入，仍须校验。

[有声版](../Tools/reed_voices.py)须使用同批拍摄的六次完整记录，不接受无画面或混用编号。每站的对话和所选答句一一对应，结尾另外读一段证词。此时显示游戏中该结局的册页。画面只转换文件格式，配音按原采样率转为单声道。六卷全部写进 `Distribution/Films/InkVoices.html`。带走这一个文件即可。

若要连同夫子、院中答话和街头闲谈一起复核，给导出命令加 `-Options '-CheckAllVoices'`。这会检查 787 条人声与六首乐曲，只在本机留下 241 条异闻人声和六首乐曲的聆听副本。封装时仍会对照[校验记录](../Design/Voices/Listening.json)复核每个用到的文件。

母带和从引擎导出的样本各有校验值。更新录音的制作者持有全部母带时，先确认工程内已导入同一版本，再执行 `./Tools/ue.ps1 -Script reed_export.py -Options '-MatchMasters'`。这一步会重新写校验记录。要求母带与制作清单相符，声道、采样率和帧数与导出结果一致。逐个比对 16 位采样，只允许较响的采样向零舍入一个单位，并记录这种舍入的次数。日常导出直接按记录中的精确校验值检查。此流程能识别错用的文件，无法检查读音和表演。

另印配乐册时，先分别取得日景与灯下的 `heronEavesViewsAirs` 完整画面，夜间加 `-LampHour`，需要记录换曲时加 `-ScoreTest`。将这两份 `report.json` 所在的文件夹依次作为参数传给 [airbook.py](../Tools/airbook.py)，如 `python Tools/airbook.py QA/Standalone/Eaves149/Saved/Checks/heronEavesViewsAirsQA110 QA/Standalone/Eaves149/Saved/Checks/heronEavesViewsAirsLampQA149`。在 `Distribution/Films/SixAirs.html` 听六首完整乐曲，看三十六处取景。
