#include "RiverLights.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/CameraTypes.h"
#include "GameFramework/Controller.h"

FVector FWharfLamp::Position(double At) const
{
    const double Age=Started<0?0.:(HeldAge>=0.?HeldAge:FMath::Max(At-Started,0.));
    const double Lift=FMath::SmoothStep(1.606,1.974,Age);
    const double Send=FMath::Clamp((Age-1.734)/.406,0.,1.);
    // Ease the forward velocity from the throw to a drift. Delay the fall until
    // the aftmost part clears the edge of the tray. Units below are centimetres.
    const double Out=FMath::Clamp((Age-2.14)/.576,0.,1.);
    const double Sink=FMath::SmoothStep(2.328,2.716,Age);
    const double T=FMath::Max(Age-2.716,0.);
    const double Ripple=T*1.71+Foot.X*.03;
    FVector P=Foot+Toward*(46.+24.3*Send*Send+32.7*Out*(2.-Out)+
                       252.*(1.-FMath::Exp(-.155*T))+6.11*FMath::Sin(.94*T));
    P.Y+=259.*(1.-FMath::Exp(-.095*T))+11.*FMath::Sin(.391*T);
    P.Z=FMath::Lerp(Foot.Z+18.4+12.1*Lift,-182.1+1.67*FMath::Sin(Ripple),Sink);
    return P;
}

ARiverLights::ARiverLights()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("LowWater")));
}
void ARiverLights::BeginPlay()
{
    Super::BeginPlay();
    Rig();
    StringGate();
    const TSharedPtr<FJsonObject> Design=River::Read(TEXT("RiverPath"));
    const TArray<TSharedPtr<FJsonValue>>* Values=nullptr;
    if(!Design || !Design->TryGetArrayField(TEXT("steps"),Values))return;
    for(const auto& Raw:*Values)
    {
        auto& Row=Raw->AsArray();
        if(Row.Num()!=4)continue;
        FWharfLamp L;
        L.Foot=FVector(Row[0]->AsNumber(),Row[1]->AsNumber(),Row[2]->AsNumber());
        L.Place=L.Foot.X<0.?(L.Foot.Y>0.?TEXT("桑树阶"):TEXT("染坊阶")):
            (L.Foot.Y>0.?TEXT("粮仓阶"):TEXT("油行阶"));
        L.Toward=L.Foot.X<0?FVector::ForwardVector:-FVector::ForwardVector;
        const bool Silk=L.Foot.Y>0. && L.Foot.X<0.;
        const bool Grain=L.Foot.Y>0. && L.Foot.X>0.;
        const bool Oil=L.Foot.Y<0. && L.Foot.X>0.;
        L.Pattern=Silk?TEXT("ThreadLotus"):Grain?TEXT("GoldenSheaf"):Oil?TEXT("OilCoronet"):TEXT("WoadBoat");
        L.Lamp=River::Item(this,RootComponent,L.Pattern);
        if(!L.Lamp)continue;
        L.Lamp->SetWorldLocation(L.Position(0));
        L.Lamp->SetWorldRotation(L.Toward.Rotation());
        L.Glow=NewObject<UPointLightComponent>(this);
        AddInstanceComponent(L.Glow);
        L.Glow->SetupAttachment(L.Lamp);
        L.Glow->SetMobility(EComponentMobility::Movable);
        L.Glow->SetCastShadows(false);
        L.Glow->SetRelativeLocation(FVector(0,0,47));
        L.Glow->SetIntensityUnits(ELightUnits::Lumens);
        L.Glow->SetAttenuationRadius(196);
        L.Glow->SetLightColor(Silk?FLinearColor(1.f,.273f,.176f):Grain?FLinearColor(1.f,.532f,.184f):
            Oil?FLinearColor(1,.35f,.074f):FLinearColor(.36f,.896f,1.f));
        L.Glow->SetIntensity(16);
        L.Glow->RegisterComponent();
        L.Ring=River::Item(this,RootComponent,TEXT("LampRipple"));
        if(L.Ring)
        {
            L.Ring->SetVisibility(false);
            L.Ring->SetCastShadow(false);
            L.Ring->SetAffectDistanceFieldLighting(false);
            L.Ring->SetVisibleInRayTracing(false);
            L.Ring->SetBoundsScale(1.2f);
            L.Wave=L.Ring->CreateDynamicMaterialInstance(0);
        }
        Landings.Add(MoveTemp(L));
    }
    Wings.Install(*this);
}

