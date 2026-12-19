#include "RiverDrift.h"
#include "RiverTraffic.h"
#include "RiverMode.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "RiverLights.h"
#include "RiverTraverse.h"
#include "RiverCurrent.h"
#include "RiverPassage.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"

namespace
{
    struct FReed
    {
        FRiverBob* State;
        FFloatingLight* Cup;
        FVector Origin;
        FVector Previous;
        double Radius;
        bool bMoving;
        FVector Place() const {return Origin+State->Offset;}
    };
    struct FPad
    {
        FVector Centre;
        double Span;
    };
    FVector RiverPlane(FVector D){D.Z=0.;return D;}
    double FadeWater(double R,double Far,double Near)
    {
        return 1.-FMath::SmoothStep(Near,Far,R);
    }
}

// The resting paths have been surveyed against both banks, passing lanes,
// moorings, the ferry and hand-launched offerings. Keep those paths intact
// away from a swimmer. Locally exchange momentum, separate the wooden
// bases, then damp the motion back into the current.
void ARiverTraffic::FloatLamps(const ARiverRunner* Runner,float Hour)
{
    const double Step=FMath::Clamp(Clock-LastDrift,0.,.095);
    LastDrift=Clock;
    const auto Here=Runner?Runner->GetActorLocation():FVector::ZeroVector;
    const auto Swim=Runner?Runner->Traverse.Get():nullptr;
    // A falling boot can reach the flame several frames before the
    // movement capsule enters the water. Predict the footfall on the
    // surface while airborne, using the same gravity as the runner.
    const double GapZ=Here.Z-URiverTraverse::Surface;
    const double Down=Runner?-Runner->GetVelocity().Z:0.;
    const bool bPlunge=Swim && Runner->Mode==ERunnerMove::Free && Down>18. &&
                       GapZ<458. && GapZ>0. && URiverTraverse::InWater(Here);
    const bool bClose=Swim && (bPlunge || Runner->Mode==ERunnerMove::Swim ||
                     (Runner->Mode==ERunnerMove::Crest && Here.Z<URiverTraverse::Surface+109.));
    const auto Toward=Runner?Runner->GetActorForwardVector():FVector::ForwardVector;
    const auto Delta=RiverPlane(Here-LastSwimmer);
    const auto Speed=Delta.Size()<62. && Step>.0001?(Delta/Step).GetClampedToMaxSize(315.):FVector::ZeroVector;
    LastSwimmer=Here;
    const auto Axis=Speed.Size2D()>36.?Speed.GetSafeNormal2D():Toward;
    const double G=bPlunge?FMath::Max(1.,-double(Runner->GetCharacterMovement()->GetGravityZ())):980.;
    const double ETA=bPlunge?(FMath::Sqrt(Down*Down+2.*G*FMath::Max(0.,GapZ-103.))-Down)/G:0.;
    const FVector Splash=Here+Speed*FMath::Min(ETA,.49);
    const auto Across=FVector::CrossProduct(FVector::UpVector,Axis);
    const double Urge=FMath::Clamp(Speed.Size2D()/257.,0.,1.);

    // Include the visible wrist, fingertip, brim and head. Their normal
    // offsets from the controller change considerably during a crawl.
    TArray<FPad,TInlineAllocator<16>> Pads;
    if(bClose)
    {
        // A treading swimmer can turn through half a circle before
        // starting the next pull. Give the rims space to clear the face.
        const double Sweep=(bPlunge || Runner->Mode!=ERunnerMove::Swim)?0.:1.-FMath::SmoothStep(.04,.732,Urge);
        if(!bPlunge || GapZ<140.)Pads.Add({Here,41.+25.*Sweep});
        if(const auto* Body=Runner->GetMesh())
        {
            auto Joint=[&](FName Name){return Body->GetSocketLocation(Name);};
            auto Add=[&](const FVector& P,double Size)
            {
                const double D=P.Z-URiverTraverse::Surface;
                if(D>-Size-18. && D<64.+Size && FVector::DistSquared2D(P,Here)<160.*160.)
                    Pads.Add({P,Size});
            };
            Add(Joint("Head"),22.);
            Add(Joint("spine_03"),29.);
            for(bool Left:{false,true})
            {
                const auto Hand=Joint(Left?"hand_l":"hand_r");
                const auto Elbow=Joint(Left?"lowerarm_l":"lowerarm_r");
                Add(Hand+11.*(Hand-Elbow).GetSafeNormal(),16.);
                Add(Joint(Left?"foot_l":"foot_r"),19.);
                Add(Joint(Left?"calf_l":"calf_r"),20.);
                Add(Hand,14.);Add((Hand+Elbow)*.5,15.);Add(Elbow,18.);
            }
            if(!Runner->RainGear.IsEmpty() && Runner->RainGear[0])
                Add(Runner->RainGear[0]->GetComponentLocation(),41.);
        }
    }
    TArray<FReed,TInlineAllocator<112>> Cups;
    TArray<int32,TInlineAllocator<32>> Active;
    auto Insert=[&](FRiverBob& Bob,FFloatingLight* Lamp,const FVector& Water,double Radius)
    {
        const bool Close=bClose && FVector::DistSquared2D(Here,Water)<465.*465.;
        const bool Awake=Close || !Bob.Offset.IsNearlyZero(.045) || !Bob.Speed.IsNearlyZero(.055) || FMath::Abs(Bob.Turn)>.12;
        if(Awake)Active.Add(Cups.Num());
        else Bob=FRiverBob();
        Cups.Add({&Bob,Lamp,Water,Bob.Offset,Radius,Awake});
    };
    Lit=0;
    for(FFloatingLight& L:Lights)
    {
        if(!L.Cup)continue;
        if(L.Dusk>=0)
        {
            const float Size=FMath::SmoothStep(L.Dusk,L.Dusk+.278f,Hour);
            if(Size!=L.Size)
            {
                if((Size<.013f)!=(L.Size<.013f))L.Cup->SetVisibility(Size>=.013f);
                if(Size>=.013f)L.Cup->SetWorldScale3D(FVector(.89*Size));
                L.Size=Size;
            }
            if(Size<.013f){L.Current=FRiverBob();continue;}
        }
        ++Lit;
        const auto At=L.At+FVector(15.8*FMath::Sin(Clock*.21f+L.Phase),39.5*FMath::Sin(.13f*Clock+L.Phase),2.4*FMath::Sin(Clock*1.9f+L.Phase));
        if(Swim && Swim->Wish.Holds(L))
        {
            // The reader steadies this light. Let its neighbours part
            // around it exactly as they do around a freely drifting cup.
            const auto Held=Swim->Wish.Place();
            auto& Bob=L.Current;
            Bob.Speed=FVector::ZeroVector;
            Bob.Offset=RiverPlane(Held.GetLocation()-At);
            const double Yaw=L.Bearing+12.*FMath::Sin(Clock*.274+L.Phase);
            Bob.Turn=FMath::FindDeltaAngleDegrees(Yaw,Held.Rotator().Yaw);
            Bob.Rock=0.;
            L.Cup->SetWorldTransform(Held);
            Cups.Add({&Bob,nullptr,At,Bob.Offset,26.,false});
        }
        else Insert(L.Current,&L,At,L.Dusk>=0?21.9*L.Size:L.Wish==INDEX_NONE?24.5:26.);
    }
    if(Runner && Runner->RiverLights)
    {
        auto& Shore=*Runner->RiverLights;
        for(auto& L:Shore.Landings)
        {
            if(L.bLaunched && L.Started>0. && Shore.Clock-L.Started>4.92)
                Insert(L.Current,nullptr,L.Position(Shore.Clock),31.);
        }
    }
    for(int32 J:Active)
    {
        auto& L=Cups[J];
        auto& Bob=*L.State;
        const auto R=RiverPlane(L.Place()-Here);
        const auto Ahead=R-Speed*.356;
        FVector Force=-3.87*Bob.Offset-3.48*Bob.Speed;
        if(bPlunge)
        {
            const auto Fall=RiverPlane(L.Place()-Splash);
            // A landing continues into the first arm stroke. Include the
            // moving front of that wave before the wrist breaks surface.
            const double Reach=FMath::Min(Fall.Size(),(Fall-Speed*.318).Size());
            const double Boom=FadeWater(Reach,165.,68.)*FadeWater(ETA,.578,.351);
            const double Edge=FVector::DotProduct(Fall,Across)>0.?1.:-1.;
            Force+=Boom*(Across*(Edge*1595.)+Fall.GetSafeNormal()*346.);
            Bob.Turn+=Step*Boom*Edge*116.;
        }
        else if(bClose && R.SizeSquared()<311.*311.)
        {
            // Divert an approaching lamp to the nearer side rather than
            // driving it straight ahead of the swimmer for ever.
            const double Side=FVector::DotProduct(R,Across);
            const double Along=FVector::DotProduct(R,Axis);
            const double Edge=Side>0.?1.:-1.;
            const double Wake=FadeWater(R.Size(),162.,46.);
            const double Front=FadeWater(Ahead.Size(),179.,62.)*FMath::SmoothStep(-29.,47.,Along);
            const double Move=FMath::Max(Wake,Front);
            Force+=R.GetSafeNormal()*(Wake*(181.+237.*Urge));
            Force+=Across*(Edge*Front*Urge*676.)+Speed*(-.39*Wake+.621*Front);
            Bob.Turn+=Step*Move*Edge*(26.+83.*Urge);
        }
        Bob.Speed=(Bob.Speed+Step*Force).GetClampedToMaxSize(207.);
        Bob.Offset+=Step*Bob.Speed;
        Bob.Turn*=FMath::Exp(-1.21*Step);
    }
    // Only disturbed lights and their immediate neighbours enter the
    // contact solver. Never feed their motion back into player controls.
    for(int32 Pass=0;Pass<4;++Pass)
    for(int32 J:Active)
    {
        auto& L=Cups[J];
        auto& Bob=*L.State;
        for(int32 K=0;K<Cups.Num();++K)
        {
            auto& Other=Cups[K];
            if(K==J || (Other.bMoving && K<J))continue;
            const double Want=L.Radius+Other.Radius+5.;
            const auto R=RiverPlane(L.Place()-Other.Place());
            const double Gap=R.SizeSquared();
            if(Pass==3)ClosestPair=FMath::Min(ClosestPair,FMath::Sqrt(Gap));
            if(Gap>=Want*Want)continue;
            const auto Correction=R.GetSafeNormal()*(Want-FMath::Sqrt(Gap))*(Other.bMoving?.5:1.);
            Bob.Offset+=Correction;
            if(Other.bMoving)Other.State->Offset-=Correction;
        }
        for(const auto& Pad:Pads)
        {
            const double Want=Pad.Span+L.Radius+7.;
            const auto R=RiverPlane(L.Place()-Pad.Centre);
            if(R.SizeSquared()>=Want*Want)continue;
            const auto Normal=R.GetSafeNormal(1.e-6,Across);
            Bob.Offset+=(Want-R.Size())*Normal;
            const double Away=FVector::DotProduct(Bob.Speed-Speed,Normal);
            if(Away<0.)Bob.Speed=(Bob.Speed-.64*Away*Normal).GetClampedToMaxSize(229.);
        }
        if(Bob.Offset.IsNearlyZero(.01))continue;
        auto Keep=[&](const FVector& Centre,FVector Fwd,double Spine,double Beam)
        {
            const double Along=FMath::Clamp(FVector::DotProduct(L.Place()-Centre,Fwd),-Spine,Spine);
            const FVector R=RiverPlane(L.Place()-Centre-Fwd*Along);
            const double Safe=Beam+L.Radius+6.;
            if(R.SizeSquared()<Safe*Safe && R.SizeSquared()<FVector::DistSquared2D(L.Origin,Centre+Fwd*Along))
                Bob.Offset+=R.GetSafeNormal()*(Safe-R.Size());
        };
        for(const auto& B:Fleet)
        {
            if(!B.Hull || FVector::DistSquared2D(B.Location,L.Place())>1150.*1150.)continue;
            const bool Skiff=!B.Hitch.IsNearlyZero();
            const auto Forward=B.Hull->GetForwardVector().GetSafeNormal2D();
            Keep(B.Location,Forward,(Skiff?267.:532.)*B.Scale,(Skiff?89.:162.)*B.Scale);
            if(Skiff)Keep(B.Hitch,Forward,0.,27.);
        }
        if(Runner && Runner->Passage && Runner->Passage->bReady)
        {
            const auto& V=Runner->Passage->Vessel;
            Keep(V.GetLocation(),V.GetUnitAxis(EAxis::X).GetSafeNormal2D(),201.,94.);
        }
        const double Side=FMath::Sign(L.Origin.X);
        const double Span=FMath::Abs(L.Origin.X);
        Bob.Offset.X=Side*FMath::Clamp(Side*L.Place().X,FMath::Min(Span,531.),FMath::Max(Span,1102.))-L.Origin.X;
    }
    for(auto& L:Cups)
    {
        auto& Bob=*L.State;
        if(L.bMoving)
        {
            // Position projection can otherwise throw a lantern a whole
            // diameter when the arm turns, even with bounded velocity.
            if(Step>.0001)
            {
                const auto Slide=(Bob.Offset-L.Previous).GetClampedToMaxSize(237.*Step);
                Bob.Offset=L.Previous+Slide;
                const auto Actual=Slide/Step;
                Bob.Speed=FMath::Lerp(Bob.Speed,Actual,1.-FMath::Exp(-8.*Step));
            }
            const double Pace=Bob.Speed.Size2D();
            Furthest=FMath::Max(Furthest,Bob.Offset.Size2D());
            FastestLight=FMath::Max(FastestLight,Pace);
            Bob.Rock=FMath::FInterpTo(Bob.Rock,float(.061*Pace*FMath::Cos(5.8*Clock+L.Origin.Y*.017)),Step,7.9f);
            if(bClose && Pace>45. && Clock-Bob.LastWash>.426)
            {
                Bob.LastWash=Clock;
                Swim->Lap(L.Place(),FMath::Min(.57,.281+.00141*Pace));
                ++LampRipples;
            }
        }
        if(auto* Cup=L.Cup)
        {
            const double Roll=Clock*1.59+Cup->Phase;
            const double Yaw=Cup->Bearing+12.*FMath::Sin(Clock*.274+Cup->Phase);
            const FRotator Sway(2.6*FMath::Sin(Roll),Yaw,3.7*FMath::Cos(1.27*Roll));
            auto Surface=L.Place();
            auto Motion=Sway+Bob.Lean(Yaw);
            if(Swim && Swim->Current)
            {
                const auto* Water=Swim->Current.Get();
                const FVector Reach=FRotator(0,Yaw,0).Vector()*13.;
                const FVector BeamEnd=FVector::UpVector.Cross(Reach);
                const float H=Water->HeightAt(Surface);
                Motion.Pitch+=FMath::Clamp((Water->HeightAt(Surface+Reach)-Water->HeightAt(Surface-Reach))*1.51f,-8.f,8.f);
                Motion.Roll-=FMath::Clamp((Water->HeightAt(Surface+BeamEnd)-Water->HeightAt(Surface-BeamEnd))*1.51f,-8.f,8.f);
                Surface.Z+=H*.83;
            }
            Cup->Cup->SetWorldLocationAndRotation(Surface,Motion);
        }
    }
}
