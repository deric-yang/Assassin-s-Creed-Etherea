#include "RiverProbe.h"

#if WITH_EDITOR
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "Engine/World.h"
#include "Misc/FileHelper.h"

// Sample the real collision, not the rendered bounding boxes. Each run
// begins from an independent standing position. Advance the climbing
// component directly. The crag* routes test actual player inputs, time,
// camera, hands and transitions back into character movement separately.
void ARiverProbe::FacadeChecks(float Dt)
{
    if(++Frame<7)return;
    if(Name.StartsWith(TEXT("facadeForeshore"))){ForeshoreChecks(Dt);return;}
    TArray<FString> Rows;
    if(!GUsingNullRHI || !FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectDir()/TEXT("QA/Facades.csv"))))
    {
        Finish(false,TEXT("Generate QA/Facades.csv before using -nullrhi"));return;
    }
    auto* M=P->GetCharacterMovement();
    auto* T=P->Traverse.Get();
    const FVector Up=FVector::UpVector;
    const FCollisionShape Capsule=FCollisionShape::MakeCapsule(33.f,90.f);
    const FCollisionQueryParams Mask(SCENE_QUERY_STAT(RiverAllFacades),false,P);
    auto Free=[&](const FVector& A){return !GetWorld()->OverlapBlockingTestByChannel(A,FQuat::Identity,ECC_Pawn,Capsule,Mask);};
    auto Trace=[&](FHitResult& H,const FVector& A,const FVector& B)
    {
        return GetWorld()->LineTraceSingleByChannel(H,A,B,ECC_Pawn,Mask);
    };
    TSet<FString> Seen;
    int32 Probed=0,Miss=0,Slips=0,Tops=0,Stopped=0,Stuck=0;
    FString Record=TEXT("id,name,side,lane,band,x,y,start,yaw,top,gap,outcome,dz,max,dx,last,under,head,flat\n");
    P->bClear=true;P->bTitle=false;
    P->StrideOff();P->StrollOff();
    Dt=FMath::Clamp(Dt,1.f/132.f,1.f/24.f);
    int32 Only=INDEX_NONE,Side=INDEX_NONE;
    FParse::Value(FCommandLine::Get(),TEXT("FacadeBox="),Only);
    FParse::Value(FCommandLine::Get(),TEXT("FacadeSide="),Side);
    for(const FString& Line:Rows)
    {
        TArray<FString> Col;
        if(Line.ParseIntoArray(Col,TEXT(","),false)!=11)continue;
        auto N=[&](int32 J){return FCString::Atod(*Col[J]);};
        if((Only!=INDEX_NONE && N(0)!=Only) || (Side!=INDEX_NONE && N(2)!=Side))continue;
        const FRotator Yaw(0,N(8),0);
        const FVector To=Yaw.Vector(),Upper(N(5),N(6),N(7));
        double StartZ=Upper.Z,Peak=0.,Lift=0.,Out=0.,Crown=0.,Head=0.;
        bool bFlat=false,bUnder=false;
        auto Mark=[&](const TCHAR* Code)
        {
            Record+=FString::Printf(TEXT("%s,%s,%s,%s,%s,%.2f,%.2f,%.2f,%s,%s,%s,%s,%.2f,%.2f,%.2f,%.2f,%d,%.2f,%d\n"),
                *Col[0],*Col[1],*Col[2],*Col[3],*Col[4],Upper.X,Upper.Y,StartZ,*Col[8],*Col[9],*Col[10],Code,
                Lift,Peak,Out,Crown,int32(bUnder),Head,int32(bFlat));
        };
        FHitResult Floor,H;
        if(!Trace(Floor,Upper,Upper-Up*226.) || Floor.bStartPenetrating || Floor.ImpactNormal.Z<.72)
        {Mark(TEXT("floor"));continue;}
        const FVector At=Floor.ImpactPoint+Up*92.16;
        StartZ=At.Z;
        if(N(9)-At.Z<15.){Mark(TEXT("short"));continue;}
        if(!Free(At)){Mark(TEXT("buried"));continue;}
        const FVector Shoulder=At+Up*12.;
        if(!Trace(H,Shoulder,Shoulder+To*(N(10)+3.)) || H.bStartPenetrating || FVector::DotProduct(To,H.ImpactNormal)>-.975)
        {Mark(TEXT("inside"));continue;}
        if(FMath::Abs(H.Distance-N(10))>1.6){Mark(TEXT("offset"));continue;}
        const FString Key=FString::Printf(TEXT("%.0f %.0f %.0f %.2f %.2f"),At.X,At.Y,At.Z,To.X,To.Y);
        if(Seen.Contains(Key)){Mark(TEXT("duplicate"));continue;}
        Seen.Add(Key);++Probed;
        const FVector Target(At.X,At.Y,N(9)+92.16);
        const FVector End=Target+To*(N(10)+42.);
        bFlat=Free(End) && Trace(H,End,End-Up*96.) && H.ImpactNormal.Z>.72 && FMath::Abs(H.ImpactPoint.Z-N(9))<1.6;
        Head=Trace(H,At,At+Up*5000.)?H.Distance-90.:5000.;
        P->StopJumping();
        M->StopMovementImmediately();M->ClearAccumulatedForces();M->SetMovementMode(MOVE_Walking);
        P->SetActorLocationAndRotation(At,Yaw,false,nullptr,ETeleportType::TeleportPhysics);
        P->GetController()->SetControlRotation(Yaw);
        T->Reset();T->Stick=FVector2D(1.,0.);
        if(!T->Grab()){++Miss;Mark(TEXT("miss"));continue;}
        const int32 Before=T->WallTops;
        const FVector InitialFace=T->Face;
        FVector LastTest=At;
        double Still=0.;
        const int32 Steps=FMath::CeilToInt(37./Dt);
        for(int32 K=0;K<Steps;++K)
        {
            T->Advance(Dt);
            if(Only!=INDEX_NONE && (K<14 || K%10==0))
            {
                FHitResult L,B;
                const FVector Now=P->GetActorLocation();
                const double Clear=Trace(L,Now,Now+Up*800.)?L.Distance:1000.;
                const double Back=Trace(B,Now,Now-To*400.)?B.Distance:1000.;
                UE_LOG(LogTemp,Display,TEXT("BIAN edge %d %.2f %.2f %.2f gap %.2f under %d roof %.2f back %.2f"),
                    K,Now.X,Now.Y,Now.Z,double(T->Facade),int32(T->bUnder),Clear,Back);
            }
            if(T->bUnder)bUnder=true;
            const FVector Delta=P->GetActorLocation()-At;
            Lift=Delta.Z;Peak=FMath::Max(Peak,Lift);
            Out=FVector::DotProduct(Delta,-InitialFace);
            Crown=At.Z+Lift;
            if(P->Mode==ERunnerMove::Free)break;
            if(FVector::DistSquared(LastTest,P->GetActorLocation())>.25)
            {
                LastTest=P->GetActorLocation();
                Still=0.;
            }
            else Still+=Dt;
            if(Still>.91)break;
        }
        if(T->WallTops>Before){++Tops;Mark(TEXT("over"));}
        else if(P->Mode==ERunnerMove::Free){++Slips;Mark(TEXT("slip"));}
        else if(Peak<60. && Head>84. && FMath::Abs(Out)<10.){++Stuck;Mark(TEXT("stuck"));}
        else {++Stopped;Mark(Head<91.?TEXT("blocked"):TEXT("hold"));}
        if(P->Mode!=ERunnerMove::Free)P->EndMove();
    }
    T->Reset();
    const FString Summary=FString::Printf(TEXT("Starts %d miss %d slip %d crest %d hold %d stuck %d"),Probed,Miss,Slips,Tops,Stopped,Stuck);
    const bool Saved=FFileHelper::SaveStringToFile(Record,*(RootFolder/TEXT("Facades.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    Finish(Saved && Probed>0 && !Miss && !Slips && !Stuck,Summary);
}
#endif
