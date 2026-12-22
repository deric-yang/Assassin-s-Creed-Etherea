        void Audience(const ARiverEaves& E)
        {
            const float Op=FMath::SmoothStep(.31f,.88f,E.Blend());
            if(Op<.003f)return;
            if(E.Current()==ERiverVisit::Overlook)
            {
                ShadeMargin(false);
                Text(E.Speech,W*.5f,H-91.f,22.f,Alpha(Letter,Op),0,.5f,940.f,true,17);
                Text(TEXT("E　收回目光"),W-61.f,H-78.f,16.f,Alpha(Parchment,Op),0,1,0,true);
                return;
            }
            const bool Tutor=E.Current()==ERiverVisit::Tutor;
            const bool Asking=Tutor && !E.Tutor.Ready();
            const float R=W-72.f,L=R-503.f+24.f*(1.f-Op);
            Wash(W+60,0,-937,H,.958f*Op);
            auto Words=[&](const FString& Body,int32 Each)
            {
                TArray<FString> Rows;
                TArray<FString> Paragraphs;
                Body.ParseIntoArrayLines(Paragraphs,false);
                const FString Hanging=TEXT("！？。」。，；、〕》”’");
                for(const auto& Paragraph:Paragraphs)
                {
                    if(Paragraph.IsEmpty())Rows.Add(FString());
                    int32 Start=0;
                    while(Start<Paragraph.Len())
                    {
                        int32 N=FMath::Min(Each,Paragraph.Len()-Start);
                        while(Start+N<Paragraph.Len() && Hanging.Contains(Paragraph.Mid(Start+N,1)))++N;
                        Rows.Add(Paragraph.Mid(Start,N));Start+=N;
                    }
                }
                return Rows;
            };
            // A turn stays on its own page. The player can keep reading it
            // while the reply and the three new branches finish in the room.
            if(Tutor)if(const auto* Leaf=E.Tutor.Page())
            {
                const auto Student=Words(Leaf->Student,21);
                const auto Master=Words(Leaf->Master,21);
                const int32 Count=E.Tutor.Kept();
                const int32 Page=E.Tutor.Folio();
                const int32 Index=Page-(E.Tutor.Turns-Count+1);
                const auto Gold=Alpha(Brass,Op);
                const auto Paper=Alpha(Parchment,Op);
                const auto Chalk=Alpha(Letter,Op);
                const float Top=FMath::Max(67.f,(H-323.f-33.f*(Student.Num()+Master.Num()))*.5f);
                Text(TEXT("明伦问札"),L,Top,35.f,Paper,1,0,268.f,true,91);
                Text(FString::Printf(TEXT("第 %d 问"),Page),R,Top+21.f,17.f,Gold,0,1,170.f,true,58);
                Rect(L,Top+68,502,1.2f,Alpha(Brass,.65f*Op));
                Rect(L,Top+67,162,2.3f,Gold);
                float Y=Top+96;
                auto Passage=[&](const TCHAR* Label,const TArray<FString>& Rows,const FLinearColor Ink)
                {
                    Text(Label,L,Y,16.f,Gold,0,0,120.f,true,63);
                    Y+=38.f;
                    for(const auto& Line:Rows)
                    {
                        Text(Line,L,Y,18.5f,Ink,0,0,501.f,true,14);
                        Y+=33.f;
                    }
                    Y+=22.f;
                };
                Passage(TEXT("我问"),Student,Paper);
                Passage(TEXT("夫子答"),Master,Chalk);
                for(int32 I=0;I<Count;++I)
                {
                    const float X=L+8.f+22.f*I;
                    Diamond(X,Y+18.f,5.9f,Alpha(Brass,Op*(Index==I?1.f:.52f)),1.4f);
                    if(Index==I)Field(X,Y+18.f,3.3f,Gold,4);
                }
                if(Asking)Text(TEXT("夫子沉吟中"),R,Y+3.f,15.f,Gold,0,1,227.f,true);
                else if(Index==Count-1)Text(TEXT("已至末页"),R,Y+3.f,15.f,Gold,0,1,227.f,true);
                else Text(FString::Printf(TEXT("尚有 %d 问"),Count-1-Index),R,Y+3.f,15.f,Paper,0,1,227.f,true);
                Text(TEXT("左右方向键　翻页　　Esc　回席"),L,H-82.f,15.3f,Chalk,0,0,375,true);
                Text(TEXT("E　告辞"),R,H-82.f,16.f,Paper,0,1.f,118.f,true);
                return;
            }
            const auto Lines=Words(E.Speech,21);
            const bool Full=E.Choices.Num()>=3;
            const float Top=FMath::Max(53.f,H*.5f-(Full||Tutor?253.f:130.f)-16.f*Lines.Num());
            const float Y=Top+91.f;
            const auto Highlight=Alpha(Brass,Op);
            const auto White=Alpha(Letter,Op);
            const auto Ivory=Alpha(Parchment,Op);
            float N=Text(E.Headline,L,Top,37.f,Ivory,1,0,319.f,true,88);
            if(!E.Aside.IsEmpty())Text(E.Aside,R,Top+23.f,15.8f,Highlight,0,1,147.f,true,55);
            if(Asking)
            {
                for(int K=0;K<3;++K)Diamond(R-78+K*17,Top+59.f,2.8f,Alpha(Brass,Op*(.52f+.48f*FMath::Sin(E.Act*5.71f-K))),1.65f);
            }
            Rect(L,Top+70,502,1.1f,Alpha(Brass,.59f*Op));
            Rect(L,Top+69,N,2.4f,Alpha(Brass,.97f*Op));
            for(int I=0;I<Lines.Num();I++)
                Text(Lines[I],L,Y+I*34.f,18.5f,White,0,0,504.f,true,12);
            const float Base=Y+Lines.Num()*34.f+42.f;
            for(int I=0;I<E.Choices.Num();I++)
            {
                const float LineY=Base+I*81.f;
                const bool Here=I==E.Highlight;
                const FLinearColor Dye=Here?Ivory:Alpha(Letter,Op*.91f);
                const auto Rows=Words(E.Choices[I],19);
                if(Here)
                {
                    Wash(L-52.f,LineY-16,624.f,76.f,.74f*Op,true);
                    Rect(L+2,LineY-5,2.31f,52,Alpha(Brass,.984f*Op));
                }
                const float CX=L+33.f,CY=LineY+21.f;
                Diamond(CX,CY,19,Alpha(Here?Brass:Parchment,Op*(Here?.94f:.46f)),1.45f);
                if(Here)Diamond(CX,CY,22.6f,Alpha(Brass,Op*.41f),.95f);
                Text(FString::FromInt(I+1),CX,CY-13.5f,15.5f,Here?Highlight:Dye,2,.5f,22.f,true);
                for(int K=0;K<Rows.Num();K++)
                   Text(Rows[K],L+69.f,LineY+6.f+K*28.f-(Rows.Num()>1?14.f:0.f),17.74f,Dye,0,0,429.f,true,11);
            }
            const float Hints=H-82.f;
            if(Tutor && E.Tutor.Kept()>0)
            {
                Text(TEXT("左方向键　翻阅问札"),L,Hints-38.f,15.3f,Highlight,0,0,332.f,true,7);
                Text(FString::Printf(TEXT("已答 %d 问"),E.Tutor.Turns),R,Hints-38.f,15.f,Alpha(Parchment,.8f*Op),0,1,160.f,true,35);
            }
            if(E.Choices.Num())Text(TEXT("数字键选择　　回车确认"),L,Hints,15.3f,Alpha(Letter,Op*.79f),0,0,300,true);
            Text(TEXT("E　告辞"),R,Hints,16.f,Ivory,0,1.f,130.f,true);
        }
