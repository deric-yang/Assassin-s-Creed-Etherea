#include "RiverTestimony.h"
#include "RiverJoinery.h"
#include "RiverCurios.h"
#include "Engine/World.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"

namespace River::Testimony
{
    FName Exhibit(const FBianTale& Tale,FName Role)
    {
        const auto& P=Tale.Now();
        if(P.bEnd)return NAME_None;
        auto Given=[&](const TCHAR* Gift)
        {
            for(const auto& Id:Tale.Route)
                if(Tale.Scenes.FindChecked(Id).Gifts.Contains(Gift))return true;
            return false;
        };
        if(Role=="Wei" && !Given(TEXT("CallingCard")))return TEXT("CallingCard");
        if(Role=="Zou" && !Given(TEXT("Roll")))return TEXT("Roll");
        if(Role=="Jin")
        {
            if(P.Id==TEXT("start"))return TEXT("TabletProof");
            if(P.Id==TEXT("saved"))return TEXT("LacquerSeal");
            if(P.Id==TEXT("cable"))return TEXT("Filament");
        }
        if(Role=="Fa")
        {
            if(P.Id==TEXT("saved") || P.Id==TEXT("remember"))return TEXT("PalmMark");
            if(P.Id==TEXT("cable"))return TEXT("DoubleMark");
        }
        if(Role=="Mo")return TEXT("TableMirror");
        if(Role=="He" && !Given(TEXT("Coin")))return TEXT("Coin");
        if(Role=="Su")
        {
            if(P.Id==TEXT("pair") || P.Id==TEXT("silent"))return NAME_None;
            if(P.Id==TEXT("last") || P.Id==TEXT("cheer"))return TEXT("StageGong");
            // Doukou owns the old ticket. Su has the prompt book.
            return TEXT("PromptBook");
        }
        if(Role=="Deng")return TEXT("CricketFlask");
        return NAME_None;
    }

    FName Delivery(const FVisitor& N,const FString& Line,float Time,float Duration,float& Rate)
    {
        // First the question or recollection. Let a long answer breathe at
        // its first comma. Never replay the whole gesture while the player
        // is deciding. The next selected answer starts its own clock.
        const auto Role=N.Witness;
        const bool Full=!N.Exhibit.IsNone() || N.Job==TEXT("Study") ||
            N.Job==TEXT("Beads") || N.Job==TEXT("Prayer");
        const bool Measured=Role=="Wei" || Role=="Deng" || Role=="Shen" || Role=="Fa";
        const bool Quick=Role=="Fen" || Role=="Nai" || Role=="Qiu" || Role=="Lan";
        const bool Question=Line.Contains(TEXT("？"));
        const bool Warn=Line.Contains(TEXT("！")) || Line.StartsWith(TEXT("别")) || Line.StartsWith(TEXT("嘘"));
        Rate=Quick?1.04f:Measured?.786f:.936f;
        if(Duration<.1f)Duration=FMath::Clamp(.227f*Line.Len(),2.65f,9.16f);
        if(Time>Duration+.17f)return "Rest";
        const int32 Comma=Line.Find(TEXT("，"));
        const float Break=Duration*(Comma>1?FMath::Clamp(float(Comma)/Line.Len(),.26f,.54f):.44f);
        if(Time<.16f)return "Rest";
        if(Time<Break)
        {
            if(Full)return Measured?"Pause":"Nod";
            if(Warn && Quick)return "Point";
            if(Role=="Shi" || Role=="Han" || Measured)return "Pause";
            if(Question)return "Talk";
            return Quick?"Talk":"Nod";
        }
        if(Time<Break+.46f)return Full?"Pause":"Rest";
        if(Time>Duration-.92f)return Question?"Pause":"Nod";
        if(Full)return "Talk";
        if(Time>Break+2.57f)return "Pause";
        if(Role=="Yu" || Role=="Han" || Role=="Lan" || Role=="Fen")return Warn?"Talk":"Point";
        return "Talk";
    }

