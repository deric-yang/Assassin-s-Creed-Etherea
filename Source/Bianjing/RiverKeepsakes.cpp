#include "RiverKeepsakes.h"
#include "RiverCurios.h"

namespace RiverFind
{
    using River::FFinish;
    using River::FHandwork;
    const FTrunk& Trunk(const FString& Key)
    {
        // The design on the lid and the lining under the relic echo
        // the story told on the face of the box.
        static constexpr FTrunk Goods[]={
            {TEXT("RougeBills"),TEXT("妆奁脚箱"),TEXT("箱上描着一枝连理花。按住铜扣，能从缝里闻到一点脂粉气。"),TEXT('脂'),0x80362B,0xB94232,0x522E23,0xDDA987},
            {TEXT("ReverseScript"),TEXT("梨园衣箱"),TEXT("箱角包着戏班的旧红绸。盖上两张脸，一张眼梢向上，一张含着泪。"),TEXT('戏'),0x47403D,0x234557,0x8D4430,0xA72F36},
            {TEXT("BankMantle"),TEXT("苇荡船箱"),TEXT("雨水涨过几回，箱脚尽是泥痕。鱼鳞底下那枚铜扣，还能拨动。"),TEXT('雨'),0x765235,0x42746A,0x3B4137,0xC5AE79},
            {TEXT("BoatSong"),TEXT("水车边的桐箱"),TEXT("箱盖上浮着一轮水车。摸一摸，凹处的月牙里还积着昨夜的雨。"),TEXT('歌'),0x996538,0x654336,0x444241,0x74A5AA},
            {TEXT("MarshBlade"),TEXT("栖雁剑匣"),TEXT("三只铜雁贴水而行。匣脊上只系着一根旧绦，压在三只雁的翅下。"),TEXT('雁'),0x333133,0x2F3C45,0x6A5037,0xA34739},
            {TEXT("Puppet"),TEXT("桑坞针线箱"),TEXT("金线在盖上缠成一对小蛾。箱子里有什么轻轻碰了两下，像一双小脚。"),TEXT('绣'),0x82482E,0x844455,0x513836,0xDBAD58},
            {TEXT("Mallard"),TEXT("竹涧香箧"),TEXT("铜皮发青，竹纹却还分明。开扣时，缝里漏出一阵暖香。"),TEXT('香'),0x705237,0x375955,0x546D5D,0xC57956},
        };
        for(const auto& Item:Goods)if(Key==Item.Key)return Item;
        checkNoEntry();
        return Goods[0];
    }

    namespace
    {
        const FFinish Gold(0xDDB267,.44f,.31f),Light(0xF5DB9E,.22f,.4f),Blue(0x6B8D85);
        const FFinish Russet(0x893829),Cord(0xB38A51),Pearl(0xEDE1BC),Dark(0x362823);
        const FFinish Plum(0x713C2C),Ink(0x25212B),Red(0xB8412D),Stone(0x8F9284);
        const FFinish Reed(0xC9A66B),Fir(0x79472E),FirCut(0x996042);
        FQuat Yaw(double R){return FQuat(FVector::ZAxisVector,R);}
        FQuat Pitch(double R){return FQuat(FVector::YAxisVector,R);}

        void Sprig(FHandwork& W,FVector O,double R,const FFinish& Dye)
        {
            for(int I=0;I<5;++I)
            {
                const double A=BianCase::Rad(.2*I);
                W.Oval(O+BianCase::Polar(.63*R,A,.0),{R*.56,.326*R,.081*R},Dye,7,3,Yaw(A+.12));
            }
            W.Oval(O+FVector(0.,0.,.044*R),{.293*R,.293*R,.116*R},Gold,8,4);
        }

        // Thin cut metal on both the front rails and lid. Recesses stay
        // clear of the opening and the swinging handle.
        void Ferrules(FHandwork& Base,FHandwork& Lid,const FFinish& Trim)
        {
            for(double S:{-1.,1.})
            {
                for(double D:{-1.,1.})
                {
                    for(double Z:{9.71,29.22})Base.Box({D*20.61,S*26.38,Z},{.267,4.82,.575},Trim);
                    Base.Box({D*20.61,S*29.19,18.911},{.252,.676,9.61},Trim);
                    for(double Z:{13.,17.,21.,25.})
                        Base.Oval({D*20.906,S*29.19,Z},{.243,.517,.517},Light,7,4);
                }
                for(double X:{-32.62,-9.16})Lid.Box({X,S*29.03,9.013},{5.81,.411,.211},Trim);
            }
            for(double Z:{11.536,27.818})
                Base.Box({-20.558,.0,Z},{.176,18.611,.19},Trim);
        }
    }

