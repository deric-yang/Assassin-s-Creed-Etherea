// Preserve the captured gait as the next step's reference. A corrective
// footfall can take the weight while its partner finishes a turn, but
// extending the capture's original stance here drags a boot across the lane.
struct FExchange
{
    FVector Residual[2]={FVector::ZeroVector,FVector::ZeroVector};
    int32 Contact=INDEX_NONE;
    double LoadedTime=0.;
    FVector Toe[2]={FVector::ZeroVector,FVector::ZeroVector};
    double HeightBefore[2]={0.,0.};
    double Cut=0.;
    bool bCarry=false;
    void Load(FBoot (&Feet)[2],FSupport (&Pin)[2],const FTransform& World,
              double Stagger,double Speed,double Dt,double YawRate)
    {
        if(!Pin[0].bLoaded || !Pin[1].bLoaded || Dt<=.001 || Dt>.113)
        {
            *this=FExchange{};
            return;
        }
#if !UE_BUILD_SHIPPING
        // Optional capture of the flat footfall inputs, before applying
        // the weight transfer. No actors or files on the pose worker.
        static const bool Record=FParse::Param(FCommandLine::Get(),TEXT("RiverFootChart"));
        if(Record)
        {
            for(int32 I=0;I<2;++I)
            {
                const auto& F=Feet[I];
                const auto Root=F.Leg.Root.GetLocation();
                const auto Hip=F.Leg.Start.GetLocation();
                double Minimum=1.e8;
                int32 J=0;
                for(int32 K=0;K<F.Count;++K)
                {
                    const double Z=F.Sole[K].Z+Pin[I].Previous[K].Z;
                    if(Z<Minimum){J=K;Minimum=Z;}
                }
                const auto Held=F.Leg.End.GetLocation()+FVector(0.,I==0?Stagger:-Stagger,0.)+
                    World.InverseTransformVectorNoScale(Pin[I].Previous[J]-F.Sole[J]);
                UE_LOG(LogTemp,Display,TEXT("BIAN footchart %lld %d %.7f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f"),
                    (long long)GFrameCounter,I,Dt,Speed,YawRate,World.Rotator().Yaw,
                    Root.X,Root.Y,Root.Z,Hip.X,Hip.Y,Hip.Z,F.Leg.U,F.Leg.V,
                    F.Want.X,F.Want.Y,F.Want.Z,F.Above,F.Reserve,Held.X,Held.Y,Pin[I].Flex,
                    World.GetLocation().X,World.GetLocation().Y,F.Bottom);
            }
        }
#endif
        bCarry=false;
        Cut=FMath::Clamp(YawRate/605.,-1.,1.);
        struct FCatch
        {
            FVector Station;
            FVector SetDown;
            double Above;
            double Quality;
        };
        FCatch FeetAt[2];
        const double Weight=1.-FMath::SmoothStep(177.,223.,Speed);
        const double Low[2]={Feet[0].Above,Feet[1].Above};
        const bool Gap=Weight>.065 && FMath::Min(Low[0],Low[1])>1.43;
        const double Ready=Weight*FMath::SmoothStep(.52,.98,FMath::Abs(Cut));
        if(!Gap && Ready<.02 && Residual[0].IsNearlyZero(.003) && Residual[1].IsNearlyZero(.003))
        {
            Contact=INDEX_NONE;
            return;
        }
        bCarry=true;
        bool Trouble[2]={};
        double Risk[2]={};
        double Span[2]={};
        for(int32 I=0;I<2;++I)
        {
            const FBoot& B=Feet[I];
            const FSupport& Past=Pin[I];
            double Height=1.e8,Previous=1.e8;
            int32 Pick=0;
            for(int32 K=0;K<B.Count;++K)
            {
                Previous=FMath::Min(Previous,Past.Previous[K].Z+Residual[I].Z-Past.Depth);
                const double Z=B.Sole[K].Z+Past.Previous[K].Z;
                if(Z<Height){Height=Z;Pick=K;}
            }
            const double Sign=I==0?1.:-1.;
            const FVector Held=B.Leg.End.GetLocation()+FVector(0.,Sign*Stagger,0.)+
                World.InverseTransformVectorNoScale(Past.Previous[Pick]+Residual[I]-B.Sole[Pick]);
            const auto Hip=B.Leg.Start.GetLocation();
            const auto Centre=B.Leg.Root.GetLocation();
            Toe[I]=Held;
            HeightBefore[I]=Previous;
            Span[I]=FVector::Dist2D(Held,B.Want);
            const double Same=Sign*(Held.X-Centre.X);
            const double D=FVector::Dist2D(Held,Hip);
            Risk[I]=FMath::Max(0.,D-35.)*1.4+2.1*FMath::Max(0.,6.-Same);
            Trouble[I]=Residual[I].Size2D()>.39 && Span[I]>3.2 &&
                (D>45. || Same< -1. || Span[I]>26.);
            const auto& Next=Feet[1-I];
            FVector At=B.Want;
            if(Previous<3.06)At=Held;
            else
            {
                // The inserting foot needs a short place to turn on.
                // Favour a load underneath the body between two long steps.
                const double Near=FMath::SmoothStep(.85,4.5,B.Bottom);
                const double Max=FMath::Lerp(41.,14.,Near);
                const FVector Set=(B.Want-Hip).GetClampedToMaxSize2D(Max);
                At.X=Centre.X+Sign*FMath::Clamp(Sign*(Hip.X+Set.X-Centre.X),10.,23.);
                At.Y=Hip.Y+Set.Y;
                const double Incline=Sign*Cut*9.;
                At.Y=FMath::Lerp(At.Y,Incline+4.,Near*.49);
                const double Tuck=FMath::SmoothStep(1.,15.,FMath::Abs(At.Y));
                At.Y=FMath::Lerp(At.Y,Sign*Cut*8.+4.,Ready*Tuck*.33*FMath::SmoothStep(.47,2.53,B.Bottom));
                At.X=Centre.X+Sign*FMath::Lerp(Sign*(At.X-Centre.X),16.,Ready*.31);
                const double S=Sign*(At.X-Next.Want.X);
                const double Open=FMath::Max(0.,17.-S)*(1.-FMath::SmoothStep(18.,38.,FMath::Abs(At.Y-Next.Want.Y)));
                At.X+=Sign*FMath::Min(17.,Open);
            }
            // Keep a correcting step within what the free foot can
            // actually travel since the last contact in the world.
            const double Reach=FVector::Dist2D(Held,At);
            const double Budget=Dt*(679.+.88*Speed);
            if(Reach>Budget)
                At=FMath::Lerp(Held,At,Budget/Reach);
            const double Need=FMath::Max(0.,7.5-Sign*(At.X-Centre.X));
            const double Far=FMath::Max(.0,FVector::Dist2D(At,Hip)-31.);
            const double Close=FMath::Max(.0,15.-Sign*(At.X-Next.Want.X))*
                (1.-FMath::SmoothStep(11.,37.,FMath::Abs(At.Y-Next.Want.Y)));
            const double Cost=.287*FMath::Max(0.,Reach-Budget)+.87*B.Above+.47*Previous+.16*FVector::Dist2D(At,B.Want)+
                Need*2.74+Close*1.41+Far*3.12-(Contact==I?FMath::Lerp(28.,4.,FMath::SmoothStep(.057,.13,LoadedTime)):0.);
            FeetAt[I]={Held,At,Previous,Cost};
        }
        const int32 Old=Contact;
        const int32 First=(Low[0]<1.43 && Low[1]<1.43)?
            ((Span[0]+.25*Risk[0]<=Span[1]+.25*Risk[1])?0:1):(Low[0]<Low[1]?0:1);
        if(Gap)
        {
            Contact=FeetAt[0].Quality<=FeetAt[1].Quality?0:1;
            if(Old!=INDEX_NONE && FeetAt[Old].Above<1.65 && ((LoadedTime<.095 && Risk[Old]<14.) ||
                (FeetAt[1-Old].Above>13. && Risk[Old]<81. && FeetAt[Old].Quality<110.)))
                Contact=Old;
        }
        else
        {
            Contact=INDEX_NONE;
            if(Weight>.45 && Low[1-First]>1.43)
            {
                if(Old==1-First && LoadedTime<.104 && Risk[Old]<8. && (Span[First]>5. || FeetAt[First].Above>1.8))
                    Contact=Old;
                else if((Old==INDEX_NONE || Old!=First || LoadedTime>.093) && Trouble[First] && Risk[1-First]<22. && (Low[1-First]>3.2 || Span[First]>12.))
                {
                    if(FVector::Dist2D(FeetAt[1-First].SetDown,Feet[1-First].Leg.Start.GetLocation())<43. || Risk[First]>29.)Contact=1-First;
                }
            }
        }
        // During a hard pivot one support may be off axis for a few
        // milliseconds. Do not stamp the other foot down from full swing
        // if it would need to descend faster than the incoming step.
        if(Gap && Contact!=INDEX_NONE && FeetAt[Contact].Above>1.65+Dt*325.)
        {
            const int32 Supporting=1-Contact;
            const auto& Last=FeetAt[Supporting];
            if(Last.Above<1.56 && Risk[Supporting]<55. &&
                FVector::Dist2D(Last.Station,Feet[Supporting].Leg.Start.GetLocation())<39. &&
                FMath::Abs(Last.Station.Y-Feet[Contact].Want.Y)>16.)
                Contact=Supporting;
        }
        const int32 Keeper=Contact==INDEX_NONE?First:Contact;
        LoadedTime=Contact==Old?LoadedTime+Dt:Dt;
        for(int32 I=0;I<2;++I)
        {
            FBoot& B=Feet[I];
            const auto& T=FeetAt[I];
            const FVector Normal=B.Want;
            const bool Fix=!Residual[I].IsNearlyZero(.003);
            double Z=B.Above;
            if(I==Contact)
            {
                Z=FMath::Lerp(Z,.151,Weight);
                B.Want=FMath::Lerp(Normal,T.SetDown,Weight);
            }
            else if(Fix || (Gap && T.Above<1.56))
            {
                const bool Free=(I!=Keeper && (Contact!=INDEX_NONE || Low[1-I]<1.43)) || Z>1.56;
                if(Free && T.Above<2.82 && Span[I]>1.49)Z=FMath::Max(Z,3.94);
                const double Lift=FMath::SmoothStep(1.56,2.55,.5*(T.Above+Z));
                const auto Hip=B.Leg.Start.GetLocation();
                const double D=FVector::Dist2D(T.Station,Hip);
                const double Rate=FMath::Lerp(553.,321.,FMath::SmoothStep(31.,46.,D));
                const double Cross=1.-FMath::SmoothStep(-4.,5.,(I==0?1.:-1.)*(T.Station.X-Hip.X));
                const double Limit=Dt*FMath::Lerp(Rate+.95*Speed,1110.,Cross);
                B.Want=FMath::Lerp(T.Station,Normal,Lift*FMath::Min(1.,Limit/FMath::Max(.01,Span[I])));
                if(I==Keeper && T.Above>3.05 && Z<1.45)
                {
                    const double Land=FMath::Min(1.,Dt*(972.+Speed*.84)/FMath::Max(.01,Span[I]));
                    B.Want=FMath::Lerp(T.Station,Normal,Land);
                }
                if(Free && FVector::Dist2D(B.Want,Normal)>3.32 && Span[I]>2.)Z=FMath::Max(Z,3.92);
            }
            if(Ready>.02 && T.Above>1.65 && Z>2.58 && Z<12. && I!=Contact)
            {
                const double Lead=Ready*FMath::SmoothStep(1.65,3.41,T.Above)*(1.-FMath::SmoothStep(7.5,12.,Z));
                const double Shift=FMath::Clamp(-13.-Normal.Y,0.,(870.*Dt));
                B.Want.Y+=Lead*Shift;
            }
            if(Z+T.Above<3.15)B.Want=T.Station;
            B.Want.Z=Normal.Z+(Z-B.Above);
            B.Above=Z;
            B.Reserve=FMath::Min(B.Reserve,FMath::Max(.0,T.Above+Z-3.24));
            Residual[I]=World.TransformVectorNoScale(B.Want-Normal);
            if(Residual[I].IsNearlyZero(.003))Residual[I]=FVector::ZeroVector;
            else B.Reserve=.0;
        }
        // A displaced support can roll inwards after acceleration. Let
        // the passing ankle clear it without moving the loaded heel.
        for(int32 I=0;I<2;++I)
        {
            auto& B=Feet[I];
            const int32 J=1-I;
            if(B.Above+HeightBefore[I]<3.09 || B.Above<1.79 || Feet[J].Above>1.62 || Residual[J].Size2D()<.46)continue;
            const double Direction=I==0?1.:-1.;
            const FVector GapTo=B.Want-Feet[J].Want;
            const double Out=FMath::Max(.0,15.9-Direction*GapTo.X)*
                (1.-FMath::SmoothStep(26.,55.,FMath::Abs(GapTo.Y)));
            if(Out<.01)continue;
            const auto Delta=FVector(Direction*FMath::Min(19.,Out),0.,0.);
            B.Want+=Delta;
            Residual[I]+=World.TransformVectorNoScale(Delta);
        }
    }