int32 ARiverLights::Nearest(const ARiverRunner& Runner) const
{
    const FVector At=Runner.GetActorLocation()-FVector(0,0,92.15);
    for(int32 I=0;I<Landings.Num();++I)
    {
        const FWharfLamp& L=Landings[I];
        const FVector Gap=At-L.Foot;
        if(Gap.Size2D()<82 && FMath::Abs(Gap.Z)<25 && (L.Started<0 || (L.bLaunched && Wings.bReady)))return I;
    }
    return INDEX_NONE;
}

FString ARiverLights::Hint(const ARiverRunner& Runner) const
{
    const int32 I=Nearest(Runner);
    if(Landings.IsValidIndex(I) && Landings[I].bLaunched)return TEXT("E　再观鹤过汴水");
    if(!Landings.IsValidIndex(I))return FString();
    return (Wings.Plays?TEXT("E　放河灯　·　放后可选再观"):TEXT("E　放河灯　·　")+Landings[I].Place);
}

bool ARiverLights::TryLaunch(ARiverRunner& Runner)
{
    const int32 I=Nearest(Runner);
    if(!Landings.IsValidIndex(I) || Active!=INDEX_NONE)return false;
    Active=I;
    FWharfLamp& L=Landings[I];
    Facing=Runner.GetActorRotation();
    if(Runner.Crowd)Runner.Crowd->ClearHearing(.286f);
    bRepeat=L.bLaunched;
    Runner.BeginMove(ERunnerMove::Offer,bRepeat?.47f+Wings.Span+.15f:5.97f,L.Foot+FVector(0,0,92.15));
    Runner.NoteTime=0;
    if(bRepeat)return true;
    L.Started=Clock;
    L.HeldAge=0.;
    L.bLifted=false;
    L.bContact=false;
    UE_LOG(LogTemp,Display,TEXT("BIAN lamp %d prepare %s"),I,*L.Place);
    return true;
}

