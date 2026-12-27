#include "RiverJournal.h"
#include "RiverTestimony.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverKeepsakes.h"
#include "RiverRobe.h"
#include "RiverSteel.h"
#include "RiverSound.h"
#include "Components/PointLightComponent.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "ProceduralMeshComponent.h"

namespace
{
    using FJsonNode=TSharedPtr<FJsonObject>;
    TArray<FString> ReadPage(const FJsonNode& Data,const FString& Key)
    {
        TArray<FString> Out;
        Data->TryGetStringArrayField(Key,Out);
        return Out;
    }
    void WritePage(const FJsonNode& Data,const FString& Key,const TArray<FString>& Values)
    {
        TArray<TSharedPtr<FJsonValue>> Rows;
        for(const auto& Value:Values)Rows.Add(MakeShared<FJsonValueString>(Value));
        Data->SetArrayField(Key,Rows);
    }
    FVector PositionOf(const TArray<TSharedPtr<FJsonValue>>& P)
    {
        return FVector(P[0]->AsNumber(),P[1]->AsNumber(),P[2]->AsNumber())*100.;
    }
}

const FBianSpot& FBianTale::Point(const FBianActor& Actor)const
{
    const FString* Slot=Now().Locations.Find(Actor.Key);
    return Spots.FindChecked(Slot?*Slot:Actor.Key);
}
int32 FBianTale::Part(int32 Site)const
{
    return Cast.IndexOfByPredicate([Site](const auto& P){return P.Site==Site;});
}
const FBianArticle* FRiverJournal::Find(const FString& Key)const
{
    return Ware.FindByPredicate([&](const auto& Item){return Item.Key==Key;});
}
const FBianCache* FRiverJournal::Here(int32 Site)const
{
    if(Site==INDEX_NONE)return nullptr;
    return Caches.FindByPredicate([Site](const auto& Deposit){return Deposit.Site==Site;});
}

