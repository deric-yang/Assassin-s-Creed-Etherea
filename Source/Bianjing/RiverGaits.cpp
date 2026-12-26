#include "RiverGaits.h"
#include "RiverEaves.h"
#include "RiverMode.h"
#include "RiverCrowd.h"
#include "RiverTraffic.h"
#include "RiverWard.h"
#include "RiverOutrider.h"
#include "RiverMotion.h"
#include "RiverAssets.h"
#include "Animation/AnimSequence.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"

void River::Gaits::Select(URiverMotion& M,const FString& Kind,FName Take,bool Bundle)
{
    if(!M.bFlow || !M.Ready("Walk") || FParse::Param(FCommandLine::Get(),TEXT("PriorLanes")))return;
    static const auto Stocks=River::Read(TEXT("Lanes"));
    if(!Stocks || !Stocks->HasField(Kind))return;
    const auto Speeds=Stocks->GetObjectField(Kind);
    auto Adopt=[&](FName Channel,FName Key)
    {
        double Pace=0;
        if(!Speeds->TryGetNumberField(Key.ToString(),Pace) || Pace<34.)return;
        M.LoadLibrary(Kind,{Key});
        if(UAnimSequence* A=M.Library.FindRef(Key))
        {
            if(const auto* Old=M.Library.FindRef(Channel).Get(); Old && A->GetSkeleton()==Old->GetSkeleton())
            {
                M.Library.Add(Channel,A);
                M.Pace.Add(Channel,float(Pace));
            }
        }
    };
    Adopt("Walk",Take);
    if(Bundle && M.Ready("Carry"))Adopt("Carry","Burden");
}

bool River::Gaits::Small(FName Gait){return Gait=="Spring" || Gait=="Dash";}

FString River::Gaits::Costume(const FVisitor& N)
{
    if(!N.Portrait.IsEmpty())return TEXT("People/")+N.Portrait+TEXT("/Portrait/SK_")+N.Portrait+TEXT("Portrait");
    if(N.Gait=="Tipsy")return TEXT("People/WineGuest/Portrait/SK_WineGuestPortrait");
    if(N.Gait=="Grace")return TEXT("People/CourtHost/Portrait/SK_CourtHostPortrait");
    if(Small(N.Gait))return TEXT("People/")+N.Type+TEXT("/Sapling/SK_")+N.Type+TEXT("Sapling");
    return TEXT("People/")+N.Type+TEXT("/Mien/SK_")+N.Type+TEXT("Mien");
}

void River::Gaits::Arrivals(ARiverEaves& Town)
{
    // Keep the centre clear for the carters. Children race along opposite
    // verges and the reveller wanders between the cookshop and the bridge.
    auto Walk=[&](FName Style,double X,double End,double Y,double Phase,double Size)
    {
        FVisitor& V=Town.People.AddDefaulted_GetRef();
        V.Gait=Style;
        V.Type=Style=="Tipsy"?TEXT("Baker"):Style=="Dash"?TEXT("Traveller"):TEXT("Musician");
        V.Job=TEXT("Stroll");
        V.bCrowdOnly=true;
        V.Size=Size;
        V.At={X*100.,Y*100.,1.};
        V.Path={(End-X)*100.,0.,0.};
        V.Phase=Phase;
    };
    Walk("Tipsy",44.6,23.7,-3.46,9.71,1.037);
    Walk("Grace",22.6,45.1,3.72,7.43,1.092);
    Walk("Spring",22.5,42.7,-2.13,3.96,1.);
    Walk("Dash",43.3,22.8,2.29,12.41,.97);
    Walk("Spring",-20.8,-44.32,-1.08,14.27,1.061);
    Walk("Dash",-44.6,-21.6,1.46,7.3,1.07);
    Walk("Grace",79.85,66.43,-2.742,12.4,1.078);
}

