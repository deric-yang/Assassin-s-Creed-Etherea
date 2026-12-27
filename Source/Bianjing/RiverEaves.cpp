#include "RiverEaves.h"
#include "RiverBalcony.h"
#include "RiverRitual.h"
#include "RiverNight.h"
#include "RiverGaits.h"
#include "RiverLaneShow.h"
#include "RiverParade.h"
#include "RiverRetrieval.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverSound.h"
#include "RiverBanquet.h"
#include "RiverMotion.h"
#include "RiverVeil.h"
#include "RiverSteel.h"
#include "Camera/CameraTypes.h"
#include "Misc/FileHelper.h"
#include "GameFramework/Controller.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

ARiverEaves::ARiverEaves()
{
    PrimaryActorTick.bCanEverTick=true;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Eaves"));
}

void ARiverEaves::Open(ARiverRunner& Hero)
{
    Player=&Hero;
    if(!FFileHelper::LoadFileToArray(PortraitData,*(FPaths::ProjectContentDir()/TEXT("River/Data/Portraits.bin"))))
        UE_LOG(LogTemp,Warning,TEXT("BIAN No decorative sight distances. Using boom collision."));
    AddTickPrerequisiteActor(Player);
    Articles();
    Populate();
    Bazaar();
    MakeMirror();
    Chimes.Open(*this);
    Harvest.Open(*this);
    Spring.Open(*this);
    Verse.Open(*this);
    Journal.Open(*this);
    Primer.Open(*this);
    Listening.Open(*this);
    Recital.Open(*this);
    River::Night::Gather(*this);
    River::Gaits::Arrivals(*this);
    River::Banquet::Gather(*this);
}

void ARiverEaves::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Player)return;
    Age+=Dt;
    Spin+=Dt*(24.+13.*FMath::Sin(Age*1.326)+366.*WheelMotion);
    WheelMotion=FMath::Max(0.f,WheelMotion-Dt);
    if(Current()==ERiverVisit::Mirror)Reflect();
    PeopleStep(Dt);
    Chimes.Tick(*this,Dt);
    Harvest.Tick(*this,Dt);
    Primer.Tick(*this,Dt);
    Listening.Step(*this,Dt);
    Ritual();
    Fengle.Step(*this,Dt);
    Recital.Step(*this,Dt);
    Journal.Update(*this,Dt);
}

void ARiverEaves::Site(ERiverVisit Kind,const FString& Key,const FString& Name,const FString& Verb,
                     double X,double Y,double Z,double Angle,const FString& Line,int32 Who,double Range)
{
    Sites.Add({Kind,Key,Name,Verb,Line,FVector(X,Y,Z)*100.,Angle,Who,Range});
}

