#include "RiverTrain.h"
#include "RiverMode.h"
#include "RiverLaneShow.h"
#include "RiverAssets.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
    struct FStrip
    {
        double Angle,Spread,Height,WidthOut,Hue;
        bool bTape;
        FVector Local(double T,double V) const
        {
            const double A=Angle+V*Spread;
            const double R=(bTape?19.:15.83)+(bTape?.8:2.76)*T;
            return FVector((R+1.36)*FMath::Sin(A),-1.78-R*FMath::Cos(A),3.27-.97*FMath::Sin(A*2.));
        }
    };
    constexpr FStrip Panel[]={
        {-.943,.51,47.6,1.18,.721,false},
        { .931,.53,49.8,1.17,.662,false},
        {-.011,.515,57.3,1.06,.081,false},
        { .723,.117,67.9,.943,.914,true},
        {1.029,.097,51.1,.93,.327,true}
    };
    const FVector Up=FVector::UpVector;
    FVector Deflect(FVector V,const FVector& A,const FVector& B,double Radius)
    {
        const FVector Line=B-A;
        const FVector C=A+Line*FMath::Clamp(FVector::DotProduct(V-A,Line)/FMath::Max(.0001,Line.SizeSquared()),0.,1.);
        const FVector R=V-C;
        const double D=R.SizeSquared();
        return D<Radius*Radius && D>.000001?C+R*(Radius/FMath::Sqrt(D)):V;
    }
}

URiverTrain::URiverTrain(const FObjectInitializer& Init) : Super(Init)
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetReceivesDecals(false);
    SetCastShadow(true);
}
void URiverTrain::FBody::Read(const USkeletalMeshComponent* Mesh)
{
    Belt=Mesh->GetSocketTransform(TEXT("pelvis"));
    Thigh[0]=Mesh->GetSocketLocation(TEXT("thigh_l")); Thigh[1]=Mesh->GetSocketLocation(TEXT("thigh_r"));
    Knee[0]=Mesh->GetSocketLocation(TEXT("calf_l")); Knee[1]=Mesh->GetSocketLocation(TEXT("calf_r"));
    Ankle[0]=Mesh->GetSocketLocation(TEXT("foot_l")); Ankle[1]=Mesh->GetSocketLocation(TEXT("foot_r"));
}
void URiverTrain::FBody::Mix(const FBody& A,const FBody& B,double T)
{
    Belt.Blend(A.Belt,B.Belt,T);
    for(int32 I=0;I<2;I++)
    {
        Thigh[I]=FMath::Lerp(A.Thigh[I],B.Thigh[I],T);
        Knee[I]=FMath::Lerp(A.Knee[I],B.Knee[I],T);
        Ankle[I]=FMath::Lerp(A.Ankle[I],B.Ankle[I],T);
    }
}
FVector URiverTrain::FBody::Outside(FVector V,double T,double Depth) const
{
    for(int32 I=0;I<2;I++)
    {
        V=Deflect(V,Thigh[I],Knee[I],Depth+FMath::Lerp(11.4,8.3,FMath::Min(T*1.31,1.)));
        if(T>.36)V=Deflect(V,Knee[I],Ankle[I],Depth+7.44);
    }
    return V;
}
void URiverTrain::BeginSeams()
{
    auto* P=CastChecked<ARiverRunner>(GetOwner());
    SetAbsolute(true,true,true);
    AddTickPrerequisiteComponent(P->GetMesh());
    SetLightingChannels(true,true,false);
    SetBoundsScale(1.184f);
    SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("People/FerryRunner/Post/M_Windward")));
    Vertices.SetNum(Pieces*N);
    Normals.SetNum(Pieces*N);
    Tex.SetNum(Pieces*N);
    Color.SetNum(Pieces*N);
    Tangents.SetNum(Pieces*N);
    for(int32 I=0;I<Pieces;I++)
    {
        const auto& S=Panel[I];
        for(int32 J=0;J<Rows;J++)for(int32 K=0;K<Columns;K++)
        {
            const int32 At=I*N+J*Columns+K;
            Tex[At]=FVector2D(double(K)/Width,double(J)/Length);
            Color[At]=FLinearColor(S.bTape?1.f:0.f,float(S.Hue),0.f);
            if(J==Length || K==Width)continue;
            Tri.Append({At,At+1,At+Columns,At+1,At+Columns+1,At+Columns});
        }
    }
}

