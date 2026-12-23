#include "RiverProbe.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverRetrieval.h"
#include "Components/SkeletalMeshComponent.h"
#include "RiverSteel.h"
#include "Components/PointLightComponent.h"
#include "ProceduralMeshComponent.h"

// A complete visit goes through movement, proximity selection, physical
// interaction and release. Never write to the player's journey.
void ARiverProbe::JournalGifts(float Dt)
{
    auto& H=*P->Eaves;
    auto& J=H.Journal;
    if(J.Caches.Num()!=17){Finish(false,TEXT("Wrong number of hiding places"));return;}
    if(Index==J.Caches.Num()+2)
    {
        Peak(TEXT("balance"),J.Change);
        Peak(TEXT("articles"),J.Satchel.Num());
        if(Name.Contains(TEXT("Catch")))
        {
#if WITH_EDITOR
            if(!FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Grasp.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
            {Finish(false,TEXT("No record of the grip"));return;}
#endif
            if(Traits.FindRef(TEXT("hold_frames"))<316. || Traits.FindRef(TEXT("ring_frames"))<39. ||
               Traits.FindRef(TEXT("hold_cm"))>.58 || Traits.FindRef(TEXT("ring_cm"))>.58)
            {Finish(false,TEXT("Fingertip lost contact"));return;}
        }
        Finish(J.Satchel.Num()==24 && J.Change==6 && Traits.FindRef(TEXT("chests"))==7. &&
            J.Dress==TEXT("CloudSilk") && J.Blade==TEXT("GoldKnife") && J.Charm==TEXT("Firefly"),
            TEXT("17 one-time pickups, seven hinged boxes, a failed purchase, three sales and equipment"));
        return;
    }
    const bool First=Index==0;
    const auto* C=J.Caches.IsValidIndex(Index-1)?&J.Caches[Index-1]:nullptr;
    const int32 Site=C?C->Site:J.Vendor;
    const auto& Spot=H.Sites[Site];
    const auto Id=C?Spot.Tag:First?FString(TEXT("Poor")):FString(TEXT("Market"));
    auto Miss=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Display,TEXT("BIAN gift %s %s mark=%s now=%s"),*Id,Why,
            *Spot.Mark.ToCompactString(),*P->GetActorLocation().ToCompactString());
        Finish(false,Id+TEXT(" ")+Why);
    };
    auto Next=[&](){++RouteStep;MarkSeconds=Seconds;};
    const float T=Seconds-MarkSeconds;
    if(!RouteStep)
    {
        Stand(Spot.Mark-FRotator(0.,Spot.Face,0.).Vector()*47.,Spot.Face);
        Next();return;
    }
    if(RouteStep==1)
    {
        if(T<.51f)return;
        if(H.Nearest()!=&Spot){Miss(TEXT("unreachable"));return;}
        OldReplies=J.Change;
        P->Use();
        if(H.Selected!=Site || H.Choices.Num()!=(C?1:3)){Miss(TEXT("interaction"));return;}
        Next();return;
    }
    if(RouteStep==2)
    {
        if(T<1.38f)return;
        Plate(0,Id);
        Next();return;
    }
    if(RouteStep==3)
    {
        if(T<.17f)return;
        P->ResponseOne();P->ResponseOne();
        if(C)
        {
            if(!J.Satchel.Contains(C->Key) || !J.Inactive(Site) || !H.Choices.IsEmpty() || J.Change!=OldReplies+(C->bChest?2:0))
            {Miss(TEXT("incorrect reward"));return;}
            if(C->bChest)Trait(TEXT("chests"));
        }
        else if(First)
        {
            if(H.Choices.Num()!=3 || J.Change!=4 || J.Satchel.Num()!=4 || J.Satchel.Contains(TEXT("CloudSilk")))
            {Miss(TEXT("insufficient funds"));return;}
        }
        else
        {
            if(H.Choices.Num()!=2 || J.Change!=13 || !J.Satchel.Contains(TEXT("CloudSilk")))
            {Miss(TEXT("paid twice"));return;}
        }
        Next();return;
    }
    if(RouteStep==4)
    {
        if(C && Name.Contains(TEXT("Catch")))
        {
            const auto Action=RiverFind::FHandling(*C,H);
            const auto* Body=P->GetMesh();
            const auto* M=Body?Cast<URiverMotion>(Body->GetAnimInstance()):nullptr;
            if(!M){Miss(TEXT("missing arms"));return;}
            const auto& Ref=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
            if(T>=.355f)Plate(0,Id+TEXT("Reach"));
            if(T>=.556f)Plate(0,Id+TEXT("Pluck"));
            if(T>=.881f)Plate(0,Id+TEXT("Rise"));
            for(int32 I:{0,1})
            {
                if(C->bChest && !I)continue;
                const auto& Hand=M->Hands[I];
                if(Hand.Weight<.999f || Action.Reach<.99999)continue;
                const FName Bone=I?"hand_r":"hand_l";
                const auto Base=Ref.GetBoneAbsoluteTransform(Body->GetBoneIndex(Bone)).GetRotation().Inverse();
                const auto Now=Body->GetSocketTransform(Bone);
                const auto Tip=Now.TransformPosition(Base.RotateVector(Hand.Pad));
                // Compare with the live part, independently of the solver.
                auto Aim=Action.Contact(I);
                if(C->bChest && C->Lid)Aim=C->Lid->GetComponentTransform().TransformPosition(FVector(-43.437,.0,3.667));
                if(!C->bChest && C->Relic)Aim=C->Relic->GetComponentTransform().TransformPosition(
                    C->Mounted.InverseTransformPosition(C->Edge[I]));
                const double Gap=FVector::Dist(Tip,Aim);
                Trait(C->bChest?TEXT("ring_frames"):TEXT("hold_frames"));
                Peak(C->bChest?TEXT("ring_cm"):TEXT("hold_cm"),Gap);
#if WITH_EDITOR
                if(TreadLog.IsEmpty())TreadLog.Add(TEXT("key,t,hand,cm,sx,sy,sz,ex,ey,ez,wx,wy,wz,px,py,pz,tx,ty,tz,bx,by,bz,qx,qy,qz,qw,scale,curl,relax,pinch"));
                FString Row=FString::Printf(TEXT("%s,%.4f,%d,%.4f"),*C->Key,Action.Elapsed,I,Gap);
                auto Record=[&](FVector V)
                {
                    auto Local=Body->GetComponentTransform().InverseTransformPosition(V);
                    Row+=FString::Printf(TEXT(",%.4f,%.4f,%.4f"),Local.X,Local.Y,Local.Z);
                };
                Record(Body->GetSocketLocation(I?"upperarm_r":"upperarm_l"));
                Record(Body->GetSocketLocation(I?"lowerarm_r":"lowerarm_l"));
                Record(Now.GetLocation());Record(Tip);Record(Aim);
                // Export a frame relative to the moving object so the actual
                // gloved skin can be checked offline against its inner wall.
                const FTransform Part=C->Relic?C->Relic->GetComponentTransform():FTransform::Identity;
                const FVector Origin=Part.InverseTransformPosition(Now.GetLocation());
                const FQuat Turn=Part.InverseTransformRotation(Now.GetRotation()*Base);
                Row+=FString::Printf(TEXT(",%.6f,%.6f,%.6f,%.7f,%.7f,%.7f,%.7f,%.7f,%.4f,%.4f,%.4f"),
                    Origin.X,Origin.Y,Origin.Z,Turn.X,Turn.Y,Turn.Z,Turn.W,Part.GetScale3D().X,
                    Body->GetMorphTarget(I?"CloseR":"CloseL"),Body->GetMorphTarget(I?"RelaxR":"RelaxL"),
                    Body->GetMorphTarget(I?"CornerR":"CornerL"));
                TreadLog.Add(Row);
#endif
            }
        }
        if(T<1.28f)return;
        if(C)
        {
            if(C->bChest && !GUsingNullRHI && (!C->Lid || !C->Relic || C->Raise<.975f || !C->Relic->IsVisible()))
            {Miss(TEXT("box did not open"));return;}
            P->ResponseOne();
        }
        else if(!First)
        {
            if(H.Choices.Num())
            {
                if(T>2.4f){Miss(TEXT("stalled sale"));return;}
                P->ResponseOne();return;
            }
            if(!J.Receipt.Contains(TEXT("霁雪行衣、赤炉、萤火盏")))
            {Miss(TEXT("Missing parcel in receipt"));return;}
            if(J.Change!=6 || !J.Wear(H,TEXT("CloudSilk")) || !J.Wear(H,TEXT("GoldKnife")) || !J.Wear(H,TEXT("Firefly")))
            {Miss(TEXT("new equipment"));return;}
        }
        Plate(0,Id+TEXT("After"));
        Next();return;
    }
    if(RouteStep==5)
    {
        if(T<.22f)return;
        P->Use();Next();return;
    }
    if(T>3.4f){Miss(TEXT("could not close"));return;}
    if(P->Mode!=ERunnerMove::Free || H.Selected!=INDEX_NONE || T<1.02f)return;
    if(C && (H.Nearest()==&Spot || !J.Inactive(Site) || (C->Relic && C->Relic->IsVisible()) || J.Reward(H,C->Key)))
    {Miss(TEXT("can be collected a second time"));return;}
    RouteStep=0;
    ++Index;
}