void ARiverLights::Animate(ARiverRunner& Runner)
{
    if(!Landings.IsValidIndex(Active))return;
    FWharfLamp& L=Landings[Active];
    if(!bRepeat)L.HeldAge=Runner.MoveTime;
    const double K=FMath::SmoothStep(0.,.468,double(Runner.MoveTime));
    Runner.SetActorLocationAndRotation(FMath::Lerp(Runner.Origin,Runner.Destination,K),
        FQuat::Slerp(Facing.Quaternion(),L.Toward.Rotation().Quaternion(),K),true);
    // The first offering invites the cranes. From then on an unlit wharf
    // always returns control after the release. Only a second E on a lit
    // stair can take the camera again, even if the birds are still flying.
    if((bRepeat || (L.bLaunched && Wings.Plays==0)) && Wings.bReady &&
       !Wings.bWatching && Runner.MoveTime>=(bRepeat?.47f:Wings.Start))
        Wings.Begin(Runner,Clock);
    if(bRepeat)return;
    if (Runner.MoveTime>2.15f && !L.bLaunched)
    {
        ++Count;
        if(!Wings.Plays && Wings.bReady)Runner.MoveDuration=Wings.Start+Wings.Span+.15f;
        L.bLaunched=true;
        UE_LOG(LogTemp,Display,TEXT("BIAN lamp %d afloat %d of %d"),Active,Count,Landings.Num());
    }
    if(Runner.MoveTime>1.63f && !L.bLifted)
    {
        if(Runner.Sound)Runner.Sound->Cue("Tinder");
        L.bLifted=true;
    }
    if(Runner.MoveTime>2.716f && !L.bContact)
    {
        if(Runner.Sound)Runner.Sound->Cue("Float");
        L.bContact=true;
    }
    if(Runner.MoveTime>3.66f && Runner.Controller)
        Runner.Controller->SetControlRotation(FRotator(-14.,L.Toward.Rotation().Yaw,0.));
}
void ARiverLights::Stop(ARiverRunner& Runner)
{
    if(!Landings.IsValidIndex(Active))return;
    FWharfLamp& L=Landings[Active];
    const bool Seen=Wings.bWatching;
    Wings.Leave(Runner);
    bRepeat=false;
    L.HeldAge=-1.;
    if(!L.bLaunched){L.Started=-1;L.Lamp->SetWorldLocationAndRotation(L.Position(Clock),L.Toward.Rotation());}
    else if(!Seen && Wings.Plays)
        Runner.SetNote(FString::Printf(TEXT("河灯入水　%d／%d　　按 E 再观，或径自离开"),Count,Landings.Num()),3.3f);
    else Runner.SetNote(Count==Landings.Num()?TEXT("四盏河灯皆已入水"):FString::Printf(TEXT("%s　　河灯入水　%d／%d"),*L.Place,Count,Landings.Num()),2.3f);
    Active=INDEX_NONE;
}
void ARiverLights::Tick(float Dt)
{
    Super::Tick(Dt);
    Clock+=Dt;
    Wings.Advance(Clock);
    Sway();
    BrushLamps(Dt);
    Shadows.Update(Dt);
    for(FWharfLamp& L:Landings)
    {
        const double Age=L.Started<0?0.:Clock-L.Started;
        const double Life=Age-2.716;
        if(L.Ring && L.Wave)
        {
            if(Life>=0. && Life<2.05)
            {
                if(!L.Ring->IsVisible())
                {
                    FVector Q=L.Foot+L.Toward*103.;
                    Q.Z=-185.;
                    L.Ring->SetWorldLocation(Q);
                    L.Ring->SetVisibility(true);
                }
                L.Wave->SetScalarParameterValue(TEXT("Life"),float(Life));
            }
            else if(L.Ring->IsVisible()) L.Ring->SetVisibility(false);
        }
        const double InWater=FMath::SmoothStep(2.402,2.836,Age);
        const double Wind=Clock*2.03+L.Foot.X*.0311;
        const float Flame=1.71f*FMath::Sin(Wind*3.58)+2.87f*FMath::Sin(Wind*7.8);
        const float Ignite=FMath::SmoothStep(1.,1.86,Age);
        const float Drift=FMath::SmoothStep(2.15f,3.031f,float(Age));
        L.Glow->SetIntensity((16+Ignite*13+Drift*45+.77f*Flame)*(L.Pattern=="ThreadLotus"?.67f:1.f));
        if(L.Started>=0)
        {
            const double Yaw=L.Toward.Rotation().Yaw+InWater*42.*FMath::Sin(Age*.31);
            L.Lamp->SetWorldLocationAndRotation(L.Position(Clock)+L.Current.Offset,
                FRotator(InWater*2.416*FMath::Sin(Wind),Yaw,InWater*4.01*FMath::Cos(Wind*.77))+L.Current.Lean(Yaw));
        }
    }
}
void ARiverLights::Frame(const ARiverRunner& Runner,FMinimalViewInfo& View) const
{
    if(!Landings.IsValidIndex(Active))return;
    if(Watching()){Wings.Camera(View);return;}
    if(bRepeat)return;
    const FWharfLamp& L=Landings[Active];
    const float T=Runner.MoveTime;
    const double W=FMath::SmoothStep(0.f,.942f,T)*(1.-FMath::SmoothStep(4.342f,5.933f,T));
    const double Glide=FMath::SmoothStep(.133f,5.782f,T);
    const FVector Right=FVector::CrossProduct(FVector::UpVector,L.Toward);
    FVector Eye=L.Foot+FVector(0,0,181.+76.*Glide)+L.Toward*(165.-108.*Glide);
    Eye+=Right*(259.-79.*Glide);
    const FVector Aim=FMath::Lerp(L.Foot+L.Toward*31.+FVector(0,0,67.), L.Position(Clock)+FVector(0,0,48.), Glide*.809);
    // Clear the lashings as the camera swings over the coping on either bank.
    View.Location=FMath::Lerp(View.Location,Eye,W)+FVector::UpVector*(224.*W*(1.-W));
    View.Rotation=FQuat::Slerp(View.Rotation.Quaternion(),(Aim-Eye).Rotation().Quaternion(),W).Rotator();
    View.FOV=FMath::Lerp(View.FOV,64.f,float(W));
}

