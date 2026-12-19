#include "RiverShoal.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverSeason.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "RiverTraverse.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/StaticMeshComponent.h"

const FVector FRiverShoal::Origin(1098.,-2714.,URiverTraverse::Surface);

namespace
{
constexpr double Tau=2.*UE_PI;
FVector Heading(double Angle)
{
    return FVector(FMath::Cos(Angle),FMath::Sin(Angle),0.);
}
}
FVector FRiverShoal::FFish::Nose() const
{
    return At+Heading(Yaw)*(20.*Scale*FMath::Cos(Pitch))+FVector(0.,0.,(20.*FMath::Sin(Pitch)-1.28)*Scale);
}

double FRiverShoal::Level(const FVector& At) const
{
    // Same eight displacement packets and bank attenuation as the water
    // material. The remaining normal-map ripples do not move the surface.
    const double x=At.X*.01,y=At.Y*.01,t=WaterClock;
    const double u=x+.098*FMath::Sin(.78*y-.422*t+x*.31)+.071*FMath::Cos(.793*x-1.14*y+.37*t);
    const double v=y+.087*FMath::Sin(.52*x+.321*t-.19*y)+.06*FMath::Cos(.398*x-.44*t+1.16*y);
    static constexpr double Wave[][4]={
        {4.192,104,.0161,4.1},{2.014,53,.019,2.7},{1.571,81,.022,.337},{1.34,39,.018,5.3},
        {1.174,118,.0127,2.3},{.991,74,.017,5.99},{.928,-74,.015,2.8},{.849,-149,.019,1.3}
    };
    double Z=0.;
    for(const auto& W:Wave)
    {
        const double K=Tau/W[0];
        const double A=W[1]*UE_PI/180.;
        const double S=FMath::Sin(A);
        Z+=FMath::Sin((u*FMath::Cos(A)+v*S)*K-(FMath::Sqrt(9.81*K)+.24*K*S)*t+W[3])*100.*W[2]/K;
    }
    return Origin.Z+Z*(1.-.54*FMath::SmoothStep(7.3,13.,FMath::Abs(x)));
}

bool FRiverShoal::Open(ARiverFair& Fair)
{
    TArray<uint8> Shell;
    if(!FFileHelper::LoadFileToArray(Shell,*(FPaths::ProjectContentDir()/TEXT("River/Data/Carp.bin"))))return false;
    if(Shell.Num()<12 || FMemory::Memcmp(Shell.GetData(),"FIN1",4)!=0)return false;
    int32 Points,Tris;
    FMemory::Memcpy(&Points,Shell.GetData()+4,4);
    FMemory::Memcpy(&Tris,Shell.GetData()+8,4);
    if(Points<16 || Tris<32 || Points>24000 || Tris>64000 || Shell.Num()!=12+56*Points+12*Tris)return false;
    Template.SetNumUninitialized(Points);
    Ink.Reserve(Points*Count);
    Scales.Reserve(Points*Count);
    Faces.Reserve(Tris*3*Count);
    for(int i=0;i<Count;++i)
    {
        auto& F=Fish[i];
        const double T=Tau*double(i)/Count-.17;
        F.Scale=i==0?1.279:i==1?1.083:i==4?.951:.678+.182*FMath::Cos(i*1.38);
        F.At=Origin+FVector(103.*FMath::Cos(T),142.*FMath::Sin(T),-16.+6.*FMath::Sin(3*T));
        F.Speed=33.+i*1.75;
        F.Yaw=T+UE_PI/2.;
        F.Phase=F.Clock=T;
        F.Head=F.Nose();
        for(int j=0;j<Points;++j)
        {
            float K[14];
            FMemory::Memcpy(K,Shell.GetData()+12+56*j,56);
            FJoint& A=Template[j];
            A.P=FVector3f(K[0],K[1],K[2]);
            A.N=FVector3f(K[3],K[4],K[5]);
            A.Flutter=K[11];A.Lip=K[12];A.Sweep=K[13];
            A.Bone=FMath::Clamp(FMath::RoundToInt((20.f-K[0])*.5f),0,28);
            Ink.Add(FVector2D(2.*i+K[6],K[7]));
            Scales.Add(FLinearColor(K[8],K[9],K[10],1.f));
        }
        for(int j=0;j<3*Tris;++j)
        {
            int32 Id;
            FMemory::Memcpy(&Id,Shell.GetData()+12+56*Points+4*j,4);
            if(!Template.IsValidIndex(Id))return false;
            Faces.Add(i*Points+Id);
        }
    }
    Normals.SetNumUninitialized(Count*Points);
    Vertices.SetNumUninitialized(Count*Points);
    Thread.SetNum(Count*Points);
    auto* Gold=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_KoiPearl"));
    auto* Blue=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_KoiDepth"));
    if(!Gold || !Blue)return false;
    School=River::Movable<UProceduralMeshComponent>(&Fair,Fair.GetRootComponent());
    Water=UMaterialInstanceDynamic::Create(Blue,School);
    School->SetWorldLocation(Origin);
    School->SetMaterial(0,Gold);
    School->SetMaterial(1,Water);
    School->SetCastShadow(false);
    School->SetTranslucentSortPriority(-2);
    School->SetVisibility(false);
    for(auto& Food:Bites)
    {
        Food.Part=River::Item(&Fair,Fair.GetRootComponent(),TEXT("RiceCake"));
        if(!Food.Part)return false;
        Food.Part->SetVisibility(false);
        Food.Part->SetCastShadow(false);
    }
    Center=Origin;
    return true;
}

