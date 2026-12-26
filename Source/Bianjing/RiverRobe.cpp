#include "RiverRobe.h"
#include "RiverAssets.h"
#include "RiverTilePatch.inl"
#include "Components/CapsuleComponent.h"
#include "RiverVeil.h"
#include "RiverMode.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
    struct FCut
    {
        int32 W,H;
        double A,B,Length;
        int32 Count() const {return (W+1)*(H+1);}
        int32 At(int32 X,int32 Y) const {return X+Y*(W+1);}
    };
    // Angles start on the centre back seam and increase towards the left.
    // The front is deliberately open over both knees. Each long piece has
    // a different grain and drop so that their free hems don't swing as one.
    constexpr FCut Cuts[]={
        {16,17,-1.043,1.043,83.6},
        {12,15,.821,2.659,68.4},
        {12,15,-2.659,-.821,69.8},
        {5,11,2.835,3.449,46.3},
        {2,12,1.391,1.614,54.3},
        {2,10,1.661,1.857,42.1},
        {10,9,-1.97,-.39,17.8},
        {11,10,-2.07,-.31,21.9}
    };
    inline double Ease(double A,double B,double X)
    {
        const double U=FMath::Clamp((X-A)/(B-A),0.,1.);
        return U*U*(3.-2.*U);
    }
    // Differences in the paper patterns are lengths in centimetres. The cut
    // begins well below the shared waist and armhole bindings. They must meet
    // the same harness even when two coats have very different hems.
    double Alteration(int32 Style,int32 Id,double U)
    {
        const double Across=2.*U-1.;
        const double Centre=1.-FMath::Abs(Across);
        const double Forward=Id==1?U:1.-U;
        switch(Style)
        {
        case 1: // A short rush cape, coarser teeth over the straw bundles.
            if(Id==0)return -19.7-6.1*FMath::Abs(Across)+3.2*FMath::Cos(8.*UE_DOUBLE_PI*U);
            if(Id<3)return -15.6-4.1*Forward+2.4*FMath::Cos(6.*UE_DOUBLE_PI*U);
            if(Id==3)return -13.2+2.4*Centre;
            if(Id<6)return Id==4?-17.3:-11.6;
            return -2.5+2.32*FMath::Cos(6.*UE_DOUBLE_PI*U);
        case 2: // A snow mantle, centre following the branch down the back.
            if(Id==0)return 5.4-12.2*FMath::Square(Across);
            if(Id<3)return 6.1-7.2*FMath::Square(Forward*2.-1.);
            if(Id==3)return 4.1+3.9*Centre;
            if(Id<6)return Id==4?1.9:7.3;
            return 3.9+3.3*Centre;
        case 3: // One lamp, two players. A swallowtail split at the footlights.
            if(Id==0)return .7-17.2*Ease(.53,1.,Centre)-3.4*Across;
            if(Id<3)return Id==1?5.8-14.1*Forward:-13.5+8.6*Forward;
            if(Id==3)return -5.2+5.3*Across;
            if(Id<6)return Id==4?10.6:-10.1;
            return (Id==6?6.1:-4.6)-2.4*Across;
        case 4: // Theatre robe. Five lobes, overlapping side petals and tails.
            if(Id==0)return -9.3+4.1*FMath::Cos(5.*UE_DOUBLE_PI*Across)+3.2*Centre;
            if(Id<3)return -4.3+4.2*FMath::Cos(6.*UE_DOUBLE_PI*Forward)+3.9*Forward;
            if(Id==3)return 1.8-6.7*FMath::Square(Across);
            if(Id<6)return Id==4?15.2:13.4;
            return 5.4+2.5*FMath::Cos(4.*UE_DOUBLE_PI*U);
        default:return 0.;
        }
    }
    FVector Tailoring(int32 Id,double U,double T,FVector& Out,int32 Style)
    {
        const auto& S=Cuts[Id];
        const double Extra=Alteration(Style,Id,U);
        if(Id>=6)
        {
            // Independent scraps of an old red sleeve trapped beneath the scales.
            // Their width follows the curved plate, their ragged ends can lift off.
            const double Sign=Id==6?1.:-1.;
            const double Edge=U*2.-1.;
            const double A=FMath::Lerp(S.A,S.B,.5+Sign*Edge*.5*(.82+.18*T))+.22*T;
            Out=FVector(0.,FMath::Sin(A),FMath::Cos(A));
            const double Fold=FMath::Cos(17.41*U-1.16*T+Id)*(.22+1.54*T)+.36*FMath::Cos(28.1*U+2.8*T);
            const double Cut=1.81*FMath::Sin(U*14.+Id)+3.1*FMath::Cos(U*6.5+Id*.39);
            return FVector(Sign*(3.5+1.8*Edge+(S.Length+Cut+Extra*T)*T),-1.09,.31)+Out*(4.52+5.13*Ease(.0,.6,T)+Fold);
        }
        const double Side=Id==1?1.:Id==2?-1.:0.;
        const bool Tie=Id>3;
        const double Edge=Side>0.?U:1.-U;
        const double Drop=(S.Length+Extra*T)*T;
        const double Bloom=Ease(.0,19.3,Drop);
        double Angle=FMath::Lerp(S.A,S.B,U)-Side*((.78*Edge+.08)*Ease(.03,.65,T)+.21*T*T);
        if(Id==3)Angle=PI+(Angle-PI)*(1.-.39*T);
        if(Tie)Angle-=(Style==3?.894:Style==4?.707:.493)*T;
        if(Id==0 && Style==4)Angle+=(U-.5)*.343*T*T;
        Out=FVector(FMath::Sin(Angle),-FMath::Cos(Angle),0.);
        const double Fold=FMath::Sin(Angle*16.5+.78*T+Id*2.43)+.34*FMath::Sin(Angle*28.-2.1*T);
        const double Seam=Id==0?.55:Id==3?1.18:Tie?2.2:.0;
        const double Flutter=Style==4?2.16:Style==2?1.16:1.66;
        const double D=(4.81+Seam)*Bloom+(Tie?.18:Flutter)*Fold*(.32*Bloom+.96*T);
        const double Curve=Id==0?2.78*FMath::Square(U*2.-1.):Id==3?2.36*FMath::Abs(2.*U-1.):Tie?1.72*U:13.2*Edge;
        const double Height=Curve+1.53*FMath::Sin(U*16.+Id*4.57)+.61*FMath::Cos(U*42.);
        const double R=Tie?12.7:Id==3?3.85:Style==2?8.1:Style==4?13.32:Style==1?12.63:9.61;
        return FVector((15.6+D+R*T)*Out.X-.61,(12.86+D+R*T*.737)*Out.Y-.37-5.68*T,
            7.16-Drop+Height*T*T*T);
    }
    void OutOfCapsule(FVector& V,const FVector& A,const FVector& B,double Ra,double Rb)
    {
        const FVector Segment=B-A;
        const double T=FMath::Clamp((V-A).Dot(Segment)/FMath::Max(Segment.SizeSquared(),.1),0.,1.);
        const FVector Centre=A+Segment*T;
        const FVector Offset=V-Centre;
        const double D=Offset.SizeSquared(),Radius=FMath::Lerp(Ra,Rb,T);
        if(D<Radius*Radius && D>.00001)V=Centre+Offset*(Radius/FMath::Sqrt(D));
    }
}

