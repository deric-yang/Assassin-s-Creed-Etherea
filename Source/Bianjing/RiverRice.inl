        // The writing desk is shared by conversation, folded notes and keepsakes.
        // The shoreline belongs to the bottom of the page even on tall displays.
        static FLinearColor Soot(float A=1.f){return {.015f,.031f,.028f,A};}
        static FLinearColor Rubric(float A=1.f){return {.39f,.047f,.018f,A};}
        static FLinearColor Bark(float A=1.f){return {.107f,.094f,.065f,A};}
        static FLinearColor Hemp(float A=1.f){return {.949f,.841f,.662f,A};}

        TArray<FString> Phrases(const FString& Body,int32 Each) const
        {
            TArray<FString> Rows,Paragraphs;
            Body.ParseIntoArrayLines(Paragraphs,false);
            static const FString Hanging=TEXT("！？。」，；、〕》”’：……）—』");
            static const FString Leading=TEXT("「《（“‘『");
            for(const auto& Paragraph:Paragraphs)
            {
                if(Paragraph.IsEmpty())Rows.Add(FString());
                int Start=0;
                while(Start<Paragraph.Len())
                {
                    int N=FMath::Min(Each,Paragraph.Len()-Start);
                    while(Start+N<Paragraph.Len() && Hanging.Contains(Paragraph.Mid(Start+N,1)))++N;
                    while(N>1 && Leading.Contains(Paragraph.Mid(Start+N-1,1)))--N;
                    Rows.Add(Paragraph.Mid(Start,N));Start+=N;
                }
            }
            return Rows;
        }

        // A brush gets drier at the end of a stroke. All edges use the
        // same point samples on both triangles to avoid single-pixel seams.
        void Swipe(float X,float Y,float A,float D,FLinearColor Dye,int Seed=1,bool Even=false)
        {
            if(Dye.A<.001f || A<.1f)return;
            constexpr int Points=48;
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(Points*2);
            FRandomStream Rnd(38521+Seed*617);
            auto Join=[&](const FVector2D& P,const FVector2D& Q,const FVector2D& U,FLinearColor F,FLinearColor G,FLinearColor J)
            {
                FCanvasUVTri& T=Tris.AddDefaulted_GetRef();
                T.V0_Pos=P;T.V1_Pos=Q;T.V2_Pos=U;T.V0_Color=F;T.V1_Color=G;T.V2_Color=J;
            };
            FVector2D LastTop{},LastBottom{};
            FLinearColor Previous=Dye;
            for(int I=0;I<=Points;++I)
            {
                const float U=float(I)/Points;
                const float Wave=FMath::Sin(U*PI);
                const float Skew=FMath::Min(3.5f,D*.05f)*(.5f-U);
                const float Bristle=FMath::Min(1.8f,D*.16f);
                const float Width=Even?.949f+.051f*Wave:.74f+.26f*Wave-.08f*U;
                const float L=FMath::Min(7.f,D*.18f);
                const auto Top=XY(X+U*A+L,Y+Skew+Rnd.FRandRange(-Bristle,Bristle)+D*.5f*(1-Width));
                const auto Bottom=XY(X+U*A-L,Y+Skew+Rnd.FRandRange(-Bristle,Bristle)+D*.5f*(1+Width));
                const auto New=Alpha(Dye,Dye.A*Rnd.FRandRange(.945f,1.f)*
                    FMath::SmoothStep(0.f,Even?.018f:.053f,U)*FMath::SmoothStep(0.f,Even?.032f:.139f,1-U));
                if(I)
                {
                    Join(LastTop,Top,Bottom,Previous,New,New);
                    Join(LastTop,Bottom,LastBottom,Previous,New,Previous);
                }
                LastTop=Top;
                LastBottom=Bottom;
                Previous=New;
            }
            FCanvasTriangleItem Traces(Tris,GWhiteTexture);
            Traces.BlendMode=SE_BLEND_Translucent;
            C->DrawItem(Traces);
        }

        void Imprint(float X,float Y,float R,float Fade,int Seed=0)
        {
            // Rough broken circle like the imprint of the end of a bamboo cane.
            FRandomStream Grain(4437+Seed*7901);
            constexpr int N=36;
            for(int I=0;I<N;++I)
            {
                if(I==16 || I==17 || I==5)continue;
                const float L=PI*(2.f*I/N),K=PI*(2.f*(I+1.06f)/N);
                const float T=.96f+.047f*FMath::Sin(5*L+.5f);
                auto Ink=Rubric(Grain.FRandRange(.67f,.97f)*Fade);
                Line(X+T*R*FMath::Cos(L),Y+R*FMath::Sin(L),X+T*R*FMath::Cos(K),Y+R*FMath::Sin(K),Ink,Grain.FRandRange(1.48f,3.7f));
            }
        }

        void Stamp(const TCHAR* Symbol,float X,float Y,float Size,float Op)
        {
            const float R=Size*.5f;
            Swipe(X-R-4,Y-R,Size+8,Size,Rubric(.975f*Op),4,true);
            Border(X-R+1.6f,Y-R+1.f,Size-3.4f,Size-2.f,Rubric(.87f*Op));
            Text(Symbol,X,Y-.47f*Size,Size*.55f,Alpha(Letter,Op),1,.5f,.89f*Size);
        }

        void Paper(UTexture2D* T,float X,float Top,float A,float D,float Op)
        {
            Wash(X-70,Top,A*.45f,D,.75f*Op,true);
            if(!T || !T->GetResource())
            {
                Rect(X,Top,A,D,Hemp(Op));return;
            }
            constexpr int Rows=246;
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(Rows*4);
            const FLinearColor Full(.867f,.894f,.886f,.985f*Op);
            FRandomStream Cut(439632);
            constexpr float Fray=6.f;
            FVector2D Prev[3],Tex[3];
            const FLinearColor Ink[]={Alpha(Full,.03f*Op),Full,Full};
            for(int K=0;K<=Rows;++K)
            {
                const float V=float(K)/Rows;
                const float Deckle=Cut.FRandRange(-1.7f,1.6f)+1.4f*FMath::Sin(V*119.f)+
                    3.5f*FMath::Sin(V*48.f)+4.f*FMath::Sin(V*12.f);
                const float Left=X+Deckle,Span=Cut.FRandRange(2.f,Fray);
                const FVector2D P[]={XY(Left-Span,Top+D*V),XY(Left+Span,Top+D*V),XY(X+A,Top+D*V)};
                const FVector2D UV[]={FVector2D(0,V),FVector2D((Deckle+Span)/A,V),FVector2D(1,V)};
                if(K)for(int J=0;J<2;++J)
                {
                    FCanvasUVTri T1;
                    T1.V0_Pos=Prev[J];T1.V1_Pos=Prev[J+1];T1.V2_Pos=P[J+1];
                    T1.V0_UV=Tex[J];T1.V1_UV=Tex[J+1];T1.V2_UV=UV[J+1];
                    T1.V0_Color=Ink[J];T1.V1_Color=Ink[J+1];T1.V2_Color=Ink[J+1];Tris.Add(T1);
                    T1.V1_Pos=T1.V2_Pos;T1.V1_UV=T1.V2_UV;
                    T1.V2_Pos=P[J];T1.V2_UV=UV[J];T1.V2_Color=Ink[J];Tris.Add(T1);
                }
                for(int J=0;J<3;++J){Prev[J]=P[J];Tex[J]=UV[J];}
            }
            FCanvasTriangleItem Surface(Tris,T->GetResource());
            Surface.BlendMode=SE_BLEND_Translucent;C->DrawItem(Surface);
        }
