        // Six painted regions, seventeen sealed views. Real views are opened
        // separately from the painted sheet and never change the survey fog.
        void Gleanings(const ARiverEaves& E,UTexture2D* Rice,UTexture2D* Mist)
        {
            const auto& J=E.Journal;
            const auto& G=J.Glean;
            const auto& Leaf=G.Records[G.Index];
            const int32 Region=Leaf.Section;
            const int32 Total=G.Count(J);
            const bool Taken=G.Taken(J);
            const float L=(W-1600.f)*.5f+62.f,Top=H*.5f-407;
            constexpr float A=884.f;
            const float X=L+957,Mid=X+288;
            Rect(0,0,W,H,FLinearColor(.003f,.008f,.009f,.974f));
            Sheet(Mist,0,0,W,H,{.021f,.046f,.036f,.47f});
            Rect(0,0,W,H,Alpha(Black,.36f));
            Paper(Rice,X,0,W-X+11,H,1.f);
            auto Mount=[&](float Y,float Height)
            {
                Rect(L-13,Y-12,A+26,Height+27,Soot());
                Sheet(Rice,L-10,Y-9,A+20,Height+18,{.714f,.621f,.471f,1.f},
                      {.06,.17},{.93,.66});
                Border(L-6,Y-5,A+12,Height+10,Bark(.86f));
                Border(L-4,Y-3,A+8,Height+6,Bark(.68f));
            };
            auto Col=[&](const TCHAR* Line,int32 N,float Centre,float Y,float Step,float Size,float Opacity=1.f)
            {
                for(int32 I=0;I<N;++I)
                    Text(FString::Chr(Line[I]),Centre,Y+I*Step,Size,Soot(Opacity),1,.5f,Step*1.27f);
            };
            if(G.bSeal)
            {
                const float T=FMath::SmoothStep(.017f,.93f,G.Age);
                const float Y=Top+93;
                Text(TEXT("掌中汴京"),L,Top,33,Letter,1,0,415,true,82);
                Mount(Y,589);
                Sheet(E.GleanView,L,Y,A,589,{1,1,1,T});
                Col(TEXT("若有一日汴河改道"),8,Mid+69,Top+67,56.f,33.5f,T);
                Col(TEXT("把这座城印在我掌心"),9,Mid-12,Top+96,56.f,33.5f,T);
                Stamp(TEXT("汴"),Mid-107,Top+566,43,T);
                Col(TEXT("拾遗笺跋"),4,Mid-107,Top+304,39.f,18.4f,T);
                Text(TEXT("把小小汴京印翻过来，印底多了一道掌纹。"),L,Top+724,20,Parchment,0,0,A,true,31);
                Text(TEXT("回车 ／ Esc　收起此画"),L+A,Top+781,16,Letter,0,1,346,true);
                return;
            }

            Text(TEXT("拾遗笺"),L-9,Top-7,46.f,Letter,1,0,292,true,83);
            Stamp(TEXT("访"),L+214,Top+36,29,1);
            Text(FString::Printf(TEXT("拾得　%d ／ %d"),Total,G.Leaves),L+A,Top+19,20,Brass,0,1,366,true,37);
            for(int I=0;I<G.Regions;++I)
            {
                const float U=L+(I+.5f)*A/G.Regions;
                const int32 Have=G.Count(J,I),All=G.Begin(I+1)-G.Begin(I);
                if(I==Region)
                    Swipe(U-65,Top+81,130,58,Hemp(.982f),7+I,true);
                Text(G.Name(I),U-18,Top+91,22.5f,I==Region?Soot():Letter,1,.5f,80,false,48);
                Text(FString::Printf(TEXT("%d/%d"),Have,All),U+35,Top+102,14,
                     I==Region?Rubric():Have==All?Brass:Slate,0,.5f,39);
            }
            const float Y=Top+171,Height=389;
            const FVector2D UV((Region%2)*.5,(Region/2)/3.);
            Mount(Y,Height);
            Sheet(E.GleanSilk,L,Y,A,Height,FLinearColor::White,UV+FVector2D(.005,.006),
                  UV+FVector2D(.495,.327));
            if(G.bPicture && E.GleanView)
            {
                // A short pull of the silk, reading from right to left.
                const float Sweep=FMath::SmoothStep(.0f,.388f,G.Age);
                const float Span=A*Sweep;
                Sheet(E.GleanView,L+A-Span,Y,Span,Height,FLinearColor::White,
                      {1.-Sweep,.109},{1.,.891});
                if(Span>2.f && Sweep<1.f)Rect(L+A-Span,Y,3,Height,Hemp());
            }

            const int32 Start=G.Begin(Region);
            for(int32 I=Start;I<G.Begin(Region+1);++I)
            {
                const auto& Item=G.Records[I];
                const bool Pick=I==G.Index,Have=J.Satchel.Contains(Item.Key);
                const int32 Slot=I-Start;
                const float B=L+(Slot%2)*459,LineY=Top+607+(Slot/2)*48;
                if(Pick)Swipe(B-10,LineY-17,433,44,Alpha(Parchment,.131f),Slot,true);
                if(Have)Stamp(TEXT("拾"),B+16,LineY+5,24,1.f);
                else Hollow(B+16,LineY+5,8,Pick?Brass:Slate,1.4f);
                Text(Item.Title,B+46,LineY-13,19.4f,Pick?Brass:Letter,1,0,209,true,73);
                if(Have)
                    if(const auto* Entry=J.Find(Item.Key))
                        Text(Entry->Name,B+401,LineY-7,15.7f,Parchment,0,1,188,true,7);
            }
            Swipe(L-14,Top+696,A+29,1.57f,Alpha(Parchment,.47f),5);
            Text(TEXT("左右　换景　　 上下　选笺　　 R　展看或收起实景"),L,Top+719,16.6f,Letter,0,0,A-10,true,11);
            Text(TEXT("G　回行囊　　 N　翻异闻"),L,Top+769,16,Parchment,0,0,375,true);
            Text(G.bPicture?TEXT("Esc　收起实景"):TEXT("Esc　回行囊"),L+A,Top+769,16,Letter,0,1,330,true);

            const float Pad=X+49;
            const float Len=Text(Leaf.Title,Pad,Top+19,36.f,Soot(),1,0,304,false,62);
            Stamp(Taken?TEXT("得"):TEXT("谜"),Pad+Len+21,Top+52,28,1.f);
            Text(FString::Printf(TEXT("第 %d 笺"),G.Index+1),X+518,Top+44,16.5f,Rubric(),0,1,127);
            Swipe(Pad-5,Top+92,480,2.f,Bark(.7f),3);
            if(!Taken && !G.bPicture)
            {
                Col(Leaf.First,7,Mid+50,Top+123,46.f,28.6f);
                Col(Leaf.Second,7,Mid-34,Top+142,46.f,28.6f);
                Text(TEXT("欲知去处，可展开实景。"),Mid,Top+484,17.f,Bark(),0,.5f,443,false,42);
            }
            else
            {
                Text(TEXT("寻访"),Pad,Top+133,22,Rubric(),1);
                Text(Leaf.Place,Pad,Top+186,21.f,Soot(),0,0,464);
                if(Taken)
                {
                    Text(TEXT("拾后记"),Pad,Top+261,22,Rubric(),1);
                    float V=Top+321;
                    for(const auto& Line:Phrases(Leaf.Note,17))
                    {
                        Text(Line,Pad,V,19.1f,Soot(),0,0,461,false,11);V+=39.f;
                    }
                }
                else
                {
                    Text(Leaf.First,Mid,Top+309,26.4f,Bark(),1,.5f,419,false,102);
                    Text(Leaf.Second,Mid,Top+377,26.4f,Bark(),1,.5f,419,false,102);
                }
            }
            Swipe(Pad-3,Top+548,478,1.4f,Bark(.4f),5);
            for(int I=0;I<G.Leaves;++I)
            {
                const float U=Pad+13+I*27.34f+(I>=8?11.f:0.f)+
                    (Taken && I!=G.Index?(I>G.Index?4.f:-4.f):0.f);
                const auto& ALeaf=G.Records[I];
                if(J.Satchel.Contains(ALeaf.Key))
                {
                    const FString Lettering=FString::Chr(ALeaf.Note[0]);
                    if(I==G.Index)Stamp(*Lettering,U,Top+589,27.f,1.f);
                    else Text(Lettering,U,Top+574,17.f,Rubric(),1,.5f,25);
                }
                else Field(U,Top+589,I==G.Index?4.1f:2.1f,I==G.Index?Rubric():Bark(.551f),10);
            }
            Text(Total==G.Leaves?TEXT("F　钤下城印"):TEXT("拾一物，得一字。"),Mid,Top+628,18.1f,Rubric(),1,.5f,425,false,57);
            Swipe(Pad-17,Top+703,499,56,Soot(.946f),6,true);
            Text(Taken?TEXT("回车　取出此物细看"):G.bPicture?TEXT("回车　收起实景"):TEXT("回车　展开实景"),
                Mid,Top+714,18.5f,Letter,0,.5f,442,false,38);
        }
