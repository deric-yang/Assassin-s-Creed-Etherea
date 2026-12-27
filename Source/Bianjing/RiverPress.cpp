#include "RiverPress.h"
#include "RiverLaneShow.h"
#include "RiverMode.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "RiverSound.h"
#include "RiverCrowd.h"
#include "RiverAssets.h"
#include "Components/SkeletalMeshComponent.h"
#include "Camera/CameraTypes.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "HAL/FileManager.h"

const FVector FRiverPress::Step(1742.,1300.,92.35);

namespace Woodcut
{
    constexpr int32 Columns=73,Rows=49;
    constexpr double Paper=92.66;
    const FVector Bench(1742.,1300.,.15);
    const FVector Centre=Bench+FVector(55.,0.,Paper);
    double S(double A,double B,double X){return FMath::SmoothStep(A,B,X);}
}

FString FRiverPress::Caption(int32 Which)
{
    if(Which==1)return TEXT("绢市醒狮");
    if(Which==2)return TEXT("荷塘双翠");
    return TEXT("虹桥行舟");
}

FString FRiverPress::Couple(int32 Which)
{
    if(Which==1)return TEXT("狮头还没眨眼，檐下的孩子先踮起了脚。");
    if(Which==2)return TEXT("一只守着莲蓬，一只已看见水下的鱼。");
    return TEXT("船家收了桅。桥上追风的孩子，已跑到了对岸。");
}

FString FRiverPress::SavePath()
{
    if(FParse::Param(FCommandLine::Get(),TEXT("RiverNoSave")))return {};
    FString Check;
    FString Folder=FPaths::ProjectSavedDir()/TEXT("SaveGames");
    if(FParse::Value(FCommandLine::Get(),TEXT("RiverProbe="),Check))
    {
        if(Check.StartsWith(TEXT("yardPressShelf")))
        {
            FString Earlier;
            if(FParse::Value(FCommandLine::Get(),TEXT("StudyBook="),Earlier) &&
                Earlier.StartsWith(TEXT("yardPressSet")) && Earlier.Len()<100 &&
                Earlier==FPaths::MakeValidFileName(Earlier))Check=Earlier;
        }
        Folder=FPaths::ProjectSavedDir()/TEXT("Checks")/FPaths::MakeValidFileName(Check)/TEXT("SaveGames");
    }
    return Folder/TEXT("Impressions.txt");
}

int32 FRiverPress::ReadKeepsakes()
{
    FString Line;
    const FString Path=SavePath();
    if(Path.IsEmpty() || !FFileHelper::LoadFileToString(Line,*Path))return 0;
    Line.TrimStartAndEndInline();
    if(Line.Len()!=7 || !Line.StartsWith(TEXT("Paper:")) || Line[6]<'0' || Line[6]>'7')return 0;
    return Line[6]-'0';
}

void FRiverPress::Register()
{
    const FString Path=SavePath();
    const FString Draft=Path+TEXT(".new");
    Album|=ReadKeepsakes()|(1<<Design);
    const FString Line=FString::Printf(TEXT("Paper:%d"),Album);
    bStored=!Path.IsEmpty() && IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true)
        && FFileHelper::SaveStringToFile(Line,*Draft,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
        && IFileManager::Get().Move(*Path,*Draft,true,false,false,true);
    bFiled=true;
    ++Counted;
}