    void Lacquer(FHandwork& Base,FHandwork& Lid,const FTrunk& Box)
    {
        // The panel is below the carrier pad. An empty top rail leaves
        // all four corners of the lining visible after the chest opens.
        const FFinish Satin(Box.Silk,.04f,.534f);
        const FFinish Burnish(Box.Strap,.53f,.34f);
        Ferrules(Base,Lid,Gold);
        for(int I=0;I<22;++I)
            Base.Box({0.,-27.64+2.637*I,29.58},{17.444,1.312,.061},
                Satin.Tone(.928f+.179f*FMath::Sin(I*.63f)));
        for(double S:{-1.,1.})for(double D:{-1.,1.})
        {
            Sprig(Base,{S*11.789,D*23.74,29.727},2.187,Light);
            if(S>0.)Base.Box({15.193*D,0.,29.652},{.13,27.47,.042},Gold);
            if(D>0.)Base.Box({0.,27.44*S,29.652},{14.99,.105,.042},Gold);
            // Side flanges riveted to the front uprights.
            Base.Box({20.614*D,16.88*S,19.311},{.263,.32,8.06},Gold);
        }
        // A low enamel boss and seven separate motifs suit the different
        // owners. Artwork lies below the edges of the side straps.
        for(int I=0;I<2;++I)
        {
            const double Size=18.109-I*1.11;
            const FFinish& Trim=I==0?Gold:Burnish;
            for(double D:{-1.,1.})
            {
                Lid.Box({-20.84,D*Size,9.03},{Size,.179,.083},Trim);
                Lid.Box({-20.84+D*Size,.0,9.03},{.179,Size,.083},Trim);
            }
        }
        for(double S:{-1.,1.})
        {
            const FVector Centre(-20.84,S*13.415,9.195);
            const auto At=[&](double X,double Y,double Z=.0){return Centre+FVector(S*X,S*Y,Z);};
            if(Box.Mark==TEXT('脂'))
            {
                Lid.Wire({At(-15.,-1.),At(-10.,1.),At(-3.,-1.29),At(0.,0.),At(4.,1.53),At(9.,.84),At(14.,1.52)},.176,Light);
                for(double D:{-1.,1.})
                {
                    Sprig(Lid,At(8.35*D,.144,.161),3.159,D>0?Pearl:Gold);
                    Lid.Oval(At(13.2*D,-.37,.07),{2.39,.725,.205},Blue,8,3,Yaw(-D*.74));
                }
            }
            else if(Box.Mark==TEXT('戏'))
            {
                const auto& Face=S>0?Light:Red;
                const auto& Lace=S>0?Ink:Pearl;
                Lid.Oval(Centre,{4.83,3.535,.253},Face,13,4);
                for(double D:{-1.,1.})
                {
                    Lid.Oval(At(.8,1.526*D,.24),{1.212,.754,.12},Lace,8,4,Yaw(.11*D));
                    Lid.Oval(At(.77,1.41*D,.351),{.463,.376,.13},Ink,6,3);
                    Lid.Wire({At(5.,3.*D),At(11.,.34*D),At(12.,2.*D),At(9.,2.5*D)},.224,Gold);
                    Lid.Wire({At(-6.,1.4*D),At(-13.,3.5*D),At(-14.,1.6*D),At(-9.,.33*D)},.214,Gold);
                }
                Lid.Wire({At(-2.15,1.5,.312),At(-2.17-S*.74,.0,.333),At(-2.15,-1.5,.312)},.22,Lace);
                if(S<0)Lid.Oval(At(-.451,2.,.31),{.49,.219,.142},Light);
            }
            else if(Box.Mark==TEXT('雨'))
            {
                for(int V=0;V<3;++V)for(int I=0;I<6;++I)
                {
                    FVector P=At(-14.62+4.94*I+(V%2)*1.5,-3.03+1.79*V);
                    for(int K=1;K<=7;++K)
                    {
                        const double T=UE_DOUBLE_PI*K/7.;
                        const FVector Q=At(-12.15+4.94*I+(V%2)*1.5-2.47*FMath::Cos(T),-3.03+1.79*V+2.24*FMath::Sin(T));
                        Lid.Rod(P,Q,.155,.149,V==1?Light:Gold,5,false);P=Q;
                    }
                }
            }
            else if(Box.Mark==TEXT('歌'))
            {
                Lid.Hoop(Centre,2.946,.347,Gold,18);
                for(int I=0;I<10;++I)
                    Lid.Rod(Centre,Centre+BianCase::Polar(3.244,.6283*I,.0),.267,.16,Light,5);
                for(double D:{-1.,1.})
                {
                    Lid.Oval(At(9.*D,.22),{3.11,2.72,.251},Light,15,5);
                    Lid.Oval(At(9.*D+.53,-.37,.26),{3.111,2.64,.115},FFinish(Box.Enamel),16,4);
                }
            }
            else if(Box.Mark==TEXT('雁'))
            {
                for(int I=0;I<3;++I)
                {
                    const double X=(I-1.)*9.26,Y=(I==1?1.33:-.87);
                    Lid.Wire({At(X-4.,Y+.34),At(X-2.,Y+1.115),At(X,Y-.86),
                        At(X+1.65,Y+1.38),At(X+4.,Y+.23)},.34,I==1?Light:Gold);
                    Lid.Oval(At(X,Y-.825),{.492,1.363,.235},Gold,7,3);
                }
                Lid.Box({-20.84+S*5.08,0.,9.349},{.41,16.76,.197},Russet);
            }
            else if(Box.Mark==TEXT('绣'))
            {
                for(double D:{-1.,1.})
                {
                    Lid.Oval(At(2.26,D*1.57),{3.39,1.24,.246},Gold,9,3,Yaw(.366*D));
                    Lid.Oval(At(-1.59,D*1.31),{2.28,1.251,.27},Light,9,4,Yaw(-.492*D));
                    Lid.Wire({At(3.,.0),At(8.,3.186*D),At(14.,D*1.529),At(9.,.11*D)},.18,Pearl,6);
                    Lid.Wire({At(-1.,.0),At(-7.,2.65*D),At(-13.,.21*D)},.22,Gold,5);
                    Lid.Oval(At(3.45,D*2.13,.19),{.83,.59,.166},Russet,7,4);
                }
                Lid.Oval(Centre+FVector(.0,.0,.242),{3.25,.359,.341},Dark,8,4);
            }
            else
            {
                for(int I=0;I<5;++I)
                {
                    const double X=I*6.-12.;
                    Lid.Rod(At(X-2.96,.0),At(X+2.96,.0),.61,.501,Reed,7);
                    Lid.Rod(At(X-2.63,.0),At(X-2.36,.0),.734,.745,Light,7);
                    for(double D:{-1.,1.})
                        Lid.Oval(At(X+.3,D*1.66),{2.476,.641,.235},D>0?Gold:Blue,9,3,Yaw(.627*D));
                }
            }
        }
    }

