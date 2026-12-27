#include "RiverEaves.h"
#include "RiverBalcony.h"
#include "RiverRetrieval.h"
#include "RiverMode.h"
#include "RiverRitual.h"
#include "RiverAssets.h"
#include "RiverDistrict.h"
#include "Camera/CameraTypes.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Engine/World.h"
#include "GameFramework/SpringArmComponent.h"

namespace
{
    const FVector Centre(8873.5,-517.82,133.84);
    const FVector MirrorNormal=FVector(0.,.985,.171).GetSafeNormal();
    const FVector Across(1.,0.,0.);
    const FVector Vertical=FVector::CrossProduct(Across,MirrorNormal);
    const FVector Shoulder=Centre+FVector(24.,85.,6.);
}
void ARiverEaves::MakeMirror()
{
    if(!FApp::CanEverRender())return;
    auto* Material=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_BronzeGlass"));
    if(!Material)return;
    // Reflect the eye across the plane, not the character around its
    // centre. The oblique projection is baked into a subdivided metal disk.
    const auto Virtual=Shoulder-MirrorNormal*(2.*FVector::DotProduct(Shoulder-Centre,MirrorNormal));
    const auto Look=(Centre-Virtual).Rotation().Quaternion();
    constexpr double Half=20.;
    const double Tan=FMath::Tan(FMath::DegreesToRadians(Half));
    TArray<FVector> P,N;
    TArray<FVector2D> UV;
    TArray<int32> Tri;
    TArray<FProcMeshTangent> Basis;
    TArray<FColor> White;
    constexpr int32 Rays=92,Rows=13;
    auto Push=[&](FVector V){
        const FVector Ray=Look.UnrotateVector(V-Virtual);
        P.Add(V);N.Add(MirrorNormal);
        UV.Add({.5+Ray.Y/(2.*Tan*Ray.X),.5-Ray.Z/(2.*Tan*Ray.X)});
    };
    Push(Centre);
    for(int Y=0;Y<Rows;++Y)for(int X=0;X<Rays;++X)
    {
        const double T=2.*UE_DOUBLE_PI*X/Rays;
        Push(Centre+(Across*FMath::Cos(T)+Vertical*FMath::Sin(T))*(26.56*(Y+1.)/Rows));
        const int A=1+Y*Rays+X,B=1+Y*Rays+(X+1)%Rays;
        if(!Y)Tri.Append({0,A,B});
        else Tri.Append({A-Rays,A,B,A-Rays,B,B-Rays});
    }
    Silver=River::Movable<UProceduralMeshComponent>(this,RootComponent);
    Silver->SetCastShadow(false);
    Silver->CreateMeshSection(0,P,Tri,N,UV,White,Basis,false);
    Silver->SetVisibility(false);
    Glass=NewObject<UTextureRenderTarget2D>(this);
    Glass->ClearColor=FLinearColor(0,0,0,1);
    Glass->InitCustomFormat(640,640,PF_FloatRGBA,true);
    Glass->UpdateResourceImmediate(true);
    auto* Silvering=UMaterialInstanceDynamic::Create(Material,this);
    Silvering->SetTextureParameterValue(TEXT("Face"),Glass);
    Silver->SetMaterial(0,Silvering);
    Eye=NewObject<USceneCaptureComponent2D>(this);
    AddInstanceComponent(Eye);
    Eye->SetupAttachment(RootComponent);
    Eye->FOVAngle=float(Half*2.);
    Eye->bCaptureEveryFrame=false;
    Eye->bCaptureOnMovement=false;
    Eye->PrimitiveRenderMode=ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
    Eye->CaptureSource=SCS_SceneColorHDR;
    Eye->ShowFlags.SetMotionBlur(false);
    Eye->ShowFlags.SetAtmosphere(false);
    Eye->ShowFlags.SetFog(false);
    Eye->ShowFlags.SetVolumetricFog(false);
    Eye->ShowFlags.SetBloom(false);
    Eye->ShowFlags.SetDynamicShadows(false);
    Eye->TextureTarget=Glass;
    Eye->RegisterComponent();
    Eye->SetWorldLocationAndRotation(Virtual,Look);
    Fill=NewObject<UPointLightComponent>(this);
    AddInstanceComponent(Fill);
    Fill->SetupAttachment(RootComponent);
    Fill->SetMobility(EComponentMobility::Movable);
    Fill->SetVisibility(false);
    Fill->SetCastShadows(false);
    Fill->SetLightColor(FLinearColor(1.f,.805f,.635f));
    Fill->SetAttenuationRadius(195.);
    Fill->SetIntensity(89.f);
    Fill->RegisterComponent();

    // Bounce a little window light into the eyes without bleaching the
    // ink-black door or the wall immediately behind the subject.
    Window=NewObject<UPointLightComponent>(this);
    AddInstanceComponent(Window);
    Window->SetupAttachment(RootComponent);
    Window->SetMobility(EComponentMobility::Movable);
    Window->SetVisibility(false);
    Window->SetCastShadows(false);
    Window->SetLightingChannels(false,false,true);
    Window->SetLightColor(FLinearColor(1.f,.871f,.73f));
    Window->SetAttenuationRadius(261.f);
    Window->SetIntensityUnits(ELightUnits::Candelas);
    Window->SetSourceRadius(46.f);
    Window->SetVolumetricScatteringIntensity(0.f);
    Window->SetIndirectLightingIntensity(0.f);
    Window->SetIntensity(0.f);
    Window->RegisterComponent();
    Fill->SetWorldLocation(Centre+FVector(-7.,39.,43.));
}

