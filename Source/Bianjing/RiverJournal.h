#pragma once

#include "CoreMinimal.h"
#include "RiverGlean.h"

class ARiverEaves;
class ARiverRunner;
class ARiverController;
class UProceduralMeshComponent;
class USceneCaptureComponent2D;
class UPointLightComponent;
struct FInputKeyEventArgs;
struct FKey;
struct FMeeting;
namespace River{struct FHandwork;}

// Data shared by the world, the paper menu, the wardrobe and the display case.
struct FBianArticle
{
    FString Key,Name,Form,Found,Story,Effect,Letter;
    bool Crossing()const
    {
        return Key==TEXT("SeamBowl") || Key==TEXT("FoldGauge") ||
            Key==TEXT("PeelWeight") || Key==TEXT("FirstFare");
    }
    int32 Kind=0,Price=0;
    uint32 Dye=0;
    bool bFree=false;
};
struct FBianCache
{
    FString Key;
    int32 Site=INDEX_NONE;
    bool bChest=false,bClose=false;
    FVector Origin=FVector::ZeroVector;
    double Facing=0.;
    float Raise=0.f,Handling=-1.f;
    // Dimensions and grip landmarks are measured in chest/table space,
    // before the item moves. These do not enter the save file.
    FTransform Mounted=FTransform::Identity;
    FVector Edge[2]={FVector::ZeroVector,FVector::ZeroVector};
    bool bPaper=false;
    UProceduralMeshComponent* Base=nullptr;
    UProceduralMeshComponent* Relic=nullptr;
    UProceduralMeshComponent* Lid=nullptr;
    UProceduralMeshComponent* Shine=nullptr;
};
struct FBianQuestion
{
    FString Next,Text,Test;
};
struct FBianLine
{
    FString Line,Voice,Observation;
    TArray<FBianQuestion> Questions;
};
struct FBianScene
{
    FString Id,Title,Hint,Expiry,Lead,Afterword;
    int32 Panel=INDEX_NONE;
    float Seconds=0.f;
    bool bEnd=false;
    TMap<FString,FBianLine> Lines;
    TMap<FString,FString> Locations;
    TArray<FString> Gifts;
};
struct FBianSpot
{
    FString Name;
    FVector Stand=FVector::ZeroVector;
    double Facing=0.,Distance=146.;
};
struct FBianActor
{
    FString Key,Name,Body,Job;
    double Scale=1.;
    int32 Guest=INDEX_NONE,Site=INDEX_NONE;
};
// The same furniture is used throughout a tale. The loose pieces are rebuilt
// from its current page, never saved separately as a second history.
struct FBianDetail
{
    FString Mesh,Actor,Read,Inspect,Close;
    FVector Focus=FVector::ZeroVector;
    double Width=0.,Elevation=0.;
};

struct FBianTrace
{
    FString Body,Title,Showing;
    TMap<FString,FBianDetail> Leaves;
    int32 Index=INDEX_NONE;
    FVector Origin=FVector::ZeroVector,Stand=FVector::ZeroVector;
    FRotator Yaw=FRotator::ZeroRotator;
    double Height=0.,Wide=0.,Plinth=0.;
    class UStaticMeshComponent* Object=nullptr;
    class UBoxComponent* Hull=nullptr;
    FVector At(double X,double Y,double Z)const
    {
        return Origin+Yaw.RotateVector({X,Y,Z});
    }
    UProceduralMeshComponent* Bill=nullptr;
    UStaticMeshComponent* Tally=nullptr;
    void TurnToken(double Time,float Envelope)const;
    void Post(ARiverEaves& H,const FBianDetail& Page);
    void Show(ARiverEaves& H,const FBianDetail& Page);
    void Frame(const FBianDetail& Page,double Time,FVector& From,FVector& To,float& Fov)const;
};
struct FBianTale
{
    FString Key,Title,Area,First,Clue;
    FBianTrace Trace;
    const FBianDetail& Detail()const;
    TMap<FString,FBianSpot> Spots;
    TArray<FBianActor> Cast;
    TMap<FString,FBianScene> Scenes;
    // Empty = undiscovered. A single active scene is shared by all speakers.
    TArray<FString> Route;
    TSet<FString> Endings;
    const FBianScene& Now() const
    {
        return Scenes.FindChecked(Route.IsEmpty()?FString(TEXT("start")):Route.Last());
    }
    const FBianSpot& Point(const FBianActor& Actor)const;
    int32 Part(int32 Site)const;
    bool Found()const{return !Route.IsEmpty();}
};

