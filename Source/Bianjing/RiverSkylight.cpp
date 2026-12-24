#include "RiverSkylight.h"
#include "RiverMode.h"
#include "Camera/CameraTypes.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace RiverRafter
{
    // Tools/trusses.py CUT and bian_trusses.py split_laths. The crowns,
    // projecting battens and the inside of the eaves are wider than the
    // walkable collision shell used by the spring arm. Pass through the
    // clear part of the rectangle, leaving room for the near plane.
    constexpr double Centre=-206.5;
    constexpr double Across=1.;
    double Deck(double X)
    {
        const double U=FMath::Clamp(1.-FMath::Abs(X)/534.75,0.,1.);
        return 379.7+196.2*(.47*U+.53*U*U);
    }
    FVector Inside(FVector Eye)
    {
        Eye.X=FMath::Clamp(Eye.X,Centre-82.,Centre+82.);
        Eye.Y=FMath::Clamp(Eye.Y,Across-76.,Across+76.);
        return Eye;
    }
    bool MayDrop(const FVector& Pos,const FVector& Velocity,double G)
    {
        if(FMath::Abs(Pos.X-Centre)>142. || FMath::Abs(Pos.Y-Across)>150.)return false;
        const double H=Pos.Z-Deck(Pos.X);
        if(H<=-142. || H>320.)return false;
        if(H<134.)return true;
        // A leap from the high ridge can approach 11 m/s vertically.
        // Start following the arc when it is bound for the opening.
        // Leaping *over* the opening should leave the regular camera alone.
        const double D=FMath::Max(0.,H-92.);
        const double Speed=-Velocity.Z;
        const double T=2.*D/FMath::Max(1.,Speed+FMath::Sqrt(Speed*Speed+2.*G*D));
        const FVector Stop=Pos+Velocity*T;
        return FMath::Abs(Stop.X-Centre)<113. && FMath::Abs(Stop.Y-Across)<122.;
    }
    // Inside, the spring arm can pass through an open door or the space
    // above a counter even though the eye then lies behind a jar, a shelf
    // or a lintel. Close in on the pivot along that same ray. Ease only
    // when looking *into* the building from one of the two thresholds.
    void FitShop(const FTransform& M,const FVector& At,FMinimalViewInfo& Camera)
    {
        if(At.Z>=329. || At.Z<50. || FMath::Abs(At.Y)>383. || At.X< -446. || At.X>416.)return;
        const FVector Anchor=At+FVector(0.,0.,36.);
        FVector Local=M.InverseTransformPosition(Camera.Location);
        const FVector Ray=Local-Anchor;
        auto Factor=[](double V,double D,double Lo,double Hi)
        {
            if(FMath::Abs(D)<.001)return 1.;
            const double Margin=(D<0.?V-Lo:Hi-V);
            if(Margin<=0.)return 1.;
            const double Desired=FMath::Abs(D);
            const double Gap=FMath::Max(0.,47.-FMath::Abs(Desired-Margin));
            return FMath::Clamp((FMath::Min(Desired,Margin)-Gap*Gap/188.)/Desired,0.,1.);
        };
        // Avoid a hard cut when the traveller crosses a threshold facing
        // inwards. The stock collision test is still authoritative there.
        const double Influence=(1.-FMath::SmoothStep(268.,342.,Ray.X>0.?At.X:-At.X-34.))*
            (1.-FMath::SmoothStep(189.,259.,Ray.Y>0.?At.Y:-At.Y));
        const double Horizontal=FMath::Min(Factor(Anchor.X,Ray.X,-349.,306.),Factor(Anchor.Y,Ray.Y,-266.,266.));
        double Blend=FMath::Lerp(1.,Horizontal,Influence);
        if(Ray.Z>1.)Blend=FMath::Min(Blend,Factor(Anchor.Z,Ray.Z,60.,324.));
        Camera.Location=M.TransformPosition(Anchor+Ray*Blend);
    }
    void LiftShoulder(const FVector& P,FMinimalViewInfo& Camera,double& Reach,double Step)
    {
        const FVector Anchor=P+FVector(0.,0.,36.);
        const FVector Raw=Camera.Location-Anchor;
        const double Span=Raw.Size();
        // A roof finial can shorten a boom in a single frame. Let it
        // retract for safety but damp the extension as it comes clear.
        const double MaxGrowth=FMath::Lerp(155.,491.,FMath::SmoothStep(119.,261.,Reach));
        const double Growth=FMath::Min(MaxGrowth*Step,FMath::Max(92.*Step,(Span-Reach)*(1.-FMath::Exp(-8.4*Step))));
        Reach=(Reach<0.)?Span:FMath::Min(Span,Reach+Growth);
        const FVector Ray=Raw.GetSafeNormal()*Reach;
        const double Close=1.-FMath::SmoothStep(47.,223.,Reach);
        Camera.Location=Anchor+Ray;
        if(Close<.0001)return;
        // The rear strip of the dye house is shoulder-width. Look down
        // when backed up to its neighbour, keeping the face in frame.
        Camera.Location+=FVector(0.,0.,FMath::Max(0.,153.-Ray.Z)*Close);
        const double Angle=-FMath::RadiansToDegrees(FMath::Atan2(Camera.Location.Z-Anchor.Z,
            FMath::Max(Ray.Size2D(),16.)));
        Camera.Rotation.Pitch=FMath::Lerp(FRotator::NormalizeAxis(Camera.Rotation.Pitch),Angle,FMath::SmoothStep(0.,.355,Close));
    }
}

