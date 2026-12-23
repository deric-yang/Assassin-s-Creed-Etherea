#include "RiverPrimer.h"
#include "RiverAssets.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
    using V=ERiverVisit;
    struct FPrimerLine
    {
        const TCHAR* Name;
        const TCHAR* Ink;
        const TCHAR* Back;
    };
    constexpr FPrimerLine Leaves[]={
        {TEXT("一　灯"),TEXT("娘缝到五更，我念给她听。"),
         TEXT("针线筐里压了一张讨账单。孩子念给娘听，悄悄跳过了欠灯油的那一行。")},
        {TEXT("二　秤"),TEXT("爹说秤没偏，我看鱼在哭。"),
         TEXT("秤尾真少了一颗星。纸背另有一行，少收那老军两文，他看不清秤星。")},
        {TEXT("三　舟"),TEXT("客官不认字，我也会喊渡。"),
         TEXT("纸角画了两面小旗。去东岸的绣两只燕子，回家的绣一个窝。")},
        {TEXT("四　雪"),TEXT("夜里一场雪，瓦缝全补了。"),
         TEXT("先生圈了一个好。旁边有人用炭添了一句，等雪化了再来我家看看。")},
        {TEXT("五　盐"),TEXT("我写满一页，娘尝了说淡。"),
         TEXT("纸边缺个口。灶上的姐姐另注，他心疼娘，今日把功课撕了一角撒进汤里。")},
        {TEXT("六　砚"),TEXT("爹教我写它，却不许我刻。"),
         TEXT("这张有点怪。避讳不写名，倒在掌边画了弯月。旧录里有一页也沾着这颜色。")},
        {TEXT("七　桥"),TEXT("先生画一桥，我添讨钱人。"),
         TEXT("桥上蹲着个独臂人。先生替他添了另一只手，孩子又拿朱笔涂掉了。")},
        {TEXT("八　月"),TEXT("师说只一轮，八瓯各有月。"),
         TEXT("第八只茶瓯翻在地上。纸背有一问，倘若我打坏一个，那七个月亮可还疼么？")}
    };
    static_assert(UE_ARRAY_COUNT(Leaves)==8);
    constexpr int32 Stone=5;
    constexpr double Advance=.418,Done=1.277,Settled=1.362;
    double Tooth(double Time)
    {
        // Faster on the pull, a short coast, then seat the wooden detent.
        const double S=FMath::SmoothStep(Advance,Done,Time);
        const double Bow=FMath::SmoothStep(1.100,1.196,Time)*(1.-FMath::SmoothStep(1.196,Settled,Time));
        return S+.0076*Bow;
    }
    FQuat RailTurn(int32 Way,double Time)
    {
        return FQuat(FVector::UpVector,FMath::DegreesToRadians(-45.*Way*Tooth(FMath::Min(Time,.786))));
    }
    UStaticMeshComponent* Part(ARiverEaves& H,const FString& Id,const FVector& Where)
    {
        if(auto* Mesh=River::Asset<UStaticMesh>(TEXT("Kit/SM_")+Id))
        {
            auto* C=River::Movable<UStaticMeshComponent>(&H,H.GetRootComponent());
            C->SetStaticMesh(Mesh);
            C->SetWorldLocation(Where);
            C->SetCullDistance(Id==TEXT("PrimerWheel")?5534.f:3041.f);
            C->SetVisibility(false);
            return C;
        }
        return nullptr;
    }
}

FVector FRiverPrimer::Pivot(){return {-12156.,-12746.,1600.};}
FVector FRiverPrimer::Frame(){return {-5853.9,-12119.5,1.5};}

const TCHAR* FRiverPrimer::Note(int32 Id)
{
    switch(Id)
    {
        case 1:return TEXT("八面轮藏对上了月牙。往书院东廊的芸窗去，砚台后面还空着一架校样。");
        case 2:return TEXT("卷首题了石砚。借书簿头一位也姓石，名字旁边多了两个端正的小字，家父。");
        case 3:return TEXT("纸背给父子留了位置。旧录仍只一个石字。书被人翻久了，背面的名也渐渐透出来。");
        case 4:return TEXT("八张临帖合成一册。卷上没谁领头，只有八枚手掌。最末还留了一个空框，容下一人。");
        default:return TEXT("掌根有道白月牙。藏经楼西边的八面轮藏也存着几张手印。");
    }
}

void FRiverPrimer::Open(ARiverEaves& H)
{
    Rotor=Part(H,TEXT("PrimerWheel"),Pivot());
    if(Rotor)Rotor->SetVisibility(true);
    Sample=Part(H,TEXT("ProofLeaf"),Frame());
    int32 I=0;
    for(const TCHAR* S:{TEXT("First"),TEXT("Private"),TEXT("Eight")})
    {
        Edition[I]=Part(H,FString(TEXT("Proof"))+S,Frame());
        Label[I]=Part(H,FString(TEXT("Colophon"))+S,Pivot());
        ++I;
    }
    if(H.Journal.Primer>0)
    {
        Leaf=Stone;
        Origin=Yaw=-Leaf*45.;
        if(Rotor)Rotor->SetWorldRotation(FRotator(0.,Yaw,0.));
    }
    Publish(H.Journal.Primer);
}