void URiverTrain::Advance(int32 Index,const FBody& Body,double Dt,bool bRebase)
{
    const auto& B=Body.Belt;
    const auto& S=Panel[Index];
    const FVector Left=B.GetUnitAxis(EAxis::X);
    const FVector Aft=-B.GetUnitAxis(EAxis::Y);
    const FVector Out=Aft*FMath::Cos(S.Angle)+Left*FMath::Sin(S.Angle);
    const FVector Pin=B.TransformPositionNoScale(S.Local(0.,0.));
    const double Link=S.Height/Length*(1.-.246*Tuck-.217*Water);
    auto* L=Knot[Index];
    const FVector Down=FMath::Lerp(-Up,-B.GetUnitAxis(EAxis::Z),FMath::Clamp(.82*Water+.39*Tuck,0.,1.));
    if(bRebase)
    {
        const FVector Set=(Down+Out*.173).GetSafeNormal();
        for(int32 J=0;J<Rows;J++)L[J].Here=L[J].Before=Pin+Set*(Link*J);
    }
    const FVector Drag=Pin-L[0].Here;
    L[0].Before=L[0].Here;
    L[0].Here=Pin;
    // Decompose translation from the trailing, world-space velocity.
    // Damping is stronger in the river. A small share of each tug reaches
    // the lower pleats, keeping them clear of the trailing foot in a sprint.
    const double Decay=FMath::Exp(-Dt*((S.bTape?7.:12.)+Water*15.));
    for(int32 J=1;J<Rows;J++)
    {
        const double T=double(J)/Length;
        const double Ruffle=FMath::Sin(Time*5.7-4.8*T+Index*1.37)+.42*FMath::Sin(Time*2.83+Index);
        const FVector Air=Out*(39.+(1.-T)*271.)+Left*((S.bTape?191.:92.)*Ruffle*T)+Aft*(46.+91.*T);
        const FVector Fall=Down*(S.bTape?781.:1260.)+Air;
        const FVector V=((L[J].Here-L[J].Before)*(LastStep>1.e-6?Dt/LastStep:1.)).GetClampedToMaxSize(Dt*1126.);
        const FVector Next=L[J].Here+FMath::Lerp(Drag*(1.-T*(S.bTape?.66:.5)),V,Decay)+Fall*Dt*Dt;
        L[J].Before=L[J].Here;
        L[J].Here=Next;
    }
    for(int32 Pass=0;Pass<6;Pass++)
    {
        for(int32 K=1;K<Rows;K++)
        {
            const int32 J=(Pass&1)?K:Rows-K;
            const double T=double(J)/Length;
            auto& A=L[J-1].Here;
            auto& E=L[J].Here;
            if(!(Pass&1))
            {
                if(J>1 && J<Length)
                    E=FMath::Lerp(E,(A+L[J+1].Here)*.5,(S.bTape?.215:.34));
                const double Away=FVector::DotProduct(E-Pin,Out);
                const double Limit=FMath::Min(4.8,T*17.)-FMath::Max(0.,T-.42)*19.;
                E+=Out*FMath::Max(0.,Limit-Away)*.78;
                E=Body.Outside(E,T,S.bTape?4.66:1.85);
            }
            const FVector D=E-A;
            const double Span=D.Size();
            if(Span<.001){E=A+Down*Link;continue;}
            const FVector Lift=D*(1.-Link/Span);
            const double W=J>1 && Pass!=5?.479:0.;
            A+=Lift*W;
            E-=Lift*(1.-W);
        }
    }
    const double Span=FVector::Distance(Pin,L[Length].Here);
    MaxReach=FMath::Max(MaxReach,Span);
    for(int32 J=1;J<Rows;J++)
        MaxStrain=FMath::Max(MaxStrain,FMath::Abs(FVector::Distance(L[J-1].Here,L[J].Here)/Link-1.));
}