void FRiverShoal::Scatter(FVector Where,FVector Landing,int32 Round)
{
    // Packets of millet leave the same grasp. Vary the release speed and
    // azimuth. Every kernel evaluates its own ballistic arc until splash.
    FRandomStream Grain(63721+Fed*233);
    const int32 Offset=(Fed*7)%Kernels;
    ++Fed;Start=Age;Center=Landing;
    Strong=Round==3?0:Round==2?1:4;
    for(int j=0;j<Kernels;++j)
    {
        if(j>=13)continue;
        const int32 Id=(j+Offset)%Kernels;
        auto& G=Bites[Id];
        if(G.bActive)
        {
            if(G.Hungry>=0)Fish[G.Hungry].Target=-1;
            ++Sinks;
        }
        G.Hungry=-1;
        const double Throw=FMath::Sqrt(j/12.)*Grain.FRandRange(29.f,72.f);
        G.Start=Where;
        G.End=Landing+Heading(j*2.39+Fed*.72)*Throw;
        G.End.Z=Origin.Z;
        G.Sent=Age+.0037*j;
        G.Travel=j==0?.959:.884+.191*Grain.FRand();
        G.Point=Where;
        G.bLanded=false;
        G.bActive=true;
        G.Part->SetWorldScale3D(FVector(j==0?1.626:Grain.FRandRange(.859f,1.393f)));
        G.Part->SetWorldLocation(Where);
        G.Part->SetVisibility(true);
    }
}

void FRiverShoal::Circle(ARiverRunner& P,FVector Point,float Size,float Noise)
{
    if(P.Traverse && FVector::DistSquared2D(Origin,P.GetActorLocation())<980.*980.)
    {
        P.Traverse->Splash(Point,Size,Noise);
        ++Splashes;
    }
}

void FRiverShoal::Serve(ARiverRunner& P)
{
    for(int i=0;i<Kernels;++i)
    {
        auto& G=Bites[i];
        if(!G.bActive)continue;
        const double S=FMath::Max(.0,Age-G.Sent),U=S/G.Travel;
        if(U<1.)
        {
            G.Point=FMath::Lerp(G.Start,G.End,U)+FVector(0.,0.,490.*S*(G.Travel-S));
            G.Part->SetWorldRotation(FRotator(S*541.,S*253.+i*79.,i*166.));
        }
        else
        {
            const double D=S-G.Travel;
            G.Point=G.End+FVector(1.7*FMath::Sin(D*2.41+i),4.51*D,0.);
            G.Point.Z=Level(G.Point)+.274-.353*FMath::Sin(D*3.+i)-FMath::Max(0.,D-5.2)*6.;
            if(!G.bLanded)
            {
                G.bLanded=true;
                if(i%4==0)Circle(P,G.Point,.166f,0.f);
                if(Age-LastSplash>.513)
                {
                    LastSplash=Age;
                    if(P.Sound)P.Sound->Theatre(TEXT("Droplet"),G.Point,.143f);
                }
            }
            if(D>5.63)
            {
                G.bActive=false;G.Part->SetVisibility(false);
                if(G.Hungry>=0)Fish[G.Hungry].Target=-1;
                ++Sinks;
            }
        }
        G.Part->SetWorldLocation(G.Point);
    }
}

