#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
class USkeletalMeshComponent;
class UMaterialParameterCollection;
struct FVisitor;

// One local clock for both musicians and their audience. Receipts settle
// on acceptance. Skipping the shot can never take a second payment.
struct FRiverFengle
{
    enum class EScene : uint8 { Idle, Dance, Sticks, Sleeve, Rose, Pear, Herb, Flower, Flume };
    EScene Scene=EScene::Idle;
    int32 Guide=0;
    bool Talk(ARiverEaves& H,int32 Which);
    void Step(ARiverEaves& H,float Dt);
    void Stop(ARiverEaves& H);
    void Close();
    void Camera(FVector& Eye,FVector& Target,float& Angle) const;
    bool Curtain() const {return Length>0.f && Elapsed>=0.f && Scene!=EScene::Idle;}
    bool Verse() const {return Scene==EScene::Dance && (Last==229 || Last==269);}
    bool Night() const {return Scene==EScene::Rose || Scene==EScene::Pear;}
    bool Bath() const {return Scene==EScene::Herb || Scene==EScene::Flower;}
    float Shade() const;
    float Wick() const;
    bool Hanging() const;
    bool InLinen() const;
    bool InWater() const;
    USkeletalMeshComponent* Cover() const;
    void TryLinen(ARiverEaves& H,float Dt);
    bool AnswerDrum(ARiverEaves& H);
    float First=0.f,Marked=-3.f,Offset=0.f;
    int32 Struck=0,Played=0,Perfect=0;
    int32 Matches() const;
    FString Verdict() const;
    float Weight() const;
    FString Caption() const;
    int32 Line=0,Last=0,Shows=0,Strokes=0,Bills=0;
    float Elapsed=-1.f,Length=0.f,Steam=0.f,Scent=0.f;
    // Stored in the main journal along with the player's purse.
    enum EEntry : int32 { HeardPoet=1, HeardAmber=2, Signed=4, Paid=8, StayedPear=16, StayedRose=32 };
private:
    void Cue(ARiverEaves& H,EScene Show,int32 Spoken);
    void End(ARiverEaves& H,bool Skip);
    void Evening(ARiverEaves& H,bool Dusk);
    TSharedPtr<struct FFengleScreen> Screen;
    TSharedPtr<struct FFengleLinen> Linen;
    bool bTowel=false;
    void PrepareBed(ARiverEaves& H);
    void Lesson(double Age);
    void Bed(ARiverEaves& H);
    void HideBed();
    float Fountain=0.f,Dye=0.f;
    int32 Beat=INDEX_NONE;
    bool bDawn=false;
};
