#include "RiverVotive.h"
#include "RiverSpire.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverJoinery.h"
#include "RiverSound.h"
#include "RiverSteel.h"
#include "Camera/CameraTypes.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"

namespace
{
    using River::FHandwork;
    using River::FFinish;
    using River::Courts;
    using River::GalleryZ;
    constexpr double Post=598., Eyelet=139.5, Stand=553.;
    double S(double A,double B,double T){return FMath::SmoothStep(A,B,T);}
    FVector Finger(int32 Side)
    {
        // Contact centres on the two pads measured on NightHeron/Flow.
        return FRiverContact::PinchPad(Side);
    }
    FVector Latch(int32 I){return Courts[I].World(Post,0.,GalleryZ+Eyelet);}
    FQuat Bearing(int32 I){return FRotator(0.,Courts[I].Yaw,0.).Quaternion();}
    void Bell(FHandwork& H,int I)
    {
        const FFinish Bronze(I==0?0x8B6439:I==1?0x528477:0x745455,.717f,.38f);
        const FFinish Gold(0xD3A565,.758f,.36f),Dark(0x493422,.39f,.78f),Cord(0x923327,.06f,.86f);
        // Anchor at z=355, base eyelet at 139.5. Bell is hollow.
        H.Rod({0,0,90},{0,0,215.5},.89,1.12,Dark,8);
        for(int J=0;J<7;++J)
        {
            const double Z=85.1+J*16.;
            H.Oval({0,0,Z},{1.92,1.92,2.42},J&1?Gold:Cord,9,6);
        }
        H.Hoop({0,0,90.},4.,1.27,Gold,17,FQuat(FVector::YAxisVector,UE_DOUBLE_PI*.5));
        H.Turn({0,0,60.},{{0,0,21},{8.6,8.6,21},{12.1,12.1,16.1},{14.,14.,.23},
            {17.3,17.3,-2.28},{17.5,17.5,-.7},{15.9,15.9,.4},{13.6,13.6,16.},
            {12.3,12.3,21.5},{8.,8.,25.},{4.,4.,26.2},{0.,0.,26.2}},Bronze,40);
        for(double Z:{59.5,64.,75.,78.2,84.})
            H.Hoop({0,0,Z},Z>82.?8.9:Z>74.?13.69:Z>62.?15.5:16.91,.55,Gold,26);
        for(int K=0;K<12;++K)
        {
            const double A=UE_DOUBLE_PI*K/6.;
            const FVector R(FMath::Cos(A),FMath::Sin(A),0.);
            H.Oval(R*14.4+FVector(0,0,70.),{1.12,1.12,2.62},Gold,7,5);
            H.Oval(R*14.1+FVector(0,0,73.7),{.67,.67,.88},Gold,6,4);
        }
        H.Rod({0.,0.,.8},{0,0,80.},.69,1.02,Cord,8);
        H.Oval({0,0,57.7},{4.,4.,4.6},Gold);
        H.Oval({0,0,22.},{2.26,2.26,4.33},Bronze);
        H.Hoop(FVector::ZeroVector,2.87,.766,Gold,20,FQuat(FVector::YAxisVector,UE_DOUBLE_PI*.5));
        H.Oval({0,0,6.6},{1.97,1.97,3.59},Gold);
    }
}

