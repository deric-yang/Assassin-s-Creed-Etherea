# 西山的石阶

从城门、寺院和北郊田道远望，山腰人家的屋檐之间能看到木桥和石级。这片山居是城外远景。这里不开放新的室内和步行路线。北坡与南坡的两条旧路仍可通行。

## 依据

房屋、山体、石料、树和碰撞均由本工程的造景脚本生成。这次没有使用外部模型、贴图或游戏提取物。用于量取的原始模型留在制作机的 `SourceAssets/Architecture`。仓库保留生成脚本、[修坡数据](Western.json)、[导入工具](../../Tools/import_kit.py)和可运行的虚幻资产。

- 门前台阶、侧面小径和连桥取自 `SM_ScreeCourt`。保持其 35 处院落的位置、朝向和标高，按导出的顶面量取每块踏板。该模型的 SHA-256 记录在修坡数据的 `stairs` 字段。
- 近处的山坡是直角网格，远处第一圈山是径向网格。两者会叠在一起。把每个三角形裁到踏面范围，在裁切多边形的各个顶点量高。一个平面在这个范围内的最高点就在顶点中，不必猜测哪条边会穿过石阶。
- 对两种可能的三角剖分都预留空隙，只下调必要的顶点。将高差平缓地接回自然坡面。侧石依坡度分层，小倒角在顶面收口。高架木桥保持原来的撑脚。
- 每个地形条目记录原始索引、未变换的局部高度和下调量，单位为米。`curb` 记录侧石的世界坐标、底高与顶高、方向和长宽。原先另铺的 164 组山石草木仍按 `Source/Bianjing/RiverTalus.inl` 摆放，`planting` 记录它按换行符 LF 归一化后的摘要。用新坡面、木廊及院落复核每组能否落地。不要因一根树枝改变随机序列而重排整座山。如需重新选址，用 `Tools/west_scatter.py --output 备选.inl` 在新坡面上另生成一份，复查后再定稿。
- 山院模型内部另有随坡生长的植被。凡枝叶探入通道，先绕树根调转枝向，仍不够时才修小树冠或换土落根。石块和上面的矮丛一同挪动。向上接台阶的木板、背梁和支点收短，尽端的花盆置于栏外木托上。

## 制作机复核

在工程根目录使用带有原始模型的制作环境。重新导出两层山体后，再用成品表面重建河岸碰撞。每一步结束后再执行下一步。日常试玩不需要执行。

```powershell
$blender = './Local/blender-4.5.17-windows-x64/blender.exe'
$python = './Local/py/Scripts/python.exe'
& $blender --background --factory-startup --threads 4 --python-exit-code 1 --python Tools/kit.py -- --parts ridge horizon --only OrchardRidge Headwaters
& $blender --background --factory-startup --threads 4 --python-exit-code 1 --python Tools/kit.py -- --parts foothold --only FenContact
& $blender --background --factory-startup --threads 4 --python-exit-code 1 --python Tools/kit.py -- --parts escarpment precincts roughwater --only WesternEscarpment RidgeSoil ScreeWest
& $python Tools/stair_grade.py --verify
& $python Tools/terrace_clearance.py
& $python Tools/west_scatter.py
& $python Tools/check_borders.py
./Tools/ue.ps1 import_kit.py '-KitOnly=OrchardRidge,Headwaters,ScreeCourt,FenContact,WesternEscarpment,RidgeSoil,ScreeWest -CoreLimit=6'
$probe = 'heronDawnHUDTerraces' + (Get-Date -Format yyyyMMddHHmmss)
& $python Tools/stair_grade.py --views "Saved/Checks/$probe/Walk.txt"
./Tools/play.ps1 -Offscreen -Width 1600 -Height 900 -Hz 30 -Probe $probe -Options '-CoreLimit=6 -RiverQuiet -RiverFoley'
$road = 'heronDawnHUDBankRoads' + (Get-Date -Format yyyyMMddHHmmss)
& $python Tools/stair_grade.py --roads "Saved/Checks/$road/Walk.txt"
./Tools/play.ps1 -Offscreen -Width 1600 -Height 900 -Hz 30 -Probe $road -Options '-CoreLimit=6 -RiverQuiet -RiverFoley'
```

若重新设计阶梯，先在独立工作副本保存旧模型和修坡数据。没有 `Western.json` 时，第一条导出命令生成原始坡面。在这个坡面上运行 `& $blender --background --factory-startup --threads 1 --python-exit-code 1 --python Tools/kit.py -- --parts roughwater --only ScreeCourt` 重建山院和连桥。再运行 `& $python Tools/stair_grade.py --plan` 生成一份新记录。不要用已切过的坡面计算第二份数据。最后重新完整执行上面的一组命令，按[舆图说明](../../Docs/Handscroll.md)复核山形。若院落数、石料或台阶形制改变，需先核对测量脚本的筛选条件。

## 验收

- 修整前有 25 处院落的门阶被泥土遮挡。两层地面分别压过 87 级、11 级正阶，同一院落可能被两层覆盖。
- 修整后重新读取两层模型。175 级正阶、140 级侧阶、435 块桥板、160 块平台板和 35 段门前地面都没有被地形盖住。最小净距 8.11 厘米。逐一检查了 350 块侧石的顶角。
- 在踏面上方 9 毫米起，向上测 1.84 米。正阶 3,675 处未遇遮挡。侧阶、平台和桥板另测 11,025 处，这里只查土石草木，避开栏杆与踏板相接的部分。35 个检视机位向每级投三条视线，共 525 条均能看到踏面。用到 `trimesh` 和 `embreex`，按原始三角形计算，实际场景还要看引擎里的简化和阴影。
- 旧版碰撞仍用较疏的西坡网格。重建后的 15,611 个河岸三角面与造景脚本选中的坡面逐面比较，顶点位置误差小于 0.008 毫米。这项数字衡量导出文件。本轮引擎校核包括 86 个机位和一条 314 米的双向城郊道路。另以相邻构件复查 15,925 条净空和视线采样。地面不再盖住原先露出的石阶。地形变化会改变原有取景，改动后仍需逐处查看。
