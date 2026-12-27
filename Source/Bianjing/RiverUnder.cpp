#include "RiverDistrict.h"
#include "RiverGarden.h"
#include "RiverEaves.h"
#include "RiverSeason.h"
#include "Components/PointLightComponent.h"
#include "RiverCopse.h"
#include "EngineUtils.h"
#include "RiverMode.h"
#include "RiverFoundry.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

// Metres, then yaw/pitch/roll, scale, height in metres, draw distance,
// section and flags. The independent contact ledger is also used headless.
void URiverDistrict::ReadTable()
{
    FString Table;
    const FString File=FPaths::ProjectContentDir()/TEXT("River/Data/Quarters.txt");
    if(!FFileHelper::LoadFileToString(Table,*File))
    {
        UE_LOG(LogTemp,Error,TEXT("BIAN missing district ledger"));
        return;
    }
    int32 Boxes=0;
    TSet<FIntPoint> Buds;
    const TCHAR* Cursor=*Table;
    FString Line;
    while(FParse::Line(&Cursor,Line,false))
    {
        if(Line.IsEmpty() || Line[0]=='#')continue;
        const TCHAR* Part=*Line;
        const FString Op=FParse::Token(Part,false);
        if(GUsingNullRHI && (Op==TEXT("bay") || Op==TEXT("bud") || Op==TEXT("lamp")))continue;
        const FString Name=FParse::Token(Part,false);
        double X[13];
        bool bValid=true;
        for(double& Value:X)
        {
            TCHAR Token[44];
            if(!FParse::Token(Part,Token,UE_ARRAY_COUNT(Token),false) ||
                !LexTryParseString(Value,Token) || !FMath::IsFinite(Value)){bValid=false;break;}
        }
        if(!bValid || Name.IsEmpty())
        {
            UE_LOG(LogTemp,Error,TEXT("BIAN invalid district row %s"),*Line);
            ++Faults;
            continue;
        }
        const FVector At(X[0],X[1],X[2]),Size(X[6],X[7],X[8]);
        Inside=uint8(X[11]);
        if(Op==TEXT("bay") || Op==TEXT("bud"))
        {
            if(Op==TEXT("bud"))Buds.Add(FIntPoint(FMath::RoundToInt(At.X*100.),FMath::RoundToInt(At.Y*100.)));
            // Bit zero is still the shadow flag. Bits 1..3 gate decor
            // after the player's choice. Bit four marks paper listeners.
            // No interaction or collision
            // depends on whether an instance has finished streaming.
            const int32 Flags=int32(X[12]);
            if(Flags<0 || Flags>17 || (Flags>=16 && X[9]<=0.) || (Flags>1 && (Inside!=1 || Op!=TEXT("bay"))))
            {
                UE_LOG(LogTemp,Error,TEXT("BIAN invalid display flags %s"),*Line);
                ++Faults;
                continue;
            }
            Bay(Name,At,X[3],X[10],X[9],Size,(Flags&1)!=0,X[4],X[5],uint8((Flags>>1)&7),(Flags&16)!=0);
        }
        else if(Op==TEXT("lamp"))
        {
            const uint8 When=Name==TEXT("Returned")?6:Name==TEXT("Missing")?2:0;
            const uint8 Zone=Name==TEXT("Spill")?3:Name==TEXT("Grotto")?4:Name==TEXT("Shaft")?5:
                Name==TEXT("Basin")?6:Inside;
            Lights.Add(FPool{At*100.,FLinearColor(X[6],X[7],X[8]),float(X[10]*100.),float(X[9]),Zone,When});
        }
        else if(Op==TEXT("lid"))
        {
            // A roof remains a traversal route during distant views, chart
            // travel and asynchronous swaps. Only the small contact shell
            // stays resident. Its pitch and gaps are cut with the tile mesh.
            const FString Path=FString::Printf(TEXT("/Game/River/Kit/SM_%s.SM_%s"),*Name,*Name);
            auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path);
            if(!Mesh)
            {
                UE_LOG(LogTemp,Error,TEXT("BIAN missing roof %s"),*Name);
                ++Faults;
                continue;
            }
            auto* H=GetOwner();
            auto* Component=NewObject<UStaticMeshComponent>(H);
            H->AddInstanceComponent(Component);
            Component->SetMobility(EComponentMobility::Static);
            Component->SetStaticMesh(Mesh);
            Component->SetGenerateOverlapEvents(false);
            Component->SetCanEverAffectNavigation(false);
            Component->SetVisibility(false);
            Component->SetHiddenInGame(true);
            Component->SetCastShadow(false);
            Component->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Component->SetCollisionObjectType(ECC_WorldStatic);
            Component->SetCollisionResponseToAllChannels(ECR_Ignore);
            for(auto Channel:{ECC_Pawn,ECC_Visibility,ECC_Camera})
                Component->SetCollisionResponseToChannel(Channel,ECR_Block);
            Component->SetWalkableSlopeOverride(FWalkableSlopeOverride(WalkableSlope_Increase,63.f));
            Component->ComponentTags.Add(TEXT("BowerTile"));
            Component->SetWorldTransform(FTransform(FRotator(X[4],X[3],X[5]),At*100.,Size));
            Component->RegisterComponent();
        }
        else if(Op==TEXT("box"))
        {
            Solid(At,Size,X[3],X[4],X[12]>0.,Name==TEXT("-")?NAME_None:FName(*Name));
            ++Boxes;
        }
        else {UE_LOG(LogTemp,Error,TEXT("BIAN unknown district row %s"),*Line);++Faults;}
    }
    if(Buds.Num())
    {
        int32 Lifted=0;
        for(TActorIterator<ARiverCopse> I(GetWorld());I;++I)
        {
            auto* Group=Cast<UInstancedStaticMeshComponent>(I->GetRootComponent());
            if(!Group || Group->IsCollisionEnabled() || !Group->GetStaticMesh() ||
                Group->GetStaticMesh()->GetFName()!="SM_Thicket")continue;
            TArray<int32> Matches;
            for(int32 J=Group->GetInstanceCount()-1;J>=0;--J)
            {
                FTransform T;
                if(!Group->GetInstanceTransform(J,T,true))continue;
                const FVector X=T.GetTranslation();
                if(Buds.Contains(FIntPoint(FMath::RoundToInt(X.X),FMath::RoundToInt(X.Y))))Matches.Add(J);
            }
            if(!Matches.IsEmpty() && Group->RemoveInstances(Matches,true))Lifted+=Matches.Num();
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN planted %d of %d shoots"),Lifted,Buds.Num());
    }
    Inside=0;
    UE_LOG(LogTemp,Display,TEXT("BIAN district contacts %d"),Boxes);
}

