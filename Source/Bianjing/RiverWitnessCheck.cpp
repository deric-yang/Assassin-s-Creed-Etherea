#include "RiverProbe.h"

#if WITH_EDITOR
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "ProceduralMeshComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/FileHelper.h"

// Every reachable pairing of a speaker and a stop. This is a portrait
// inspection, not a playthrough: restore a scene, approach, open dialogue
// and inspect the face before leaving. JournalTrek covers real traversal.
void ARiverProbe::WitnessCheck()
{
    auto& Hall=*P->Eaves;
    auto& J=Hall.Journal;
    const bool Subset=Name.Contains(TEXT("Only"));
    const bool Objects=Name.Contains(TEXT("Exhibits"));
    const bool Linger=Name.Contains(TEXT("Linger"));
    auto* PC=Cast<APlayerController>(P->GetController());
    auto Save=[&](){
        return FFileHelper::SaveStringArrayToFile(TreadLog,*(RootFolder/TEXT("Sittings.csv")),
            FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    };
    if(!RouteAction)
    {
        TSet<FString> Views;
        Route.Reset();Index=RouteStep=0;
        for(int32 I=0;I<J.Tales.Num();I++)
        {
            const auto& T=J.Tales[I];
            if(Subset && !Name.Contains(T.Key))continue;
            TArray<FString> Pages;
            T.Scenes.GetKeys(Pages);
            Pages.Sort();Pages.Remove(TEXT("start"));Pages.Insert(FString(TEXT("start")),0);
            for(const auto& Page:Pages)
            {
                const auto& Scene=T.Scenes.FindChecked(Page);
                for(int32 A=0;A<T.Cast.Num();++A)
                {
                    const auto& Person=T.Cast[A];
                    const auto* Where=Scene.Locations.Find(Person.Key);
                    FString Key=T.Key+TEXT("_")+Person.Key+TEXT("_")+(Where?*Where:Person.Key);
                    if(Objects)
                    {
                        if(Person.Key==TEXT("Su") && Page==TEXT("last"))Key+=TEXT("_Gong");
                        else if(Page!=TEXT("start") || Hall.People[Person.Guest].Exhibit.IsNone())continue;
                    }
                    if(Views.Contains(Key))continue;
                    Views.Add(Key);
                    Route.Add({FVector(double(I),double(A),0.),Key,Page});
                }
            }
        }
        if(!Objects && (!Subset || Name.Contains(TEXT("Shop"))))Route.Add({FVector(-1.,-1.,0.),TEXT("Exchange"),TEXT("shop")});
        if(Route.IsEmpty() || !PC || !PC->PlayerCameraManager || !J.Path.IsEmpty())
        {Finish(false,TEXT("No isolated viewport or empty portrait set"));return;}
        TreadLog={TEXT("shot,page,type,t,scale,rest_cm,landmark,screen_x,screen_y,x,y,z,eye_x,eye_y,eye_z,front_x,front_y,front_z,angle,gesture,relic,pad_cm,inward,l_gap,l_axis,l_goal,l_span,l_limit,l_px,l_py,l_pz,l_qx,l_qy,l_qz,l_qw,r_gap,r_axis,r_goal,r_span,r_limit,r_px,r_py,r_pz,r_qx,r_qy,r_qz,r_qw")};
        ++RouteAction;return;
    }
    if(Index==Route.Num())
    {
        Peak(TEXT("sittings"),Index);
        const bool Done=Save() && (Subset || Index==(Objects?7:61)) && !Traits.FindRef(TEXT("off_sheet")) &&
            Traits.FindRef(TEXT("centres"))>=Index && WetTaken.Num()==Route.Num()*(Linger?2:1);
        Finish(Done,TEXT("On-location portrait, released camera, stage and actual eye positions"));
        return;
    }
    const auto& M=Route[Index];
    const auto TI=int32(M.Goal.X), Actor=int32(M.Goal.Y);
    const auto Site=TI<0?J.Vendor:J.Tales[TI].Cast[Actor].Site;
    const auto& Stop=Hall.Sites[Site];
    auto Fail=[&](const FString& Reason){
        Save();Finish(false,M.Label+TEXT(" / ")+M.Action+TEXT(" / ")+Reason);
    };
    auto Advance=[&](int32 NewStep){RouteStep=NewStep;MarkSeconds=Seconds;};
    const float Time=Seconds-MarkSeconds;
    if(RouteStep && Time>13.f){Fail(TEXT("Timed out"));return;}
    if(!RouteStep)
    {
        if(TI>=0)
        {
            for(auto& T:J.Tales)T.Route.Reset();
            auto& T=J.Tales[TI];
            // A clue handed over en route is no longer in the speaker's
            // hands. Rebuild a shortest chain instead of skipping gifts.
            TArray<FString> Queue={TEXT("start")};
            TMap<FString,FString> Parents;
            Parents.Add(TEXT("start"),FString());
            for(int32 Slot=0;Slot<Queue.Num() && !Parents.Contains(M.Action);++Slot)
            {
                const auto From=Queue[Slot];
                const auto& Page=T.Scenes.FindChecked(From);
                auto Next=[&](const FString& Id)
                {
                    if(Id.IsEmpty() || Parents.Contains(Id))return;
                    Parents.Add(Id,From);Queue.Add(Id);
                };
                for(const auto& Voice:T.Cast)
                    for(const auto& Q:Page.Lines.FindChecked(Voice.Key).Questions)Next(Q.Next);
                if(Page.Seconds>0.f)Next(Page.Expiry);
            }
            if(!Parents.Contains(M.Action)){Fail(TEXT("Cannot trace script"));return;}
            for(auto Id=M.Action;!Id.IsEmpty();Id=Parents.FindChecked(Id))T.Route.Insert(Id,0);
            J.Relocate(Hall);
        }
        Stand(Stop.Mark-FRotator(0.,Stop.Face,0.).Vector()*44.,Stop.Face);
        Advance(1);return;
    }
    if(RouteStep==1)
    {
        if(Time<.56f)return;
        if(Hall.Nearest()!=&Stop){Fail(TEXT("Stop cannot be approached"));return;}
        P->Use();
        if(Hall.Selected!=Site || (TI>=0 && (J.Colloquy!=TI || J.Recording.IsEmpty())))
        {Fail(TEXT("Lost the voice of the witness"));return;}
        Advance(2);return;
    }
    if(RouteStep==2)
    {
        if(Time<1.13f)return;
        if(!PC || !PC->PlayerCameraManager || !Hall.People.IsValidIndex(Stop.Person) ||
           Hall.Selected!=Site || P->Mode!=ERunnerMove::Courtyard)
        {Fail(TEXT("No camera or visitor"));return;}
        const auto& Person=Hall.People[Stop.Person];
        if(!Person.Body || !Person.Body->IsVisible() || !Person.Expression.bFace ||
           !Person.Body->GetComponentLocation().Equals(Person.At,2.5))
        {Fail(TEXT("Wrong body, face or position"));return;}
        const auto& E=Person.Expression;
        const FVector Pupil=E.bLandmarks?E.Pupil:FVector(0.,9.,12.);
        const auto Head=Person.Body->GetSocketTransform(TEXT("Head"));
        const FVector Face=Head.TransformPosition(E.HeadBasis.UnrotateVector(Pupil));
        const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
        const FVector Forward=PC->PlayerCameraManager->GetCameraRotation().Vector();
        FVector2D Screen;
        int32 W=0,B=0;
        PC->GetViewportSize(W,B);
        if(W<64 || B<64 || !PC->ProjectWorldLocationToScreen(Face,Screen))
        {Fail(TEXT("Cannot project face"));return;}
        Screen.X/=W;Screen.Y/=B;
        if(!Person.Motion){Fail(TEXT("Missing gesture"));return;}
        double Worst=.0,Inward=1.;FString Measure;
        if(!Person.Exhibit.IsNone())
        {
            if(!Person.Tool || !Person.Tool->IsVisible() || Person.Exhibit!=Person.Crafted)
            {Fail(TEXT("Missing evidence"));return;}
            const auto* Skin=Person.Body;
            const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
            for(int I:{0,1})
            {
                const auto& Grip=Person.Motion->Hands[I];
                const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                if(Grip.Weight<.999f || !Grip.bArc || Skin->GetBoneIndex(Bone)<0)
                {Fail(TEXT("Missing grip"));return;}
                const auto Hand=Skin->GetSocketTransform(Bone,RTS_Component);
                const auto Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
                const auto Contact=Hand.TransformPosition(Bind.RotateVector(Grip.Pad));
                const auto Pin=Grip.Target+Grip.Attitude.RotateVector(Grip.Pad);
                const auto Palm=Hand.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector));
                const auto S=Skin->GetSocketTransform(I?"upperarm_r":"upperarm_l",RTS_Component).GetLocation();
                const auto E0=Skin->GetSocketTransform(I?"lowerarm_r":"lowerarm_l",RTS_Component).GetLocation();
                const double Span=FVector::Distance(S,E0)+FVector::Distance(E0,Hand.GetLocation());
                Measure+=FString::Printf(TEXT(",%.3f,%.3f,%.3f,%.3f,%.3f"),
                    FVector::Dist(Contact,Pin),FVector::DotProduct(Hand.GetLocation()-S,Pin-Contact),
                    FVector::Distance(S,Grip.Target),FVector::Distance(S,Hand.GetLocation()),Span);
                const auto ToModel=FTransform(Bind)*Hand*Person.Tool->GetRelativeTransform().Inverse();
                const auto B0=ToModel.GetTranslation();
                const auto Q0=ToModel.GetRotation();
                Measure+=FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f"),
                    B0.X,B0.Y,B0.Z,Q0.X,Q0.Y,Q0.Z,Q0.W);
                Worst=FMath::Max(Worst,FVector::Dist(Contact,Pin));
                Inward=FMath::Min(Inward,FVector::DotProduct(Palm,Grip.Attitude.RotateVector(-FVector::UpVector)));
            }
            Peak(TEXT("grip_gap"),Worst);
            Peak(TEXT("palm_swing"),1.-Inward);
            Trait(TEXT("witness_grips"));
        }
        TreadLog.Add(FString::Printf(TEXT("%s,%s,%s,%.3f,%.4f,%.2f,%d,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%.3f"),
            *M.Label,*M.Action,*Person.Type,double(Time),Person.Size,Person.Eyes,int32(E.bLandmarks),
            Screen.X,Screen.Y,Face.X*.01,Face.Y*.01,Face.Z*.01,Eye.X*.01,Eye.Y*.01,Eye.Z*.01,
            Forward.X,Forward.Y,Forward.Z,double(PC->PlayerCameraManager->GetFOVAngle()))+
            FString::Printf(TEXT(",%s,%s,%.4f,%.4f"),*Person.Motion->State.ToString(),*Person.Exhibit.ToString(),Worst,Inward)+(Measure.IsEmpty()?TEXT(",,,,,,,,,,,,,,,,,,,,,,,,"):Measure));
        if(Screen.X<.125 || Screen.X>.445 || Screen.Y<.11 || Screen.Y>.558)Trait(TEXT("off_sheet"));
        Trait(TEXT("centres"));
        if(Time>=1.4f)Plate(0,M.Label);
        if(Linger && Time>=5.87f)Plate(0,M.Label+TEXT("_Nod"));
        if(Time<(Linger?6.18f:1.63f))return;
        P->Use();Advance(3);return;
    }
    if(Hall.Selected>=0 || P->Mode!=ERunnerMove::Free)return;
    if(J.Timed() || J.Parting.bOpen){Fail(TEXT("Unexpected choice transition"));return;}
    Advance(0);++Index;
}
#endif
