#include "RiverVeil.h"
#include "RiverJoinery.h"
#include "RiverMotion.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInterface.h"

namespace
{
    using namespace River;
    constexpr int W=36,H=23;
    constexpr int Stitch(int X,int Y) { return Y*(W+1)+X; }
    FVector Fold(double S,double T)
    {
        // Centimetres in the bind pose of the new hood. Two darts meet
        // beneath the nose, then soften into long bias folds over the collar.
        const double A=FMath::Abs(S),B=A*A;
        const double Fall=FMath::SmoothStep(.02,.67,T);
        const double Pleat=21.4*T-4.7*B+S*(1.92+3.7*T)+.6*FMath::Sin(S*5.7+T*3.);
        const double Sag=FMath::Cos(Pleat)*(.097+.564*Fall)+.195*FMath::Sin(11.*S+8.*T)*Fall;
        const double Dart=.98*FMath::Exp(-19.*B)*(1.-Fall);
        const double X=.065+(8.25+1.61*FMath::SmoothStep(.47,1.,T))*FMath::Sin(S*1.535);
        const double Y=8.93-1.02*Fall+2.94*T*T*T-(6.11-.48*T)*B-1.48*B*B+Dart+Sag;
        const double Z=166.31-1.72*FMath::Sin(2.95*A)+.64*B-
            (13.18-6.47*B+1.673*S+.57*FMath::Sin(8.*S+T))*T;
        return {X,Y,Z};
    }

