#include "RiverVerse.h"
#include "RiverAssets.h"
#include "Algo/BinarySearch.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverCurios.h"
#include "ProceduralMeshComponent.h"

namespace
{
    // The visitors alternate in writing. The player's two lines are
    // choices, each last line answers only the preceding third line.
    struct FStave
    {
        const TCHAR* Title;
        const TCHAR* Begin;
        const TCHAR* Answer;
        const TCHAR* Turn[3];
        const TCHAR* End[3];
    };
    constexpr FStave Staves[]={
        {TEXT("候客"),TEXT("渡头人未至"),TEXT("先有落花来"),
          {TEXT("欲问花来处"),TEXT("小舟浑不系"),TEXT("芦间闻笑语")},
          {TEXT("沿溪几树开"),TEXT("也爱绕花回"),TEXT("忽有橹声催")}},
        {TEXT("灯影"),TEXT("对坐灯前久"),TEXT("墙头又两人"),
          {TEXT("举杯邀影坐"),TEXT("童子吹灯去"),TEXT("隔窗疑客至")},
          {TEXT("相让到三巡"),TEXT("谁能辨主宾"),TEXT("忙整旧衣巾")}},
        {TEXT("杯月"),TEXT("谁将天上月"),TEXT("斟入小杯中"),
          {TEXT("忽听山童笑"),TEXT("举头寻旧月"),TEXT("莫使流觞急")},
          {TEXT("连天饮一空"),TEXT("犹在竹楼东"),TEXT("前滩有钓翁")}}
    };
    void SoundCup(ARiverEaves& H,FName Sound,const FVector& Point,float Gain)
    {
        if(H.Player->Sound)H.Player->Sound->Theatre(Sound,Point,Gain);
    }
}
FString FRiverVerse::Stanza(int Id)
{
    if(Id<0 || Id>=9)return FString();
    const auto& S=Staves[Id/3];
    return FString::Printf(TEXT("%s，%s。\n%s，%s。"),S.Begin,S.Answer,S.Turn[Id%3],S.End[Id%3]);
}
FString FRiverVerse::Title(int Id)
{
    return Id>=0 && Id<9?Staves[Id/3].Title:TEXT("");
}

