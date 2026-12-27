#include "RiverBanquet.h"
#include "RiverDoorway.h"
#include "RiverEaves.h"
#include "RiverChamber.h"
#include "RiverAssets.h"
#include "Materials/MaterialParameterCollection.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"

namespace River::Banquet
{
FString Reading(const ARiverEaves& H,int32 Number)
{
    const FString Id=FString::Printf(TEXT("D%03d"),Number);
    if(const auto* Line=H.Recital.Lines.FindKey(Id))return *Line;
    UE_LOG(LogTemp,Error,TEXT("BIAN missing wine house voice %s"),*Id);
    return {};
}

bool Speak(ARiverEaves& H,int32 Which)
{
    if(!H.Sites.IsValidIndex(H.Selected))return false;
    const FMeeting& S=H.Sites[H.Selected];
    if(!S.Tag.StartsWith(TEXT("Feast")))return false;
    if(H.Fengle.Talk(H,Which))return true;
    const bool Fan=S.Tag==TEXT("FeastSong");
    const bool Tutor=S.Tag==TEXT("FeastMaster");
    const bool Guest=S.Tag==TEXT("FeastNoodles");
    const auto Heard=[&](int32 Index){return H.Speech==Reading(H,Index);};
    const auto Owns=[&](const TCHAR* Id){return H.Journal.Satchel.Contains(Id);};
    H.Choices.Reset();H.Highlight=0;
    if(S.Tag==TEXT("FeastDoor"))
    {
        using namespace River::Doorway;
        H.Aside.Reset();
        if(Which==INDEX_NONE)
        {
            H.Speech=Reading(H,155);
            H.Choices.Add(TEXT("我想看看楼上的歌舞。"));
            H.Choices.Add(TEXT("想找位姑娘作伴，去哪儿？"));
            H.Choices.Add(TEXT("赶了一天路，想泡个热汤。"));
            return true;
        }
        const bool Third=Heard(271);
        if(!Third && (!Heard(155) || Which>2))return false;
        if(Third && Which>1)return false;
        if(!Third && Which==1)
        {
            H.Speech=Reading(H,271);
            H.Choices.Add(TEXT("我去西边花厅听听琵琶。"));
            H.Choices.Add(TEXT("想留宿一晚，怎么去绛绡院？"));
            return true;
        }
        H.Speech=Reading(H,Third?272+Which:(Which==0?270:274));
        // A spoken direction temporarily takes priority over an atlas pin.
        // It never awards the lookout, writes to the journal or displaces a pin.
        H.Fengle.Guide=Third?(Which==0?Music:Rouge):(Which==0?Dance:Bath);
        H.Aside=TEXT("沿金色箭头上楼　·　打开舆图或离楼便可取消指路");
        return true;
    }
    if(Which==INDEX_NONE)
    {
        if(Fan && Owns(TEXT("DoubleFan")))
        {
            H.Speech=Reading(H,171);
            H.Aside=Owns(TEXT("LarkSong"))?TEXT("拿出团扇，听一听另一面的曲子"):TEXT("沿着白塔后面的石阶，去问问绛珠楼的阿晚");
        }
        else if(Fan)H.Choices.Add(TEXT("你上场要唱哪支曲子？"));
        else if(Tutor)H.Choices.Add(TEXT("还有个学生，为什么不学写信？"));
        else if(Guest)H.Choices.Add(TEXT("都来了酒楼，怎么只叫一碗面？"));
        else if(S.Tag==TEXT("FeastHired"))H.Aside=TEXT("门口头两桌坐的，就是先生和他的学生");
        return true;
    }
    if(Which!=0)return false;
    if(Fan)
    {
        if(Heard(156))
        {
            H.Speech=Reading(H,165);
            H.Choices.Add(Owns(TEXT("LarkSong"))?TEXT("她也弹琵琶，是不是？"):TEXT("她认得这支曲子？"));
        }
        else if(Heard(165))
        {
            H.Speech=Reading(H,166);
            H.Choices.Add(TEXT("能把这两段都教给我吗？"));
        }
        else if(Heard(166))
        {
            if(H.Journal.Reward(H,TEXT("DoubleFan")))
            {
                H.Journal.NewPassage=TEXT("DoubleFan");
                H.Journal.Persist();
            }
            H.Speech=Reading(H,167);
            H.Aside=TEXT("两面歌团扇　·　收在行囊的珍玩里，翻面换曲");
            H.Choices.Add(TEXT("她有没有留下名字？"));
        }
        else if(Heard(167))
        {
            H.Speech=Reading(H,171);
            H.Aside=TEXT("白塔后面有一道下行的石阶");
        }
    }
    else if(Guest)
    {
        H.Speech=Reading(H,168);
        H.Aside=TEXT("那位先生坐在靠门的头一桌");
    }
    else if(Tutor)
    {
        if(Heard(159))
        {
            H.Speech=Reading(H,169);
            H.Choices.Add(TEXT("后来呢？"));
        }
        else if(Heard(169))
        {
            H.Speech=Reading(H,170);
            H.Aside=TEXT("丰乐楼　·　第六个学生");
        }
    }
    return true;
}

void Gather(ARiverEaves& H)
{
    H.Showers=River::Asset<UMaterialParameterCollection>(TEXT("Surfaces/MPC_Showers"));
    const auto Page=Read(TEXT("Diners"));
    if(!Page){UE_LOG(LogTemp,Error,TEXT("BIAN missing supper plan"));return;}
    const auto Point=[](const FJsonObject& Row,const TCHAR* Field)
    {
        const auto& P=Row.GetArrayField(Field);
        return FVector(P[0]->AsNumber(),P[1]->AsNumber(),P[2]->AsNumber())*100.;
    };
    const auto& List=Page->GetArrayField(TEXT("guests"));
    H.People.Reserve(H.People.Num()+List.Num());
    for(const auto& Cell:List)
    {
        const auto& Row=*Cell->AsObject();
        auto& N=H.People.AddDefaulted_GetRef();
        N.At=Point(Row,TEXT("p"));
        N.Path=Point(Row,TEXT("path"));
        N.Size=Row.GetNumberField(TEXT("h"));
        N.Angle=Row.GetNumberField(TEXT("a"));
        N.Phase=Row.GetNumberField(TEXT("phase"));
        N.Type=Row.GetStringField(TEXT("body"));
        N.Job=Row.GetStringField(TEXT("job"));
        Row.TryGetStringField(TEXT("portrait"),N.Portrait);
        N.bCrowdOnly=!Row.HasField(TEXT("key"));
        const bool OnStaff=N.Job==TEXT("Attendant") || N.Job==TEXT("Market") || N.Job==TEXT("Listen") || N.Job==TEXT("Gallery");
        if(!OnStaff)N.Service=FName(*N.Job);
        FString Style;
        if(OnStaff && !N.Path.IsNearlyZero() && Row.TryGetStringField(TEXT("gait"),Style))
            N.Gait=FName(*Style);
        FString Place;
        if(H.Journal.bReady && Row.TryGetStringField(TEXT("key"),Place))
        {
            H.Sites.Add({ERiverVisit::Talk,TEXT("Feast")+Place,
                Row.GetStringField(TEXT("who")),Row.GetStringField(TEXT("call")),
                Reading(H,Row.GetIntegerField(TEXT("line"))),Point(Row,TEXT("mark")),
                Row.GetNumberField(TEXT("face")),H.People.Num()-1,Row.GetNumberField(TEXT("reach"))});
        }
        N.bChamber=Row.HasField(TEXT("chamber")) && Row.GetBoolField(TEXT("chamber"));
        if(Row.HasField(TEXT("upper")))N.UpperFloor=Row.GetIntegerField(TEXT("upper"));
        N.Seated=N.Job==TEXT("Gallery") || (N.UpperFloor && Row.GetBoolField(TEXT("seated"))) || N.Service=="Anecdote" || N.Service=="Salute" || N.Service=="Strings" ||
            N.Service=="SilkPipe" || N.Service=="SilkLute" || N.Service=="SilkFold" ||
            N.Service=="SilkPearl" || N.Service=="SilkPatron";
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN five houses %d tables %d people"),Page->GetIntegerField(TEXT("tables")),List.Num());
}

bool InRoom(const FVisitor& N,double Distance,double Height)
{
    // Keep the stage occupied from every gallery. Suites behind two floors
    // and a wall need neither their cast nor their porcelain that early.
    const bool Stage=N.Service=="Soloist" || N.Service=="Strings";
    const bool Floor=N.At.Z<847. && FMath::Abs(N.At.Y+13460.)<1091. && N.At.X>7210. && N.At.X<10580.;
    const double Grace=N.Body && N.Body->IsVisible()?249.:0.;
    if(N.UpperFloor==2 && N.At.X>9180. && N.At.X<10220. && N.At.Y>-14600. && N.At.Y<-13920.)
        return Distance<3190.+Grace && FMath::Abs(Height)<1190.;
    if(N.Service=="MistFlower" && FMath::Abs(Height)<473. && Distance<2430.+Grace)return true;
    if(N.bChamber)return Distance<1990.+Grace && FMath::Abs(Height)<477.+.46*Grace;
    return Distance<(Stage || Floor?3980.:2690.)+Grace+.5*N.Path.Size() &&
        (Stage || Floor || FMath::Abs(Height)<1000.+.46*Grace);
}

namespace
{
struct FGrip
{
    int32 Index;
    FVector Pivot;
    FVector Axis;
    FGrip(USkeletalMeshComponent& Body,bool Right,bool Tray)
    {
        Index=Body.GetBoneIndex(Right?"hand_r":"hand_l");
        if(Index==INDEX_NONE)return;
        const auto& Bind=Body.GetSkeletalMeshAsset()->GetRefSkeleton();
        // Same point the mocap preparation measures, in the rig's T pose.
        const FQuat Ref=Bind.GetBoneAbsoluteTransform(Index).GetRotation();
        Pivot=Ref.UnrotateVector(Tray?FVector(Right?-8.7:8.7,0.,-3.6):FVector(-9.8,-1.2,.9));
        Axis=Ref.UnrotateVector(FVector(-.155, .988, 0.));
    }
    FVector Pad(const TArray<FTransform>& Bones) const
    {
        return Bones[Index].TransformPosition(Pivot);
    }
};
}

void Serve(ARiverEaves& H,FVisitor& N)
{
    N.Motion->LoadLibrary(N.Type,{N.Service});
    if(N.bChamber)
    {
        River::Chamber::Bind(H,N);
        return;
    }
    if(N.Service=="PearlSong")
    {
        N.Vessel=Item(&H,N.Body,TEXT("PearlLute"));
        if(N.Vessel)
        {
            N.Vessel->SetRelativeTransform(FTransform::Identity);
            N.Vessel->SetLightingChannels(true,false,true);
            N.Vessel->SetCastShadow(false);
        }
        else UE_LOG(LogTemp,Error,TEXT("BIAN no lute at the curtain"));
        return;
    }
    const bool Tray=N.Service=="Tasting";
    const bool Fan=N.Service=="Soloist";
    if(!Tray && !Fan && N.Service!="Salute")return;
    USkeletalMeshComponent* Body=N.Body;
    UStaticMeshComponent* Held=Item(&H,Body,Tray?TEXT("SongService"):Fan?TEXT("SongFan"):TEXT("SongStem"));
    const FGrip L(*Body,false,Tray),R(*Body,true,Tray);
    if(!Held || L.Index==INDEX_NONE || R.Index==INDEX_NONE)
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN failed to set a place for %s"),*N.Type);
        return;
    }
    N.Vessel=Held;
    Held->SetCastShadow(false);
    Held->SetLightingChannels(true,false,true);
    // Updating an attachment in PeopleStep uses the preceding animation
    // frame. Follow the *displayed* pose, including URO interpolation.
    Body->RegisterOnBoneTransformsFinalizedDelegate(
        FOnBoneTransformsFinalizedMultiCast::FDelegate::CreateWeakLambda(Held,[Body,Held,L,R,Tray,Fan]()
        {
            const auto& Bones=Body->GetComponentSpaceTransforms();
            if(!Bones.IsValidIndex(L.Index) || !Bones.IsValidIndex(R.Index))return;
            const FVector Right=R.Pad(Bones);
            FVector P=Right;
            FRotator Aim=FRotator::ZeroRotator;
            if(Tray)
            {
                const FVector Left=L.Pad(Bones);
                P=(Left+Right)*.5+FVector(0.,0.,.87);
                Aim=(Left-Right).Rotation();
            }
            else if(Fan)
            {
                const FVector Up=Bones[R.Index].TransformVectorNoScale(R.Axis);
                Aim=FRotationMatrix::MakeFromZY(Up,FVector::YAxisVector).Rotator();
            }
            else
            {
                const FVector Up=Bones[R.Index].TransformVectorNoScale(R.Axis);
                Aim=FRotationMatrix::MakeFromZY(FMath::Lerp(FVector::UpVector,Up,.74),FVector::YAxisVector).Rotator();
            }
            Held->SetRelativeLocationAndRotation(P,Aim);
        }));
}

void Attend(const FVisitor& N,double Time,FVector& At,FRotator& Facing,FName& Pose,float& Rate)
{
    Pose=N.Service;
    if(N.bChamber){Rate=1.f;return;}
    Rate=.955f+.126f*float(FMath::Cos(1.82*N.Phase));
    if(Pose=="Soloist" || Pose=="Strings"){Rate=1.f;return;}
    if(Pose!="Tasting")return;
    const double Speed=105.+7.*FMath::Sin(N.Phase);
    const double Length=N.Path.Size();
    const double Cruise=Length/Speed;
    constexpr double Brake=.482;
    constexpr double Turn=1.219;
    const double Half=Cruise+Brake+Turn;
    const double Within=FMath::Fmod(Time,Half*2.);
    const bool Back=Within>=Half;
    const double T=Within-(Back?Half:0.);
    // Integrate a trapezoidal velocity. A small pair of steps finishes
    // the half-turn while the serving hand and the tray follow the torso.
    const double End=Cruise+Brake;
    const double Gap=FMath::Clamp(End-T,0.,Brake);
    const double D=T<Brake?.5*T*T/Brake:T<Cruise?T-.5*Brake:Cruise-.5*Gap*Gap/Brake;
    const double U=D/Cruise;
    At+=N.Path*(Back?1.-U:U);
    Facing.Yaw=N.Path.Rotation().Yaw+(Back?180.:0.)+180.*FMath::SmoothStep(End-.15,Half+.15,T)
              -180.*(1.-FMath::SmoothStep(-.15,Turn+.15,T+Turn));
    const double Scale=FMath::Clamp(FMath::Min(T,End-T)/Brake,.0,1.);
    Rate=float(Speed/FMath::Max(N.Motion->Nominal("Walk")*N.Size,54.)*(.55+.45*Scale));
}
}
