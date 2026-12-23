#include "RiverChimes.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
    using namespace River;
    using V=ERiverVisit;
    // Local X points across the table, Y to the player's right.
    const FTransform Bench(FRotator(0,-90.,0),FVector(9154.,-6853.,0.));
    const FTransform Maker(FRotator(0,90.,0),FVector(10855.,-6444.,0.));
    const FTransform Light(FRotator(0,0,0),FVector(12753.,-6808.,0.));
    const FFinish Pine(0x713626),Edge(0x311a18),Cinnabar(0xb9321d),Bone(0xffdb9e),
        Brass(0xd69e4a,.58f,.38f),Char(0x211319),Reed(0xce904f);
    const FVector Up(0.,0.,1.);
    constexpr double Centre=120.;
    constexpr float StrikeAt=.178f,Rearm=.346f;
    constexpr int32 Melodies[][4]={{0,1,2,0},{1,0,2,1},{2,0,1,0},{0,2,1,2}};
    constexpr uint32 Glazes[]={0x659b97,0xe7d9b4,0x688cb1};
    constexpr double Radii[]={12.3,10.95,9.6};
    const TCHAR* Names[]={TEXT("宫"),TEXT("商"),TEXT("徵")};
    FVector Vessel(int32 I){return {54.,(I-1)*26.,94.};}
    // Cross the lip of the near wall with the padded tip.
    FVector Contact(int32 I)
    {
        return Vessel(I)+FVector(-Radii[I]+.51,0.,11.84);
    }
    FVector KilnCup(int I){return {55.,34.-26.*I,94.};}
    FVector Axle(int I){return {81.,KilnCup(I).Y,114.};}
    FVector Knob(int I){return KilnCup(I)+FVector(Radii[I]-.49,0.,11.92);}
    FQuat Swing(double Press)
    {
        return Maker.GetRotation()*FQuat(FVector::RightVector,.99*(1.-Press));
    }
    void BenchWork(FHandwork& H)
    {
        H.Box({63.,0.,90.6},{22.,63.,2.2},Pine);
        for(double Y:{-60.,60.})
        {
            H.Box({63.,Y,91.},{21.,2.,2.9},Cinnabar);
            H.Box({63.,Y,94.1},{21.,1.8,.28},Brass);
            for(double X:{44.,82.})
            {
                H.Box({X,Y,45.},{2.74,2.74,45.},Pine);
                H.Box({X,Y,6.},{3.1,3.1,4.1},Edge);
                H.Box({X,Y,10.4},{3.1,3.1,.5},Brass);
                H.Box({X,Y,82.},{3.,3.,3.6},Brass);
            }
            H.Box({63.,Y,25.},{18.,2.07,2.34},Pine);
        }
        H.Box({62.,0.,25.},{1.91,60.,1.86},Pine);
        for(double X:{44.,82.})
        {
            H.Box({X,0.,82.},{1.62,59.6,6.64},Pine);
            H.Box({X-1.7,0.,86.7},{.31,57.,.51},Brass);
            for(int I=-4;I<=4;++I)
                H.Box({X-1.84,12.*I,81.},{.35,2.,2.},Brass,FQuat(FVector::ForwardVector,.7854));
        }
        H.Box({63.,0.,93.2},{21.8,50.,.37},0x1e373f);
        for(double Y:{-48.,48.})H.Box({63.,Y,93.6},{21.8,.67,.17},Brass);
        H.Box({40.82,0,75.4},{.73,50.,18.4},0x213845);
        for(double Y:{-48.,48.})H.Box({40.,Y,75.4},{.24,.67,18.4},Brass);
        H.Box({40.,0.,58.4},{.24,50.,.67},Brass);
    }
    void Bowl(FHandwork& H,int32 I)
    {
        const double R=Radii[I];
        const FFinish Paint(Glazes[I],.055f,.202f);
        H.Turn(FVector::ZeroVector,{{0.,0.,0.},{4.,4.,0.},{4.,4.,1.6},{6.,6.,2.1},
                    {R*.76,R*.76,4.3},{R*.95,R*.95,8.26},{R,R,10.4},
                    {R-.57,R-.57,10.4},{R-1.16,R-1.16,8.},
                    {R*.692,R*.692,4.97},{5.,5.,2.97},{0.,0.,2.97}},Paint,36);
        H.Hoop(Up*10.4,R-.26,.28,Paint.Tone(1.34f),36);
        H.Hoop(Up*9.96,R-.1,.15,Brass,36);
        H.Hoop(Up*8.08,R*.95,.14,0x2c4a52,36);
        for(int J=0;J<12;++J)
        {
            const double A=J*UE_DOUBLE_PI/6.;
            const FVector N(FMath::Cos(A),FMath::Sin(A),0.);
            H.Oval(N*(R*.867)+Up*6.47,{.21,.87,1.24},Paint.Tone(.645f),7,4,
                   FRotator(0.,J*30.,0.).Quaternion()*FQuat(FVector::RightVector,.4));
        }
        // Different water levels leave distinct crescents inside the cups.
        H.Rod(Up*5.29,Up*(7.6-.55*I),R*.705,R*(.867-.031*I),
              FFinish(0x5d8d8c,.44f,.11f),36);
    }
    void Pony(FHandwork& H,const FVector& At,double Size,bool Jade,int32 Stride,const FQuat& Q)
    {
        // Edge-on silhouettes of a gallop, or a little glazed horse on the potter's stand.
        const FFinish Skin=Jade?FFinish(0x4d9081,.16f,.21f):FFinish(0x321717);
        const FFinish Tack=Jade?Brass:FFinish(0x8f2717);
        auto A=[&](double X,double Y,double Z){return At+Q.RotateVector(FVector(X,Y,Z)*Size);};
        auto Link=[&](FVector B,FVector T,double W,double Tip,FFinish Co)
        {H.Rod(B,T,W*Size,Tip*Size,Co,7);};
        auto Ball=[&](FVector C,FVector Scale,FFinish Co,double Tilt)
        {H.Oval(C,Scale*Size,Co,12,7,Q*FQuat(FVector::ForwardVector,Tilt));};
        Ball(A(0,0,0),{2.77,9.01,3.48},Skin,.05);
        Link(A(0,5.,.51),A(0,8.8,7.73),3.58,1.82,Skin);
        Ball(A(0,9.33,7.72),{1.97,2.32,2.04},Skin,0.);
        Link(A(0,9.57,7.7),A(0,13.69,6.14),1.96,1.12,Skin);
        Ball(A(0,13.44,6.27),{1.14,1.25,1.09},Skin,0.);
        for(double S:{-1.,1.})
        {
            Link(A(S*.87,9.,9.),A(S*1.23,9.4,11.82),.817,.06,Skin);
            Ball(A(S*1.85,10.26,8.01),{.32,.39,.4},Jade?Char:Bone,0.);
        }
        for(int I=0;I<6;++I)
            Link(A(0.,8.8-I*.71,8.66-I),A(0.,4.4-I*.92,9.42-I*.92),1.02,.04,Char);
        Link(A(0,-6.81,1.28),A(0,-11.,3.02),1.,1.12,Char);
        for(int J=-1;J<=1;++J)
            Link(A(0,-11.,3.02),A(0,-15.5+J,.72+1.5*J),1.1,.0,Char);
        Ball(A(0,-1.,2.74),{3.01,3.7,1.47},Tack,-.16);
        for(double Side:{-1.,1.})
        {
            for(double J:{-1.,1.})
            {
                const double Swing=J*Side*Stride;
                const FVector Top=A(1.46*Side,J*5.87,-.18);
                const double Knee=6.4*J+Swing*3.64;
                const FVector Joint=A(1.57*Side,Knee,-5.74+Swing*J*.41);
                const FVector Hoof=A(1.48*Side,5.81*J+Swing*6.6,-10.0+FMath::Abs(Swing)*1.67);
                Link(Top,Joint,1.56,.77,Skin);
                Link(Joint,Hoof,.88,.48,Skin);
                Ball(Hoof,{.69,1.13,.72},Char,.12);
            }
        }
    }
    void Block(AActor& Owner,const FTransform& Place,FVector Local,FVector Size)
    {
        auto* Feet=NewObject<UBoxComponent>(&Owner);
        Owner.AddInstanceComponent(Feet);
        Feet->SetupAttachment(Owner.GetRootComponent());
        Feet->SetBoxExtent(Size);
        Feet->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Feet->SetCollisionResponseToAllChannels(ECR_Ignore);
        Feet->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Feet->SetWorldTransform(FTransform(Place.GetRotation(),Place.TransformPosition(Local)));
        Feet->RegisterComponent();
    }
    void PaperLamp(FHandwork& H,FHandwork& Horses,FHandwork& Swallows)
    {
        const FVector C(Centre,0.,154.);
        H.Turn({Centre,0.,0.},{{0.,0.,0.},{51.,51.,0.},{51.,51.,7.},{44.,44.,11.},
            {44.,44.,16.},{21.,21.,16.},{13.,13.,25.},{9.,9.,39.},{7.,7.,97.},
            {17.,17.,108.},{27.,27.,110.},{27.,27.,116.},{0.,0.,116.}},Edge,8);
        for(double Z:{20.,35.,77.,96.})H.Hoop({Centre,0.,Z},Z<29.?21.:10.1,1.7,Brass,16);
        for(int I=0;I<8;++I)
        {
            double A=(I+.5)*UE_DOUBLE_PI/4.;
            const FVector N(FMath::Cos(A),FMath::Sin(A),0.);
            const FVector Nail=N*54.+C;
            H.Rod(Nail-Up*41,Nail+Up*40,.97,1.19,Edge,8);
            H.Oval(Nail-Up*42,{2.,2.,2.},Brass);
            H.Rod(Nail-Up*42,Nail-Up*64,.28,.28,Cinnabar,5);
            H.Oval(Nail-Up*64,{3.,3.,3.},Cinnabar);
            H.Hoop(Nail-Up*66,2.5,.64,Brass,12);
            H.Rod(Nail-Up*67,Nail-Up*85,1.42,3.1,Cinnabar,9);
            for(int K=-1;K<=1;++K)
                H.Rod(Nail-Up*67,Nail-Up*(85.+K*1.5)+N*K*2.94,1.3,.68,0x8e2016,6);
            H.Wire({Nail+Up*37,Nail+Up*48,C+N*31.+Up*54,C+N*10.+Up*71},1.41,Brass);
        }
        H.Turn(C,{{53.,53.,36.},{52.,52.,44.},{31.,31.,53.},{15.,15.,64.},
            {7.,7.,70.},{4.,4.,74.},{0.,0.,74.}},Cinnabar,8);
        H.Oval(C+Up*78,{6.,6.,8.},Brass,16,7);
        for(double Z:{-40.,-35.,-24.,-22.,11.,14.,34.,38.,44.})
            H.Hoop(C+Up*Z,54.,(Z==-40. || Z==38.)?2.73:1.3,Z==14. || Z==-35. || Z==44.?Brass:Edge,8);
        // Paper is a continuous cylinder. The cutouts orbit just outside it,
        // under an octagonal frame. No flat billboards turn to follow the eye.
        H.Rod(C-Up*39.,C+Up*36.,45.,45.,FFinish(0xffd496).Tone(1.8f),56);
        for(int J=0;J<6;++J)
        {
            const FQuat Q(Up,J*UE_DOUBLE_PI/3.);
            Pony(Horses,Q.RotateVector({46.12,0.,-6.}),1.17,false,1-2*(J%2),Q);
            for(int K=0;K<3;++K)
            {
                const double A=K*.34+J*UE_DOUBLE_PI/3.;
                const FVector N(FMath::Cos(A),FMath::Sin(A),0.);
                Horses.Box(N*46.13-Up*29.5,{.54,2.3,2.3},K==1?Brass:Cinnabar,FQuat(Up,A)*FQuat(FVector::ForwardVector,.785));
            }
            const FVector Tail=Q.RotateVector({46.,0.,21.});
            auto Bird=[&](double Y,double Z){return Tail+Q.RotateVector({.0,Y,Z});};
            Swallows.Oval(Tail,{.88,5.86,1.22},Char,12,6,Q);
            Swallows.Oval(Bird(4.,.8),{.74,1.66,1.63},Char,9,6,Q);
            Swallows.Rod(Bird(5.,1.2),Bird(8.8,1.),.74,.0,Char,6);
            for(double Wing:{-1.,1.})
            {
                Swallows.Rod(Bird(-2.,0.),Bird(-9.,Wing*3.),1.,.0,Char,6);
                Swallows.Rod(Bird(2.,0.),Bird(-2.,Wing*4.1),1.18,1.65,Char,6);
                Swallows.Rod(Bird(-2.,Wing*4.1),Bird(-8.,Wing*8.23),1.73,0.,Char,6);
            }
        }
    }
    UPointLightComponent* Warm(ARiverEaves& H,FVector At,float Reach,float Wick)
    {
        if(!FApp::CanEverRender())return nullptr;
        auto* Glow=NewObject<UPointLightComponent>(&H);
        H.AddInstanceComponent(Glow);
        Glow->SetupAttachment(H.GetRootComponent());
        Glow->SetMobility(EComponentMobility::Movable);
        Glow->SetCastShadows(false);
        Glow->SetAttenuationRadius(Reach);
        Glow->SetSourceRadius(18.f);
        Glow->SetLightColor(FLinearColor(1.f,.64f,.29f));
        Glow->SetIntensity(Wick);
        Glow->RegisterComponent();
        Glow->SetWorldLocation(At);
        return Glow;
    }
}

