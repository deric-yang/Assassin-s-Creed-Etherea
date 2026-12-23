#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverAssets.h"
#include "Components/SkeletalMeshComponent.h"
#include "InputKeyEventArgs.h"
#include "Misc/FileHelper.h"

namespace
{
    // All files in this check live inside this run's own Checks directory.
    // Keep the game journal read-only even if serialization fails midway.
    bool SaveSheet(FRiverJournal& J,const FString& Folder)
    {
        const FString Base=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Checks"));
        if(!J.bIsolated || !J.Path.IsEmpty() || J.bWritable || !FPaths::IsUnderDirectory(Folder,Base))return false;
        auto Path=Folder/FString::Printf(TEXT("Printer%d.json"),J.Primer);
        J.Path=Path;J.bWritable=true;
        J.Persist();
        const bool Saved=J.bWritable;
        J.bWritable=false;J.Path.Reset();
        FRiverJournal Trial;
        Trial.Ware=J.Ware;Trial.Tales=J.Tales;Trial.Path=Path;
        if(!Saved || !Trial.Restore() || Trial.Primer!=J.Primer || Trial.Satchel.Num()!=J.Satchel.Num())return false;
        if(J.Primer!=4)return true;
        FString Json;
        TSharedPtr<FJsonObject> Data;
        if(!FFileHelper::LoadFileToString(Json,*Path) ||
            !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Data) || !Data)return false;
        auto Read=[&](const TCHAR* File,bool bGood,int32 State)
        {
            FString Updated;
            Trial.Path=Folder/File;
            auto Out=TJsonWriterFactory<>::Create(&Updated);
            return FJsonSerializer::Serialize(Data,Out) && FFileHelper::SaveStringToFile(Updated,*Trial.Path,
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) && Trial.Restore()==bGood && Trial.Primer==State;
        };
        Data->SetNumberField(TEXT("primer"),2.4);
        if(!Read(TEXT("Partial.json"),false,4))return false;
        Data->SetNumberField(TEXT("primer"),5.);
        if(!Read(TEXT("Unknown.json"),false,4))return false;
        TArray<TSharedPtr<FJsonValue>> NoClay;
        for(const auto& Owned:Data->GetArrayField(TEXT("owned")))
            if(Owned->AsString()!=TEXT("ClayPrint"))NoClay.Add(Owned);
        Data->SetNumberField(TEXT("primer"),1.);
        Data->SetArrayField(TEXT("owned"),NoClay);
        if(!Read(TEXT("Unverified.json"),false,4))return false;
        Data->RemoveField(TEXT("primer"));
        return Read(TEXT("Before.json"),true,0) && !Trial.Satchel.Contains(TEXT("ClayPrint"));
    }
}

