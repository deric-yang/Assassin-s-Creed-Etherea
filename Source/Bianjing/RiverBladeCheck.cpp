#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverMotion.h"
#include "ProceduralMeshComponent.h"

void ARiverProbe::BladeShow(float Dt)
{
    auto* S=P->Steel.Get();
    if(!S || !S->Sword || !S->Sword->GetMaterial(0))
    {
        Finish(false,TEXT("Missing blade"));return;
    }
    const float T=Seconds;
#if WITH_EDITOR
    if(Frame==1 && Name.Contains(TEXT("Court")))Stand({-3711.,-10062.,.05},90.f);
#endif
    auto Once=[&](float A){return T>=A && T-Dt<A;};
    if(Once(.87f) || Once(1.25f) || Once(1.82f))P->PointAt();
    if(Once(4.59f))P->ReturnBlade();
    if(Once(5.64f))P->PointAt();
    if(Once(7.69f))P->ReturnBlade();
    if(Once(8.76f))P->ReturnBlade();
    if(Once(10.9f))P->ReturnBlade();
    if(S->IsSharp())
    {
        Peak(TEXT("live_stage"),S->Stage());
        const double Length=(S->Point(99.1)-S->Point(8.1)).Length();
        Peak(TEXT("blade_length_error"),FMath::Abs(Length-91.));
        Peak(TEXT("grip"),P->GetMesh()->GetMorphTarget(TEXT("JianR")));
        if(S->Point(99.1).ContainsNaN()){Finish(false,TEXT("Invalid blade transform"));return;}
    }
    Peak(TEXT("blade_speed"),S->BladeSpeed);Peak(TEXT("draw_error"),S->LatchError);
    if(!Name.Contains(TEXT("Chase")))
    {
        const bool Inspect=Name.Contains(TEXT("Inspect"));
        auto Ease=[&](double A,double B){return FMath::SmoothStep(A,B,double(T));};
        const auto Here=P->GetActorLocation();
        double Spin=Inspect?-38.:-168.+84.*Ease(.46,1.38)+127.*Ease(1.58,3.29)+39.*Ease(3.71,5.4)-94.*Ease(5.57,6.94)-79.*Ease(7.4,9.4);
        const double Close=Ease(8.01,9.1)-Ease(10.43,11.21);
        FVector Aim=Here+FVector(12.-18.*Close,19.*Close,2.+4.*Close);
#if WITH_EDITOR
        // Use the open foreground of the pagoda court for blade inspection.
        if(Name.Contains(TEXT("Court")))
        {
            Spin=7.+59.*Ease(.51,2.51)+39.*Ease(2.51,4.39);
            Aim=Here+FVector(-4.,19.,.8);
        }
#endif
        const FVector Eye=Aim+FRotator(0.,Spin,0).Vector()*(407.-206.*Close-68.*(1.-Ease(.61,1.10)))+FVector(0.,0.,29.+41.*Close);
        Scope(Eye,Aim,58.f);
    }
    constexpr float Plates[]={.57f,.96f,1.021f,1.107f,1.196f,1.28f,1.411f,1.526f,1.581f,1.62f,1.74f,1.83f,
        1.969f,2.046f,2.122f,2.23f,2.38f,2.556f,2.71f,2.843f,2.893f,2.972f,3.063f,3.28f,3.72f,4.242f,4.83f,5.34f,
        5.82f,6.263f,6.378f,7.34f,8.4f,9.24f,9.786f,10.16f,10.44f,11.179f,11.268f,11.89f};
    for(int I=0;I<UE_ARRAY_COUNT(Plates);I++)Plate(Plates[I],FString::Printf(TEXT("Cut%02d"),I));
    if(T>12.16)
    {
        Trait(TEXT("strikes"),S->Strokes);
        Trait(TEXT("starts"),S->Started);
        Trait(TEXT("finishes"),S->Finished);
        Trait(TEXT("chain"),S->Combinations);
        Trait(TEXT("travel"),S->Reached);
        Trait(TEXT("contacts"),S->HitFrames);
        Trait(TEXT("draws"),S->Uncovered);
        Trait(TEXT("sheathed"),S->Returned);
        Finish(S->Started==4 && S->Strokes==4 && S->Finished==4 && S->Combinations==1 && !S->IsDrawn() &&
               S->Uncovered==3 && S->Returned==3 && S->HitFrames>6 && S->BladeSpeed>615. && S->Reached>133. &&
               Traits.FindRef(TEXT("blade_length_error"))<.001 && Traits.FindRef(TEXT("grip"))>.98,
               TEXT("Three strikes, single, return and manual draw"));
    }
}
