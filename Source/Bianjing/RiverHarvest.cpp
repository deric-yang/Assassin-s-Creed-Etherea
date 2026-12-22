#include "RiverHarvest.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverTraverse.h"
#include "RiverCurrent.h"
#include "RiverMotion.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"

namespace
{
    using V=ERiverVisit;
    constexpr float StrokeTime=.96f;
    FVector Place(bool North,FVector V)
    {
        const double S=North?-1.:1.;
        return {S*(1550.-V.X),S*(19000.-V.Y),18.+V.Z};
    }
    float Rise(float T)
    {
        return FMath::SmoothStep(.02f,.418f,T)*(1.f-FMath::SmoothStep(.462f,.94f,T));
    }
}
void FRiverHarvest::Welcome(ARiverEaves& Hall)
{
    const auto& S=Hall.Sites[Hall.Selected];
    Show=Time;
    if(S.Work==V::Irrigate)
    {
        Primed=0;Priming=false;
        Hall.Speech=Watered?TEXT("渠里还汪着一点水。再把麦根浇透罢。"):TEXT("先压三回木柄，把棘爪推过第三齿，水就能沿木槽走了。");
        Hall.Choices={TEXT("压下木柄")};
        Last[0]=-9.f;
    }
    else if(S.Work==V::Fishery)
    {
        BeatAt=Time+2.91f;Last[1]=-9.f;
        Hall.Speech=TEXT("水底的鱼只认静。等两枚红浮子一齐没下去，就起罾。");
        Hall.Choices={TEXT("起网")};
    }
    else if(S.Tag==TEXT("Mender"))
    {
        if(Report>=2)Hall.Speech=Report==2?TEXT("就是这尾小竹鱼。那孩子守着晒网的屋子，眼眶都红了。"):
            TEXT("听，她又吹起那尾竹鱼了。比我这双眼睛还早认得回家的船。");
        else if(Report==1)Hall.Speech=TEXT("我把罾放到下面了。别急着提，红浮子先点头，才是鱼碰线。");
        else Hall.Choices={TEXT("我去网里瞧瞧"),TEXT("哪来的竹鱼？")};
    }
    else if(S.Tag==TEXT("Minnow"))
    {
        if(Report==2)Hall.Choices={TEXT("把竹鱼还给她"),TEXT("猜猜，哪尾鱼会吹哨？")};
        if(Returned)Hall.Speech=TEXT("爷爷听见三声，就知道该摇到这边来。你也记好了呀。");
    }
    else if(S.Tag==TEXT("Reaper"))
    {
        if(Watered)Hall.Speech=TEXT("麦梢虽说都朝一个方向倒，根却是往四面八方长的。你听，水走到脚边了。");
        Hall.Choices={TEXT("问问农时"),TEXT("问堤上的木楼")};
    }
}
bool FRiverHarvest::Select(ARiverEaves& Hall,int32 Option)
{
    if(Hall.Act<1.05f)return false;
    const auto& S=Hall.Sites[Hall.Selected];
    Hall.Highlight=0;
    if(S.Work==V::Irrigate)
    {
        if(Time-Last[0]<StrokeTime || Priming)return false;
        Last[0]=Time;
        ++Primed;++Pulls;
        if(Primed==3)
        {
            Priming=true;Dawn=Time;Bedded=false;
            Hall.Speech=TEXT("水越过堤了。顺着木槽看，它还要钻过脚下的桥。");
            Hall.Aside=TEXT("第三齿　放水");Hall.Choices.Reset();
        }
        else
        {
            Hall.Speech=Primed==1?TEXT("吱呀一声，木齿咬住了。等木柄回到手边，再压一次。"):
                TEXT("再压一回，水斗就翻到高处去。");
            Hall.Aside=Primed==1?TEXT("第一齿"):TEXT("第二齿");
        }
        return true;
    }
    if(S.Work==V::Fishery)
    {
        if(Stage==Reach::Fishing)
        {
            Raise(Hall,InTime);
            return true;
        }
        if(Stage!=Reach::Inspect)return false;
        if(Option==1 && Report<2)
        {
            Report=2;Panel=Time;
            Hall.Speech=TEXT("银鳞间卡着一尾竹鱼。轻轻一吹，里面竟有个小哨子。");
            Hall.Aside=TEXT("到晒网棚去找阿沅");
            Hall.Choices={TEXT("放鱼回河")};
            if(Hall.Player->Sound)Hall.Player->Sound->Cue("Rustle");
        }
        else
        {
            Released=true;
            Hall.Speech=TEXT("四尾鱼分开游去，罾底又慢慢沉进了水里。");
            Hall.Aside=Report==2?TEXT("竹鱼收好了"):TEXT("看水纹，还能再试");
            Hall.Choices.Reset();
            Lower();
        }
        return true;
    }
    if(Hall.Act-Hall.Start<.65f)return false;
    if(S.Tag==TEXT("Mender"))
    {
        if(!Option)
        {
            Report=1;Hall.Speech=TEXT("去岸边借我的罾。网眼这么细，有什么都能兜得住。");
            Hall.Choices.Reset();
        }
        else Hall.Speech=TEXT("她爷爷用一段旧篙削的。扔进水里会浮，放到嘴边会响。");
    }
    else if(S.Tag==TEXT("Minnow"))
    {
        if(!Option)
        {
            Report=3;Returned=true;Hall.Choices.Reset();
            Hall.Speech=TEXT("还粘着两片鳞！我吹三声，爷爷的船就认得路啦。");
            Hall.Aside=TEXT("竹鱼归家");
            if(Hall.Player->Sound && Hall.People.IsValidIndex(Hall.Focal))
                Hall.Player->Sound->Theatre("Minnow",Hall.People[Hall.Focal].At+FVector(0,0,125.),.379f);
        }
        else Hall.Speech=TEXT("寻常鱼都不成。得是爷爷刻的，嘴上还缺了个角。");
    }
    else if(S.Tag==TEXT("Reaper"))
    {
        Hall.Speech=Option?TEXT("沿两折梯往上，到望禾台看看。走那条粗缆还能落在我家屋脊上。"):
            Watered?TEXT("再等些日子，拔节，出穗。到那时候，风吹过来也有声响。"):
                    TEXT("东边一畦眼看要渴坏了。去北郭岸边帮我把水车开起来，好么？");
    }
    if(Hall.Player->Sound)Hall.Player->Sound->Cue("Rustle");
    return true;
}
void FRiverHarvest::Close(const ARiverEaves& Hall)
{
    if(Hall.Current()==V::Irrigate)Priming=false;
    if(Hall.Current()==V::Fishery && Stage!=Reach::Fishing && Stage!=Reach::Lowering)Lower();
}
void FRiverHarvest::Raise(ARiverEaves& Hall,bool CatchIt)
{
    Landed=CatchIt;
    Stage=Reach::Raising;
    Last[1]=Time;
    InTime=false;
    Hall.Speech=CatchIt?TEXT("有分量！把竹弓撑稳了。"):TEXT("水面还没动，倒先把自己的影子兜住了。");
    Hall.Choices.Reset();Hall.Aside.Reset();
    if(!CatchIt)++Misses;
}
void FRiverHarvest::Lower()
{
    Stage=Reach::Lowering;
    Fall=Lift;Stir=Time;Last[1]=Time;
}
void FRiverHarvest::Splash(ARiverEaves& Hall,bool North,FVector P,float Size,bool Large)
{
    const auto At=Place(North,P);
    auto* H=Hall.Player.Get();
    if(FVector::DistSquared2D(At,H->GetActorLocation())>1300.*1300.)return;
    if(H->Traverse && H->Traverse->Current)
    {
        H->Traverse->Current->Disturb(At,Size,{0.,North?-136.:57.,Large?161.:37.},Large);
        ++Showers;
    }
    if(H->Sound && Size>.236f)H->Sound->Sweep(At,FMath::Min(1.f,Size*.85f));
}
void FRiverHarvest::Pass(ARiverEaves& Hall,float Dt)
{
    const float T=Time-Last[0];
    const float Run=Time-Dawn;
    const float Charge=FMath::SmoothStep(.15f,1.25f,Run)*(1.f-FMath::SmoothStep(24.f,29.f,Run));
    const float Old=Turn;
    Speed=FMath::Lerp(Speed,3.6f+22.f*Charge+76.f*Rise(T),1.f-FMath::Exp(-3.1f*Dt));
    Turn=FMath::Fmod(Turn+Speed*Dt,360.f);
    if(T<.19f && T+Dt>=.19f && Hall.Player->Sound)
        Hall.Player->Sound->DrawWater(Place(true,{100.,0.,62.}),Primed!=2);
    if(FMath::FloorToInt(Turn/22.5f)!=FMath::FloorToInt(Old/22.5f))
        Splash(Hall,true,{428.,0.,-203.},.093f+Speed*.012f);
    const bool Wet=Pour>0.f;
    // Dawn is the moment of the third press, not the start of this visit.
    if(Dawn>=0.f)
    {
        Pour=Charge;
        Water=FMath::Clamp((Run-.43f)/6.09f,0.f,1.f);
        if(Water>=.9999f && !Watered)
        {
            Watered=true;
            if(Hall.Player->Sound && FVector::Dist2D(Place(true,{}),Hall.Player->GetActorLocation())<1650.)
                Hall.Player->Sound->Cue("ReedChime");
        }
        if(Priming && Hall.Current()==V::Irrigate && Hall.Exit<0.f && Run>6.53f)
        {
            if(Run<11.81f)
            {
                Hall.Speech=TEXT("水头到了，麦垄间的土一寸寸洇成了深色。");
                Hall.Aside=TEXT("北郭　灌麦");
            }
            else
            {
                Priming=false;Primed=0;Hall.Aside.Reset();Hall.Choices={TEXT("再送一渠水")};
            }
        }
        if(Wet && !Pour)DrawTrough();
    }
}
void FRiverHarvest::Reel(ARiverEaves& Hall,float Dt)
{
    const bool Here=Hall.Current()==V::Fishery && Hall.Exit<0.f;
    const float Since=Time-Last[1];
    Quick=0.f;
    if(Stage==Reach::Fishing)
    {
        InTime=false;
        if(!Here)return;
        if(Time-BeatAt>1.25f)
        {
            BeatAt=Time+2.63f+.19f*FMath::Sin(Time);
            Hall.Speech=TEXT("鱼拐了一个弯。稳住，还会回来。");
            Hall.Aside.Reset();
        }
        const float T=Time-BeatAt;
        if(T>=-.35f && SignTime<BeatAt-1.f)
        {
            SignTime=Time;
            Splash(Hall,false,{535.,0.,-203.},.366f);
        }
        InTime=T>=-.05f && T<1.16f;
        if(InTime)
        {
            Hall.Aside=TEXT("浮子沉了　起网");
            Quick=.765f+.22f*FMath::Cos(13.35f*T);
        }
        else if(T>=1.16f)Hall.Aside.Reset();
        else if(T>-.36f)Quick=.318f*FMath::SmoothStep(-.36f,-.16f,T);
    }
    else if(Stage==Reach::Raising)
    {
        if(Since<.18f && Since+Dt>=.18f && Hall.Player->Sound)
            Hall.Player->Sound->DrawWater(Place(false,{115.,0.,64.}),true);
        Lift=FMath::Clamp((Since-.19f)/(Landed?1.79f:1.04f),0.f,1.f);
        if(Lift>.224f && Dropped<Last[1])
        {
            Dropped=Time;
            Splash(Hall,false,{551.,-24.,-203.},Landed?.78f:.38f,Landed);
        }
        if(Lift>=1.f)
        {
            if(Landed && Here)
            {
                ++Hauls;Stage=Reach::Inspect;Hall.Highlight=0;
                Hall.Speech=Report<2?TEXT("四尾小鱼在网里打滚。靠近绳结的地方，怎么还浮着第五尾？"):
                                    TEXT("网里闪着四道银光。小的才半个巴掌长。");
                Hall.Choices={TEXT("放鱼回河")};
                if(Report<2)Hall.Choices.Add(TEXT("捞起那尾不动的鱼"));
            }
            else Lower();
        }
    }
    else if(Stage==Reach::Lowering)
    {
        const float T=Time-Stir;
        Lift=Fall*(1.f-FMath::Clamp(T/1.23f,0.f,1.f));
        if(Surge<Stir && Lift<.27f && Fall>.29f)
        {
            Surge=Time;
            Splash(Hall,false,{543.,28.,-203.},Landed?.84f:.31f);
        }
        if(T>1.248f || Fall<.05f)
        {
            Stage=Reach::Fishing;Landed=false;Lift=0.f;
            if(Here)
            {
                BeatAt=Time+2.18f;
                Hall.Highlight=0;Hall.Choices={TEXT("再起一网")};
                Hall.Speech=TEXT("竹弓已放稳。等红浮子往下一沉，再试试。");
                Hall.Aside=Report==2?TEXT("竹鱼收好了"):FString();
            }
        }
    }
}
void FRiverHarvest::Tick(ARiverEaves& Hall,float Dt)
{
    Crop(Hall,Dt);
    Time+=Dt;
    const FVector Hero=Hall.Player->GetActorLocation();
    const bool North=FVector::DistSquared2D(Hero,Place(true,{}))<4800.*4800.;
    const bool South=FVector::DistSquared2D(Hero,Place(false,{}))<4800.*4800.;
    if(North || (Dawn>=0.f && Time-Dawn<31.f))Pass(Hall,Dt);
    else Turn=FMath::Fmod(Turn+3.6f*Dt,360.f);
    if(South || Stage!=Reach::Fishing)Reel(Hall,Dt);
    // Hands() already sampled the crank for this animation packet. Only
    // advance unloaded mechanisms here, including a stroke left mid-cycle.
    if(Hall.Current()!=V::Irrigate)Crank[0]=Rise(Time-Last[0]);
    if(Hall.Current()!=V::Fishery)Crank[1]=Rise(Time-Last[1]);
    if(!North && !South && FMath::Abs(Hero.Y)<8300.)return;
    Animate();
    if(South)DrawNet(Lift);
    if(North && Dawn>=0.f && (Time-Dawn<30.f || !Bedded))
    {
        DrawTrough();
        Bedded=Time-Dawn>=30.f;
    }
}
void FRiverHarvest::Hands(const ARiverEaves& Hall,URiverMotion& M,float Weight)
{
    const bool North=Hall.Current()==V::Irrigate;
    const auto Local=Hall.Player->GetMesh()->GetComponentTransform();
    const float Travel=Rise(Time-Last[North?0:1]);
    Crank[North?0:1]=Travel;
    for(int I:{0,1})
    {
        const double D=I?-1.:1.;
        const FVector Hand=Local.InverseTransformPosition(Handhold(North,I,Travel));
        // The grips are upright. Keep thumbs above index fingers and elbows
        // outboard, bringing the arm down with the lever on the power stroke.
        const FVector Palm(7.24*D,-.53,-1.50);
        const FQuat Rotation=FRotationMatrix::MakeFromYZ(FVector::UpVector,FVector(D,-.135,0.)).ToQuat();
        M.Hands[I].Lead(Hand-Rotation.RotateVector(Palm),{D*.84,-.58,-.94},Rotation,Weight,true,Palm);
    }
}
void FRiverHarvest::Camera(const ARiverEaves& Hall,FVector& From,FVector& To,float& Lens)const
{
    const bool North=Hall.Current()==V::Irrigate;
    const float T=Time-Show;
    const double Shift=FMath::Sin(.49*T);
    auto K=[&](double A,double B,double C){return Place(North,{A,B,C});};
    if(North)
    {
        const double Pull=FMath::SmoothStep(.7,2.9,double(T));
        From=K(-88.+41.*Pull,171.+Shift*4.+21.*Pull,152.+22.*Pull);
        To=K(126.+73.*Pull,10.+58.*Pull,86.-17.*Pull);
        Lens=66.f;
        if(!Priming)return;
        // Stay on the upstream side of the race during the continuous
        // pan. The filled buckets, not the help text, occupy screen left.
        const double U=Time-Dawn;
        const double Out=1.-FMath::SmoothStep(7.63,11.74,U);
        const double Scoop=FMath::SmoothStep(.08,1.87,U)*Out;
        const double Lifted=FMath::SmoothStep(1.79,4.09,U)*Out;
        const double Followed=FMath::SmoothStep(3.38,6.96,U)*Out;
        From=FMath::Lerp(From,K(171.,101.,218.),Scoop);
        To=FMath::Lerp(To,K(405.,15.,116.),Scoop);
        From=FMath::Lerp(From,K(278.,58.,402.),Lifted);
        To=FMath::Lerp(To,K(-51.,258.,-61.),Lifted);
        From=FMath::Lerp(From,K(-355.,585.,242.),Followed);
        To=FMath::Lerp(To,K(-714.,841.,-14.),Followed);
        Lens+=float(3.*Lifted-10.*Followed-6.*Scoop);
    }
    else
    {
        const double Close=FMath::SmoothStep(1.14,3.09,double(T));
        const double Up=FMath::SmoothStep(0.,1.,double(Lift));
        const double U=Time-Panel;
        const double Carve=FMath::SmoothStep(.0,.65,U)*(1.-FMath::SmoothStep(1.26,2.15,U));
        From=FMath::Lerp(K(-121.,-176.-Shift*3.,173.),K(421.-70.*Up,-376.,247.-126.*Up),Close);
        To=FMath::Lerp(K(78.,-38.,89.),K(466.,19.,-206.+142.*Up),Close);
        From=FMath::Lerp(From,K(371.,-214.,18.),Carve);
        To=FMath::Lerp(To,K(426.,-37.,-41.),Carve);
        Lens=65.f-float(12.*Close-1.1*Up+8.*Carve);
    }
}
void FRiverHarvest::Crop(ARiverEaves& Hall,float Dt)
{
    if(!Furrow.IsValid() || Dt<=0.f)return;
    const auto& H=*Hall.Player;
    const FVector Here=H.GetActorLocation()-FVector(0,0,H.GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const bool OnLand=H.Mode!=ERunnerMove::Swim && Here.Z>-89.;
    const double Height=OnLand?FMath::Abs(Here.Z-12.):FMath::Abs(Here.Z+185.);
    const float Weight=FMath::Abs(Here.Y)>8100.?1.f-FMath::SmoothStep(32.f,106.f,float(Height)):0.f;
    if(!Started || FVector::DistSquared(Here,Foot)>185.*185. || Dt>.187f)
    {
        Foot=Follow=Trail=Here;
        Step=FVector::ZeroVector;
        Press=Weight;
        Started=true;
    }
    else
    {
        Step=FMath::Lerp(Step,((Here-Foot)/Dt).GetClampedToMaxSize(732.),1.-FMath::Exp(-22.*Dt));
        Foot=Here;
        Follow=FMath::Lerp(Follow,Foot,1.-FMath::Exp(-12.*Dt));
        Trail=FMath::Lerp(Trail,Follow,1.-FMath::Exp(-7.5*Dt));
        Press=FMath::Lerp(Press,Weight,1.f-FMath::Exp(-12.f*Dt));
    }
    // No per-frame writes when the player is on an elevated walkway or in town.
    if(Press<.002f && Weight==0.f && !(Dawn>=0.f && Time-Dawn<8.86f))
    {
        Press=0.f;
        if(!WasActive)return;
    }
    WasActive=Press>0.f;
    auto* Param=Hall.GetWorld()->GetParameterCollectionInstance(Furrow.Get());
    if(!Param)return;
    const auto Paint=[&](FName Name,const FVector& Place)
    {
        Param->SetVectorParameterValue(Name,FLinearColor(Place.X,Place.Y,Place.Z,Press));
    };
    static const FName Keys[]={TEXT("Foot"),TEXT("Follow"),TEXT("Trail"),TEXT("Step")};
    Paint(Keys[0],Foot); Paint(Keys[1],Follow); Paint(Keys[2],Trail);
    // The velocity pair uses only XY. Z carries the propagation of the
    // north gate's water through the soil for the season, even after exit.
    const float Feed=Dawn<0.f?0.f:Watered?1.f:FMath::Clamp((Time-Dawn)/6.52f,0.f,1.f);
    Param->SetVectorParameterValue(Keys[3],FLinearColor(Step.X,Step.Y,Feed,0.f));
}