bool FRiverJournal::Load()
{
    const auto Pages=River::Read(TEXT("Reeds"));
    const auto Roll=River::Read(TEXT("Parcels"));
    if(!Pages || !Roll || Pages->GetIntegerField(TEXT("version"))!=1 || Roll->GetIntegerField(TEXT("version"))!=1)return false;
    for(auto& Cell:Roll->GetArrayField(TEXT("goods")))
    {
        auto O=Cell->AsObject();
        FBianArticle& Item=Ware.AddDefaulted_GetRef();
        Item.Key=O->GetStringField(TEXT("id"));
        Item.Name=O->GetStringField(TEXT("title"));
        Item.Kind=O->GetIntegerField(TEXT("kind"));
        Item.Form=O->GetStringField(TEXT("form"));
        Item.Dye=O->GetIntegerField(TEXT("dye"));
        Item.Price=O->GetIntegerField(TEXT("price"));
        Item.bFree=O->GetBoolField(TEXT("own"));
        Item.Found=O->GetStringField(TEXT("found"));
        Item.Story=O->GetStringField(TEXT("about"));
        Item.Effect=O->GetStringField(TEXT("effect"));
        Item.Letter=O->GetStringField(TEXT("letter"));
        if(Item.bFree)Satchel.Add(Item.Key);
    }
    for(auto& Cell:Pages->GetArrayField(TEXT("tales")))
    {
        const auto O=Cell->AsObject();
        auto& T=Tales.AddDefaulted_GetRef();
        T.Key=O->GetStringField(TEXT("id"));T.Title=O->GetStringField(TEXT("title"));
        T.Area=O->GetStringField(TEXT("area"));T.First=O->GetStringField(TEXT("premise"));
        T.Clue=O->GetStringField(TEXT("clue"));
        if(!Find(T.Clue))return false;
        for(auto& P:O->GetArrayField(TEXT("points")))
        {
            const auto Place=P->AsObject();
            const auto& Pos=Place->GetArrayField(TEXT("at"));
            auto& S=T.Spots.Add(Place->GetStringField(TEXT("id")));
            S.Name=Place->GetStringField(TEXT("place"));
            S.Stand=PositionOf(Pos);S.Facing=Pos[3]->AsNumber();S.Distance=Pos[4]->AsNumber()*100.;
        }
        for(auto& P:O->GetArrayField(TEXT("people")))
        {
            auto Person=P->AsObject();
            auto& A=T.Cast.AddDefaulted_GetRef();
            A.Key=Person->GetStringField(TEXT("id"));A.Name=Person->GetStringField(TEXT("name"));
            A.Body=Person->GetStringField(TEXT("body"));A.Job=Person->GetStringField(TEXT("pose"));
            A.Scale=Person->GetNumberField(TEXT("scale"));
            if(!T.Spots.Contains(A.Key))return false;
        }
        const auto Panel=O->GetObjectField(TEXT("trace"));
        auto& Trace=T.Trace;
        Trace.Body=Panel->GetStringField(TEXT("body"));
        Trace.Title=Panel->GetStringField(TEXT("title"));
        const auto& PlaceAt=Panel->GetArrayField(TEXT("at"));
        const auto& StandAt=Panel->GetArrayField(TEXT("stand"));
        const auto& Wide=Panel->GetArrayField(TEXT("wide"));
        Trace.Origin=PositionOf(PlaceAt);
        Trace.Yaw=FRotator(0.,PlaceAt[3]->AsNumber(),0.);
        Trace.Stand=Trace.At(StandAt[0]->AsNumber()*100.,StandAt[1]->AsNumber()*100.,0.);
        Trace.Height=Wide[0]->AsNumber()*100.;
        Trace.Wide=Wide[1]->AsNumber()*100.;
        Trace.Plinth=Panel->GetNumberField(TEXT("envelope"))*100.;
        for(const auto& Pair:Panel->GetObjectField(TEXT("leaves"))->Values)
        {
            const auto Note=Pair.Value->AsObject();
            auto& DetailPage=Trace.Leaves.Add(FString(Pair.Key.ToView()));
            DetailPage.Actor=Note->GetStringField(TEXT("who"));
            DetailPage.Read=Note->GetStringField(TEXT("read"));
            DetailPage.Inspect=Note->GetStringField(TEXT("ask"));
            DetailPage.Close=Note->GetStringField(TEXT("detail"));
            DetailPage.Mesh=Note->GetStringField(TEXT("mesh"));
            const auto& LookAt=Note->GetArrayField(TEXT("focus"));
            DetailPage.Focus=PositionOf(LookAt);
            DetailPage.Width=LookAt[3]->AsNumber()*100.;
            DetailPage.Elevation=FMath::DegreesToRadians(LookAt.Num()>4?LookAt[4]->AsNumber():8.);
            if(!T.Cast.ContainsByPredicate([&](const FBianActor& A){return A.Key==DetailPage.Actor;}))return false;
        }
        if(!Trace.Leaves.Contains(TEXT("start")))return false;
        for(auto& B:O->GetArrayField(TEXT("scenes")))
        {
            auto Scene=B->AsObject();
            FString Id=Scene->GetStringField(TEXT("id"));
            auto& D=T.Scenes.Add(Id);D.Id=Id;
            D.Title=Scene->GetStringField(TEXT("caption"));
            D.Hint=Scene->GetStringField(TEXT("notice"));
            D.bEnd=Scene->GetBoolField(TEXT("end"));
            if(D.bEnd)
            {
                if(!Trace.Leaves.Contains(Id))return false;
                D.Afterword=Scene->GetStringField(TEXT("afterword"));
                D.Panel=Scene->GetIntegerField(TEXT("panel"));
                if(D.Panel<0 || D.Panel>3 || !T.Cast.ContainsByPredicate([&](const auto& A){return A.Key==D.Afterword;}))
                    return false;
            }
            D.Seconds=Scene->GetNumberField(TEXT("seconds"));
            D.Expiry=Scene->GetStringField(TEXT("default"));
            if(D.Seconds>0)D.Lead=Scene->GetStringField(TEXT("speaker"));
            D.Gifts=ReadPage(Scene,TEXT("items"));
            for(const auto& Item:D.Gifts)if(!Find(Item))return false;
            for(auto& M:Scene->GetObjectField(TEXT("moves"))->Values)
            {
                if(!T.Spots.Contains(M.Value->AsString()))return false;
                D.Locations.Add(FString(M.Key.ToView()),M.Value->AsString());
            }
            for(auto& Part:Scene->GetObjectField(TEXT("parts"))->Values)
            {
                auto Lines=Part.Value->AsObject();
                auto& R=D.Lines.Add(FString(Part.Key.ToView()));
                R.Line=Lines->GetStringField(TEXT("text"));
                R.Voice=Lines->GetStringField(TEXT("vo"));
                Lines->TryGetStringField(TEXT("observation"),R.Observation);
                for(auto& Q:Lines->GetArrayField(TEXT("lines")))
                {
                    const auto V=Q->AsObject();
                    R.Questions.Add({V->GetStringField(TEXT("next")),V->GetStringField(TEXT("say")),V->GetStringField(TEXT("test"))});
                }
            }
            for(const auto& Person:T.Cast)if(!D.Lines.Contains(Person.Key))return false;
        }
        if(!T.Scenes.Contains(TEXT("start")))return false;
        for(const auto& B:T.Scenes)
        {
            if(B.Value.Seconds>0 && !T.Scenes.Contains(B.Value.Expiry))return false;
            for(const auto& L:B.Value.Lines)for(const auto& Q:L.Value.Questions)
                if(!T.Scenes.Contains(Q.Next))return false;
        }
    }
    return !Tales.IsEmpty() && Find(TEXT("Heron")) && Find(TEXT("OldJian"));
}