void FRiverSkylight::Register(UStaticMeshComponent& Shell)
{
    Shops.Add(Shell.GetComponentTransform());
    // The tile collision is an open sheet. When diving into a break with
    // horizontal speed, a capsule could slide under the last triangle and
    // let the head go straight through a splinter. Give the four exposed
    // rafters depth below the deck. Leave all walking surfaces untouched.
    using namespace RiverRafter;
    auto Batten=[&](double X,double Y,double HW,double HD,double Top)
    {
        UBoxComponent* Board=NewObject<UBoxComponent>(Shell.GetOwner());
        Board->SetMobility(EComponentMobility::Static);
        Board->SetupAttachment(&Shell);
        Board->InitBoxExtent(FVector(HW,HD,15.));
        Board->SetRelativeLocation(FVector(X,Y,Top-15.));
        Board->SetGenerateOverlapEvents(false);
        Board->SetCanEverAffectNavigation(false);
        Board->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Board->SetCollisionObjectType(ECC_WorldStatic);
        Board->SetCollisionResponseToAllChannels(ECR_Ignore);
        Board->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Board->RegisterComponent();
    };
    Batten(-330.,1.,6.,134.,Deck(-336.));
    Batten(-83.,1.,7.,134.,Deck(-90.));
    for(int32 I=0;I<6;++I)
    {
        const double Base=-330.+I*(247./6.);
        for(double Side:{-132.,134.})Batten(Base+247./12.,Side,247./12.+.4,7.,Deck(Base));
    }
}

