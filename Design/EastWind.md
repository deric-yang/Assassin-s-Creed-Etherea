# 汴京八调

八段原创器乐，共约十四分钟四十八秒。每段有独立的旋律和配器。小地名只管题字，跨过大区才换曲。这里只写音乐设计，实测结果见[验收记录](../Docs/Verification.md)。

| 曲名 | 常驻处 | 节拍与速度 | 听点 |
| --- | --- | --- | --- |
| 桥下两桨 | 汴河、虹桥、苇桥、南埠 | 四拍，72 | 两声错落的拨弦像双桨，管乐在水面上接唱 |
| 市声渐远 | 桥街、纸马坊、茶行、绢市与相邻住户 | 四拍，93 | 小鼓和木梆子断续，叫卖般的上行乐句在后街得到回答 |
| 满场花 | 蹴鞠场、牡丹棚、影戏巷、鳌山灯市 | 四拍，124 | 左右声部把短句传给对面，中段收鼓，末段合奏 |
| 墨未干 | 汴水书院、明伦堂、试泉亭、观澜阁 | 四拍，61 | 先弹完一个问题，第二次被截住，末尾两个声部一起收笔 |
| 一龛微雨 | 叠翠寺的诸殿、画窟、含章塔与山道 | 四拍，54 | 四节《心经》摘读穿过木鱼、钟和弦乐。唱读来自游戏配音，已做移调、错时叠声和远场混响 |
| 天尽头 | 桑坞、北郭、草市、燕尾坡等郊外 | 三拍，63 | 持续弦音托起长句，远方的旋律稍晚在另一声部出现 |
| 传杯 | 丰乐楼、宴厅与临水的三层台阶 | 四拍，97 | 桌上的杯子传到下一席，弦乐接住上一句的尾音 |
| 井底天 | 白塔后的石阶深处、鬼市和绛珠楼 | 四拍，55 | 让弓弦、拨弦隔着水一问一答，等到听不清回音时再响一次小钟 |

## 两面歌

晚晴手里的团扇，一面是灯笼下的梅枝，一面是水里的月亮。两首新曲与三耳听风轮中的曲子分开收藏。楼下宴席的人声跟着楼层、廊道与后院的距离变化，进入地底以后，洞壁滴水与远处的低语逐渐代替檐雨。这些底声由 Sound 单独制作，截取、均衡和循环点处理记在 [within.py](../Tools/within.py)，核对数据见 [Rooms.json](Voices/Rooms.json)。

## 录音来源

[Pufermufin 古筝原录音](https://freesound.org/people/Pufermufin/sounds/396868/)标为 CC0。仅从高质量试听录音中裁取独立拨弦、测音、调弦和修整尾音。[Versilian Community Sample Library](https://github.com/sgossner/VCSL) 提供两种竖笛、民间竖琴、框鼓、木鱼音色的木梆单音。[二胡采样库](https://github.com/sfzinstruments/aliexpress-erhu)提供长弓和短弓。后两库也均采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。其余的钟、簧片与长音用振荡器和谐振模拟。听感为当代编曲，没有主张复原北宋乐制。

[原六曲清单](Voices/Instruments.json)记录了 67 个源文件、网址、版本和文件摘要。[新曲所用单音](Voices/EveningInstruments.json)和[两首新曲的登记表](Voices/Evening.json)单独保存，曲谱在 [late_music.py](../Tools/late_music.py)。[四句念白](Voices/Chants.txt)与[选用记录](Voices/chants.json)一一对应。这些唱读使用 ElevenLabs 本项目自制语音。首选录音和服务回执在本地工作室保存。游戏和 Git 中使用可直接播放的合成音轨。独立对白和口型使用另一套索引。

## 编排、循环与重制

[`Tools/east_wind.py`](../Tools/east_wind.py) 中数字表示音阶，8、9、A 分别是高八度的一二三级，减号降八度。时值以八分音符计。小节逐一校验，装饰音与力度偏差由固定种子决定。`string_room.py` 生成双声道，回卷每个音的尾音和空间反射，滤波从上一圈尾部预热。母带为 32 kHz、16 位双声道。UE 中以循环 Bink Audio 保存。游戏启动只需资源包，不需联网或 Python。

工作室运行下列命令。重制需要四段 `SourceAssets/Audio/Visitors/VO_C00*.wav`，摘要见上。`--fetch` 仅下载、校验清单内的单音。本地已有母带时，可以略过两次渲染，运行两次校验与导入。

```powershell
./Local/py/Scripts/python.exe Tools/east_wind.py --fetch
./Local/py/Scripts/python.exe Tools/east_wind.py --verify
./Local/py/Scripts/python.exe Tools/late_music.py
./Local/py/Scripts/python.exe Tools/late_music.py --verify
./Tools/ue.ps1 -Script wind_players.py -Options '-CoreLimit=6'
```

[`RiverScore.cpp`](../Source/Bianjing/RiverScore.cpp) 在小巷边界留出约两米缓冲，穿过边界后短暂停留或直接进入新区，再用 4.86 秒交叉淡化。折返时从所有仍有声的曲子继续过渡。离开的曲目淡出后释放声源，重访时续播。配乐随对话、敲磬、看戏和节奏游戏收低，并与雨、河、市集底声分轨。开发时加 `-NoDistrictMusic` 可只听环境和效果声。

## 六曲三十六景

试听本用从母带转出的六首全曲配三十六幅游戏内取景。按数字键一至六选曲，空格播放或暂停，左右换景。每支曲子原样播放，自动交接时最后几秒和下一段同响，手动切换时交接缩短。想听游戏里的声量变化请开游戏走一趟。这里没有街声、对白，也不会像游戏里那样在听人说话时把配乐调低。

从工程根目录录两组，第一组白日，第二组入夜。下面选用试玩版。音频母带、字形源文件和制作环境都应在本地。打包页用 Python、Pillow、FontTools 和 imageio-ffmpeg。只嵌入转录后的立体声、画面、中文解说、字形子集和许可。本地制作记录与路径不会嵌入。生成的 `Distribution/Films/SixAirs.html` 可断网打开。

```powershell
./Tools/eaves_routes.ps1 -Name InkEaves -Render -Tag 40 -Include heronEavesViewsAirs
./Tools/test_game.ps1 -Name InkEaves -Probe heronEavesViewsAirsLampQA40 -Width 1920 -Height 1080 -Quiet -Hz 30 -Timeout 1200 -Options '-CoreLimit=6 -RiverFoley -LampHour -ScoreTest'
$checks = 'QA/Standalone/InkEaves/Saved/Checks'
./Local/py/Scripts/python.exe Tools/airbook.py "$checks/heronEavesViewsAirsQA40" "$checks/heronEavesViewsAirsLampQA40"
```
