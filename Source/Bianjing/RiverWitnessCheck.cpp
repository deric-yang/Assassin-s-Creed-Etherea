#include "RiverProbe.h"

#if WITH_EDITOR
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverSteel.h"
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
    // Art inspection only. The continuous story walks and history
    // checks drive decisions, notifications and saves through real input.
    if(Name.Contains(TEXT("Bills")))
    {
        static const TCHAR* const Leaves[]={TEXT("start"),TEXT("loop"),TEXT("gong"),TEXT("still"),TEXT("twice"),TEXT("start"),
            TEXT("start"),TEXT("dry"),TEXT("loud"),TEXT("free"),TEXT("pass"),TEXT("start")};
        if(Index>=int32(UE_ARRAY_COUNT(Leaves)))
        {
            Finish(Index==12 && WetTaken.Num()==24 && Traits.FindRef(TEXT("boards"))==12,
                TEXT("Two wall hangings, eight outcomes and two returns to the first leaf"));
            return;
        }
        const bool Stage=Index<6;
        auto* Tale=J.Tales.FindByPredicate([&](const auto& T){return T.Key==(Stage?TEXT("Curtain"):TEXT("Cricket"));});
        if(!Tale || !Tale->Scenes.Contains(Leaves[Index])){Finish(false,TEXT("Lost playbill ending"));return;}
        const auto& T=Tale->Trace;
        if(!RouteStep)
        {
            Tale->Route.Reset();
            if(Index%6!=0 && Index%6!=5)Tale->Route.Add(Leaves[Index]);
            J.Relocate(Hall);
            if(!T.Bill || !T.Bill->GetProcMeshSection(0) || T.Showing!=Tale->Detail().Mesh ||
               T.Bill->GetCollisionEnabled()!=ECollisionEnabled::NoCollision)
            {Finish(false,TEXT("No active paper hanging"));return;}
            const auto& Section=*T.Bill->GetProcMeshSection(0);
            const FBox Bounds=Section.SectionLocalBox;
            if(!Bounds.IsValid || Bounds.Min.Y<2. || Bounds.Max.Y>6. || Bounds.Min.Z<70. ||
                Bounds.Max.Z>211. || Bounds.Min.X< -165. || Bounds.Max.X>165. || Section.ProcIndexBuffer.Num()<120)
            {Finish(false,FString(TEXT("Check plaque relief "))+Bounds.ToString());return;}
            UE_LOG(LogTemp,Display,TEXT("BIAN bill %d %s %d triangles %s"),Index,*T.Showing,
                int32(Section.ProcIndexBuffer.Num()/3),*Bounds.ToString());
            Trait(TEXT("boards"));
            const FVector At=T.Bill->GetComponentTransform().TransformPosition({311.,218.,0.});
            Stand(At,Stage?-90.:0.);
            RouteStep=1;MarkSeconds=Seconds;
        }
        const auto Mount=T.Bill->GetComponentTransform();
        const double Side=RouteStep==1?-1.:1.;
        Scope(Mount.TransformPosition({112.*Side,186.,167.}),Mount.TransformPosition({104.*Side,2.,152.}),72.f);
        if(Seconds-MarkSeconds>.683f)Plate(0,FString::Printf(TEXT("Board_%02d_%d"),Index,int32(RouteStep)));
        if(Seconds-MarkSeconds>.92f)
        {
            MarkSeconds=Seconds;
            if(++RouteStep==3){++Index;RouteStep=0;}
        }
        return;
    }
    const bool Subset=Name.Contains(TEXT("Only"));
    const bool Objects=Name.Contains(TEXT("Exhibits"));
    const bool Linger=Name.Contains(TEXT("Linger"));
    const bool Arrivals=Name.Contains(TEXT("Arrivals"));
    const bool Neighbours=Name.Contains(TEXT("Neighbours"));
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
                        if(T.Key==TEXT("Clay") && Person.Key==TEXT("Jin"))
                        {
                            if(Page!=TEXT("start") && Page!=TEXT("saved") && Page!=TEXT("cable"))continue;
                            Key+=TEXT("_")+Page;
                        }
                        else if(T.Key==TEXT("Clay") && Person.Key==TEXT("Fa"))
                        {
                            if(Page!=TEXT("saved") && Page!=TEXT("remember") && Page!=TEXT("cable"))continue;
                            Key+=TEXT("_")+Page;
                        }
                        else if(Person.Key==TEXT("Su") && Page==TEXT("last"))Key+=TEXT("_Gong");
                        else if(Page!=TEXT("start") || Hall.People[Person.Guest].Exhibit.IsNone())continue;
                    }
                    if(Views.Contains(Key))continue;
                    Views.Add(Key);
                    Route.Add({FVector(double(I),double(A),0.),Key,Page});
                }
            }
        }
        if(!Objects && (!Subset || Name.Contains(TEXT("Shop"))))Route.Add({FVector(-1.,-1.,0.),TEXT("Exchange"),TEXT("shop")});
        if(Neighbours)for(int32 I=0;I<Hall.Sites.Num();++I)
        {
            const auto& S=Hall.Sites[I];
            if(S.Work==ERiverVisit::Rumour || S.Work==ERiverVisit::Peddler)continue;
            if(S.Portrait() || S.Work==ERiverVisit::Tutor)
                Route.Add({FVector(-2.,double(I),0.),TEXT("Guest_")+S.Tag,TEXT("stay")});
        }
        if(Route.IsEmpty() || !PC || !PC->PlayerCameraManager || !J.Path.IsEmpty())
        {Finish(false,TEXT("No isolated viewport or empty portrait set"));return;}
        TreadLog={TEXT("shot,page,type,t,scale,rest_cm,landmark,screen_x,screen_y,x,y,z,eye_x,eye_y,eye_z,front_x,front_y,front_z,angle,gesture,relic,pad_cm,inward,l_gap,l_axis,l_goal,l_span,l_limit,l_px,l_py,l_pz,l_qx,l_qy,l_qz,l_qw,r_gap,r_axis,r_goal,r_span,r_limit,r_px,r_py,r_pz,r_qx,r_qy,r_qz,r_qw,l_camera,r_camera,l_wrist,r_wrist,marks_offset,marks_roll")};
        ++RouteAction;return;
    }
    if(Index==Route.Num())
    {
        Peak(TEXT("sittings"),Index);
        const bool Done=Save() && (Subset || Index==(Objects?13:61)+(Neighbours?11:0)) && !Traits.FindRef(TEXT("off_sheet")) &&
            Traits.FindRef(TEXT("centres"))>=Index && WetTaken.Num()==Route.Num()*(1+int32(Linger)+3*int32(Arrivals));
        Finish(Done,TEXT("On-location portrait, released camera, stage and actual eye positions"));
        return;
    }
    const auto& M=Route[Index];
    const auto TI=int32(M.Goal.X), Actor=int32(M.Goal.Y);
    const auto Site=TI==-2?Actor:TI<0?J.Vendor:J.Tales[TI].Cast[Actor].Site;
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
        // Same approach distance, flank the speaker by a small sidestep
        // and keep them ahead. This exercises both sides of posts and
        // makes the participants' facings converge during the greeting.
        const FVector Approach=FRotator(0.,Stop.Face,0.).Vector();
        const double Side=Arrivals?(Name.Contains(TEXT("RimPlus"))?34.:
            Name.Contains(TEXT("RimMinus"))?-34.:0.):0.;
        const FVector Position=Stop.Mark-Approach*44.+FVector::CrossProduct(FVector::UpVector,Approach)*Side;
        const double Heading=Side!=0. && Hall.People.IsValidIndex(Stop.Person)?
            (Hall.People[Stop.Person].At-Position).Rotation().Yaw:Stop.Face;
        Stand(Position,Heading);
        Advance(1);return;
    }
    // The settled shot can be perfect even when the hood hid the speaker
    // a moment before Use(). Inspect the third-person view and both blends.
    // The eye ray below is a clearance sample, not a visibility guarantee.
    if(Arrivals)
    {
        const bool Wait=RouteStep==1 && Time>=.37f;
        const bool Enter=RouteStep==2 && Time<1.1f;
        const bool Leaving=RouteStep==3 && Hall.Selected==Site;
        if(Wait || Enter || Leaving)
        {
            if(!PC || !PC->PlayerCameraManager || !Hall.People.IsValidIndex(Stop.Person))
            {Fail(TEXT("Missing listener while approaching"));return;}
            const FVisitor& Listener=Hall.People[Stop.Person];
            if(!Listener.Body || !Listener.Body->IsVisible())
            {Fail(TEXT("No visible person at the stop"));return;}
            const auto& Mien=Listener.Expression;
            const FVector Pupil=Mien.bLandmarks?Mien.Pupil:FVector(0.,9.,12.);
            const FVector Face=Listener.Body->GetSocketTransform(TEXT("Head")).TransformPosition(
                Mien.HeadBasis.UnrotateVector(Pupil));
            const FVector Eye=PC->PlayerCameraManager->GetCameraLocation();
            const FVector Hood=P->GetMesh()->GetSocketLocation(TEXT("Head"))+FVector(0.,0.,7.);
            FVector2D Pixel;
            int32 W=0,H=0;
            PC->GetViewportSize(W,H);
            if(W<64 || H<64 || !PC->ProjectWorldLocationToScreen(Face,Pixel))
            {Fail(TEXT("Cannot project the approaching speaker"));return;}
            const double Gap=FMath::PointDistToSegment(Hood,Eye,Face);
            const FString Phase=Wait?TEXT("Before"):Enter?TEXT("Enter"):TEXT("Leave");
            const auto Label=M.Label+TEXT("_")+Phase;
            const bool Mark=(Wait || (Enter && Time>=.46f) || (Leaving && Time>=.671f)) &&
                !WetTaken.Contains(Label);
            UE_LOG(LogTemp,Display,TEXT("BIAN approach %s %s %.4f %.5f %.5f %.3f %d %.3f %.3f %.3f %.3f %.3f %.3f"),
                *M.Label,*Phase,double(Time),Pixel.X/W,Pixel.Y/H,Gap,int32(Mark),
                Eye.X,Eye.Y,Eye.Z,Face.X,Face.Y,Face.Z);
            // Project the actual moving hilt into the same sightline. Use
            // capsules sampled along the grip, bead and both quillons of
            // OldJian. A near miss still warrants a look at the capture.
            double Clearance=999.;
            if(!P->Steel.IsValid() || !P->Steel->Sword || !P->Steel->Sword->IsVisible() ||
               P->Steel->BladeId!=TEXT("OldJian"))
            {Fail(TEXT("Missing travel sword"));return;}
            const auto& Blade=P->Steel->Sword->GetComponentTransform();
            auto Margin=[&](const FVector& Sample,double Radius)
            {
                const FVector X=Blade.TransformPosition(Sample);
                Clearance=FMath::Min(Clearance,FMath::PointDistToSegment(X,Eye,Face)-Radius);
            };
            for(int32 K=-18;K<=12;++K)
                Margin(FVector(0.,0.,double(K)),K<-14?2.98:K<-9?1.93:K>=7?2.39:1.57);
            for(int32 K=-6;K<=6;++K)
                Margin(FVector(double(K),0.,8.),1.75);
            UE_LOG(LogTemp,Display,TEXT("BIAN sight %s %s %.4f %.3f"),*M.Label,*Phase,double(Time),Clearance);
            if(Mark)Plate(0,Label);
            Trait(TEXT("approach_samples"));
        }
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
        if(!Person.Body || !Person.Body->IsVisible() || (!Person.Expression.bFace && TI!=-2) ||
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
        if(Person.Witness=="Jin")
        {
            const bool Active=Person.Leaf && Person.Leaf->IsVisible();
            if(Active!=(Person.Exhibit=="TabletProof") ||
               (Active && Person.Leaf->GetAttachParent()!=Person.Tool))
            {Fail(TEXT("Jin's hairpin is not with the paper"));return;}
            if(Active)
            {
                const auto Tip=Person.Leaf->GetRelativeTransform().TransformPosition(FVector(10.01,0.,0.));
                if(Tip.Z< -10.8 || Tip.Z>10.8 || Tip.X< -12.9 || Tip.X> -3.9 || Tip.Y<.483)
                {Fail(TEXT("Jin's hairpin left the page"));return;}
                if(Tip.Z>=4.)Trait(TEXT("read_head"));
                if(Tip.Z<=-5.)Trait(TEXT("read_tail"));
            }
        }
        double Worst=.0,Inward=1.;FString Measure;
        double PalmDot[2]={},WristAngle[2]={},Shift=0.,Tilt=0.;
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
                const FTransform BoneInWorld=FTransform(Bind)*Hand*Skin->GetComponentTransform();
                const auto ToModel=BoneInWorld.GetRelativeTransform(Person.Tool->GetComponentTransform());
                PalmDot[I]=BoneInWorld.TransformVectorNoScale(-FVector::UpVector).Dot(
                    (Eye-BoneInWorld.GetLocation()).GetSafeNormal());
                const auto Down=Skin->GetSocketTransform(I?"lowerarm_r":"lowerarm_l",RTS_Component);
                const auto Initial=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(I?"lowerarm_r":"lowerarm_l"));
                const auto Rest=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation();
                const auto Neutral=Down.GetRotation()*Initial.GetRotation().Inverse()*Rest;
                const auto Coax=FVector::DotProduct((Hand.GetLocation()-Down.GetLocation()).GetSafeNormal(),
                    (Hand.GetRotation()*Neutral.Inverse()).RotateVector((Hand.GetLocation()-Down.GetLocation()).GetSafeNormal()));
                WristAngle[I]=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Coax,-1.,1.)));
                if(!I && (Person.Exhibit=="PalmMark" || Person.Exhibit=="DoubleMark"))
                {
                    if(Person.Tool->GetAttachSocketName()!=Bone)
                    {Fail(TEXT("Palm marks detached from Wuwen's hand"));return;}
                    Shift=ToModel.GetLocation().Size();
                    Tilt=FMath::RadiansToDegrees(ToModel.GetRotation().AngularDistance(FQuat::Identity));
                    Peak(TEXT("mark_drift"),Shift);Peak(TEXT("mark_roll"),Tilt);
                }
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
            FString::Printf(TEXT(",%s,%s,%.4f,%.4f"),*Person.Motion->State.ToString(),*Person.Exhibit.ToString(),Worst,Inward)+(Measure.IsEmpty()?TEXT(",,,,,,,,,,,,,,,,,,,,,,,,"):Measure)+
            FString::Printf(TEXT(",%.5f,%.5f,%.3f,%.3f,%.4f,%.4f"),PalmDot[0],PalmDot[1],WristAngle[0],WristAngle[1],Shift,Tilt));
        if(Screen.X<.125 || Screen.X>(TI==-2?.615:.445) || Screen.Y<.11 || Screen.Y>(TI==-2?.669:.558))Trait(TEXT("off_sheet"));
        Trait(TEXT("centres"));
        if(Time>=(Linger && Person.Exhibit=="DoubleMark"?2.44f:1.4f))Plate(0,M.Label);
        if(Linger && Time>=5.87f)Plate(0,M.Label+TEXT("_Nod"));
        if(Time<(Linger?6.18f:1.63f))return;
        P->Use();Advance(3);return;
    }
    if(Hall.Selected>=0 || P->Mode!=ERunnerMove::Free)return;
    if(J.Timed() || J.Parting.bOpen){Fail(TEXT("Unexpected choice transition"));return;}
    Advance(0);++Index;
}
#endif