void ARiverProbe::PrimerProof(float Dt)
{
    auto& H=*P->Eaves;
    auto& W=H.Primer;
    auto& J=H.Journal;
    static const TCHAR* Stops[]={TEXT("LeafDrum"),TEXT("CutProof"),TEXT("Lute"),TEXT("Casket"),
        TEXT("Register"),TEXT("LeafDrum"),TEXT("CutProof"),TEXT("LeafDrum")};
    const double T=Seconds-MarkSeconds;
    const auto* Spot=H.Sites.FindByPredicate([&](const auto& M){return M.Tag==Stops[Index];});
    const auto Fail=[&](const TCHAR* Why){
        UE_LOG(LogTemp,Error,TEXT("BIAN proof %s stop %d row %d action %d tick %.4f side %d stored %d"),
            Why,Index,RouteStep,RouteAction,T,W.Leaf,J.Primer);
        Finish(false,Why);
    };
    if(!Spot || !W.Ready() || !J.bIsolated || !J.bReady || J.bWritable || !J.Path.IsEmpty())
    {Fail(TEXT("Missing study, unbound artwork or unsafe profile"));return;}
    if(P->Resets!=StartResets || T>6.){Fail(TEXT("Unreturned control or reset"));return;}
    auto Next=[&](int Step){RouteStep=Step;MarkSeconds=Seconds;};
    auto Answer=[&](int Slot)
    {
        const int Old=H.Clicks;
        if(Slot==0)P->ResponseOne();else if(Slot==1)P->ResponseTwo();else P->ResponseThree();
        return H.Clicks==Old+1;
    };
    auto Key=[&](FKey K)
    {
        if(auto* PC=Cast<ARiverController>(P->GetController()))
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Pressed,1.f));
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,IE_Released,0.f));
        }
    };
    if(!RouteStep)
    {
        if(!Index && (J.Primer || W.Sample->IsVisible() || W.Leaf || !SaveSheet(J,RootFolder)))
        {Fail(TEXT("Unexpected old entry"));return;}
        Stand(Spot->Mark-FRotator(0.,Spot->Face,0.).Vector()*46.,Spot->Face);
        Next(1);return;
    }
    if(RouteStep==1)
    {
        if(T<.55)return;
        if(H.Nearest()!=Spot){Fail(TEXT("Site blocked"));return;}
        P->Use();
        if(H.Current()!=Spot->Work || H.Speech.IsEmpty() || H.Choices.IsEmpty())
        {Fail(TEXT("Missing visit"));return;}
        RouteAction=0;Next(2);return;
    }
    if(RouteStep==8)
    {
        if(P->Mode!=ERunnerMove::Free || H.Selected!=INDEX_NONE || T<1.346)return;
        if(W.Direction || W.Elapsed<1.362 || W.Study>.001)
        {Fail(TEXT("Drum moved after exit"));return;}
        if(Index==4)
        {
            if(!J.Satchel.Contains(TEXT("ClayPrint")) || !SaveSheet(J,RootFolder))
            {Fail(TEXT("No clay print"));return;}
            Key(EKeys::B);
            for(int I=0;I<7 && J.Selected() && J.Selected()->Key!=TEXT("ClayPrint");++I)Key(EKeys::Down);
            if(!J.bMenu || !J.Selected() || J.Selected()->Key!=TEXT("ClayPrint") || !J.Riddle())
            {Fail(TEXT("No handling note"));return;}
            Next(10);return;
        }
        if(Index==7)
        {
            if(!GUsingNullRHI && (TreadLog.Num()<24 || !FFileHelper::SaveStringArrayToFile(TreadLog,
               *(RootFolder/TEXT("Wood.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)))
            {Fail(TEXT("Incomplete grip samples"));return;}
            Finish(H.Visits==8 && W.Printed==4 && W.Leaf==5 && Lessons.Num()==8 &&
                Traits.FindRef(TEXT("printings"))==3 && !J.bMenu && J.Satchel.Num()==5 &&
                Traits.FindRef(TEXT("sweep_dps"))<83.1 && J.Primer==4 &&
                Traits.FindRef(TEXT("rim_grips"))>=20 && Traits.FindRef(TEXT("rim_palm_cm"))<.55 &&
                Traits.FindRef(TEXT("left_grips"))>3 && Traits.FindRef(TEXT("right_grips"))>3 &&
                Traits.FindRef(TEXT("rim_normal_error"))<.11,
                TEXT("Eight primers, trial mark, three editions, clay, recovery and displaced hand"));
            return;
        }
        ++Index;Next(0);return;
    }
    if(RouteStep>=10)
    {
        if(RouteStep==10 && T>.659){Plate(0,TEXT("Clay"));Key(EKeys::R);Next(11);}
        else if(RouteStep==11 && T>1.332)
        {
            if(!J.bStudy || J.Fold!=1. || !J.Reading() || !FString(J.Reading()).Contains(TEXT("月牙")))
            {Fail(TEXT("No crescent hint"));return;}
            Plate(0,TEXT("Print"));Next(12);
        }
        else if(RouteStep==12 && T>.51){Key(EKeys::Q);Next(13);}
        else if(RouteStep==13 && T>.91)
        {
            if(J.Turned<1. || !J.Reading()){Fail(TEXT("No turned seal"));return;}
            Plate(0,TEXT("Knob"));Next(14);
        }
        else if(RouteStep==14 && T>.46){Key(EKeys::Escape);++Index;Next(0);}
        return;
    }
    if(H.Current()!=Spot->Work || P->Mode!=ERunnerMove::Courtyard)
    {Fail(TEXT("Left work before finishing"));return;}
    if(RouteStep==2)
    {
        if(Index==0 && T>.857)Plate(0,TEXT("Axle"));
        if(Index==1 && T>.782)Plate(0,TEXT("Counter"));
        if(T<(Spot->Work==ERiverVisit::Cabinet?2.913:Spot->Work==ERiverVisit::Imprint?2.225:1.55))return;
        if(FVector::Dist2D(Spot->Mark,P->GetActorLocation())>3.)
        {Fail(TEXT("Mark too close to furniture"));return;}
        if(Index==7)
        {
            Plate(0,TEXT("Return"));
            if(W.Leaf!=5 || !H.Speech.Contains(TEXT("合成")) || !W.Label[2]->IsVisible())
            {Fail(TEXT("Lost the inscription"));return;}
            Next(4);return;
        }
        if(Index==6)
        {
            if(!W.Sample->IsVisible() || !H.Speech.Contains(TEXT("家父名砚")) || H.Choices.Num()!=3)
            {Fail(TEXT("No three-way choice"));return;}
            Plate(0,TEXT("Draft"));Next(5);return;
        }
        if(Index==5)
        {
            if(W.Leaf!=1 || !Answer(2) || J.Primer || W.Sample->IsVisible())
            {Fail(TEXT("Wrong match"));return;}
            Next(4);return;
        }
        if(Index==1)Plate(0,TEXT("Blank"));
        if(Index==0)Plate(0,TEXT("Lesson"));
        const int Slot=Index==0 || Index==4?2:Index==3?1:0;
        if(!Answer(Slot) || (Index<2 && J.Primer)){Fail(TEXT("Required choice"));return;}
        Next(4);return;
    }
    if(RouteStep==4)
    {
        if(T<1.592)return;
        if(Index==5){Plate(0,TEXT("Wrong"));Next(5);return;}
        if(Index==0)
        {
            if(!Answer(0) || Answer(0)){Fail(TEXT("No latch"));return;}
            Next(3);return;
        }
        P->Use();Next(8);return;
    }
    if(RouteStep==3)
    {
        if(T<.494)return;
        if(W.Direction!=1 || W.Yaw>=-.25 || W.Yaw<=-45.){Fail(TEXT("No partial turn"));return;}
        P->Use();Next(8);return;
    }
    if(RouteStep==5)
    {
        if(T<.642)return;
        if(Index==6)
        {
            if(!Answer(RouteAction) || J.Primer!=2+RouteAction || Answer(RouteAction))
            {Fail(TEXT("No imprint or input repeated"));return;}
            Next(7);return;
        }
        // Move in each direction over the seam. Finish at the matching
        // leaf. Three backward steps revisit the seam.
        const int Way=RouteAction<3?-1:1;
        Lessons.Add(H.Aside);
        const auto WasOpen=H.Aside;
        const int Target=(W.Leaf+Way+8)%8;
        if(!Answer(Way>0?0:1) || W.Leaf!=Target || H.Aside!=WasOpen || Answer(0))
        {Fail(TEXT("Turn skipped or repeated"));return;}
        LastCue=W.Yaw;
        Next(6);return;
    }
    if(RouteStep==6)
    {
        Peak(TEXT("sweep_dps"),FMath::Abs(FMath::FindDeltaAngleDegrees(LastCue,W.Yaw))/FMath::Max(.001,double(Dt)));
        LastCue=W.Yaw;
        const double Error=FMath::Abs(FMath::FindDeltaAngleDegrees(W.Rotor->GetComponentRotation().Yaw,W.Yaw));
        if(Error>.05){Fail(TEXT("Cabinet out of phase"));return;}
        if(W.Direction && W.Elapsed>=.12 && W.Elapsed<.912)
        {
            const auto* Mesh=P->GetMesh();
            const int Side=W.Direction>0?1:0;
            const FName Bone=Side?"hand_r":"hand_l";
            const auto* Motion=Cast<URiverMotion>(Mesh->GetAnimInstance());
            if(Motion)
            {
                const auto& Grip=Motion->Hands[Side];
                if(Grip.bAim && Grip.Weight>.0f)
                {
                    const auto Bind=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton().GetBoneAbsoluteTransform(
                         Mesh->GetBoneIndex(Bone)).GetRotation().Inverse();
                    const auto Real=Mesh->GetSocketTransform(Bone).TransformPosition(Bind.RotateVector(Grip.Pad));
                    // Evaluate against the actual rotating mesh independently
                    // of the requested IK orientation and hand target.
                    const auto Face=FRotator(0.,W.Yaw+45.*(W.Leaf-W.Direction),0.).Quaternion();
                    const auto Center=W.Rotor->GetComponentLocation()+Face.RotateVector({96.8,2.2*W.Direction,111.5});
                    const auto Wanted=Center+Face.RotateVector({-3.2*FMath::Sin(.235),0.,3.2*FMath::Cos(.235)});
                    const auto ErrorCm=FVector::Distance(Real,Wanted);
                    if(Grip.Weight>.9999f && W.Elapsed<.732)
                    {
                        const auto Palm=Mesh->GetSocketTransform(Bone).TransformVectorNoScale(
                            Bind.RotateVector(-FVector::UpVector));
                        const double Contact=FVector::DotProduct(Palm,(Center-Real).GetSafeNormal());
                        Trait(TEXT("rim_grips"));
                        Trait(Side?TEXT("right_grips"):TEXT("left_grips"));
                        Peak(TEXT("rim_normal_error"),1.-Contact);
                        Peak(TEXT("rim_palm_cm"),ErrorCm);
                    }
                    if(TreadLog.IsEmpty())TreadLog.Add(TEXT("t,dir,weight,err,rx,ry,rz,gx,gy,gz"));
                    TreadLog.Add(FString::Printf(TEXT("%.4f,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f"),
                      W.Elapsed,W.Direction,double(Grip.Weight),ErrorCm,Real.X,Real.Y,Real.Z,Wanted.X,Wanted.Y,Wanted.Z));
                }
            }
        }
        if(T>.551 && (RouteAction<3 || RouteAction==5))Plate(0,FString::Printf(TEXT("Turning%d"),RouteAction));
        if(T<1.457)return;
        if(W.Direction || FMath::Abs(FMath::FindDeltaAngleDegrees(W.Yaw,-W.Leaf*45.))>.002)
        {Fail(TEXT("Slipped tooth"));return;}
        Plate(0,FString::Printf(TEXT("Face%d"),W.Leaf));
        Lessons.Add(H.Aside);
        if(++RouteAction<10){Next(5);return;}
        if(W.Leaf!=5 || Lessons.Num()!=8 || !Answer(2) || J.Primer!=1 || !SaveSheet(J,RootFolder))
        {Fail(TEXT("No verified leaf"));return;}
        Next(7);return;
    }
    if(RouteStep==7)
    {
        if(T<1.42)return;
        if(!W.Sample->IsVisible() || W.Printed!=J.Primer){Fail(TEXT("Frame not filled"));return;}
        if(Index==5){Plate(0,TEXT("Found"));P->Use();Next(8);return;}
        for(int I=0;I<3;++I)
            if(W.Edition[I]->IsVisible()!=(I==RouteAction) || W.Label[I]->IsVisible()!=(I==RouteAction))
            {Fail(TEXT("Different editions"));return;}
        if(!SaveSheet(J,RootFolder)){Fail(TEXT("Corrupt print state"));return;}
        Plate(0,FString::Printf(TEXT("Edition%d"),RouteAction));
        Trait(TEXT("printings"));
        if(++RouteAction<3){Next(5);return;}
        P->Use();Next(8);
    }
}
