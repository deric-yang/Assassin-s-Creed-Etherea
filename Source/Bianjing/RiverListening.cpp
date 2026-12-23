#include "RiverListening.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "ProceduralMeshComponent.h"

namespace
{
    constexpr int32 Solution[]={1,2,0};
    constexpr double Span[]={.883,1.057,.883};
    const TCHAR* ViewName[]={TEXT("西井　·　栖鹤"),TEXT("中井　·　逐月"),TEXT("东井　·　争珠")};
    const TCHAR* RewardKey=TEXT("MoonHares");
    constexpr double Linger=.91;
    double Height(double T){return FMath::SmoothStep(.0,1.,T);}
}

// See bian_wells.py. The edge of the inset brass lip lies 48.2 cm below
// the top tie at full scale. Seat the reverse just inside that rim.
FVector FRiverListening::Centre(int32 Index)
{
    return {-11600.+(Index-1)*723.,-8907.,1918.5-54.78*Span[Index]};
}

void FRiverListening::Open(ARiverEaves& H)
{
    for(int32 I=0;I<3;++I)
    {
        River::FHandwork Relief;
        Carve(Relief,I,false);
        auto* C=Relief.Make(&H,H.GetRootComponent());
        Roundels[I]=C;
        C->SetWorldLocationAndRotation(Centre(I),FQuat(FVector::YAxisVector,UE_DOUBLE_PI));
        C->SetWorldScale3D(FVector(9.951*Span[I]));
        C->SetCullDistance(4480.f);
    }
}

void FRiverListening::Begin(ARiverEaves& H)
{
    bRead=H.Journal.Satchel.Contains(RewardKey);
    Sheet=bRead?1:0;
    FromCentre=Centre(1);
    Travel=0.;
    Duration=bRead?2.87:3.927;
    Delay=1.283;
    Entered=0.;
    bOpen=true;
    H.Aside=TEXT("莲心　·　背记");
    H.Speech=bRead?TEXT("铜轮的模子还在。轮背六孔，一孔留一调。把它从行囊里取出来，便能听到汴京城里城外的声响。"):
        TEXT("铜篆旁有一行琴铺学徒刻的小字。「师父耳背了，我便把汴京刻进这只轮里。从西到东，依着井心数一数。」");
    H.Choices.Reset();
}

void FRiverListening::Describe(ARiverEaves& H)const
{
    H.Aside=ViewName[Sheet];
    H.Highlight=0;
    if(bRead)
    {
        H.Choices={TEXT("西井看鹤"),TEXT("中井看兔"),TEXT("东井看鱼")};
        H.Highlight=Sheet;
        const TCHAR* Notes[]={
            TEXT("调琴人的手记一。「他教我数鹤足，我只看见一只。到雪化才知道，另一只冻疼了，收在腹下。」"),
            TEXT("调琴人的手记二。「我老了，常听漏一个音。他把耳朵借给我。奇怪，他自己却一个音也没落下。」"),
            TEXT("调琴人的手记三。「鱼争一珠。你问我哪一尾得了它？听。头一个音是我弹的，第二个，已是他。」")};
        H.Speech=Notes[Sheet];return;
    }
    switch(Sheet)
    {
        case 0:
            H.Speech=TEXT("「师父说，别照书上刻，照你眼前的刻。且看西边这只白鹤，有几只脚探到了水里？」");
            H.Choices={TEXT("两只"),TEXT("只一只"),TEXT("都藏在羽下")};break;
        case 1:
            H.Speech=TEXT("「我也想把耳朵分给师父。中井追月的兔子，耳朵是借来使的。一只耳只刻一道，凿几道？」");
            H.Choices={TEXT("六道"),TEXT("四道"),TEXT("三道")};break;
        default:
            H.Speech=TEXT("「最后是东井。师父爱听鱼咂水。把争珠的鱼都数上，有几张嘴，该拨几声？」");
            H.Choices={TEXT("两声"),TEXT("一声"),TEXT("三声")};break;
    }
}

