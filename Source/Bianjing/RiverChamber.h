#pragma once
#include "CoreMinimal.h"

class ARiverEaves;
struct FVisitor;
namespace River::Chamber
{
// Costume data is immutable once decoded. Only the visible performer
// keeps a vertex staging area. The upper galleries share the same clock.
bool Ready(FVisitor& N,double Range,double Elevation,bool Focus);
void Bind(ARiverEaves& Hall,FVisitor& N);
float Phase(FVisitor& N,double Clock,float Dt,bool Focus);
void Frame(FVisitor& N,double Range,bool Focus);
}
