#include "RiverKin.h"
#include "RiverWard.h"
#include "RiverCrowd.h"
#include "RiverTraffic.h"
#include "RiverMotion.h"
#include "RiverAssets.h"
#include "RiverLaneShow.h"
#include "RiverPool.h"
#include "RiverTraverse.h"
#include "RiverMode.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"

namespace
{
    const FName Poses[]={"Rest","Walk","Jog","Skitter","Cheer","Nod","Point","Wave","Call","Talk","Pause"};

    bool LoadProfile(FLinkPose& Out,const FString& Name,const TSharedPtr<FJsonObject>& Data)
    {
        if(!Data || !Data->HasField(Name))return false;
        const auto& Entry=Data->GetObjectField(Name);
        const auto Get=[](const TArray<TSharedPtr<FJsonValue>>& A)
        {
            return FVector(A[0]->AsNumber(),A[1]->AsNumber(),A[2]->AsNumber());
        };
        Out.Wrist=Get(Entry->GetArrayField(TEXT("wrist")));
        Out.Pole=Get(Entry->GetArrayField(TEXT("pole")));
        Out.Offset=Get(Entry->GetArrayField(TEXT("offset")));
        const auto& Q=Entry->GetArrayField(TEXT("orientation"));
        Out.Palm=FQuat(Q[0]->AsNumber(),Q[1]->AsNumber(),Q[2]->AsNumber(),Q[3]->AsNumber()).GetNormalized();
        return true;
    }
}

FHandInHand::FSample FHandInHand::At(double Cursor) const
{
    const int32 Begin=FMath::FloorToInt(Cursor);
    const FSample& A=Steps[Begin%Steps.Num()];
    const FSample& B=Steps[(Begin+1)%Steps.Num()];
    const double T=Cursor-Begin;
    FSample R;
    for(int j=0;j<2;++j)
    {
        R.XY[j]=FMath::Lerp(A.XY[j],B.XY[j],T);
        R.Heading[j]=A.Heading[j]+T*FRotator::NormalizeAxis(B.Heading[j]-A.Heading[j]);
        R.Action[j]=T>.5?B.Action[j]:A.Action[j];
    }
    R.Held=FMath::Lerp(A.Held,B.Held,float(T));
    return R;
}

void FRiverKin::Start(ARiverCrowd& C)
{
    const auto Hands=River::Read(TEXT("Clasp"));
    const auto Tracks=River::Read(TEXT("Households"));
    const auto Cups=River::Read(TEXT("Cups"));
    if(!Tracks || !Hands)return;
    Hz=Tracks->GetNumberField(TEXT("rate"));
    for(const auto& Part:Tracks->GetArrayField(TEXT("programmes")))
    {
        const auto& Row=Part->AsObject();
        int32 Id=Row->GetIntegerField(TEXT("first"));
        FHandInHand Pair;
        bool Ready=true;
        for(int j=0;j<2;++j)
        {
            int32 Index=C.Locals.IndexOfByPredicate([Id,j](const FResident& N){return N.Serial==Id+j;});
            if(Index==INDEX_NONE){Ready=false;break;}
            auto& N=C.Locals[Index];
            if(!N.bFamily || !N.bLoaded || !N.Expression.bFace || !N.Body ||
               !N.Body->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("Clasp")) ||
               !LoadProfile(N.Link.Fit,N.Kind,Hands))
            {
                Ready=false;
                break;
            }
            Pair.Member[j]=Index;
        }
        if(!Ready)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN family B%d unavailable"),Id);
            continue;
        }
        const auto& Frames=Row->GetArrayField(TEXT("frames"));
        Pair.Steps.Reserve(Frames.Num());
        for(const auto& V:Frames)
        {
            const auto& A=V->AsArray();
            if(A.Num()!=9){Ready=false;break;}
            auto& S=Pair.Steps.Emplace_GetRef();
            for(int j=0;j<2;++j)
            {
                S.XY[j]=FVector2D(A[j*4]->AsNumber()*100.,A[j*4+1]->AsNumber()*100.);
                S.Heading[j]=A[j*4+2]->AsNumber();
                const int K=FMath::RoundToInt(A[j*4+3]->AsNumber());
                S.Action[j]=Poses[FMath::Clamp(K,0,int(UE_ARRAY_COUNT(Poses))-1)];
            }
            S.Held=A[8]->AsNumber();
        }
        if(!Ready || Pair.Steps.IsEmpty())continue;
        const int32 Group=Pairs.Num();
        for(int j=0;j<2;++j)
        {
            auto& N=C.Locals[Pair.Member[j]];
            N.Link.Group=Group;
            N.Link.bLead=j==0;
            if(j==1 && LoadProfile(N.Link.Offer,N.Kind,Cups))
                N.Link.Span=Cups->GetObjectField(N.Kind)->GetNumberField(TEXT("span"));
            N.Ground=FVector(Pair.Steps[0].XY[j],.9);
            N.Initial=N.Ground;
            N.Yaw=Pair.Steps[0].Heading[j];
            N.Link.Weight=Pair.Steps[0].Held;
        }
        Pairs.Add(MoveTemp(Pair));
    }
    Total=Pairs.Num();
    UE_LOG(LogTemp,Display,TEXT("BIAN households %d"),Total);
}