void FRiverSkylight::ClearFronts(const FVector& P,FMinimalViewInfo& Camera)const
{
    const double Street=FMath::SmoothStep(-63.,13.,P.Z)*(1.-FMath::SmoothStep(339.,447.,P.Z));
    if(Street<=0.)return;
    const FVector Pivot=P+FVector(0.,0.,34.);
    const FVector Ray=Camera.Location-Pivot;
    const double Span=Ray.Size();
    if(Span<45.)return;
    double Fraction=1.;
    for(const auto& Shop:Fronts)
    {
        const auto& M=Shop.Placement;
        if(FVector::DistSquared2D(P,M.GetLocation())>FMath::Square(1610.))continue;
        const FVector At=M.InverseTransformPosition(Pivot);
        const FVector Along=M.InverseTransformVector(Ray);
        if(At.X<310. || Along.X>=0. || At.X+Along.X>654. ||
            FMath::Abs(At.Y)>552.+FMath::Abs(Along.Y))continue;

        // Follow the whole boom. A test at the eye alone loses a post
        // again as soon as the eye emerges on its far side. Fade in over
        // the approach, including a sideways orbit around a lamp.
        const int32 K=Shop.Style;
        const bool Low=!Shop.bUpper && (K==2 || K==4 || K==5);
        const double Facing=FMath::SmoothStep(.0,65.,-Along.X);
        const double StandOff=FMath::SmoothStep(310.,418.,At.X);
        constexpr int32 Taps=24;
        for(int32 I=1;I<=Taps;I++)
        {
            const double T=double(I)/Taps;
            if(T-.024>=Fraction)break;
            const FVector V=At+Along*T;
            if(V.X>641. || FMath::Abs(V.Y)>546.)continue;
            // Centimetres, from the ground story of bian_shops.shop.
            // Measure the distance outside each envelope along its most
            // separated axis. The scaled placements keep their own sizes.
            auto Gap=[&](double Outer,double Y,double Half,double Bottom,double Top)
            {
                return FMath::Max3(V.X-Outer,FMath::Abs(V.Y-Y)-Half,FMath::Max(Bottom-V.Z,V.Z-Top));
            };
            double D=Gap(423.,0.,421.,20.,341.); // four posts, door returns and beam
            D=FMath::Min(D,Gap(486.,V.Y<0.?-341.8:341.8,23.,159.,289.)); // hanging lamps
            if(K==2 || K==5)D=FMath::Min(D,Gap(528.,-139.,6.,140.,285.));
            if(K==0 || K==3 || K==6)D=FMath::Min(D,Gap(540.,133.,10.,180.,285.));
            D=FMath::Min(D,Gap(Low?514.:502.,0.,443.,Low?241.:Shop.bUpper?289.:310.,361.));
            if(D>=101.)continue;
            // At walking speed this samples at 15 cm. Begin shortening
            // before the edge reaches the near plane; avoid a binary pop.
            const double Weight=1.-FMath::SmoothStep(8.,101.,D);
            const double Limit=1.-Weight*(1.-T+.024);
            Fraction=FMath::Min(Fraction,FMath::Lerp(1.,Limit,Facing*StandOff*Street));
        }
    }
    if(Fraction>.9999)return;
    // Keep the hood in frame on the last step back towards a post.
    // Slide up and to the right shoulder as the arm folds. Leave the aim
    // under player control. Blend out completely before normal street range.
    const double ArmRatio=FMath::Max(Fraction,FMath::Min(1.,51./Span));
    const double Tight=FMath::SmoothStep(0.,.21,1.-Fraction)*
        (1.-FMath::SmoothStep(38.,195.,ArmRatio*Span));
    const FVector Side=FRotator(0.,Camera.Rotation.Yaw,0.).RotateVector(FVector::YAxisVector);
    Camera.Location=Pivot+Ray*ArmRatio+(FVector(0.,0.,40.5)+Side*11.)*Tight;
    // Restore some of the lost framing without moving the aim or the
    // player. The safety margin vanishes as the lens leaves the eaves.
    const double Close=1.-FMath::SmoothStep(.42,1.,ArmRatio);
    Camera.FOV=FMath::Lerp(Camera.FOV,FMath::Max(Camera.FOV,84.f+float(Tight)*1.5f),float(Close));
}