bool FRiverPrimer::Ready() const
{
    if(!Rotor || !Sample)return false;
    for(int I=0;I<3;++I)if(!Edition[I] || !Label[I])return false;
    return true;
}

void FRiverPrimer::Publish(int32 Id)
{
    Printed=Id;
    if(Sample)Sample->SetVisibility(Id>0);
    for(int I=0;I<3;++I)
    {
        if(Edition[I])Edition[I]->SetVisibility(Id==I+2);
        if(Label[I])Label[I]->SetVisibility(Id==I+2);
    }
}

void FRiverPrimer::Page(ARiverEaves& H) const
{
    const int32 Proof=H.Journal.Primer;
    H.Choices.Reset();
    if(H.Current()==V::Imprint)
    {
        H.Aside=TEXT("芸窗　·　初字帖");
        if(!Proof)
        {
            H.Speech=TEXT("一面校字，一面候刊。线绳下夹着纸条，上面写着「谁认出了石家孩子的手印，请把藏经楼轮藏上的那张字帖拓来。」");
            H.Choices.Add(TEXT("读一读校书人的小注"));
        }
        else
        {
            H.Speech=Proof==1?
                TEXT("透过窗纸，字帖背后浮着一行字。「家父名砚。爹说，石头刻坏了能重磨，刻在孩子头上的恩，磨不掉。」先生等你定卷首。"):
                Note(Proof);
            H.Choices={TEXT("题上造像人的名字"),TEXT("依他心意，名字只在纸背"),TEXT("八个孩子的字帖合刊")};
        }
        return;
    }
    const auto& Sheet=Leaves[Leaf];
    H.Aside=FString(TEXT("初字帖　·　"))+Sheet.Name;
    H.Speech=FString(TEXT("「"))+Sheet.Ink+TEXT("」　")+Sheet.Back;
    H.Choices={TEXT("顺拨一面"),TEXT("回拨一面"),
        H.Journal.Satchel.Contains(TEXT("ClayPrint"))?TEXT("拿青釉手印来比"):TEXT("读转轴边的小记")};
    if(Proof && Leaf==Stone)H.Speech=Note(Proof);
}

bool FRiverPrimer::Choose(ARiverEaves& H,int32 Which)
{
    const bool Cabinet=H.Current()==V::Cabinet;
    if(H.Act<.817f || H.Act-H.Start<.69f || Elapsed<Settled)return false;
    H.Highlight=Which;
    auto* Sound=H.Player->Sound.Get();
    auto& J=H.Journal;
    if(Cabinet && Which!=2)
    {
        Direction=Which?-1:1;
        Origin=Yaw;Elapsed=0.;
        Leaf=(Leaf+Direction+8)%8;
        bComparing=false;
        // The old text stays with the near face for the first half of the sweep.
        return true;
    }
    if(Sound)Sound->Cue("Rustle");
    if(Cabinet)
    {
        if(!J.Satchel.Contains(TEXT("ClayPrint")))
        {
            H.Speech=TEXT("寺中收了八个孩子的初字，凭掌印认领。有一份留给造像匠的后人。天王殿里，那把少了一根弦的琵琶正等人细看。");
            return true;
        }
        bComparing=true;
        if(Leaf!=Stone)
        {
            H.Speech=FString(Leaves[Leaf].Ink)+TEXT("　手印的指缝里全是朱泥。青釉印上，掌根该有道小小的白月牙。");
            return true;
        }
        if(J.Primer)H.Speech=Note(J.Primer);
        else
        {
            J.Primer=1;
            H.Speech=TEXT("月牙分毫不差。袖口拂去木屑，砚字底下透出半张拓片。书院东边，芸窗的校样正等这一页。");
            J.Persist();
        }
    }
    else if(!J.Primer)
    {
        H.Speech=J.Satchel.Contains(TEXT("ClayPrint"))?
            TEXT("「看掌，莫看姓。」行囊中那枚青釉手印，翻到底面，掌根有道白月牙。回山寺藏经楼比一比。"):
            TEXT("石匠的儿子没领走字帖。先去山寺，天王殿下的琵琶里少了一根弦，弦底藏着竹片。");
    }
    else
    {
        if(J.Primer!=Which+2)
        {
            J.Primer=Which+2;
            J.Persist();
        }
        Page(H);
    }
    return true;
}

