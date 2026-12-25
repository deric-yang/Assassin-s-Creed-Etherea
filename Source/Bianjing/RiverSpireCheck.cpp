#include "RiverProbe.h"
#include "RiverMode.h"
#include "RiverVotive.h"
#include "ProceduralMeshComponent.h"
#include "RiverSpire.h"
#include "RiverAtlas.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"

// Start in the lane. There is no relocation between the foot of the steps,
// the gallery circuit, and the return to the lane. This exercises the same
// capsule, camera and ground motion as the player on every landing.
void ARiverProbe::SpireShow(float Dt)
{
    using namespace River;
    if(Name.Contains(TEXT("Pendants")))
    {
        const bool Close=Name.Contains(TEXT("Motifs"));
        const bool Glide=Name.Contains(TEXT("Glide"));
        const double Hold=Glide?5.5:2.38;
        const int32 Gallery=int32(Seconds/Hold);
        if(Gallery>=(Close?4:20))
        {
            Finish(Traits.FindRef(TEXT("spindles"))==(Close?4:20) &&
                Traits.FindRef(TEXT("widest"))<121. && Traits.FindRef(TEXT("max_flight"))<235. &&
                Traits.FindRef(TEXT("anchor_radius"))<20.01 && Traits.FindRef(TEXT("anchor_height"))<=316.001 &&
                Traits.FindRef(TEXT("turning"))>.01 && Traits.FindRef(TEXT("lit_parts"))==(Close?4:20),
                TEXT("Four suspended mobiles and five working lantern frames in each tower"));
            return;
        }
        const int32 I=Close?Gallery:Gallery/5,J=Close?3:Gallery%5;
        const int32 Slot=I*5+J;
        const auto& C=Courts[I];
        auto* Keeper=P->Votive.Get();
        const double High=968.+J*520.;
        if(PlateRow!=Slot)
        {
            Stand(C.World(-268.,0.,High-115.),C.Yaw);
            P->SetActorHiddenInGame(true);
            P->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
            PlateRow=Slot;
        }
        const double Time=Seconds-Hold*Gallery;
        const double Slide=Glide?FMath::SmoothStep(.124,Hold,Time)*2.-1.:0.;
        const FVector Lens=C.World(-273.+29.*Slide,7.+Slide*91.,High+63.-Slide*23.);
        Scope(Lens,C.World(0.,0.,High),Close?55.f:81.f);
        if(Time<.32)return;
        UProceduralMeshComponent* Part=Keeper && Keeper->Shafts.IsValidIndex(Slot)?Keeper->Shafts[Slot].Get():nullptr;
        if(!Part || !Part->IsVisible() || !Part->GetMaterial(0) ||
            Part->GetMaterial(0)->GetFName()!="M_RisingLantern" ||
            FVector::Distance(Part->GetComponentLocation(),C.World(0.,0.,High))>.02)
        {Finish(false,TEXT("Missing lanterns"));return;}
        const auto Key=FString::Printf(TEXT("Shaft%d%d"),I,J);
        if(!Traits.Contains(Key))
        {
            const auto* Section=Part->GetProcMeshSection(0);
            if(!Section || Section->ProcVertexBuffer.Num()<1490){Finish(false,TEXT("Unstrung frame"));return;}
            int32 Bright=0;
            for(auto& V:Section->ProcVertexBuffer)
            {
                if(V.Position.ContainsNaN() || V.Normal.ContainsNaN())
                    {Finish(false,TEXT("Nonfinite ornament"));return;}
                if(V.UV0.X<0.)++Bright;
                Peak(TEXT("widest"),V.Position.Size2D());
                // Only the vertical line, bearing and ceiling mount may
                // pass beyond a tier. Measure their radius separately.
                if(FMath::Abs(V.Position.Z)>251.)
                {
                    Peak(TEXT("anchor_radius"),V.Position.Size2D());
                    Peak(TEXT("anchor_height"),FMath::Abs(V.Position.Z));
                }
                else if(V.Position.Size2D()>20.01)
                    Peak(TEXT("max_flight"),FMath::Abs(V.Position.Z));
            }
            if(Bright>15 && Keeper->Arbors[Slot].Glow>.22)Trait(TEXT("lit_parts"));
            Trait(TEXT("spindles"));Trait(TEXT("facets"),Section->ProcIndexBuffer.Num()/3);
            Trait(*Key,Keeper->Arbors[Slot].Angle+3.);
        }
        Peak(TEXT("turning"),FMath::Abs(Keeper->Arbors[Slot].Angle+3.-Traits.FindRef(Key)));
        auto Photo=[&](double Start,const FString& Label)
        {
            if(Time>=Start && !WetTaken.Contains(Label)){Snap(Label);WetTaken.Add(Label);}
        };
        Photo(1.86,Key);
        if(Glide){Photo(1.21,Key+TEXT("In"));Photo(4.86,Key+TEXT("Out"));}
        return;
    }
    if(Name.Contains(TEXT("Silk")))
    {
        auto* Ties=P->Votive.Get();
        if(!Ties){Finish(false,TEXT("Missing wind bells"));return;}
        const auto& C=Courts[TestCount];
        const int N=TestCount;
        const float Time=MarkSeconds+=Dt;
        auto Once=[&](float T){return Time>=T && Time-Dt<T;};
        if(Time<=Dt)
        {
            constexpr double Alternate[]={19.,84.,-135.,177.};
            Stand(C.World(502.,54.,GalleryZ),C.Yaw+(Name.Contains(TEXT("Oblique"))?Alternate[N]:-28.));
            if(!GUsingNullRHI)UE_LOG(LogTemp,Display,TEXT("BIAN entering terrace %d"),N);
        }
        const bool Escape=N==0;
        if(Escape && (Once(.46f) || Once(2.56f)))P->Use();
        if(Once(Escape?3.47f:.65f))
        {
            if(P->Mode!=ERunnerMove::Free || Ties->Has(N) || Ties->Prompt().IsEmpty())
            {Finish(false,TEXT("Ribbon interruption not cleared"));return;}
            P->Use();
        }
        const double T=Time-(Escape?3.47:.65);
        if(const auto* PC=Cast<APlayerController>(P->Controller);PC && PC->PlayerCameraManager)
        {
            const auto& Live=PC->PlayerCameraManager->GetCameraCacheView();
            const auto Ahead=Live.Rotation.Vector();
            if(T>-.16 && T<30.11)
            {
                const auto& Eye=Live.Location;
                const auto& Dir=Live.Rotation;
                if(WindowCSV.IsEmpty())WindowCSV=TEXT("index,clock,fov,pitch,yaw,roll,x,y,z,active\n");
                WindowCSV+=FString::Printf(TEXT("%d,%.6f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%d\n"),
                    N,T,double(Live.FOV),Dir.Pitch,Dir.Yaw,Dir.Roll,Eye.X*.01,Eye.Y*.01,Eye.Z*.01,
                    int32(P->Mode==ERunnerMove::Votive));
            }
            if(T>.11 && Dt>0.)
            {
                const double Angular=FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Ahead.Dot(PrevShoe),-1.,1.)))/Dt;
                const double Speed=(Live.Location-Last).Length()/Dt;
                Peak(TEXT("camera_degrees_per_sec"),Angular);
                Peak(TEXT("camera_cm_per_sec"),Speed);
                if((T>5.24 && T<16.82) || (T>19.71 && T<30.08))
                {
                    Peak(TEXT("panorama_degrees_per_sec"),Angular);
                    Peak(TEXT("panorama_cm_per_sec"),Speed);
                    if(Angular>43. || Speed>406.)Trait(TEXT("panorama_sharp"));
                }
            }
            Last=Live.Location;PrevShoe=Ahead;
        }
        constexpr double Frames[]={-.02,.54,1.59,1.91,2.16,2.44,2.71,2.94,3.16,3.38,3.82,4.22,4.56,5.21,5.72,6.21,6.86,7.32,8.,8.71,9.95,11.17,13.2,14.6,15.6,16.15,18.3,24.2,28.3,29.3};
        for(int L=0;L<UE_ARRAY_COUNT(Frames);L++)
            if(T>=Frames[L] && !GUsingNullRHI && (!Name.Contains(TEXT("Sparse")) || ((N==0 || N==3) && L>=14 && L<24)))Plate(0,FString::Printf(TEXT("Silk%d%02d"),N,L));
        // The approach starts at the last occupied point. An interrupted
        // approach can change its length. Measure from the bell, and test
        // all five levels throughout this first wave, including before it.
        if(T<6.61)
        {
            const bool Live=Ties->Has(N);
            const double Since=Ties->Age-Ties->Stream[N].Strike;
            for(int J=0;J<5;++J)
            {
                const auto& Lamp=Ties->Arbors[N*5+J];
                const double Wait=.24*(4-J);
                if(((!Live || Since<Wait-.001) && Lamp.Lit>0.) ||
                   (Live && Since>Wait+.43 && Lamp.Lit<.999) ||
                   (J<4 && Lamp.Lit>Ties->Arbors[N*5+J+1].Lit+.0001))
                {Finish(false,FString::Printf(TEXT("Lamp %d in %d at %.3f from chime, lit %.4f"),J,N,Since,Lamp.Lit));return;}
            }
            Trait(TEXT("wave_samples"));
            if(Live && Since>.47 && Since<.73 && Traits.FindRef(TEXT("upper_light"))==N)
            {
                if(Ties->Arbors[N*5+4].Lit<.91 || Ties->Arbors[N*5].Lit>0.)
                {Finish(false,TEXT("Light in the wrong order"));return;}
                Peak(TEXT("ring_after_sec"),T);
                Trait(TEXT("upper_light"));
            }
        }
        if(Once(Escape?10.09:7.27))
        {
            for(int J=0;J<5;++J)
            {
                const int L=N*5+J;
                if(!Ties->Shafts.IsValidIndex(L) || !Ties->Shafts[L] || Ties->Arbors[L].Lit<.999 ||
                   Ties->Arbors[L].Glow<.79f)
                {Finish(false,TEXT("Unlit landing after chime"));return;}
                Trait(TEXT("lit_landings"));
            }
        }
        if(Once(Escape?20.38:17.56))
        {
            if(!Ties->Has(N) || Ties->Prompt().IsEmpty() || P->Mode!=ERunnerMove::Free ||
                Ties->Tied!=N+1 || Ties->Seen!=N*2+1)
            {Finish(false,TEXT("Tie or prompt missing"));return;}
            if(!P->bMap){Finish(false,TEXT("Bell did not open chart"));return;}
            P->Leave();
            P->Use();
        }
        if(T>=30.11)
        {
            if(P->bMap || P->Mode!=ERunnerMove::Free || !Ties->Has(N) || Ties->Seen!=N*2+2 || Ties->Grip!=0.f)
            {Finish(false,TEXT("Bell revisit failed"));return;}
            if(!N)Trait(TEXT("interruptions"));
            ++TestCount;MarkSeconds=0;
            if(TestCount>=UE_ARRAY_COUNT(Courts))
            {
                Peak(TEXT("finger_error_cm"),Ties->MaxGap);
                Peak(TEXT("pinches"),Ties->GripSamples);
                Peak(TEXT("bell_clips"),Ties->Voices);
                Peak(TEXT("tail"),Ties->MotionSpan);
                Peak(TEXT("extension"),Ties->Extension);
                Finish(Ties->GripSamples>100 && Ties->Tied==4 && Ties->MotionSpan>3. &&
                    Ties->MaxGap<1.2 && Ties->Extension<1.06 && Ties->Voices==8 && P->Blocked==0 &&
                    Traits.FindRef(TEXT("upper_light"))==4 && Traits.FindRef(TEXT("lit_landings"))==20,
                    TEXT("Tie four streamers, revisit four balconies, leave once mid-knot"));
            }
        }
        return;
    }
    const int32 Only=Name.Contains(TEXT("Moon"))?0:(Name.Contains(TEXT("Reed"))?1:
        (Name.Contains(TEXT("Cloud"))?2:(Name.Contains(TEXT("Pinnacle"))?3:INDEX_NONE)));
    if(Frame==1)TestCount=FMath::Max(0,Only);
    const auto& Court=Courts[TestCount];
    TArray<FVector,TInlineAllocator<88>> Points;
    auto Add=[&](double X,double Y,double Z=0.){Points.Emplace(X,Y,Z);};
    const double Offset=Court.Offset;
    // a second fixture starts on Tea Road and follows the very same
    // polyline as the atlas. No teleport is allowed along the way.
    const bool bJourney=Name.Contains(TEXT("Journey"));
    if(bJourney)
    {
        const auto Entry=FAtlasEntry::Find(*P,SutraPage+TestCount);
        if(Entry.Trail.Num()<4 || !Entry.Trail[0].Equals({-31.,-1.5},.001))
        {Finish(false,TEXT("Missing route from home"));return;}
        if(!Entry.Heights.IsEmpty() && Entry.Heights.Num()!=Entry.Trail.Num())
        {Finish(false,TEXT("Mountain route is missing heights"));return;}
        for(int I=0;I<Entry.Trail.Num()-2;I++)
        {
            const double Z=Entry.Heights.IsEmpty()?0.:Entry.Heights[I];
            Points.Add(Court.Local(FVector(Entry.Trail[I],Z)*100.));
        }
    }
    else if(TestCount==3)
    {
        // Start on the sutra library terrace and use the timber bridge.
        Add(3140.,0.,-610.);
        Add(2700.,0.,-610.);
        Add(Court.Length,Offset);
    }
    else
    {
        Add(Court.Length+1510.,Offset);
        Add(Court.Length,Offset);
    }
    const int32 Gate=Points.Num()-1;
    Add(1695.,0.);
    Add(845.,0.,268.);
    Add(495.,0.,268.);
    Add(353.,-257.,268.);
    const int32 Start=Points.Num();
    for(int I=0;I<=24;++I)
        Points.Add(FRotator(0,-90.*I,0).RotateVector(FVector(-268.,-268.,268.+I*130.)));
    const int32 Crown=Points.Num()-1;
    Add(-422.,-257.,GalleryZ);
    Add(-485.,-120.,GalleryZ);
    Add(-485.,145.,GalleryZ);
    Add(-171.,468.,GalleryZ);
    Add(164.,468.,GalleryZ);
    Add(479.,158.,GalleryZ);
    Add(502.,0.,GalleryZ);
    const int32 View=Points.Num()-1;
    for(int I=View-1;I>=0;--I)Points.Add(Points[I]+FVector::ZeroVector);
    auto World=[&](FVector A){return Court.World(A.X,A.Y,A.Z);};
    if(!VistaFrame)
    {
        Stand(World(Points[0]),(World(Points[1])-World(Points[0])).Rotation().Yaw);
        ++VistaFrame;
        MarkSeconds=0;
        P->StrideOff();
        P->StrollOff();
        UE_LOG(LogTemp,Display,TEXT("BIAN court %d starting from ward street"),TestCount);
    }
    MarkSeconds+=Dt;
    const int32 K=VistaFrame;
    const bool Up=K<=View;
    const int32 Phase=Up?K:2*View-K;
    const FVector At=P->GetActorLocation()-FVector(0,0,92.15);
    const FVector Here=Court.Local(At);
    const FVector Aim=World(Points[K])-At;
    const double Rem=Aim.Size2D();
    auto* C=P->GetCharacterMovement();
    const bool Land=C->IsMovingOnGround();
    const bool Climbing=Phase>=Start && Phase<=Crown;
    const bool InTower=Here.Size2D()<700. && Here.Z>224.;
    const FVector Dir=Aim.GetSafeNormal2D();
    const double Lens=FVector::Distance(P->Lens->GetComponentLocation(),At+FVector(0.,0.,145.));
    if(InTower)
    {
        if(!Land)Trait(TEXT("air"),Dt);
        if(Lens<82.)Trait(TEXT("close"),Dt);
        if(Lens<48.)Trait(TEXT("tight"),Dt);
        Trait(TEXT("indoors"),Dt);
    }
    Peak(TEXT("gallery_height_cm"),Here.Z);
    Peak(TEXT("height_above_street_cm"),At.Z);
    auto Picture=[&](int I)
    {
        if(GUsingNullRHI)return;
        Plate(0,FString::Printf(TEXT("Tower%d%02d"),TestCount,I));
    };
    if(MarkSeconds>.46 && MarkSeconds<.55 && K==1)Picture(0);
    if(Up && Phase==Gate+1 && Rem<498.)Picture(1);
    if(Up && Phase==Gate+2 && Rem<373.)Picture(2);
    if(Up && Phase==Gate+3 && Rem<101.)Picture(3);
    if(Climbing && Rem<306. && Rem>220.)
    {
        if(Up && Phase-Start<6)Picture(4+Phase-Start);
        if(Up && Phase==Crown-4)Picture(10);
        if(Up && Phase==Crown)Picture(11);
        if(!Up && Phase==Crown-1)Picture(15);
        if(!Up && Phase==Start+4)Picture(16);
    }
    if(Up && Phase==Crown+3 && Rem<166.)Picture(12);
    if(Up && Phase==View-1 && Rem<166.)Picture(13);
    if(!Up && Phase==Gate+2 && Rem<100.)Picture(17);
    if(MarkSeconds>FMath::Max(5.,(Points[K]-Points[K-1]).Size2D()/205.+2.5) || At.Z<-68.)
    {
        Picture(99);
        UE_LOG(LogTemp,Error,TEXT("BIAN court %d blocked on %d/%d at %s toward %s"),TestCount,K,
               Points.Num(),*Here.ToString(),*Points[K].ToString());
        Finish(false,TEXT("Court or winding stair obstructed"));return;
    }
    if(K==1 && MarkSeconds<.611)return;
    auto* PC=P->GetController();
    const bool Pause=K==View && Rem<45.;
    const float Pitch=Pause?-16.f:(Climbing?(Up?-9.f:-23.f):-13.f);
    const double Yaw=Pause?Court.Yaw:Dir.Rotation().Yaw;
    const auto Want=FRotator(Pitch,Yaw,0.);
    PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Want,Dt,9.5f));
    if(Pause)
    {
        HaltTime+=Dt;
        if(HaltTime>1.21)Picture(14);
        if(HaltTime<1.51)return;
    }
    const bool Sprint=Phase<=Gate+1 && Rem>198.;
    if(Sprint)P->StrideOn();else P->StrideOff();
    const double Tolerance=Pause?45.:(Climbing?34.:49.);
    if(Rem<Tolerance && FMath::Abs(Aim.Z)<21. && Land)
    {
        if(Climbing)
        {
            Trait(Up?TEXT("up"):TEXT("down"));
            Peak(TEXT("error"),FMath::Abs(Aim.Z));
        }
        if(K==Crown || K==View || K==Points.Num()-1)
            UE_LOG(LogTemp,Display,TEXT("BIAN court %d waypoint %d at %s t=%.2f"),TestCount,K,*Here.ToString(),Seconds);
        if(K==View)Trait(TEXT("viewpoints"));
        if(bJourney && Phase<=Gate)Trait(TEXT("street_visits"));
        MarkSeconds=0;
        ++VistaFrame;
        if(VistaFrame==Points.Num())
        {
            Trait(TEXT("roundtrips"));
            HaltTime=0;
            VistaFrame=0;
            if(++TestCount==UE_ARRAY_COUNT(Courts) || Only!=INDEX_NONE)
            {
                const int N=Only==INDEX_NONE?UE_ARRAY_COUNT(Courts):1;
                Finish(Traits.FindRef(TEXT("up"))==N*25. && Traits.FindRef(TEXT("down"))==N*25. &&
                    Traits.FindRef(TEXT("viewpoints"))==N && Traits.FindRef(TEXT("roundtrips"))==N &&
                    Traits.FindRef(TEXT("gallery_height_cm"))>=GalleryZ-3.,TEXT("From ward to seventh storey and back on foot"));
            }
        }
        return;
    }
    if(Rem>6.)P->AddMovementInput(Dir,1.f,true);
}
