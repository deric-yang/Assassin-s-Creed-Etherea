#include "RiverCurios.h"
#include "RiverAssets.h"
#include "Misc/Base64.h"

namespace BianCase
{
    // Cast the actual characters onto each object. These are part of its
    // geometry, including the reversed seal, not a screen-space caption.
    void Glyph(FHandwork& W,TCHAR Character,FVector C,FVector Right,FVector Up,const FFinish& Ink)
    {
        if(Character<0x3400 || Character>0x9FFF)return;
        static const auto Blocks=River::Read(TEXT("Inlay"));
        if(!Blocks)return;
        FString Raw;
        TArray<uint8> V;
        if(!Blocks->TryGetStringField(FString::Chr(Character),Raw) || !FBase64::Decode(Raw,V) || V.Num()<4)return;
        auto Short=[&](int I){return int(V[2*I])+(int(V[2*I+1])<<8);};
        const int32 Count=Short(0),Faces=Short(1);
        if(4+4*Count+6*Faces!=V.Num())return;
        const int32 Start=W.P.Num();
        const FVector Normal=Up.Cross(Right).GetSafeNormal();
        for(int I=0;I<Count;I++)
        {
            const double X=int16(Short(2+I*2))/60000.,Y=int16(Short(3+I*2))/60000.;
            W.Put(C+Right*X+Up*Y,Normal,Ink);
        }
        for(int Face=0;Face<Faces;Face++)
        {
            const int32 I=2+Count*2+Face*3;
            const int32 A=Short(I)+Start,B=Short(I+1)+Start,D=Short(I+2)+Start;
            if(!W.P.IsValidIndex(A) || !W.P.IsValidIndex(B) || !W.P.IsValidIndex(D))continue;
            if((W.P[D]-W.P[A]).Cross(W.P[B]-W.P[A]).Dot(Normal)>0.)W.Faces.Append({A,B,D});
            else W.Faces.Append({A,D,B});
        }
    }
    // Cut a single printed character at X==0. The same two halves are
    // pressed round the coin hole, cast on the mould and rubbed on paper.
    // Use a true clipped outline, not two separate complete impressions.
    void SplitMark(FHandwork& W,double Y,double Gap,double Size,bool Rear,bool Mirrored,const FFinish& Ink)
    {
        FHandwork Seal;
        Glyph(Seal,TEXT('还'),FVector(0.,Y,0.),FVector(Mirrored?-Size:Size,.0,.0),FVector(.0,.0,Size),Ink);
        const FVector Normal(0.,Rear?-1.:1.,0.);
        for(double Side:{-1.,1.})for(int32 I=0;I<Seal.Faces.Num();I+=3)
        {
            FVector Points[4];
            int Count=0;
            for(int J=0;J<3;++J)
            {
                const auto A=Seal.P[Seal.Faces[I+J]];
                const auto B=Seal.P[Seal.Faces[I+(J+1)%3]];
                if(A.X*Side>=0.)Points[Count++]=A;
                if(A.X*B.X<0.)Points[Count++]=FMath::Lerp(A,B,A.X/(A.X-B.X));
            }
            for(int K=0;K<Count;++K)Points[K].X+=Side*Gap;
            for(int K=2;K<Count;++K)W.Triangle(Points[0],Points[K-1],Points[K],Normal,Ink);
        }
    }
    void Paper(FHandwork& W,const FBianArticle& A,double Phase)
    {
        if(A.Key==TEXT("CopperRub") || A.Key==TEXT("TwoInks") || A.Key==TEXT("RougeBills") ||
           A.Key==TEXT("ReverseScript")){Evidence(W,A,Phase);return;}
        const FFinish Cloth(A.Dye,.064f,.717f),Linen(0xE8D6B1),Ink(0x312A2A),Silk(0xAF9160),Stamp(0x942A16);
        const bool Thread=A.Form==TEXT("Ledger"),Tall=A.Key==TEXT("TowerPoem"),Short=A.Key==TEXT("OldTicket");
        const bool InkBack=A.Key==TEXT("RedList");
        const bool Fold=A.Key==TEXT("TwinnedLetter");
        const double Width=Tall?4.97:Short?6.36:9.64;
        const double Height=Short?9.34:Tall?17.3:13.91;
        const double Thick=Thread?1.16:.249;
        FRandomStream Rand(GetTypeHash(A.Key));
        FFinish Cover=A.Key==TEXT("RedList")?FFinish(0xC87953):Linen;
        for(int I:{-1,1})
            W.Box({0.,I*Thick,0.},{Width,.063,Height},Thread?Cloth:Cover);
        const int Layers=Thread?13:4;
        for(int I=0;I<Layers;I++)
        {
            const double U=Thick*2./Layers;
            W.Box({0.,-Thick+(I+.5)*U,0.},{Width-Rand.FRandRange(.037f,.23f),.54*U,Height-.139},
                Linen.Tone(Rand.FRandRange(.57f,1.082f)),FQuat(FVector::YAxisVector,Rand.FRandRange(-.013f,.013f)));
        }
        const double Top=Thick+.064;
        auto Line=[&](FString S,double X,double Y,double Z,double Size,const FFinish& Colour)
        {
            for(auto Ch:S)
            {
                if(Ch<0x3400 || Ch>0x9FFF)continue;
                Glyph(W,Ch,{X,Y,Z},{Size*(Y>0.?1.:-1.),0.,.0},{0.,0.,Size},Colour);
                Z-=Size*1.264;
            }
        };
        if(Thread)
        {
            const double X=Width-1.13;
            W.Box({X,.0,.0},{.113,Top+.091,Height},Silk);
            W.Box({X-.411,.0,.0},{.047,Top+.087,Height},Ink.Tone(1.14f));
            for(double Z:{-11.97,-4.41,4.41,11.97})
            {
                W.Box({Width-.54,0.,Z},{.689,Top+.17,.123},Linen);
                for(double Side:{-1.,1.})W.Oval({X,Side*(Top+.15),Z},{.214,.12,.21},Silk);
            }
            W.Box({-6.31,Top+.065,4.12},{1.839,.085,7.974},Linen);
            for(double X0:{-1.62,1.62})W.Box({X0-6.31,Top+.16,4.12},{.053,.029,7.81},Stamp);
            Line(A.Name,-6.31,Top+.223,10.079,1.948,Ink);
            W.Box({-6.31,Top+.173,-2.031},{1.046,.069,.98},Stamp);
            Glyph(W,TEXT('藏'),{-6.31,Top+.259,-2.031},{1.814,0,0},{0,0,1.65},Linen);

        }
        else
        {
            for(double I:{-1.,1.})
            {
                W.Box({(Width-.634)*I,Top,0.},{.052,.031,Height-.64},Cloth);
                W.Box({0.,Top,(Height-.64)*I},{Width-.64,.031,.054},Cloth);
            }
            if(!A.Letter.IsEmpty())
            {
                FString S;
                for(TCHAR C:A.Letter)if(C>=0x3400 && C<=0x9FFF)S.AppendChar(C);
                const int Rows=Tall?11:13;
                const int Columns=FMath::DivideAndRoundUp(S.Len(),Rows);
                const double Size=FMath::Min(1.48,Width*1.23/Columns);
                for(int J=0;J<Columns;++J)
                    Line(S.Mid(J*Rows,Rows),Width-2.67-(2.*Width-4.34)*J/Columns,Top+.081,Height-2.62,Size,Ink);
                if(Fold)W.Oval({-5.,Top+.781,-8.6},{.894,.752,1.857},FFinish(0x73341A),14,7,Front());
            }
            else if(A.Key==TEXT("Roll"))
            {
                // Twelve households are named. A cutter has tested two
                // more cells in chalk on the back and left them empty.
                static const TCHAR* Households[]={
                    TEXT("赵二"),TEXT("陈元保"),TEXT("陆四"),TEXT("金阿郎"),
                    TEXT("宋月"),TEXT("张贵"),TEXT("李成"),TEXT("钱桂"),
                    TEXT("沈五"),TEXT("方七"),TEXT("吴春生"),TEXT("何大平")};
                for(int I=0;I<=12;I++)
                    W.Box({8.16-I*1.36,Top+.056,-.19},{.021,.029,8.91},Cloth);
                for(double Z:{8.74,7.49,-9.13})
                    W.Box({.0,Top+.061,Z},{8.16,.032,.042},Cloth);
                for(int I=0;I<12;I++)
                {
                    const double X=7.48-I*1.36;
                    Line(Households[I],X,Top+.107,5.81,1.311,Ink);
                    W.Oval({X,Top+.123,8.133},{.143,.028,.129},Stamp);
                    if(I%3!=2)W.Oval({X,Top+.098,-7.39},{.436,.019,.634},Stamp.Tone(.9f+I*.04f));
                }
                for(int I=0;I<4;I++)
                    Glyph(W,TEXT("义士碑样")[I],{4.5-3.*I,Top+.115,10.89},{2.28,.0,.0},{.0,.0,2.44},Ink);
                for(int I:{-1,1})
                {
                    const double X=-3.61;
                    W.Box({X+2.41*I,-Top-.063,-.65},{.043,.037,6.75},Cloth);
                    W.Box({X,-Top-.063,-.65+6.75*I},{2.45,.039,.044},Cloth);
                }
                W.Box({-3.61,-Top-.064,-.65},{.058,.035,7.06},Cloth);
                W.Box({-3.61,-Top-.063,4.16},{2.71,.038,.056},Cloth);
            }
            else
            {
                Line(Short?FString(TEXT("牡丹棚壹席")):A.Name,1.174,Top+.071,Height-3.69,2.02,Ink);
                Line(Short?FString(TEXT("娘")):FString(TEXT("汴京")),-2.83,Top+.091,1.521,1.461,Cloth);
                if(Short)
                {
                    W.Hoop({-2.93,Top+.041,5.07},2.19,.107,Stamp.Tone(1.44f),34,Front());
                    // Groups of five old tally marks on the ticket back.
                    for(int I=0;I<17;++I)
                    {
                        const double X=-4.147+(I%5)*1.017,Z=5.72-(I/5)*3.371;
                        const auto Ocra=I<14?Silk.Tone(.67f):Cloth;
                        if(I%5==4)W.Rod({X-4.65,-Top-.16,Z-1.27},{X-.57,-Top-.16,Z+1.09},.091,.046,Ocra,5);
                        else W.Rod({X,-Top-.14,Z-1.07},{X+.24,-Top-.135,Z+1.14},.068,.118,Ocra,5);
                    }
                    Line(TEXT("后排"),3.08,-Top-.117,6.19,2.01,Ink);
                }
            }
            W.Box({2.18,-Top-.052,0.},{.06,.045,Height-.081},Silk.Tone(1.61f));
            W.Box({1.912,-Top-.05,0.},{.021,.048,Height-.1},Silk);
            W.Box({-Width+2.56,Top+.061,2.31-Height},{1.141,.063,1.14},Stamp);
            Glyph(W,TEXT('印'),{-Width+2.56,Top+.144,2.31-Height},{2.08,0.,0.},{0.,.0,1.96},Linen);
            if(InkBack)Line(TEXT("一枣甜"),-4.24,-Top-.083,7.28,2.348,Cloth);
        }
        if(Thread && !A.Letter.IsEmpty())
        {
            // A loose page folded over the back cover. Rotate the volume to read it.
            W.Box({.0,-Top-.054,.0},{7.36,.091,12.35},Linen);
            FString S;
            for(TCHAR Ch:A.Letter)if(Ch>=0x3400 && Ch<=0x9FFF)S.AppendChar(Ch);
            for(int I=0;I<6;I++)Line(S.Mid(I*12,12),-5.46+2.19*I,-Top-.191,10.441,1.31,Ink);
        }
    }
}
