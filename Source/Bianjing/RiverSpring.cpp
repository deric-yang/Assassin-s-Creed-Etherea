#include "RiverSpring.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
    const FName TunesOfMay[]={"Dove","Finch","Skylark"};
    const TCHAR* PipesOfMay[]={TEXT("低低两声"),TEXT("短促三声"),TEXT("上扬的转音")};
    const TCHAR* Villages[]={TEXT("Silkworm"),TEXT("Bamboo"),TEXT("Pitchpot"),TEXT("SpringKite")};
    constexpr int32 Interval[][3]={{0,2,1},{2,1,0},{1,2,0},{0,1,2},{2,0,1},{1,0,2}};
    void Play(ARiverEaves& Hall,FName What,FVector Where,float Gain)
    {
        if(Hall.Player->Sound)Hall.Player->Sound->Theatre(What,Where,Gain);
    }
    void Hear(ARiverEaves& Hall,const FTransform& Place,int32 Tone)
    {
        Hall.Speech=FString::Printf(TEXT("竹林里传来%s。选一管回它一声，等它飞近。"),PipesOfMay[Tone]);
        Play(Hall,TunesOfMay[Tone],Place.TransformPosition({429.,(Tone-1)*396.,362.}),.132f);
        Hall.Choices={TEXT("长管　低低两声"),TEXT("短管　短促三声"),TEXT("曲管　上扬转音")};
    }
    float Ease(float A,float B,float At){return FMath::SmoothStep(A,B,At);}
}

FTransform FRiverSpring::Frame(int I)
{
    // Matches the last walking marks of the four lanes. SpringCheck
    // checks the transforms against the baked route locations.
    static const FVector2D At[]={{-154.4,-205.62},{-151.,197.77},{161.72,-188.12},{141.5,226.31}};
    static const double TurnTo[]={210.,225.,79.,10.};
    return FTransform(FRotator(0,TurnTo[I],0),FVector(At[I],0.)*100.);
}
void FRiverSpring::Open(ARiverEaves& Hall)
{
    static const TCHAR* Names[]={TEXT("桑坞缫丝娘"),TEXT("听竹涧的哨翁"),TEXT("草市投壶"),TEXT("燕尾坡")};
    static const TCHAR* Verbs[]={TEXT("借缫车合丝"),TEXT("试三管竹哨"),TEXT("投一枝竹矢"),TEXT("替孩子放纸鸢")};
    static const TCHAR* WelcomeLines[]={
        TEXT("线太直会绷断，太松会打结。等它垂出浅弧，转上三圈。"),
        TEXT("嘘，听听哪只鸟先来。"),
        TEXT("看壶口上方的红穗。穗子挪到金圈里，松手投箭。"),
        TEXT("替我把小燕子送上去吧！起风就放线，风弱时收紧。能越过树梢么？")};
    for(int I=0;I<Count;++I)
    {
        const FTransform F=Frames[I]=Frame(I);
        const FVector P=F.GetLocation()*.01;
        const double Angle0=F.Rotator().Yaw;
        auto Guest=[&](const TCHAR* Type,const TCHAR* Job,double X,double Y,double Yaw,double Scale,double Along=0.)
        {
            const auto At=F.TransformPosition({100.*X,100.*Y,0.})*.01;
            return Hall.Guest(Type,Job,At.X,At.Y,At.Z,Angle0+Yaw,Scale,
                 F.TransformVector({Along,0.,0.}));
        };
        int32 Face=INDEX_NONE;
        switch(I)
        {
            case Reel:
                Face=Guest(TEXT("SilkDyer"),TEXT("Teacher"),1.944,-.889,150.,.97);
                Guest(TEXT("Embroiderer"),TEXT("Study"),2.268,.926,-108.,.961);
                Guest(TEXT("ReedGirl"),TEXT("Listen"),.916,-1.331,76.,.809);
                Guest(TEXT("Hauler"),TEXT("Relay"),-.57,3.239,0.,.991,3.97);
                break;
            case Pipes:
                Face=Guest(TEXT("Woodworker"),TEXT("Teacher"),1.956,1.162,-144.,.984);
                Guest(TEXT("ReedGirl"),TEXT("Listen"),1.73,-1.195,119.,.84);
                Guest(TEXT("Herbalist"),TEXT("Sweep"),2.288,-.42,-176.,.93);
                break;
            case Pitch:
                Face=Guest(TEXT("Merchant"),TEXT("Host"),2.321,-3.539,108.,1.014);
                Guest(TEXT("Baker"),TEXT("Listen"),.577,1.996,-31.,1.028);
                Guest(TEXT("GateClerk"),TEXT("Listen"),1.928,1.971,-99.,.979);
                Guest(TEXT("ReedGirl"),TEXT("Listen"),1.279,1.897,-124.,.793);
                Guest(TEXT("Hostess"),TEXT("Listen"),1.295,-1.778,63.,.954);
                break;
            case Kite:
                Face=Guest(TEXT("ReedGirl"),TEXT("Listen"),1.444,-1.333,146.,.786);
                Guest(TEXT("Matron"),TEXT("Teacher"),1.63,3.696,-116.,.974);
                Guest(TEXT("Woodworker"),TEXT("Listen"),.46,1.749,-58.,1.036);
                Guest(TEXT("SilkDyer"),TEXT("Relay"),1.327,5.231,0.,.89,4.19);
                break;
            default: break;
        }
        Hall.Site(ERiverVisit::Outing,Villages[I],Names[I],Verbs[I],P.X,P.Y,P.Z,Angle0,WelcomeLines[I],Face,169.);
    }
    Build(Hall);
    for(int I=0;I<Count;++I)Rest(I);
}

