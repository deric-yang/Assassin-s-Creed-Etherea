// Walk the two dog-leg staircases from the foot, then walk in and out
// of each kitchen and actually address the shopkeepers across the counter.
const FVector Path[]={
    {-9075.,-10669.,246.},{-9075.,-9977.,519.},{-8794.,-9977.,519.},{-8794.,-10752.,793.},
    {-8794.,-9977.,519.},{-9075.,-9977.,519.},{-9075.,-10669.,246.},
    {4254.,13153.,3.},{5154.,13153.,369.},{5109.,14238.,369.},{4222.,14238.,3.},
    {5109.,14238.,369.},{5154.,13153.,369.},{4254.,13153.,3.},
    {-6310.,-8092.,2.},{-6310.,-7207.,19.8},{-6310.,-8077.,2.},
    {-3606.,-7506.,2.},{-3606.,-6638.,19.8},{-3606.,-7506.,2.}};
const auto Drive=[&]()
{
    const int32 N=RouteStep;
    const auto& Goal=Path[N];
    const auto At=P->GetActorLocation()-FVector(0.,0.,92.2);
    const auto Left=Goal-At;
    const bool Begin=N==0 || N==7 || N==14 || N==17;
    if(Begin && RouteAction==0)
    {
        Stand(Goal,(Path[N+1]-Goal).Rotation().Yaw);RouteAction=1;MarkSeconds=T;
        P->StrideOff();
        return;
    }
    const float Age=T-MarkSeconds;
    const auto Label=FString::Printf(TEXT("Walk%02d"),N);
    if(N<7)
    {
        if(N<=1) Scope({-9502.,-10238.,848.},{-8927.,-10239.,525.},81.);
        else if(N<4)Scope({-8970.,-9544.,810.},{-8928.,-10122.,592.},69.);
        else Scope({-8845.,-10641.,969.},{-8950.,-9987.,561.},55.);
    }
    else if(N<14)
    {
        if(N<9)Scope({4265.,13706.,587.},{4924.,13217.,317.},63.);
        else if(N<11)Scope({4660.,14465.,491.},{5094.,13631.,395.},69.);
        else Scope({4164.,13610.,1108.},{4999.,13701.,214.},73.);
    }
    else
    {
        const auto Centre=N<17?FVector(-6310.,-7328.,19.8):FVector(-3606.,-6769.,19.8);
        if(Begin)Scope(Centre+FVector(-159.,-983.,268.),Centre+FVector(6.,-378.,164.),66.);
        else if(N==15 || N==18)Scope(Centre+FVector(-63.,-366.,189.),Centre+FVector(0.,65.,131.),85.);
        else Scope(Centre+FVector(88.,219.,174.),Centre+FVector(-5.,-183.,116.),91.);
    }
    if(Age>.41f)Plate(0,Label);
    if((Begin && Age>.82f) || (!Begin && Left.Size2D()<21. && FMath::Abs(Left.Z)<44.))
    {
        Peak(TEXT("floor_off"),FMath::Abs(Left.Z));
        if(!Begin){Trait(TEXT("walked"));Plate(0,Label+TEXT("End"));}
        RouteStep++;RouteAction=0;MarkSeconds=T;
        return;
    }
    if(!Begin)
    {
        if(Age>8.53f)
        {
            Trait(TEXT("walk_blocked"));Trait(*Label,Left.Size2D());Plate(0,Label+TEXT("Failed"));
            UE_LOG(LogTemp,Warning,TEXT("BAILEY passage %d stopped at %s"),N,*At.ToString());
            RouteStep++;RouteAction=0;MarkSeconds=T;
            return;
        }
        P->AddMovementInput(Left.GetSafeNormal2D(),Left.Size2D()>82.?.763:.46);
    }
};
if(RouteStep<UE_ARRAY_COUNT(Path)){Drive();return;}
const int32 K=RouteStep-UE_ARRAY_COUNT(Path);
if(K<4)
{
    const FVector Greetings[]={{-6333.,-7190.,19.8},{-6359.,-7545.,19.8},
                                    {-3590.,-6626.,19.8},{-3646.,-7092.,19.8}};
    const auto Here=Greetings[K];
    if(RouteAction==0)
    {
        Stand(Here,K==2?0.f:180.f);
        MarkSeconds=T;RouteAction=1;
        return;
    }
    const float Age=T-MarkSeconds;
    const auto Label=FString::Printf(TEXT("Counter%d"),K);
    const double Way=K==2?1.:-1.;
    Scope(Here+FVector(54.*Way,(K%2?189.:-175.),173.),Here+FVector(96.*Way,21.,126.),75.);
    if(RouteAction==1 && Age>.81f)
    {
        P->Use();RouteAction=2;
        Trait(*(Label+TEXT("_near")),P->Crowd->Nearby<0?-1:P->Crowd->Locals[P->Crowd->Nearby].Serial);
    }
    if(Age>1.53f)Plate(0,Label);
    if(Age>1.1f && Age<1.2f)
    {
        if(!P->Crowd->Locals.IsValidIndex(P->Crowd->Current))
        {Finish(false,TEXT("Missing shopkeeper"));return;}
        const auto& N=P->Crowd->Locals[P->Crowd->Current];
        if(N.Serial!=269+K || !N.Voice || N.Key!=N.ReadingKey || N.CastKey==N.ReadingKey || N.Words!=P->Crowd->Subtitle)
        {Finish(false,TEXT("Local kitchen speech mismatch"));return;}
    }
    if(Age>1.f && P->Crowd->Locals.IsValidIndex(P->Crowd->Current))
    {
        const auto& Face=P->Crowd->Locals[P->Crowd->Current];
        if(Face.Serial==269+K && Face.Expression.bFace)
            Peak(*(Label+TEXT("_jaw")),Face.Expression.Sent[0]);
    }
    if(Age>8.45f)
    {
        if(Traits.FindRef(Label+TEXT("_jaw"))<.24)
        {Finish(false,TEXT("Kitchen speech missing jaw motion"));return;}
        if(P->Crowd->Greeted(269+K,269+K))Trait(TEXT("listened"));
        RouteStep++;RouteAction=0;MarkSeconds=T;
    }
    return;
}
Finish(Traits.FindRef(TEXT("walked"))==16 && Traits.FindRef(TEXT("listened"))==4 &&
       !Traits.Contains(TEXT("walk_blocked")) && P->Resets==0,TEXT("Both stairs, both shops and four merchants"));
