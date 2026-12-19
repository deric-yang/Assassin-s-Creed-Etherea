#include "RiverGrain.h"
#include "RiverTraffic.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverPassage.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "RiverMotion.h"
#include "GrainLayout.inl"
#include "GrainBells.inl"
#include "RiverSound.h"
#include "Kismet/GameplayStatics.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Sound/SoundBase.h"

namespace Grain
{
    constexpr int32 Width=15;
    // At the north rail clear of the pastry cook and the lamp stall.
    const FVector At(468.,-346.,420.);
    void Cut(const ARiverRunner& P)
    {
        if(auto* C=Cast<APlayerController>(P.GetController()))
            if(C->PlayerCameraManager)C->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
    UStaticMeshComponent* Block(ARiverTraffic& Owner,USceneComponent* Parent,const FVector& P,const FVector& Size,bool Cylinder=false)
    {
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,Cylinder?
            TEXT("/Engine/BasicShapes/Cylinder.Cylinder"):TEXT("/Engine/BasicShapes/Cube.Cube"));
        auto* C=River::Movable<UStaticMeshComponent>(&Owner,Parent);
        C->SetStaticMesh(Mesh);
        C->SetRelativeLocation(P);
        C->SetRelativeScale3D(Size*.01);
        return C;
    }
}
FRiverGrain* FRiverGrain::Find(const ARiverRunner& P)
{
    return P.Crowd && P.Crowd->Traffic?&P.Crowd->Traffic->Grain:nullptr;
}
bool FRiverGrain::StudyRig()
{
    return FParse::Param(FCommandLine::Get(),TEXT("GrainBlocks")) ||
           FParse::Param(FCommandLine::Get(),TEXT("RiverTrial"));
}
void FRiverGrain::Init(ARiverTraffic& Owner,FCanalBoat& B)
{
    TArray<uint8> Data;
    // Header stores the two punt windows computed from the complete swept hull.
    if(!B.Hull || !FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("River/Data/TidePath.bin"))) ||
       Data.Num()<72 || FMemory::Memcmp(Data.GetData(),"BHT1",4))return;
    uint32 Count[2];float D[15];
    FMemory::Memcpy(Count,Data.GetData()+4,sizeof(Count));
    FMemory::Memcpy(D,Data.GetData()+12,sizeof(D));
    if(!Count[0] || Count[0]>30000 || Count[1]!=Grain::Width ||
        Data.Num()!=72+int32(Count[0]+1)*Grain::Width*int32(sizeof(float)))return;
    Frames=Count[0];Curve.SetNumUninitialized((Frames+1)*Grain::Width);
    FMemory::Memcpy(Curve.GetData(),Data.GetData()+72,Data.Num()-72);
    Loop=D[0];First=D[1];Start=D[2];End=D[3];Angle=D[4];
    Hinge=FVector(D[5],D[6],D[7]);Iron=FVector(D[8],D[9],D[10]);
    Reserved[0]=FVector2D(D[11],D[12]);Reserved[1]=FVector2D(D[13],D[14]);
    if(Loop<140. || End<=Start || Angle<=65.)return;
    if(!ReadLenses(TEXT("SwiftEyes.bin"),"SWI1",Start,End))return;
    Lane=&Owner;
    bBlocks=StudyRig();
    if(!bBlocks)
    {
        Staff=River::Item(&Owner,B.Hull,TEXT("TidePole"));
        Wheel=River::Item(&Owner,B.Hull,TEXT("TideCrab"));
        Shaft=River::Item(&Owner,B.Hull,TEXT("TideSpar"));
        if(!Staff || !Wheel || !Shaft)return;
        // Position of the sphere centre in the exported local pole mesh.
        StaveSpan=Staff->GetStaticMesh()->GetBoundingBox().Max.X-4.5;
        if(FMath::Abs(StaveSpan-424.4)>.015)return;
        for(int32 I=0;I<16;++I)
        {
            auto* C=River::Item(&Owner,Shaft,FString::Printf(TEXT("TideFold%02d"),I+1));
            if(!C)return;
            Leaves.Add(C);
        }
        for(int32 I=0;I<9;++I)
        {
            auto* C=River::Item(&Owner,Shaft,TEXT("TideBatten"));
            if(!C)return;
            Yards.Add(C);
        }
        for(int32 I=0;I<2;++I)
        {
            auto* C=River::Item(&Owner,Shaft,TEXT("TideLine"));
            if(!C)return;
            Lines.Add(C);
        }
        // Centres just outside the wet paper. Light follows the roll of the hull.
        auto Wick=[&](FVector Where,float Level,float Radius)
        {
            auto* L=NewObject<UPointLightComponent>(&Owner);
            Owner.AddInstanceComponent(L);
            L->SetupAttachment(B.Hull);
            L->SetMobility(EComponentMobility::Movable);
            L->SetRelativeLocation(Where);
            L->SetLightColor(FLinearColor(1.f,.408f,.137f));
            L->SetCastShadows(false);
            L->SetIntensityUnits(ELightUnits::Lumens);
            L->SetIntensity(Level);
            L->SetSourceRadius(16.f);
            L->SetSoftSourceRadius(21.f);
            L->SetAttenuationRadius(Radius);
            L->MaxDrawDistance=4370.f;
            L->MaxDistanceFadeRange=630.f;
            L->RegisterComponent();
            ++Lamps;
        };
        Wick(FVector(477.,78.,202.),273.,346.);
        Wick(FVector(234.,-122.,224.),226.,308.);
        Wick(FVector(-16.,82.,139.),142.,285.);
        Wick(FVector(-16.,-82.,139.),106.,236.);
        Wick(FVector(-441.,-89.,154.),97.,207.);
        Wick(FVector(-440.,91.,154.),113.,206.);
        bReady=true;
        return;
    }
    if(B.Mast)B.Mast->SetVisibility(false);
    // First sweep uses only envelope proxies. All transforms are local to
    // the heaving hull except for the iron contact target on the bridge.
    Staff=Grain::Block(Owner,B.Hull,FVector::ZeroVector,FVector(7.,7.,424.4),true);
    Shaft=Grain::Block(Owner,B.Hull,Hinge,FVector(17.,17.,694.),true);
    Cloth=Grain::Block(Owner,B.Hull,Hinge,FVector(9.,295.,461.));
    Badge=Grain::Block(Owner,Owner.GetRootComponent(),Iron+FVector(0.,0.,6.),FVector(25.,15.,4.));
    bReady=Staff && Shaft && Cloth;
}
bool FRiverGrain::Place(const ARiverRunner& P) const
{
    const FVector Feet=P.GetActorLocation()-FVector(0.,0.,92.);
    return bReady && FMath::Abs(Feet.Z-Grain::At.Z)<43. && FVector::Dist2D(Feet,Grain::At)<141. &&
        (!P.Passage || P.Passage->Phase==EPuntPhase::Alongside);
}
bool FRiverGrain::Use(ARiverRunner& P)
{
    if(!Place(P))return false;
    // Advance the entire fleet to the next sailing together. The lane clock
    // is independent of street life and the rain. Never move a travelling punt.
    P.SetActorRotation(FRotator(0.,-90.,0.));
    if(P.Crowd)P.Crowd->ClearHearing();
    P.NoteTime=0.f;
    P.BeginMove(ERunnerMove::Grain,float(End-Start),P.GetActorLocation());
    bGuided=true;
    LastLens=INDEX_NONE;
    Seen=0;
    ++Tours;
    Braced=Stops=Clear=Down=Reopened=0;
    Contact=Still=PoleLength=Slip=Seam=CapSlip=0.;
    RigSamples=Hands[0]=Hands[1]=LockedPegs=LinesPlayed=0;
    Grip[0]=Grip[1]=Spread=PegGap=0.;
    Lane->Sailing=Start;
    Lane->UpdateTraffic();
    Stems=DirectedReads=0;
    WakeRest=Residual=FastWash=0;
    if(P.Sound)
    {
        const FName Names[]={TEXT("RiverSwift"),TEXT("Belay"),TEXT("ArchWake")};
        const float Gains[]={.421f,.459f,.419f};
        for(int32 I=0;I<3;++I)
            if(USoundBase* Sound=P.Sound->Samples.FindRef(Names[I]))
            {
                Score[I]=UGameplayStatics::SpawnSound2D(&P,Sound,Gains[I],1.f,0.f,nullptr,false,true);
                if(Score[I].IsValid())++Stems;
            }
    }
    Grain::Cut(P);
    return true;
}
void FRiverGrain::Release(ARiverRunner& P)
{
    if(!bGuided)return;
    bGuided=false;
    if(P.Crowd)P.Crowd->ClearHearing(.093f);
    for(auto& Part:Score)
    {
        if(auto* Track=Part.Get())Track->FadeOut(.236f,0.f);
        Part.Reset();
    }
    if(P.MoveTime>=P.MoveDuration)++Arrived;
    else ++Left;
    if(P.GetController())P.GetController()->SetControlRotation(FRotator(-17.,Arrived?92.:-90.,0.));
    if(Arrived)P.SetActorRotation(FRotator(0.,92.,0.));
    Grain::Cut(P);
}
float FRiverGrain::Delay(bool bGoingBack) const
{
    const FVector2D& W=Reserved[bGoingBack?1:0];
    return (Phase>W.X-.002 && Phase<W.Y)?float(W.Y-Phase):0.f;
}
void FRiverGrain::Pleat()
{
    if(Truss==LastTruss)return;
    LastTruss=Truss;
    double Z=Swift::Height;
    for(int32 J=0;J<8;++J)
    {
        const double W=FMath::Clamp(Truss*1.378-(7-J)*.054,0.,1.);
        const double H=FMath::Lerp(Swift::Drop,Swift::Close,W*W*(3.-2.*W));
        const double A=FMath::Acos(.5*H/Swift::Leaf);
        const FVector Hem(Swift::Reach,0.,Z);
        Yards[J]->SetRelativeLocation(Hem);
        Leaves[2*J]->SetRelativeLocationAndRotation(Hem,FRotator(FMath::RadiansToDegrees(A),0.,0.));
        Leaves[2*J+1]->SetRelativeLocationAndRotation(
            Hem+FVector(Swift::Leaf*FMath::Sin(A),0.,-H*.5),FRotator(-FMath::RadiansToDegrees(A),0.,0.));
        Z-=H;
    }
    Yards[8]->SetRelativeLocation(FVector(Swift::Reach,0.,Z));
    for(int32 J=0;J<2;++J)
    {
        Lines[J]->SetRelativeLocation(FVector(Swift::Reach-2.4,J?135.2:-135.2,Z));
        Lines[J]->SetRelativeScale3D(FVector(1.,1.,(Swift::Height+6.3-Z)*.01));
    }
}
void FRiverGrain::Pose(FCanalBoat& B,double Time)
{
    Phase=FMath::Fmod(Time-First,Loop)+First;
    const double T=(Phase-First)*Frames/Loop;
    const int32 K=FMath::Clamp(FMath::FloorToInt(T),0,Frames-1);
    const double U=T-K;
    auto Value=[&](int J){return FMath::Lerp(double(Curve[K*Grain::Width+J]),double(Curve[(K+1)*Grain::Width+J]),U);};
    auto Point=[&](int J){return FVector(Value(J),Value(J+1),Value(J+2));};
    B.Location=Point(0);
    if(B.Location.Y>=14020.)B.Location.Y-=28040.;
    Pace=float(Value(5));Fold=float(Value(6));Truss=float(Value(7));High=float(Value(8));
    B.Lean=Fold;
    B.Hull->SetWorldLocationAndRotation(B.Location,FRotator(Value(3),90.,Value(4)));
    Butt=Point(9);Tip=Point(12);
    const FVector Span=Tip-Butt;
    const FQuat A=FRotator(Angle*Fold,0.,0.).Quaternion();
    if(bBlocks)
    {
        Staff->SetRelativeLocationAndRotation((Butt+Tip)*.5,FQuat::FindBetweenNormals(FVector::UpVector,Span.GetSafeNormal()));
        Shaft->SetRelativeLocationAndRotation(Hinge+A.RotateVector(FVector(0.,0.,347.)),A);
        const double Height=461.-421.*Truss;
        Cloth->SetRelativeScale3D(FVector(.09,2.95,Height*.01));
        Cloth->SetRelativeLocationAndRotation(Hinge+A.RotateVector(FVector(8.,0.,628.-Height*.5)),A);
    }
    else
    {
        Staff->SetRelativeLocationAndRotation(Butt,FQuat::FindBetweenNormals(FVector::ForwardVector,Span.GetSafeNormal()));
        Shaft->SetRelativeLocationAndRotation(Hinge,A);
        Wheel->SetRelativeLocationAndRotation(Swift::Drum,FRotator(0.,0.,360.*Turns()));
        Pleat();
    }
    if(B.Wake)
    {
        B.Wake->SetVisibility(Pace>8.f);
        const double Flow=FMath::Clamp(Pace/182.,.036,1.14);
        B.Wake->SetWorldScale3D(FVector(Flow,FMath::Sqrt(Flow),1.));
        B.Wake->SetWorldLocationAndRotation(FVector(B.Location.X,B.Location.Y-(1.-Flow)*524.,-185.4),FRotator(0.,90.,0.));
    }
    if(bGuided)Measure(B);
}
float FRiverGrain::SpentWater() const
{
    // Use the same curve for the afterbody, 2.18 s behind. This also
    // preserves the wake when the fleet moves to the next sailing.
    const double X=FMath::Fmod(Phase-First+Loop-2.18,Loop)*Frames/Loop;
    const int K=FMath::Clamp(FMath::FloorToInt(X),0,Frames-1);
    return .01f*FMath::Lerp(Curve[K*Grain::Width+5],Curve[(K+1)*Grain::Width+5],float(X-K));
}
void FRiverGrain::Measure(const FCanalBoat& B)
{
    const FVector Aim=B.Hull->GetComponentTransform().TransformPosition(Tip);
    const FVector Cap=bBlocks?Aim:Staff->GetComponentTransform().TransformPosition(FVector(StaveSpan,0.,0.));
    if(!bBlocks)
    {
        CapSlip=FMath::Max(CapSlip,FVector::Dist(Aim,Cap));
        const FVector Foot(0.,0.,-Swift::Leaf);
        for(int32 J=0;J<8;++J)
        {
            const auto& A=Leaves[2*J]->GetComponentTransform();
            const auto& Btm=Leaves[2*J+1]->GetComponentTransform();
            Seam=FMath::Max(Seam,FVector::Dist(A.GetLocation(),Yards[J]->GetComponentLocation()));
            Seam=FMath::Max(Seam,FVector::Dist(A.TransformPosition(Foot),Btm.GetLocation()));
            Seam=FMath::Max(Seam,FVector::Dist(Btm.TransformPosition(Foot),Yards[J+1]->GetComponentLocation()));
        }
        ++RigSamples;
    }
    if(Phase>15.04 && Phase<20.06)
    {
        Contact=FMath::Max(Contact,FVector::Distance(Cap,Iron));
        ++Braced;
    }
    if(Phase>15.07 && Phase<21.13)
    {
        Still=FMath::Max(Still,FMath::Abs(B.Location.Y+1015.));
        ++Stops;
    }
    if(Phase>21.28 && Phase<33.3)
    {
        Slip=FMath::Max(Slip,FMath::Abs(1.-double(Fold)));
        ++Down;
    }
    if(Phase>39.3 && Fold<.01f && Truss<.98f)++Reopened;
    PoleLength=FMath::Max(PoleLength,FMath::Abs(FVector::Dist(Butt,Tip)-424.4));
    if(FMath::Abs(B.Location.Y)<530. && Fold>.999f)++Clear;
}
int32 FRiverGrain::Speaker() const
{
    return bGuided && LinesPlayed<6 && Phase>=SwiftCalls::When[LinesPlayed]?SwiftCalls::Who[LinesPlayed]:0;
}
float FRiverGrain::ArmPhase() const
{
    // The first two seconds contain a complete shoulder breath with the stave down.
    if(Phase>=3. && Phase<=39.)return float((Phase-3.)/36.);
    const double Remainder=Loop-36.;
    const double Walk=Phase<3.?Phase+Loop-39.:Phase-39.;
    return float(FMath::Frac(Walk*59./Remainder)/18.);
}
void FRiverGrain::Contacts(const ARiverRunner& P)
{
    if(!P.Crowd || bBlocks || !bGuided || Phase-Start<.28)return;
    for(const FResident& N:P.Crowd->Locals)
    {
        if(N.Serial<213 || N.Serial>214 || !N.Body || !N.Motion)continue;
        const int K=N.Serial-213;
        if(!N.Motion->Ready(K?TEXT("Windlass"):TEXT("ShoreUp")))continue;
        double Span=0.;
        for(int32 J=0;J<2;++J)
        {
            const FTransform T=N.Body->GetSocketTransform(J?TEXT("hand_r"):TEXT("hand_l"));
            const FVector Palm=T.TransformPosition(J?FVector(-9.8,-1.2,.9):FVector(9.8,-1.2,.5));
            double D=0.;
            if(!K)
            {
                const FVector V=Staff->GetComponentTransform().InverseTransformPosition(Palm);
                D=FVector::Dist(V,FVector(FMath::Clamp(V.X,0.,StaveSpan),0.,0.));
                Span+=J?V.X:-V.X;
            }
            else
            {
                const double U=FMath::Frac(Turns()*4.+(J?.5:0.));
                const double W=FMath::SmoothStep(.254,.383,U)*(1.-FMath::SmoothStep(.617,.746,U));
                const double A=(U-FMath::SmoothStep(.312,.688,U))*UE_DOUBLE_PI*.5;
                const double Radius=J?-34.6:34.6;
                const FVector Wanted=Swift::Drum+FVector(-16.9-15.4*W,-Radius*FMath::Cos(A),Radius*FMath::Sin(A));
                D=FVector::Dist(Palm,Lane->Fleet[0].Hull->GetComponentTransform().TransformPosition(Wanted));
                if(W<.0001)
                {
                    const FVector V=Wheel->GetComponentTransform().InverseTransformPosition(Palm);
                    double Error=999.;
                    for(int S=0;S<8;++S)
                    {
                        const double Q=S*UE_DOUBLE_PI*.25;
                        Error=FMath::Min(Error,FVector::Dist(V,FVector(-16.9,34.6*FMath::Cos(Q),34.6*FMath::Sin(Q))));
                    }
                    PegGap=FMath::Max(PegGap,Error);
                    ++LockedPegs;
                }
            }
            if(D>Grip[K] && D>1.4)
                UE_LOG(LogTemp,Display,TEXT("BIAN grip B%d t=%.3f side=%d palm=%s gap=%.3f"),N.Serial,Phase,J,*Palm.ToCompactString(),D);
            Grip[K]=FMath::Max(Grip[K],D);
            ++Hands[K];
        }
        if(!K)Spread=FMath::Max(Spread,FMath::Abs(Span-33.2));
    }
}
void FRiverGrain::View(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    Direct(P,Phase,Out);
}