// Use the same roof faces as the boots, even as the character capsule
// changes height. The cloth evolves in world space. This snapshot lasts
// one tick and is shared by all its substeps and constraint passes.
struct FRiverHemFloor
{
    BianFooting::FTilePatch Roof;
    FVector Origin;
    double Level=-1.e6;
    double Low=0.,Rolling=0.;
    explicit FRiverHemFloor(const ARiverRunner& Player)
    {
        Origin=Player.GetActorLocation();
        if(Player.Mode==ERunnerMove::Recover)
        {
            // The authored turn is in flying movement. The street and
            // the trailing board are still solid under the loose pleats.
            Rolling=Ease(.78,1.16,Player.MoveTime)*(1.-Ease(1.69,2.09,Player.MoveTime));
            Level=.2;
            return;
        }
        const auto* Move=Player.GetCharacterMovement();
        if(!Move->IsMovingOnGround())return;
        Level=Origin.Z-Player.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()-2.1;
        Origin.Z=Level;
        Low=Player.CoverDepth();
        Roof.Read(Player.GetWorld(),FTransform(Origin),FCollisionQueryParams(SCENE_QUERY_STAT(HemTiles),false,&Player),
                  Move->CurrentFloor.HitResult);
    }
    double Height(const FVector& At) const
    {
        if(Rolling>0. && At.X>3720. && At.X<3876. && FMath::Abs(At.Y)<88.)
            return 118.*Rolling*Ease(3720.,3737.,At.X);
        if(!Roof.bActive)return Level;
        const double X=At.X-Origin.X,Y=At.Y-Origin.Y;
        return Roof.Covers(X,Y)?Roof.Sample(X,Y)+1.73:Level;
    }
    // Feed the long tail backwards as it meets the tiles. Turn the
    // fall into a short arc before spending the remaining length down
    // the slope. Gravity, stitch lengths and the wind still set the hem.
    void Spread(FVector& At,const FVector& Back,double Length,double Share) const
    {
        if(Low<.001 || Share<=.0)return;
        constexpr double Radius=15.;
        const double Slip=Radius+1.68-(At.Z-Height(At));
        if(Slip<=.0)return;
        const double Arc=FMath::Min(Slip/Radius,UE_DOUBLE_HALF_PI);
        const double Extra=FMath::Max(.0,Slip-Radius*UE_DOUBLE_HALF_PI);
        const double Released=Low*Share*Ease(9.,42.,Length);
        const double Distance=Radius*(1.-FMath::Cos(Arc))+Extra;
        const double Before=Height(At);
        At+=Back*(Distance*Released);
        const double Grade=Height(At)-Before;
        At.Z+=Released*(Slip-Radius*FMath::Sin(Arc))+FMath::Clamp(Grade,-Distance*.61,Distance*.63);
    }
};