void FRiverChimes::Open(ARiverEaves& H)
{
    Tune=int32(FPlatformTime::Cycles()%UE_ARRAY_COUNT(Melodies));
    auto* Root=H.GetRootComponent();
    const FVector C(Centre,0.,154.);
    Warm(H,Bench.TransformPosition({37.,-21.,188.}),354.f,89.f);
    Warm(H,Maker.TransformPosition({61.,-52.,197.}),313.f,83.f);
    Flame=Warm(H,Light.TransformPosition(C-FVector(95.,0.,4.)),421.f,209.f);
    Block(H,Bench,{63.,0.,47.},{21.,62.,47.});
    Block(H,Maker,{63.,0.,47.},{21.,62.,47.});
    Block(H,Light,{Centre,0.,100.},{46.,46.,100.});
    if(!FApp::CanEverRender())return;
    FHandwork Counter,Fires,Paper,Horses,Swallows,Favor;
    PaperLamp(Paper,Horses,Swallows);
    Paper.Make(&H,Root)->SetWorldTransform(Light);
    Band=Horses.Make(&H,Root);
    Second=Swallows.Make(&H,Root);
    for(auto* Shape:{Band,Second})Shape->SetWorldLocation(Light.TransformPosition(C));
    Second->SetVisibility(false);
    BenchWork(Counter);
    BenchWork(Fires);
    for(int I=0;I<3;++I)
    {
        const FVector Base=Vessel(I);
        Counter.Hoop(Base,4.31,.92,0x671e1c,22);
        Counter.Hoop(Base,5.4,.32,Brass,22);
        FHandwork Dish,Wave;
        Bowl(Dish,I);
        Wave.Hoop(FVector::ZeroVector,1.,.063,FFinish(0xffefc1).Tone(1.7f),18);
        Dishes[I]=Dish.Make(&H,Root);
        Dishes[I]->SetWorldTransform(FTransform(Bench.GetRotation(),Bench.TransformPosition(Base)));
        Rings[I]=Wave.Make(&H,Root);
        Rings[I]->SetWorldLocation(Bench.TransformPosition(Base+Up*(7.66-.55*I)));
        Rings[I]->SetVisibility(false);
        Rings[I]->SetCastShadow(false);
        // A small wooden music box sounds the tune for the potter. The
        // hammers turn on the same brass axle, each kissing its own lip.
        const FVector Place=KilnCup(I);
        FHandwork Nest,Mallet;
        Bowl(Nest,I);
        Nest.Make(&H,Root)->SetWorldTransform(FTransform(Maker.GetRotation(),Maker.TransformPosition(Place)));
        Fires.Hoop(Place,4.59,.65,Brass,22);
        const FVector End=Knob(I)-Axle(I),N=End.GetSafeNormal();
        Mallet.Rod(End,-N*5.2,.74,1.47,Reed,12);
        Mallet.Oval(End,{1.62,1.62,1.62},0xc84e32);
        Mallet.Oval(-N*5.2,{1.83,1.91,1.83},Brass);
        Mallet.Rod({0,-2.,0.},{0,2.,0.},2.04,2.04,Cinnabar,15);
        for(double S:{-1.,1.})Mallet.Rod({0.,S*1.85,0.},{0.,S*2.1,0.},2.13,2.13,Brass);
        Hammers[I]=Mallet.Make(&H,Root,true);
        Hammers[I]->SetWorldTransform(FTransform(Swing(0.),Maker.TransformPosition(Axle(I))));
    }
    Counter.Make(&H,Root)->SetWorldTransform(Bench);
    Fires.Rod({81.,-30.,114.},{81.,46.,114.},1.16,1.16,Brass,16);
    for(double Y:{-28.,-5.,21.,44.})
    {
        Fires.Box({81.,Y,104.},{1.61,1.71,10.},Cinnabar);
        Fires.Box({81.,Y,96.},{2.51,2.41,2.08},Edge);
        Fires.Oval({81.,Y,114.},{2.,2.,2.46},Brass);
    }
    Fires.Box({56.,-42.5,96.},{10.,15.4,2.2},Edge);
    Fires.Box({56.,-42.5,98.},{9.64,15.2,.42},Brass);
    Pony(Favor,{56.,-42.5,108.},.89,true,0,FQuat::Identity);
    Charm=Favor.Make(&H,Root);Charm->SetWorldTransform(Maker);
    Fires.Make(&H,Root)->SetWorldTransform(Maker);
    FHandwork Sticks;
    Sticks.Rod({-10.,0.,0.},{23.,0.,0.},1.31,.68,Reed);
    for(double X:{-9.,-6.5,6.5,17.,18.5})
        Sticks.Rod({X,0.,0.},{X+.64,0.,0.},X<7.?1.37:.89,X<7.?1.37:.89,Edge);
    Sticks.Rod({-5.73,0.,0.},{5.65,0.,0.},1.58,1.55,0x9a5731);
    Sticks.Oval({23.,0.,0.},{1.32,1.32,1.32},0x6a3321);
    for(auto& Club:Batons)
    {
        Club=Sticks.Make(&H,Root,true);
        Club->SetVisibility(false);
    }
}
int32 FRiverChimes::Note(int32 Step)const
{
    return Melodies[Tune][FMath::Clamp(Step,0,3)];
}

