#include "RiverProbe.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Components/AudioComponent.h"
#include "Camera/CameraActor.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Sound/SoundAttenuation.h"

#if WITH_EDITOR
#include "Rendering/SkeletalMeshRenderData.h"
#include "Rendering/SkinWeightVertexBuffer.h"

// Take independent readings from LOD 0 including vertices at the cuff.
// Cooked checks use the compact bind-space hulls, with no CPU mesh copy.
namespace
{
    struct FPalmSurface
    {
        double Gap=1000.,Depth=0.;
        int32 Samples=0,Near=0;
        void Inspect(USkeletalMeshComponent* Arm,FName HandBone,const FTransform& Frame,int32 Side)
        {
            const auto* Data=Arm->GetSkeletalMeshRenderData();
            if(!Data || Data->LODRenderData.IsEmpty())return;
            const auto& Base=Data->LODRenderData[0];
            auto* Skin=Arm->GetSkinWeightBuffer(0);
            if(!Skin || !Skin->GetNeedsCPUAccess())return;
            const auto Joint=Arm->GetBoneIndex(HandBone);
            if(Joint==INDEX_NONE)return;
            TArray<FMatrix44f> Matrices;
            Arm->CacheRefToLocalMatrices(Matrices);
            const double D=Side?-1.:1.;
            const FQuat Tilt(FVector::RightVector,-.12*D);
            for(const auto& Section:Base.RenderSections)
            {
                const auto Bone=Section.BoneMap.Find(static_cast<FBoneIndexType>(Joint));
                if(Bone==INDEX_NONE)continue;
                for(int32 J=0;J<Section.GetNumVertices();++J)
                {
                    const int32 I=J+Section.BaseVertexIndex;
                    // At the seam two weights can be almost equal, and
                    // the importer may put the forearm in the first slot.
                    bool Tagged=false;
                    for(uint32 N=0;N<Skin->GetMaxBoneInfluences();++N)
                    {
                        if(Skin->GetBoneWeight(I,N)<32440u)break;
                        if(Skin->GetBoneIndex(I,N)==uint32(Bone)){Tagged=true;break;}
                    }
                    if(!Tagged)continue;
                    const auto Local=USkinnedMeshComponent::GetSkinnedVertexPosition(Arm,I,Base,*Skin,Matrices);
                    const FVector H=Frame.TransformPosition(FVector(Local));
                    const FVector V=Tilt.UnrotateVector(H-FVector(D*8.,0.,.07));
                    const FVector Edge=V.GetAbs()-FVector(8.15,10.4,.13);
                    const auto Dist=Edge.ComponentMax(FVector::ZeroVector).Size();
                    if(Dist<.5)++Near;
                    if(Edge.X<0. && Edge.Y<0.)Depth=FMath::Max(Depth,V.Z+.13);
                    Gap=FMath::Min(Gap,Dist);
                    ++Samples;
                }
            }
        }
    };
}
#endif

