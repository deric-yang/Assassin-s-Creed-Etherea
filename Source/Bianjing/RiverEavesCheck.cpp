#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverRitual.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "RiverSurvey.h"
#include "RiverSpire.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "RiverAssets.h"
#include "GameFramework/CharacterMovementComponent.h"
void ARiverProbe::EavesShow(float Dt)
{
    if(!P->Eaves){Finish(false,TEXT("Eaves unavailable"));return;}
    auto& Hall=*P->Eaves;
    if(Name.Contains(TEXT("Chimes")))
    {
        // Start in the northern alley, then drive the player between the two
        // sides of the lane. Only the single first placement uses Stand().
        const bool Close=Name.Contains(TEXT("Close"));
        struct FCue{double X,Y;const TCHAR* Tag;};
        constexpr FCue AirStops[]={{108.55,-64.91,TEXT("Glaze")},{108.55,-67.83,nullptr},
            {91.54,-68.06,TEXT("Cups")},{107.35,-67.71,nullptr},{108.55,-64.91,TEXT("Glaze")},
            {110.21,-67.63,nullptr},{121.11,-68.41,nullptr},{127.05,-68.08,TEXT("Carousel")}};
        auto& Shop=Hall.Chimes;
        if(Index>=UE_ARRAY_COUNT(AirStops))
        {
            Peak(TEXT("visits"),Hall.Visits);
            Peak(TEXT("strikes"),Shop.Strikes);
            Peak(TEXT("listen"),Shop.Prompts);
            Peak(TEXT("lateness"),Shop.Error);
            Peak(TEXT("broken_phrases"),Shop.Missed);
            Peak(TEXT("wheel_degrees"),Shop.Wheel);
            Peak(TEXT("closed"),Shop.Returned?1.:0.);
            const bool Cleared=Shop.Returned && Shop.Completed==1 && Shop.Strikes==6 &&
                Shop.Missed==1 && Shop.Prompts>=8 && Shop.Error<1.1*Dt && !Traits.FindRef(TEXT("wrong_palm")) &&
                Traits.FindRef(TEXT("paired_hands"))>60 && Traits.FindRef(TEXT("grip_cm"))<.3 &&
                Traits.FindRef(TEXT("rod_angle"))<4.;
            Finish(Cleared && P->Resets==StartResets && !P->Blocked,TEXT("Four notes, a glazed horse and a moving lantern"));
            return;
        }
        const auto& Leg=AirStops[Index];
        const auto* Place=Leg.Tag?Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Leg.Tag;}):nullptr;
        const FVector Stop=FVector(Leg.X,Leg.Y,0.)*100.;
        if(Leg.Tag && !Place){Finish(false,TEXT("Missing chime stall"));return;}
        if(!PaceRow)
        {
            if(Close && !Place){++Index;return;}
            if(!Index || Close)Stand(Stop,Place->Face);
            MarkSeconds=Seconds;
            Last=P->GetActorLocation();
            ActiveFrom=0;HaltTime=0.f;PaceRow=1;
            return;
        }
        const double T=Seconds-MarkSeconds;
        const FVector Here=P->GetActorLocation();
        if(PaceRow==1)
        {
            const FVector Gap=Stop-Here;
            const double Left=Gap.Size2D();
            if(T>16. || HaltTime>2.)
            {
                UE_LOG(LogTemp,Display,TEXT("BIAN chime leg %d blocked at %s want %s"),Index,*Here.ToCompactString(),*Stop.ToCompactString());
                Finish(false,TEXT("Cannot walk to the next lamp"));return;
            }
            if(P->GetController())
            {
                const double Yaw=Place && Left<195.?Place->Face:Gap.Rotation().Yaw;
                P->GetController()->SetControlRotation(FMath::RInterpTo(P->GetController()->GetControlRotation(),FRotator(-9.,Yaw,0.),Dt,6.f));
            }
            if(FVector::Dist2D(Here,Last)>8.){HaltTime=0.f;Last=Here;}else HaltTime+=Dt;
            if(Left>19. && !Close)
            {
                const FVector Dir=(Gap-P->GetVelocity()*.095).GetSafeNormal2D();
                P->AddMovementInput(Dir,FMath::Clamp(Left/143.,.27,1.));
                return;
            }
            if(!Place){++Index;PaceRow=0;return;}
            if(T<.65 || P->GetVelocity().Size2D()>7.)return;
            P->Use();
            if(Hall.Current()!=Place->Work)
            {Finish(false,TEXT("Unable to start playing"));return;}
            PaceRow=2;MarkSeconds=Seconds;return;
        }
        if(PaceRow==3)
        {
            if(P->Mode==ERunnerMove::Free){++Index;PaceRow=0;}
            else if(T>2.)Finish(false,TEXT("Unable to put down the mallets"));
            return;
        }
        if(Hall.Current()!=Place->Work){Finish(false,TEXT("Lost stall"));return;}
        auto Tap=[&](int Which)
        {
            if(Which==0)P->ResponseOne();else if(Which==1)P->ResponseTwo();else P->ResponseThree();
            ++ActiveFrom;
        };
        const FString Cue=FString::Printf(TEXT("%s%d"),Leg.Tag,Index);
        if(T>1.34)Plate(0,Cue+TEXT("At"));
        if(Index==2)
        {
            // Deliberately miss one, complete a phrase, then improvise.
            if(T>3.44+ActiveFrom*.586 && ActiveFrom<6)
                Tap(ActiveFrom==0?(Shop.Note(0)+1)%3:ActiveFrom==5?2:Shop.Note(ActiveFrom-1));
            if(T>4.19)Plate(0,TEXT("Tap"));
            if(T>6.36)Plate(0,TEXT("Air"));
            const auto* Skin=P->GetMesh();
            auto* M=Cast<URiverMotion>(Skin->GetAnimInstance());
            if(M && T>1.2)
            {
                const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
                for(int I=0;I<2;++I)
                {
                    const auto& Aim=M->Hands[I];
                    if(Aim.Weight<.9999f || !Aim.bArc)continue;
                    const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                    const auto Hand=Skin->GetSocketTransform(Bone,RTS_Component);
                    const FQuat Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
                    const auto Actual=Hand.TransformPosition(Bind.RotateVector(Aim.Pad));
                    const FVector In=Hand.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector));
                    const auto ActualAxis=Hand.TransformVectorNoScale(Bind.RotateVector(FVector::RightVector));
                    const auto Desired=Aim.Attitude.RotateVector(FVector::RightVector);
                    if(ActualAxis.ContainsNaN() || Desired.ContainsNaN()){Finish(false,TEXT("Invalid grip"));return;}
                    Peak(TEXT("rod_angle"),FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(ActualAxis.Dot(Desired),-1.,1.))));
                    if(In.X*(I?1.:-1.)<.39)Trait(TEXT("wrong_palm"));
                    Peak(TEXT("grip_cm"),FVector::Dist(Actual,Aim.Target+Aim.Attitude.RotateVector(Aim.Pad)));
                    Trait(TEXT("paired_hands"));
                }
            }
            if(T<7.39)return;
        }
        else if(Index==7)
        {
            if(!ActiveFrom && T>1.46)Tap(0);
            if(ActiveFrom==1 && T>3.71)Tap(1);
            if(T>4.32)Plate(0,TEXT("Silhouette"));
            if(T<5.61)return;
        }
        else
        {
            if(!ActiveFrom && T>1.35)Tap(0);
            if(T>2.31)Plate(0,Cue+TEXT("Kiln"));
            if(T<(Index?3.14:4.02))return;
        }
        P->Use();PaceRow=3;MarkSeconds=Seconds;return;
    }
    if(Name.Contains(TEXT("Guests")))
    {
        if(Seconds<.23f)return;
        FCollisionQueryParams Test(SCENE_QUERY_STAT(EavesPilgrimSpace),false,P);
        Test.AddIgnoredActor(&Hall);
        for(int32 Seat=0;Seat<Hall.People.Num();++Seat)
        {
            const auto& Guest=Hall.People[Seat];
            const int32 Intervals=FMath::CeilToInt(Guest.Path.Size()/12.);
            bool Obstructed=false,Floating=false;
            for(int32 J=0;J<=Intervals;++J)
            {
                FVector At=Guest.At+Guest.Path*(double(J)/FMath::Max(1,Intervals));
                // Sample a 38 cm centre section at least 9 cm above
                // the soles. Also check the supporting surface itself.
                FHitResult Ground;
                bool Floor=GetWorld()->LineTraceSingleByChannel(Ground,At+FVector(0.,0.,36.),At-FVector(0.,0.,75.),ECC_Pawn,Test);
                if(!Floor || FMath::Abs(Ground.ImpactPoint.Z-At.Z)>12.)
                {
                    if(!Floating)UE_LOG(LogTemp,Display,TEXT("BIAN ground %d %s %s at %s ground %s"),
                        Seat,*Guest.Type,*Guest.Job,*At.ToCompactString(),*Ground.ImpactPoint.ToCompactString());
                    Floating=true;
                }
                if(GetWorld()->OverlapBlockingTestByChannel(At+FVector(0.,0.,84.),FQuat::Identity,ECC_Pawn,
                    FCollisionShape::MakeCapsule(19.f,75.f),Test))
                {
                    if(!Obstructed)UE_LOG(LogTemp,Display,TEXT("BIAN wall %d %s %s at %s"),
                        Seat,*Guest.Type,*Guest.Job,*At.ToCompactString());
                    Obstructed=true;
                }
                Trait(TEXT("samples"));
            }
            if(Floating)Trait(TEXT("ungrounded"));
            if(Obstructed)Trait(TEXT("occluded"));
            if(Intervals)Trait(TEXT("routes"));
            Trait(TEXT("guests"));
        }
        Finish(Hall.People.Num()>=60 && !Traits.FindRef(TEXT("ungrounded")) && !Traits.FindRef(TEXT("occluded")),
               TEXT("Space and ground under the academy, monastery and roadside cast"));
        return;
    }
    if(Name.Contains(TEXT("Title")))
    {
        if(P->bTitle)
        {
            if(P->TitleTime>.52f)Plate(0,TEXT("Brush"));
            if(P->TitleTime>1.57f)Plate(0,TEXT("Front"));
            if(P->TitleTime>2.95f)Plate(0,TEXT("Title"));
            if(P->TitleFade>.57f)Plate(0,TEXT("In"));
            return;
        }
        if(!PaceRow){PaceRow=1;MarkSeconds=Seconds;}
        if(Seconds-MarkSeconds>1.1f)Plate(0,TEXT("Street"));
        if(Seconds-MarkSeconds>1.3f)Finish(P->TitleTime>=3.31f && !P->bClear && !GUsingNullRHI,
            TEXT("Ink and river title, dissolve to real street"));return;
    }
    if(Name.Contains(TEXT("Chart")))
    {
        auto& Paper=P->Scroll;
        const float T=Seconds-MarkSeconds;
        const auto Next=[&](int N){PaceRow=N;MarkSeconds=Seconds;};
        auto Fail=[&](const TCHAR* Detail)
        {
            UE_LOG(LogTemp,Warning,TEXT("BIAN map row %d pass %d mask %d mode %d at %s"),
                PaceRow,Index,Paper.Clear,int(P->Mode),*P->GetActorLocation().ToCompactString());
            Finish(false,Detail);
        };
        if(Seconds>224.){Fail(TEXT("No return from map or lookout"));return;}
        auto Tap=[&](int I){
            Paper.bOnPaper=true;
            Paper.Pointer=Paper.Now.Paper(Paper.Landmark(*P,I));
            P->PointAt();P->PickUp();
        };
        auto Inspect=[&]()
        {
            if(!P->bMap || Paper.Entries.Num()!=P->ChartPages || Paper.Clear!=Paper.Unveiled(*P))return false;
            int32 Shown=0;
            for(int32 I=1;I<P->ChartPages;++I)
            {
                const auto A=Paper.Landmark(*P,I);
                const auto Pin=Paper.Site(Paper.Entries[I].Destination);
                const int32 View=Paper.ViewIndex(I);
                const int32 Owner=Paper.District(Pin);
                if(Index==0)UE_LOG(LogTemp,Display,TEXT("BIAN index %d region %d at %.0f %.0f expected %d"),I,Owner,Pin.X,Pin.Y,View);
                if(View>=0 && Owner!=View)Trait(TEXT("wrong_region"));
                if(Paper.Visible[I]!=(View>=0 || Paper.Known(Pin)))return false;
                if(Paper.Visible[I])++Shown;
                Paper.bOnPaper=true;
                Paper.Pointer=Paper.Now.Paper(A);
                const int32 Hit=Paper.Hit(*P);
                if(Hit==I && !Paper.CanShow(I))return false;
                if(Paper.CanShow(I) && Hit!=I)
                {
                    UE_LOG(LogTemp,Warning,TEXT("BIAN seal %d under %d at %.0f %.0f"),I,Hit,A.X,A.Y);
                    Trait(TEXT("covered"));
                }
                if(!Paper.CanShow(I))
                {
                    Paper.Turn(*P,I);
                    if(P->ChartPage!=0)return false;
                    Trait(TEXT("hidden_turns"));
                }
            }
            if(Index==0 && Shown!=8)return false;
            if(Index==8 && Shown!=P->ChartPages-1)return false;
            int32 Old=0;
            for(int32 J=0;J<=Shown;++J)
            {
                P->NextPlace();
                if(!Paper.CanShow(P->ChartPage) || (J<Shown && Old>=P->ChartPage))return false;
                Old=P->ChartPage;
            }
            if(P->ChartPage)return false;
            for(int32 J=0;J<=Shown;++J){P->PreviousPlace();if(!Paper.CanShow(P->ChartPage))return false;}
            if(P->ChartPage)return false;
            if(!Paper.Clouds.IsEmpty())
            {
                double Covered=0.;
                for(const auto& Node:Paper.Clouds)Covered+=Paper.Fog(Node);
                const double F=Covered/Paper.Clouds.Num();
                Trait(*FString::Printf(TEXT("covered%d"),Index),F);
                if(Index<8 && (F>.998 || F<.01))return false;
                if(Index==8 && F>.002)return false;
            }
            Peak(TEXT("pages"),Shown);
            return true;
        };
        // Walk the normal input paths in an order which opens disjoint pieces
        // first. The test never writes the discovery bits.
        constexpr int32 Places[]={0,5,7,3,6,1,4,2};
        if(!PaceRow)
        {
            if(Seconds<1.61f)return;
            if(Paper.Unveiled(*P)){Fail(TEXT("Not veiled at launch"));return;}
            P->ShowMap();Next(1);return;
        }
        if(PaceRow==1)
        {
            if(T<1.85f)return;
            if(!Inspect()){Fail(TEXT("Hidden page leak or navigation fault"));return;}
            Plate(0,FString::Printf(TEXT("Atlas%d"),Index));
            Next(2);return;
        }
        if(PaceRow==2)
        {
            if(T<.24f)return;
            const auto Pick=Index==8?int32(30):Paper.Vista(Places[Index]);
            Tap(Pick);
            if(P->ChartPage!=Pick){Fail(TEXT("Lookout stamp click"));return;}
            Next(3);return;
        }
        if(PaceRow==3)
        {
            if(T<1.05f)return;
            if(!Index || Index==8 || Index==3 || Index==5)Plate(0,FString::Printf(TEXT("Close%d"),Index));
            if(T<1.28f)return;
            if(Index==8){Next(8);return;}
            const int32 Pick=Paper.Vista(Places[Index]);
            Tap(Pick);
            if(P->Bookmark!=Pick){Fail(TEXT("Bookmark failed"));return;}
            P->Use();
            const auto Entry=Paper.Entries[Pick];
            P->Recenter();P->ShowMap();
            if(P->Bookmark || P->bMap){Fail(TEXT("Close map"));return;}
            const int32 K=Places[Index];
            if(K>=2 && K<6)
            {
                const auto& Tower=River::Courts[K-2];
                Stand(Tower.World(502.,54.,River::GalleryZ),Tower.Yaw-28.);
            }
            else Stand(Entry.Destination*100.,0.);
            Next(4);return;
        }
        if(PaceRow==4)
        {
            if(T<.54f)return;
            P->Use();Next(5);return;
        }
        if(PaceRow==5)
        {
            if(T<1.18f)return;
            if(P->Mode!=ERunnerMove::Free)return;
            const int32 Expected=Paper.Clear|(1<<Places[Index]);
            if(Paper.Unveiled(*P)!=Expected){Fail(TEXT("Unexpected district after lookout"));return;}
            ++Index;
            P->ShowMap();Next(6);return;
        }
        if(PaceRow==6)
        {
            if(T<.61f)return;
            if(Index==1 || Index==2 || Index==7)Plate(0,FString::Printf(TEXT("Unfurl%d"),Index));
            if(T>=1.76f){PaceRow=1;}
            return;
        }
        if(PaceRow==8)
        {
            if(T<.22f)return;
            Paper.ZoomBy(1.53,Paper.Now.Paper(Paper.Marks[30]));Next(9);return;
        }
        if(T<1.)return;
        Plate(0,TEXT("College"));
        if(T<1.35f)return;
        P->Recenter();P->ShowMap();P->ShowMap();
        const bool Saved=Paper.Prior==Paper.All && Paper.Clear==Paper.All;
        P->ShowMap();
        Finish(Saved && !P->bMap && !Traits.FindRef(TEXT("wrong_region")) && !Traits.FindRef(TEXT("covered")),
            TEXT("Eight real overlooks, two-way page filtering and chart registration"));return;
    }
    if(Name.Contains(TEXT("Front")))
    {
        if(Frame==1)Stand({20.,-115.,428.8},89.f);
        const auto Once=[&](float At){return Seconds>=At && Seconds-Dt<At;};
        if(Once(1.42f) || Once(1.86f) || Once(2.31f))P->PointAt();
        const auto Here=P->GetActorLocation();
        if(Seconds<4.1f)
        {
            const auto Target=Here+FVector(0.,0.,11.);
            Scope(Target+FVector(84.,304.,-24.),Target,63.f);
            Plate(1.343f,TEXT("Before"));
            for(int I=0;I<15;++I)Plate(1.59f+.117f*I,FString::Printf(TEXT("Sword%02d"),I));
        }
        else if(Seconds<5.7f)
        {
            Scope({-671.,2811.,295.},{111.,0.,337.},78.f);
            Plate(5.44f,TEXT("Rainbow"));
        }
        else if(Seconds<7.5f)
        {
            Scope({1110.,2184.,621.},{-163.,-200.,323.},88.f);
            Plate(7.32f,TEXT("River"));
        }
        else
        {
            Scope({-101.,-3217.,174.},{-71.,-30.,336.},77.f);
            Plate(9.15f,TEXT("Market"));
            if(Seconds>9.6f)Finish(!GUsingNullRHI,TEXT("Bridge and cloak frontispiece studies"));
        }
        return;
    }
    if(Name.Contains(TEXT("Survey")))
    {
        // This mode exists only in the developer's offline survey probe.
        // The play camera and its atmospheric settings are not modified.
        using namespace River::Survey;
        if(!Inspection)
        {
            if(auto* VP=GetWorld()->GetGameViewport())
            {
                VP->EngineShowFlags.SetFog(false);
                VP->EngineShowFlags.SetVolumetricFog(false);
                VP->EngineShowFlags.SetAtmosphere(false);
                VP->EngineShowFlags.SetMotionBlur(false);
                VP->EngineShowFlags.SetBloom(false);
                VP->EngineShowFlags.SetDepthOfField(false);
            }
            if(auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ViewDistanceScale")))C->Set(20.f,ECVF_SetByConsole);
            P->SetActorHiddenInGame(true);
            Scope(100.*(Origin-Heading.Vector()*412.),100.*Origin,60.f);
            auto* Camera=Inspection->GetCameraComponent();
            Camera->SetProjectionMode(ECameraProjectionMode::Orthographic);
            Camera->SetOrthoWidth(float(Extent*100.));
            Camera->SetAutoCalculateOrthoPlanes(false);
            Camera->SetOrthoNearClipPlane(10.f);
            Camera->SetOrthoFarClipPlane(87000.f);
            Camera->SetAspectRatio(float(Ratio));
            Camera->SetConstraintAspectRatio(true);
            Camera->PostProcessSettings.bOverride_AutoExposureBias=true;
            Camera->PostProcessSettings.AutoExposureBias=2.25f;
            Camera->PostProcessBlendWeight=1.f;
            Trait(TEXT("plate_m"),Extent);
            for(FVector Mark: {FVector::ZeroVector,FVector(-163.,-133.,56.),FVector(49.,0.,10.6)})
                Peak(TEXT("error_cm"),FVector2D::Distance(Ground(Paper(Mark)),FVector2D(Mark-Heading.Vector()*(Mark.Z/Heading.Vector().Z)))*100.);
        }
        if(!GUsingNullRHI && Seconds>4.3f && !Traits.Contains(TEXT("projected")))
        {
            auto* PC=CastChecked<APlayerController>(P->GetController());
            int32 W=0,H=0;PC->GetViewportSize(W,H);
            for(const auto V:{FVector(0.,0.,4.2),FVector(-37.,-121.,33.88),FVector(-72.,-128.,1.25),
                FVector(-163.,-133.,55.98),FVector(-153.,-9.,33.88),FVector(104.,103.,33.88),FVector(49.,0.,10.6)})
            {
                FVector2D Viewport;
                if(!PC->ProjectWorldLocationToScreen(V*100.,Viewport)){Finish(false,TEXT("No viewport"));return;}
                const FVector2D Predicted=Paper(V)*FVector2D(W,H);
                Peak(TEXT("registration_px"),FVector2D::Distance(Predicted,Viewport));
                Trait(TEXT("projected"));
            }
        }
        Plate(11.4f,TEXT("Survey"));
        if(Seconds>11.9f)Finish(Traits.FindRef(TEXT("projected"))==7 && Traits.FindRef(TEXT("registration_px"))<1. && Traits.FindRef(TEXT("error_cm"))<.01,TEXT("Axonometric map of L_Bian"));
        return;
    }
    if(Name.Contains(TEXT("Views")) && !Name.Contains(TEXT("Paths")))
    {
        struct FGlassPlate{const TCHAR* Key;FVector Eye,Target;float Zoom;};
        static const FGlassPlate Tour[]={
            {TEXT("Reaches"),{-59.,-53.,49.},{-131.,-95.,8.},68.f},
            {TEXT("Summit"),{-128.,-115.,32.},{-163.,-134.,36.},66.f},
            {TEXT("Terrace"),{-117.,-37.,5.},{-116.,-49.,7.},75.f},
            {TEXT("Precinct"),{-109.,-68.,13.},{-138.,-91.,16.},72.f},
            {TEXT("Walk"),{-134.,-92.,11.},{-160.,-92.,18.},74.f},
            {TEXT("Devas"),{-114.,-49.,4.72},{-124.,-49.4,5.48},75.f},
            {TEXT("Dragon"),{-116.,-50.,4.5},{-106.,-50.,5.5},68.f},
            {TEXT("Gilt"),{-116.,-86.24,10.98},{-116.,-95.,12.42},64.f},
            {TEXT("GiltWest"),{-121.32,-90.41,10.83},{-115.,-96.,12.6},71.f},
            {TEXT("Drum"),{-160.5,-88.,16.9},{-165.,-94.,17.35},66.f},
            {TEXT("Weave"),{-114.81,-84.7,10.63},{-118.,-93.46,11.7},77.f},
            {TEXT("GateRitual"),{-117.17,-44.02,4.6},{-116.,-52.,6.37},78.f},
            {TEXT("ScriptureYard"),{-121.41,-122.66,18.22},{-127.,-124.62,17.6},72.f},
            {TEXT("Books"),{-115.,-129.4,17.75},{-119.1,-138.2,17.38},77.f},
            {TEXT("Refectory"),{-159.,-48.,8.3},{-155.,-54.2,7.85},72.f},
            {TEXT("Censer"),{-119.,-60.98,4.53},{-120.6,-58.63,4.33},64.f},
            {TEXT("Garden"),{-98.,-86.8,10.95},{-100.14,-81.93,11.64},69.f},
            {TEXT("Grounds"),{-49.,-99.,22.},{-78.,-127.,2.},72.f},
            {TEXT("College"),{-72.,-107.,2.21},{-72.,-125.,4.42},79.f},
            {TEXT("Morning"),{-70.,-121.8,3.39},{-74.,-129.,2.77},81.f},
            {TEXT("Lesson"),{-76.46,-130.98,2.74},{-75.19,-125.28,2.41},66.f},
            {TEXT("Chair"),{-73.03,-128.79,2.91},{-71.97,-131.71,2.65},51.f},
            {TEXT("Lamp"),{-59.7,-130.12,1.55},{-58.25,-133.,1.15},60.f},
            {TEXT("Kettle"),{-68.98,-94.84,1.67},{-67.1,-97.71,1.14},60.f},
            {TEXT("Fate"),{68.67,2.37,1.45},{70.,5.61,1.17},69.f},
            {TEXT("Copper"),{89.11,-3.78,1.56},{88.7,-5.21,1.34},64.f},
            {TEXT("Herb"),{-93.,-9.71,1.63},{-94.92,-12.7,1.25},66.f},
            {TEXT("Paper"),{-37.18,-101.,1.68},{-35.34,-104.,1.19},65.f},
            {TEXT("South"),{104.71,84.13,1.61},{106.16,88.09,1.22},72.f},
            {TEXT("Wind"),{-110.78,-8.11,1.49},{-109.,-11.,1.33},69.f}
        };
        const float Hold=2.06f;
        const int32 I=int32(Seconds/Hold);
        if(I>=UE_ARRAY_COUNT(Tour))
        {
            Peak(TEXT("loaded"),Hall.Loaded);
            Peak(TEXT("shrines"),Hall.Images.Num());
            Peak(TEXT("sites"),Hall.Sites.Num());
            Finish(Hall.Images.Num()==5 && Hall.Loaded>41,TEXT("Temple and college photographic survey"));return;
        }
        const auto& C=Tour[I];
        if(I!=PlateRow)
        {
            Stand(100.*C.Eye,C.Target.X>C.Eye.X?0.:180.);
            P->SetActorHiddenInGame(true);
            P->GetCharacterMovement()->DisableMovement();
            PlateRow=I;
        }
        Scope(100.*C.Eye,100.*C.Target,C.Zoom);
        Plate(I*Hold+Hold-.21f,C.Key);
        return;
    }
    if(Name.Contains(TEXT("Visit")) || Name.Contains(TEXT("Glass")))
    {
        const bool Mirror=Name.Contains(TEXT("Glass"));
        const bool Full=Name.Contains(TEXT("All"));
        const bool Machine=Name.Contains(TEXT("Debate"));
        const bool Solo=Name.Contains(TEXT("Only"));
        struct FOrder{const TCHAR* Key;int32 Option;};
        static const FOrder Tour[]={
            {TEXT("Mirror"),1},{TEXT("Eight"),0},{TEXT("Lecturer"),0},{TEXT("Mother"),0},
            {TEXT("Ember0"),1},{TEXT("Oracle"),1},{TEXT("Lute"),0},{TEXT("Casket"),1},{TEXT("Register"),2},
            {TEXT("Votive"),0},{TEXT("Mother"),0},{TEXT("Bronze"),1},{TEXT("Poem"),0},
            {TEXT("Copy"),1},{TEXT("Poem"),0},{TEXT("Tea"),0},{TEXT("Reading"),-1},
            {TEXT("Herbs"),0},{TEXT("Porter"),0},{TEXT("Herbs"),0},{TEXT("Glider"),0},
            {TEXT("Willow"),-1},{TEXT("Reading"),-1},{TEXT("Wheel"),0},{TEXT("Tablet"),0},{TEXT("Pines"),0},{TEXT("Pilgrim"),1},
            {TEXT("Glaze"),0},{TEXT("Cups"),0},{TEXT("Carousel"),0}
        };
        const int32 Count=Full?Hall.Sites.Num():(Mirror?1:int32(UE_ARRAY_COUNT(Tour)));
        if(Index>=Count)
        {
            Peak(TEXT("reflections"),Hall.Reflections);Peak(TEXT("selected"),Hall.Clicks);
            Peak(TEXT("guests"),Hall.People.Num());Peak(TEXT("visits"),Hall.Visits);
            Peak(TEXT("incense"),Hall.Incense);Peak(TEXT("lots"),Hall.Portents);Peak(TEXT("secrets"),Hall.Secrets);
            Peak(TEXT("wardrobe"),Hall.Loaded);
            int32 Missing=0;for(const auto& N:Hall.People)if(N.Missing)++Missing;
            Trait(TEXT("missing"),Missing);
            const bool Journeys=Hall.Aid==3 && Hall.Seal==3 && Hall.InkPage==3 && Hall.Petition==3;
            Finish(Hall.Visits>0 && !Missing && (Mirror||Solo||Machine||Full||Journeys) &&
               (!Mirror || (Hall.Reflections>12 && Hall.Costume==2)) && !Traits.FindRef(TEXT("blocked")) &&
               (!Machine || Hall.Tutor.Generated>0),TEXT("Approach, listen, respond, release and resume"));return;
        }
        const auto* S=Full?&Hall.Sites[Index]:Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==Tour[Index].Key;});
        if(!S){Finish(false,TEXT("Undeclared station"));return;}
        if((Solo && !Name.Contains(S->Tag)) || (Machine && S->Tag!=TEXT("Lecturer"))){++Index;return;}
        const FString Title=S->Tag+FString::FromInt(Index);
        auto Stuck=[&](const TCHAR* Why){
            UE_LOG(LogTemp,Display,TEXT("BIAN inaccessible %s %s %s mode=%d at=%s"),*S->Tag,Why,*P->Note,
                  int32(P->Mode),*P->GetActorLocation().ToCompactString());
            Trait(TEXT("blocked"));Trait(*(TEXT("fault_")+S->Tag));++Index;PaceRow=0;
            if(P->Mode!=ERunnerMove::Free)P->EndMove();
        };
        if(!PaceRow)
        {
            Stand(S->Mark-FRotator(0.,S->Face,0.).Vector()*47.,S->Face);
            MarkSeconds=Seconds;PaceRow=1;return;
        }
        const float T=Seconds-MarkSeconds;
        if(PaceRow==1)
        {
            if(T<.67f)return;
            P->Use();
            if(Hall.Current()!=S->Work || !Hall.Sites.IsValidIndex(Hall.Selected) || Hall.Sites[Hall.Selected].Tag!=S->Tag)
            {Stuck(TEXT("unable to enter"));return;}
            PaceRow=2;return;
        }
        if(PaceRow==5)
        {
            if(P->Mode==ERunnerMove::Free){PaceRow=0;++Index;return;}
            if(T>4.)Stuck(TEXT("unable to leave"));return;
        }
        if(P->Mode!=ERunnerMove::Courtyard){Stuck(TEXT("early return"));return;}
        if(Name.Contains(TEXT("Hands")) && Hall.Act>1.16f)
        {
            const auto* Skin=P->GetMesh();
            const auto* Motion=Cast<URiverMotion>(Skin->GetAnimInstance());
            const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
            if(Motion)for(int I:{0,1})
            {
                const auto& M=Motion->Hands[I];
                if(M.Weight<.9999f || !M.bAim || !M.bArc)continue;
                const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
                const auto Hand=Skin->GetSocketTransform(Bone).GetRelativeTransform(Skin->GetComponentTransform());
                const auto Bind=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
                const auto Actual=Hand.TransformPosition(Bind.RotateVector(M.Pad));
                const FVector Expected=M.Target+M.Attitude.RotateVector(M.Pad);
                const auto Error=FVector::Dist(Actual,Expected);
                const FVector In=Hand.TransformVectorNoScale(Bind.RotateVector(-FVector::UpVector));
                const double Dot=In.X*(I?1.:-1.);
                Peak(*(S->Tag+TEXT("_cm")),Error);
                Trait(*(S->Tag+TEXT("_pairs")));
                if(S->Work!=ERiverVisit::Secret && S->Work!=ERiverVisit::Harp &&
                   S->Work!=ERiverVisit::Mirror && S->Work!=ERiverVisit::Spinner)
                {
                    Peak(*(S->Tag+TEXT("_turn")),1.-Dot);
                    if(Dot<.36)Trait(TEXT("wrong_palm"));
                }
                if(S->Work==ERiverVisit::Prayer && Hall.bRed && Hall.Act>=2.22f && Hall.Act<2.27f)
                    Peak(TEXT("silk_target"),FVector::Dist(Skin->GetComponentTransform().TransformPosition(Actual),
                         River::Ritual::Tie));
            }
            if(S->Work==ERiverVisit::Bell && Hall.Striker && Hall.Act>1.475f && Hall.Act<2.44f)
                Peak(TEXT("striker_cm"),Hall.Striker->GetComponentLocation().X+16308.);
        }
        if(PaceRow==2)
        {
            if(Hall.Act<1.47f || (Machine && !Hall.Tutor.Ready()))return;
            if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("Open"));
            int32 Which=Full?(Hall.Choices.Num()?0:-1):Tour[Index].Option;
            if(Solo && S->Work==ERiverVisit::Prayer)Which=1;
            if(Which>=0)
            {
                const int32 Clicked=Hall.Clicks;
                if(Which==2)P->ResponseThree();else if(Which==1)P->ResponseTwo();else P->ResponseOne();
                if(Clicked==Hall.Clicks){Stuck(TEXT("response ignored"));return;}
            }
            PaceRow=3;return;
        }
        if(Machine && !Hall.Tutor.Ready())
        {
            if(Hall.Tutor.FirstAnswer().EndsWith(TEXT("…")))
            {
                Trait(TEXT("stream_ticks"));Plate(0,Title+TEXT("Live"));
            }
            else if(!Hall.Tutor.FirstAnswer().IsEmpty())Plate(0,Title+TEXT("Answer"));
            if(FPlatformTime::Seconds()-Hall.Tutor.Start>140.)Finish(false,TEXT("Tutor response timeout"));
            return;
        }
        if(Name.Contains(TEXT("Hands")))
        {
            if(Hall.Act>1.89f)Plate(0,Title+TEXT("Reach"));
            if(Hall.Act>2.389f)Plate(0,Title+TEXT("Bind"));
            if(Hall.Act>2.872f)Plate(0,Title+TEXT("Rest"));
        }
        if(Hall.Act<2.21f)return;
        if(PaceRow==3)
        {
            if(Machine)
            {
                Peak(TEXT("first_seconds"),Hall.Tutor.FirstSeconds);
                Peak(TEXT("turn_seconds"),FPlatformTime::Seconds()-Hall.Tutor.Start);
                Peak(TEXT("generated"),Hall.Tutor.Generated);
                Peak(TEXT("service_status"),Hall.Tutor.Read().Service);
            }
            if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("Act"));
            PaceRow=4;MarkSeconds=Seconds;return;
        }
        if(Mirror)
        {
            Plate(MarkSeconds+1.f,TEXT("Plum"));
            if(T>1.49f && Hall.Costume==1)P->ResponseThree();
            Plate(MarkSeconds+3.11f,TEXT("Kohl"));
            if(T<3.62f)return;
        }
        if(S->Work==ERiverVisit::Overlook && T<4.14f)return;
        if(T<(Full?.14f:1.29f))return;
        if(!Full)Plate(Seconds-Dt*.1f,Title+TEXT("After"));
        P->Use();PaceRow=5;MarkSeconds=Seconds;
        return;
    }
    if(Name.Contains(TEXT("Paths")))
    {
        static const auto Plans=River::Read(TEXT("Precincts"));
        if(!Plans){Finish(false,TEXT("Missing survey"));return;}
        const auto& Paths=Plans->GetObjectField(TEXT("routes"));
        TArray<FString> Keys;
        Plans->TryGetStringArrayField(TEXT("names"),Keys);
        const bool Selected=Name.Contains(TEXT("Only"));
        if(Selected)Keys.RemoveAll([&](const FString& S){return !Name.Contains(S);});
        if(Index>=2*Keys.Num())
        {
            Finish(Keys.Num()>0 && !Traits.FindRef(TEXT("route_stops")) && P->Resets==StartResets &&
                Traits.FindRef(TEXT("walks"))==Keys.Num()*2,TEXT("Continuous ascent, reverse traversal and interior loops"));
            return;
        }
        const auto Which=Keys[Index/2];
        const auto& Marks=Paths->GetArrayField(Which);
        const bool Reverse=(Index%2)!=0;
        auto At=[&](int32 I){
            const auto& Q=Marks[Reverse?Marks.Num()-1-I:I]->AsArray();
            return 100.*FVector(Q[0]->AsNumber(),Q[1]->AsNumber(),Q[2]->AsNumber());
        };
        auto* Move=P->GetCharacterMovement();
        if(!MarkSeconds)
        {
            const auto A=At(0);
            Stand(A,(At(1)-A).Rotation().Yaw);P->StrideOn();
            MarkSeconds=Seconds;HaltTime=0.f;Last=A;PaceRow=1;
            return;
        }
        const auto Foot=P->GetActorLocation()-FVector(0,0,92.);
        const auto Go=At(PaceRow);
        const auto Gap=Go-Foot;
        if(Name.Contains(TEXT("Follow")) && P->GetController())
        {
            // Let the real spring arm and camera collision handle the eaves
            // while the route runner turns its gaze around each bend.
            const FVector Lead=At(FMath::Min(PaceRow+1,Marks.Num()-1))-Go;
            const float Early=1.f-FMath::SmoothStep(38.f,195.f,float(Gap.Size2D()));
            FVector Heading=(Go-At(PaceRow-1)).GetSafeNormal2D();
            if(!Lead.IsNearlyZero())Heading=FMath::Lerp(Heading,Lead.GetSafeNormal2D(),.57f*Early);
            const double Slope=(Go-At(PaceRow-1)).GetSafeNormal().Z;
            FRotator Target(-9.+FMath::Clamp(Slope*18.,-9.,9.),Heading.Rotation().Yaw,0.);
            P->GetController()->SetControlRotation(FMath::RInterpTo(P->GetController()->GetControlRotation(),Target,Dt,4.7f));
        }
        if(Name.Contains(TEXT("Views")))
        {
            auto Eye=Foot-(At(PaceRow)-At(PaceRow-1)).GetSafeNormal2D()*310.+FVector(0,0,255.);
            Scope(Eye,Foot+FVector(0,0,95.),79.f);
            if(!Reverse && FVector::Dist2D(Foot,At(PaceRow-1))>126. && !Traits.Contains(Which+FString::FromInt(PaceRow)))
            {
                Plate(Seconds-Dt*.32f,Which+FString::FromInt(PaceRow));
                Trait(*(Which+FString::FromInt(PaceRow)));
            }
        }
        if(FVector::Dist2D(Foot,Last)>11.){HaltTime=0;Last=Foot;}
        else HaltTime+=Dt;
        if(HaltTime>1.53f || Seconds-MarkSeconds>93.f || (Gap.Size2D()<37. && FMath::Abs(Gap.Z)>126.))
        {
            UE_LOG(LogTemp,Display,TEXT("BIAN route blocked %s %d leg %d foot %s goal %s"),
                *Which,int(Reverse),PaceRow,*Foot.ToCompactString(),*Go.ToCompactString());
            Trait(TEXT("route_stops"));
            Trait(*(TEXT("stop_")+Which+FString::FromInt(Index)));
            P->StrideOff();
            ++Index;MarkSeconds=0.;return;
        }
        if(Gap.Size2D()<18.5 && FMath::Abs(Gap.Z)<31.)
        {
            // Feather the throttle before the next landing. Movement remains
            // player-driven including all corner turns and descent.
            Trait(TEXT("waypoints"));Trait(TEXT("route_metres"),.01*FVector::Dist(At(PaceRow-1),Go));
            if(++PaceRow>=Marks.Num())
            {
                MarkSeconds=0.f;++Index;Trait(TEXT("walks"));P->StrideOff();
                return;
            }
        }
        const FVector Delta=At(PaceRow)-Foot;
        Peak(TEXT("elevation_m"),Foot.Z*.01);
        const double Strength=FMath::Clamp(Delta.Size2D()/173.,.258,1.);
        const FVector Aim=(Delta-Move->Velocity*.105).GetSafeNormal2D();
        P->AddMovementInput(Aim,Strength);
        return;
    }
    if(Name.Contains(TEXT("Tutor")))
    {
        auto& T=Hall.Tutor;
        if(!T.IsOpen()){T.Enter();return;}
        const bool Published=Name.Contains(TEXT("Published"));
        const bool Machine=Name.Contains(TEXT("Live"));
        const int32 Limit=Machine?(Name.Contains(TEXT("Long"))?12:2):12;
        if(!T.Ready())
        {
            if(!T.FirstAnswer().IsEmpty())Trait(TEXT("preview_ticks"));
            if(T.FirstAnswer().EndsWith(TEXT("…")))Trait(TEXT("stream_ticks"));
            if(FPlatformTime::Seconds()-T.Start>150.)Finish(false,TEXT("Unresponsive tutor"));
            return;
        }
        auto& R=T.Read();
        if(T.Turns)
        {
            Peak(TEXT("turn_seconds"),FPlatformTime::Seconds()-T.Start);
            Peak(TEXT("first_seconds"),T.FirstSeconds);
        }
        if(R.Choices.Num()!=3 || R.Choices[0]==R.Choices[1] || R.Choices[0]==R.Choices[2] ||
           R.Choices[1]==R.Choices[2] || T.Kept()!=FMath::Min(T.Turns,10))
        {
            Finish(false,TEXT("Turn count or distinct choices"));return;
        }
        Peak(TEXT("kept"),T.Kept());Peak(TEXT("generated"),T.Generated);
        Peak(TEXT("service_status"),R.Service);Peak(TEXT("turns"),T.Turns);
        if(Published && T.Turns)UE_LOG(LogTemp,Display,TEXT("BIAN fictional exam %s %s / %s / %s / %s"),
            *R.Voice,*R.Answer,*R.Choices[0],*R.Choices[1],*R.Choices[2]);
        if(T.Turns>=Limit)
        {
            T.Leave();
            Finish(!Machine || T.Generated==Limit,TEXT("A bounded conversation with three replies per step"));return;
        }
        // Use separate sessions for all three opening problems. Keep
        // cycling slots so later checks cover the full input path.
        const int32 Opening=Name.Contains(TEXT("OldBridge"))?1:Name.Contains(TEXT("Fate"))?2:0;
        const int32 Choice=(T.Turns*2+Opening)%3;
        if(!T.Select(Choice) || T.Select(0))Finish(false,TEXT("Input accepted twice"));
        return;
    }
    Finish(false,TEXT("Unknown courtyard visit"));
}
