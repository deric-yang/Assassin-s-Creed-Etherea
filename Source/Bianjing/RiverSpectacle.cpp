#include "RiverMode.h"
#include "RiverLights.h"
#include "RiverCrowd.h"
#include "RiverRevels.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"

namespace
{
    void Cut(ARiverRunner& P)
    {
        if(auto* PC=Cast<APlayerController>(P.GetController()))
            if(PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }

    // Coordinates in metres. The edges between setups are cuts, never a sweep through a wall.
    struct FCoverage
    {
        double Start;
        FVector A,B,Look,LookEnd;
        float LensA,LensB;
    };
    const FCoverage Reel[]={
        {0,{33.01,-76.731,2.72},{32.922,-77.187,2.654},{31.548,-77.798,2.244},{31.302,-78.04,2.385},66,60},
        {2.,{34.257,-72.897,2.957},{35.325,-73.206,2.557},{32.948,-76.341,2.217},{32.957,-76.302,2.207},69,70},
        {4.669,{32.841,-72.476,2.34},{30.788,-71.822,2.915},{35.809,-76.24,2.42},{35.628,-75.327,3.592},65,69},
        {7.43,{34.13,-68.364,7.238},{36.733,-67.726,7.024},{35.8,-73.18,7.113},{35.8,-73.18,7.155},60,55},
        {10.618,{33.63,-73.27,1.519},{33.24,-73.221,1.428},{31.12,-71.64,1.04},{30.724,-71.491,.986},66,59},
        {12.15,{43.948,-72.24,2.226},{42.47,-71.15,2.933},{36.515,-76.654,2.716},{35.383,-76.248,3.27},62,62},
        {15.641,{40.911,-73.568,2.601},{38.124,-74.103,2.417},{39.544,-76.87,2.471},{39.48,-76.86,2.37},54,56},
        {18.888,{33.145,-76.571,2.674},{33.011,-77.474,2.494},{31.59,-77.844,2.154},{31.372,-78.107,2.362},66,64},
        {20.9,{36.578,-70.948,2.2},{35.316,-67.851,1.741},{35.788,-76.287,2.384},{35.719,-75.72,3.53},65,74},
        {23.852,{32.075,-73.01,3.267},{33.817,-72.714,2.757},{32.948,-76.341,2.217},{32.957,-76.302,2.207},68,67},
        {26.954,{36.008,-65.732,6.11},{35.582,-66.452,5.352},{35.81,-76.,5.026},{35.81,-76.,5.184},83,86},
        {30.955,{38.121,-74.558,2.012},{40.243,-74.408,2.417},{39.467,-76.826,2.432},{39.53,-76.804,2.261},64,60},
        {33.832,{35.533,-71.799,1.991},{36.763,-72.763,2.459},{35.817,-76.315,1.912},{35.815,-76.331,2.62},53,42},
        {36.977,{43.85,-70.058,4.248},{42.286,-69.552,4.091},{35.685,-75.951,4.14},{35.732,-75.652,3.814},68,65},
    };
}

int32 ARiverRunner::BoxSide() const
{
    if(Crowd && RiverLights && RiverLights->Shadows.InRange(GetActorLocation()))return 3;
    if(!Crowd || !Crowd->Revels || !Crowd->Revels->Ready())return 0;
    const FVector V=GetActorLocation();
    if(FMath::Abs(V.X-3580.)>106.)return 0;
    if(FMath::Abs(V.Z-92)<24 && V.Y>=-7364 && V.Y<=-6752)return 1;
    if(FMath::Abs(V.Z-515)<24 && V.Y>=-6688 && V.Y<=-6431)return 2;
    return 0;
}

bool ARiverRunner::Watch()
{
    const int32 At=BoxSide();
    if(!At)return false;
    bQuitConfirm=false;
    NoteTime=0;
    Seat=At;
    AngleID=-1;
    Crowd->ClearHearing();
    if(At==3)RiverLights->Shadows.Start();
    BeginMove(ERunnerMove::Watch,At==3?FRiverShadows::Length:40.f,GetActorLocation());
    bWasHidden=IsHidden();
    SetActorHiddenInGame(true);
    return true;
}

void ARiverRunner::StandUp(bool Complete)
{
    if(Complete)
    {
        ++Programmes;
        if(Seat==3)++ShadowPlays;
    }
    else ++Intervals;
    AngleID=-1;
    SetActorHiddenInGame(bWasHidden);
    if(Controller)Controller->SetControlRotation(InitialAim);
    Seat=0;
    Cut(*this);
}

void ARiverRunner::ShowView(FMinimalViewInfo& Out)
{
    if(Seat==3 && RiverLights)
    {
        int32 Shot=0;
        RiverLights->Shadows.View(MoveTime,Out,Shot);
        if(AngleID!=Shot){AngleID=Shot;Cut(*this);}
        return;
    }
    if(!Crowd || !Crowd->Revels)return;
    const auto& Act=*Crowd->Revels;
    const double ClockS=Act.Time;
    int32 N=0;
    constexpr int32 Count=UE_ARRAY_COUNT(Reel);
    while(N+1<Count && ClockS>=Reel[N+1].Start)++N;
    if(N!=AngleID)
    {
        Cut(*this);
        AngleID=N;
    }
    const auto& Setup=Reel[N];
    const double End=N+1<Count ? Reel[N+1].Start:40.;
    const double U=FMath::Clamp((ClockS-Setup.Start)/(End-Setup.Start),0.,1.);
    const double S=U*.67+.33*U*U*(3.-2.*U);
    FVector Aim=FMath::Lerp(Setup.Look,Setup.LookEnd,S);
    FVector LensPos=FMath::Lerp(Setup.A,Setup.B,S);
    if(N==3)
    {
        Aim.X=Act.Position.X*.01;
        Aim.Z+=.535*FMath::SmoothStep(8.812,9.343,ClockS)*FMath::SmoothStep(-10.16,-9.51,-ClockS);
    }
    // Give the jet headroom when the player joins partway through a phrase.
    if(N==2 || N==8)Aim.Z+=.593*FMath::Sin(PI*S);
    if(N==10)Aim.Z+=.764*FMath::SmoothStep(28.765,29.385,ClockS)*FMath::SmoothStep(-30.32,-29.57,-ClockS);
    if(N==13)Aim.Z+=.489*FMath::Sin(PI*S);
    Out.Location=LensPos*100.;
    Out.Rotation=(Aim-LensPos).Rotation();
    Out.FOV=FMath::Lerp(Setup.LensA,Setup.LensB,float(S));
}
