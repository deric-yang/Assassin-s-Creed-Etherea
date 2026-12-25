    // Work at the gate, along the college road and among the two streams.
    // Coordinates describe the wrist relative to the shoulder on a 56 cm
    // arm. Out is measured from the centre line, forward points along +Y,
    // height is measured down from the acromion. Turn is the palm roll from
    // facing in towards facing up. Flex lifts the fingers at the wrist.
    namespace Market
    {
        struct FWord
        {
            double Out,Forward,Drop,Turn,Flex;
            FWord Mix(const FWord& B,double U) const
            {
                return {FMath::Lerp(Out,B.Out,U),FMath::Lerp(Forward,B.Forward,U),
                    FMath::Lerp(Drop,B.Drop,U),FMath::Lerp(Turn,B.Turn,U),FMath::Lerp(Flex,B.Flex,U)};
            }
        };
        struct FSign
        {
            FWord Near,Far;
            double Bow;
            FSign Mix(const FSign& B,double U,double V) const
            {
                return {Near.Mix(B.Near,U),Far.Mix(B.Far,V),FMath::Lerp(Bow,B.Bow,(U+V)*.5)};
            }
        };
        struct FLine
        {
            int32 Leading;
            int32 At[3];
            FSign Call,Accent,Answer;
        };

        // A character can lead with either hand. Avoid mirrored movement
        // except when actually showing a width or supporting a hot bowl.
        constexpr FWord Loose{25,11,49,7,-4}, Sash{16,22,38,12,4}, Vest{9,23,23,8,5};
        constexpr FWord Out{20,38,24,52,6}, Open{23,43,16,65,4}, Table{23,40,29,-48,-8};
        constexpr FWord Bowl{15,31,27,36,8}, Serve{14,42,22,45,7}, Steam{14,34,17,38,7};
        constexpr FWord Mark{15,35,13,-14,11}, Set{16,34,31,-28,3}, Pocket{13,25,31,33,-5};
        constexpr FWord Show{29,37,11,42,2}, Stop{17,34,6,-70,32}, Easy{22,38,21,-68,10};
        constexpr FWord Turn{36,30,20,-46,4}, High{29,33,0,-8,17}, Here{11,31,24,-33,4};
        constexpr FWord Flat{14,38,26,80,3}, Book{13,36,23,11,2}, Leaf{11,39,16,23,4};
        constexpr FWord Tip{14,34,3,3,16}, Ear{25,25,7,5,20}, Follow{36,37,12,10,7};
        constexpr FWord LeftGap{31,37,19,2,1}, CloseGap{11,35,18,5,4}, Finger{16,36,16,-26,8};
        constexpr FWord Knot{11,31,17,-48,2}, Draw{29,32,15,12,6}, Reach{30,41,6,19,1};
        constexpr FWord Hold{20,25,26,28,8}, Drape{14,30,29,-1,1}, Palm{18,35,15,73,7};
        // Centiseconds from the existing Mandarin alignment. Three accents,
        // not three fixed durations. The next phrase begins to move before
        // its vowel, while the other hand follows a little later.
        constexpr FLine Words[]={
            {1,{ 93,147,309}, {Bowl,Bowl,.04},    {Steam,Bowl,.11},    {Serve,Serve,.22}},      // 241 温 汤 先
            {0,{ 51,135,333}, {Drape,Sash,.04},   {Stop,Hold,-.04},    {Mark,Bowl,.15}},        // 242 坛 倒 裂
            {1,{ 57,183,279}, {Set,Hold,.13},     {LeftGap,LeftGap,0}, {CloseGap,CloseGap,.09}},// 243 好 宽 细
            {0,{ 69,153,315}, {Knot,Flat,.15},    {Bowl,Palm,.04},     {Palm,Pocket,.17}},      // 244 包 韭 香
            {1,{ 45, 87,285}, {Book,Flat,.10},    {Here,Pocket,.12},   {Easy,Sash,.04}},        // 245 皮 着 来
            {0,{ 51,159,201}, {Follow,Loose,0},   {Table,Vest,.13},    {Turn,Sash,.08}},        // 246 诊 坐 歇
            {1,{ 57,159,267}, {Finger,Flat,.17},  {Tip,Flat,.03},      {Mark,Palm,.14}},        // 247 写 不 平
            {0,{ 45, 87,237}, {Book,Book,.14},    {Leaf,Book,.03},     {Knot,Flat,.18}},        // 248 页 着 封
            {0,{ 75,165,291}, {Easy,Hold,.08},    {Book,Bowl,.14},     {Flat,Flat,.09}},        // 249 干 拿 底
            {1,{ 57,111,267}, {Ear,Pocket,.03},   {Easy,Sash,.05},     {High,Hold,.02}},        // 250 断 紧 直
            {1,{ 69,171,273}, {Leaf,Book,.06},    {Palm,Book,.15},     {Follow,Sash,0}},        // 251 游 今 铺
            {0,{ 51, 93,213}, {Flat,Bowl,.10},    {Palm,Steam,.03},    {Open,Pocket,.17}},      // 252 鱼 亮 捞
            {1,{ 63,117,225}, {Bowl,Pocket,.07},  {Mark,Hold,.17},     {Out,Flat,.09}},         // 253 笋 脆 粥
            {1,{ 81,147,261}, {Mark,Hold,.07},    {Knot,Bowl,.16},     {Draw,Sash,.05}},        // 254 三 的 紧
            {0,{ 87,183,339}, {High,Sash,-.05},   {Table,Hold,.09},    {Reach,Loose,0}},        // 255 临 桌 看
            {0,{ 51, 99,195}, {Leaf,Drape,.02},   {Knot,Flat,.15},     {Stop,Pocket,-.04}},     // 256 朝 叠后 溅
            {0,{105,171,321}, {Out,Sash,.13},     {Here,Hold,.04},     {Draw,Draw,.02}},        // 257 雨 了 宽
            {1,{ 63,129,309}, {Finger,Pocket,.08},{Set,Bowl,.15},      {Steam,Vest,.04}},        // 258 香 煮后 回
            {0,{ 93,195,291}, {Knot,Bowl,.14},    {Book,Hold,.09},     {Sash,Draw,.04}},        // 259 拧 透 结
            {1,{ 39,111,225}, {Bowl,Steam,.05},   {Mark,Flat,.17},     {Easy,Pocket,.11}},      // 260 盏 点 来
            {1,{ 63,201,333}, {Table,Sash,.14},   {Follow,Loose,.02},  {Show,Out,-.02}},        // 261 底 小 谁
            {0,{ 75,153,351}, {Hold,Bowl,.12},    {Mark,Flat,.04},     {Set,Sash,.16}},         // 262 还 虾 下
            {0,{ 57,135,219}, {Easy,Loose,.01},   {Steam,Bowl,.09},    {Serve,Bowl,.17}},       // 263 大 喝 走
            {1,{ 69,153,327}, {Table,Sash,.08},   {Finger,Hold,.02},   {Easy,Loose,.16}},       // 264 昨后 两 慢
            {1,{ 57, 99,183}, {Out,Loose,.08},    {Palm,Sash,.03},     {Here,Flat,.18}},        // 265 卸 袋 记
            {1,{ 63,135,267}, {Out,Loose,.09},    {Stop,Sash,-.04},    {Vest,Loose,.15}},       // 266 摆 收 规
            {0,{ 57,111,315}, {Book,Hold,.10},    {Turn,Draw,.04},     {Follow,Hold,.15}},      // 267 家 齐 送
            {1,{ 51,183,266}, {Reach,Sash,.01},   {Vest,Loose,.08},    {Finger,Bowl,.15}}        // 268 大 师 钉
        };
        static_assert(UE_ARRAY_COUNT(Words)==FRiverUtterance::Last-FRiverUtterance::First+1);

        // The two elbows use separate poles, always on the outside of the
        // ribs. Estimate the forearm direction from the same two lengths as
        // FRiverLimb. This keeps the wrist neutral when the hand rises.
        static void Shape(FCompactPose& Pose,int32 Index,const FWord& Key,double Amount)
        {
            FRiverLimb Limb;
            if(!Limb.Read(Pose,Index?TEXT("hand_r"):TEXT("hand_l")))return;
            const double D=Index?-1.:1.;
            const double ArmScale=(Limb.U+Limb.V)/56.;
            const FVector Origin=Limb.Start.GetLocation();
            const double Gap=Key.Out+FMath::Clamp(D*Origin.X/ArmScale-17.,-2.,2.);
            const FVector Wrist(D*Gap*ArmScale,Origin.Y+Key.Forward*ArmScale,Origin.Z-Key.Drop*ArmScale);
            const FVector Target=Wrist-Origin;
            const FVector Ray=Target.GetSafeNormal();
            const double Low=FMath::SmoothStep(22.,50.,Key.Drop);
            const FVector Pole(D*(.62-.28*Low),-.375-.64*Low,-1.+.52*Low);
            const FVector Crook=(Pole-Ray*Pole.Dot(Ray)).GetSafeNormal();
            const double Length=FMath::Clamp(Target.Size(),.36*(Limb.U+Limb.V),Limb.U+Limb.V-.35);
            const double Along=(Limb.U*Limb.U+Length*Length-Limb.V*Limb.V)/(2.*Length);
            const FVector Elbow=Ray*Along+Crook*FMath::Sqrt(FMath::Max(0.,Limb.U*Limb.U-Along*Along));
            FVector Axis=(Ray*Length-Elbow).GetSafeNormal();
            // Even with both elbows spread, the fingertips should indicate
            // the gap between them without crossing over one another.
            Axis.X=FMath::Clamp(Axis.X,-FMath::Min(.67,(Gap-3.)/18.),FMath::Min(.67,(Gap-3.)/18.));
            Axis.Normalize();
            const FQuat Lift(FVector::ForwardVector,FMath::DegreesToRadians(Key.Flex));
            const auto Tilt=Lift*FQuat::FindBetweenNormals(FVector::RightVector,Axis);
            const auto TurnWrist=FQuat(FVector::RightVector,D*FMath::DegreesToRadians(Key.Turn));
            const auto Hand=Tilt*TurnWrist;
            const FVector Fingers=Hand.RotateVector(FVector::RightVector*D);
            const FVector Down=Hand.RotateVector(FVector::ForwardVector*D);
            FRiverContact Word;
            Word.Lead(Wrist,Pole,FRotationMatrix::MakeFromXZ(Fingers,Down).ToQuat(),float(Amount),true,FVector::ZeroVector);
            ReachHand(Pose,Index,Word);
        }
        static void Speak(FCompactPose& Pose,const FRiverUtterance& Cue)
        {
            const int32 Speaker=Cue.Speaker-FRiverUtterance::First;
            if(Cue.Envelope<.0001f || Speaker<0 || Speaker>=int32(UE_ARRAY_COUNT(Words)))return;
            const FLine& Text=Words[Speaker];
            const double T=double(Cue.Age)*100.;
            const double Amount=FMath::SmoothStep(0.,1.,double(Cue.Envelope));
            auto Beat=[&](int32 I,double Delay)
            {
                const double End=Text.At[I]+Delay;
                const double Span=FMath::Clamp(double(Text.At[I]-Text.At[I-1])*.89,46.,87.);
                return FMath::SmoothStep(End-Span+3.,End+3.,T);
            };
            auto ShapeKey=Text.Call.Mix(Text.Accent,Beat(1,0.),Beat(1,6.));
            ShapeKey=ShapeKey.Mix(Text.Answer,Beat(2,0.),Beat(2,5.));
            Incline(Pose,ShapeKey.Bow*Amount);
            Shape(Pose,Text.Leading,ShapeKey.Near,Amount);
            Shape(Pose,1-Text.Leading,ShapeKey.Far,Amount);
        }
    }
