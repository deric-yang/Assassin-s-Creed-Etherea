#include "RiverRetrieval.h"
#include "RiverEaves.h"
#include "RiverJoinery.h"
#include "RiverJournal.h"
#include "RiverMotion.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "ProceduralMeshComponent.h"

namespace RiverFind
{
    static constexpr double Hairpin=.343;
    static const FVector Hinge(20.84,.0,32.122),Ring(-43.437,.0,3.667);

    void Measure(FBianCache& C,const FBianArticle& Item,const River::FHandwork& Piece)
    {
        check(!Piece.P.IsEmpty());
        const bool Long=Item.Key==TEXT("MarshBlade"),Folded=Item.Key==TEXT("BankMantle");
        C.bPaper=Item.Form==TEXT("Sheet") || Item.Form==TEXT("Ledger");
        const bool Flat=C.bPaper || Item.Kind<=1;
        const FQuat Rotation=Long?FQuat(FVector::XAxisVector,-UE_DOUBLE_HALF_PI):Folded?FQuat::Identity:
            FQuat(FVector::ZAxisVector,UE_DOUBLE_HALF_PI)*FQuat(FVector::XAxisVector,Flat?UE_DOUBLE_HALF_PI:.0);
        FBox Bounds(ForceInit);
        for(const auto& P:Piece.P)Bounds+=Rotation.RotateVector(P);
        const double Scale=Long || Folded?1.:
            FMath::Min(C.bChest?31.:25.,Bounds.GetSize().GetMax())/FMath::Max(1.,Bounds.GetSize().GetMax());
        ensureMsgf(!Long || (Bounds.GetExtent().Y<71.44 && Bounds.GetExtent().X<17.71),TEXT("Sword no longer fits in the silk lining"));
        const FVector Half=Bounds.GetExtent()*Scale;
        const FVector Centre(.0,.0,(C.bChest?29.661:30.414)+Half.Z);
        C.Mounted=FTransform(Rotation,Centre-Scale*Bounds.GetCenter(),FVector(Scale));
        if(C.bChest)return;
        // Pick a point on each side of the actual object, not the corner
        // of its bounding box. Stay below projecting handles on the cup.
        for(int I:{0,1})
        {
            const double Side=I?1.:-1.;
            const FVector Wish=Centre+FVector(-Half.X*(C.bPaper?.93:.433),Half.Y*Side,C.bPaper?.17:Half.Z*.013);
            double Best=MAX_dbl;
            for(const auto& P:Piece.P)
            {
                const auto Vertex=C.Mounted.TransformPosition(P);
                const double Gap=FVector::DistSquared(Vertex,Wish);
                if(Gap<Best){Best=Gap;C.Edge[I]=Vertex;}
            }
            check(C.Edge[I].Y*Side>0.);
        }
    }

    FHandling::FHandling(const FBianCache& Deposit,const ARiverEaves& H):C(Deposit)
    {
        const bool Held=H.Journal.Satchel.Contains(C.Key);
        if(C.Site!=H.Selected)
        {
            Rise=Held?1.:0.;
            return;
        }
        if(H.Start<0.f || !Held)return;
        // A quick answer is accepted during the step-in. Lower the knee
        // before reaching even if the player has already pressed the key.
        Elapsed=H.Act-FMath::Max(1.514f,H.Start);
        const double Since=Elapsed;
        if(C.bChest)
        {
            Rise=FMath::SmoothStep(Hairpin,1.09,Since);
            Lean=FMath::SmoothStep(.0,.317,Since)*(1.-FMath::SmoothStep(.653,1.107,Since));
            Reach=FMath::SmoothStep(.0,.321,Since)*(1.-FMath::SmoothStep(.606,.989,Since));
            return;
        }
        const double Depart=H.Exit<.0f?.0:FMath::SmoothStep(.0,.531,double(H.Act-H.Exit));
        Reach=FMath::SmoothStep(.026,.463,Since)*(1.-Depart);
        const double Up=FMath::SmoothStep(.496,1.164,Since);
        Lean=(1.-.437*Up+(C.bPaper?.41*(1.-Up):.0))*FMath::SmoothStep(.0,.427,Since)*(1.-Depart);
        Lift=Up*(1.-Depart);
        const double Draw=FMath::SmoothStep(.568,1.204,Since)*(1.-Depart);
        const double Swing=FMath::Sin(Since*1.973)*.47*Lift;
        const double Pitch=(C.bPaper?.514:.179)*Draw+.014*Swing;
        const FQuat Rot(FVector::YAxisVector,-Pitch);
        const FVector Pivot=(C.Edge[0]+C.Edge[1])*.5;
        const FVector Shift(-(C.bPaper?7.82:15.82)*Draw,.36*Swing,24.7*Lift+Swing);
        Move=FTransform(Rot,Shift+Pivot-Rot.RotateVector(Pivot));
    }