    namespace
    {
        const FFinish Cord(0x9c3129),Rim(0xd5a859,.47f,.33f),Walnut(0x522f25),Verdigris(0x286659);
#include "RiverClayHands.inl"
        void Coat(FHandwork& Part,const FQuat& R,double Scale,FVector C)
        {
            for(auto& P:Part.P)P=C+R.RotateVector(P*Scale);
            for(auto& N:Part.N)N=R.RotateVector(N);
        }

        void Fare(FHandwork& H)
        {
            // Thread through the square hole and lay the fare on a felted
            // lacquer tray. The metal is the very mesh used in the satchel.
            Coat(H,FQuat(FVector::XAxisVector,UE_DOUBLE_HALF_PI),.245,FVector(0.,1.,1.34));
            H.Turn({0.,0.,0.},{{0.,0.,-1.1},{10.,6.5,-1.1},{12.2,8.35,.38},{12.11,8.3,1.91},
                {11.53,7.71,1.91},{11.16,7.45,1.01},{0.,0.,1.01}},Walnut,40);
            H.Turn({0.,0.,0.},{{12.2,8.35,1.38},{12.2,8.35,1.94},{11.4,7.6,1.94}},Rim,40);
            H.Turn({0.,0.,0.},{{11.18,7.51,1.08},{0.,0.,1.08}},Verdigris,40);
            H.Wire({{0.,1.,1.22},{0.,1.,1.88},{4.,.7,1.29},{7.36,3.79,1.28},{9.51,2.22,1.29}},
                .161,Cord,7);
            for(int I=0;I<4;++I)
            {
                const double X=-8.1+.85*I;
                H.Rod({X,-2.61,1.31},{X,2.2-I*.6,1.31},.21,.22,I%2?Rim:Cord,7);
            }
        }

        void Flask(FHandwork& H)
        {
            const FFinish Husk(0xb7772b,.0f,.29f),Ink(0x392923),Ivory(0xcda570);
            H.Turn({0.,0.,0.},{{0.,0.,-9.},{4.8,4.8,-9.},{6.7,6.7,-7.3},{7.55,7.55,-5.1},
                {7.84,7.84,-1.7},{7.09,7.09,1.51},{5.8,5.8,3.91},{3.76,3.76,6.37},
                {3.45,3.45,7.83},{5.16,5.16,10.4},{5.53,5.53,13.34},{4.45,4.45,15.85},
                {3.73,3.73,16.53},{3.73,3.73,17.1},{0.,0.,17.1}},Husk,36);
            for(double Ht:{-8.79,6.89,7.3,7.75,16.84})
                H.Hoop({0.,0.,Ht},Ht<0.?5.13:3.77,.34,Ht<0.?Walnut:Cord,24);
            H.Rod({0.,0.,16.67},{0.,0.,18.12},3.83,3.45,Ink,28);
            H.Hoop({0.,0.,18.11},3.37,.26,Rim,28);
            for(int I=0;I<15;++I)
            {
                const double T=I*2.*UE_DOUBLE_PI/15.;
                const FVector A(2.45*FMath::Cos(T),2.45*FMath::Sin(T),18.16);
                H.Rod(A*.998,A+FVector(0.,0.,.06),.28,.28,Ivory,6);
                const FVector D(FMath::Cos(T),FMath::Sin(T),0.);
                H.Wire({D*6.55+FVector(0.,0.,-7.47),D*7.67+FVector(0.,0.,-5.12),
                    D*7.99+FVector(0.,0.,-1.64),D*7.22+FVector(0.,0.,1.56),
                    D*5.9+FVector(0.,0.,3.93),D*3.98+FVector(0.,0.,6.41)},.098,Walnut,4);
            }
            H.Rod({0.,0.,18.1},{0.,0.,18.64},.81,.59,Rim);
            H.Wire({{2.78,2.55,7.2},{4.84,5.36,5.71},{6.77,7.22,1.44},{6.45,7.66,-1.1}},.25,Cord,7);
            H.Oval({6.45,7.66,-1.27},{.87,.87,1.35},Verdigris);
            H.Rod({6.45,7.66,-2.44},{6.93,7.84,-6.57},.44,.82,Cord);
        }
        void Gong(FHandwork& H)
        {
            const FFinish Bronze(0xb57b39,.65f,.3f);
            const FQuat Axis(FVector::XAxisVector,-UE_DOUBLE_HALF_PI);
            H.Turn(FVector::ZeroVector,{{.0,.0,-1.77},{11.,11.,-1.62},{13.1,13.1,-1.73},
                {13.42,13.42,-1.14},{13.,13.,.51},{12.,12.,.77},{11.,11.,.25},
                {6.2,6.2,.12},{4.26,4.26,.37},{3.,3.,2.61},{.0,.0,3.11}},Bronze,56,Axis);
            H.Hoop({0.,.32,0.},8.61,.19,Rim,44,Axis);
            H.Hoop({0.,.52,0.},9.46,.19,Walnut,44,Axis);
            H.Wire({{-8.,0.,9.91},{-5.,0.,16.84},{.0,.25,17.61},{5.,0.,16.84},{8.,0.,9.91}},.491,Cord,7);
            for(double I:{-1.,1.})H.Oval({I*8.,.31,9.91},FVector(.71),Walnut);
        }
    }