void FRiverVerse::Open(ARiverEaves& H)
{
    const auto Data=River::Read(TEXT("Precincts"));
    if(!Data || !Data->HasField(TEXT("cupCourse")))return;
    for(const auto& Row:Data->GetArrayField(TEXT("cupCourse")))
    {
        const auto& A=Row->AsArray();
        if(A.Num()!=3)return;
        const FVector P(A[0]->AsNumber()*100.,A[1]->AsNumber()*100.,A[2]->AsNumber()*100.);
        const double Length=Line.IsEmpty()?.0:Ranges.Last()+FVector::Distance(P,Line.Last());
        Line.Add(P);
        Ranges.Add(Length);
    }
    if(Line.Num()<3)return;
    H.Site(ERiverVisit::Quill,TEXT("Rill"),TEXT("曲水联句"),TEXT("放羽觞，与学子联句"),
        -60.835,-109.333,.015,-95.,TEXT(""),INDEX_NONE,185.);
    River::FHandwork Lacquer;
    BianCase::EarCup(Lacquer);
    Cup=Lacquer.Make(&H,H.GetRootComponent(),true);
    // A letter rolled around a dark bamboo slip, held by a silk cord.
    // Rolling it out of the vessel at the second writing desk can be
    // seen without adding a second window over the river.
    River::FHandwork Note;
    const River::FFinish Sheet(0xf7dfab,.018f,.75f),Edging(0xcd9f64),Cord(0x9d2820);
    const FVector Axis=FVector(1.,.15,.045).GetSafeNormal();
    const FQuat Upright=FQuat::FindBetweenNormals(FVector::UpVector,Axis);
    Note.Rod(Axis*-6.85,Axis*6.85,1.14,1.14,Sheet,22);
    for(double D:{-1.,1.})
    {
        for(int I=0;I<3;++I)
            Note.Hoop(Axis*(D*6.86),.286+.313*I,.071,Edging,22,Upright);
        for(double S:{5.665,6.367})
            Note.Hoop(Axis*(D*S),1.134,.052,Edging,22,Upright);
        Note.Hoop(Axis*(D*.247),1.142,.128,Cord,22,Upright);
        Note.Wire({{0.,0.,1.24},{D*.613,-.62,1.54},{D*1.52,-.46,1.43},{D*.96,.19,1.63},
            {.0,.0,1.26},{D*.865,.694,1.23},{D*1.13,1.319,.04}},.114,Cord,7);
    }
    Note.Oval({.0,.0,1.341},{.458,.378,.262},Cord);
    // A square cinnabar stamp on one end and five tiny columns of ink.
    for(int J=0;J<5;++J)
    {
        FVector M=Axis*(4.71-J*.745);
        for(int K=0;K<4;++K)
        {
            const FQuat Turn(Axis,(K-1.5)*.359);
            Note.Box(M+Turn.RotateVector(FVector(0.,0.,1.134)),{.152,.121,.061},0x46312b,Turn);
        }
    }
    Note.Box(Axis*-4.65+FVector(0.,0.,1.146),{.397,.346,.057},Cord);
    Letter=Note.Make(&H,Cup.Get());
    Rest(0.f);
}
double FRiverVerse::At(int Stop)const
{
    if(Ranges.IsEmpty())return .0;
    return Stop==0?10.:Stop==1?Ranges.Last()*.291:Ranges.Last();
}
FVector FRiverVerse::ReadPoint(double Distance)const
{
    if(Line.IsEmpty())return FVector::ZeroVector;
    if(Distance<=0.)return Line[0];
    if(Distance>=Ranges.Last())return Line.Last();
    const int32 J=Algo::LowerBound(Ranges,Distance);
    const double Step=Ranges[J]-Ranges[J-1];
    return FMath::Lerp(Line[J-1],Line[J],(Distance-Ranges[J-1])/FMath::Max(Step,.001));
}
void FRiverVerse::Rest(float Age)
{
    Centre=ReadPoint(Travel);
    const double Arc=Travel/FMath::Max(At(2),1.);
    const double Roll=Age*2.23+Arc*8.49;
    const FRotator Spin(1.774*FMath::Sin(Roll),-28.+119.*Arc+7.8*FMath::Sin(Age*.93),2.464*FMath::Cos(Roll));
    if(Cup.IsValid())
        Cup->SetWorldTransform(FTransform(Spin,Centre+FVector(0.,0.,-.697+.143*FMath::Cos(Roll)),FVector(1.491)));
    if(Letter.IsValid())
    {
        // Bring the first slip from the upper bank. At the bend and the
        // end, set it briefly on the writing desk before laying it back.
        const double Write=FMath::SmoothStep(.0,.42,double(Age-Sent));
        const bool Desk=State==Third || State==Read;
        Letter->SetVisibility(State!=First);
        const double Drop=Desk?1.-Write:State==Drifting?1.-Write:.0;
        const FVector Home(.0,-.911,2.532);
        const FVector Bank=State==Drifting?FVector(17.,18.,34.):FVector(-9.,-21.,32.);
        Letter->SetRelativeLocationAndRotation(Home+Bank*Drop+FVector(0.,0.,11.*Write*Drop),
            FRotator(5.1+29.*Drop,2.3+26.*Drop,-2.+32.*Drop));
    }
}
void FRiverVerse::Welcome(ARiverEaves& H)
{
    State=First;
    bAdded=false;
    Travel=At(0);
    Rest(0.f);
    H.Aside=TEXT("起句");
    H.Speech=TEXT("沿水列席，各书一句。杯到谁家，谁便接笔。\n\n你在上游，先取一句入诗。");
    for(const auto& S:Staves)H.Choices.Add(S.Begin);
}
bool FRiverVerse::Choose(ARiverEaves& H,int Which)
{
    if(Which<0 || Which>=3 || H.Act<.873f || (State!=First && State!=Third))return false;
    Sent=H.Act;
    if(State==First)
    {
        FirstLine=Which;
        State=Drifting;
        H.Aside=TEXT("放觞");
        H.Speech=FString::Printf(TEXT("%s，\n\n小杯转了个弯，向双鹭屏前流去。"),Staves[Which].Begin);
    }
    else
    {
        LastLine=Which;
        State=Returning;
        const auto& S=Staves[FirstLine];
        H.Aside=TEXT("候笔");
        H.Speech=FString::Printf(TEXT("%s，%s。\n%s，\n\n下游有人搁了茶盏，提笔等着。"),S.Begin,S.Answer,S.Turn[Which]);
    }
    H.Choices.Reset();
    H.Highlight=0;
    SoundCup(H,"Droplet",Centre,.299f);
    return true;
}
void FRiverVerse::Arrive(ARiverEaves& H)
{
    const auto& S=Staves[FirstLine];
    Sent=H.Act;
    if(State==Drifting)
    {
        State=Third;
        H.Aside=TEXT("屏前有和");
        H.Speech=FString::Printf(TEXT("%s，%s。\n\n隔水递来一笺，等你续上第三句。"),S.Begin,S.Answer);
        for(const auto* Turn:S.Turn)H.Choices.Add(Turn);
        SoundCup(H,"ShangCup",Centre,.271f);
        return;
    }
    State=Read;
    const int Id=FirstLine*3+LastLine;
    auto& J=H.Journal;
    const bool Fresh=!(J.Verses&(1<<Id));
    J.Verses|=(1<<Id);
    J.LeafVerse=Id;
    bAdded=J.Reward(H,TEXT("EarCup"));
    if(Fresh || bAdded)J.Persist();
    H.Aside=FString::Printf(TEXT("《%s》"),S.Title);
    H.Speech=Stanza(Id);
    H.Speech+=bAdded?TEXT("\n\n两位学子把题好的诗笺卷起，放在羽觞里，双手奉还。"):
        Fresh?TEXT("\n\n又得一首，笺子搁在旧诗上头。"):TEXT("\n\n翻出旧笺，竟与那一日分毫不差。");
    if(!J.Satchel.Contains(TEXT("TwoInks")))
        H.Speech+=TEXT("\n\n笺角还有一行小字。\n芸窗东墙下，那张写了两色墨的废纸，可有人拾得？");
    SoundCup(H,"ZhiCup",Centre,.373f);
}

