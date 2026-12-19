#include "RiverJoinery.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

using namespace River;
void FHandwork::Put(FVector V,FVector Normal,const FFinish& Paint)
{
    P.Add(V);
    N.Add(Normal);
    Tints.Add(Paint.Dye);
    Properties.Emplace(Paint.Metal,Paint.Rough);
    Grain.Emplace((V.X+V.Y*.39+V.Z*.125)*.0291,(V.Z*.97-V.Y*.71+V.X*.057)*.062);
}
void FHandwork::Quad(FVector A,FVector B,FVector C,FVector D,FVector Side,const FFinish& Paint,bool Reverse)
{
    const FVector Normal=(C-A).Cross(B-D).GetSafeNormal(UE_SMALL_NUMBER,Side.GetSafeNormal());
    if(Normal.IsNearlyZero())return;
    const bool Flip=Normal.Dot(Side)<0.;
    const int32 I=P.Num();
    const FVector Out=Flip?-Normal:Normal;
    Put(A,Out,Paint);Put(B,Out,Paint);Put(C,Out,Paint);Put(D,Out,Paint);
    if(Flip)Faces.Append({I,I+2,I+1,I,I+3,I+2});
    else Faces.Append({I,I+1,I+2,I,I+2,I+3});
    if(Reverse)Quad(A,B,C,D,-Out,Paint,false);
}
void FHandwork::Triangle(FVector A,FVector B,FVector C,FVector Side,const FFinish& Paint)
{
    const FVector Normal=(C-A).Cross(B-A).GetSafeNormal();
    if(Normal.IsNearlyZero())return;
    const bool Flip=Normal.Dot(Side)<0.;
    const int32 I=P.Num();
    const FVector Out=Flip?-Normal:Normal;
    Put(A,Out,Paint);Put(B,Out,Paint);Put(C,Out,Paint);
    if(Flip)Faces.Append({I,I+2,I+1});
    else Faces.Append({I,I+1,I+2});
}
void FHandwork::Box(FVector Centre,FVector Extent,const FFinish& Paint,FQuat Rot)
{
    const FVector Axis[3]={Rot.GetAxisX()*Extent.X,Rot.GetAxisY()*Extent.Y,Rot.GetAxisZ()*Extent.Z};
    for(int J=0;J<3;++J)for(double Sign:{-1.,1.})
    {
        FVector A=Axis[J]*Sign,U=Axis[(J+1)%3],V=Axis[(J+2)%3],C=Centre+A;
        Quad(C-U-V,C+U-V,C+U+V,C-U+V,A,Paint);
    }
}
void FHandwork::Rod(FVector A,FVector B,double From,double To,const FFinish& Paint,int32 Sides,bool Seal)
{
    const FVector Z=(B-A).GetSafeNormal();
    if(Z.IsNearlyZero())return;
    FVector X,Y;
    Z.FindBestAxisVectors(X,Y);
    FVector E=X;
    for(int J=1;J<=Sides;++J)
    {
        const double T=2.*UE_DOUBLE_PI*J/Sides;
        const FVector F=X*FMath::Cos(T)+Y*FMath::Sin(T);
        const FVector H=A+E*From,K=A+F*From,L=B+F*To,M=B+E*To;
        if(From<.0001)Triangle(H,L,M,E+F,Paint);
        else if(To<.0001)Triangle(H,K,L,E+F,Paint);
        else Quad(H,K,L,M,E+F,Paint);
        if(Seal)
        {
            if(From>.0001)Triangle(A,K,H,-Z,Paint);
            if(To>.0001)Triangle(B,M,L,Z,Paint);
        }
        E=F;
    }
}
void FHandwork::Wire(std::initializer_list<FVector> Path,double Thick,const FFinish& Paint,int32 Sides)
{
    for(auto I=Path.begin();I!=Path.end() && I+1!=Path.end();++I)Rod(*I,*(I+1),Thick,Thick,Paint,Sides);
}
void FHandwork::Turn(FVector C,std::initializer_list<FVector> Shape,const FFinish& Paint,int32 Count,FQuat Rot)
{
    for(auto Start=Shape.begin();Start!=Shape.end() && Start+1!=Shape.end();++Start)
    {
        const FVector A=*Start,B=*(Start+1);
        auto Point=[&](FVector R,double T)
        {
            return C+Rot.RotateVector({R.X*FMath::Cos(T),R.Y*FMath::Sin(T),R.Z});
        };
        FVector L=Point(A,0.),U=Point(B,0.);
        for(int I=1;I<=Count;I++)
        {
            const double T=2.*UE_DOUBLE_PI*I/Count;
            const FVector K=Point(A,T),M=Point(B,T);
            const FVector Side=Rot.RotateVector({(B.Z-A.Z)*FMath::Cos(T),(B.Z-A.Z)*FMath::Sin(T),(A.X-B.X+A.Y-B.Y)*.5});
            if(A.X<.0001)Triangle(L,M,U,Side,Paint);
            else if(B.X<.0001)Triangle(L,K,M,Side,Paint);
            else Quad(L,K,M,U,Side,Paint);
            L=K;U=M;
        }
    }
}
void FHandwork::Oval(FVector C,FVector R,const FFinish& Paint,int32 Count,int32 Rows,FQuat Rot)
{
    auto At=[&](int X,int Y)
    {
        const double Theta=2.*UE_DOUBLE_PI*X/Count,Phi=UE_DOUBLE_PI*(double(Y)/Rows-.5);
        return C+Rot.RotateVector(R*FVector(FMath::Cos(Phi)*FMath::Cos(Theta),FMath::Cos(Phi)*FMath::Sin(Theta),FMath::Sin(Phi)));
    };
    for(int X=0;X<Count;X++)for(int Y=0;Y<Rows;++Y)
    {
        FVector A=At(X,Y),B=At(X+1,Y),D=At(X,Y+1),E=At(X+1,Y+1);
        const FVector Normal=(A+B+D+E)*.25-C;
        if(Y==0)Triangle(A,D,E,Normal,Paint);
        else if(Y==Rows-1)Triangle(A,B,E,Normal,Paint);
        else Quad(A,B,E,D,Normal,Paint);
    }
}
void FHandwork::Hoop(FVector C,double Radius,double Tube,const FFinish& Paint,int32 Segments,FQuat Rot)
{
    auto At=[&](int I,double T)
    {
        const double A=2.*UE_DOUBLE_PI*I/Segments;
        return C+Rot.RotateVector({FMath::Cos(A)*(Radius+Tube*FMath::Cos(T)),FMath::Sin(A)*(Radius+Tube*FMath::Cos(T)),Tube*FMath::Sin(T)});
    };
    for(int I=0;I<Segments;I++)
    {
        const FVector A=At(I,0.)-Rot.RotateVector({Tube*FMath::Cos(2.*UE_DOUBLE_PI*I/Segments),Tube*FMath::Sin(2.*UE_DOUBLE_PI*I/Segments),0.});
        for(int S=0;S<7;++S)
        {
            double T=2.*UE_DOUBLE_PI*S/7.,U=T+2.*UE_DOUBLE_PI/7.;
            Quad(At(I,T),At(I+1,T),At(I+1,U),At(I,U),(At(I,T)+At(I,U))*.5-A,Paint);
        }
    }
}
void FHandwork::Apply(UProceduralMeshComponent* Part,bool Update) const
{
    if(!Part)return;
    const TArray<FVector2D> Empty;
    const TArray<FProcMeshTangent> Basis;
    if(Update)Part->UpdateMeshSection_LinearColor(0,P,N,Properties,Grain,Empty,Empty,Tints,Basis,false);
    else
    {
        Part->CreateMeshSection_LinearColor(0,P,Faces,N,Properties,Grain,Empty,Empty,Tints,Basis,false,false);
        Part->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_Handwork")));
    }
}
UProceduralMeshComponent* FHandwork::Make(AActor* Actor,USceneComponent* Parent,bool Absolute) const
{
    auto* Mesh=River::Movable<UProceduralMeshComponent>(Actor,Parent);
    if(Absolute)Mesh->SetAbsolute(true,true,true);
    Apply(Mesh);
    Mesh->SetCastShadow(true);
    return Mesh;
}