URiverRobe::URiverRobe(const FObjectInitializer& Init):Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
    SetCastShadow(true);
    SetLightingChannels(true,true,false);
    SetBoundsScale(1.29f);
}
void URiverRobe::FFit::Read(const USkeletalMeshComponent* Mesh)
{
    Waist=Mesh->GetSocketTransform(TEXT("pelvis"));
    for(int32 I=0;I<2;++I)
    {
        const FName Arm=I?TEXT("upperarm_r"):TEXT("upperarm_l");
        const auto& Bind=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
        Upper[I]=Mesh->GetSocketTransform(Arm);
        Upper[I].SetRotation(Upper[I].GetRotation()*Bind.GetBoneAbsoluteTransform(Mesh->GetBoneIndex(Arm)).GetRotation().Inverse());
        Elbow[I]=Mesh->GetSocketLocation(I?TEXT("lowerarm_r"):TEXT("lowerarm_l"));
        Hip[I]=Mesh->GetSocketLocation(I?TEXT("thigh_r"):TEXT("thigh_l"));
        Knee[I]=Mesh->GetSocketLocation(I?TEXT("calf_r"):TEXT("calf_l"));
        Shin[I]=Mesh->GetSocketLocation(I?TEXT("foot_r"):TEXT("foot_l"));
        Toe[I]=Mesh->GetSocketLocation(I?TEXT("ball_r"):TEXT("ball_l"));
    }
}
void URiverRobe::FFit::Interpolate(const FFit& A,const FFit& B,double T)
{
    Waist.Blend(A.Waist,B.Waist,T);
    WristGuard=FMath::Lerp(A.WristGuard,B.WristGuard,T);
    Hilt=FMath::Lerp(A.Hilt,B.Hilt,T);
    Tip=FMath::Lerp(A.Tip,B.Tip,T);
    for(int32 I=0;I<2;++I)
    {
        Upper[I].Blend(A.Upper[I],B.Upper[I],T);
        Elbow[I]=FMath::Lerp(A.Elbow[I],B.Elbow[I],T);
        Hip[I]=FMath::Lerp(A.Hip[I],B.Hip[I],T);
        Knee[I]=FMath::Lerp(A.Knee[I],B.Knee[I],T);
        Shin[I]=FMath::Lerp(A.Shin[I],B.Shin[I],T);
        Toe[I]=FMath::Lerp(A.Toe[I],B.Toe[I],T);
    }
}
void URiverRobe::Fit()
{
    const auto* P=CastChecked<ARiverRunner>(GetOwner());
    SetAbsolute(true,true,true);
    AddTickPrerequisiteComponent(P->GetMesh());
    if(P->Veil)AddTickPrerequisiteComponent(P->Veil);
    SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("People/NightHeron/M_HeronSilk")));
    for(int32 Id=0;Id<UE_ARRAY_COUNT(Cuts);++Id)
    {
        const auto& S=Cuts[Id];
        const int32 Base=Points.Num();
        Offsets.Add(Base);
        for(int32 Y=0;Y<=S.H;Y++)for(int32 X=0;X<=S.W;X++)
        {
            const int32 At=Points.Num();
            FPleat& V=Points.AddDefaulted_GetRef();
            V.S=double(Y)/S.H;
            V.U=double(X)/S.W;
            V.Piece=Id;
            V.Free=Ease(.0,Id>=6?.36:.22,V.S);
            V.Rest=Tailoring(Id,V.U,V.S,V.Out,Swatch);
            Tex.Add(FVector2D(V.U,V.S));
            Colors.Add(FLinearColor(float(Id)*.125f,0.f,0.f));
            if(Y<S.H && X<S.W)
            {
                const int32 B=At+S.W+1;
                if((X+Y)%2==0)Tri.Append({At,At+1,B,At+1,B+1,B});
                else Tri.Append({At,At+1,B+1,At,B+1,B});
            }
        }
        for(int32 Y=1;Y<=S.H;Y++)for(int32 X=0;X<=S.W;X++)
        {
            const int32 A=Base+S.At(X,Y);
            auto Seam=[&](int32 I,int32 J,double Stiffness)
            {
                if(I<0 || J<0 || I>S.W)return;
                const int32 B=Base+S.At(I,J);
                Stitches.Add({A,B,FVector::Distance(Points[A].Rest,Points[B].Rest),Stiffness});
            };
            Seam(X,Y-1,.983);
            Seam(X-1,Y,.921);
            Seam(X-1,Y-1,.436);
            Seam(X+1,Y-1,.436);
            Seam(X,Y-2,.361);
            Seam(X-2,Y,.281);
        }
    }
    Vertices.SetNumUninitialized(Points.Num());
    Normals.SetNumUninitialized(Points.Num());
    Tangents.SetNum(Points.Num());
}
void URiverRobe::Recut()
{
    // Keep the render topology and all existing constraints. Reset their
    // actual lengths AND the two previous poses in the integrator together.
    // Otherwise changing a summer cape into a long robe is a huge impulse.
    for(auto& V:Points)V.Rest=Tailoring(V.Piece,V.U,V.S,V.Out,Swatch);
    for(auto& Seam:Stitches)
        Seam.Distance=FVector::Distance(Points[Seam.A].Rest,Points[Seam.B].Rest);
    bPlaced=false;
    LastStep=0.;
}
FVector URiverRobe::Hem(int32 Section) const
{
    if(!Offsets.IsValidIndex(Section) || !bPlaced)return GetComponentLocation();
    const auto& S=Cuts[Section];
    return Points[Offsets[Section]+S.At(S.W/2,S.H)].At;
}

