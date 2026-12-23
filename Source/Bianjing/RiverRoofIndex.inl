        void NeedleOnChart(const ARiverRunner& R,const FVector2D& Actor,float Time)
        {
            const float X=Actor.X,Y=Actor.Y;
            const FVector Here=R.GetActorLocation()*.01;
            const auto Direction=FRiverScroll::Site(Here+R.GetActorForwardVector())-FRiverScroll::Site(Here);
            const float Angle=FMath::Atan2(Direction.Y,Direction.X);
            const auto Needle=[&](float D,float A){return Actor+FVector2D(D*FMath::Cos(Angle+A),D*FMath::Sin(Angle+A));};
            const float Radius=16.f+FMath::Sin(Time*2.85f)*2.f;
            Field(X,Y,14,Alpha(Black,.91f));
            Hollow(X,Y,Radius+4,Black,3.1f,.35f,6.1f);
            Hollow(X,Y,Radius+3,Letter,2,.41f,5.8f);
            Field(X,Y,6,FLinearColor(.963f,.842f,.542f));
            const auto Lead=Needle(29,0);
            for(float D:{-.43f,.43f})
            {
                const auto Tail=Needle(15,D);
                Line(Lead.X,Lead.Y,Tail.X,Tail.Y,Black,6.7f);
                Line(Lead.X,Lead.Y,Tail.X,Tail.Y,Letter,4.1f);
            }
        }
        // Gold crosspieces, blue-green hawsers and broken red tile marks.
        // Each stroke is projected from the authored knots on the span.
        void HighRoute(const FRiverScroll::FWalk& Path,const FRiverScroll::FView& View,bool Focus,bool Pin,float Time)
        {
            const FLinearColor Wood(.96f,.675f,.287f),Hemp(.433f,.891f,.855f);
            const auto Tone=Path.bOpening?FLinearColor(.90f,.25f,.132f):Path.bCord?Hemp:Wood;
            const auto A=View.Paper(Path.Ink[0]),B=View.Paper(Path.Ink.Last());
            const auto Mid=(A+B)*.5;
            if(Mid.X< -188. || Mid.X>W+188. || Mid.Y< -108. || Mid.Y>H+108.)return;
            const float Size=FMath::Clamp(float(View.Zoom*.27+.486),.76f,1.25f);
            if(Path.bOpening)
            {
                const float K=Size*(Focus?12.f:9.f);
                Field(A.X,A.Y,K+3,Black,4);
                Field(A.X,A.Y,K+1,Tone,4);
                Field(A.X,A.Y,K*.69f,Black,4);
                for(float S:{1.f,-1.f})
                    Line(A.X,A.Y+K*.28f,A.X+S*K*.312f,A.Y-K*.091f,Letter,1.7f);
            }
            else
            {
                const FVector2D Dir=(B-A).GetSafeNormal();
                const FVector2D Side(-Dir.Y,Dir.X);
                const float Weight=Path.bCord?2.95f:5.4f;
                auto Stroke=[&](FLinearColor Colour,float Width)
                {
                    FVector2D U=A;
                    for(int32 J=1;J<Path.Ink.Num();++J)
                    {
                        const auto V=View.Paper(Path.Ink[J]);
                        Line(U.X,U.Y,V.X,V.Y,Colour,Width);
                        U=V;
                    }
                };
                Stroke(Black,(Weight+4.2f)*Size);
                Stroke(Tone,Weight*Size);
                if(!Path.bCord && View.Zoom>1.45)
                {
                    const auto L=(B-A).Size();
                    const int32 N=FMath::Max(1,FMath::FloorToInt(L/6.7));
                    for(int32 K=1;K<N;++K)
                    {
                        const auto F=double(K)*(Path.Ink.Num()-1)/N;
                        const int32 J=int32(F);
                        const auto V=View.Paper(FMath::Lerp(Path.Ink[J],Path.Ink[J+1],F-J));
                        const auto Half=Side*Size*3.14;
                        Line(V.X-Half.X,V.Y-Half.Y,V.X+Half.X,V.Y+Half.Y,Alpha(Black,.88f),1.2f);
                    }
                }
                for(const auto& Tip:{A,B})
                {
                    Field(Tip.X,Tip.Y,6.2f*Size,Black,12);
                    Field(Tip.X,Tip.Y,4.3f*Size,Tone,12);
                    if(Path.bCord)Field(Tip.X,Tip.Y,1.93f*Size,Black,12);
                }
            }
            if(Focus)
            {
                const float Wave=FMath::Sin(4.1f*Time)*1.98f;
                for(const auto& Tip:{A,B})
                {
                    const float R=(Path.bOpening?20.f:11.f)+Wave;
                    const float Phase=Time*.86f;
                    for(float Offset:{Phase,Phase+UE_PI})
                    {
                        Hollow(Tip.X,Tip.Y,R,Black,4.7f,Offset,Offset+2.63f);
                        Hollow(Tip.X,Tip.Y,R,Letter,2.26f,Offset,Offset+2.63f);
                    }
                    if(Path.bOpening)break;
                }
            }
            if(Pin)
            {
                const auto At=Mid-FVector2D(0.,Path.bOpening?34.:24.);
                Diamond(At.X,At.Y,9.f,Black,5.f);
                Field(At.X,At.Y,9,Letter,4);
                Field(At.X,At.Y,6,Lacquer,4);
            }
        }
        void RidgePaper(const ARiverRunner& R,const FVector2D& Actor)
        {
            const auto& S=R.Scroll;
            const auto& Views=FRiverScroll::Walks();
            const auto Selected=S.FocusRoof;
            const float Mid=W*.5f;
            const bool Open=S.Prior==S.Clear || S.OpenTime>1.04f;
            Rect(0,0,W,H,FLinearColor(.008f,.021f,.029f,.189f));
            if(Open)
            {
                for(const auto I:S.Reachable)
                    if(I!=Selected)HighRoute(Views[I],S.Now,I==S.HotRoof,I==S.RoofPin,S.OpenTime);
                if(S.CanTrace(Selected))
                    HighRoute(Views[Selected],S.Now,true,Selected==S.RoofPin,S.OpenTime);
            }
            EdgeWash(true,false,false);
            if(Actor.X>0 && Actor.X<W && Actor.Y>82 && Actor.Y<H-80 && (Actor.X>420 || Actor.Y<H-443))
                NeedleOnChart(R,Actor,S.OpenTime);
            ShadeMargin(true);ShadeMargin(false);
            Seal(58,42,33);
            Text(TEXT("上河图记"),110,32,30,Letter,1,0,280,true,127);
            Compass(W-206.,56.,R);
            Text(TEXT("汴 京"),W-61,42,19,Parchment,1,1,135,true,133);
            Text(TEXT("飞檐图"),Mid,31,29,Letter,1,.5f,227,true,145);
            Brushstrokes(Mid-86,87,176,Parchment);
            const float X=62.f,Y=H-422.f;
            if(Open && S.CanTrace(Selected))
            {
                const auto& Item=Views[Selected];
                const int32 I=S.Reachable.IndexOfByKey(Selected);
                const int32 N=S.Reachable.Num();
                Text(Views[S.Reachable[(I+N-1)%N]].Name,Mid-159,43,17,Alpha(Letter,.845f),0,1,231,true,47);
                Text(Views[S.Reachable[(I+1)%N]].Name,Mid+159,43,17,Alpha(Letter,.845f),0,0,231,true,47);
                Text(TEXT("〈"),Mid-126,35,24,Parchment,0,.5f,29,true);
                Text(TEXT("〉"),Mid+126,35,24,Parchment,0,.5f,29,true);
                Text(FString::Printf(TEXT("已绘行路　%02d ／ %02d"),I+1,N),X,Y+13,16,Parchment,0,0,315,true,61);
                Text(Item.Name,X,Y+46,35,Letter,1,0,400,true,75);
                Brushstrokes(X,Y+113,333,Letter);
                const double Distance=(R.GetActorLocation()*.01-Item.Centre()).Size2D();
                const FString Detail=Item.bOpening?TEXT("破瓦　·　可入铺内"):
                    FString::Printf(TEXT("%s　·　长约 %.1f 米"),Item.bCord?TEXT("步索"):TEXT("木桥"),Item.Length);
                Text(Detail,X,Y+132,18,Parchment,0,0,374,true);
                Text(Item.bOpening?TEXT("从露梁处跳入，循门回到街上。"):
                     Item.bCord?TEXT("对准两头缆桩，沿绳稳步而过。"):TEXT("寻檐上横木，两端皆可通行。"),X,Y+171,17,Letter,0,0,377,true);
                Text(FString::Printf(TEXT("距此约 %.0f 米"),Distance),X,Y+208,17,Letter,0,0,378,true);
                Text(Selected==S.RoofPin?TEXT("E　撤去路引"):Item.bOpening?TEXT("E　标记落口"):TEXT("E　标记近端"),
                     X,Y+258,18,Brass,0,0,348,true);
            }
            else
            {
                Text(TEXT("云深未见檐"),X,Y+137,33,Letter,1,0,400,true,78);
                Brushstrokes(X,Y+197,311,Parchment);
                Text(TEXT("先登附近的望点，待两端雾散。"),X,Y+221,17,Letter,0,0,380,true);
            }
            auto Key=[&](float U,FLinearColor Colour,const TCHAR* Name,int K)
            {
                if(K==2)
                {
                    Field(U+12,Y+307,10,Colour,4);
                    Field(U+12,Y+307,6,Black,4);
                }
                else
                {
                    Line(U,Y+307,U+26,Y+307,Colour,K==0?6.f:2.7f);
                    if(K==0)for(int J=1;J<=3;J++)Line(U+J*6,Y+303,U+J*6,Y+311,Black,1.2f);
                    else for(float T:{0.f,26.f})Field(U+T,Y+307,3.5f,Colour,10);
                }
                Text(Name,U+37,Y+295,16,Letter,0,0,74,true);
            };
            Key(X,FLinearColor(.96f,.675f,.287f),TEXT("木桥"),0);
            Key(X+118,FLinearColor(.433f,.891f,.855f),TEXT("步索"),1);
            Key(X+236,FLinearColor(.90f,.25f,.132f),TEXT("落口"),2);
            Text(TEXT("左键  点选或拖动"),65,H-69,16,Letter,0,0,205,true);
            Text(TEXT("左右键  换路"),Mid-461,H-69,16,Letter,0,0,171,true);
            Text(TEXT("滚轮  缩放"),Mid-251,H-69,16,Letter,0,0,157,true);
            Text(TEXT("Tab  详略"),Mid-49,H-69,16,Letter,0,0,135,true);
            Text(TEXT("R  近处"),Mid+143,H-69,16,Letter,0,0,141,true);
            Text(TEXT("F ／ Esc  街巷图"),Mid+323,H-69,16,Letter,0,0,203,true);
            Text(TEXT("M  收卷"),W-162,H-69,16,Letter,0,0,126,true);
        }
