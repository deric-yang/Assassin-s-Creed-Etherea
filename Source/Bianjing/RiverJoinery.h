#pragma once
#include "CoreMinimal.h"

class UProceduralMeshComponent;

// Compact geometry for multiple different surfaces in one draw. Dimensions
// are centimetres. Linear vertex colour, metallic and roughness are independent.
namespace River
{
    struct FFinish
    {
        FLinearColor Dye;
        float Metal,Rough;
        FFinish(uint32 RGB,float MetalIn=0.f,float RoughIn=.64f)
            :Dye(FLinearColor::FromSRGBColor(FColor((RGB>>16)&255,(RGB>>8)&255,RGB&255))),Metal(MetalIn),Rough(RoughIn){}
        FFinish(FLinearColor In,float M=0.f,float R=.64f):Dye(In),Metal(M),Rough(R){}
        FFinish Tone(float Scale) const
        {
            auto C=Dye*Scale;C.A=1.f;
            return {C,Metal,Rough};
        }
    };
    struct FHandwork
    {
        TArray<FVector> P,N;
        TArray<FLinearColor> Tints;
        TArray<FVector2D> Properties,Grain;
        TArray<int32> Faces;
        void Put(FVector V,FVector Normal,const FFinish& Paint);
        void Quad(FVector A,FVector B,FVector C,FVector D,FVector Side,const FFinish& Paint,bool Reverse=false);
        void Triangle(FVector A,FVector B,FVector C,FVector Side,const FFinish& Paint);
        void Box(FVector Centre,FVector Extent,const FFinish& Paint,FQuat Rot=FQuat::Identity);
        // Parallel or tapered wood, with planar end cuts. Can be used as wire.
        void Rod(FVector A,FVector B,double From,double To,const FFinish& Paint,int32 Sides=10,bool Seal=true);
        void Wire(std::initializer_list<FVector> Path,double Thick,const FFinish& Paint,int32 Sides=6);
        // Turned profile in local Z; X and Y can taper independently.
        void Turn(FVector C,std::initializer_list<FVector> Shape,const FFinish& Paint,int32 Count=16,FQuat Rot=FQuat::Identity);
        void Oval(FVector C,FVector R,const FFinish& Paint,int32 Count=10,int32 Rows=6,FQuat Rot=FQuat::Identity);
        void Hoop(FVector C,double Radius,double Tube,const FFinish& Paint,int32 Segments=20,FQuat Rot=FQuat::Identity);
        void Apply(UProceduralMeshComponent* Part,bool Update=false) const;
        UProceduralMeshComponent* Make(AActor* Actor,USceneComponent* Parent,bool Absolute=false) const;
    };
}
