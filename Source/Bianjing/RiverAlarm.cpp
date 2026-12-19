#include "RiverWard.h"
#include "RiverCrowd.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverKin.h"
#include "RiverSteel.h"
#include "Components/SkeletalMeshComponent.h"

bool ARiverWard::Shying(int32 I)const
{
    return Flights.Contains(I);
}
bool ARiverWard::FamilyStop(int32 I)const
{
    const FFlight* F=Flights.Find(I);
    return F && F->Paired;
}
void ARiverWard::RunAway(FVector At,bool OnDuty)
{
    ARiverCrowd* C=Player->Crowd.Get();
    if(!C)return;
    int32 VoiceAt=INDEX_NONE;
    double VoiceCost=951.;
    const FVector Aim=Player->GetActorForwardVector();
    FCollisionQueryParams Ears(SCENE_QUERY_STAT(CivilianRoute),false,Player);
    auto& People=C->Locals;
    for(int I=0;I<People.Num();I++)
    {
        auto& N=People[I];
        if(!N.bLoaded || !N.Body || !N.Motion || N.Boat>=0 || N.Seat>0. || N.Cart.bActive ||
           !N.WorkSteps.IsEmpty() || !N.WorkClip.IsNone() || N.Serial>=231 ||
           (N.Serial>=173 && N.Serial<=179) || N.Serial==201 || N.Serial==202)continue;
        const bool Pair=N.Link.Group!=INDEX_NONE && C->Kin.Pairs.IsValidIndex(N.Link.Group);
        const int Mate=Pair?C->Kin.Pairs[N.Link.Group].Member[N.Link.bLead?1:0]:INDEX_NONE;
        const bool Held=Pair && N.Link.Weight>.82f;
        if(Pair && !N.Link.bLead)continue;
        const FVector Mid=Pair?(N.Ground+People[Mate].Ground)*.5:N.Ground+FVector(N.Sidestep,0.);
        if(FMath::Abs(Mid.Z+92.-At.Z)>144.)continue;
        const FVector Offset=Mid-At;
        const double D=Offset.Size2D();
        if(D>739. || !Clear(At+FVector(0,0,43),Mid+FVector(0,0,116)))continue;
        auto Prolong=[&](int Key)
        {
            if(FFlight* F=Flights.Find(Key))
            {
                F->Seen=At;F->Hold=FMath::Max(F->Time+1.736,F->Hold);
                return true;
            }
            return false;
        };
        if(Prolong(I))
        {
            if(Pair)Prolong(Mate);
            continue;
        }
        // A family keeps its spacing and turns together. Both lanes must
        // be clear, and a retreat may not end on a drop into the river.
        const FVector Away=Offset.GetSafeNormal2D(UE_SMALL_NUMBER,-Aim);
        const double Forward=Aim.Dot(Away);
        const bool Shop=!N.bWalking && N.Stops.Num()<2;
        const double Reach=Shop?94.:FMath::Clamp(413.-.43*D,109.,327.);
        const FVector Aside=FVector::UpVector.Cross(Aim);
        const double Side=(Aside.Dot(Away)>0.)?1.:-1.;
        const FVector Desired=(Away+Aside*Side*FMath::Max(.03,Forward)*1.32).GetSafeNormal2D();
        FVector EscapeDir=FVector::ZeroVector;
        double Found=0.;
        for(const double Turn:{0.,29.,-33.,58.,-63.,87.,-90.,113.,-123.})
        {
            const FVector Direction=Desired.RotateAngleAxis(Turn,FVector::UpVector);
            double Room=Reach;
            const double Extra=Held?FVector::Dist2D(Mid,N.Ground)*.84:0.;
            for(int M:{I,Mate})
            {
                if(M==INDEX_NONE)continue;
                const FVector Begin=Pair?People[M].Ground:Mid;
                const FVector Height=Begin+FVector(0,0,92.);
                FHitResult Wall;
                if(GetWorld()->SweepSingleByChannel(Wall,Height,Height+Direction*Room,FQuat::Identity,ECC_Pawn,
                    FCollisionShape::MakeCapsule(23.7f,67.f),Ears))
                    Room=FMath::Max(0.,Wall.Distance-3.-Extra);
                if(Room<26.)continue;
                const FVector End=Begin+Direction*Room;
                FHitResult Floor;
                if(!GetWorld()->LineTraceSingleByChannel(Floor,End+FVector(0,0,28.),End-FVector(0,0,28.),ECC_Pawn,Ears) ||
                    Floor.ImpactNormal.Z<.84 || FMath::Abs(Floor.ImpactPoint.Z-Begin.Z)>13.)Room=0.;
            }
            const double Progress=(Offset+Direction*Room).Size2D()-D;
            const double Space=FVector::Dist2D(Mid+Direction*Room,At+Aim*141.);
            double Score=Progress+.31*Room-.51*FMath::Abs(Turn)-FMath::Max(0.,137.-Space);
            if(Score>Found && Room>23.)
            {
                EscapeDir=Direction*Room;Found=Score;
                if(Score>Reach*1.02)break;
            }
        }
        const double Yaw=EscapeDir.IsNearlyZero()?(-Away).Rotation().Yaw:EscapeDir.Rotation().Yaw;
        const double Delay=FMath::Min(.39,.015+D*.000323)+Seed.FRandRange(.0,.085);
        const double Pace=Seed.FRandRange(173.f,224.f)*(Held?.82:1.);
        const double Hang=Delay+FMath::Max(2.11,EscapeDir.Size()/Pace+.92)+Seed.FRandRange(.0,.7);
        const double TurnAsOne=FRotator::NormalizeAxis(Yaw-N.Yaw);
        for(int J:{I,Mate})
        {
            if(J==INDEX_NONE)continue;
            auto& Person=People[J];
            auto& F=Flights.Add(J);
            F.Home=Person.Ground;
            F.Offset=EscapeDir;
            F.Seen=At;F.Tilt=0.;
            F.Arm=Held?Person.Ground-Mid:FVector::ZeroVector;
            F.Origin=Person.Yaw;
            F.Yaw=Held?TurnAsOne:FRotator::NormalizeAxis(Yaw-Person.Yaw);
            F.Speed=Pace;
            F.Paired=Pair;
            F.Frozen=EscapeDir.SizeSquared()<25.;
            F.Side=Pair?(Person.Link.bLead?0:1):Person.Canopy.IsNone()?Seed.RandRange(0,1):0;
            F.Delay=Delay;F.Hold=Hang;
            F.Old=Person.Gesture;
            Person.SpeakLeft=0;
            ++Frightened;
        }
        if(Pair)++Escorted;
        const double Cost=D-(Pair?181.:0.)+(Shop?48.:0.);
        if(Cost<VoiceCost){VoiceCost=Cost;VoiceAt=I;}
    }
    if(VoiceAt!=INDEX_NONE && !OnDuty && LastScare<=0.)
    {
        const auto& N=People[VoiceAt];
        const bool Woman=N.Kind=="Matron" || N.Kind=="ReedGirl" || N.Kind=="Embroiderer" || N.Kind=="Herbalist" ||
            N.Kind=="SilkDyer" || N.Kind=="Hostess";
        int32 Key=N.Link.bLead?(Woman?8:9):Seed.RandRange(0,1)+(Woman?4:6);
        if(Key==LastFright && Key<8)Key^=1;
        LastFright=Key;
        Voice(Key,N.EyesWorld(),N.Personal);
        LastScare=3.51;
    }
}
void ARiverWard::Escape(float Dt)
{
    if(Flights.IsEmpty() || !Player->Crowd)return;
    auto& People=Player->Crowd->Locals;
    for(auto It=Flights.CreateIterator();It;++It)
    {
        FFlight& F=It.Value();
        FResident& N=People[It.Key()];
        F.Time+=Dt;
        const double T=F.Time-F.Delay;
        if(T<0.)continue;
        const double A=FMath::Max(.13,F.Offset.Size2D()/F.Speed),B=A*1.43;
        const double Away=FMath::SmoothStep(.132,A+.22,T);
        const double Home=FMath::SmoothStep(F.Hold+.36,F.Hold+B+.37,T);
        const double Facing=FMath::SmoothStep(.032,.398,T)-FMath::SmoothStep(A+.311,A+.857,T);
        const double Look=FMath::SmoothStep(A+.4,A+.81,T)*(1.-FMath::SmoothStep(F.Hold-.03,F.Hold+.53,T));
        const double TurnBack=FMath::SmoothStep(F.Hold+.016,F.Hold+.431,T)*(1.-FMath::SmoothStep(F.Hold+B+.12,F.Hold+B+.51,T));
        const double BackAngle=FRotator::NormalizeAxis(F.Yaw+180.);
        F.Tilt=F.Yaw*Facing+BackAngle*(.79*Look+TurnBack);
        const FVector Was=N.Ground;
        N.Ground=F.Home+F.Offset*(Away-Home)+F.Arm.RotateAngleAxis(F.Tilt,FVector::UpVector)-F.Arm;
        N.Yaw=F.Origin+F.Tilt;
        F.Motion=FVector::Dist2D(N.Ground,Was)/FMath::Max(.0001f,Dt);
        Retreated=FMath::Max(Retreated,FVector::Dist2D(N.Ground,F.Home));
        F.Cover=FMath::SmoothStep(.0,.221,T)*(1.-FMath::SmoothStep(F.Hold-.63,F.Hold+.1,T));
        if(!F.Counted && F.Cover>.75){F.Counted=true;++Shielded;}
        if(T>=F.Hold+B+.54)
        {
            N.Ground=F.Home;N.Yaw=F.Origin;N.Gesture=F.Old;
            N.Motion->Hands[F.Side]=FRiverContact{};
            It.RemoveCurrent();
        }
    }
}
bool ARiverWard::React(FResident& N,int32 I,float Dt)
{
    FFlight* F=Flights.Find(I);
    if(!F)return false;
    const bool Moving=F->Motion>13.;
    const bool Child=N.bChild;
    FName Act=Moving?(Child && F->Motion>181.?"Jog":"Walk"):"Rest";
    N.Gesture=Act;
    if(F->Paired)
    {
        N.Link.Pace=F->Motion;
        Player->Crowd->Kin.Place(N,Dt);
    }
    else
    {
        N.Body->SetWorldLocationAndRotation(N.Ground+FVector(N.Sidestep,0.),FRotator(0,N.Yaw-90,0));
        N.Motion->bLane=N.Motion->bFlow;
        N.Motion->WalkPlane=FVector::ZeroVector;
        const float Pace=Moving?FMath::Clamp(float(F->Motion)/FMath::Max(1.f,N.Motion->Nominal(Act)),.39f,1.872f):1.f;
        N.Motion->Pose(Act,Dt,Pace,.181f);
    }
    N.Motion->Look(F->Seen+FVector(0.,0.,39.),F->Cover*.72,Dt);
    // The unused hand covers the eyes. Use the height of the animated
    // head; a fixed adult target leaves a child's arm overextended.
    const double Side=F->Side==0?1.:-1.;
    const FVector Head=N.Body->GetSocketTransform(TEXT("Head"),RTS_Component).GetLocation();
    const FVector Wrist=Head+FVector(14.2*Side,16.5,3.0)*N.Stature;
    const FVector Plane(.82*Side,.36,-1.);
    const FQuat Palm=FRotationMatrix::MakeFromXY({-.44,.043*Side,.89*Side},{-.94*Side,.11,.19}).ToQuat();
    N.Motion->Hands[F->Side].Lead(Wrist,Plane,Palm,F->Cover,true);
    return true;
}