struct FBianParting
{
    // Fully cover any change of scene. The same painting can be read from
    // the diary without touching the live actors or triggering a reward.
    bool bOpen=false,bLeaf=false,bMoved=false,bSpoken=false,bLeaving=false;
    int32 Book=INDEX_NONE,Face=0;
    FString Caption;
    float Age=0.f,Life=0.f;
    bool Showing()const{return !Caption.IsEmpty();}
    float Veil()const
    {
        if(!bOpen)return 0.f;
        if(bLeaf)return 1.f;
        return FMath::SmoothStep(.013f,.464f,Age)*
            (1.f-FMath::SmoothStep(Life-.49f,Life,Age));
    }
};

// A drawing in the traveller's notes. It is rebuilt from the page on
// view. It never writes a second account of the choices into the save.
struct FRiverFlood
{
    enum class EChapter:uint8 {Notice,Child,Cords,Fibre,Cut,Charcoal,Notch,Consent,Witness,Winter,Names};
    using Page=EChapter;
    struct FNote
    {
        const TCHAR* Head;
        const TCHAR* Body;
        const TCHAR* Thought;
    };
    int32 Subject=INDEX_NONE;
    EChapter Stage=Page::Notice;
    FString Heading;
    bool Showing() const {return Subject!=INDEX_NONE;}
    bool Two() const {return Stage>=Page::Cords;}
    bool Known() const {return Stage>=Page::Cut;}
    bool Signed() const {return Stage>=Page::Witness;}
    static EChapter Proof(const FString& Scene,const FString& Speaker);
    FNote Entry() const;
    const TCHAR* Name(int32 Person) const;
    const TCHAR* Focus() const;
};

