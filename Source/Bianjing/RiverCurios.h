#pragma once
#include "RiverJournal.h"
#include "RiverJoinery.h"

namespace BianCase
{
    using River::FFinish;
    using River::FHandwork;
    void Glyph(FHandwork& W,TCHAR Character,FVector C,FVector Right,FVector Up,const FFinish& Ink);
    void SplitMark(FHandwork& W,double Y,double Gap,double Size,bool Rear,bool Mirrored,const FFinish& Ink);
    void Evidence(FHandwork& W,const FBianArticle& A,double U);
    void Paper(FHandwork& W,const FBianArticle& A,double U=.0);
    void Garment(FHandwork& W,const FBianArticle& A);
    void Game(FHandwork& W,const FBianArticle& A,double U=.0);
    void Animal(FHandwork& W,const FBianArticle& A);
    void Shrine(FHandwork& W,const FBianArticle& A);
    void EarCup(FHandwork& W);
    void CounterPiece(FHandwork& W,const FBianArticle& Item);
    void Silver(FHandwork& W,const FBianArticle& A);
    inline FVector Polar(double R,double T,double Z)
    {
        return FVector(R*FMath::Cos(T),R*FMath::Sin(T),Z);
    }
    inline double Rad(double Fraction){return 2.*UE_DOUBLE_PI*Fraction;}
    inline FQuat Front(){return FQuat(FVector::XAxisVector,-UE_DOUBLE_HALF_PI);}
}