void FRiverJournal::Open(ARiverEaves& H)
{
    OriginalSites=H.Sites.Num();
    if(!H.Player || !H.Player->bHeron)return;
    if(!Load()){UE_LOG(LogTemp,Error,TEXT("No usable Bianjing manuscript"));return;}
    FString Test;
    bIsolated=FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Test) ||
        FParse::Param(FCommandLine::Get(),TEXT("RiverNoSave"));
    bWritable=!bIsolated;
    Dress=H.Player->bNightPost?TEXT("Heron"):TEXT("Reed");
    Blade=TEXT("OldJian");
    if(bWritable)OpenFile(FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Folio"),TEXT("Crossing.json")));
    if(Satchel.Contains(TEXT("ClayPrint")))H.Seal=3;
    if(!GUsingNullRHI)H.WovenSample=River::Asset<UMaterialInterface>(TEXT("People/NightHeron/M_ThreadSample"));
    bReady=true;
    for(int32 I=0;I<Tales.Num();++I)
    {
        auto& T=Tales[I];
        for(auto& P:T.Cast)
        {
            auto& S=T.Point(P);
            P.Guest=H.Guest(P.Body,P.Job,0.,0.,0.,0.,P.Scale);
            P.Site=H.Sites.Num();
            H.Site(ERiverVisit::Rumour,TEXT("Tale")+T.Key+P.Key,P.Name,
                TEXT("与")+P.Name+TEXT("交谈　·　")+T.Title,0,0,0,S.Facing,T.First,P.Guest,151.);
        }
    }
    Wear(H,Dress,false);
    Wear(H,Blade,false);
    Layout(H);
    for(auto& T:Tales)
    {
        auto& Public=T.Trace;
        Public.Index=H.Sites.Num();
        const auto At=Public.Stand*.01;
        H.Site(ERiverVisit::Trace,Public.Body,Public.Title,TEXT("细看")+Public.Title,
               At.X,At.Y,At.Z,Public.Yaw.Yaw-90.,T.Detail().Read,INDEX_NONE,133.);
    }
    // Leaving in the middle of an announced countdown is silence, including
    // when the process was closed before the answer could be saved.
    for(int32 I=0;I<Tales.Num();++I)
        if(Tales[I].Now().Seconds>0.f)Commit(H,I,Tales[I].Now().Expiry);
    Relocate(H);
    SetLamp(H);
}

void FRiverJournal::Layout(ARiverEaves& H)
{
    const auto Roll=River::Read(TEXT("Parcels"));
    for(auto& Cell:Roll->GetArrayField(TEXT("caches")))
    {
        auto Entry=Cell->AsObject();
        const auto& P=Entry->GetArrayField(TEXT("stop"));
        FBianCache& C=Caches.AddDefaulted_GetRef();
        C.Key=Entry->GetStringField(TEXT("item"));C.bChest=Entry->GetBoolField(TEXT("chest"));
        C.Site=H.Sites.Num();C.Facing=P[3]->AsNumber();
        const FVector Stand=PositionOf(P)*.01;
        C.Origin=(Stand+FRotator(0,C.Facing,0).Vector()*P[4]->AsNumber()+FVector(0,0,P[5]->AsNumber()))*100.;
        const auto* V=Find(C.Key);
        H.Site(ERiverVisit::Parcel,TEXT("Seek")+C.Key,C.bChest?FString(RiverFind::Trunk(C.Key).Title):V->Name,
            C.bChest?FString(TEXT("开匣")):TEXT("细看")+V->Name,
            Stand.X,Stand.Y,Stand.Z,C.Facing,V->Story,INDEX_NONE,128.);
        MakeCache(H,C);
    }
    Vendor=H.Sites.Num();
    int32 ClerkId=H.Guest(TEXT("GateClerk"),TEXT("Listen"),117.28,-63.79,0,-90,.951);
    H.Site(ERiverVisit::Peddler,TEXT("Exchange"),TEXT("高行商"),TEXT("看高行商的货品"),
        117.28,-65.27,0,90,TEXT("衣裳按身量，刀按分量。那盏灯么，认人。你先看看，不急着掏钱。"),ClerkId);
}

