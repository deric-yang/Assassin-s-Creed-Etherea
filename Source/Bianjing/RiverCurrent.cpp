#include "RiverCurrent.h"
#include "RiverBend.h"
#include "RiverMode.h"
#include "RiverTraverse.h"
#include "RiverTraffic.h"
#include "RiverCrowd.h"
#include "RiverSeason.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RHI.h"

URiverCurrent::URiverCurrent()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostUpdateWork;
}
void URiverCurrent::Bind(UMaterialInstanceDynamic* Sheet)
{
    if(!IsValid(Sheet))return;
    Bound.AddUnique(Sheet);
    if(Atlas)Sheet->SetTextureParameterValue(TEXT("WashField"),Atlas);
    if(Wicks)
    {
        Sheet->SetTextureParameterValue(TEXT("WickTable"),Wicks);
        Sheet->SetScalarParameterValue(TEXT("WickReady"),1.f);
    }
}
void URiverCurrent::Open()
{
    Rider=CastChecked<ARiverRunner>(GetOwner());
    Prev.SetNumZeroed(CellCount);Now.SetNumZeroed(CellCount);Air.SetNumZeroed(CellCount);
    Next.SetNumZeroed(CellCount);AirNext.SetNumZeroed(CellCount);
    Leak.SetNumUninitialized(CellCount);Wet.SetNumZeroed(CellCount);
    for(int Y=0;Y<NY;++Y)for(int X=0;X<NX;++X)
    {
        const int Edge=FMath::Min(FMath::Min(X,NX-1-X),FMath::Min(Y,NY-1-Y));
        const float T=1.f-FMath::SmoothStep(0.f,11.f,float(Edge));
        Leak[X+Y*NX]=1.f-.157f*T*T;
    }
    bReady=true;
    if(GUsingNullRHI)return;
    TArray<FColor> Blank;
    Blank.Init(FColor(128,128,128,0),CellCount);
    Atlas=UTexture2D::CreateTransient(NX,NY,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<uint8*>(Blank.GetData()),CellCount*sizeof(FColor)));
    if(!Atlas)return;
    Atlas->SRGB=false;Atlas->NeverStream=true;
    Atlas->Filter=TF_Bilinear;
    Atlas->AddressX=TA_Clamp;Atlas->AddressY=TA_Clamp;
    Atlas->UpdateResource();
    for(const auto& M:Bound)M->SetTextureParameterValue(TEXT("WashField"),Atlas);
    // Assign one shared instance per material so there is no tile boundary
    // or per-tile upload. No other mesh in the scene inherits this binding.
    TMap<UMaterialInterface*,UMaterialInstanceDynamic*> Shared;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Part=It->GetStaticMeshComponent();
        UStaticMesh* Mesh=Part?Part->GetStaticMesh():nullptr;
        if(!Mesh || (Mesh->GetFName()!="SM_Reach" && Mesh->GetFName()!="SM_MillLeat" && Mesh->GetFName()!="SM_ForkRun" && Mesh->GetFName()!="SM_BowWater"))continue;
        for(int I=0;I<Part->GetNumMaterials();++I)
        {
            auto* Source=Part->GetMaterial(I);
            if(!Source)continue;
            auto*& M=Shared.FindOrAdd(Source);
            if(!M){M=UMaterialInstanceDynamic::Create(Source,this);Bind(M);}
            Part->SetMaterial(I,M);
            Part->SetBoundsScale(1.11f);
            ++Surfaces;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("BIAN current %d panels in %d channels"),Surfaces,Shared.Num());
}
void URiverCurrent::SetFrame()
{
    // Frame.xy is the centre of the sampled rectangle, not a cell centre.
    const FLinearColor Rect((Centre.X-.5f)*Pitch,(Centre.Y-.5f)*Pitch,bActive?1.f:0.f,0.f);
    for(const auto& M:Bound)if(IsValid(M))M->SetVectorParameterValue(TEXT("WashFrame"),Rect);
    bShifted=false;
}
void URiverCurrent::Track(FVector Position)
{
    const bool AtFork=Position.Y>11300. && Position.Y<17900. && Position.X>925.;
    const double Bank=AtFork?Position.X-759.:River::Bend::Here(Position.Y)?
        FMath::Clamp(Position.X,-842.,842.):FMath::Min(0.,Position.X+925.);
    const FIntPoint Want(FMath::RoundToInt(Bank/(Pitch*4))*4,
                         FMath::RoundToInt(Position.Y/(Pitch*8))*8);
    if(Want==Centre && bActive)return;
    ++Reframes;
    const FIntPoint Offset=Want-Centre;
    // Scroll the previous and current state by exactly the same whole cells.
    // Sub-texel scrolling would add diffusion every time the camera moved.
    const int I0=FMath::Max(0,-Offset.X),I1=FMath::Min(NX,NX-Offset.X);
    const int J0=FMath::Max(0,-Offset.Y),J1=FMath::Min(NY,NY-Offset.Y);
    auto Translate=[&](TArray<float>& A)
    {
        FMemory::Memzero(Next.GetData(),CellCount*sizeof(float));
        if(bActive && I1>I0)
            for(int Y=J0;Y<J1;++Y)
                FMemory::Memcpy(&Next[Y*NX+I0],&A[(Y+Offset.Y)*NX+I0+Offset.X],(I1-I0)*sizeof(float));
        Swap(Next,A);
    };
    Translate(Prev);Translate(Now);Translate(Air);
    Centre=Want;
    Cells=0;
    for(int Y=0;Y<NY;++Y)for(int X=0;X<NX;++X)
    {
        const int K=X+Y*NX;
        const int XPos=(Centre.X+X-NX/2)*Pitch;
        const int R=(Centre.Y+Y-NY/2)*Pitch;
        const bool OpenWater=X && Y && X!=NX-1 && Y!=NY-1 &&
            URiverTraverse::InWater(FVector(XPos,R,URiverTraverse::Surface));
        Wet[K]=uint8(OpenWater);
        if(!OpenWater)Air[K]=Prev[K]=Now[K]=0;
        else ++Cells;
    }
    bActive=true;
    bShifted=true;
}
void URiverCurrent::Disturb(const FVector& At,float Energy,FVector Direction,bool bPlunge)
{
    if(Q.Num()>=103 || Energy<=.03f || At.ContainsNaN())return;
    Q.Add({At,Direction.GetClampedToMaxSize(741.),FMath::Min(Energy,1.84f),bPlunge});
}
void URiverCurrent::Push(FVector At,float Radius,float HeightSpeed,float Amount)
{
    const float SX=float(At.X/Pitch-Centre.X+NX/2),SY=float(At.Y/Pitch-Centre.Y+NY/2);
    const float Width=FMath::Max(Radius/Pitch,.77f),Span=Width*2.81f;
    if(SX<-Span || SX>NX+Span || SY<-Span || SY>NY+Span)return;
    const int I0=FMath::Max(1,FMath::FloorToInt(SX-Span)),I1=FMath::Min(NX-2,FMath::CeilToInt(SX+Span));
    const int J0=FMath::Max(1,FMath::FloorToInt(SY-Span)),J1=FMath::Min(NY-2,FMath::CeilToInt(SY+Span));
    const float Inv=1.f/(Width*Width);
    // An impact depresses the centre and lifts a ring. The integral of
    // (1-r²)exp(-r²) on the plane is zero, avoiding a pumped-up waterline.
    const float Stroke=HeightSpeed*float(Quantum);
    for(int Y=J0;Y<=J1;++Y)for(int X=I0;X<=I1;++X)
    {
        const int K=X+Y*NX;
        if(!Wet[K])continue;
        const float U=(FMath::Square(X-SX)+FMath::Square(Y-SY))*Inv;
        if(U>7.898f)continue;
        const float D=FMath::Exp(-U);
        Prev[K]-=Stroke*(1.f-U)*D;
        Air[K]=FMath::Min(1.f,Air[K]+Amount*D*(1.f+U*.66f));
    }
}
void URiverCurrent::Hulls(FVector At)
{
    if(Boats)
    {
        for(const auto& B:Boats->Fleet)
        {
            if(!B.Hull || B.BowDrive<.04f || FMath::Abs(At.Y-B.Location.Y)>2741.)continue;
            const auto Fwd=B.Hull->GetForwardVector().GetSafeNormal2D();
            const auto Side=FVector::UpVector.Cross(Fwd);
            const auto Bow=B.Location+Fwd*(B.bFerry?398.:481.)*B.Scale;
            const auto Stern=B.Location-Fwd*(B.bFerry?369.:462.)*B.Scale;
            const float Speed=FMath::Min(1.624f,B.BowDrive*.554f);
            for(double D:{-1.,1.})
            {
                const auto R=Side*D*B.Scale;
                Push(Bow+R*88.,46.f*B.Scale,5.11f*Speed,.024f*Speed);
                Push(Bow-Fwd*64.+R*123.,39.f*B.Scale,-3.42f*Speed,.009f*Speed);
                Push(Stern+R*119.,41.f*B.Scale,2.13f*Speed,.042f*Speed);
            }
            ++BoatPairs;
        }
    }
    if(Rider->Mode==ERunnerMove::Swim && Rider->Traverse)
    {
        const auto Heading=Rider->GetActorForwardVector().GetSafeNormal2D();
        const float Power=FMath::SmoothStep(3.f,241.f,Rider->Traverse->SwimSpeed);
        Push(At+Heading*34.,31.f,3.47f*Power,.034f*Power);
        Push(At-Heading*36.,27.f,-2.17f*Power,.029f*Power);
        ++Swimmer;
    }
}
void URiverCurrent::Integrate()
{
    // Damped free-surface wave equation. dt*c/dx = 0.28 (2.016 m/s).
    // A dry neighbour reflects the wave. The outer ten rows are absorbing.
    // Weak diffusion of velocity removes lattice-scale ringing.
    ++Steps;
    const float* H=Now.GetData();
    const float* Before=Prev.GetData();
    for(int K=0;K<CellCount;++K)
    {
        if(!Wet[K]){Next[K]=AirNext[K]=0.f;continue;}
        const float H0=H[K],V=H0-Before[K];
        const float S=Wet[K-NX],N=Wet[K+NX],W=Wet[K-1],E=Wet[K+1];
        const float Here=S+N+W+E;
        const float Lap=S*H[K-NX]+N*H[K+NX]+W*H[K-1]+E*H[K+1]-H0*Here;
        const float OldLap=S*Before[K-NX]+N*Before[K+NX]+W*Before[K-1]+E*Before[K+1]-Before[K]*Here;
        const float D=Leak[K];
        const float Speed=.983f*V+.0784f*Lap+.039f*(Lap-OldLap)-.00082f*H0;
        const float New=(H0+Speed*D)*D;
        const float Height=FMath::Clamp(New,-19.98f,19.98f);
        if(Height!=New)++Saturated;
        Next[K]=Height;
        Crest=FMath::Max(Crest,FMath::Abs(Height));
        const float Curl=FMath::Max(0.f,FMath::Abs(Lap)-3.6f);
        const float Froth=.9656f*Air[K]+.0134f*Air[K-NX]+.0031f*(Air[K+1]+Air[K-1]);
        AirNext[K]=D*FMath::Min(1.f,Froth+.018f*Curl);
        PeakFoam=FMath::Max(PeakFoam,AirNext[K]);
    }
    Swap(Prev,Now);Swap(Now,Next);Swap(Air,AirNext);
}
float URiverCurrent::HeightAt(FVector Where) const
{
    if(!bActive)return 0.f;
    const float U=float(Where.X/Pitch-Centre.X+NX/2),V=float(Where.Y/Pitch-Centre.Y+NY/2);
    if(U<=1.f || V<=1.f || U>=NX-2 || V>=NY-2)return 0.f;
    const int I=(int)U,J=(int)V,K=I+NX*J;
    return FMath::BiLerp(Now[K],Now[K+1],Now[K+NX],Now[K+NX+1],U-I,V-J);
}
void URiverCurrent::Publish()
{
    if(!Atlas || !Atlas->GetResource())return;
    FColor* Pixels=static_cast<FColor*>(FMemory::Malloc(CellCount*sizeof(FColor)));
    auto Scale=[](float X){return uint8(FMath::Clamp(FMath::RoundToInt(X)+128,1,255));};
    for(int K=0;K<CellCount;++K)
    {
        if(!Wet[K]){Pixels[K]=FColor(128,128,128,0);continue;}
        const float X=(Now[K+1]-Now[K-1])*(1.f/(2.f*Pitch));
        const float Y=(Now[K+NX]-Now[K-NX])*(1.f/(2.f*Pitch));
        PeakRoll=FMath::Max(PeakRoll,FMath::Max(FMath::Abs(X),FMath::Abs(Y)));
        Pixels[K]=FColor(Scale(Now[K]*6.35f),Scale(X*189.f),Scale(Y*189.f),uint8(Air[K]*255.f));
    }
    static const FUpdateTextureRegion2D Region(0,0,0,0,NX,NY);
    Atlas->UpdateTextureRegions(0,1,&Region,NX*sizeof(FColor),sizeof(FColor),reinterpret_cast<uint8*>(Pixels),
        [](uint8* P,const FUpdateTextureRegion2D*){FMemory::Free(P);});
    ++Uploads;
    if(bShifted)SetFrame();
}
// A second, much smaller, local table carries two mobile heights. Keep it
// separate from the 60 Hz wave solution so it can sleep in daylight. The
// two channels are lantern cups at the waterline and silk at cabin height.
void URiverCurrent::FloatLight(float Dt)
{
    if(!Boats || !Rider->Weather || Rider->Weather->TimeOfDay<.001f)
    {
        GlowAge=1.f;
        return;
    }
    GlowAge+=Dt;
    if(!bShifted && GlowAge<.042f)return;
    GlowAge=0.f;
    constexpr int32 W=192,H=224;
    constexpr float Span=24.f;
    if(!Wicks)
    {
        Wicks=UTexture2D::CreateTransient(W,H,PF_R8G8);
        if(!Wicks)return;
        Wicks->SRGB=false;
        Wicks->NeverStream=true;Wicks->Filter=TF_Bilinear;
        Wicks->AddressX=TA_Clamp;Wicks->AddressY=TA_Clamp;
        Wicks->UpdateResource();
        for(auto& M:Bound)if(IsValid(M))
        {
            M->SetTextureParameterValue(TEXT("WickTable"),Wicks);
            M->SetScalarParameterValue(TEXT("WickReady"),1.f);
        }
    }
    auto* Field=static_cast<uint8*>(FMemory::Malloc(W*H*2));
    FMemory::Memzero(Field,W*H*2);
    const double A=(Centre.X-.5)*Pitch,B=(Centre.Y-.5)*Pitch;
    int32 Counts[2]={};
    auto Pool=[&](const FVector& Place,int32 Channel,float Energy)
    {
        const float U=float((Place.X-A)/Span)+.5f*(W-1);
        const float V=float((Place.Y-B)/Span)+.5f*(H-1);
        if(U<=-4.f || U>=W+4.f || V<=-4.f || V>=H+4.f)return;
        const int32 L=FMath::RoundToInt(U),P=FMath::RoundToInt(V);
        const int32 N=Channel?4:3;
        ++Counts[Channel];
        for(int32 J=FMath::Max(0,P-N);J<=FMath::Min(H-1,P+N);++J)
            for(int32 I=FMath::Max(0,L-N);I<=FMath::Min(W-1,L+N);++I)
            {
                const float D=FMath::Square(I-U)+FMath::Square(J-V);
                const float Radial=1.f/(1.f+D*(Channel?.43f:.94f));
                const int32 Level=FMath::RoundToInt(Energy*Radial*Radial);
                auto& Sample=Field[(J*W+I)*2+Channel];
                Sample=uint8(FMath::Min(255,int32(Sample)+Level));
            }
    };
    for(const auto& L:Boats->Lights)
    {
        if(L.Size<.015f || !IsValid(L.Cup) || !L.Cup->IsVisible())continue;
        Pool(L.Cup->GetComponentLocation(),0,247.f*L.Size);
    }
    // Lamp centres in SM_Ferry and SM_Barge local space. The other small
    // craft are kept with their own anchor. Never stamp an empty hull.
    static const FName Ferry(TEXT("SM_Ferry")),Freight(TEXT("SM_Barge"));
    static const FName Rush(TEXT("SM_WickerBoat")),Dory(TEXT("SM_FishingDory"));
    for(auto& Boat:Boats->Fleet)
    {
        if(!IsValid(Boat.Hull) || !Boat.Hull->IsVisible() || !Boat.Hull->GetStaticMesh())continue;
        const auto Key=Boat.Hull->GetStaticMesh()->GetFName();
        const auto& T=Boat.Hull->GetComponentTransform();
        if(Key==Ferry || Key==Freight)
        {
            for(double Side:{-88.,88.})
                Pool(T.TransformPosition(Key==Ferry?FVector(62.,Side,162.):FVector(-17.,Side,134.)),1,241.f);
        }
        else if(Key==Rush || Key==Dory)
            Pool(T.TransformPosition(Key==Rush?FVector(69.,38.,102.):FVector(-246.,8.,103.)),1,172.f);
    }
    static const FUpdateTextureRegion2D Region(0,0,0,0,W,H);
    Wicks->UpdateTextureRegions(0,1,&Region,2*W,2,Field,
        [](uint8* P,const FUpdateTextureRegion2D*){FMemory::Free(P);});
    static const bool bWickTrace=FParse::Param(FCommandLine::Get(),TEXT("RiverWickTrace"));
    if(bWickTrace && ((GlowTests++ % 23)==0 || bShifted))
        UE_LOG(LogTemp,Display,TEXT("BIAN reflected cups %d cabins %d at %.2f %.2f"),Counts[0],Counts[1],A,B);
}