namespace
{
bool Doorway(FVector X)
{
    return FMath::Abs(X.X+17170.)<268. && X.Y>175. && X.Y<610. && X.Z> -75. && X.Z<154.;
}
}

bool URiverDistrict::IsBelow(FVector P)
{
    if(P.Z< -2960.)return false;
    const bool Flight=P.X< -16850. && P.X> -17500. && P.Y<410. && P.Y> -2100. && P.Z> -1260.;
    const bool Turn=P.X< -17100. && P.X> -20680. && P.Y< -1350. && P.Y> -2100. && P.Z> -2395.;
    const bool Hall=P.X< -19550. && P.X> -25800. && P.Y<6900. && P.Y> -2490.;
    // Funeral workshops and the raised walk share both entrances. The
    // return path must retain the borrowed mask even at the furthest shed.
    const bool Yards=P.X< -19110. && P.X> -26360. && P.Y>6210. && P.Y<14040.;
    return Flight || Turn || Hall || Yards;
}

URiverDistrict* URiverDistrict::Near(const ARiverRunner& P)
{
    if(P.GetActorLocation().X> -16200.)return nullptr;
    auto* G=P.Garden.Get();
    return G?G->FindComponentByClass<URiverDistrict>():nullptr;
}

void URiverDistrict::Borrow(ARiverRunner& P,int32 Which)
{
    auto* Gate=Toll.Get();
    if(!Gate)return;
    if(Which==INDEX_NONE)
    {
        if(auto* Shape=Disguise.Get())Shape->DestroyComponent();
        Disguise.Reset();
        Gate->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Cover=Which;
        return;
    }
    if(!GUsingNullRHI)
    {
        auto* Body=P.GetMesh();
        static const TCHAR* Keys[]={TEXT("RushFox"),TEXT("LotusLark"),TEXT("RedDeacon")};
        UStaticMesh* M=River::Foundry::CastMesh(Keys[Which]);
        if(!M || !Body || Body->GetBoneIndex(TEXT("head"))<0)return;
        auto* Shape=Disguise.Get();
        if(!Shape)
        {
            Shape=River::Movable<UStaticMeshComponent>(&P,Body,TEXT("head"));
            Disguise=Shape;
        }
        Shape->SetStaticMesh(M);
        Shape->PrestreamTextures(4.f,true);
        Shape->SetCastShadow(false);
        const auto& Rig=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        const FTransform Inv=Rig.GetBoneAbsoluteTransform(Body->GetBoneIndex(TEXT("head"))).Inverse();
        const FTransform OnFace=River::Foundry::Fit(M,{0.,8.8,154.5},27.,90.,{.73,.98,1.});
        Shape->SetRelativeTransform(OnFace*Inv);
    }
    // A character can only open the passage after putting on a real mask.
    Cover=Which;
    Gate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    static const TCHAR* Lines[]={TEXT("借了赤狐面。出了洞口，记得还给我。"),TEXT("换上花神面。今夜，没人认得你。"),TEXT("戴上判官面。只看货，不问姓名。")};
    P.SetNote(Lines[Cover],3.f);
}

