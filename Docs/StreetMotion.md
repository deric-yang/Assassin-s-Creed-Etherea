# 衣摆、脚步和枪杆

本轮新步态离线取自 NVIDIA [Kimodo](https://github.com/nv-tlabs/kimodo/tree/e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954) 和 [Kimodo-SOMA-RP-v1](https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1/tree/defbe1f34f5fd031eb0ccfe19f3f92a9880c287b)。[随件目录](../SourceAssets/Kimodo/)保存代码、模型的许可文本，八组采用的 30 Hz 姿势与索引、种子、生成参数、版本和哈希。权重与开发环境留在工作站。游戏里不运行模型。

## 从步点到动作

1. 用米制平面路线约束前进距离和朝向。醉客的路线会向两侧偏，孩子会改变速度。首批只控制路线的结果里手臂有时垂直不动，选用的八组还给了脚掌和手腕稀疏关键帧。不输入文字，无需文本编码器权重。
2. [读取姿势](../Tools/kimodo_stride.py)时核对散列。从 77 节点的轨迹提取骨盆、脊柱、肩肘和足部运动，按路径切向变换到局部空间。用[步态拟合](../Tools/stride_fit.py)求闭合周期、跟趾交接和左右膝弯曲，按服装骨架腿长和鞋底高度重算。游戏沿路线移动，动画自身留在原点，避免把位移计算两次。
3. [路人](../Tools/filaments.py)有 18 种常行、7 种负重和醉步、慢踱、跳步、小跑四段特色动作。每秒采样 60 次。醉客的避让由运行时的行人逻辑和实际距离决定。孩子的体型和面部参数独立。成人的端物手形在步态上叠加。
4. [守军](../Tools/ward_gauntlet.py)共用 soldier 的落脚节奏。举枪用 42 帧蓄势移重、转腕、放低枪尖，随后有 138 帧呼吸循环。手臂沿刚性的枪杆求解。这一段的握法、枪路和执勤姿势由本作编排。盾、灯与背刀使用同一骨架的不同持物解。
5. [服装整形](../Tools/loom_cut.py)仅处理五件有跨腿连面的原始衣装。中线切至裆部，把两侧分别补面，重分配互相粘连的衣摆和鞋的权重，保留源 GLB。此步使用 Shapely 2.2.0 与 NetworkX 3.7。人物索引见 [常服](../Design/Willow.json)、[替装](../Design/Silhouettes.json)，牵手接触采样见 [亲子](../Design/Saplings.json)。

## 复测

本机模型环境已安装上述提交。以下命令在工程目录的 PowerShell 执行。只复烘动作可跳过生成。切勿用尚未复核的新采样覆盖归档。

```powershell
$root = (Get-Location).Path
$lab = "$HOME/Documents/Bianjing/MotionLab"
$env:CHECKPOINT_DIR = $lab
$env:HF_HUB_OFFLINE = '1'
& "$lab/.cpu/Scripts/python.exe" Tools/kimodo_paths.py soldier,1.276,18 lithe,1.022,414 loose,.932,801 spring,1.371,78 play,1.603,657 hurry,1.446,509 amble,1.225,734 slow,.968,778 --steps 31 --out "$lab/Trial"
```

用原有的 Willow 和 Stand 定型文件烘焙，再按骨架导入。

```powershell
./Local/py/Scripts/python.exe Tools/filaments.py --plates
./Local/py/Scripts/python.exe Tools/ward_gauntlet.py
./Tools/ue.ps1 -Script lane_import.py
./Tools/ue.ps1 -Script watch_posts_import.py
./Tools/build.ps1
./Tools/play.ps1 -Probe heronEavesStrollers -Offscreen -Width 1360 -Height 765 -Hz 24 -NoAudio -Options '-RiverQuiet -CoreLimit=6'
./Tools/play.ps1 -Probe heronWard -Offscreen -Width 1360 -Height 765 -Hz 24 -NoAudio -Options '-RiverQuiet -CoreLimit=6'
```

[行走采样](../Design/LaneFit.json)的 29 段动作在平地烘焙时，单步脚底滑动最大值为 2.044 毫米，手脚翻折计数为零。[守军采样](../Design/Gauntlet.json)中长枪握点最大偏差约 1.25 毫米。它们检验的是指定采样、装备与姿势。不同路况、拐弯、避让、与其他动作混合时仍需进游戏查看。
