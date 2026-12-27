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
        // North is -Y on the ground. Axonometric foreshortening means
        // the two projected meridians need not be perpendicular on paper.
        void Compass(float X,float Y,const ARiverRunner& R)
        {
            const FVector2D Centre(X,Y);
            const FVector Here=R.GetActorLocation()*.01;
            const FVector2D Origin=FRiverScroll::Site(Here);
            const FVector2D Axis=(FRiverScroll::Site(Here+FVector(0.,-1.,0.))-Origin).GetSafeNormal();
            const FVector2D East=(FRiverScroll::Site(Here+FVector(1.,0.,0.))-Origin).GetSafeNormal();
            const FVector2D Across(-Axis.Y,Axis.X);
            auto Draw=[&](FVector2D U,FVector2D V,FLinearColor Tint,float Width){
                Line(X+U.X,Y+U.Y,X+V.X,Y+V.Y,Tint,Width);
            };
            Field(X,Y,25,Alpha(Black,.4f));
            Hollow(X,Y,27,Alpha(Parchment,.8f),1.1f,.05f,5.73f);
            Hollow(X,Y,24,Alpha(Brass,.86f),1.61f,.67f,3.71f);
            for(const FVector2D D:{Axis,-Axis,East,-East})
                Draw(D*20.,D*30.,Parchment,1.13f);
            for(double Side:{-1.,1.})
            {
                const auto Edge=Across*(4.3*Side);
                Draw(Edge,Axis*31.,Brass,1.79f);
                Draw(Edge,-Axis*17.,Parchment,1.17f);
            }
            Draw(Axis*3.,Axis*25.,Lacquer,2.61f);
            Field(X,Y,3.12f,Letter);
            const auto North=Centre+Axis*48.;
            Text(TEXT("北"),North.X,North.Y-13.,17,Letter,1,.5f,30,true);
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
        void Way(const FAtlasEntry& E,const FRiverScroll::FView& View,float Time,const FBox2D& Reserve,const FRiverScroll& Scroll)
        {
            if(E.Trail.Num()<2)return;
            FVector2D Begin=View.Paper(FRiverScroll::Site(E.Trail[0]));
            float Next=FMath::Fmod(Time*13.f,14.f);
            for(int32 I=1;I<E.Trail.Num();++I)
            {
                const bool Last=I+1==E.Trail.Num() && FVector2D::Distance(E.Trail[I],FVector2D(E.Destination))<.25;
                const FVector2D End=View.Paper(Last?FRiverScroll::Site(E.Destination):FRiverScroll::Site(E.Trail[I]));
                const FVector2D D=End-Begin;
                const double L=D.Size();
                if(L<.1)continue;
                for(;Next<L;Next+=14.f)
                {
                    const auto S=Begin+D*(Next/L);
                    if(!Scroll.Known(View.Unroll(S)) || Reserve.IsInside(S) || S.Y<91 || S.Y>H-91 || S.X<20 || S.X>W-20)continue;
                    const auto A=S+D*(FMath::Min(7.6,L-Next)/L);
                    Line(S.X,S.Y,A.X,A.Y,Black,5.f);
                    Line(S.X,S.Y,A.X,A.Y,Parchment,2.7f);
                }
                Next-=L;Begin=End;
            }
        }
        // Measured diagrams on the unpainted margin, not a second set of
        // surface landmarks. The little house seals share the map's hit test.
        void FoldedPlan(const ARiverRunner& R,int32 Selected,const FBox2D& Dock,UTexture2D* Plates)
        {
            namespace Doors=River::Doorway;
            const FVector2D B=Doors::Corner(Dock);
            const FVector V=(R.GetActorLocation()-FVector(0.,0.,R.GetCapsuleComponent()->GetScaledCapsuleHalfHeight()))*.01;
            const bool Lane=Doors::Lane(Selected);
            const bool High=Lane && Doors::Under(V) && V.Z>-22.74;
            const float X=B.X,Y=B.Y;
            const FLinearColor Beige(.94f,.806f,.529f),Dark(.025f,.048f,.039f);
            const FLinearColor Stone(.509f,.754f,.719f);
            Rect(X-3,Y,357,264,Alpha(Dark,.93f));
            if(Plates)
            {
                const int32 Cell=Selected-Doors::Music;
                const double U=Lane?.0:.5*(Cell%2);
                const double Top=Lane?.0:.5*(Cell/2);
                Sheet(Plates,X-3,Y,357,237,FLinearColor(.81f,.76f,.66f),
                      {U+.001,Top+.001},{U+(Lane?.999:.499),Top+.499});
            }
            Rect(X-3,Y,357,1,Alpha(Brass,.55f));
            Rect(X-3,Y+263,357,1,Alpha(Brass,.55f));
            const auto Join=[&](FVector2D A,FVector2D D,FLinearColor Col,float Thick=1.2f)
            {
                Line(X+A.X,Y+A.Y,X+D.X,Y+D.Y,Col,Thick);
            };
            const auto Legend=[&](FVector2D A,const TCHAR* T,float S,float L,FLinearColor Ink)
            {
                Text(T,X+A.X,Y+A.Y-S*.72f,S,Ink,0,.5f,L,true);
            };
            const auto Block=[&](const FBox2D& Q,FLinearColor Tint,FLinearColor Ink,bool Double)
            {
                Rect(X+Q.Min.X,Y+Q.Min.Y,Q.GetSize().X,Q.GetSize().Y,Tint);
                const FVector2D NE(Q.Max.X,Q.Min.Y),SW(Q.Min.X,Q.Max.Y);
                Join(Q.Min,NE,Ink,Double?2.7f:1.27f);Join(NE,Q.Max,Ink);
                Join(Q.Min,SW,Ink);Join(SW,Q.Max,Ink);
                if(Double)Join(Q.Min+FVector2D(1.,3.),NE+FVector2D(-1.,3.),Alpha(Ink,.67f),.9f);
            };
            // Separate ink from the moving compass. The seals slide along their
            // own eaves without moving the point they name or the destination.
            const FVector2D Now=Lane?Doors::LaneXY(V.X,V.Y):Doors::UpperXY(Selected,V.X,V.Y);
            const bool VisibleHere=Now.X>5 && Now.X<346 && Now.Y>6 && Now.Y<227 &&
                (Lane?Doors::Under(V):FMath::Abs(V.Z-Doors::Target(Selected).Z)<1.53);
            const auto Plaque=[&](FVector2D At,const TCHAR* What,float Size,float Len,bool Lit,FLinearColor Ink)
            {
                const float Half=Len*.5f;
                if(VisibleHere && FMath::Abs(Now.X-At.X)<Half+12. && FMath::Abs(Now.Y-At.Y)<21.)
                {
                    const double Above=At.Y-22.,Below=At.Y+22.;
                    At.Y=Above>=12. && (Now.Y>=At.Y || Below>223.)?Above:Below;
                }
                const FLinearColor Paint=Alpha(Lit?Lacquer:Dark,Lit?.97f:.78f);
                Rect(X+At.X-Half,Y+At.Y-10,Len,21,Paint);
                for(const double Side:{-1.,1.})
                {
                    const double End=At.X+Side*Half;
                    Join({End,At.Y-9.},{End,At.Y+9.},Alpha(Ink,Lit?.93f:.61f),Lit?1.8f:1.2f);
                    if(Lit)for(const double Edge:{-9.,9.})
                        Join({End,At.Y+Edge},{End-6.*Side,At.Y+Edge},Brass,1.12f);
                }
                Legend(At,What,Size,Len-7.f,Ink);
            };
            const auto Thread=[&](FVector2D A,FVector2D D)
            {
                Join(A,D,Alpha(Black,.67f),4.28f);
                Join(A,D,FLinearColor(.954f,.544f,.147f),2.04f);
            };
            const auto Needle=[&](FVector2D At)
            {
                const double A=FMath::DegreesToRadians(R.GetControlRotation().Yaw);
                const FVector2D Dir(FMath::Cos(A),FMath::Sin(A));
                const FVector2D Cross(-Dir.Y,Dir.X);
                Field(X+At.X,Y+At.Y,7.f,Black,16);
                for(const auto& Casing:{Black,Letter})
                {
                    const float Width=Casing==Black?4.25f:2.f;
                    for(const double Side:{-1.,1.})
                        Join(At+Dir*12.9,At+Dir*4.+Cross*(Side*4.33),Casing,Width);
                    Join(At,At+Dir*12.9,Casing,Width);
                }
                Field(X+At.X,Y+At.Y,5.9f,Letter,16);
                Field(X+At.X,Y+At.Y,3.92f,Lacquer,16);
            };
            if(Lane)
            {
                const auto Pt=Doors::LaneXY;
                const auto Pool=Doors::PondBox();
                const bool bLetters=R.Scroll.Entries[Selected].bLetters;
                if(!Plates)
                {
                    Block(Pool,Alpha(Stone,.15f),Stone,false);
                    for(const double Along:{69.03,113.46})
                        for(int32 I=0;I<=8;++I)
                        {
                            const double Here=-237.4+I*1.135;
                            Join(Pt(Here,Along-2.2),Pt(Here,Along+2.2),Brass,I%4==0?2.2f:1.25f);
                        }
                    for(double A:{99.57,103.43})Join(Pt(-240.47,A),Pt(-214.,A),High?Brass:Beige,2.f);
                    for(int32 I=0;I<=6;++I)
                        Join(Pt(-212.99,87.9+I*1.34),Pt(-210.47,87.9+I*1.34),Brass,1.5f);
                }
                // A reader inside sees a thread beginning at the compass.
                // Its first turn is exactly the same uphill/downhill decision
                // as the walking guide, even over the kiln or paper workshop.
                TArray<FVector> LineOfTravel;
                Doors::Trace(Selected,LineOfTravel,VisibleHere?&V:nullptr,bLetters);
                const TCHAR* Turn=nullptr;
                for(int32 I=1;I<LineOfTravel.Num();++I)
                {
                    const auto& P=LineOfTravel[I-1];
                    const auto& Q=LineOfTravel[I];
                    if(Q.Y<63.15)continue;
                    const auto From=Pt(P.X,FMath::Max(63.15,P.Y)),To=Pt(Q.X,Q.Y);
                    Thread(From,To);
                    if(FMath::Abs(Q.Z-P.Z)<.74 || P.Y<63.15)continue;
                    const bool Up=Q.Z>P.Z;
                    if(!Turn)Turn=Up?TEXT("沿金线到朱印处上阶"):TEXT("沿金线到朱印处下阶");
                    // A scarlet seal and chevron at the middle of each flight.
                    const FVector2D At=(From+To)*.5;
                    Field(X+At.X,Y+At.Y,7.92f,Black,12);
                    Field(X+At.X,Y+At.Y,6.92f,Lacquer,12);
                    const double Sign=Up?-1.:1.;
                    for(const double Side:{-1.,1.})
                        Join(At+FVector2D(0,Sign*3.),At+FVector2D(Side*4.6,-Sign*2.2),Letter,2.2f);
                }
                const auto Aim=Doors::Target(Selected,bLetters);
                const auto Mark=Pt(Aim.X,Aim.Y);
                if(Selected==Doors::Clay || Selected==Doors::Wood)
                    Diamond(X+Mark.X,Y+Mark.Y,5.4f,Brass,2.f);
                Plaque(Pool.GetCenter(),TEXT("后池"),14.f,39.f,bLetters,bLetters?Letter:Stone);
                for(const auto& Site:Doors::Rooms())
                {
                    if(Site.MinY==97. && Site.MinX>-237. && Site.High!=High)continue;
                    const FBox2D Q=Doors::Box(Site);
                    const bool Lit=Site.Page && (Site.Page==Selected || Site.Page==R.Scroll.Hover) &&
                        !(Site.Page==Doors::Pool && R.Scroll.Entries[Doors::Pool].bLetters);
                    const FLinearColor Ink=Lit?Letter:Site.High?Beige:FLinearColor(.87f,.954f,.86f);
                    if(!Plates)Block(Q,Dark,Ink,Site.High);
                    Plaque(Q.GetCenter(),Site.Label,14.8f,FMath::Min(float(Q.GetSize().X+4.),9.f+FCString::Strlen(Site.Label)*15.3f),Lit,Ink);
                }
                const TCHAR* Footer=Turn?Turn:High?TEXT("身在二层　·　沿金线走连廊"):
                    TEXT("点选铺名　·　按 E 设路引");
                Legend({175.,247.},Footer,14.54f,337,Beige);
            }
            else
            {
                // Composite the artist's four separate plates. Each plate
                // has its own origin, so stairs agree with rooms upstairs.
                const auto Pt=[Selected](double U,double T){return Doors::UpperXY(Selected,U,T-134.6);};
                auto Call=[&](double U,double T,const TCHAR* What,bool Lit=false)
                {
                    Plaque(Pt(U,T),What,14.44f,FCString::Strlen(What)*15.f+9.f,Lit,Lit?Letter:Beige);
                };
                auto Point=[&](double U,double T,double D,double K){Thread(Pt(U,T),Pt(D,K));};
                if(Selected==Doors::Music)
                {
                    Point(86.6,-13.1,86.6,-7.03);
                    Point(86.6,-7.03,74.23,-7.03);
                    Point(74.23,-7.03,74.23,-17.33);
                    Point(74.23,-17.33,68.77,-19.86);
                    Call(63.59,-19.35,TEXT("小春台"),true);
                    Call(73.1,-23.32,TEXT("雅间"));
                    Call(68.74,-19.58,TEXT("茶席"));
                    Call(83.65,-21.92,TEXT("西阁三层"));
                    Call(80.21,-9.31,TEXT("绕回西侧"));
                    Call(70.54,-13.15,TEXT("楼梯"));
                }
                else if(Selected==Doors::Dance)
                {
                    Point(86.6,-13.1,86.6,-7.03);
                    Point(86.6,-7.03,97.59,-7.03);
                    Point(97.59,-7.03,97.59,-8.414);
                    Call(97.54,-9.65,TEXT("歌舞台"),true);
                    Call(68.,-20.53,TEXT("排场房"));
                    Call(106.43,-20.53,TEXT("衣箱房"));
                    Call(79.6,-13.1,TEXT("北梯"));
                    Call(97.58,13.1,TEXT("南梯"));
                    Call(68.,20.07,TEXT("乐器房"));
                    Call(106.43,20.07,TEXT("茶座"));
                    Call(88.,-.17,TEXT("天井"));
                }
                else if(Selected==Doors::Rouge)
                {
                    Point(91.4,13.1,91.4,7.03);
                    Point(91.4,7.03,103.77,7.03);
                    Point(103.77,7.03,104.516,18.238);
                    Call(101.497,23.385,TEXT("梨雪阁"),true);
                    Call(112.123,23.385,TEXT("绫香阁"),true);
                    Call(105.142,17.702,TEXT("柳妈妈"));
                    Call(111.572,17.504,TEXT("花厅"));
                    Call(96.292,13.1,TEXT("南梯"));
                    Call(94.717,9.419,TEXT("琥珀"));
                    Call(92.132,20.684,TEXT("绛绡院"));
                }
                else
                {
                    Point(86.6,-13.1,86.6,-7.03);
                    Point(86.6,-7.03,102.526,-7.03);
                    Point(102.526,-7.03,102.526,6.9);
                    Point(102.526,6.9,98.481,7.454);
                    Call(90.126,-9.534,TEXT("汤柜"),true);
                    Call(97.562,-9.54,TEXT("煮水间"));
                    Call(103.878,-.491,TEXT("热池"),true);
                    Call(98.754,9.545,TEXT("花汤"),true);
                    Call(82.514,9.242,TEXT("更衣处"));
                    Call(79.685,-9.528,TEXT("歇脚处"));
                    Call(74.193,.013,TEXT("望台"));
                    Call(80.601,-13.284,TEXT("北梯"));
                    Call(97.208,13.22,TEXT("南梯"));
                }
                static constexpr const TCHAR* Tabs[]={TEXT("小春台"),TEXT("二层歌舞"),TEXT("三层花楼"),TEXT("四层浴堂")};
                for(int32 I=Doors::Music;I<=Doors::Bath;++I)
                {
                    const auto Box=Doors::Tab(I);
                    const bool Chosen=I==Selected;
                    const bool Hover=R.Scroll.bOnPaper && Box.IsInside(R.Scroll.Pointer-B);
                    Rect(X+Box.Min.X,Y+Box.Min.Y,Box.GetSize().X,Box.GetSize().Y,Chosen?Lacquer:Hover?Bark(.937f):Dark);
                    Legend(Box.GetCenter(),Tabs[I-Doors::Music],14.5f,82,Hover || Chosen?Letter:Beige);
                }
            }
            if(VisibleHere)Needle(Now);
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
            if(!R.Scroll.CanShow(FRiverWish::Chart))
                Text(TEXT("先登高，待灯阶雾散再去寻人。"),Mid,38,19,Brass,1,.5f,427,true);
            else if(R.Crowd && R.Crowd->Breeze.Toys[I].bReady)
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
            Text(TEXT("L ／ Esc　回到舆图"),W-61,H-67,16,Parchment,0,1,243,true);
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
        // Both layers use the same visitor-space transform. Occlusion is a
        // full-screen image on the first visit and a soft, sculpted edge
        // over the survey afterwards. Corners cannot expose the city at zoom.
        void MountainMist(const FRiverScroll& S,UTexture2D* T)
        {
            if(S.Clear==FRiverScroll::All && (S.Prior==S.Clear || S.OpenTime>2.42))return;
            const auto& View=S.Now;
            const auto Start=View.Paper(FVector2D::ZeroVector);
            const auto Width=FRiverScroll::Width*View.InkScale(),Height=FRiverScroll::Height*View.InkScale();
            const FLinearColor Silk(.763f,.821f,.85f,1.f);
            if(!T || !T->GetResource())
            {
                Rect(Start.X,Start.Y,Width,Height,FLinearColor(.593f,.547f,.436f));
                return;
            }
            if(!S.Clear)
            {
                Sheet(T,Start.X,Start.Y,Width,Height,Silk);
                return;
            }
            constexpr int32 M=FRiverScroll::U,N=FRiverScroll::V,Row=M+1;
            if(S.Clouds.Num()!=Row*(N+1))return;
            struct FPoint{FVector2D P,UV;FLinearColor Ink;};
            TArray<FPoint,TInlineAllocator<Row*2>> Work;
            Work.SetNumUninitialized(Row*2);
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(M*N*2);
            const int32 Tiny=FMath::Max(0,FMath::FloorToInt(-Start.X*M/Width)),
                Big=FMath::Min(M,FMath::CeilToInt((W-Start.X)*M/Width)),
                High=FMath::Max(0,FMath::FloorToInt(-Start.Y*N/Height)),
                Low=FMath::Min(N,FMath::CeilToInt((H-Start.Y)*N/Height));
            for(int32 Y=High;Y<=Low;++Y)
            {
                FPoint* Current=Work.GetData()+(Y%2)*Row;
                FPoint* Above=Work.GetData()+((Y+1)%2)*Row;
                for(int32 X=Tiny;X<=Big;++X)
                {
                    auto& V=Current[X];
                    const float A=S.Fog(S.Clouds[Y*Row+X]);
                    V.UV={double(X)/M,double(Y)/N};
                    V.P=(Start+V.UV*FVector2D(Width,Height))*Scale;
                    V.UV.X=FMath::Clamp(V.UV.X-S.Drift(S.Clouds[Y*Row+X])/FRiverScroll::Width,.0,1.);
                    V.Ink=Silk;
                    V.Ink.A=A;
                    if(X==Tiny || Y==High)continue;
                    const auto& NW=Above[X-1];
                    const auto& SW=Current[X-1];
                    const auto& NE=Above[X];
                    if(V.Ink.A+NW.Ink.A+SW.Ink.A+NE.Ink.A<.003f)continue;
                    FCanvasUVTri T0{};
                    T0.V0_Pos=NW.P;T0.V0_UV=NW.UV;T0.V0_Color=NW.Ink;
                    T0.V1_Pos=NE.P;T0.V1_UV=NE.UV;T0.V1_Color=NE.Ink;
                    T0.V2_Pos=V.P;T0.V2_UV=V.UV;T0.V2_Color=V.Ink;
                    Tris.Add(T0);
                    T0.V1_Pos=V.P;T0.V1_UV=V.UV;T0.V1_Color=V.Ink;
                    T0.V2_Pos=SW.P;T0.V2_UV=SW.UV;T0.V2_Color=SW.Ink;
                    Tris.Add(T0);
                }
            }
            if(Tris.Num())
            {
                FCanvasTriangleItem Veil(Tris,T->GetResource());
                Veil.BlendMode=SE_BLEND_Translucent;C->DrawItem(Veil);
            }
        }
        void LookoutSeal(float X,float Y,float T,bool Focus,bool Marked)
        {
            // A pale roof and a distant moon. Only these beacons rise above the fog.
            const float R=Focus?22.f:17.f;
            const float Haze=R+7.f+1.5f*FMath::Sin(2.7f*T+X*.025f);
            const FLinearColor Ink(.045f,.054f,.054f),Ivory(.95f,.847f,.626f);
            if(Focus || Marked)
            {
                Hollow(X,Y,Haze,Ink,3.2f,-1.68f,4.11f);
                Hollow(X,Y,Haze-1.f,Ivory,1.8f,-1.81f,4.16f);
            }
            Field(X+.7,Y+1.,R+3.,Alpha(Ink,.74f),8,.3927f);
            Field(X,Y,R+1.,Ivory,8,.3927f);
            Field(X,Y,R-.6,Focus?Lacquer:Ink,8,.3927f);
            auto Roof=[&](double Dy,double K)
            {
                for(int Sign:{-1,1})
                {
                    Line(X,Y+R*Dy,X+Sign*.45f*R*K,Y+R*(Dy+.26*K),Ivory,1.94f);
                    Line(X+Sign*.45f*R*K,Y+R*(Dy+.26*K),X+Sign*.71*R*K,Y+R*(Dy+.21*K),Ivory,2.08f);
                    Line(X+Sign*.29*R*K,Y+R*(Dy+.22*K),X+Sign*.29*R*K,Y+R*(Dy+.48*K),Ivory,1.64f);
                }
            };
            Roof(-.442,.77);Roof(-.132,1.);
            Line(X-.426*R,Y+.42*R,X+.426*R,Y+.42*R,Ivory,2.11f);
            Field(X,Y-.586*R,R*.102,Brass,10);
            if(Marked)Field(X,Y-R-9.f,5.f,Lacquer,4);
        }
#include "RiverRoofIndex.inl"
        void Chart(const ARiverRunner& R,const FString& Here,UTexture2D* Paper,UTexture2D* Silk,UTexture2D* Mist,UTexture2D* Plates)
        {
            const auto& Scroll=R.Scroll;
            const int32 Wish=Scroll.Leaf-FRiverWish::FirstLeaf;
            if(R.Traverse && R.Traverse->Wish.HasRead(Wish) && R.Traverse->Letters.IsValidIndex(Wish) && R.Traverse->Letters[Wish])
            {
                LampFolio(R,Mist,Wish);return;
            }
            if(Scroll.Leaf!=INDEX_NONE && Scroll.Leaf<FRiverWish::FirstLeaf && R.Fair && R.Fair->Prints && R.Fair->Prints->Has(Scroll.Leaf))
            {
                Folio(R,Mist);return;
            }
            const auto& View=Scroll.Now;
            const int32 Selected=R.ChartPage;
            const float Time=Scroll.OpenTime;
            const auto Start=View.Paper({0.,0.});
            const float Z=View.InkScale(),Mid=W*.5f;
            const FVector2D Actor=View.Paper(FRiverScroll::Traveller(R));
            Rect(0,0,W,H,Black);
            Mounting(Silk,Start.X,Start.Y,Start.X+FRiverScroll::Width*Z,Start.Y+FRiverScroll::Height*Z);
            if(Scroll.Clear)Sheet(Paper,Start.X,Start.Y,FRiverScroll::Width*Z,FRiverScroll::Height*Z,
                FLinearColor(.831f,.878f,.945f));
            MountainMist(Scroll,Mist);
            if(Scroll.bBare)return;
            if(Scroll.bRoofPage){RidgePaper(R,Actor);return;}
            const auto& Entries=Scroll.Entries;
            if(!Entries.IsValidIndex(Selected))return;
            const int32 Count=FPlatformMath::CountBits64(uint64(Scroll.Clear));
            const auto& Spot=Entries[Selected];
            const auto Name=[&](int32 I)->FString{return I==0?FString(TEXT("汴河全图")):Entries[I].Title;};
            const auto Resolve=[&](int32 I){return View.Paper(FRiverScroll::Landmark(R,I));};
            const auto Dock=Scroll.Margin(R);
            const auto Reserve=Dock.ExpandBy(22.);
            const bool bRight=Dock.Min.X>Mid;
            EdgeWash(Selected!=0,bRight,Dock.Min.Y<200.);
            if(Selected && (Scroll.Prior==Scroll.Clear || Time>1.04f))Way(Spot,View,Time,Reserve,Scroll);
            if(R.RiverLights && Scroll.CanShow(3) && (Selected==3 || !Selected) && (Scroll.Prior==Scroll.Clear || Time>.95f))
                for(const auto& L:R.RiverLights->Landings)
                {
                    const auto A=View.Paper(FRiverScroll::Site(L.Foot*.01));
                    if(!Scroll.Known(FRiverScroll::Site(L.Foot*.01)) || Reserve.IsInside(A) || A.Y<94 || A.Y>H-90 || FVector2D::Distance(A,Resolve(3))<13.)continue;
                    Field(A.X,A.Y,8,Black,4);Field(A.X,A.Y,6,L.bLaunched?Brass:Parchment,4);
                    if(!L.bLaunched)Field(A.X,A.Y,4,Black,4);
                }
            FVector2D FollowAt=FVector2D::ZeroVector;
            FString FollowName;
            if(R.Eaves && R.Eaves->Journal.bReady)
            {
                const auto& Journal=R.Eaves->Journal;
                // A mirror is no substitute for climbing the overlook. Even
                // highlighted items must be inside a fully surveyed region.
                auto Locate=[&](FVector Stand,bool Route)
                {
                    const auto U=FRiverScroll::Site(Stand*.01);
                    const auto V=View.Paper(U);
                    if(!Scroll.Known(U) || Reserve.IsInside(V) || V.Y<93 || V.Y>H-97 || V.X<14 || V.X>W-14)return;
                    if(Route)
                    {
                        if(!Journal.Tales.IsValidIndex(Journal.Trail))return;
                        const auto& T=Journal.Tales[Journal.Trail];
                        if(const auto* Who=T.Cast.FindByPredicate([&](const auto& A){return A.Key==Journal.Guide;}))
                        {FollowAt=V;FollowName=Who->Name;}
                        else if(T.Trace.Body==Journal.Guide){FollowAt=V;FollowName=T.Trace.Title;}
                    }
                    else
                    {
                        Field(V.X,V.Y,9,Black,4);
                        Field(V.X,V.Y,7.64f,Brass,4);
                        Field(V.X,V.Y,3.4f,Black,4);
                        Field(V.X,V.Y,1.9f,Letter,6);
                    }
                };
                if(Journal.Charm==TEXT("TableMirror"))for(const auto& A:Journal.Caches)
                    if(!Journal.Satchel.Contains(A.Key))Locate(A.Origin,false);
                if(Journal.Trail!=INDEX_NONE)Locate(Journal.Destination,true);
            }
            auto Site=[&](int32 I)
            {
                if(!Scroll.CanShow(I) || (I!=Selected && Scroll.Reveal(I)<.15f))return;
                const auto A=Resolve(I);
                if((I!=Selected && Reserve.IsInside(A)) || A.X<-24 || A.X>W+24 || A.Y<72 || A.Y>H-75)return;
                if(Entries[I].bActive)
                {
                    const auto Home=View.Paper(FRiverScroll::Site(Entries[I].Destination));
                    if(!Reserve.IsInside(Home) && FVector2D::Distance(A,Home)>30.)
                    {
                        const bool Trace=I==Selected || I==Scroll.Hover || I==R.Bookmark;
                        Line(A.X,A.Y,Home.X,Home.Y,Alpha(Black,Trace?1.f:.59f),Trace?3.4f:2.2f);
                        Line(A.X,A.Y,Home.X,Home.Y,Alpha(Parchment,Trace?1.f:.71f),Trace?1.36f:.95f);
                    }
                }
                const bool Focus=I==Selected||I==Scroll.Hover;
                if(Scroll.ViewIndex(I)>=0 && !Entries[I].bComplete)
                    LookoutSeal(A.X,A.Y,Time,Focus,I==R.Bookmark);
                else
                {
                    Sign(A.X,A.Y,FRiverScroll::Stamp(I),Focus,Entries[I].bComplete,I==R.Bookmark,Time);
                    if(Scroll.ViewIndex(I)>=0 && Entries[I].bComplete)
                    {
                        const float RiseY=A.Y-(Focus?29.f:24.f);
                        Line(A.X-10,RiseY+3,A.X,RiseY-3,Black,5.1f);
                        Line(A.X,RiseY-3,A.X+10,RiseY+3,Black,5.1f);
                        Line(A.X-10,RiseY+3,A.X,RiseY-3,Brass,2.5f);
                        Line(A.X,RiseY-3,A.X+10,RiseY+3,Brass,2.5f);
                    }
                }
            };
            for(int I=1;I<Entries.Num();++I)if(I!=Selected && I!=Scroll.Hover)Site(I);
            if(Selected)Site(Selected);
            if(Scroll.Hover && Scroll.Hover!=Selected)Site(Scroll.Hover);
            if(!Reserve.IsInside(Actor) && Actor.X>0 && Actor.X<W && Actor.Y>72 && Actor.Y<H-71)
            {
                NeedleOnChart(R,Actor,Time);
            }
            FBox2D Caption(ForceInit);
            bool bCaption=false;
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
                        for(int32 J=1;J<Entries.Num();++J)if(J!=Label && Scroll.CanShow(J) && Box.ExpandBy(21.).IsInside(Resolve(J)))Cost+=100.;
                        if(Cost<Score){Score=Cost;Best=P0;}
                        if(!Cost)break;
                    }
                    if(Score<DBL_MAX)
                    {
                        Caption=FBox2D(Best-FVector2D(7,25),Best+FVector2D(L+7,28));bCaption=true;
                        Wash(Best.X,Best.Y-23,L,50,.854f,true);
                        Text(Name(Label),Best.X+L*.5f,Best.Y-17,20,Letter,1,.5f,L-28,true);
                    }
                }
            }
            // Draw the selected witness last. At full-city scale several
            // people can stand beneath one place seal. Pin the exact point
            // and choose a clean side for the name, never lifting the fog.
            if(!FollowName.IsEmpty())
            {
                const double Length=FMath::Clamp(28.*FollowName.Len()+57.,116.,226.);
                double Cost=DBL_MAX;
                FVector2D End=FollowAt,TextEdge=FollowAt;
                for(double Dy:{-49.,49.,.0,-105.,105.})for(double Side:{1.,-1.})
                {
                    const FVector2D P=FollowAt+FVector2D(39.*Side,Dy);
                    const FVector2D Base=P+FVector2D(Side<0.?-Length:0.,0.);
                    const FBox2D Box(Base-FVector2D(8.,24.),Base+FVector2D(Length+8.,24.));
                    if(Box.Min.X<16 || Box.Max.X>W-17 || Box.Min.Y<106 || Box.Max.Y>H-93 ||
                       Box.Intersect(Reserve) || (bCaption && Box.Intersect(Caption)))continue;
                    double Score=Box.ExpandBy(26.).IsInside(Actor)?1190.:0.;
                    for(int32 J=1;J<Entries.Num();++J)if(Scroll.CanShow(J) && Box.ExpandBy(22.).IsInside(Resolve(J)))
                        Score+=J==Label?672.:111.;
                    Score+=FMath::Abs(Dy)*.144;
                    if(Score<Cost){Cost=Score;End=P;TextEdge=Base;}
                }
                if(Cost<DBL_MAX)
                {
                    const FVector2D Stem=FollowAt+(End-FollowAt).GetSafeNormal()*5.;
                    Line(Stem.X,Stem.Y,End.X,End.Y,Black,3.5f);
                    Line(Stem.X,Stem.Y,End.X,End.Y,Brass,1.5f);
                    const float X0=float(TextEdge.X),Y0=float(TextEdge.Y);
                    Wash(X0-5,Y0-23,float(Length+10),47,.924f,true);
                    Stamp(TEXT("寻"),X0+21,Y0,24,1.f);
                    Text(FollowName,X0+45,Y0-15,18,Letter,1,0,float(Length)-47,true,26);
                }
                if(FVector2D::Distance(Actor,FollowAt)>15.)
                {
                    Field(FollowAt.X,FollowAt.Y,8,Black,15);
                    Field(FollowAt.X,FollowAt.Y,6,Brass,15);
                    Field(FollowAt.X,FollowAt.Y,4,Rubric(),15);
                }
            }
            ShadeMargin(true);
            ShadeMargin(false);
            Seal(58,42,33);
            Text(TEXT("上河图记"),110,32,30,Letter,1,0,280,true,127);
            Compass(W-206.,56.,R);
            Text(TEXT("汴 京"),W-61,42,19,Parchment,1,1,135,true,133);
            const int Before=Scroll.Adjacent(Selected,-1),After=Scroll.Adjacent(Selected,1);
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
                Text(Scroll.ViewIndex(Selected)>=0?(Spot.bComplete?TEXT("望点　·　点击印记传送"):TEXT("鸟瞰　·　登高开图")):Spot.Kind,X,Y,17,Parchment,0,0,335,true,123);
                Text(Spot.Title,X-2,Y+31,36,Letter,1,0,356,true,68);
                Brushstrokes(X,Y+103,343,Letter);
                const bool Plan=River::Doorway::Plan(Selected);
                if(Plan)FoldedPlan(R,Selected,Dock,Plates);
                const float NextY=Y+(Plan?270:0);
                for(int32 I=0;I<Spot.Lines.Num();++I)
                    Text(Spot.Lines[I],X,NextY+121+I*32,16,Letter,0,0,360,true);
                const bool bMarked=R.Bookmark==Selected;
                if(Spot.bActive)
                    Text(bMarked && Selected==FRiverWish::Chart && R.Traverse && R.Traverse->Wish.HasRead(R.Traverse->Wish.Follow)?
                         TEXT("E　再寻河灯"):bMarked?TEXT("E　撤去路引"):TEXT("E　标记此处"),X,NextY+305,18,Brass,0,0,210,true);
                if(Scroll.ViewIndex(Selected)>=0 && Spot.bComplete)
                    Text(TEXT("G　传送"),X+238,NextY+305,18,Brass,0,0,116,true);
                else if(Spot.bComplete)Text(TEXT("已访"),X+275,NextY+305,18,Parchment,1,0,96,true);
            }
            else
            {
                Text(Here,X,Dock.Min.Y+1,41,Letter,1,0,430,true,44);
                Brushstrokes(X,Dock.Min.Y+73,360,Letter);
                const bool Opening=Scroll.OpeningView!=INDEX_NONE;
                Text(Opening ? Name(Scroll.OpeningView)+TEXT("　·　云开雾散") : Scroll.Aside(R),
                    X,Dock.Min.Y+91,16,Letter,0,0,391,true);
                Text(FString::Printf(TEXT("登高　%d ／ %d%s"),Count,FRiverScroll::Views,Count==FRiverScroll::Views?TEXT("　·　满城尽收"):TEXT("")),X,Dock.Min.Y+132,18,Brass,0,0,400,true,90);
            }
            const auto Guide=[&](float X0,const TCHAR* Button,const TCHAR* Caption)
            {
                const float L=Text(Button,X0,H-53,15,Parchment,2,0,113,true);
                Text(Caption,X0+L+9,H-54,16,Letter,0,0,155,true);
            };
            Guide(37,TEXT("左键"),TEXT("点选或拖动"));
            Guide(209,TEXT("右键"),TEXT("赏画"));
            Guide(Mid-473,TEXT("左右键"),TEXT("翻阅"));
            Guide(Mid-327,TEXT("滚轮"),TEXT("缩放"));
            Guide(Mid-196,TEXT("Tab"),View.Zoom>1.13?TEXT("全图"):TEXT("详图"));
            Guide(Mid-75,TEXT("R"),TEXT("复位"));
            Guide(Mid+29,TEXT("E"),TEXT("路引"));
            Guide(Mid+132,TEXT("F"),TEXT("飞檐图"));
            const bool bLetters=R.Traverse && R.Traverse->Wish.ReadCount();
            if(bLetters)Guide(Mid+266,TEXT("L"),TEXT("灯笺"));
            if(Selected!=FRiverWish::Chart && R.Fair && R.Fair->Prints &&
                (R.Fair->Prints->Count() || Scroll.CanShow(21)))
                Guide(Mid+(bLetters?393:266),TEXT("C"),TEXT("画匣"));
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
                {TEXT("E"),TEXT("X"),TEXT("互动，空处弹出或收回袖剑")},
                {TEXT("Z"),TEXT("左肩键"),TEXT("瓦面收剑站稳，按住伏低")},
                {TEXT("鼠标右键"),TEXT("左扳机"),TEXT("近看、探头或在舆图中赏画")},
                {TEXT("Q"),TEXT("左肩＋右扳机"),TEXT("拔剑或还剑")},
                {TEXT("左键 ／ J"),TEXT("右扳机"),TEXT("挥剑，连按可接三式")},
                {TEXT("M"),TEXT("视图键"),TEXT("展开上河图记")},
                {TEXT("Tab"),TEXT("十字键上"),TEXT("收起或显示界面")},
                {TEXT("T"),TEXT("Y"),TEXT("切换晨昏")},
                {TEXT("C"),TEXT("左扳机＋右扳机"),TEXT("更衣")},
                {TEXT("P"),TEXT("按下右摇杆"),TEXT("取景或返回")},
                {TEXT("F"),TEXT("按下左摇杆"),TEXT("取景时留影")},
                {TEXT("R"),TEXT("十字键下"),TEXT("回到渡头")},
                {TEXT("Esc"),TEXT("B"),TEXT("返回，连按两次离开")}
            };
            static const FKeyName Book[]={
                {TEXT("B ／ I"),TEXT("按下左摇杆"),TEXT("站稳时打开行囊")},
                {TEXT("N"),TEXT("行囊中按 Y"),TEXT("查看汴梁异闻")},
                {TEXT("Tab"),TEXT("Y"),TEXT("切换行囊与异闻")},
                {TEXT("上下"),TEXT("十字键上下"),TEXT("选取物件或异闻")},
                {TEXT("左右"),TEXT("十字键左右"),TEXT("换类别或翻读异闻各折")},
                {TEXT("回车"),TEXT("A"),TEXT("穿戴、换剑、读信或佩带异物")},
                {TEXT("左键拖动"),TEXT("右摇杆"),TEXT("转动物件")},
                {TEXT("滚轮"),TEXT("左右扳机"),TEXT("缩放物件")},
                {TEXT("右键"),TEXT("按下右摇杆"),TEXT("复位")},
                {TEXT("Q"),TEXT("视图键"),TEXT("翻面，留意背后的印记")},
                {TEXT("R"),TEXT("X"),TEXT("细查证物，或停下听风轮")},
                {TEXT("G"),TEXT("菜单键"),TEXT("行囊中展开或收起拾遗笺")},
                {TEXT("Q"),TEXT("左右扳机"),TEXT("在异闻里换人")},
                {TEXT("回车"),TEXT("A"),TEXT("循迹，在往事页重听原话")},
                {TEXT("T"),TEXT("视图键"),TEXT("在异闻卷首寻找物迹")},
                {TEXT("F"),TEXT("按下右摇杆"),TEXT("欣赏笺画")},
                {TEXT("R　回车"),TEXT("X 再按 A"),TEXT("重叙已读完的异闻")},
                {TEXT("Esc"),TEXT("B"),TEXT("合页或退出")}
            };
            const TConstArrayView<FKeyName> Rows=R.bGuideLeaves?MakeArrayView(Book):MakeArrayView(Controls);
            const float Left=Mid-636,Right=Mid+130,Top=H*.5f-371;
            Seal(Left,Top+11,41);
            Text(R.bGuideLeaves?TEXT("行囊与异闻"):TEXT("行路指引"),Left+67,Top,33,Letter,1,0,390,true,105);
            Text(R.bGuideLeaves?TEXT("‹　行路指引　　 二 ／ 二"):TEXT("一 ／ 二　　 行囊与异闻　›"),Mid+32,Top+19,17.5f,Brass,0,.5f,470,true,74);
            Text(TEXT("刺客信条·清明上河图"),Mid+638,Top+6,25,Parchment,2,1,324,true,78);
            Rect(Left,Top+80,1272,1.3f,Alpha(Parchment,.61f));
            Text(TEXT("键鼠"),Left+3,Top+103,15,Brass);
            Text(TEXT("手柄"),Left+180,Top+103,15,Brass);
            Text(R.bGuideLeaves?TEXT("翻阅与赏玩"):TEXT("身法与行止"),Left+396,Top+103,15,Brass);
            for(int I=0;I<Rows.Num();++I)
            {
                const float Y=Top+142+I*28.1f;
                const auto& Row=Rows[I];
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
            if(R.bGuideLeaves)
            {
                Note(Top+98,TEXT("画中寻物"),TEXT("按 B，再按 G。左右换景，上下选笺。"),
                    TEXT("按 R 或手柄 X 翻开实景。拾得以后，"),TEXT("按回车或手柄 A 可看原物。"));
                Note(Top+283,TEXT("先听谁说"),TEXT("南埠最后一条船还空着一个位子。"),
                    TEXT("按 N，翻到《空渡钱》，选石十六。"),TEXT("船家催行时，沉默也算一句回答。"));
                Note(Top+469,TEXT("过桥以后"),TEXT("带萤火盏进闻钟阁西边的石窟。"),
                    TEXT("从天王殿往上走，在大殿里抬一次头。"),TEXT("下山去书院，试试在竹渠放一只羽觞。"));
            }
            else
            {
                Note(Top+98,TEXT("飞檐走壁"),TEXT("面向墙壁按空格，腾空时也能抓墙。"),
                    TEXT("上下攀援，左右绕角，爬到顶便可翻身。"),TEXT("按空格蹬离，或按 E 松手。"));
                Note(Top+283,TEXT("入水逐波"),TEXT("跳入汴河，松开方向键便可浮在水面。"),
                    TEXT("游到岸边继续向前，或按空格上岸。"),TEXT("沿着河岸走，留意石阶和渡船。"));
                Note(Top+469,TEXT("循图寻人"),TEXT("按 M 展卷。循楼阁印记登高，驱散云雾。"),
                    TEXT("点选印记可看详情，按 E 留下路引。"),TEXT("按一、二、三应答夫子，左方向键读问札。"));
            }
            Rect(Left,Top+671,1272,1.3f,Alpha(Parchment,.6f));
            Text(R.bGuideLeaves?TEXT("左右方向键　回到行路指引"):TEXT("左右方向键　行囊与异闻　　　舆图里　F 看飞檐图　L 读灯笺　C 翻画匣"),Left,Top+700,17,Parchment,0,0,785,true);
            Text(TEXT("H ／ 菜单键 ／ Esc　返回"),Mid+636,Top+700,17,Letter,0,1,460,true);
        }