void FRiverSpring::Welcome(ARiverEaves& Hall)
{
    const FString& Key=Hall.Sites[Hall.Selected].Tag;
    Kind=INDEX_NONE;
    for(int I=0;I<Count;++I)if(Key==Villages[I]){Kind=I;break;}
    if(Kind==INDEX_NONE)return;
    Turn=Answers=Course=0;
    Action=-30.f;VistaTime=0.f;
    bLine=bHold=bSpent=bDraw=false;
    Call=1.146f;SoundAt=-1.f;LastSong=-9.f;
    LastFrame=-1.f;FloatHeight=LastSway=130.f;Angle=0.;
    Given=(Won[Reel]?1:0)|(Won[Pipes]?2:0)|(Won[Pitch]?4:0);
    Hall.Highlight=0;
    Hall.Speech=Hall.Sites[Hall.Selected].Story;
    SpeakAfter=0.f;
    switch(Kind)
    {
        case Reel:
            Hall.Choices={TEXT("转木轮")};break;
        case Pipes:
            Round=(Round+1)%UE_ARRAY_COUNT(Interval);
            // The bird is a gameplay cue. Leave a short silence after the
            // opening voice, including when sound is disabled for a test.
            Call=FMath::Max(Call,.653f+Hall.Recital.Length(Hall.Recital.Lines.FindRef(Hall.Speech)));
            Hall.Aside=TEXT("静听竹间");break;
        case Pitch:
            Hall.Choices={TEXT("投矢"),TEXT("屏息慢投")};break;
        case Kite:
            if(Given)Hall.Speech=TEXT("看看新添的物件。等风起就放线，风弱时收紧，再放一段。");
            Hall.Choices={TEXT("放线"),TEXT("收线")};
            Hall.Aside=TEXT("纸鸢贴地");
            LastSong=1.21f;
            break;
        default:break;
    }
}
int FRiverSpring::Singer()const
{
    return Interval[Round][FMath::Clamp(Answers,0,2)];
}
double FRiverSpring::Slack(float T)const
{
    return .5+.494*FMath::Sin(2.917*T+.49);
}
double FRiverSpring::Drift()const
{
    return 36.*FMath::Sin(Angle);
}
int FRiverSpring::Wind(float T)const
{
    return FMath::Sin(2.055*T-1.599)>.06?1:-1;
}
float FRiverSpring::Rise(float T)const
{
    return Ease(.016f,1.641f,T);
}

