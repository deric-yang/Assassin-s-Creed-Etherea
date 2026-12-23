#include "RiverListening.h"
#include "RiverJoinery.h"

namespace ListeningRelief
{
    using namespace River;
    const FFinish Gold(0xD8A65B,.47f,.391f),Light(0xF9D681,.31f,.369f),Bronze(0x7D4021,.44f,.573f),
          Blue(0x1A4047,.26f,.431f),Mist(0x8EC8B7,.18f,.371f),Dark(0x172630,.23f,.479f),
          Red(0xC54A2B,.18f,.44f),White(0xF3DFB2,.114f,.453f),Ink(0x242027,.084f,.751f);
    const FVector Up(0.,0.,1.);
    constexpr double Tau=2.*UE_DOUBLE_PI;

    struct FCutter
    {
        FHandwork& W;
        FQuat Rot;
        FVector V(FVector P)const{return Rot.RotateVector(P);}
        void Bead(FVector P,FVector R,const FFinish& Dye,double Angle=.0)const
        {
            W.Oval(V(P),R,Dye,12,6,Rot*FQuat(Up,Angle));
        }
        // A succession of elliptical cuts. Pattern coordinates carry
        // x, y and the half-width of the chisel at each knot.
        void Leaf(const FFinish& Dye,double Foot,double Lift,std::initializer_list<FVector> Knots)const
        {
            const int32 N=int32(Knots.size());
            const FVector* P=Knots.begin();
            auto Point=[&](int I){return P[FMath::Clamp(I,0,N-1)];};
            FVector LastRing[10]{};
            FVector LastTop{};
            for(int I=0;I<N-1;++I)
            {
                const auto A=Point(I),B=Point(I+1),M=(B-Point(I-1))*.5,K=(Point(I+2)-A)*.5;
                const int32 Steps=N>2?4:1;
                for(int S=I?1:0;S<=Steps;++S)
                {
                    const double T=double(S)/Steps;
                    const FVector Q=FMath::CubicInterp(A,M,B,K,T);
                    const FVector F=FMath::CubicInterpDerivative(A,M,B,K,T);
                    const FVector D=V(FVector(-F.Y,F.X,0.).GetSafeNormal());
                    const auto O=V(FVector(Q.X,Q.Y,Foot));
                    const double Wide=FMath::Max(.021,Q.Z);
                    const double Tall=FMath::Max(.018,FMath::Min(Lift,Wide*.803));
                    FVector Ring[10];
                    for(int J=0;J<10;++J)
                    {
                        Ring[J]=O+D*(Wide*FMath::Cos(Tau*J/10.))+Up*(Tall*FMath::Sin(Tau*J/10.));
                    }
                    for(int J=0;J<10;++J)
                    {
                        const int Next=(J+1)%10;
                        if(!I && !S)W.Triangle(O,Ring[J],Ring[Next],-V(F),Dye);
                        else W.Quad(LastRing[J],LastRing[Next],Ring[Next],Ring[J],
                            Ring[J]+Ring[Next]+LastRing[J]+LastRing[Next]-2.*(LastTop+O),Dye);
                        if(I==N-2 && S==Steps)W.Triangle(O,Ring[J],Ring[Next],V(F),Dye);
                    }
                    LastTop=O;
                    for(int J=0;J<10;++J)LastRing[J]=Ring[J];
                }
            }
        }
    };

