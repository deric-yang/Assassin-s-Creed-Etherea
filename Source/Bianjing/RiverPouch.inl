        // B and N open two leaves on the same desk. Keep the cloth and
        // rim lighting clear of the ink panel even on a 4:3 display.
        void Pouch(const ARiverEaves& E,UTexture2D* Rice,UTexture2D* Mist)
        {
            const auto& J=E.Journal;
            if(J.Glean.bOpen){Gleanings(E,Rice,Mist);return;}
            const float Deck=(H-900.f)*.5f;
            const float Right=W-591.f,Left=(W-1600.f)*.21f+55.f;
            const float Top=Deck+59.f;
            const float CX=(Right+Left+287.f)*.5f;
            const float CY=Deck+465.f;
            const float Limit=Right-Left-32.f;
            Rect(0,0,W,H,FLinearColor(.003f,.008f,.009f,.963f));
            Sheet(Mist,-37,0,W+62,H,{.024f,.046f,.041f,.33f});
            Rect(0,0,W,H,FLinearColor(.001f,.007f,.009f,.42f));
            Text(J.bDiary?TEXT("汴梁异闻"):TEXT("行囊"),Left-2.f,Top-15,49,Letter,1,0,282,true,77);
            Stamp(J.bDiary?TEXT("录"):TEXT("藏"),Left+(J.bDiary?277:152),Top+34,31,1);
            if(!J.bIsolated && (!J.bWritable || J.bRecovered))
            {
                Text(J.bWritable?TEXT("已从备份接续"):TEXT("本次游历无法保存"),
                    Left+340,Top+24,17,J.bWritable?Brass:FLinearColor(1.f,.41f,.31f),1,0,Limit-621,true);
            }
            if(!J.bDiary)
            {
                if(J.bIsolated || (J.bWritable && !J.bRecovered))
                    Text(TEXT("G　拾遗笺"),Left+315,Top+13,21,Brass,1,0,205,true,36);
                Text(FString::Printf(TEXT("共 %d 件　　 钱 %d 文"),J.Satchel.Num(),J.Change),
                    Right-62,Top+17,18,Parchment,0,1,360,true,29);
                const float Spacing=FMath::Min(Limit/7.f,133.f);
                for(int I=0;I<=6;++I)
                {
                    const float X=Left+56+Spacing*I;
                    const bool Current=I==J.Page;
                    if(Current)
                    {
                        Swipe(X-64,Top+80,130,49,Hemp(.96f),I+2,true);
                        Swipe(X-58,Top+124,121,2.3f,Rubric(),16);
                    }
                    Text(J.TabName(I),X,Top+86.f,23.f,Current?Soot():Alpha(Letter,.851f),1,.5f,107);
                }
            }
            else Text(TEXT("世间怪事，且听各人分说。"),Right-59,Top+21,19,Alpha(Parchment,.87f),1,1,440,true,72);
            Swipe(Left-15.f,J.bDiary?Top+72:Top+141,Limit,1.28f,Alpha(Parchment,.47f),3);
            const float L=Right+53.f,R=W-52.f,Width=R-L;
            const float Upper=Top+20;
            if(!J.bDiary && J.Selected())
            {
                // Black is neutral in the additive pass. Fine cutouts retain
                // the actual silhouette of the specimen over the ink wash.
                if(E.Specimen && E.Specimen->GetResource() && J.Profile==J.Selected()->Key)
                {
                    const float A=FMath::Min(J.bFitting?557.f:607.f,Limit-263.f);
                    const auto Start=XY(CX-A*.5f,CY-A*.5f+18);
                    FCanvasTileItem Tile(Start,E.Specimen->GetResource(),XY(A,A),FLinearColor::White);
                    Tile.BlendMode=SE_BLEND_Additive;
                    C->DrawItem(Tile);
                }
            }
            Paper(Rice,Right,0,601,H,1.f);
            auto Paragraph=[&](const FString& Body,float Y,float Size,float LineHeight,int Count,FLinearColor Dye)
            {
                for(const auto& Part:Phrases(Body,Count))
                {
                    Text(Part,L,Y,Size,Dye,0,0,Width,false,8);
                    Y+=LineHeight;
                }
                return Y;
            };
            auto Rule=[&](float Y)
            {
                Swipe(L-14,Y,Width+32,2.f,Bark(.69f),7);
                Swipe(L-12,Y-1.f,116,3.81f,Bark(.87f),4);
            };
            auto Ribbon=[&](float Y,const FString& Message)
            {
                Swipe(L-26,Y,Width+55,56,Soot(.965f),11,true);
                Text(Message,L+Width*.5f,Y+11.f,19,Letter,0,.5f,Width-14);
            };
            auto Small=[&](float Y,const FString& Caption,const FString& Detail)
            {
                Text(Caption,L,Y,16.7f,Rubric(),1,0,92.f,false,81);
                Text(Detail,R,Y+1.f,16.5f,Bark(),0,1,Width-115);
            };
            auto PageTitle=[&](const FString& Caption,const TCHAR* SealMark)
            {
                const float Len=Text(Caption,L-3,Upper,39.f,Soot(),1,0,Width-56,false,21);
                Stamp(SealMark,L+Len+19,Upper+34.f,29,1.f);
                Rule(Upper+74.f);
            };
            auto Controls=[&](const FString& Direction,const FString& Footer)
            {
                Swipe(Left-16,Top+710,Limit,1.61f,Alpha(Parchment,.35f),1);
                Text(Direction,Left,Top+727,15.7f,Letter,0,0,Limit-26,true,13);
                Text(Footer,Left,Top+771,15.7f,Parchment,0,0,Limit-26,true,9);
                Text(TEXT("Esc　合卷"),Right-57,Top+771,15.7f,Letter,0,1,153,true,11);
            };
            if(J.bDiary)
            {
                if(!J.Tales.IsValidIndex(J.Book))return;
                for(int I=0;I<J.Tales.Num();I++)
                {
                    const auto& Row=J.Tales[I];
                    const float Y=Top+104+93.f*I;
                    const bool Pick=I==J.Book;
                    if(Pick)
                    {
                        Swipe(Left-26,Y+3,380,82,Alpha(FLinearColor(.09f,.128f,.113f),.96f),I,true);
                        Imprint(Left+22,Y+44,18.f,1.f,I);
                    }
                    if(Row.Now().bEnd)Stamp(TEXT("终"),Left+22,Y+44,23,1.f);
                    else Field(Left+22,Y+44,Row.Found()?6:3,Row.Found()?Brass:Slate,8);
                    Text(Row.Title,Left+56,Y+4,24.f,Pick?Parchment:Letter,1,0,238,false,58);
                    Text(Row.Area,Left+57,Y+47,15.f,Alpha(Letter,.71f),0,0,221);
                    if(I==J.Trail)Text(TEXT("循迹"),Left+301,Y+28,15.f,Brass,1,1);
                }
                const auto& T=J.Tales[J.Book];
                const float X=Left+397.f;
                const float A=Right-X-74.f;
                const auto* Memory=J.Recall();
                const bool Reading=Memory!=nullptr;
                const bool Former=Reading && J.Featured>=T.Route.Num();
                const auto& D=Reading?*Memory:T.Now();
                Text(Former?TEXT("别卷结局"):Reading?TEXT("旧事重温"):TEXT("卷首"),X,Top+121,19,Brass,1,0,A,false,92);
                if(Reading)Text(FString::Printf(TEXT("%d ／ %d"),J.Featured+1,J.Memories.Num()),
                                X+A,Top+121,16,Letter,0,1,116);
                float Y=Top+176;
                for(const auto& LineText:Phrases(T.First,16))
                {
                    Text(LineText,X,Y,20,Letter,0,0,A,true);Y+=40;
                }
                Y+=41;
                Text(Reading?TEXT("当日去向"):TEXT("人物去向"),X,Y,19,Brass,1,0,A,false,83);Y+=63;
                const bool Same=J.Book==J.Trail && T.Cast.IsValidIndex(J.Seek) && T.Cast[J.Seek].Key==J.Guide;
                for(int32 Index=0;Index<T.Cast.Num();++Index)
                {
                    const auto& Person=T.Cast[Index];
                    const bool Glint=Index==(Reading?J.Witness:J.Seek);
                    if(Glint)
                    {
                        Swipe(X-14,Y-9,A+28,47,Hemp(.927f),Index,true);
                        Field(X-3,Y+12,3.27f,Rubric(),8);
                    }
                    const auto* M=D.Locations.Find(Person.Key);
                    const auto& Point=T.Spots.FindChecked(M?*M:Person.Key);
                    const bool Guiding=!Reading && J.Book==J.Trail && Person.Key==J.Guide;
                    Text(Person.Name,X+9,Y,19,Glint?Soot():Parchment,1,0,125,false,44);
                    if(Guiding)Stamp(TEXT("寻"),X+136,Y+14,21,1.f);
                    Text(Point.Name,X+A-6,Y+1,17,Glint?Bark():Letter,0,1,A-167,true);
                    Swipe(X-7,Y+40,A+18,1.56f,Alpha(Parchment,.29f),2);
                    Y+=57;
                }
                Y+=27;
                if(const auto* Evidence=J.Find(T.Clue))
                {
                    const bool Owned=J.Satchel.Contains(T.Clue);
                    Text(Owned?TEXT("随身证物"):TEXT("访物"),X,Y,17,Owned?Brass:Slate,1,0,122);
                    Text(Owned?Evidence->Name:Evidence->Found,X+A,Y,16.8f,Letter,0,1,A-132,true);
                }
                PageTitle(T.Title,Reading?TEXT("阅"):T.Now().bEnd?TEXT("终"):TEXT("记"));
                Small(Upper+99,Reading?TEXT("旧闻"):T.Found()?TEXT("这一折"):TEXT("未闻"),D.Title);
                // A remembered page also holds the witness and a margin note.
                // Use the full sheet width there. Leave the ordinary route page
                // and its larger heading alone.
                float InkY=Reading?Paragraph(D.Hint,Upper+144,19.1f,31,22,Soot())+16:
                                    Paragraph(D.Hint,Upper+157,20.5f,37,17,Soot())+23;
                if(Reading)
                {
                    const auto& Lead=T.Cast[J.Witness];
                    Text(FString::Printf(TEXT("%d ／ %d"),J.Witness+1,T.Cast.Num()),R,InkY,16.f,Bark(),0,1,90);
                    Text(Lead.Name+TEXT("当日说"),L,InkY,18.f,Rubric(),1,0,302.f,false,27);
                    const auto& Voice=D.Lines.FindChecked(Lead.Key);
                    InkY=Paragraph(Voice.Line,InkY+35,18.f,30,23,Bark());
                    if(!Voice.Observation.IsEmpty())
                    {
                        Text(TEXT("手记"),L,InkY+11,16.9f,Rubric(),1,0,128.f,false,27);
                        Paragraph(Voice.Observation,InkY+47,17.35f,28.f,24,Soot());
                    }
                }
                else if(T.Found())
                {
                    Text(TEXT("来路"),L,InkY,18.3f,Rubric(),1,0,143,false,63);InkY+=42.f;
                    for(int I=FMath::Max(0,T.Route.Num()-4);I<T.Route.Num();++I)
                    {
                        const auto& Leaf=T.Scenes.FindChecked(T.Route[I]);
                        const bool Last=I+1==T.Route.Num();
                        Field(L+7,InkY+13,Last?5.f:3.f,Last?Rubric():Bark(),12);
                        if(!Last)Line(L+7,InkY+18,L+7,InkY+46,Bark(.51f));
                        Text(Leaf.Title,L+26,InkY,17.1f,Last?Rubric():Soot(),0,0,Width-32);
                        InkY+=38;
                    }
                }
                Rule(Top+536);
                int Number=0;
                for(const auto& It:T.Scenes)Number+=int(It.Value.bEnd);
                Small(Top+552,TEXT("读过"),FString::Printf(TEXT("%d 折　　收录结局 %d／%d"),T.Route.Num(),T.Endings.Num(),Number));
                if(J.bReview)Ribbon(Top+605,TEXT("回车重叙，保留物品与已读结局　Esc 取消"));
                else if(Reading)Ribbon(Top+605,J.Echo.IsEmpty()?TEXT("Q　换人　　回车　重听"):TEXT("Q　换人　　回车　停听"));
                else if(J.Flash>0)Ribbon(Top+605,J.Status);
                else if(T.Cast.IsValidIndex(J.Seek))
                    Ribbon(Top+605,Same?FString(TEXT("回车　收起指引")):FString(TEXT("回车　去找"))+T.Cast[J.Seek].Name);
                else Ribbon(Top+605,T.Now().bEnd?TEXT("R　从头再叙"):TEXT("回车　循迹"));
                if(!J.bReview)
                {
                    Text(D.bEnd?TEXT("F　赏结局笺画"):TEXT("F　看卷首笺画"),
                        X,Top+628,18.f,Brass,1,0,A*.431f,true,47);
                    if(!Reading)
                    {
                        const bool Traced=J.Trail==J.Book && J.Guide==T.Trace.Body;
                        Text(Traced?FString(TEXT("T　收起物迹")):TEXT("T　寻")+T.Trace.Title,
                            X+A,Top+628,18.f,Traced?Parchment:Brass,1,1,A*.557f,true,47);
                    }
                }
                Controls(Reading?TEXT("上下　换卷　　 左右　翻阅　　 Q　换人　　 回车　听原话"):
                    D.bEnd?TEXT("上下　选异闻　　左右　重读　　Q　选人　　回车　循迹　　R　重叙"):
                    TEXT("上下　选异闻　　左右　重读各折与旧结局　　Q　选人　　回车　循迹"),J.BoatAvailable(E)?TEXT("G　看渡船图　　 B　查看行囊"):TEXT("B　查看行囊"));
                return;
            }
            const int32 Count=J.Listing.Num();
            constexpr int32 PerPage=9;
            const int32 Start=FMath::Clamp(J.Row-4,0,FMath::Max(0,Count-PerPage));
            const auto* A=J.Selected();
            if(A)
            {
                for(int I=Start;I<FMath::Min(Count,Start+PerPage);++I)
                {
                    const auto* Item=J.Find(J.Listing[I]);
                    if(!Item)continue;
                    const bool Active=I==J.Row;
                    const float Y=Top+176+(I-Start)*54.f;
                    if(Active)
                    {
                        Swipe(Left-22,Y-7,311,53,Hemp(.937f),I,true);
                        Swipe(Left-17,Y+42,293,2.1f,Bark(.622f),I);
                    }
                    if(J.Equipped(*Item))Stamp(TEXT("佩"),Left+13,Y+19,23,1.f);
                    else Field(Left+13,Y+19,4,Active?Rubric():Slate,4);
                    Text(Item->Name,Left+39,Y+2,19.4f,Active?Soot():Letter,0,0,224);
                }
                if(Count>PerPage)
                {
                    Line(Left+294,Top+172,Left+294,Top+652,Alpha(Slate,.41f));
                    const float Height=480.f*PerPage/Count;
                    const float Y=Top+172+480.f*Start/Count;
                    Line(Left+294,Y,Left+294,Y+Height,Parchment,3.1f);
                }
                Text(FString::Printf(TEXT("%d　／　%d"),J.Row+1,Count),Left+15,Top+664,14,Slate,0,0,234);
                Text(FString::Printf(TEXT("%.0f%%"),100.*J.Zoom),Right-59,Top+664,14,Slate,0,1);
                PageTitle(A->Name,J.Equipped(*A)?TEXT("佩"):TEXT("藏"));
                Small(Upper+98,J.TabName(A->Kind+1),A->Found);
                float Y=Paragraph(A->Story,Upper+158,19.7f,36,18,Soot());
                if(!A->Letter.IsEmpty())
                {
                    // A note may also carry a lead. Reserve the last line
                    // for it instead of writing it over the salutation.
                    const bool Lead=!A->Effect.IsEmpty();
                    const bool Full=Lead || (A->Letter.Len()>95 && Y>Upper+236);
                    Text(TEXT("展信"),L,Y+(Full?14:28),18.6f,Rubric(),1,0,173,false,81);
                    const float End=Paragraph(A->Letter,Y+(Full?54:73),18.1f,Full?30:32,19,Bark());
                    if(Lead)Text(A->Effect,L,End+8.f,17.4f,Rubric(),0,0,Width);
                }
                else if(!A->Effect.IsEmpty())Paragraph(A->Effect,Y+39,18.f,33,19,Rubric());
                Rule(Top+536);
                const bool Clothes=A->Kind<2,Magic=A->Kind==5;
                const bool Clue=A->Kind==2 && J.Tales.ContainsByPredicate([&](const auto& T){return T.Clue==A->Key;});
                FString Command=Clue?TEXT("回车　翻阅相关异闻"):Clothes?J.Equipped(*A)?TEXT("已穿戴"):TEXT("回车　换上"):
                    Magic?J.Equipped(*A)?TEXT("回车　解下"):TEXT("回车　佩带"):J.bEnhanced?TEXT("回车　收回"):TEXT("回车　细看");
                if(A->Key==TEXT("EarCup") && J.LeafVerse>=0)
                {
                    int32 CountPoems=0;
                    for(int32 I=0;I<9;++I)if(J.Verses&(1<<I))++CountPoems;
                    Text(FString::Printf(TEXT("《%s》"),*FRiverVerse::Title(J.LeafVerse)),L,Y+32,19,Rubric(),1,0,198);
                    Text(FString::Printf(TEXT("已题 %d 首"),CountPoems),L+Width,Y+34,16,Bark(),0,1,173);
                    Paragraph(FRiverVerse::Stanza(J.LeafVerse),Y+75,19.5f,36,17,Soot());
                    Command=CountPoems>1?TEXT("回车　翻读下一首"):TEXT("回到曲水席，可续新笺");
                }
                if(A->Key==TEXT("DoubleFan"))
                {
                    const bool Night=J.bTurningOver;
                    Text(Night?TEXT("井底天　·　阿晚"):TEXT("传杯　·　晚晴"),L,Y+157,23,Soot(),1,0,Width);
                    for(int32 I=0;I<2;++I)
                        Swipe(L+I*56.f,Y+212,43.f,I==int32(Night)?4.62f:2.8f,I==J.Air-6?Rubric():Bark(.64f),I+2);
                    Command=J.Air>=6?TEXT("回车　翻面换曲　　 R　听回此地"):TEXT("回车　听扇中曲　　 Q　翻面");
                }
                if(A->Key==TEXT("MoonHares"))
                {
                    constexpr const TCHAR* Airs[]={TEXT("一　桥下两桨　·　汴河"),TEXT("二　市声渐远　·　街市"),
                        TEXT("三　满场花　·　瓦舍"),TEXT("四　墨未干　·　书院"),TEXT("五　一龛微雨　·　山寺"),
                        TEXT("六　天尽头　·　郊野")};
                    const bool Listening=J.Air>=0 && J.Air<UE_ARRAY_COUNT(Airs);
                    Text(Listening?Airs[J.Air]:TEXT("汴京六调"),L,Y+152,21,Soot(),1,0,Width);
                    for(int32 I=0;I<6;++I)
                    {
                        const float X0=L+I*43.f;
                        Swipe(X0,Y+212,31.f,I==J.Air?5.1f:2.6f,I==J.Air?Rubric():Bark(.54f),I%4);
                    }
                    Command=Listening?TEXT("回车　下一调　　 R　听回此地"):TEXT("回车　拨轮试听");
                }
                if(A->Key==TEXT("WellSeal"))
                {
                    const int32 Collected=J.Glean.Count(J);
                    Command=Collected==J.Glean.Leaves?TEXT("Q　看印底　　R　钤下城印"):TEXT("Q　看印底　　 回车　细看");
                    Text(FString::Printf(TEXT("拾遗笺　　%d ／ %d"),Collected,J.Glean.Leaves),L,Y+109,19.6f,Rubric(),1,0,Width);
                    Paragraph(Collected==J.Glean.Leaves?TEXT("印底的朱纹，与掌心的纹路一一相合。"):TEXT("一座城，还少几笔。按 G 翻开拾遗笺。"),
                        Y+160,17.4f,32,19,Bark());
                }
                if(A->Kind==1 && J.Equipped(*A))Command=TEXT("已配在身");
                if(const TCHAR* Act=J.Riddle())
                {
                    if(J.bStudy && J.Fold>=.91 && A->Letter.IsEmpty())
                    {
                        const auto* Found=J.Reading();
                        if(Found)Paragraph(Found,Y+(A->Key==TEXT("ClayPrint")?41:126),17.5f,32,19,Bark());
                    }
                    const bool Reversed=J.bStudy && A->Key==TEXT("ReverseScript");
                    const TCHAR* Opposite=Reversed?(J.bTurningOver?TEXT("老旦"):TEXT("小旦")):TEXT("翻面");
                    Command=FString::Printf(TEXT("R　%s　　Q　%s　　回车　%s"),Act,Opposite,
                        (A->Key==TEXT("ClayPrint") || A->Crossing())?(J.bEnhanced?TEXT("收回"):TEXT("细看")):TEXT("异闻"));
                }
                if(Clothes)
                {
                    const FString Action=J.bFitting?TEXT("R　看原物"):A->Kind==0?TEXT("R　试穿"):TEXT("R　试佩");
                    Command=Action+TEXT("　　 ")+Command;
                    if(J.bFitting)
                        Text(TEXT("试衣镜"),Left+324,Top+663,17.3f,Parchment,1,0,125,false,32);
                }
                if(J.Flash>0)Command=J.Status;
                if(!J.bWritable && !J.bIsolated)
                    Text(TEXT("旧档未能读写，本次进度暂存于此行。"),L,Top+549,15,Rubric(),0,0,Width);
                else if(A->Crossing() && A->Letter.IsEmpty())
                {
                    const auto Lead=River::Penny::Next(J.Satchel);
                    Stamp(TEXT("记"),L+13,Top+564,23,1.f);
                    Text(River::Penny::Hint(Lead),L+38,Top+549,16.8f,Bark(),0,0,Width-38);
                }
                Ribbon(Top+598,Command);
            }
            else
            {
                PageTitle(J.TabName(J.Page),TEXT("寻"));
                Paragraph(TEXT("此页尚空。"),Upper+165,21,39,17,Bark());
                const TCHAR* Tips[]={TEXT(""),TEXT(""),TEXT(""),TEXT("到芸窗东墙下，看看风吹来的废纸。"),
                    TEXT("试泉亭后的石级，留有一封未寄出的家信。"),TEXT("观澜阁上，窗下还有一只青盏。"),
                    TEXT("往油行巷去。高行商那一担里，有一盏不吃灯油的灯。")};
                Paragraph(Tips[J.Page],Upper+235,18.1f,34,19,Soot());
                Text(TEXT("且待有缘"),Left+3,Top+190,24,Alpha(Letter,.74f),1,0,214,false,127);
            }
            Controls(J.bFitting?TEXT("左右　分类　　 上下　换物　　 左键拖动　转身　　 滚轮　缩放　　 右键　复位"):
                TEXT("左右　分类　　 上下　选物　　 左键拖动　旋转　　 滚轮　缩放　　 右键　复位"),
                J.bFitting?TEXT("Q　看另一面　　 放大后上下拖动　看眉眼与衣角　　 回车　换上"):
                A && J.Riddle() && !A->Crossing()?TEXT("N　翻阅异闻　　 回车　查阅此卷"):TEXT("Q　翻面　　 N　翻阅异闻　　 回车　使用或细看"));
        }
        void Lead(const ARiverRunner& P)
        {
            const auto& J=P.Eaves->Journal;
            if(J.Obtained>0.f || J.HintAge>0.f)
            {
                const bool Found=J.Obtained>0.f;
                const float Fade=FMath::SmoothStep(.0f,.46f,Found?J.Obtained:J.HintAge);
                const auto Notice=Found?J.Receipt:FString(TEXT("铃中隐有微响"));
                Wash(W-466,H-231,491,69,.65f*Fade,true);
                Text(Notice,W-57,H-217,21,Alpha(Parchment,Fade),1,1,396,true,37);
            }
            if(J.Trail==INDEX_NONE || J.Objective.IsEmpty() || P.bQuitConfirm)return;
            const FVector D=J.Destination-P.GetActorLocation()+FVector(.0,.0,92.);
            const double Distance=.01*D.Size2D();
            const double Aim=FMath::DegreesToRadians(D.Rotation().Yaw-P.GetControlRotation().Yaw);
            const float X=67.f,Y=173.f;
            Wash(0,Y-29,498,61,.591f);
            Imprint(X,Y,16,.91f);
            if(Distance>1.18)
            {
                const FVector2D Tip=FVector2D(X,Y)+FVector2D(FMath::Sin(Aim),-FMath::Cos(Aim))*11.;
                for(double Angle:{-2.391,2.391})Line(Tip.X,Tip.Y,X+6.*FMath::Sin(Aim+Angle),Y-6.*FMath::Cos(Aim+Angle),Brass,2.11f);
            }
            else Field(X,Y,5,Brass,11);
            const auto Where=Distance>2.4?FString::Printf(TEXT("%.0f 米"),Distance):
                D.Z>121.?FString(TEXT("上方")):D.Z<-121.?FString(TEXT("下方")):FString(TEXT("近旁"));
            Text(J.Objective+TEXT("　 ")+Where,99,Y-14,16,Parchment,0,0,376,true,17);
        }
