// One uninterrupted simulation. Use the normal attack input and weapon
// contact interval. The camera and starting marks only belong to this probe.
if(!P->Garden.IsValid() || P->Garden->Stores!=28){Finish(false,TEXT("No military stores"));return;}
const auto& Wall=City->Companies[0];
const auto& Street=City->Companies[2];
const auto& Lead=City->Sentinels[Street.First];
if(Frame==1)
{
    for(const auto& C:City->Companies)
    {
        for(int I=0;I<5;++I)
        {
            const auto& Man=City->Sentinels[C.First+I];
            if(Man.Style!=(I<2?EGateArm::Sword:I<4?EGateArm::Spear:EGateArm::Lantern)
               || !Man.Body || !Man.Pole || (I<2 && !Man.Shield) || (I==4 && !Man.Lamp))
            {Finish(false,TEXT("Unarmed patrol"));return;}
        }
    }
    Stand(Lead.Here+FVector(408.,0.,0.),180.f);
}
if(T<5.76f)
{
    const auto Here=City->Sentinels[Street.First+4].Here;
    Scope(Here+FVector(574.,-277.,224.),Here+FVector(36.,0.,103.),58.f);
    Plate(.84f,TEXT("Column"));
    Plate(4.93f,TEXT("Passage"));
    if(Once(4.31f))Trait(TEXT("stop"),Street.Travel);
    if(Once(5.51f))Trait(TEXT("drift"),FMath::Abs(Street.Travel-Traits.FindRef(TEXT("stop"))));
    if(Once(5.54f))Trait(TEXT("clearance"),FVector::Distance(Lead.Here,P->GetActorLocation()-FVector(0,0,92)));
}
if(Once(5.76f))Stand({5750.,-8153.,1061.},-90.f);
if(Once(7.42f))Trait(TEXT("restart"),Street.Travel-Traits.FindRef(TEXT("stop")));
if(T>=5.76f && T<8.39f)
{
    if(T<7.25f)
        Scope({4352.,-8024.,1945.},{5750.,-8871.,1356.},54.f);
    else
        Scope({5737.,-8197.,1207.},{5750.,-8899.,1237.},68.f);
    Plate(6.96f,TEXT("Belfry"));
    Plate(8.12f,TEXT("Bell"));
}
if(Once(8.39f))Stand({5750.,7420.,1061.},90.f);
if(T>=8.39f && T<10.97f)
{
    if(T<9.82f)
        Scope({7276.,7148.,2075.},{5750.,8204.,1480.},55.f);
    else
        Scope({5743.,7515.,1213.},{5750.,8201.,1253.},65.f);
    Plate(9.54f,TEXT("Lookout"));
    Plate(10.71f,TEXT("LookIn"));
}
if(Once(10.97f))Stand({5749.,-5409.,1061.},-90.f);
if(T>=10.97f && T<13.32f)
{
    const auto Here=City->Sentinels[Wall.First+4].Here;
    Scope(Here+FVector(173.,573.,304.),Here+FVector(0.,-38.,103.),65.f);
    Plate(11.85f,TEXT("Parapet"));
    Plate(13.12f,TEXT("Turn"));
}
struct FMarkStore { float Time; double X,Y,Yaw; };
constexpr FMarkStore Marks[]={{13.32f,5899.,441.3,0.},{20.83f,5613.,-1914.,180.},
                              {26.46f,5601.,-1315.4,180.},{31.79f,5601.,2226.2,180.},
                              {37.42f,5601.,-5045.,180.}};
for(int J=0;J<UE_ARRAY_COUNT(Marks);++J)
{
    const auto& M=Marks[J];
    const float U=T-M.Time;
    if(U<0.f || U>=(J==0?7.51f:5.63f) || T>=43.05f)continue;
    if(Once(M.Time))
    {
        S->Cancel();
        Stand({M.X,M.Y,1061.},M.Yaw);
    }
    if(Once(M.Time+.94f))P->PointAt();
    if(Once(M.Time+2.31f))P->ReturnBlade();
    const double Side=M.Yaw==0.?1.:-1.;
    const FVector Centre(M.X,M.Y,1061.);
    if(U<2.09f)
        Scope(Centre+FVector(-134.*Side,(J==0?-286.:253.)*Side,171.),Centre+FVector(78.*Side,0.,94.),56.f);
    else
        Scope(Centre+FVector(-135.*Side,605.*Side,354.),Centre+FVector(-63.*Side,0.,81.),59.f);
    constexpr float Times[]={.78f,1.26f,1.68f,1.89f,3.56f,5.12f};
    for(int K=0;K<UE_ARRAY_COUNT(Times);++K)
        Plate(M.Time+Times[K],FString::Printf(TEXT("Raid%d%d"),J,K));
    if(Once(M.Time+2.06f))
    {
        Trait(*FString::Printf(TEXT("hits_%d"),J),P->Garden->LostStores);
        Trait(*FString::Printf(TEXT("alarm_%d"),J),City->Alarms);
    }
    Peak(TEXT("chips"),P->Garden->Loose());
}
if(Once(43.05f)){S->Cancel();Stand({4612.,-387.,1.},0.f);}
int32 Returning=0;
for(int J=0;J<City->Sentinels.Num();++J)
{
    const auto& A=City->Sentinels[J];
    if(A.Alert>0. || A.bReturning)
    {
        if(A.Here.Z<870.){Finish(false,TEXT("Street guard on wall alarm"));return;}
        ++Returning;
        if(A.Alert>0. && A.Pose>.78)Trait(TEXT("challenge"));
    }
    for(int K=0;K<J;++K)
    {
        const double R=FVector::Dist(A.Here,City->Sentinels[K].Here);
        Peak(TEXT("intersection"),56.-R);
    }
}
if(T>64.25f)
{
    int32 Reversals=0;
    for(const auto& C:City->Companies)Reversals+=FMath::Min(1,C.Turns);
    Trait(TEXT("turns"),Reversals);
    Trait(TEXT("returning"),Returning);
    Trait(TEXT("pursuit"),City->Pursuit);
    Trait(TEXT("alarmed"),City->Incensed);
    Trait(TEXT("stores"),P->Garden->Stores);
    Trait(TEXT("lost"),P->Garden->LostStores);
    Trait(TEXT("calls"),City->Alarms);
    bool Hit=true;
    for(int J=0;J<UE_ARRAY_COUNT(Marks);++J)
        Hit&=Traits.FindRef(FString::Printf(TEXT("hits_%d"),J))==J+1 &&
             Traits.FindRef(FString::Printf(TEXT("alarm_%d"),J))==J+1;
    Finish(Hit && Reversals==3 && !Returning && City->Pursuit>360. && Traits.FindRef(TEXT("chips"))>=18. &&
           Traits.FindRef(TEXT("challenge"))>8. && Traits.FindRef(TEXT("intersection"))<.5 &&
           Traits.FindRef(TEXT("restart"))>65. && Traits.FindRef(TEXT("drift"))<.5 &&
           FMath::IsWithinInclusive(Traits.FindRef(TEXT("clearance")),80.,146.),
           TEXT("Armed columns, breakage and pursuit"));
}