FString FRiverChimes::Score(int32 Count)const
{
    FString Row;
    for(int I=0;I<Count;++I)
    {
        if(I)Row+=TEXT("　");
        Row+=Names[Note(I)];
    }
    return Row;
}

void FRiverChimes::Welcome(ARiverEaves& H)
{
    if(H.Current()==V::Music)
    {
        H.Choices={TEXT("宫　青瓯　低"),TEXT("商　白瓯　中"),TEXT("徵　蓝瓯　高")};
        if(Solved)
        {
            H.Aside=TEXT("随意奏一曲");
            H.Speech=TEXT("灯下那匹小马已经到家了。三只瓯留给你，挑一只试试。");
        }
        else
        {
            H.Speech=FString::Printf(TEXT("用竹箸敲出《归马》。\n%s\n听一遍，或照着谱子敲。"),*Score(4));
            H.Aside=TEXT("听音");
            Preview=4;Next=Time+1.03f;
        }
    }
    else if(H.Current()==V::Kiln)
    {
        if(Returned)
        {
            H.Speech=TEXT("马颈子上这两点青，是我烧窑的记号。燕子回来的时候，再过来坐。");
            H.Choices={TEXT("再听一遍《归马》"),TEXT("看看小马的釉色")};
        }
        else if(Solved)
        {
            H.Speech=TEXT("你把散在几只碗里的蹄声都找回来了！我烧的小马也该上灯了。");
            H.Choices={TEXT("陪窑师给灯添彩"),TEXT("再听一遍《归马》")};
        }
        else H.Choices={TEXT("听木槌敲一遍《归马》"),TEXT("问问青釉小马的来历")};
    }
    else
    {
        H.Choices={TEXT("拨快灯轮"),TEXT("慢下来看马影"),TEXT("听灯下人说话")};
        if(Returned)H.Speech=TEXT("新添的青釉小马压住了灯座。马蹄一响，剪纸燕子也跟着飞。");
        else if(Solved)H.Speech=TEXT("一匹接一匹的小马踏着你的调子跑起来。一群纸燕子从灯檐下钻了出来。");
    }
}