ARiverVotive::ARiverVotive()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Wind")));
}
void ARiverVotive::Prepare(ARiverRunner* OwnerRunner)
{
    Player=OwnerRunner;
    AddTickPrerequisiteComponent(Player->GetMesh());
    for(int32 I=0;I<UE_ARRAY_COUNT(Courts);++I)
    {
        FHandwork H;
        Bell(H,I);
        auto* Part=H.Make(this,GetRootComponent(),true);
        Part->SetWorldLocationAndRotation(Latch(I),Bearing(I));
        Part->SetLightingChannels(true,false,true);
        Bells.Add(Part);
        Ties.Add(nullptr);
    }
}
bool ARiverVotive::Has(int32 I)const
{
    return I>=0 && I<UE_ARRAY_COUNT(Courts) && Stream[I].bLive;
}
int32 ARiverVotive::Near()const
{
    if(!Player)return INDEX_NONE;
    const int32 I=River::CourtAt(Player->GetActorLocation());
    if(I==INDEX_NONE)return INDEX_NONE;
    const FVector Here=Courts[I].Local(Player->GetActorLocation());
    return FMath::Abs(Here.Z-GalleryZ-92.)<=27. && Here.X>417. && Here.X<593. && FMath::Abs(Here.Y)<165.?I:INDEX_NONE;
}
FString ARiverVotive::Prompt()const
{
    const int32 I=Near();
    if(I==INDEX_NONE)return FString();
    return Has(I)?TEXT("E　凭栏听风"):TEXT("E　给檐铃系上红绡");
}
bool ARiverVotive::Tie()
{
    if(!Player || Court!=INDEX_NONE)return false;
    const int32 I=Near();
    if(I==INDEX_NONE || (Player->Steel.IsValid() && Player->Steel->IsBusy()))return false;
    if(Player->Steel.IsValid())Player->Steel->Cancel();
    Court=I;
    bSecond=Has(I);
    bRung=false;
    StartFacing=Player->GetActorRotation();
    // The walking camera can retract by a metre as the player passes
    // a balcony post. Start the approach at the actual last view.
    const auto* PC=Cast<APlayerController>(Player->GetController());
    EntryEye=PC && PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraLocation():
        Player->GetActorLocation()-StartFacing.Vector()*301.+FVector(0.,0.,94.);
    const FVector End=Courts[I].World(Stand,0.,Player->GetActorLocation().Z-Courts[I].Foot.Z);
    Begin=FMath::Max(.57,FVector::Distance(End,Player->GetActorLocation())/154.);
    Player->BeginMove(ERunnerMove::Votive,Begin+(bSecond?11.86:15.39),End);
    Player->NoteTime=0;
    return true;
}
void ARiverVotive::Release()
{
    if(Court==INDEX_NONE)return;
    if(!Has(Court) && Ties[Court])Ties[Court]->SetVisibility(false);
    if(bRung && !bSecond)Player->SetNote(TEXT("塔下云开，按 M 查看舆图。"),3.f);
    if(Player->Controller && bRung)Player->Controller->SetControlRotation(FRotator(-13.,Courts[Court].Yaw,0.));
    Court=INDEX_NONE;
    Grip=0.f;
}
void ARiverVotive::Play(float Dt)
{
    if(Court==INDEX_NONE)return;
    const double T=Player->MoveTime-Begin;
    const double Approach=S(-Begin,0.,T);
    const FVector Aim=Player->Destination-Player->Origin;
    const FQuat Look=Bearing(Court);
    const FQuat Walk=Aim.Size2D()>48.?Aim.Rotation().Quaternion():Look;
    const FQuat Face=FQuat::Slerp(FQuat::Slerp(StartFacing.Quaternion(),Walk,S(-Begin,-Begin+.21,T)),Look,S(-Begin*.48,.117,T));
    FHitResult Contact;
    Player->SetActorLocationAndRotation(Player->Origin+Aim*Approach,Face,true,&Contact);
    if(Contact.bBlockingHit && Contact.Time<.98f)
    {
        Player->EndMove(true);return;
    }
    // Align the spring arm under the fully obscuring detail shot, long
    // before blending back. Moving it on Release caused a one-frame jump.
    if(T>3.35 && Player->Controller)
        Player->Controller->SetControlRotation(FRotator(-13.,Courts[Court].Yaw,0.));
    Grip=bSecond?0.f:float(S(.276,.861,T)*(1.-S(3.59,4.081,T)));
    if(!bRung && T>(bSecond?.321:3.58))
    {
        bRung=true;
        if(!bSecond)
        {
            Stream[Court].bLive=true;
            ++Tied;
        }
        ++Seen;
        Chime(Court,bSecond?.62f:.725f);
    }
}
void ARiverVotive::Chime(int32 I,float Volume)
{
    const FName Keys[]={"MoonChime","ReedChime","CloudChime","ShrineBell"};
    Stream[I].Strike=Age;
    Stream[I].Speed=.763;
    if(Player->Sound)
    {
        Player->Sound->Theatre(Keys[I],Latch(I)+FVector(0.,0.,64.),Volume);
        ++Voices;
    }
}

