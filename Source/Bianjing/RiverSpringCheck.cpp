#include "RiverProbe.h"
#include "RiverAssets.h"
#include "RiverMode.h"
#include "RiverEaves.h"
#include "RiverMotion.h"
#include "RiverSound.h"
#include "Components/SkeletalMeshComponent.h"
#include "ProceduralMeshComponent.h"

// Approach the four yards from the public path. Apart from placing the
// observer on arrival, use only the regular game inputs. Measure the final
// skeleton against the moving world props, not just the requested IK pose.
void ARiverProbe::SpringShow(float Dt)
{
    using Stop=FRiverSpring;
    auto& Hall=*P->Eaves;
    auto& H=Hall.Spring;
    const bool Early=Name.Contains(TEXT("Abort"));
    const bool Close=Name.Contains(TEXT("Close"));
    const bool Spoken=FParse::Param(FCommandLine::Get(),TEXT("RecitalTest"));
    if(Spoken && Hall.Recital.Last.StartsWith(TEXT("D1")))
    {
        const auto& Line=Hall.Recital.Last;
        if(!Lessons.Contains(Line) && Hall.Recital.Reading(Line))
        {
            Lessons.Add(Line);
            Trait(TEXT("voices"));
        }
    }
    // An early visit may end without equipment or midway through an action.
    // Returning must still initialise each activity, without a ghost prop.
    const int Sites[]={Stop::Kite,Stop::Reel,Stop::Reel,Stop::Pipes,Stop::Pipes,
                        Stop::Pitch,Stop::Pitch,Stop::Kite,Stop::Kite};
    static const TCHAR* StopNames[]={TEXT("Silkworm"),TEXT("Bamboo"),TEXT("Pitchpot"),TEXT("SpringKite")};
    static const TCHAR* Lanes[]={TEXT("Mulberry"),TEXT("EchoRoad"),TEXT("GrassMarket"),TEXT("Larks")};
    static const TCHAR* Yards[]={TEXT("Spindles"),TEXT("Bellshed"),TEXT("Pitcher"),TEXT("Swallow")};
    auto Fail=[&](const TCHAR* Why){
        UE_LOG(LogTemp,Display,TEXT("BIAN outing index %d stage %d input %d at %.3f, %s"),
            Index,RouteStep,RouteAction,Hall.Act,Why);
        Finish(false,Why);
    };
    if(!Index && !RouteStep)
    {
        const auto Plans=River::Read(TEXT("Precincts"));
        if(!Plans){Fail(TEXT("Missing plan"));return;}
        const auto& Paths=Plans->GetObjectField(TEXT("routes"));
        for(int I=0;I<Stop::Count;++I)
        {
            for(const TCHAR* Key:{Lanes[I],Yards[I]})
            {
                const auto& Marks=Paths->GetArrayField(Key);
                const auto& Mark=Marks[Key==Lanes[I]?Marks.Num()-1:2]->AsArray();
                const FVector Here(Mark[0]->AsNumber(),Mark[1]->AsNumber(),Mark[2]->AsNumber());
                const double Error=FVector::Dist(H.Frames[I].GetLocation(),100.*Here);
                if(Error>.21){Fail(TEXT("Station off the path"));return;}
                Trait(TEXT("yard_marks"));
            }
        }
    }
    if(Index>=UE_ARRAY_COUNT(Sites))
    {
        Peak(TEXT("visits"),Hall.Visits);Peak(TEXT("silk"),H.Turns);Peak(TEXT("slips"),H.Slips);
        Peak(TEXT("tunes"),H.Tunes);Peak(TEXT("attempts"),H.Calls);Peak(TEXT("shots"),H.Shots);
        Peak(TEXT("hits"),H.Hits);Peak(TEXT("high"),H.Height);Peak(TEXT("drops"),H.Drops);
        Peak(TEXT("trimmings"),H.Given);
        for(bool Took:H.Won)if(Took)Trait(TEXT("stamps"));
        const bool Complete=Traits.FindRef(TEXT("yard_marks"))==8 && Traits.FindRef(TEXT("stamps"))==4 && H.Given==7 && H.Drops==(Close?0:1) &&
            H.Hits==1 && H.Shots==(Close?1:Early?3:2) && H.Tunes==3 && H.Slips==(Close?0:1) &&
            H.Calls==(Close?3:Early?5:4) && H.Height==3 && H.Turns==(Early?4:3) && Hall.Visits==(Early?9:4);
        const bool Body=Traits.FindRef(TEXT("yard_grips"))>250 && !Traits.FindRef(TEXT("wrong_palm")) &&
            Traits.FindRef(TEXT("yard_grip_cm"))<1.5 && Traits.FindRef(TEXT("pad_cm"))<1.5;
        const bool Apparatus=Traits.FindRef(TEXT("max_height"))>1470. && Traits.FindRef(TEXT("sag_error"))<.018 &&
            !Traits.FindRef(TEXT("buried")) && Traits.FindRef(TEXT("inflated"))>37 &&
            Traits.FindRef(TEXT("contacts"))>12;
        bool Framed=!Traits.FindRef(TEXT("behind_camera"));
        for(const auto* Shape:{TEXT("swallow"),TEXT("wing"),TEXT("shaft"),TEXT("tip"),TEXT("indicator"),TEXT("carry")})
            Framed &= Traits.FindRef(FString(Shape)+TEXT("_framed"))>3 && !Traits.FindRef(FString(Shape)+TEXT("_outside"));
        if(Spoken && (Lessons.Num()!=(Early?9:8) || Hall.Recital.Missing))
        {Fail(TEXT("An outdoor host lost a spoken introduction or reward"));return;}
        Finish(Complete && Body && Apparatus && Framed && !P->Blocked && StartResets==P->Resets,
            TEXT("Reel, draw the birds, throw, raise a swallow and leave everything in place"));
        return;
    }
    const bool Abort=Index==0 || (Index&1);
    if(!Early && Abort){++Index;return;}
    const int Kind=Sites[Index];
    const auto* Spot=Hall.Sites.FindByPredicate([&](const FMeeting& M){return M.Tag==StopNames[Kind];});
    if(!Spot){Fail(TEXT("Missing station"));return;}
    if(!RouteStep)
    {
        Stand(Spot->Mark-FRotator(0.,Spot->Face,0.).Vector()*53.,Spot->Face);
        MarkSeconds=Seconds;RouteStep=1;RouteAction=0;PlateRow=0;return;
    }
    const double T=Seconds-MarkSeconds;
    if(T>31.){Fail(TEXT("No response"));return;}
    if(RouteStep==1)
    {
        if(T<.59)return;
        P->Use();
        if(Hall.Current()!=ERiverVisit::Outing || H.Kind!=Kind ||
            H.Turn || H.Answers || H.Course || H.bDraw || H.bHold || H.bSpent ||
            (Kind==Stop::Kite && H.Given!=(Index==0?0:7)))
        {Fail(TEXT("Station failed to initialise"));return;}
        RouteStep=2;MarkSeconds=Seconds;bShotLastFrame=false;return;
    }
    if(RouteStep==3)
    {
        if(P->Mode==ERunnerMove::Free)
        {
            if(H.Kind!=INDEX_NONE || H.Roll->IsVisible() || H.Wire->IsVisible() || H.Sail->IsVisible() ||
                H.Shaft->IsVisible() || H.Target->IsVisible() || H.Braid->IsVisible() ||
                H.Threads->IsVisible() || H.Bird[1]->IsVisible()!=H.Won[Stop::Pipes])
            {Fail(TEXT("Apparatus left in use"));return;}
            if(H.Won[Kind]==Abort){Fail(TEXT("Incorrect reward"));return;}
            ++Index;RouteStep=0;
        }
        else if(T>5.1)Fail(TEXT("Unable to leave yard"));
        else if(!Abort && Kind==Stop::Kite)
        {
            if(auto* View=Cast<APlayerController>(P->GetController()))
            {
                FVector Point;FRotator Angles;View->GetPlayerViewPoint(Point,Angles);
                const auto Direction=Angles.Vector();
                if(T>Dt*1.25)
                {
                    const double Rate=FMath::RadiansToDegrees(FMath::Acos(
                        FMath::Clamp(LastBoot[2].Dot(Direction),-1.,1.)))/Dt;
                    if(Rate>Traits.FindRef(TEXT("return_peak")))Traits.Add(TEXT("return_peak_time"),T);
                    Peak(TEXT("return_peak"),Rate);
                    Peak(TEXT("return_cm_s"),FVector::Dist(LastBoot[3],Point)/Dt);
                }
                LastBoot[2]=Direction;LastBoot[3]=Point;
            }
            if(T>.94)Plate(0,TEXT("Furl"));
            if(T>1.67)Plate(0,TEXT("Swoop"));
            if(T>2.36)Plate(0,TEXT("Return"));
            if(T>3.05)Plate(0,TEXT("ComeHome"));
            if(T>3.63)Plate(0,TEXT("Ground"));
        }
        return;
    }
    if(Hall.Current()!=ERiverVisit::Outing || P->Mode!=ERunnerMove::Courtyard)
    {Fail(TEXT("Unexpected exit"));return;}
    const float Now=Hall.Act,A=Now-H.Action;
    const FString Label=Spot->Tag+FString::FromInt(Index);
    if(Now>1.26f)Plate(0,Label+TEXT("Start"));
    if(Now>1.18f)
    {
        const auto* Skin=P->GetMesh();
        const auto* M=Cast<URiverMotion>(Skin->GetAnimInstance());
        const auto& Ref=Skin->GetSkeletalMeshAsset()->GetRefSkeleton();
        for(int I:{0,1})
        {
            if(!M || M->Hands[I].Weight<.9999f)continue;
            const auto& Aim=M->Hands[I];
            const FName Bone=I?TEXT("hand_r"):TEXT("hand_l");
            const auto Palm=Skin->GetSocketTransform(Bone,RTS_Component);
            const auto Inv=Ref.GetBoneAbsoluteTransform(Skin->GetBoneIndex(Bone)).GetRotation().Inverse();
            const FVector In=Palm.TransformVectorNoScale(Inv.RotateVector(-FVector::UpVector));
            const FVector Pad=Palm.TransformPosition(Inv.RotateVector(Aim.Pad));
            const FVector Actual=Skin->GetComponentTransform().TransformPosition(Pad);
            const FVector Expected=H.Frames[Kind].TransformPosition(H.Palm(I,Now));
            const double Miss=FVector::Dist(Actual,Expected);
            if(!FMath::IsFinite(Miss)){Fail(TEXT("Invalid skeleton"));return;}
            const double Toward=Kind==Stop::Kite?-In.Z:In.X*(I?1.:-1.);
            if(Toward<.36)Trait(TEXT("wrong_palm"));
            Peak(*(Spot->Tag+FString::FromInt(I)+TEXT("_turn")),1.-Toward);
            if(Kind==Stop::Kite || (Kind==Stop::Reel && I) || (Kind==Stop::Pipes && !I))
            {
                const FVector Along=Palm.TransformVectorNoScale(Inv.RotateVector(FVector::RightVector));
                const double Axis=Kind==Stop::Kite?Along.X*(I?1.:-1.):Along.Z;
                Peak(*(Spot->Tag+FString::FromInt(I)+TEXT("_axis")),FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Axis,-1.,1.))));
            }
            Peak(TEXT("pad_cm"),Miss);
            Peak(*(Spot->Tag+TEXT("_cm")),Miss);Trait(*(Spot->Tag+TEXT("_pairs")));
            FVector Grip;
            if(Kind==Stop::Reel && I)Grip=H.Spindle->GetComponentTransform().TransformPosition({0.,0.,9.13});
            else if(Kind==Stop::Pipes && !I)Grip=H.Fan->GetComponentLocation();
            else if(Kind==Stop::Pipes && I && A>.23 && A<.78)
            {
                Grip=H.Plugs[H.Tone]->GetComponentLocation()+FVector::UpVector*1.74;
                Trait(TEXT("contacts"));
            }
            else if(Kind==Stop::Pitch && I && (!H.bDraw || A<.408))
                Grip=H.Shaft->GetComponentTransform().TransformPosition({-28.87,0.,0.});
            else if(Kind==Stop::Kite)
                Grip=H.Roll->GetComponentTransform().TransformPosition(I?FVector(0.,16.,6.83):FVector(0.,-15.,0.));
            else continue;
            Peak(TEXT("yard_grip_cm"),FVector::Distance(Grip,Actual));
            Peak(*(Label+TEXT("_handle")),FVector::Distance(Grip,Actual));
            Trait(TEXT("yard_grips"));
        }
    }
    if(Now>1.18f && (Kind==Stop::Kite || Kind==Stop::Pitch))
    {
        FVector From,To;
        float Fov=0.f;
        H.Camera(Hall,From,To,Fov);
        const FQuat View=(To-From).Rotation().Quaternion();
        if(Now>1.21f && bShotLastFrame)
        {
            const double Speed=FVector::Distance(LastBoot[0],From)/Dt;
            Peak(*(Spot->Tag+TEXT("_eye_cm_s")),Speed);
            const double Turn=FMath::Acos(FMath::Clamp(LastBoot[1].Dot(View.GetForwardVector()),-1.,1.));
            Peak(*(Spot->Tag+TEXT("_eye_deg_s")),FMath::RadiansToDegrees(Turn)/Dt);
        }
        LastBoot[0]=From;LastBoot[1]=View.GetForwardVector();
        bShotLastFrame=true;
        auto Point=[&](FVector World,const FString& Key){
            FVector Local=View.UnrotateVector(World-From);
            const double Width=2.*Local.X*FMath::Tan(FMath::DegreesToRadians(Fov*.5));
            if(Width<1.){Trait(TEXT("behind_camera"));return;}
            const double U=.5+Local.Y/Width,V=.5-(16./9.)*Local.Z/Width;
            Peak(*(Key+TEXT("_right")),U);
            Peak(*(Key+TEXT("_left")),1.-U);
            Peak(*(Key+TEXT("_up")),1.-V);
            Peak(*(Key+TEXT("_down")),V);
            if(U<.012 || U>.694 || V<.01 || V>.94)Trait(*(Key+TEXT("_outside")));
            Trait(*(Key+TEXT("_framed")));
        };
        if(Kind==Stop::Kite)
        {
            const auto K=H.Sail->GetComponentTransform();
            Point(K.GetLocation(),TEXT("swallow"));
            for(double S:{-1.,1.})
            {
                Point(K.TransformPosition({6.,85.*S,35.}),TEXT("wing"));
                Point(K.TransformPosition({4.,35.*S,-55.}),TEXT("wing"));
            }
        }
        else if(H.bDraw)
        {
            const auto Arrow=H.Shaft->GetComponentTransform();
            Point(Arrow.TransformPosition({-26.,0.,0.}),TEXT("shaft"));
            Point(Arrow.GetLocation(),TEXT("tip"));
        }
        else
        {
            Point(H.Target->GetComponentLocation(),TEXT("indicator"));
            Point(H.Shaft->GetComponentLocation(),TEXT("carry"));
        }
    }
    if(Kind==Stop::Kite && H.LastFrame>0.f)
    {
        Peak(TEXT("max_height"),H.FloatHeight);
        if(H.FloatHeight>1400.f)Trait(TEXT("inflated"));
        const auto Sail=H.Braid->GetComponentTransform();
        if(!H.Braid->IsVisible() || H.Knot->IsVisible()!=bool(H.Given&4) || H.Tassel->IsVisible()!=bool(H.Given&2))
        {Fail(TEXT("Lost kite equipment"));return;}
        for(const auto& Strip:H.Tail)
            for(int J=1;J<18;++J)
            {
                const double Gap=(Strip[J]-Strip[J-1]).Length();
                if(!FMath::IsFinite(Gap)){Fail(TEXT("Unstable ribbon"));return;}
                if(Sail.TransformPosition(Strip[J]).Z<2.)Trait(TEXT("buried"));
                Peak(TEXT("sag_error"),FMath::Abs(Gap-((H.Given&1)?9.71:6.11)));
            }
    }
    auto Press=[&](int Choice){
        const auto Before=Hall.Clicks;
        if(Choice==2)P->ResponseThree();else if(Choice==1)P->ResponseTwo();else P->ResponseOne();
        if(Hall.Clicks==Before){Fail(TEXT("Input was not accepted"));return;}
        ++RouteAction;
        if(Kind==Stop::Reel || Kind==Stop::Pipes || Kind==Stop::Kite || Choice==0)
        {
            P->ResponsePick();
            if(Hall.Clicks!=Before+1)Fail(TEXT("Double input"));
        }
    };
    if(Abort)
    {
        if(Kind==Stop::Pipes && !RouteAction && Hall.Choices.IsEmpty())return;
        if(!RouteAction && Now>1.49f && (Kind!=Stop::Reel || (H.Slack(Now)>.23 && H.Slack(Now)<.76)))
        {Press(Kind==Stop::Pipes?H.Singer():0);return;}
        if(!RouteAction || A<.53f)return;
    }
    else if(Kind==Stop::Reel)
    {
        if(H.Action>0.f && A>.43)Plate(0,Label+FString::FromInt(RouteAction));
        if(!Close && !RouteAction && Now>1.349f){Press(0);return;}
        if(Now>1.41f && H.Turn<3 && A>1.16 && H.Slack(Now)>.272 && H.Slack(Now)<.727)
        {Press(0);return;}
        if(!H.Won[Kind] || A<2.11f)return;
        Plate(0,TEXT("Reeled"));
    }
    else if(Kind==Stop::Pipes)
    {
        if(Hall.Choices.Num()==3 && Now>1.93f && A>3.85f)
        {
            if(!Close && !RouteAction){Press((H.Singer()+1)%3);return;}
            const int Tone=H.Singer();
            if(PlateRow&(1<<Tone)){Fail(TEXT("Repeated bird"));return;}
            PlateRow|=1<<Tone;
            Press(Tone);return;
        }
        if(H.Action>0.f && A>.51f)Plate(0,Label+FString::FromInt(RouteAction));
        if(H.bLine && H.bSpent && A>1.92f)Plate(0,TEXT("Landing")+FString::FromInt(H.Answers));
        if(!H.Won[Kind] || A<3.58f)return;
        if(PlateRow!=7){Fail(TEXT("Missing note"));return;}
        Plate(0,TEXT("ThreeBirds"));
    }
    else if(Kind==Stop::Pitch)
    {
        if(Now<1.57f)return;
        if(!RouteAction && !Close && FMath::Abs(H.Drift())>20.){Press(0);return;}
        if(!H.bDraw && RouteAction==(Close?0:1)){Press(1);return;}
        if(!H.bDraw && H.bHold && !H.Won[Kind] && FMath::Abs(H.Drift())<5.66)
        {Press(0);return;}
        if(H.bDraw)
        {
            const FString Shot=TEXT("Dart")+FString::FromInt(RouteAction);
            if(A>.2f)Plate(0,Shot+TEXT("Arm"));
            if(A>.48f)Plate(0,Shot+TEXT("Release"));
            if(A>.93f)Plate(0,Shot+TEXT("Arc"));
            if(A>1.404f)Plate(0,Shot+TEXT("Rim"));
            if(A>1.94f)Plate(0,Shot+TEXT("Land"));
        }
        if(!H.Won[Kind] || A<2.423f)return;
    }
    else
    {
        if(H.Action>0 && A>.67f)Plate(0,Label+FString::FromInt(RouteAction));
        if(H.Course==3 && A>2.11)Plate(0,TEXT("Tree"));
        if(H.Course==3 && A>5.55)Plate(0,TEXT("Turning"));
        if(H.Course==3 && A>8.53)Plate(0,TEXT("City"));
        if(Now>1.919f && A>1.85f && H.Course<3)
        {
            const bool Draft=H.Wind(Now)>0;
            if(!Close && RouteAction==1){if(!Draft)Press(0);return;}
            if(!Close && RouteAction==2){if(!Draft)Press(1);return;}
            if(Draft){Press(0);return;}
        }
        if(!H.Won[Kind] || A<9.731f)return;
    }
    P->Use();RouteStep=3;MarkSeconds=Seconds;
}