bool FRiverPress::Open(ARiverFair& Show)
{
    Fair=&Show;
    if(!Show.Guest || !Show.Guest->bWanderer)return false;
    auto* M=Cast<URiverMotion>(Show.Guest->GetMesh()->GetAnimInstance());
    if(!M)return false;
    M->LoadLibrary(TEXT("FerryRunner"),{"PullProof"});
    auto Data=River::Read(TEXT("Proof"));
    if(!M->Ready("PullProof") || !Data)return false;
    const auto& Gates=Data->GetArrayField(TEXT("stop"));
    const auto& Passes=Data->GetArrayField(TEXT("passes"));
    if(Gates.Num()!=3 || Passes.Num()!=3)return false;
    for(int32 I=0;I<3;++I)
    {
        Stops[I]=Gates[I]->AsNumber();
        const auto& Stroke=Passes[I]->AsArray();
        if(Stroke.Num()!=2)return false;
        Touch[I]=Stroke[0]->AsNumber();
        End[I]=Stroke[1]->AsNumber();
    }
    Set=Data->GetNumberField(TEXT("home"));
    Peel=Data->GetNumberField(TEXT("lift"));
    View=Data->GetNumberField(TEXT("view"));
    Finish=Data->GetNumberField(TEXT("read"));
    Stored=Data->GetNumberField(TEXT("length"));
    for(const auto& Row:Data->GetArrayField(TEXT("keys")))
    {
        const auto& Vals=Row->AsArray();
        if(Vals.Num()!=7)return false;
        const auto N=[&](int32 I){return Vals[I]->AsNumber();};
        Keys.Add(FBeat{FVector(N(0),N(1),N(2)),N(3),FVector(N(4),N(5),N(6))});
    }
    if(Keys.Num()!=Stored+1 || Stored<=Finish || Set<=End[2] || Set>=Peel || View<=Peel || View>=Finish)return false;
    for(int32 I=0;I<3;++I)
        if(Stops[I]<0 || Touch[I]<Stops[I] || End[I]<Touch[I] || End[I]>=Finish)return false;
    auto* Mat=River::Asset<UMaterialInterface>(TEXT("Surfaces/M_Impression"));
    if(!Mat)return false;
    for(const TCHAR* Name:{TEXT("Span"),TEXT("Pearl"),TEXT("Lotus")})
    {
        auto* T=River::Asset<UTexture2D>(FString(TEXT("Scroll/T_Print"))+Name);
        if(!T)return false;
        Show.BlockPrints.Add(T);
    }
    Brush=River::Item(&Show,Show.GetRootComponent(),TEXT("PalmRubber"));
    if(!Brush)return false;
    Carbon=UMaterialInstanceDynamic::Create(Mat,&Show);
    Forme=River::Movable<UProceduralMeshComponent>(&Show,Show.GetRootComponent());
    Leaf=River::Movable<UProceduralMeshComponent>(&Show,Show.GetRootComponent());
    for(auto* Sheet:{Forme,Leaf})
    {
        Sheet->SetWorldLocation(Woodcut::Bench);
        Sheet->SetMaterial(0,Carbon);
        Sheet->SetCastShadow(Sheet==Leaf);
    }
    Album=ReadKeepsakes();
    Prepare();
    Select(0);
    Update(true);
    UE_LOG(LogTemp,Display,TEXT("BIAN impression %d frames, %d patterns, %d collected"),Keys.Num(),Show.BlockPrints.Num(),Count());
    return true;
}

void FRiverPress::Select(int32 Number)
{
    Design=(Number+3)%3;
    Carbon->SetTextureParameterValue(TEXT("Cut"),Fair->BlockPrints[Design]);
}

void FRiverPress::Prepare()
{
    using namespace Woodcut;
    // Front of the engraving faces the underside of the leaf. The relief
    // appears reversed on the block until we raise the near edge.
    const TArray<FVector> Plane={{42.2,-19.2,92.527},{42.2,19.2,92.527},{67.8,-19.2,92.527},{67.8,19.2,92.527}};
    TArray<FVector> Surface;Surface.Init(FVector::UpVector,4);
    TArray<FColor> Dye;Dye.Init(FColor(255,255,0),4);
    const TArray<int32> Wood={0,1,2,2,1,3};
    const TArray<FVector2D> Pattern={{0,0},{1,0},{0,1},{1,1}};
    Forme->CreateMeshSection(0,Plane,Wood,Surface,Pattern,Dye,TArray<FProcMeshTangent>(),false);
    V.SetNumUninitialized(Columns*Rows);
    Normals.Init(-FVector::UpVector,V.Num());
    Along.Init(FProcMeshTangent(FVector::RightVector,false),V.Num());
    Ink.Init(FColor::Black,V.Num());
    Onset.Init(1.e5f,V.Num());
    TArray<int32> Pieces;
    Pieces.Reserve((Rows-1)*(Columns-1)*6);
    for(int32 J=0;J<Rows;++J)
    {
        for(int32 I=0;I<Columns;++I)
        {
            const int32 K=I+Columns*J;
            const FVector2D ST(double(I)/(Columns-1),double(J)/(Rows-1));
            UV.Add(ST);
            V[K]=FVector(42.2+25.6*ST.Y,-19.2+38.4*ST.X,Paper);
            if(I+1<Columns && J+1<Rows)
            {
                const int32 P=K+Columns;
                Pieces.Append({K,P,K+1,K+1,P,P+1});
            }
            // Determine when the slightly yielding fibres first reach each
            // point. This keeps the image attached to the brushed side even
            // while time is held waiting for the next input.
            double Best=1.e6;
            int32 Closest=0;
            for(int32 L=0;L<3 && Onset[K]>Finish;++L)
            {
                for(int32 F=Touch[L];F<=End[L];++F)
                {
                    const FBeat& B=Keys[F];
                    const FVector D=V[K]-B.Foot;
                    const FVector A(FMath::Cos(B.Turn),FMath::Sin(B.Turn),0.);
                    const double Gap=FMath::Max(FMath::Abs(D|A)-5.29,FMath::Abs(D.Y*A.X-D.X*A.Y)-3.04);
                    if(Gap<Best){Best=Gap;Closest=F;}
                    if(Gap<=.15){Onset[K]=float(F);break;}
                }
            }
            if(Onset[K]>Finish)Onset[K]=float(Closest+1);
        }
    }
    Leaf->CreateMeshSection(0,V,Pieces,Normals,UV,Ink,Along,false);
}

