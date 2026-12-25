// One cue can be heard across the theatre, but the hands, shoulders and
// breath belong to the spectator. The authored seated motion still supplies
// the torso and feet. Shape its three strokes differently for every seat.
namespace
{
    void SeatedResponse(FResident& N,float Dt,bool Cheer)
    {
        auto& M=*N.Motion;
        const int32 Seat=N.Serial;
        const int32 Accent=(Seat*17+3)%23;
        const float Character=float(Accent)/22.f;
        const float RestRate=.776f+.349f*Character;
        const double Rock=(Seat*7%11)*.571;
        const float Rate=1.157f+.43f*FMath::Frac(Seat*.75487766f)+
            .087f*float(FMath::Sin(Rock+3.49*M.LiveTime));
        const FName Clip=Cheer?"Clap":"Stalls";
        if(M.State!=Clip)
        {
            // Start in the opening of a stroke, never on a shared downbeat.
            M.StartPhase=Cheer?(.11f+.086f*Character+float(Seat%3)/3.f):
                FMath::Frac(N.Offset+.419f*Seat+M.LiveTime*.127f);
        }
        M.Pose(Clip,Dt,Cheer?Rate:RestRate*N.Timing,Cheer?.14f+.086f*Character:.31f+.17f*Character);
        if(!Cheer && (!M.Previous || M.Previous!=M.Library.FindRef("Clap")))return;
        const double Phrase=(Cheer?M.LiveTime:M.OldTime)*(2.*UE_PI/1.8);
        const double Stroke=3.*Phrase+.238*FMath::Sin(Phrase);
        const double Gap=FMath::Abs(FMath::Sin(.5*Stroke));
        // Quick contact, a little sticking time on the downbeat, slower
        // rebound. One hand is steadier than the other. Keep palms opposed.
        const double Open=FMath::SmoothStep(.135,1.,Gap)*(1.-.145*FMath::Sin(Stroke));
        const double Side=(Seat%2?1.:-1.)*(.19+.21*Character);
        const double Bias=3.1*FMath::Sin(Rock+Phrase);
        const double Lift=6.*FMath::Sin(Rock)+2.6*FMath::Sin(Phrase)+1.31*FMath::Sin(Stroke-.61);
        const double Width=9.6+5.4*Character+1.49*FMath::Cos(Phrase+Rock);
        const float Mix=FMath::SmoothStep(0.f,1.f,Cheer?M.Blend:1.f-M.Blend);
        for(int32 I=0;I<2;++I)
        {
            const double D=I?-1.:1.;
            const double Part=Open*(1.+Side*D);
            const FVector Pin(Bias+D*(.39+Width*Part),-4.65+1.68*FMath::Cos(Phrase+Rock)-3.73*Part+.62*D,
                              103.6+Lift+D*.45-1.86*Part);
            auto& Mark=M.Hands[I];
            Mark.Cradle(I,Pin,FRiverContact::BowlPad(I),Mix,1.013+Side*D+.234*Open,
                        .013+.154*Part,.02+.141*Part);
        }
    }
}
