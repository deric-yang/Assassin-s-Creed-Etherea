#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverGarden.h"
#include "RiverSound.h"
#include "RiverLoam.h"
#include "RiverRobe.h"
#include "RiverTraverse.h"
#include "GameFramework/CharacterMovementComponent.h"

void ARiverProbe::RiverbankShow(float Dt)
{
    const auto* Yard=P->Garden.Get();
    const auto* Sound=P->Sound.Get();
    if(!Yard || !Sound || !River::RoadDataReady()){Finish(false,TEXT("Missing clay surface"));return;}
    const double T=Seconds;
    if(Name.Contains(TEXT("Rinse")))
    {
        // Same light and view on a fresh coat, after a run on wet earth and
        // after immersion. Only relocate between shots, never edit the mask.
        const FVector Verge(1464.,-5384.,.03);
        const auto At=[&](double Mark){return T>=Mark && T-Dt<Mark;};
        if(Frame==1 || At(4.68))Stand(Verge,90.f);
        if(T>1.97 && T<4.)
        {
            P->StrideOn();
            P->AddMovementInput(FVector::RightVector,1.f,true);
        }
        if(At(6.66))Stand({1486.,-2147.,.03},180.f);
        if(T>6.97 && T<8.15 && P->Mode==ERunnerMove::Free)P->AddMovementInput(-FVector::ForwardVector,1.f,true);
        if(At(7.12))P->Spring();
        if(At(7.30))P->Unpress();
        const auto& Coat=*P->Robe;
        Peak(TEXT("both_boots"),FMath::Min(Coat.Mud[0],Coat.Mud[1]));
        Peak(TEXT("both_panels"),FMath::Min(Coat.Skirt[0],Coat.Skirt[1]));
        const float Soil=FMath::Max(FMath::Max(Coat.Mud[0],Coat.Mud[1]),FMath::Max(Coat.Skirt[0],Coat.Skirt[1]));
        if(T<1.91)Peak(TEXT("before"),Soil);
        if(T>10.45)Peak(TEXT("after"),Soil);
        if(P->Mode==ERunnerMove::Swim)
        {
            Trait(TEXT("swam"),Dt);
            const bool Back=Traits.FindRef(TEXT("swam"))>1.86;
            if(Back)
            {
                const FVector Course=FVector(1507.,-2147.,0.)-P->GetActorLocation();
                P->GetController()->SetControlRotation(FRotator(-13.,Course.Rotation().Yaw,0.));
            }
            P->Traverse->Stick=FVector2D(1.,0.);
            if(Back && P->Traverse->bBank)P->Spring();
        }
        if(Index==0 && P->Traverse->Exits>0 && P->Mode==ERunnerMove::Free)
        {
            P->Traverse->Stick=FVector2D::ZeroVector;
            Stand(Verge,90.f);
            Index=1;
            MarkSeconds=Seconds;
        }
        const bool Wide=T>6.65 && Index==0;
        const auto Here=P->GetActorLocation();
        const bool Front=(T>1.47 && T<4.55) || (T>5.91 && T<6.66) || (Index==1 && T>MarkSeconds+1.88);
        const auto Focus=Here+FVector(0.,0.,Wide?0.:Front?-61.:-44.);
        const auto Eye=Focus+(Wide?FVector(-66.,-195.,156.):Front?FVector(49.,102.,-13.):FVector(-62.,-122.,11.));
        Scope(Eye,Focus,Wide?72.f:58.f);
        constexpr float Shots[]={1.31f,1.83f,2.89f,3.74f,5.78f,6.43f,7.46f,8.15f,9.76f};
        for(int I=0;I<UE_ARRAY_COUNT(Shots);++I)Plate(Shots[I],FString::Printf(TEXT("Rinse%02d"),I));
        if(Index==1)
        {
            Plate(MarkSeconds+1.73f,TEXT("Rinse09"));
            Plate(MarkSeconds+2.37f,TEXT("Rinse10"));
        }
        if(T>24. || (Index==1 && T>MarkSeconds+2.59))
        {
            const bool Ok=Index==1 && Traits.FindRef(TEXT("both_boots"))>.55 && Traits.FindRef(TEXT("both_panels"))>.45 &&
                Traits.FindRef(TEXT("before"))==0. && Traits.FindRef(TEXT("after"))==0. && Traits.FindRef(TEXT("swam"))>1.5;
            Finish(Ok,TEXT("Wet earth on boots and coat, washed by swimming"));
        }
        return;
    }
    if(Name.Contains(TEXT("Groves")))
    {
        // Stills at actual planted positions. Collision and gait are checked
        // independently by the continuous route below.
        struct FStop {FVector Eye,Aim;float View;};
        static const FStop Plates[]={
            {{-17.49,-11.29,1.11},{-13.28,-18.19,3.41},72},
            {{-13.28,-13.67,1.74},{-16.88,-19.66,1.12},74},
            {{-10.61,-15.21,-.42},{-12.448,-13.61,-1.241},63},
            {{-8.12,-25.14,1.78},{-13.48,-28.76,3.15},76},
            {{-16.97,32.65,1.72},{-13.612,28.76,2.34},78},
            {{-15.57,29.87,.61},{-13.74,29.37,.51},74},
            {{17.29,-49.18,1.38},{13.41,-54.11,2.76},83},
            {{-28.98,-19.2,2.13},{-34.68,-19.2,2.69},73},
            {{-32.12,-18.57,1.56},{-34.68,-19.2,.64},74},
            {{-32.69,16.49,1.73},{-30.22,18.69,1.71},72},
            {{-58.19,-15.61,2.09},{-51.7,-17.937,3.17},74},
            {{-62.37,10.18,1.61},{-57.26,9.22,1.79},68},
            {{-37.11,-101.61,1.74},{-37.11,-121.31,10.14},78},
            {{-109.61,-11.71,1.58},{-138.81,-11.71,4.57},73},
            {{-10.98,-25.27,-.89},{-12.56,-25.61,-1.41},71},
            {{-4.07,-14.687,-.383},{-13.71,-17.61,1.94},61},
            {{-17.61,-42.17,1.81},{-14.61,-51.31,.49},67}};
        P->SetActorHiddenInGame(true);
        if(Index<UE_ARRAY_COUNT(Plates))
        {
            const auto& Q=Plates[Index];
            Scope(Q.Eye*100.,Q.Aim*100.,Q.View);
            if(Seconds>1.516f+.683f*Index)
            {
                Plate(0.f,FString::Printf(TEXT("Plant%02d"),Index));
                ++Index;
            }
        }
        else if(T>14.)Finish(Yard->Beds>185 && Yard->Jars==84,TEXT("Garden and path survey"));
        return;
    }
    const double Side=Name.Contains(TEXT("West"))?-1.:1.;
    if(Frame==1)
    {
        Stand({Side*1692.,-6330.,.03},90.f);
        P->StrideOff();P->StrollOff();
        Index=0;
        return;
    }
    auto Here=P->GetActorLocation();
    auto Speed=P->GetVelocity().Size2D();
    const double Silt=River::Soil(Here);
    if(T>1.12 && T<16.)
    {
        const FVector2D Goals[]={{1694.,-4498.},{1461.,-4200.},{1464.,-5511.},{1708.,-6099.},{3371.,-6199.}};
        if(Index<UE_ARRAY_COUNT(Goals))
        {
            FVector Delta=FVector(Goals[Index].X*Side,Goals[Index].Y,0.)-FVector(Here.X,Here.Y,0.);
            if(Delta.Size2D()<=42.)++Index;
            else
            {
                if(T>2.46)P->StrideOn();
                P->AddMovementInput(Delta.GetSafeNormal(),1.f,true);
            }
        }
        if(Silt>.998 && Here.Y>-5612. && Here.X*Side>1634. && Index==0)Peak(TEXT("clay_cm_s"),Speed);
        if(Silt>.998 && Here.X*Side<1500. && Index==2 && Here.Y<-4700.)Peak(TEXT("shoal_cm_s"),Speed);
        if(Here.X*Side>2121. && Index==4)Peak(TEXT("stone_cm_s"),Speed);
    }
    Peak(TEXT("clay_steps"),Sound->ClaySteps);
    Peak(TEXT("shoal_steps"),Sound->ShoreSteps);
    Peak(TEXT("stone_steps"),Sound->StoneSteps);
    Peak(TEXT("imprints"),Yard->MudPrints);
    Peak(TEXT("tracked"),Yard->Rinsed);
    Peak(TEXT("clods"),Yard->Clods);
    Peak(TEXT("stone_spray"),Yard->StoneSpray);
    Peak(TEXT("foot_l"),Yard->LeftFoot);
    Peak(TEXT("foot_r"),Yard->RightFoot);
    Peak(TEXT("waypoints"),Index);
    Peak(TEXT("repeat"),Sound->Repeats);
    if(!Name.Contains(TEXT("Chase")))
    {
        auto Ease=[&](double A,double B){return FMath::SmoothStep(A,B,T);};
        const double Shoes=Ease(2.2,2.93)-Ease(3.75,4.63)+Ease(8.08,8.81)-Ease(9.24,9.88);
        const double Wide=Ease(4.6,5.94)-Ease(6.82,7.93);
        const double Spin=-108.+148.*Ease(1.92,3.07)-78.*Ease(3.71,5.2)+201.*Ease(5.4,8.11)-96.*Ease(9.11,10.62);
        const auto Focus=Here+FVector(0.,-47.+93.*Ease(4.8,5.93),-11.-71.*Shoes-51.*Wide);
        const auto Arm=FRotator(0,Spin,0).Vector()*(282.-174.*Shoes+119.*Wide);
        Scope(Focus+FVector(Arm.X*Side,Arm.Y,113.+357.*Wide),Focus,64.f);
    }
    constexpr double Views[]={.85,1.86,2.31,2.81,3.04,3.31,3.78,4.21,4.64,5.03,5.61,6.27,6.94,7.61,8.32,8.84,9.16,9.57,10.28,11.51,12.7};
    for(int I=0;I<UE_ARRAY_COUNT(Views);I++)Plate(Views[I],FString::Printf(TEXT("Bank%02d"),I));
    if((Index>=5 && T>13.1) || T>16.)
    {
        const double Dry=Traits.FindRef(TEXT("stone_cm_s")),Clay=Traits.FindRef(TEXT("clay_cm_s")),Wet=Traits.FindRef(TEXT("shoal_cm_s"));
        const bool Pass=Index>=5 && Sound->ClaySteps>6 && Sound->ShoreSteps>4 && Sound->StoneSteps>6 &&
            Sound->Repeats==0 && Yard->MudPrints>14 && Yard->StoneSpray>23 && Yard->Clods>31 && Yard->Rinsed>1 &&
            FMath::Abs(Yard->LeftFoot-Yard->RightFoot)<=2 && Dry>619. && Clay>548. && Clay<Dry-47. && Wet>531. && Wet<Clay-7.;
        Finish(Pass,Pass?TEXT("Bridge apron, wheel rut, wet verge, paved lane"):TEXT("Inspect the landing samples"));
    }
}