bool FRiverJournal::Inactive(int32 Index)const
{
    if(Index<OriginalSites)return false;
    if(const auto* C=Here(Index))return Satchel.Contains(C->Key);
    return false;
}
void FRiverJournal::Relocate(ARiverEaves& H)
{
    for(auto& T:Tales)T.Trace.Show(H,T.Detail());
    for(const auto& T:Tales)for(const auto& A:T.Cast)
    {
        const auto& Point=T.Point(A);
        auto& S=H.Sites[A.Site];
        auto& N=H.People[A.Guest];
        if(!Point.Stand.Equals(S.Mark,1.) && !S.Mark.IsNearlyZero())++Transfers;
        S.Mark=Point.Stand;S.Face=Point.Facing;
        N.At=Point.Stand+FRotator(0,Point.Facing,0).Vector()*Point.Distance;
        N.Angle=Point.Facing+180.;
        N.Witness=FName(*A.Key);
        N.Exhibit=River::Testimony::Exhibit(T,N.Witness);
    }
    Direct(H,Trail);
}

bool FRiverJournal::Reward(ARiverEaves& H,const FString& Key)
{
    const auto* Item=Find(Key);
    if(!Item || Satchel.Contains(Key))return false;
    Satchel.Add(Key);
    NewPassage=(Item->Crossing() || Key.StartsWith(TEXT("Ash")))?Key:FString();
    if(Obtained<=0.f || Receipt.IsEmpty())Receipt=TEXT("收入行囊　")+Item->Name;
    else Receipt+=TEXT("、")+Item->Name;
    Obtained=3.87f;
    if(H.Player->Sound && H.Current()!=ERiverVisit::Parcel)H.Player->Sound->Cue("Rustle");
    return true;
}

bool FRiverJournal::Equipped(const FBianArticle& Item)const
{
    return Item.Key==Dress || Item.Key==Blade || Item.Key==Charm;
}
bool FRiverJournal::Wear(ARiverEaves& H,const FString& Id,bool Save)
{
    const auto* Item=Find(Id);
    if(!Item || !Satchel.Contains(Id) || !H.Player)return false;
    if(Save && (Item->Kind==0 || Item->Kind==1) && Equipped(*Item))return true;
    auto& P=*H.Player;
    if(Item->Kind==0)
    {
        Dress=Id;
        P.WearPost(Id!=TEXT("Reed"));
        if(P.Robe)P.Robe->Tailor(Id);
    }
    else if(Item->Kind==1)
    {
        if(!P.Steel.IsValid() || P.Steel->IsBusy())return false;
        Blade=Id;P.Steel->Replace(Id);
    }
    else if(Item->Kind==5)
    {
        Charm=Charm==Id?FString():Id;
        SetLamp(H);
    }
    else return false;
    if(Save)
    {
        Status=Equipped(*Item)?TEXT("已装备　")+Item->Name:TEXT("已卸下　")+Item->Name;
        Flash=2.21f;
        if(P.Sound)P.Sound->Cue("Rustle");
        Persist();
    }
    return true;
}
void FRiverJournal::SetLamp(ARiverEaves& H)
{
    if(Charm==TEXT("Firefly") && !GUsingNullRHI)
    {
        if(!Lamp)
        {
            Lamp=NewObject<UPointLightComponent>(&H);
            Lamp->SetupAttachment(H.Player->GetRootComponent());
            Lamp->SetMobility(EComponentMobility::Movable);
            Lamp->SetCastShadows(false);
            Lamp->SetLightColor(FLinearColor(1.f,.592f,.281f));
            Lamp->SetAttenuationRadius(568.f);
            Lamp->SetRelativeLocation({36.,31.,40.});
            Lamp->RegisterComponent();
        }
        Lamp->SetVisibility(true);
    }
    else if(Lamp)Lamp->SetVisibility(false);
}