    namespace
    {
        void Enamel(FHandwork& W,FVector P,double Radius,const FFinish& Glaze,const FFinish& Contents)
        {
            const double R=Radius;
            W.Turn(P,{{0.,0.,.0},{R*.567,R*.567,.0},{R*.63,R*.63,.201*R},{R,R,.441*R},
                {R,R,.626*R},{R*.93,R*.93,.624*R},{R*.754,R*.754,.34*R},{.0,.0,R*.29}},Glaze,18);
            W.Hoop(P+FVector(.0,.0,.635*R),.969*R,.054*R,Gold,18);
            W.Oval(P+FVector(.0,.0,.437*R),{.826*R,.826*R,.091*R},Contents,15,4);
        }

        void Board(FHandwork& W,double Depth,double Width,const FFinish& Coat)
        {
            W.Box({.0,.0,28.98},{Depth,Width,1.156},Coat);
            for(double S:{-1.,1.})
            {
                W.Box({.0,(Width-.796)*S,29.361},{Depth,.331,.821},Coat.Tone(1.47f));
                W.Box({S*(Depth-.643),.0,29.781},{.215,Width-.296,.376},Cord);
            }
        }

        void Trestles(FHandwork& W,double Spread,const FFinish& Coat)
        {
            for(double S:{-1.,1.})
            {
                for(double D:{-1.,1.})W.Rod({D*13.111,Spread*S,.183},{D*9.512,Spread*S,27.811},2.201,1.724,Coat,7);
                W.Box({.0,Spread*S,24.434},{13.71,1.801,3.552},Coat);
                W.Box({.0,Spread*S,5.12},{12.68,1.014,1.411},Coat.Tone(.814f));
                W.Rod({11.27*S,Spread,12.71},{11.27*S,-Spread,12.71},1.31,1.31,Coat,9);
            }
        }
        void PaperRoll(FHandwork& W,FVector P,double Radius,const FFinish& Wrap,double Size=11.72)
        {
            const FVector X=FVector::XAxisVector;
            W.Rod(P-X*Size,P+X*Size,Radius,Radius,Wrap,14);
            W.Rod(P-.756*X,P+.756*X,Radius+.13,Radius+.13,Gold,14);
            for(double Side:{-1.,1.})
            {
                const FVector End=P+X*(Side*Size);
                W.Rod(End,End+X*Side*.61,Radius*.847,Radius*.845,Pearl,14);
                W.Rod(End+X*Side*.611,End+X*Side*1.66,Radius*.365,Radius*.363,Plum,10);
            }
        }
        void Sheaf(FHandwork& W,FVector P,int Total)
        {
            for(int I=0;I<Total;++I)
            {
                const FQuat Lay=Yaw(FMath::Cos(I*3.417)*.123);
                const FVector Centre=P+FVector(.0,0.,I*2.209);
                W.Box(Centre+FVector(.0,.0,1.041),{9.534,6.873,.971},Pearl.Tone(.787f),Lay);
                const auto& Cloth=I%2?Blue:Russet;
                for(double Z:{.091,2.095})
                    W.Box(Centre+FVector(.0,.0,Z),{9.706,7.,.108},Cloth,Lay);
                W.Box(Centre+Lay.RotateVector({.0,6.801,1.088}),{9.706,.343,1.091},Cloth.Tone(.71f),Lay);
            }
        }
        void Reeds(FHandwork& W,double Side,double Height)
        {
            for(int I=0;I<4;++I)
            {
                const auto A=FVector(-4.1+2.6*I,Side,Height);
                const auto Tip=A+FVector(7.-4.*I,1.617*FMath::Sin(I*3.23),19.684+I*3.378);
                W.Rod(A,Tip,.498,.541,I%2?Plum:Gold,8);
                W.Rod(Tip,Tip+FVector(.0,.0,.975),.744,.757,Dark,7);
                W.Rod(Tip+FVector(.0,.0,.92),Tip+FVector(.13,-.3,5.19),1.011,.039,I==2?Ink:Pearl,9);
            }
            const FVector C(.0,Side,Height);
            W.Turn(C,{{.0,.0,.0},{5.492,5.492,.0},{5.256,5.256,13.85},{4.723,4.723,13.848},
                {4.74,4.74,.95},{0.,0.,.98}},Fir,16);
            for(double Z:{2.,11.7,12.582})W.Hoop(C+FVector(.0,.0,Z),5.36,.451,Reed,18);
        }