void ARiverProbe::QuietRooms(float Dt)
{
    if(!P->Sound || P->Sound->Rooms!=15 || P->Sound->Band.Num()!=6)
    {Finish(false,TEXT("Expected all four courtyards and a working sound device"));return;}
    auto& Sound=*P->Sound;
    struct FSitting
    {
        FVector Ear,Look,Person;
        const TCHAR* Name;
        float Length;
        int32 Location;
    };
    static const FSitting Seats[]={
        {{-74.2,-124.91,2.1},{},{-75.21,-124.715,1.25},TEXT("Folio"),17.43f,-1},
        {{-61.17,-111.45,1.33},{-60.58,-111.04,.88},{},TEXT("StudentCup"),7.42f,2},
        {{-68.218,-109.1,1.21},{-68.58,-110.4,.47},{},TEXT("LowerCup"),6.57f,3},
        {{-77.,-109.85,.78},{},{-76.67,-111.05,.015},TEXT("Broom"),11.58f,-1},
        {{-171.67,-71.873,15.711},{-178.221,-70.376,16.717},{},TEXT("SilkWater"),9.57f,0},
        {{-180.08,-94.,16.12},{-180.49,-87.543,17.61},{},TEXT("Cavern"),12.97f,1},
        {{-122.8,-90.5,10.07},{},{-123.9,-90.98,9.2},TEXT("Recite"),14.62f,-1},
        {{-110.61,-90.375,10.01},{},{-109.88,-90.98,9.2},TEXT("Mala"),11.83f,-1},
        {{-9.2,2.1,3.7},{0.,-8.,4.5},{},TEXT("Return"),3.38f,-1}};
    const bool ReadingRoom=Name.Contains(TEXT("QuietRoomsReaders"));
    const FVisitor* Seated=nullptr;
    int32 Total=0;
    if(ReadingRoom)
    {
        TSet<FString> Roles;
        for(const auto& N:P->Eaves->People)
        {
            if(N.Job!=TEXT("Study") && N.Job!=TEXT("Sutra"))continue;
            if(!N.Exhibit.IsNone() || !N.Crafted.IsNone())continue;
            if(Total++==Index)Seated=&N;
            Roles.Add(N.Type);
        }
        if(Index>=Total)
        {
            Peak(TEXT("reader_posts"),Total);
            Peak(TEXT("reader_forms"),Roles.Num());
#if WITH_EDITOR
            if(Traits.FindRef(TEXT("skin_checks"))!=Total*2 ||
                Traits.FindRef(TEXT("skin_miss"))>.32 || Traits.FindRef(TEXT("skin_through"))>.082)
            {Finish(false,TEXT("Compare the posed hand vertices with the physical covers"));return;}
#endif
            Finish(Total==20 && Roles.Num()==11 && Traits.FindRef(TEXT("reading_grips"))>7100 &&
                !Traits.FindRef(TEXT("off_book")) && Traits.FindRef(TEXT("page_stretch"))<.002 &&
                Traits.FindRef(TEXT("cover_tests"))>7100. && Traits.FindRef(TEXT("cover_gap"))<.32 &&
                Traits.FindRef(TEXT("reader_flips"))==Total,TEXT("Reading hands and page turns across the city"));
            return;
        }
    }
    if(!ReadingRoom && Index>=UE_ARRAY_COUNT(Seats))
    {
        bool Good=Traits.FindRef(TEXT("beds"))==4. && Traits.FindRef(TEXT("leaf_frames"))>=8. &&
            Traits.FindRef(TEXT("page_stretch"))<.002 && Traits.FindRef(TEXT("reading_grips"))>900 &&
            !Traits.FindRef(TEXT("off_book"));
        for(int32 K=0;K<3;++K)
        {
            const auto& B=Sound.Taps[K];
            const auto Tag=FString::Printf(TEXT("touch_%d"),K);
            Peak(*Tag,B.Count);Peak(*(Tag+TEXT("_choices")),B.Choices);
            Peak(TEXT("repeats"),B.Repeats);
            Good=Good && B.Count>=3 && B.Repeats==0;
        }
        for(auto& Spring:Sound.Springs)Good=Good && !IsValid(Spring);
        Peak(TEXT("spatial"),Sound.Rapids->Attenuation.bSpatialize);
        Finish(Good,TEXT("Wet rock, bamboo spout, student, broom and moving prayer bead sounds"));return;
    }
    FSitting S=Seats[ReadingRoom?0:Index];
    FString Subject;
    if(Seated)
    {
        S.Person=Seated->At*.01;
        S.Ear=S.Person+FRotator(0.,Seated->Angle,0.).RotateVector(FVector(.94,.39,1.));
        S.Length=16.25f;
        Subject=FString::Printf(TEXT("Read%02d%s"),Index,*Seated->Type);
        S.Name=*Subject;
    }
    if(!RouteAction)
    {
        Stand(S.Ear*100.,0.);
        P->SetActorHiddenInGame(true);
        P->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
        MarkSeconds=Seconds;RouteAction=1;
    }
    const double At=Seconds-MarkSeconds;
    if(Sound.Refrain!=INDEX_NONE)
    {
        double Power=0.;
        for(const auto& Voice:Sound.Scores)Power+=Voice.Gain*Voice.Gain;
        Peak(TEXT("power_error"),FMath::Abs(Power-1.));
        if(!FMath::IsFinite(Power) || FMath::Abs(Power-1.)>.002)
        {Finish(false,TEXT("Gain discontinuity"));return;}
    }
    auto Photograph=[&](const FString& Label)
    {
        if(WetTaken.Contains(Label))return;
        Snap(Label);WetTaken.Add(Label);
    };
    if(!S.Person.IsZero())
    {
        const auto* Reader=P->Eaves->People.FindByPredicate([&S](const auto& V){return FVector::Dist(V.At,S.Person*100.)<6.;});
        if(!Reader || !Reader->Body || !Reader->Tool || !Reader->Tool->IsVisible())
        {
            if(At>.98)Finish(false,FString(TEXT("Missing reader "))+S.Name);
            return;
        }
        const auto T=Reader->Body->GetComponentTransform();
        if(!ReadingRoom && Index==3)Scope(T.TransformPosition(FVector(-212.,200.,98.)),T.TransformPosition(FVector(0.,36.,89.)),71.f);
        else if(!ReadingRoom && Index==7)Scope(T.TransformPosition(FVector(47.,98.,133.)),T.TransformPosition(FVector(0.,26.,123.)),50.f);
        else
        {
            auto* Leaf=Reader->Leaf;
            const auto* Section=Leaf?Leaf->GetProcMeshSection(0):nullptr;
            if(!Section || !Leaf->IsVisible() || Section->ProcVertexBuffer.Num()!=4*23*9 ||
                !Leaf->GetMaterial(0) || Leaf->GetMaterial(0)->GetFName()!="M_StudySheets")
            {Finish(false,TEXT("Missing poems"));return;}
            const auto L=Leaf->GetComponentTransform();
            const bool Broad=At<2.3;
            if(Broad)Scope(T.TransformPosition(FVector(ReadingRoom && Index==3?-64.:68.,114.,Reader->Seated?134.:161.)),
                           T.TransformPosition(FVector(0.,23.,Reader->Seated?105.:133.)),57.f);
            else if(ReadingRoom && At>3.12)
                Scope(T.TransformPosition(FVector(35.,89.,Reader->Seated?94.:125.)),
                      T.TransformPosition(FVector(0.,31.,Reader->Seated?87.:117.)),49.f);
            else
            {
                // Keep the head out of the sightline and the text upright
                // when the volume rocks past the camera's vertical axis.
                const FVector Eye=L.TransformPosition(FVector(1.7,26.,42.));
                const FVector Aim=L.TransformPosition(FVector(0.,0.,3.));
                Scope(Eye,Aim,50.f);
                Inspection->SetActorRotation(FRotationMatrix::MakeFromXZ(Aim-Eye,
                    L.TransformVectorNoScale(FVector::RightVector)).Rotator());
            }
            if(At>1. && Reader->Motion)
            {
                const auto* Mesh=Reader->Body;
                const auto& Ref=Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
                for(int32 K:{0,1})
                {
                    const auto& Palm=Reader->Motion->Hands[K];
                    if(Palm.ContactHull.IsEmpty()){Finish(false,FString(TEXT("No hand shape for "))+Reader->Type);return;}
                    const FName NameOfHand=K?"hand_r":"hand_l";
                    const auto Wrist=Mesh->GetSocketTransform(NameOfHand,RTS_Component);
                    const auto Bind=Ref.GetBoneAbsoluteTransform(Mesh->GetBoneIndex(NameOfHand));
                    const FVector Pad=Palm.Target+Palm.Attitude.RotateVector(Palm.Pad);
                    const FVector In=(Wrist.GetRotation()*Bind.GetRotation().Inverse()).UnrotateVector(Palm.PaperNormal);
                    const FName WristParent=Mesh->GetParentBone(NameOfHand);
                    const auto Cuff=Mesh->GetSocketTransform(WristParent,RTS_Component).GetRotation()*
                        Ref.GetBoneAbsoluteTransform(Mesh->GetBoneIndex(WristParent)).GetRotation().Inverse();
                    const FVector Change=Cuff.UnrotateVector(Palm.PaperNormal)-In;
                    double Closest=-1000.;
                    for(const auto& Pt:Palm.ContactHull)
                        Closest=FMath::Max(Closest,Pt.Along(In,Change));
                    if(ReadingRoom)
                    {
                        const auto BodyToLeaf=Leaf->GetRelativeTransform().Inverse()*Reader->Tool->GetRelativeTransform().Inverse();
                        const auto IntoBook=BodyToLeaf.GetRotation();
                        const double D=K?-1.:1.;
                        const FQuat Tilt(FVector::RightVector,-.12*D);
                        const FVector WristAt=BodyToLeaf.TransformPosition(Wrist.GetLocation());
                        const FQuat ToLeaf=IntoBook*Wrist.GetRotation()*Bind.GetRotation().Inverse();
                        double Miss=1000.;
                        for(const auto& Pt:Palm.ContactHull)
                        {
                            const FVector H=WristAt+Pt.Bent(ToLeaf,IntoBook*Cuff);
                            const FVector Q=Tilt.UnrotateVector(H-FVector(D*8.,0.,.07)).GetAbs()-FVector(8.15,10.4,.13);
                            Miss=FMath::Min(Miss,Q.ComponentMax(FVector::ZeroVector).Size());
                        }
                        if(FMath::Abs(IntoBook.RotateVector(Palm.PaperNormal).Z)>.991)
                        {
#if WITH_EDITOR
                            const FString Suffix=K?TEXT("_r"):TEXT("_l");
                            if(!Traits.Contains(Subject+TEXT("_skin_points")+Suffix) && At>2.)
                            {
                                FPalmSurface Check;
                                Check.Inspect(Reader->Body,NameOfHand,BodyToLeaf,K);
                                if(!Check.Samples){Finish(false,TEXT("Missing hand data in the editor"));return;}
                                Trait(TEXT("skin_checks"));
                                Peak(TEXT("skin_miss"),Check.Gap);
                                Peak(TEXT("skin_through"),Check.Depth);
                                Peak(*(Subject+TEXT("_skin_points")+Suffix),Check.Samples);
                                Peak(*(Subject+TEXT("_skin_near")+Suffix),Check.Near);
                                Peak(*(Subject+TEXT("_skin_air")+Suffix),Check.Gap);
                                Peak(*(Subject+TEXT("_skin_in")+Suffix),Check.Depth);
                            }
#endif
                            Trait(TEXT("cover_tests"));
                            Peak(TEXT("cover_gap"),Miss);
                            Peak(*(FString(S.Name)+TEXT("_edge_")+(K?TEXT("r"):TEXT("l"))),Miss);
                        }
                        if(Reader->Motion->Hands[K].Weight<.999f)
                            {Finish(false,TEXT("Dropped book"));return;}
                    }
                    const double Over=Closest+Palm.PaperNormal.Dot(Wrist.GetTranslation()-Pad)-.036;
                    Trait(TEXT("reading_grips"));
                    Peak(*(FString(S.Name)+TEXT("_penetration")),Over);
                    Peak(*(FString(S.Name)+TEXT("_gap")),-Over);
                    if(Over>.1 || Over<-.42)Trait(TEXT("off_book"));
                }
            }
            if(!Broad && At>3.)
            {
                const double F=Reader->Fold;
                if(F>.0 && F<1.)
                {
                    Trait(TEXT("leaf_frames"));
                    if(ReadingRoom)
                    {
                        const auto Held=Subject+TEXT("_turn");
                        if(!Traits.Contains(Held))Trait(TEXT("reader_flips"));
                        Trait(*Held);
                    }
                    const auto& V=Section->ProcVertexBuffer;
                    for(int32 I=2*23*9;I<V.Num();++I)
                    {
                        if(V[I].Position.ContainsNaN() || V[I].Normal.ContainsNaN())
                        {Finish(false,TEXT("Bad book mesh"));return;}
                        if(I%23!=0)
                            Peak(TEXT("page_stretch"),FMath::Abs(FVector::Distance(V[I-1].Position,V[I].Position)-15.874/22.));
                    }
                }
                auto ProofPage=[&](double When,const TCHAR* Tag)
                {if(FMath::Abs(F-When)<.056)Photograph(FString(S.Name)+Tag);};
                ProofPage(.0,TEXT("Flat"));ProofPage(.20,TEXT("Rise"));ProofPage(.50,TEXT("Fold"));
                ProofPage(.74,TEXT("Fall"));ProofPage(.973,TEXT("Close"));
            }
        }
        if(At>1.81)Photograph(S.Name);
        if(At>5.01)Photograph(FString(S.Name)+TEXT("Late"));
    }
    else
    {
        Scope(S.Ear*100.,S.Look*100.,76.f);
        if(At>2.97)Photograph(S.Name);
    }
    if(At<S.Length)return;
    const int32 Source=S.Location;
    if(Source>=0)
    {
        const auto Level=Sound.Flow[Source];
        Peak(*(FString(S.Name)+TEXT("_gain")),Level);
        if(Level<.031f || !IsValid(Sound.Springs[Source]) || !Sound.Springs[Source]->IsPlaying() ||
            (Source==1 && Sound.Flow[0]>.017f))
        {Finish(false,FString(TEXT("Wrong acoustic position "))+S.Name);return;}
        Trait(TEXT("beds"));
    }
    ++Index;RouteAction=0;
}
