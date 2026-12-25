// Included inside River::Testimony's anonymous namespace.
// These are the witnesses' belongings, not duplicates of the satchel rewards.
void Rubbing(FHandwork& H)
{
    // A small, creased proof of the proposed inscription. The attached
    // charcoal claim, with the actual signatures, stays with the mason.
    const FFinish Paper(0xdec594),Leaf(0xf1dcad),Ink(0x28201a),Vermilion(0x913829);
    H.Box({0.,-.133,0.},{14.25,.108,10.81},0x806044);
    H.Box({0.,.022,-.12},{14.21,.074,10.61},Paper);
    H.Box({-.11,.157,.09},{14.14,.079,10.69},Leaf);
    for(double D:{-1.,1.})
    {
        H.Box({.0,.249,D*9.94},{13.41,.012,.08},Ink);
        H.Box({.0,.251,D*9.63},{13.13,.012,.039},Ink);
        H.Box({D*13.36,.249,0.},{.074,.012,9.94},Ink);
        H.Box({D*13.04,.251,0.},{.036,.012,9.63},Ink);
        H.Box({D*6.19,.249,.0},{.023,.009,10.62},Paper);
        H.Box({D*6.24,.248,.0},{.021,.009,10.5},0xf7e6c7);
    }
    // Classical vertical columns, from the same sentence as the satchel
    // copy. The red stroke points the eye to the one disputed clause.
    for(int32 I=0;I!=5;++I)
        BianCase::Glyph(H,TEXT("无一人遇难")[I],{-2.42,.293,(2.-I)*3.64},{4.61,0.,0.},{0.,0.,3.96},Ink);
    for(int32 I=0;I!=7;++I)
        BianCase::Glyph(H,TEXT("邹氏义救十二户")[I],{3.25,.293,(3.-I)*2.53},{2.89,0.,0.},{0.,0.,2.6},Ink);
    H.Box({9.61,.265,.01},{2.26,.019,8.12},Ink);
    H.Box({9.61,.296,.01},{2.08,.009,7.96},Leaf);
    for(int32 I=0;I!=4;++I)
        BianCase::Glyph(H,TEXT("义士碑样")[I],{9.61,.334,(1.5-I)*3.67},{3.36,0.,0.},{0.,0.,3.66},Ink);
    H.Rod({.25,.283,9.04},{.34,.314,-7.5},.063,.165,Vermilion,6);
    H.Rod({.34,.314,-7.5},{.46,.31,-8.98},.183,.026,Vermilion,6);
    H.Box({-9.76,.258,-6.36},{2.13,.031,2.15},Vermilion);
    H.Box({-9.76,.304,-6.36},{1.93,.019,1.94},Leaf);
    BianCase::Glyph(H,TEXT('印'),{-9.76,.36,-6.36},{3.83,0.,0.},{0.,0.,4.},Vermilion);
    for(int K=0;K<4;++K)
        H.Oval({11.74+.67*FMath::Cos(double(K)),.289,-8.4+.29*K},{.31,.046,.18},0x9e7953,7,5);
}

void InkPad(FHandwork& H)
{
    // Lacquer lid, bronze rims and an inlaid eight-petal flower.
    H.Turn(FVector::ZeroVector,{{0.,0.,-3.5},{3.4,3.4,-3.5},{4.36,4.36,-3.1},{4.64,4.64,-2.82},
        {5.8,5.8,-1.85},{6.47,6.47,-.57},{6.51,6.51,.48},{6.18,6.18,1.67},{4.52,4.52,2.8},
        {3.97,3.97,3.18},{2.08,2.08,3.48},{0.,0.,3.5}},FFinish(0x7d2018,.17f,.39f),40);
    H.Hoop({0.,0.,-.11},6.431,.142,0x301616,44);
    H.Hoop({0.,0.,-.36},6.411,.085,Rim,44);
    H.Hoop({0.,0.,.18},6.412,.107,Rim,44);
    H.Hoop({0.,0.,2.87},4.41,.122,Rim,40);
    H.Hoop({0.,0.,3.2},3.8,.074,0xe3c68e,40);
    for(int I=0;I<8;++I)
    {
        const FQuat A(FVector::ZAxisVector,I*.25*UE_DOUBLE_PI);
        H.Oval(A.RotateVector(FVector(2.,0.,3.44)),{1.31,.48,.103},Rim,10,5,
            A*FQuat(FVector::YAxisVector,.109));
    }
    H.Oval({0.,0.,3.5},{.79,.79,.217},0x407270,12,6);
}

void RedSilk(FHandwork& H)
{
    // Wrapped ends broad enough to pinch, loose dyed silk between.
    const FFinish Rust(0x91271e),Red(0xd43526),Coral(0xed6543);
    for(int J=0;J<15;++J)
    {
        auto Strand=[&](double T)
        {
            const double U=FMath::Sin(UE_DOUBLE_PI*T);
            return FVector((T-.5)*11.4,U*(.32*FMath::Sin(1.7*J+6.*T)+.18),
                (-1.66+J*.12)*U+.257*FMath::Cos(16.*T+J));
        };
        for(int I=0;I<12;++I)
            H.Rod(Strand(I/12.),Strand((I+1)/12.),.113,.106,J%4?J%2?Rust:Red:Coral,6,false);
    }
    for(double D:{-1.,1.})
    {
        H.Oval({D*5.45,0.,0.},{1.52,1.06,1.52},Red,16,10);
        for(int J=0;J<4;++J)
        {
            const double X=D*(4.48+J*.39);
            H.Rod({X,.81,-1.04},{X+D*.447,1.,1.04},.147,.138,J%2?Rust:Coral,6);
        }
        for(int J=0;J<7;++J)
        {
            const double X=D*(4.41+J*.185),Y=.18*FMath::Cos(J*8.);
            H.Wire({{X,Y,-.88},{X-D*.23,Y+.32,-1.64},{X+D*.73,Y+.11,-2.62-.141*J},
                    {X+D*(.45+.29*FMath::Cos(double(J))),Y+.24,-3.13-.32*((5*J+1)%7)}},
                    J%2?.132:.081,J%2?Red:Rust,5);
        }
    }
}

