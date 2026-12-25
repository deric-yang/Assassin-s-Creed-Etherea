#include "RiverGarden.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverWard.h"
#include "RiverSound.h"
#include "Components/BoxComponent.h"

using namespace River;

void ARiverGarden::StockRampart()
{
    const auto List=Read(TEXT("Bailey"));
    if(!List)return;
    for(const auto& Record:List->GetArrayField(TEXT("stores")))
    {
        const auto& R=Record->AsObject();
        auto* Rack=Item(this,GetRootComponent(),R->GetStringField(TEXT("key")));
        if(!Rack)continue;
        auto Vector=[&](const TCHAR* Name)
        {
            const auto& V=R->GetArrayField(Name);
            return FVector(V[0]->AsNumber(),V[1]->AsNumber(),V[2]->AsNumber())*100.;
        };
        const auto At=Vector(TEXT("at"));
        const FVector Shape=Vector(TEXT("shape"));
        const FRotator Aim(0.,R->GetNumberField(TEXT("yaw")),0.);
        Rack->SetWorldLocationAndRotation(At,Aim);
        Rack->SetCullDistance(8726.f);
        UBoxComponent* Box=Movable<UBoxComponent>(this,Rack);
        Box->SetBoxExtent(FVector(Shape.X,Shape.Y,Shape.Z*.5));
        Box->SetRelativeLocation(FVector(0,0,Shape.Z*.5));
        Box->SetCollisionObjectType(ECC_WorldDynamic);
        Box->SetCollisionResponseToAllChannels(ECR_Ignore);
        Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Box->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
        Box->CanCharacterStepUpOn=ECB_No;
        Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        auto& T=Targets.AddDefaulted_GetRef();
        T.Base=At;
        T.Width=Shape.Y;
        T.Size=Shape.X;
        T.Height=Shape.Z;
        T.Kind=EWork::Arsenal;
        T.Tone=int32(R->GetNumberField(TEXT("kind")));
        T.Rack=Rack;
        T.Hull=Box;
        ++Stores;
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN rampart stores %d"),Stores);
}

bool ARiverGarden::StoreCut(const FTarget& T,const FVector& From,const FVector& To,FVector& Touch)
{
    // Clip the current blade interval against the three box slabs. The
    // stands face +/-X and have a shallow depth relative to their width.
    const FVector Half(T.Size+2.1,T.Width+2.1,T.Height*.5+1.8);
    const FVector A=From-T.Base-FVector(0,0,T.Height*.5);
    const FVector D=To-From;
    double Lo=0.,Hi=1.;
    for(int J=0;J<3;++J)
    {
        if(FMath::Abs(D[J])<1.e-6)
        {
            if(FMath::Abs(A[J])>Half[J])return false;
            continue;
        }
        const double B=(-Half[J]-A[J])/D[J],C=(Half[J]-A[J])/D[J];
        Lo=FMath::Max(Lo,FMath::Min(B,C));
        Hi=FMath::Min(Hi,FMath::Max(B,C));
        if(Lo>Hi)return false;
    }
    Touch=From+Lo*D;
    return true;
}

void ARiverGarden::ScatterStore(FTarget& T,FVector At,FVector Kick)
{
    if(T.Rack.IsValid())T.Rack->SetVisibility(false,true);
    ++LostStores;
    if(Player->Sound)
    {
        Player->Sound->Theatre("Timber",At,.94f);
        Player->Sound->Theatre(T.Tone==1?"Handles":"Brace",At,.49f);
    }
    const auto Side=T.Base.X<5750.?1.:-1.;
    const FVector Burst=Kick*117.+FVector(Side*83.,0.,114.);
    const double Floor=T.Base.Z;
    Loosen(At,Burst.GetSafeNormal(),Floor,0x935D3B,true,false,19);
    for(int I=0;I<9;++I)
        Mist(At+Seed.VRand()*23.,Burst*.451+Seed.VRand()*72.,Seed.FRandRange(8.f,19.f),
             Seed.FRandRange(.23f,.77f),0xBB9268,.26f);
    // Real fletching, a sprung bow, metal sockets and lengths of the
    // painted cradle survive the first splinter burst, then settle.
    const FFinish Elm(0x945E32,0.f,.72f),Iron(0x656460,.81f,.47f),Feather(0xDDD0AC,0.f,.82f);
    const FFinish Red(0x822E23,.07f,.62f),Brass(0xB79858,.75f,.36f);
    const int Pieces=T.Tone==1?21:T.Tone==2?8:13;
    for(int I=0;I<Pieces;++I)
    {
        FHandwork H;
        const double Size=Seed.FRandRange(14.f,27.f);
        FVector Start=T.Base+FVector(.0,Seed.FRandRange(-T.Width*.83,T.Width*.83),
            Seed.FRandRange(.29*T.Height,.88*T.Height));
        if(I<4)
        {
            H.Box(FVector::ZeroVector,{Size,3.08,4.16},I%2?Elm:Red);
            H.Box({Size-4.,0.,0.},{2.1,3.38,4.36},Brass);
        }
        else if(T.Tone==2 && I==4)
        {
            H.Wire({{-31.,0.,4.},{-21.,0.,.4},{.0,0.,-3.8},{21.,0.,.4},{31.,0.,4.}},2.195,Iron);
            H.Rod({-31.,0.,4.},{31.,0.,4.},.36,.36,Feather,4);
        }
        else if(T.Tone==1 || T.Tone==2)
        {
            H.Rod({-Size,0.,0.},{Size,0.,0.},.77,.71,Elm,5);
            H.Rod({Size,0.,0.},{Size+5.,0.,0.},1.73,.08,Iron,4);
            H.Box({3.-Size,0.,0.},{4.9,.51,2.06},Feather);
        }
        else
        {
            H.Rod({-Size,0.,0.},{Size,0.,0.},2.22,2.18,Elm,7);
            H.Rod({Size-6.,0.,0.},{Size,0.,0.},2.86,2.79,Brass,7);
            if(T.Tone==3)
                H.Rod({Size-13.,0.,0.},{Size+3.,0.,0.},4.28,4.23,Red,7);
            else
                H.Rod({Size,0.,0.},{Size+8.,0.,0.},4.71,.1,Iron,4);
        }
        CastOff(MoveTemp(H),Start,Burst+Seed.VRand()*103.,Floor,4.04,0.f);
    }
    if(Player->Ward.IsValid())Player->Ward->Alarm(T.Base);
}