// A limited set of unshadowed lamps serves the whole neighbourhood.
// Keep a hysteresis band and ramp intensity when reassigning a light.
void URiverDistrict::Shade(float Dt)
{
    const FVector Eye=LastEye;
    const bool Well=Eye.X< -16600. && Eye.Z< -265.;
    const auto* House=Runner.IsValid()?Runner->Eaves.Get():nullptr;
    const float Wick=House?House->Fengle.Wick():1.f;
    const double BedX=Wick<1.f?(House->Fengle.Scene==FRiverFengle::EScene::Pear?10138.9:11258.5):0.;
    // ReadTable runs during pawn creation, before RiverMode places the
    // season actor. Bind lazily or dark streets stay on the day budget
    // and the skylight follows us underground.
    if(!Weather.IsValid() && Runner.IsValid())Weather=Runner->Weather.Get();
    // The north stair, main watercourse and court below the skylight
    // receive a little open sky. Blend back to the darker side passages.
    const float SkyReach=1.f-FMath::SmoothStep(1270.f,3680.f,
        float(FVector::Dist2D(Eye,FVector(-22370.,1590.,0.))));
    const float Aperture=Well?SkyReach:0.f;
    if(auto* Season=Weather.Get())
        Season->UnderStone(Well?FMath::SmoothStep(735.f,1630.f,float(-Eye.Z))*(1.f-.244f*Aperture):0.f);
    const bool Balcony=Eye.X>5880. && Eye.X<11690. && FMath::Abs(Eye.Y+13460.)<1620. &&
        Eye.Z>301. && Eye.Z<2810.;
    constexpr int32 Limit=32;
    struct FCandidate {int32 Index;double Score;float Gain;};
    // Seen across the reach, one soft pool stands in for a whole group
    // of distant lanterns. It borrows a slot from the same finite pool
    // and gives it back at daylight or as we reach the actual fittings.
    const float Dusk=Weather.IsValid()?Weather->TimeOfDay:0.f;
    FVector Forward=FVector::ZeroVector;
    if((Well || Dusk>.01f) && Runner.IsValid())
    {
        if(const auto* PC=Cast<APlayerController>(Runner->GetController()))
        {
            FVector At;
            FRotator Look;
            PC->GetPlayerViewPoint(At,Look);
            Forward=Look.Vector();
        }
    }
    TArray<FCandidate,TInlineAllocator<24>> Skyline;
    TArray<FCandidate,TInlineAllocator<128>> Picks;
    for(int32 I=0;I<Lights.Num();++I)
    {
        const FPool& L=Lights[I];
        if(L.When && !(L.When&Voyage))continue;
        if(((L.Zone==1 || L.Zone==6) && !Well) || (L.Zone==0 && Eye.Z< -1640.))continue;
        if(L.Zone==5)
        {
            if(Aperture>.013f)
            {
                // A pair of broad soft fills singles out the real stupa,
                // rather than raising exposure throughout the undercroft.
                Skyline.Add({I,-5800.+.02*FVector::Distance(Eye,L.At),Aperture*(1.f-Dusk*.68f)});
            }
            continue;
        }
        if(L.Zone==4)
        {
            if(!Well)continue;
            // These pools are broad enough to model shoulders and masks in
            // the walking lanes. Keep the ones overhead during a turn.
            const FVector Delta=L.At-Eye;
            const double D=FMath::Max(Delta.Size(),1.);
            if(D>8470.)continue;
            const double Bearing=FVector::DotProduct(Delta,Forward)/D;
            const double Target=FMath::Max(1.-FMath::SmoothStep(858.,1421.,D),
                FMath::SmoothStep(.09,.65,Bearing))*FMath::SmoothStep(0.,1920.,8470.-D);
            if(Target<.015)continue;
            const bool InUse=Flames.ContainsByPredicate([I](const FFlame& S){return S.Branch==I;});
            Skyline.Add({I,D-Bearing*961.-(InUse?401.:0.),float(Target)});
            continue;
        }
        if(L.Zone==3)
        {
            if(Well || Dusk<=.01f)continue;
            const FVector Dir=L.At-Eye;
            const double D=Dir.Size();
            if(D<=1390. || D>=14800.)continue;
            const double F=FVector::DotProduct(Dir,Forward)/D;
            if(F<.201)continue;
            const double Gain=Dusk*FMath::SmoothStep(.201,.634,F)*
                FMath::SmoothStep(1390.,3070.,D)*FMath::SmoothStep(0.,2700.,14800.-D);
            if(Gain<.015)continue;
            const bool ActiveSlot=Flames.ContainsByPredicate([I](const FFlame& S){return S.Branch==I;});
            // The tallest signals are on the far bank. A row of nearby
            // stalls should not take every pool from the tower above it.
            const double Signal=L.Radius>1200.?3690.:0.;
            Skyline.Add({I,D-F*7260.-L.Radius*2.05-Signal-(ActiveSlot?725.:0.),float(Gain)});
            continue;
        }
        const double Edge=L.Radius*1.39+2410.;
        const double D2=FVector::DistSquared(L.At,Eye);
        if(D2>Edge*Edge)continue;
        const double D=FMath::Sqrt(D2);
        const bool InUse=Flames.ContainsByPredicate([I](const FFlame& S){return S.Branch==I;});
        // The high galleries look through an open lantern well. Retain
        // its eight broad pools on the diners below while allowing the
        // neighbouring rooms to borrow the rest of the same light pool.
        const bool Through=Balcony && L.Radius>781.f && L.At.X>7770. &&
            L.At.X<10300. && FMath::Abs(L.At.Y+13460.)<481. && L.At.Z<1250.;
        // From the railing we see straight across a 14 m pool. The seven
        // newly lit flowers must not take all three lights from its far wall.
        const double Pool=L.Zone==6?2110.:L.When?918.:0.;
        // Only the booked alcove. Fade its actual lamps, with the same
        // envelope even when the pool lends a slot to another fixture.
        const bool Veiled=Wick<1.f && L.At.Z>1620. && L.At.Z<2024. &&
            L.At.Y> -11498. && L.At.Y< -10950. && FMath::Abs(L.At.X-BedX)<213.;
        Picks.Add({I,D-L.Radius*.91-(InUse?146.:0.)-(Through?2220.:0.)-Pool,
            float(FMath::SmoothStep(0.,805.,Edge-D))*(Veiled?Wick:1.f)});
    }
    // A view over the river can have fewer than ten nearby fittings.
    // Lend those spare slots to the far bank, yielding to the close ones.
    const int32 Available=FMath::Min(Skyline.Num(),FMath::Clamp(Limit-Picks.Num(),6,10));
    auto Closer=[](const FCandidate& A,const FCandidate& B){return A.Score<B.Score;};
    if(Picks.Num()>Limit-Available)
    {
        Picks.Sort(Closer);
        Picks.SetNum(Limit-Available,EAllowShrinking::No);
    }
    if(Skyline.Num()>Available)Skyline.Sort(Closer);
    for(int32 I=0;I<Available;++I)Picks.Add(Skyline[I]);
    auto Fade=[&](FFlame& Slot,float Target)
    {
        const float Old=Slot.Level;
        Slot.Level=FMath::FInterpConstantTo(Old,Target,Dt,2.8f);
        if(Slot.Level==Old)return;
        auto& L=Lights[Slot.Branch];
        auto* Point=Slot.Source.Get();
        Point->SetIntensity(L.Lumens*Slot.Level);
        if(Slot.Level<=0.f){Point->SetVisibility(false);Slot.Branch=INDEX_NONE;}
    };
    for(auto& Slot:Flames)
    {
        if(Slot.Branch<0)continue;
        const int32 J=Picks.IndexOfByPredicate([&](const FCandidate& C){return C.Index==Slot.Branch;});
        Fade(Slot,J<0?0.f:Picks[J].Gain);
        if(J>=0)Picks.RemoveAt(J,1,EAllowShrinking::No);
    }
    for(const auto& C:Picks)
    {
        if(C.Gain<=0.f)continue;
        FFlame* Slot=Flames.FindByPredicate([](const FFlame& S){return S.Branch<0;});
        if(!Slot)
        {
            if(Flames.Num()>=Limit)break;
            auto* Lamp=NewObject<UPointLightComponent>(GetOwner());
            GetOwner()->AddInstanceComponent(Lamp);
            Lamp->SetMobility(EComponentMobility::Movable);
            Lamp->SetIntensityUnits(ELightUnits::Lumens);
            Lamp->SetCastShadows(false);
            Lamp->SetIndirectLightingIntensity(0.f);
            Lamp->SetIntensity(0.f);
            Lamp->RegisterComponent();
            Slot=&Flames.AddDefaulted_GetRef();
            Slot->Source=Lamp;
        }
        auto* Lamp=Slot->Source.Get();
        const FPool& L=Lights[C.Index];
        Slot->Branch=C.Index;
        Lamp->SetWorldLocation(L.At);
        Lamp->SetLightColor(L.Color);
        Lamp->SetAttenuationRadius(L.Radius);
        const bool Broad=L.Zone>=3 && L.Zone<=5;
        Lamp->SetSourceRadius(L.Radius*(Broad?.099f:.047f));
        Lamp->SetSoftSourceRadius(L.Radius*(Broad?.169f:.092f));
        // Large cool fills over the galleries have no visible wick. Keep
        // the haze at the lanterns and take the luminous balls off the ceiling.
        const bool Loft=(L.Zone==1 && L.Radius>809.f) || L.Zone==5;
        Lamp->SetVolumetricScatteringIntensity(Loft?.066f:(Broad?.48f:.382f));
        Lamp->SetVisibility(true);
        Fade(*Slot,C.Gain);
    }
#if !UE_BUILD_SHIPPING
    static const bool Trace=FParse::Param(FCommandLine::Get(),TEXT("RiverNightTrace"));
    if(Trace && (GFrameCounter%24)==0)
    {
        int32 N=0;float Bright=0.f;FVector Where=FVector::ZeroVector;
        for(const auto& Slot:Flames)if(Slot.Branch>=0 && Lights[Slot.Branch].Zone==3)
        {
            ++N;
            if(const auto* L=Slot.Source.Get();L && L->IsVisible() && L->Intensity>Bright)
            {
                Bright=L->Intensity;
                Where=L->GetComponentLocation();
            }
        }
        UE_LOG(LogTemp,Display,TEXT("BIAN dusk %.3f skyline %d using %d hottest %.1f %s seen from %s"),Dusk,Available,N,Bright,*Where.ToCompactString(),*Eye.ToCompactString());
    }
#endif
}

