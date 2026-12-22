#include "RiverTraverse.h"
#include "RiverMode.h"
#include "Engine/World.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"

namespace
{
    const FVector Zed=FVector::UpVector;
    constexpr double RestGap=43.;
    bool Palm(const FHitResult& H)
    {
        // The distant water and hedges continue beyond the last playable
        // field. Never climb the invisible safety plane above those banks.
        return H.bBlockingHit && !H.bStartPenetrating && FMath::Abs(H.ImpactNormal.Z)<.5 &&
            !(H.GetActor() && H.GetActor()->ActorHasTag(TEXT("RiverBoundary")));
    }
}

bool URiverTraverse::FindGrip(FHitResult& H,FVector Dir,bool bSwimming) const
{
    const FVector At=P->GetActorLocation();
    // An angled approach can pass close to a wall even with the character
    // looking well away from the normal. Confirm an actual outstretched arm
    // will meet the wall, not merely a ray projected across an outside corner.
    for(double Height:{42.,12.,72.,-17.,-35.})
    {
        const FVector A=At+Zed*Height;
        if(bSwimming && A.Z<Surface+8.)continue;
        if(!Trace(H,A,A+Dir*112.) || !Palm(H))continue;
        const FVector Normal=H.ImpactNormal.GetSafeNormal2D();
        if(FVector::DotProduct(-Normal,Dir)<.27)continue;
        if(!Trace(H,A,A-Normal*85.) || !Palm(H))continue;
        if(!P->GetCharacterMovement()->IsMovingOnGround() && H.Distance>66.)continue;
        return true;
    }
    return false;
}

bool URiverTraverse::Grab()
{
    const bool Swim=P->Mode==ERunnerMove::Swim;
    if(Cooldown>0 || (!Swim && P->Mode!=ERunnerMove::Free) || (Swim && WaterTime<.175f))return false;
    const FVector At=P->GetActorLocation();
    FVector Dir=Intent().GetSafeNormal2D();
    if(!Swim && Dir.IsNearlyZero())Dir=P->GetLastMovementInputVector().GetSafeNormal2D();
    if(Dir.IsNearlyZero())Dir=P->GetActorForwardVector().GetSafeNormal2D();
    FHitResult H;
    if(!FindGrip(H,Dir,Swim))return false;
    if(Swim)
    {
        ++WetGrabs;
        if(Wake)Wake->SetVisibility(false);
        Splash(At,.588f,.459f);
        bShoreward=bGap=bWet=bQuick=bGrip=false;
    }
    bKicking=false;
    Face=-H.ImpactNormal.GetSafeNormal2D();
    Cliff=H.ImpactPoint;
    Facade=H.Distance;
    WaterTime=ShoreTime=0;
    Arc=Reach=Contact=SideStep=UnderPhase=UnderWeight=WallEye=0;
    bUnder=false;BeamHeight=0.;
    bSill=bFromWater=bClose=bBank=bHeld=bPress=false;
    StepReach=0.;
    P->StopJumping();
    P->AirTime=P->LandingTime=0;
    P->BeginMove(ERunnerMove::Wall,1.e8f,At);
    Velocity=FVector::ZeroVector;
    ++WallGrabs;
    return true;
}

void URiverTraverse::Release(bool bKick)
{
    bPress=false;bHeld=false;
    Arc=0;
    Cooldown=bKick?.376f:.29f;
    const auto At=P->GetActorLocation();
    if(!bKick && At.Z<Surface+31. && InWater(At)){Enter();return;}
    bKicking=bKick && At.Z<Surface+72. && InWater(At);
    P->EndMove();
    if(bKick)
    {
        ++Kicks;
        const FVector Out=(-Face+FVector::CrossProduct(Zed,Face)*Stick.Y*.817).GetSafeNormal2D();
        // A push-off changes momentum immediately. The hips need the
        // airborne part of the jump to turn, leaving the palms behind.
        TurnStart=P->GetActorRotation().Yaw;
        TurnSpan=FMath::FindDeltaAngleDegrees(TurnStart,Out.Rotation().Yaw);
        if(FMath::Abs(TurnSpan)>179.5)TurnSpan=Stick.Y<0.?-180.:180.;
        TurnAge=0.f;
        P->LaunchCharacter(Out*388.+Zed*493.,true,true);
        ++P->Springs;
    }
    else P->LaunchCharacter(-Face*60.+Zed*-26.,true,true);
}