FVector ARiverVotive::Grasp(int32 I,double T)const
{
    const double D=I?1.:-1.;
    const double Lift=S(.752,1.974,T);
    const double Thread=S(1.68,2.313,T)*(1.-S(2.691,3.16,T));
    const double Draw=S(2.72,3.57,T);
    const double Over=FMath::Sin(UE_DOUBLE_PI*S(1.97,2.97,T));
    // Left index steadies the eye, right index turns the near end through.
    const double Cross=I?(-12.21*Over):(.52*Over);
    return Courts[Court].World(Post-16.2+Lift*14.2+Thread*(I?-2.:2.)-Draw*5.68,
        D*(14.46-8.89*Lift+10.79*Draw)+Cross,
        GalleryZ+Eyelet-26.7+26.55*Lift+Thread*(I?7.64:-2.13)-Draw*9.26);
}
void ARiverVotive::Hands(URiverMotion& M,float Dt)
{
    if(Court==INDEX_NONE)return;
    const double T=Player->MoveTime-Begin;
    const double Speed=(Player->Destination-Player->Origin).Size2D()/Begin;
    if(T<-.083 && Speed>66.)M.Pose("Walk",Dt,float(Speed*.00679),.112f);
    else M.Pose(T<(bSecond?.141:4.23)?"Rest":"Gaze",Dt,.73f,.268f);
    if(Grip>0.)
    {
        const auto& Space=Player->GetMesh()->GetComponentTransform();
        for(int I=0;I<2;I++)
        {
            const double Turn=S(1.67,2.29,T)*(1.-S(2.57,3.27,T));
            const auto Pin=Space.InverseTransformPosition(Grasp(I,T));
            M.Hands[I].Cradle(I,Pin,Finger(I),Grip,.15+(I?.16:-.07)*Turn,
                              .212+(I?.184:.038)*Turn,.11+(I?-.35:.14)*Turn);
        }
    }
    const double Gaze=S(.08,.577,T)*(1.-S(3.853,4.6,T));
    M.Look(Latch(Court)-FVector(0.,0.,FMath::Lerp(33.,0.,S(.919,1.931,T))),bSecond?0.f:float(Gaze*.737),Dt);
}
void ARiverVotive::Lens(FMinimalViewInfo& Out)const
{
    if(Court==INDEX_NONE)return;
    const auto& C=Courts[Court];
    const double T=Player->MoveTime-Begin;
    const double Phase=bSecond?T+3.53:T;
    const double Up=S(.79,2.067,Phase);
    const double Thread=Up*(1.-S(2.82,4.07,Phase));
    const double Panorama=S(bSecond?4.82:4.096,10.135,Phase);
    // Approach from the side already visible to the player. Returning
    // to a tied bell used to swing through nearly 100 degrees in two
    // seconds. Let the larger turns settle while the ribbon is threaded.
    const double Heading=FMath::UnwindDegrees(Player->InitialAim.Yaw-C.Yaw);
    const double Side=Heading>.001?-1.:1.;
    const double Swing=FMath::Abs(FMath::Abs(Heading)-97.);
    const double Enter=S(-Begin,FMath::Lerp(2.174,3.266,S(51.,92.,Swing)),T);
    const double Exit=S(0.,3.607,double(Player->MoveDuration-Player->MoveTime));
    const double Ease=FMath::Min(Enter,Exit);
    const FVector Detail=C.World(604.4-16.*Up,Side*(197.-65.*Thread),GalleryZ+161.+15.*Up);
    const FVector Point=C.World(572.+15.*Up+4.*Thread,0.,GalleryZ+136.+16.*Up-4.*Thread);
    // Pass the bell on the outside, then float out over the tile ridge.
    // Leave room for a held panorama between the turn and the return arc.
    const double Drift=S(6.,13.48,Phase);
    const FVector Balcony=C.World(807.+68.*Drift,123.-82.*Drift,GalleryZ+196.+17.*Drift);
    const double Turn[]={-22.,-18.,9.,19.};
    const auto Angle=FRotator(-17.8-5.7*Panorama,C.Yaw+Turn[Court]-7.5*Drift,0.);
    const FVector Place=FMath::Lerp(Detail,Balcony,Panorama);
    const auto Look=FQuat::Slerp((Point-Detail).Rotation().Quaternion(),Angle.Quaternion(),Panorama);
    const double Lift=4.*Exit*(1.-Exit);
    // In a side-on approach the moving spring arm can retract behind the
    // next post. Round it on its aisle side, then draw up to the bell.
    const FVector Start=C.Local(EntryEye);
    const double Aisle=S(124.,284.,Side*Start.Y)*(1.-S(498.,592.,Start.X));
    const double Clear=Side*92.*Aisle*4.*Enter*(1.-Enter);
    Out.Location=FMath::Lerp(Enter<1.?EntryEye:Out.Location,Place,Ease)
        +Bearing(Court).RotateVector(FVector(0.,84.*Lift-Clear,53.*Lift));
    Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),Look,Ease).Rotator();
    Out.FOV=FMath::Lerp(Out.FOV,float(FMath::Lerp(54.-10.*Thread,70.,Panorama)),float(Ease));
}
void ARiverVotive::Attach(int32 I,FVector A,FVector B,float Dt,bool Held)
{
    auto& R=Stream[I];
    const FQuat Frame=Bearing(I);
    const FVector H=Bells[I]->GetComponentLocation();
    const bool tying=Court==I && !bSecond;
    const double T=tying?Player->MoveTime-Begin:7.;
    const double Knot=S(1.949,2.85,T);
    const double Ready=S(.608,.88,T);
    const double Free=S(3.52,3.973,T);
    const FVector Bow=FMath::Lerp(FMath::Lerp(A,B,.5),H+FVector(0,0,-2.6),S(1.24,1.967,T));
    const auto Move=[&](double X,double Y,double Z){return Frame.RotateVector({X,Y,Z});};
    FHandwork J;
    const FFinish Red(I==0?0xB12431:I==1?0xD53D2F:0x922430,.013f,.81f);
    const FFinish Shift(0x7F1924,.01f,.793f),Gold(0xCF8C4E,.34f,.451f);
    const double Diam=.076+.99*Knot;
    J.Oval(Bow,FVector(1.867,2.74,1.58)*Diam,Red,9,5,Frame);
    const int Iter=FMath::Clamp(FMath::CeilToInt(Dt*120.),1,8);
    const double Ht=FMath::Clamp(double(Dt)/Iter,.0005,.0118);
    for(int K=0;K<2;++K)
    {
        const double D=K?1.:-1.;
        const FVector Hand=K?B:A;
        const FVector Wing=Bow+Move(D*.32,D*2.1,-.7);
        const FVector Anchor=Held?FMath::Lerp(Hand,Wing,Free):Wing;
        J.Hoop(Bow+Move(.25,D*3.6*Diam,.184),2.738*Diam,.939*Diam,Red,16,
            Frame*FRotator(D*23.,19.,87.).Quaternion()*FQuat(FVector::YAxisVector,UE_DOUBLE_PI*.5));
        FVector Prior=Bow;
        for(int L=1;L<=10;++L)
        {
            const double U=double(L)/10.;
            const FVector To=FMath::Lerp(Bow,Anchor,U)+Move(-1.,D*3.2,Knot*3.1-1.564)*(U*(1.-U)*4.);
            J.Rod(Prior,To,.82,.82,Red,7,true);
            Prior=To;
        }
        auto& V=R.Node[K];
        auto& P=R.Prior[K];
        const double Step=(K?3.21:2.39)*(.68+.32*Ready);
        if(!R.bMade)
            for(int L=0;L<18;L++)V[L]=P[L]=Anchor+Move(0.,L*D*.316,-Step*L);
        for(int Q=0;Q<Iter;Q++)
        {
            V[0]+= (Anchor-V[0])/(Iter-Q);
            for(int L=1;L<18;L++)
            {
                const FVector Inertia=(V[L]-P[L])*FMath::Exp(-3.41*Ht);
                P[L]=V[L];
                const double Wind=Age*2.64-.21*L+I;
                V[L]+=Inertia.GetClampedToMaxSize(4.4)+Move(261.+144.*FMath::Sin(Wind*.48),
                    99.*D+220.*FMath::Cos(Wind)+118.*FMath::Sin(Wind*1.71+K),-553.+97.*FMath::Sin(Wind*2.))*Ht*Ht;
            }
            for(int Pass=0;Pass<9;Pass++)
                for(int L=1;L<18;L++)
                {
                    const FVector Ray=V[L]-V[L-1];
                    const FVector Correction=Ray.GetSafeNormal()*(Ray.Size()-Step);
                    V[L]-=Correction*(L==1?1.:.58);
                    if(L>1)V[L-1]+=Correction*.42;
                }
            for(int L=1;L<18;L++)
            {
                // A round rail has a continuous normal even when the tail
                // swings over the top. Limit length again after contact.
                const FVector Centre=Courts[I].World(614.,0.,GalleryZ+94.);
                const auto Right=Frame.GetAxisY();
                auto Dir=(V[L]-V[L-1]).GetSafeNormal(UE_SMALL_NUMBER,-FVector::ZAxisVector);
                for(int Pass=0;Pass<4;++Pass)
                {
                    V[L]=V[L-1]+Dir*Step;
                    const auto Offset=V[L]-Centre;
                    const auto Wall=Offset-Right*Offset.Dot(Right);
                    if(Wall.SizeSquared()>=FMath::Square(10.3))break;
                    V[L]+=Wall.GetSafeNormal(UE_SMALL_NUMBER,-Frame.GetAxisX())*(10.48-Wall.Size());
                    Dir=(V[L]-V[L-1]).GetSafeNormal(UE_SMALL_NUMBER,-Frame.GetAxisX());
                }
                V[L]=V[L-1]+Dir*Step;
            }
        }
        // Transport the selvedges along the centreline. The projected width
        // should not collapse as a tail turns from vertical to horizontal.
        FVector U[18],Crease[18];
        for(int L=0;L<18;++L)
        {
            const double Twist=Age*2.81+L*.37+I;
            const double Wide=Ready*(1.67+.29*S(11.,17.,L)+.147*FMath::Sin(L*4.6+K))+.041;
            const auto Tangent=(V[FMath::Min(L+1,17)]-V[FMath::Max(0,L-1)]).GetSafeNormal(1.e-7,-FVector::UpVector);
            const auto Wish=Move(.61*FMath::Sin(Twist),1.,.17*FMath::Cos(Twist*.5)).GetSafeNormal();
            const auto Across=FVector::VectorPlaneProject(L?U[L-1].GetSafeNormal():Wish,Tangent);
            const auto Guide=FVector::VectorPlaneProject(Wish,Tangent);
            const auto Side=(Across+Guide*.214).GetSafeNormal(1.e-6,Tangent.Cross(Move(1.,0.,0.)).GetSafeNormal(1.e-6,Wish));
            U[L]=Side*Wide;
            Crease[L]=Tangent.Cross(Side)*(-.24+.097*FMath::Sin(.731*L+Age*3.1+K));
        }
        for(int L=1;L<18;++L)
        {
            if(!Held)Extension=FMath::Max(Extension,FVector::Distance(V[L],V[L-1])/Step);
            for(int Jx=0;Jx<2;Jx++)
            {
                const double Edge=Jx?1.:-1.;
                const FVector Base=V[L-1]+Crease[L-1],End=V[L]+Crease[L];
                const FVector P0=V[L-1]+U[L-1]*Edge,P1=V[L]+U[L]*Edge;
                const auto Rim0=FMath::Lerp(Base,P0,.91),Rim1=FMath::Lerp(End,P1,.91);
                const auto Weft0=FMath::Lerp(Base,P0,.48)+.291*Crease[L-1],Weft1=FMath::Lerp(End,P1,.48)+.291*Crease[L];
                J.Quad(Base,End,Weft1,Weft0,Move(-1,0,0),L==14?Gold:Red,true);
                J.Quad(Weft0,Weft1,Rim1,Rim0,Move(-1,0,0),L==14?Gold:Red.Tone(Jx?.867f:1.078f),true);
                J.Quad(Rim0,Rim1,P1,P0,Move(-1,0,0),L<14?Shift:Gold.Tone(.739f),true);
            }
        }
        for(int N=-4;N<=4;N++)
        {
            auto Tip=V[17]+U[17]*(.238*N);
            J.Rod(Tip,Tip+Move(.45*FMath::Sin(Age*3.+N),N*.051,-1.86-.91*FMath::Sin(N*5.12)),.198,.031,Red,4,false);
        }
        if(!K)
        {
            J.Oval(V[17],{.666,.666,.82},Gold,7,4);
            if(!Held)MotionSpan=FMath::Max(MotionSpan,FVector::Dist2D(V[17],H));
        }
    }
    R.bMade=true;
    if(!Ties[I])
    {
        Ties[I]=J.Make(this,GetRootComponent(),true);
        Ties[I]->SetLightingChannels(true,false,true);
    }
    else J.Apply(Ties[I]);
    Ties[I]->SetVisibility(true);
}
void ARiverVotive::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Player || !Player->GetMesh())return;
    Age+=Dt;
    Lanterns(Dt);
    for(int32 I=0;I<UE_ARRAY_COUNT(Courts);++I)
    {
        const FVector Origin=Latch(I);
        if(FVector::DistSquared(Player->GetActorLocation(),Origin)>FMath::Square(2571.))continue;
        auto& R=Stream[I];
        double Left=FMath::Min(.083f,Dt);
        while(Left>1e-6)
        {
            const double H=FMath::Min(Left,.011);
            R.Speed+=(.132*FMath::Sin(2.74*Age+I)-R.Angle*30.2-R.Speed*1.746)*H;
            R.Angle+=R.Speed*H;
            Left-=H;
        }
        const FQuat Tilt=FQuat(FVector::ForwardVector,R.Angle*.354);
        const FQuat Axis=Bearing(I);
        const FVector Shift=FVector(0,0,215.5)-Tilt.RotateVector(FVector(0,0,215.5));
        Bells[I]->SetWorldLocationAndRotation(Origin+Axis.RotateVector(Shift),Axis*Tilt);
        const double T=Player->MoveTime-Begin;
        const bool Holding=I==Court && !bSecond && T>=.636 && T<3.977;
        if(!Holding && !R.bLive)continue;
        FVector Pins[]={Origin,Origin};
        if(Holding)
        {
            auto* Body=Player->GetMesh();
            for(int K=0;K<2;++K)
            {
                const FName Bone=K?"hand_r":"hand_l";
                const auto Ref=Body->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(Body->GetBoneIndex(Bone));
                Pins[K]=Body->GetSocketTransform(Bone).TransformPosition(Ref.GetRotation().UnrotateVector(Finger(K)));
                if(T>1.017 && T<3.38)
                {
                    MaxGap=FMath::Max(MaxGap,FVector::Distance(Pins[K],Grasp(K,T)));
                    ++GripSamples;
                }
            }
        }
        Attach(I,Pins[0],Pins[1],Dt,Holding);
    }
}
