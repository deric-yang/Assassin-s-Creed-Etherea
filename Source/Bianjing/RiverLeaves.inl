        void Audience(const ARiverEaves& E,UTexture2D* Rice)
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
            const auto* Note=Tutor?E.Tutor.Page():nullptr;
            const float Edge=W-632.f+63.f*FMath::Square(1.f-Op);
            const float L=Edge+69.f,R=Edge+579.f,Span=R-L;
            const float Deck=(H-900.f)*.5f;
            const float Head=Deck+77.f;
            Paper(Rice,Edge,0,645.f,H,Op);
            const auto BlackTea=Soot(Op),Brown=Bark(Op),Red=Rubric(Op);
            FString Title=Note?FString(TEXT("明伦问札")):E.Headline;
            FString Sub=E.Aside;
            if(!Note && !Tutor)
            {
                FString First,Second;
                if(Title.Split(TEXT("·"),&First,&Second))
                {
                    Title=First.TrimStartAndEnd();
                    if(Sub.IsEmpty())Sub=Second.TrimStartAndEnd();
                }
            }
            const float Len=Text(Title,L-4,Head,48,BlackTea,1,0,348.f,false,55);
            Stamp(E.Current()==ERiverVisit::Wells?TEXT("听"):E.Current()==ERiverVisit::Imprint?TEXT("刊"):E.Current()==ERiverVisit::Cabinet?TEXT("印"):
                  E.Current()==ERiverVisit::Quill?TEXT("诗"):Note?TEXT("阅"):(Tutor?TEXT("辩"):(!E.Choices.IsEmpty()?TEXT("问"):TEXT("记"))),L+Len+21,Head+48,29,Op);
            if(Note)
                Text(FString::Printf(TEXT("第 %d 问"),E.Tutor.Folio()),R,Head+39,17,Red,0,1,129);
            else if(!Sub.IsEmpty())Text(Sub,R,Head+40,16.8f,Red,0,1,Span-Len-61,false,33);
            Swipe(L-9,Head+89,Span+17,2.35f,Soot(.84f*Op),2);
            Swipe(L-3,Head+87,154,4.2f,Soot(.74f*Op),9);
            auto Say=[&](const TArray<FString>& Lines,float Y,float Size,float Leading,FLinearColor Ink)
            {
                for(const auto& Row:Lines)
                {
                    Text(Row,L,Y,Size,Ink,0,0,Span,false,8);Y+=Leading;
                }
                return Y;
            };
            const float Foot=Deck+599.f;
            if(Note)
            {
                const int32 Count=E.Tutor.Kept(),Index=E.Tutor.Folio()-(E.Tutor.Turns-Count+1);
                float Y=Head+125;
                Text(TEXT("客问"),L,Y,21,Red,1,0,120,false,68);
                Y=Say(Phrases(Note->Student,18),Y+44.f,20.6f,38,Brown)+31;
                Text(TEXT("夫子答"),L,Y,21,Red,1,0,143,false,68);
                Say(Phrases(Note->Master,18),Y+44.f,20.6f,38,BlackTea);
                for(int32 I=0;I<Count;++I)
                {
                    const float X=L+11.f+26.f*I;
                    if(I==Index)Imprint(X,Foot-26,9,Op,I);
                    Field(X,Foot-26,I==Index?4.9f:3.9f,I==Index?Red:Bark(.55f*Op),10);
                }
                Text(Index==Count-1?TEXT("已至末页"):FString::Printf(TEXT("尚有 %d 问"),Count-Index-1),
                     R,Foot-42,16,Brown,0,1,161);
                Swipe(L-9,Foot+7,Span+24,1.8f,Soot(.55f*Op),3);
                Text(TEXT("左右方向键　翻页"),L,Foot+30,16.5f,BlackTea,0,0,276);
                Text(TEXT("Esc　回席"),R,Foot+30,16.5f,Red,0,1,150);
                return;
            }
            auto Speech=Phrases(E.Speech,18);
            const int N=E.Choices.Num();
            TArray<TArray<FString>> Replies;
            int Rows=0;
            for(const auto& Choice:E.Choices)
            {
                Replies.Add(Phrases(Choice,17));
                Rows+=Replies.Last().Num();
            }
            const auto& Folio=E.Journal;
            const bool Tale=E.Current()==ERiverVisit::Rumour && Folio.Tales.IsValidIndex(Folio.Colloquy);
            TArray<FString> FieldNotes;
            if(Tale)
            {
                const auto& T=Folio.Tales[Folio.Colloquy];
                const int Reader=T.Part(E.Selected);
                if(T.Cast.IsValidIndex(Reader))
                {
                    const FString& Finding=T.Now().Lines.FindChecked(T.Cast[Reader].Key).Observation;
                    if(!Finding.IsEmpty())FieldNotes=Phrases(Finding,20);
                }
            }
            const float Extra=FieldNotes.IsEmpty()?0.f:59.f+32.f*FieldNotes.Num();
            const float BodyTop=Head+120.f;
            const float Bottom=Foot+(Tale?-17.f:Tutor?-10.f:18.f);
            const float Extent=Bottom-BodyTop;
            const float Size=FMath::Min(1.f,Extent/(29.f+Extra+Speech.Num()*39.f+N*46.f+Rows*33.f));
            float Y=Say(Speech,BodyTop,21.f*Size,39.f*Size,BlackTea);
            if(!FieldNotes.IsEmpty())
            {
                Text(TEXT("手　记"),L,Y+17*Size,16.5f*Size,Red,1,0,85.f*Size,false,33);
                Swipe(L+83*Size,Y+30*Size,Span-86*Size,1.4f,Bark(.5f*Op),7);
                Y=Say(FieldNotes,Y+59.f*Size,18.65f*Size,32.f*Size,Brown);
            }
            Y+=FMath::Clamp((Bottom-Y-N*46.f*Size-Rows*33.f*Size)*.58f,19.f*Size,65.f);
            for(int I=0;I<N;I++)
            {
                const bool Here=I==E.Highlight;
                const auto& Lines=Replies[I];
                const float Step=(46.f+33.f*Lines.Num())*Size;
                const float CY=Y+.5f*Step;
                if(Here)
                {
                    Swipe(L-38,Y+4*Size,Span+75,Step-8*Size,Soot(.98f*Op),I+4,true);
                    Swipe(L-49,Y+9*Size,Span+95,Step-18*Size,Soot(.67f*Op),I+2);
                    Swipe(L-24,Y+Step-7*Size,Span+33,3*Size,Soot(.71f*Op),I);
                    Swipe(L-16,Y+5*Size,Span*.75f,2.3f*Size,Bark(.58f*Op),I+6);
                }
                else if(I>0 && I-1!=E.Highlight)Swipe(L-5,Y,Span+11,1.55f,Bark(.33f*Op),I+8);
                const float CX=L+19;
                if(Here)
                {
                    Field(CX,CY,19.f*Size,Rubric(.984f*Op),21);
                    Imprint(CX,CY,21.f*Size,Op,I);
                }
                Text(FString::FromInt(I+1),CX,CY-16.f*Size,18.5f*Size,Here?Hemp(Op):Red,0,.5f,26);
                float TY=CY-(33.f*Lines.Num()+1.f)*.5f*Size;
                for(const auto& Row:Lines)
                {
                    Text(Row,L+60,TY,19.2f*Size,Here?Alpha(Letter,Op):BlackTea,0,0,Span-58,false,9);
                    TY+=33.f*Size;
                }
                Y+=Step;
            }
            if(Tutor)
            {
                Text(E.Tutor.Kept()?TEXT("Y　换题　　左方向键　翻阅问札"):TEXT("Y　另换三问"),L,Foot,15.8f,Brown,0,0,357);
                Text(FString::Printf(TEXT("已答 %d 问"),E.Tutor.Turns),R,Foot,15.8f,Red,0,1,141);
            }
            if(Tale)
            {
                const auto& TaleBook=Folio.Tales[Folio.Colloquy];
                const auto& Scene=TaleBook.Now();
                if(Folio.Timed())
                {
                    const float Remaining=FMath::Clamp(Folio.Countdown/Folio.Duration,0.f,1.f);
                    Swipe(L-4,Foot-8,Span+13,5.41f,Bark(Op*.24f),4);
                    Swipe(L-4,Foot-8,(Span+13)*Remaining,5.41f,Red,3);
                    Text(TEXT("告辞或未答，皆作默然"),L,Foot+4,15.3f,Red,0,0,343.f);
                    Text(Folio.Quiet>0.f?TEXT("听罢起计"):FString::Printf(TEXT("余 %d 息"),FMath::CeilToInt(Folio.Countdown)),
                        R,Foot+4,16.3f,Red,0,1,155.f);
                }
                else
                {
                    if(!N && Y<Foot-133)
                    {
                        Swipe(L-9,Y-3,Span+17,1.6f,Bark(Op*.41f),3);
                        Text(Scene.bEnd?TEXT("后记"):TEXT("下回"),L,Y+15.f,20.f,Red,1);
                        Say(Phrases(Scene.Hint,20),Y+54.f,18.1f,30.f,Brown);
                    }
                    Text(Scene.bEnd?TEXT("这一折已记入异闻"):Scene.Title,L,Foot,16.2f,Red,0,0,Span-161);
                    Text(Folio.BoatAvailable(E)?TEXT("G　看渡船图"):TEXT("离席后 N　异闻"),R,Foot,15.5f,Brown,0,1,147);
                }
            }
            else if(E.Current()==ERiverVisit::Wells)
            {
                Text(E.Listening.Busy()?TEXT("循着木纹往上看"):E.Listening.bRead?
                    TEXT("离席后 B　珍玩中试听汴京六调"):TEXT("由西往东　·　依实物拨齿"),
                    L,Foot+8,16.f,Red,0,0,Span);
            }
            else if(E.Current()==ERiverVisit::Cabinet || E.Current()==ERiverVisit::Imprint)
            {
                const bool AtDesk=E.Current()==ERiverVisit::Imprint;
                Text(AtDesk && Folio.Primer>0?TEXT("校样可改　·　两处留印"):
                    Folio.Satchel.Contains(TEXT("ClayPrint"))?TEXT("离席后 B　行囊中可翻看青釉手印"):TEXT("天王殿　·　琵琶下有残笺"),
                    L,Foot+8,16.f,Red,0,0,Span);
            }
            else if(E.Current()==ERiverVisit::Quill)
            {
                if(E.Verse.State==FRiverVerse::Read)
                    Text(TEXT("离席后 B　珍玩中翻看羽觞题诗"),L,Foot+8,16.f,Red,0,0,Span);
                else if(!N)
                    Text(TEXT("静候羽觞靠岸"),L,Foot+8,16.f,Red,0,0,Span);
            }
            else if(E.Current()==ERiverVisit::Parcel || E.Current()==ERiverVisit::Peddler)
            {
                if(!Folio.Receipt.IsEmpty())Text(Folio.Receipt,L,Foot+8,16.f,Red,0,0,Span-161);
                Text(TEXT("离席后 B　行囊"),R,Foot+8,15.5f,Brown,0,1,151);
            }
            Swipe(L-10,Foot+40,Span+25,2.f,Bark(.58f*Op),3);
            if(N)Text(TEXT("数字键选择　　回车确认"),L,Foot+57,15.6f,BlackTea,0,0,310);
            Text((E.Current()==ERiverVisit::Cabinet || E.Current()==ERiverVisit::Imprint)?TEXT("E　收手"):
                 E.Current()==ERiverVisit::Wells?TEXT("E　起身"):E.Current()==ERiverVisit::Quill?TEXT("E　离席"):E.Current()==ERiverVisit::Parcel?TEXT("E　起身"):TEXT("E　告辞"),R,Foot+57,16.5f,Red,0,1,123);
        }
