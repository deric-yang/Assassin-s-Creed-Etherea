#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"

// Jump between the neighbourhoods and skip only the silences between calls.
// The earshot rule, occlusion, nearest-speaker query, mixer, captions and
// morph weights are the same as in play. No voice is forced onto the channel.
void ARiverProbe::HearNeighbours()
{
    auto& H=*P->Eaves;
    auto& R=H.Recital;
    if(!R.bTest || R.Porches.Num()!=83 || !H.Journal.bIsolated)
    {Finish(false,TEXT("Requires an isolated recital with sound"));return;}
    if(Index==R.Porches.Num())
    {
        Peak(TEXT("started"),R.Started);Peak(TEXT("porch_requests"),R.Requests);
        Peak(TEXT("cast"),Lessons.Num());Peak(TEXT("vowels"),R.Vowels);
        Finish(R.Requests==R.Started && !R.Missing && Lessons.Num()==R.Porches.Num() &&
               !Traits.FindRef(TEXT("wrong_reader")) && P->Resets==StartResets,
               TEXT("Audible from solid ground, including all four outer villages"));
        return;
    }
    const auto& At=R.Porches[Index];
    const auto& N=H.People[At.Person];
    auto Advance=[&](int32 Stage){RouteStep=Stage;MarkSeconds=Seconds;};
    auto End=[&](bool Success)
    {
        if(!Success)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missed %s %s in %d heard %s cooldown %.3f voice %d"),
                   *At.Key,*N.Type,RouteStep,*R.Last,At.Again-R.Elapsed,int32(N.Expression.bFace));
            Trait(TEXT("wrong_reader"));
        }
        else Lessons.Add(At.Key);
        R.Hush();R.Next=R.Elapsed+4.f;
        ++Index;Advance(0);
    };
    const double Time=Seconds-MarkSeconds;
    if(!RouteStep)
    {
        R.Next=R.Elapsed+4.f;
        Stand(N.At+FVector(0.,0.,1.),N.Angle);
        Advance(1);RouteAction=0;return;
    }
    if(RouteStep==1)
    {
        if(Time>3.){End(false);return;}
        if(!N.Body || !N.Body->IsVisible() || Time<.27)return;
        const auto Mouth=[](const FVisitor& A)
        {return A.Body->GetComponentLocation()+FVector(0.,0.,(A.Seated?111.:144.)*A.Size);};
        const auto Actor=N.Body->GetComponentLocation();
        const auto Target=Mouth(N);
        const auto* Shell=P->GetCapsuleComponent();
        const double HH=Shell->GetScaledCapsuleHalfHeight();
        const FCollisionShape Radius=FCollisionShape::MakeCapsule(Shell->GetScaledCapsuleRadius(),HH);
        const FCollisionQueryParams Q(SCENE_QUERY_STAT(VoiceLane),false,P);
        double Best=-1.e9;FVector Floor=Actor;bool Found=false;
        for(const double D:{114.,89.,148.,204.,271.,340.,404.})
            for(int32 J=0;J<20;++J)
            {
                const double Angle=18.*J+RouteAction*7.;
                const FVector XY=Actor+FRotator(0.,N.Angle+Angle,0.).Vector()*D;
                FHitResult Ground;
                if(!GetWorld()->LineTraceSingleByChannel(Ground,XY+FVector(0.,0.,56.),XY-FVector(0.,0.,103.),ECC_Pawn,Q) ||
                   Ground.ImpactNormal.Z<.74)continue;
                const FVector Centre=Ground.ImpactPoint+FVector(0.,0.,HH+3.);
                if(GetWorld()->OverlapBlockingTestByChannel(Centre,FQuat::Identity,ECC_Pawn,Radius,Q))continue;
                const FVector Ear=Centre+FVector(0.,0.,48.);
                const double Gap=FVector::Dist(Target,Ear);
                if(Gap>471. || GetWorld()->LineTraceTestByChannel(Ear,Target,ECC_Visibility,Q))continue;
                double Lead=476.-Gap;
                for(const auto& Friend:R.Porches)
                {
                    const auto& B=H.People[Friend.Person];
                    if(&B==&N || !B.Body || !B.Body->IsVisible() || B.Missing)continue;
                    const double Spare=FVector::Dist(Mouth(B),Ear)-Gap;
                    if(Spare<Lead && !GetWorld()->LineTraceTestByChannel(Ear,Mouth(B),ECC_Visibility,Q))Lead=Spare;
                }
                const double Score=FMath::Min(Lead,105.)-FMath::Abs(D-114.)*.25+
                    18.*FMath::Cos(FMath::DegreesToRadians(Angle));
                if(Score>Best){Best=Score;Found=true;Floor=Ground.ImpactPoint;}
            }
        if(!Found){End(false);return;}
        Stand(Floor,(Actor-Floor).Rotation().Yaw);
        // Let all neighbours compete, including anyone heard on the last step.
        for(auto& Por:R.Porches)Por.Again=0.f;
        R.Next=R.Elapsed+.074f;PlateRow=R.Vowels;
        Advance(2);return;
    }
    if(RouteStep==2)
    {
        if(!R.Last.IsEmpty() && R.Last!=At.Key && RouteAction<4)
        {
            R.Hush();R.Next=R.Elapsed+4.f;
            ++RouteAction;Trait(TEXT("alternates"));Advance(1);return;
        }
        if(Time>2.46){End(false);return;}
        if(R.Last.IsEmpty())return;
        if(R.Last!=At.Key || R.Talker!=At.Person || R.Caption!=At.Text || R.Speaker!=At.Name ||
           !R.Audio.IsValid() || !R.Audio->IsPlaying())
        {End(false);return;}
        Peak(TEXT("distance"),FVector::Dist2D(N.Body->GetComponentLocation(),P->GetActorLocation()));
        Advance(3);return;
    }
    if(Time>.27 && (Index==8 || Index==24 || Index==67 || Index>=71))Plate(0,At.Key);
    if(Time>.69 && R.Vowels>PlateRow && R.Reader==At.Person)
    {
        Trait(TEXT("moving_lips"));End(true);return;
    }
    if(Time>2.1 || R.Reader!=At.Person)End(false);
}
