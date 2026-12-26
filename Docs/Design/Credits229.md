# 丰乐楼与鬼市的 Tripo 任务清单

以 Eaves203 为起点。以下共 92 个建模任务，17 次预检和 17 次绑定。按各自的成功回执去重合计 2,265 点，其中 2,220 点用于本版入场的 91 个模型，45 点用于一名留样的门卫。三盏引路灯的回执合计 60 点，两尊守门石刻合计 40 点。末次查询可用 2,735 点，冻结 0 点。

在制作机上按第一列到 `SourceAssets/Characters/` 下找原始 GLB 与生成记录。纹理上限、三角面和 SHA-256 另见[器物表](../../Design/Foundry.json)与[人物表](../../Design/Silhouettes.json)。这些是各任务的原始标识，游戏运行时无需联网。

## 复核原件

在工程目录下运行 `./Local/py/Scripts/python.exe Tools/credits_check.py`。从清单中逐项核对任务号、类型、点数、导入的静态网格和人物网格。器物再对照面数和贴图上限。备用的 DarkCourier 未导入，只留档。

在保管原件的制作机上可追加 `--originals`，[复核脚本](../../Tools/credits_check.py)还会比对每次预检、绑定和建模所用的请求、成功回执，以及 92 个建模文件与 17 个绑定文件的大小和 SHA-256。两种模式均为离线读取。此检查不能判断成品的动作或画面质量。

## 白事巷的三盏引路灯

|器物|建模|入库面数|纹理上限|点数|
|---|---|---:|---:|---:|
|SnowOwl|`04b67033-5cef-42c0-9a9d-e88773196df4`|17,590|1024|20|
|JadeRat|`e0f67314-80c4-459b-8ead-f771e70ad6a7`|16,964|1024|20|
|InkCat|`6ce6546c-7069-45c1-b798-4036233396ca`|18,652|1024|20|

## 借面井两侧的石刻

|器物|建模|入库面数|纹理上限|点数|
|---|---|---:|---:|---:|
|HornWatcher|`c83ce576-d965-4cea-8533-13305e07bd64`|23,364|1024|20|
|ReinWatcher|`e46cfa26-6881-49b9-ac74-deb31ecc10a0`|23,006|1024|20|

## 本版入场人物

|人物|建模|预检|绑定|点数|
|---|---|---|---|---:|
|CypressMan|`3eb99bc2-0b42-41a5-b0a5-6a0fea12fa0d`|`70e4398c-6317-4cc9-bcf6-de13e20cf913`|`bc9787ca-4741-4896-87b5-2eeb7f232484`|45|
|EbonBlade|`8d948378-74a1-4c17-9223-05883f82adba`|`ff5a20a6-9f81-4a58-8f86-b50160fb8bb0`|`0546bc4f-971f-4488-817d-c4be029daf50`|45|
|HeronLute|`9abb80ea-129f-46ca-9d7f-e1eae4090f85`|`3af1e91b-1398-4be5-a9e3-ad6e21c4de94`|`eb3e3c2f-e5ca-42fb-ac9d-3c2a9fc83cde`|45|
|IndigoFan|`71382979-364a-44f9-b794-2615b4dd4af1`|`9a28ae9c-243c-4cb4-a8a1-c962d791d58b`|`6ebd0bcd-7b9e-4f73-84f4-48676c8ed4ed`|45|
|IronOrchid|`f419f3ba-90aa-415d-8b3a-bd0941f19a19`|`5bea0b93-b007-47e5-9294-e97cbbde54bd`|`acd032c0-a3ea-4cd1-a486-1a579a953bd7`|45|
|JackalHelm|`fd6cbe34-5e59-4aa2-ac7e-12017ff37c85`|`0a9ec172-ae8c-4878-ae78-3cd566c5b92d`|`0de56889-b90f-4cbf-aa00-0ef12fcb82bd`|45|
|JadeTea|`ef22e9c9-403e-41cc-a41e-7e7ed25939f2`|`b3ab51ec-3c49-413f-aad4-cfee47559534`|`f8771b7b-e065-4008-93f0-ce5813950b3b`|45|
|LotusDancer|`2136f5a8-c430-4f84-9ccc-ee7d08640087`|`e16cfa63-12fd-4497-8249-635aeb37f262`|`35f8a9a9-a24d-4f1c-a882-ca385028cf81`|45|
|NightWarden|`47828c1f-78a0-43dd-857a-d3c020967f46`|`8e4240d5-41ce-4206-86fd-7d9837178573`|`ef003404-2636-42ca-bb03-fa5d4ad3e9f0`|45|
|OchreHand|`25c6eddc-b2bb-4373-8365-f676df8d5e1c`|`8759c9d3-9f1d-4245-842f-1570163f50c0`|`46026973-a16d-46be-a21b-faab1822863c`|45|
|PearlSongstress|`27ffb384-5899-410e-8a8b-55ada0530b13`|`677f34d8-a3c8-489b-81d1-68e43518337d`|`574a7d42-99c6-470d-b6c9-1a04458933bb`|45|
|PlumHost|`27efe4d1-9e9a-4e33-b1e0-81589aecd21c`|`b8cc5b8c-380e-4255-b2f8-afd416bd2435`|`702b0e0d-0585-4a95-9e89-a184db4c5856`|45|
|ReedPipes|`6e70ebf0-705e-45ad-9620-986e7a4d9399`|`e8e3711e-5ad0-4aab-9555-9fbd03be44bd`|`7362a83d-db91-4cd2-b5df-2a238f13eec1`|45|
|RubyDancer|`f6d8c28e-29d2-44d1-88f9-ab9d2821ed5a`|`f3bb25f6-5301-4189-96c0-53fda6bb8ca0`|`eab56e4d-618f-4c09-824d-7d52e18ad27f`|45|
|SaffronPour|`e15e8104-6271-484c-b516-d548fa6a6e97`|`63592ef9-97b8-4fa1-9874-160514ebd09c`|`1eb9124f-6c46-4d4a-991e-7809b342a372`|45|
|SnowWidow|`c7b67dbc-19b1-407e-be75-924ca6ce56d5`|`414b9ed5-5507-4533-8e9f-e3da1235470f`|`f3891ec4-ca2d-4ec7-bc46-084b4715789d`|45|

