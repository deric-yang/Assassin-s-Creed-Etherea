# 明伦堂里的一席话

从月轮塔向西进汴水书院，经过学生读书的庭院，从明伦堂正门走到夫子身边。按 **E** 搭话，按数字键 **1、2、3** 选择一问。也可以用上下键选中一句，再按回车。正文先出现，待下方的三条追问写好，便能继续。按 **E** 告辞。

答过第一问，就能按**左方向键**翻开《明伦问札》。继续向左看更早的辩论，向右看后来的一问。按 **Esc** 或从末页向右回到席间，按 **E** 告辞。手柄用十字键左右翻页，**B** 回席。翻阅时数字键与回车不会替你追问，夫子仍会继续思考。问札只显示本次游玩最近十组问答。写完第十一问，第一问便不再保留。

![书札模式下回看第一问](Views/Folio.jpg)

初次可以问救济饥邻、旧桥与旧我、命数与人力。开场这三句由作者写定。回答之后，夫子每次先作答，再根据新答复补出三句问话。以下是可用的三种方式。

| 画面上的字样 | 实际行为 |
| --- | --- |
| 云端推演 | 使用当前 Windows 用户已配置的硅基流动凭据，向官方聊天接口发送问答 |
| 本地推演 | 在这台电脑运行随包放置的小模型，运算负荷和等待时间取决于硬件 |
| 书札 | 读预写的问答，可以继续选择。没有生成服务时同样能交谈 |

如模型未给足三个有效追问，界面以“补问”提示，并用预写的问句补足。模型可能出现失言、重复或答非所问。角色言论是游戏中的虚构辩论。

## 只在本机游玩

含模型的 Windows 试玩包可以断网使用。从打包目录执行以下命令，强制使用本地后端，忽略电脑上已有的云端凭据。

```powershell
.\Bianjing.exe -ScholarLocal
```

在显存充足的机器上会尝试 Vulkan 加速。开启画面时，8 GB 显存默认最多让显卡分担 21 层，给街景留出余量。可用 `-ScholarLocal -ScholarLayers=16` 减少显卡负担。若驱动不适合，可用 `-ScholarLocal -ScholarCPU`。如不想启动任何推理服务，或想快速阅读，使用 `-ScholarPaper`。推理程序只监听本机回环地址。游戏关闭时会退出该程序，离开对谈一段时间也会释放模型。

## 从源码准备本地模型

仓库不附带推理程序或权重。以下命令在工程根目录执行，需要 Windows x64、Python 3 和网络连接。准备好文件后可用不带 `--download` 的第一条命令从已校验的本机缓存重装。

```powershell
python Tools/lecturer_runtime.py --download
./Tools/play.ps1 -Options '-ScholarLocal'
./Tools/package.ps1 -Name InkEaves -WithLecturer
```

安装脚本固定了 [llama.cpp 的 Windows 运行程序](https://github.com/ggml-org/llama.cpp/releases/tag/b8602)和 [Qwen3-4B-Instruct-2507 的量化权重](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/tree/a06e946bb6b655725eafa393f4a9745d460374c9)的版本及 SHA-256 摘要。大文件按段获取。中断后可重跑同一命令。运行文件位于 `Local/Scholar`，模型约 2.50 GB。只执行普通打包命令时不会附带本地模型。参阅[原模型说明](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)和[附带许可](Licenses)。

## 选择云端推演

硅基流动服务需要可用的账户和模型额度。调用可能计费。请先阅读[接入说明](https://api-docs.siliconflow.cn/docs/userguide/introduction)、[聊天接口](https://docs.siliconflow.cn/docs/api/chat-completions-post)和[服务错误说明](https://docs.siliconflow.cn/docs/userguide/faqs/error-code)。

在自己电脑的交互式 Windows 终端内执行下列命令。第一条在隐藏输入的提示中接收密钥，第二条只检查凭据是否存在。更换时第一条加 `--replace`。不需要写进项目或把密钥放在命令行上。

```powershell
python Tools/teacher_key.py
python Tools/teacher_key.py --check
```

游戏先检查当前进程的 `SILICONFLOW_API_KEY` 环境变量，再查 Windows 凭据管理器中名为 `Bianjing/SiliconFlow` 的普通凭据。移除时请同时检查两处。打包时不会把个人凭据带到另一台电脑上。若未配置或服务不可用，游戏会尝试本地推演，最后可读书札。服务异常后可在处理账户问题后重启游戏重试。

## 问答的范围

- 代码在 `Source/Bianjing/RiverTutor.cpp`。服务地址固定为 `https://api.siliconflow.cn/v1/chat/completions`，模型为 `Qwen/Qwen3.5-4B`。作答的温度为 0.55，生成三个追问的温度为 0.95。两步分别校验结果格式、长度和重复问句。异常结果可能触发重试。
- 游戏保留最近十组已完成的问答。生成追问时，新的一答也算一轮。离席再回到同一位夫子身边可以接着辩。退出游戏后不保存这段对话。
- 云端推演会发送虚构角色设定和当前辩论所需的问答文本。程序不向推理服务上传存档、截图、麦克风录音或设备文件。正常游玩不在游戏日志中记录服务密钥和整段正文。
- 如需做离线回归，打包后运行 `./Tools/eaves_routes.ps1 -Name InkEaves -LocalScholar -Include heronEavesTutorLiveLong`。脚本会连续选择十二次，验证选项数、重复输入拦截与十轮上限。使用固定时间步时，以报告中记录的实际秒数评估等待时间。