        void SealCutters(FHandwork& W)
        {
            // Stone seat, rubbed bright on its edges. Two tools and a
            // shallow cinnabar dish stay with the cutter's sign.
            W.Turn(FVector::ZeroVector,{{.0,.0,.0},{21.,25.,.0},{21.,25.,3.88},{18.,22.,6.11},{16.,21.,7.4},
                {16.,21.,22.718},{19.,23.,24.52},{19.,23.,26.58},{0.,0.,26.58}},Stone,8,Yaw(.396));
            W.Box({.0,0.,27.44},{17.756,28.32,1.17},Stone.Tone(1.361f));
            W.Box({0.,0.,29.341},{14.381,25.741,.711},Red);
            W.Box({-16.04,0.,14.713},{.806,12.061,6.4},Dark);
            for(double D:{-1.,1.})
            {
                W.Box({-16.897,0.,14.713+D*5.57},{.221,10.801,.216},Gold);
                BianCase::Glyph(W,D<0?TEXT('汴'):TEXT('京'),{-16.953,D*4.411,14.67},{.0,8.51,.0},{.0,.0,8.51},Light);
            }
            Enamel(W,{1.,18.8,30.102},5.19,Blue,Red);
            for(double X:{-6.,9.76})
            {
                const FVector A(X,-18.,30.93);
                W.Rod(A-FVector(7.6,.6,0.),A+FVector(2.871,.23,0.),.948,.931,Plum,9);
                W.Rod(A+FVector(2.871,.23,0.),A+FVector(6.885,.59,0.),.762,.293,Stone,7);
            }
            W.Box({1.81,-18.171,32.311},{2.611,2.62,2.36},Pearl,Yaw(.286));
            W.Oval({1.95,-18.34,35.237},{1.51,1.51,1.24},Gold);
        }

        void BallStand(FHandwork& W)
        {
            // The old match ball sits inside a splayed bamboo ball creel.
            W.Oval({.0,.0,11.72},{11.428,11.428,11.728},Russet,21,12);
            for(int I=0;I<5;++I)W.Hoop({.0,.0,11.72},11.581,.267,Reed,21,Yaw(I*.6283)*Pitch(UE_DOUBLE_HALF_PI));
            for(int I=0;I<18;++I)
            {
                const double A=BianCase::Rad(double(I)/18.);
                W.Rod(BianCase::Polar(14.176,A,.46),BianCase::Polar(17.51,A+.166,27.718),.684,.872,I%2?Reed:Cord,7);
            }
            for(double Z:{.984,2.716,17.,25.3,26.93})
                W.Hoop({.0,.0,Z},14.537+.1198*Z,.953,Cord,24);
            for(int I=-2;I<=2;++I)
            {
                const double Length=FMath::Sqrt(18.147*18.147-I*I*47.46);
                W.Box({I*6.356,0.,28.816},{3.115,Length,1.238},I%2?FirCut:Fir);
            }
            W.Hoop({.0,.0,30.426},14.101,.56,Cord,24);
            for(int I=0;I<3;++I)W.Oval({4.-4.*I,-11.438,31.099},{1.594,.884,1.001},Reed);
        }