void FRiverPress::Update(bool Force)
{
    using namespace Woodcut;
    const int32 I0=FMath::Clamp(int32(Play),0,Stored);
    const int32 I1=FMath::Min(Stored,I0+1);
    const double Frac=Play-I0;
    const FVector Foot=FMath::Lerp(Keys[I0].Foot,Keys[I1].Foot,Frac);
    const double Angle=FMath::Lerp(Keys[I0].Turn,Keys[I1].Turn,Frac);
    const FVector Pin=FMath::Lerp(Keys[I0].Grip,Keys[I1].Grip,Frac);
    BrushFoot=Bench+Foot;
    Brush->SetWorldLocationAndRotation(BrushFoot,FRotator(0.,FMath::RadiansToDegrees(Angle),0.));
    Grip=S(25.,48.,Play)*(1.-S(314.,361.,Play));
    Pinch=S(313.,361.,Play);
    if(!Force && (Play<Touch[0]-2. || (Play>End[2]+33. && Play<Set+9.)))return;
    const double Raising=S(Peel-37.,Peel,Play);
    const double Sag=S(Peel+4.,View-21.,Play);
    const double Curl=Raising*(1.-S(Peel+3.,View-7.,Play));
    const double Soft=Raising*(1.-S(Peel+9.,View,Play));
    const double Winding=S(double(Finish),double(Stored)-2.,Play);
    const double Edge=1.3;
    const double Stride=25.6/(Rows-1);
    double Height=Pin.Y-4.04*Curl+Edge*FMath::Sin(Pin.Z)*Raising;
    double Depth=Pin.X-Edge*FMath::Cos(Pin.Z);
    double Sum=0.;
    for(int32 J=0;J<Rows;++J)
    {
        const double D=J*Stride;
        if(J)
        {
            // Integrate the tangent along the paper. Once the next strip
            // rests on the platen, the remaining length extends flat.
            const double Mid=D-.5*Stride;
            const double Arc=S(Edge,Edge+5.5,Mid);
            double Fall=FMath::Lerp(Pin.Z,1.762+.152*FMath::Sin(.14*D),Arc*Sag)*Raising;
            // Integrate along the fibres, retaining arc length. A finite
            // thickness causes successive turns of the roll to nest.
            if(Winding>0.)
            {
                const double Spun=FMath::Max(0.,Mid-FMath::Lerp(25.6,Edge+.62,Winding));
                const double R=1.427-.0168*Spun;
                Fall-=Spun/R;
            }
            const double Down=Stride*FMath::Sin(Fall);
            if(Down>Height-Paper && Play<=View)
            {
                const double Gap=FMath::Max(0.,Height-Paper);
                Depth+=FMath::Sqrt(FMath::Max(0.,Stride*Stride-Gap*Gap));
                Height=Paper;
            }
            else
            {
                Depth+=Stride*FMath::Cos(Fall);
                Height-=Down;
            }
        }
        for(int32 I=0;I<Columns;++I)
        {
            const int32 K=J*Columns+I;
            const double Y=-19.2+38.4*UV[K].X;
            const double GripEnd=FMath::Max(0.,1.+(FMath::Abs(Y)-18.1)/5.8);
            const double Lift=4.04*Curl*GripEnd*GripEnd*(1.-S(Edge,Edge+9.8,D));
            const double Far=S(Edge+1.,25.6,D);
            const double Wave=.31*FMath::Sin(.33*Y+.094*Play)*S(.0,1.,Sag)*Far*(1.-Winding);
            // Bend the free body towards the courier, keeping the two held
            // corners fixed. Adding bow at the fingertips opened an 8 mm gap.
            const double Bow=.821*Sag*(1.-Winding)*(FMath::Square(Y/18.1)-1.);
            V[K]=FVector(Depth+Wave+Bow, Y, FMath::Max(Paper,Height+Lift-.17*Far*Soft));
            const double Pressure=S(-.57,2.71,Play-Onset[K]);
            const double Wet=Pressure*(1.-S(4.,31.,Play-Onset[K]));
            Ink[K]=FColor(uint8(255.*Pressure+.5),0,uint8(255.*Wet+.5));
            Sum+=Pressure;
        }
    }
    Coverage=Sum/V.Num();
    for(int32 J=0;J<Rows;++J)
    {
        for(int32 I=0;I<Columns;++I)
        {
            const int32 K=J*Columns+I;
            const auto U=(V[K+(I+1<Columns)]-V[K-(I>0)]).GetSafeNormal();
            const auto Tangent=V[K+Columns*(J+1<Rows)]-V[K-Columns*(J>0)];
            Normals[K]=FVector::CrossProduct(U,Tangent).GetSafeNormal();
            Along[K]=FProcMeshTangent(U,false);
        }
    }
    Leaf->UpdateMeshSection(0,V,Normals,UV,Ink,Along);
    for(int32 I=0;I<2;++I)
    {
        const double Col=(19.2+(I==0?-18.1:18.1))*(Columns-1)/38.4;
        const double Row=Edge/Stride;
        const int32 K=int32(Col)+Columns*int32(Row);
        const FVector A=FMath::Lerp(V[K],V[K+1],FMath::Frac(Col));
        const FVector B=FMath::Lerp(V[K+Columns],V[K+Columns+1],FMath::Frac(Col));
        PaperCorner[I]=Bench+FMath::Lerp(A,B,FMath::Frac(Row));
    }
}