bool FRiverSpring::Select(ARiverEaves& H,int Choice)
{
    float T=H.Act;
    if(Kind<0 || T<1.061f)return false;
    const auto& F=Frames[Kind];
    const FVector Loc=F.TransformPosition({44.,0.,111.});
    H.Highlight=0;
    switch(Kind)
    {
        case Reel:
            if(T-Action<1.03f || Turn==3)return false;
            if(const double L=Slack(T);L>.189 && L<.806)
            {
                bLine=true;
                ++Turn;++Turns;
                Play(H,"Reeler",Loc,.132f);
                if(Turn==3)H.Choices.Reset();
                H.Speech=Turn==1?TEXT("蚕茧在水里滚了一转。左手引着丝头，别让它缠住。"):
                         Turn==2?TEXT("两股并在一起了。再来一匝，这线便经得起春风。"):
                                 TEXT("这根红丝送你。到了燕尾坡，给纸鸢添一双穗子吧。");
            }
            else
            {
                ++Slips;bLine=false;
                H.Speech=L<.189?TEXT("绷得太紧。松一松左手，让线垂下来。"):
                                 TEXT("线垂到案边了。等它稍稍拉直再收。");
                Play(H,"PaperPull",Loc,.13f);
            }
            break;
        case Pipes:
            if(Choice<0 || Choice>2 || T-Action<1.49f || Answers>=3 || Call>0.)return false;
            ++Calls;Tone=Choice;
            bLine=Choice==Singer();bSpent=false;
            Play(H,TunesOfMay[Choice],Loc,.166f);
            H.Choices.Reset();
            H.Speech=FString::Printf(TEXT("你按下风箱。竹管里响起%s。"),PipesOfMay[Choice]);
            H.Aside=TEXT("等一等回声");
            break;
        case Pitch:
            if(bDraw || T-Action<1.911f)return false;
            if(Choice)
            {
                bHold=!bHold;
                H.Choices[1]=bHold?TEXT("照常投掷"):TEXT("屏息慢投");
                H.Speech=bHold?TEXT("呼吸放慢了。红穗落进圈里时再出手。"):TEXT("深吸一口气，顺势将竹矢送出去。");
                H.Highlight=1;
                return true;
            }
            Offset=Drift();++Shots;bDraw=true;bSpent=false;
            H.Choices.Reset();H.Speech=TEXT("竹矢离手。");H.Aside.Reset();
            break;
        case Kite:
        {
            if(T-Action<1.67f)return false;
            const int Draft=Wind(T);
            const bool Send=Choice==0;
            if(Send && Draft>0)
            {
                Course=FMath::Min(3,Course+1);
                Height=FMath::Max(Height,Course);
                H.Speech=Course==1?TEXT("彩纸兜住了风，刚越过棚角。"):
                     Course==2?TEXT("线在指头上轻轻一颤。再借一阵风，燕子就高过树梢了。"):
                               TEXT("看呀！它比塔尖上的风铃还高。");
                Play(H,"BatWind",Loc,.114f);
            }
            else if(Send)
            {
                Course=FMath::Max(0,Course-1);++Drops;
                H.Speech=TEXT("风歇了，纸鸢正往下栽。先把线绷紧。");
                Play(H,"SpringLeaf",Loc,.128f);
            }
            else
            {
                if(Draft>0)Course=FMath::Max(0,Course-1);
                H.Speech=Draft>0?TEXT("线短了一截，燕子转了个身。"):TEXT("风小了，趁势收线。它稳住了。");
                Play(H,"PaperPull",Loc,.131f);
            }
            LastSway=FloatHeight;
            break;
        }
        default:return false;
    }
    Action=T;
    return true;
}

// The release and the marker are measured in the same local plane. A
// heavy tip turns into the arc. The mouth is 18.6 cm across and 83 cm up.
FVector FRiverSpring::ArrowPath(double U,double Off)
{
    constexpr double Time=.963;
    static const FVector Start(64.,16.,153.);
    const FVector End(428.8,Off,83.);
    const FVector V=(End-Start)/Time+FVector::UpVector*(490.*Time);
    const double T=FMath::Clamp(U,.0,Time);
    if(U<=Time)return Start+V*T-FVector::UpVector*(490.*T*T);
    if(FMath::Abs(Off)<8.26)
    {
        const double Dip=FMath::SmoothStep(.0,.104,U-Time);
        return End+FVector(0.,-Off*.73,-33.74)*Dip;
    }
    const double Out=FMath::Min(U-Time,.139);
    const double Ground=Time+.139;
    const double Side=Off>0.?1.:-1.;
    const double Fall=FMath::SmoothStep(Time,Ground,U);
    const double Bounce=FMath::Clamp(U-Ground,.0,.331);
    return FVector(428.8+Out*282.+Bounce*73.,Off+Side*(Fall*26.+Bounce*46.),
        1.43+(1.-Fall)*81.57+211.*Bounce*(.331-Bounce));
}
FVector FRiverSpring::Tip(float T)const
{
    return ArrowPath(double(T-Action)-.412,Offset);
}