// Position-based cloth. Impulses are integrated in world space even while
// the character changes heading. The moving anchors and body contacts are
// sampled at sub-frame poses so the knees can lift the front, not tunnel.
void URiverRobe::Integrate(const FFit& Pose,double Dt,bool bReset,const FRiverHemFloor& SurfaceFloor)
{
    const FTransform& B=Pose.Waist;
    const FVector Left=B.GetUnitAxis(EAxis::X);
    const FVector Back=-B.GetUnitAxis(EAxis::Y);
    const FVector Down=-B.GetUnitAxis(EAxis::Z);
    const FVector Body=B.GetLocation();
    const FVector Legs=(Pose.Knee[0]+Pose.Knee[1])*.5-Body;
    const FVector Pull=FMath::Lerp(Down,Legs.GetSafeNormal(UE_SMALL_NUMBER,Down),.62*Tuck);
    const double Damping=6.6+5.9*Wetness+17.*Immersion+Climbing*6.7;
    // Spread the weight across the belt. A high knee on one side of the
    // climb must not drag the entire back panel between the two thighs.
    const FVector Hang=FMath::Lerp(Down,-FVector::UpVector,.92).GetSafeNormal();
    const FVector TrailBack=Back.GetSafeNormal2D(UE_SMALL_NUMBER,Back);
    const FVector Air(44.+27.*FMath::Sin(Time*.93),52.*FMath::Cos(1.74*Time)+56.*FMath::Sin(Time*.581),12.);
    const double LightGravity=1.-.932*Immersion;
    const double WetShrink=1.-.047*Immersion-.023*Tuck;
    for(FPleat& V:Points)
    {
        const double S=V.S;
        const bool Tape=V.Piece>3;
        const bool Sleeve=V.Piece>=6;
        const FTransform& Anchor=Sleeve?Pose.Upper[V.Piece-6]:B;
        const FVector N=Anchor.TransformVectorNoScale(V.Out);
        FVector Dial=B.TransformPositionNoScale(FVector(V.Rest.X,V.Rest.Y,7.16));
        const double Drop=7.16-V.Rest.Z;
        Dial+=Pull*(Drop*WetShrink);
        const int Leg=V.Rest.X>0.?0:1;
        const FVector Arc=Pose.Knee[Leg]-Pose.Hip[Leg]-Pull*47.;
        const bool SidePiece=V.Piece==1 || V.Piece==2;
        const double Lift=FMath::Max(0.,Arc.Dot(N))*(SidePiece?.27:1.);
        if(SidePiece)
        {
            // Riding slits pass to the outside of the approaching thigh.
            // Loading a whole front panel with the kneecap traps the boot.
            const double Reach=FMath::Max(0.,Arc.Dot(-Back));
            const double Open=Ease(.0,23.,Drop)*Ease(1.7,26.,Reach);
            const double Edge=V.Piece==1?V.U:1.-V.U;
            Dial+=(Left*(Leg==0?5.3:-5.3)+Back*(4.7+10.*Edge))*Open;
        }
        const double Catch=Ease(.0,38.,Drop)*(.58+.42*FMath::Max(0.,V.Out.Y));
        const FVector Deflection=(N+(Pose.Hip[Leg]-Pose.Knee[Leg]).GetSafeNormal()*.16)*Lift*Catch;
        Dial+=Deflection+Back*(Tuck*Ease(.0,.62,S)*7.);
        if(Climbing>.0 && V.Piece==0)
        {
            const double Vary=Ease(.01,.44,S);
            const FVector DrapePoint=B.TransformPositionNoScale(FVector(V.Rest.X,V.Rest.Y,7.16))
              +Hang*(Drop*WetShrink)+TrailBack*(4.3*Vary+1.9*S);
            Dial=FMath::Lerp(Dial,DrapePoint,Climbing);
        }
        if(SurfaceFloor.Rolling>0. && !Sleeve)
        {
            // Gather the riding slits along each moving thigh. Leave the
            // final palm-width free to curl around the outside of the knee.
            const double A=SurfaceFloor.Rolling;
            const FVector Hip=SidePiece?Pose.Hip[Leg]:.5*(Pose.Hip[0]+Pose.Hip[1]);
            const FVector Thigh=((SidePiece?Pose.Knee[Leg]:(Pose.Knee[0]+Pose.Knee[1])*.5)-Hip).GetSafeNormal();
            const FVector Turn=FQuat::FindBetweenNormals(Down,Thigh).RotateVector(Back);
            const FVector Seam=B.TransformPositionNoScale(FVector(V.Rest.X,V.Rest.Y,7.16));
            const double Loose=FMath::Max(0.,Drop-38.);
            const FVector Curve=Seam+Thigh*(Drop-.47*Loose)+Turn*(Ease(0.,28.,Drop)*4.2+Loose*.44);
            Dial=FMath::Lerp(Dial,Curve,A*(SidePiece?.7:.83)*Ease(0.,18.,Drop));
        }
        if(Sleeve)Dial=Anchor.TransformPositionNoScale(V.Rest);
        else SurfaceFloor.Spread(Dial,TrailBack,Drop,V.Piece==0?1.:SidePiece?.74:Tape?.48:.0);
        Dial.Z=FMath::Max(Dial.Z,SurfaceFloor.Height(Dial)+.92);
        const FVector Frame=bReset?FVector::ZeroVector:Dial-V.Goal;
        V.Goal=Dial;
        if(bReset || V.Free<.0001)
        {
            V.At=V.Last=Dial;
            continue;
        }
        const FVector Drift=(V.At-V.Last).GetClampedToMaxSize(LastStep*1710.)*(Dt/LastStep);
        const double Relax=FMath::Exp(-Dt*(Damping-(Sleeve?-1.8:Tape?2.3:0.)));
        const double Wave=Time*4.81-S*6.58+V.Piece*1.56;
        const double Gust=FMath::Sin(Wave)+.48*FMath::Sin(2.18*Wave+V.U*5.);
        const FVector Wind=Air+Left*(Gust*44.*S)+N*((26.+Gust*49.)*S);
        const double Flex=(Sleeve?1.84:Tape?1.71:1.)*(1.-Wetness*.31);
        const FVector Load=Wind*(Flex*4.72)+FVector(0.,0.,-981.*LightGravity)+Back*(66.+126.*Immersion);
        const FVector Next=V.At+FMath::Lerp(Frame*(1.-S*Flex*.47),Drift,Relax)+Load*Dt*Dt;
        V.Last=V.At;
        V.At=Next;
    }
    constexpr int32 Passes=5;
    for(int32 Iter=0;Iter<Passes;++Iter)
    {
        for(int32 J=0;J<Stitches.Num();J++)
        {
            const auto& Seam=Stitches[(Iter&1)?J:Stitches.Num()-1-J];
            auto& A=Points[Seam.A];
            auto& C=Points[Seam.B];
            const FVector Edge=C.At-A.At;
            const double Len=Edge.Size();
            if(Len<.0001)continue;
            const FVector Move=Edge*((1.-Seam.Distance*WetShrink/Len)*Seam.Stiffness/(A.Free+C.Free));
            A.At+=Move*A.Free;
            C.At-=Move*C.Free;
        }
        for(auto& V:Points)
        {
            if(V.Free<.0001)continue;
            const double S=V.S;
            const bool Tape=V.Piece>3;
            if(V.Piece>=6)
            {
                const int32 I=V.Piece-6;
                const auto& Frame=Pose.Upper[I];
                const FVector N=Frame.TransformVectorNoScale(V.Out);
                FVector Slip=V.At-V.Goal;
                const double Penetration=Slip.Dot(N)+.42+S*1.1;
                if(Penetration<0.)Slip-=N*Penetration;
                const double Tension=FMath::Min(.84,.24*(1.-Ease(.0,.48,S))+227.*Dt*Dt/Passes);
                V.At=V.Goal+Slip.GetClampedToMaxSize(.43+S*10.27)*(1.-Tension);
                if(S>.317)OutOfCapsule(V.At,Frame.GetLocation(),Pose.Elbow[I],8.81,6.38);
                continue;
            }
            // The yoke follows the belt. Below it, a light tether limits
            // inside-out turns when the wearer reverses or vaults a parapet.
            const double Starch=(1.-Ease(2.,23.,7.16-V.Rest.Z))*.53;
            const double K=FMath::Lerp(Tape?29.:V.Piece==0?53.:106.,356.,Tuck);
            const double Amount=FMath::Min(.95,Starch+(K+137.*FMath::Square(1.-S))*Dt*Dt/Passes);
            FVector Slip=V.At-V.Goal;
            const FVector N=B.TransformVectorNoScale(V.Out);
            const double Out=Slip.Dot(N);
            const double Inside=1.2+S*(Tape?9.:6.1);
            if(Out<-Inside)Slip+=N*(-Inside-Out);
            V.At=V.Goal+Slip.GetClampedToMaxSize(1.45+S*(Tape?49.:38.)*(1.-.54*SurfaceFloor.Rolling))*(1.-Amount);
            if(Climbing>.001 && V.Piece==0)
            {
                const double Weight=Climbing*(.33+.59*Ease(0.,.43,S));
                const FVector Error=V.At-V.Goal;
                const double Depth=Error.Dot(TrailBack);
                const double Limit=.84+S*8.6;
                const FVector Tangent=Error-TrailBack*Depth;
                const FVector Fit=V.Goal+Tangent.GetClampedToMaxSize(Limit)+
                    TrailBack*FMath::Clamp(Depth,-Limit*.52,Limit*1.85);
                V.At=FMath::Lerp(V.At,Fit,Weight);
            }
            const double Thickness=(Tape?2.45:V.Piece==0?1.21:.72);
            if(V.Piece==1 || V.Piece==2)
            {
                const int32 Leg=V.Piece-1;
                const FVector Side=Left*(Leg?-1.:1.);
                const double Chord=(V.At-Pose.Knee[Leg]).Dot(Back);
                const double Hold=Ease(27.,5.,Chord)*Ease(-.5, -19.,V.Rest.Z);
                const double Width=FMath::Max(0.,9.43-(V.At-Pose.Knee[Leg]).Dot(Side));
                V.At+=Side*(Hold*Width*.74);
            }
            if(V.Rest.Z<1.)for(int I=0;I<2;I++)
            {
                OutOfCapsule(V.At,Pose.Hip[I],Pose.Knee[I],11.43+Thickness,8.19+Thickness);
                if(V.Rest.Z<-21.)
                {
                    OutOfCapsule(V.At,Pose.Knee[I],Pose.Shin[I],8.25+Thickness,5.47+Thickness);
                    OutOfCapsule(V.At,Pose.Shin[I],Pose.Toe[I],7.+Thickness,5.43+Thickness);
                }
            }
            if(Pose.WristGuard>.001)
            {
                // Shoulder motion carries the blade past the outside of the
                // sash. A round constraint alone can let a tie flip onto the
                // far side. Keep the panel on the hip side of that sweep.
                const FVector Closest=FMath::ClosestPointOnSegment(V.At,Pose.Hilt,Pose.Tip);
                const FVector Delta=V.At-Closest;
                const double Outward=Delta.Dot(Left);
                const double SideSq=FMath::Max(0.,Delta.SizeSquared()-Outward*Outward);
                if(Outward>-5.8 && Outward<12. && SideSq<81.)
                {
                    const double Keep=(Tape?5.7:4.86)*Pose.WristGuard;
                    const double Lateral=Ease(81.,9.,SideSq)*Ease(12.,5.,Outward);
                    const double Slide=FMath::Min(2.67,FMath::Max(0.,Keep+Outward)*Lateral*Pose.WristGuard);
                    V.At-=Left*Slide;
                    V.Last-=Left*(Slide*.73);
                }
            }
            const double Ground=SurfaceFloor.Height(V.At);
            if(V.At.Z<Ground+.82)
            {
                V.At.Z=Ground+.82;
                V.Last.Z=FMath::Max(V.Last.Z,V.At.Z);
            }
        }
    }
    if(Climbing>.001)
    {
        // A short bending constraint across the warp resists accordion
        // buckling at the lumbar seam. Move Verlet history with the repair.
        const auto& Cut=Cuts[0];
        for(int Y=1;Y<Cut.H;++Y)for(int X=0;X<=Cut.W;++X)
        {
            const int I=Offsets[0]+Cut.At(X,Y);
            const int Stride=Cut.W+1;
            auto& V=Points[I];
            const auto Bend=[&](int K) { return Points[K].At-Points[K].Goal; };
            const FVector Move=((Bend(I-Stride)+Bend(I+Stride))*.5-Bend(I))*
                ((.71-.39*V.S)*Climbing);
            V.At+=Move;V.Last+=Move*.91;
        }
    }
    // Caps on the yarn run from the fixed edge down. When both thighs
    // close on a tongue of cloth the contact equations are incompatible.
    // Resolve on the nearer side rather than stretching a single cell.
    for(int32 Id=0;Id<UE_ARRAY_COUNT(Cuts);++Id)
    {
        const auto& Cut=Cuts[Id];
        for(int32 Y=1;Y<=Cut.H;Y++)for(int32 X=0;X<=Cut.W;X++)
        {
            const int32 I=Offsets[Id]+Cut.At(X,Y);
            auto& A=Points[I];
            const auto& B0=Points[I-Cut.W-1];
            const double Limit=FVector::Distance(A.Rest,B0.Rest)*WetShrink*(Id>=6?1.114:1.086);
            FVector Next=A.At;
            if(X>0)
            {
                const auto& L=Points[I-1];
                const double Width=FVector::Distance(A.Rest,L.Rest)*1.178;
                Next=L.At+(Next-L.At).GetClampedToMaxSize(Width);
            }
            Next=B0.At+(Next-B0.At).GetClampedToMaxSize(Limit);
            // At a ridge, the length pass must not undo the contact.
            if(SurfaceFloor.Roof.bActive && Id<6)Next.Z=FMath::Max(Next.Z,SurfaceFloor.Height(Next)+.69);
            A.Last+=(Next-A.At)*.72;
            A.At=Next;
        }
    }
    LastStep=Dt;
    ++Steps;
}