void ARiverEaves::Reflect()
{
    if(!Eye || !Glass)return;
    if(!Silver->IsVisible())
    {
        Silver->SetVisibility(true);
        Fill->SetVisibility(true);
        Eye->ClearShowOnlyComponents();
        Eye->ShowOnlyActorComponents(Player,true);
        CaptureAt=0.f;
    }
    if(Age+1.e-5f<CaptureAt)return;
    Eye->CaptureScene();++Reflections;
    CaptureAt=Age+1.f/31.f;
}
void ARiverEaves::CloseLens()
{
    if(Silver)Silver->SetVisibility(false);
    if(Fill)Fill->SetVisibility(false);
    if(Window)Window->SetVisibility(false);
}

namespace
{
    // The movement hulls need to be forgiving at a shop front. Those
    // forgiving hulls leave the lens behind lanterns, screens and posts.
    // Tools/portrait_room.py samples the visual meshes at every place a
    // speaker can move to. Look up by position, never by character name.
    struct FPortraitRoom
    {
        static constexpr int32 Width=180,Height=41,Stride=16+Width*Height;
        FVector Origin=FVector::ZeroVector;
        const uint8* Depth=nullptr;

        FPortraitRoom(const TArray<uint8>& Data,const FVector& Foot)
        {
            if(Data.Num()<12 || (Data.Num()-12)%Stride)return;
            int32 Header[3];
            FMemory::Memcpy(Header,Data.GetData(),12);
            if(Header[0]!=0x31524f50 || Header[1]!=(Width+(Height<<16)) || Header[2]!=(Data.Num()-12)/Stride)return;
            for(int32 K=12;K<Data.Num();K+=Stride)
            {
                int32 Anchor[4];
                FMemory::Memcpy(Anchor,Data.GetData()+K,16);
                const FVector Point(Anchor[0],Anchor[1],Anchor[2]);
                if(!Point.Equals(Foot,1.))continue;
                Depth=Data.GetData()+K+16;
                Origin=Point+FVector(0.,0.,Anchor[3]);
                return;
            }
        }

        double Distance(double Bearing,double Elevation)const
        {
            if(!Depth)return 780.;
            const double X=FRotator::ClampAxis(Bearing)*.5;
            const double Y=FMath::Clamp((Elevation+24.)*.5,0.,double(Height-1));
            const int32 I=FMath::FloorToInt(X),J=FMath::Min(FMath::FloorToInt(Y),Height-2);
            auto Read=[&](int32 Row)
            {
                const uint8* Line=Depth+Row*Width;
                return FMath::Lerp(double(Line[I%Width]),double(Line[(I+1)%Width]),X-I)*3.;
            };
            return FMath::Lerp(Read(J),Read(J+1),Y-J);
        }

        bool OtherSide(double Facing)const
        {
            const double Right=Distance(Facing+166.,8.);
            // Pick a shoulder for the stop, not the current mouse angle.
            return Right<350. && Distance(Facing+194.,8.)>Right+36.;
        }

        FVector Clear(const FVector& Point)const
        {
            const FVector View=Point-Origin;
            if(!Depth || View.IsNearlyZero())return Point;
            const FRotator Heading=View.Rotation();
            const double Space=FMath::Max(186.,Distance(Heading.Yaw,Heading.Pitch));
            return Origin+View.GetClampedToMaxSize(Space);
        }
    };
}