FString URiverDistrict::Hint(const ARiverRunner& P)const
{
    if(Doorway(P.GetActorLocation()))
        return Cover==INDEX_NONE?TEXT("E　借面入鬼市　　无面者止步"):TEXT("E　换一张面具　　沿石阶下行");
    return {};
}

bool URiverDistrict::Trade(ARiverRunner& P)
{
    if(Doorway(P.GetActorLocation()))
    {
        Borrow(P,(Cover+1)%3);
        return true;
    }
    return false;
}

void URiverDistrict::StepIn(float Dt)
{
    auto* P=Runner.Get();
    if(!P)return;
    const FVector Here=P->GetActorLocation();
    if(Cover!=INDEX_NONE)
    {
        if(auto* M=Disguise.Get())M->SetVisibility(P->GetMesh()->IsVisible() && !P->IsHidden());
        const bool AtPassage=Here.X>=-17500. && Here.X<=-16858. && Here.Y> -2030. && Here.Y<=627. && Here.Z<310.;
        if(!AtPassage && !(Here.Z< -391. && IsBelow(Here)))
        {
            Borrow(*P,INDEX_NONE);
            P->SetNote(TEXT("借来的面具，已挂回洞口。"),2.12f);
        }
    }
    else if((Here.X< -16898. && Here.X> -17442. && Here.Y<179. && Here.Y> -2019. && Here.Z< -42.) ||
            (Here.Z< -745. && IsBelow(Here)))
    {
        // The garden wall can be reached by climbing from the other side.
        // Return an unmasked drop to the lip, without resetting the city.
        P->SetActorLocation(FVector(-17170.,507.,102.),false,nullptr,ETeleportType::TeleportPhysics);
        P->GetCharacterMovement()->StopMovementImmediately();
        P->SetNote(TEXT("鬼市只认面具。先在洞口借一张。"),2.6f);
    }
}