void URiverRobe::Drape(const FFit& Pose)
{
    const FVector Base=Pose.Waist.GetLocation();
    const FVector Back=-Pose.Waist.GetUnitAxis(EAxis::Y);
    const FVector Mid=Hem(0)-Base;
    Trail=Back.Dot(Mid);
    WindMotion=(Mid-Pose.Waist.TransformVectorNoScale(Points[Offsets[0]+Cuts[0].At(Cuts[0].W/2,Cuts[0].H)].Rest)).Size();
    for(int32 Id=0;Id<UE_ARRAY_COUNT(Cuts);Id++)
    {
        const int32 Start=Offsets[Id];
        const auto& S=Cuts[Id];
        for(int32 Y=0;Y<=S.H;Y++)for(int32 X=0;X<=S.W;X++)
        {
            const int32 I=Start+S.At(X,Y);
            const auto& V=Points[I];
            Vertices[I]=V.At-Base;
            const FVector U=Points[I+(X<S.W)].At-Points[I-(X>0)].At;
            const FVector Down=Points[I+(Y<S.H?S.W+1:0)].At-Points[I-(Y?S.W+1:0)].At;
            const auto& Anchor=Id>=6?Pose.Upper[Id-6]:Pose.Waist;
            const FVector N=Down.Cross(U).GetSafeNormal(UE_SMALL_NUMBER,Anchor.TransformVectorNoScale(V.Out));
            Normals[I]=N;
            Tangents[I]=FProcMeshTangent(U.GetSafeNormal(),true);
            const double Shade=FMath::Clamp(.56+V.Out.Dot(Anchor.InverseTransformVectorNoScale(N))*.39,0.,1.);
            Colors[I].G=float(Shade);
            Colors[I].B=float(Wetness*(.66+.34*V.S));
            MaxReach=FMath::Max(MaxReach,Vertices[I].Size());
            if(Y>0)
            {
                const FPleat& Prev=Points[I-S.W-1];
                const double Actual=FVector::Distance(Prev.At,V.At);
                const double Designed=FVector::Distance(Prev.Rest,V.Rest);
                MaxStrain=FMath::Max(MaxStrain,Actual/Designed-1.);
            }
        }
    }
    SetCustomPrimitiveDataFloat(5,Skirt[0]);
    SetCustomPrimitiveDataFloat(6,Skirt[1]);
    SetCustomPrimitiveDataFloat(7,Moisture);
    SetWorldLocationAndRotation(Base,FQuat::Identity);
    if(!bDrawn)
    {
        CreateMeshSection_LinearColor(0,Vertices,Tri,Normals,Tex,Colors,Tangents,false,false);
        bDrawn=true;
    }
    else UpdateMeshSection_LinearColor(0,Vertices,Normals,Tex,Colors,Tangents,false);
}
void URiverRobe::SoilBoot(int32 Foot,float Drive,bool bWet)
{
    const float Splash=FMath::Clamp(Drive,0.f,1.f)*(bWet?.39f:.132f);
    Mud[Foot]+=(1.f-Mud[Foot])*Splash;
    if(IsVisible())Skirt[Foot]+=(1.f-Skirt[Foot])*Splash*(.3f+.68f*Drive);
    Moisture=FMath::Max(Moisture,bWet?1.f:.44f);
}