bool FRiverChimes::Pick(ARiverEaves& H,int32 Which)
{
    if(H.Current()==V::Music)
    {
        if(Pending.Num()>=4)return false;
        Preview=0;
        Pending.Add(Which);
        H.Aside=FString::Printf(TEXT("待敲　%s"),Names[Which]);
        return true;
    }
    if(H.Act-H.Start<.44f)return false;
    if(H.Current()==V::Kiln)
    {
        if(Which==int32(Solved && !Returned))
        {
            if(Preview || Strike!=INDEX_NONE)return false;
            // Leave a breath between the potter's directions and the first note.
            Preview=4;Next=Time+H.Recital.Length(TEXT("D070"))+.18f;
            H.Speech=FString::Printf(TEXT("听仔细啦，看木槌先敲哪只。\n%s\n往西走，屋檐下有三只盛水的瓯。"),*Score(4));
            H.Aside=TEXT("归马");
        }
        else if(Solved && !Returned)
        {
            Returned=true;
            H.Choices.Reset();Preview=0;
            H.Speech=TEXT("我这就让徒弟把小马送到东头。你看，灯下跑了一圈，还是会回家。");
            H.Aside=TEXT("泥马归家");
            if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
        }
        else H.Speech=TEXT("孩子他爹去南边烧窑了。孩子想爹时，我就用这小马哄他。你到东头看，那盏走马灯里跑的就是它。");
        return true;
    }
    if(Which<2)
    {
        Spin=Which==0?2:0;
        H.Speech=Which==0?TEXT("热气推着纸轮，马鬃连成了一道影。"):TEXT("六匹马，有的前蹄高抬，有的后腿伸展。灯停一停，就看清了。");
        H.Aside=Which==0?TEXT("疾行"):TEXT("徐行");
        if(H.Player->Sound)H.Player->Sound->Cue("Rustle");
    }
    else
    {
        H.Speech=Returned?TEXT("这匹小马是窑师傅亲手捏的。爹再走远，它也记得回家的路。"):
            Solved?TEXT("西边卖瓷碗的窑师傅一直在等你呢。"):TEXT("阿娘说，等我学会用瓷瓯敲《归马》，还会有燕子从灯里飞出来。她就在西边。");
    }
    return true;
}

