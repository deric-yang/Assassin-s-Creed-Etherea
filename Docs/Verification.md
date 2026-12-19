# 《汴水听澜》试玩复核

下列记录来自 Windows x64 开发版的一次复核。各条路线有固定的输入和时间步，画面由引擎另行渲染。固定时间步的 60 赫兹表示模拟频率，不能用来推断另一台电脑的帧率。

## 在本地重跑

按[构建说明](../README.md#从源码运行)打包后，在工程根目录执行。若打包时换过名称，相应替换 `NightHeron`。

```powershell
./Tools/heron_routes.ps1 -Name NightHeron -Quick
./Tools/heron_routes.ps1 -Name NightHeron
./Tools/heron_routes.ps1 -Name NightHeron -Render -Include heronWornCourt,heronBankRinse,brushAtlas
```

- 第一条执行七项短检查，第二条覆盖全组。默认关闭渲染，滑索仍保留音频设备。第三条按指定路线渲染到 1920 × 1080。图形检查耗时会更长。
- 结果写入 `QA/Standalone/NightHeron/Saved/Checks`。每条路线有独立的 `report.json`，带渲染的检查会另存截图。原始日志在 `QA/Standalone/NightHeron`。如需固定一批测试的后缀，可传入数值型的 `-Tag`。重跑同一后缀会覆盖同名结果。
- 测试脚本有几处为布置场景而移位。连贯行走与攀爬应看专门的通行路线。比如看三塔入口与回程用 `heronSpireJourney`，近看系绸的双手用 `heronSpireSilk`。

## 观察记录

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

第一次运行时请让片头完成加载。测试中有两次短时间图形运行在关窗后约一分钟才完全退出，接续的滑索和跟随机位均正常退出。若要原地替换程序，请等进程结束。尚未确定慢退出原因。