bool FRiverListening::Choose(ARiverEaves& H,int32 Button)
{
    if(Busy() || !H.Choices.IsValidIndex(Button) || H.Act-H.Start<.931f)return false;
    H.Highlight=Button;
    Last=Sheet;Kick=0.;
    const bool Good=bRead || Button==Solution[Sheet];
    auto* Sound=H.Player->Sound.Get();
    if(Sound)
    {
        if(Good)Sound->Cue("Handles");
        else Sound->Cue("Rustle");
    }
    if(!Good)
    {
        Last=INDEX_NONE;
        constexpr const TCHAR* Marks[]={
            TEXT("铜齿抵住了。水面有四道细纹。顺着露在外头的鹤腿，看到水边为止。"),
            TEXT("轮轴没动。拿指头沿着莲心里的小三角走一圈。碰到一条边，便是两只兔子共用的一耳。"),
            TEXT("铜珠又滚了回来。认眼睛，莫把张开的尾巴也当作嘴。")};
        H.Speech=Marks[Sheet];return true;
    }
    if(!bRead && Sheet==2)
    {
        H.Journal.Reward(H,RewardKey);
        bRead=H.Journal.Satchel.Contains(RewardKey);
        if(bRead)
        {
            H.Journal.Persist();
            Describe(H);
            H.Speech=TEXT("云纹开了，掌中多出一只小铜轮，孔里传来吆喝和细细的橹声。「他原想把我的耳朵换回来，却把汴京送给了我。」");
            H.Aside=TEXT("三耳听风轮");
            if(Sound)Sound->Cue("ShrineBell");
        }
        return true;
    }
    const int32 Next=bRead?Button:Sheet+1;
    if(Next==Sheet){Describe(H);return true;}
    FromCentre=Centre(Sheet);
    Travel=0.;Delay=.581;
    Duration=FMath::Abs(Next-Sheet)>1?4.312:3.08;
    H.Speech=bRead?TEXT("花心之外另有一行手记。"):
        Sheet==0?TEXT("一只鹤足探进水里。铜轮转了一格，莲瓣间传来轻轻一响。"):
                 TEXT("三只耳朵，三只兔子。匠人的小徒弟只添了三个三角刻痕。");
    H.Aside=ViewName[Sheet];
    H.Choices.Reset();
    Sheet=Next;return true;
}

void FRiverListening::Step(ARiverEaves& H,float Dt)
{
    if(Last>=0 && Kick<Linger)
    {
        const double Old=Kick;
        Kick=FMath::Min(Linger,Kick+Dt);
        const double D=Height(Kick/Linger)-Height(Old/Linger);
        Angle[Last]=FMath::UnwindDegrees(Angle[Last]+D*(Last==0?4.1:Last==1?120.:180.));
        if(Last==0 && Kick==Linger)Angle[Last]=.0;
        const double Offset=Last==0?4.1*FMath::Sin(Kick/Linger*UE_DOUBLE_PI):Angle[Last];
        Roundels[Last]->SetWorldRotation(FQuat(FVector::UpVector,FMath::DegreesToRadians(Offset))*
                                        FQuat(FVector::YAxisVector,UE_DOUBLE_PI));
    }
    if(H.Current()!=ERiverVisit::Wells){bOpen=false;return;}
    if(!bOpen || H.Exit>=0.f)return;
    Entered+=Dt;
    if(!Busy())return;
    Travel=FMath::Min(Duration,Travel+Dt);
    if(!Busy())Describe(H);
}

void FRiverListening::Camera(const ARiverEaves& H,FVector& From,FVector& To,float& Fov)const
{
    // Look up from the mat, then follow the row of wells horizontally.
    // Keep the yaw fixed, including at the high point. Offset the whole
    // camera for the column of paper at screen right.
    const double Lift=FMath::SmoothStep(.18,3.276,Entered);
    const double U=Height((Travel-Delay)/(Duration-Delay));
    const double Pull=4.*U*(1.-U);
    const double Wide=FMath::Abs(Centre(Sheet).X-FromCentre.X)>1000.?1.38:1.;
    const auto P=FMath::Lerp(FromCentre,Centre(Sheet),U);
    const double Back=FMath::Lerp(389.,317.,FMath::Abs((P.X+11600.)/723.)) + 143.*Pull*Wide;
    const double Pan=Back*.285;
    From=FMath::Lerp(FVector(-11441.,-8518.,1138.),P+FVector(Pan,Back*.231,-Back),Lift);
    const auto Ray=FMath::Lerp(FVector(-74.,-240.,127.),FVector(0.,-Back*.231,Back),Lift);
    To=From+Ray;
    Fov=float(FMath::Lerp(81.,68.7,Lift)+6.4*Pull);
}