void PalmLines(FHandwork& H)
{
    static constexpr int16 Patch[][10]={
#include "RiverPalmLines.inl"
    };
    const FFinish Tone[]={FFinish(0x965f49),FFinish(0xe0b387),FFinish(0xb07c57)};
    for(const auto& T:Patch)
    {
        auto Vertex=[&](int I){return FVector(double(T[I]),double(T[I+1]),double(T[I+2]))*.01;};
        const auto A=Vertex(0),B=Vertex(3),C=Vertex(6);
        H.Triangle(A,B,C,(C-A).Cross(B-A),Tone[T[9]]);
    }
}


// Jin uses a wooden hairpin to follow the sentence. The head stays next
// to her actual contact on the paper, and the tip clears the relief ink.
void Indicate(FVisitor& N,FVector Edge,double Phase)
{
    if(!N.Leaf)
    {
        FHandwork H;
        const FFinish Pear(0x693824),Band(0xbd8847,.64f,.34f),Lacquer(0x9c231c,.19f,.36f);
        H.Rod({-2.58,0.,0.},{6.85,0.,0.},.283,.184,Pear,10);
        H.Rod({6.85,0.,0.},{9.13,0.,0.},.185,.139,Band,9);
        H.Rod({9.13,0.,0.},{10.01,0.,0.},.172,.047,Lacquer,9);
        for(double X:{-2.43,-1.33,-.87,.89,1.17})
            H.Rod({X-.081,0.,0.},{X+.081,0.,0.},.294,.302,Band,9);
        H.Oval({-2.86,0.,0.},{.62,.55,.55},Lacquer,11,7);
        H.Oval({-3.41,0.,0.},{.26,.28,.28},Band,9,6);
        H.Wire({{-.46,-.21,0.},{-.51,-.52,.0},{-.44,-1.01,.03},{-.27,-1.13,.0}},.115,0x7a2a21,6);
        N.Leaf=H.Make(N.Body->GetOwner(),N.Tool);
        N.Leaf->SetLightingChannels(true,false,true);
    }
    if(!N.Leaf->IsVisible())N.Leaf->SetVisibility(true);
    const FVector Pivot(Edge.X-.34,.71,Edge.Z);
    N.Leaf->SetRelativeLocationAndRotation(Pivot,FQuat(FVector::YAxisVector,Phase));
}

// The pose and the marks have different jobs. Hands can be constrained by
// the forearm limits. The marks follow the solved hand, even as he startles.
void OpenPalm(ARiverEaves& Hall,FVisitor& N,float Emphasis,float Presence,float Reveal)
{
    if(N.Tool && N.Tool->IsVisible()!=(N.Flinch<=0.f))N.Tool->SetVisibility(N.Flinch<=0.f);
    if(N.Flinch>0.f)return;
    const double Breath=FMath::Sin(1.86*(Hall.GetWorld()->GetTimeSeconds()+N.Phase));
    // Work in the hand's bind frame. The near edge of the palm rests on
    // the opposite hand first. Then he shifts the weight, rolls the wrist
    // outwards, and settles the thumb side onto the fingertips.
    const double U=Reveal;
    const double Slip=4.*U*(1.-U);
    const double Attend=Presence;
    const double Show=(.21*Attend+.34*Emphasis)*(1.-U)+U*(.67+.33*Emphasis);
    const FQuat Twist(FVector::ZAxisVector,.294-.367*Show+.076*Breath);
    const FQuat Open=(Twist*FQuat(FVector::XAxisVector,.11-.16*Show)).GetNormalized();
    const FVector Pivot(1.4*Breath,26.07+4.69*Show,114.1+7.5*Show+1.08*Breath);
    const FQuat Tilt(-.23823381,.67231338,-.51522549,-.4751653);
    const FQuat Right(-.37777189,.91129402,-.08387458,.14070064);
    const auto In=FRotationMatrix::MakeFromXZ(FVector(-.84,.46,.29),FVector(.09,.78,-.675)).ToQuat();
    const auto A=FQuat::Slerp(In,Tilt,.021*Emphasis);
    const auto B=FQuat::Slerp(In,Tilt,.96+.04*Emphasis);
    const auto Left=FQuat::Slerp(A,B,U);
    const FVector Low(9.,0.,4.93),High(9.,0.,.62);
    const FVector Edge(6.191,-8.212,1.475),Base(5.58,3.568,-1.765);
    const FVector Cup(-11.305,-5.748,-.357),Tip(-18.196,-5.158,.106);
    const auto First=Low+A.RotateVector(Edge)-Right.RotateVector(Cup);
    const auto Last=High+B.RotateVector(Base)-Right.RotateVector(Tip);
    const auto Finger=FMath::Lerp(First,Last,U)+FVector(-1.8*Slip,0.,-.052-2.7*Slip);
    const auto Lift=FMath::Lerp(Low,High,U)+FVector(0.,0.,2.7*Slip);
    N.Motion->Hands[0].Lead(Pivot+Open.RotateVector(Lift),FVector(.584,-.56,-1.),
        (Open*Left).GetNormalized(),1.f,true,FMath::Lerp(Edge,Base,U));
    N.Motion->Hands[1].Lead(Pivot+Open.RotateVector(Finger),FVector(-.615,-.56,-1.),
        (Open*Right).GetNormalized(),1.f,true,FMath::Lerp(Cup,Tip,U));
}