void FRiverChimes::Ring(ARiverEaves& H,int32 Key,bool Lesson)
{
    const bool Here=H.Current()==V::Music;
    const auto& Stand=Here?Bench:Maker;
    const FName Sample[]={"GongCup","ShangCup","ZhiCup"};
    if(H.Player->Sound)H.Player->Sound->Theatre(Sample[Key],Stand.TransformPosition(Here?Contact(Key):Knob(Key)),Lesson?.46f:.63f);
    if(Here)Ripple[Key]=Time;
    if(Lesson)
    {
        ++Prompts;
        H.Aside=FString::Printf(TEXT("听　%s"),Names[Key]);
        return;
    }
    ++Strikes;
    H.Aside=Names[Key];
    if(Solved)return;
    if(Key!=Note(Streak))
    {
        ++Missed;
        // Keep a correct pickup, even just after a missed beat.
        Streak=Key==Note(0)?1:0;
        H.Speech=FString::Printf(TEXT("不急。%s\n%s"),Streak?TEXT("这一声正好作开头。"):TEXT("再从第一声试试。"),*Score(4));
    }
    else if(++Streak==4)
    {
        ++Completed;
        Solved=true;Spin=2;
        H.Aside=TEXT("归马成调");
        H.Speech=TEXT("东头的走马灯亮了，灯上多了一圈纸燕子。去瓷摊告诉窑师傅吧，也可再弹一阵。");
    }
    else
    {
        H.Speech=FString::Printf(TEXT("《归马》　%s\n已奏　%s"),*Score(4),*Score(Streak));
    }
}

