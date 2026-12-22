#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverAssets.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

void ARiverProbe::LoftShow(float Dt)
{
    static const auto Book=River::Read("Lofts");
    if(!Book){Finish(false,TEXT("Missing roof survey"));return;}
    const auto& Rows=Book->GetArrayField(TEXT("rows"));
    const auto& Holes=Book->GetArrayField(TEXT("pits"));
    const auto& Walks=Book->GetArrayField(TEXT("walks"));
    auto Pt=[](const TArray<TSharedPtr<FJsonValue>>& V,int I=0)
    {
        return FVector(V[I]->AsNumber(),V[I+1]->AsNumber(),V[I+2]->AsNumber())*100.;
    };
    auto* Move=P->GetCharacterMovement();
    if(Frame==1)
    {
        // A clean vertical ray should meet the authored pitch, including
        // overhangs and hipped returns. A prop on top is allowed.
        FCollisionQueryParams Ignore(SCENE_QUERY_STAT(EaveSurvey),false,P);
        for(const auto& Row:Rows)
        {
            auto& Cells=Row->AsArray();
            const auto Q=Pt(Cells,1);
            FHitResult Hit;
            const bool bHit=GetWorld()->LineTraceSingleByChannel(Hit,Q+FVector(0,0,165.),Q-FVector(0,0,180.),ECC_Pawn,Ignore);
            const double Gap=bHit?Q.Z-Hit.ImpactPoint.Z:333.;
            Peak(TEXT("below_pitch_cm"),Gap);
            if(Gap>7.)
            {
                if(Traits.FindRef(TEXT("missing"))<8.)UE_LOG(LogTemp,Display,TEXT("BIAN pitch %d %s gap %.1f"),int(Cells[0]->AsNumber()),*Q.ToString(),Gap);
                Trait(TEXT("missing"));
            }
            Trait(TEXT("sampled"));
        }
    }
    if(Name.Contains(TEXT("Cross")))
    {
        // A single trip in the unfixed chase camera. Start on the teahouse,
        // take the plank, cross the ridge, run the hawser and enter the hole
        // from a solid tile. Only the first frame ever positions the pawn.
        const auto Span=[&](int32 I,bool End)
        {
            const auto& Row=Walks[I]->AsObject()->GetArrayField(TEXT("points"));
            return Pt((End?Row.Last():Row[0])->AsArray());
        };
        if(Walks.Num()<15 || Holes.Num()<2 || Holes[1]->AsArray()[0]->AsNumber()!=11 ||
           Walks[13]->AsObject()->GetBoolField(TEXT("rope")) || !Walks[14]->AsObject()->GetBoolField(TEXT("rope")))
        {
            Finish(false,TEXT("Check the Tea Road survey"));return;
        }
        const auto& Well=Holes[1]->AsArray();
        const FVector RoofMarks[]={Span(13,true)+FVector(0.,166.,0.),Span(13,true),Span(13,false),
            {-3242.,-1081.,558.},Span(14,false),Span(14,true),Pt(Well,1),Pt(Well,4)};
        if(Frame==1)
        {
            const FCollisionQueryParams Ignore(SCENE_QUERY_STAT(RoofStart),false,P);
            FHitResult Hit;
            if(!GetWorld()->LineTraceSingleByChannel(Hit,RoofMarks[0]+FVector(0,0,330.),RoofMarks[0]-FVector(0,0,100.),ECC_Pawn,Ignore))
            {
                Finish(false,TEXT("Missing teahouse roof"));return;
            }
            Stand(Hit.ImpactPoint,-90.f);P->StrideOff();
            PaceRow=1;Last=Hit.ImpactPoint;
            return;
        }
        const auto Foot=P->GetActorLocation()-FVector(0.,0.,92.);
        const auto& Go=RoofMarks[PaceRow];
        const auto Gap=Go-Foot;
        const auto Heading=(Go-RoofMarks[PaceRow-1]).GetSafeNormal2D();
        if(Name.Contains(TEXT("Views")) && !Traits.Contains(TEXT("shot")+FString::FromInt(PaceRow))
            && Gap.Size2D()<108. && (PaceRow<6 || Foot.Z<94.))
        {
            Plate(Seconds-Dt*.21f,FString::Printf(TEXT("Leg%02d"),PaceRow));
            Trait(*(TEXT("shot")+FString::FromInt(PaceRow)));
        }
        if(Seconds<.99)return;
        if(FVector::Dist(Foot,Last)>9.){Last=Foot;HaltTime=0.;}
        else HaltTime+=Dt;
        auto* Head=P->GetController();
        const double Pitch=PaceRow<4?-19.:PaceRow<6?-21.:PaceRow==6?-34.:-11.;
        if(Head)Head->SetControlRotation(FMath::RInterpTo(Head->GetControlRotation(),
            FRotator(Pitch,Heading.Rotation().Yaw,0.),Dt,4.591f));
        if(PaceRow==6)
        {
            Peak(TEXT("drop_cm"),RoofMarks[5].Z-Foot.Z);
            if(Move->IsFalling())Trait(TEXT("descent_seconds"),Dt);
        }
        if((PaceRow<6 && Foot.Z<302.) || HaltTime>1.7 || Seconds>31.)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN broken run leg %d feet %s to %s"),PaceRow,
                *Foot.ToCompactString(),*Go.ToCompactString());
            Finish(false,TEXT("Interrupted before the dyer's doorway"));return;
        }
        const bool Landed=Foot.Z<57. && Move->IsMovingOnGround();
        if(Gap.Size2D()<17. && (PaceRow<6 || Landed))
        {
            Trait(TEXT("travel_m"),FVector::Dist2D(Go,RoofMarks[PaceRow-1])*.01);
            if(PaceRow==2)Trait(TEXT("plank"));
            if(PaceRow==5)Trait(TEXT("line"));
            if(PaceRow==6)Trait(TEXT("inside"));
            if(++PaceRow>=int32(UE_ARRAY_COUNT(RoofMarks)))
            {
                Finish(Traits.FindRef(TEXT("drop_cm"))>390. && Traits.FindRef(TEXT("descent_seconds"))>.34 &&
                    P->Resets==StartResets && Foot.Z<22.,TEXT("Tea Road to the dyer's stall, continuous with no resets"));return;
            }
        }
        const FVector Delta=RoofMarks[PaceRow]-Foot;
        const double Scale=FMath::Clamp(Delta.Size2D()/112.,.219,1.);
        if(Delta.Size2D()>4.)P->AddMovementInput((Delta-Move->Velocity*.092).GetSafeNormal2D(),Scale);
        return;
    }
    const bool Panorama=Name.Contains(TEXT("Views"));
    if(Panorama)
    {
        struct FCut{FVector Eye,Aim;};
        const FCut Cuts[]={
            {{-3174.,1615.,997.},{-3350.,1270.,472.}},{{-3390.,1244.,431.},{-3330.,962.,148.}},
            {{-3408.,1364.,154.},{-3350.,1012.,173.}},{{-3632.,-389.,563.},{-3450.,452.,385.}},
            {{8587.,-970.,1085.},{8881.,461.,622.}},{{10731.,2112.,1374.},{11091.,-556.,602.}},
            {{9210.,-3974.,1013.},{8791.,-4812.,468.}},{{7620.,-619.,981.},{7395.,647.,684.}},
            {{9889.,4708.,1366.},{8616.,3490.,493.}},{{2522.,4366.,706.},{2499.,3350.,367.}},
            {{-3410.,1052.,726.},{-3350.,1270.,472.}} };
        const int32 I=int32(Seconds/1.88f);
        if(I>=UE_ARRAY_COUNT(Cuts)){Finish(!Traits.FindRef(TEXT("missing")),TEXT("Tile and beam photographs"));return;}
        const auto& C=Cuts[I];
        if(I!=Index || Frame==1){Stand({C.Aim.X+271.,C.Aim.Y,0.},90.f);Index=I;}
        Scope(C.Eye,C.Aim,I==2?75.f:62.f);
        Plate(I*1.88f+1.61f,FString::Printf(TEXT("Plot%02d"),I));
        return;
    }
    const int32 N=Holes.Num(),M=Walks.Num();
    if(Index>=N+M*2)
    {
        Finish(N>=8 && M>=24 && !Traits.FindRef(TEXT("missing")) && !Traits.FindRef(TEXT("failed")) &&
               Traits.FindRef(TEXT("inside"))==N && P->Resets==StartResets,TEXT("Surveyed slopes, dropped into shops, walked connected roofs"));
        return;
    }
    const bool Pit=Index<N;
    const bool Returning=Index>=N+M;
    FVector A,B;
    bool Rope=false;
    if(Pit)
    {
        const auto& Row=Holes[Index]->AsArray();
        A=Pt(Row,1);B=Pt(Row,4);
    }
    else
    {
        auto W=Walks[(Index-N)%M]->AsObject();
        const auto& Nodes=W->GetArrayField(TEXT("points"));
        A=Pt(Nodes[0]->AsArray());B=Pt(Nodes.Last()->AsArray());Rope=W->GetBoolField(TEXT("rope"));
        if(Returning)Swap(A,B);
    }
    const FVector Drive=(B-A).GetSafeNormal2D();
    const double Travel=FVector::Dist2D(A,B);
    const int32 I=Index-(Pit?0:N);
    if(!MarkSeconds)
    {
        Stand(A,Drive.Rotation().Yaw);
        MarkSeconds=Seconds;
        if(Pit)Move->SetMovementMode(MOVE_Falling);
        HaltTime=0.;
        Last=A;return;
    }
    const double T=Seconds-MarkSeconds;
    const auto At=P->GetActorLocation();
    const auto Feet=At-FVector(0.,0.,92.);
    const double Along=(Feet-A).Dot(Drive);
    const double Height=Pit?.31*100.:FMath::Lerp(A.Z,B.Z,FMath::Clamp(Along/Travel,0.,1.));
    const bool View=Name.Contains(TEXT("Track"));
    if(View)
    {
        const FVector Side=FVector::UpVector.Cross(Drive);
        if(Pit && T<1.34)Scope(A+FVector(45,21,316.),At,61.f);
        else if(Pit)Scope(At+Drive*93.+FVector(0,0,36.),At+FVector(0,0,8.),83.f);
        else Scope(At-Drive*277.+Side*116.+FVector(0,0,108.),At+Drive*116.,71.f);
        if(I==0 || (!Pit && I<4))Plate(MarkSeconds+(Pit?.53:1.36),FString::Printf(TEXT("Step%d"),Index));
    }
    if(Pit && T<1.42)
    {
        if(Feet.Z<65. && Move->IsMovingOnGround() && !HaltTime)
        {
            Trait(TEXT("inside"));HaltTime=T;
        }
        return;
    }
    if(T>(Pit?1.43:.38))P->AddMovementInput(Drive,1.);
    const bool Done=Along>Travel-(Pit?19.:17.);
    const bool Off=(!Pit && Feet.Z<Height-99.) || T>Travel/139.+2.46;
    if(Done || Off)
    {
        if(!Done || Off || (Pit && (!HaltTime || Feet.Z>62.)))
        {
            Trait(TEXT("failed"));Trait(*FString::Printf(TEXT("failed_%s%02d"),Pit?TEXT("pit"):TEXT("span"),I));
            UE_LOG(LogTemp,Display,TEXT("BIAN roof interruption %s %d %.2f / %.2f at %s"),Pit?TEXT("pit"):TEXT("walk"),I,Along,Travel,*Feet.ToString());
        }
        else if(Returning)Trait(Rope?TEXT("return_ropes"):TEXT("return_bridges"));
        else Trait(Pit?TEXT("exits"):Rope?TEXT("ropes"):TEXT("bridges"));
        ++Index;MarkSeconds=0.f;
    }
}
