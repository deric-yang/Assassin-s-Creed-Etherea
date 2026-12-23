#include "RiverLeaves.h"
#include "RiverEaves.h"
#include "RiverContact.h"
#include "RiverAssets.h"
#include "ProceduralMeshComponent.h"

namespace
{
    FVector HandShape(FRiverContact& Hand,const FString& Role,int32 K,FQuat& Align)
    {
#include "RiverReaderPads.inl"
        return FRiverContact::BowlPad(K);
    }

    // One strip runs from the stitched fold to the outside edge. Its arc
    // length stays the same even when the reader has lifted just one corner.
    struct FQuire
    {
        TArray<FVector> Points,Normals;
        TArray<FVector2D> Ink;
        TArray<int32> Triangles;
        bool Build=false;
        static constexpr int32 Columns=22,Rows=8;
        void Sheet(double Turn,int32 Tile,bool Back,bool Loose)
        {
            const int32 Start=Points.Num();
            const double Side=Back?-1.:1.;
            const double Flex=FMath::Sin(Turn*UE_DOUBLE_PI);
            for(int32 J=0;J<=Rows;++J)
            {
                const double V=J/double(Rows);
                FVector Pen(0.,(V-.5)*19.93,Loose?.948:.848);
                auto Angle=[&](double S)
                {
                    // Bend toward the thumb first. A second bend catches
                    // up from the spine just before the leaf settles.
                    return .12+Turn*(UE_DOUBLE_PI-.24)+Flex*
                        (.393*(.5-S)+.189*(.56-V)+.237*FMath::Sin((S-Turn*1.97)*UE_DOUBLE_PI));
                };
                for(int32 I=0;I<=Columns;++I)
                {
                    const double S=I/double(Columns);
                    if(I)
                    {
                        const double A=Angle((I-.5)/Columns);
                        Pen+=FVector(FMath::Cos(A),0.,FMath::Sin(A))*(15.874/Columns);
                    }
                    const double A=Angle(S);
                    const FVector Out(-FMath::Sin(A),0.,FMath::Cos(A));
                    Points.Add(Pen+Out*(Side*.016));
                    Normals.Add(Out*Side);
                    // +X is the reader's left. Reversing both the ink and
                    // winding lets the writing be read from either side.
                    const double U=FMath::Clamp(.5+(.5-S)*1.337*Side,.006,.994);
                    Ink.Emplace((Tile%4+U)*.25,(Tile/4+.994-.988*V)*.25);
                    if(I>0 && J>0 && Build)
                    {
                        const int32 C=Points.Num()-1,D=C-Columns-1,B=C-1,A0=D-1;
                        if(Back)Triangles.Append({A0,C,B,A0,D,C});
                        else Triangles.Append({A0,B,C,A0,C,D});
                    }
                }
            }
            if(Loose && Turn>0. && Turn<1.)
                for(int32 I=Start;I<Points.Num();++I)
                {
                    const int32 X=(I-Start)%(Columns+1),Y=(I-Start)/(Columns+1);
                    const FVector Along=Points[X==Columns?I:I+1]-Points[X==0?I:I-1];
                    const FVector Up=Points[Y==Rows?I:I+Columns+1]-Points[Y==0?I:I-Columns-1];
                    Normals[I]=Along.Cross(Up).GetSafeNormal()*Side;
                }
        }
    };
}

void River::Reading::Support(FRiverContact& Hand,const FString& Role,int32 K,FVector Hinge,FQuat Book,double Touch,double Lift)
{
    // Approach the corner from below, then pivot the tangent plane about
    // the outer seam. Only after the palm is outside can it slide up.
    const double D=K?-1.:1.;
    const FQuat Tilt(FVector::RightVector,-D*.12);
    const double Roll=Touch*(UE_DOUBLE_HALF_PI-.12);
    const FQuat Face=Book*FQuat(FVector::RightVector,-D*(.12+Roll));
    const FVector In=Face.RotateVector(FVector::UpVector);
    const double Edge=8.15;
    const FVector Corner=FVector(D*8.,0.,.07)+Tilt.RotateVector(FVector(D*Edge,-.73-2.97*Touch,-.13));
    const FVector Pin=Hinge+Book.RotateVector(Corner+FVector(0.,0.,Lift*2.09))+
        Face.RotateVector(FVector(-D*7.68*(1.-Touch),0.,0.))-In*.036;
    FQuat Align=FQuat::Identity;
    const FVector Pad=HandShape(Hand,Role,K,Align);
    const FQuat Direction=Face*FRotationMatrix::MakeFromXZ(FVector(-.379+.248*Touch,D,0.),-FVector::UpVector).ToQuat()*Align;
    const auto Hull=Hand.ContactHull;
    const FVector Wrist=Pin-Direction.RotateVector(Pad);
    const double Low=1.-FMath::SmoothStep(48.,138.,Wrist.Z);
    Hand.Lead(Wrist,FVector(D*(.59-.29*Low),-.30-.72*Low,-1.+.49*Low),Direction,1.f,true,Pad);
    Hand.PaperNormal=In;Hand.ContactHull=Hull;
}

void River::Reading::Show(FVisitor& N,int32 Page,double Turn)
{
    if(!N.Leaf)
    {
        N.Leaf=River::Movable<UProceduralMeshComponent>(N.Body->GetOwner(),N.Tool);
        N.Leaf->SetLightingChannels(true,false,true);
        N.Leaf->SetCastShadow(false);
        N.Leaf->SetMaterial(0,River::Asset<UMaterialInterface>(TEXT("Surfaces/M_StudySheets")));
    }
    if(!N.Leaf->IsVisible())N.Leaf->SetVisibility(true);
    if(N.OpenLeaf==Page && N.Fold==Turn)return;
    const bool Monk=N.Job==TEXT("Sutra");
    auto Tile=[=](int32 I){return Monk?13+(2*Page+I)%3:(2*Page+I)%13;};
    FQuire Q;
    Q.Build=N.OpenLeaf==INDEX_NONE;
    N.OpenLeaf=Page;N.Fold=Turn;
    Q.Sheet(1.,Tile(0),true,false);
    Q.Sheet(0.,Tile(3),false,false);
    Q.Sheet(Turn,Tile(1),false,true);
    Q.Sheet(Turn,Tile(2),true,true);
    const TArray<FVector2D> Empty;
    const TArray<FProcMeshTangent> Basis;
    const TArray<FLinearColor> Dyes;
    if(Q.Build)
        N.Leaf->CreateMeshSection_LinearColor(0,Q.Points,Q.Triangles,Q.Normals,Q.Ink,Empty,Empty,Empty,Dyes,Basis,false,false);
    else
        N.Leaf->UpdateMeshSection_LinearColor(0,Q.Points,Q.Normals,Q.Ink,Empty,Empty,Empty,Dyes,Basis,false);
}
