# 东水门、双汊埠与书肆街

## 原件和约束

- 新场景、桥板、铺装、廊柱与栏杆由本工程的脚本生成。双汊埠的水岸使用切角后的面和实景坐标。楼梯斜栏与平栏分开取点。书院二层转角有一段横栏，保留上下梯的开口。双汊埠渡口的屋檐向内收，避开走上连桥的路径。
- 书肆街对面的两家店在本地坐标下分别布置。胡炉有炉膛、饼和烤串，槐下有汤锅、晒面和临街的棚。商户沿用汴京角色库中的四副面孔，另取[四句新词](Kitchens.tsv)。姓名、声音、台词和口型按 B269 至 B272 配对，衣装、骨架仍从原来的扮相取。配音和曲线的摘要在[录音表](Voices.json)中。
- 城墙东段两端由单檐钟楼和重檐望楼收口。以 [bailey.py](../../Tools/bailey.py) 的架位为准。运行时组件负责碰撞、受击、移除和引发警报。二十八处器械由四类架子组成。打坏军械会引来追赶和拦截。守军归队后不会回填刚被砍断的东西。
- 骑兵沿东门里街巡查。马匹和骑手沿用本项目的 Tripo 原始模型及骨架。鞍点取马背脊柱，四蹄按前进距离落地。停驻动作保留四脚支撑。右手喝令时缰绳仍在左手，铁镫按靴底的位置更新。内侧巡骑与载绢车在门洞前依次让行。两头留出回转空间，每次驻马一段时间再出发。每次入城，出发的一端、驻足时间和步速都可能不同。验证通行时使用固定的起点和时长。
- 绢市的鼓与《镜里春》说话的位置很近。玩家同时在两者范围内，朝向鼓时可借鼓槌，转向证人时可交谈。提示和按键用同一套判定。街边舞狮和长庆狮馆各用各的骨架与脚本，测试也分开。
- 跃入草车后的[起身动作](Hay.json)和[鼓手握姿](Drum.json)从本工程原有角色和手部骨架制作，未使用其他游戏资源。原始生成任务、原始模型和录音保留在制作机。两句军械喝止、四句骑兵号令由本作的[配音表](../alarm.tsv)录制，商户台词单列。均为 ElevenLabs 合成普通话。工程仓库中只保留本次台本、制作脚本、非敏感核对数据和引擎资产。

## 复核

在工程目录执行。用新的测试名，保留已有结果。各项测试使用固定时间步长，巡骑的长测包含两次折返。快速移动到测试起点和拍摄取景由测试程序处理，行走、喊话、碰撞、挥剑与开雾走正常游戏逻辑。

```powershell
./Tools/build.ps1
$stamp=Get-Date -Format yyyyMMddHHmmss
$common='-CoreLimit=6 -RiverQuiet -RiverFoley -RiverBones'
foreach($who in @('riseHUD','heronWardCrossingsHUD','heronWardStoresHUD','heronWardMountedWheelHUD','peonyShowRunBatonHUD')) {
    ./Tools/play.ps1 -Probe "$who$stamp" -Offscreen -Width 1600 -Height 900 -Hz 30 -Options $common
}
./Tools/play.ps1 -Probe "heronWardMountedRoute$stamp" -Offscreen -NoGraphics -Hz 24 -Options '-CoreLimit=6 -RiverQuiet -RiverFoley -NoRiverShots'
./Tools/play.ps1 -Probe "yardLionTurnHUD$stamp" -Offscreen -Width 1600 -Height 900 -Hz 30 -Options $common
./Tools/play.ps1 -Probe "heronWardMountedFromNorthHUD$stamp" -Offscreen -Width 1600 -Height 900 -Hz 30 -Options $common
./Tools/boatwalk.ps1 -Tag $stamp -Include Answer -Render -Hz 30
./Local/py/Scripts/python.exe Tools/peony_contact.py "Saved/Checks/peonyShowRunBatonHUD$stamp/Window.csv"
./Tools/survey.ps1 -Verify
```

## 在制作机重新制作

试玩使用已导入的资产。下列工序需要相应的原始工程文件、制作工具和本地录音归档。读取既有录音不需要重新付费生成。

- 骑手由 `Tools/ward_saddle.py` 生成。马的停驻姿态由 `Tools/draught.py --halt` 生成。分别通过 `./Tools/ue.ps1 booth_import.py '-Bank=Riding -CoreLimit=6'` 和 `./Tools/ue.ps1 booth_import.py '-Bank=Halt -CoreLimit=6'` 导入。
- 商户配音采用 `Tools/oven_call.py bake`，生成单独的音频，与发音定时表一起计算每秒六十帧的嘴型。若用 `Tools/mien_voice.py` 重建了基础库，随后还要再运行一次这个步骤。巡逻和驻防配音采用 `Tools/steel_foley.py --patrol`。完成后运行 `./Tools/ue.ps1 audio.py '-CoreLimit=6'` 及 `Tools/ferry_people.py`。
- 双汊埠、书院、军械和商户的模型通过 `Tools/kit.py` 的 `littoral`、`precincts`、`mane`、`bailey` 和 `noodle_lane` 部件建立。只动铺装时仍要检查碰撞和廊桥上下两个方向。改动坡面先参照[西山石阶](../Terraces/README.md)。变更建筑布局后，重新布景、测试通行并按[舆图说明](../../Docs/Handscroll.md)测绘和重画。