        void Mooring(FHandwork& W,bool Cave)
        {
            const auto& Wood=Cave?Plum:Fir;
            W.Turn(FVector::ZeroVector,{{.0,.0,.0},{16.41,16.41,.0},{15.71,15.71,5.416},
                {13.621,13.621,21.81},{15.401,15.401,26.83},{16.41,16.41,28.6},
                {15.848,15.848,29.91},{.0,.0,29.91}},Wood,19);
            W.Rod({.0,.0,29.931},{.0,.0,30.115},15.74,15.756,FirCut,19);
            for(int I=0;I<19;++I)
            {
                const double A=BianCase::Rad(I/19.);
                W.Rod(BianCase::Polar(16.327,A,.613),BianCase::Polar(14.211,A+.034,20.64),.411,.45,Wood.Tone(.63f),5);
            }
            for(double X:{10.,14.3})W.Hoop({0.,0.,30.093},X,.091,Plum,19);
            for(int I=0;I<(Cave?7:3);++I)
            {
                W.Hoop({0.,0.,5.733+I*2.76},17.-I*.182,1.54,I%2?Cord:Reed,19);
            }
            if(Cave)
            {
                for(int I=0;I<3;++I)
                    W.Hoop({1.,26.41,1.37+2.52*I},10.,1.39,Cord,16);
                W.Wire({{.0,17.84,21.978},{10.,17.5,17.15},{11.4,21.,7.6},
                    {10.07,24.,6.3},{9.4,28.,6.217}},1.43,Reed,8);
            }
            else
            {
                // Rubbings taken at the landing. Discarded casts hang
                // from the string and the ink is in a covered pot.
                for(int I=0;I<6;++I)
                {
                    const FVector At(-17.721+.3*I,-7.205+3.391*I,10.116+.172*I*I);
                    W.Hoop(At,1.459,1.026,Gold,10,Pitch(UE_DOUBLE_HALF_PI));
                }
                W.Wire({{-16.,-10.,13.06},{-18.811,-4.,9.91},{-17.471,2.311,11.611},{-15.28,11.81,16.38}},.291,Red);
                W.Turn({.0,-22.36,.0},{{.0,.0,.0},{4.6,4.6,.0},{7.626,7.626,6.3},
                    {6.01,6.01,11.18},{4.824,4.824,12.7},{.0,.0,13.}},Blue,12);
                W.Rod({.0,-22.36,12.8},{.0,-22.36,14.82},5.627,5.012,Plum);
                W.Oval({.0,-22.36,15.74},{1.893,1.893,1.838},Fir);
            }
        }
        void Tea(FHandwork& W)
        {
            Trestles(W,18.,Fir);
            Board(W,16.,25.91,Plum);
            W.Box({.0,.0,7.543},{9.51,16.23,1.974},FirCut);
            Sheaf(W,{.0,3.,9.577},4);
            Enamel(W,{2.84,18.4,30.149},5.084,Pearl,FirCut);
            W.Hoop({-5.,-16.,30.153},4.513,.216,FirCut,14);
            W.Oval({-8.,-20.7,30.199},{1.484,1.004,.071},FirCut,7,4);
            PaperRoll(W,{6.43,-20.,31.86},1.717,Reed,7.18);
        }