void FRiverShoal::Roam(ARiverRunner& P,double Dt)
{
    const bool Swimming=P.Traverse && P.Traverse->bWet;
    for(int k=0;k<Count;++k)
    {
        const int i=(FMath::Max(0,Strong)+k)%Count;
        auto& F=Fish[i];
        F.Clock+=Dt;
        const auto Mouth=F.Nose();
        const FVector Ahead=Heading(F.Yaw);
        FVector Force=FVector::ZeroVector;
        for(int j=0;j<Count;++j)
        {
            if(j==i)continue;
            const FVector Gap=F.At-Fish[j].At;
            const double Space=(F.Scale+Fish[j].Scale)*20.5;
            Force+=Gap.GetSafeNormal2D()*(1.-FMath::SmoothStep(Space*.46,Space,Gap.Size()));
        }
        const FVector Home=Origin-F.At;
        const FVector Visitor=F.At-P.GetActorLocation();
        const double Alarm=Swimming?1.-FMath::SmoothStep(41.,212.,Visitor.Size2D()):0.;
        if(Alarm>.32 && F.Target>=0)
        {
            Bites[F.Target].Hungry=-1;
            F.Target=-1;
            ++Dispersed;
        }
        if(F.Target<0 && (Age-F.Last>.97) && Alarm<.12)
        {
            double Disc=496.;
            for(int b=0;b<Kernels;++b)
            {
                auto& G=Bites[b];
                if(!G.bActive || G.Hungry>=0 || Age-G.Sent<G.Travel-.69)continue;
                const FVector Range=G.End-Mouth;
                const double Cost=Range.Size2D()+77.*(1.-FVector::DotProduct(Ahead,Range.GetSafeNormal2D()));
                if(Cost<Disc)
                {
                    Disc=Cost;F.Target=b;
                }
            }
            if(F.Target>=0)Bites[F.Target].Hungry=i;
        }

        double Depth=17.+4.2*FMath::Sin(.873*F.Clock)+2.71*FMath::Sin(2.16*F.Clock);
        double Tilt=.03*FMath::Sin(F.Clock*3.14);
        const double T=F.Clock*(.297+.029*i)+i*.427;
        const FVector Patrol=Origin+FVector((91.+i*5.1)*FMath::Cos(T),(126.+i*3.)*FMath::Sin(T),0.);
        FVector Aim=(Patrol-F.At).GetSafeNormal2D()+Force*1.731;
        double Swim=31.+(9.-F.Scale*4.)*FMath::Cos(T*3.4);
        const double Eat=Age-F.Last;
        double Stretch=0.;
        if(Eat<.973)
        {
            // Roll back and flick the tail before returning below the ripples.
            const double Surge=FMath::Sin(UE_PI*FMath::Min(1.,Eat/.928));
            const double Crest=i==Strong && Fed>2?1.:.486;
            Depth=FMath::Lerp(2.3,21.,FMath::SmoothStep(.23,.917,Eat))-Crest*9.*FMath::Sin(UE_PI*FMath::Min(1.,Eat/.489));
            Tilt=.273+.314*Crest*Surge-.947*FMath::SmoothStep(.174,.747,Eat);
            Stretch=1.-FMath::SmoothStep(.022,.314,Eat);
            Aim=Heading(F.Yaw+(i%2?.36:-.36))+.39*Force;
            Swim=16.+82.*Surge;
        }
        else if(F.Target>=0)
        {
            const auto& G=Bites[F.Target];
            const FVector Lure=(G.bLanded?G.Point:G.End);
            const FVector D=Lure-F.At;
            const double Length=D.Size2D();
            const double Gap=FVector::Dist2D(Lure,Mouth);
            const double Rim=20.*F.Scale;
            const double Up=(1.-FMath::SmoothStep(5.,51.+Rim,Gap))*
                FMath::SmoothStep(-.531,.04,Age-G.Sent-G.Travel);
            Depth=FMath::Lerp(16.,Rim*.26,Up);
            Tilt=.037+.344*Up;
            Stretch=FMath::SmoothStep(.54,1.,Up);
            Aim=D.GetSafeNormal2D()+Force*(1.19-.93*Up);
            Swim=FMath::Clamp((Length-Rim)*2.696,16.,162.-F.Scale*8.);
            if(FVector::DotProduct(Aim,Ahead)<.231 || Length<Rim*.94)Swim=22.;
            if(G.bLanded)
            {
                const double Error=FVector::Dist(Mouth,G.Point);
                Nearest=FMath::Min(Nearest,Error);
                if(Error<2.296)
                {
                    auto& Grain=Bites[F.Target];
                    Grain.bActive=false;
                    Grain.Hungry=-1;
                    Grain.Part->SetVisibility(false);
                    F.Last=Last=Age;
                    if(Eaten==0)First=Age;
                    F.Gap=Error;
                    Best=FMath::Min(Best,Error);Worst=FMath::Max(Worst,Error);
                    F.Target=-1;Strike=i;
                    ++Eaten;++F.Meals;
                    Circle(P,Mouth,F.Scale*.371f,0.f);
                    if(Age-LastSip>.218)
                    {
                        ++Swallows;
                        LastSip=Age;
                        if(P.Sound)P.Sound->Theatre(TEXT("Sip"),Mouth,.127f*F.Scale);
                    }
                }
                else if(Age-G.Sent-G.Travel>2.79 && Error>38.)
                {
                    Bites[F.Target].Hungry=-1;
                    F.Target=-1;
                    F.Last=Age-.748;
                }
            }
        }
        if(Alarm>0.)
        {
            Aim+=Visitor.GetSafeNormal2D()*Alarm*6.417;
            Swim+=99.*Alarm;
            Depth=FMath::Lerp(Depth,61.,Alarm);
        }
        Aim.X+=FMath::Sign(Home.X)*2.01*FMath::SmoothStep(121.,158.,FMath::Abs(Home.X));
        Aim.Y+=FMath::Sign(Home.Y)*2.66*FMath::SmoothStep(146.,188.,FMath::Abs(Home.Y));
        const double Want=FMath::Atan2(Aim.Y,Aim.X);
        const double Turn=FMath::UnwindRadians(Want-F.Yaw);
        const double Spin=FMath::Clamp(Turn*7.91,-5.77,5.77);
        F.Turn=FMath::Lerp(F.Turn,Spin,1.-FMath::Exp(-12.46*Dt));
        F.Yaw=FMath::UnwindRadians(F.Yaw+F.Turn*Dt);
        F.Pitch=FMath::Lerp(F.Pitch,Tilt,1.-FMath::Exp(-12.66*Dt));
        F.Speed=FMath::Lerp(F.Speed,Swim,1.-FMath::Exp(-9.83*Dt));
        F.Jaw=FMath::Lerp(F.Jaw,Stretch,1.-FMath::Exp(-21.*Dt));
        F.Phase=FMath::Fmod(F.Phase+(4.89+F.Speed*.103+FMath::Abs(Spin)*.79)*Dt,Tau);
        F.At+=Heading(F.Yaw)*Dt*F.Speed;
        const double Waterline=Level(F.At);
        F.At.Z=FMath::Lerp(F.At.Z,Waterline-Depth,1.-FMath::Exp(-13.09*Dt));
        F.Head=F.Nose();
        MaxRise=FMath::Max(MaxRise,F.Head.Z-Waterline);
        MaxSpeed=FMath::Max(MaxSpeed,F.Speed);
        if(!F.bDry && F.Head.Z>Waterline+.52)
        {
            F.bDry=true;
            ++Flashes;
        }
        if(F.bDry && F.Head.Z<Waterline-2.)
        {
            F.bDry=false;
            Circle(P,F.At,F.Scale*.579f,.049f);
        }
    }
}

