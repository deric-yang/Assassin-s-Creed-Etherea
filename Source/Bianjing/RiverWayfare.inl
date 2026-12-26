        void Transit(const URiverWayfare& Trip,UTexture2D* Clouds)
        {
            const float X=W*.5f,Y=H*.5f;
            if(!Trip.Moving())
            {
                Rect(0,0,W,H,Alpha(Black,.594f));
                Rect(X-331,Y-148,662,304,Alpha(Black,.7f));
                Rect(X-326,Y-149,652,298,Alpha(Tide,.99f));
                Sheet(Clouds,X-322,Y-146,644,290,Alpha(Slate,.105f));
                Border(X-318,Y-141,636,282,Alpha(Brass,.53f));
                Line(X-265,Y-80,X-100,Y-80,Alpha(Brass,.59f));
                Line(X+100,Y-80,X+265,Y-80,Alpha(Brass,.59f));
                Text(TEXT("登高望远"),X,Y-99,21,Brass,1,.5f,181,true,217);
                Text(FString::Printf(TEXT("是否确认传送到「%s」？"),*Trip.Destination),
                    X,Y-50,30,Letter,0,.5f,573,true);
                int32 Selected=Trip.Hover?Trip.Hover:Trip.Focus;
                for(int32 Signum:{-1,1})
                {
                    const bool Yes=Signum==1,Focus=Selected==Signum;
                    const float U=X+Signum*115.5f;
                    Rect(U-103.5f,Y+49,207,62,Yes?Alpha(Lacquer,Focus?.99f:.69f):Alpha(Black,Focus?.66f:.43f));
                    Border(U-103.5f,Y+49,207,62,Alpha(Focus?Brass:Slate,Focus?.94f:.48f));
                    Text(Yes?TEXT("E　确认传送"):TEXT("Esc　取消"),U,Y+61,22,Focus?Letter:Parchment,0,.5f,185,true);
                }
                return;
            }
            const float A=Trip.Curtain();
            if(A<=.001f)return;
            const float Progress=FMath::Min(1.f,Trip.Time/Trip.Finish);
            // Fit the painted sheet to the whole screen, retaining the
            // horizon on narrow and ultrawide displays. Text stays live.
            if(Trip.Picture && Trip.Picture->GetResource())
            {
                const float Ratio=float(Trip.Picture->GetSizeX())/FMath::Max(1,Trip.Picture->GetSizeY());
                const float L=FMath::Max(W,H*Ratio);
                Sheet(Trip.Picture,(W-L)*.5f,(H-L/Ratio)*.5f,L,L/Ratio,Alpha(FLinearColor::White,A));
            }
            else Rect(0,0,W,H,Alpha(Tide,A));
            TArray<FCanvasUVTri> Folds;
            for(int I=0;I<7;++I)
            {
                auto Band=[&](float K)
                {
                    return Alpha(Black,A*.963f*FMath::SmoothStep(0.f,5.49f,K));
                };
                const float D=H-315+45*I;
                FCanvasUVTri T{};
                T.V0_Pos=XY(0,D);T.V1_Pos=XY(W,D);T.V2_Pos=XY(W,D+45);
                T.V0_Color=T.V1_Color=Band(I);T.V2_Color=Band(I+1);
                Folds.Add(T);
                T.V1_Pos=T.V2_Pos;T.V1_Color=T.V2_Color;T.V2_Pos=XY(0,D+45);Folds.Add(T);
            }
            FCanvasTriangleItem Shade(Folds,GWhiteTexture);
            Shade.BlendMode=SE_BLEND_Translucent;C->DrawItem(Shade);
            const float Pad=FMath::Max(70.f,W*.065f);
            const float Baseline=H-154.f;
            const float NameWidth=Text(Trip.Destination,Pad-2,Baseline-55,48,Alpha(Letter,A),1,0,537,true,128);
            Rect(Pad+NameWidth+16,Baseline-39,29,46,Alpha(Lacquer,A));
            Text(TEXT("汴"),Pad+NameWidth+30,Baseline-34,15,Alpha(Parchment,A),1,.5f,24);
            Text(TEXT("京"),Pad+NameWidth+30,Baseline-16,15,Alpha(Parchment,A),1,.5f,24);
            Line(Pad,Baseline+19,W-Pad,Baseline+19,Alpha(Parchment,.37f*A),1.f);
            Text(Trip.Failure.IsEmpty()?Trip.Fact:Trip.Failure,Pad,Baseline+34,22,Alpha(Letter,A),0,0,W-2*Pad-201,true,43);
            Text(Trip.Source,Pad,Baseline+85,15,Alpha(Parchment,.86f*A),0,0,W-2*Pad-210,true,73);
            const float Edge=W-Pad;
            Text(TEXT("空格　略过"),Edge,Baseline+38,17,Alpha(Parchment,A),0,1,172,true);
            Line(Edge-167,Baseline+97,Edge,Baseline+97,Alpha(Parchment,.32f*A),1.5f);
            Line(Edge-167,Baseline+97,Edge-167*(1.f-Progress),Baseline+97,Alpha(Brass,A),2.f);
            Diamond(Edge-167*(1.f-Progress),Baseline+97,4.f,Alpha(Brass,A),1.9f);
        }