    FRotator FHandling::Angle() const
    {
        // Back stops: allow the lid to settle, not to travel through
        // the stone wall behind the longest case.
        return FRotator(-92.3*Rise-.634*FMath::Sin(Rise*UE_DOUBLE_PI),0.,0.);
    }

    FVector FHandling::Contact(int32 I) const
    {
        const auto Local=C.bChest?Hinge+Angle().RotateVector(Ring):Move.TransformPosition(C.Edge[I]);
        return C.Origin+FRotator(0.,C.Facing,0.).RotateVector(Local);
    }

    void FHandling::Arms(URiverMotion& M,const FTransform& Skin,float Kneel) const
    {
        for(int I:{0,1})
        {
            auto& Hand=M.Hands[I];
            const double D=I?-1.:1.;
            if(C.bChest && !I)
            {
                Hand.Cradle(0,FVector(23.,27.,61.),FRiverContact::BowlPad(0),Kneel,-.61,.09,-.23);
                continue;
            }
            const FVector Touch=Skin.InverseTransformPosition(Contact(I));
            const FVector Rest(I?-15.:22.,31.,54.);
            // Approach the sides from just above them, rather than
            // sweeping through the tabletop with an open palm.
            const double Bend=FMath::Sin(Reach*UE_DOUBLE_PI);
            const FVector Target=FMath::Lerp(Rest,Touch,Reach)+FVector(3.18*D*Bend,2.62*Bend,6.942*Bend);
            if(C.bChest)
                Hand.Cradle(I,Target,FVector(-15.48,2.23,-.15),Kneel,-.73-.414*Lean+Rise*.53,.417,-.27);
            else
            {
                if(C.bPaper)
                {
                    const FVector Pad=FMath::Lerp(FVector(14.14*D,2.32,-.332),FRiverContact::PinchPad(I),Corners());
                    Hand.Cradle(I,Target,Pad,Kneel,-.538-.776*Lean+1.094*Lift,.192,-.062+.112*Lift);
                }
                else
                {
                    // The rim and the foot have different radii. Roll the grip
                    // from the fingertips towards the palms as the wrists rise.
                    const FVector Pad=C.Key==TEXT("CraneCup")?
                        FVector(12.83*D,1.02,-2.507+.035*D+.296*Lift):
                        C.Key==TEXT("PlumVase")?
                        FVector(13.43*D,1.293,-2.381+.058*D+(.272-.04*D)*Lift):
                        FVector(13.79*D,1.536,-1.013);
                    Hand.Cradle(I,Target,Pad,Kneel,-.729-.624*Lean+.486*Lift,.258,-.233+.413*Lift);
                }
            }
        }
        M.Hands[1].LeanIn=float(Lean*Kneel);
    }

    void FHandling::Update(FBianCache& Deposit,ARiverEaves& H) const
    {
        if(C.bChest)
        {
            if(C.Lid && !FMath::IsNearlyEqual(C.Raise,float(Rise),.000001f))
                C.Lid->SetRelativeRotation(Angle());
            Deposit.Raise=float(Rise);
        }
        else if(C.Relic && (Elapsed>0. || C.Handling>0.f))
            C.Relic->SetRelativeTransform(C.Mounted*Move);
        if(H.Player && H.Player->Sound && H.Exit<0.f && Elapsed>=.0)
        {
            const FVector At=C.Origin+FVector(0.,0.,37.);
            auto On=[&](double T,FName Sample,float Volume)
            {
                if(C.Handling<float(T) && float(Elapsed)>=float(T))H.Player->Sound->Theatre(Sample,At,Volume);
            };
            if(C.bChest)
            {
                On(Hairpin,"Pack",.279f);
                On(.646,"Handles",.176f);
                On(1.017,"Rustle",.212f);
            }
            else if(C.bPaper)On(.46,"PaperPull",.137f);
            else On(.47,"Rustle",.231f);
        }
        Deposit.Handling=float(Elapsed);
    }
}
