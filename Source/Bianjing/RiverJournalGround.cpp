#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/FileHelper.h"

void ARiverProbe::JournalGround()
{
    const auto& H=*P->Eaves;
    const auto& J=H.Journal;
    FCollisionQueryParams Test(SCENE_QUERY_STAT(VisitRoom),false,P);
    Test.AddIgnoredActor(&H);
    struct FStop
    {
        FString Key;
        FVector At;
        double Angle,Gap;
        bool bPerson;
    };
    TArray<FStop> Stops;
    for(const auto& T:J.Tales)
        for(const auto& S:T.Spots)
            Stops.Add({T.Key+TEXT("_")+S.Key,S.Value.Stand,S.Value.Facing,S.Value.Distance,true});
    for(const auto& S:J.Caches)
    {
        auto& B=H.Sites[S.Site];
        Stops.Add({B.Tag,B.Mark,B.Face,FVector::Dist2D(S.Origin,B.Mark),false});
    }
    const auto& Trader=H.Sites[J.Vendor];
    Stops.Add({Trader.Tag,Trader.Mark,Trader.Face,148.,true});
    const double Radius=P->GetCapsuleComponent()->GetScaledCapsuleRadius();
    auto Ground=[&](FVector Point,double R,double Height,double Tolerance)
    {
        const FVector Up(0.,0.,1.);
        FHitResult Hit;
        if(!GetWorld()->LineTraceSingleByChannel(Hit,Point+Up*63.,Point-Up*52.,ECC_Pawn,Test))return false;
        if(FMath::Abs(Point.Z-Hit.ImpactPoint.Z)>Tolerance || Hit.ImpactNormal.Z<.91)return false;
        // Keep a little air over the deck. The full-sized player still
        // approaches and uses every cache in a separate encounter test.
        const auto Pill=FCollisionShape::MakeCapsule(float(R),float(Height*.5));
        return !GetWorld()->OverlapBlockingTestByChannel(Hit.ImpactPoint+Up*(Height*.5+3.),FQuat::Identity,ECC_Pawn,Pill,Test);
    };
    auto Check=[&](const FStop& S,FVector Point,double Angle)->int
    {
        const auto F=FRotator(0.,Angle,0.);
        const auto Front=F.Vector();
        const auto Right=F.RotateVector(FVector(0.,1.,0.));
        const auto Stop=Point+Front*S.Gap;
        const auto Behind=Point-Front*48.;
        if(!Ground(Point,Radius,173.,6.))return 1;
        if(!Ground(Behind,Radius,173.,12.))return 2;
        if(!Ground(Stop,S.bPerson?27.:19.,S.bPerson?179.:66.,6.))return 3;
        if(!S.bPerson)for(double Side:{-1.,1.})
            if(!Ground(Stop+Right*(Side*18.),8.,43.,6.))return 4;
        auto Near=[&](const FVector& V)
        {
            return FMath::Abs(V.Z-Point.Z)<70. && FVector::Dist2D(V,Point)<161.;
        };
        for(int I=0;I<J.OriginalSites;I++)if(Near(H.Sites[I].Mark))return 5;
        for(const auto& B:Stops)if(B.Key!=S.Key && Near(B.At))return 6;
        const auto Eye=Point+Front*15.+Right*65.+FVector(0.,0.,S.bPerson?158.:103.);
        const auto Look=Stop+FVector(0.,0.,S.bPerson?141.:34.);
        if(GetWorld()->LineTraceTestByChannel(Eye,Look,ECC_Pawn,Test) ||
            GetWorld()->LineTraceTestByChannel(Eye,Point+FVector(.0,.0,121.),ECC_Pawn,Test))return 7;
        return 0;
    };
    // A public trace is the end of an approach, never a standing point
    // on the object itself. Check every present and future neighbour.
    int32 NReading=0;
    for(const auto& T:J.Tales)
    {
        const auto& S=H.Sites[T.Trace.Index];
        const auto Front=FRotator(0.,S.Face,0.).Vector();
        bool Broken=!Ground(S.Mark,Radius,173.,6.) || !Ground(S.Mark-Front*47.,Radius,173.,9.);
        auto Near=[&](FVector At)
        {
            return FMath::Abs(S.Mark.Z-At.Z)<70. && FVector::Dist2D(S.Mark,At)<161.;
        };
        for(int I=0;I<J.OriginalSites;++I)Broken|=Near(H.Sites[I].Mark);
        for(const auto& Other:Stops)Broken|=Near(Other.At);
        if(Broken)Trait(*(TEXT("bad_")+T.Trace.Body));
        else ++NReading;
    }
    Peak(TEXT("reading_rooms"),NReading);
    // A failed placement yields nearby alternatives but never moves
    // anything automatically. Read the actual result in the game afterwards.
    FString Report(TEXT("point,error,x,y,z,yaw,option_x,option_y,option_yaw,distance\n"));
    int Count=0;
    Stops.Sort([](const auto& A,const auto& B){return A.Key<B.Key;});
    for(auto& S:Stops)
    {
        const int Why=Check(S,S.At,S.Angle);
        FVector Better=S.At;
        double Facing=S.Angle;
        double Cost=1.e12;
        if(Why)
        {
            ++Count;
            for(int K=0;K<=12;K++)for(int X=-K;X<=K;X++)for(int Y=-K;Y<=K;Y++)
            {
                if(FMath::Max(FMath::Abs(X),FMath::Abs(Y))!=K)continue;
                const auto Trial=S.At+FVector(X*39.,Y*39.,0.);
                for(double Shift:{.0,90.,-90.,180.})
                {
                    const double Price=FVector::Dist2D(S.At,Trial)+FMath::Abs(Shift)*.78;
                    if(Price>=Cost || Check(S,Trial,S.Angle+Shift))continue;
                    Cost=Price;Better=Trial;Facing=S.Angle+Shift;
                }
            }
            Trait(*(TEXT("bad_")+S.Key),Why);
        }
        Report+=FString::Printf(TEXT("%s,%d,%.2f,%.2f,%.3f,%.0f,%.2f,%.2f,%.0f,%.2f\n"),*S.Key,Why,S.At.X*.01,
            S.At.Y*.01,S.At.Z*.01,S.Angle,Better.X*.01,Better.Y*.01,Facing,FVector::Dist2D(Better,S.At)*.01);
        S.At=Better;
    }
    FFileHelper::SaveStringToFile(Report,*(RootFolder/TEXT("Landings.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    Peak(TEXT("inspected_places"),Stops.Num());Peak(TEXT("invalid_places"),Count);
    Finish(!Count && NReading==J.Tales.Num(),TEXT("Standing room, approach, partner, play camera and proximity at every story mark"));
}