// Leave a visible lane between the hood (including the raised pommel) and
// the person ahead. The player's controller, facing and walk axes stay put.
void ARiverEaves::FrameApproach(FMinimalViewInfo& Out,float Dt)
{
    if(!Player || !Player->Boom)return;
    const bool Speaking=Player->Mode==ERunnerMove::Courtyard;
    if(Speaking && (!Sites.IsValidIndex(Selected) || Blend()>=1.f))return;
    const FMeeting* Meeting=Speaking?&Sites[Selected]:Nearest();
    if(!Meeting || !(Meeting->Portrait() || Meeting->Work==ERiverVisit::Tutor) ||
       !People.IsValidIndex(Meeting->Person))return;
    const FVisitor& Speaker=People[Meeting->Person];
    const FVector Pivot=Player->GetActorLocation()+Player->Boom->TargetOffset;
    const FVector Aim=FRotator(0.,Out.Rotation.Yaw,0.).Vector();
    const FVector Side=FVector::CrossProduct(FVector::UpVector,Aim);
    const FVector BaseEye=Out.Location;
    const double Back=(Pivot-BaseEye)|Aim;
    const FVector Delta=Speaker.At-Pivot;
    const double Ahead=Delta|Aim;
    if(Speaker.Missing || Back<0. || Ahead<32.)return;
    const double Face=FMath::SmoothStep(.67,.963,Ahead/Delta.Size2D())*FMath::SmoothStep(32.,83.,Ahead);
    const double Near=1.-FMath::SmoothStep(.42,1.,FVector::Dist2D(Pivot,Meeting->Mark)/FMath::Max(Meeting->Reach,1.));
    const double Tilt=1.-FMath::SmoothStep(18.,43.,FMath::Abs(FRotator::NormalizeAxis(Out.Rotation.Pitch)));
    if(Face*Near*Tilt<.001)return;

    // Let players run past a conversation without a distracting camera pull.
    // Wait for the runner to slow down. Start afresh after a teleport or cut.
    const int32 Id=int32(Meeting-Sites.GetData());
    const double Speed=Player->GetVelocity().Size2D();
    const bool Continuous=GFrameCounter<=ShoulderFrame+1 && Id==ShoulderSite;
    const bool Tracking=Continuous && ShoulderRest>.05 && GFrameCounter!=ShoulderFrame;
    if(!Continuous)ShoulderRest=0.;
    if(GFrameCounter!=ShoulderFrame)
    {
        const double Settle=Speaking?1.:1.-FMath::SmoothStep(72.,313.,Speed);
        ShoulderRest=FMath::FInterpTo(ShoulderRest,Settle,double(Dt),Speaking?10.:9.);
    }
    ShoulderFrame=GFrameCounter;ShoulderSite=Id;
    const double Weight=Face*Near*Tilt*ShoulderRest;
    if(Weight<.001)return;

    const FPortraitRoom Room(PortraitData,Speaker.At);
    const bool Left=Room.OtherSide(Meeting->Face);
    // The last step to a mark is not always straight. The arm can
    // have kept the old controller bearing, putting the returning
    // sword on top of the face. Intersect the line from the lens to
    // the speaker with the lateral plane through the hero.
    const double Ratio=Back/Ahead;
    const double Correction=FMath::Clamp((Delta|Side)*Ratio,-71.,71.);
    const double Margin=FMath::Clamp((Left?-39.:42.)*(1.+Ratio),-119.,128.)-Correction;
    const double Slide=FMath::Clamp(Margin-((BaseEye-Pivot)|Side),-228.,164.);
    FVector Final=BaseEye+Side*Slide+FVector::UpVector*18.;
    if(Room.Depth)Final=Room.Clear(Final);
    FVector Shift=(Final-BaseEye)*Weight;

    FCollisionQueryParams Test(SCENE_QUERY_STAT(ConversationShoulder),false,Player);
    const auto Ball=FCollisionShape::MakeSphere(Player->Boom->ProbeSize*.84f);
    auto Sweep=[&](FHitResult& Hit,const FVector& A,const FVector& B)
    {
        return GetWorld()->SweepSingleByChannel(Hit,A,B,FQuat::Identity,ECC_Camera,Ball,Test);
    };
    FHitResult Hit;
    if(Sweep(Hit,BaseEye,BaseEye+Shift))
    {
        if(Hit.bStartPenetrating)Shift=FVector::ZeroVector;
        else
        {
            const FVector Safe=Hit.Location-BaseEye;
            // Leave a centimetre between the camera probe and the wall.
            // Recasting exactly tangent to it can alternate between a
            // clear slide and a hit at the start of the same slide.
            Shift=Safe+FVector::VectorPlaneProject(Shift-Safe,Hit.Normal)+Hit.Normal*1.25;
            if(Sweep(Hit,BaseEye,BaseEye+Shift))Shift=Safe;
        }
    }
    if(Sweep(Hit,Pivot,BaseEye+Shift))
    {
        if(Hit.bStartPenetrating || Hit.Time<.17f)Shift=FVector::ZeroVector;
        else Shift=Hit.Location-BaseEye+(Pivot-Hit.Location).GetSafeNormal()*1.25;
    }
    FVector Point=BaseEye+Out.Rotation.Vector()*FMath::Clamp(Back+Ahead+39.,160.,680.);
    Out.Location=BaseEye+Shift;
    // The boom can spring out by a metre as the first step clears
    // a post. Ease that retreat and its focal point together, but
    // respond immediately to a new obstacle or to a player turning.
    if(Tracking && Dt>0.f && (Speaking || Speed<72.))
    {
        const double Step=460.*Dt;
        const double Travel=FVector::Dist(ShoulderEye,Out.Location);
        if(Travel>Step && Travel<490.)
        {
            const double Fraction=Step/Travel;
            const FVector Short=FMath::Lerp(ShoulderEye,Out.Location,Fraction);
            if(!Sweep(Hit,Pivot,Short) && !Sweep(Hit,ShoulderEye,Short))
            {
                Out.Location=Short;
                Point=FMath::Lerp(ShoulderLook,Point,Fraction);
            }
        }
    }
    ShoulderEye=Out.Location;ShoulderLook=Point;
    Out.Rotation=(Point-Out.Location).Rotation();
    // A wall immediately behind the boom can shorten it to zero.
    // Keep some headroom even when it cannot move sideways at all.
    const FVector Eyes=Speaker.At+FVector(0.,0.,Speaker.Eyes);
    const double FloorPitch=(Eyes-Out.Location).Rotation().Pitch-6.8;
    Out.Rotation.Pitch+=FMath::Max(0.,FloorPitch-Out.Rotation.Pitch)*Weight;
    if(FParse::Param(FCommandLine::Get(),TEXT("ShoulderTrace")))
    {
        const FVector View=Speaker.At-Out.Location;
        const double Gap=FMath::Abs(((Out.Location-Pivot)+View*(Back-(Shift|Aim))/FMath::Max(1.,View|Aim))|Side);
        UE_LOG(LogTemp,Display,TEXT("BIAN portrait %d %s fit=%.3f arm=%.2f cm=%.2f height=%.2f gap=%.2f used=%.3f room=%d left=%d"),
            int32(GFrameCounter),*Meeting->Tag,Weight,Back,Shift|Side,Shift.Z,Gap,Speaking?Blend():.0f,int32(Room.Depth!=nullptr),int32(Left));
    }
}