void FRiverJournal::Persist()
{
    if(!bWritable || Path.IsEmpty())return;
    auto Data=MakeShared<FJsonObject>();
    Data->SetNumberField(TEXT("version"),1);
    WritePage(Data,TEXT("owned"),Satchel.Array());
    Data->SetStringField(TEXT("coat"),Dress);
    Data->SetStringField(TEXT("weapon"),Blade);
    Data->SetStringField(TEXT("amulet"),Charm);
    Data->SetNumberField(TEXT("cash"),Change);
    Data->SetNumberField(TEXT("verses"),Verses);
    Data->SetNumberField(TEXT("primer"),Primer);
    Data->SetNumberField(TEXT("fengle"),Fengle);
    if(Tales.IsValidIndex(Trail) && !Guide.IsEmpty())
    {
        Data->SetStringField(TEXT("trail"),Tales[Trail].Key);
        Data->SetStringField(TEXT("witness"),Guide);
    }
    auto History=MakeShared<FJsonObject>();
    for(const auto& T:Tales)
    {
        auto Entry=MakeShared<FJsonObject>();
        WritePage(Entry,TEXT("path"),T.Route);
        WritePage(Entry,TEXT("ends"),T.Endings.Array());
        History->SetObjectField(T.Key,Entry);
    }
    Data->SetObjectField(TEXT("stories"),History);
    FString Json;
    auto Writer=TJsonWriterFactory<>::Create(&Json);
    IFileManager& Files=IFileManager::Get();
    const auto Temp=Path+TEXT(".part");
    const auto Backup=Path+TEXT(".bak");
    if(!FJsonSerializer::Serialize(Data,Writer) || !Files.MakeDirectory(*FPaths::GetPath(Path),true) ||
       !FFileHelper::SaveStringToFile(Json,*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ||
       (Files.FileExists(*Path) && Files.Copy(*Backup,*Path,true,false)!=COPY_OK) ||
       !Files.Move(*Path,*Temp,true,false))
    {
        UE_LOG(LogTemp,Warning,TEXT("Could not save the Bian folio. Retaining in-memory progress."));
        bWritable=false;
    }
}
void FRiverJournal::OpenFile(const FString& File)
{
    // Try a complete generation first. An interrupted replace may have left
    // the previous generation or the newly serialised .part without a main.
    // Never use the damaged file itself as the next write destination.
    bRecovered=false;
    Path=File;
    const bool Main=FPaths::FileExists(File);
    if(Main && Restore())return;
    bool Corrupt=Main;
    const FString Fresh=File+TEXT(".recovered");
    const FString Options[]={Fresh,Fresh+TEXT(".part"),Fresh+TEXT(".bak"),
        File+TEXT(".part"),File+TEXT(".bak")};
    for(const auto& F:Options)
    {
        if(!FPaths::FileExists(F))continue;
        Path=F;
        if(Restore())
        {
            bRecovered=true;
            // Move forward beside a torn original. If this second generation
            // is also damaged, allow reading but keep both copies intact.
            bWritable=F==Fresh || !FPaths::FileExists(Fresh);
            Path=Fresh;
            UE_LOG(LogTemp,Warning,TEXT("Recovered the Bian folio from a previous generation."));
            return;
        }
        Corrupt=true;
    }
    Path=File;
    if(Corrupt)
    {
        bWritable=false;
        UE_LOG(LogTemp,Warning,TEXT("Unrecognized journey. Running without writes."));
    }
}

bool FRiverJournal::Restore()
{
    if(Path.IsEmpty())return false;
    FString Json;
    TSharedPtr<FJsonObject> Data;
    if(IFileManager::Get().FileSize(*Path)>1024*1024 || !FFileHelper::LoadFileToString(Json,*Path) ||
       !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Data) || !Data)return false;
    double Version=0.,Money=0.;
    FString Cloth,Weapon,Magic;
    TArray<FString> Items;
    const FJsonNode* History=nullptr;
    if(!Data->TryGetNumberField(TEXT("version"),Version) || Version!=1. ||
        !Data->TryGetNumberField(TEXT("cash"),Money) || Money<0 || Money>3000. || Money!=int32(Money) ||
        !Data->TryGetStringArrayField(TEXT("owned"),Items) || Items.IsEmpty() || Items.Num()>Ware.Num() ||
        !Data->TryGetStringField(TEXT("coat"),Cloth) || !Data->TryGetStringField(TEXT("weapon"),Weapon) ||
        !Data->TryGetStringField(TEXT("amulet"),Magic) || !Data->TryGetObjectField(TEXT("stories"),History))return false;
    TSet<FString> Seen;
    for(auto& Id:Items)
    {
        if(!Find(Id) || Seen.Contains(Id))return false;
        Seen.Add(Id);
    }
    for(const auto& Item:Ware)if(Item.bFree && !Seen.Contains(Item.Key))return false;
    auto Valid=[&](const FString& K,int32 Type){return Seen.Contains(K) && Find(K)->Kind==Type;};
    if(!Valid(Cloth,0) || !Valid(Weapon,1) || (!Magic.IsEmpty() && !Valid(Magic,5)))return false;
    TArray<FBianTale> Copy=Tales;
    for(auto& T:Copy)
    {
        T.Route.Reset();T.Endings.Reset();
        const FJsonNode* Booklet=nullptr;
        if(!(*History)->TryGetObjectField(T.Key,Booklet))continue;
        TArray<FString> Ends;
        if(!(*Booklet)->TryGetStringArrayField(TEXT("path"),T.Route) ||
           !(*Booklet)->TryGetStringArrayField(TEXT("ends"),Ends))return false;
        if(T.Route.Num()>T.Scenes.Num() || (!T.Route.IsEmpty() && T.Route[0]!=TEXT("start")))return false;
        for(const auto& Id:Ends)
        {
            if(!T.Scenes.Contains(Id) || !T.Scenes[Id].bEnd)return false;
            T.Endings.Add(Id);
        }
        TSet<FString> Prior;
        for(int32 I=0;I<T.Route.Num();++I)
        {
            const auto& Id=T.Route[I];
            if(!T.Scenes.Contains(Id) || Prior.Contains(Id))return false;
            if(I>0)
            {
                const auto& Prev=T.Scenes[T.Route[I-1]];
                bool Leads=Prev.Expiry==Id;
                for(const auto& Pair:Prev.Lines)for(const auto& Q:Pair.Value.Questions)Leads|=Q.Next==Id;
                if(!Leads)return false;
            }
            Prior.Add(Id);
        }
        if(T.Now().bEnd && !T.Endings.Contains(T.Now().Id))return false;
    }
    double Mask=0.;
    if(Data->HasField(TEXT("verses")) && (!Data->TryGetNumberField(TEXT("verses"),Mask) ||
       !FMath::IsFinite(Mask) || Mask<0. || Mask>511. || int32(Mask)!=Mask ||
       (Mask>0. && !Seen.Contains(TEXT("EarCup")))))return false;
    double Result=0.;
    if(Data->HasField(TEXT("primer")) && (!Data->TryGetNumberField(TEXT("primer"),Result) ||
       !FMath::IsFinite(Result) || Result<0. || Result>4. || int32(Result)!=Result ||
       (Result>0. && !Seen.Contains(TEXT("ClayPrint")))))return false;
    double Doors=0.;
    if(Data->HasField(TEXT("fengle")) && (!Data->TryGetNumberField(TEXT("fengle"),Doors) ||
       !FMath::IsFinite(Doors) || Doors<0. || Doors>63. || int32(Doors)!=Doors ||
       ((int32(Doors)&4)!=0 && (int32(Doors)&3)!=3) ||
       ((int32(Doors)&8)!=0 && (int32(Doors)&7)!=7)))return false;
    Fengle=int32(Doors);
    Primer=int32(Result);
    Verses=int32(Mask);
    LeafVerse=INDEX_NONE;
    for(int32 Id=0;Id<9;++Id)if(Verses&(1<<Id)){LeafVerse=Id;break;}
    // A retired guide should not invalidate an otherwise good save.
    // Rebuild the actual destination from the current role and scene.
    Trail=INDEX_NONE;Guide.Reset();Objective.Reset();Destination=FVector::ZeroVector;
    FString BookId,RoleId;
    if(Data->TryGetStringField(TEXT("trail"),BookId) && Data->TryGetStringField(TEXT("witness"),RoleId))
        for(int32 I=0;I<Copy.Num();++I)if(Copy[I].Key==BookId &&
            (Copy[I].Trace.Body==RoleId || Copy[I].Cast.ContainsByPredicate([&](const auto& A){return A.Key==RoleId;})))
        {Trail=I;Guide=RoleId;break;}
    Tales=MoveTemp(Copy);
    Satchel=MoveTemp(Seen);Change=int32(Money);Dress=Cloth;Blade=Weapon;Charm=Magic;
    return true;
}
