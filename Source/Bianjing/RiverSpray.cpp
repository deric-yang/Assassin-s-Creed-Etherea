#include "RiverCurrent.h"
#include "RiverJoinery.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverTraverse.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"

namespace
{
    constexpr float Gravity=980.f;
    constexpr double Line=URiverTraverse::Surface;
    const auto Vertical=FVector::UpVector;
    FVector Unit(double A){return {FMath::Cos(A),FMath::Sin(A),0.};}
}
void URiverCurrent::CrestSheet(const FDisturbance& E)
{
    if(Sheets.Num()>=8 || GUsingNullRHI)return;
    const FVector Dir=E.Velocity.GetSafeNormal2D();
    const double Angle=Dir.IsNearlyZero()?Jitter.FRandRange(.0f,6.28318f):FMath::Atan2(Dir.Y,Dir.X);
    Sheets.Add({{E.Location.X,E.Location.Y,Line},FVector(E.Velocity.X,E.Velocity.Y,0.)*.208f,0.f,
        float(Angle),FMath::Clamp(E.Power,.32f,1.563f),E.bEntry});
}
void URiverCurrent::Launch(const FDisturbance& E)
{
    const float K=E.Power;
    // Integrate deposits at fixed time intervals even when several wrist
    // contacts arrive in a single render frame.
    Push(E.Location,13.6f+15.7f*K,-136.f*K,FMath::Min(.921f,K*.873f));
    if(E.bEntry && Rider->Sound)Rider->Sound->Theatre("Ford",E.Location,.61f*K);
    const bool Directed=!E.Velocity.IsNearlyZero(8.);
    if(!Directed && K<.414f)return;
    ++Bursts;
    if(E.bEntry || (Directed && K>.354f))CrestSheet(E);
    const float Heading=Directed?float(FMath::Atan2(E.Velocity.Y,E.Velocity.X)):Time;
    const int N=FMath::Min(296-Beads.Num(),E.bEntry?FMath::RoundToInt(93*K):FMath::RoundToInt(31*K));
    for(int I=0;I<N;++I)
    {
        const float A=Heading+(E.bEntry||!Directed?Jitter.FRandRange(-PI,PI):Jitter.FRandRange(-1.52f,1.52f));
        const auto R=Unit(A);
        const auto Axis=FVector(E.Velocity.X,E.Velocity.Y,0.)*.183;
        const auto Pos=FVector(E.Location.X,E.Location.Y,Line)+R*Jitter.FRandRange(5.f,24.f)*K;
        const float Speed=(E.bEntry?Jitter.FRandRange(93.f,204.f):Jitter.FRandRange(61.f,177.f))*(.68f+.38f*K);
        const float Lift=(E.bEntry?Jitter.FRandRange(119.f,363.f):Jitter.FRandRange(52.f,177.f))*(.63f+K*.42f);
        const auto Velocity=Axis+Speed*R+Vertical*Lift;
        const float Radius=(.367f+1.64f*FMath::Square(Jitter.FRand()))*(.691f+K*.34f);
        Beads.Add({Pos+Vertical*(1.428+HeightAt(Pos)),Velocity,Radius,0.f,Jitter.FRand()*6.283f});
        ++Generated;
    }
}