void URiverTrain::Pleats(int32 Index,const FBody& Body)
{
    const auto& B=Body.Belt;
    const auto& S=Panel[Index];
    const auto* L=Knot[Index];
    const FVector Out=B.TransformVectorNoScale(FVector(FMath::Sin(S.Angle),-FMath::Cos(S.Angle),0.));
    FVector Direct=B.TransformVectorNoScale(FVector(FMath::Cos(S.Angle),FMath::Sin(S.Angle),0.));
    const FVector Pin=S.Local(0.,0.);
    for(int32 J=0;J<Rows;J++)
    {
        const double T=double(J)/Length;
        const FVector Along=(L[FMath::Min(J+1,Length)].Here-L[FMath::Max(0,J-1)].Here).GetSafeNormal();
        Direct=FVector::VectorPlaneProject(Direct,Along).GetSafeNormal(UE_SMALL_NUMBER,B.GetUnitAxis(EAxis::X));

        const double Twist=FMath::Sin(Time*4.31+Index*3.56-T*4.2)*T*(S.bTape?.617:.247);
        const FVector Across=FQuat(Along,Twist).RotateVector(Direct);
        const FVector Fold=FVector::CrossProduct(Along,Across);
        for(int32 K=0;K<Columns;K++)
        {
            const int32 At=Index*N+J*Columns+K;
            const double V=-1.+2.*K/Width;
            const FVector Diff=B.TransformVectorNoScale(S.Local(T,V)-Pin);
            const double Curve=FVector::DotProduct(Diff,Out);
            const double Ripple=S.bTape?.134:.635;
            const double Billow=Ripple*FMath::Sin(V*7.82+Index+T*1.66+.476*T*FMath::Sin(Time*3.14));
            const double Point=V*(S.bTape?1.79:2.3)-FMath::Square(V)*1.976;
            const auto Flatten=FMath::SmoothStep(.02,.45,T);
            const double D=FMath::Lerp(Curve,Curve*.367,Flatten);
            FVector Delta=Across*(V*S.Spread*(16.98+T*4.51)*FMath::Lerp(1.,S.WidthOut,T))+
                    Fold*(D+Billow)+Along*(Point*T*T);
            Delta=FMath::Lerp(Diff,Delta,Flatten);
            FVector Position=L[J].Here+Delta;
            if(J)Position=Body.Outside(Position,T,S.bTape?3.11:1.45);
            Vertices[At]=Position-B.GetLocation();
        }
    }
    for(int32 J=0;J<Rows;J++)for(int32 K=0;K<Columns;K++)
    {
        const int32 A=Index*N+J*Columns+K;
        const FVector U=(Vertices[A+(K<Width)]-Vertices[A-(K>0)]).GetSafeNormal();
        const FVector V=Vertices[A+(J<Length?Columns:0)]-Vertices[A-(J>0?Columns:0)];
        Normals[A]=FVector::CrossProduct(V,U).GetSafeNormal(UE_SMALL_NUMBER,Out);
        Tangents[A]=FProcMeshTangent(U,true);
    }
}

void URiverTrain::TickComponent(float Dt,ELevelTick Tick,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,Tick,Fn);
    if(Tri.IsEmpty() || Dt<=0.f)return;
    const auto* P=CastChecked<ARiverRunner>(GetOwner());
    const bool bWorn=P->bNightPost && P->Mantle && P->Mantle->IsVisible() && P->GetMesh()->IsVisible();
    if(IsVisible()!=bWorn)SetVisibility(bWorn);
    if(!bWorn){bPlaced=false;return;}
    FBody Pose;
    Pose.Read(P->GetMesh());
    if(!bPlaced || Dt>.144f || FVector::DistSquared(Pose.Belt.GetLocation(),Prior.Belt.GetLocation())>FMath::Square(118.))
    {
        bPlaced=false;
        Prior=Pose;
        ++Rebases;
    }
    const bool Print=P->Mode==ERunnerMove::Market && P->Fair && P->Fair->Game==ELaneGame::Print;
    Tuck=FMath::FInterpConstantTo(Tuck,Print || P->UsingHands() || P->Mode==ERunnerMove::Tea || P->Mode==ERunnerMove::Passage?1.:0.,Dt,2.75);
    Water=FMath::FInterpConstantTo(Water,P->Mode==ERunnerMove::Swim?1.:0.,Dt,4.);
    const int32 Parts=FMath::Clamp(FMath::CeilToInt(Dt*116.),1,18);
    const double H=FMath::Min(double(Dt)/Parts,.009);
    for(int32 J=1;J<=Parts;J++)
    {
        Time+=H;
        FBody Here;
        Here.Mix(Prior,Pose,double(J)/Parts);
        for(int32 I=0;I<Pieces;I++)Advance(I,Here,H,!bPlaced);
        LastStep=H;
        bPlaced=true;
        ++Steps;
    }
    for(int32 I=0;I<Pieces;I++)Pleats(I,Pose);
    SetWorldLocationAndRotation(Pose.Belt.GetLocation(),FQuat::Identity);
    if(bDrawn)UpdateMeshSection_LinearColor(0,Vertices,Normals,Tex,Color,Tangents);
    else
    {
        CreateMeshSection_LinearColor(0,Vertices,Tri,Normals,Tex,Color,Tangents,false);
        bDrawn=true;
    }
    Prior=Pose;
}