void FRiverSpring::Tick(ARiverEaves& H,float Dt)
{
    if(Kind==INDEX_NONE || H.Current()!=ERiverVisit::Outing)return;
    const float Now=H.Act,A=Now-Action;
    const FTransform& F=Frames[Kind];
    if(H.Exit>=0.f)
    {
        H.Choices.Reset();
        return;
    }
    auto Mark=[&]()
    {
        if(!Won[Kind])
        {
            Won[Kind]=true;
            Play(H,"KnottedBells",F.TransformPosition({63.,17.,146.}),.205f);
        }
    };
    switch(Kind)
    {
        case Reel:
            if(Turn==3 && A>.944f)
            {
                H.Aside=TEXT("桑坞　得朱丝");Mark();
            }
            else if(A<1.03f)H.Aside=bLine?TEXT("木轮转动中"):TEXT("重新引丝");
            else
            {
                const double L=Slack(Now);
                H.Aside=FString::Printf(TEXT("缫丝　%d／3　%s"),Turn,
                    L<.189 ? TEXT("太紧") : L>.806 ? TEXT("太松") : TEXT("浅弧　可转"));
            }
            break;
        case Pipes:
            if(Call>0.f && Now>Call)
            {
                Call=-1.f;
                Hear(H,F,Singer());
                H.Aside=FString::Printf(TEXT("辨鸟鸣　%d／3"),Answers);
            }
            else if(A>=1.06f && A<4.f && !bSpent && H.Choices.IsEmpty())
            {
                bSpent=true;
                if(bLine)
                {
                    const int Note=Singer();
                    ++Answers; ++Tunes;
                    H.Speech=Answers==3?TEXT("这管风哨归你啦，放到燕子背上听听。"):
                        TEXT("又一只鸟落到了竿上。听，林子里还有声音。");
                    H.Aside=FString::Printf(TEXT("归鸟　%d／3"),Answers);
                    Play(H,"SparrowWing",F.TransformPosition({135.,81.,157.}),.102f);
                    Play(H,TunesOfMay[Note],F.TransformPosition({221.,86.,283.}),.074f);
                    if(Answers<3)Call=Now+1.971f;
                    else {H.Aside=TEXT("听竹涧　得风哨");SpeakAfter=Now+1.24f;}
                }
                else
                {
                    H.Speech=TEXT("竹叶一颤，鸟儿没有飞来。再听一次。");
                    H.Aside=TEXT("再听竹间");
                    Call=Now+1.116f;
                }
            }
            if(Answers==3 && A>2.86f)Mark();
            if(H.Choices.Num() && A>1.51f)bSpent=false;
            break;
        case Pitch:
            if(!bDraw)
            {
                Angle+=double(Dt)*(bHold?.676:1.639);
                H.Aside=FMath::Abs(Drift())<8.26?TEXT("正中　可投"):
                    bHold?TEXT("屏息　候准"):TEXT("候准壶口");
                break;
            }
            if(A>=.412f && SoundAt<Action)
            {
                SoundAt=Now;Play(H,"Shear",F.TransformPosition({84.,14.,153.}),.098f);
            }
            if(!bSpent && A>=1.375f)
            {
                bSpent=true;
                if(FMath::Abs(Offset)<8.26)
                {
                    ++Hits;Mark();
                    H.Speech=TEXT("好眼力！裁一片金箔，拿去给纸燕子点睛。");
                    H.Aside=TEXT("中壶　得金箔");SpeakAfter=Now+.34f;
                    Play(H,"PotRim",F.TransformPosition({428.,0.,84.}),.297f);
                }
                else
                {
                    H.Speech=Offset<0.?TEXT("竹矢从左边擦过去了。可试试屏息，手就稳了。"):
                                        TEXT("偏右了一点。等红穗压住壶口再松手。");
                    H.Aside=TEXT("不中　再试一投");
                    Play(H,FMath::Abs(Offset)<13.?"PotRim":"EarthTap",F.TransformPosition(Tip(Now)),.196f);
                }
            }
            if(A>2.547f)
            {
                bDraw=false;H.Highlight=0;
                H.Choices={TEXT("再投一矢"),bHold?TEXT("照常投掷"):TEXT("屏息慢投")};
            }
            break;
        case Kite:
        {
            static constexpr float Heights[]={130.f,392.f,812.f,1553.f};
            FloatHeight=FMath::Lerp(LastSway,Heights[Course],Rise(A));
            if(Course==3 && A>1.59f)Mark();
            VistaTime=FMath::Clamp(VistaTime+Dt*(Course==3 && A>.831f?1.f:-1.51f),0.f,7.4f);
            if(A<1.64f)H.Aside=Course==3?TEXT("送燕入云"):TEXT("轻转线轮");
            else if(Course==3)H.Aside=TEXT("燕上青云　收线可再放");
            else H.Aside=FString::Printf(TEXT("放鸢　%d／3　%s"),Course,Wind(Now)>0?TEXT("起风　放线"):TEXT("风弱　收线"));
            if((Given&2)!=0 && Course>=2 && Now-LastSong>5.14f && A>1.12f)
            {
                LastSong=Now;Play(H,"Finch",F.TransformPosition({89.,0.,331.}),.106f);
            }
            if(Now<1.96f && Given)
                H.Aside=FString(TEXT("燕背新添　"))+((Given&1)?TEXT("朱丝 "):TEXT(""))+
                    ((Given&2)?TEXT("风哨 "):TEXT(""))+((Given&4)?TEXT("金箔"):TEXT(""));
            break;
        }
        default:break;
    }
}