        void Porcelain(FHandwork& W)
        {
            // Turned rosewood, brass rings and six cloud feet.
            W.Turn(FVector::ZeroVector,{{.0,.0,.0},{14.,14.,.0},{18.,18.,3.48},{17.,17.,5.476},{9.,9.,8.04},
                {6.,6.,11.5},{6.,6.,18.32},{9.78,9.78,21.635},{15.1,15.1,23.87},
                {17.6,17.6,27.99},{18.391,18.391,30.021},{.0,.0,30.021}},Plum,30);
            for(int I=0;I<6;++I)
            {
                const double A=BianCase::Rad(I/6.);
                FVector P=BianCase::Polar(16.,A,4.2);
                for(int J=1;J<=12;++J)
                {
                    const double F=J/12.;
                    const FVector K=BianCase::Polar(16.-FMath::Sin(UE_DOUBLE_PI*F)*6.431,A+.26*F,4.2+22.1*F);
                    W.Rod(P,K,1.52,1.52,Fir,7,false);P=K;
                }
                W.Oval(BianCase::Polar(17.54,A,3.783),{2.432,2.318,3.771},Gold,7,4);
            }
            for(double H:{9.41,20.327})W.Hoop({.0,.0,H},8.328,.597,Gold,22);
            W.Hoop({.0,.0,27.57},17.526,.696,Gold,28);
            W.Rod({.0,.0,30.026},{.0,.0,30.277},15.127,15.127,Ink,26);
            W.Hoop({.0,.0,30.353},13.993,.323,Light,28);
            for(int I=0;I<7;++I)Sprig(W,BianCase::Polar(12.17,I*UE_DOUBLE_TWO_PI/7.,30.355),1.027,Light);
        }
        void Writing(FHandwork& W)
        {
            for(double X:{-11.,11.})for(double Y:{-24.,24.})W.Box({X,Y,13.894},{2.46,2.64,13.899},Plum);
            W.Box({.0,.0,18.991},{12.67,26.017,8.84},Fir);
            W.Box({.0,.0,6.771},{12.58,25.11,1.62},Fir);
            Board(W,16.473,32.412,FirCut);
            for(int I=0;I<3;++I)
            {
                const double Y=(I-1)*15.281;
                W.Box({-13.576,Y,19.286},{.771,7.347,6.309},I%2?FirCut:Plum);
                W.Oval({-14.731,Y,20.482},{.617,1.55,1.26},Gold);
                W.Hoop({-15.421,Y,18.913},1.398,.337,Gold,11,Pitch(UE_DOUBLE_HALF_PI));
            }
            for(int I=-4;I<=4;++I)PaperRoll(W,{0.,4.633*I,10.199},2.09,I%2?Reed:Light,7.926);
            Reeds(W,-23.392,30.182);
            W.Box({3.,21.,31.3},{7.712,5.73,1.165},Dark,Yaw(.154));
            W.Oval({5.,21.,32.556},{3.88,3.923,.127},Ink);
            W.Rod({-12.,16.,31.012},{8.,13.127,31.025},.837,.837,Reed,7);
            W.Rod({8.,13.127,31.025},{13.,12.369,31.025},1.04,.071,Ink,9);
        }
        void Prunus(FHandwork& W)
        {
            // A perforated low rock with an oval saucer. A broken spray
            // is laid before the empty vase instead of fixed to its neck.
            W.Turn(FVector::ZeroVector,{{0.,0.,.0},{15.51,21.,.0},{19.5,25.,3.91},
                {16.,21.,8.277},{.0,.0,8.277}},Stone,8,Yaw(-.117));
            for(int I=0;I<4;++I)
            {
                const double A=BianCase::Rad((I+.468)/4.);
                W.Oval(BianCase::Polar(11.,A,13.486),{7.15+I*.57,6.643+I*.328,9.776},Stone.Tone(.74f+I*.118f),11,6,Yaw(A*.378));
            }
            W.Turn({.0,.0,20.85},{{0.,0.,0.},{12.,13.,.0},{18.,21.,4.68},{18.4,21.8,6.13},{.0,.0,6.36}},Stone,9);
            W.Turn({.0,.0,26.88},{{0.,0.,0.},{12.,15.,.0},{17.99,21.9,1.52},{17.8,22.,3.298},{.0,.0,3.31}},Dark,24);
            W.Wire({{-7.2,-16.7,30.643},{-11.6,-11.71,30.63},{-10.72,-3.,30.736},
                    {-13.,6.2,30.713},{-11.,12.17,30.531}},.459,Plum);
            for(FVector P:{FVector(-11.,10.41,31.02),FVector(-12.,4.3,30.76),FVector(-9.54,-9.831,31.11),
                FVector(-6.1,-16.56,31.24),FVector(2.,15.63,30.44)})
                Sprig(W,P,2.38,P.Y>7.?Red:Pearl);
        }

        void Clapper(FHandwork& W)
        {
            const FFinish Bronze(0x897552,.38f,.39f);
            for(int I=0;I<5;++I)
            {
                const double Width=I%2?15.48:19.62;
                W.Turn({.0,.0,I*5.554},{{.0,.0,.0},{Width,Width,.0},{Width,Width,3.213},
                    {Width-1.,Width-1.,5.58},{.0,.0,5.58}},Stone.Tone(.627f+I*.096f),8,Yaw(.399));
            }
            W.Box({.0,.0,28.94},{19.16,27.217,1.192},Stone);
            W.Box({.0,.0,30.152},{16.42,16.5,.091},Pearl);
            for(double S:{-1.,1.})
            {
                const double Y=20.672*S;
                const auto C=FVector(.0,Y,30.23);
                W.Turn(C,{{.0,.0,.0},{6.291,6.291,.0},{6.661,6.661,.81},{5.13,5.13,2.871},
                    {4.,4.,9.763},{2.,2.,11.441},{0.,0.,11.441}},Bronze);
                W.Hoop(C+FVector(.0,0.,11.45),2.182,.72,Gold,11,Pitch(UE_DOUBLE_HALF_PI));
                W.Hoop(C+FVector(.0,.0,3.5),5.083,.286,Gold,14);
                W.Wire({C+FVector(-1.,0.,13.86),C+FVector(-8.,0.,3.),C+FVector(-13.,0.,.31),
                    C+FVector(-20.,0.,.31),C+FVector(-20.,0.,-12.)},.393,Red);
                W.Rod({-20.,Y,19.123},{-20.,Y,9.145},.719,1.921,Russet);
                W.Oval({-20.,Y,19.482},FVector(1.216),Gold);
            }
        }

