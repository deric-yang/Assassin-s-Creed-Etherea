#pragma once
#include "CoreMinimal.h"
class ARiverRunner;
class URiverMotion;
class URiverTraverse;
struct FMinimalViewInfo;
struct FFloatingLight;

// Paper pictures belong to the day fleet. Four contacts can be seen
// in either light. No matching by nearest world coordinate or actor name.
struct FRiverWish
{
    static constexpr int32 Count=4;
    static constexpr int32 Chart=23;
    static constexpr int32 FirstLeaf=3; // The print shop owns leaves 0..2.
    static FString SavePath(bool bPrevious=false);
    static int32 ReadBook(int32& Last,bool bPrevious=false);
    void OpenBook();
    // A reply never creates a page. Old Reed books remain byte-compatible.
    int32 EchoMask=0,Follow=INDEX_NONE;
    bool bEchoStored=true;
    bool HasEcho(int32 I) const {return HasRead(I) && (EchoMask & (1<<I))!=0;}
    int32 EchoCount() const;
    void Reply(int32 I);
    static const TCHAR* Memory(int32 I);
    static int32 Echoes(bool bPrevious=false);
    void File();
    int32 LastRead=INDEX_NONE;
    bool bStored=true;
    int32 ReadCount() const;
    int32 Waypoint(const ARiverRunner& P,FVector& World) const;
    static int32 Index(int32 Lamp);
    static const TCHAR* Model(int32 Kind);
    static const TCHAR* Title(int32 Kind);
    static const TCHAR* Author(int32 Kind);
    static const TCHAR* Line(int32 Kind,int32 Column);

    bool Held() const{return Kind!=INDEX_NONE;}
    bool Holds(const FFloatingLight& L) const;
    bool HasRead(int32 I) const{return I>=0 && I<Count && (ReadMask & (1<<I))!=0;}
    int32 Nearest(const ARiverRunner& Player) const;
    bool Read(ARiverRunner& Player);
    bool LetPass(bool Push);
    void Close();
    void Step(ARiverRunner& Player,float Dt,bool bSteer);
    void View(const ARiverRunner& Player,FMinimalViewInfo& Out) const;
    void Pose(const ARiverRunner& Player,URiverMotion& M,float Dt) const;
    float Lift() const;
    float Reach() const;
    float Fold() const;
    float Fingers() const;
    float Framing() const;
    float Words() const;
    FVector Handle() const;
    FVector Along() const{return Course;}
    FTransform Place() const;
    static FFloatingLight* Find(const ARiverRunner& Player,int32 Mark);
    static bool Available(const ARiverRunner& Player,int32 Mark);
    int32 Kind=INDEX_NONE,ReadMask=0,Times=0,Sent=0;
    double Age=0.,Drift=-1.;
private:
    double StartYaw=0.,Swing=0.;
    FTransform First=FTransform::Identity;
    FVector Course=FVector::ForwardVector;
    FVector Lead=FVector::ZeroVector;
    bool bReturn=false,bWet=false,bLoose=false,bReplied=false,bFiled=false;
    double Side=1.;
};