    // Engraved gull and river reed. Model space +X points past the wrist.
    void Ornament(FHandwork& Case,FHandwork& Sliver)
    {
        const FFinish Iron(0x313A40,.82f,.32f),Blue(0x1B2937,.71f,.39f),Gilt(0xB39259,.74f,.38f);
        const FFinish Stud(0xDED3B6,.84f,.29f),Horn(0x553528,.13f,.68f),Jade(0x53796C,.23f,.28f);
        const FFinish Spine(0x667C8A,.85f,.25f),Hone(0xD5DFDD,.91f,.18f),Silver(0x9DAFB4,.87f,.23f);
        for(double X:{-16.21,-3.63})
        {
            // Leather lies against the oval vambrace, fitting the broad dorsal
            // face more tightly than the two side bones.
            auto Belt=[&](double A,double U)
            {
                return FVector(X+U,(X<-8.?-.74:-.36)+(X<-8.?4.63:4.36)*FMath::Sin(A),
                    (X<-8.?.45:.32)+(X<-8.?3.94:3.61)*FMath::Cos(A));
            };
            for(int I=0;I<36;I++)
            {
                double A=I*UE_DOUBLE_PI/18.,B=A+UE_DOUBLE_PI/18.;
                Case.Quad(Belt(A,-.62),Belt(A,.62),Belt(B,.62),Belt(B,-.62),Belt(A,0.)-FVector(X,0.,0.),Horn);
                for(double U:{-.61,.61})Case.Rod(Belt(A,U),Belt(B,U),.098,.098,Gilt,6,false);
            }
            Case.Box({X,0.,-3.89},{.64,1.64,1.01},Horn);
        }
        Case.Box({-9.67,0.,-5.37},{9.56,1.77,.49},Iron);
        Case.Box({-9.16,0.,-6.04},{8.92,1.57,.25},Blue);
        Case.Oval({-17.16,0.,-5.83},{2.71,1.89,.69},Blue,16,7);
        for(double S:{-1.,1.})
        {
            Case.Rod({-17.62,1.6*S,-6.07},{-.77,1.6*S,-6.07},.177,.219,Gilt,9);
            Case.Rod({-17.74,.998*S,-6.29},{-.84,.998*S,-6.29},.178,.131,Iron,9);
            for(double X:{-16.,-11.4,-3.2,-.74})
                Case.Oval({X,1.45*S,-6.24},{.23,.23,.215},Stud,10,6);
            for(int J=0;J<6;++J)
            {
                const double X=-12.+J*1.54;
                Case.Wire({{X,0.,-6.37},{X+.69,.47*S,-6.36},{X+.98,.93*S,-6.34}},.071,Gilt,6);
            }
            Case.Box({-.51,1.72*S,-5.69},{.42,.46,.91},Iron);
        }
        Case.Oval({-14.8,0.,-6.33},{1.81,1.12,.31},Gilt,15,6);
        Case.Oval({-14.8,0.,-6.57},{1.316,.82,.259},Jade,15,6);
        Case.Box({-.51,0.,-6.46},{.44,1.9,.23},Gilt);
        for(int Side:{-1,1})for(int Face:{-1,1})
        {
            auto At=[&](int Row,int Col)->FVector
            {
                const double X[]={0.,2.16,13.5,18.91,22.13};
                const double B[]={.89,1.19,.88,.54,.015};
                const double Z[]={.34,.418,.257,.146,.032};
                return FVector(X[Row],B[Row]*Side*(Col==0?0.:Col==1?.223:Col==2?.735:1.),
                    Face*Z[Row]*(Col==0?1.:Col==1?.63:Col==2?.42:.0));
            };
            for(int J=0;J<4;++J)for(int K=0;K<3;++K)
                Sliver.Quad(At(J,K),At(J+1,K),At(J+1,K+1),At(J,K+1),{0.,0.,double(Face)},
                            K==0?Spine:K==1?Silver:Hone);
        }
    }
}
URiverVeil::URiverVeil(const FObjectInitializer& Init):Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
    SetLightingChannels(true,true,false);
    SetCastShadow(true);
}
void URiverVeil::Cut()
{
    auto* Body=CastChecked<ARiverRunner>(GetOwner())->GetMesh();
    const auto& Rig=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
    HeadInv=Rig.GetBoneAbsoluteTransform(Body->GetBoneIndex("head")).Inverse();
    ArmInv=Rig.GetBoneAbsoluteTransform(Body->GetBoneIndex("lowerarm_l")).Inverse();
    AddTickPrerequisiteComponent(Body);
    SetAbsolute(true,true,true);
    TArray<int32> Triangles;
    for(int Y=0;Y<=H;++Y)for(int X=0;X<=W;++X)
    {
        const double S=2.*X/W-1.,T=double(Y)/H;
        const FVector P=Fold(S,T);
        const double Loose=FMath::SmoothStep(.012,1.,T)*(1.-.85*FMath::SmoothStep(.64,1.,FMath::Abs(S)));
        const int I=Cloth.Add({P,P,P,Loose});
        V.Add(P);N.Add(FVector::YAxisVector);Tangents.Emplace(FVector::XAxisVector,false);
        // The stitch pattern travels with the cloth. Metallic trim belongs
        // to the bracer alone, irrespective of the colour of this edge.
        Grain.Emplace(double(X)/W,T);
        if(X && Y)Triangles.Append({I-W-2,I-1,I,I-W-2,I,I-W-1});
        auto Link=[&](int DX,int DY,double Strength)
        {
            if(Y+DY<0 || X+DX<0 || X+DX>W)return;
            const int K=Stitch(X+DX,Y+DY);
            if(Cloth[K].Free+Loose>.00001)Threads.Add({K,I,FVector::Dist(P,Cloth[K].Rest),Strength});
        };
        Link(-1,0,.96);Link(0,-1,.98);Link(-1,-1,.43);Link(1,-1,.43);
        Link(-2,0,.56);Link(0,-2,.37);
    }
    const TArray<FVector2D> Empty;
    CreateMeshSection_LinearColor(0,V,Triangles,N,Grain,Empty,Empty,Empty,{},Tangents,false,false);
    SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_Crossgrain")));
    FHandwork Plate,Blade;
    Ornament(Plate,Blade);
    Rails=Plate.Make(GetOwner(),Body,true);
    Edge=Blade.Make(GetOwner(),Body,true);
    Rails->SetLightingChannels(true,true,false);
    Edge->SetLightingChannels(true,true,false);
    Edge->SetVisibility(false);
}
void URiverVeil::Simulate(const FTransform& Face,double HStep,bool Reset,double Wet)
{
    const FVector Front=Face.GetUnitAxis(EAxis::Y);
    const FVector Wind(51.+31.*FMath::Cos(Phase*1.7),44.*FMath::Cos(Phase*2.4),-981.);
    const auto ToWorld=[&](FVector Local){return Face.TransformPosition(Local);};
    for(auto& Point:Cloth)
    {
        const auto Here=ToWorld(Point.Rest);
        if(Point.Free<.00001 || Reset)
        {
            Point.Now=Point.Prev=Here;
            continue;
        }
        const double Fluttering=FMath::Sin(Phase*4.6+Point.Rest.X*.52+Point.Free*1.91);
        const FVector Velocity=(Point.Now-Point.Prev)*(HStep/LastStep)*FMath::Exp(-HStep*(11.+Wet*8.5));
        Point.Prev=Point.Now;
        Point.Now+=Velocity+(Wind+Front*(93.+137.*Fluttering))*HStep*HStep;
    }
    for(int Pass=0;Pass<4;Pass++)
    {
        for(int I=0;I<Threads.Num();I++)
        {
            const auto& Yarn=Threads[(Pass%2)?Threads.Num()-1-I:I];
            auto& A=Cloth[Yarn.A];
            auto& B=Cloth[Yarn.B];
            FVector D=B.Now-A.Now;
            const double L=D.Size();
            if(L<.00001)continue;
            D*=((1.-Yarn.Rest/L)*Yarn.Hold/(A.Free+B.Free));
            A.Now+=D*A.Free;B.Now-=D*B.Free;
        }
        for(auto& Point:Cloth)
        {
            const double Loose=Point.Free;
            if(Loose<.00001)continue;
            const FVector Where=ToWorld(Point.Rest);
            FVector Error=Point.Now-Where;
            // The back stop follows the jaw. The nose and cheek seams never float.
            const double Limit=.016+Loose*(2.86-.84*Wet);
            const double Depth=Front.Dot(Error);
            Error+=Front*FMath::Max(0.,-Depth-FMath::Min(Limit*.55,.64));
            Point.Now=Where+Error.GetClampedToMaxSize(Limit)*(1.-FMath::Lerp(.32,.0047,FMath::Sqrt(Loose)));
        }
    }
    LastStep=HStep;
    ++Steps;
}
void URiverVeil::Worn(USkeletalMeshComponent* Body,double Dt)
{
    const FTransform Lower=ArmInv*Body->GetSocketTransform("lowerarm_l");
    const FVector Wrist=Body->GetSocketLocation("hand_l");
    const auto Along=(Wrist-Body->GetSocketLocation("lowerarm_l")).GetSafeNormal();
    const auto Bearing=FRotationMatrix::MakeFromXZ(Along,Lower.GetUnitAxis(EAxis::Z)).ToQuat();
    const FTransform Socket(Bearing,Wrist);
    Rails->SetWorldTransform(FTransform(Bearing,Wrist,FVector(1.,1.,.847)));
    const double Time=Phase-Switched;
    // The hand must first clear the skirts. The spring starts at the same
    // detent as the sound. Reverse the reach continuously on a rapid tap.
    // Choose a display at the instant of the press. A moving hand stays
    // in the gait even if the traveller brakes while the catch is closing.
    // Starting a stride gently lowers a raised arm and never lifts it again.
    const double Speed=GetOwner()->GetVelocity().Size2D();
    Present=FMath::Min(Present,1.-FMath::SmoothStep(52.,210.,Speed));
    const double Want=Time<.923 && bShowing?Present:0.;
    const double Span=Want>Lift?.226:(Speed>52.?.316:.474);
    Lift=FMath::FInterpConstantTo(Lift,Want,Dt,1./Span);
    const double Click=Time-Windup;
    if(bPending && Click>=.008)
    {
        bPending=false;
        auto* Guest=CastChecked<ARiverRunner>(GetOwner());
        if(Guest->Sound)
        {
            Guest->Sound->Theatre(bOut?"SpringBlade":"FoldBlade",Wrist,.799f);
            ++Sounds;
        }
    }
    const double Progress=FMath::SmoothStep(.008,bOut?.101:.146,Click);
    Travel=FMath::Lerp(Start,bOut?1.:0.,Progress);
    Edge->SetVisibility(Travel>.008 && IsVisible());
    // Keep the hidden blade and its sound/camera anchor on the wrist.
    // A zero scale would make the inverse socket transform singular.
    Edge->SetWorldTransform(FTransform(Bearing,Socket.TransformPosition({-.42,0.,-4.814}),
        FVector(FMath::Max(.0001,double(Travel)),1.,1.)));
}
void URiverVeil::TickComponent(float Dt,ELevelTick Ty,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,Ty,Fn);
    if(!Rails || !Edge || Dt<=0.f)return;
    auto* Guest=CastChecked<ARiverRunner>(GetOwner());
    auto* Body=Guest->GetMesh();
    const bool Visible=Body->IsVisible() && !Guest->IsHidden();
    if(Visible!=IsVisible())SetVisibility(Visible);
    Rails->SetVisibility(Visible);
    Phase+=Dt;
    Worn(Body,Dt);
    if(!Visible){bSet=false;return;}
    const FTransform Face=HeadInv*Body->GetSocketTransform("head");
    const bool Reset=!bSet || Dt>.152f || FVector::DistSquared(Prior.GetLocation(),Face.GetLocation())>180.*180.;
    const int Parts=FMath::Clamp(FMath::CeilToInt(110.*Dt),1,18);
    for(int I=1;I<=Parts;I++)
    {
        FTransform Step;
        Step.Blend(Reset?Face:Prior,Face,double(I)/Parts);
        Simulate(Step,FMath::Min(.0093,double(Dt)/Parts),Reset && I==1,Guest->Mode==ERunnerMove::Swim?1.:0.);
    }
    Prior=Face;bSet=true;
    const FVector Pivot=Face.TransformPosition(FVector(0.,0.,159.));
    SetWorldLocationAndRotation(Pivot,Face.GetRotation());
    for(int I=0;I<Cloth.Num();++I)
    {
        V[I]=Face.GetRotation().UnrotateVector(Cloth[I].Now-Pivot);
        Flutter=FMath::Max(Flutter,FVector::Dist(Cloth[I].Now,Face.TransformPosition(Cloth[I].Rest)));
    }
    for(int Y=0;Y<=H;Y++)for(int X=0;X<=W;X++)
    {
        const FVector Across=V[Stitch(FMath::Min(W,X+1),Y)]-V[Stitch(FMath::Max(0,X-1),Y)];
        const FVector Down=V[Stitch(X,FMath::Min(H,Y+1))]-V[Stitch(X,FMath::Max(0,Y-1))];
        const int I=Stitch(X,Y);
        N[I]=Across.Cross(Down).GetSafeNormal(UE_SMALL_NUMBER,FVector::YAxisVector);
        Tangents[I]=FProcMeshTangent(Across.GetSafeNormal(),false);
    }
    const TArray<FVector2D> Empty;
    UpdateMeshSection_LinearColor(0,V,N,Grain,Empty,Empty,Empty,{},Tangents,false);
}
FVector URiverVeil::Nose() const
{
    return Cloth.IsEmpty()?GetComponentLocation():Cloth[W/2].Now;
}
FVector URiverVeil::Point() const
{
    return Edge?Edge->GetComponentTransform().TransformPosition({22.13,0.,0.}):FVector::ZeroVector;
}
FVector URiverVeil::Hilt() const
{
    return Edge?Edge->GetComponentLocation():FVector::ZeroVector;
}
float URiverVeil::Clearance() const
{
    const double T=Phase-Switched;
    if(bOut)return float(FMath::SmoothStep(0.,.104,T));
    if(!bShowing && Start<=.008)return 0.f;
    return float(1.-FMath::SmoothStep(Windup+.164,Windup+.342,T));
}
void URiverVeil::Gesture(URiverMotion& Motion) const
{
    if(!bShowing || Lift<=0.)return;
    const double Show=FMath::SmoothStep(0.,1.,Lift);
    const FQuat Q=FRotationMatrix::MakeFromXZ(FVector(.045,1.,.06),FVector(-.335,.13,.94)).ToQuat();
    Motion.Hands[0].Lead({29.2,41.5,118.4},{.56,-.36,-1.},Q,float(Show),true);
}
void URiverVeil::Flick()
{
    if(Phase-Switched<Windup+.17)return;
    auto* Guest=CastChecked<ARiverRunner>(GetOwner());
    bOut=!bOut;
    Switched=Phase;
    Start=Travel;
    Present=1.-FMath::SmoothStep(52.,210.,Guest->GetVelocity().Size2D());
    Windup=FMath::Max(.124,.198*(1.-Lift)*Present);
    bShowing=bPending=true;
    ++Changes;
    Guest->SetNote(bOut?TEXT("袖剑出鞘"):TEXT("袖剑归鞘"),1.08f);
}
void URiverVeil::Sheathe()
{
    if(!bOut && !bPending)return;
    bOut=bPending=bShowing=false;
    Lift=Windup=Present=0.;
    Switched=Phase;
    Start=Travel;
    auto* Guest=CastChecked<ARiverRunner>(GetOwner());
    if(Travel>.008 && Guest->Sound)Guest->Sound->Theatre("FoldBlade",Guest->GetMesh()->GetSocketLocation("hand_l"),.38f);
}
void URiverVeil::Paint(int32 Style)
{
    StyleId=FMath::Clamp(Style,0,2);
    CastChecked<ARiverRunner>(GetOwner())->GetMesh()->SetCustomPrimitiveDataFloat(8,float(StyleId));
}