    bool Business(ARiverEaves& Hall,FVisitor& N,float Emphasis,float Presence,float Reveal)
    {
        if(N.Exhibit.IsNone())
        {
            // A speaker may just have given this item away. Keep the
            // component for a later retelling, but release both hands.
            if(N.Crafted.IsNone())return false;
            if(N.Tool && N.Tool->IsVisible())N.Tool->SetVisibility(false);
            return true;
        }
        const auto Exhibit=N.Exhibit;
        const bool Tray=Exhibit=="Coin",Jar=Exhibit=="CricketFlask",Bronze=Exhibit=="StageGong";
        const bool Glass=Exhibit=="TableMirror";
        const bool Lines=Exhibit=="PalmMark" || Exhibit=="DoubleMark";
        if(Exhibit!=N.Crafted || !N.Tool)
        {
            FHandwork Model;
            if(Lines)PalmLines(Model);
            else if(Exhibit=="TabletProof")Rubbing(Model);
            else if(Exhibit=="LacquerSeal")InkPad(Model);
            else if(Exhibit=="Filament")RedSilk(Model);
            else if(Jar)Flask(Model);
            else if(Bronze)Gong(Model);
            else if(Exhibit=="PromptBook")
            {
                FBianArticle Play;
                Play.Key=TEXT("PromptBook");
                Play.Form=TEXT("Ledger");
                Play.Name=TEXT("谢恩");
                Play.Dye=0x873d32;
                Effigy(Play,Model);
            }
            else
            {
                const auto* Piece=Hall.Journal.Find(Exhibit.ToString());
                if(!Piece)return false;
                Effigy(*Piece,Model);
                if(Tray)Fare(Model);
                if(Glass)Coat(Model,FQuat(FVector::ZAxisVector,UE_DOUBLE_PI),1.,FVector::ZeroVector);
            }
            if(!N.Tool)
            {
                N.Tool=Model.Make(&Hall,N.Body);
                N.Tool->SetLightingChannels(true,false,true);
            }
            else Model.Apply(N.Tool);
            if(Lines)
            {
                static const FName Bone(TEXT("hand_l"));
                const auto BoneIndex=N.Body->GetBoneIndex(Bone);
                if(BoneIndex==INDEX_NONE)return false;
                const auto& Ref=N.Body->GetSkeletalMeshAsset()->GetRefSkeleton();
                const auto Inv=Ref.GetBoneAbsoluteTransform(BoneIndex).GetRotation().Inverse();
                N.Tool->AttachToComponent(N.Body,FAttachmentTransformRules::SnapToTargetIncludingScale,Bone);
                N.Tool->SetRelativeLocationAndRotation(FVector::ZeroVector,Inv);
            }
            N.Crafted=Exhibit;
        }
        if(Lines)
        {
            OpenPalm(Hall,N,Emphasis,Presence,Reveal);
            return true;
        }
        if(N.Tool->IsVisible()!=(N.Flinch<=0.f))N.Tool->SetVisibility(N.Flinch<=0.f);
        if(N.Flinch>0.f)return true;
        // Both hands follow the same local frame as the relic, including
        // when a speaker tilts a sheet or turns the decorated side of a mirror.
        const double Breath=FMath::Sin(1.86*(Hall.GetWorld()->GetTimeSeconds()+N.Phase));
        const double U=Emphasis;
        const bool Roll=Exhibit=="Roll",Card=Exhibit=="CallingCard";
        const bool Proof=Exhibit=="TabletProof",CordEnd=Exhibit=="Filament",Box=Exhibit=="LacquerSeal";
        const bool Mother=Proof || CordEnd || Box;
        const double Attend=Mother?.59*Presence+.41*U:U;
        const double Z=Proof?102.3:CordEnd?108.15:Box?104.3:Tray?115.5:Glass?118.:Bronze?115.:Jar?113.:Roll?124.:Card?121.:118.;
        const double Forward=Proof?24.3:Mother?23.9:Tray?27.1:Glass?30.7:Jar?26.7:Roll?26.4:Card?28.3:29.4;
        const FVector Origin(1.72*Breath-(Mother?1.9:0.),Forward+(Mother?2.86:4.4)*Attend,Z+(Mother?7.45:6.82)*Attend+1.04*Breath);
        const double Tilt=Proof?.142+.225*Attend:Box?-.155-.333*Attend:CordEnd?.122+.025*Breath:
            Tray?-.284-.23*U:Jar?.067:Glass?.12+.22*U:.29+.057*Breath;
        const double Turn=Mother?-.061-.157*Attend:-.152-(Glass?.325:.096)*U;
        const FQuat Rot=FQuat(FVector::ZAxisVector,Turn+.054*Breath)*
            FQuat(FVector::XAxisVector,Tilt)*FQuat(FVector::YAxisVector,(Jar?.134:CordEnd?.128:.048)*Breath);
        N.Tool->SetRelativeLocationAndRotation(Origin,Rot);
        struct FContact
        {
            FName Part;
            int32 Side;
            FVector Pad,At;
            FQuat Facing;
        };
        static const FContact Points[]={
#include "RiverPalmar.inl"
        };
        for(const auto& Point:Points)if(Point.Part==Exhibit)
        {
            const int I=Point.Side;
            FVector At=Point.At;
            if(Proof && I==1)
            {
                const double Read=FMath::SmoothStep(1.12,2.86,double(Hall.Act))*Presence;
                // Her hand and pin move together, beside the final clause.
                At.Z+=-1.3+3.12*Presence-4.54*Read;
                Indicate(N,At,-.87+.53*Presence+.735*Read+.028*Breath);
            }
            const FVector Pin=Origin+Rot.RotateVector(At);
            const FQuat Hold=(Rot*Point.Facing).GetNormalized();
            const FVector Wrist=Pin-Hold.RotateVector(Point.Pad);
            const double Low=1.-FMath::SmoothStep(48.,138.,Wrist.Z);
            const FVector Hinge((I?-1.:1.)*(.59-.29*Low),-.30-.72*Low,-1.+.49*Low);
            N.Motion->Hands[I].Lead(Wrist,Hinge,Hold,1.f,true,Point.Pad);
        }
        return true;
    }
}
