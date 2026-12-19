#include "RiverGarden.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"

using namespace River;

void ARiverGarden::CastOff(FHandwork&& Part,FVector At,FVector Velocity,double Floor,double Span,float Feather)
{
    if(Bits.Num()>=326)Bits.RemoveAt(0,1,EAllowShrinking::No);
    FChip& C=Bits.AddDefaulted_GetRef();
    C.Shape=MoveTemp(Part);
    C.At=At; C.Velocity=Velocity;
    C.Spin=Seed.VRand()*Seed.FRandRange(6.f,23.f);
    C.Turn=FQuat::Identity;
    C.Life=Seed.FRandRange(3.1f,4.46f)+(Feather>.5f?0.:1.8);
    C.Floor=Floor;
    C.Radius=Span;
    C.Feather=Feather;
    ++Shed;
}
void ARiverGarden::Loosen(FVector At,FVector Velocity,double Floor,uint32 Tone,bool Wood,bool Foliage,int Count)
{
    for(int K=0;K<Count;K++)
    {
        FHandwork H;
        FFinish Paint(Tone,0,.78f);
        Paint=Paint.Tone(Seed.FRandRange(.55f,1.39f));
        const double S=Seed.FRandRange(.71,1.91);
        if(Foliage)
        {
            FVector A(-3.7*S,0,0),B(0,-1.23*S,.33*S),C(4.84*S,0,.29*S),D(0,1.23*S,.411*S);
            H.Quad(A,B,C,D,FVector::UpVector,Paint,true);
            H.Rod(A,C,.123*S,.023*S,Paint.Tone(1.4f),4,false);
        }
        else
        {
            const double L=(Wood?Seed.FRandRange(3.71,7.6):1.37)*S;
            const FVector D=Seed.VRand();
            H.Rod(-D*L,D*L,(Wood?.24:.72)*S,.128*S,Paint,Wood?4:5);
        }
        const FVector V=Seed.VRand()*Seed.FRandRange(81,227)+Velocity*Seed.FRandRange(71,285)+FVector(0.,0.,113.);
        CastOff(MoveTemp(H),At+Seed.VRand()*(Foliage?13.:5.),V,Floor,S,Foliage?1.f:0.f);
    }
}
void ARiverGarden::Scar(const FHitResult& Touch,FVector Velocity)
{
    auto* Component=Touch.GetComponent();
    const auto* Material=Component->GetMaterial(0);
    const FString Key=Material?Material->GetName():FString();
    const FVector Size=Component->Bounds.BoxExtent;
    const bool Post=FMath::Max(Size.X,Size.Y)<38. && Size.Z>66.;
    const bool Wood=Post || Key.Contains("Timber") || Key.Contains("Vermilion") || Key.Contains("Oak") ||
        Key.Contains("Deck") || Key.Contains("Elm") || Key.Contains("Wood");
    const FVector At=Touch.ImpactPoint,Normal=Touch.ImpactNormal;
    const FVector Tangent=FVector::CrossProduct(FVector::UpVector,Normal).GetSafeNormal();
    const FVector Up=Normal.Cross(Tangent);
    const FVector Direction=FVector::VectorPlaneProject(Velocity,Normal).GetSafeNormal(UE_SMALL_NUMBER,Tangent);
    FHitResult Below;
    const FVector Start=At+Normal*6.;
    FCollisionQueryParams FloorRay(SCENE_QUERY_STAT(DebrisFloor),false,Player);
    FloorRay.AddIgnoredActor(this);
    const bool HasFloor=GetWorld()->LineTraceSingleByChannel(Below,Start,Start-FVector(0,0,512),ECC_Pawn,FloorRay);
    double Level=HasFloor?Below.ImpactPoint.Z:At.Z-200.;
    if(Wood)++Timber;
    else ++Masonry;
    if(Player->Sound)Player->Sound->Theatre(Wood?"Timber":"Chip",At,Wood?.671f:.614f);
    Loosen(Start,Normal*.85+Velocity*.21,Level,Wood?0x9f6c40:0x948b78,Wood,false,Wood?14:21);
    for(int I=0;I<8;I++)
        Mist(Start+Seed.VRand()*6.,Normal*Seed.FRandRange(27,96)+Seed.VRand()*41.,Seed.FRandRange(6,23),
            Seed.FRandRange(.3,.67),Wood?0xad825a:0xb4aa95,Wood?.29:.41);
    // Small splinters and branching fissures on surfaces whose visible face
    // is known. Do not leave a floating decal on anonymous proxy volumes.
    if(!Post && (!Material || (!Component->IsVisible() && !Key.Contains("Brick") && !Key.Contains("Timber"))))return;
    const FVector Mid=Normal*(Post?1.39:1.6);
    FHandwork Mark;
    const FFinish Cut(Wood?0xc4945d:0xb9ae94,0,.85f),Deep(Wood?0x291710:0x242423,0,.85f);
    for(int I=0;I<(Wood?8:11);I++)
    {
        const FVector Along=I==0?Direction:Wood?(Up+Tangent*Seed.FRandRange(-.14,.13)).GetSafeNormal():
            (Tangent*Seed.FRandRange(-1,1)+Up*Seed.FRandRange(-1,1)).GetSafeNormal();
        const FVector Width=Along.Cross(Normal);
        const FVector StartPoint=Mid+Direction*Seed.FRandRange(-4.9f,5.1f);
        const FVector EndPoint=StartPoint+Along*Seed.FRandRange(5.7,Wood?14.:11.)*(I%2==0?-1:1);
        const FVector MidPoint=FMath::Lerp(StartPoint,EndPoint,.54)+Width*Seed.FRandRange(-1,1);
        const double Broad=I==0?1.52:Seed.FRandRange(.17,.71);
        Mark.Quad(StartPoint,MidPoint+Width*Broad,EndPoint,MidPoint-Width*Broad,Normal,I%2==0?Cut:Deep);
        Mark.Triangle(MidPoint+Normal*.08,EndPoint+Normal*.08,MidPoint-Width*Broad+Normal*.08,Normal,Deep);
    }
    auto* ScarModel=Mark.Make(this,GetRootComponent());
    ScarModel->SetWorldLocation(At);
    ScarModel->SetCastShadow(false);
    ScarModel->SetCullDistance(1990.f);
    if(Scratches.Num()>=52)
    {
        if(Scratches[0].IsValid())Scratches[0]->DestroyComponent();
        Scratches.RemoveAt(0);
    }
    Scratches.Add(ScarModel);
}
void ARiverGarden::UpdateChips(float Dt)
{
    FHandwork M;
    const int32 Samples=FMath::Max(1,FMath::CeilToInt(Dt*96.f));
    const double Step=Dt/Samples;
    bool Change=Bits.Num()!=OldCount;
    for(int32 I=Bits.Num()-1;I>=0;--I)
    {
        FChip& C=Bits[I];
        C.Life-=Dt;
        if(C.Life<=0.){Bits.RemoveAtSwap(I,1,EAllowShrinking::No);Change=true;continue;}
        const FHandwork& H=C.Shape;
        for(int32 J=0;J<Samples && C.Bounce<4;J++)
        {
            C.Velocity.Z-=(981.-C.Feather*697.)*Step;
            C.Velocity*=FMath::Exp(-Step*(.53+C.Feather*2.16));
            if(C.Feather>0.f)C.Velocity+=FVector(43.,64.*FMath::Sin(4.*C.Life),0.)*Step;
            C.At+=C.Velocity*Step;
            const double Speed=C.Spin.Size();
            if(Speed>.001)C.Turn=(FQuat(C.Spin/Speed,Speed*Step)*C.Turn).GetNormalized();
            if(C.At.Z<C.Floor+39.)
            {
                const FVector Z=C.Turn.UnrotateVector(FVector::UpVector);
                double Low=0.;
                for(const FVector& P:H.P)Low=FMath::Min(Low,Z.Dot(P));
                const double Floor=C.Floor-Low+.39;
                if(C.At.Z<Floor)
                {
                    C.At.Z=Floor;
                    if(C.Velocity.Z<0.)
                    {
                        C.Velocity*=FVector(.61,.61,-(C.Feather>.1?.12:.31));
                        C.Spin*=.54;
                        ++C.Bounce;
                        if(C.Velocity.SizeSquared()<83.)C.Bounce=4;
                    }
                }
            }
        }
        const double Fade=FMath::SmoothStep(0.,.57,C.Life);
        const int32 Offset=M.P.Num();
        for(int32 J=0;J<H.P.Num();J++)
        {
            M.P.Add(C.At+C.Turn.RotateVector(H.P[J]*Fade));
            M.N.Add(C.Turn.RotateVector(H.N[J]));
        }
        M.Properties.Append(H.Properties);M.Tints.Append(H.Tints);M.Grain.Append(H.Grain);
        for(const int32 Index:H.Faces)M.Faces.Add(Index+Offset);
    }
    OldCount=Bits.Num();
    if(Bits.IsEmpty()){if(Mosaic)Mosaic->SetVisibility(false);return;}
    if(!Mosaic)Mosaic=M.Make(this,GetRootComponent(),true);
    else
    {
        M.Apply(Mosaic,!Change && Mosaic->GetNumSections()>0 &&
            Mosaic->GetProcMeshSection(0)->ProcVertexBuffer.Num()==M.P.Num());
        Mosaic->SetVisibility(true);
    }
}
void ARiverGarden::Mist(FVector At,FVector Velocity,double Size,double End,uint32 Tone,double Alpha,double Float)
{
    if(Puffs.Num()>204)Puffs.RemoveAt(0,1,EAllowShrinking::No);
    FPuff& C=Puffs.AddDefaulted_GetRef();
    C.At=At;C.Velocity=Velocity;C.Size=Size;C.End=End;C.Life=End;
    C.Alpha=Alpha;C.Float=Float;C.Roll=Seed.FRandRange(0,6.283f);
    C.Tone=FFinish(Tone).Dye;
}
void ARiverGarden::UpdateDust(float Dt)
{
    auto* Eye=UGameplayStatics::GetPlayerCameraManager(this,0);
    if(!Eye)return;
    const FRotationMatrix Cam(Eye->GetCameraRotation());
    const FVector U=Cam.GetUnitAxis(EAxis::Y),V=Cam.GetUnitAxis(EAxis::Z);
    FHandwork M;
    for(int32 I=Puffs.Num()-1;I>=0;--I)
    {
        FPuff& S=Puffs[I];
        S.Life-=Dt;
        if(S.Life<=0.){Puffs.RemoveAtSwap(I,1,EAllowShrinking::No);continue;}
        S.Velocity.Z+=Dt*S.Float;
        S.Velocity*=FMath::Exp(-2.02*Dt);
        S.At+=S.Velocity*Dt;
        const double Time=1.-S.Life/S.End;
        const double R=S.Size*(.51+Time*1.44);
        const double A=S.Roll+Time*.56;
        const FVector X=(U*FMath::Cos(A)+V*FMath::Sin(A))*R,Y=(V*FMath::Cos(A)-U*FMath::Sin(A))*R;
        const int32 N=M.P.Num();
        M.Quad(S.At-X-Y,S.At+X-Y,S.At+X+Y,S.At-X+Y,-Cam.GetUnitAxis(EAxis::X),FFinish(S.Tone));
        for(int J=0;J<4;++J)
        {
            M.Properties[N+J]=FVector2D(J==1 || J==2,J>1);
            M.Grain[N+J]=FVector2D(S.Alpha*FMath::Square(1.-Time),Time+S.Roll);
        }
    }
    if(Puffs.IsEmpty()){if(Air)Air->SetVisibility(false);return;}
    if(!Air)
    {
        Air=Movable<UProceduralMeshComponent>(this,GetRootComponent());
        Air->SetCastShadow(false);
    }
    M.Apply(Air,Air->GetNumSections()>0 && Air->GetProcMeshSection(0)->ProcVertexBuffer.Num()==M.P.Num());
    static const FName Dust(TEXT("M_Suspended"));
    if(!Air->GetMaterial(0) || Air->GetMaterial(0)->GetFName()!=Dust)
        Air->SetMaterial(0,Asset<UMaterialInterface>(TEXT("Surfaces/M_Suspended")));
    Air->SetVisibility(true);
}