struct FRiverJournal
{
    FRiverFlood Flood;
    bool BoatAvailable(const ARiverEaves& H) const;
    bool BoatKey(ARiverEaves& H,const FKey& K,bool Press);
    void FoldBoat(ARiverEaves& H);
    FGleanBook Glean;
    TArray<FBianArticle> Ware;
    TArray<FBianCache> Caches;
    TArray<FBianTale> Tales;
    TSet<FString> Satchel;
    int32 Verses=0,LeafVerse=INDEX_NONE;
    // 0 unknown, 1 verified hand, 2–4 chosen frontispiece.
    int32 Primer=0,Fengle=0;
    int32 Air=INDEX_NONE;
    void Listen(ARiverEaves& H,int32 Id);
    TArray<FString> Listing,Memories;
    int32 Witness=0;
    FString Echo;
    const FBianScene* Recall()const;
    void IndexPages();
    void Recount(ARiverEaves& H,int Delta);
    FString Dress,Blade,Charm,Status,Recording,Receipt,NewPassage;
    int32 Change=4,Vendor=INDEX_NONE,OriginalSites=0;
    int32 Featured=INDEX_NONE,Colloquy=INDEX_NONE;
    int32 Page=0,Row=0,Book=0,Trail=INDEX_NONE;
    float Countdown=0,Duration=0,Quiet=0,Flash=0,Obtained=0;
    bool bMenu=false,bDiary=false,bDrag=false,bEnhanced=false,bReview=false;
    double Zoom=1.,Yaw=0.,Tilt=0.;
    // Inspection is local to this page. No additional requirement is
    // imposed on the six alternate solutions, and reading consumes nothing.
    bool bStudy=false,bAlign=false;
    double Fold=0.,Drawn=-1.,AlignStart=0.;
    // A half turn in view space. Use the spine of the inverted playbook
    // and the bore of the stopper without requiring an orbit gesture.
    enum class ETurn:uint8 {Over,End,Role,Stamp};
    ETurn About=ETurn::Over;
    double Turned=0.;
    bool bTurningOver=false;
    FVector BeforeStudy=FVector::ZeroVector,AfterStudy=FVector::ZeroVector;
    const TCHAR* Riddle()const;
    const TCHAR* Reading()const;
    void Study(ARiverEaves& H);
    void ReadAlong(float Dt);
    int32 Captures=0,Transfers=0,Elapsed=0;
    bool bIsolated=false,bWritable=false,bReady=false;
    FString Path;
    FVector Destination=FVector::ZeroVector;
    FString Objective,Guide;
    int32 Seek=INDEX_NONE;
    int32 FirstLead(int32 Which)const;
    TArray<int32> Replies;
    float HintAge=0.f;
    int32 Narration=0;
    FBianParting Parting;
    bool bEpilogue=false;
    void Fade(ARiverEaves& H);
    void EndPainting(ARiverEaves& H);
    bool Review(ARiverEaves& H);
    void Reveal(ARiverEaves& H);
    bool PageKey(ARiverEaves& H,const FKey& K);
    void Open(ARiverEaves& H);
    void Update(ARiverEaves& H,float Dt);
    void Begin(ARiverEaves& H);
    void Choose(ARiverEaves& H,int32 Choice);
    void Finish(ARiverEaves& H);
    void Leave(ARiverEaves& H);
    bool Inactive(int32 Index)const;
    bool Enabled(const FBianTale& Tale,const FBianQuestion& C)const;
    bool Timed()const{return Duration>0;}
    void Commit(ARiverEaves& H,int32 Tale,const FString& Next);
    void Relocate(ARiverEaves& H);
    const FBianTale* AtTrace(int32 Index)const;
    void Inspect(ARiverEaves& H,bool FindWitness);
    bool Reward(ARiverEaves& H,const FString& Key);
    void Persist();
    bool bRecovered=false;
    void OpenFile(const FString& File);
    bool Restore();
    const FBianArticle* Find(const FString& Key)const;
    const FBianArticle* Selected()const;
    const FBianCache* Here(int32 Site)const;
    bool Equipped(const FBianArticle& Item)const;
    bool Wear(ARiverEaves& H,const FString& Id,bool Save=true);
    bool Show(ARiverEaves& H,bool History);
    void Hide();
    bool KeyEvent(ARiverEaves& H,ARiverController& Controller,const FInputKeyEventArgs& Args);
    void Turn(ARiverEaves& H,int Delta);
    void Tab(ARiverEaves& H,int Delta);
    void Detail(ARiverEaves& H,bool Reset);
    void Use(ARiverEaves& H);
    void Revolve(double Side,double Up,double Scale);
    void Direct(ARiverEaves& H,int Which,int32 Person=INDEX_NONE);
    void Retell(ARiverEaves& H,int Which);
    const TCHAR* TabName(int Which)const;
    void Refresh(ARiverEaves& H);
    void Layout(ARiverEaves& H);
    bool Load();
    void Clerk(ARiverEaves& H);
    void MakeCache(ARiverEaves& H,FBianCache& Deposit);
    void Display(ARiverEaves& H);
    void FoldMirror();
    void InMirror(ARiverEaves& H,const FBianArticle& Article);
    // The wearer owns trial components, as the eaves actor owns the case.
    // No references to the local mesh or this state are stored in a save.
    class USkeletalMeshComponent* DressForm=nullptr;
    class URiverRobe* TrialCoat=nullptr;
    UProceduralMeshComponent* TrialBlade=nullptr;
    bool bFitting=false;
    FString TrialItem;
    float NextMirror=0.f;
    void SetLamp(ARiverEaves& H);
    UProceduralMeshComponent* Mannequin=nullptr;
    USceneCaptureComponent2D* Lens=nullptr;
    UPointLightComponent* Lamp=nullptr;
    UPointLightComponent* ReadLamp=nullptr;
    UPointLightComponent* ParcelLamp=nullptr;
    bool bDirty=false;
    FString Profile;
    int32 StagedAir=INDEX_NONE;
    bool bPalmLines=false;
    double StageSize=0.;
    int32 DragKey=0;
    uint64 Latest=MAX_uint64;
    float Linger=0.f,Time=0.f;
};

namespace River
{
    void Effigy(const FBianArticle& Item,FHandwork& Out);
    double BladeLength(const FString& Key);
    double CutRate(const FString& Key);
    void Temper(FHandwork& W,const FString& Key);
}