void FRiverPrimer::Tick(ARiverEaves& H,float Dt)
{
    if(SampledFrame==GFrameCounter)return;
    SampledFrame=GFrameCounter;
    if(H.Current()!=V::Cabinet || H.Exit>=0.f)bComparing=false;
    Study=FMath::FInterpConstantTo(Study,bComparing?1.f:0.f,Dt,1.31f);
    if(H.Journal.Primer!=Printed &&
       (H.Current()!=V::Imprint || H.Act-H.Start>.31f))Publish(H.Journal.Primer);
    if(!Direction)return;
    const double Last=Elapsed;
    Elapsed+=Dt;
    Yaw=Origin-45.*Direction*Tooth(Elapsed);
    if(Last<.851 && Elapsed>=.851 && H.Current()==V::Cabinet && H.Exit<0.f)Page(H);
    if(H.Player->Sound)
    {
        if(Last<Advance && Elapsed>=Advance)H.Player->Sound->Theatre("Reeler",Pivot()+FVector(80,0,119),.181f);
        if(Last<Done && Elapsed>=Done)H.Player->Sound->Theatre("Handles",Pivot()+FVector(88,0,54),.212f);
    }
    if(Elapsed>=Settled){Yaw=-45.*Leaf;Direction=0;}
    if(Rotor)Rotor->SetWorldRotation(FRotator(0.,Yaw,0.));
}

// Follow the moving rail while pressing, then let go before the
// shoulder runs out of reach. The rail runs along its local Y axis.
FVector FRiverPrimer::Grip() const
{
    return Pivot()+RailTurn(Direction,Elapsed).RotateVector({96.8,2.2*Direction,111.5});
}

void FRiverPrimer::Touch(const ARiverEaves& H,URiverMotion& M,float Reach) const
{
    if(!Direction || Elapsed>1.102)return;
    const int I=Direction>0?1:0;
    const double D=I?-1.:1.;
    const double B=Reach*FMath::SmoothStep(.0,.411,Elapsed)*(1.-FMath::SmoothStep(.731,1.102,Elapsed));
    const auto Space=H.Player->GetMesh()->GetComponentTransform();
    const FQuat Turn=RailTurn(Direction,Elapsed);
    const FVector Out=Turn.GetAxisX();
    // Match the slope of the top facet. Swing the fingers over the rail,
    // pressing with the heel of the glove instead of catching the thumb.
    constexpr double Tilt=.235;
    const FVector Across=-Out*FMath::Cos(Tilt)-FVector::UpVector*FMath::Sin(Tilt);
    const FVector Up=FVector::UpVector*FMath::Cos(Tilt)-Out*FMath::Sin(Tilt);
    const FQuat Twist(FVector::ForwardVector,I?.192:.170);
    const FQuat World=FRotationMatrix::MakeFromXY(Across*D,-D*Turn.GetAxisY()).ToQuat()*Twist;
    const FQuat Hand=Space.InverseTransformRotation(World);
    // The two gloves are differently cut. Offsets are in centimetres
    // in the reference mesh, including the measured leather thickness.
    const double Height=I?6.64:6.71;
    const FVector Pad=Twist.UnrotateVector({D*7.5,0.,3.2-Height});
    // The first knuckles pass over the rim before the palm, especially on
    // the sword side. Use the actual weight so backing out also clears it.
    const double Arch=(I?1.22:.51)*FMath::SmoothStep(.78,.95,B)*(1.-FMath::SmoothStep(.95,1.,B));
    const FVector Lift=(FVector::UpVector*30.+Out*27.)*(1.-B*B*B*B)+FVector::UpVector*Arch;
    const FVector At=Space.InverseTransformPosition(Grip()+Up*3.2+Lift);
    M.Hands[I].Lead(At-Hand.RotateVector(Pad),{D*.83,-.61,-.94},Hand,float(B),true,Pad);
    if(I)
    {
        const double Lean=FMath::SmoothStep(.0,.385,Elapsed)*(1.-FMath::SmoothStep(.686,1.082,Elapsed));
        M.Hands[I].LeanIn=.474f*Reach*float(Lean);
    }
}

void FRiverPrimer::Camera(const ARiverEaves& H,FVector& From,FVector& To,float& Fov) const
{
    const double Visit=H.Exit<0.f?H.Act:H.Exit;
    if(H.Current()==V::Imprint)
    {
        const double T=FMath::SmoothStep(.647,1.879,Visit);
        From=Frame()+FMath::Lerp(FVector(112.,-182.,198.),FVector(-7.,-136.,191.),T);
        To=Frame()+FMath::Lerp(FVector(-64.,-14.,157.),FVector(-63.,-11.,190.),T);
        Fov=float(89.-3.*T);
    }
    else
    {
        const double T=FMath::SmoothStep(.83,2.61,Visit);
        const double U=FMath::SmoothStep(.0,1.,double(Study));
        From=Pivot()+FMath::Lerp(FVector(248.,-126.,183.),FVector(211.,-104.,177.),T)
            +FVector(-58.,65.,-18.)*U;
        To=Pivot()+FMath::Lerp(FVector(103.,-87.,167.),FVector(85.,-64.,166.),T)
            +FVector(0.,53.,-1.)*U;
        Fov=float(88.-4.*T-20.*U);
    }
}
