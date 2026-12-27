#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
struct FVisitor;
namespace River::Banquet
{
FString Reading(const ARiverEaves& H,int32 Number);
void Gather(ARiverEaves& H);
bool Speak(ARiverEaves& H,int32 Which=INDEX_NONE);
bool InRoom(const FVisitor& N,double Distance,double Height);
void Serve(ARiverEaves& H,FVisitor& N);
void Attend(const FVisitor& N,double Time,FVector& At,FRotator& Facing,FName& Pose,float& Rate);
}