bool FRiverPress::Spot(const ARiverRunner& P) const
{
    const auto Here=P.GetActorLocation();
    return Here.X<1770. && Fair->Reachable(P,Step,161.,-.09) &&
        FVector::DotProduct((Woodcut::Centre-Here).GetSafeNormal2D(),P.GetControlRotation().Vector())>.13;
}

void FRiverPress::Enter(ARiverRunner& P)
{
    Fair->Arrange(P,ELaneGame::Print,Step,0.f,90.);
    Strokes=Sounds=Nav=Picked=Changes=0;
    LookTime=Play=AtEnd=WithdrawnAt=0.;
    bChoice=bPeeling=bFiled=bStored=bNext=false;
    for(int32 I=0;I<3;++I)if(!Has(I)){Select(I);break;}
    Update(true);
}

bool FRiverPress::Waiting() const
{
    return Strokes<3 && Play>=Stops[Strokes]-.001;
}

void FRiverPress::Press(ARiverRunner& P)
{
    if(bNext || Strokes>=3 || bFiled || P.MoveTime<Fair->Opening-.06f)return;
    bNext=true;
    P.MoveDuration=P.MoveTime+90.f;
}

FString FRiverPress::Hint(const ARiverRunner& P) const
{
    if(Fair->Game!=ELaneGame::Print)return TEXT("E　试印一张笺画");
    if(Fair->bQuitting || P.MoveTime<Fair->Opening-.04f)return FString();
    if(bFiled)
    {
        if(!bStored && SavePath().IsEmpty())return TEXT("笺画留在行囊里，供本次游览翻看　　 E　收起");
        if(!bStored)return TEXT("笺画暂存在行囊中，未能写入存档　　 E　收起");
        return FString::Printf(TEXT("《%s》已收入画匣　　%d / 3　　 E　收起"),*Caption(Design),Count());
    }
    if(bPeeling)return FString();
    if(Strokes==3)return Play<End[2]?TEXT("顺着纸纹，匀匀地擦"):TEXT("托住纸角，慢些揭");
    if(!Strokes && !bNext)return TEXT("A / D　选画样　　 空格　落擦　　 E　离开");
    if(bNext)return TEXT("接着擦下一行　　 E　放下");
    if(!Waiting())return FString::Printf(TEXT("《%s》　　%d / 3　　 E　放下"),*Caption(Design),Strokes);
    return Strokes==1?TEXT("空格　回擦第二行　　 E　放下"):TEXT("空格　擦完最后一行　　 E　放下");
}

