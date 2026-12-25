        void CounterWork(const FRiverSupper& S)
        {
            using V=FRiverSupper;
            const float X=W*.5f,Y=H-169.f;
            const bool Finished=S.Step==V::Served;
            const auto K=S.At;
            Wash(X-369.f,Y-39.f,738.f,83.f,.72f,true);
            Swipe(X-266.f,Y-27.f,532.f,56.f,Soot(.62f),7);
            const TCHAR* Title=K==V::Inn?TEXT("早行汤"):K==V::Wheat?(S.Broad?TEXT("宽　面"):TEXT("细　面")):TEXT("称陈皮");
            Text(Title,X-222.f,Y-15.f,21.f,Hemp(),1,0.f,108.f,true,46);
            Line(X-122.f,Y-12.f,X-122.f,Y+12.f,Hemp(.47f),1.f);
            if(Finished)
            {
                const TCHAR* Found=K==V::Inn?TEXT("锔钉汤碗"):K==V::Wheat?TEXT("双齿面筹"):TEXT("陈皮小砝码");
                Text(S.NewFind?FString::Printf(TEXT("新得旧物　·　%s"),Found):FString(TEXT("一双巧手，帮了大忙")),X+54,Y-15,19.2f,Brass,1,.5f,317,true,46);
                return;
            }

            const float Left=X-87.f,Right=X+102.f;
            FString Word;
            bool Gold=false;
            if(K==V::Inn || K==V::Wheat)
            {
                const bool Soup=K==V::Inn;
                const float A=Soup?float(V::Lower):.927f,B=Soup?float(V::Upper):1.f;
                const float R=float(Soup?S.Fill:S.Draw);
                const float Mark=FMath::Lerp(Left,Right,R);
                Gold=R>=A && R<=B;
                Rect(Left,Y-2,Right-Left,4,Hemp(.22f));
                Rect(FMath::Lerp(Left,Right,A),Y-3,(Right-Left)*(B-A),6,Brass);
                for(float Q:{A,B})
                {
                    const float U=FMath::Lerp(Left,Right,Q);
                    Line(U,Y-10,U,Y+10,Brass,1.85f);
                }
                if(R>0.f)Line(Left,Y,Mark,Y,Gold?Hemp():Hemp(.76f),2.3f);
                Field(Mark,Y,7.5f,Soot());
                Field(Mark,Y,5.f,Gold?Brass:Hemp());
                if(Gold)Hollow(Mark,Y,11.5f,Brass,1.6f);
                if(Soup)Word=Gold?(S.Step==V::Righting?TEXT("正好"):TEXT("松手")):
                    R>B?TEXT("太满"):R>.002f?TEXT("再添些"):TEXT("七分满");
                else Word=Gold && S.Step==V::Pulling?TEXT("松手"):FString::Printf(TEXT("%d / %d"),S.FoldCount,S.Broad?1:3);
            }
            else
            {
                const float Mid=(Left+Right)*.5f;
                const float D=float(S.Tilt*158.);
                Gold=S.Balanced();
                Line(Mid,Y-10.f,Mid,Y+14.f,Brass,1.6f);
                Line(Mid-51.f,Y,Mid+51.f,Y,Hemp(.24f),1.f);
                Line(Mid-51.f,Y+D,Mid+51.f,Y-D,Gold?Brass:Hemp(),2.4f);
                Field(Mid,Y,4.f,Brass);
                const int32 Counts[2]={S.Need,S.Load};
                for(int I:{0,1})
                {
                    const float U=I?Right:Left,VY=I?Y-D:Y+D;
                    Field(U,VY,16.f,I?Rubric(.86f):Soot(.85f));
                    Hollow(U,VY,17.f,Gold?Brass:Hemp(.72f));
                    Text(FString::FromInt(Counts[I]),U,VY-13.5f,17.f,Hemp(),4,.5f,34,true,46);
                }
                Word=S.Step==V::Wrapping?TEXT("包药"):Gold?TEXT("正好"):S.Load==S.Need?
                    TEXT("等一等"):S.Load<S.Need?TEXT("右盘轻"):TEXT("右盘重");
            }
            Text(Word,X+185.f,Y-14.3f,19.4f,Gold?Brass:Hemp(),1,.5f,115.f,true,48);
        }