        void Carpentry(FHandwork& W)
        {
            Trestles(W,21.,Fir);
            Board(W,16.074,32.627,FirCut);
            W.Box({-1.,19.4,33.169},{9.187,3.763,2.964},Reed,Yaw(-.124));
            W.Box({1.,19.4,36.448},{2.357,2.916,.528},Ink,Pitch(-.887));
            W.Rod({-9.,-17.,31.51},{8.,-21.4,31.57},1.356,1.357,Russet,10);
            W.Box({-9.56,-16.97,31.48},{2.932,1.577,1.31},Gold,Yaw(-.201));
            for(int I=0;I<7;++I)
            {
                const double Y=-8.+4.6*I;
                W.Oval({-11.547-.35*(I%3),Y,30.343},{2.67,.669,.253},Pearl,7,3,Yaw(.88*I));
            }
            for(int I=0;I<6;++I)
                W.Rod({6.922-I*2.8,-27.62,.771},{12.29-I*4.37,27.11,.842},.753,.717,Cord,7);
            for(double S:{-1.,1.})
                W.Hoop({.0,-17.,1.646+.738*S},5.4,.758,Red,14);
        }
    }

    void SwordCase(FHandwork& B,FHandwork& L,const FTrunk& Box)
    {
        // The guard is almost twenty centimetres across. Lay the whole
        // weapon broadside on silk and reinforce the box at two more points.
        const FFinish Ebony(Box.Wood),Jet(Box.Enamel),Bronze(Box.Strap,.48f,.39f),Pad(Box.Silk);
        const FFinish Cinnabar(0x95382A),DarkBrass(0xA77B4E,.368f,.369f);
        B.Box({0.,0.,16.014},{20.,74.,12.991},Ebony);
        B.Box({0.,0.,29.14},{17.995,71.781,.41},Pad);
        for(int I=0;I<47;++I)
            B.Box({0.,-69.+I*3.,29.558},{17.733,1.47,.082},
                Pad.Tone(.81f+.125f*FMath::Sin(I*.687f)));
        for(double D:{-1.,1.})
        {
            B.Box({D*19.,.0,29.864},{1.343,74.11,2.031},Jet);
            B.Box({0.,D*73.,29.864},{20.,1.334,2.031},Jet);
            B.Box({D*15.92,.0,29.681},{.132,70.138,.084},Gold);
            B.Box({0.,D*69.989,29.681},{15.91,.152,.084},Gold);
            for(double S:{-1.,1.})Sprig(B,{D*11.8,S*65.7,29.737},2.42,Gold);
            for(double Z:{4.265,28.883,31.212})
            {
                B.Box({D*20.,.0,Z},{.792,74.882,.664},Bronze);
                B.Box({.0,D*74.,Z},{20.45,.681,.664},Bronze);
            }
            for(double Y:{30.,64.49})
            {
                B.Box({.0,D*Y,3.11},{19.71,3.913,3.11},Ebony);
                B.Box({.0,D*Y,2.575},{20.,4.112,.307},DarkBrass);
                for(double S:{-1.,1.})
                {
                    B.Box({S*20.,D*Y,17.317},{1.021,1.895,14.551},Bronze);
                    for(double Z:{7.,12.,22.,27.})B.Oval({S*21.09,D*Y,Z},{.516,.897,.885},DarkBrass,9);
                }
                L.Box({-20.84,D*Y,8.756},{21.493,1.899,.635},Bronze);
                L.Box({-42.,D*Y,4.26},{.58,1.861,4.231},Bronze);
                for(int I=0;I<5;++I)L.Oval({-38.267+I*8.77,D*Y,9.54},{.72,.72,.417},Gold,7,5);
                L.Rod({0.,D*Y-3.,0.},{0.,D*Y+3.,0.},1.479,1.479,DarkBrass);
            }
            L.Box({-20.84,D*73.13,4.382},{20.94,1.782,4.266},Bronze);
            L.Box({-20.84,D*69.732,8.85},{18.398,.182,.115},Gold);
            L.Box({-20.84+D*18.313,0.,8.85},{.171,69.914,.115},Gold);
            for(double Z:{-1.,1.})
                L.Box({-20.84+D*16.93,Z*47.365,8.817},{.172,13.91,.092},Gold);
            // Inside the lid there is a wave and a border of clouds.
            L.Box({-20.84+D*17.44,0.,.002},{.247,70.04,.162},DarkBrass);
            L.Box({-20.84,D*69.726,.002},{17.5,.242,.162},DarkBrass);
            for(int I=0;I<5;++I)
            {
                const double Y=D*(19.+9.21*I);
                const double X=-20.84;
                L.Wire({{X-4.,Y-3.67,-.18},{X-1.5,Y-3.1,-.18},{X+1.39,Y,-.18},
                     {X-1.63,Y+2.35,-.18},{X-1.93,Y+1.,-.18}},.289,DarkBrass);
                L.Wire({{X+.2,Y-3.02,-.216},{X+3.36,Y,-.216},{X+1.34,Y+3.12,-.216}},.156,Gold);
            }
            L.Wire({{-20.84+6.01*D,-61.31,8.915},{-20.84+5.989*D,61.31,8.915}},.422,Cinnabar);
        }
        L.Box({-20.84,0.,4.39},{20.94,73.69,4.278},Jet);
        L.Box({-20.84,0.,.531},{21.,72.21,.45},Ebony);
        B.Box({-20.83,.0,25.937},{.611,3.843,5.57},Gold);
        B.Box({-21.71,.0,26.093},{.471,2.291,3.341},Ink);
        L.Box({-42.041,.0,4.412},{.912,4.181,4.347},Gold);
        L.Hoop({-42.97,.0,1.784},2.191,.827,Gold,16,FQuat(FVector::YAxisVector,UE_DOUBLE_HALF_PI));
        for(double Z:{-.4,9.644})
        {
            L.Box({-20.84,0.,Z},{6.311,6.311,.718},DarkBrass,Yaw(.78539816));
            const double D=Z<0.?-1.:1.;
            L.Box({-20.84,0.,Z+D*.63},{5.71,5.71,.243},Ink,Yaw(.78539816));
            BianCase::Glyph(L,Box.Mark,{-20.84,.0,Z+D*.964},{.0,9.421,.0},{D*9.421,.0,.0},Light);
        }
        for(int I=0;I<3;++I)
        {
            const double X=-20.84+8.231*(I-1.),Y=I==0?-45.23:I==1?19.251:41.898;
            const double D=I==1?-1.:1.;
            L.Wire({{X-3.*D,Y-7.,9.614},{X+2.*D,Y-3.77,9.614},{X-2.*D,Y,9.614},
                    {X+2.*D,Y+4.21,9.614},{X,Y+7.48,9.614}},.706,Gold);
            L.Oval({X-D*2.44,Y,9.672},{2.542,.87,.631},Light,9);
        }
    }