void FRiverPress::Sound(ARiverRunner& P,FName Key,float Gain)
{
    if(P.Sound && P.Sound->Samples.Contains(FName(*(Key.ToString()+TEXT("1")))))
    {
        P.Sound->Theatre(Key,BrushFoot,Gain);
        ++Sounds;
    }
}

void FRiverPress::Withdraw(ARiverRunner& P)
{
    if(P.MoveTime<Fair->Opening)
    {
        // Stop at the current footfall when interrupted on the approach.
        P.MoveDuration=P.MoveTime+.51f;
        return;
    }
    WithdrawnAt=Play;
    if(bFiled)
    {
        Sound(P,TEXT("PaperPull"),.117f);
        P.MoveDuration=P.MoveTime+1.68f;
    }
    else if(Play>Peel)P.MoveDuration=P.MoveTime+1.37f;
}

void FRiverPress::Advance(ARiverRunner& P,float Dt)
{
    if(P.MoveTime<Fair->Opening)return;
    if(Fair->bQuitting)
    {
        const double T=P.MoveTime-Fair->EndClock;
        if(bFiled)
        {
            // A player can put the print away as soon as it is legible.
            // Interpolate the small remaining wrist settle before rolling.
            const double Start=FMath::Lerp(WithdrawnAt,double(Finish),Woodcut::S(0.,.35,T));
            Play=FMath::Lerp(Start,double(Stored),Woodcut::S(.0,1.28,T));
            Update();
        }
        else if(WithdrawnAt>Peel)
        {
            Play=FMath::Lerp(WithdrawnAt,double(Peel),Woodcut::S(.0,.88,T));
            Update();
        }
        else if(Play>Stops[0] && Play<Set)
        {
            // A half-used rubbing pad is put back on the board.
            const double Home=Woodcut::S(.11,.612,T);
            const FVector Rest=Woodcut::Bench+Keys[Set].Foot;
            const FVector Up=FVector::UpVector*FMath::Sin(PI*Home)*9.8;
            Brush->SetWorldLocation(FMath::Lerp(BrushFoot,Rest,Home)+Up);
        }
        return;
    }
    LookTime+=Dt;
    if(!Strokes && !bNext)
    {
        const double Side=P.Traverse?P.Traverse->Stick.Y:0.;
        const int32 Direction=Side<-.38?-1:Side>.38?1:0;
        if(Direction && Direction!=Nav && LookTime>.14)
        {
            Select(Design+Direction);
            Sound(P,TEXT("PaperPull"),.036f);
            P.MoveDuration=P.MoveTime+90.f;
            ++Changes;
        }
        if(!Direction || LookTime>.14)Nav=Direction;
    }
    if(Waiting() && bNext)
    {
        ++Strokes;
        bNext=false;
        bChoice=false;
    }
    const double Prev=Play;
    const double Target=Strokes<3?double(Stops[Strokes]):double(Finish);
    if(!bFiled)Play=FMath::Min(Target,Play+60.*Dt);
    else Play=FMath::Min(double(Finish),Play+32.*Dt);
    if(Prev!=Play)Update();
    bChoice=Waiting() && !Strokes;
    if(Prev<Stops[0] && Play>=Stops[0]){Sound(P,TEXT("Handle"),.111f);++Picked;}
    for(int32 Row=0;Row<3;++Row)if(Prev<Touch[Row] && Play>=Touch[Row])Sound(P,TEXT("Burnish"),.191f);
    if(Prev<Set && Play>=Set)Sound(P,TEXT("Handle"),.158f);
    if(Prev<Peel && Play>=Peel)
    {
        bPeeling=true;
        Sound(P,TEXT("PaperPull"),.164f);
        Fair->Speak(P,37);
    }
    if(Prev<View && Play>=View && Strokes==3 && Coverage>.998)
    {
        Register();
        AtEnd=P.MoveTime;
        P.MoveDuration=P.MoveTime+5.81f;
    }
    if(P.MoveDuration-P.MoveTime<.72f)Fair->Leave(P);
}