void FRiverKin::Advance(ARiverCrowd& C,ARiverRunner& P,float Dt)
{
    const auto At=P.GetActorLocation();
    for(FHandInHand& G:Pairs)
    {
        if(P.Ward.IsValid() && P.Ward->FamilyStop(G.Member[0]))continue;
        auto& A=C.Locals[G.Member[0]];
        auto& B=C.Locals[G.Member[1]];
        const bool Approaching=B.Serial==224 && P.Fair && P.Fair->Game==ELaneGame::Wheel &&
            B.SpeakLeft>0 && FVector::DistSquared2D(B.Ground,P.Fair->Base)>127.*127.;
        const bool Talking=!Approaching && (C.Breeze.With(G.Member[0]) || A.SpeakLeft>0 || B.SpeakLeft>0 ||
            (C.WaitingForReply() && (C.Current==G.Member[0] || C.Current==G.Member[1])));
        // Wait as a pair, before either body reaches a stationary visitor.
        // Do not strand the other member on the inside of the turn.
        const auto Here=G.At(G.Phase);
        bool Halt=false;
        if(FMath::Abs(At.Z-90.)<140. && !P.bTitle)
        {
            for(int j=0;j<2;++j)
            {
                const FVector2D V(At);
                const double Close=FVector2D::Distance(V,Here.XY[j]);
                if(Close>224.)continue;
                const FVector2D Next=G.At(G.Phase+Hz*(G.bBlocked?.72:.58)).XY[j];
                const FVector Ray(Next-Here.XY[j],0.);
                const FVector Offset(V-Here.XY[j],0.);
                if(FVector::DotProduct(Offset,Ray)>1. && FMath::PointDistToSegment(Offset,FVector::ZeroVector,Ray)
                   <(j==0?71.:60.)+(G.bBlocked?18.:0.))
                    Halt=true;
            }
        }
        const FMarketCart* Passing=nullptr;
        if(C.Traffic && !Talking)
        {
            const auto Next=G.At(G.Phase+Hz*.62);
            for(const FMarketCart& Cart:C.Traffic->Carts)
            {
                if(!Cart.HoldAtCurb(Here.XY,Next.XY))continue;
                Passing=&Cart;
                Halt=true;
                G.TrafficWait+=Dt;
                break;
            }
        }
        if(Halt && !G.bBlocked)++G.Stops;
        G.bBlocked=Halt;
        if(Halt)G.Waiting=.25f;
        else G.Waiting=FMath::Max(0.f,G.Waiting-Dt);
        // Give an approaching reader a chance to speak. Stop together
        // before the fork in the lane. During a solo errand the child
        // keeps moving until both are again within sight of one another.
        const bool Called=P.Traverse && P.Bookmark==FRiverWish::Chart &&
            P.Traverse->Wish.HasRead(P.Traverse->Wish.Follow) && B.Serial==FRiverBreeze::Child(P.Traverse->Wish.Follow) &&
            P.Mode==ERunnerMove::Free && FMath::Abs(At.Z-92.)<61. &&
            FVector2D::DistSquared(Here.XY[0],Here.XY[1])<170.*170. &&
            FVector2D::DistSquared(Here.XY[1],FVector2D(At))<312.*312. &&
            FVector2D::DistSquared(Here.XY[0],FVector2D(At))<358.*358.;
        const bool Rest=Talking || G.Waiting>0 || P.bTitle || Called;
        G.Speed=FMath::FInterpConstantTo(G.Speed,Rest?0.:1.,double(Dt),Talking || Called?8.47:Rest?5.91:3.49);
        G.Age+=Dt*G.Speed;
        G.Phase+=Hz*Dt*G.Speed;
        if(G.Phase>=G.Steps.Num())
        {
            G.Phase=FMath::Fmod(G.Phase,double(G.Steps.Num()));
            ++G.Laps;
        }
        const auto Row=G.At(G.Phase);
        if(A.Link.Weight<.998 && Row.Held>=.998)++G.Joined;
        const bool Along=FVector2D::DistSquared(Here.XY[0],Row.XY[0])>FMath::Square(33.*Dt);
        const double Stride=FMath::Sin(G.Age*5.97);
        const FVector Swing(0.,(Along?1.43:.37)*Stride,.46*FMath::Cos(G.Age*5.97));
        for(int j=0;j<2;++j)
        {
            FResident& N=j==0?A:B;
            const FVector Goal(Row.XY[j],.9);
            const double Travel=FVector::Dist2D(Goal,N.Ground);
            N.Travel+=Travel;
            N.Ground=Goal;
            N.Link.Weight=Row.Held;
            N.Link.Sway=Swing;
            N.Link.Pace=Dt>1.e-5?Travel/Dt:0.;
            N.bWalking=N.Link.Pace>6.f;
            N.Yaw=Row.Heading[j];
            const FResident& Mate=j==0?B:A;
            // A child checks back more frequently than their guardian.
            // Short glances are staggered so that the return look follows.
            const double Period=j==0?6.84:4.95;
            const double T=FMath::Fmod(G.Age+N.Link.Group*.83+(j==0?.28:1.349),Period);
            const double Check=FMath::SmoothStep(.24,.76,T)*(1.-FMath::SmoothStep(1.739,2.24,T));
            // The exchange is between the child and the adult. They
            // only address the passerby when heard apart. Let the
            // speaker find their partner's eyes before the reply.
            const bool Visitor=Talking && C.Current==G.Member[j] && C.Listening>0.f &&
                FVector2D::DistSquared(Row.XY[0],Row.XY[1])>205.*205.;
            const FVector Gaze=Visitor?At+FVector(0.,0.,66.):Mate.EyesWorld();
            const double Weight=Visitor?.91:Talking?(N.SpeakLeft>0?.995:.887):Check*(N.bWalking?.72:1.);
            if(C.Breeze.With(G.Member[j]))
                N.Motion->Look(C.Breeze.Look(Gaze,G.Member[j]),.96f,Dt);
            else if(N.Serial==224 && P.Fair && P.Fair->Game==ELaneGame::Wheel && !P.Fair->bQuitting && Row.Held<.001)
            {
                const FVector Seller=P.Fair->Base+FVector(99.,-42.,148.);
                const double Near=(1.-FMath::SmoothStep(118.,172.,FVector::Dist2D(N.Ground,P.Fair->Base)))*
                    FMath::SmoothStep(0.,.75,double(P.MoveDuration-P.MoveTime));
                const double Want=FRotator::NormalizeAxis((Seller-N.Ground).Rotation().Yaw-N.Yaw);
                const double Unwind=FMath::Clamp(Want,-37.,37.);
                N.Yaw+=Near*Unwind;
                N.Motion->Look(FMath::Lerp(Gaze,Seller,Near),FMath::Lerp(Weight,.87,Near),Dt);
            }
            else if(P.Fair && P.Fair->Pool && P.Fair->Pool->Interested(N))
            {
                const FVector Where=P.Fair->Pool->Casts?P.Fair->Pool->Dest:P.GetActorLocation()+FVector(-41.,-2.,27.);
                N.Motion->Look(Where,.891f,Dt);
            }
            else if(Called)N.Motion->Look(At+FVector(0.,0.,57.),.756f,Dt);
            else if(Passing)N.Motion->Look(Passing->Front+FVector(0.,0.,111.),.71f,Dt);
            else N.Motion->Look(Gaze,Weight,Dt);
            FName Pose=Row.Action[j];
            // Keep the authored step across low speeds at either end of
            // a run. A single frame of Rest here used to reset the arms.
            if(!N.bWalking && Rest)Pose="Rest";
            if(Talking && !N.bWalking)
            {
                Pose=N.SpeakLeft>0?"Talk":"Nod";
            }
            if(N.Gesture!=Pose)++N.StateChanges;
            N.Gesture=Pose;
        }
    }
}

