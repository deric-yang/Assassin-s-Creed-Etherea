#include "RiverRobe.h"
#include "RiverMode.h"
#include "RiverJoinery.h"
#include "Components/SkeletalMeshComponent.h"

namespace
{
    // Built around the arm in the same unrotated rest frame used by the
    // dangling sleeve scraps. All heights in centimetres, measured at the seam.
    void Shoulder(River::FHandwork& W,int Swatch,int Side)
    {
        using River::FFinish;
        const bool Straw=Swatch==1, Cloud=Swatch==2, Double=Swatch==3;
        const FFinish Cloth(Straw?0x5C734A:Cloud?0xD8C9AE:Double?0x542B46:0xA33B27,.018f,.713f);
        const FFinish Selvedge(Straw?0xBE9C63:Cloud?0x293944:Double?0x1F1827:0xE2AF6D,.212f,.594f);
        const FFinish Button(Cloud?0xD0D2DB:0xD6AA61,.617f,.336f);
        const FFinish Ground(0x22222D,.241f,.418f);
        const double Sign=Side==0?1.:-1.;
        FRandomStream Seed(12403+Side);
        auto Seam=[&](double U,double V,double Offset)
        {
            const double T=-1.62+2.901*U-.234*V;
            const double R=8.42+V*2.38+1.386*FMath::Sin(V*UE_DOUBLE_PI)+Offset;
            const double Edge=1.-FMath::Abs(U*2.-1.);
            const double Point=V*V*Edge*(Double?3.78:Cloud?1.37:Straw?3.11:4.21);
            const double Scallop=(.421-.42*FMath::Cos(10.*UE_DOUBLE_PI*U))*V*V;
            return FVector(Sign*(-.34+V*10.981+Point+Scallop),-.727+R*FMath::Sin(T),.321+R*FMath::Cos(T));
        };
        const int Panels=Double?2:1;
        for(int J=0;J<Panels;++J)
        {
            const double Drop=J?.69:1.,Lift=J*1.421;
            auto Stitch=[&](double U,double V,double Out=0.){return Seam(U,V*Drop,Lift+Out);};
            for(int I=0;I<40;++I)
            {
                double A=I/40.,B=(I+1)/40.;
                for(int K=0;K<8;++K)
                {
                    double V=K/8.,Next=(K+1)/8.;
                    const FVector Here=Stitch(A,V);
                    W.Quad(Here,Stitch(B,V),Stitch(B,Next),Stitch(A,Next),{0.,Here.Y,Here.Z},
                        (J?Cloth.Tone(.52f):Cloth).Tone(.92f+.078f*FMath::Cos(float(I*.76))),true);
                }
                W.Rod(Stitch(A,1.),Stitch(B,1.),.327,.327,Selvedge,6,false);
                if(!Straw)W.Rod(Stitch(A,.862,.153),Stitch(B,.862,.153),.133,.133,Button,5,false);
                if(Double && I%4==1)
                    W.Wire({Stitch(A,.84,.231),Stitch(B,.51,.219),Stitch(B+.036,.68,.17),Stitch(B+.05,.58,.19)},.165,Selvedge);
            }
            for(int K=0;K<7;++K)
            {
                const double A=(.5+K)/7.;
                W.Oval(Stitch(A,.74,.23),FVector(.421),Button);
            }
        }
        if(Straw)
        {
            // Overlapping toothed rushes, arranged over two rows of binding.
            for(int Row=0;Row<2;Row++)for(int K=0;K<49;K++)
            {
                const double A=(K+.61*Row)/50.;
                const double Start=.13+Row*.152, End=Seed.FRandRange(1.032f,1.544f)-Row*.26;
                const FFinish Grass=(K%4?Cloth:Selvedge).Tone(Seed.FRandRange(.66f,1.29f));
                auto Blade=[&](double U,double V,double Raise)
                {
                    const FVector P=Seam(U,FMath::Min(V,1.),.37+Row*.437+Raise);
                    const double Z=FMath::Max(0.,V-1.);
                    return P+FVector(Sign*11.3*Z,2.*Z*FMath::Sin(K*3.),6.62*Z);
                };
                for(int M=0;M<6;M++)
                {
                    double V=FMath::Lerp(Start,End,M/6.),U=FMath::Lerp(Start,End,(M+1)/6.);
                    double S=.014*(1.-M/6.),E=.014*(1.-(M+1)/6.);
                    const auto L=Blade(A,V,.243),R=Blade(A+.001,U,.253);
                    for(double Dir:{-1.,1.})W.Quad(L,Blade(A+Dir*S,V,0.),Blade(A+Dir*E,U,0.),R,
                        {0.,L.Y,L.Z},Grass,true);
                }
            }
        }
        else if(Cloud)
        {
            for(double U:{.179,.472,.747})
            {
                const FVector C=Seam(U,.497,.275);
                W.Oval(C,{1.767,1.52,1.42},Ground);
                W.Oval(Seam(U,.497,1.074),{1.014,.979,.911},Button);
            }
        }
        else if(!Double)
        {
            // A paired rosette appliqué; the two sleeves have different flowers.
            for(int K=0;K<3;K++)
            {
                const double C=.201+K*.298;
                const int Count=Side?7:5;
                for(int M=0;M<Count;M++)
                {
                    const double A=2.*UE_DOUBLE_PI*M/Count;
                    auto Petal=[&](double R,double Delta)
                    {
                        return Seam(C+R*.069*FMath::Sin(A+Delta),.491+R*.176*FMath::Cos(A+Delta),.378);
                    };
                    W.Wire({Petal(.211,0.),Petal(.69,-.34),Petal(1.,0.),Petal(.69,.34),Petal(.211,0.)},.116,Button);
                }
                W.Oval(Seam(C,.491,.38),FVector(.469),Selvedge);
            }
        }
    }
}
void URiverRobe::Tailor(const FString& Style)
{
    const int32 Colour=Style==TEXT("BankMantle")?1:Style==TEXT("CloudSilk")?2:
        Style==TEXT("ShadowCoat")?3:Style==TEXT("PaintedSleeves")?4:0;
    const auto* Player=CastChecked<ARiverRunner>(GetOwner());
    auto* Body=DressForm?DressForm.Get():Player->GetMesh();
    SetCustomPrimitiveDataFloat(8,float(Colour));
    Body->SetCustomPrimitiveDataFloat(8,float(Colour));
    if(Colour==Swatch)return;
    Swatch=Colour;
    Recut();
    FFit Now;
    Now.Read(Body);
    for(int Index:{0,1})
    {
        auto& Trim=Index?RightShoulder:LeftShoulder;
        if(Colour!=0)
        {
            River::FHandwork Work;
            Shoulder(Work,Colour,Index);
            if(Trim)Work.Apply(Trim);
            else Trim=Work.Make(GetOwner(),Body,true);
            if(DressForm)
            {
                Trim->SetVisibleInSceneCaptureOnly(true);
                Trim->SetCastShadow(false);
            }
            Trim->SetLightingChannels(true,true,false);
            Trim->SetWorldTransform(Now.Upper[Index]);
        }
        if(Trim)Trim->SetVisibility(Colour!=0 && IsVisible());
    }
}
