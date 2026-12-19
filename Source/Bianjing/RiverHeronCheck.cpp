#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverRobe.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

void ARiverProbe::HeronShow(float Dt)
{
    ++Frame;
    Seconds+=Dt;
    if(!P->bHeron || !P->Robe || !P->Robe->GetMaterial(0) ||
       !P->GetMesh()->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("JianR")))
    {
        Finish(false,TEXT("Missing new coat, face or grip"));return;
    }
    if(P->Resets!=StartResets){Finish(false,TEXT("Unexpected return to quay"));return;}
    auto& R=*P->Robe;
    if(R.Steps)
    {
        Peak(TEXT("coat_motion"),R.WindMotion);
        Peak(TEXT("coat_lee"),R.Trail);
        Peak(TEXT("coat_damp"),R.Wetness);
        for(const FVector& V:R.Surface())if(V.ContainsNaN() || V.SizeSquared()>FMath::Square(145.))
        {Finish(false,TEXT("Unbounded cloth vertex"));return;}
    }
    if(Name.Contains(TEXT("Bank"))){RiverbankShow(Dt);return;}
    if(Name.Contains(TEXT("Spire"))){SpireShow(Dt);return;}
    if(Name.Contains(TEXT("Coach"))){CoachShow(Dt);return;}
    if(Name.Contains(TEXT("Ward"))){WardShow(Dt);return;}
    if(Name.Contains(TEXT("Shatter"))){ShatterShow(Dt);return;}
    if(Name.Contains(TEXT("Blade"))){BladeShow(Dt);return;}
    const double T=Seconds;
    // A clear sight line through a stepped court for comparing hems and faces.
    const bool Court=Name.Contains(TEXT("Court"));
    if(Frame==1 && Court)Stand({-3711.,-10062.,.05},90.f);
    if(Court && T>.5 && T<5.7 && FMath::Abs(P->GetActorLocation().Z-92.2)>7.)
    {Finish(false,TEXT("Portrait must start on the street"));return;}
    const FVector Here=P->GetActorLocation();
    if(Name.Contains(TEXT("Behind")))
    {
        Plate(.97f,TEXT("Chase"));Plate(2.67f,TEXT("Street"));Plate(4.97f,TEXT("Rush"));
        if(T>1.64 && T<5.47)P->AddMovementInput(FVector::ForwardVector,1.f,true);
        if(T>3.3)P->StrideOn();
        if(T>6.21)Finish(R.Steps>144 && R.MaxReach<135.,TEXT("Normal lens and camera boom"));
        return;
    }
    static const float Times[]={1.35f,2.17f,3.07f,3.91f,4.64f,5.29f,5.75f,6.36f,7.11f,7.46f,7.83f,8.38f,9.06f,9.73f,10.27f,11.06f};
    auto Ease=[&](double A,double B){return FMath::SmoothStep(A,B,T);};
    const double Spin=(Court?103.:13.)-86.*Ease(1.95,3.76)-111.*Ease(3.76,5.26)+61.*Ease(5.67,8.37)+48.*Ease(8.43,9.47);
    const double Close=Ease(1.41,2.05)-Ease(2.36,3.08);
    const double Detail=Ease(4.93,5.41)-Ease(5.79,6.55);
    const double Range=307.-168.*Close-43.*Detail+51.*Ease(6.23,8.6);
    const double Up=55.*Close+28.*Detail+1.;
    const auto Focus=Here+FVector(0.,0.,Up);
    const auto Eye=Focus+FRotator(0,Spin,0).Vector()*Range+FVector(0.,0.,7.+11.*Close+42.*Detail);
#if WITH_EDITOR
    if(Court && Name.Contains(TEXT("Thread")))
    {
        // A continuous pass from the torn shoulder to the repaired hem,
        // then follow the first step without moving the simulation clock.
        const double Fall=Ease(2.13,4.96);
        const double Pull=Ease(5.63,8.27);
        const double Sweep=-138.+51.*Ease(.82,4.18)+62.*Ease(4.33,8.43);
        const FVector Target=Here+FVector(-16.*(1.-Ease(1.46,3.08)), -9.-5.*Fall, 47.-100.*Fall+51.*Pull);
        const FVector Camera=Target+FRotator(0,Sweep,0).Vector()*(81.+17.*Fall+283.*Pull)+
            FVector(0.,0.,9.+4.*Fall-15.*Pull);
        Scope(Camera,Target,51.f+5.f*Pull);
    }
    else
#endif
    {
        Scope(Eye,Focus,64.f-3.f*Close);
    }
    if(T>5.77 && T<9.82)
    {
        if(T<6.71)P->StrollOn();
        else P->StrollOff();
        if(T>7.73)P->StrideOn();
        P->AddMovementInput(Court?FVector::RightVector:FVector::ForwardVector,1.f,true);
    }
    for(int I=0;I<UE_ARRAY_COUNT(Times);I++)Plate(Times[I],FString::Printf(TEXT("Angle%02d"),I));
    if(T>11.39)
    {
        const auto* Motion=Cast<URiverMotion>(P->GetMesh()->GetAnimInstance());
        const bool Crossed=!Court || (Here.Y>-8875. && Here.Z>78. && Here.Z<116.);
        Finish(Crossed && Motion && Motion->bFlow && P->Expression.bFace && R.Steps>520 && R.MaxReach>56. && R.MaxReach<135. &&
               Traits.FindRef(TEXT("coat_motion"))>4.,TEXT("Face, garment, slow walk and sprint"));
    }
}