bool FRiverKin::Place(FResident& N,float Dt) const
{
    if(N.Link.Group==INDEX_NONE)return false;
    const FCompanion& H=N.Link;
    N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0.,N.Yaw-90.,0.));
    const bool Stepping=N.Gesture=="Walk" || N.Gesture=="Jog" || N.Gesture=="Skitter" || N.Gesture=="Cheer";
    const float Tempo=Stepping?FMath::Clamp(H.Pace/FMath::Max(1.f,N.Motion->Nominal(N.Gesture)),0.f,1.88f):N.Timing;
    N.Motion->bLane=!FParse::Param(FCommandLine::Get(),TEXT("NoStreetSteps"));
    N.Motion->WalkPlane=FVector::ZeroVector;
    N.Motion->Pose(N.Gesture,Dt,Tempo,Stepping?.197f:.238f);
    // Pull clear along the open side of the grasp before swinging
    // either arm through. Lead() eases the target back onto the gait.
    const double W=FMath::Clamp(double(H.Weight),0.,1.);
    const double Open=1.-W*W*W*W*W*W;
    const FVector Release=H.bLead?FVector(-4.,6.,10.):FVector(6.,-4.,-8.);
    // Unhook the fingertips toward the open side before lifting the
    // hand away. This peaks below 9 mm, then returns to the gait path.
    const FVector Unhook=FVector(-4.77,-3.48,-.78)*(H.bLead?1.:-1.);
    const FVector Target=H.Fit.Wrist+H.Sway+Open*(Release+Unhook*FMath::Square(1.-Open));
    N.Motion->Hands[H.bLead?1:0].Lead(Target,H.Fit.Pole,H.Fit.Palm,H.Weight);
    if(FMath::Abs(H.Curl-H.Weight)>.005f)
    {
        N.Body->SetMorphTarget(TEXT("Clasp"),H.Weight,true);
        N.Link.Curl=H.Weight;
    }
    return true;
}