void FRiverChimes::Close()
{
    Pending.Reset();
    Preview=Streak=0;Strike=INDEX_NONE;
    for(auto* Club:Batons)if(Club)Club->SetVisibility(false);
}

void FRiverChimes::Tick(ARiverEaves& H,float Dt)
{
    Time+=Dt;
    const bool Busy=H.Current()==V::Music || H.Current()==V::Kiln;
    if(Busy && H.Exit>=0.f && (Strike!=INDEX_NONE || Preview || Pending.Num()))Close();
    if(Busy && H.Exit<0.f)
    {
        if(Strike!=INDEX_NONE)
        {
            if(!Struck && Time>=Since+StrikeAt)
            {
                Error=FMath::Max(Error,double(Time-Since-StrikeAt));
                Ring(H,Strike,Teaching);Struck=true;
            }
            if(Time>=Since+Rearm)Strike=INDEX_NONE;
        }
        // Let a sounding note finish. A manual selection cancels only
        // the rest of the example, even at the very last beat.
        if(Strike==INDEX_NONE)
        {
            if(Pending.Num() && H.Act>1.02f)
            {
                Strike=Pending[0];Pending.RemoveAt(0);Since=Time;Struck=Teaching=false;
            }
            else if(Preview>0 && Time>=Next)
            {
                Strike=Note(4-Preview);
                --Preview;
                Next=Time+.485f;
                Since=Time;Struck=false;Teaching=true;
            }
            else if(!Preview && H.Aside.StartsWith(TEXT("听　")) && Time>=Next)
                H.Aside=H.Current()==V::Music?TEXT("请试音"):TEXT("归马");
        }
    }
    const float Speed=Spin==0?5.f:Spin==2?84.f:22.f;
    Rate=FMath::FInterpTo(Rate,Speed,Dt,2.45f);
    Wheel=FMath::Fmod(Wheel+Dt*Rate,360.f);
    if(!Band || FVector::DistSquared(H.Player->GetActorLocation(),Maker.GetLocation())>FMath::Square(6300.))return;
    Band->SetWorldRotation(FRotator(0.,Wheel,0.));
    Second->SetVisibility(Solved);
    if(Solved)Second->SetWorldRotation(FRotator(0.,-Wheel,0.));
    if(Flame)
    {
        const float Wick=(Solved?384.f:214.f)+FMath::Sin(Time*7.94f)*7.f;
        if(FMath::Abs(Wick-Show)>3.f){Show=Wick;Flame->SetIntensity(Wick);}
    }
    if(Returned && Charm->GetComponentLocation().X<12000.)
        Charm->SetWorldLocationAndRotation(Light.TransformPosition({145.,-42.5,-82.46}),FRotator(0,180.,0.));
    for(int I=0;I<3;++I)
    {
        const double Phase=H.Current()==V::Kiln && Strike==I?Time-Since:2.;
        const double Press=FMath::SmoothStep(.019,.171,Phase)*(1.-FMath::SmoothStep(.203,.339,Phase));
        Hammers[I]->SetWorldRotation(Swing(Press));
        const double T=Time-Ripple[I];
        if(T>1. && !Rings[I]->IsVisible())continue;
        const double Decay=T<.94?FMath::Exp(-T*9.)*.93:0.;
        Dishes[I]->SetWorldRotation(Bench.GetRotation()*FQuat(FVector::RightVector,.031*FMath::Sin(T*69.)*Decay));
        Rings[I]->SetVisibility(T<.44);
        if(T<.44)
        {
            const double Size=1.12+(6.6-I*.97)*FMath::Sqrt(T/.44);
            Rings[I]->SetWorldScale3D(FVector(Size,Size,.037));
        }
    }
}
void FRiverChimes::Hands(ARiverEaves& H,URiverMotion& M,float Weight)
{
    const auto Local=H.Player->GetMesh()->GetComponentTransform();
    for(int I:{0,1})
    {
        const double Side=I?1.:-1.;
        // Reach the centre cup with the right hand, the low cup with
        // the left. The opposite stick stays poised for the next note.
        const bool Active=Strike>=0 && I==(Strike>0?1:0);
        const double Phase=Active?Time-Since:2.;
        const double Upstroke=FMath::Sin(FMath::Clamp(Phase/StrikeAt,0.,1.)*UE_DOUBLE_PI);
        const double Amount=FMath::SmoothStep(.0,.154,Phase)*(1.-FMath::SmoothStep(.21,.344,Phase));
        const double ToCentre=Strike==1 && I?Amount:0.;
        // Keep the elbows outboard. A low grip and raised tips let the
        // forearm turn the sticks without folding the wrist under them.
        const FVector Ready(33.,Side*21.,104.5+FMath::Sin(H.Act*2.+I)*.37);
        const FVector Direction=FVector(1.,.28*Side-.56*ToCentre,1.+Upstroke*.13-.495*Amount).GetSafeNormal();
        const FVector Mark=Contact(FMath::Clamp(Strike,0,2))-Direction*23.;
        const FVector Grip=Bench.TransformPosition(FMath::Lerp(Ready,Mark,Amount)+Up*(2.5*Upstroke));
        const FVector Pin=Local.InverseTransformPosition(Grip);
        const FQuat Q=FQuat::FindBetweenNormals(FVector::ForwardVector,Bench.TransformVectorNoScale(Direction));
        // SK_Heron's closed grip is measured from the wrist to the
        // axis of the handle, parallel to +Y through the curled fingers.
        const double D=-Side;
        const FVector Pad(7.24*D,-.53,-1.50);
        const FVector Axis=Local.InverseTransformVectorNoScale(Q.RotateVector(FVector::ForwardVector));
        const FQuat Hand=FRotationMatrix::MakeFromYZ(Axis,FVector(D,0.,-.63)).ToQuat();
        M.Hands[I].Lead(Pin-Hand.RotateVector(Pad),FVector(D*2.1,-1.,.45),Hand,Weight,true,Pad);
        if(auto* Club=Batons[I])
        {
            Club->SetVisibility(Weight>.58f);
            Club->SetWorldTransform(FTransform(Q,Grip,FVector(FMath::SmoothStep(.58f,.925f,Weight))));
        }
    }
}