    void RainCape(FHandwork& W)
    {
        // A travel bundle rather than a tiny figure standing in a trunk.
        // Rolled bamboo-green silk, four tiers of reeds under a tied cord.
        const FFinish ReedGrass(0x71866C),Deep(0x35524B),Green(0x50746A);
        for(int I=0;I<3;++I)
        {
            const double H=1.726+2.646*I;
            W.Box({0.,0.,H},{12.813,19.482,1.339},Green.Tone(.7f+.187f*I));
            for(double D:{-1.,1.})
            {
                W.Rod({-12.714,18.977*D,H},{12.714,18.977*D,H},1.369,1.369,Deep,12);
                W.Rod({12.765*D,-19.387,H},{12.765*D,19.387,H},1.4,1.424,Green,10);
                W.Rod({12.877*D,18.859,H},{12.877*D,18.152,H},1.411,1.416,Gold,10);
            }
        }
        for(int Row=0;Row<4;++Row)
            for(int K=0;K<53;++K)
            {
                const double Y=-18.72+K*.716,H=8.442+.379*Row;
                const double X=-5.841+Row*5.939;
                const double P=K*.837+Row*3.313;
                W.Rod({X,Y,H},{X-8.343-FMath::Sin(P*3.79),Y+.443*FMath::Cos(P),H-.362},
                    .441,.171,ReedGrass.Tone(.894f+.28f*FMath::Sin(P)*FMath::Cos(P*2.357f)),5);
            }
        for(double D:{-1.,1.})
        {
            const double Y=D*10.179;
            W.Wire({{-14.403,Y,.211},{-14.406,Y,8.141},{-13.221,Y,9.38},
                {11.541,Y,10.331},{14.633,Y,8.473},{14.633,Y,.218}},.631,Cord);
            W.Wire({{.0,.0,10.319},{D*3.59,D*5.413,10.571},{D*3.421,D*3.443,11.095},
                {D*-.221,D*.299,11.171},{2.47*D,-D*4.76,10.857}},.516,Cord);
            W.Rod({-14.311,Y,9.387},{14.331,Y,10.232},.291,.291,Light,7);
        }
        W.Wire({{.0,-10.541,10.114},{.0,10.671,10.114}},.723,Cord);
    }

    void Place(FHandwork& Base,const FString& Key)
    {
        if(Key==TEXT("WellSeal"))SealCutters(Base);
        else if(Key==TEXT("GourdCap"))BallStand(Base);
        else if(Key==TEXT("CopperRub"))Mooring(Base,false);
        else if(Key==TEXT("Splice"))Mooring(Base,true);
        else if(Key==TEXT("SleeveNote"))Tea(Base);
        else if(Key==TEXT("TwoInks"))Writing(Base);
        else if(Key==TEXT("PlumVase"))Prunus(Base);
        else if(Key==TEXT("TowerPoem"))Clapper(Base);
        else if(Key==TEXT("CraneCup"))Porcelain(Base);
        else if(Key==TEXT("RedFish"))Carpentry(Base);
        check(!Base.P.IsEmpty());
    }
}
