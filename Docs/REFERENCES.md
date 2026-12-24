# Rain on the Bian | Sources and interpretation

## Composition

The [Palace Museum catalogue entry](https://www.dpm.org.cn/collection/paint/228226.html) describes the outward journey past the river and dense market near the gate, hawkers on the bridge, a large boat lowering its mast, temporary shelters and more elaborate shop entries. The [Palace Museum discussion](https://www.dpm.org.cn/forum_detail/99722.html) distinguishes the composition from a literal map of the capital. The [Harvard Qingming Scroll resource](https://ealc.fas.harvard.edu/qingming-scroll) discusses uncertain identifications. The timber crossing without river piers is informed by [Ronald Knapp's bridge study](https://www.intrans.iastate.edu/wp-content/uploads/sites/12/2019/03/Knapp_ChinasForgottenBridges.pdf). No museum reproduction is embedded in the game.

The prototype concentrates the scroll into a river approach, a trading bridge and a walled neighbourhood. Bian Canal refers to the waterway in the scroll. The return crossing, two flights to the gate walk, harvest cart, persistent drizzle and dusk lighting are original staging choices. The plan is a design interpretation. Measurements are for play, without a historical survey claim.

## Motion study

- [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) and [Universal Animation Library 2](https://quaternius.com/packs/universalanimationlibrary2.html). CC0 1.0. The [public archive mirror](https://github.com/WaviestSun/atelier-packs) lists the SHA-256 values. The extracted sources, license texts and receipts live under SourceAssets/Quaternius. The walk, run, carry, talking and one-metre climb keys are available in these two actual Standard files. The later Standard file contains no vault or waving clip by those names.
- [Foothold Core](https://github.com/gregorik/Foothold-Core), an MIT Mover project, was reviewed at the description and feature-list level for available traversal mechanics. No code or content was incorporated. This game uses CharacterMovement plus swept capsule travel.
- Dark wet masonry, timber, a slow river and amber lights are targets from the creative brief. No commercial game archive or extracted model, rig, texture, animation or scene enters this project. Visual parity with commercial reference scenes is an open aspiration.

## Generation records

Original character task inputs and receipts are stored in SourceAssets/Characters. A rig and its raw mesh each retain their original binary before basis conversion, scale normalisation or animation. Developer instructions for [Tripo generation](https://developers.tripo3d.ai/en/docs/generation-text-to-model/standard), [rig check](https://developers.tripo3d.ai/en/docs/animations-rig-check) and [auto rigging](https://developers.tripo3d.ai/en/docs/animations-rig) were consulted. The older biped rig option with Mixamo names is intentional. The names specify a convention and confer no third-party content.

The [ElevenLabs timestamps API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) provides the Mandarin takes. [Sound effects](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert) use the account's existing subscription. Provider output stays subject to the account terms. No ownership or independent CC0 grant is asserted over generated assets. Speech lines and movements are original selections and adaptations. The project records IDs and costs, without storing credentials or expiring output URLs.

## Willow Court and the seven studies

The requester supplied seven images for lighting and scale. Untouched study copies and checksums are under Research/VisualTargets, outside game content. These observations guide the contrast of wet surfaces and overhangs, mist hierarchy, hue and paper drift. The map, silhouettes and animations are built separately.

The [National Palace Museum entry on Literary Gathering](https://theme.npm.edu.tw/selection/Article.aspx?sNo=04009144) describes attendants at a small tea table. The [Palace Museum study on tea](https://www.dpm.org.cn/journal/261619.html) discusses dark bowls and pale tea foam. I used their indexed descriptions to inform a side station, ewer and dark tea bowl. Full entry and [bowl article](https://www.dpm.org.cn/Uploads/File/2019/11/30/u5de2345aaecc1.pdf) fetches failed during follow-up. Serving prepared tea here is an abbreviated fictional exchange. No image from these records is part of the game.

## Paper Steps

The [Qingming chapter of Meng Yuanlao's memoir](https://www.shidianguji.com/book/HY0001/chapter/HY0001_59), in the indexed classical text, describes street-side paper constructions shaped like buildings. The [Palace Museum collection entry](https://www.dpm.org.cn/collection/paint/228226.html) distinguishes prominent elaborate shop entrances and simple shelters. A papercraft shop and the rhythm of the open street draw on that distinction. The terraced courtyard, passage and view corridor are inventions for walking and sight lines.

## Rendering tools

The height bake uses the installed build of [ModernGL](https://github.com/moderngl/moderngl) as an offline development dependency. Its Python package, OpenGL code and bindings are not staged with the game. [Epic's PSO precaching guide](https://dev.epicgames.com/documentation/unreal-engine/pso-precaching-for-unreal-engine) informed the performance checks. The actual console variable and precompile count were checked against the installed 5.8 source and local runs. End of focus and pipeline timing depend on the driver and are not guarantees.

## The south lane

[Dongjing menghua lu, chapter three](https://zh.wikisource.org/zh-hans/東京夢華錄/卷三) names a Yu family dye shop on Shuigui Street. It gives no plan for the gallery here. The lane, watercourse, people and shop layouts are inventions. The [China National Silk Museum's exhibition of early resist-dyed textiles](https://www.chinasilkmuseum.com/yz/info_18.aspx?itemid=25774) shows the punctured dots of stitched resists and the variation between tied motifs. Several displayed examples are earlier than the setting. They inform how the pattern edges break up. All cloth patterns and meshes here are original.

## Peony Shed and the ball court

[Dongjing menghua lu, chapter two](https://zh.wikisource.org/zh-hans/東京夢華錄/卷二) describes multiple performance enclosures, a Peony Shed and stalls in the same entertainment district. [Chapter five](https://zh.wikisource.org/zh-hans/東京夢華錄/卷五) identifies rope artists and variety acts. [Chapter seven](https://zh.wikisource.org/zh-hans/東京夢華錄/卷七) describes drums and acrobatics at a separate presentation. These are cues for the new production. The street address, plan, costumes, programme, fire display, stage rigging and characters are inventions.

The [National Museum of China](https://www.chnmuseum.cn/yj/xscg/xslw/201812/t20181224_33211.shtml) discusses single-goal play, keeping the ball aloft and a mixed group depicted on a mirror. The [China Sports Museum](https://www.olympic.cn/museum/tyjypt/2020/0408/314165.html) discusses a raised net between two long bamboo poles. A [CCTV account](https://www.cntv.cn/program/zbzg/topic/geography/C15416/20060310/102020.shtml) describes a demonstration of the goal eye and stitched panels. The compact practice ground, target size, timing, return patterns and scoring are designed for play here. No illustrations, extracted game data or pages are included in the playable build.

[Chapter six of Dongjing menghua lu](https://zh.wikisource.org/zh-hans/東京夢華錄/卷六) places cuju, rope acrobatics, music, paper figures, decorated scaffolds and moving water in its description of Lantern Festival entertainments. That passage concerns the imperial precinct and a different holiday. The two luminous carp, copper rain bowls and the small ward installation are an artistic transfer to the playhouse lane. They are not claimed to be features of Zhang Zeduan's painting.

## Shadow players on the south walk

The list in [Dongjing menghua lu, chapter five](https://zh.wikisource.org/zh-hans/東京夢華錄/卷五) names shadow performers in the entertainment enclosure. That short mention prompted a second, smaller theatre on the return walk. The Dragon Gate is an original staging of the carp folktale. The timing, paper mountains, bronze sun, wave panels, animal cutouts, joint geometry, trading booths and positions in the quarter were drawn and blocked for this game. The light reaching the audience is simulated with a bright linen material and thin reliefs in parallel planes. No image of a historical puppet is sampled.

## Working landings

- [Palace Museum, The grain landing](https://img.dpm.org.cn/Uploads/pdf/6158/T00074_00.pdf#page=1), inspected 17 December. The illustrated commentary describes cargo boats at the bank, planks, labourers and a receiving clerk. The short hull, berth, workers, conversations, loading sequence and access route here were composed for this map.
- [Palace Museum, study of the farming and weaving pictures](https://www.dpm.org.cn/Uploads/pdf/1939/T00021_00.pdf#page=1), inspected 17 December. The account of Lou Shou's sequence informed the choice of spring cocoon trading and reeling. This is a separate visual tradition. The four landing trades and exact implements are imaginative additions to the playable district.
- Internal audio. B193–B200 recorded with the original game account through ElevenLabs. Mandarin lines under Design/landing_cast.tsv. English subtitles in the game. Eight retained performances total 25.84 s. B199 was rerecorded with clearer wording. All original MP3s, alignment metadata and receipts are under SourceAssets/Audio/Cast or the excluded Review/MarshBlue directory. No service credentials are required to run this project.

## Wings over the Bian

The arrangement of the flock comes from the painting Ruihe tu, attributed to Zhao Ji. The [People's Daily account of the Liaoning Provincial Museum work](https://paper.people.com.cn/rmrb/pc/attachement/202602/22/b939e6c5-eba3-43bb-bfc2-e84deb8d1bba.pdf#page=1), inspected on 17 December, describes two cranes resting at the ends of the roof and eighteen circling above. It concerns a different city gate and festival. This district uses a fictional riverside gate, a procession of paper lanterns, and an imagined flight in spring rain. The scene borrows no photographic material from that painting. All the geometry, lantern layout, movements, surface patterns and eight camera paths are original. See Tools/bian_cranes.py, Tools/crane_paper.py and Tools/flight.py.

The original score is generated from the note list, modal strings, filtered air noise and reflections in Tools/crane_score.py. No sample library is involved. A copy is packed into Distribution/Workshop/WingsOverTheBian.blend on channel 1 of Wings over the Bian. SourceAssets/Audio/WingsCueSheet.json gives the performance times and SHA-256 of the 48 kHz stereo master. The game mixes that master with the existing atmosphere and gesture effects.

## The fire watch

[Dongjing menghua lu, book 3, section on fire watch](https://zh.wikisource.org/zh-hans/東京夢華錄/卷三), checked 17 December 2026. The entry describes brick lookout towers, watches over neighbourhood streets, ground-level service buildings, buckets, ladders, heavy ropes and mounted messengers. Those details informed the building massing and yard. The location behind Bridge Street, dimensions, turning stair, route over the roofs, and the courier’s actions are inventions for the playable map. No printed page or external mesh is included in the level.

The fire watch and fittings use the same project materials as the gate. Geometry in Tools/bian_watch.py includes the water store, brickwork, returning tackle and carved bell. Tools/watch_motion.py and Tools/watch_path.py add an original six-second grip and landing motion derived from the courier rest pose. Tools/watch_sound.py synthesises two 48 kHz tracks from resonant modes, filtered air and impacts. Tools/watch_edit.py fits the Tripo courier and the original Blender dispatch costume to the travelling mechanism. The High Watch scene in Distribution/Workshop/HighWatch.blend holds this rig, two effects, four cameras and 642 frames. The first 48 frames show the new original suspended elm striker. Two hangers with separate hinge axes keep the log horizontal. The collision centre is keyed at frame 26. The game uses the same brass and iron surface study as the fittings elsewhere in the ward, from Tools/metalwork.py and the previously credited rock_face scans. The trolley and the courier's bell signal are invented for traversal.

## Lantern Mountain at the potters' walk

The account of the Lantern Festival in [Dongjing menghua lu, chapter six](https://zh.wikisource.org/zh-hans/東京夢華錄/卷六), read 17 December, describes an elaborate open-air scaffold near the palace. It mentions three entrances, water raised by a windlass to a wooden tank, releases in the manner of a waterfall and two long dragons bound from straw and covered with lights. The water jets and the lit dragons occur separately in the text. Moving this spectacle into the potters' district in spring, combining the spouts with the dragons, and adding public stairways and a traverse behind the lamps are imaginative choices. The short street here is fictional. The performance does not claim to document what was on this part of the scroll.

## Rain contacts and earthenware

The six shop designs with separate tile cuts and WatchEaves use individually shaped cover tiles and shallow channels from Tools/kiln_course.py. The slip and the little patches of moss use the rock_face, mud_forest and rock_pitted_mossy CC0 textures listed with author links and checksums in SourceAssets/Architecture/surfaces.json. The analytic reflection is the artist's interpretation of a break in the clouds. The impact particles, surface lift and travelling rings in Tools/afterdrop.py use the same wind and wave formulae as the Bian scene. No excerpt of a game shader, texture, image or animation was imported for this work.

## A Handspan to Spare

The [Palace Museum catalogue record](https://www.dpm.org.cn/collection/paint/228226.html) identifies the scroll by Zhang Zeduan. Its [discussion of action at the bridge](https://www.dpm.org.cn/forum_detail/99722.html) describes the pole, the late lowering of the mast and the reactions of the people around the boat. Consulted 17 December 2026. The production reinterprets the moment with a grain boat, four fictional residents, a folding rig, a second bridge and a travelling camera. The dimensions, timing, cargo and handling of the vessel are artistic choices. No museum media are included in the playable files.

The performers draw on the project's original Tripo body and wardrobe library. Original Chinese lines B213–216 were performed with ElevenLabs v3. The final voiced requests carry performance cues. Plain dialogue and English captions are separate in Design/grain_cast.tsv. The selected recordings and service receipts live under SourceAssets/Audio/Cast. Superseded reads are under SourceAssets/Audio/Review/Grain02Previous and the alternate auditions under SourceAssets/Audio/Takes/Grain02 and Grain03. The service reported 21, 52 and 12 character credits for the three rounds respectively. All review takes and receipts stay outside packaged content.

The cries BelowTheArch and JustOneFoot are additional lines for B109 and B01. SwiftWarning belongs to B215. The English adaptation and directed Mandarin text are recorded in Design/encounters.tsv. The repeated BelowTheArch used a clearer phrase after a misreading. Its first take and receipt are in SourceAssets/Audio/Review/SwiftBow. The reported charges for additional readings were 7 plus 24 character credits, bringing this chapter to 116. The three original synthesized tracks RiverSwift, Belay and ArchWake are produced in Tools/grain_sound.py. SourceAssets/Cloth/Swift.json records both original sail maps. Source code, receipts, offline audition material and study captures stay separate from the shipping data.

## Shop gables and suspended carvings

Consulted 17 December 2026. The [structural description at ICOMOS China, section on overhanging gables](https://icomoschina.org.cn/Upload/File/202108/20210804181048_6645.pdf#page=152) explains the projecting purlins, the raking boards protecting their ends and the names of pendant and foliate ornaments in the Yingzao Fashi. The [Shanghai garden authority's illustrated note on details](https://lhsr.sh.gov.cn/jnylwh/20230420/6a12035fa880499089cbd9cfdf3b4813.html) locates the hanging ornament below the ridge of the overhanging or half-hipped gable.

Tools/gable_joinery.py uses that placement as a guide. Recessed smoke screens, two layers of chamfered boards, round pegs and the split fish, seed and six-petal pendants are original modelling choices. Ornament density, colour and shop assignment are conjectural. The structural source also discusses much later rules for dimensions. Those have not been used as an exact survey of a Song street. No plate, texture, model or code from either reference is bundled.

## Two Kingfishers

[Dreams of Splendor of the Eastern Capital, book seven](https://zh.wikisource.org/zh-hans/東京夢華錄_%28四庫全書本%29/卷07) describes a display at Jinming Pool. The passage about water swings places two painted vessels, a swing, tumbling into the water, percussion and flute in the same account. Seen in the text itself. The work records a different venue from the Bian riverfront on this map.

This adaptation locates a pair of swing boats at the south timber quays. The kingfisher theme, relative timings, overhead hand bars, working dimensions, separate upright and head-first entries, brakes and recovery route are original staging choices. No claim of a surviving survey or exact reconstruction is intended. The reference informs the event, with no copied modern game files, recordings or film frames included.

## Dress for the riverside fair

In the [seventh book of Dreams of Splendor of the Eastern Capital](https://zh.wikisource.org/zh-hans/東京夢華錄/卷七) the spring passages describe the trade in flowers and celebrants wearing them. Read in the text. Cut blossoms on playgoers and flowers for sale carry this detail over to the fair. The modeled cloth wraps, positions of ornaments, head shapes, occupations matched to them and color choices are modern art direction. These are not portraits of known individuals or a catalogue of extant headgear. The geometry is locally authored and fit to slices taken through the project's generated Tripo heads.

## A stage ornament for the Peony Shed

Wu Chin-fen's [museum article on the portrait of Gaozong's empress](https://theme.npm.edu.tw/Academic/ChineseArtDownload.ashx?bid=5435&eid=217#page=3) describes a diamond of four small pearls at the brow and similar decorations on the face. Read the description in the National Palace Museum text on the Southern Song court. The later court portrait does not document the dress of Northern Song performers. Our mistress of revels and ribbon dancer wear small, procedurally shaded brow ornaments for theatrical effect. The petal stamps, facial weathering, facial marks and casting choices are artistic inventions. Neither the museum image nor a digitized face appears in the material.

## Travel and handoff captures

Motion capture

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
CMU Graphics Lab, Carnegie Mellon University
https://mocap.cs.cmu.edu/

The 100STYLE Dataset - Ian Mason
https://www.ianxmason.com/100style/
BVH retarget by Daniel Holden
https://github.com/orangeduck/100style-retarget
Creative Commons Attribution 4.0 International
https://creativecommons.org/licenses/by/4.0/

Adaptation in this edition includes new target skeletons, selected and blended frames, per-character re-timing, pose correction and contact constraints. No endorsement by the source performers or providers is implied.

The public motion listing at https://github.com/una-dinosauria/cmu-mocap/blob/master/cmu-mocap-index-text.txt was consulted for clip identifiers. SourceAssets/Stride/CMU/provenance.json records upstream files and checksums. Only the opening bytes of the C3D containers were used to verify sampling frequencies and counts. SourceAssets/Stride/100STYLE contains the README, license, per-clip checksums, bind poses and selected BVH tracks. No Geno mesh was used. The BVHs and the ASF/AMC files are research and authoring inputs. Only derived animation sequences for our own rigs are cooked. The selection also includes evaluation takes which need not appear in a build.

LAFAN1 and other no-derivative motion sets were excluded. The three additional user-supplied references under Research/Scroll are non-cooked visual studies for the Chinese interface. The previous default English game language for this project was superseded on December 18 in the user's request for a fully Chinese game.

## 汴水听澜 · 舆图与题签

用户 2026-12-18 的新要求指定中文游戏界面与对白，优先于早期的英文显示约定。资源名、路径、标识和测试日志仍使用英文。绘画学习资料及截图均在 Research，未打入项目。

- 底本 SourceAssets/Handscroll/Bian.png 由 OpenAI 图像工具为本作生成，1672 × 941，原始记录见 Commission.txt。以新创作的汴河两岸、虹桥及勾栏等为题材。画面不可当成历史地图。对照用户提供的三张截图研究留白、书法和图面层次。未取用对方游戏中的地图像素、标识或字形。
- Tools/brush_sources.py 从各项目取得未改动的原始字体和 SIL OFL 1.1。逐文件地址及 SHA-256 均在 SourceAssets/Script/*/Receipt.json。Tools/ink_names.py 对志莽行书进行排版，以 FreeType 栅格轮廓与合成的飞白生成 T_Locations 的 138 个字。各字体及许可证保留在 Content/River/Type。Tools/guide_copy.ps1 另把许可抄入随包 Credits。
- [霞鹜文楷 Medium](https://github.com/lxgw/LxgwWenKai) 用于正文与对白，[Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng) 用于题签，[Zhi Mang Xing](https://github.com/google/fonts/tree/main/ofl/zhimangxing) 用于行书地名。Tools/ink_check.py 检查游戏汉字覆盖和许可、字库哈希。两款标题字库缺少间隔号时整行回到文楷。
- 现有中文配音对应中文文稿来自 Design/cast.tsv、Design/encounters.tsv，姓名行当由 Design/neighbours.tsv 提供。Tools/lanes_zh.py 删去录音指示再写入角色与问答数据。

## 汴水听澜 · 亲子同行、攀游与街头小戏

- 这一版主角沿用原有 Tripo 行者骨架。Tools/stride_cut.py 重新裁剪身形、腕口和着靴后的脚踝权重，Tools/silk_archive.py、silk_takes.py 和 silk_edit.py 保留可重建的工作文件。运行时衣片和系带独立于裸骨骼动画。
- 走跑参考 [CMU Graphics Lab 动作库](https://mocap.cs.cmu.edu/) 的 35_01、35_18 和 127_08，起跳与落地参考 127_21、127_26，登阶采用 114_09，越过深檐的移手采用 01_12。这些原始记录另存于 SourceAssets/Stride/CMU，数据编号与摘要见 provenance.json。石阶、墙角、落脚和支手要配合游戏实际碰撞。角色的最后姿势经过重定向、约束与接触修正。
- 水下节奏取自以上 CMU 125_04 和 125_06 的陆地模拟游泳动作。Tools/stride_swim.py、stride_crawl.py、stride_oarside.py 使用原始摆动与换气节拍，按汴河水面和人物尺寸调整关节。沿舷短游的取样段为 125_04 的第 2518 至 3120 帧，原记录 120 Hz，重算为每周期 94 帧与一个重复帧。派生文件和逐段记录在 SourceAssets/Characters/FerryRunner/Prepared/Oarside。正式导入数据为本项目的 Tripo 骨架所用动画。
- 市民和孩童还使用 Ian Mason 的 [100STYLE](https://www.ianxmason.com/100style/) 与 [Daniel Holden 的 BVH 转换](https://github.com/orangeduck/100style-retarget)，按 CC BY 4.0 保存原出处和改编说明。幼童慢走、跑动和雀跃的来源及步频见 Tools/small_steps.py。童子白打从 CMU 的 10_01、10_02、10_03、10_05、10_06、11_01 取踢、接等片段，由 Tools/pupil_touch.py 配合球路。均为本作骨架的改编动作。
- 四个儿童基型从已有的乐师、旅人、染工与苇女网格重新塑形，身高及腕口校准见 Tools/small_coats.py。家庭用的握手模型在独立的 Clasp 目录，不使用第三方人物网格。Tools/kin_surface.py 与 kin_skin.py 在开发机上借助 libigl 2.6.3 测量两组手部三角形之间的距离，该库不随 Windows 试玩包分发。手腕切面是开放面，表面采样不能证明所有三角形在所有时刻均无相交。
- 18 句新对白记录在 Design/kin_cast.tsv。Tools/kin_voices.py 调用 ElevenLabs，Tools/kin_reeds.py 整理电平与音色，儿童角色使用经过处理的成年合成音色。原始输出保存在 SourceAssets/Audio/Cast/KinFirst 与 KinSecond，语音准备记录见 QA/Speech_Kin.json。嘴型沿用本地 Paraformer 对齐和 60 Hz 表情轨。Tools/mien_marks.py 依据每个角色的眉眼、唇缝和个体形态拟合取景与声源锚点。
- 纸扎转花、河鲤、木排埠球局和双人狮偶均按本作场地制作。家庭路线、技艺台词和演出编排为虚构。原画仅提供构图与市井活动的观察线索。舞狮的狮头、绣球与步法混合不同时期技艺，不作为北宋风俗复原。

- 亲子版后续的台词收音修整只在本地进行。Tools/voice_release.py 从尾音仍响且周期性较强的片段中取样，使用相邻波形接续后衰减。35 段双版本的对应表、原始 SHA-256、延长秒数与修整后 SHA-256 见 SourceAssets/Audio/Cast/Release.json，修整前 WAV 见同目录 Dry。QA/Speech_Kin.json 保留当时的干声记录，当前成品依据 QA/audio_import.json、QA/Mien/Cues.json 和 Distribution/Workshop/KinVoices.json。没有克隆音色或额外请求语音服务。声音本身仍受原生成条款约束。
- 牵手和鞋底的蒙皮复核使用项目已有角色。Tools/kin_surface.py、kin_skin.py、kin_pressure.py 在离线开发环境使用 [libigl](https://github.com/libigl/libigl-python-bindings) 的三角面查询和绕数判断，运行时不加载这个依赖。

## 阿春纸铺与梨木印笺

工具结构参考[中国非物质文化遗产网对雕版印刷技艺的记录](https://www.ihchina.cn/project_details/22182)，选用其中一种以木芯托住棕皮的擦子。墨版、案上用具、三遍刷印的教学节奏、纸铺位置与阿春的言行均为游戏创作。街面体验从备好纸墨开始，省略备料和刻版。未对北宋具体铺面或器物的年代作复原断言。

- 三幅笺画《虹桥行舟》《绢市醒狮》《荷塘双翠》由 OpenAI image_gen 为本项目生成。SourceAssets/Prints/Commission.json 记录生成提示和文件指纹，三张源图独立留存。图形采样使用 Tools/print_materials.py。用户提供的地图与场景截图用于构图研究，未用作笺画纹理。
- Tools/bian_press.py 建模，Tools/press_grip.py 在本项目 Tripo 角色 FerryRunner 的原有网格上增加三种手形。Tools/press_motion.py 解算肩、肘、前臂、腕与指腹位置，保存 Woodcuts 动作和同步的刷印轨迹。工具声用 Tools/press_sound.py 的摩擦噪声与木质共振合成，配有四套变化，校验值见 SourceAssets/Audio/field_manifest.json。该场景使用已录制的阿春台词。

## 绢市木鹤、低沿与街巷握姿

- Tools/bian_strings.py 生成木鹤各节、绣球、绳索、饰件及舞台。RiverStrings.cpp 的两段转体、三次衔珠和入巢均为原创交互，未作年代考据结论。玩家指形沿用本作握槌形，提示音调用已有戏台音组。
- Tools/stride_vault.py 的低窗抬脚和双手撑起与 Tools/stride_bracket.py 的悬移同源，来自上文已登记的 CMU 01_12。步长与落点按本项目 Tripo 骨架和墙体重算。RiverPalmer.h、RiverFooting.h 与 RiverTraverse.cpp 依据现场碰撞修正掌面、臂弯和转身，不依赖原作游戏资源。
- Tools/kin_turn.py 与 kin_surface.py 在同一对肩、肘和腕约束下调整握姿。所用模型仍为项目角色档案中的 Tripo 基型与本地形变。Tools/mien_edit.py 使用原录音与原网格。工坊版保留成年音色调整后的儿童对白，声音、模型与贴图沿用原条款。

## 桥边四家灯笺

- Tools/bian_wishes.py 以本作河灯为基础，分制风车、篷船、草鞠、狮儿四盏。漂移、船舷避让和掌心握把见 RiverDrift.cpp、RiverTraffic.cpp 和 RiverWish.cpp。孩子与家中长辈、愿望和落款均为原创虚构。灯笺手势沿用本人物握槌变形，经与木灯把的近面测量调整。
- 本作四幅画《纸风车》《第八条船》《夹在书里》《绦结狮儿》由 OpenAI image_gen 生成。SourceAssets/Wishes/Commission.json 留存原提示与 SHA-256，原图与清单同目录。Tools/river_letters.py 导入图面，题字、朱印、页次和落款由游戏绘制。未从用户的其他游戏截图剪取图样。
- CMU 125_04 在 Tools/stride_oarside.py 中另取一组收束的划水动作，用于近船的避让。与公开资料中的平地模拟泳姿同源，动作适配另见本文件已列 CMU 资料。

- 蹬壁出水的 Springboard 由 Tools/stride_spring.py 生成。引用上文 CMU 125_04（陆地模拟划水）、14_34（攀梯）和 01_12（撑起），共用 Tools/stride_bank.py 已重定向的原始取样段。源帧范围和派生 glTF 的 SHA-256 在 SourceAssets/Characters/FerryRunner/Prepared/Quay/motion.json。接近石面、两脚轮换受力、手掌翻转和贴合高度按本作岸沿编排。长条码头下方没有整片墙时，腿在水中蹬动。Tools/stride_berth.py 将能碰到真实几何的部分与朝向岸线的虚拟平面分开记录。
- RiverDamask.h 绫边是游戏代码绘制的循环纹样，未使用截图中的像素。

## 掌上戏与回音

- 四件玩具与托座来自 Tools/bian_breeze.py。狮眼、须、帆、风轮与翻页均有独立转轴。藏草书中的春字按笔画手工构形。Tools/breeze_study.py 制作工坊版，游戏动画由 RiverBreeze.cpp 驱动。
- Tools/breeze_sound.py 本地合成吹气、轮响、舷声、翻纸和金铃共 20 段音效。四户新录对白见 Design/encounters.tsv 的 FoldedWind、SilkSleeve、LittleMast、YoungHelm、GrassPage、SpringMark、SilkWhisker、ApricotEyes。沿用项目中已登记的 ElevenLabs 发音者和处理方法。Design/breeze_outtakes.tsv 仅为内部读音比对。
- 掌中姿态来自同一组 Tripo 派生角色。Tools/breeze_fit.py 反推腕点、托底与袖缘，Tools/breeze_review.py 以运行时骨架重建手部并另算手与木托的间距。

### 转身和支撑步

- [卡内基梅隆大学动作库](https://mocap.cs.cmu.edu/)的 78_31 是回身时沉髋、腰肩时差、转头与摆脚高度的来源。Tools/stride_wheel.py 读取 120 Hz 记录中的第 270 至 395 帧，重排预备与回正时长，压缩躯干扭转，生成 49 点曲线。人物朝向与位移始终由游戏输入及碰撞计算。
- 同库 16_17、16_19 给出步行过弯的侧倾参照，16_51、16_53、127_15、127_16 给出跑动过弯的参照。16、36、78、102、127 组的原始文件与采样频率依据保存在 SourceAssets/Stride/CMU，provenance.json 记录逐件来源与摘要。36_02 和 102_29 只作动作比对，均未作为曲线输入。原始记录不随游戏分发。
- Tools/stride_tack.py 以引擎实际姿态重建两靴的变形网格，按同一点连续两帧的平均离地距离筛出承重帧，独立计算水平位移、转向减速最低点的离地距离和关节弯曲方向。

## 汴河行旅 · 旧衣与街市

### 侠客和城门守卫

创作时参考委托人提供的四幅服饰与持剑截图，按正侧背轮廓另绘设定稿。新侠客使用 OpenAI 图像工具生成的角色稿与鹭纹样，未从游戏安装文件提取模型、动作或贴图。NightHeron 的 Tripo 图生模型版本为 3.1-20260211，[骨架服务](https://developers.tripo3d.ai/en/docs/animations-rig) 输出 Mixamo 规格的 23 骨架。原始 GLB 和请求回执保存在制作者本机的 SourceAssets/Characters/NightHeron。公开版保留导入后的资源和加工脚本，不附服务回执、临时链接及个人参考图。

Tools/heron_bind.py 校正 T 姿势、指向、膝踝位置，配合 heron_shapes.py 构建表情和握剑手型。沿用原有步态。长摆、破袖与绣片单独受重力、惯性、风、入水阻尼和腿部碰撞影响，磨痕由 heron_age.py、heron_wear.py 按原料和部位生成。卫兵沿用 GateClerk 基型，ward_harness.py 和 ward_motion.py 生成甲片、握矛姿势及警戒动作。

剑招取自 Quaternius [Universal Animation Library 2](https://quaternius.com/packs/universalanimationlibrary2.html) 的 Sword_Regular_Combo 及收式，按 CC0 1.0 改编，重新定向、拆分连段、校正握把和步幅，并增设低位版。保留[第一集](Licenses/Quaternius1.txt)和[第二集](Licenses/Quaternius2.txt)说明、[100STYLE 许可](Licenses/100STYLE-CC-BY-4.txt)及[动作鸣谢](WorkshopCredits.txt)。这些许可各自只涉及对应的来源。

### 河面、土路与声场

水面方案参考 [Evan Wallace 的 WebGL Water](https://github.com/evanw/webgl-water) 的局部扰动和高度场思路，以及 Mark Finch 的 [Effective Water Simulation from Physical Models](https://developer.nvidia.com/gpugems/gpugems/part-i-natural-effects/chapter-1-effective-water-simulation-physical-models) 所述的大、小尺度波浪分层。工程自行实现近场差分、岸界、移动窗口、泡沫、入水水冠、落滴回波与 UE 材质。河水以浑浊为基调。液面是一张高度场，不求解水下体积。

钢刃、陶片、木屑、砖石、断枝、马蹄、车挽和风铃由 Tools/steel_foley.py、eave_notes.py 等合成。地面覆盖图同时驱动着色、移速、接地、鞋印与声音。土路、湿泥两组落脚声各混入 4 条 ElevenLabs 音效。守卫、行人共 10 条普通话警告与惊呼由 ElevenLabs 生成，台本见 Design/alarm.tsv。Tools/audio.py 导入，RiverSound.cpp 控制重复间隔与响度范围。本版四座七层塔、塔名、悬铃系绸和沿街事件为本作虚构。

## 书院、西山和瓦上街巷

《汴水听澜》中的汴水书院、西山寺院、含章塔、手腕短刃与各处签文均为游戏虚构。对话从救济饥邻、旧桥与天命谈起，不作为宋代人物言行或寺观制度的史料。各院建筑和连通方式按玩家的通行、视线和屋面路线设计。

- **人物和造像**　夫子、僧侣和六尊像分别由 Tripo 生成。人物另做骨架与绑定，造像按建筑内部的台座大小重新安排。任务编号、模型摘要、生成与绑定记录见 [eaves_people.json](../Design/eaves_people.json)。本机制作资料保留原始 GLB 与返回记录。公开工程使用加工后的资源。
- **东城旧窑**　竹箸、瓷瓯、试音木槌、马灯与釉马的模型由 [RiverChimes.cpp](../Source/Bianjing/RiverChimes.cpp) 构建。四句四声小调和窑师家的故事为本作虚构。[cup_music.py](../Tools/cup_music.py) 按瓷器的振动模式叠加微失谐的分音，生成宫、商、徵各四条短音。无外部采样。由 [audio.py](../Tools/audio.py) 导入。采用现代定音，未考证宋代音律。
- **动作和衣饰**　舞绸以两支手柄的位置和姿态约束表演者双臂。河灯、纸鸢、红绡、钟槌等分别指定持物位置与掌面。沿用上文列出的动作资料，增加滑行时的重心变化与落地时的屈膝。暗色面巾、袖内短刃、脸部旧伤和妆饰根据本作既有侠客重新制作。手腕机械声、沉脚、签筹、钟声、布料声由 [eaves_audio.py](../Tools/eaves_audio.py) 合成。
- **画卷和开场**　先从场景中取得轴测底图，再用 OpenAI 图像工具重新绘成淡设色画卷、绘制云层和题图。取材自本作场景与主角，另参考用户提供的构图与服装示例。图印、文字和揭雾范围由游戏绘制。原始图片在 [Handscroll](../SourceAssets/Handscroll) 下，更新步骤见[舆图制作说明](Handscroll.md)。
- **行车**　[车架、坐板和踏板](../Tools/bian_traffic.py)为本作制作。车夫沿用本作已绑定的三个人物，手和缰绳的约束随驾座运动。[送货路线](../Tools/eaves_carts.py)依据街道和铺面位置编排，以车轴、挽具和牲口位置复查转角。[车夫姿态复核](../Tools/cart_pose.py)使用游戏运行时的骨骼记录，配合原始蒙皮网格测量。
- **北郭、芦湾和山口**　水轮、渔罾、木槽、作物与山间棚架由本作在 Blender 与引擎中制作，见 [bian_harvest.py](../Tools/bian_harvest.py)、[bian_fenland.py](../Tools/bian_fenland.py)、[bian_yards.py](../Tools/bian_yards.py)。村民沿用本作的 Tripo 基型与动作库。水车压柄、提网、转缫车、按哨、投壶和收放纸鸢的双手按器具位置另行解算。竹鱼哨用 [fish_song.py](../Tools/fish_song.py) 合成。[yard_sound.py](../Tools/yard_sound.py) 生成三种拟鸟声与五种操作声，每种四条。曲调、谜面、三件纸鸢饰物与操作步骤均为本作虚构，鸟声不作物种识别。
- **瓦上脚步与檐雨**　[roof_sound.py](../Tools/roof_sound.py) 原创合成瓦、板、绳三组各四条落脚声。脚下的碰撞命中位置、接触面材质和实测跨桥线决定响哪一组。[rain_sound.py](../Tools/rain_sound.py) 用原有细雨素材的疏密起伏驱动落滴，近处的檐雨另加木上飞溅与微弱铃响。船索声随距离衰减。
- **瓦面与面容**　瓦缝的地衣取自本工程已导入的 Poly Haven [Lichen Rock](https://polyhaven.com/a/lichen_rock) 漫反射图（CC0）。[spring.py](../Tools/spring.py) 将岩面纹理和瓦片局部坐标结合，控制苔斑、湿痕、瓦垄和粗糙度。眼部以侠客模型的原始几何为依据，按深度区分鬓发、眼皮、眼白与旧伤。保留面部磨痕和铜镜试妆在同一材质中，见 [heron_age.py](../Tools/heron_age.py) 和 [eaves_sun.py](../Tools/eaves_sun.py)。
- **对话画笺**　原创插画《汴水独钓》以 OpenAI 图像生成工具制作。松针入右上，页脚画舟、桥、汴京民居和细塔，纸心留给台词。美术原件 `SourceAssets/Handscroll/Fisher.png`，1024 × 1536，SHA-256 为 `cd32d94f699ef89374d487d51c43f63eabc952a56267228af820b1be6e007013`。用 `./Tools/ue.ps1 -Script brush_paper.py` 导入 [T_Fisher](../Content/River/Scroll/T_Fisher.uasset)。纸边、墨刷、朱印、题头、正文和选项由游戏实时绘制。
- **书院问答**　《明伦问札》的七卷、三选一问题与 336 条答辞见[原稿](../Design/Disputes)与[编排说明](Academy.md)。现在完全使用本地预写对白。旧版选装的运行库、模型许可留在 [Licenses](Licenses) 供历史核对。
- **屋里与山外**　[空间与情节考据](../Design/ThroughTheScreen.md)按场景列出馆藏、建筑记述和访谈。汴河船难图、窟顶飞天与榻后雪屏用 OpenAI 图像生成工具绘制，见[制作记录及校验值](../Design/Chambers.json)。山窟水月像由 Tripo 生成，和夫子、知客、四天王与大殿坐像同记在[委制登记](../Design/eaves_people.json)。纸页和柜签另以本作所附字体绘制。山石由[分层岩壁](../Tools/bian_scarp.py)和[湿润岩面](../Tools/cave_surfaces.py)共同构成。
- **六卷异闻**　[手稿](../Design/Reeds)逐折记录地点、当事人的原话、可说的话、时限和离场去处。[编排脚本](../Tools/reeds.py)把不同人对同一场面的叙述和可选分支连在一起。结局与六张卷首的笺画用 OpenAI 图像生成工具绘制。见[画稿](../SourceAssets/Prints/Afterword)、[构图和校验值](../Design/Afterword.json)。每张底稿有四个画面，游戏按结局取对应一格。六处随故事改换的陈设用[木作脚本](../Tools/bian_postcards.py)造型。固定家具进入关卡，二十七份留物由[当日剧情](../Source/Bianjing/RiverTraces.cpp)选择。[初见、细看与证人](../Design/Reeds/Traces.txt)另记。另见[物件小传](../Design/Reeds/Relics.txt)与[器物造型](../Source/Bianjing/RiverCurios.cpp)。
- **六调和人声**　六首原创配乐的节拍和配器见[乐谱与录制](../Design/EastWind.md)、[分轨说明](../Design/Voices/Score.json)与[单音采样登记](../Design/Voices/Instruments.json)。使用 CC0 录音与合成音色。新增明伦堂七卷与开场、异闻、山寺书院等地访谈及过路乡音由 ElevenLabs 合成，保留[文本、角色与音频制作记录](../Design/Voices)，无在线播放。游戏以 [Visitors.json](../Content/River/Data/Visitors.json) 查找语句，实时使用 [Veranda.bin](../Content/River/Data/Veranda.bin) 驱动口形。画面与语音均为创作演绎。
- **静处的六种声音**　瀑布、曲水渠与石窟各有一段独立循环。翻书、推扫帚、拨数珠各有四种声音，避开前两次。原声由 OpenAI Sound 生成，参见[制作说明和音频指纹](../Design/Voices/InkField.json)。本地[剪辑](../Tools/ink_field.py)后[导入](../Tools/place_sounds.py)。触发时机跟随[人物手势](../Source/Bianjing/RiverPilgrims.cpp)，远近与石壁遮挡见[场景混音](../Source/Bianjing/RiverPlaces.cpp)。书面沿用[本作诗笺](../Tools/study_sheets.py)，[翻页网格](../Source/Bianjing/RiverLeaves.cpp)为游戏实时生成。
- **曲水席**　故宫博物院藏[文徵明《兰亭修禊图卷》](https://www.dpm.org.cn/collection/paint/228662.html)以水岸串起几组人物。[黄宸《曲水流觞图卷》藏品说明](https://www.dpm.org.cn/collection/paint/233205.html)记载屏风后温酒的童子。两件作品年代均晚于故事借用的风物。[渠岸](../Tools/cup_banks.py)、[书席模型](../Tools/bian_verses.py)、[题句](../Source/Bianjing/RiverVerse.cpp)和[漆杯](../Source/Bianjing/RiverCurios.cpp)为此处创作。用 OpenAI 图像工具生成[双鹭屏原画](../SourceAssets/Prints/Chambers/Egrets.png)，生成说明见[画稿记录](../Design/Chambers.json)。
- **明伦堂与琴房**　参考[《听琴图》](https://www.dpm.org.cn/vr/stone-moat/wyd_16.html)、[故宫《祥龙石图》](https://www.dpm.org.cn/collection/paint/231655.html)和[文房用品](https://www.dpm.org.cn/collection/studies.html)。[庭石](../Tools/bian_studyrock.py)与[案几](../Tools/bian_brushroom.py)均为本作建模。
- **天王殿**　敦煌研究院[第 420 窟](https://www.dha.ac.cn/info/1425/3551.htm)与[第 327 窟](https://www.dha.ac.cn/info/1425/3625.htm)的介绍启发了门上彩画、垂幔、流苏和莲瓣。用 OpenAI 图像工具新画[四门画](../SourceAssets/Prints/Chambers/CloudQuarters.png)，保留[生成记录](../Design/Chambers.json)。[门楣、镶嵌地面和供桌绣线](../Tools/bian_doorheads.py)按各自挂点、铺地标高与幔子起伏建模。
- **云水寮**　史密森尼国立亚洲艺术博物馆[罗汉洗衣题材藏品说明](https://asia-archive.si.edu/object/F1902.224/)提供山中日常劳动的构思。用 OpenAI 图像工具新画[《溪头晒衲》](../SourceAssets/Prints/Chambers/WashingDay.png)，保留[生成记录](../Design/Chambers.json)。[折屏、饭桌和晾晒区](../Tools/bian_meals.py)用游戏里的真实尺寸搭建。
- **拾遗笺和绣纹**　《拾遗笺》的[六幅小景](../SourceAssets/Prints/Gleanings.png)、[掌中城](../SourceAssets/Prints/HandCity.png)与[四幅衣上纹样](../SourceAssets/Prints/ThreadBook.png)用 OpenAI 图像生成工具绘制。同名文本为各自的原始画稿说明。另有 17 张[现场照](../SourceAssets/Prints/Finds)由引擎按真实藏处拍摄。[衣料脚本](../Tools/heron_fabric.py)给衣片分配纹样，水痕和破损与旧袍共用同一组坐标。
- **四座塔的回梯**　[二十组悬灯](../Source/Bianjing/RiverPendants.cpp)与[灯面材质](../Tools/lantern_well.py)为本作制作。形制参考故宫博物院的天球仪和镈钟、中国国家博物馆的莲瓣座灯台以及汪满田鱼灯，出处和各处改编见[隔着河认塔](../Design/ThroughTheScreen.md#隔着河认塔)。不同年代的工艺在此并置，星位和钟律都是虚构。
- **渲染管线**　[Windows 首启清单](../Build/Windows/PipelineCaches/Crossing_Bianjing_PCD3D_SM6.spc)取自本作三十条实机路线。使用 Unreal Engine 5.8.4 的稳定着色器键和 `ShaderPipelineCacheTools expand` 合并。参考 Epic 的[捆绑渲染管线缓存制作流程](https://dev.epicgames.com/documentation/unreal-engine/manually-creating-bundled-pso-caches-in-unreal-engine)，以本地引擎的 `PipelineFileCache.cpp` 和 `ShaderPipelineCache.cpp` 校验采集开关。重采步骤见[试玩复核](Verification.md#重采首启渲染管线)。

## 双汊埠、狮馆和东水门

- [水道](../Tools/forks.py)、[铺路](../Tools/fork_paving.py)、[河岸民居](../Tools/bian_ferries.py)、[廊桥](../Tools/bian_littoral.py)、[长庆狮馆](../Tools/bian_mane.py)、[书肆](../Tools/bian_scribes.py)、[店内陈设](../Tools/bian_apron.py)和[山路](../Tools/bian_hillwalk.py)均在项目中建模。院落、练习桩和人物来往依游戏的动作距离布置。狮馆是虚构场所，不能据此推论宋代已有这样的表演。
- [巡卫](../Tools/watch_posts.py)保留项目原有步态，重新配置举灯、持盾、扛刀和喝止动作。狮头和双人步法沿用街边表演，三种云纹配色共用[面料](../Tools/marigold_silk.py)。[新增的街坊](../Tools/ferry_people.py)有自己的姓名和地点，复用原有角色的模型、动作、语音和口型。街边的指路补充以文字显示。
- [《泥中有耳》](../Design/Reeds/2_Clay.txt)沿用本作三人的录音。每句的源文件、采样范围和校验值见[剪辑记录](../Design/Voices/Clay.json)，由[脚本](../Tools/clay_voice.py)复查。玩家手记记录能证实的事，也写明哪些动机只是当事人的推断。领炭与碑样的安排是剧情虚构。
- 第九稿的实景、参照图、绘画步骤和开雾复验见[舆图记录](Handscroll.md)。