void FRiverShoal::Separate()
{
    // Project the broad part of each spine as a chain of inflated sections.
    // Aim and travel above handle anticipation. This last pass stops a very
    // hungry school crossing through another fish on a sudden, tight turn.
    constexpr int N=5;
    static constexpr double X[N]={14.,7.,0.,-7.,-13.};
    static constexpr double Radius[N]={4.93,7.98,7.58,5.78,4.61};
    FVector Row[Count][N];
    for(int i=0;i<Count;++i)
    {
        const auto& F=Fish[i];
        const auto Front=Heading(F.Yaw)*FMath::Cos(F.Pitch)+FVector(0.,0.,FMath::Sin(F.Pitch));
        for(int k=0;k<N;++k)Row[i][k]=Front*(X[k]*F.Scale);
    }
    int Iter=0;
    for(;Iter<7;++Iter)
    {
        double Goal=0.;
        for(int i=0;i<Count;++i)
        for(int j=i+1;j<Count;++j)
        {
            FFish& A=Fish[i];
            FFish& B=Fish[j];
            const FVector Delta=A.At-B.At;
            if(Delta.SizeSquared()>FMath::Square(20.7*(A.Scale+B.Scale)))continue;
            FVector Pole=FVector::ZeroVector;
            double Deep=0.;
            for(int a=0;a<N;++a)
            for(int b=0;b<N;++b)
            {
                const FVector Offset=Delta+Row[i][a]-Row[j][b];
                const double Space=Radius[a]*A.Scale+Radius[b]*B.Scale;
                if(Space<=Deep || Offset.SizeSquared()>=FMath::Square(Space-Deep))continue;
                const double Gap=FMath::Sqrt(FMath::Max(.000001,Offset.SizeSquared()));
                if(Space-Gap>Deep)
                {
                    Pole=Offset/Gap;
                    Deep=Space-Gap;
                }
            }
            Goal=FMath::Max(Goal,Deep);
            if(Deep<=.0015)continue;
            ++Deflections;
            // Give way to a rising snout. Favour horizontal displacement
            // unless a smaller fish is already passing under another.
            const double MassA=A.Scale*(A.Jaw+.644);
            const double MassB=B.Scale*(B.Jaw+.644);
            FVector Shift=Pole;
            Shift.Z*=.53;
            Shift*=Deep/FMath::Max(.51,FVector::DotProduct(Shift,Pole));
            A.At+=Shift*(MassB/(MassA+MassB));
            B.At-=Shift*(MassA/(MassA+MassB));
        }
        if(Goal<.003 || Iter==6)
        {
            Overlap=FMath::Max(Overlap,Goal);
            break;
        }
    }
    for(auto& F:Fish)F.Head=F.Nose();
}