void URiverCurrent::Afloat(float Dt)
{
    if(Sheets.IsEmpty() && Beads.IsEmpty())
    {
        if(Spray && Spray->IsVisible())Spray->SetVisibility(false);
        return;
    }
    const auto* Cam=UGameplayStatics::GetPlayerCameraManager(Rider,0);
    const auto Eye=Cam?Cam->GetCameraLocation():Rider->GetActorLocation()+Vertical*141.;
    River::FHandwork M;
    auto Vertex=[&](FVector P,FVector2D ST,float Life,float Seed,float Shine)
    {
        M.P.Add(P);
        M.N.Add(Vertical);
        M.Properties.Add(ST);M.Grain.Emplace(Life,Seed);
        M.Tints.Add(FLinearColor(Shine,.97f*Shine,.91f*Shine,1.f));
    };
    for(int I=Beads.Num()-1;I>=0;--I)
    {
        auto& B=Beads[I];
        // Constant gravity and mild horizontal drag. Permit only one
        // secondary wave on splashdown and no recursive spray.
        B.Life+=Dt;
        B.At+=B.Velocity*Dt-Vertical*(.5f*Gravity*Dt*Dt);
        B.Velocity*=FMath::Exp(-.317f*Dt);
        B.Velocity.Z-=Gravity*Dt;
        HighestDrop=FMath::Max(HighestDrop,float(B.At.Z-Line));
        if((B.At.Z<=Line+HeightAt(B.At) && B.Velocity.Z<0.) || B.Life>1.04f)
        {
            if(B.Size>1.16f)
            {
                ++Rebounds;
                Push(B.At,10.36f,-17.641f*B.Size,.15f);
            }
            Beads.RemoveAtSwap(I,1,EAllowShrinking::No);continue;
        }
        if(GUsingNullRHI)continue;
        const auto View=(Eye-B.At).GetSafeNormal();
        const auto Along=FVector::VectorPlaneProject(B.Velocity,View).GetSafeNormal(.01,Vertical);
        const float BeadSize=B.Size*(.487f+.07f*FMath::Cos(B.Spin*3.861))*FMath::SmoothStep(37.f,163.f,float(FVector::Distance(Eye,B.At)));
        if(BeadSize<.029f)continue;
        const auto Width=View.Cross(Along).GetSafeNormal()*BeadSize;
        const auto Tail=Along*BeadSize*(1.09+.00322*B.Velocity.Size());
        const int A=M.P.Num();
        const float Shine=.394f+.417f*FMath::Square(FMath::Cos(B.Spin+B.Life*13.26f));
        Vertex(B.At-Width-Tail,{0,0},1.f,B.Spin,Shine);
        Vertex(B.At+Width-Tail,{1,0},1.f,B.Spin,Shine);
        Vertex(B.At+Width+Tail,{1,1},1.f,B.Spin,Shine);
        Vertex(B.At-Width+Tail,{0,1},1.f,B.Spin,Shine);
        M.Faces.Append({A,A+1,A+2,A,A+2,A+3});
    }
    // A scalloped crown follows the leading rim of each entry or pull.
    // Circumference, vertical speed and breakup vary around the crest.
    for(int I=Sheets.Num()-1;I>=0;--I)
    {
        auto& S=Sheets[I];
        const float Age=S.Age+=Dt;
        const float Span=S.bEntry?.526f:.285f;
        if(Age>=Span){Sheets.RemoveAtSwap(I,1,EAllowShrinking::No);continue;}
        const float K=S.Size,Fall=.5f*Gravity;
        const float Sweep=S.bEntry?UE_PI:1.358f;
        const int N=S.bEntry?167:49;
        const float Life=(1.f-FMath::SmoothStep(.247f,.979f,Age/Span))*FMath::SmoothStep(.0f,.041f,Age);
        for(int J=0;J<=N;++J)
        {
            const float U=J/float(N);
            const float A=S.Angle+(2.f*U-1.f)*Sweep;
            const auto R=Unit(A);
            const float Edge=S.bEntry?1.f:FMath::SmoothStep(.0f,.194f,FMath::Min(U,1.f-U));
            const float Fold=.54f+.137f*FMath::Sin(A*5.f)+.177f*FMath::Sin(A*13.f)+.111f*FMath::Cos(A*23.f)+.071f*FMath::Sin(A*31.f+.742f);
            const float Lift=(S.bEntry?193.f:127.f)*(.42f+.639f*K)*(.698f+.752f*Fold);
            const float High=FMath::Max(.0f,(Lift-Fall*Age)*Age)*Edge;
            const float Radius=(S.bEntry?19.f:11.f)*K+(S.bEntry?137.f:97.f)*Age*(.842f+Fold*.362f);
            for(int H=0;H<4;++H)
            {
                const float V=H/3.f;
                const auto At=S.Origin+R*(Radius*(.756f+.244f*V)-FMath::Sin(V*UE_PI)*2.79f)+S.Carry*Age;
                const float Top=V*High+(1.f-V)*(HeightAt(At)-1.9f);
                const int B=M.P.Num();
                Vertex(At+Vertical*Top,{2.+U*6.,V},Life*Edge,S.Angle,.66f+.317f*Fold);
                if(H && J)M.Faces.Append({B-5,B-1,B,B-5,B,B-4});
            }
        }
    }
    if(GUsingNullRHI)return;
    if(!Spray)
    {
        Spray=River::Movable<UProceduralMeshComponent>(Rider,Rider->GetRootComponent());
        Spray->SetAbsolute(true,true,true);
        Spray->SetWorldTransform(FTransform::Identity);
        Spray->SetCastShadow(false);
        Spray->SetVisibleInRayTracing(false);
        Spray->SetAffectDistanceFieldLighting(false);
        Spray->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_LiftedWater")));
    }
    if(M.Faces.IsEmpty()){Spray->SetVisibility(false);return;}
    if(!Spray->IsVisible())Spray->SetVisibility(true);
    const TArray<FVector2D> Empty;
    const TArray<FProcMeshTangent> Basis;
    Spray->CreateMeshSection_LinearColor(0,M.P,M.Faces,M.N,M.Properties,M.Grain,Empty,Empty,M.Tints,Basis,false,false);
}