void URiverTraverse::Scale(float Dt)
{
    const FVector At=P->GetActorLocation();
    const bool bRead=!(P->bMap || P->bHelp || P->bFraming);
    const FVector2D Axis=bRead?Stick.GetClampedToMaxSize(1.):FVector2D::ZeroVector;
    // Taking a grip at the waterline must not immediately cancel it.
    // Lowering through the surface transfers to treading before the next
    // climbing step, even if the wall continues to the bottom of the canal.
    if(Axis.X<-.08 && At.Z<=Surface+9. && InWater(At)){Enter();return;}
    const FVector Side=FVector::CrossProduct(Zed,Face);
    P->MoveTime+=Dt;
    const double Drive=(P->bSlow?44.:P->bStride?113.:81.)*FMath::SmoothStep(.038,.175,double(P->MoveTime));
    const FVector Desired=Drive*(Zed*Axis.X+Side*(Axis.Y*.737));
    FHitResult Hit;
    bool bCorner=false;
    const bool bInward=bUnder && Axis.X<-.08;
    const bool bSeeking=Axis.X>0. || bUnder;
    // Outside corners are arcs about the last occupied edge. At inside
    // corners both faces are already within reach, so pivot in place.
    if(Arc!=0)
    {
        const double Degrees=FMath::Clamp(double(Arc),-Dt*161.,Dt*161.);
        const FQuat Delta(Zed,FMath::DegreesToRadians(Degrees));
        if(!bHeld)
        {
            P->SetActorLocation(CornerCentre+Delta.RotateVector(At-CornerCentre),true,&Hit);
            if(Hit.bBlockingHit){Arc=0;return;}
        }
        Face=Delta.RotateVector(Face);
        Arc-=Degrees;
        if(FMath::Abs(Arc)<.01f)
        {
            if(!bHeld)
            {
                // A finite simulation step can leave the forward feeler just
                // beyond the vertex. Complete the turn one palm onto the face.
                const FVector Tangent=FVector::CrossProduct(Zed,CornerFace);
                const double Off=FVector::DotProduct(P->GetActorLocation()-CornerCentre,Tangent);
                const double Sign=FMath::Sign(-Degrees);
                if(Sign!=0 && Sign*Off<5.1)P->AddActorWorldOffset(Tangent*(Sign*5.1-Off),true);
            }
            Face=CornerFace;Arc=0;bHeld=false;++Corners;
        }
        bCorner=true;
    }
    else
    {
        const double Lift=Desired.Z*Dt;
        const double Slide=FVector::DotProduct(Desired,Side)*Dt;
        const FVector Projected=At+Side*Slide+Zed*Lift;
        double Nearest=1e6;
        bool bWall=false;
        // The upper feelers sense the fascia before the capsule reaches it.
        // Measure the outside edge even if the eave projects behind the head.
        // Some roof pitches have a fascia only twenty centimetres tall.
        // Keep the vertical spacing smaller than the thinnest roof here.
        // A deep, sloping eave can leave air between our palm and the
        // fascia. Confirm there is a ceiling immediately overhead before
        // looking past that gap, so a separate building cannot reel us in.
        FHitResult Overhead;
        const bool bUnderTiles=bSeeking && Trace(Overhead,Projected,Projected+Zed*135.)
            && Overhead.ImpactNormal.Z<-.54;
        for(double Offset=-85.;Offset<=125.;Offset+=10.)
        {
            const FVector A=Projected+Zed*Offset;
            FHitResult H;
            if(Trace(H,A,A+Face*116.) && Palm(H) && FVector::DotProduct(H.ImpactNormal,-Face)>.55)
            {
                if(H.Distance<Nearest)
                {
                    Nearest=H.Distance;Cliff=H.ImpactPoint;
                }
                bWall=true;
            }
            if(Offset<(bSeeking?12.:78.))continue;
            for(double Back:{64.,137.,214.,304.})
            {
                if(!Trace(H,A-Face*Back,A+Face*32.))
                {
                    if(bUnderTiles)continue;
                    break;
                }
                if(H.bStartPenetrating)continue;
                if(bUnderTiles && H.ImpactNormal.Z<-.54)continue;
                if(Palm(H) && FVector::DotProduct(H.ImpactNormal,-Face)>.735)
                {
                    const double Dist=H.Distance-Back;
                    // A low crate behind us can bury the starts of both
                    // short rays. Engage a backward edge only when an
                    // underside actually overhangs the head capsule. Check
                    // the rear of the cap as well as the centre for thin
                    // balconies which overlap the shoulder alone.
                    if(Dist<0. && !bUnderTiles && !bUnder)
                    {
                        bool bLip=false;
                        for(double Rear:{16.,32.5})
                        {
                            FHitResult Lip;
                            const FVector Head=Projected-Face*Rear;
                            if(Trace(Lip,Head,Head+Zed*135.) && !Lip.bStartPenetrating && Lip.ImpactNormal.Z<-.48)
                            {
                                bLip=true;break;
                            }
                        }
                        if(!bLip)break;
                    }
                    if(Dist<Nearest)
                    {
                        Nearest=Dist;Cliff=H.ImpactPoint;bWall=true;
                    }
                }
                break;
            }
        }
        if(bUnder)
        {
            // Remember a positive edge sample across the gaps between the
            // stringers. The inside of a bracket can briefly hide the outer
            // fascia and should never become a second, nearer wall.
            const double Edge=FVector::DotProduct(UnderEdge-Projected,Face);
            const double Sideways=FVector::DotProduct(UnderEdge-Projected,Side);
            if(FMath::Abs(Sideways)<61. && Edge<1. && Edge>-307.)
            {
                Nearest=FMath::Min(Nearest,Edge);
                bWall=true;
            }
            else if(!bWall)bUnder=false;
        }
        if(bWall)
        {
            // Lead with the reaching shoulder around narrow pilasters. Keep
            // the central ray for the exact edge at which to turn a corner.
            const double CentreGap=Nearest;
            for(double Offset:{-82.,-62.,-42.,-22.,-2.,18.,38.,58.,78.})
            {
                for(double Fringe:{-36.,36.,-21.,21.})
                {
                    const FVector A=Projected+Zed*Offset+Side*Fringe;
                    FHitResult H;
                    if(!Trace(H,A-Face*38.,A+Face*85.) || !Palm(H) ||
                        FVector::DotProduct(H.ImpactNormal,-Face)<.78)continue;
                    const double Gap=H.Distance-38.;
                    if(Gap>CentreGap-77. && Gap<Nearest)
                        Nearest=FMath::Min(Nearest,Gap+(FMath::Abs(Fringe)>27.?9.1:3.6));
                }
            }
            Facade=CentreGap;
            if(!bUnder && Nearest<-23. && Axis.X>.09)
            {
                bUnder=true;
                UnderEdge=Projected+Face*CentreGap;
                UnderPhase=FMath::Fmod(Contact+.171f,.5f)+FMath::FloorToFloat(Contact*2.f)*.5f;
            }
            if(Nearest>-.4 && !bInward)bUnder=false;
            // Search progressively across narrow coping stones and tile
            // pitches. Leave enough space above a slope for the whole body.
            if(Axis.X>.12 && Nearest>33 && Nearest<65)
            {
                // A hand can reach either side of a crenel. The centre
                // can lie inside a slot too narrow for the capsule even
                // when a sound landing is one palm away along the rim.
                // Try the centred path first, then neighbouring tops.
                bool bFoundTop=false;
                const auto TryTop=[&](double Shift)->bool
                {
                    for(double Back:{48.,79.,21.,9.})
                    {
                        const FVector D=At+Face*(Nearest+Back)+Side*Shift;
                        if(!Trace(Hit,D+Zed*83.,D-Zed*61.) || Hit.ImpactNormal.Z<.685 || Hit.bStartPenetrating)continue;
                        const FVector Target=Hit.ImpactPoint+Zed*(94.+FMath::Clamp(42.*(1.-Hit.ImpactNormal.Z),0.,23.));
                        if(Target.Z<At.Z+43. || Target.Z>At.Z+180.)continue;
                        bFoundTop=true;
                        if(!CanStand(Target))continue;
                        const FVector High(At.X,At.Y,Target.Z+11.);
                        FCollisionQueryParams Test(SCENE_QUERY_STAT(RiverMantle),false,P);
                        auto Clear=[&](FVector Start,FVector End) {
                            return !P->GetWorld()->SweepTestByChannel(Start,End,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(33,90),Test);
                        };
                        if(!Clear(At,High) || !Clear(High,Target+Zed*11.) || !Clear(Target+Zed*11.,Target))continue;
                        Bank=Target;
                        Shore=At+Face*Nearest;Shore.Z=Target.Z-94.;
                        bFromWater=bClose=false;
                        bSill=Shore.Z<At.Z+34.;
                        P->BeginMove(ERunnerMove::Crest,.654f+.00276f*float(Target.Z-At.Z)+(bSill?0.f:Brace),Bank);
                        return true;
                    }
                    return false;
                };
                if(TryTop(0.))return;
                if(bFoundTop)
                {
                    const double AlongInput=Axis.Y<0.?-1.:1.;
                    for(double Shift:{13.,-13.,25.,-25.,36.,-36.})
                    {
                        if(TryTop(Shift*AlongInput))return;
                    }
                }
            }
            double Correct=FMath::Clamp(Nearest-RestGap,-Dt*169.,Dt*157.);
            if(bUnder)
            {
                // Once clear of the vertical face, releasing forward leaves
                // the courier suspended. Backtrack toward the masonry on S.
                const double Speed=FMath::Max(0.,Drive*.958);
                Correct=-Speed*Dt*Axis.X;
                if(bInward)
                {
                    FHitResult Anchor;
                    if(Trace(Anchor,At,At+Face*(RestGap+Correct+2.)) && Palm(Anchor))
                    {
                        bUnder=false;
                        Correct=FMath::Clamp(Anchor.Distance-RestGap,-Correct,Correct);
                    }
                }
            }
            const bool bEave=bUnder || (Nearest<26 && Lift>0.);
            double StrokeZ=bEave?0.:Lift;
            if(bEave)
            {
                // A soffit can pitch *down* toward its drip course. Fold
                // under the next beam before advancing the head capsule.
                const FVector Probe=At+Face*(bInward?27.:-27.);
                FHitResult Fascia;
                if(Trace(Fascia,Probe,Probe+Zed*107.) && Fascia.ImpactNormal.Z<-.40)
                    StrokeZ=-FMath::Clamp(97.-Fascia.Distance,0.,Dt*123.);
                if(bUnder && StrokeZ>=0. && FMath::Abs(Axis.X)>.09)
                {
                    FHitResult PalmLevel;
                    if(Trace(PalmLevel,At,At+Zed*201.) && PalmLevel.ImpactNormal.Z<-.38)
                        StrokeZ=FMath::Clamp(PalmLevel.Distance-106.,0.,FMath::Abs(Correct)*.713);
                }
                if(bUnder && FMath::Abs(Axis.X)<.027)StrokeZ=Correct=0.;
            }
            // Descend first: the diagonal shortcut can clip the very
            // corner whose two individual legs are unobstructed.
            if(bEave && StrokeZ<0.)P->AddActorWorldOffset(Zed*StrokeZ,true);
            const FVector End=P->GetActorLocation()+Face*Correct+Side*Slide+Zed*(bEave && StrokeZ<0.?0.:StrokeZ);
            P->SetActorLocation(End,true,&Hit);
            if(Hit.bBlockingHit)
            {
                // Slide over the bevel of posts, buttresses and awning
                // supports while edging outwards for an overhanging eave.
                if(bEave && FMath::Abs(Hit.Normal.Z)<.5)
                {
                    const FVector Path=FVector::VectorPlaneProject(End-P->GetActorLocation(),Hit.Normal);
                    if(Path.SizeSquared()>.004)P->AddActorWorldOffset(Path,true);
                    else
                    {
                        const double Sign=FVector::DotProduct(At-Hit.ImpactPoint,Side)>=0.?1.:-1.;
                        P->AddActorWorldOffset(Side*(Sign*Dt*108.),true);
                    }
                }
                if(Lift<0 && Hit.ImpactNormal.Z>.66)
                {
                    Release(false);
                    P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
                    return;
                }
                if(Palm(Hit) && FMath::Abs(Slide)>.01 && FVector::DotProduct(Side*FMath::Sign(Slide),-Hit.ImpactNormal)>.61)
                {
                    const FVector NewFace=-Hit.ImpactNormal.GetSafeNormal2D();
                    FHitResult Inside;
                    if(Trace(Inside,At,At+NewFace*58.) && Palm(Inside) && FVector::DotProduct(NewFace,-Inside.ImpactNormal)>.81)
                    {
                        CornerFace=NewFace;
                        Arc=FMath::FindDeltaAngleDegrees(Face.Rotation().Yaw,CornerFace.Rotation().Yaw);
                        bHeld=true;
                    }
                    else
                    {
                        // A projecting tie post can catch the shoulder of
                        // the capsule. Pass outside, retaining the handhold.
                        P->AddActorWorldOffset((-Face*152.+Zed*(Lift>0?53.:0.))*Dt,true);
                    }
                }
                if(FMath::Min(Hit.ImpactNormal.Z,Hit.Normal.Z)<-.3 && Lift>0.)
                {
                    if(bEave)P->AddActorWorldOffset(-Zed*Dt*64.,true);
                    P->AddActorWorldOffset(-Face*Dt*147.,true);
                }
            }
            Reach=0;
        }
        else
        {
            if(FMath::Abs(Slide)>.001)
            {
                const FVector Across=Side*FMath::Sign(Slide);
                for(double Height:{34.,0.,-40.,69.,-74.,-83.,84.})
                {
                    const FVector Edge=At+Zed*Height+Face*(FMath::Max(Facade,RestGap)+8.);
                    if(!Trace(Hit,Edge+Across*34.,Edge-Across*14.) || !Palm(Hit) ||
                        FVector::DotProduct(Hit.ImpactNormal,Across)<.73)continue;
                    CornerCentre=Hit.ImpactPoint-Face*8.;CornerCentre.Z=At.Z;
                    CornerFace=-Hit.ImpactNormal.GetSafeNormal2D();
                    Arc=FMath::FindDeltaAngleDegrees(Face.Rotation().Yaw,CornerFace.Rotation().Yaw);
                    bHeld=false;
                    break;
                }
            }
            if(!Arc && Axis.X>.1)
            {
                // At the edge of a narrow column the forward line can pass
                // within a finger of the wall. Bring the shoulder back over
                // the foothold before the next vertical stroke.
                for(double W:{-7.,7.,-16.,16.,-26.,26.})
                {
                    const FVector A=At+Side*W;
                    if(!Trace(Hit,A,A+Face*69.) || !Palm(Hit) ||
                        FVector::DotProduct(Hit.ImpactNormal,-Face)<.8)continue;
                    P->AddActorWorldOffset(Side*FMath::Clamp(W+FMath::Sign(W)*2.,-177.*Dt,177.*Dt),true);
                    break;
                }
            }
            if(!Arc)
            {
                // A wall can end at a deep lintel or a recessed shop front.
                // Keep the last valid foothold and permit a sideways exit.
                Reach+=Dt;
                if(Reach>.49f && Axis.X<-.1){Release(false);return;}
            }
        }
    }
    const FVector Offset=P->GetActorLocation()-At;
    const double Rise=Offset.Z;
    const double Across=FVector::DotProduct(Offset,Side);
    if(bUnder)
    {
        UnderPhase=FMath::Fmod(1.+UnderPhase-FVector::DotProduct(Offset,Face)/86.5+Across/103.,1.);
        double Ceiling=142.;
        for(double Over:{0.,-16.,16.,-29.,-42.,32.})
        {
            FHitResult H;
            const FVector A=P->GetActorLocation()+Face*Over;
            if(Trace(H,A,A+Zed*143.) && H.ImpactNormal.Z<-.35)
                Ceiling=FMath::Min(Ceiling,double(H.Distance)+FMath::Max(0.,FMath::Abs(Over)-32.)*.22);
        }
        const double T=FMath::Clamp(Ceiling-102.1,-20.,14.);
        BeamHeight=UnderWeight<=0.f?T:FMath::FInterpConstantTo(BeamHeight,T,Dt,142.);
    }
    UnderWeight=FMath::FInterpConstantTo(UnderWeight,bUnder?1.f:0.f,Dt,4.f);
    FHitResult Roof;
    const FVector EyeRay=P->GetActorLocation()-Face*148.;
    const bool Low=bUnder || (Trace(Roof,EyeRay,EyeRay+Zed*177.) && Roof.ImpactNormal.Z<-.3);
    WallEye=FMath::FInterpTo(WallEye,Low?1.f:0.f,Dt,8.f);
    Risen+=Rise*.01;
    Along+=Offset.Size2D()*.01;
    Velocity=Offset/FMath::Max(.001f,Dt);
    SideStep=FMath::FInterpTo(SideStep,float(FMath::Abs(Across)>FMath::Abs(Rise)?FMath::Sign(Across):0.),Dt,12.);
    Contact=FMath::Fmod(1.+Contact+Rise/77.+Across/58.,1.);
    const auto Yaw=FMath::FixedTurn(P->GetActorRotation().Yaw,Face.Rotation().Yaw,Dt*405.);
    P->SetActorRotation(FRotator(0,Yaw,0));
    if(bCorner && P->GetController())
    {
        auto Camera=P->GetController()->GetControlRotation();
        Camera.Yaw+=FMath::FindDeltaAngleDegrees(Side.Rotation().Yaw-90.,Face.Rotation().Yaw);
        P->GetController()->SetControlRotation(Camera);
    }
}
