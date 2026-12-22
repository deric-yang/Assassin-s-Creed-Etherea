#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverTraverse.h"
#include "Materials/MaterialParameterCollection.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

// Visits are staged by dropping the observer on the path outside each prop.
// All subsequent input is the same as an ordinary player. No direct changes
// to the timing window, score, mechanical pose, inventory or catches.
void ARiverProbe::HarvestShow(float Dt)
{
    auto& Hall=*P->Eaves;
    auto& H=Hall.Harvest;
    if(Name.Contains(TEXT("Panorama")))
    {
        struct FScene{const TCHAR* Key; FVector Eye, Target; float Lens;};
        static const FScene Tour[]={
            {TEXT("Dyke"),{-13.,-99.,6.},{-16.,-127.,1.},68.f},
            {TEXT("North"),{-26.,-183.,11.1},{-65.,-223.,1.2},73.f},
            {TEXT("Sow"),{-34.,-179.,1.77},{-86.,-219.,6.6},74.f},
            {TEXT("Wheel"),{-11.,-199.4,1.7},{-14.,-189.4,.671},67.f},
            {TEXT("WheelHigh"),{-6.,-197.22,7.3},{-16.,-189.,.561},66.f},
            {TEXT("Field"),{-19.,-184.,1.73},{-22.1,-180.6,.611},68.f},
            {TEXT("Town"),{-23.,-174.36,11.57},{-46.,-109.,2.},77.f},
            {TEXT("KilnHills"),{-67.,-203.,14.8},{-152.,-231.,2.8},76.f},
            {TEXT("NorthWest"),{-106.,-217.,11.34},{-165.,-245.,12.62},75.f},
            {TEXT("NorthEast"),{95.,-222.,5.7},{178.,-243.,2.3},72.f},
            {TEXT("Thresh"),{150.,-199.39,2.11},{121.,-206.,1.41},69.f},
            {TEXT("Pool"),{5.,-231.,.94},{12.,-229.,-.631},64.f},
            {TEXT("Mouth"),{0.,-222.,.61},{-1.,-250.,-1.22},78.f},
            {TEXT("Landing"),{3.2,175.,.61},{16.7,170.8,0.},74.f},
            {TEXT("Hanger"),{22.59,156.37,1.657},{25.,156.3,1.49},64.f},
            {TEXT("Net"),{4.,192.,.47},{14.,189.1,.46},68.f},
            {TEXT("Watches"),{16.,190.,3.57},{35.,174.,4.33},71.f},
            {TEXT("South"),{27.6,183.,12.97},{74.,231.,2.13},81.f},
            {TEXT("TownEast"),{120.,201.,16.23},{185.,96.,2.},75.f},
            {TEXT("Barn"),{94.,200.,1.8},{150.,190.,1.8},76.f},
            {TEXT("SouthEast"),{124.,212.,8.41},{181.,248.,.71},79.f},
            {TEXT("SouthWest"),{-106.,204.,14.73},{-177.,231.,17.59},81.f},
            {TEXT("WayHome"),{-67.67,202.1,6.67},{-52.,163.,3.4},79.f},
            {TEXT("Estuary"),{7.,223.,8.63},{-16.,266.,1.73},76.f},
            {TEXT("Saddle"),{-114.,-184.25,4.16},{-133.,-177.81,4.517},79.f},
            {TEXT("Pass"),{-118.,213.32,5.014},{-107.,211.83,6.21},74.f},
            {TEXT("ReelHouse"),{-147.26,-200.68,2.78},{-155.43,-206.18,1.63},66.f},
            {TEXT("CaneHouse"),{-145.79,202.82,2.63},{-151.59,197.13,1.68},74.f},
            {TEXT("PitchYard"),{159.83,-191.89,2.51},{162.25,-184.11,1.31},79.f},
            {TEXT("SouthKites"),{136.57,222.87,2.38},{144.82,226.96,1.62},68.f}
        };
        const float Hold=1.69f;
        const int32 I=int32(Seconds/Hold);
        if(I>=UE_ARRAY_COUNT(Tour))
        {
            Peak(TEXT("panoramas"),UE_ARRAY_COUNT(Tour));
            Finish(P->Resets==StartResets,TEXT("Exterior sightlines from the two dykes and four corners"));
            return;
        }
        const auto& C=Tour[I];
        if(I!=PlateRow)
        {
            Stand(100.*C.Eye,C.Target.X>C.Eye.X?0.:180.);
            P->SetActorHiddenInGame(true);
            P->GetCharacterMovement()->DisableMovement();
            PlateRow=I;
        }
        Scope(100.*C.Eye,100.*C.Target,C.Lens);
        Plate(I*Hold+Hold-.18f,C.Key);
        return;
    }
    if(Name.Contains(TEXT("Banks")))
    {
        // The sixteen gaps in the revetment use real collision on a sloped
        // mesh. Swim away, turn out in the channel and return without a jump.
        constexpr double Inlets[]={123.,150.,209.,232.};
        const bool Short=Name.Contains(TEXT("Few"));
        const int End=Short?4:16;
        if(Index>=End)
        {
            P->StrideOff();
            Peak(TEXT("water_entries"),P->Traverse->Entries);
            Peak(TEXT("bank_exits"),P->Traverse->Exits);
            Finish(!Traits.FindRef(TEXT("stranded")) && Traits.FindRef(TEXT("returned_banks"))==End &&
                P->Resets==StartResets,TEXT("Walk, wade, swim and return at all four pairs of inlets"));
            return;
        }
        const double D=Index%2?1.:-1.;
        const double Down=((Index/2)%2)?1.:-1.;
        const double V=Inlets[Short?Index:(Index/4)];
        const double Y=Down*(V+1.58*D*FMath::Cos(V*1.137));
        const FVector Begin(1640.*D,Y*100.,0.);
        const FVector EndPoint(485.*D,Y*100.+(Name.Contains(TEXT("Skew"))?232.*Down:0.),-185.);
        if(RouteStep==0)
        {
            Stand(Begin,D<0?0.:180.);P->StrideOn();
            P->Traverse->Stick=FVector2D::ZeroVector;
            MarkSeconds=Seconds;HaltTime=0.f;Last=Begin;RouteStep=1;RouteAction=0;
            return;
        }
        const FVector Here=P->GetActorLocation();
        const FVector Feet=Here-FVector(0.,0.,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
        const bool Swimming=P->Mode==ERunnerMove::Swim;
        const bool Walking=P->Mode==ERunnerMove::Free;
        const bool Cresting=P->Mode==ERunnerMove::Crest;
        const bool Back=RouteStep==2;
        const double T=Seconds-MarkSeconds;
        const FVector Delta=(Back?Begin:EndPoint)-Here;
        const FVector Aim=Delta.GetSafeNormal2D();
        const double X=D*Here.X;
        const auto Tag=FString::Printf(TEXT("Shore%02d"),Index);
        if(Swimming){RouteAction=1;Trait(TEXT("afloat"),Dt);}
        if(Cresting)Trait(TEXT("cresting"),Dt);
        if(FVector::Dist(Last,Here)>17. || Cresting){HaltTime=0.;Last=Here;}
        else HaltTime+=Dt;
        if(Name.Contains(TEXT("Views")))
        {
            const FVector Focus(1197.*D,100.*Y,-72.);
            Scope(Focus+FVector(-157.*D,574.*D,218.),Focus,79.f);
            if(!Back && X<1310.)Plate(0,Tag+TEXT("Down"));
            if(!Back && Swimming)Plate(0,Tag+TEXT("Swim"));
            if(Back && X>878.)Plate(0,Tag+TEXT("Up"));
            if(Back && Cresting && P->MoveTime>.404f)Plate(0,Tag+TEXT("Wade"));
            if(Back && X>1220.)Plate(0,Tag+TEXT("Free"));
        }
        if((!Walking && !Swimming && !Cresting) || T>21. || HaltTime>2.952f)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN inlet %d stranded %.2f %s mode=%d back=%d bank=%d gap=%d"),
                Index,T,*Feet.ToCompactString(),int32(P->Mode),Back,P->Traverse->bBank,P->Traverse->bGap);
            Trait(TEXT("stranded"));
            // A failed swim must not change the next independent start on land.
            P->Traverse->Stick=FVector2D::ZeroVector;
            if(P->Mode!=ERunnerMove::Free)P->EndMove(true);
            ++Index;RouteStep=0;return;
        }
        if(!Back && X<530. && Swimming){RouteStep=2;return;}
        if(Back && X>1565. && Walking && FMath::Abs(Feet.Z)<14. && RouteAction==1)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN inlet %d out and back %.2f sec %s"),Index,T,*Feet.ToCompactString());
            Trait(TEXT("returned_banks"));++Index;RouteStep=0;return;
        }
        if(T<.37)return;
        P->GetController()->SetControlRotation(FRotator(-14.,Aim.Rotation().Yaw,0.));
        P->Traverse->Stick=FVector2D(1.,0.);
        if(Walking)P->AddMovementInput(Aim,Back?.61f:.653f);
        return;
    }
    if(Name.Contains(TEXT("Crops")))
    {
        // The hedgerows leave a real walk-in gap at one end of each plot.
        // Run the gap both ways. The Fence case starts at the blocked lane
        // instead and must walk round the cane without jumping or warping.
        struct FPlot { double GapX, MidY, CaneX, CaneY; };
        constexpr FPlot Lots[]={{-84.,-194.,-88.18,-199.79},
                                {-43.,179.,-46.94,173.47},
                                {-68.,194.,-63.76,199.4}};
        constexpr int32 Count=UE_ARRAY_COUNT(Lots);
        const bool Fence=Name.Contains(TEXT("Fence"));
        const int32 Runs=Fence?Count:2*Count;
        if(Index>=Runs)
        {
            P->StrideOff();
            Finish(Traits.FindRef(TEXT("traversed_lots"))==Runs &&
                Traits.FindRef(TEXT("cane_stops"))==(Fence?Count:0) &&
                Traits.FindRef(TEXT("ears"))>85. && Traits.FindRef(TEXT("before_cm"))>50. &&
                Traits.FindRef(TEXT("after_cm"))<3. && Traits.FindRef(TEXT("cut_cm"))<.01 &&
                !Traits.FindRef(TEXT("no_field")) && P->Resets==StartResets,TEXT("Field entries, wind and a receding wake"));
            return;
        }
        const auto& Lot=Lots[Index%Count];
        const double D=Fence?(Lot.CaneY<Lot.MidY?1.:-1.):(Index<Count?1.:-1.);
        const FVector Start(100.*(Fence?Lot.CaneX:Lot.GapX),100.*Lot.MidY-D*793.,0.);
        const FVector Stop(100.*Lot.GapX,Start.Y+D*1632.,0.);
        if(!RouteStep)
        {
            Stand(Start,90.*D);P->StrideOn();MarkSeconds=Seconds;RouteStep=Fence?3:1;return;
        }
        const auto At=P->GetActorLocation();
        const double T=Seconds-MarkSeconds;
        const double Range=D*(At.Y-Start.Y);
        const auto Key=FString::Printf(TEXT("Field%d"),Index);
        const bool Views=Name.Contains(TEXT("Views"));
        if(Views)
        {
            const auto Focus=At-FVector(0.,0.,7.);
            const bool Far=Name.Contains(TEXT("High"));
            if(!Name.Contains(TEXT("Follow")))
                Scope(Focus+(Far?FVector(377.*D,-667.*D,456.):FVector(101.*D,-293.*D,105.)),Focus,Far?71.f:65.f);
            if(T>.39)Plate(0,Key+TEXT("A"));
            if(Range>441.)Plate(0,Key+TEXT("B"));
            if(Range>890.)Plate(0,Key+TEXT("C"));
            if(Range>1230.)Plate(0,Key+TEXT("D"));
        }
        if(T>15.)
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN field %d phase %d range %.2f stuck at %s"),Index,RouteStep,Range,*At.ToCompactString());
            Finish(false,TEXT("Field route stalled"));return;
        }
        if(T<.408)
        {
            if(T>.19)Peak(TEXT("cut_cm"),FVector::Dist2D(H.Foot,H.Trail));
            return;
        }
        if(RouteStep==3)
        {
            const double Gap=D*(100.*Lot.CaneY-At.Y);
            if(Gap<15.){Finish(false,TEXT("Walked through the cane rail"));return;}
            if(T<1.13 || Gap>57. || FMath::Abs(P->GetVelocity().Y)>12.)
            {
                P->AddMovementInput(FVector(0.,D,0.));return;
            }
            if(Views)Plate(0,Key+TEXT("Rail"));
            Trait(TEXT("cane_stops"));Peak(TEXT("stop_gap_cm"),Gap);
            RouteStep=4;
        }
        if(RouteStep==4)
        {
            const FVector Entry(Stop.X,100.*Lot.CaneY-D*92.,0.);
            const FVector ToGap=Entry-At;
            if(ToGap.Size2D()>25.)
            {
                P->AddMovementInput(ToGap.GetSafeNormal2D(),1.f);return;
            }
            if(Views)Plate(0,Key+TEXT("Gap"));
            RouteStep=1;
        }
        if(RouteStep==1 && Range>338. && Range<1160.)
        {
            Trait(TEXT("ears"));
            Peak(TEXT("before_cm"),FVector::Dist2D(H.Foot,H.Trail));
            if(H.Press<.96f || !H.Furrow.IsValid())Trait(TEXT("no_field"));
        }
        if(D*(Stop.Y-At.Y)>0. && RouteStep==1)
        {
            P->AddMovementInput((Stop-At).GetSafeNormal2D(),1.f);HaltTime=Seconds;return;
        }
        RouteStep=2;
        if(Seconds-HaltTime<1.069)return;
        Peak(TEXT("after_cm"),FVector::Dist2D(H.Foot,H.Trail));
        Trait(TEXT("traversed_lots"));
        ++Index;RouteStep=0;return;
    }
    const bool Fast=Name.Contains(TEXT("Close"));
    const bool Abort=Name.Contains(TEXT("Abort"));
    const TCHAR* const Sites[]={TEXT("Reaper"),TEXT("Turnspit"),TEXT("Reaper"),TEXT("Mender"),
        TEXT("Castnet"),TEXT("Castnet"),TEXT("Minnow"),TEXT("Mender")};
    auto Fail=[&](const TCHAR* Why){
        UE_LOG(LogTemp,Display,TEXT("BIAN river failure index %d stage %d step %d at %.2f, %s"),
            Index,RouteStep,RouteAction,Seconds-MarkSeconds,Why);
        Finish(false,Why);
    };
    if(Index>=UE_ARRAY_COUNT(Sites))
    {
        Peak(TEXT("visits"),Hall.Visits);
        Peak(TEXT("pumps"),H.Pulls);
        Peak(TEXT("water"),H.Water);
        Peak(TEXT("mistakes"),H.Misses);
        Peak(TEXT("fish"),H.Hauls);
        Peak(TEXT("spray"),H.Showers);
        Peak(TEXT("found"),H.Report);
        Peak(TEXT("returned"),H.Returned?1.:0.);
        Peak(TEXT("released"),H.Released?1.:0.);
        Peak(TEXT("whistles"),P->Sound && P->Sound->Samples.Contains("Minnow1")?1.:0.);
        const bool Mechanism=H.Watered && H.Water>.99f && H.Pulls==3 && H.Released && H.Hauls==1 &&
            H.Returned && H.Report==3 && H.Showers>=3 && (Fast || Abort || H.Misses==1);
        const bool Verified=!Traits.FindRef(TEXT("wrong_palm")) && Traits.FindRef(TEXT("handle_contacts"))>180 &&
            Traits.FindRef(TEXT("axis"))<4. && Traits.FindRef(TEXT("stick_cm"))<.49 &&
            Traits.FindRef(TEXT("held"))>25 && Traits.FindRef(TEXT("handle_span"))>16.;
        Finish(Mechanism && Verified && P->Resets==StartResets && !P->Blocked,
            TEXT("Press, flood the field, watch the floats, free the catch and return the bamboo fish"));
        return;
    }
    if((Fast && (Index==0 || Index==2 || Index==3 || Index==7)) || (Index==4 && !Abort))
    {
        ++Index;return;
    }
    const auto* S=Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Sites[Index];});
    if(!S){Fail(TEXT("Missing landing"));return;}
    if(!RouteStep)
    {
        Stand(S->Mark-FRotator(0.,S->Face,0.).Vector()*46.,S->Face);
        MarkSeconds=Seconds;RouteStep=1;RouteAction=0;return;
    }
    const double T=Seconds-MarkSeconds;
    if(T>30.){Fail(TEXT("Mechanism timed out"));return;}
    if(RouteStep==1)
    {
        if(T<.59)return;
        P->Use();
        if(!Hall.Sites.IsValidIndex(Hall.Selected) || Hall.Sites[Hall.Selected].Tag!=S->Tag)
        {Fail(TEXT("Wrong landing"));return;}
        MarkSeconds=Seconds;RouteStep=2;return;
    }
    if(RouteStep==3)
    {
        if(P->Mode==ERunnerMove::Free){++Index;RouteStep=0;}
        else if(T>2.)Fail(TEXT("Cannot let go"));
        return;
    }
    if(P->Mode!=ERunnerMove::Courtyard || S->Work!=Hall.Current()){Fail(TEXT("Unexpected exit"));return;}
    const FString Label=S->Tag+FString::FromInt(Index);
    if(T>1.24)Plate(0,Label+TEXT("At"));
    if((Index==1 || Index==4 || Index==5) && T>1.18)
    {
        const auto* Skin=P->GetMesh();
        auto* M=Cast<URiverMotion>(Skin->GetAnimInstance());
        const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
        const bool North=Index==1;
        const float Press=H.Crank[North?0:1];
        for(int I:{0,1})
        {
            if(!M || M->Hands[I].Weight<.9999f)continue;
            const auto& Aim=M->Hands[I];
            const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
            const auto W=Skin->GetSocketTransform(Bone,RTS_Component);
            const auto Rest=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
            const FVector A=W.TransformPosition(Rest.RotateVector(Aim.Pad));
            const FVector Palm=W.TransformVectorNoScale(Rest.RotateVector(-FVector::UpVector));
            const auto D=W.TransformVectorNoScale(Rest.RotateVector(FVector::RightVector));
            const auto Grip=H.Grip[North?0:1]->GetComponentTransform();
            const auto L=Grip.TransformPosition({0,I?20.4:-20.4,12.});
            const FVector Contact=Skin->GetComponentTransform().TransformPosition(A);
            const double Deviation=FVector::Dist(Contact,L);
            const double Angle=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(D.Z,-1.,1.)));
            if(Palm.X*(I?1.:-1.)<.39)Trait(TEXT("wrong_palm"));
            if(!FMath::IsFinite(Deviation) || !FMath::IsFinite(Angle)){Fail(TEXT("Invalid joint"));return;}
            Peak(TEXT("stick_cm"),Deviation);Peak(TEXT("axis"),Angle);
            Peak(TEXT("handle_span"),FVector::Dist(L,FRiverHarvest::Handhold(North,I,0.f)));
            if(Press>.03f)Trait(TEXT("held"));
            Trait(TEXT("handle_contacts"));
        }
    }
    auto Press=[&](int Choice){
        const auto Previous=Hall.Clicks;
        if(Choice==1)P->ResponseTwo();else P->ResponseOne();
        if(Hall.Clicks==Previous){Fail(TEXT("Lost handle input"));return;}
        ++RouteAction;
    };
    if(Index==1)
    {
        if(RouteAction<3 && T>1.395+1.242*RouteAction)
        {
            Press(0);
            const auto Count=Hall.Clicks;
            P->ResponsePick();
            if(Count!=Hall.Clicks){Fail(TEXT("Accepted a double click"));return;}
        }
        if(T>1.81)Plate(0,TEXT("Force"));
        if(T>2.82)Plate(0,TEXT("Pump"));
        if(T>5.81)Plate(0,TEXT("Top"));
        if(T>6.33)Plate(0,TEXT("Spout"));
        if(T>8.53)Plate(0,TEXT("Flow"));
        if(T>9.4)Plate(0,TEXT("FirstGate"));
        if(T>9.96)Plate(0,TEXT("SecondGate"));
        if(T>10.93)Plate(0,TEXT("Root"));
        if(T<11.39)return;
    }
    else if(Index==4)
    {
        if(RouteAction==0 && T>1.35)Press(0);
        if(T<1.92)return;
    }
    else if(Index==5)
    {
        const int First=Fast || Abort?0:1;
        if(!RouteAction && T>1.347 && First)
        {
            Press(0);HaltTime=Seconds;
        }
        if(First && T>2.3)Plate(0,TEXT("Gone"));
        if(H.InTime && RouteAction==First)
        {
            Plate(0,TEXT("Dip"));
            if(H.Quick>.56f && Hall.Act>1.19f && Seconds-HaltTime>.359)
            {
                if(PlateRow<0)PlateRow=Frame;
                if((Frame-PlateRow)*Dt>.367){Press(0);HaltTime=Seconds;PlateRow=-1;}
            }
        }
        if(RouteAction<=First)return;
        const double Net=Seconds-HaltTime;
        if(Net>.67)Plate(0,TEXT("Line"));
        if(Net>1.53)Plate(0,TEXT("Heave"));
        if(Net>2.418)Plate(0,TEXT("Land"));
        if(Net>2.57 && RouteAction==First+1)Press(1);
        if(Net>3.48)Plate(0,TEXT("Bamboo"));
        if(Net>4.07 && RouteAction==First+2)Press(0);
        if(Net>5.)Plate(0,TEXT("Release"));
        if(Net<5.94)return;
    }
    else
    {
        if(RouteAction==0 && Index!=7 && T>1.47)Press(0);
        if(T>1.944)Plate(0,Label+TEXT("Talk"));
        if(T<(Index==6?4.13:2.91))return;
    }
    P->Use();RouteStep=3;MarkSeconds=Seconds;
}