void FRiverSpring::Close()
{
    if(Kind!=INDEX_NONE)Rest(Kind);
    Kind=INDEX_NONE;
}

FVector FRiverSpring::Palm(int I,float T)const
{
    const double A=T-Action;
    const double r=FMath::SmoothStep(.012,.94,A);
    if(Kind==Reel)
    {
        const double Angle0=(bLine?r:FMath::Sin(r*UE_DOUBLE_PI)*.076)*UE_DOUBLE_PI*2.;
        if(I)return {35.9,19.+9.13*FMath::Sin(Angle0),117.+9.13*FMath::Cos(Angle0)};
        return {35.47,-15.31+3.91*FMath::Sin(T*2.445),111.54+6.6*Slack(T)};
    }
    if(Kind==Pipes)
    {
        const double Press=FMath::SmoothStep(.0,.365,A)*(1.-FMath::SmoothStep(.688,1.255,A));
        const double Move=FMath::SmoothStep(.0,.21,A)*(1.-FMath::SmoothStep(.83,1.307,A));
        if(I)return {39.72,17.3+(Tone-1.)*9.8*Move,121.61-4.672*Press};
        return {36.5,-18.9,119.-15.611*Press};
    }
    if(Kind==Pitch)
    {
        if(!I)return {28.4,-27.1,104.+5.64*FMath::Sin(T*1.631)};
        const double Draw=FMath::SmoothStep(.0,.221,A)*(1.-FMath::SmoothStep(.22,.412,A));
        const double Cast=FMath::SmoothStep(.202,.412,A)*(1.-FMath::SmoothStep(.671,1.321,A));
        return FVector(33.,17.+.145*Drift(),118.4)+FVector(-13.,3.81,10.3)*Draw+
            FVector(11.98,-.91-.145*Drift(),13.)*Cast;
    }
    const double Above=FMath::Min(1.,FloatHeight*.0012),Winding=FMath::SmoothStep(.0,1.6,A)*4.*UE_DOUBLE_PI;
    const double Raise=FMath::Sin(T*2.47)*1.75+Above*8.;
    return I?FVector(31.+6.83*FMath::Sin(Winding),16.,113.3+Raise+6.83*FMath::Cos(Winding)):
             FVector(31.,-15.,113.3+Raise);
}

FRiverSpring::Fingers FRiverSpring::Grip(const URiverMotion& Body,float T)const
{
    const float L=FMath::SmoothStep(.475f,.981f,Body.Hands[0].Weight);
    const float R=FMath::SmoothStep(.475f,.981f,Body.Hands[1].Weight);
    switch(Kind)
    {
        case Reel:return {0.f,R,L,0.f};
        case Pipes:return {L,0.f,0.f,.76f*R};
        case Pitch:return {0.f,0.f,0.f,.91f*R*(bDraw?1.f-FMath::SmoothStep(.358f,.46f,T-Action):1.f)};
        case Kite:return {L,R,0.f,0.f};
        default:return {};
    }
}

