        void FlowerVerse(const FRiverFengle& Show,float Op)
        {
            // Local cue positions from the two recorded readings. The
            // final pause leaves all four lines visible to the listener.
            const bool Water=Show.Last==269;
            static const TCHAR* Lines[][4]={
                {TEXT("春风吹过小桥东"),TEXT("一树梨花半树红"),TEXT("莫问今宵谁作主"),TEXT("金翅一开百鸟相逢")},
                {TEXT("隔水人家尽放灯"),TEXT("桥头卖酒夜三更"),TEXT("谁家灯底留名字"),TEXT("流到天明字尚清")}};
            static constexpr float Onsets[][4][8]={
                {{0,.24f,.64f,.88f,1.12f,1.28f,1.52f},{2.2f,2.56f,2.72f,2.96f,3.44f,3.76f,4.f},
                 {5.12f,5.28f,5.44f,5.68f,6.2f,6.32f,6.56f},{7.28f,7.6f,7.88f,8.f,8.8f,9.12f,9.44f,10.08f}},
                {{0,.24f,.48f,.72f,1.12f,1.36f,1.6f},{2.48f,2.72f,2.96f,3.28f,3.84f,4.16f,4.4f},
                 {5.6f,5.92f,6.08f,6.4f,6.64f,6.88f,7.12f},{7.92f,8.16f,8.4f,8.64f,9.28f,9.68f,10.08f}}};
            const int32 N=Water?1:0;
            const float T=Show.Elapsed;
            const float A=Op*FMath::SmoothStep(0.f,.413f,T)*(1.f-FMath::SmoothStep(12.96f,14.47f,T));
            if(A<.001f)return;
            const float Top=FMath::Max(64.f,H*.22f-56.f);
            const float X=W-88.f;
            Wash(W-476.f,0,476.f,H,.753f*A,true);
            const FLinearColor Gold(1.f,.671f,.293f);
            const FString Title=Water?TEXT("水灯"):TEXT("百鸟朝春");
            for(int32 J=0;J<Title.Len();++J)
                Text(Title.Mid(J,1),X,Top+J*46.f,32.5f,Alpha(Gold,A),1,.5f,48.f,true);
            const float SealY=Top+Title.Len()*46.f+13.f;
            Rect(X-16.f,SealY,32.f,59.f,Alpha(Lacquer,A));
            Border(X-13.1f,SealY+2.3f,26.1f,54.2f,Alpha(Letter,.76f*A));
            const FString Name=Water?TEXT("琥珀"):TEXT("流莺");
            for(int32 J=0;J<2;++J)Text(Name.Mid(J,1),X,SealY+4.f+J*24.f,15.5f,Alpha(Letter,A),0,.5f);
            Line(X-39.f,Top+6.f,X-39.f,Top+357.f,Alpha(Gold,.54f*A),1.15f);
            for(int32 I=0;I<4;++I)
            {
                const auto* Words=Lines[N][I];
                const float Lead=Onsets[N][I][0];
                const float Fade=FMath::SmoothStep(Lead-.24f,Lead+.11f,T);
                if(Fade<=0.f)continue;
                for(int32 J=0;Words[J];++J)
                {
                    const float D=T-Onsets[N][I][J];
                    const float Ink=.33f+.67f*FMath::SmoothStep(-.154f,.055f,D);
                    const float Glow=FMath::SmoothStep(-.149f,0.f,D)*(1.f-FMath::SmoothStep(.078f,.427f,D));
                    Text(FString::Chr(Words[J]),X-78.f-51.6f*I,Top+27.f+J*41.3f+(1.f-Fade)*5.f,
                         27.f,Alpha(FMath::Lerp(Letter,Gold,Glow),Ink*Fade*A),1,.5f,44.f,true);
                }
            }
        }

        void Audience(const ARiverEaves& E,UTexture2D* Rice)
        {
            const float Op=FMath::SmoothStep(.31f,.88f,E.Blend());
            if(Op<.003f)return;
            if(E.Fengle.Curtain())
            {
                ShadeMargin(false);
                const float Veil=E.Fengle.Shade();
                if(Veil>0.f)Rect(0,0,W,H,FLinearColor(.004f,.002f,.001f,Veil));
                if(E.Fengle.Scene==FRiverFengle::EScene::Sticks)
                {
                    const auto& Beat=E.Fengle;
                    const float T=Beat.Elapsed-Beat.First;
                    const float Focus=FMath::SmoothStep(.22f,.83f,Beat.Elapsed)*Op;
                    const float X=W*.5f,Y=H-119.f;
                    const FLinearColor Gold=Alpha(FLinearColor(1.f,.685f,.25f),Focus);
                    const FLinearColor Bone=Alpha(Letter,Focus);
                    const FLinearColor Clay=Alpha(FLinearColor(.777f,.313f,.198f),Focus);
                    Wash(X-360,Y-36,720.f,103.f,.81f*Focus,true);
                    Line(X-159,Y,X+159,Y,Alpha(Parchment,.335f*Focus),1.f);
                    for(int32 I=0;I<5;++I)
                    {
                        const float K=X+(I-2)*64.f;
                        const bool Hit=(Beat.Struck>>I)&1;
                        const bool Miss=!Hit && (T>I+.179f || ((Beat.Played>>I)&1));
                        const float D=I-T;
                        const float A=FMath::Clamp(D,0.f,1.f);
                        Diamond(K,Y,9.6f,Hit?Gold:Miss?Clay:Bone,1.83f);
                        if(Hit || Miss)Diamond(K,Y,3.31f,Hit?Gold:Clay,4.f);
                        if(!Miss && !Hit && D>-.179f && D<=1.f)
                        {
                            Diamond(K,Y,10.f+16.f*A,Gold,3.2f);
                            if(D<.179f)Diamond(K,Y,3.45f,Bone,3.76f);
                        }
                        if((Beat.Perfect>>I)&1)Diamond(K,Y,14.1f,Gold,1.1f);
                    }
                    const bool Done=T>=4.45f;
                    const bool Just=Beat.Elapsed-Beat.Marked<.469f;
                    const TCHAR* Feedback=FMath::Abs(Beat.Offset)<.093f?TEXT("正中"):
                        FMath::Abs(Beat.Offset)<.179f?TEXT("合拍"):Beat.Offset<0.f?TEXT("早了"):TEXT("迟了");
                    Text(Done?Beat.Verdict():Just?FString(Feedback):
                         FString(TEXT("金线合拢时按空格或左键，跟五声重鼓")),
                         X,Y+24.f,18.6f,Just && !Done?Gold:Bone,0,.5f,612.f,true,3);
                    Text(E.Fengle.Caption(),84.f,H-78.f,16.f,Alpha(Parchment,Op),0,0,328,true,8);
                }
                else if(E.Fengle.Verse())
                {
                    FlowerVerse(E.Fengle,Op);
                    Text(E.Fengle.Last==269?TEXT("《水灯》　琥珀作词　流莺吟诵"):TEXT("《百鸟朝春》　流莺开场　青鸾领舞"),
                         W*.5f,H-91.f,20.f,Alpha(Letter,Op),0,.5f,868.f,true,19);
                }
                else Text(E.Fengle.Caption(),W*.5f,H-91.f,22.f,Alpha(Letter,Op),0,.5f,940.f,true,17);
                Text(TEXT("E　离开"),W-61.f,H-78.f,16.f,Alpha(Parchment,Op),0,1,0,true);
                return;
            }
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