void FRiverVerse::Tick(ARiverEaves& H)
{
    if(H.Exit>=0.f)return;
    const bool Floating=State==Drifting || State==Returning;
    bool Stop=false;
    if(Floating)
    {
        const bool Later=State==Returning;
        const double A=At(Later?1:0),B=At(Later?2:1);
        const double Duration=(B-A)/158.+.531;
        const double T=FMath::Clamp(double(H.Act-Sent)/Duration,0.,1.);
        // Coast through the bends at a uniform speed, easing only the
        // first and last portions so that a cup settles at each station.
        constexpr double K=.213;
        const double U=(T<K?.5*T*T/K:T>1.-K?1.-K-.5*(1.-T)*(1.-T)/K:T-.5*K)/(1.-K);
        Travel=FMath::Lerp(A,B,U);
        Stop=T>=1.;
    }
    Rest(H.Act);
    if(Stop)Arrive(H);
}
void FRiverVerse::Close()
{
    State=First;
    Travel=At(0);
    Rest(0.f);
}
float FRiverVerse::Back()const
{
    return 1.03f+1.734f*float(Travel/FMath::Max(At(2),1.));
}
void FRiverVerse::Camera(const ARiverEaves& H,FVector& Eye,FVector& Aim,float& Fov)const
{
    const double U=Travel/FMath::Max(At(2),1.);
    const double Sel=FMath::SmoothStep(.31,.879,U);
    const double Bend=FMath::Sin(UE_DOUBLE_PI*U);
    const double Bob=FMath::Sin(double(H.Act)*.597);
    const double Take=1.-FMath::SmoothStep(.03,.197,U);
    const double Up=1.-FMath::SmoothStep(.0,.078,U);
    const double Desk=1.-FMath::SmoothStep(.008,.186,FMath::Abs(U-.291));
    const double Down=FMath::SmoothStep(.77,1.,U);
    const FVector Future=ReadPoint(Travel+53.),Past=ReadPoint(Travel-53.);
    const FVector Mark=Centre*.50+(Future+Past)*.25;
    Eye=Mark+FVector(79.-54.*Sel+35.*Take,126.-23.*Down+2.33*Bob,118.+32.*Bend-29.*Down-12.*Up-48.*Desk);
    Aim=Centre+FVector(41.+6.*Bend-12.*Down,-23.+13.*Sel-15.*Desk,13.+19.*Take+12.*Bend+14.*Desk);
    Fov=float(54.+3.*Bend-7.78*Down);
}
