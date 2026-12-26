#include "RiverRecital.h"
#include "RiverEaves.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "Kismet/GameplayStatics.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Sound/SoundBase.h"
#include "Engine/World.h"

void FRiverRecital::Open(ARiverEaves& H)
{
    bTest=FParse::Param(FCommandLine::Get(),TEXT("RecitalTest"));
    const auto Data=River::Read(TEXT("Visitors"));
    if(!Data){UE_LOG(LogTemp,Warning,TEXT("BIAN missing Visitors"));return;}
    for(const auto& A:Data->GetObjectField(TEXT("seconds"))->Values)
        Seconds.Add(FString(A.Key.ToView()),float(A.Value->AsNumber()));
    for(const auto& A:Data->GetObjectField(TEXT("utterances"))->Values)
        Lines.Add(FString(A.Key.ToView()),A.Value->AsString());

    LoadMouths();
    if(const auto CastList=River::Read(TEXT("Riverfolk")))
        for(const auto& Person:CastList->GetArrayField(TEXT("residents")))
        {
            const auto& Detail=Person->AsObject();
            bool Small=false;
            Detail->TryGetBoolField(TEXT("child"),Small);
            if(!Small)Styles.FindOrAdd(Detail->GetStringField(TEXT("skin"))).Add(Detail->GetStringField(TEXT("id")));
        }
    // Identify a walker by the starting mark. Several roles use the same mesh.
    TSet<int32> Taken;
    for(const auto& A:Data->GetObjectField(TEXT("porches"))->Values)
    {
        const auto& At=A.Value->AsObject();
        const auto X=At->GetIntegerField(TEXT("x")),Y=At->GetIntegerField(TEXT("y"));
        const FString Body=At->GetStringField(TEXT("body"));
        const int32 Person=H.People.IndexOfByPredicate([&](const FVisitor& N)
        {
            return N.Type==Body && FMath::Abs(N.At.X-X)<.51 && FMath::Abs(N.At.Y-Y)<.51;
        });
        if(Person==INDEX_NONE || Taken.Contains(Person) || !Seconds.Contains(FString(A.Key.ToView())))
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN missing street reader %s %s %d %d"),*FString(A.Key.ToView()),*Body,X,Y);
            ++Missing;
            continue;
        }
        Taken.Add(Person);
        Porches.Add({FString(A.Key.ToView()),At->GetStringField(TEXT("role")),At->GetStringField(TEXT("line")),Person});
    }
    Porches.Sort([](const FPorch& A,const FPorch& B){return A.Key<B.Key;});
    UE_LOG(LogTemp,Display,TEXT("BIAN recital %d lines %d speakers, %d bystanders"),Seconds.Num(),Lines.Num(),Porches.Num());
}

bool FRiverRecital::Reading(const FString& Id)const
{
    return Reader==INDEX_NONE && Last==Id && Audio.IsValid() && Audio->IsPlaying();
}

void FRiverRecital::Hush()
{
    if(Audio.IsValid() && Audio->IsPlaying())Audio->FadeOut(.071f,0.f);
    Audio.Reset();
    Remaining=0.f;
    Caption.Reset();Speaker.Reset();Last.Reset();
    Reader=Talker=Track=INDEX_NONE;
}

namespace
{
    FVector Earshot(const FVisitor& N)
    {
        return N.Body->GetComponentLocation()+FVector(0.,0.,(N.Seated?111.:144.)*N.Size);
    }
}

void FRiverRecital::Speak(ARiverEaves& H,const FString& Key,int32 At)
{
    Hush();
    if(Key.IsEmpty())return;
    ++Requests;
    Last=Key;
    USoundBase* Sample=River::Asset<USoundBase>(TEXT("Visitors/VO_")+Key);
    if(!Sample || Length(Key)<=.0f)
    {
        ++Missing;
        UE_LOG(LogTemp,Warning,TEXT("BIAN missing voice %s"),*Key);
        return;
    }
    Remaining=Sample->GetDuration()+.12f;
    if(Porches.IsValidIndex(At))
    {
        auto& Porch=Porches[At];
        Porch.Again=Elapsed+Fortune.FRandRange(76.f,124.f);
        Reader=Porch.Person;
        ++Calls;
        Audio=UGameplayStatics::SpawnSoundAtLocation(H.Player,Sample,Earshot(H.People[Reader]),
            FRotator::ZeroRotator,.578f,1.f,0.f,H.Player->Sound?H.Player->Sound->FestivalRange():nullptr);
        Caption=Porch.Text;
        Speaker=Porch.Name;
        Remaining=FMath::Max(2.36f,Remaining);
    }
    else
    {
        // The intimate camera may orbit behind the speaker or inside a hall.
        // Keep its dialogue on a dry centre channel, independent of the lens.
        Audio=UGameplayStatics::SpawnSound2D(H.Player,Sample,.886f);
    }
    Talker=Reader!=INDEX_NONE?Reader:H.Focal;
    Began=Elapsed;
    if(const int32* AtFrame=Poses.Find(Key))Track=*AtFrame;
    Next=Elapsed+Remaining+Fortune.FRandRange(7.3f,12.9f);
    if(Audio.IsValid() && Audio->IsPlaying())++Started;
    if(bTest)UE_LOG(LogTemp,Display,TEXT("BIAN reading %s visit %d person %d %.3f started %d"),
        *Key,H.Visits,Reader,Length(Key),int32(Audio.IsValid() && Audio->IsPlaying()));
}

