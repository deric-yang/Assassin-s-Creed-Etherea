#include "RiverProbe.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "RiverMode.h"
#include "RiverTraverse.h"

// Leave the dry towpath on foot. Cross the canal, catch a vertical wall,
// sidle along it, slip back in and finally swim or climb out. All inputs
// below pass through the same bindings as the game.
void ARiverProbe::Latch(float Dt)
{
    auto& W=*P->Traverse;
    const auto Pos=P->GetActorLocation();
    const auto M=P->Mode;
    const bool Kick=Name.Contains(TEXT("Kick"));
    const bool Drop=Name.Contains(TEXT("Drop"));
    const bool Twice=Name.Contains(TEXT("Twice"));
    const double Line=W.Surface;
    auto Take=[&](const FString& Key){
        if(!GUsingNullRHI && !WetTaken.Contains(Key)){Snap(Key);WetTaken.Add(Key);}
    };
    enum {Fwd=1,Back=2,Side=4,Grip=8,Jump=16};
    auto Type=[&](int Down)
    {
        auto* PC=CastChecked<APlayerController>(P->GetController());
        auto* GC=GetWorld()->GetGameViewport();
        const FKey Keys[]={EKeys::W,EKeys::S,EKeys::D,EKeys::E,EKeys::SpaceBar};
        for(int I=0;I<UE_ARRAY_COUNT(Keys);++I)
        {
            if(!((Down^StartDrum)&(1<<I)))continue;
            const bool On=(Down&(1<<I))!=0;
            PC->InputKey(FInputKeyEventArgs(GC?GC->Viewport:nullptr,FInputDeviceId::CreateFromInternalId(0),
                Keys[I],On?IE_Pressed:IE_Released,On?1.f:0.f,false,FPlatformTime::Cycles64()));
        }
        StartDrum=Down;
    };
    if(Seconds>37. || W.Slips || P->Resets!=StartResets || P->Blocked || LowWet<Line-36.
        || MaxWetShift>FMath::Max(54.,Dt*1290.) || W.Entries>2 || W.WetGrabs>2)
    {
        Type(0); Finish(false,TEXT("Waterline, reset, blocked move, discontinuity or timeout"));return;
    }
    const auto Next=[&](){++Index;MarkSeconds=Seconds;};
    const float T=Seconds-MarkSeconds;
    int Keys=0;
    switch(Index)
    {
    case 0:
        Keys=Fwd;
        if(M==ERunnerMove::Swim){FirstSwim=Pos;Next();}
        break;
    case 1:
        Keys=Fwd;
        if(W.bGrip && W.Swum>12. && M==ERunnerMove::Swim)
        {
            Take(TEXT("Grip"));Keys=Grip;Next();
        }
        break;
    case 2:
        if(M!=ERunnerMove::Wall)break;
        if(T>.31)Take(TEXT("Steady"));
        if(T>.44)Keys=Fwd;
        if(Pos.Z>=Line+62.)
        {
            Take(TEXT("Rise"));Keys=Side;Next();
        }
        break;
    case 3:
        Keys=Side;
        if(W.Along>.49)
        {
            Take(TEXT("Across"));Keys=Back;Next();
        }
        break;
    case 4:
        if(Pos.Z<Line+37.)Take(TEXT("Lower"));
        if((Kick || Drop) && Pos.Z<Line+23.)
        {
            Keys=Kick?Jump:Grip;Next();
        }
        else if(M==ERunnerMove::Wall)Keys=Back;
        else Next();
        break;
    case 5:
        if(Kick && M==ERunnerMove::Free && T>.29)Take(TEXT("Away"));
        if(W.Entries==2 && M==ERunnerMove::Swim){Take(TEXT("Slip"));Next();}
        break;
    case 6:
        if(T>.44)Take(TEXT("Rest"));
        if(T<.876f)break;
        if(Twice && W.bGrip){Keys=Grip;Next();}
        else if(!Twice && W.bBank){Keys=Jump;Next();}
        else Keys=Fwd;
        break;
    case 7:
        if(M==ERunnerMove::Wall)Keys=Fwd;
        if(M==ERunnerMove::Crest)
        {
            if(P->MoveTime>.46f)Take(TEXT("Pull"));
            if(P->MoveTime>.91f)Take(TEXT("Clear"));
        }
        if(M==ERunnerMove::Free && W.Exits+W.WallTops==1)Next();
        break;
    case 8:
        if(T>.29)Take(TEXT("Out"));
        if(T>.59f && P->GetCharacterMovement()->IsMovingOnGround())
        {
            Type(0);
            const bool Traced=W.WetGrabs==(Twice?2:1) && W.WetReturns==(Kick?0:1)
                && W.Entries==2 && W.Kicks==int(Kick) && W.WallTops==int(Twice) && W.Exits==int(!Twice)
                && W.Along>.49 && W.Swum>12. && Pos.X*OriginSpot.X<0. && Pos.Z>37.;
            Finish(Traced,Traced?TEXT("Crossed on keys, sidled, returned to water, climbed out"):TEXT("Missed changeover"));
            return;
        }
        break;
    }
    Type(Keys);
}
