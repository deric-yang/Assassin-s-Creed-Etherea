# 丰乐楼上层的 Tripo 原件与用量

本次从 Eaves230 的 235d6995 起计。16 位成年角色和主角借用的浴衣各有一份模型、预检和绑定，32 件器物各有一份模型。83 条成功任务共用 1,425 点，人物计 720 点，浴衣计 65 点，器物计 640 点。完成后查询余额 1,310 点，冻结 0 点。下表的点数取自成功任务回执。

原始文件按下表首列放在制作机的 `SourceAssets/Characters/<名称>/`。建模文件名为 `model.glb`，人物骨骼文件名为 `rig.glb`。请求、任务、回执与 SHA-256 存在各自目录中。原件、账户信息与联网调用都不进入试玩包。角色的面部、手形和服装在本地继续制作，动作按游戏的台位、节奏和手中实物另行编排。

红绫、琥珀、燕双、韩掌柜的首次绑定请求在本地留下未确认记录，没有返回任务号。等结算窗口过去，查询提交时段的使用记录，其中可见四次预检，没有对应的绑定或冻结点数。保留首次记录，单独登记四条成功的 portrait 任务。每条 25 点，已计入合计。

核验时在工程根目录执行 `./Local/py/Scripts/python.exe Tools/credits_check.py --upper`。保存原始文件的制作机可以追加 `--originals`，核对 66 个 GLB 的长度和 SHA-256。对照[人物表](../../Design/Silhouettes.json)与[器物表](../../Design/Foundry.json)可查到每个原件的路径和任务时间。每个角色的姓名和位置见[楼内站位](../../Tools/upper_cast.py)。

## 人物

|人物代号|建模任务|预检任务|绑定任务|点数|
|---|---|---|---|---|
|CinnabarBloom|`5cd2cf00-fe0e-4998-8232-697439b5c3cf`|`86b8a1e7-aa2a-4cad-9c82-abd865695bf7`|`697e132a-7464-4069-a260-17518d2143e4`|45|
|NightPear|`830ff1a4-09df-44a9-b731-996191dd4409`|`1d471f7f-2a00-4030-9222-663523b20648`|`00a734ac-5128-4b33-b06d-c38c6d0a50f8`|45|
|LakeMatron|`7f21257e-394e-4a89-a159-1f222173a5a4`|`bddb04a5-ecb7-4e90-9fd5-bd49e3d5de09`|`fb92c2d9-296b-4c3d-aa18-f10fe9a36cbb`|45|
|PearlGuest|`c1bf3001-a0f1-44ea-b89f-91f2826ffca6`|`33542462-095b-4f09-a4ec-9ca10b46c716`|`4a876a6d-ab0c-4bde-a293-2a28304ff4ca`|45|
|PearlSinger|`d6dc3bad-9f84-4509-9c11-b21fd7ba48cc`|`aa7d986f-1726-4703-9fca-073c331015d4`|`49ded6b2-46ca-4789-a63a-6360ebc0cb43`|45|
|BirdDancer|`1ce86d29-23c6-4bc0-841a-a37d88af5559`|`a29429ac-64eb-49e3-bd68-d062c706e119`|`00802f9c-8e2b-462f-8049-b7cc1a02655c`|45|
|TeaDrummer|`94cd761a-7b03-4f41-bde7-9529eb05da02`|`8b0024a7-2b85-4f88-9b37-beb5cb37c1cb`|`83e502d3-bd80-452d-b79a-f2997619670c`|45|
|OrchidKeeper|`b6702030-17f6-4158-bd16-691fd7a7f6fa`|`d1eb1f4d-e24d-4fd2-af39-92a7f57575fb`|`52c185b1-09ea-41fa-908b-1670ad78b77e`|45|
|CypressMist|`3a144993-5aa9-4438-a011-0531e6bb839b`|`10394930-eb4a-4191-84ef-c52f4b990a11`|`9f9b9ed6-fa03-4242-8412-378c13bf4786`|45|
|RestingJun|`25b2dd76-ac2c-4ec0-ad70-a65bc7b26964`|`c575a082-a3c9-4dc9-a1cf-47ca5b6aa64c`|`986cfe00-c922-495c-b6b2-14408b0136ae`|45|
|TeaBath|`a43a3ca8-8783-41cb-932d-ddb986a69295`|`43392d3a-63ae-4539-99b7-2055aba96d9f`|`a193e483-f850-428a-acf4-1cd770708806`|45|
|NightScholar|`b72ad971-ac81-4016-8e66-6bee4e14ab89`|`230c0213-764c-4fca-8649-9b48b711b8b0`|`d7a1867a-0e87-4ff4-9d75-b8d456b0461a`|45|
|PlumSlipper|`a5561943-87a6-46ac-aa8a-f246f5efd0c5`|`2ad34b05-d34f-4c31-b402-86e7138f81d5`|`59de5442-2e83-424f-a903-99df192a350b`|45|
|AmberPerfume|`05565dd7-8c4e-4609-ad87-1adec121ca4a`|`d80bf4d7-7009-49c5-a810-71949d3a26b6`|`2113f014-f9b1-4095-a776-c3a00e838f21`|45|
|WispSwallow|`ee7c8af2-78b2-4385-9722-7fbf6bd13b8f`|`f0facd3b-83b2-4c9d-8652-d5c882fe7904`|`0886bc42-1fd4-43fb-ac2d-51d30e9dc018`|45|
|PoolReed|`6d2d51c7-a1f1-40e0-b30d-cb1effbfe5ae`|`43a39026-6fb3-493e-a8cb-1c26ec9462be`|`b0968e0e-af2c-4500-8135-eef12adf0200`|45|

