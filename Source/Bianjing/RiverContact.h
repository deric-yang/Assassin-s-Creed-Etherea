#pragma once
#include "CoreMinimal.h"

// Game thread supplies the target in component space. The proxy owns a
// plain copy for evaluation and never follows a pointer to a scene actor.
struct FRiverContact
{
    FVector Target=FVector::ZeroVector;
    FVector Hinge=FVector::ZeroVector;
    FVector Pad=FVector::ZeroVector;
    // Bone axes vary by model. The static hull is measured in bind space,
    // relative to the wrist. The back cover supplies the contact plane.
    struct FPadSample
    {
        float X,Y,Z,Fore;
        double Along(const FVector& Palm,const FVector& Change) const
        {
            return X*(Palm.X+Fore*Change.X)+Y*(Palm.Y+Fore*Change.Y)+Z*(Palm.Z+Fore*Change.Z);
        }
        FVector Bent(const FQuat& Wrist,const FQuat& Sleeve) const
        {
            const FVector V(X,Y,Z);
            return FMath::Lerp(Wrist.RotateVector(V),Sleeve.RotateVector(V),double(Fore));
        }
    };
    TConstArrayView<FPadSample> ContactHull;
    FVector PaperNormal=FVector::ZeroVector;
    FQuat Attitude=FQuat::Identity;
    float Weight=0.f,LeanIn=0.f;
    bool bAim=false,bArc=false,bStream=false;

    void Lead(FVector Location,FVector Plane,FQuat Rotation,float Strength,bool bViaArc=false,FVector Contact=FVector::ZeroVector)
    {
        ContactHull={};
        Target=Location;Hinge=Plane;Attitude=Rotation;Pad=Contact;
        Weight=Strength;bAim=true;bArc=bViaArc;bStream=false;
    }
    // Heron's open hand is +X on the left, -X on the right. In mesh
    // bind space +Y runs up the thumb and -Z faces out from the palm.
    // Keep the thumb on top while both pads turn towards the same object.
    static FVector BowlPad(int32 Side)
    {
        return FVector(Side?-9.35:9.35,.38,-2.89);
    }
    static FVector PinchPad(int32 Side)
    {
        return Side?FVector(-8.878151,3.373262,-5.104595):FVector(8.714495,3.729565,-5.716847);
    }
    void Cradle(int32 Side,FVector Pin,FVector PadOffset,float Strength,double Rise,
                double Across=.16,double Cup=.25,double Turn=0.)
    {
        const double D=Side?-1.:1.;
        const FVector Fingers(-Across*D,1.,Rise);
        const FVector Palm(-D,-.058,Cup);
        const FQuat Yaw(FVector::UpVector,Turn);
        const FQuat Q=(Yaw*FRotationMatrix::MakeFromXZ(D*Fingers,-Palm).ToQuat()).GetNormalized();
        const FVector Wrist=Pin-Q.RotateVector(PadOffset);
        // The crook goes backwards as the object nears the ground.
        // UE's SmoothStep requires ascending endpoints. Descending ones
        // turn a continuous reach into a one-frame pole flip at shoulder height.
        const double Low=1.-FMath::SmoothStep(48.,138.,Wrist.Z);
        Lead(Wrist,FVector(D*(.59-.29*Low),-.30-.72*Low,-1.+.49*Low),Q,Strength,true,PadOffset);
    }
    void Grip(FVector Location,FVector Offset,float Strength)
    {
        ContactHull={};
        Target=Location;Pad=Offset;
        Weight=Strength;bAim=false;bArc=false;bStream=false;
    }
};
