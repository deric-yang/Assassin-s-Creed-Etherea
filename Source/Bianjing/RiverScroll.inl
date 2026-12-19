// Drawing utilities for vellum, seals, and the location brush.
        void Sheet(UTexture2D* T,float X,float Y,float A,float D,FLinearColor Tint=FLinearColor::White,
                   FVector2D UV0=FVector2D::ZeroVector,FVector2D UV1=FVector2D(1,1),float Turn=0)
        {
            if(!T || !T->GetResource() || Tint.A<=.001f || A<.1f || D<.1f)return;
            FCanvasTileItem Tile(XY(X,Y),T->GetResource(),XY(X+A,Y+D)-XY(X,Y),UV0,UV1,Tint);
            Tile.BlendMode=SE_BLEND_Translucent;
            Tile.PivotPoint=FVector2D(.5,.5);Tile.Rotation=FRotator(0,Turn,0);
            C->DrawItem(Tile);
        }
        void InkRune(UTexture2D* T,TCHAR Ch,float X,float Y,float Size,FLinearColor Tint,float Turn=0,float Flow=1.f)
        {
#include "RiverInk.inl"
            const TCHAR* Found=FCString::Strchr(Marks,Ch);
            if(Flow<.001f || Tint.A<=.002f)return;
            if(!Found || !T || !T->GetResource()){Text(FString::Chr(Ch),X,Y-Size*.51f,Size*.63f,Tint,3,.5f,Size);return;}
            const int32 I=int32(Found-Marks);
            const FVector2D UV0(double(I%InkColumns)/InkColumns,double(I/InkColumns)/InkRows);
            Sheet(T,X-.5f*Size,Y-.5f*Size,Size,Size*Flow,Tint,UV0,UV0+FVector2D(1./InkColumns,Flow/InkRows),Turn);
        }
        void District(const FString& Name,float Age,UTexture2D* Ink)
        {
            const int32 N=Name.Len();
            const float A=1.f-FMath::SmoothStep(2.27f,3.53f,Age);
            const float Size=FMath::Min(190.f,564.f/FMath::Max(2,N));
            const float Left=W-Size*.62f-52.f;
            const float Top=H*.20f+(4-N)*20.f-Age*3.7f;
            const auto White=FLinearColor(1,.99f,.93f,1);
            for(int32 I=0;I<N;++I)
            {
                const float Delay=Age-.143f*I;
                const float D=FMath::SmoothStep(.0f,.28f,Delay);
                const float X=Left+(I%2==0?5.f:-6.f)+7.f*(1.f-D);
                const float Y=Top+Size*(.47f+.916f*I)-(1.f-D)*14.f;
                const float S=Size*(I==0?1.064f:(I==N-1?.998f:.931f));
                const float Angle=I%2==0?-3.4f:1.72f;
                const float Fade=A*FMath::SmoothStep(.0f,.133f,Delay);
                InkRune(Ink,Name[I],X+3.f,Y+5.f,S*1.015f,Alpha(Black,Fade*.34f),Angle,D);
                InkRune(Ink,Name[I],X,Y,S,Alpha(White,Fade),Angle,D);
            }
            const float T=A*FMath::SmoothStep(.15f*N+.137f,.15f*N+.42f,Age);
            if(T>.01f)
            {
                const float X=Left-Size*.421f,Y=Top+Size*(.926f*N-.16f);
                Rect(X-18.f,Y-18.f,36,36,Alpha(Lacquer,T*.94f));
                InkRune(Ink,TEXT('汴'),X,Y,32.f,Alpha(Parchment,T),-3.f);
            }
        }
        void Hollow(float X,float Y,float Radius,FLinearColor Tone,float Thick=1.4f,float Start=0,float End=6.283185f)
        {
            FVector2D Prev;
            const int32 Steps=FMath::Max(4,FMath::CeilToInt((End-Start)*6.f));
            for(int32 J=0;J<=Steps;++J)
            {
                const float U=FMath::Lerp(Start,End,float(J)/Steps);
                const float R=Radius*(1+.012f*FMath::Sin(2*U)+.013f*FMath::Cos(5*U));
                const FVector2D Pt(X+R*FMath::Cos(U),Y+R*FMath::Sin(U));
                if(J)Line(Prev.X,Prev.Y,Pt.X,Pt.Y,Tone,Thick*(1.f+.182f*FMath::Sin(3*U)));
                Prev=Pt;
            }
        }
        void Field(float X,float Y,float Radius,FLinearColor Tone,int32 N=26,float Angle=0)
        {
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(N);
            const auto Position=[&](int I)
            {
                const float A=6.2831853f*I/N+Angle;
                return FVector2D((X+Radius*FMath::Cos(A))*Scale,(Y+Radius*FMath::Sin(A))*Scale);
            };
            FCanvasUVTri T{};
            T.V0_Pos=FVector2D(X*Scale,Y*Scale);
            T.V0_Color=T.V1_Color=T.V2_Color=Tone;
            for(int32 I=0;I<N;++I)
            {
                T.V1_Pos=Position(I);T.V2_Pos=Position(I+1);Tris.Add(T);
            }
            FCanvasTriangleItem Fill(Tris,GWhiteTexture);Fill.BlendMode=SE_BLEND_Translucent;C->DrawItem(Fill);
        }
        void EdgeWash(bool bDetails,bool bRight,bool bUpper)
        {
            constexpr int32 M=42,N=25;
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(M*N*2);
            auto Tone=[&](float I,float J){
                const float U=bRight?1.f-I/M:I/M,V=J/N;
                const float E=FMath::Clamp(FMath::Abs(V-.502f)*2,0.f,1.f);
                const float Border=.341f*FMath::Pow(FMath::Abs(U-.5f)*2.f,4.6f)+.776f*FMath::SmoothStep(.665f,1.f,E);
                const float Details=(1.f-FMath::SmoothStep(.182f,bDetails?.383f:.354f,U))*FMath::SmoothStep(bDetails?.265f:.51f,bDetails?.529f:.733f,bUpper?1.f-V:V);
                const float AlphaHere=.21f+.721f*Border+.683f*Details;
                return FLinearColor(.004f,.006f,.007f,FMath::Min(.969f,AlphaHere));
            };
            for(int32 I=0;I<M;++I)for(int32 J=0;J<N;++J)
            {
                FCanvasUVTri T{};
                T.V0_Pos=XY(I*W/M,J*H/N);T.V1_Pos=XY((I+1)*W/M,J*H/N);T.V2_Pos=XY((I+1)*W/M,(J+1)*H/N);
                T.V0_Color=Tone(I,J);T.V1_Color=Tone(I+1,J);T.V2_Color=Tone(I+1,J+1);
                Tris.Add(T);
                T.V1_Pos=T.V2_Pos;T.V1_Color=T.V2_Color;
                T.V2_Pos=XY(I*W/M,(J+1)*H/N);T.V2_Color=Tone(I,J+1);
                Tris.Add(T);
            }
            FCanvasTriangleItem Gradient(Tris,GWhiteTexture);
            Gradient.BlendMode=SE_BLEND_Translucent;
            C->DrawItem(Gradient);
        }
        void Sign(float X,float Y,const FString& Character,bool bSelected,bool bSeen,bool bMarked,float Time)
        {
            const float R=bSelected?22.f:16.f;
            if(bSelected)
            {
                const float Pulse=R+6.f+2.2f*FMath::Sin(Time*4.7f);
                Hollow(X,Y,Pulse+1,Black,4.1f,.13f,5.993f);
                Hollow(X,Y,Pulse,Parchment,2.5f,.29f,6.132f);
                Hollow(X,Y,Pulse+3,Alpha(Brass,.83f),1.3f,3.91f,6.94f);
            }
            const FLinearColor Rice(.99f,.924f,.75f);
            const FLinearColor Lamp(.766f,.162f,.072f);
            Field(X+1,Y+1,R+3.f,Alpha(Black,.73f),8,.3927f);
            Field(X,Y,R+1.f,bSelected?Parchment:bSeen?Brass:Rice,8,.3927f);
            Field(X,Y,R-.65f,bSelected?Black:bSeen?FLinearColor(.146f,.033f,.018f):Lacquer,8,.3927f);
            Text(Character,X,Y-R*.881f,bSelected?22:17,bSeen&&!bSelected?Brass:Rice,1,.5f,R*1.59f,true);
            if(bMarked)
            {
                Field(X,Y-R-8.f,7,Black,4);
                Field(X,Y-R-8.f,5.3f,FLinearColor(1,.65f,.212f),4);
            }
            if(bSeen)
            {
                Field(X+R*.709f,Y+R*.699f,5.67f,Lamp,4);
                Field(X+R*.709f,Y+R*.699f,3.16f,Parchment,4);
            }
        }
        void Way(const FAtlasEntry& E,const FRiverScroll::FView& View,float Time,const FBox2D& Reserve)
        {
            if(E.Trail.Num()<2)return;
            FVector2D Begin=View.Paper(FRiverScroll::Site(E.Trail[0]));
            float Next=FMath::Fmod(Time*13.f,14.f);
            for(int32 I=1;I<E.Trail.Num();++I)
            {
                const FVector2D End=View.Paper(FRiverScroll::Site(E.Trail[I]));
                const FVector2D D=End-Begin;
                const double L=D.Size();
                if(L<.1)continue;
                for(;Next<L;Next+=14.f)
                {
                    const auto S=Begin+D*(Next/L);
                    if(Reserve.IsInside(S) || S.Y<91 || S.Y>H-91 || S.X<20 || S.X>W-20)continue;
                    const auto A=S+D*(FMath::Min(7.6,L-Next)/L);
                    Line(S.X,S.Y,A.X,A.Y,Black,5.f);
                    Line(S.X,S.Y,A.X,A.Y,Parchment,2.7f);
                }
                Next-=L;Begin=End;
            }
        }
        void Brushstrokes(float X,float Y,float Length,FLinearColor Tone)
        {
            for(int I=0;I<12;I++)
            {
                const float T=I/12.f;
                const float Size=Length/12.f;
                Line(X+T*Length,Y,X+T*Length+Size+.2f,Y,Alpha(Tone,.88f-.052f*I),2.4f-1.27f*T);
            }
        }
        void LampFolio(const ARiverRunner& R,UTexture2D* Paper,int32 I)
        {
            const auto& Book=R.Traverse->Wish;
            const auto& S=R.Scroll;
            const float Mid=W*.5f,Z=FMath::Max(W/1672.f,H/941.f);
            Sheet(Paper,Mid-Z*836,H*.5f-Z*470.5f,1672*Z,941*Z,FLinearColor(.19f,.215f,.201f));
            Rect(0,0,W,H,Alpha(Black,.69f));
            ShadeMargin(true);ShadeMargin(false);
            const float D=FMath::Min(H*.714f,W*.432f),A=D*1.5f;
            const float Ease=FMath::SmoothStep(.0f,.247f,float(S.TurnTime));
            const float Wide=A+357.f;
            const float X=Mid-Wide*.5f,Y=.5f*(H-D)-3+11.f*(1.f-Ease);
            // A painted leaf, a facing slip and the shadow of the binding.
            Rect(X-15,Y+2,Wide+42,D+33,Alpha(Black,.74f));
            Rect(X-17,Y-17,Wide+34,D+34,FLinearColor(.317f,.198f,.107f));
            Border(X-15,Y-15,Wide+30,D+30,Alpha(Parchment,.72f));
            Border(X-11,Y-11,Wide+22,D+22,Alpha(Black,.766f));
            const FLinearColor Fibre(.755f,.598f,.387f);
            Rect(X,Y,Wide,D,Fibre);
            for(int32 J=0;J<250;++J)
            {
                const float V=Y+D*(J+.5f)/250;
                Line(X+A,V,X+Wide,V,Alpha(Parchment,.065f+.057f*FMath::Sin(9.76f*J)),.9f);
            }
            const auto Hue=FMath::Lerp(FLinearColor(.43f,.317f,.178f),FLinearColor(1.,.971f,.939f),Ease);
            Sheet(R.Traverse->Letters[I],X,Y,A,D,Hue);
            for(int32 J=0;J<16;++J)
                Rect(X+A-1.3f*J,Y,2.6f*J+.61f,D,Alpha(Black,.051f-.00276f*J));
            const FLinearColor Ink(.048f,.026f,.012f),Rust(.306f,.057f,.028f);
            const float Margin=X+Wide;
            Border(X+A+25,Y+23,307,D-46,Alpha(Rust,.65f));
            Border(X+A+28,Y+26,301,D-52,Alpha(Rust,.36f));
            const FString Name=FRiverWish::Title(I);
            for(int32 J=0;J<Name.Len();++J)
                Text(Name.Mid(J,1),Margin-79+2.3f*FMath::Sin(7.72*J),Y+50+63*J,
                    43,Ink,3,.5f,85);
            for(int C0=0;C0<2;++C0)
            {
                const FString LineText=FRiverWish::Line(I,C0);
                for(int32 J=0;J<LineText.Len();++J)
                    Text(LineText.Mid(J,1),Margin-161-56*C0,Y+130+45*J,27,Ink,1,.5f,47);
            }
            const FString By=FRiverWish::Author(I);
            for(int32 J=0;J<By.Len();++J)
                Text(By.Mid(J,1),X+A+73,Y+D-175+33*J,20,Rust,1,.5f,41);
            Seal(X+A+57,Y+D-95,33);
            if(Book.HasEcho(I))
            {
                const FString Answer=FRiverWish::Memory(I);
                Line(X+A+110,Y+D-126,Margin-61,Y+D-126,Alpha(Rust,.6f),.8f);
                Text(TEXT("回　音"),X+A+110,Y+D-113,17,Rust,1,0,148);
                Text(Answer,X+A+110,Y+D-74,14,Ink,1,0,206);
            }
            if(R.Crowd && R.Crowd->Breeze.Toys[I].bReady)
                Text(FString(Book.HasEcho(I)?TEXT("E　再访"):TEXT("E　寻访"))+FRiverWish::Author(I),Mid,38,20,
                     Brass,1,.5f,370,true,85);
            Seal(58,42,33);
            Text(TEXT("四家灯笺"),110,32,30,Letter,1,0,281,true,114);
            Text(FString::Printf(TEXT("汴河　　%s"),I<2?TEXT("桥北"):TEXT("桥南")),W-61,43,18,Brass,0,1,280,true,115);
            for(int32 J=0;J<FRiverWish::Count;++J)
            {
                const float XX=Mid+(J-1.5f)*155.f;
                const bool Seen=Book.HasRead(J);
                if(J==I)Brushstrokes(XX-42,H-34,88,Parchment);
                Text(Seen?FString(FRiverWish::Author(J)):FString(TEXT("未拾")),
                     XX,H-75,J==I?21:17,J==I?Letter:Seen?Brass:Alpha(Letter,.49f),1,.5f,104,true,67);
            }
            Text(FString::Printf(TEXT("%s　　%d ／ %d"),(Book.bStored && Book.bEchoStored)?TEXT("入册"):TEXT("仅本次"),Book.ReadCount(),FRiverWish::Count),
                 62,H-67,17,Brass,0,0,259,true);
            if(Book.ReadCount()>1)Text(TEXT("左右键　翻看"),W-452,H-67,16,Letter,0,0,196,true);
            Text(TEXT("C ／ Esc　回到舆图"),W-61,H-67,16,Parchment,0,1,243,true);
        }
        void Folio(const ARiverRunner& R,UTexture2D* Paper)
        {
            const auto& S=R.Scroll;
            const auto& Press=*R.Fair->Prints;
            const int32 N=S.Leaf;
            const float Mid=W*.5f,Z=FMath::Max(W/1672.f,H/941.f);
            Sheet(Paper,Mid-Z*836,H*.5f-Z*470.5f,1672*Z,941*Z,FLinearColor(.121f,.153f,.152f));
            Rect(0,0,W,H,Alpha(Black,.743f));
            ShadeMargin(true);ShadeMargin(false);
            const float D=FMath::Min(H*.7333f,W*.458f),A=D*1.5f;
            const float Ease=FMath::SmoothStep(.0f,.312f,float(S.TurnTime));
            const float X=Mid-.5f*A-21.f,Y=.5f*(H-D)-12.f+11.f*(1.f-Ease);
            const FLinearColor Linen(.516f,.426f,.266f);
            Rect(X-15,Y+3,A+39,D+34,Alpha(Black,.614f));
            Rect(X-18,Y-18,A+36,D+36,Linen);
            for(int32 I=0;I<37;++I)
            {
                const float Streak=.64f+.296f*FMath::Sin(13.f*I);
                Line(X-17,Y-16+.43f*I,X+A+17,Y-16+.43f*I,Alpha(Parchment,.185f*Streak),.73f);
                Line(X-17,Y+D+16-.43f*I,X+A+17,Y+D+16-.43f*I,Alpha(Parchment,.137f*Streak),.73f);
            }
            Border(X-15,Y-15,A+30,D+30,Alpha(Letter,.69f));
            Border(X-9,Y-9,A+18,D+18,Alpha(Black,.56f));
            const auto Hue=FMath::Lerp(FLinearColor(.457f,.416f,.314f),FLinearColor(.93f,.845f,.673f),Ease);
            Sheet(R.Fair->BlockPrints[N],X,Y,A,D,Hue);
            const FString Name=FRiverPress::Caption(N);
            const float Title=X+A+117;
            Brushstrokes(X+A+76,Y-9,85,Parchment);
            for(int32 J=0;J<Name.Len();++J)
                Text(Name.Mid(J,1),Title+2.f*FMath::Sin(8.4*J),Y+11+J*64.f,42,Letter,3,.5f,82,true);
            Seal(Title-17,Y+304,35);
            Text(FRiverPress::Couple(N),X+A*.5f,Y+D+35,17,Parchment,0,.5f,A,true,27);
            Seal(58,42,33);
            Text(TEXT("笺画小集"),110,32,30,Letter,1,0,281,true,114);
            Text(TEXT("阿春纸铺"),W-61,43,18,Brass,0,1,280,true,115);
            for(int32 I=0;I<3;++I)
            {
                const float Ht=Y+D-119.f+53.f*I;
                const FLinearColor Ink=I==N?Letter:Press.Has(I)?Parchment:Slate;
                if(I==N)Field(Title-37,Ht+17,6,Brass,5);
                Text(Press.Has(I)?FRiverPress::Caption(I):FString(TEXT("尚未印取")),Title-17,Ht,17,Ink,0,0,140,true);
            }
            Text(FString::Printf(TEXT("已印　%d ／ 3"),Press.Count()),62,H-67,17,Brass,0,0,186,true);
            if(Press.Count()>1)Text(TEXT("左右键　翻看"),W-453,H-67,16,Letter,0,0,196,true);
            Text(TEXT("C ／ Esc　回到舆图"),W-61,H-67,16,Parchment,0,1,243,true);
        }
        void Proof(const ARiverRunner& R)
        {
            const auto& Press=*R.Fair->Prints;
            if(!Press.bChoice || R.Fair->bQuitting)return;
            const int32 N=Press.Design;
            const float X=73,Y=78;
            Wash(0,Y-45,388,330,.68f);
            Rect(X-7,Y-7,284,194,Alpha(Parchment,.89f));
            Sheet(R.Fair->BlockPrints[N],X,Y,270,180,FLinearColor(.962f,.866f,.672f));
            Seal(X+2,Y+208,31);
            Text(FRiverPress::Caption(N),X+49,Y+201,26,Letter,1,0,178,true,74);
            Text(FString::Printf(TEXT("%d / 3"),N+1),X+270,Y+210,15,Brass,0,1,69,true);
            if(Press.Has(N))Text(TEXT("已印"),X+51,Y+253,15,Parchment,0,0,92,true);
        }
        void Mounting(UTexture2D* Silk,float X,float Y,float EndX,float EndY)
        {
            if(!Silk || (X<1.f && Y<1.f && W-EndX<1.f && H-EndY<1.f))return;
            Sheet(Silk,0,0,W,H,FLinearColor::White,FVector2D::ZeroVector,FVector2D(W/154.,H/154.));
            auto Band=[&](float U,bool bVertical,bool bFlip)
            {
                const float Space=bFlip?(bVertical?W:H)-U:U;
                if(Space<=1)return;
                const float F=FMath::SmoothStep(1.f,24.f,Space);
                auto Stripe=[&](float At,float L,FLinearColor Tint)
                {
                    Tint.A*=F;
                    const float D=bFlip?U+At:U-At-L;
                    if(bVertical)Rect(D,0,L,H,Tint);else Rect(0,D,W,L,Tint);
                };
                const FLinearColor Braid(.49f,.317f,.137f,.645f);
                Stripe(0,27,Alpha(Black,.24f));
                Stripe(0,14,Alpha(Black,.43f));
                Stripe(0,7,Alpha(Black,.62f));
                Stripe(.3f,1.2f,Alpha(Parchment,.62f));
                Stripe(3,3.7f,Alpha(Lacquer,.47f));
                Stripe(7,1.4f,Braid);
                Stripe(11,1,Braid);
                Stripe(15,3,Alpha(Black,.354f));
                Stripe(21,1,Alpha(Braid,.343f));
            };
            Band(X,true,false);Band(EndX,true,true);
            Band(Y,false,false);Band(EndY,false,true);
        }
        void Chart(const ARiverRunner& R,const FString& Here,const FString& Hint,UTexture2D* Paper,UTexture2D* Silk)
        {
            const auto& Scroll=R.Scroll;
            const int32 Wish=Scroll.Leaf-FRiverWish::FirstLeaf;
            if(R.Traverse && R.Traverse->Wish.HasRead(Wish) && R.Traverse->Letters.IsValidIndex(Wish) && R.Traverse->Letters[Wish])
            {
                LampFolio(R,Paper,Wish);return;
            }
            if(Scroll.Leaf!=INDEX_NONE && Scroll.Leaf<FRiverWish::FirstLeaf && R.Fair && R.Fair->Prints && R.Fair->Prints->Has(Scroll.Leaf))
            {
                Folio(R,Paper);return;
            }
            const auto& View=Scroll.Now;
            const int32 Selected=R.ChartPage;
            const float Time=Scroll.OpenTime;
            const auto Start=View.Paper({0.,0.});
            const float Z=View.InkScale(),Mid=W*.5f;
            const FVector2D Actor=View.Paper(FRiverScroll::Site(R.GetActorLocation()*.01));
            Rect(0,0,W,H,Black);
            Mounting(Silk,Start.X,Start.Y,Start.X+FRiverScroll::Width*Z,Start.Y+FRiverScroll::Height*Z);
            Sheet(Paper,Start.X,Start.Y,FRiverScroll::Width*Z,FRiverScroll::Height*Z,
                FLinearColor(.817f,.83f,.795f));
            TArray<FAtlasEntry> Entries;
            int32 Count=0;
            for(int32 I=0;I<ARiverRunner::ChartPages;++I)
            {
                Entries.Add(FAtlasEntry::Find(R,I));
                if(Entries.Last().bComplete)++Count;
            }
            const auto& Spot=Entries[Selected];
            const auto Name=[&](int32 I)->FString{return I==0?FString(TEXT("汴河全图")):Entries[I].Title;};
            const auto Resolve=[&](int32 I){return View.Paper(FRiverScroll::Landmark(R,I));};
            const auto Dock=Scroll.Margin(R);
            const auto Reserve=Dock.ExpandBy(22.);
            const bool bRight=Dock.Min.X>Mid;
            EdgeWash(Selected!=0,bRight,Dock.Min.Y<200.);
            if(Selected)Way(Spot,View,Time,Reserve);
            if(R.RiverLights && (Selected==3 || !Selected))
                for(const auto& L:R.RiverLights->Landings)
                {
                    const auto A=View.Paper(FRiverScroll::Site(L.Foot*.01));
                    if(Reserve.IsInside(A) || A.Y<94 || A.Y>H-90 || FVector2D::Distance(A,Resolve(3))<13.)continue;
                    Field(A.X,A.Y,8,Black,4);Field(A.X,A.Y,6,L.bLaunched?Brass:Parchment,4);
                    if(!L.bLaunched)Field(A.X,A.Y,4,Black,4);
                }
            auto Site=[&](int32 I)
            {
                const auto A=Resolve(I);
                if((I!=Selected && Reserve.IsInside(A)) || A.X<-24 || A.X>W+24 || A.Y<72 || A.Y>H-75)return;
                if((I==6 || I==FRiverWish::Chart) && Entries[I].bActive)
                {
                    const auto Home=View.Paper(FRiverScroll::Site(Entries[I].Destination));
                    if(!Reserve.IsInside(Home) && FVector2D::Distance(A,Home)>30.)
                    {
                        Line(A.X,A.Y,Home.X,Home.Y,Black,3.4f);
                        Line(A.X,A.Y,Home.X,Home.Y,Parchment,1.36f);
                    }
                }
                Sign(A.X,A.Y,FRiverScroll::Stamp(I),I==Selected||I==Scroll.Hover,Entries[I].bComplete,I==R.Bookmark,Time);
            };
            for(int I=1;I<Entries.Num();++I)if(I!=Selected && I!=Scroll.Hover)Site(I);
            if(Selected)Site(Selected);
            if(Scroll.Hover && Scroll.Hover!=Selected)Site(Scroll.Hover);
            if(!Reserve.IsInside(Actor) && Actor.X>0 && Actor.X<W && Actor.Y>72 && Actor.Y<H-71)
            {
                const float X=Actor.X,Y=Actor.Y;
                const float Angle=FMath::DegreesToRadians(float(R.GetActorRotation().Yaw));
                const auto Needle=[&](float D,float A){return Actor+FVector2D(D*FMath::Cos(Angle+A),D*FMath::Sin(Angle+A));};
                const float Radius=16.f+FMath::Sin(Time*2.85f)*2.f;
                Field(X,Y,14,Alpha(Black,.91f));
                Hollow(X,Y,Radius+4,Black,3.1f,.35f,6.1f);
                Hollow(X,Y,Radius+3,Letter,2,.41f,5.8f);
                Field(X,Y,6,FLinearColor(.963f,.842f,.542f));
                const auto Lead=Needle(29,0);
                for(float D:{-.43f,.43f})
                {
                    const auto Tail=Needle(15,D);
                    Line(Lead.X,Lead.Y,Tail.X,Tail.Y,Black,6.7f);
                    Line(Lead.X,Lead.Y,Tail.X,Tail.Y,Letter,4.1f);
                }
            }
            const int32 Label=Scroll.Hover?Scroll.Hover:Selected;
            if(Label)
            {
                const auto At=Resolve(Label);
                const float X=At.X,Y=At.Y;
                if(X>=0 && X<W && Y>71 && Y<H-75)
                {
                    const float L=FMath::Clamp(Name(Label).Len()*26.f+60,135.f,340.f);
                    // Route seals and the traveller must remain legible even
                    // at the crowded east end of the bridge. Score all four
                    // positions, including both sides of the open text dock.
                    FVector2D Best=FVector2D::ZeroVector;
                    double Score=DBL_MAX;
                    for(auto P0:{FVector2D(X+29,Y),FVector2D(X-L-29,Y),
                             FVector2D(X-L*.5,Y-58),FVector2D(X-L*.5,Y+58)})
                    {
                        const FBox2D Box(P0-FVector2D(0,24),P0+FVector2D(L,26));
                        if(Box.Min.X<13 || Box.Max.X>W-13 || Box.Min.Y<83 || Box.Max.Y>H-77 || Box.Intersect(Reserve))continue;
                        double Cost=Box.ExpandBy(26.).IsInside(Actor)?500.:0.;
                        for(int32 J=1;J<Entries.Num();++J)if(J!=Label && Box.ExpandBy(21.).IsInside(Resolve(J)))Cost+=100.;
                        if(Cost<Score){Score=Cost;Best=P0;}
                        if(!Cost)break;
                    }
                    if(Score<DBL_MAX)
                    {
                        Wash(Best.X,Best.Y-23,L,50,.854f,true);
                        Text(Name(Label),Best.X+L*.5f,Best.Y-17,20,Letter,1,.5f,L-28,true);
                    }
                }
            }
            ShadeMargin(true);
            ShadeMargin(false);
            Seal(58,42,33);
            Text(TEXT("上河图记"),110,32,30,Letter,1,0,280,true,127);
            Text(TEXT("汴 京"),W-61,42,19,Parchment,1,1,135,true,133);
            const int Before=(Selected+Entries.Num()-1)%Entries.Num(),After=(Selected+1)%Entries.Num();
            Text(Name(Before),Mid-171,43,16,Alpha(Letter,.765f),0,1,231,true,43);
            Text(Name(After),Mid+171,43,16,Alpha(Letter,.765f),0,0,231,true,43);
            Text(TEXT("〈"),Mid-132,35,24,Parchment,0,.5f,29,true);
            Text(TEXT("〉"),Mid+132,35,24,Parchment,0,.5f,29,true);
            Text(Name(Selected),Mid,32,27,Letter,1,.5f,211,true,81);
            Brushstrokes(Mid-91,87,192,Parchment);
            const float X=Dock.Min.X+21.f;
            if(Selected)
            {
                const float Y=Dock.Min.Y+4;
                Text(Spot.Kind,X,Y,17,Parchment,0,0,335,true,123);
                Text(Spot.Title,X-2,Y+31,36,Letter,1,0,356,true,68);
                Brushstrokes(X,Y+103,343,Letter);
                for(int32 I=0;I<Spot.Lines.Num();++I)
                    Text(Spot.Lines[I],X,Y+121+I*32,16,Letter,0,0,360,true);
                const bool bMarked=R.Bookmark==Selected;
                if(Spot.bActive)
                    Text(bMarked && Selected==FRiverWish::Chart && R.Traverse && R.Traverse->Wish.HasRead(R.Traverse->Wish.Follow)?
                         TEXT("E　再寻河灯"):bMarked?TEXT("E　撤去路引"):TEXT("E　标记此处"),X,Y+305,18,Brass,0,0,210,true);
                if(Spot.bComplete)Text(TEXT("已访"),X+275,Y+305,18,Parchment,1,0,96,true);
            }
            else
            {
                Text(Here,X,Dock.Min.Y+1,41,Letter,1,0,430,true,44);
                Brushstrokes(X,Dock.Min.Y+73,360,Letter);
                Text(Hint,X,Dock.Min.Y+91,16,Letter,0,0,372,true);
                Text(FString::Printf(TEXT("游踪　%d ／ %d"),Count,Entries.Num()-1),X,Dock.Min.Y+132,18,Brass,0,0,400,true,90);
            }
            const auto Guide=[&](float X0,const TCHAR* Button,const TCHAR* Caption)
            {
                const float L=Text(Button,X0,H-69,15,Parchment,2,0,113,true);
                Text(Caption,X0+L+9,H-70,16,Letter,0,0,155,true);
            };
            Guide(64,TEXT("左键"),TEXT("点选或拖动"));
            Guide(Mid-409,TEXT("左右键"),TEXT("翻阅"));
            Guide(Mid-218,TEXT("滚轮"),TEXT("缩放"));
            Guide(Mid-32,TEXT("Tab"),View.Zoom>1.13?TEXT("全图"):TEXT("详图"));
            Guide(Mid+149,TEXT("R"),TEXT("复位"));
            Guide(Mid+287,TEXT("E"),TEXT("路引"));
            if(Selected==FRiverWish::Chart)
            {
                if(R.Traverse && R.Traverse->Wish.ReadCount())Guide(Mid+414,TEXT("C"),TEXT("灯笺"));
            }
            else if(R.Fair && R.Fair->Prints)Guide(Mid+414,TEXT("C"),TEXT("画匣"));
            Guide(W-222,TEXT("M ／ Esc"),TEXT("收卷"));
        }
        void Help(const ARiverRunner& R,UTexture2D* Paper)
        {
            const float Z=FMath::Max(W/1672,H/941),Mid=W*.5f;
            Sheet(Paper,Mid-Z*836,H*.5f-Z*470.5f,1672*Z,941*Z,FLinearColor(.141f,.159f,.147f));
            Rect(0,0,W,H,Alpha(Black,.69f));
            ShadeMargin(true);ShadeMargin(false);
            struct FKeyName{const TCHAR* Key;const TCHAR* Pad;const TCHAR* Action;};
            static const FKeyName Controls[]={
                {TEXT("W A S D"),TEXT("左摇杆"),TEXT("移动")},
                {TEXT("鼠标"),TEXT("右摇杆"),TEXT("环顾四周")},
                {TEXT("Ctrl"),TEXT("左肩键"),TEXT("按住慢行")},
                {TEXT("Shift"),TEXT("右肩键"),TEXT("按住疾跑或快速游水")},
                {TEXT("空格"),TEXT("A"),TEXT("跳跃、攀墙或蹬离")},
                {TEXT("E"),TEXT("X"),TEXT("交谈、动手或松手")},
                {TEXT("鼠标右键"),TEXT("左扳机"),TEXT("按住近看")},
                {TEXT("M"),TEXT("视图键"),TEXT("展开上河图记")},
                {TEXT("Tab"),TEXT("十字键上"),TEXT("收起或显示界面")},
                {TEXT("T"),TEXT("Y"),TEXT("切换晨昏")},
                {TEXT("C"),TEXT("右扳机"),TEXT("更衣")},
                {TEXT("P"),TEXT("按下右摇杆"),TEXT("取景或返回")},
                {TEXT("F"),TEXT("按下左摇杆"),TEXT("取景时留影")},
                {TEXT("R"),TEXT("十字键下"),TEXT("回到渡头")},
                {TEXT("Esc"),TEXT("B"),TEXT("返回，连按两次离开")}
            };
            const float Left=Mid-636,Right=Mid+130,Top=H*.5f-371;
            Seal(Left,Top+11,41);
            Text(TEXT("行路指引"),Left+67,Top,33,Letter,1,0,390,true,105);
            Text(TEXT("汴水听澜"),Mid+638,Top+1,35,Parchment,3,1,300,true,112);
            Rect(Left,Top+80,1272,1.3f,Alpha(Parchment,.61f));
            Text(TEXT("键鼠"),Left+3,Top+103,15,Brass);
            Text(TEXT("手柄"),Left+180,Top+103,15,Brass);
            Text(TEXT("身法与行止"),Left+396,Top+103,15,Brass);
            for(int I=0;I<UE_ARRAY_COUNT(Controls);++I)
            {
                const float Y=Top+143+I*34.f;
                const auto& Row=Controls[I];
                Text(Row.Key,Left+3,Y,16,Parchment,0,0,160,true);
                Text(Row.Pad,Left+180,Y,15,Slate,0,0,185,true);
                Text(Row.Action,Left+396,Y,16,Letter,0,0,320,true);
            }
            Rect(Mid+69,Top+105,1.1f,529,Alpha(Parchment,.4f));
            auto Note=[&](float Y,const TCHAR* Title,const TCHAR* One,const TCHAR* Two,const TCHAR* Three)
            {
                Text(Title,Right,Y,24,Parchment,1,0,400,true,66);
                Text(One,Right,Y+53,16,Letter,0,0,526,true);
                Text(Two,Right,Y+87,16,Letter,0,0,526,true);
                Text(Three,Right,Y+121,16,Letter,0,0,526,true);
            };
            Note(Top+98,TEXT("飞檐走壁"),TEXT("面向墙壁按空格，腾空时也能抓墙。"),
                TEXT("上下攀援，左右绕角，爬到顶便可翻身。"),TEXT("按空格蹬离，或按 E 松手。"));
            Note(Top+283,TEXT("入水逐波"),TEXT("跳入汴河，松开方向键便可浮在水面。"),
                TEXT("游到岸边继续向前，或按空格上岸。"),TEXT("沿着河岸走，留意石阶和渡船。"));
            Note(Top+469,TEXT("循图寻人"),TEXT("按 M 打开长卷，左右键翻阅游记。"),
                TEXT("点选印记可看详情，按 E 留下路引。"),TEXT("在长卷中按 C，可翻看印好的笺画。"));
            Rect(Left,Top+671,1272,1.3f,Alpha(Parchment,.6f));
            Text(TEXT("M　上河图记"),Left,Top+700,17,Parchment,0,0,350,true);
            Text(TEXT("H ／ 菜单键 ／ Esc　返回"),Mid+636,Top+700,17,Letter,0,1,460,true);
        }