CinnabarBloom 为丹娘、NightPear 为香梨、LakeMatron 为柳妈妈、PearlGuest 为许四郎、PearlSinger 为流莺、BirdDancer 为青鸾、TeaDrummer 为陶青、OrchidKeeper 为兰嫂、CypressMist 为素心、RestingJun 为罗二叔、TeaBath 为小泉、NightScholar 为温生、PlumSlipper 为红绫、AmberPerfume 为琥珀、WispSwallow 为燕双、PoolReed 为韩掌柜。

## 汤院借衣

浴衣以主角的原始定妆图为底稿，通过 ImageGen 绘制[裹身浴衣设定](../../SourceAssets/Characters/LotusHeron/Concept.png)，保留[原始要求](../../SourceAssets/Characters/LotusHeron/concept.txt)，再交 Tripo 进行图生模型与绑定。见[浴衣与底稿](../../Design/LotusHeron.json)。本地用 [linen_wash.py](../../Tools/linen_wash.py) 将布料和人体适配到主角原有骨架，制作指弯、眨眼和掬水动作，沿用原行走、转身与上阶动作。

|主角造型|建模任务|预检任务|绑定任务|点数|
|---|---|---|---|---|
|LotusHeron|`e3a6076e-8464-4f7b-9cf9-f7381fcf8bf4`|`111d4b03-3094-4357-84eb-8ffd438b7858`|`437e815d-9b12-44a9-8166-9cc31c20c06f`|65|

## 器物

按原件各一份计，共 705,948 个三角面。不同房间重复使用同一资源，贴图上限按屏幕占比设置。

|器物代号|建模任务|三角面|纹理上限|点数|
|---|---|---|---|---|
|BathDragon|`724f0041-58c0-4200-9c78-619697e2c011`|29,208|1024|20|
|BlossomAlcove|`81c15747-0dc5-415b-879f-97930f5b3040`|45,506|2048|20|
|BronzeBells|`a0f2f2fe-2b55-492b-acbb-3b876fd2db98`|31,932|1024|20|
|CedarBath|`c2f7df2c-91a5-4b5f-af1e-ce62c03781b9`|22,516|1024|20|
|CedarBucket|`f32eee74-eede-4fdb-9e5b-264244498f3e`|13,994|1024|20|
|CopperWash|`a78b95d3-b3ca-4343-abe2-4bcbd52c2dbc`|20,892|1024|20|
|CraneSteam|`c610c1cd-cd6f-4d75-856a-3f71245f1e52`|23,882|1024|20|
|DryShoes|`b704c4cc-fe84-4785-a996-5c36a492f7b5`|13,308|512|20|
|GoldDucks|`5ddeb082-52f5-450c-bc23-38c7891d843e`|17,388|1024|20|
|GoldLamps|`3a2a87e9-3b51-402e-a5f1-fd61f82a59f5`|19,750|1024|20|
|GreenChimes|`c64e9022-bb4e-4296-ac14-9fb9d6fe418f`|16,672|2048|20|
|HotStones|`c908a6ab-aac3-4265-9ee9-827af85aae52`|21,542|1024|20|
|IbisAlcove|`824c41a7-c6b5-4094-88af-6f169ee7089c`|41,432|2048|20|
|IrisTowels|`8ab878b4-5e6c-444d-94f9-d82972ddb766`|12,402|1024|20|
|JadePillow|`d641c186-87eb-4ca3-8a08-473e07d5b292`|13,750|512|20|
|LeafBowl|`a5293e92-5028-47e5-af63-c891d2b15b0e`|12,788|512|20|
|LotusBoudoir|`465049b2-b3df-4997-a520-b30050c316bf`|33,960|1024|20|
|MagnoliaPlinth|`15f14cee-50e1-4017-a62b-8a14ac3a2e25`|21,130|1024|20|
|MallowShelf|`b96ece29-c09f-451c-8b32-3f16bbdafd37`|21,558|1024|20|
|OrchidKettle|`04402dc0-da72-4062-bf86-4903ab172a2f`|33,390|1024|20|
|PapercutShell|`0a387298-e251-4b9e-9aa3-f802a03486e5`|16,246|1024|20|
|PeacockSequin|`cd67c080-24da-4d36-b8c5-88b5d7afdf01`|20,950|1024|20|
|PhoenixDance|`c65d810d-fa3b-4fe1-9d0a-3ee7338de995`|36,986|2048|20|
|PoolHerbs|`e1828a4f-b073-4e32-96ce-987bf3be7045`|16,256|1024|20|
|PowderBox|`8b39fc93-0e37-4996-a5ef-12c60943d4d6`|15,454|512|20|
|QuailCage|`5a3c1de2-e00c-406e-b284-f7610c6fbaa0`|16,780|1024|20|
|RedTally|`af001f79-63e5-49d6-96bb-54c383f9ec3d`|13,066|1024|20|
|RobeLine|`120cc41c-c9d4-4e96-90da-80743f53c23d`|20,116|1024|20|
|SilkHorse|`50b7329b-7592-4e98-a137-40f149051e38`|25,530|1024|20|
|SilverCenser|`4195127b-08ce-4020-9b05-e3f0d8ad15b5`|14,082|1024|20|
|TigerSheng|`e97365b5-8540-479f-ace6-61b2cb9326b7`|16,626|1024|20|
|VermilionGong|`c3556c08-deca-413a-9914-fc59627856a5`|26,856|1024|20|