void ARiverLights::StringGate()
{
    const auto Design=River::Read(TEXT("GateLamps"));
    const TArray<TSharedPtr<FJsonValue>>* Pins=nullptr;
    if(!Design || !Design->TryGetArrayField(TEXT("pins"),Pins))return;
    for(const auto& Item:*Pins)
    {
        const auto& Pin=Item->AsArray();
        if(Pin.Num()!=6)continue;
        FGateLamp L;
        L.Frame=River::Item(this,RootComponent,Pin[0]->AsString());
        if(!L.Frame)continue;
        L.Pivot=FVector(Pin[1]->AsNumber(),Pin[2]->AsNumber(),Pin[3]->AsNumber());
        L.Length=Pin[4]->AsNumber();L.Radius=Pin[5]->AsNumber();
        L.Seed=.0238*L.Pivot.Y+.014*L.Pivot.X+.72*Gate.Num();
        L.Frame->SetWorldLocation(L.Pivot);
        L.Frame->SetCullDistance(18400.f);
        Gate.Add(L);
    }
}

void ARiverLights::BrushLamps(float Dt)
{
    const auto* Runner=Shadows.Customer.Get();
    if(!Runner)return;
    const FVector Visitor=Runner->GetActorLocation();
    const double Step=FMath::Min(.1,double(Dt));
    for(auto& L:Gate)
    {
        const FVector R=L.Pivot-Visitor;
        if(R.SizeSquared()>FMath::Square(10700.))continue;
        const double Breeze=.022*FMath::Sin(Clock*1.26+L.Seed)+.016*FMath::Sin(Clock*1.94+.37*L.Seed);
        const auto Advance=FMath::Max(1,FMath::CeilToInt(Step*90.));
        // Pin the rigid brass hook to the cantilever. Gravity acts about
        // that hook. The shoulder moves the silk out of its arc on contact.
        for(int32 I=0;I<Advance;++I)
        {
            const double H=Step/Advance;
            L.Velocity+=H*((980./L.Length)*FMath::Sin(Breeze-L.Angle)-1.04*L.Velocity);
            L.Angle+=H*L.Velocity;
        }
        const double Span=L.Radius+39.;
        const FVector Axis=FVector(R.X,R.Y,R.Z-L.Length);
        const double DZ=FMath::Max(0.,FMath::Abs(Axis.Z)-72.);
        const double Gap=FMath::Sqrt(Axis.X*Axis.X+Axis.Y*Axis.Y+DZ*DZ);
        if(Gap<Span+21.)
        {
            const bool Initial=!L.Hand;
            if(Initial)
            {
                ++LanternTouches;
                L.Hand=FMath::Abs(R.Y)<3.?FMath::Sign(R.Y+4.):FMath::Sign(R.Y);
            }
            const double Lift=FMath::Sqrt(FMath::Max(0.,Span*Span-Axis.X*Axis.X-DZ*DZ));
            const double Point=FMath::Max(0.,Lift-L.Hand*R.Y);
            const double Contact=FMath::Asin(FMath::Min(Point/L.Length,.867));
            if(L.Angle*L.Hand<Contact)
            {
                // The player can materialise by the hook on a level load.
                // Enforce the first constraint without a frame of overlap.
                L.Angle=L.Hand*(Initial?Contact:FMath::Min(Contact,L.Angle*L.Hand+5.9*Step));
                L.Velocity=L.Hand*FMath::Clamp(L.Hand*L.Velocity,0.,1.2);
            }
            MaximumSwing=FMath::Max(MaximumSwing,FMath::Abs(L.Angle));
        }
        else L.Hand=0.;
        const FQuat Tilt(FVector::ForwardVector,L.Angle);
        const FVector Moon=R+Tilt.RotateVector(FVector(0.,0.,-L.Length));
        const double Remain=(Moon-FVector(0.,0.,FMath::Clamp(Moon.Z,-66.,70.))).Size()-L.Radius;
        NearestLight=FMath::Min(NearestLight,Remain);
        L.Frame->SetWorldRotation(Tilt);
    }
}