    void Hares(FHandwork& W)
    {
        for(int I=0;I<3;++I)
        {
            const FCutter C{W,FQuat(Up,Tau*I/3.)};
            // A long curved back, a tucked hind paw, a reaching forefoot.
            C.Leaf(White,.202,.248,{{-.29,3.91,.42},{-1.54,4.757,1.01},{-2.88,5.098,1.169},
                {-4.336,4.912,1.286},{-5.084,4.168,.76},{-5.175,3.604,.036}});
            C.Bead({-4.71,5.503,.367},{.465,.558,.242},Light,.54);
            C.Leaf(White,.311,.197,{{-3.414,4.735,.413},{-4.336,4.096,.881},
                {-5.741,3.24,.408},{-6.592,1.708,.273},{-6.762,1.27,.035}});
            C.Leaf(White,.296,.189,{{-4.284,4.117,.422},{-4.937,3.085,.397},
                {-5.846,2.067,.271},{-5.878,1.558,.061}});
            C.Leaf(White,.206,.129,{{-2.239,5.307,.567},{-.133,5.741,.281},
                {1.494,6.467,.253},{2.173,6.278,.027}});
            C.Leaf(White,.226,.167,{{-1.093,4.967,.406},{.591,5.122,.223},
                {2.416,5.443,.34},{3.092,5.269,.057}});
            C.Leaf(Gold,.467,.062,{{-5.063,3.893,.029},{-4.414,4.791,.067},{-3.574,4.917,.049},
                {-3.207,4.484,.046},{-3.764,3.898,.015}});
            C.Bead({.021,3.791,.339},{1.211,1.009,.328},White,-.17);
            C.Bead({.927,3.53,.34},{.61,.568,.248},White,-.2);
            C.Bead({1.467,3.56,.48},{.157,.151,.149},Bronze);
            C.Bead({.588,3.95,.611},{.242,.186,.128},Ink,-.16);
            C.Bead({.69,4.,.731},{.066,.054,.021},White);
            C.Leaf(Bronze,.546,.051,{{1.46,3.409,.019},{1.133,3.268,.055},{.913,3.3,.02}});
            // The triangular knot has three ears, each meeting two heads.
            // Do not put a pair of independent ears on each animal.
            C.Leaf(White,.301,.237,{{-.244,3.056,.233},{-1.268,1.79,.527},
                {-2.16,.18,.494},{-2.494,-1.573,.156}});
            C.Leaf(Red,.532,.052,{{-.483,2.819,.036},{-1.344,1.579,.231},
                {-2.086,.183,.175},{-2.372,-1.336,.016}});
            C.Leaf(Mist,.143,.091,{{1.358,1.757,.026},{2.222,2.491,.138},{3.574,2.57,.061}});
            C.Leaf(Gold,.169,.094,{{-.11,7.422,.03},{-1.362,6.936,.145},{-2.522,7.026,.111},
                {-2.03,7.418,.038}});
        }
        W.Hoop({0.,0.,.176},.651,.083,Gold,24);
        W.Oval({0.,0.,.144},{.402,.402,.279},Mist,16,6);
    }
    void Crane(FHandwork& W)
    {
        const FCutter C{W,FQuat::Identity};
        C.Bead({3.92,4.31,.119},{1.54,1.54,.143},Red);
        W.Hoop({3.92,4.31,.162},1.682,.07,Gold,32);
        for(int I=0;I<4;++I)
        {
            const double Y=-4.86-I*.515,X=4.731-I*.644;
            C.Leaf(I&1?Gold:Mist,.117,.065,{{-X,Y,.01},{-.7,Y+.031,.126},{X,Y-.01,.03}});
        }
        C.Leaf(Gold,.259,.133,{{-.197,-.129,.269},{-.611,-2.126,.157},
             {-.39,-4.811,.136},{.276,-5.036,.052}});
        C.Leaf(Gold,.258,.133,{{-.438,-.138,.186},{.78,-1.163,.145},
             {1.718,-1.338,.185},{2.23,-.972,.047}});
        C.Leaf(White,.246,.277,{{-4.971,.539,.086},{-3.,.337,.921},{-.593,.941,1.633},
             {1.288,.821,1.131},{2.308,1.208,.074}});
        C.Leaf(White,.297,.264,{{.981,.818,.611},{1.814,1.721,.586},{.952,2.949,.374},
             {-.72,3.596,.352},{-.911,4.89,.434},{.021,5.56,.37}});
        C.Bead({.115,5.551,.345},{.846,.52,.26},White,.079);
        C.Bead({.406,5.474,.58},{.128,.137,.091},Ink);
        C.Bead({-.136,5.949,.47},{.447,.241,.162},Red);
        C.Leaf(Light,.319,.101,{{.746,5.477,.185},{2.576,5.181,.02}});
        for(int I=0;I<5;++I)
        {
            const double D=I*.386;
            C.Leaf(I&1?Mist:Dark,.534-.057*I,.141,{{.363,1.527-D,.34},{-2.088,1.892-D,.515},
                {-4.318,.964-D*1.2,.39},{-5.714,.811-D*1.562,.042}});
            C.Leaf(Gold,.71-.057*I,.094,{{-.17,1.418-D,.073},{-1.974,1.827-D,.053},{-5.41,.864-D*1.541,.02}});
        }
        for(int J:{-1,1})
        {
            C.Leaf(Mist,.117,.067,{{4.482*J,-4.957,.069},{5.554*J,-2.744,.128},{6.793*J,1.392,.024}});
            C.Leaf(Mist,.123,.068,{{5.361*J,-3.382,.081},{5.163*J,-1.908,.347},{4.686*J,-.787,.022}});
            C.Leaf(Mist,.121,.081,{{5.139*J,-3.753,.081},{6.629*J,-2.581,.241},{7.164*J,-1.32,.023}});
            C.Bead({6.623*J,1.621,.146},{.338,.883,.105},Light,-.28*J);
        }
    }
    void Carp(FHandwork& W)
    {
        for(int I:{0,1})
        {
            const FCutter C{W,FQuat(Up,I*UE_DOUBLE_PI)};
            const FFinish& Body=I?White:Red;
            C.Leaf(Gold,.189,.141,{{-4.86,1.45,.291},{-4.584,3.377,1.056},{-5.288,4.796,.081}});
            C.Leaf(Gold,.193,.144,{{-4.86,1.45,.292},{-6.161,1.958,.772},{-7.104,1.674,.059}});
            C.Leaf(Body,.226,.346,{{-4.643,1.98,.156},{-3.894,.821,.54},{-3.008,1.582,1.054},
                {-1.181,3.498,1.384},{1.573,3.421,1.748},{3.486,2.374,1.275},{3.909,1.42,.073}});
            C.Leaf(Gold,.201,.133,{{-2.96,2.291,.294},{-1.611,5.338,.815},{1.907,5.724,.115}});
            C.Leaf(Light,.57,.116,{{2.879,4.329,.036},{1.699,3.042,.138},{1.959,1.917,.068}});
            C.Leaf(Body,.36,.251,{{3.413,2.726,.523},{3.886,2.461,.348},{4.097,1.956,.132}});
            C.Bead({3.022,3.184,.562},{.371,.376,.183},Light);
            C.Bead({3.073,3.145,.79},{.212,.203,.102},Ink);
            C.Bead({3.141,3.186,.913},{.051,.041,.024},White);
            C.Leaf(Light,.225,.097,{{4.089,1.884,.077},{5.319,1.892,.108},{5.617,3.173,.076},{4.937,3.522,.031}});
            for(int J=0;J<4;++J)
            {
                const double U=.87-.622*J;
                C.Leaf(I?Bronze:Light,.559,.071,{{U,4.293,.022},{U-.231,3.686,.087},{U,3.151,.062},{U-.226,2.613,.019}});
            }
            C.Leaf(Mist,.179,.118,{{-3.791,5.153,.024},{-1.096,6.974,.183},{2.19,6.234,.146},{3.286,6.044,.019}});
        }
        W.Oval({0.,0.,.308},{1.01,1.01,.374},Light,23,7);
        W.Hoop({0.,0.,.279},1.143,.093,Mist,24);
    }
}

