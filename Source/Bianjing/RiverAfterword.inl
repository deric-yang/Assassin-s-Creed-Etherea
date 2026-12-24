        // A single painting belongs to a single ending. Neighbouring panels
        // share a sheet in memory only. Keep filtering inside that panel.
        void Afterword(const ARiverEaves& E,UTexture2D* Rice,UTexture2D* Mist,UTexture2D* City)
        {
            const auto& J=E.Journal;
            const auto& V=J.Parting;
            const float Ink=V.Veil();
            if(Ink<=.001f)return;
            Rect(0,0,W,H,{.003f,.009f,.012f,Ink});
            Sheet(Mist,0,-H*.02f,W,H*1.04f,{.059f,.121f,.134f,Ink*.29f});
            if(!V.Showing() || !J.Tales.IsValidIndex(V.Book))return;
            const auto& T=J.Tales[V.Book];
            const auto& D=T.Scenes.FindChecked(V.Caption);
            const auto& A=T.Cast[V.Face];
            const auto& Spoken=D.Lines.FindChecked(A.Key);
            const float Fade=V.bLeaf?1.f:Ink*FMath::SmoothStep(.281f,.834f,V.Age);
            if(Fade<.001f)return;

            const float Y=(H-900.f)*.5f;
            const float X=(W-1600.f)*.5f;
            const float Down=14.f*(1-Fade);
            const float Left=X+78,Top=Y+65+Down;
            const float Page=X+1061+12.f*(1.f-Fade);
            const int Panel=D.bEnd?D.Panel:V.Book<3?3:V.Book-3;
            const FVector2D UV((Panel%2)*.5,(Panel/2)*.5);
            // The four miniature paintings share only the silk mount.
            constexpr float Width=904,Height=603;
            for(int I=4;I>0;--I)
                Rect(Left-8-I*4,Top-6-I*3,Width+16+I*9,Height+18+I*7,Alpha(Black,.17f*Fade));
            Sheet(Rice,Left-17,Top-15,Width+33,Height+31,{.65f,.604f,.471f,Fade},
                  FVector2D(.03,.19),FVector2D(.84,.68));
            Border(Left-12,Top-11,Width+24,Height+22,Bark(.86f*Fade));
            Border(Left-10,Top-9,Width+20,Height+18,Bark(.68f*Fade));
            Rect(Left-2,Top-2,Width+4,Height+4,Soot(Fade));
            if(E.AfterSilk && E.AfterSilk->GetResource())
                Sheet(E.AfterSilk,Left,Top,Width,Height,{1,1,1,Fade},
                      UV+FVector2D(.006,.009),UV+FVector2D(.494,.491));
            else Sheet(City,Left,Top,Width,Height,{1,1,1,Fade});
            const auto& Said=T.Found()?Spoken.Line:T.First;
            const auto Lines=Phrases(Said,30);
            const bool Annotated=T.Found() && !Spoken.Observation.IsEmpty();
            const float Start=Y+(Annotated?694.f:753.f)+Down-(Annotated?0.f:(Lines.Num()-1)*16.f);
            Text(T.Found()?A.Name:T.Area,Left-12,Start,24,Alpha(Brass,Fade),1,0,147,true,63);
            Swipe(Left+133,Start+15,34,1.44f,Alpha(Brass,Fade*.74f),18);
            for(int I=0;I<Lines.Num();++I)
                Text(Lines[I],Left+188,Start+2+I*39,21.1f,Alpha(Letter,Fade),0,0,Width-165,true,8);

            if(Annotated)
            {
                const auto Gloss=Phrases(Spoken.Observation,39);
                const float Footnote=Start+Lines.Num()*39.f+8.f;
                Text(TEXT("手记"),Left-12,Footnote,17.f,Alpha(Brass,Fade),1,0,121,true,46);
                for(int I=0;I<Gloss.Num();++I)
                    Text(Gloss[I],Left+88,Footnote+29*I,17.4f,Alpha(Parchment,Fade),0,0,Width-79,true,6);
            }
            // Title and colophon are real text and remain readable when
            // the picture is reimported. No seal is part of the painting.
            Paper(Rice,Page,0,W-Page,H,Fade);
            static const TCHAR* Volumes[]={TEXT("一"),TEXT("二"),TEXT("三"),TEXT("四"),TEXT("五"),TEXT("六")};
            Text(FString::Printf(TEXT("汴 梁 异 闻　　 卷 %s"),Volumes[FMath::Clamp(V.Book,0,5)]),
                 Page+61,Y+67,18,Bark(Fade),1,0,388,false,64);
            Swipe(Page+56,Y+116,417,1.55f,Bark(.61f*Fade),6);
            const auto& Heading=D.bEnd?D.Title:T.Title;
            const float PX=Page+391;
            const float PY=Y+159;
            const float Unit=FMath::Min(85.f,431.f/Heading.Len());
            for(int I=0;I<Heading.Len();I++)
            {
                const float Strength=V.bLeaf?1.f:FMath::SmoothStep(.33f+I*.052f,.748f+I*.052f,V.Age);
                Text(Heading.Mid(I,1),PX+3.f*FMath::Sin(1.74f*I),PY+I*Unit,Unit*.791f,Soot(Fade*Strength),1,.5f,112);
            }
            Stamp(D.bEnd?TEXT("终"):TEXT("引"),PX,Y+189+Heading.Len()*Unit,35,Fade);
            const float TitleX=Page+281;
            Line(TitleX+40,Y+155,TitleX+40,Y+637,Bark(.27f*Fade));
            const auto& Lead=D.bEnd?T.Title:D.Title;
            for(int I=0;I<Lead.Len();I++)
                Text(Lead.Mid(I,1),TitleX,PY+I*33,21.6f,Rubric(Fade),1,.5f,35);
            const auto Notes=Phrases(D.Hint,14);
            for(int K=0;K<Notes.Num();K++)
            {
                for(int I=0;I<Notes[K].Len();I++)
                {
                    const auto Lettering=Notes[K].Mid(I,1);
                    // Brackets in the body face right at the start of a
                    // column and left at its foot. A horizontal font can
                    // otherwise leave the second bracket looking like a 7.
                    const float PenX=Page+211.f-K*41.f;
                    const float PenY=PY+I*29.6f;
                    if(Lettering==TEXT("「") || Lettering==TEXT("」"))
                    {
                        const float Side=Lettering==TEXT("「")?1.f:-1.f;
                        const float CX=PenX+10*Side,CY=PenY+13-7*Side;
                        Line(CX-13*Side,CY,CX,CY,Soot(Fade),1.7f);
                        Line(CX,CY,CX,CY+16*Side,Soot(Fade),1.7f);
                        continue;
                    }
                    const bool End=FString(TEXT("，。、")).Contains(Lettering);
                    Text(Lettering,PenX+(End?11.f:0.f),PenY-(End?7.f:0.f),
                         18.9f,Soot(Fade),0,.5f,26);
                }
            }
            if(V.bLeaf)
            {
                if(T.Found())Text(J.Echo.IsEmpty()?TEXT("回车　听原话　　 Q　换人"):TEXT("回车　停听　　 Q　换人"),
                    Left-12,Y+846,15.6f,Alpha(Parchment,Fade*.83f),0,0,517,true);
                Text(TEXT("F　收画　　 Esc　返回"),Left+Width,Y+846,15.6f,Alpha(Letter,Fade*.9f),0,1,419,true);
            }
            else
            {
                Text(TEXT("N　异闻中可重看"),Left-12,Y+846,15.6f,Alpha(Parchment,Fade*.89f),0,0,447,true);
                const float L=212*FMath::Clamp((V.Age-1.f)/FMath::Max(V.Life-2.12f,.1f),.0f,1.f);
                Swipe(Left+538,Y+858,216,1.9f,Alpha(Parchment,Fade*.35f),11);
                if(L>2)Swipe(Left+538,Y+858,L,2.f,Alpha(Brass,Fade),11);
                Text(TEXT("E　收画"),Left+Width,Y+846,15.6f,Alpha(Letter,Fade*.91f),0,1,228,true);
            }
        }
