#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverHalcyon.h"
#include "Dom/JsonObject.h"

void ARiverProbe::KingfisherRoute()
{
    const bool East=Name.Contains(TEXT("East"));
    const double D=East?1.:-1.;
    Add(-17.46,0);
    if(East)
    {
        Add(0,0,4.55,TEXT("High"));
        Add(17.46,0.,0.,TEXT("Across"));
    }
    Add(D*16.158,9.824);
    Add(D*16.101,29.223,0.,TEXT("Banks"));
    Add(D*16.4,41.633,0.,TEXT("Frames"));
    Add(D*15.983,49.4);
    Add(D*12.496,49.4,0.,TEXT("Steps"));
    Add(D*10.244,49.393,-.36,TEXT("Deck"));
    Add(D*10.185,50.819,-.36,TEXT("Watching"),TEXT("swing"));
    Add(D*10.318,52.506,-.36,TEXT("After"));
    if(Name.Contains(TEXT("Again")))
    {
        Add(D*10.195,50.842,-.36,TEXT("Second"),TEXT("swing"));
        Add(D*10.343,52.633,-.36,TEXT("Encore"));
    }
    Add(D*12.46,52.49,0);
    Add(D*16.247,52.493,0.,TEXT("Street"));
    Add(D*16.131,33.8);
    Add(D*16.16,9.114);
    Add(D*17.46,0,0,TEXT("Return"));
}
void ARiverProbe::KingfisherFrames()
{
    if(auto* Show=FRiverHalcyon::Find(*P))Show->Measure(*P);
    if(Name.Contains(TEXT("Read")))
    {
        constexpr float Looks[]={.934f,1.016f,1.179f,1.32f,1.472f,1.69f,1.853f,2.044f,2.214f,2.414f,2.543f,2.667f};
        if(Frame<int32(UE_ARRAY_COUNT(Looks)) && P->MoveTime>Looks[Frame])
        {
            Snap(FString::Printf(TEXT("Read%02d"),Frame));
            ++Frame;
        }
        if(Name.Contains(TEXT("Skip")) && P->MoveTime>8.671f)P->Use();
        return;
    }
    constexpr float At[]={.51f,1.498f,2.474f,3.62f,4.735f,5.41f,7.28f,9.88f,10.76f,11.77f,12.68f,13.23f,13.97f,
        14.453f,14.82f,14.936f,15.137f,15.314f,15.64f,15.917f,16.174f,16.359f,16.583f,16.763f,
        17.266f,18.44f,19.565f,20.339f,20.825f,21.137f,21.358f,21.497f,21.694f,21.874f,22.183f,
        22.364f,22.603f,22.777f,22.955f,23.182f,23.814f,24.49f,25.598f,26.33f,27.12f,28.322f,28.974f,29.918f,30.484f,31.362f,
        32.117f,33.887f,34.753f,36.106f,37.463f};
    if(Frame<int32(UE_ARRAY_COUNT(At)) && P->MoveTime>At[Frame])
    {
        const auto* H=FRiverHalcyon::Find(*P);
        Snap(FString::Printf(TEXT("Dive%d%02d"),H?H->Tours:0,Frame));
        ++Frame;
    }
    if(Name.Contains(TEXT("Skip")) && P->MoveTime>8.671f)P->Use();
    else if(Name.Contains(TEXT("Roam")) && P->MoveTime>15.27f)P->Spring();
    else if(Name.Contains(TEXT("Stop")) && P->MoveTime>21.78f)P->Leave();
}
bool ARiverProbe::KingfisherPass() const
{
    const auto* H=FRiverHalcyon::Find(*P);
    if(!H || !H->bReady || H->bGuided || H->Tours!=(Name.Contains(TEXT("Again"))?2:1) ||
       H->Bank!=int32(!Name.Contains(TEXT("East"))) || H->WireError>.12 || H->BarError>.016)return false;
    if(!H->bBlocks && (H->Tools!=3 || H->Lamps!=12 || H->Reeds!=1))return false;
    if(Name.Contains(TEXT("Skip")) || Name.Contains(TEXT("Stop")))return H->Left==1 && H->Done==0 && !H->Roamed;
    if(Name.Contains(TEXT("Roam")))return H->Roamed==1 && H->Done==0 && !H->Left;
    if(H->Done!=H->Tours || H->Left || H->Roamed || !H->Plates.Num() || H->Seen!=((1u<<H->Plates.Num())-1))return false;
    if(!H->bBlocks && (H->Lines!=6 || H->Strokes<24 || H->Tip>.68 || H->Reed>.43))return false;
    for(int32 I=0;I<2;++I)
    {
        if(!H->bBlocks && (H->Gap[I]>.52 || H->Grips[I]<235 || H->Foam[I]<26 || H->Kicks[I]<51))return false;
        if(H->Air[I]<12 || H->Broke[I]!=1 || H->Swim[I]<41 || H->Caught[I]<15 ||
           FMath::Abs(H->Apex[I]-(I?472.:437.9))>.93)return false;
    }
    return true;
}
void ARiverProbe::KingfisherData(FJsonObject& J) const
{
    const auto* H=FRiverHalcyon::Find(*P);
    if(!H)return;
    J.SetBoolField(TEXT("swing_ready"),H->bReady);
    J.SetBoolField(TEXT("swing_blocks"),H->bBlocks);
    J.SetBoolField(TEXT("swing_guided"),H->bGuided);
    J.SetNumberField(TEXT("swing_lamps"),H->Lamps);
    J.SetNumberField(TEXT("swing_voices"),H->Lines);
    J.SetNumberField(TEXT("swing_score"),H->Stems);
    J.SetNumberField(TEXT("swing_tools"),H->Tools);
    J.SetNumberField(TEXT("swing_coats"),H->Reeds);
    // Samples near the skin after pose warm-up, not distinct score events.
    J.SetNumberField(TEXT("swing_contact_samples"),H->Strokes);
    J.SetNumberField(TEXT("swing_drum_cm"),H->Tip);
    J.SetNumberField(TEXT("swing_pipe_cm"),H->Reed);
    J.SetNumberField(TEXT("swing_bank"),H->Bank);
    J.SetNumberField(TEXT("swing_shows"),H->Tours);
    J.SetNumberField(TEXT("swing_done"),H->Done);
    J.SetNumberField(TEXT("swing_walk"),H->Roamed);
    J.SetNumberField(TEXT("swing_exit"),H->Left);
    J.SetNumberField(TEXT("swing_plates"),H->Plates.Num());
    J.SetNumberField(TEXT("swing_sight"),H->Seen);
    J.SetNumberField(TEXT("swing_wire_cm"),H->WireError);
    J.SetNumberField(TEXT("swing_bar_cm"),H->BarError);
    for(int I=0;I<2;++I)
    {
        const FString K=I?TEXT("azure_"):TEXT("amber_");
        J.SetNumberField(K+TEXT("palms"),H->Grips[I]);
        J.SetNumberField(K+TEXT("grip_cm"),H->Gap[I]);
        J.SetNumberField(K+TEXT("spray"),H->Foam[I]);
        J.SetNumberField(K+TEXT("trail"),H->Kicks[I]);
        J.SetNumberField(K+TEXT("flight"),H->Air[I]);
        J.SetNumberField(K+TEXT("entry"),H->Broke[I]);
        J.SetNumberField(K+TEXT("swim"),H->Swim[I]);
        J.SetNumberField(K+TEXT("return"),H->Caught[I]);
        J.SetNumberField(K+TEXT("peak_cm"),H->Apex[I]);
    }
}
