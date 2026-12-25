        // Positions are in the original silk's 1536 x 1024 coordinates.
        // The drawing itself has no cords or labels. The available testimony
        // determines which lengths are attached and whether a cut is visible.
        void TwoRopes(const ARiverEaves& E,UTexture2D* Rice,UTexture2D* Mist)
        {
            const auto& G=E.Journal.Flood;
            const float X=(W-1600.f)*.5f,Y=(H-900.f)*.5f;
            Rect(0,0,W,H,{.007f,.015f,.019f,1.f});
            Sheet(Mist,0,0,W,H,{.081f,.155f,.161f,.42f});
            const float L=X+53,T=Y+111;
            constexpr float A=984,D=656,S=A/1536.f;
            Text(TEXT("渡船图"),L-9,Y+18,41,Hemp(),1,0,201,true,60);
            Stamp(TEXT("记"),L+186,Y+49,31,1);
            const float NameEnd=L+232+Text(TEXT("泥中有耳"),L+232,Y+34,19.1f,Brass,0,0,151,true,61);
            Swipe(NameEnd+22,Y+49,36,1.7f,Alpha(Brass,.62f),9);
            Text(G.Heading,NameEnd+80,Y+34,19.1f,Hemp(.9f),0,0,305,true,42);
            Text(TEXT("十年前　汴河渡口"),L+A+4,Y+36,16.8f,Hemp(.81f),0,1,287,true,60);

            for(int K=4;K>0;--K)
                Rect(L-13-K*3,T-10-K*2,A+26+K*6,D+25+K*5,Alpha(Black,.17f));
            Sheet(Rice,L-14,T-14,A+28,D+28,{.65f,.58f,.416f,1},
                FVector2D(.025,.14),FVector2D(.897,.82));
            Border(L-8,T-8,A+16,D+16,Bark(.53f));
            Rect(L-2,T-2,A+4,D+4,Soot());
            if(E.FerrySilk && E.FerrySilk->GetResource())Sheet(E.FerrySilk,L,T,A,D);
            else Sheet(Rice,L,T,A,D);

            auto Thread=[&](float U,float V,float R,float B,float Drop,bool Pennant)
            {
                auto Point=[&](float F)
                {
                    return FVector2f(L+S*(U+(R-U)*F),
                        T+S*(V+(B-V)*F+Drop*4*F*(1-F)));
                };
                constexpr int Pieces=14;
                for(int Pass=0;Pass<3;++Pass)
                {
                    for(int I=0;I<Pieces;++I)
                    {
                        const auto M=Point(I/float(Pieces)),N=Point((I+1)/float(Pieces));
                        if(Pass==0)Line(M.X,M.Y,N.X,N.Y,Soot(.97f),5.8f);
                        else if(Pass==1)Line(M.X,M.Y-.5f,N.X,N.Y-.5f,
                            Pennant?Rubric():Bark(),4.3f);
                        else Line(M.X,M.Y-.75f,N.X,N.Y-1.15f,
                            I%2?Hemp():Alpha(Brass,.91f),1.7f);
                    }
                }
            };
            auto Pointer=[&](float SX,float SY,float U,float V,FLinearColor Dye)
            {
                Line(L+S*SX,T+S*SY,L+S*U,T+S*V,Soot(.72f),3.8f);
                Line(L+S*SX,T+S*SY,L+S*U,T+S*V,Dye,1.6f);
                Field(L+S*U,T+S*V,5.9f,Soot());
                Field(L+S*U,T+S*V,4.1f,Dye);
                Field(L+S*U,T+S*V,2.15f,Rubric());
            };
            if(G.Two())
            {
                // Before the confession do not place a rope in the child's
                // hand. The boat and the post are all we can connect.
                if(!G.Known())Thread(215,602,345,546,17,G.Stage==FRiverFlood::Page::Fibre);
                else
                {
                    Thread(215,602,326,505,15,true);
                    Thread(326,505,386,567,13,false);
                }
                if(G.Known() || G.Stage==FRiverFlood::Page::Fibre)
                {
                    const float Knot=T+S*(G.Known()?580:599);
                    Line(L+S*262,Knot-2,L+S*243,Knot+21,Rubric(),6);
                    Line(L+S*258,Knot,L+S*264,Knot+15,Rubric(),4);
                    Field(L+S*258,Knot,4.1f,Rubric());
                }
                if(G.Known())
                {
                    Thread(1022,560,1110,609,4,false);
                    Thread(1161,623,1202,572,8,false);
                    for(int I=-1;I<=1;++I)
                    {
                        Line(L+S*1109,T+S*609,L+S*(1122-I*2),T+S*(621+I*6),Bark(),2.2f);
                        Line(L+S*1161,T+S*623,L+S*(1150+I*2),T+S*(631+I*6),Bark(),2.2f);
                    }
                }
                else Thread(1022,560,1202,572,41,false);
                auto Mark=[&](float SX,float U,float V,const TCHAR* Key,bool Cut)
                {
                    Pointer(SX,766,U,V,Hemp());
                    const float Centre=L+S*SX;
                    Swipe(Centre-80,T+S*766-19,160,40,Cut?Rubric(.97f):Soot(.94f),17,true);
                    Text(Key,Centre,T+S*766-15,19,Hemp(),1,.5f,140,false,34);
                };
                Mark(405,277,G.Known()?568:593,G.Known()?TEXT("救命的岸绳"):G.Stage==FRiverFlood::Page::Fibre?TEXT("缠了红布"):TEXT("通往岸边"),false);
                Mark(1065,1137,G.Known()?620:605,G.Known()?TEXT("船尾的断口"):TEXT("拴着小船"),G.Known());
            }

            constexpr float Labels[4][4]={
                {302,280,404,433},{622,209,516,385},{1016,194,1045,370},{1340,231,1352,371}};
            for(int I=0;I<4;++I)
            {
                const bool Here=G.Subject==I;
                if(Here)
                {
                    const float* P=Labels[I];
                    Pointer(P[0],P[1],P[2],P[3],Hemp());
                    const float U=L+S*P[0],V=T+S*P[1];
                    Swipe(U-97,V-24,194,50,Rubric(.982f),8,true);
                    Text(G.Name(I),U,V-18,23.7f,Hemp(),1,.5f,173,false,74);
                }
                const float Mid=L+(.5f+I)*A*.25f;
                if(Here)Swipe(Mid-115,Y+811,230,50,Hemp(.97f),11,true);
                const FLinearColor Ink=Here?Soot():Hemp(.86f);
                const float Idx=Mid-82;
                Diamond(Idx,Y+836,16.6f,Here?Rubric():Alpha(Brass,.68f),1.5f);
                Text(FString::FromInt(I+1),Idx,Y+824,15.7f,Here?Rubric():Brass,0,.5f,25);
                Text(G.Name(I),Mid+15,Y+819,22.3f,Ink,Here?1:0,.5f,157,!Here,47);
            }

            const auto N=G.Entry();
            const float Card=X+1088,Top=Y+34;
            for(int I=3;I>0;--I)Rect(Card-I*4,Top-1,459+I*9,748+I*6,Alpha(Black,.213f));
            Sheet(Rice,Card,Top,458,748,{1.f,.995f,.954f,1.f},
                FVector2D(.42,.041),FVector2D(.786,.882));
            Border(Card+12,Top+12,434,724,Bark(.39f));
            Line(Card+29,Top+31,Card+29,Top+718,Rubric(.26f),1.7f);
            const float Pen=Card+53;
            Stamp(G.Signed()?TEXT("后"):TEXT("录"),Pen+16,Top+62,32,1);
            Text(G.Name(G.Subject),Pen+52,Top+45,22.5f,Rubric(),1,0,266,false,80);
            Text(FString::Printf(TEXT("%d / 4"),G.Subject+1),Card+405,Top+51,15.6f,Bark(),4,1,80,false,40);
            Swipe(Pen,Top+99,351,1.5f,Bark(.61f),5);
            Text(N.Head,Pen-3,Top+121,31.6f,Soot(),1,0,358,false,39);
            const auto Rows=Phrases(N.Body,13);
            float At=Top+206;
            for(const auto& Row:Rows)
            {
                Text(Row,Pen,At,20.2f,Soot(),0,0,356);
                At+=36;
            }
            const float Stop=FMath::Max(At+8,Top+375);
            Swipe(Pen-1,Stop+5,34,2.3f,Rubric(.88f),11);
            At=Stop+31;
            for(const auto& Row:Phrases(N.Thought,13))
            {
                Text(Row,Pen,At,19.5f,Bark(),0,0,355);
                At+=35;
            }
            Swipe(Pen,Top+555,351,1.4f,Bark(.49f),5);
            Text(G.Signed()?TEXT("后　来"):TEXT("眼　下"),Pen,Top+578,17.8f,Rubric(),1,0,166,false,55);
            At=Top+627;
            for(const auto& Row:Phrases(G.Focus(),13))
            {
                Text(Row,Pen,At,19.5f,Soot(),0,0,356);
                At+=34;
            }
            Text(TEXT("左右　换人"),Card+9,Y+822,17.4f,Hemp(.95f),0,0,170,true,30);
            Text(E.Journal.bMenu?TEXT("G　回到异闻"):TEXT("G　回到交谈"),Card+450,Y+822,17.4f,Brass,0,1,243,true,31);
        }