## 原样保留、未在本版出场的备用黑甲

|人物|建模|预检|绑定|点数|
|---|---|---|---|---:|
|DarkCourier|`3d189d2e-d775-40ab-971e-32860451cfe1`|`9c9c3c96-74bc-47de-bcc0-96eb14695d4b`|`629fbfd8-ec08-4fa4-bdf2-9da925ad204c`|45|

## 楼内外与鬼市的其他器物

|器物|建模|入库面数|纹理上限|点数|
|---|---|---:|---:|---:|
|BankBailer|`7770874f-3d33-4ea1-b412-3de453b286cc`|11,072|512|20|
|BankFather|`27e5e33b-f151-406e-a090-10548a83272d`|10,580|512|20|
|BankNetter|`aecc943f-b4e4-4194-a5ad-7c38c8cf6331`|10,826|512|20|
|BankOar|`fe4c6355-ab6d-4b22-909a-56c70f599a77`|10,904|512|20|
|BankPuller|`d18e4de9-3681-41e4-b828-055b8d7bf3fa`|10,866|512|20|
|BankSinger|`b4d0c4d9-931d-4179-9051-36a407e68902`|10,914|512|20|
|BankSteersman|`1237889d-a3f9-4402-b522-0c49ebc2fe97`|11,054|512|20|
|BowerHarp|`a4bf7f8a-fada-4b32-9b2d-72394344df69`|25,598|1024|20|
|BurnishedPall|`c0f33dff-5ef0-493d-95c6-55c1bef0407a`|33,272|2048|20|
|CedarTools|`b20f1eab-fb81-46d6-8370-97aa012dfc23`|24,368|1024|20|
|ClayPlayers|`4971a47a-4563-4129-aa93-2ba8bbab3fe4`|27,640|1024|20|
|CloudUrn|`e97f0e44-1793-4da0-8e92-833ecb89c951`|25,060|1024|20|
|ColdBoat|`f2915f20-4c67-4aae-bf67-625383e25444`|22,942|1024|20|
|ColdShackle|`2da17e14-fed8-43bb-9fe3-96cb6f51129f`|11,670|512|20|
|CopperChui|`ce2c4e95-9bc3-431d-b61e-b5d693363e0a`|27,172|2048|20|
|CragOrchid|`92057798-dd9b-4d21-915f-9a700fd1d5ae`|13,054|1024|20|
|CranePair|`3e3092aa-dcd7-4687-acbc-502bb484b47d`|23,042|1024|20|
|DripOverhang|`236e3e0f-f57d-4515-80ad-2f2f4f188bdd`|25,286|1024|20|
|EarthKeeper|`6f74c7f0-a739-48f8-8d18-49a9f545c72f`|34,276|1024|20|
|ErodedPinion|`13ab1f37-3ca1-4814-9c85-770abdeb517e`|27,038|1024|20|
|FallenCedar|`cb88e9cc-9132-4d4c-9017-93987a25bab6`|21,808|1024|20|
|FerrySlate|`c20b3918-c28a-4435-8ae6-5a766aa652b4`|27,090|2048|20|
|FireDuck|`598bd244-b9e6-4df6-9f98-36b121f15616`|19,074|512|20|
|FlutedShelf|`6a0ed980-6684-40a3-9782-2a07b00ac551`|22,404|1024|20|
|FogShelf|`50e25274-8b57-4648-91a7-71e3353e71a6`|20,662|1024|20|
|FoilMoney|`ecef1f1d-2bb4-4325-90e7-e141a97d518b`|12,926|512|20|
|FoxPortal|`ab85ca65-8a74-4345-97da-03f1191e0a17`|37,186|2048|20|
|FrostChair|`8183a004-3a06-4156-b0ce-8645d017cb2c`|33,612|1024|20|
|FrostUsher|`44c5aac1-f664-41d4-8a85-5c46c873b0e6`|17,464|1024|20|
|GreyKiln|`1d951232-123e-468d-ac56-7abb9e7d004f`|31,536|2048|20|
|GroomingBox|`2fb54169-e67b-4cd5-ac3c-b2273ebdb25d`|21,670|512|20|
|HalfScull|`5de0ee71-4c41-4875-9687-d0afd8d422a8`|16,384|1024|20|
|HorseGuardian|`a15d6ee4-1916-4c41-91e6-6aef75e344fb`|28,328|1024|20|
|JackPlane|`f8407b56-15e4-4a31-8285-12a0f43e723a`|12,502|512|20|
|JadeBranch|`85efc74b-cb2c-4018-9e40-094834eb4405`|27,428|1024|20|
|LakeDressing|`6f1a8e06-7e4d-424d-b12b-ce54b321b291`|26,446|1024|20|
|LatticeDragon|`789f2e67-7f67-43e6-b985-30aa9e75a188`|34,774|2048|20|
|LilyBier|`a6c5c810-aecd-409b-abaf-a5e887e8b266`|32,140|2048|20|
|MandarinCrown|`5c8c733d-cd7c-413e-9181-f80b6b86fed8`|21,224|512|20|
|MoonIngots|`df5f48f7-95e7-4f7c-8f07-91f67ba3d83d`|16,652|512|20|
|MoonPavilion|`5dcab6b3-b033-4df0-82fa-acf29ea94d43`|22,166|1024|20|
|NightLedger|`0cbb92e0-1f4c-44cd-8bab-bb0c9c6be125`|22,892|1024|20|
|PaleWagon|`bc26559e-b92c-4129-a453-c0b9ba75079b`|26,216|2048|20|
|PaperChanter|`7fd53ad1-daa4-4848-9fd0-2b4721f0b5ec`|20,648|1024|20|
|PhoenixSeat|`e177377d-bc3a-4189-ba0f-7d692b3b3b32`|26,328|1024|20|
|PlumFold|`f851d6ba-dde3-4fd6-8408-d5f9e2810183`|21,182|1024|20|
|PowderShards|`8d6972ca-c20d-42a8-b5e5-14df2fcd91df`|16,076|512|20|
|RawPall|`0ebdcdea-03d1-47d6-b519-cd4ee5c7d91e`|28,506|1024|20|
|RedNiche|`45c17645-2234-416c-8675-cbf97de5672f`|22,152|1024|20|
|ReedBones|`e1331639-3d20-4c73-9931-71039acd4745`|28,788|1024|20|
|RiverParrot|`c86f07b3-ec94-4bdb-9d9d-56dc6e0ccfc0`|20,354|512|20|
|SaltHorse|`ef179b24-b3ea-4be5-834b-de5311f5832f`|24,952|1024|20|
|SecretHatch|`381708e3-b7a1-40b6-aec9-7fb11acdf747`|13,276|1024|20|
|SnowMirror|`b4a1f1a5-6993-4dd1-be20-d2313e6c4f7a`|21,502|2048|20|
|SpiritGranary|`6afd4e5e-7e90-4712-9630-6d17976abc7d`|21,478|1024|20|
|SpiritStove|`581cd071-d79c-4287-9b5d-f461ac3ae3ea`|18,872|1024|20|
|SpringFlask|`7f663ed9-a724-413b-aa82-a81ac5d25653`|19,296|512|20|
|SupperTray|`d26d3d7c-ade7-4688-96c5-de6a2b39386c`|21,526|512|20|
|TurquoiseChub|`ac7e83c7-895d-4223-b48b-638365fe5624`|22,934|1024|20|
|TwilightStand|`f95317f8-92ea-45a5-8c8e-345d17e56cb7`|19,420|512|20|
|VarnishSet|`13c57728-e913-40f0-aa59-c9eea86a5d1c`|17,566|1024|20|
|VigilLamp|`3ecde09a-9334-47ba-9cdc-507eda811844`|14,226|1024|20|
|WaxParasol|`6f5c20c5-5a0a-4cb3-9c87-82ea47e80879`|26,470|1024|20|
|WhisperDao|`1db1d6d6-34e0-40b8-b1b8-a59ce485d3a7`|13,208|512|20|
|WhiteBachelor|`a36d216d-e3f8-4416-b858-2c827ddc3c15`|31,166|2048|20|
|WhiteMatron|`0e9a2a5d-41cc-4cb0-a131-9acea4169688`|28,840|2048|20|
|WickPagoda|`9e4bcb4c-b762-405c-9b5d-cb3228a0e290`|33,166|1024|20|
|WickSister|`d89d5ce0-9115-4fe5-966d-3b04d6a647ec`|23,492|2048|20|
|WillowHart|`0798cd80-a735-421f-b613-50bd3448f0d9`|25,574|1024|20|
|WolfBack|`c46ab25d-7117-4395-9fde-82c6ae64fabb`|12,456|512|20|