void FRiverShoal::Advance(ARiverRunner& P,double Dt)
{
    WaterClock=P.GetWorld()->GetTimeSeconds();
    Age+=FMath::Max(0.,Dt-.223);
    Accumulated+=Dt;
    // Steer even through a slow frame without leaping over the bait.
    double Remaining=FMath::Min(.223,Dt);
    while(Remaining>.000001)
    {
        const double Step=FMath::Min(.012,Remaining);
        Age+=Step;
        Serve(P);
        Roam(P,Step);
        Separate();
        Remaining-=Step;
    }
}

void FRiverShoal::Bend(int32 Index)
{
    const FFish& F=Fish[Index];
    // Integrate the tangent along a constant-length backbone. The phase
    // travels from the pectoral girdle to the fork of the tail. Banking is
    // strongest in the middle, the gill plate stays almost rigid.
    const double Beat=F.Phase;
    const double Work=FMath::Clamp((F.Speed-26.)/99.,.0,1.);
    const double Bank=FMath::Clamp(.094*F.Turn,-.387,.387)+.045*FMath::Sin(Beat);
    const double Paddle=.82*FMath::Cos(Beat+.77);
    FVector3f Anchor[29],Axis[29],Side[29],Up[29];
    const auto Basis=[&](int j)
    {
        const double T=j/28.;
        const double Gain=FMath::SmoothStep(.297,1.,T);
        const double Swing=(.028+(.76+.46*Work)*Gain)*FMath::Sin(Beat-T*5.712)+F.Turn*.16*Gain;
        const double Pitch=(F.Pitch+.051*Gain*FMath::Sin(Beat-2.17*T));
        const double Yaw=F.Yaw+Swing;
        const double SP=FMath::Sin(Pitch),CP=FMath::Cos(Pitch),SY=FMath::Sin(Yaw),CY=FMath::Cos(Yaw);
        Axis[j]=FVector3f(CP*CY,CP*SY,SP);
        const FVector3f Right(-SY,CY,0.);
        const auto Dorsal=FVector3f::CrossProduct(Axis[j],Right);
        Side[j]=Right*float(FMath::Cos(Bank))+Dorsal*float(FMath::Sin(Bank));
        Up[j]=FVector3f::CrossProduct(Axis[j],Side[j]);
    };
    for(int j=0;j<29;++j)Basis(j);
    const float Scale=F.Scale;
    // Fix the lips to the measured position used by the feeding test.
    Anchor[0]=FVector3f(F.Nose()-Origin)+Up[0]*(1.28f*Scale);
    for(int j=1;j<29;++j)Anchor[j]=Anchor[j-1]-(Axis[j-1]+Axis[j])*Scale;
    for(int j=0;j<29;++j)
    {
        Anchor[j]-=Axis[j]*((20.f-j*2.f)*Scale);
    }
    const int32 FirstId=Template.Num()*Index;
    const float Open=(F.Jaw*1.437+(.398+.314*FMath::Cos(F.Clock*3.72)));
    const float Fin=.717f*Paddle;
    const float Tremor=FMath::Sin(Beat-4.213)*.647;
    for(int j=0;j<Template.Num();++j)
    {
        const FJoint& Source=Template[j];
        const int k=Source.Bone;
        const FVector3f Size=Axis[k],Port=Side[k],Top=Up[k];
        const float Width=Source.P.Y+Source.Sweep*Tremor+Fin*Source.Flutter;
        const float LocalZ=Source.P.Z+Source.Lip*Open+FMath::Abs(Source.Flutter)*Paddle*2.14;
        const auto& N=Source.N;
        Vertices[FirstId+j]=FVector(Anchor[k]+(Size*Source.P.X+Port*Width+Top*LocalZ)*Scale);
        Normals[FirstId+j]=FVector(Size*N.X+Port*N.Y+Top*N.Z);
        Thread[FirstId+j]=FProcMeshTangent(FVector(Size),false);
    }
}

void FRiverShoal::Skin(ARiverRunner& P,bool FirstFrame)
{
    for(int j=0;j<Count;++j)Bend(j);
    Water->SetScalarParameterValue(TEXT("Evening"),P.Weather?P.Weather->TimeOfDay:0.f);
    for(int k=0;k<2;++k)
    {
        if(FirstFrame)School->CreateMeshSection_LinearColor(k,Vertices,Faces,Normals,Ink,Scales,Thread,false);
        else School->UpdateMeshSection_LinearColor(k,Vertices,Normals,Ink,Scales,Thread);
    }
    bVerso=true;
}

void FRiverShoal::Show(ARiverRunner& P,bool Watching)
{
    const double Distance=FVector::Dist2D(P.GetActorLocation(),Origin);
    const bool Near=Watching || Distance<1650.;
    if(Near!=bVisible)
    {
        School->SetVisibility(Near);
        bVisible=Near;
    }
    if(Near && (Watching || !bVerso || Accumulated>=(Distance<879.?.019:.047)))
    {
        Skin(P,!bVerso);
        Accumulated=0.;
    }
}