namespace
{
    // Only the seven named walks use this lane sampler. The much larger
    // ordinary street population already moves along reserved paths.
    // Look ahead one stride. Minimise side changes between successive
    // pedestrians so a group in conversation stays on the same side.
    double ClearPassage(const FVisitor& Guest,const ARiverRunner& Walker,const FVector& At,
        const FVector& Across,const FVector& Forward,double Wanted,double Window)
    {
        if(!Walker.Crowd || Window<.002)return Wanted;
        const double Old=Guest.Sidestep;
        const double Base=Guest.At.Y;
        const double Width=Guest.Gait=="Tipsy"?34.:River::Gaits::Small(Guest.Gait)?20.:26.;
        const bool Mid=At.X>0. && At.X<5900.;
        // Reserve the last span for the cookshops and the adjoining carts.
        const double Edge=Mid?459.:At.X>5900.?326.:338.;
        const double Left=Base<0.?-Edge:82.;
        const double Right=Base<0.?-82.:Edge;
        const FVector Before=At+Across*Old;
        const FVector Probe=At+Forward*83.;
        FVector2D Divert(0.,0.);
        if(const auto* Traffic=Walker.Crowd->Traffic.Get())
            for(const auto& Cart:Traffic->Carts)
                Divert+=Cart.Avoidance(Probe,FVector2D(Before));
        if(Walker.Ward.IsValid() && Walker.Ward->Mounted)
            Divert+=Walker.Ward->Mounted->Avoidance(FVector2D(Probe),FVector2D(Before),At.Z);
        const double Turn=Divert.Y*Across.Y;
        const double Goal=FMath::Abs(Turn)>FMath::Abs(Wanted)?Turn:Wanted;
        struct FNear {double Centre,Radius,Weight;};
        TArray<FNear,TInlineAllocator<10>> Near;
        auto Avoid=[&](const FVector& P,double Radius,double Reach,double Penalty)
        {
            const auto Delta=P-At;
            if(FMath::Abs(Delta.X)>Reach || FMath::Abs(Delta.Y)>235. || FMath::Abs(Delta.Z)>139.)return;
            const double Ahead=Delta.X*Forward.X;
            if(Ahead< -98.)return;
            Near.Add({Delta.Y*Across.Y,Radius,Penalty*FMath::SmoothStep(-98.,-36.,Ahead)*
                    (1.-FMath::SmoothStep(60.,Reach,Ahead))});
        };
        for(const auto& Person:Walker.Crowd->Locals)
        {
            if(!Person.bLoaded)continue;
            Avoid(Person.Ground,Width+(Person.bChild?26.:Person.Cart.bActive?78.:36.),Person.bWalking?216.:151.,6.6);
        }
        Avoid(Walker.GetActorLocation(),Width+42.,Guest.Gait=="Tipsy"?121.:201.,12.);
        auto Bound=[&](double D){return Window*(FMath::Clamp(At.Y+D*Across.Y,Left,Right)-At.Y)*Across.Y;};
        const double BestAim=Bound(Goal);
        double Best=DBL_MAX;
        double Choose=BestAim;
        auto Consider=[&](double D)
        {
            const double Bias=FMath::Square(D-BestAim)*.36+FMath::Square(D-Old)*.084;
            double Score=Bias;
            for(const FNear& N:Near)
                Score+=N.Weight*FMath::Square(FMath::Max(0.,N.Radius-FMath::Abs(D-N.Centre)));
            if(Score<Best){Best=Score;Choose=D;}
        };
        Consider(BestAim);
        for(auto N:Near)if(FMath::Abs(N.Centre-BestAim)<146.)
        {
            Consider(Bound(N.Centre-N.Radius));
            Consider(Bound(N.Centre+N.Radius));
        }
        return Choose;
    }
}