void FRiverSkylight::Guide(const ARiverRunner& R,float Dt,FMinimalViewInfo& Camera)
{
    using namespace RiverRafter;
    const FVector P=R.GetActorLocation();
    const bool Falling=R.GetCharacterMovement()->IsFalling();
    if(bCompare)return;
    if(!Following())ClearFronts(P,Camera);
    const double Step=FMath::Min(.1,double(Dt));
    if(FVector::DistSquared(PreviousAt,P)>FMath::Square(122.))Reach=-1.;
    PreviousAt=P;
    bool bTight=false;
    for(const FTransform& Shop:Shops)
    {
        if(FVector::DistSquared2D(P,Shop.GetTranslation())>FMath::Square(875.))continue;
        const FVector Local=Shop.InverseTransformPosition(P);
        if(FMath::Abs(Local.X)>546. || FMath::Abs(Local.Y)>504.)continue;
        if(Local.Z<329.)FitShop(Shop,Local,Camera);
        else if(Local.Z<902. && Local.Z>=Deck(Local.X)-20.)
        {
            LiftShoulder(P,Camera,Reach,Step);
            bTight=true;
        }
        break;
    }
    if(!bTight)Reach=-1.;
    if(!Following())
    {
        if(!Falling || R.GetVelocity().Z>0. || P.Z<252. || P.Z>836.)return;
        const FVector Velocity=R.GetVelocity();
        const double G=FMath::Abs(R.GetCharacterMovement()->GetGravityZ());
        Active=Shops.IndexOfByPredicate([&](const FTransform& M)
        {
            return MayDrop(M.InverseTransformPosition(P),M.InverseTransformVector(Velocity),G);
        });
        if(!Following())return;
        StartYaw=Camera.Rotation.Yaw;
        StartPitch=FRotator::NormalizeAxis(Camera.Rotation.Pitch);
        StartFov=Camera.FOV;
        StartRay=Camera.Location-P;
        Age=0.;Settling=0.;LagZ=P.Z;RoofTime=0.;PredictedPitch=StartPitch;
    }
    const auto& M=Shops[Active];
    const auto At=M.InverseTransformPosition(P);
    // Never carry the shot across a teleport, a caught ledge or a room
    // change. The slate and photo modes can take control on any frame.
    if(FMath::Abs(At.X)>509. || FMath::Abs(At.Y)>437. || At.Z<38. || At.Z>848. ||
       (!Falling && At.Z>375. && Age<.2)){Leave();return;}
    Age+=Step;
    // Brushing the lower lip for a frame while sprinting is not a
    // landing. Only hand back over the roof after the feet stay planted.
    if(Falling && At.Z>298. && Age<2.5){RoofTime=0.;Settling=0.;}
    if(!Falling && At.Z>375.)RoofTime+=Step;
    if((!Falling && At.Z<=375.) || RoofTime>.112 || Age>2.5 || Settling>0.)Settling+=Step;
    if(Settling>.74){Leave();return;}

    const double Z=At.Z-Deck(At.X);
    // CharacterMovement can descend a step before switching to falling.
    // Never apply that initial depth as a jump cut in the first sample.
    const double Depth=(1.-FMath::SmoothStep(-111.,87.,Z))*FMath::SmoothStep(0.,.219,Age);
    const double In=FMath::Max(FMath::SmoothStep(0.,.513,Age),Depth);
    const double Out=FMath::SmoothStep(.094,.74,Settling);
    const FVector Yaw=FRotator(0.,Camera.Rotation.Yaw,0.).Vector();
    const FVector Right=FVector::UpVector.Cross(Yaw);
    const FVector Previous=P+StartRay.RotateAngleAxis(Camera.Rotation.Yaw-StartYaw,FVector::UpVector);
    LagZ=FMath::Lerp(LagZ,P.Z,1.-FMath::Exp(-Step*19.35));
    const double Rise=182.+54.*FMath::SmoothStep(121.,531.,LagZ);
    FVector High=P-Yaw*94.+Right*12.;
    High.Z=LagZ+Rise;
    FVector Local=M.InverseTransformPosition(FMath::Lerp(Previous,High,In));
    // Guide the eye in before the head clears the roof. Delay the pullback
    // until the lens has travelled under the horizontal ties inside.
    const double Narrow=1.-FMath::Min(FMath::SmoothStep(565.,700.,Local.Z),FMath::SmoothStep(-129.,26.,Z));
    Local=FMath::Lerp(Local,Inside(Local),Narrow*FMath::Min(1.,1.4*In));
    const auto Eye=M.TransformPosition(Local);
    const double Range=FMath::Max(31.,(P-Eye)|Yaw);
    const double Tilt=-FMath::RadiansToDegrees(FMath::Atan2(Eye.Z-P.Z-20.,Range));
    const double Desired=FMath::Lerp(StartPitch,FMath::Max(Tilt,-79.),FMath::Min(1.,In*3.3));
    PredictedPitch+=FMath::Clamp(Desired-PredictedPitch,-221.*Step,221.*Step);
    const double Free=RoofTime>.112?Out:Out*FMath::Clamp((346.-Local.Z)/25.,0.,1.);
    Camera.Location=FMath::Lerp(Eye,Camera.Location,Free);
    Camera.Rotation.Pitch=FMath::Lerp(PredictedPitch,FRotator::NormalizeAxis(Camera.Rotation.Pitch),Free);
    Camera.FOV=FMath::Lerp(FMath::Lerp(StartFov,85.f,float(In)),Camera.FOV,float(Free));
}