bool FRiverRecital::Listen(ARiverEaves& H)
{
    const auto* P=H.Player.Get();
    const auto* C=P->Crowd.Get();
    if(!C || (C->bQuiet && !bTest) || C->WaitingForReply() || C->Breeze.Active() ||
       C->Listening>.01 || C->SpeechTime>0.f || P->bMap || P->bHelp || P->bTitle ||
       P->bFraming || P->bQuitConfirm || H.Journal.bMenu || P->Mode!=ERunnerMove::Free)return false;
    const FVector Here=P->GetActorLocation()+FVector(0.,0.,48.);
    if(Reader!=INDEX_NONE)
    {
        auto& N=H.People[Reader];
        if(!N.Body || !N.Body->IsVisible() || N.Missing || N.Flinch>.1f ||
            FVector::DistSquared(Here,Earshot(N))>FMath::Square(970.))return false;
        if(Audio.IsValid())Audio->SetWorldLocation(Earshot(N));
        return true;
    }
    if(Elapsed<Next || C->Cooldown>0.f)return true;
    Next=Elapsed+.43f;
    int32 Pick=INDEX_NONE;
    double Best=FMath::Square(476.);
    const FCollisionQueryParams Params(SCENE_QUERY_STAT(Veranda),false,P);
    for(int32 I=0;I<Porches.Num();++I)
    {
        const auto& Porch=Porches[I];
        const auto& N=H.People[Porch.Person];
        if(Porch.Again>Elapsed || N.Missing || !N.Body || !N.Body->IsVisible() || N.Flinch>.1f)continue;
        const FVector Mouth=Earshot(N);
        const double D=FVector::DistSquared(Here,Mouth);
        if(D>=Best || FMath::Abs(Mouth.Z-Here.Z)>175.)continue;
        if(H.GetWorld()->LineTraceTestByChannel(Here,Mouth,ECC_Visibility,Params))continue;
        Pick=I;
        Best=D;
    }
    if(Pick!=INDEX_NONE)Speak(H,Porches[Pick].Key,Pick);
    return true;
}

void FRiverRecital::Step(ARiverEaves& H,float Dt)
{
    Elapsed+=Dt;Remaining=FMath::Max(0.f,Remaining-Dt);
    if(Remaining<=0.f && Reader!=INDEX_NONE)Hush();
    // A remembered voice comes from the folio, never the actor's current
    // location. Silencing, turning a leaf or closing the book ends the cue.
    if((H.Journal.Parting.bOpen || (H.Selected==INDEX_NONE && H.Journal.Recall())) && !H.Journal.Echo.IsEmpty())
    {
        auto& Page=H.Journal.Echo;
        if(Visit!=-2 || Last!=Page)
        {
            Visit=-2;
            Speak(H,Page);
            Track=Talker=INDEX_NONE;
        }
        else if(Remaining<=0.f){Page.Reset();Hush();Visit=-1;}
        return;
    }
    if(Visit==-2){Hush();Visit=-1;Next=Elapsed+2.56f;}
    if(H.Selected==INDEX_NONE)
    {
        if(Visit>=0){Hush();Visit=-1;Next=Elapsed+2.56f;}
        if(!Listen(H) && Reader!=INDEX_NONE){Hush();Next=Elapsed+2.f;}
        return;
    }
    if(Visit!=H.Visits)
    {
        Hush();
        Visit=H.Visits;
        if(H.Player->Crowd && H.Player->Crowd->SpeechTime>0)H.Player->Crowd->ClearHearing(.09f);
    }
    if(H.Exit>=0.f || H.Tutor.Page()){if(!Last.IsEmpty())Hush();return;}
    if(H.Act<.247f || (H.Current()==ERiverVisit::Outing && H.Act<H.Spring.SpeakAfter))return;
    FString Key;
    switch(H.Current())
    {
    case ERiverVisit::Tutor: Key=H.Tutor.Read().Recording;break;
    case ERiverVisit::Rumour: Key=H.Journal.Recording;break;
    case ERiverVisit::Quill: // Handwritten across the water.
    case ERiverVisit::Wells:
    case ERiverVisit::Cabinet:
    case ERiverVisit::Imprint:
    case ERiverVisit::Trace: // The player reads an inscription.
    case ERiverVisit::Parcel: break;
    default:
        if(auto* Id=Lines.Find(H.Speech))Key=*Id;
        else if(H.Current()==ERiverVisit::Kiln && H.Speech.StartsWith(TEXT("听仔细啦")))Key=TEXT("D070");
        break;
    }
    if(Key!=Last || (Press!=H.Clicks && H.Current()!=ERiverVisit::Outing))
    {
        Press=H.Clicks;
        Speak(H,Key);
    }
}