const FMeeting* ARiverEaves::Nearest() const
{
    if(!Player || Player->Mode!=ERunnerMove::Free || Journal.bMenu)return nullptr;
    const FVector Foot=Player->GetActorLocation()-FVector(0,0,Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
    const FMeeting* Picked=nullptr;
    double Best=10000.;
    for(const auto& S:Sites)
    {
        const double Gap=FVector::Dist2D(S.Mark,Foot);
        if(Gap>S.Reach || Gap>=Best || FMath::Abs(S.Mark.Z-Foot.Z)>55.)continue;
        if(Journal.Inactive(int32(&S-Sites.GetData())))continue;
        if(Gap>10.)
        {
            FCollisionQueryParams Test(SCENE_QUERY_STAT(EavesWay),false,Player);
            Test.AddIgnoredActor(this);
            const FVector Up(0,0,74.);
            if(GetWorld()->LineTraceTestByChannel(Foot+Up,S.Mark+Up,ECC_Pawn,Test))continue;
        }
        Picked=&S;Best=Gap;
    }
    // A witness and a drum can share an approach on the silk market.
    // The witness's conversation mark is where the guest stands, not the
    // face the player is aiming at. Resolve once for the hint and use key.
    if(Picked && Picked->Work==ERiverVisit::Rumour && People.IsValidIndex(Picked->Person)
        && Player->Fair && Player->Fair->Spot(*Player)==ELaneGame::Dance)
    {
        const FVector Aim=Player->GetControlRotation().Vector().GetSafeNormal2D();
        const FVector Face=(People[Picked->Person].At-Foot).GetSafeNormal2D();
        const FVector Drum=(FRiverLion::Drum-Foot).GetSafeNormal2D();
        if((Aim|Drum)>.72 && (Aim|Drum)>(Aim|Face)+.05)return nullptr;
    }
    return Picked;
}

FString ARiverEaves::Prompt() const
{
    const auto* S=Nearest();
    return S?TEXT("E　")+S->Call:FString();
}

bool ARiverEaves::Visit()
{
    const auto* S=Nearest();
    if(!S)return false;
    if(Player->Steel.IsValid() && Player->Steel->IsBusy())return false;
    if(Player->Steel.IsValid())Player->Steel->Cancel();
    Selected=int32(S-Sites.GetData());
    Focal=S->Person;
    Entry=Player->GetActorLocation();
    Approach=Player->GetActorRotation();
    Highlight=0;Act=0.f;Exit=-1.f;Growth=0.f;Start=-99.f;
    TableApproach=0.f;IncenseSide=0.f;InspectDetail=0;
    Aside.Reset();
    FVector Footing=S->Mark;
    // The mark is the approach, the last pace sets the knee a hand's
    // breadth from the joinery. Collision remains enabled throughout.
    if(S->Work==ERiverVisit::Parcel)
        if(const auto* C=Journal.Here(Selected))
        {
            Footing=C->Origin-FRotator(0.,C->Facing,0.).Vector()*(C->bChest?71.5:60.);
            // The bamboo at the bell house stands immediately south
            // of the box. Take a half-step around the cluster.
            if(C->Key==TEXT("Mallard"))Footing+=FVector(-5.6,-29.5,.0);
        }
    Player->BeginMove(ERunnerMove::Courtyard,3600.f,Footing+FVector(0,0,
        Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()+2.15));
    Player->NoteTime=0;
    if(S->Work==ERiverVisit::Tutor)Tutor.Enter();
    ++Visits;
    Reply();
    Journal.Begin(*this);
    if(Player->Sound)Player->Sound->Cue(S->Work==ERiverVisit::Overlook?"Survey":"Rustle");
    return true;
}
void ARiverEaves::NewQuestions()
{
    if(Exit>=0.f || Current()!=ERiverVisit::Tutor || !Tutor.ChangeSubject())return;
    Reply();
    if(Player->Sound)Player->Sound->Cue("Rustle");
}
bool ARiverEaves::TurnNote(int32 Direction)
{
    if(Exit>=0.f || Current()!=ERiverVisit::Tutor || !Tutor.Browse(Direction))return false;
    if(Player->Sound)Player->Sound->Cue("Rustle");
    return true;
}
void ARiverEaves::Step(int32 Delta)
{
    if(Exit<0.f && Choices.Num() && !Tutor.Page())
        Highlight=(Highlight+Choices.Num()+Delta)%Choices.Num();
}
void ARiverEaves::Pick(){if(!Fengle.AnswerDrum(*this))Select(Highlight);}
void ARiverEaves::Depart()
{
    if(!Sites.IsValidIndex(Selected) || Exit>=0.f)return;
    Fengle.Stop(*this);
    Journal.Finish(*this);
    Exit=Player->MoveTime;
    // A high view of the kite can be more than 20 m from the shoulder.
    // Give it time to return, without slowing a normal conversation.
    const float Height=Spring.Kind==FRiverSpring::Kite?
        FMath::SmoothStep(142.f,1488.f,Spring.FloatHeight):0.f;
    float Return=2.86f;
    if(Current()==ERiverVisit::Overlook)
    {
        const auto& S=Sites[Selected];
        const bool Feast=S.Tag==TEXT("LanternSea");
        if(Feast || S.Tag==TEXT("Gilded"))
        {
            const double Sweep=FMath::UnwindDegrees(S.Face-Player->InitialAim.Yaw);
            Return=float(River::Balcony::Back(Feast,Exit,Sweep,Player->InitialAim.Pitch));
        }
    }
    Player->MoveDuration=Exit+(Current()==ERiverVisit::Overlook?Return:Current()==ERiverVisit::Wells?2.512f:.84f+3.63f*Height);
    if((Current()==ERiverVisit::Talk || Current()==ERiverVisit::Scribe) && People.IsValidIndex(Focal) &&
       People[Focal].Motion && People[Focal].Motion->Greeting.X!=0.)Player->MoveDuration=Exit+1.08f;
    if(Current()==ERiverVisit::Quill)Player->MoveDuration=Exit+Verse.Back();
    if(Current()==ERiverVisit::Rumour)Journal.Fade(*this);
}
void ARiverEaves::Release()
{
    if(Tutor.IsOpen())Tutor.Leave();
    if(Current()==ERiverVisit::Mirror && Player->Veil)Player->Veil->Paint(Costume);
    Fengle.Close();
    Chimes.Close();
    Harvest.Close(*this);
    Spring.Close();
    if(Current()==ERiverVisit::Quill)Verse.Close();
    CloseLens();
    if(Current()==ERiverVisit::Trace)
        if(const auto* T=Journal.AtTrace(Selected))T->Trace.TurnToken(0.,0.f);
    Journal.Leave(*this);
    Selected=Focal=INDEX_NONE;
    Speech.Reset();Choices.Reset();Headline.Reset();Aside.Reset();
    Exit=-1;Act=0;Highlight=0;
    if(Sticks)Sticks->SetVisibility(false);
    if(Crane)Crane->SetVisibility(false);
    if(InkPad)InkPad->SetVisibility(false);
    if(Cup)Cup->SetVisibility(false);
    if(Sash)Sash->SetVisibility(false);
    if(Strip)Strip->SetVisibility(false);
}
float ARiverEaves::Blend()const
{
    if(!Player || !Sites.IsValidIndex(Selected))return 0.f;
    const bool Top=Current()==ERiverVisit::Overlook;
    const float Up=FMath::SmoothStep(.03f,Top?2.54f:1.01f,Exit>=0.f?Exit:Act);
    const float Back=Journal.Parting.bOpen?Exit+.501f:Player->MoveDuration;
    return Exit<0.f ? Up : Up*(1.f-FMath::SmoothStep(Exit,Back,Act));
}

void ARiverEaves::ActStep(float Dt)
{
    if(!Sites.IsValidIndex(Selected)){Player->EndMove(true);return;}
    Act=Player->MoveTime;
    if(Journal.Parting.bOpen)Journal.Reveal(*this);
    const auto& Spot=Sites[Selected];
    if(Spot.Work==ERiverVisit::Trace)
    {
        if(const auto* T=Journal.AtTrace(Selected))
        {
            const double InspectFor=InspectDetail?double((Exit<0.f?Act:Exit)-TraceAt):0.;
            T->Trace.TurnToken(InspectFor,Blend());
        }
    }
    if(Spot.Work==ERiverVisit::Spice || Spot.Work==ERiverVisit::Scriptorium)
    {
        // Approach the table once, then slide rather than jumping
        // between the two objects if the visitor switches answers.
        if(InspectDetail && Exit<0.f)
        {
            const float Side=InspectDetail==2?1.f:0.f;
            IncenseSide=TableApproach<=0.f?Side:FMath::FInterpConstantTo(IncenseSide,Side,Dt,.94f);
            TableApproach=FMath::Min(1.f,TableApproach+Dt*.887f);
        }
    }
    if(Spot.Work==ERiverVisit::Bowl && Exit<0.f)
    {
        // Keep the tea maker in shot when she speaks. A second question
        // can interrupt the sip without jumping to the other camera.
        const float Taste=(InspectDetail==1 && Act-Start<2.12f)?1.f:0.f;
        TableApproach=FMath::FInterpConstantTo(TableApproach,Taste,Dt,1.18f);
    }
    const float T=FMath::SmoothStep(0.f,.74f,FMath::Min(Act,Exit<0?Act:Exit));
    if(Act<.95f)
    {
        FRotator Look(0.,Spot.Face,0.);
        if(Spot.Work==ERiverVisit::Parcel)
            if(const auto* C=Journal.Here(Selected))Look.Yaw=(C->Origin-Player->Destination).Rotation().Yaw;
        const FVector Next=FMath::Lerp(Entry,Player->Destination,double(T));
        FHitResult Hit;
        Player->SetActorLocationAndRotation(Next,FQuat::Slerp(Approach.Quaternion(),Look.Quaternion(),T),true,&Hit);
        if(Hit.bBlockingHit && FVector::Dist2D(Next,Player->GetActorLocation())>18.)
        {
            Player->EndMove(true);Player->SetNote(TEXT("绕到跟前再试。"),2.f);return;
        }
    }
    // Sample the devices once, before the actor solves its hands this
    // frame. Contact sockets and render meshes must see the same phase.
    if(Spot.Work==ERiverVisit::Outing)Spring.Tick(*this,Dt);
    if(Spot.Work==ERiverVisit::Cabinet)Primer.Tick(*this,Dt);
    if(Spot.Work==ERiverVisit::Quill)Verse.Tick(*this);
    if(Exit<0.f && Act>.94f)Visited.Add(Spot.Tag);
    if(Spot.Work==ERiverVisit::Mirror && Player->Veil && Start>=0.f && Act-Start>.51f)
        Player->Veil->Paint(Costume);
    if(Spot.Work==ERiverVisit::Overlook)
    {
        // While the vista has the full screen, bring the follow camera
        // around as well. Backing out early keeps the turn already made.
        if(Exit<0.f && Act>2.54f && Player->GetController())
        {
            const double U=FMath::SmoothStep(2.54,7.63,double(Act));
            FRotator Return=Player->InitialAim;
            Return.Yaw+=FMath::UnwindDegrees(Spot.Face-Return.Yaw)*U;
            Return.Pitch=FMath::Lerp(Return.Pitch,-12.,U);
            Player->GetController()->SetControlRotation(Return.GetNormalized());
        }
        const bool School=Spot.Tag==TEXT("Reading");
        const bool North=Spot.Tag==TEXT("Windpost");
        const bool South=Spot.Tag==TEXT("Heronpost");
        const bool East=Spot.Tag==TEXT("Gilded");
        const bool Feast=Spot.Tag==TEXT("LanternSea");
        bool& Seen=East?bGilded:Feast?bFeast:North?bUpstream:South?bFisheries:School?bBench:bWillow;
        if(Act>2.71f && Exit<0.f && !Seen)
        {
            Seen=true;
            if(Player->Sound)Player->Sound->Cue("ShrineBell");
            Speech=East?TEXT("织灯街的高铺、灯楼和绮霞台，已收入图中。"):
                Feast?TEXT("丰乐楼、琉璃坊和两岸的水榭，已收入图中。"):
                North?TEXT("北郭的水车、麦畦和草舍，已收入图中。"):
                South?TEXT("芦湾的渔棚、晒场和汀洲，已收入图中。"):
                School?TEXT("书院的楼阁、石阶与西廊，已收入图中。"):TEXT("西岸的柳阴、茶楼与纸马街，已收入图中。");
        }
        if(Act>((East || Feast)?River::Balcony::End:8.74))Depart();
    }
    Growth=FMath::Max(0.f,Growth-Dt);
}

void ARiverEaves::Hands(URiverMotion& M,float Dt)
{
    if(!Sites.IsValidIndex(Selected)){M.Pose("Rest",Dt);return;}
    using V=ERiverVisit;
    const auto Work=Current();
    const float B=Blend();
    const float T=Act-Start;
    const bool IsLot=Work==V::Lot || Work==V::Divination;
    const bool Prayer=Work==V::Prayer || Work==V::Incense;
    // Walking into place takes a snapshot of the last planted pose when
    // we stop. Let the hands begin after that handoff so they are not
    // corrected twice on the first idle frame.
    const bool StepIn=FVector::Dist2D(Entry,Player->Destination)>37.;
    const bool Moving=StepIn && Act<.577f;
    const float Reach=FMath::SmoothStep(StepIn?.587f:.48f,StepIn?1.102f:.99f,Act)*B;
    // Finish the last pace with the left foot forward for the one-knee
    // search. Crossing both boots during the blend would skate on stone.
    const bool Stooping=Work==V::Secret || Work==V::Parcel;
    if(Moving && Stooping)M.Pose("Walk",Dt,1.f,.14f,.354f+.926f*Act);
    else if(Moving)M.Pose("Walk",Dt,FMath::Clamp(float(FVector::Dist2D(Entry,Player->Destination))*.0087f,.54f,1.42f),.12f);
    else if(Stooping)
    {
        const double Kneel=FMath::SmoothStep(.67,1.62,double(Act))*(Exit<0.f?1.:1.-FMath::SmoothStep(.0,.76,double(Act-Exit)));
        M.Pose("Gather",Dt,0.f,.227f,float(.301*Kneel));
    }
    else M.Pose("Rest",Dt,.87f,.24f);
    const auto& Place=Sites[Selected];
    const FVector Towards=FRotator(0,Place.Face,0).Vector();
    FVector Target=Place.Mark+Towards*208.+FVector(0,0,151.);
    if(People.IsValidIndex(Focal))Target=People[Focal].At+FVector(0,0,155.);
    if(Work==V::Wells)Target=FMath::Lerp(Target,FRiverListening::Centre(Listening.Sheet),
        FMath::SmoothStep(.461,2.681,double(Act)));
    if(Work==V::Cabinet)Target=FRiverPrimer::Pivot()+FVector(90.,.0,167.);
    if(Work==V::Imprint)Target=FRiverPrimer::Frame()+FVector(.0,-9.,184.);
    if(Work==V::Mirror)Target=FVector(8873,-520,133);
    const FTransform L=Player->GetMesh()->GetComponentTransform();
    if(Work==V::Harp)Target.Z+=148.;
    if(Work==V::Secret)Target=River::Ritual::FLotus::Centre()+FVector(0.,-304.,0.);
    if(Work==V::Parcel)if(const auto* Chest=Journal.Here(Selected))Target=Chest->Origin+FVector(0,0,38.);
    if(Work==V::Trace)if(const auto* Situated=Journal.AtTrace(Selected))
        Target=Situated->Trace.Origin+Situated->Trace.Yaw.RotateVector(Situated->Detail().Focus);
    if(Work==V::Prayer)Target=River::Ritual::Tie;
    if(Work==V::Bell)Target=River::Ritual::FBell(Age-Chime,bLoud).Rope;
    if(Work==V::Incense || IsLot || Work==V::Ink || Work==V::Scribe)Target.Z-=45.;
    if(Work==V::Quill)Target=Place.Mark+Towards*138.+FVector(.0,.0,86.);
    if(Work==V::Music)Target=Place.Mark+Towards*54.+FVector(0,0,107.);
    if(Work==V::Lantern)Target=Place.Mark+Towards*120.+FVector(0,0,157.);
    const bool Winch=Work==V::Irrigate || Work==V::Fishery;
    if(Winch)Target=Place.Mark+Towards*123.+FVector(0.,0.,69.);
    if(Work==V::Outing)
    {
        const double Aim=Spring.Kind==FRiverSpring::Kite?FMath::Min(376.,112.+Spring.FloatHeight*.26):109.;
        M.Look(Place.Mark+Towards*153.+FVector(0.,0.,Aim),B*.781f,Dt);
        Spring.Hands(*this,M,Reach);return;
    }
    M.Look(Target,B*.78f,Dt);
    if(Work==V::Cabinet){Primer.Touch(*this,M,Reach);return;}
    if(Winch){Harvest.Hands(*this,M,Reach);return;}
    if(Work==V::Music){Chimes.Hands(*this,M,Reach);return;}
    if(Work==V::Mirror && T<1.43f)
    {
        const float A=FMath::SmoothStep(.0f,.49f,T)*(1.f-FMath::SmoothStep(.87f,1.43f,T));
        // Measure the dot in the reference head's third UV channel. Move
        // the right index to the skin, supporting the wrist from below.
        const auto* Skin=Player->GetMesh();
        const auto& Rig=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FTransform Face=Rig.GetBoneAbsoluteTransform(Skin->GetBoneIndex("head")).Inverse()*
            Skin->GetSocketTransform("head",RTS_Component);
        const double Brush=FMath::SmoothStep(.48,.88,double(T));
        const FVector Point=Face.TransformPosition(Costume==2?FVector(-2.29-3.28*Brush,8.14,170.02):
            FVector(-.27,8.78,173.81));
        const FQuat Q=FRotationMatrix::MakeFromXZ(FVector(-.59,.47,-.82),FVector(-1.,.55,.18)).ToQuat();
        const FVector Pad(-15.48,2.23,-.15);
        M.Hands[1].Lead(Point-Q.RotateVector(Pad),FVector(-.85,.23,-1.),Q,B*A,true,Pad);
    }
    else if(Work==V::Prayer)
    {
        // Raise the actual knot to the low fork before releasing the two
        // tails. The bough location also drives the attached, windborne mesh.
        const double Since=bRed?Age-TieAt:-1.;
        const double PullPaired=FMath::SmoothStep(.02,.71,Since);
        const double AtBranch=PullPaired*(1.-FMath::SmoothStep(1.06,1.78,Since));
        const double Part=FMath::SmoothStep(.81,1.26,Since);
        const double Twist=FMath::SmoothStep(.39,.82,Since)*(1.-FMath::SmoothStep(.9,1.38,Since));
        const FVector Pin=FMath::Lerp(FVector(.0,30.,129.+FMath::Sin(Act*2.4)*.78),
            L.InverseTransformPosition(River::Ritual::Tie),AtBranch);
        const double Open=3.1+Part*7.2;
        for(int I:{0,1})
        {
            const double Side=I?-1.:1.;
            M.Hands[I].Cradle(I,Pin+FVector(Side*Open,Side*Twist*2.5-3.47*Part,Side*Twist*1.56),
                FRiverContact::BowlPad(I),Reach*float(1.-FMath::SmoothStep(1.29,1.94,Since)),.7+.54*AtBranch,.12,.21);
        }
        if(Sash)
        {
            Sash->SetVisibility(Reach>.51f && Since<.84);
            Sash->SetWorldTransform(FTransform(L.GetRotation()*FQuat(FVector::UpVector,.29*Twist),
                L.TransformPosition(Pin),FVector(FMath::SmoothStep(.51f,.93f,Reach))));
        }
    }
    else if(Prayer || IsLot || Work==V::Quill || Work==V::Scribe || Work==V::Ink || Work==V::Seal || Work==V::Bowl)
    {
        const float Raise=Work==V::Bowl?T-.496f:T;
        const double Lift=(Work==V::Bowl && InspectDetail!=1)?0.:
            FMath::SmoothStep(.0f,.54f,Raise)*(1.f-FMath::SmoothStep(.74f,1.66f,Raise));
        const double Shake=IsLot?FMath::Sin(T*27.)*Lift:0.;
        const FVector Pin(0,30.+(IsLot?0.:Work==V::Bowl?-7.*Lift:Lift*10.),
            (Prayer?133.:IsLot?117.:Work==V::Bowl?122.:110.)+Lift*(Prayer?14.:Work==V::Bowl?24.:13.)+5.*Shake+FMath::Sin(Act*2.4)*.78);
        const double Hollow=IsLot?5.4:Prayer?2.1:Work==V::Bowl?6.7:10.;
        for(int I:{0,1})
            M.Hands[I].Cradle(I,Pin+FVector(I?-Hollow:Hollow,0.,I?-1.:1.),
                  FRiverContact::BowlPad(I),Reach,Prayer?.8:.19,.18,.22);
        auto* Piece=IsLot?Crane.Get():Prayer?Sticks.Get():Work==V::Bowl?Cup.Get():InkPad.Get();
        if(Piece)
        {
            Piece->SetVisibility(Reach>.51f);
            Piece->SetWorldTransform(FTransform(L.GetRotation()*FQuat(FVector::ForwardVector,.11*Shake-Lift*(Work==V::Bowl?.52:.11)),
                L.TransformPosition(Pin),FVector(FMath::SmoothStep(.51f,.93f,Reach))));
            if(IsLot && Strip)
            {
                const double Free=FMath::SmoothStep(.67,1.23,double(T));
                Strip->SetVisibility(T>.69f && Start>0.f && Reach>.51f);
                Strip->SetWorldTransform(FTransform(L.GetRotation()*FQuat(FVector::ForwardVector,-.12*Free),
                    L.TransformPosition(Pin+FVector(2.,1.,14.+21.*Free)),FVector(Free)));
            }
        }
    }
    else if(Work==V::Bell || Stooping || Work==V::Harp || Work==V::Spinner)
    {
        const float A=FMath::SmoothStep(.0f,.59f,T)*(1.f-FMath::SmoothStep(.87f,1.56f,T));
        if(Work==V::Bell)
        {
            const River::Ritual::FBell Arc(Age-Chime,bLoud);
            const float Grip=Reach*(Start<0.f?1.f:1.f-FMath::SmoothStep(.47f,.89f,T));
            for(int I:{0,1})M.Hands[I].Cradle(I,L.InverseTransformPosition(Arc.Grip(I))+FVector(I?-1.94:1.94,0.,0.),
                FRiverContact::BowlPad(I),Grip,.47,.09,.16);
        }
        else if(Stooping)
        {
            // Keep the sleeves by the knees, clear of the copper drawer.
            const float Crouch=FMath::SmoothStep(.69f,1.43f,Act)*B;
            if(Work==V::Parcel)
            {
                if(const auto* Case=Journal.Here(Selected))RiverFind::FHandling(*Case,*this).Arms(M,L,Crouch);
            }
            else
            {
                M.Hands[0].Cradle(0,FVector(23.,27.,61.),FRiverContact::BowlPad(0),Crouch,-.61,.09,-.23);
                // Follow the boss from the right edge of the petal towards
                // the centre. Let go as the latch takes over and clear the
                // drawer before it reaches the visitor's sleeve.
                const bool Freed=Seal>=2 && Unseal>=0.f;
                // Eaves ticks after Player. Use the same instant as the
                // copper rail, which will advance later in this frame.
                const double Time=Freed?Age+Dt-Unseal:T;
                const double Grip=FMath::SmoothStep(.014,.303,Time)*(1.-FMath::SmoothStep(.553,.886,Time));
                const River::Ritual::FLotus Lock(Freed?FMath::Min(Time,.56):0.);
                const FVector Pin=L.InverseTransformPosition(Lock.Pin());
                const double Tap=Freed?0.:2.6*FMath::Square(FMath::Sin(Time*17.));
                const FVector Touch=Pin+FVector(-.21,-.039-Tap,.11);
                const FVector Rest(-15.,32.,54.);
                const double Ahead=FMath::SmoothStep(.0,.29,Time)*(1.-FMath::SmoothStep(.61,.989,Time));
                M.Hands[1].Cradle(1,FMath::Lerp(Rest,Touch,Grip),FVector(-15.48,2.23,-.15),
                    Crouch,-.74-.62*Ahead,.4,-.29);
                M.Hands[1].LeanIn=float(Ahead*Crouch);
            }
        }
        else M.Hands[1].Cradle(1,FVector(-10.,46.,143.),FRiverContact::BowlPad(1),A*Reach,.37);
    }
}
