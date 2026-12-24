#include "RiverTraverse.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverAssets.h"
#include "RiverCurrent.h"
#include "RiverCrowd.h"
#include "RiverTraffic.h"
#include "RiverPassage.h"
#include "RiverSound.h"
#include "Camera/CameraTypes.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Engine/World.h"

namespace
{
    const FVector Up=FVector::UpVector;
    float Ease(float A,float B,float X){return FMath::SmoothStep(A,B,X);}
    FVector WadingStep(const FVector& From,const FVector& To,float Phase)
    {
        // Rise before the shins clear the submerged edge. Let the last
        // heel find the actual slope as the Wade clip straightens.
        const double Across=Ease(.184f,.967f,Phase);
        const double Stand=Ease(.013f,.789f,Phase);
        auto Spot=FMath::Lerp(From,To,Across);
        Spot.Z=FMath::Lerp(From.Z,To.Z,Stand)+7.6*FMath::Sin(PI*Stand)-1.45*Ease(.91f,1.f,Phase);
        return Spot;
    }
}
void URiverTraverse::Open(ARiverRunner* Player)
{
    P=Player;
    Wish.OpenBook();
    Current=NewObject<URiverCurrent>(P);
    Current->RegisterComponent();
    Letters.Empty();
    static const TCHAR* const Sheets[]={TEXT("Turn"),TEXT("Eighth"),TEXT("Grass"),TEXT("Knot")};
    static_assert(UE_ARRAY_COUNT(Sheets)==FRiverWish::Count);
    for(const auto* Name:Sheets)Letters.Add(River::Asset<UTexture2D>(FString(TEXT("Scroll/T_Wish"))+Name));
    UMaterialInterface* ScullMaterial=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_Scull"));
    for(int32 I=0;I<11;++I)
    {
        auto* Effect=River::Item(P,P->GetRootComponent(),I==0?TEXT("Froth"):TEXT("LampRipple"));
        if(!Effect)continue;
        Effect->SetAbsolute(true,true,true);
        Effect->SetCastShadow(false);
        Effect->SetVisibleInRayTracing(false);
        Effect->SetAffectDistanceFieldLighting(false);
        Effect->SetVisibility(false);
        Effect->SetBoundsScale(1.16f);
        if(I && ScullMaterial)Effect->SetMaterial(0,ScullMaterial);
        if(!I)Wake=Effect;
        else if(auto* Instance=Effect->CreateDynamicMaterialInstance(0))
        {
            Waves.Add(Instance);Rings.Add(Effect);Current->Bind(Instance);
        }
    }
    Reset();
}
void URiverTraverse::Reset()
{
    Wish.Close();
    Velocity=FVector::ZeroVector;
    Stick=FVector2D::ZeroVector;
    Cooldown=Contact=SwimSpeed=Stroke=WaterTime=ShoreTime=Scull=0;
    LandingGrip=0;
    bGrip=bKicking=false;
    TurnAge=-1.f;
    BoatPitch=DriftYaw=0;EyeRetreat=1.f;
    bSill=bBank=bHeld=bWading=bFromWater=bClose=bEddy=bPress=bShoreward=bFending=false;
    StepReach=0.;
    Arc=Reach=SideStep=UnderPhase=UnderWeight=WallEye=0;
    bUnder=false;BeamHeight=0.;
    if(Wake)Wake->SetVisibility(false);
    for(const auto& C:Rings)C->SetVisibility(false);
}
FVector URiverTraverse::Intent() const
{
    if(P->bTitle || P->bMap || P->bHelp || P->bFraming || !P->GetController())return FVector::ZeroVector;
    const FRotator R(0,P->GetController()->GetControlRotation().Yaw,0);
    return R.RotateVector(FVector(Stick.X,Stick.Y,0)).GetClampedToMaxSize(1.);
}
bool URiverTraverse::Trace(FHitResult& H,const FVector& A,const FVector& B) const
{
    FCollisionQueryParams Test(SCENE_QUERY_STAT(RiverCliff),false,P);
    return P->GetWorld()->LineTraceSingleByChannel(H,A,B,ECC_Pawn,Test);
}
bool URiverTraverse::CanStand(const FVector& End) const
{
    FCollisionQueryParams Test(SCENE_QUERY_STAT(RiverPullup),false,P);
    return !P->GetWorld()->OverlapBlockingTestByChannel(End,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(33.f,90.f),Test);
}
bool URiverTraverse::InWater(const FVector& L)
{
    // Shared with the surveyed bank and the triangulated, moving surface.
    // Track both the inner island and the side cut through the old towing path.
    static constexpr int32 Forks[][5]={
#include "RiverForkLines.inl"
    };
    if(L.X>=Forks[0][0] && L.X<=Forks[UE_ARRAY_COUNT(Forks)-1][0] && L.Y>=12400. && L.Y<=16600.)
    {
        for(int32 I=1;I<int32(UE_ARRAY_COUNT(Forks));++I)
        {
            const auto& A=Forks[I-1];const auto& B=Forks[I];
            if(L.X>B[0])continue;
            const double T=(L.X-A[0])/(B[0]-A[0]);
            const auto Y=[&](int J){return A[J]+T*(B[J]-A[J]);};
            return (L.Y>=Y(1)-3. && L.Y<=Y(2)+3.) || (L.Y>=Y(3)-3. && L.Y<=Y(4)+3.);
        }
    }
    // Depths in town.py and the two branches of the dye-house mill race.
    // The shallow ornamental basin in the tea house has a solid stone bed.
    return (FMath::Abs(L.X)<=1306. && FMath::Abs(L.Y)<25000.) ||
           (L.X>=-5812. && L.X<=-1280. && L.Y>=3865. && L.Y<=4335.) ||
           (L.X>=-5812. && L.X<=-5261. && L.Y>=1483. && L.Y<=3866.);
}
void URiverTraverse::Splash(FVector Where,float Scale,float Sound,FVector Force)
{
    Where.Z=Surface+1.8;
    if(Current)Current->Disturb(Where,Scale,Force,Scale>.796f && Sound>.12f);
    if(Sound>.01f && P->Sound)P->Sound->Sweep(Where,Sound);
    if(Rings.IsEmpty())return;
    ++Ripples;
    Birth[Next]=WashAge;
    auto* C=Rings[Next].Get();
    C->SetWorldLocationAndRotation(Where,FRotator(0,113.*Next,0));
    const float Seed=FMath::Frac(Next*.65844f+WashAge*7.411f);
    Waves[Next]->SetScalarParameterValue(TEXT("Seed"),Seed);
    Waves[Next]->SetScalarParameterValue(TEXT("Energy"),FMath::Clamp(Scale*1.55f,.34f,1.297f));
    C->SetWorldScale3D(FVector(Scale*(.61+.21*Seed),Scale*(1.03-.24*Seed),.74));
    Waves[Next]->SetScalarParameterValue(TEXT("Life"),0.f);
    C->SetVisibility(true);
    Next=(Next+1)%Rings.Num();
}
void URiverTraverse::RingsStep(float Dt)
{
    WashAge+=Dt;
    for(int32 I=0;I<Rings.Num();I++)
    {
        if(!Rings[I]->IsVisible())continue;
        const double Life=(WashAge-Birth[I])*1.166;
        if(Life>1.171)Rings[I]->SetVisibility(false);
        else Waves[I]->SetScalarParameterValue(TEXT("Life"),float(Life));
    }
}
void URiverTraverse::Enter()
{
    const FVector At=P->GetActorLocation();
    const auto V=P->GetVelocity();
    Velocity=FVector(V.X,V.Y,0.).GetClampedToMaxSize(287.);
    Impact=FMath::Clamp(float(-V.Z/1014.),.19f,1.f);
    if(P->Mode!=ERunnerMove::Free)BoatPitch=0.;
    DriftYaw=0;EyeRetreat=1.f;
    bSlipIn=P->Mode==ERunnerMove::Wall;
    if(bSlipIn)++WetReturns;
    bGrip=bKicking=bPress=false;
    Arc=UnderWeight=BeamHeight=WallEye=SideStep=0;
    bUnder=false;
    SwimStart=FMath::Max(At.Z,Surface-15.);
    SwimSpeed=Velocity.Size2D();
    Stroke=.519f;
    WaterTime=Scull=ShoreTime=0;
    bBank=bEddy=bWading=bClose=bWet=bQuick=bGap=bShoreward=bFending=false;
    P->StopJumping();
    P->AirTime=P->LandingTime=0;
    P->BeginMove(ERunnerMove::Swim,1.e8f,At);
    ++Entries;
    Splash(At,.877f+.605f*Impact,1.28f*Impact,Velocity);
    Splash(At+P->GetActorForwardVector()*41.,.561f,.36f*Impact);
}
FVector URiverTraverse::AvoidHulls(const FVector& From,FVector To,float Dt)
{
    // The spectacle boats are kinematic. Deflect the swimmer around the
    // hull, including when the player is treading water and a bow arrives.
    const bool Last=bFending;
    bFending=false;
    auto Push=[&](const FVector& Centre,FVector Fwd,double Length,double Width,bool Moving,const FVector& Hitch,double Aft)
    {
        if(FVector::DistSquared2D(To,Centre)>FMath::Square(Length+Width+281.))return;
        Fwd=Fwd.GetSafeNormal2D();
        const double Spine=FMath::Max(0.,Length-Width);
        const double Long=FVector::DotProduct(To-Centre,Fwd);
        // Include the steering oar, which projects up to 2.4 m behind
        // the transom on the port side. The visible mesh has an offset
        // bound origin. Treat its rounded stern separately from the bow.
        const double AftSpine=FMath::Max(Spine,Aft-Width*(Hitch.IsNearlyZero()?.671:.314));
        const double AlongBow=FMath::Clamp(Long,-AftSpine,Spine);
        const FVector Stem=Centre+AlongBow*Fwd;
        FVector Away=(To-Stem).GetSafeNormal2D();
        const double Separation=FVector::Dist2D(To,Stem);
        // The 33 cm upright capsule misses both outstretched arms. End a
        // crawl before the rail and leave room for the shorter sculling
        // stroke as the current carries us round the bow.
        double Margin=Width+81.;
        if(!Hitch.IsNearlyZero() && (To.X-Centre.X)*Centre.X>0.)
        {
            // A painter runs from the skiff to a fixed post. The bollard
            // is a continuation of the outside rail, not a separate eddy
            // trying to redirect the swimmer back towards the stern.
            const double Post=FMath::Abs(Centre.X-Hitch.X)+12.+20.+81.;
            const float Falloff=Ease(46.f,204.f,FMath::Abs(To.Y-Hitch.Y));
            Margin+=FMath::Max(0.,Post-Margin)*(1.-Falloff);
        }
        const double Closing=FMath::Max(0.,-FVector::DotProduct(Velocity-(Moving?Fwd*182.:FVector::ZeroVector),Away));
        if(Separation<Margin+(Last?103.:43.)+Closing*.295)bFending=true;
        if(Separation>=Margin)return;
        if(Away.IsNearlyZero())Away=FVector::CrossProduct(Up,Fwd);
        // Hold to the same side while a moving boat passes. Sliding in
        // front of a bow whose speed matches the swim can entrain the
        // character for the entire length of the river.
        if(Moving)
        {
            const FVector Side=FVector::CrossProduct(Up,Fwd);
            const double U=FVector::DotProduct(To-Centre,Side);
            const double Gap=FMath::Max(0.,FMath::Sqrt(FMath::Max(0.,Margin*Margin-FMath::Square(Long-AlongBow)))-FMath::Abs(U));
            const double Sign=FVector::DotProduct(From-Centre,Side)>=0?1.:-1.;
            To+=Side*Sign*FMath::Min(Gap,Dt*388.);
            const double Press=-Sign*FVector::DotProduct(Velocity,Side);
            if(Long<Spine*.925 && Press>32. && FMath::Abs(FVector::DotProduct(Velocity,Fwd))<.36*Press)
                To-=Fwd*(Dt*FMath::Min(Press*.618,137.));
            ++BoatDeflections;
            return;
        }
        const double Power=FMath::Min(Margin-Separation,Dt*315.);
        // At the point of the bow, bias separation toward the open channel.
        if(FMath::Abs(FVector::DotProduct(Fwd,Away))>.817)
        {
            const FVector Side=FVector::CrossProduct(Up,Fwd);
            Away=(Away+Side*(FVector::DotProduct(From-Centre,Side)>=0?.74:-.74)).GetSafeNormal2D();
        }
        To+=Away*Power;
        // A straight swim into a long, moored broadside otherwise sets
        // separation to the same value on every frame. Keep the player's
        // tangential input, drift around the nearer end when pushing squarely.
        const double Press=-FVector::DotProduct(Velocity,Away);
        const double Drift=FVector::DotProduct(Velocity,Fwd);
        if(Press>12 && FMath::Abs(Drift)<Press*.41 && FMath::Abs(FVector::DotProduct(Away,Fwd))<.65)
        {
            const double Sign=FMath::Abs(Drift)>31.?FMath::Sign(Drift):(AlongBow>=0?1.:-1.);
            const FVector Slide=FVector::VectorPlaneProject(Fwd,Away).GetSafeNormal2D();
            To+=Slide*Sign*Dt*(Press*.753-FMath::Abs(Drift));
        }
        ++BoatDeflections;
    };
    if(P->Crowd && P->Crowd->Traffic)
    {
        for(const auto& B:P->Crowd->Traffic->Fleet)
        {
            if(!B.Hull || !B.Hull->GetStaticMesh() || FVector::DistSquared2D(From,B.Location)>1800.*1800.)continue;
            const auto Bound=B.Hull->GetStaticMesh()->GetBounds();
            const auto Box=Bound.BoxExtent;
            Push(B.Location,B.Hull->GetForwardVector(),Box.X*B.Scale,Box.Y*B.Scale,FMath::Abs(B.Speed)>5.f,
                 B.Hitch,(Box.X-Bound.Origin.X)*B.Scale);
        }
    }
    if(P->Passage && P->Passage->bReady)
        Push(P->Passage->Vessel.GetLocation(),P->Passage->Vessel.GetUnitAxis(EAxis::X),268.,86.,false,FVector::ZeroVector,0.);
    return To;
}
bool URiverTraverse::FindBank(FVector Fwd,bool bReach)
{
    const bool Carry=bGap;
    bGap=bShoreward=bWading=false;
    // Sample overhangs, treads and the vertical retaining wall. Reject a
    // footbridge overhead when there is no clear upward sweep to its top.
    const FVector Root=P->GetActorLocation();
    if(Fwd.IsNearlyZero())return false;
    Fwd.Normalize();
    FHitResult H;
    if(Trace(H,Root,Root+Up*239.) && H.ImpactNormal.Z<-.35)return false;
    // The stone quays have a vertical face. A beach has no such handhold.
    // Look for a submerged toe and a walkable landing on the SAME incline,
    // then sweep the capsule along the actual wading motion. No coordinate
    // or mesh-name dependency, and no snapping through a jetty or over gaps.
    const FVector Water(Root.X,Root.Y,Surface);
    const FVector Toe=Water+Fwd*58.;
    if(Trace(H,Toe+Up*26.,Toe-Up*76.) && !H.bStartPenetrating &&
       H.ImpactPoint.Z<=Surface+13. && H.ImpactNormal.Z>.198 &&
       H.ImpactNormal.Z<.998 && FVector::DotProduct(H.ImpactNormal,Fwd)<-.14)
    {
        const auto* Slope=H.GetComponent();
        const int32 Instance=H.Item;
        const auto Bottom=H.ImpactPoint;
        bShoreward=true;
        FCollisionQueryParams Test(SCENE_QUERY_STAT(RiverShoalStep),false,P);
        const FCollisionShape Body=P->GetCapsuleComponent()->GetCollisionShape();
        for(double D:{89.,104.,121.,136.,151.})
        {
            const FVector Line=Water+Fwd*D;
            if(!Trace(H,Line+Up*87.,Line-Up*12.) || H.bStartPenetrating || Slope!=H.GetComponent() || Instance!=H.Item)continue;
            const FVector Ground=H.ImpactPoint;
            if(Ground.Z<Surface+2. || Ground.Z>Surface+39. || Ground.Z<Bottom.Z+4. ||
               H.ImpactNormal.Z<.675 || FVector::DotProduct(H.ImpactNormal,Fwd)>-.12)continue;
            const auto Mid=(Bottom+Ground)*.5;
            if(!Trace(H,Mid+Up*44.,Mid-Up*37.) || Slope!=H.GetComponent() || Instance!=H.Item ||
               H.ImpactPoint.Z<Bottom.Z-2. || H.ImpactPoint.Z>Ground.Z+2.)continue;
            // On a slant the round sole sits above a line-traced floor.
            if(!P->GetWorld()->SweepSingleByChannel(H,Line+Up*191.,Line+Up*67.,FQuat::Identity,ECC_Pawn,Body,Test) ||
               H.bStartPenetrating || H.GetComponent()!=Slope || !P->GetCharacterMovement()->IsWalkable(H))continue;
            const FVector Target=H.Location+Up*3.45;
            if(!CanStand(Target) || Target.Z>Surface+144.)continue;
            bool Path=true;
            auto Last=Root;
            for(int I=1;I<=8;++I)
            {
                const FVector Sample=WadingStep(Root,Target,I/8.f);
                if(P->GetWorld()->SweepTestByChannel(Last,Sample,FQuat::Identity,ECC_Pawn,Body,Test)){Path=false;break;}
                Last=Sample;
            }
            if(!Path)continue;
            Face=Fwd;Bank=Target;Shore=Toe;ExtraRise=0.;bWading=true;
            return true;
        }
    }
    // Step around a mooring post or tree blocking a straight pull-up.
    // Stay in the water and approach the new handhold continuously.
    bool bAtLip=false;
    // Retain the previously selected handhold as we sidle up to it.
    // Both sides of a stair may have valid but disjoint landing areas.
    // Picking the first one afresh each frame caused a lateral seesaw.
    const auto RightAxis=FVector::CrossProduct(Up,Fwd);
    const double Keep=Carry?FVector::DotProduct(Shore-Root,RightAxis):0.;
    const double First=Keep>.15?1.:-1.;
    // A drying net can take up a full bay between two piles. If we
    // have reached a solid lip, also look one post to either side.
    // This expands only the search. Paddle still covers every centimetre
    // laterally in the water, and a clear lift is required on arrival.
    for(double Shift:{0.,-1.,28.,-28.,61.,-61.,94.,-94.,131.,-131.,173.,-173.,218.,-218.,266.,-266.})
    {
    if(Shift==-1. && (FMath::Abs(Keep)<.15 || FMath::Abs(Keep)>266.))continue;
    const double Nudge=Shift==-1.?Keep:Shift*First;
    if(Nudge && !bAtLip)
    {
        // The very bottom of a sloping stair can brush the round top of
        // the capsule while the swimmer's shoulders still pass under it.
        for(double Ht:{67.,82.,91.})
        {
            const auto Eye=Root+Up*Ht;
            if(Trace(H,Eye,Eye+Fwd*75.) && !H.bStartPenetrating && FMath::Abs(H.ImpactNormal.Z)<.5)
            {bAtLip=true;break;}
        }
        if(!bAtLip)break;
    }
    const FVector A=Root+RightAxis*Nudge;
    for(double D:{62.,96.,138.,174.,211.})
    {
        const FVector Column=FVector(A.X,A.Y,Surface)+D*Fwd;
        if(!Trace(H,Column+Up*218.,Column-Up*9.) || H.ImpactNormal.Z<.681 || H.ImpactPoint.Z<Surface+3.)continue;
        const FVector Found=H.ImpactPoint;
        const FVector R(Found.X,Found.Y,Found.Z-11.);
        FHitResult Edge;
        if(!Trace(Edge,FVector(A.X,A.Y,R.Z),R+Fwd*2.) || FMath::Abs(Edge.ImpactNormal.Z)>.375)continue;
        // The low span clears an upright swimmer. Its edge remains a legal
        // handhold on request, but must never steer the swimmer back or
        // begin the automatic shoreward stroke on the way under a bridge.
        if(!bReach && Edge.GetActor() && Edge.GetActor()->ActorHasTag(TEXT("RiverSpan")))continue;
        const FVector Dir=-Edge.ImpactNormal.GetSafeNormal2D();
        if(FVector::DotProduct(Dir,Fwd)<.43)continue;
        const FVector Lip(Edge.ImpactPoint.X,Edge.ImpactPoint.Y,Found.Z);
        // A full crawl reaches 102 cm forward. Finish the last pull
        // before arriving. This does not lengthen the climb prompt or
        // allow climbing across an untested gap.
        const double LipDistance=FVector::Dist2D(Lip,A);
        if(!Nudge && LipDistance<=187.)bShoreward=true;
        if(LipDistance>109.)continue;
        // A riser can touch the crown before we surface. Only steer
        // backwards for a verified landing. Open arches also have an
        // apparent lip, and need uninterrupted passage underneath.
        const double Space=FVector::DotProduct(Lip-A,Dir);
        const bool Back=Space<47.;
        const FVector Start=Back?A-Dir*(55.-Space):A;
        bAtLip=true;
        for(double Across:{49.,59.,70.,87.,101.})
        {
            const auto Spot=Lip+Dir*Across;
            if(!Trace(H,Spot+Up*42.,Spot-Up*18.) || H.ImpactNormal.Z<.678)continue;
            const FVector Target=H.ImpactPoint+Up*93.6;
            if(!CanStand(Target))continue;
            // The cleat or rail can be higher than the decking. Check all
            // three segments at capsule width. The lowest clear arc wins.
            FCollisionQueryParams Test(SCENE_QUERY_STAT(RiverReach),false,P);
            auto Clear=[&](const FVector& From,const FVector& End)
            {
                return !P->GetWorld()->SweepTestByChannel(From,End,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(33.,90.),Test);
            };
            for(double Lift:{0.,17.,41.,63.})
            {
                const FVector High=Target+Up*(11.+Lift);
                const FVector Rise(Start.X,Start.Y,High.Z);
                if(!Clear(Start,Rise) || !Clear(Rise,High) || !Clear(High,Target))continue;
                FVector Bearing=Lip;
                // The soles land behind a low quay rail. The palms belong
                // on its top, not on the deck behind the vertical face.
                // Accept a higher support only where two hand-width probes
                // agree, staying inside the already tested capsule path.
                if(Lift>0.)
                {
                    const FVector Span=FVector::CrossProduct(Up,Dir);
                    auto Top=[&](double Side)
                    {
                        const FVector Centre=Lip+Dir*9.+Side*Span;
                        FHitResult Cap;
                        if(Trace(Cap,Centre+Up*(Lift+8.),Centre-Up*2.)
                            && !Cap.bStartPenetrating && Cap.ImpactNormal.Z>.85)
                            return Cap.ImpactPoint.Z;
                        return Lip.Z;
                    };
                    // At a mooring pile the centre line and both capsule
                    // sweeps can be free while a hand lands in the net.
                    // Probe the knuckles and the outside of each palm.
                    // Keep looking along the bank if either one falls
                    // outside the same continuous rail as the other.
                    const double Left=Top(-36.7),Right=Top(31.1),Z=(Left+Right)*.5;
                    if(FMath::Abs(Left-Right)>5.5 || FMath::Abs(Top(-56.)-Z)>5.5 ||
                        FMath::Abs(Top(53.)-Z)>5.5 || FMath::Abs(Top(0.)-Z)>5.5)continue;
                    if(Z>Lip.Z+4.)
                    {
                        if(Z>High.Z-100.)continue;
                        Bearing.Z=Z;
                    }
                }
                // The swimmer first moves diagonally into the handhold.
                // At a stair cheek an unobstructed lift from Start still
                // leaves the knees inside the next riser during that tuck.
                if(float((Target.Z-93.6-Surface)/188.)>=.293f)
                {
                    const FVector Seat=Bearing-43.*Dir-Up*75.;
                    const FVector Above(Seat.X,Seat.Y,High.Z);
                    // Bring the boots to the wall before the upward thrust.
                    // Sweep the intermediate arc as well as the load point.
                    auto Position=[&](double U)
                    {
                        FVector Point=FMath::Lerp(Start,Seat,FMath::SmoothStep(0.,.415,U));
                        Point.Z=FMath::Lerp(Start.Z,Seat.Z,FMath::SmoothStep(0.,1.,U));
                        return Point;
                    };
                    const auto Catch=Position(.228);
                    const auto Foot=Position(.415);
                    if(!Clear(Start,Catch) || !Clear(Catch,Foot) || !Clear(Foot,Seat)
                        || !Clear(Seat,Above) || !Clear(Above,High))continue;
                }
                Face=Dir;Bank=Target;Shore=Bearing;ExtraRise=Lift;
                bGap=Back || Nudge!=0.;
                return !bGap;
            }
        }
    }
    }
    return false;
}
void URiverTraverse::Emerge()
{
    if(!bBank)return;
    bBank=false;
    bFromWater=true;bSill=false;StepReach=0.;
    bHeld=false;
    if(Wake)Wake->SetVisibility(false);
    const FVector At=P->GetActorLocation();
    P->SetActorRotation(Face.Rotation());
    const float Depth=FMath::Clamp(float((Bank.Z-93.6-Surface)/188.),0.f,1.f);
    bClose=bWading || Depth<.293f;
    const float Draw=FMath::Lerp(.748f,.90f,Depth);
    Contact=bClose?0.f:Draw/(1.092f+Draw);
    P->BeginMove(ERunnerMove::Crest,bClose?.841f:1.092f/(1.f-Contact),Bank);
    Splash(At,.77f,.77f);
}
void URiverTraverse::Paddle(float Dt)
{
    WaterTime+=Dt;
    const FVector At=P->GetActorLocation();
    if(Wish.Held())Wish.Step(*P,Dt,!Intent().IsNearlyZero());
    const FVector Input=Wish.Held()?FVector::ZeroVector:Intent();
    const FVector Aim=Input.IsNearlyZero()?P->GetActorForwardVector():Input.GetSafeNormal2D();
    const float OldStroke=Stroke;
    const float Drive=P->bSlow?91.f:(P->bStride?263.f:176.f);
    const float Cadence=FMath::Lerp(.531f,.849f,Ease(95,257,SwimSpeed));
    Stroke=FMath::Fmod(Stroke+Cadence*Dt,1.f);
    Scull=FMath::Fmod(Scull+Dt/2.3f,1.f);
    const double Surge=1.+.226*FMath::Cos(2.*PI*(Stroke-.756));
    // Scull upright through a reversal. A full stroke belongs to the
    // new heading and cannot start while the face points upstream.
    // DriftYaw is the deflection supplied by the hull, not an input
    // reversal. Suppressing the pull here would strand us at the beam.
    const FVector Course=FRotator(0.,bFending?DriftYaw:0.f,0.).RotateVector(Aim);
    const double Alignment=FVector::DotProduct(P->GetActorForwardVector(),Course);
    const double Pull=FMath::SmoothStep(-.138,.941,Alignment);
    const double Thrust=FMath::Lerp(.051,1.,Pull);
    const FVector Target=Input*(bShoreward?FMath::Min(Drive,128.f):Drive*Surge)*Thrust;
    const float Brake=FMath::Lerp(11.8f,5.64f,float(Pull));
    Velocity=FMath::VInterpTo(Velocity,Target,Dt,Wish.Held()?14.41f:Input.IsNearlyZero()?4.91f:Brake);
    FVector To=AvoidHulls(At,At+Velocity*Dt,Dt);
    if(bGap && FVector::DotProduct(Input,Face)>.65)
    {
        const FVector Gap=Shore-At-55.*Face;
        To=At+FVector(Gap.X,Gap.Y,0.).GetClampedToMaxSize(137.*Dt);
    }
    if(bBank || bGap)
    {
        const double In=FVector::DotProduct(To-Shore,Face);
        if(In> -55.)To-=Face*FMath::Min(In+55.,Dt*266.);
    }
    To.Y=FMath::Clamp(To.Y,-24780.,24780.);
    const double Dip=FMath::Sin(PI*FMath::Min(1.,WaterTime/.729))*Impact*24.;
    To.Z=Surface-2.+Wish.Lift()+(SwimStart-Surface+2.)*FMath::Exp(-12.2*WaterTime)-Dip+1.77*FMath::Sin(3.8*WaterTime);
    FHitResult Hit;
    P->SetActorLocation(To,true,&Hit);
    if(Hit.bBlockingHit)
    {
        const FVector Remainder=FVector::VectorPlaneProject(To-P->GetActorLocation(),Hit.Normal);
        if(!Remainder.IsNearlyZero())P->AddActorWorldOffset(Remainder,true);
    }
    const FVector Now=P->GetActorLocation();
    const float Dist=FVector::Dist2D(Now,At);
    if(!Input.IsNearlyZero())
    {
        // Preserve the input heading. Only the swimmer turns into the
        // tangent while paddling around the hull, not the camera.
        float Side=0.f;
        if(bFending && !bShoreward && Dist>Dt*44.)
        {
            const FVector Heading=(Now-At).GetSafeNormal2D();
            Side=FMath::RadiansToDegrees(FMath::Atan2(FVector::CrossProduct(Aim,Heading).Z,
                 FMath::Max(.29,FVector::DotProduct(Aim,Heading))));
        }
        DriftYaw=FMath::FInterpTo(DriftYaw,Side,Dt,8.32f);
        const double Goal=Aim.Rotation().Yaw+DriftYaw;
        const double Yaw=FMath::FixedTurn(P->GetActorRotation().Yaw,Goal,Dt*339.);
        P->SetActorRotation(FRotator(0,Yaw,0));
    }
    else DriftYaw=0;
    Swum+=.01*Dist;
    SwimSpeed=FMath::FInterpTo(SwimSpeed,Dist/FMath::Max(.001f,Dt),Dt,10.f);
    const float Power=Ease(15,243,SwimSpeed);
    if(Wake)
    {
        if(Wake->IsVisible()!=(Power>.04f))Wake->SetVisibility(Power>.04f);
        Wake->SetWorldLocationAndRotation(FVector(Now.X,Now.Y,Surface),P->GetActorRotation());
        Wake->SetWorldScale3D(FVector(.091+.109*Power,.104+.067*Power,1));
    }
    const bool bNew=OldStroke>Stroke;
    const bool bBeat=OldStroke<.565f && Stroke>=.565f;
    if(bBeat)++Breaths;
    if(P->Sound && (bNew || bBeat) && WaterTime>.447f)P->Sound->Sweep(Now,.183f+Power*.372f);
    // Use the last fully evaluated wrist/elbow positions. Carry the event
    // forward exactly once, even if a frame covers the whole waterline.
    auto* Body=P->GetMesh();
    if(Body && Body->GetSkeletalMeshAsset())
    {
        static const FName Sites[]={"hand_l","hand_r","lowerarm_l","lowerarm_r"};
        for(int32 I=0;I<4;++I)
        {
            const FVector Loc=Body->GetSocketLocation(Sites[I]);
            const FVector Prev=LastWet[I];
            LastWet[I]=Loc;
            if(!bWet || WaterTime<.247 || WashAge-LastSpray[I]<.162)continue;
            const float Z1=Prev.Z-Surface,Z2=Loc.Z-Surface;
            const bool bCross=Z1*Z2<=0;
            const auto V=(Loc-Prev)/FMath::Max(.004f,Dt);
            const bool Near=FMath::Abs(Z2)<7.1f && V.Size2D()>113.;
            if(!bCross && !Near)continue;
            const FVector Touch=bCross?FMath::Lerp(Prev,Loc,double(FMath::Clamp(Z1/(Z1-Z2+.00001f),0.f,1.f))):Loc;
            const double Vertical=FMath::Abs(V.Z);
            const double Strength=FMath::Clamp(.173+.00127*Vertical+.000351*V.Size2D(),.235,.713);
            Splash(Touch,Strength*(I<2?1.03:.796),0,V);
            LastSpray[I]=WashAge;
        }
        bWet=true;
    }
    if(!bQuick && (bNew || bBeat) && Power>.33f)
        Splash(Now-P->GetActorForwardVector()*71.,.291f+Power*.157f,.0f);
    if(Wish.Held())
    {
        bBank=bGrip=bGap=bShoreward=false;
        ShoreTime=0.f;
        return;
    }
    bBank=WaterTime>.26 && FindBank(Aim);
    // A bridge can obstruct the path to standing without obstructing
    // the approach to its abutment. Finish the long stroke in time for
    // the fingers to clear the masonry, even when there is no bank above.
    // This test never creates a grip, a landing or a climb prompt.
    if(!bShoreward)
    {
        FHitResult Ahead;
        for(double Height:{24.,53.})
        {
            const FVector A=Now+Up*Height;
            if(Trace(Ahead,A,A+Aim*178.) && FMath::Abs(Ahead.ImpactNormal.Z)<.41 &&
               FVector::DotProduct(Aim,Ahead.ImpactNormal)<-.27)
            {
                bShoreward=true;
                break;
            }
        }
    }
    FHitResult Hand;
    bGrip=Cooldown<=0.f && WaterTime>=.175f && FindGrip(Hand,Aim,true);
    if(bGrip)bShoreward=true;
    if(bBank)
    {
        const bool bForward=!Input.IsNearlyZero() && FVector::DotProduct(Input,Face)>.462;
        const double Gap=FVector::Dist2D(Now,Shore);
        if(Gap<75 && bForward)ShoreTime+=Dt;
        else ShoreTime=0;
        const bool Shallow=Shore.Z<Surface+52.;
        if(ShoreTime>(Shallow?.056f:.371f))Emerge();
    }
    else ShoreTime=0;
}
// Spend a little longer transferring weight from the high climbing hand
// to the palms. The capsule, hands and eye use the same clock. Once up
// on the ledge, the final steps retain their original speed.
float URiverTraverse::HaulTime(float Elapsed) const
{
    const float Duration=FMath::Max(P->MoveDuration,.001f);
    if(Elapsed>=Duration)return 1.f;
    if(Elapsed<=0.f)return 0.f;
    if(bFromWater || bSill)return Elapsed/Duration;
    constexpr float Ramp=.426f;
    const float U=FMath::Min(1.f,Elapsed/Ramp);
    return (Elapsed-Brace*U*(2.f-U))/(Duration-Brace);
}
void URiverTraverse::StepOver(float Dt)
{
    const float T=HaulTime(P->MoveTime);
    const double Peak=Bank.Z+11.+(bFromWater?ExtraRise:0.);
    const FVector A=P->Origin;
    const float Pre=bFromWater?Contact:0.f;
    const float Tuck=Pre>0?Ease(0.f,Pre,T):0.f;
    const float Pull=FMath::Clamp((T-Pre)/(1.f-Pre),0.f,1.f);
    const double Ledge=FMath::Lerp(A.Z,Shore.Z-75.,Tuck);
    const double Height=FMath::Lerp(Ledge,Peak,Ease(.013f,.672f,Pull))+(Bank.Z-(bFromWater?1.45:1.85)-Peak)*Ease(bFromWater && ExtraRise>0?.929f:.876f,1.f,Pull);
    const double Across=Ease(.653f,bFromWater && ExtraRise>0?.915f:.971f,Pull);
    const float Plant=Pre>0?Ease(0.f,.415f*Pre,T):0.f;
    const FVector Seat=FMath::Lerp(FMath::Lerp(A,Shore-Face*43.,Plant),Bank,Across);
    FHitResult Hit;
    const FVector Target=bFromWater && bWading?WadingStep(A,Bank,T):FVector(Seat.X,Seat.Y,Height);
    P->SetActorLocation(Target,true,&Hit);
    if(Hit.bBlockingHit && FVector::Dist(P->GetActorLocation(),Target)>3.7)
    {
        ++Slips;P->EndMove(true);Cooldown=.38f;
        return;
    }
    if(T>=1.f)
    {
        if(bFromWater)++Exits;else ++WallTops;
        P->EndMove();Cooldown=.21f;
        P->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
}
void URiverTraverse::Advance(float Dt)
{
    RingsStep(Dt);
    Cooldown=FMath::Max(0.f,Cooldown-Dt);
    const FVector At=P->GetActorLocation();
    if(TurnAge>=0.f)
    {
        if(P->Mode!=ERunnerMove::Free || (TurnAge>.056f && P->GetCharacterMovement()->IsMovingOnGround()))
            TurnAge=-1.f;
        else
        {
            TurnAge+=Dt;
            const double T=Ease(.038f,.464f,TurnAge);
            P->SetActorRotation(FRotator(0.,TurnStart+TurnSpan*T,0.));
            if(T>=1.)TurnAge=-1.f;
        }
    }
    if(P->Mode==ERunnerMove::Free && (!P->GetCharacterMovement()->IsFalling() ||
       P->GetVelocity().Z>.05 || At.Z>=Surface+352. || !InWater(At)))BoatPitch=0.;
    // LaunchCharacter applies its velocity on the following movement tick.
    // Let a low push-off break the surface before arming water entry again.
    if(bKicking && (At.Z>=Surface+72. || (Cooldown<.267f && P->GetVelocity().Z<=0.)))bKicking=false;
    if(!bKicking && P->Mode==ERunnerMove::Free && At.Z<Surface+72. && InWater(At)){Enter();return;}
    if(P->Mode==ERunnerMove::Free && bPress)
    {
        // A sill can intercept the jump a few centimetres before hand
        // contact. Preserve the held input briefly on settling, and cancel
        // immediately on release, a direction change away, or opening UI.
        if(P->GetCharacterMovement()->IsFalling())LandingGrip=.14f;
        else if(!P->bPressedJump)
        {
            LandingGrip-=Dt;
            if(LandingGrip<=0)bPress=false;
        }
        if(bPress && LandingGrip>0 && !P->bMap && !P->bHelp && !P->bFraming && !Intent().IsNearlyZero())Grab();
    }
    if(P->Mode==ERunnerMove::Swim)Paddle(Dt);
    else if(P->Mode==ERunnerMove::Wall)Scale(Dt);
    else if(P->Mode==ERunnerMove::Crest)
    {
        P->MoveTime+=Dt;StepOver(Dt);
    }
}
void URiverTraverse::Pose(URiverMotion& M,float Dt)
{
    if(P->Mode==ERunnerMove::Swim)
    {
        bEddy=Wish.Held() || bShoreward || SwimSpeed<(bEddy?43.f:24.f);
        bQuick=!Wish.Held() && !bFending && !bShoreward && (bQuick?(!bEddy && P->bStride && !P->bSlow):(P->bStride && !P->bSlow && SwimSpeed>179.f));
        if(bQuick && M.Ready("Crawl"))M.Pose("Crawl",Dt,0,.264f,Stroke);
        else if(bFending && !bEddy && M.Ready("Oarside"))M.Pose("Oarside",Dt,0,.273f,Stroke);
        else if(M.Ready("Swim"))
            M.Pose(bEddy?"Tread":"Swim",Dt,0,bFending?.271f:bShoreward?.376f:.331f,bEddy?Scull:Stroke);
        else M.Pose("Float",Dt,.73f,.24f);
        if(Wish.Held())Wish.Pose(*P,M,Dt);
    }
    else if(P->Mode==ERunnerMove::Crest)
    {
        const float T=HaulTime(P->MoveTime);
        const float Pre=bFromWater?Contact:0.f;
        const bool bSpring=Pre>0.f && M.Ready("Springboard");
        if(!M.Ready("Crown"))M.Pose("Climb",Dt,0,.163f,T);
        else if(bClose)M.Pose("Wade",Dt,0,.253f,T);
        else if(bSpring && T<Pre)
        {
            M.Pose("Springboard",Dt,0,.176f,T/Pre);
        }
        else if(T<Pre)
        {
            const float ReachPhase=FMath::Max(0.f,T/Pre-.227f);
            M.Pose("Ascend",Dt,0,.255f,FMath::Fmod(.038f+ReachPhase*.728f,1.f));
        }
        else
        {
            const float Turn=FMath::Max(0.f,(T-Pre)/(1.f-Pre));
            // The capture was timed at a coping 75 cm above the centre.
            // The actual ledge can differ by a few cm on stairs and hips.
            const bool Low=bSill && M.Ready("Vault");
            const double Reference=Shore.Z-(Low?0.:75.)+(Low?105.:180.)*Ease(.013f,.672f,Turn);
            // The two planted palms now carry their own skin thickness.
            // Preserve the extra clearance for the leading knee only as
            // the hands leave, not throughout the pressing phase.
            const double Lift=Low?0.:3.5*Ease(.384f,.54f,Turn);
            const double Anchor=1.-Ease(.512f,.64f,Turn);
            const double Delta=Reference-P->GetActorLocation().Z+Lift;
            BeamHeight=FMath::Clamp(Delta,-12.,13.)*Anchor;
            if(!bFromWater)
            {
                // The capsule needs clearance to rise, but the weight is
                // borne by the edge itself. Converge to the recorded seat
                // during the approach. The support ends before stepping in.
                const double Approach=Ease(.0f,.156f,Turn);
                BeamHeight=FMath::Lerp(BeamHeight,Delta*Anchor,Approach);
                StepReach=(FVector::DotProduct(Shore-P->Origin,Face)-43.)*Approach*
                    (1.-Ease(.653f,.971f,Turn));
            }
            const float Interval=bFromWater || bSill?Dt:
                (T-HaulTime(P->MoveTime-Dt))*(P->MoveDuration-Brace);
            // Springboard ends at the exact first key of Crown. Retain
            // that contact as the two palms begin carrying body weight.
            M.Pose(Low?"Vault":"Crown",Interval,0,bSpring?.032f:Low?.169f:.178f,Turn);
        }
    }
    else
    {
        if(bUnder && M.Ready("Underbeam")){M.Pose("Underbeam",Dt,0,.254f,UnderPhase);return;}
        const FName Key=FMath::Abs(SideStep)>.44f?TEXT("Traverse"):TEXT("Ascend");
        const float Fade=M.State=="Underbeam"?.278f:((M.State=="Traverse" || M.State=="Ascend")?.196f:.291f);
        M.Pose(M.Ready(Key)?Key:"Climb",Dt,0,Fade,Contact);
    }
}
// The working fleet is animated scenery. Its hulls, awnings and lamps
// have no blocking UE camera collision. Find the elevation needed to
// look over them, including vessels approaching the sight line. Ordinary
// collision (quays, bridge deck) is still tested after this orbit.
double URiverTraverse::WaterView(const FVector& Head,const FVector& Eye) const
{
    const ARiverTraffic* T=P->Crowd?P->Crowd->Traffic.Get():nullptr;
    if(!T)return 0.;
    const double RayLength=FVector::Dist2D(Head,Eye);
    if(RayLength<61.)return 0.;
    const FVector Back=(Eye-Head).GetSafeNormal2D();
    double Lift=0.;
    auto Cover=[&](const FVector& At,double Height,double Radius,bool bSmall)
    {
        const double D=FVector::DotProduct(At-Head,Back);
        if(D<-Radius || D>RayLength+Radius+110.)return;
        const double Slip=FMath::Abs(FVector::CrossProduct(Back,At-Head).Z);
        const double R=Radius+(bSmall?12.:18.);
        const double Edge=FMath::Max(Slip-R,D-RayLength-R);
        const double Fade=1.-Ease(0.f,bSmall?74.f:91.f,Edge);
        const double Near=FMath::Max(41.,D-R);
        const double Range=FMath::Atan2(FMath::Max(0.,Height+22.-Head.Z),Near);
        Lift=FMath::Max(Lift,Fade*Range);
    };
    auto Cabin=[&](const FVector& At,FVector Fwd,double Stern,double Bow,double Beam,double Height)
    {
        Fwd=Fwd.GetSafeNormal2D();
        const auto Side=FVector::CrossProduct(Up,Fwd);
        const FVector Base=Head-At;
        // Sample the slender profile without a sphere large enough to
        // wrap around the stern. Anticipation comes from the outer band.
        const double Peak=At.Z+Height+17.-Head.Z;
        if(Peak<0.)return;
        for(double D=50.;D<=RayLength+115.;D+=13.)
        {
            const FVector V=Base+Back*D;
            const double X=FVector::DotProduct(V,Fwd);
            const double Y=FMath::Abs(FVector::DotProduct(V,Side));
            // Distance to the nearest plank. A square clearance envelope
            // overestimates the corners and throws the eye up just as
            // the bow drives a swimmer sideways out of the camera ray.
            const double End=FMath::Max(0.,FMath::Max(Stern-X,X-Bow));
            const double Rail=FMath::Max(0.,Y-Beam);
            const double D2=End*End+Rail*Rail;
            if(D2>=119.*119.)continue;
            const double Edge=FMath::Sqrt(D2);
            const double Weight=(1.-Ease(11.f,119.f,Edge))*(1.-Ease(8.f,113.f,D-RayLength));
            Lift=FMath::Max(Lift,Weight*FMath::Atan2(Peak,D));
        }
    };
    for(const auto& B:T->Fleet)
    {
        if(!B.Hull || FVector::DistSquared2D(B.Location,Head)>1210.*1210.)continue;
        const double K=B.Scale;
        const FVector Axis=B.Hull->GetForwardVector();
        if(!B.Hitch.IsNearlyZero())
        {
            Cabin(B.Location,Axis,-311.,313.,89.,82.);
            Cabin(B.Location,Axis,-209.,88.,74.,149.);
            Cover(B.Hitch,Surface+91.,16.,false);
        }
        else
        {
            Cabin(B.Location,Axis,-595.*K,626.*K,161.*K,143.*K);
            Cabin(B.Location,Axis,-397.*K,(B.bFerry?84.:505.)*K,132.*K,251.*K);
        }
    }
    if(P->Passage && P->Passage->bReady)
    {
        const auto& Vessel=P->Passage->Vessel;
        if(FVector::DistSquared2D(Head,Vessel.GetLocation())<770.*770.)
        {
            const FVector At=Vessel.GetLocation(),Fore=Vessel.GetUnitAxis(EAxis::X);
            Cabin(At,Fore,-265.,265.,34.,104.);
            Cabin(At,Fore,-222.,222.,71.,115.);
            Cabin(At,Fore,-159.,159.,87.,86.);
            Cabin(At,Fore,165.,192.,53.,188.);
            Cabin(P->Passage->Pilot.GetLocation(),Fore,-21.,21.,24.,167.);
        }
    }
    for(const auto& L:T->Lights)
    {
        if(!L.Cup || !L.Cup->IsVisible())continue;
        const auto Pos=L.Cup->GetComponentLocation();
        if(FVector::DistSquared2D(Pos,Head)<491.*491.)Cover(Pos,Pos.Z+47.,24.,true);
    }
    return FMath::Min(Lift,1.083);
}
void URiverTraverse::View(FMinimalViewInfo& Out,float Dt)
{
    const bool InStream=P->Mode==ERunnerMove::Swim;
    const bool Dropping=P->Mode==ERunnerMove::Free;
    // A lantern or stern can still be behind the camera as both hands
    // find the lip. Release the elevated sight line over the push-up
    // instead of dropping the whole angle on the frame that leaves Swim.
    EyeRetreat=InStream?0.f:FMath::Min(1.f,EyeRetreat+Dt/.485f);
    const bool Leaving=EyeRetreat<1.f && BoatPitch>.0001 && WallEye<.002f;
    if(Dropping || InStream || Leaving)
    {
        // Look down the falling parabola before the shoulder rig catches
        // the quay. Shrink about the same pivot as SpringArm so this is a
        // push-in, not a yaw change. Sample fixed heights, not future ticks.
        // This stays continuous across different frame rates and has no
        // bank coordinates: the mill race and both banks use the same test.
        if(Dropping && P->Boom && !FParse::Param(FCommandLine::Get(),TEXT("SkipQuayLook")))
        {
            const FVector Pivot=P->GetActorLocation()+P->Boom->TargetOffset;
            const FVector Free=P->Boom->GetUnfixedCameraPosition()-Pivot;
            const FVector V=P->GetVelocity();
            const double Gravity=FMath::Max(50.,-double(P->GetCharacterMovement()->GetGravityZ()));
            const double Now=(Out.Location-Pivot).Size();
            double Arm=Now;
            const auto Probe=FCollisionShape::MakeSphere(P->Boom->ProbeSize);
            FCollisionQueryParams NearQuery(SCENE_QUERY_STAT(RiverQuayEye),false,P);
            for(double Z=Surface+247.;Z>=Surface+55.;Z-=8.)
            {
                const double H=P->GetActorLocation().Z-Z;
                if(H<0.)continue;
                const double Fall=FMath::Sqrt(V.Z*V.Z+2.*Gravity*H);
                const double Time=(V.Z+Fall)/Gravity;
                if(Time>.425)break;
                const FVector At=Pivot+FVector(V.X*Time,V.Y*Time,-H);
                if(!InWater(At))continue;
                FVector Back=Free;
                Back.Z=FMath::Max(Back.Z,-Out.Rotation.Vector().Z*P->Boom->TargetArmLength+
                    FMath::Min(31.,Fall*.045));
                FHitResult Parapet;
                if(P->GetWorld()->SweepSingleByChannel(Parapet,At,At+Back,FQuat::Identity,ECC_Camera,Probe,NearQuery)
                    && !Parapet.bStartPenetrating && Parapet.Distance<Free.Size())
                {
                    const double Cap=FMath::Lerp(double(Parapet.Distance),Free.Size(),double(Ease(.017f,.425f,Time)));
                    Arm=FMath::Min(Arm,Cap);
                }
            }
            if(Arm<Now && Now>1.)Out.Location=Pivot+(Out.Location-Pivot)*(Arm/Now);
        }
        // Waterline lower bound and a head-height eye under the towpath.
        const FVector Focus=P->GetActorLocation()+FVector(0,0,39.);
        FVector Aim=Out.Location+Out.Rotation.Vector()*296.;
        FVector Eye=Out.Location;
        Eye.Z=FMath::Max(Surface+27.,Eye.Z);
        const auto Ray=Eye-Focus;
        const double Pitch=FMath::Atan2(Ray.Z,Ray.Size2D());
        if(Dropping || InStream)
        {
            // See the stern before the boot touches the water. Project
            // a short way along the descent, never beyond the surface.
            FVector Head=P->GetActorLocation()+Up*11.;
            if(Dropping)
            {
                const FVector V=P->GetVelocity();
                const double T=.199;
                const double Z=FMath::Max(Surface+13.,Head.Z+T*(V.Z-756.*T));
                Head+=FVector(V.X*T,V.Y*T,Z-Head.Z);
            }
            double Needed=FMath::Max(0.,WaterView(Head,Eye)-FMath::Max(0.,Pitch));
            if(Dropping)Needed*=Ease(308.f,134.f,Focus.Z-39.-Surface);
            const double Step=FMath::Lerp(BoatPitch,Needed,1.-FMath::Exp(-Dt*(Needed>BoatPitch?11.8:4.93)));
            const double Limit=FMath::DegreesToRadians(112.)*Dt;
            BoatPitch=FMath::Clamp(Step,BoatPitch-Limit,BoatPitch+Limit);
        }
        if(Dropping && BoatPitch<.0001)return;
        const double Angle=FMath::Min(1.17,Pitch+BoatPitch*(Dropping?1.:1.-Ease(0.f,1.f,EyeRetreat)));
        if(Angle>Pitch+.0001 && Ray.Size2D()>20.)
        {
            const double Weight=Ease(.0f,.607f,Angle-Pitch);
            const FVector Offset=Ray.GetSafeNormal2D()*FMath::Cos(Angle)+Up*FMath::Sin(Angle);
            Eye=Focus+Offset*Ray.Size();
            Aim=FMath::Lerp(Aim,Focus-Up*18.,Weight*.89);
        }
        FHitResult Hit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RiverSwimEye),false,P);
        if(P->GetWorld()->SweepSingleByChannel(Hit,Focus,Eye,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(9.),Query))
            Eye=Hit.Location;
        if(!Eye.Equals(Out.Location,1.))Out.Rotation=(Aim-Eye).Rotation();
        Out.Location=Eye;
        if(Wish.Held())Wish.View(*P,Out);
    }
    else if(WallEye>.002f && (P->Mode==ERunnerMove::Wall || (P->Mode==ERunnerMove::Crest && !bFromWater)))
    {
        // Follow the beam from below. Preserve the player's yaw and fade
        // back to the free spring arm by the time both hands leave the lip.
        const float EaseOut=P->Mode==ERunnerMove::Wall?1.f:1.f-Ease(.012f,.46f,HaulTime(P->MoveTime));
        const double W=WallEye*EaseOut;
        FRotator Heading=Out.Rotation;
        Heading.Pitch=FMath::Clamp(FRotator::NormalizeAxis(Heading.Pitch),-3.,12.);
        const FVector Focus=P->GetActorLocation()+FVector(0,0,8.);
        FVector Shoulder=Heading.RotateVector(FVector(-310.,63.,-17.));
        FVector Eye=Focus+Shoulder;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(RiverBeamEye),false,P);
        FHitResult Hit;
        if(P->GetWorld()->SweepSingleByChannel(Hit,Focus,Eye,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(10.),Query))
            Eye=Hit.Location;
        const FVector Look=Focus+Heading.RotateVector(FVector(0.,37.,2.));
        Out.Location=FMath::Lerp(Out.Location,Eye,W);
        Out.Rotation=FQuat::Slerp(Out.Rotation.Quaternion(),(Look-Eye).Rotation().Quaternion(),W).Rotator();
    }
}
bool URiverTraverse::Use()
{
    if(P->Mode==ERunnerMove::Wall){Release(false);return true;}
    if(P->Mode!=ERunnerMove::Swim)return false;
    if(Wish.Held())return Wish.LetPass(false);
    if(!Grab())
    {
        if(bBank || FindBank(P->GetActorForwardVector(),true)){bBank=true;Emerge();}
        else if(WaterTime>.455f)Wish.Read(*P);
    }
    return true;
}
bool URiverTraverse::Spring()
{
    if(P->Mode==ERunnerMove::Swim)
    {
        if(Wish.Held())return Wish.LetPass(true);
        if(bBank || FindBank(P->GetActorForwardVector(),true)){bBank=true;Emerge();}
        else Grab();
        return true;
    }
    if(P->Mode==ERunnerMove::Wall){Release(true);return true;}
    if(P->Mode==ERunnerMove::Free && P->GetCharacterMovement()->IsFalling())
    {
        bPress=true;
        return Grab();
    }
    return false;
}
FString URiverTraverse::Hint() const
{
    if(P->Mode==ERunnerMove::Swim)
    {
        if(Wish.Held())return FString();
        if(bGrip)return bBank?TEXT("空格　上岸　　E　攀墙"):TEXT("E　抓住墙面");
        const int32 K=WaterTime>.455f?Wish.Nearest(*P):INDEX_NONE;
        if(K!=INDEX_NONE)return FString::Printf(TEXT("E　扶住画灯　·　%s"),FRiverWish::Title(K));
        return bBank?TEXT("空格　攀上岸沿"):TEXT("游水　　按住 Shift 加速");
    }
    if(P->Mode==ERunnerMove::Wall && bUnder)return TEXT("悬身移步　　空格蹬离　　E 松手");
    if(P->Mode==ERunnerMove::Wall)return TEXT("沿墙攀援　　空格蹬离　　E 松手");
    return FString();
}