    // Release the point of contact before folding a straightened knee.
    // Solve in the final translated pelvis frame: the other leg can
    // force it lower than either independently estimated leg would ask.
    FVector Fold(FBoot& B,FSupport& Pin,FVector Target,const FVector& Shift,
                 const FTransform& World,int32 I,double Dt)
    {
        if(!bCarry || Pin.Flex<=0. || B.Above<=1.46 || B.Above>9.83)return Target;
        const auto& L=B.Leg;
        const FVector Hip=L.Start.GetLocation()+Shift;
        const double Flex=FMath::Min(2.54,Pin.Flex+Dt*FMath::DegreesToRadians(801.));
        const double Need=L.U*L.U+L.V*L.V+2.*L.U*L.V*FMath::Cos(Flex);
        const auto D=Target-Hip;
        if(D.SizeSquared()>=Need || D.Z>0.)return Target;
        const double Before=HeightBefore[I];
        FVector State=Target;
        const double Y0=Target.Z-B.Want.Z+B.Above;
        const double Floor=FMath::Max(.151,3.31-Before);
        const double Reserve=FMath::Max(.0,Y0-Floor);
        const double Take=FMath::Clamp(D.Z+FMath::Sqrt(FMath::Max(.0,Need-D.SizeSquared2D())),.0,Reserve);
        State.Z-=Take;
        const auto Vector=State-Hip;
        if(Vector.SizeSquared()<Need-.001)
        {
            const FVector Stop(Toe[I].X,Toe[I].Y,State.Z);
            const FVector Out=Stop-State;
            const double Side=FVector::DotProduct(Vector,Out);
            if(Side>-.001 && Out.SizeSquared()>.001)
            {
                const double Radius=FMath::Sqrt(Side*Side+Out.SizeSquared()*(Need-Vector.SizeSquared()));
                const double Amount=FMath::Clamp((Radius-Side)/Out.SizeSquared(),.0,1.);
                State+=Out*Amount;
            }
            if(FVector::DistSquared2D(State,Stop)<.001)
            {
                // If the boot has yet to leave the mark, spend some of
                // the available vertical motion on a small push first.
                const double Air=FMath::Max(.0,Y0-Take-.151);
                const auto V=State-Hip;
                State.Z-=FMath::Clamp(V.Z+FMath::Sqrt(FMath::Max(.0,Need-V.SizeSquared2D())),.0,Air);
            }
        }
        Residual[I]+=World.TransformVectorNoScale(State-Target);
        B.Above=Y0+State.Z-Target.Z;
        return State;
    }
};