void River::Gaits::Pass(FVisitor& N,const ARiverRunner& Player,double T,float Dt,FVector& At,FRotator& Look,FName& Pose,float& Rate)
{
    const bool Drunk=N.Gait=="Tipsy";
    const bool Young=Small(N.Gait);
    const double Nominal=FMath::Max(48.,N.Motion->Nominal("Walk")*N.Size);
    const double Speed=Nominal*(Young?1.061:Drunk?.952:.893);
    const double Pause=Young?1.71:Drunk?3.12:2.41;
    const double Rake=Young?.304:.499;
    const double Length=N.Path.Size();
    const double Leg=Length/Speed+Rake;
    const double Period=Leg+Pause;
    const double Clock=FMath::Fmod(T,2.*Period);
    const bool Back=Clock>=Period;
    const double R=Clock-(Back?Period:0.);
    const FVector Axis=N.Path/Length;
    const FVector Normal=FVector::CrossProduct(FVector::UpVector,Axis);
    // Integrate a trapezoidal speed profile so that each turn starts on
    // its authored mark, even after the visitor has been outside the cell.
    const double U=FMath::Min(Leg,R);
    const double FromEnd=Leg-U;
    const double Distance=U<Rake?.5*U*U/Rake*Speed:
        FromEnd<Rake?Length-.5*FromEnd*FromEnd/Rake*Speed:(U-.5*Rake)*Speed;
    const double Lateral=Drunk?30.:Young?14.:9.;
    const double Along=Back?Length-Distance:Distance;
    const double Rhythm=Along*(Drunk?.0114:.0084)+.77*N.Phase;
    const double Window=FMath::SmoothStep(0.,147.,FMath::Min(Along,Length-Along));
    const double Drift=Lateral*FMath::Sin(Rhythm)*Window;
    At+=Axis*Along+Normal*Drift;
    const FVector Listener=Player.GetActorLocation();
    const double Ahead=FVector::DotProduct(Listener-At,Axis)*(Back?-1.:1.);
    const double Edge=FVector::DotProduct(Listener-At,Normal);
    // Ease away from the approaching player's shoulder without crossing
    // another lane. The drunk notices later and makes a much wider dodge.
    const double Side=N.Sidestep>12.?1.:N.Sidestep< -12.?-1.:Edge<0.?1.:-1.;
    const double Block=(1.-FMath::SmoothStep(62.,Drunk?121.:201.,Ahead))*FMath::SmoothStep(-109.,-14.,Ahead);
    const double Want=FMath::Abs(Listener.Z-At.Z)<146.?Side*Window*Block*
        (1.-FMath::SmoothStep(28.,73.,FMath::Abs(Edge)))*(Drunk?81.:Young?54.:67.):0.;
    const double Prior=N.Sidestep;
    const double Limit=Drunk?167.:97.;
    // On the terraces the walking lanes run across the hill. Keep the
    // lateral shoulder dodge in their own frame, away from the stair rails.
    const double Yield=N.Job==TEXT("Market")?Want:ClearPassage(N,Player,At,Normal,Back?-Axis:Axis,Want,Window);
    N.Sidestep=FMath::FInterpConstantTo(Prior,Yield,double(Dt),Limit);
    At+=Normal*N.Sidestep;
    const double C=FMath::Clamp(FMath::Min(U,FromEnd)/Rake,0.,1.);
    const double Advance=Speed*C;
    const double Shift=Lateral*(Drunk?.0114:.0084)*FMath::Cos(Rhythm)*Window;
    const double V=Advance*Shift+(Back?-1.:1.)*(N.Sidestep-Prior)/FMath::Max(.001,double(Dt));
    const double Bend=FMath::RadiansToDegrees(FMath::Atan2(V,FMath::Max(Advance,47.)));
    const double Angle=Axis.Rotation().Yaw+(Back?180.:0.)+FMath::Clamp(Bend,-38.,38.)*C+
        180.*FMath::SmoothStep(Leg+.29,Leg+Pause-.13,R);
    const double Old=N.Body->GetComponentRotation().Yaw+90.;
    Look.Yaw=FVector::DistSquared(At,N.Body->GetComponentLocation())>5000.?Angle:
        FMath::FixedTurn(Old,Angle,double(Dt)*(Young?266.:183.));
    if(C>.051)
    {
        Pose="Walk";
        Rate=float(FMath::Clamp(FMath::Sqrt(Advance*Advance+V*V)/Nominal,.09,1.42));
    }
    else
    {
        Pose=Young?"Wave":Drunk?"Pause":"Rest";
        Rate=Young?.931f:Drunk?.769f:.882f;
    }
}
