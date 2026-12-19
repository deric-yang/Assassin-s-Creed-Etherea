#include "RiverGarden.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverLoam.h"
#include "RiverRobe.h"
#include "Components/SkeletalMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

using namespace River;

void ARiverGarden::FootMark(bool Landing,float Speed,float Ground,bool Wet)
{
    if(!Player || !Player->GetMesh())return;
    const bool Soft=Ground>.51f;
    const auto* Mesh=Player->GetMesh();
    const auto F=Player->GetActorForwardVector().GetSafeNormal2D();
    const auto Z=FVector::UpVector;
    const float Drive=Landing?1.f:FMath::Clamp(Speed/558.f,.26f,1.12f);
    const FVector Origin=Player->GetActorLocation();
    const FVector Ankle[]={Mesh->GetSocketLocation("foot_l"),Mesh->GetSocketLocation("foot_r")};
    const FVector Toe[]={Mesh->GetSocketLocation("ball_l"),Mesh->GetSocketLocation("ball_r")};
    // Take the leading heel at contact, using the other boot for the next
    // stride. Re-acquire after a stop, vault or turn in place.
    const auto Lead=[&](int I){return (Ankle[I]-Origin).Dot(F)-1.57*FMath::Abs(Ankle[I].Z-9.6);};
    const int First=PreviousFoot<0 || TrackAge>.67f || Landing?(Lead(0)>Lead(1)?0:1):1-PreviousFoot;
    TrackAge=0.f;
    PreviousFoot=Landing?-1:First;
    if(Soft)Film=Wet?3:5;
    for(int K=0;K<=(Landing?1:0);K++)
    {
        const int Foot=(First+K)%2;
        const auto Axis=(Toe[Foot]-Ankle[Foot]).GetSafeNormal2D();
        const auto Forward=Axis.Dot(F)>.46?(F*.26+Axis*.74).GetSafeNormal2D():F;
        const auto Side=Z.Cross(Forward);
        const double Sign=Foot?1.:-1.;
        FVector Centre=Ankle[Foot]+Forward*5.8;
        if(FVector::DistSquared2D(Centre,Origin)>FMath::Square(87.))Centre=Origin+Side*(10.*Sign);
        // Never project onto the canal or the gap underneath a quay.
        if(FMath::Abs(Centre.X)<1304. || FVector::DistSquared2D(Centre,Origin)>FMath::Square(92.))continue;
        const bool Stone=!Soft;
        const bool Slabs=(FMath::Abs(Centre.Y)<431. || FMath::Abs(Centre.Y+6200.)<248.);
        Centre.Z=Stone?(Slabs?2.04:.71):.47;
        if(Foot)++RightFoot;else ++LeftFoot;
        if(Soft && Player->Robe)Player->Robe->SoilBoot(Foot,Drive,Wet);
        if(Soft || Film>0)
        {
            const float Trace=Soft?1.f:.095f*Film;
            const float Life=Soft?(Wet?5.3f:8.6f):3.9f;
            Tracks.Add({Centre,Forward,float(Sign),Life,Life,Trace,float(Soles.FRandRange(.02f,.96f))});
            if(Tracks.Num()>40)Tracks.RemoveAt(0,1,EAllowShrinking::No);
            if(Soft)++MudPrints;
            else{--Film;++Rinsed;}
        }
        const float Power=Wet?.84f:Soft?.65f:.32f;
        const auto Heel=Centre-Forward*7.+Z*2.1;
        const int Count=Soft?FMath::RoundToInt(4.f+Drive*6.f):FMath::RoundToInt(2.f+Drive*3.f);
        for(int J=0;J<Count;++J)
        {
            const auto D=Side*Soles.FRandRange(-1.f,1.f)-Forward*Soles.FRandRange(.02f,1.13f);
            const auto At=Heel+D*Soles.FRandRange(2.1f,8.3f);
            const auto Throw=D*(31.+109.*Drive)+Z*Soles.FRandRange(46.f,137.f)*(.42+.731*Drive);
            if(Soft && J%3!=0)
            {
                FHandwork Clump;
                const double R=Soles.FRandRange(.39f,1.31f)*Drive*(Wet?.813:1.);
                const FFinish Paint(Wet?0x443428:0x614125,0.f,Wet?.213f:.41f);
                Clump.Rod({-R,0.,0.},{.87*R,.26*R,-.41*R},.63*R,.43*R,Paint.Tone(Soles.FRandRange(.732,1.33)),4);
                CastOff(MoveTemp(Clump),At,Throw,Centre.Z-.23,R,.0f);
                Bits.Last().Life=Soles.FRandRange(.61f,1.46f);
                --Shed; // Scenery fracture statistics are separate.
                ++Clods;
            }
            else
            {
                const double Life=Soles.FRandRange(.09f,.213f)*(Stone?.78:1.);
                const uint32 Tone=Stone?(J%2?0xc0dce3:0x8a9da3):(Wet?0x947355:0x906d41);
                Mist(At,Throw*(Stone?.68:.94),Soles.FRandRange(.9f,3.15f)*Drive,
                     Life,Tone,Power*Drive,-698.);
                if(Stone)++StoneSpray;
            }
        }
        if(Soft)Mist(Heel,-Forward*42.+Z*31.,12.*Drive,.392,Wet?0x6e5543:0x856449,.31*Drive,-81.);
    }
}
void ARiverGarden::RainOnTracks(float Dt)
{
    FHandwork Draw;
    const auto Z=FVector::UpVector;
    for(int I=Tracks.Num()-1;I>=0;--I)
    {
        FTrack& T=Tracks[I];
        T.Life-=Dt;
        if(T.Life<=0.){Tracks.RemoveAtSwap(I,1,EAllowShrinking::No);continue;}
        if(GUsingNullRHI)continue;
        const FVector A=T.Heading*18.4,B=Z.Cross(T.Heading)*10.1;
        const FVector C=T.At+Z*(T.Phase*.123);
        const int Start=Draw.P.Num();
        Draw.Quad(C-A-B,C+A-B,C+A+B,C-A+B,Z,FFinish(0x281c12));
        const float Fade=FMath::SmoothStep(.0f,.86f,T.Life/T.End)*T.Stain;
        for(int J=0;J<4;J++)
        {
            Draw.Properties[Start+J]=FVector2D(J==1 || J==2,(J>1)==(T.Side>0.f));
            Draw.Grain[Start+J]=FVector2D(Fade,T.Phase);
        }
    }
    if(Draw.P.IsEmpty()){if(Prints)Prints->SetVisibility(false);return;}
    if(!Prints)
    {
        Prints=Movable<UProceduralMeshComponent>(this,GetRootComponent());
        Prints->SetAbsolute(true,true,true);
        Prints->SetWorldTransform(FTransform::Identity);
        Prints->SetCastShadow(false);
        Prints->SetVisibleInRayTracing(false);
        Prints->SetMaterial(0,Asset<UMaterialInterface>(TEXT("Surfaces/M_Sole")));
    }
    const TArray<FVector2D> Empty;
    const TArray<FProcMeshTangent> Basis;
    Prints->CreateMeshSection_LinearColor(0,Draw.P,Draw.Faces,Draw.N,Draw.Properties,Draw.Grain,Empty,Empty,Draw.Tints,Basis,false,false);
    Prints->SetVisibility(true);
}
