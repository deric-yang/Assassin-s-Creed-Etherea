#pragma once
#include "RiverLimb.h"
#include "Engine/World.h"

namespace BianFooting
{
struct FKnuckle {float X,Y,Z;};
#include "RiverPalms.inl"

// Only the game thread reads collision. The animation worker receives two
// small depth profiles in mesh space. The last sample at a ledge is refined
// so the fingertips can turn over the edge, even at a steep roof pitch.
struct FWallReach
{
    // Submerged wrists rise past the waterline while the chest turns.
    // Keep the depth profile continuous through the entire pull.
    static constexpr int32 Count=23;
    static constexpr double Span=10.;
    static constexpr double Base=0.;
    double Gap[2][Count]{};
    double Edge[2][Count]{};
    bool bNeeded=false,bCoping=false;
    FVector Lip=FVector::ZeroVector;
    struct FSeat
    {
        FVector Point=FVector::ZeroVector;
        FVector Normal=FVector::UpVector;
        FVector Slide=FVector::ZeroVector;
        double Weight=0.,SlideWeight=0.,Retreat=0.,Resting=0.,Sweep=0.;
    } Seats[2];
    // A pitched roof may drop a full hand span across the shoulders.
    // Sample each bearing surface independently, never the far landing.
    void Coping(UWorld* Scene,const FTransform& Body,const AActor* Owner,FVector Shore,double Age)
    {
        Lip=Body.InverseTransformPosition(Shore);
        const auto Axis=Body.GetUnitAxis(EAxis::Y);
        const auto Left=Body.GetUnitAxis(EAxis::X);
        FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverBearing),false,Owner);
        for(int32 I=0;I<2;I++)
        {
            auto& S=Seats[I];S=FSeat();
            if(Age>=.794)continue;
            const FVector Q=Shore+Axis*7.2+Left*(I==0?36.7:-31.1);
            FHitResult H;
            auto Stud=[&](FHitResult& Hit,double Ahead)
            {
                const FVector Sample=Q+Axis*Ahead;
                return Scene->LineTraceSingleByChannel(Hit,Sample+FVector(0,0,44.),Sample-FVector(0,0,44.),ECC_Pawn,Params)
                    && !Hit.bStartPenetrating && Hit.ImpactNormal.Z>.72 && FMath::Abs(Hit.ImpactPoint.Z-Shore.Z)<31.;
            };
            const bool bNear=Stud(H,0.);
            FHitResult Further;
            double Across=0.;
            // A drip runs before the tiles. Rest fingers against the
            // rising pitch, rather than intersecting it past the drip.
            if(Stud(Further,15.))
            {
                if(!bNear)
                {
                    double Lo=0.,Hi=15.;
                    for(int32 Step=0;Step<4;++Step)
                    {
                        const double Half=.5*(Hi+Lo);
                        if(Stud(Further,Half))Hi=Half;else Lo=Half;
                    }
                    Stud(H,Hi);
                    Across=Hi;
                }
                else if(FVector::DotProduct(Further.ImpactNormal,Axis)<-.08 &&
                        Further.ImpactPoint.Z>H.ImpactPoint.Z+.62 &&
                        Further.ImpactPoint.Z<H.ImpactPoint.Z+11.7)H=Further;
            }
            else if(!bNear)continue;
            const double Diff=H.ImpactPoint.Z-Shore.Z;
            // The left hand arrives from below, with the fingers curled
            // toward a level stone. Draw a short arc out around its corner
            // before bearing weight. A raised rim needs a wider arc than
            // the flat of a battlement, even on the same landing.
            if(I==0 && !Across && Diff> -1.2 && H.ImpactNormal.Z>.995)
                S.Sweep=(3.35+5.75*FMath::SmoothStep(.3,4.7,Diff))*FMath::SmoothStep(.016,.073,Age)*
                    (1.-FMath::SmoothStep(.097,.165,Age));
            if(!Across && FMath::Abs(Diff)<1.2 && H.ImpactNormal.Z>.995)continue;
            S.Point=Body.InverseTransformPosition(H.ImpactPoint);
            S.Normal=Body.InverseTransformVectorNoScale(H.ImpactNormal).GetSafeNormal();
            // When the uphill hand is close to the passing shoulder,
            // give the forearm an outward path to keep its hinge open.
            const double Wide=I==0?FMath::SmoothStep(.176,.39,-S.Normal.X):0.;
            S.Slide=FVector(11.84*Wide,2.06*Wide+Across,0.);
            S.Resting=FMath::SmoothStep(.073,.121,Age)*(1.-FMath::SmoothStep(.683,.789,Age));
            S.SlideWeight=FMath::SmoothStep(.047,.18,Age);
            // The low strip of drip tile starts before the pitched face.
            // Come around its front, with the fingers still below the lip.
            const double Facing=FMath::SmoothStep(.051,.154,-S.Normal.Y);
            S.Retreat=FMath::Max(Wide*11.6,Facing*9.85)*FMath::SmoothStep(.01,.068,Age)*
                (1.-FMath::SmoothStep(.078,.164,Age));
            S.Weight=FMath::SmoothStep(Diff>0.?.009:.045,Diff>6.?.121:.166,Age)
                     *(1.-FMath::SmoothStep(I==0?.42:.35,I==0?.72:.652,Age));
        }
    }
    void Measure(UWorld* Scene,const FTransform& Body,const AActor* Owner)
    {
        bNeeded=true;
        const FVector Forward=Body.GetUnitAxis(EAxis::Y);
        FCollisionQueryParams Params(SCENE_QUERY_STAT(RiverPalm),false,Owner);
        for(int32 I=0;I<2;I++)
        {
            auto Distance=[&](double Z)
            {
                const FVector From=Body.TransformPosition(FVector(I==0?21.:-21.,0.,Z));
                FHitResult H;
                if(Scene->LineTraceSingleByChannel(H,From,From+Forward*78.,ECC_Pawn,Params) &&
                    !H.bStartPenetrating && FVector::DotProduct(Forward,H.ImpactNormal)<-.64 && H.Distance>16.)
                    return double(H.Distance);
                return 142.;
            };
            for(int32 J=0;J<Count;J++)
            {
                const double High=Base+Span*J;
                const double Right=Gap[I][J]=Distance(High);
                if(J==0)continue;
                const double Left=Gap[I][J-1];
                if(FMath::Abs(Left-Right)<5.)continue;
                double Lo=High-Span,Hi=High;
                for(int32 K=0;K<5;++K)
                {
                    const double Mid=.5*(Lo+Hi);
                    const double Value=Distance(Mid);
                    if(FMath::Abs(Value-Left)<FMath::Abs(Value-Right))Lo=Mid;
                    else Hi=Mid;
                }
                Edge[I][J]=.5*(Lo+Hi);
            }
        }
    }
    double Depth(int32 I,FVector P) const
    {
        const double T=(P.Z-Base)/Span;
        if(T<0. || T>=Count-1)return -100.;
        const int32 J=int32(T);
        const double A=Gap[I][J],B=Gap[I][J+1];
        if(FMath::Abs(A-B)<5.)return P.Y-FMath::Lerp(A,B,T-J);
        const double Rise=(P.Z-Edge[I][J+1])*(B>A?1.:-1.);
        // A rounded return for the half-open fingers. Taking the smaller
        // penetration prevents snapping at the transition to the upper face.
        return FMath::Max(P.Y-FMath::Max(A,B),FMath::Min(P.Y-FMath::Min(A,B),2.16-1.25*Rise));
    }
    template<int32 Size> void Limit(FCompactPose& Pose,int32 I,const FKnuckle (&Points)[Size]) const
    {
        FRiverLimb Arm;
        static const FName Hands[]={TEXT("hand_l"),TEXT("hand_r")};
        if(!Arm.Read(Pose,Hands[I]))return;
        const auto Hand=Arm.End.GetLocation();
        const auto& S=Seats[I];
        const double Factor=bCoping?S.Weight:0.;
        const FQuat Tilt=Factor>0.?FQuat::Slerp(FQuat::Identity,
            FQuat::FindBetweenNormals(FVector::UpVector,S.Normal),Factor).GetNormalized():FQuat::Identity;
        const FVector Slide=Factor>0.?
            S.Slide*FMath::Min(S.SlideWeight,Factor)-FVector(0.,S.Retreat,0.):FVector::ZeroVector;
        double Bed=-100.;
        const double Over=bCoping?FMath::SmoothStep(-19.,-5.5,Hand.Z-Lip.Z):0.;
        double Push=-6.,Raise=0.;
        for(const auto& P:Points)
        {
            const auto Tip=Arm.End.TransformPosition(FVector(P.X,P.Y,P.Z));
            double Press=Depth(I,Tip)+.43;
            if(Over>0.)
            {
                // Turn the corner along the top normal. On the flat the
                // authored support must remain stationary even when the
                // vertical profile jumps between two cells.
                const double Across=Tip.Y-Lip.Y;
                const double Rise=Tip.Z-Lip.Z;
                Raise=FMath::Max(Raise,(.13-Rise)*FMath::SmoothStep(-9.,-1.,Across));
            }
            if(Factor>0. || (bCoping && S.Resting>0.))
            {
                const FVector Placed=Hand+Slide+Tilt.RotateVector(Tip-Hand);
                const double Into=(.106-FVector::DotProduct(Placed-S.Point,S.Normal))/S.Normal.Z;
                Bed=FMath::Max(Bed,Into);
            }
            Push=FMath::Max(Push,Press);
        }
        Raise=Over*FMath::Min(Raise,11.2);
        // Cushion the last few cm. Outside that range the original pose
        // is untouched or the palm is exactly at its support plane.
        constexpr double Feather=4.8;
        if(Push<Feather)Push=FMath::Square(FMath::Max(0.,Push+Feather))/(4.*Feather);
        // Decouple upward clearance from the last few centimetres of
        // forward motion. A single blend for the whole hand keeps the
        // wrist continuous as successive fingers pass the lip.
        if(bCoping)Push*=1.-FMath::SmoothStep(-14.5,3.61,Hand.Z-Lip.Z);
        if(Factor>0.)
        {
            const double Bearing=FMath::SmoothStep(.121,.602,Factor);
            // Maintain the actual release trajectory above the pitched
            // surface. Before release solve for the bottom of the skin.
            const double Cushion=FMath::Max(0.,Hand.Z-Lip.Z-(I==0?4.3:5.31));
            Raise=FMath::Lerp(Raise,FMath::Clamp(Bed+Cushion,-26.,26.),Factor);
            Push*=1.-Bearing;
        }
        if(bCoping)Push+=S.Sweep;
        const double Guard=bCoping?S.Resting:0.;
        if(Guard>0. && Bed>0.)Raise=FMath::Max(Raise,FMath::Min(Bed,26.)*Guard);
        if(Push<.014 && FMath::Abs(Raise)<.014 && Factor<=0.)return;
        const FVector Goal=Hand+Slide+FVector(0.,-FMath::Min(Push,22.),Raise);
        const double WristLimit=43.+Factor*22.;
        Arm.MovePalm(Pose,Goal,Tilt,WristLimit);
        if(Guard<=0. || Bed<-.62)return;
        // Wrist swing can be limited by the forearm after solving. Check
        // the new orientation once, allowing flexion only within its limit.
        FRiverLimb Solved;
        if(!Solved.Read(Pose,Hands[I]))return;
        double Residual=0.;
        for(const auto& P:Points)
        {
            const auto Tip=Solved.End.TransformPosition(FVector(P.X,P.Y,P.Z));
            Residual=FMath::Max(Residual,.106-FVector::DotProduct(Tip-S.Point,S.Normal));
        }
        if(Residual>.018)
        {
            const double Clearance=Guard*FMath::Min(Residual/S.Normal.Z,4.71);
            Solved.MovePalm(Pose,Solved.End.GetLocation()+FVector(0.,0.,Clearance),FQuat::Identity,WristLimit);
        }
    }
    void Apply(FCompactPose& Pose) const
    {
        if(!bNeeded)return;
        Limit(Pose,0,PalmL);
        Limit(Pose,1,PalmR);
    }
};
}