void FRiverListening::Carve(River::FHandwork& W,int32 Design,bool Portable,int32 Chamber)
{
    using namespace ListeningRelief;
    W.Turn({},{{0.,0.,-.706},{8.677,8.677,-.706},{9.023,9.023,-.553},
        {9.034,9.034,-.119},{8.931,8.931,.084},{8.184,8.184,.113},{8.07,8.07,.01},{0.,0.,.01}},Blue,64);
    W.Hoop({0.,0.,.147},8.071,.113,Gold,64);
    W.Hoop({0.,0.,.071},8.793,.104,Light,64);
    for(int J=0;J<60;++J)
    {
        const auto Q=FQuat(Up,Tau*J/60.);
        W.Oval(Q.RotateVector({.0,8.414,.15}),{.118,.189,.123},J%10?Gold:Light,6,3,Q);
    }
    if(Design==0)Crane(W);
    if(Design==1)Hares(W);
    if(Design==2)Carp(W);
    if(!Portable)return;
    W.Hoop({0.,0.,-.699},8.348,.182,Gold,64);
    W.Hoop({0.,0.,-.727},2.021,.186,Light,40);
    W.Turn({0.,0.,-.648},{{.0,.0,-1.068},{1.197,1.197,-1.071},
        {1.397,1.397,-.944},{1.397,1.397,-.348},{1.668,1.668,-.045}},Bronze,26);
    W.Oval({0.,0.,-1.72},{.937,.937,.416},Mist,17,5);
    // Six windows and a bead on each side. The picked air has a coral
    // bead at the finger rest and gilt dots inside the matching petal.
    for(int I=0;I<6;++I)
    {
        const auto Q=FQuat(Up,UE_DOUBLE_PI+I*Tau/6.);
        auto V=[&](double X,double Y,double Z){return Q.RotateVector({X,Y,Z});};
        const bool On=I==Chamber;
        W.Oval(V(0.,8.361,.217),{.51,.451,.261},Bronze,12,5,Q);
        W.Oval(V(0.,8.377,.382),On?FVector(.487,.468,.387):FVector(.381,.379,.254),On?Red:Mist,13,6,Q);
        W.Oval(V(0.,5.042,-.742),{1.687,2.57,.163},On?Red:Dark,16,4,Q);
        for(double S:{-1.,1.})
        {
            W.Wire({V(.0,2.469,-.961),V(S*1.314,3.151,-.872),V(S*1.988,4.988,-.838),
                V(S*1.265,6.808,-.843),V(.0,7.717,-.86)},.093,Gold);
        }
        for(int J=0;J<=I;++J)
        {
            const double A=(J-I*.5)*.357;
            W.Oval(V(1.523*FMath::Sin(A),3.654+1.63*FMath::Cos(A),-.929),
                {.249,.331,.161},On?Light:Mist,9,5,Q);
        }
    }
}