// Weights are sampled from the final cut of each utterance. They are
// small enough to keep resident, even when the corresponding wave is not.
void FRiverRecital::LoadMouths()
{
    Frames.Reset();Poses.Reset();
    TArray<uint8> Data;
    if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("River/Data/Veranda.bin"))) ||
       Data.Num()<8 || FMemory::Memcmp(Data.GetData(),"VER1",4)!=0)return;
    const auto U16=[&](int32 At){return Data[At]+256*int32(Data[At+1]);};
    if(U16(4)!=60 || U16(6)!=Seconds.Num())return;
    TMap<FString,int32> Keys;
    int32 I=8;
    for(int32 L=0;L<Seconds.Num();++L)
    {
        if(!Data.IsValidIndex(I))return;
        const int32 K=Data[I++];
        if(!K || K>=64 || !Data.IsValidIndex(I+K+1))return;
        const FString Id(K,reinterpret_cast<const ANSICHAR*>(Data.GetData()+I));
        I+=K;
        const int32 Count=U16(I);
        if(Count<2 || !Seconds.Contains(Id) || Keys.Contains(Id) ||
           FMath::Abs(Count-1-Length(Id)*60.f)>1.1f || I+2+Count*4>Data.Num())return;
        Keys.Add(Id,I);
        I+=2+Count*4;
    }
    if(I!=Data.Num())return;
    Poses=MoveTemp(Keys);
    Frames=MoveTemp(Data);
}

void FRiverRecital::Dress(FVisitor& N,int32 Index)
{
    if(N.bFixedVisage){++FixedVisages;return;}
    if(!N.Expression.Fit(N.Body->GetSkeletalMeshAsset(),Index+391))return;
    ++Fitted;
    const auto* Mesh=N.Body->GetSkeletalMeshAsset();
    N.Eyes=FMath::Clamp(N.Expression.Sightline(*Mesh,N.Type)*N.Size,104.,185.);
    // Alternate garments own an independent UV layout and facial chart.
    // Reusing a livery instance here maps an adult atlas onto a child.
    if(!N.Gait.IsNone() || !N.Portrait.IsEmpty())return;
    auto* Clothes=Styles.Find(N.Type);
    if(!Clothes || Clothes->IsEmpty())return;
    // Equal bodies should not line a school desk in identical clothes.
    // Keep this actor's dye stable when the story moves to a different hall.
    int32& Hue=Worn.FindOrAdd(N.Type);
    const auto& Swatch=(*Clothes)[Hue++%Clothes->Num()];
    if(auto* Cloth=River::Asset<UMaterialInterface>(TEXT("People/Livery/MI_")+Swatch))N.Body->SetMaterial(0,Cloth);
}

void FRiverRecital::Expression(FVisitor& N,int32 Index,const FVector& Aim,bool Attentive,double Distance)
{
    auto& Face=N.Expression;
    if(!Face.bFace)return;
    static const FName Shapes[]={TEXT("Part"),TEXT("Round"),TEXT("Spread"),TEXT("Lift"),TEXT("Blink")};
    const bool Speaking=Talker==Index && Track!=INDEX_NONE;
    float Shape[5]={};
    if(Speaking)
    {
        const int32 Count=Frames[Track]+256*int32(Frames[Track+1]);
        const float Time=FMath::Max(0.f,Elapsed-Began-.043f)*60;
        const int32 Frame=FMath::FloorToInt(Time);
        if(Frame<Count-1)
        {
            const int32 K=Track+2+4*Frame;
            for(int32 Channel=0;Channel<4;++Channel)
                Shape[Channel]=FMath::Lerp(float(Frames[K+Channel]),float(Frames[K+Channel+4]),Time-Frame)/255.f;
            if(Shape[0]>.12f)++Vowels;
            if(N.Type==TEXT("Lecturer"))Shape[0]*=.83f;
        }
        else Track=INDEX_NONE;
    }
    if(Speaking || Attentive || Distance<1260.)
    {
        Shape[4]=Face.Lid(Index+391,Elapsed);
        if(Elapsed>=Face.NextLook)Face.Attend(N.Body,Index+391,Aim,Elapsed,Attentive);
    }
    for(int32 I=0;I<5;++I)
    {
        if(Face.Sent[I]==Shape[I])continue;
        Face.Sent[I]=Shape[I];
        N.Body->SetMorphTarget(Shapes[I],Shape[I],true);
    }
}
