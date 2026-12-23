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

    // All three parts use the same centimetre space. +X points towards the
    // fingers, -Z towards the palm. The heel stays inside the mortise.
    constexpr double Stroke=22.13;
    const FVector ExitLip(-.42,0.,-4.814);
    // On a bent elbow the last fold of the sleeve passes below the arm
    // axis. Cant the *bed* off the forearm, leaving the straps and muzzle
    // in place. The tip travels along this same line, in both directions.
    const FQuat RailCant(FVector::YAxisVector,FMath::DegreesToRadians(-1.43));
    FVector Seat(const FVector& P) {return ExitLip+RailCant.RotateVector(P-ExitLip);}
    void Saddle(FHandwork& M)
    {
        const FFinish Hide(0x473027,.08f,.71f),Rim(0x201B1D,.12f,.57f),Thread(0xA08456,.21f,.62f);
        const FFinish Cap(0x4C4741,.72f,.41f),Edge(0xA57B46,.78f,.39f),Rivet(0xDBB578,.79f,.34f);
        // Cut to the inside of the *posed* forearm. At the narrowest
        // point the casing sits 15 mm off the glove. Roll two flanges up
        // its sides there, tapering them away before the elbow armour.
        struct FCut { double X,Y,L,R; };
        constexpr FCut Pattern[]={
            {-22.39,1.74,-3.71,-2.95},{-19.1,2.35,-3.22,-2.25},
            {-16.26,2.56,-2.71,-1.61},{-13.23,2.48,-2.31,-1.41},
            {-8.4,2.34,-1.59,-1.02},{-5.4,2.42,-1.75,-1.18},
            {-3.63,2.52,-2.11,-1.33},{-2.41,2.36,-2.18,-1.71},
            {-1.22,1.7,-2.45,-2.31}
        };
        for(double S:{-1.,1.})
        {
            const FVector Side(0.,S,0.);
            auto At=[S](const FCut& Cut,int Row)
            {
                const double Z=S<0.?Cut.L:Cut.R;
                const double Width[]={Cut.Y-.13,Cut.Y,Cut.Y-.22,1.71,1.32};
                const double Height[]={Z,Z-.19,.46*Z-2.26,-4.39,-4.52};
                const FVector P(Cut.X,S*Width[Row],Height[Row]);
                return Row<2?P:FMath::Lerp(P,Seat(P),FMath::Min(1.,.5*(Row-1)));
            };
            for(int I=1;I<UE_ARRAY_COUNT(Pattern);++I)
            {
                const auto& A=Pattern[I-1];const auto& B=Pattern[I];
                for(int K=0;K<4;++K)
                {
                    const FVector Out=Side+(K==0?.81:K==3?-1.3:-.16)*FVector::UpVector;
                    M.Quad(At(A,K),At(B,K),At(B,K+1),At(A,K+1),Out,K==0||K==3?Rim:Hide.Tone(.96+.084*(I%3)));
                }
                M.Rod(At(A,1),At(B,1),.094,.094,Rim,6,false);
                // A broken flax line runs along the turned seam.
                const int Count=FMath::Max(2,FMath::RoundToInt((B.X-A.X)*1.65));
                for(int J=0;J<Count;++J)
                {
                    const auto Point=[&](double U)
                    {
                        const double T=(J+U)/Count;
                        return FMath::Lerp(FMath::Lerp(At(A,1),At(A,2),.26),
                            FMath::Lerp(At(B,1),At(B,2),.26),T)+Side*.031;
                    };
                    M.Rod(Point(.11),Point(.71),.041,.044,Thread,5,false);
                }
            }
            // The leather wraps beneath the rolled edges of the bracer.
            for(int End:{0,int(UE_ARRAY_COUNT(Pattern)-1)})
            {
                const FVector Out=End?FVector::XAxisVector:-FVector::XAxisVector;
                for(int K=0;K<4;++K)
                {
                    const FVector U=At(Pattern[End],K),V=At(Pattern[End],K+1);
                    M.Quad(U,V,{V.X,0.,V.Z},{U.X,0.,U.Z},Out,Rim);
                }
            }
        }
        for(bool Back:{false,true})
        {
            const double X=Back?-16.21:-3.63;
            // A bent bracer is asymmetric. Polar radii (cm), measured at
            // the two edges of each binding on the left arm, from +Z to
            // +Y. The inner rolled edge beds down behind the steel scales.
            // See Tools/bracer_fit.py for posed skin sampling and fitting.
            constexpr double Profile[2][2][32]={
                {{3.98,3.83,3.82,3.91,4.00,4.18,4.47,4.96,4.64,3.95,3.55,3.34,3.27,3.27,3.24,3.25,
                  3.26,3.28,3.28,3.37,3.44,3.64,4.03,4.73,4.69,4.56,4.39,4.19,4.05,4.07,4.25,4.33},
                 {3.64,3.51,3.51,3.62,3.82,4.13,4.60,4.90,4.60,4.02,3.70,3.56,3.55,3.55,3.51,3.53,
                  3.54,3.56,3.56,3.67,3.74,3.98,4.42,5.20,4.92,4.59,4.25,3.91,3.74,3.73,3.86,3.94}},
                {{5.26,5.05,4.70,4.56,4.35,4.28,4.38,4.66,3.98,3.55,3.31,3.22,3.24,3.31,3.52,3.59,
                  3.83,4.26,4.48,4.67,4.82,5.14,5.62,6.49,6.65,6.45,6.39,6.13,5.97,5.86,5.98,5.49},
                 {4.67,4.52,4.22,4.11,4.00,4.04,4.26,4.39,3.71,3.32,3.12,3.04,3.08,3.15,3.34,3.37,
                  3.54,3.88,4.04,4.23,4.45,4.76,5.24,6.08,6.18,5.79,5.65,5.73,5.49,5.41,5.54,4.97}}
            };
            auto Belt=[&](int I,double U,double Inset=0.)
            {
                const double A=I*UE_DOUBLE_PI/16.;
                const auto& Ends=Profile[Back?1:0];
                const double R=FMath::Lerp(Ends[0][I%32],Ends[1][I%32],.5+U/1.58)+Inset;
                return FVector(X+U,R*FMath::Sin(A),R*FMath::Cos(A));
            };
            for(int I=0;I<32;++I)
            {
                const int J=I+1;
                const FVector Normal=Belt(I,0.)-FVector(X,0.,0.);
                M.Quad(Belt(I,-.79),Belt(I,.79),Belt(J,.79),Belt(J,-.79),Normal,Hide.Tone(.83+.053*(I%4)));
                for(double S:{-1.,1.})
                {
                    const double U=S*.79;
                    M.Quad(Belt(I,U),Belt(J,U),Belt(J,U,-.47),Belt(I,U,-.47),S*FVector::XAxisVector,Rim);
                    M.Rod(Belt(I,U),Belt(J,U),.064,.064,Edge,6,false);
                    if(I>9 && I<22)continue;
                    const auto A=Belt(I,S*.54,.041),B=Belt(J,S*.54,.041);
                    M.Rod(FMath::Lerp(A,B,.16),FMath::Lerp(A,B,.73),.027,.029,Thread,5,false);
                }
                if(I==4 || I==8 || I==23 || I==27)
                {
                    M.Oval(Belt(I,0.,.036),{.28,.182,.203},Rim,10,5);
                    M.Oval(Belt(I,0.,.111),{.192,.139,.138},Rivet,10,5);
                }
            }
            for(double S:{-1.,1.})
            {
                // Thin chased ferrules curve down over the saddle. A pair of
                // mushroom rivets on each one fixes the two halves to the bed.
                auto C=[&](double U,int K)
                {
                    const double Width[]={3.72,2.88,2.42,2.06,1.94};
                    const double V[]={-2.18,-3.03,-3.67,-4.31,-5.38};
                    const double Flare[]={.63,.86,.72,.56,.53};
                    const FVector P(X+U*Flare[K],S*Width[K],V[K]-(Back?.31:0.)*(1.-K*.25));
                    return FMath::Lerp(P,Seat(P),K*.25);
                };
                for(int K=0;K<4;++K)
                {
                    M.Quad(C(-1.,K),C(1.,K),C(1.,K+1),C(-1.,K+1),{0.,S,-.52},Cap);
                    for(double U:{-1.,1.})M.Rod(C(U,K),C(U,K+1),.086,.08,Edge,7,false);
                }
                for(int K:{1,4})
                {
                    const FVector Centre=C(0.,K)+FVector(0.,.021*S,-.006);
                    M.Oval(Centre,{.31,.145,.28},Rim,11,5);
                    M.Oval(Centre+FVector(0.,.098*S,-.042),{.192,.147,.182},Rivet,10,5);
                }
            }
        }
    }

    void Scabbard(FHandwork& M)
    {
        const FFinish Slot(0x191D24,.62f,.56f),Blue(0x1D2931,.74f,.34f),Iron(0x4C5657,.82f,.32f);
        const FFinish Brass(0x956A3A,.76f,.42f),Light(0xD5AC6F,.8f,.29f),Oxide(0x455443,.53f,.49f);
        const FFinish Jade(0x527B71,.26f,.31f),Wear(0xB1B6AD,.73f,.26f);
        // Two cheeks and two lips leave a through channel. Half-clearance
        // is 13.1 x 5.1 mm for a blade at most 11.9 x 4.18 mm.
        constexpr double Rear=-23.94,Front=-.098;
        const FVector Centre((Rear+Front)*.5,0.,ExitLip.Z);
        constexpr double Half=.5*(Front-Rear);
        M.Box(Centre+FVector(0.,0.,.649),{Half,1.65,.139},Slot);
        M.Box(Centre-FVector(0.,0.,.65),{Half,1.62,.14},Blue);
        M.Box({Rear-.082,0.,ExitLip.Z},{.088,1.71,.764},Iron);
        for(double S:{-1.,1.})
        {
            const FVector Side(0.,S,0.);
            M.Box(Centre+Side*1.466,{Half,.156,.511},Slot);
            auto At=[S](double X,int K)
            {
                const double Flare=.192*FMath::SmoothStep(-3.3,-.31,X)+
                    .166*FMath::SmoothStep(14.7,20.6,-X);
                const double Y[]={1.46,1.91,1.97,1.68,1.45};
                const double Z[]={-4.021,-4.27,-5.189,-5.596,-5.593};
                return FVector(X,(Y[K]+(K==4?0.:Flare))*S,Z[K]);
            };
            constexpr double Stops[]={Rear,-22.,-20.,-16.,-13.,-3.34,-1.,Front};
            for(int I=1;I<UE_ARRAY_COUNT(Stops);++I)
            {
                const double A=Stops[I-1],B=Stops[I];
                for(int K=0;K<4;++K)
                {
                    const auto Up=Side+FVector(0.,0.,K==0?1.2:K==1?0.:K==2?-.64:-2.);
                    M.Quad(At(A,K),At(A,K+1),At(B,K+1),At(B,K),Up,
                           (I==1 || I==7)?Brass:(K==1?Blue:K==2?Iron:Slot));
                }
                M.Rod(At(A,2),At(B,2),.062,.062,I%3?Light:Brass,6,false);
                M.Rod(At(A,1),At(B,1),.043,.043,I%2?Iron:Wear,6,false);
            }
            for(double End:{Rear,Front})
            {
                for(int K=0;K<3;++K)
                {
                    const auto A=At(End,K),B=At(End,K+1);
                    M.Quad(A,B,{End,1.41*S,B.Z},{End,1.41*S,A.Z},
                           {End==Rear?-1.:1.,0.,0.},K==1?Iron:Light);
                }
            }
            // Inlaid, alternating willow leaves between the binding straps.
            for(int I=0;I<5;++I)
            {
                const double X=-14.96+I*2.04;
                const FVector A(X,1.96*S,-4.94),B(X+.79,2.013*S,-4.53);
                const FVector C(X+1.96,1.954*S,-4.44),D(X+1.,2.021*S,-4.79);
                M.Triangle(A,B,C,Side,I==2?Oxide:Brass);
                M.Triangle(A,D,C,Side,I==2?Jade:Light);
            }
            for(double X:{-22.34,-19.84,-13.96,-6.,-1.26})
            {
                const FVector P=FMath::Lerp(At(X,1),At(X,2),.47);
                M.Oval(P+Side*.018,{.26,.128,.26},Slot,9,5);
                M.Oval(P+Side*.085,{.161,.117,.161},Light,9,5);
            }
            M.Rod({-21.15,1.52*S,-5.59},{-1.04,1.52*S,-5.59},.117,.143,Brass,8);
            M.Rod({-21.15,1.06*S,-5.55},{-1.04,1.06*S,-5.55},.113,.088,Iron,8);
            for(int J=0;J<7;++J)
            {
                const double X=-13.41+J*1.62;
                M.Wire({{X,0.,-5.603},{X+.69,.47*S,-5.647},{X+.98,.93*S,-5.61}},.07,Brass,6);
            }
            // A raised collar surrounds the mouth without blocking it.
            M.Box({-.53,1.81*S,-4.81},{.44,.381,.823},Iron);
            M.Rod({-.2,2.183*S,-4.09},{-.2,2.183*S,-5.53},.078,.083,Light,8);
        }
        M.Box({-.53,0.,-5.59},{.44,1.84,.184},Brass);
        M.Box({-.53,0.,-4.103},{.44,1.84,.163},Iron);
        M.Oval({-18.21,0.,-5.62},{4.06,1.47,.293},Iron,20,6);
        M.Oval({-17.86,0.,-5.86},{2.14,.979,.235},Brass,16,6);
        M.Oval({-17.86,0.,-6.002},{1.59,.699,.22},Jade,16,6);
    }

    void Ornament(FHandwork& Case,FHandwork& Sliver)
    {
        Saddle(Case);
        const int32 Outer=Case.P.Num();
        Scabbard(Case);
        for(int32 I=Outer;I<Case.P.Num();++I)
        {
            Case.P[I]=Seat(Case.P[I]);
            Case.N[I]=RailCant.RotateVector(Case.N[I]);
        }
        const FFinish Spine(0x5E7786,.85f,.25f),Hone(0xDBE1DE,.89f,.18f),Silver(0xA6B6BB,.87f,.23f);
        Sliver.Box({-.61,0.,0.},{.612,.78,.269},Spine);
        for(int Side:{-1,1})for(int Face:{-1,1})
        {
            auto At=[&](int Row,int Col)->FVector
            {
                const double X[]={0.,2.16,13.5,18.91,Stroke};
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
    Rails->SetWorldTransform(Socket);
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
    // Translate the rigid steel into the closed bed. Shortening the mesh
    // changes the apparent taper and makes it grow out of the gauntlet.
    const FQuat Axle=Bearing*RailCant;
    const FVector Heel=Socket.TransformPosition(ExitLip)-Axle.GetAxisX()*(Stroke*(1.-Travel));
    Edge->SetWorldTransform(FTransform(Axle,Heel));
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
    return Edge?Edge->GetComponentTransform().TransformPosition({Stroke,0.,0.}):FVector::ZeroVector;
}
FVector URiverVeil::Hilt() const
{
    return Rails?Rails->GetComponentTransform().TransformPosition(ExitLip):FVector::ZeroVector;
}
FVector URiverVeil::BladeHeel() const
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
    // Slot eight belongs to the brocade. Rouge must not recolour the coat.
    CastChecked<ARiverRunner>(GetOwner())->GetMesh()->SetCustomPrimitiveDataFloat(9,float(StyleId));
}