void URiverRobe::TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,Tick,Fn);
    if(Points.IsEmpty() || Dt<=0.f)return;
    const auto* P=CastChecked<ARiverRunner>(GetOwner());
    auto* Mesh=P->GetMesh();
    const bool Swim=P->Mode==ERunnerMove::Swim;
    Wetness=FMath::FInterpConstantTo(Wetness,Swim?1.:0.,Dt,Swim?3.7:.039);
    if(DressForm)
    {
        // The second body follows the same bones. Only its cloth runs a
        // second solve. Copy the wetness of the equipped outfit to start.
        auto* Actual=P->Robe.Get();
        if(Actual && Actual!=this)
        {
            Wetness=Actual->Wetness;
            Moisture=Actual->Moisture;
            for(int I=0;I<2;++I){Mud[I]=Actual->Mud[I];Skirt[I]=Actual->Skirt[I];}
        }
        Mesh=DressForm.Get();
    }
    // A swim clears the last few strides, not the patina of the base leather.
    // On shore the clay lightens as it dries and gradually flakes off.
    Moisture=FMath::Max(0.f,Moisture-Dt*(Swim?.94f:.038f));
    for(int32 I=0;I<2;I++)
    {
        Mud[I]=FMath::Max(0.f,Mud[I]-Dt*(Swim?.736f:.0048f));
        Skirt[I]=FMath::Max(0.f,Skirt[I]-Dt*(Swim?.95f:.0062f));
        Mesh->SetCustomPrimitiveDataFloat(5+I,Mud[I]);
    }
    Mesh->SetCustomPrimitiveDataFloat(7,Moisture);
    Mesh->SetCustomPrimitiveDataFloat(4,float(Wetness));
    const bool Visible=(DressForm?bDisplayTrain:P->bNightPost) && Mesh->IsVisible() && !P->IsHidden();
    if(IsVisible()!=Visible)SetVisibility(Visible);
    const bool Trim=Visible && Swatch>0;
    if(LeftShoulder && LeftShoulder->IsVisible()!=Trim)LeftShoulder->SetVisibility(Trim);
    if(RightShoulder && RightShoulder->IsVisible()!=Trim)RightShoulder->SetVisibility(Trim);
    if(!Visible){bPlaced=false;return;}
    FFit Present;
    Present.Read(P->GetMesh());
    if(Trim && LeftShoulder && RightShoulder)
    {
        LeftShoulder->SetWorldTransform(Present.Upper[0]);
        RightShoulder->SetWorldTransform(Present.Upper[1]);
    }
    if(P->Veil)
    {
        Present.WristGuard=P->Veil->Clearance();
        Present.Hilt=P->Veil->Hilt();
        const auto Along=(Mesh->GetSocketLocation("hand_l")-Present.Elbow[0]).GetSafeNormal();
        // The glove pushes the cloth aside before the catch releases.
        Present.Tip=Present.Hilt+Along*FMath::Max(13.,22.13*P->Veil->Travel);
    }
    if(!bPlaced || Dt>.167f || FVector::DistSquared(Present.Waist.GetLocation(),Prior.Waist.GetLocation())>FMath::Square(126.))
    {
        Prior=Present;
        bPlaced=false;
        ++Rebases;
    }
    const FRiverHemFloor SurfaceFloor(*P);
    const bool Fold=SurfaceFloor.Rolling>.12 || P->UsingHands() || P->Mode==ERunnerMove::Tea || P->Mode==ERunnerMove::Passage;
    Tuck=FMath::FInterpConstantTo(Tuck,Fold?1.:0.,Dt,3.25);
    const bool Wall=P->Mode==ERunnerMove::Wall || P->Mode==ERunnerMove::Crest || P->Mode==ERunnerMove::Climb;
    Climbing=FMath::FInterpConstantTo(Climbing,Wall?1.:0.,Dt,4.31);
    Immersion=FMath::FInterpConstantTo(Immersion,Swim?1.:0.,Dt,4.55);
    const int32 Count=FMath::Clamp(FMath::CeilToInt(Dt*110.f),1,19);
    const double H=FMath::Min(double(Dt)/Count,.0093);
    for(int32 I=1;I<=Count;I++)
    {
        FFit Pose;
        Pose.Interpolate(Prior,Present,double(I)/Count);
        Time+=H;
        Integrate(Pose,H,!bPlaced,SurfaceFloor);
        bPlaced=true;
    }
    Drape(Present);
    Prior=Present;
}