void FRiverPress::Close(ARiverRunner& P,bool Failed)
{
    if(!Failed && bFiled)
        P.SetNote(FString::Printf(TEXT("《%s》　　展开舆图，按 C 翻看笺画。"),*Caption(Design)),4.13f);
    Play=0.;
    bChoice=bNext=false;
    Update(true);
}

void FRiverPress::Pose(ARiverRunner& P,URiverMotion& M,float Dt)
{
    const bool Releasing=WithdrawnAt>Peel;
    if(Fair->bQuitting && (!Releasing || P.MoveDuration-P.MoveTime<.4f))M.Pose("Rest",Dt,1.f,Releasing?.388f:.578f);
    else M.Pose("PullProof",Dt,0.f,.43f,float(Play/Stored));
    M.Look(FVector::ZeroVector,0.f,Dt);
}

bool FRiverPress::Perform(FResident& N,float Dt)
{
    if(N.Serial!=37 || Fair->Game!=ELaneGame::Print)return false;
    const FName Motion=N.SpeakLeft>0?FName("Talk"):FName("Rest");
    N.Gesture=Motion;
    N.Yaw=180.;
    N.Body->SetWorldLocationAndRotation(N.Ground,FRotator(0.,N.Yaw-90.,0.));
    N.Motion->Pose(Motion,Dt,.866f,.255f);
    N.Motion->Look(bPeeling?Fair->Guest->GetActorLocation()+FVector(0,0,60.):BrushFoot,.754f,Dt);
    return true;
}

void FRiverPress::Frame(const ARiverRunner& P,FMinimalViewInfo& Out) const
{
    using namespace Woodcut;
    // Step out in front of the shoulder, then orbit back. Blending directly
    // to the chase camera crosses the skull even with a clear final shot.
    const double Span=Fair->bQuitting?FMath::Max(.01,double(P.MoveDuration-Fair->EndClock)):1.;
    const double Ramp=Span*.545;
    const double Back=Fair->bQuitting?S(0.,.71*Span,P.MoveTime-Fair->EndClock):0.;
    const double Enter=S(0.,1.12,LookTime);
    const double Rise=S(Peel-11.,View+4.,Play);
    const double Hold=bFiled?S(.0,3.8,(Fair->bQuitting?Fair->EndClock:P.MoveTime)-AtEnd):0.;
    const double Look=1.-S(13.+Stops[0],51.+Stops[0],Play);
    const FVector Sweep=FVector(-.8,BrushFoot.Y-Step.Y,0.)*.047;
    const FVector Close=Centre+FVector(16.,49.+10.*Look,82.+4.*Look);
    const FVector Face=Step+FVector(10.+2.5*Hold,0.,57.4-3.*Hold);
    const double Roll=S(double(Finish),double(Stored),Play);
    const FVector Held=Step+FVector(45.3-8.*Roll,0.,34.9-14.*Roll);
    const FVector Target=FMath::Lerp(Centre+Sweep+FVector(-2.1,3.4+2.6*Look,2.2),Held,Rise);
    const FVector Outer=Step+FVector(-83.,137.,69.);
    const FVector Edge=FMath::Lerp(Close,Face,Rise)+FVector(9.,3.,13.)*FMath::Sin(Rise*PI);
    const FVector Meet=FMath::Lerp(Outer,Edge,Enter);
    const FVector RisePast=Meet+FVector(13.,49.,31.)*S(0.,.445,Back)*Rise;
    const FVector Eye=FMath::Lerp(RisePast,Outer,S(.179,1.,Back));
    const double Field=FMath::Lerp(49.,70.+1.*Hold,Rise);
    Fair->Cut(P,Out,Eye,Target,Field,Fair->Opening+.274f,Ramp);
}