void FRiverSpring::Hands(ARiverEaves& H,URiverMotion& Motion,float Weight)
{
    if(Kind==INDEX_NONE)return;
    const auto F=H.Player->GetMesh()->GetComponentTransform();
    const float T=H.Act;
    for(int I:{0,1})
    {
        const FVector Pin=F.InverseTransformPosition(Frames[Kind].TransformPosition(Palm(I,T)));
        const double D=I?-1.:1.;
        if((Kind==Reel && !I) || (Kind==Pipes && I) || Kind==Pitch)
        {
            const float Hold=Kind==Pitch && !I?Weight*.76f:Weight;
            Motion.Hands[I].Cradle(I,Pin,FRiverContact::PinchPad(I),Hold,
                Kind==Pitch?.28:Kind==Pipes?-.237:.138,.15,.17);
            continue;
        }
        const FVector Pad(7.24*D,-.53,-1.5);
        const bool Across=Kind==Kite;
        const FVector Axis=Across?FVector(-D,0.,0.):FVector::UpVector;
        const FVector Back=Across?FVector(0.,-.71,1.):FVector(D,.7,0.);
        const FQuat Rot=FRotationMatrix::MakeFromYZ(Axis,Back).ToQuat();
        const FVector Pole=Across?FVector(D*.42,-.946,-.96):FVector(D*1.92,-.98,-.04);
        Motion.Hands[I].Lead(Pin-Rot.RotateVector(Pad),Pole,Rot,Weight,true,Pad);
    }
    switch(Kind)
    {
        case Reel:DrawReel(T);break;
        case Pipes:DrawPipe(T);break;
        case Pitch:DrawArrow(T);break;
        case Kite:DrawKite(T);break;
        default:break;
    }
}

void FRiverSpring::Camera(const ARiverEaves& H,FVector& From,FVector& To,float& Lens)const
{
    if(Kind<0)return;
    auto K=[&](double U,double V,double Z){return Frames[Kind].TransformPosition({U,V,Z});};
    const float T=H.Act,A=T-Action;
    const double Sway=FMath::Sin(T*.531)*2.6;
    switch(Kind)
    {
        case Reel:
        {
            const double In=Ease(.92f,3.41f,T);
            From=K(-67.+38.*In,116.+Sway,173.+12.*In);
            To=K(57.,19.,110.);Lens=61.5f;
            break;
        }
        case Pipes:
        {
            const double Lift=(bLine?1.:0.)*Ease(.483f,1.61f,A)*(1.-Ease(2.19f,3.16f,A));
            From=K(-81.-21.*Lift,121.+Sway,176.+14.*Lift);
            const double Perch=Answers?(Answers==1 && bLine && bSpent?Ease(1.06f,2.18f,A):1.):0.;
            To=K(74.,31.,118.+62.*Lift+19.*Perch*(1.-Lift));
            Lens=65.3f;
            break;
        }
        case Pitch:
        {
            // Track the centre of the actual ballistic arc and ease into a
            // low view of the mouth. Stay clear of the two spectator rows.
            const double Shot=bDraw?Ease(.33f,1.389f,A)*(1.-Ease(1.76f,2.543f,A)):0.;
            const double Track=bDraw?Ease(.18f,.66f,A)*(1.-Ease(1.789f,2.546f,A)):0.;
            const FVector Focus=(Tip(T-.131f)+Tip(T)*2.+Tip(T+.116f))*.25;
            const FVector FocalPoint(Focus.X-13.,Focus.Y+86.,125.+.638*(Focus.Z-125.));
            From=K(-159.+214.*Shot,116.+Sway+29.*Shot,166.-13.*Shot);
            To=Frames[Pitch].TransformPosition(FMath::Lerp(FVector(231.,67.,112.),FocalPoint,Track));
            Lens=58.6f;
            break;
        }
        case Kite:
        {
            const double HeightRatio=FMath::SmoothStep(140.,398.,double(FloatHeight));
            const double High=FMath::SmoothStep(295.,1430.,double(FloatHeight));
            const double Vista=FMath::SmoothStep(0.,7.4,double(VistaTime));
            const double SwingAngle=.281+Vista*2.036;
            const FVector Forward(FMath::Cos(SwingAngle),-FMath::Sin(SwingAngle),0.);
            const FVector Right(-Forward.Y,Forward.X,0.);
            const auto& Kites=Frames[Kite];
            // Allow the bird to bank within the frame. Follow the body of
            // the kite, widening to show the roofs and slowly circling it.
            const FVector Low(193.,36.,133.);
            const FVector Centre=FMath::Lerp(Low,Paper,HeightRatio);
            const double Arm=375.+HeightRatio*144.+High*82.-Vista*204.;
            const FVector Eye=Centre-Forward*Arm+FVector(0.,.137*Sway,66.+82.*HeightRatio+84.*High-197.*Vista);
            From=Kites.TransformPosition(Eye);
            To=Kites.TransformPosition(Centre+Right*(.136*Arm)+FVector(0.,0.,-19.-18.*High+54.*(1.-HeightRatio)));
            Lens=65.f;
            break;
        }
        default:break;
    }
}