void URiverCurrent::TickComponent(float Dt,ELevelTick TickType,FActorComponentTickFunction* Fn)
{
    Super::TickComponent(Dt,TickType,Fn);
    if(!bReady)Open();
    if(!Rider)return;
    if(!bVessels && Rider->Crowd && Rider->Crowd->Traffic)
    {
        Boats=Rider->Crowd->Traffic;
        if(!GUsingNullRHI)for(auto& B:Boats->Fleet)Bind(B.Stream);
        bVessels=true;
    }
    const auto At=Rider->GetActorLocation();
    const bool bNear=FMath::Abs(At.X)<3620. || (At.X<-1200. && At.X>-7020. && At.Y>527. && At.Y<5666.) ||
        (At.X>1200. && At.X<9820. && At.Y>11300. && At.Y<17900.);
    static const bool bObserve=FParse::Param(FCommandLine::Get(),TEXT("RiverFlux"));
    if(!bNear || (GUsingNullRHI && !bObserve && Rider->Mode!=ERunnerMove::Swim && Q.IsEmpty()))
    {
        if(bActive)
        {
            bActive=false;
            Remaining=0.;SetFrame();
            Sheets.Reset();Beads.Reset();Afloat(0.f);
        }
        Q.Reset();return;
    }
    Track(At);
    if(!GUsingNullRHI)FloatLight(Dt);
    Remaining+=FMath::Min(.10f,Dt);
    UploadAge+=Dt;
    while(Remaining>=Quantum)
    {
        for(const auto& E:Q)Launch(E);
        Q.Reset();
        Hulls(At);
        Integrate();
        Time+=Quantum;
        Remaining-=Quantum;
    }
    if(!GUsingNullRHI && (bShifted || UploadAge>=Quantum-.00001))
    {
        Publish();UploadAge=0.;
    }
    Afloat(FMath::Min(.077f,Dt));
}