void ARiverEaves::Lens(FMinimalViewInfo& Out)const
{
    if(!Sites.IsValidIndex(Selected))return;
    using V=ERiverVisit;
    const auto& S=Sites[Selected];
    const auto F=FRotator(0.,S.Face,0.).Quaternion();
    auto K=[&](double A,double B,double C){return S.Mark+F.RotateVector({A,B,C});};
    const double D=FMath::Sin(Act*.43)*2.;
    FVector From=K(-62.,73.+D,164.),To=K(108.,54.,121.);
    float Fov=57.f;
    if(People.IsValidIndex(Focal))
    {
        const auto& Person=People[Focal];
        const FVector Head=Person.At+FVector(0.,0.,147.*Person.Size);
        From=K(15.,65.+D,158.);
        To=Head+F.RotateVector(FVector(0.,29.,-4.));
        if(S.Work==V::Tutor)
        {
            // Inside the left lectern upright, along the open student aisle.
            // The old lens passed only 12 cm in front of the timber screen.
            From=K(150.,82.+D,167.);
            To=Head+F.RotateVector(FVector(25.,23.,-11.));
            Fov=49.7f;
        }
        else if(S.Portrait())
        {
            // Frame each witness on the left of the paper, at roughly their
            // own eye level. Use the rest pose: don't nod with the speaker.
            const double Eyes=Person.Eyes;
            const double Size=FMath::Clamp(Eyes/158.,.863,1.035);
            // Keep the approach shoulder all the way in. Swinging back
            // over the hood would cross the lantern at the ferry stall.
            // Leave space for the answer sheet on either bearing.
            const bool Left=FPortraitRoom(PortraitData,Person.At).OtherSide(S.Face);
            From=Person.At+F.RotateVector(FVector(-126.*Size,(Left?-57.:63.5)*Size+D,Eyes+10.));
            To=Person.At+F.RotateVector(FVector(0.,(Left?32.:26.)*Size,Eyes-16.*Size));
            if(Person.Service=="PearlSong")
            {
                From=Person.At+FVector(147.,77.+D,124.);
                To=Person.At+FVector(13.,-32.,105.);
                Fov=58.f;
            }
            if(Person.Service=="QuietSeat")
            {
                From=Person.At+FVector(-3.+D,-141.,127.);
                To=Person.At+FVector(-36.,0.,110.);
                Fov=61.f;
            }
            if(Person.bChamber || !Person.Workshop.IsNone())
            {
                // Keep both hands inside the frame. Aim off-centre to leave
                // room for the answer sheet, without following the head roll.
                auto Box=[&](double X,double Y,double Z,double H,double Right,float Width)
                {
                    const FVector Seat=FRotator(0.,Person.Angle,0.).RotateVector(FVector(X,Y+D,Z));
                    From=Person.At+Seat;
                    const FVector Sight=FVector(-Seat.X,-Seat.Y,0.).GetSafeNormal();
                    To=Person.At+FVector(-Sight.Y*Right,Sight.X*Right,H);
                    Fov=Width;
                };
                const auto Part=Person.bChamber?Person.Service:Person.Workshop;
                if(Part=="SpringBird" || Part=="SpringSwift")Box(198.,58.,121.,101.,52.,70.f);
                else if(Part=="SpringPulse")Box(156.,-53.,133.,114.,38.,66.f);
                else if(Part=="SpringSong")Box(161.,-72.,148.,121.,38.,61.f);
                else if(Part=="RougeLap")Box(156.,59.,141.,121.,33.,61.f);
                else if(Part=="RougeVisitor")Box(26.,172.,133.,113.,37.,58.f);
                else if(Part=="RougeHost")Box(149.,26.,161.,127.,34.,62.f);
                else if(Part=="RougeReader")Box(91.,93.,136.,103.,27.,58.f);
                else if(Part=="RougeWine")Box(103.,-95.,143.,124.,26.,62.f);
                else if(Part=="RougePear")Box(108.,-67.,129.,111.,29.,66.f);
                else if(Part=="RougePeony")Box(129.,-15.,144.,125.,28.,61.f);
                else if(Part=="MistKeeper")Box(147.,46.,151.,128.,34.,62.f);
                else if(Part=="MistPour")Box(136.,-82.,146.,105.,34.,68.f);
                else if(Part=="MistCloth" || Part=="MistBask" || Part=="MistFlower")Box(141.,44.,142.,112.,36.,62.f);
                else if(Part=="AshSkiff")Box(149.,71.,143.,119.,33.,59.f);
                else if(Part=="AshDoor")Box(155.,-69.,155.,132.,35.,60.f);
                else if(Part=="AshCuff")Box(150.,76.,133.,114.,29.,62.f);
                else if(Part=="AshOrder")Box(162.,78.,146.,140.,44.,62.f);
                else if(Part=="AshBlock")Box(154.,71.,152.,135.,32.,60.f);
                else if(Part=="AshSweat")Box(151.,-73.,142.,129.,35.,61.f);
                else if(Part=="AshLamps" || Part=="AshRoof" || Part=="AshMourner")
                    Box(149.,59.,141.,117.,29.,61.f);
                else if(Part=="SilkTea" || Part=="SilkWine")Box(112.,-81.,152.,123.,27.,61.f);
                else if(Part=="SilkPipe")Box(119.,57.,132.,108.,27.,60.f);
                else if(Part=="SilkLute")Box(110.,107.,134.,107.,32.,57.f);
                else if(Part=="SilkPearl")Box(158.,-38.,148.,120.,36.,63.f);
                else if(Part=="SilkPatron")Box(63.,-166.,144.,118.,27.,60.f);
                else if(Part=="SilkFold")Box(106.,61.,137.,109.,25.,59.f);
                else if(Part=="SilkWillow" || Part=="SilkOriole")
                    Box(198.,Part=="SilkWillow"?115.:-115.,137.,108.,53.,62.f);
                else Box(119.,-62.,148.,131.,23.,55.f);
            }
            if(S.Tag==TEXT("NightLink") && Player)
            {
                // Follow the potter's gaze toward the seven berths. A
                // missing shape has meaning here. Never cut to a shelf
                // while any part of its current state is still loading.
                const int32 Home=FRiverVigil::Count(*this);
                const auto* District=Home?URiverDistrict::Near(*Player):nullptr;
                if(District && District->Homeward(Home))
                {
                    const double Now=Exit<0.f?Act:Exit;
                    const double Move=FMath::SmoothStep(1.32,3.13,Now);
                    From=FMath::Lerp(From,FVector(-22667.3,9206.+D,-2314.4),Move);
                    To=FMath::Lerp(To,FVector(-22331.6,9266.8,-2365.),Move);
                    Fov=FMath::Lerp(Fov,72.f,float(Move));
                }
            }
            if(S.Tag==TEXT("FeastMaster"))
            {
                // Seated at the short end. Keep the high reading lamp behind
                // the shoulder of his pupil and look across the bowl.
                From=Person.At+FVector(-88.+D,-94.,139.);
                To=Person.At+FVector(-21.,14.,111.);
                Fov=58.f;
            }
            if(!Person.Exhibit.IsNone())
            {
                // Include the full object and the palm supporting its base.
                // Include Jin's full double bun and the lower edge of
                // the proof as she tips it, even at the end of her line.
                const bool Jin=Person.Witness=="Jin";
                To.Z-=(Jin?.5:3.8)*Size;
                Fov=Jin?65.f:59.1f;
            }
        }
        else if(S.Work==V::Divination)
        {
            From=K(-21.,64.+D,182.);
            To=K(160.,61.,117.);
        }
    }
    switch(S.Work)
    {
        case V::Mirror:
            From=Shoulder;To=Centre+FVector(14.6,0.,-1.);
            Fov=64.f;break;
        case V::Outing:Spring.Camera(*this,From,To,Fov);break;
        case V::Quill:Verse.Camera(*this,From,To,Fov);break;
        case V::Irrigate:case V::Fishery:Harvest.Camera(*this,From,To,Fov);break;
        case V::Overlook:
        {
            const double Time=Exit<0.f?Act:Exit;
            const double U=FMath::SmoothStep(.0,10.,Time);
            if(S.Tag==TEXT("LanternSea") || S.Tag==TEXT("Gilded"))
            {
                const bool Theatre=S.Tag==TEXT("LanternSea");
                // Circle the hood first, especially when the player came up
                // the long stairs facing away from the river. Otherwise the
                // pan stops against a silk window halfway down the flight.
                const double FirstAzimuth=Player->InitialAim.Yaw;
                const double Delta=FMath::UnwindDegrees(S.Face-FirstAzimuth);
                const double Span=River::Balcony::Span(Delta,Player->InitialAim.Pitch);
                const double Turn=FMath::SmoothStep(.03,Span,Time);
                const double First=River::Balcony::First(Span);
                const double Finish=River::Balcony::End;
                const double Drift=FMath::SmoothStep(First,Finish,Time);
                const FVector Rear=FRotator(0.,FirstAzimuth+Delta*Turn,0.).Vector();
                const double Radius=(Theatre?191.:278.)*(1.-Drift);
                // Pass over the hood before emerging beyond the lintel.
                // Duck below the eave on the way back, including early exits.
                double Lift=FMath::SmoothStep(Theatre?First+.46*(Finish-First):First,Finish,Time);
                if(Theatre && Exit>=0.f)
                    Lift*=1.-FMath::SmoothStep(.0,.535*double(Player->MoveDuration-Exit),double(Act-Exit));
                From=K((Theatre?1305.:1539.)*Drift,(Theatre?-192.:-105.)*Drift*Drift,
                    192.+(Theatre?671.:1202.)*Lift+43.*FMath::Sin(PI*FMath::Min(1.,Drift*3.1)))-Rear*Radius;
                To=Theatre?K(5251.,432.-2682.*Drift,-854.-536.*Drift):K(9182.,-1684.+3363.*Drift,-1368.);
                Fov=72.f+float(8.*Drift);break;
            }
            if(S.Tag==TEXT("Reading"))
            {
                // The book tower has projecting tiled eaves. Glide under
                // the lintel before rising. On a cancelled view reverse
                // the lift from its current height before crossing back.
                const double Over=FMath::SmoothStep(.41,6.12,Time);
                double Lift=FMath::SmoothStep(5.01,8.71,Time);
                if(Exit>=0.f)Lift*=1.-FMath::SmoothStep(.0,1.24,double(Act-Exit));
                From=K(123.+423.*Over,14.+131.*Over,172.+44.*Over+204.*Lift);
            }
            else From=K(123.+379.*U,14.+134.*U,172.+336.*U);
            To=K(3051.,638.-1307.*U,-672.);
            Fov=72.f;break;
        }
        case V::Incense:
            From=K(-63.,110.+D,162.);To=K(85.,4.,143.);Fov=60.f;break;
        case V::Prayer:From=K(-56.,-143.+D,173.);To=K(6.,5.,155.);Fov=61.f;break;
        case V::Harp:
        {
            // Begin high enough to recognise the guardian and his instrument.
            // Follow the broken string down to the player's outstretched hand.
            const double Read=Start<0.f?0.:FMath::SmoothStep(.0,1.237,double(Act-Start));
            From=K(-289.+84.*Read,88.+D,159.-34.*Read);
            To=K(91.+6.*Read,88.-22.*Read,275.-79.*Read);
            Fov=float(73.-5.*Read);
            break;
        }
        case V::Trace:
            if(const auto* T=Journal.AtTrace(Selected))
                T->Trace.Frame(T->Detail(),InspectDetail?double((Exit<0.f?Act:Exit)-TraceAt):0.,From,To,Fov);
            break;
        case V::Parcel:
            if(const auto* C=Journal.Here(Selected))
            {
                const auto Action=RiverFind::FHandling(*C,*this);
                const double Lift=Action.Lift;
                From=C->Origin+F.RotateVector({C->Key==TEXT("Mallard")?-35.:-52.,76.+D,121.});
                To=C->Origin+F.RotateVector({11.,22.,33.});
                Fov=62.f;
                if(C->Key==TEXT("MarshBlade"))
                {
                    From=C->Origin+F.RotateVector({-28.,61.+D,177.});
                    To=C->Origin+F.RotateVector({6.,53.,34.});
                    Fov=91.f;
                }
                else if(!C->bChest && C->bPaper)
                {
                    From=C->Origin+F.RotateVector({-14.-1.27*Lift,27.+.21*D-10.*Lift,117.+1.5*Lift});
                    To=C->Origin+F.RotateVector({7.-11.12*Lift,15.-1.6*Lift,31.+29.*Lift});
                    Fov=float(54.+1.4*Lift);
                }
                else if(!C->bChest)
                {
                    const bool Vase=C->Key==TEXT("PlumVase");
                    From=C->Origin+F.RotateVector({23.+2.*Lift,56.+D-3.*Lift,91.-6.*Lift});
                    To=C->Origin+F.RotateVector({9.-16.3*Lift,-14.,37.+(Vase?28.:24.)*Lift});
                    Fov=float(55.-(Vase?3.:7.)*Lift);
                }
                // Preserve the whole length of the case on 4:3 displays.
                // Match horizontal coverage when UE holds vertical FOV.
                if(const auto* PC=Cast<APlayerController>(Player->GetController()))
                {
                    int32 Width=0,Height=0;PC->GetViewportSize(Width,Height);
                    if(Width>0 && Height>0 && Width*9<Height*16)
                    {
                        const double Margin=FMath::Min(1.73,16.*Height/(9.*Width));
                        Fov=float(FMath::RadiansToDegrees(2.*FMath::Atan(Margin*FMath::Tan(FMath::DegreesToRadians(.5*Fov)))));
                    }
                }
            }
            break;
        case V::Secret:
        {
            // First see all five petals. Stay below the upper lip until the
            // drawer has cleared it, then rise to look at the folded wish.
            const River::Ritual::FLotus Lock(Seal>=2?double(Age-Unseal):0.);
            const double Lift=Lock.Draw*.58+Lock.Lift*.42;
            From=K(-22.+8.*Lift,52.+27.*Lift+D,65.+35.*Lift);
            To=K(72.-20.*Lift,19.,33.+4.*Lift);
            Fov=float(67.-9.*Lift);
            break;
        }
        case V::Bell:
        {
            // Read the pull in silhouette and keep the near post clear of
            // both wrists. Ease out to include the bell as the timber rings.
            const double U=Start<0.f?0.:FMath::SmoothStep(.27,2.23,double(Act-Start));
            From=K(-58.-112.*U,207.+D-72.*U,120.+23.*U);
            To=K(164.-48.*U,-125.+68.*U,144.+29.*U);
            Fov=66.f+float(U)*6.f;break;
        }
        case V::Spice:
        {
            // Remain on the steward until he answers. Both replies are
            // in-world demonstrations with room on the right for the page.
            const double I=FMath::SmoothStep(0.,1.,double(TableApproach));
            const double B=FMath::SmoothStep(0.,1.,double(IncenseSide));
            const FVector Above=FMath::Lerp(FVector(-15622.,-5343.,926.),FVector(-15524.,-5337.,886.),B);
            const FVector Table=FMath::Lerp(FVector(-15622.,-5410.,770.),FVector(-15524.,-5403.,775.),B);
            From=FMath::Lerp(From,Above+FVector(D,0.,0.),I);
            To=FMath::Lerp(To,Table,I);
            Fov=FMath::Lerp(Fov,76.f-8.f*float(B),float(I));
            break;
        }
        case V::Wells:Listening.Camera(*this,From,To,Fov);break;
        case V::Vigil:Vigil.Camera(Exit<0.f?Act:Exit,From,To,Fov);break;
        case V::Cabinet: case V::Imprint:
            Primer.Camera(*this,From,To,Fov);break;
        case V::Scriptorium:
        {
            // Read the two leaves upright. The left margin has just
            // enough room to add the sculptor's eight-character note.
            const double I=FMath::SmoothStep(0.,1.,double(TableApproach));
            // After the new line is dry, glide across the stitching.
            // The small palm showing through the right leaf is easy to miss.
            const double Pan=Seal==3 && InspectDetail==3?
                FMath::SmoothStep(2.42,4.64,double((Exit<0.f?Act:Exit)-Start)):0.;
            const FVector Drift(60.*Pan,12.*Pan,-21.*Pan);
            From=FMath::Lerp(FVector(-11750.,-13667.,1848.),FVector(-11804.,-13714.,1806.),I)+Drift;
            To=FMath::Lerp(FVector(-11750.,-13753.,1709.),FVector(-11804.,-13753.,1709.),I)+FVector(60.*Pan,12.*Pan,0.);
            Fov=76.f-8.f*float(I)-7.f*float(Pan);
            break;
        }
        case V::Ink:From=K(21.,112.+D,157.);To=K(61.,-7.,114.);Fov=62.f;break;
        case V::Bowl:
        {
            const double Sip=FMath::SmoothStep(0.,1.,double(TableApproach));
            From=FMath::Lerp(K(116.,142.+D,164.),K(44.,142.+D,158.),Sip);
            To=FMath::Lerp(K(255.,46.,135.),K(81.,-21.,134.),Sip);
            Fov=54.f+7.f*float(Sip);break;
        }
        case V::Divination:
        case V::Lot:
            if(Start>=0.f)
            {
                const double Pull=FMath::SmoothStep(.0,.76,double(Act-Start))*(1.-FMath::SmoothStep(2.18,3.05,double(Act-Start)));
                From=FMath::Lerp(From,K(-24.,96.,147.),Pull);
                To=FMath::Lerp(To,K(62.,3.,133.),Pull);
            }
            break;
        case V::Crane:
            if(AirTime>=0.f && Glider && Age-AirTime<6.2f)
            {
                const double Flight=Age-AirTime;
                const double Pull=FMath::SmoothStep(.0,.93,Flight)*(1.-FMath::SmoothStep(5.13,6.18,Flight));
                From=FMath::Lerp(From,K(-178.,261.,179.),Pull);
                To=FMath::Lerp(To,Glider->GetComponentLocation()+F.RotateVector({0.,57.,18.}),Pull);
                Fov=FMath::Lerp(Fov,76.f,float(Pull));
            }
            break;
        case V::Music:From=K(-14.,57.+D,213.);To=K(57.,25.,102.);Fov=60.f;break;
        case V::Kiln:From=K(-3.,100.+D,179.);To=K(90.,27.,115.);Fov=70.f;break;
        case V::Lantern:From=K(-128.,101.+D*3.,155.);To=K(119.,59.,132.);Fov=72.f;break;
        case V::Spinner:From=K(-39.,79.+D,148.);To=K(84.,31.,139.);break;
        case V::Glasslight:
        {
            const double Shore=FMath::SmoothStep(1.41,8.31,double(Exit<0.f?Act:Exit));
            // The right side belongs to the page of calligraphy. Keep the
            // illuminated bow and the opposite tower in the open left leaf.
            From=K(191.+243.*Shore,17.+222.*Shore,146.-54.*Shore);
            To=FVector(124.+1258.*Shore,-13531.-645.*Shore,276.+72.*Shore);
            Fov=78.f;break;
        }
        case V::Valley:From=K(-161.,83.,197.);To=K(1407.,254.,-29.);Fov=72.f;break;
        default:break;
    }
    Fengle.Camera(From,To,Fov);
    const float B=Blend();
    const FRotator Behind=Out.Rotation;
    Out.Location=FMath::Lerp(Out.Location,From,double(B));
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(To-From).Rotation().Quaternion(),B).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,Fov,B);
    if(S.Work==V::Parcel && S.Tag==TEXT("SeekSplice") && B>0.f && B<1.f)
    {
        // The low plinth is close to the kneeling player. Follow the
        // outer shoulder both ways, easing onto the cord before the
        // satchel opens. Leave the settled inspection pose untouched.
        const double Arc=4.*B*(1.-B);
        Out.Location+=F.RotateVector({0.,94.,27.})*Arc;
        FRotator Sight=(To-Out.Location).Rotation();
        Sight.Yaw+=5.8*Arc;
        Out.Rotation=FQuat::Slerp(Behind.Quaternion(),Sight.Quaternion(),FMath::SmoothStep(0.f,.50f,B)).Rotator();
    }
    if(S.Work==V::Overlook)
    {
        // A visitor facing away from the railing needs longer to pan
        // than to clear it. Choose one yaw arc at entry; a shortest-arc
        // slerp to a moving target can reverse while crossing 180 degrees.
        const double StartYaw=Player->InitialAim.Yaw;
        const double Sweep=FMath::UnwindDegrees(S.Face-StartYaw);
        const FRotator Aim=(To-From).Rotation();
        const bool Promenade=S.Tag==TEXT("LanternSea") || S.Tag==TEXT("Gilded");
        const double End=Promenade?River::Balcony::Span(Sweep,Player->InitialAim.Pitch):
            FMath::Clamp(.046*FMath::Abs(Sweep),2.81,7.82);
        const double Pan=FMath::SmoothStep(.03,End,double(Exit<0.f?Act:Exit));
        const double Heading=StartYaw+(Sweep+FMath::UnwindDegrees(Aim.Yaw-S.Face))*Pan;
        const double Back=Exit<0.f?0.:FMath::SmoothStep(double(Exit),double(Player->MoveDuration),double(Act));
        Out.Rotation=FRotator(FMath::Lerp(Behind.Pitch,Aim.Pitch,double(B)),
            Heading+FMath::UnwindDegrees(Behind.Yaw-Heading)*Back,0.).GetNormalized();
        // Cross above the hood, even with the player's camera centred
        // directly behind the head.
        const double Crown=1.-FMath::SmoothStep(25.,131.,FVector::Dist2D(Out.Location,S.Mark));
        Out.Location.Z=FMath::Lerp(Out.Location.Z,FMath::Max(Out.Location.Z,S.Mark.Z+227.),Crown*4.*B*(1.-B));
    }
    if(Spring.Kind==FRiverSpring::Kite && Exit>=0.f)
    {
        // The string leads back to the operator. Bow out to the side so
        // the line of sight never crosses the vertical above the head.
        const double U=FMath::Clamp(double((Act-Exit)/FMath::Max(.1f,Player->MoveDuration-Exit)),0.,1.);
        const double Summit=FMath::SmoothStep(175.,1129.,double(Spring.FloatHeight));
        const double Arc=Summit*4.*B*(1.-B);
        const double Turn=Summit*FMath::SmoothStep(.037,.463,U)*(1.-FMath::SmoothStep(.597,1.,U));
        Out.Location+=F.RotateVector({0.,351.,129.})*Arc;
        const FRotator Down=(K(38.,0.,104.)-Out.Location).Rotation();
        const FRotator Above=(To-From).Rotation();
        // Interpolate the yaw along one shortest arc. Deriving it from
        // the near-vertical look vector makes the last few metres whip by.
        const double Yaw=Above.Yaw+FMath::UnwindDegrees(Behind.Yaw-Above.Yaw)*
            FMath::SmoothStep(.355,1.,U);
        Out.Rotation.Yaw+=FMath::UnwindDegrees(Yaw-Out.Rotation.Yaw)*Summit;
        Out.Rotation.Pitch+=FMath::UnwindDegrees(Down.Pitch-Out.Rotation.Pitch)*Turn;
        Out.Rotation.Roll*=1.-Summit;
        Out.Rotation.Normalize();
        Out.FOV+=Arc*6.;
    }
}
