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
            if(E.Choices.Num())Text(TEXT("数字键选择　　回车确认"),L,Hints,15.3f,Alpha(Letter,Op*.79f),0,0,300,true);
            Text(TEXT("E　告辞"),R,Hints,16.f,Ivory,0,1.f,130.f,true);
        }
