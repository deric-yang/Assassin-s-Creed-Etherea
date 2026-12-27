#include "RiverMode.h"
#include "RiverBend.h"
#include "RiverEaves.h"
#include "RiverPenny.h"
#include "RiverTraverse.h"
#include "RiverLaneShow.h"
#include "RiverSupper.h"
#include "RiverParade.h"
#include "RiverPress.h"
#include "RiverAtlas.h"
#include "RiverDoorway.h"
#include "RiverDistrict.h"
#include "Components/CapsuleComponent.h"
#include "RiverWayfare.h"
#include "RiverSpire.h"
#include "RiverFootpath.h"
#include "RiverCourt.h"
#include "RiverLights.h"
#include "RiverAssets.h"
#include "RiverDamask.h"
#include "RiverCrowd.h"
#include "RiverTraffic.h"
#include "RiverPassage.h"
#include "RiverWatch.h"
#include "RiverMountain.h"
#include "CanvasItem.h"
#include "GlobalRenderResources.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "TextureResource.h"
#include "Engine/Engine.h"
#include "Fonts/SlateFontInfo.h"
#include "Fonts/CompositeFont.h"
#include "GameFramework/PlayerController.h"

namespace
{
    const FLinearColor Parchment(.967f,.845f,.611f,1.f);
    const FLinearColor Letter(.968f,.957f,.882f,1.f);
    const FLinearColor Brass(.912f,.541f,.223f,1.f);
    const FLinearColor Slate(.431f,.644f,.62f,1.f);
    const FLinearColor Tide(.014f,.044f,.052f,.963f);
    const FLinearColor Lacquer(.524f,.072f,.035f,.98f);
    const FLinearColor Shadow(.001f,.005f,.007f,.87f);
    const FLinearColor Black(.001f,.005f,.007f,1.f);

    FLinearColor Alpha(FLinearColor Tint,float A){Tint.A=A;return Tint;}

    struct FLettering : FCanvasTextItem
    {
        using FCanvasTextItem::FCanvasTextItem;
        FVector2D Measure()const{return GetTextSize(1.f);}
    };
    struct FBrush
    {
        UCanvas* C;
        float Scale,W,H;
        static TSharedPtr<const FCompositeFont> Face(int Style)
        {
            auto Brush=[](const TCHAR* Name) {
                const FString Folder=FPaths::ProjectContentDir()/TEXT("River/Type");
                auto Font=MakeShared<FCompositeFont>(FName("Regular"),Folder/Name,EFontHinting::Default,EFontLoadingPolicy::LazyLoad);
                if(FCString::Strcmp(Name,TEXT("LXGWWenKai-Medium.ttf"))!=0)
                    Font->FallbackTypeface.Typeface=FTypeface(FName("Regular"),Folder/TEXT("LXGWWenKai-Medium.ttf"),
                        EFontHinting::Default,EFontLoadingPolicy::LazyLoad);
                return Font;
            };
            static const auto Bold=Brush(TEXT("MaShanZheng-Regular.ttf"));
            static const auto Han=Brush(TEXT("LXGWWenKai-Medium.ttf"));
            static const auto Cursive=Brush(TEXT("ZhiMangXing-Regular.ttf"));
            static const auto Roman=Brush(TEXT("Marcellus-Regular.ttf"));
            return Style==1?Bold:Style==3?Cursive:Style==4?Roman:Han;
        }
        explicit FBrush(UCanvas* Canvas):C(Canvas)
        {
            Scale=FMath::Min(C->SizeX/1600.f,C->SizeY/900.f);
            W=C->SizeX/Scale;H=C->SizeY/Scale;
        }
        FVector2D XY(float X,float Y)const{return FVector2D(FMath::RoundToInt(X*Scale),FMath::RoundToInt(Y*Scale));}
        void Rect(float X,float Y,float Width,float Height,FLinearColor Colour)
        {
            FCanvasTileItem Tile(XY(X,Y),XY(X+Width,Y+Height)-XY(X,Y),Colour);
            Tile.BlendMode=SE_BLEND_Translucent;
            C->DrawItem(Tile);
        }
        void Line(float X,float Y,float A,float B,FLinearColor Colour,float Weight=1)
        {
            FCanvasLineItem Stroke(XY(X,Y),XY(A,B));
            Stroke.SetColor(Colour);Stroke.LineThickness=FMath::Max(1.f,Scale*Weight);
            C->DrawItem(Stroke);
        }
        void Diamond(float X,float Y,float R,FLinearColor Colour,float Weight=1)
        {
            Line(X-R,Y,X,Y-R,Colour,Weight);Line(X,Y-R,X+R,Y,Colour,Weight);
            Line(X+R,Y,X,Y+R,Colour,Weight);Line(X,Y+R,X-R,Y,Colour,Weight);
        }
        void Border(float X,float Y,float Width,float Height,FLinearColor Colour)
        {
            Rect(X,Y,Width,1.5f,Colour);Rect(X,Y+Height,Width,1.5f,Colour);
            Rect(X,Y,1.5f,Height,Colour);Rect(X+Width,Y,1.5f,Height+1.5f,Colour);
        }
        void Wash(float X,float Y,float Width,float Height,float MaxAlpha,bool bMirror=false)
        {
            // Interpolate opacity over the span. Flat strips are visible over the silver paving.
            constexpr int32 N=14;
            TArray<FCanvasUVTri> Tris;
            Tris.Reserve(2*N);
            auto Tint=[&](float U)
            {
                const float T=bMirror ? FMath::Abs(2.f*U-1.f) : U;
                return Alpha(Black,MaxAlpha*(1.f-FMath::SmoothStep(bMirror?.51f:.28f,1.f,T)));
            };
            for(int32 J=0;J<N;J++)
            {
                const float A=float(J)/N,B=float(J+1)/N;
                const float L=X+Width*A,R=X+Width*B;
                FCanvasUVTri T{};
                T.V0_Pos=XY(L,Y);T.V1_Pos=XY(R,Y);T.V2_Pos=XY(R,Y+Height);
                T.V0_Color=Tint(A);T.V1_Color=T.V2_Color=Tint(B);
                Tris.Add(T);
                T.V1_Pos=T.V2_Pos;T.V2_Pos=XY(L,Y+Height);T.V2_Color=T.V0_Color;
                Tris.Add(T);
            }
            FCanvasTriangleItem Gradient(Tris,GWhiteTexture);
            Gradient.BlendMode=SE_BLEND_Translucent;
            C->DrawItem(Gradient);
        }
        void ShadeMargin(bool Top)
        {
            TArray<FCanvasUVTri> Tris;
            const float Y=Top?0.f:H;
            const float End=Top?142.f:H-133.f;
            FCanvasUVTri T{};
            T.V0_Pos=XY(0,Y);T.V1_Pos=XY(W,Y);T.V2_Pos=XY(W,End);
            T.V0_Color=T.V1_Color=Alpha(Black,Top?.71f:.91f);
            T.V2_Color=Alpha(Black,0.f);
            Tris.Add(T);
            T.V1_Pos=T.V2_Pos;T.V2_Pos=XY(0,End);T.V1_Color=T.V2_Color;
            Tris.Add(T);
            FCanvasTriangleItem Gradient(Tris,GWhiteTexture);
            Gradient.BlendMode=SE_BLEND_Translucent;
            C->DrawItem(Gradient);
        }
        float Text(const FString& S,float X,float Y,float Pt,FLinearColor Tone,int Style=0,float Align=0,float Fit=0,bool bShadow=false,int Spacing=0)
        {
            FSlateFontInfo Font(Face(S.Contains(TEXT("·"))?0:Style),FMath::Max(8.f,FMath::RoundToFloat(Pt*Scale)));
            Font.LetterSpacing=Spacing;
            // Canvas in 5.8 reads the cache type from UFont even with a supplied Slate typeface.
            UFont* CacheFont=GEngine->GetLargeFont();
            if(!CacheFont)return 0.f;
            FLettering Row(XY(X,Y),FText::FromString(S),CacheFont,Tone);
            Row.SlateFontInfo=Font;
            const float Length=Row.Measure().X/Scale;
            const float Shrink=Fit>0 && Fit<Length?Fit/Length:1.f;
            Row.Scale=FVector2D(Shrink);
            Row.Position=XY(X-Align*Length*Shrink,Y);
            if(bShadow)Row.EnableShadow(Shadow,FVector2D(1,1.7));
            C->DrawItem(Row);
            return Length*Shrink;
        }
#include "RiverScroll.inl"
#include "RiverWayfare.inl"
#include "RiverRice.inl"
#include "RiverLeaves.inl"
#include "RiverGlean.inl"
#include "RiverPouch.inl"
#include "RiverAfterword.inl"
#include "RiverTwoRopes.inl"
#include "RiverAnswer.inl"
#include "RiverSupper.inl"
        void Frontispiece(const ARiverRunner& Hero,UTexture2D* InkMarks,UTexture2D* Artwork)
        {
            const float Time=Hero.TitleTime;
            const float A=1.f-FMath::SmoothStep(0.f,1.f,Hero.TitleFade);
            const FLinearColor Ink(.011f,.019f,.022f),Faded(.118f,.071f,.052f);
            // Keep the bridge, the full sword diagonal and the hand on every
            // aspect ratio. The outlying silk belongs to the mount.
            const float X=(W-1600.f)*.5f,Y=(H-900.f)*.5f;
            if(X>0.f || Y>0.f)
            {
                Rect(0,0,X,H,Alpha(Ink,A));Rect(W-X,0,X,H,Alpha(Ink,A));
                Rect(X,0,1600,Y,Alpha(Ink,A));Rect(X,H-Y,1600,Y,Alpha(Ink,A));
                for(int I:{-1,1})
                {
                    const auto Centre=W*.5f+I*802;
                    if(X>10)Rect(Centre,Y,1.3f,900,Alpha(Brass,A*.67f));
                }
            }
            if(Artwork && Artwork->GetResource())Sheet(Artwork,X,Y,1600,900,Alpha(FLinearColor::White,A));
            else Rect(X,Y,1600,900,Alpha(FLinearColor(.708f,.639f,.517f),A));

            // Hand-inked two-line inscription. The middle dot sits between the
            // lines. Advance the pen independently of the aspect-ratio mount.
            constexpr TCHAR Title[]=TEXT("刺客信条·清明上河图");
            constexpr float Pressure[]={61,59,63,66,0,134,118,131,120,134};
            constexpr float Tilt[]={-3.f,.5f,2.f,-3.f,0,-5.5f,3.f,-4.f,2.f,-2.5f};
            const FVector2D Pen[]={{190.,94.},{263.,91.},{342.,95.},{414.,92.},{304.,151.},
                                    {99.,223.},{204.,237.},{301.,228.},{401.,234.},{502.,239.}};
            for(int I=0;I<10;++I)
            {
                const float T=FMath::SmoothStep(.023f+.085f*I,.359f+.085f*I,Time);
                if(I==4)
                {
                    Field(X+Pen[I].X,Y+Pen[I].Y,5.1f,Alpha(Lacquer,A*T),9);
                    for(int D:{-1,1})Rect(X+304+69*D-49,Y+151,98,1.1f,Alpha(Faded,.46f*A*T));
                }
                else InkRune(InkMarks,Title[I],X+Pen[I].X,Y+Pen[I].Y,Pressure[I],
                    Alpha(Ink,A*FMath::SmoothStep(0.f,.39f,T)),Tilt[I],T);
            }
            const float Fade=FMath::SmoothStep(.81f,1.25f,Time)*A;
            Text(TEXT("ALONG THE RIVER AT QINGMING"),X+304,Y+330,17,Alpha(Faded,Fade),3,.5f,431,false,144);
            if(Fade>.02f)
            {
                Rect(X+565,Y+270,36,47,Alpha(Lacquer,Fade*.93f));
                Border(X+568,Y+273,30,41,Alpha(Parchment,Fade*.815f));
                for(int I=0;I<2;++I)InkRune(InkMarks,I?TEXT('京'):TEXT('汴'),
                    X+583,Y+283+20*I,21,Alpha(Letter,Fade),-3.f);
            }
            const float Breath=FMath::SmoothStep(1.82f,2.14f,Time)*A;
            const float L=X+1209,V=Y+846;
            if(Breath>.006f)
            {
                Wash(L-50,V-49,440,78,Breath*.59f,true);
                const bool Loading=Hero.PendingPipelines>0;
                Text(Loading?TEXT("铺陈光影"):TEXT("汴河初醒"),L,V-37,16,Alpha(Letter,Breath),1,0,133,true,131);
                Text(TEXT("空格 ／ A　入城"),L+322,V-37,14,Alpha(Letter,Breath*.89f),0,1,165,true);
                Rect(L,V,321,1.3f,Alpha(Parchment,.44f*Breath));
                const float Step=Loading?Hero.WarmProgress:FMath::SmoothStep(0.f,2.72f,Time);
                const float K=FMath::Clamp(321*Step,0.f,321.f);
                if(K>1)Rect(L,V,K,1.3f,Alpha(Letter,Breath));
                Field(L+K,V+.5f,4.41f,Alpha(Lacquer,Breath),4);
                Field(L+K,V+.5f,2.36f,Alpha(Parchment,Breath),4);
            }
        }
        void Seal(float X,float Y,float Size)
        {
            Rect(X,Y,Size,Size,Lacquer);
            Border(X+Size*.091f,Y+Size*.086f,Size*.805f,Size*.815f,Parchment);
            const auto Mark=[&](float A,float B,float D,float E){
                Line(X+A*Size,Y+B*Size,X+D*Size,Y+E*Size,Parchment,1.9f);
            };
            Mark(.21f,.354f,.79f,.354f);
            Mark(.33f,.216f,.33f,.518f);Mark(.66f,.216f,.66f,.518f);
            Mark(.177f,.713f,.37f,.556f);Mark(.37f,.556f,.627f,.556f);
            Mark(.627f,.556f,.819f,.713f);Mark(.304f,.749f,.696f,.749f);
        }
    };
    FString Place(const FVector& P)
    {
        if(P.X< -168.58 && P.X> -175.04 && P.Y<6.31 && P.Y> -20.6 && P.Z<2.6)
            return TEXT("借面井");
        if(P.X< -166. && P.Z< -6.)return TEXT("鬼市");
        if(P.X>25.34 && P.X<125.7 && P.Y> -163.56 && P.Y< -105.66)
            return TEXT("丰乐楼");
        if(P.X>132.82 && P.X<186.24 && FMath::Abs(P.Y)<(P.X>172.?40.:P.X>158.?48.:56.))
            return P.X>171.73?TEXT("绮霞台"):TEXT("织灯街");
        if(P.X>5.07 && P.X<15.84 && P.Y> -117.53 && P.Y< -99.63)return TEXT("琉璃坊");
        const int32 Tower=River::CourtAt(P*100.);
        if(Tower!=INDEX_NONE)return River::CourtName(Tower);
        if(P.X>84. && P.X<139. && P.Y>126. && P.Y<166.4)return TEXT("长庆狮馆");
        if(P.X>=13. && P.X<=84. && P.Y>120.8 && P.Y<169.)return TEXT("双汊埠");
        if(P.X> -67.78 && P.X< -58.42 && P.Y> -77.87 && P.Y< -68.92 && P.Z<3.51)return TEXT("胡炉烤饼");
        if(P.X> -39.23 && P.X< -32.89 && P.Y> -73.63 && P.Y< -63.67 && P.Z<3.63)return TEXT("槐下面馆");
        if(P.X> -76. && P.X< -20. && P.Y> -88.8 && P.Y< -74.8)return TEXT("书肆街");
        if(P.X>66.98 && P.X<75.52 && P.Y< -7.21 && P.Y> -15.86 && P.Z<3.29)return TEXT("汴梁酒家");
        if(P.X>66.98 && P.X<75.52 && P.Y>7.21 && P.Y<15.86 && P.Z<3.29)return TEXT("麦香汤饼");
        if(P.X>83.98 && P.X<92.02 && P.Y>8.31 && P.Y<16.96 && P.Z<3.29)return TEXT("济生药铺");
        if(FMath::Abs(P.Y)>152. &&
            (P.X> -100. || P.Y>0. || P.Y< -169.))
        {
            if(River::Bend::Wet(P.X*100.,P.Y*100.))return TEXT("汴河");
            if(P.X< -137. && P.Y< -182.)return TEXT("桑坞");
            if(P.X< -131. && P.Y>174.)return TEXT("听竹涧");
            if(P.X>139. && P.Y< -171.)return TEXT("草市");
            if(P.X>123. && P.Y>210.)return TEXT("燕尾坡");
            if(P.Z>6.6 && FMath::Abs(FMath::Abs(P.Y)-180.5)<5. &&
                FMath::Abs(FMath::Abs(P.X)-30.5)<5. && P.X*P.Y>0.)
                return P.Y>0.?TEXT("候潮台"):TEXT("望禾台");
            if(P.Y>0.)return P.X>0. && P.X<47.?TEXT("芦湾渔棚"):TEXT("南浦");
            return P.X<0. && P.X> -22.?TEXT("北郭水车"):TEXT("北郭麦畦");
        }
        if(P.X< -49.58 && P.X>=-97. && P.Y< -89. && P.Y>=-148.5)
        {
            if(P.Z>6.1 && P.X< -84.)return TEXT("观澜阁");
            if(P.Y< -119. && P.X< -62. && P.X> -83.)return TEXT("明伦堂");
            if(P.Y> -101. && P.X>= -74. && P.X<= -62.)return TEXT("试泉亭");
            return TEXT("汴水书院");
        }
        if(P.X< -97. && P.Y< -21.43)
        {
            if(P.Y< -120.)return P.X< -138.?TEXT("松间岭"):TEXT("藏经楼");
            if(P.X< -140.)return P.Y> -72.?TEXT("云水寮"):TEXT("闻钟阁");
            if(P.Y> -63.)return TEXT("天王殿");
            if(P.X< -102. && P.X> -130. && P.Y< -83. && P.Y> -101.)return TEXT("大雄宝殿");
            return TEXT("叠翠寺");
        }
        if(P.X> -33. && P.X< -21. && P.Y>16. && P.Y<34. && P.Z>8.)return TEXT("听风脊");
        if(P.Z<-.47 && FMath::Abs(P.X)<13.5)return TEXT("汴河");
        if(P.Z<-.48 && P.X<0 && P.Y>30.)return TEXT("青溪");
        if(P.X<-43.4 && P.X>-65 && P.Y>6.9 && P.Y<38.)return TEXT("青蓝染坊");
        if(FMath::Abs(P.X)<17 && FMath::Abs(P.Y)<5)return TEXT("虹桥");
        if(FMath::Abs(P.X)<15 && FMath::Abs(P.Y+62)<3)return TEXT("苇桥");
        if(P.Y>41.46 && P.Y<56.53 && FMath::Abs(P.X)<13.14)return TEXT("南埠");
        if(P.X>22.35 && P.X<47.8 && P.Y> -45.234 && P.Y< -36.933)return TEXT("影戏巷");
        if(P.X>19.2 && P.X<52.8 && P.Y<-62.5 && P.Y>-87.84)
            return P.Z>4.53?TEXT("牡丹看台"):TEXT("牡丹棚");
        if(P.X>19.2 && P.X<52.8 && P.Y<-38.82 && P.Y>-59.)return TEXT("蹴鞠场");
        if(P.X>30.87 && P.X<47.45 && P.Y>-33.65 && P.Y<-18.87)
            return P.Z>1.22?TEXT("望火楼"):TEXT("巡火院");
        if(P.X>47.6 && P.X<66 && P.Z>9.8)return FMath::Abs(P.Y)<12?TEXT("东门楼"):TEXT("城垣");
        if(P.X>51 && P.X<64 && FMath::Abs(P.Y)<8)return TEXT("东水门");
        if(P.X>105.24 && P.X<129.8 && P.Y>24.4 && P.Y<47.6)
            return P.Z>4.92?TEXT("绞车阁"):TEXT("鳌山灯市");
        if(P.X>64)
        {
            if(P.Y<-22)return TEXT("油行巷");
            if(P.Y>20)return TEXT("南作坊");
            return TEXT("绢市");
        }
        if(P.X>14.93 && P.X<23.3 && P.Y>7.5 && P.Y<20.75)return TEXT("纸市");
        if(P.X>20 && FMath::Abs(P.Y)<18)return TEXT("桥街");
        if(P.X> -28.55 && P.X< -19.15 && P.Y>5.96 && P.Y<20.54)return TEXT("柳荫茶院");
        if(P.X>-41.42 && P.X<-38.82 && P.Y>-39 && P.Y<-17.3 && P.Z>4.71)return TEXT("飞廊");
        if(P.X<-53.4 && P.X>-57.66 && P.Y<-36.51 && P.Y>-53.21)return TEXT("油纸巷");
        if(P.X<-44.95 && P.X>-58.1 && P.Y<-29.9 && P.Y>-39.12)return TEXT("纸马坊");
        if(P.X<-21.2 && P.X>-45.2 && P.Y<-29.9 && P.Y>-39.2)return TEXT("纸马街");
        if(P.X<-20 && FMath::Abs(P.Y)<18)return TEXT("茶行");
        if(P.X<-36)return TEXT("桑畦");
        if(FMath::Abs(P.X)<15)return TEXT("渡头");
        return P.X<0?TEXT("染坊埠"):TEXT("木排埠");
    }
    FString Guidance(const FVector& V,const ARiverRunner& R)
    {
        const int32 Tower=River::CourtAt(V*100.);
        if(Tower!=INDEX_NONE)
        {
            const auto Q=River::Courts[Tower].Local(V*100.);
            if(Q.Z>River::GalleryZ-19.)return TEXT("面向城中，檐下有一只风铃");
            if(Q.Z>328.)return TEXT("沿木梯登上七层");
            if(Q.X>680.)return TEXT("穿过山门，登白石阶");
            return TEXT("绕过佛龛，左后方有梯");
        }
        if(V.X>101.32 && V.X<129.8 && V.Y>23.9 && V.Y<48.5)
        {
            if(V.Z>5.1)return TEXT("立在两架绞车之间");
            if(R.Mountain && R.Mountain->Playing())return TEXT("两侧都有梯子通往绞车");
            return TEXT("寻两方荷池间的空地");
        }
        if(V.X>30.87 && V.X<47.45 && V.Y>-33.65 && V.Y<-18.87)
        {
            if(V.Z<1.28)return TEXT("过水桶拾级而上");
            if(V.Z<13.67)return TEXT("沿塔身盘旋而上");
            if(R.Lookout && R.Lookout->Signalled())return TEXT("沿长索可滑到河埠");
            return TEXT("铜钟旁有一根挑梁");
        }
        if(V.X>22.35 && V.X<47.8 && V.Y> -45.234 && V.Y< -36.933)
            return TEXT("看幕上鲤鱼跃龙门");
        if(V.X>19.2 && V.X<52.8 && V.Y>-59. && V.Y<-39.)return TEXT("去西头加入红队");
        if(V.X>19.2 && V.X<52.8 && V.Y<-59. && V.Y>-87.84)
        {
            if(V.Z>4.53)return TEXT("看台正中视野最好");
            if(V.Y>-64.)return TEXT("从看台下穿进中道");
            return TEXT("中道正对着戏台");
        }
        if(V.X< -21.2 && V.X> -58.1 && V.Y< -29.9 && V.Y> -39.2)
        {
            if(V.X< -53.4 && V.Y< -36.51)return TEXT("顺着台阶回到街巷");
            if(V.X< -44.95)return TEXT("风筝摊旁有位纸马匠");
            if(V.Z>7.54)return TEXT("往南就是瓦匠家的屋顶");
            return TEXT("沿红灯笼拾级而上");
        }
        if(V.X> -28.7 && V.X< -19.04 && V.Y>5.87 && V.Y<20.58)
        {
            if(V.Z>4.1)return TEXT("廊上正对着虹桥");
            if(V.Y>14.32)return TEXT("侧门通往河埠");
            if(R.Servings==0)return TEXT("荷池旁有张长凳");
            return TEXT("顺河埠往南去放灯");
        }
        if(V.X>14.93 && V.X<23.3 && V.Y>7.5 && V.Y<20.75)
            return V.Z>3.5?TEXT("青棚下是阿春的铺子"):TEXT("到青棚下试印一张笺画");
        if(V.X<-19 && V.X>-48 && V.Y<-3 && V.Y>-17)
        {
            if(V.Z>4.6f)return TEXT("从最后一道屋脊向东跃下");
            if(V.X>-36.6 && V.X<-31.2 && V.Y>-5.9)
                return V.Z>2.7f?TEXT("转向屋檐攀上去"):TEXT("从西面攀上瓦匠的脚架");
        }
        if(R.RiverLights)
        {
            for(const auto& Lamp:R.RiverLights->Landings)
                if(!Lamp.bLaunched && FVector::Dist2D(V*100.,Lamp.Foot)<686.)
                    return TEXT("拾级而下，放一盏灯");
        }
        if(V.Y< -169.)return V.Z>6.6?TEXT("下高台，沿木埠去寻水车"):TEXT("北郭水车西边有座高台");
        if(V.Y>152.)return V.X>0?TEXT("渔棚东面的高台可望潮"):TEXT("沿西岸往南，循鸟声入竹林");
        if(V.X< -97. && V.Y< -21.43)return TEXT("沿石阶上山，灯下有人等你");
        if(V.X< -49.58 && V.Y< -89.)return TEXT("书院西面沿回廊登阁");
        if(R.bDove && V.Y> -50. && V.Y<48.)return TEXT("循水北上，前方是苇桥");
        if(R.AtOutlook())return R.bSurveyed?TEXT("往下望，找一辆草车"):TEXT("登上挑梁，望一望汴河");
        if(R.bSurveyed)return TEXT("展开舆图，选一处印记作路引");
        if(V.Z>8.3)return TEXT("城门上方有根挑梁");
        if(V.X<-16)return TEXT("过虹桥，往东去");
        if(V.X<17)return TEXT("穿过街市便是城门");
        if(V.X>62)return TEXT("油行巷北有座内梯");
        if(V.Y>25 && V.X>44)return TEXT("循石阶登上城墙");
        return TEXT("城外的楼梯在东水门南");
    }
}
void ARiverHUD::BeginPlay()
{
    Super::BeginPlay();
    Painting=River::Asset<UTexture2D>(TEXT("Scroll/T_City"));
    Vapour=River::Asset<UTexture2D>(TEXT("Scroll/T_Clouds"));
    SwordDance=River::Asset<UTexture2D>(TEXT("Scroll/T_SwordDance"));
    Calligraphy=River::Asset<UTexture2D>(TEXT("Scroll/T_Locations"));
    RicePaper=River::Asset<UTexture2D>(TEXT("Scroll/T_Fisher"));
    Leaves=River::Asset<UTexture2D>(TEXT("Scroll/T_TwoLeaves"));
    UpperPlans=River::Asset<UTexture2D>(TEXT("Scroll/T_FourHalls"));
}
void ARiverHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* P=Cast<ARiverRunner>(GetOwningPawn());
    if(!Canvas || !P || GUsingNullRHI || Canvas->SizeX<2 || Canvas->SizeY<2)return;
    FBrush B(Canvas);
    if(P->bTitle){B.Frontispiece(*P,Calligraphy,SwordDance);return;}
    const float W=B.W,H=B.H,Mid=W*.5f;
    if(P->Eaves && P->Eaves->Journal.Parting.bOpen){B.Afterword(*P->Eaves,RicePaper,Vapour,Painting);return;}
    if(P->Eaves && P->Eaves->Journal.Flood.Showing()){B.TwoRopes(*P->Eaves,RicePaper,Vapour);return;}
    if(P->Eaves && P->Eaves->Journal.bMenu){B.Pouch(*P->Eaves,RicePaper,Vapour);return;}
    if(P->bWaitingForPrint)return;
    if(P->PrintTime>0)
    {
        B.Rect(Mid-254,94,508,42,Alpha(Black,.67f));
        B.Text(P->PrintReceipt,Mid,102,15,Letter,2,.5f,481);
    }
    if(P->bFraming)
    {
        if(!P->bOverlay)return;
        if(P->bThirds)
        {
            const auto Tint=Alpha(Letter,.29f);
            for(int32 K=1;K<=2;K++)
            {
                B.Rect(W*K/3,0,1.18f,H,Tint);
                B.Rect(0,H*K/3,W,1.18f,Tint);
            }
        }
        B.ShadeMargin(true);
        B.ShadeMargin(false);
        B.Seal(44,39,36);
        B.Text(TEXT("汴河小景"),96,36,25,Parchment,1,0,0,true);
        const double Mm=18./FMath::Tan(FMath::DegreesToRadians(.5*P->FrameFOV));
        B.Text(FString::Printf(TEXT("焦距 %.0f 毫米　　曝光 %+.1f"),Mm,P->FrameBias),W-45,41,18,Letter,2,1,0,true,32);
        const FString Key[]={TEXT("W A S D"),TEXT("Q  E"),TEXT("滚轮"),TEXT("−  +"),TEXT("V"),TEXT("G"),TEXT("T"),TEXT("Tab"),TEXT("F"),TEXT("Esc")};
        const FString Label[]={TEXT("平移"),TEXT("升降"),TEXT("调焦"),TEXT("明暗"),P->bSubject?TEXT("隐去人物"):TEXT("显出人物"),
            TEXT("九宫格"),TEXT("时辰"),TEXT("收起"),TEXT("留影"),TEXT("返回")};
        const float Slots[]={0,.119f,.219f,.332f,.426f,.576f,.653f,.734f,.859f,.927f};
        B.Rect(Mid-686,H-90,1372,1,Alpha(Brass,.52f));
        for(int32 I=0;I<UE_ARRAY_COUNT(Key);++I)
        {
            const float X=Mid-679+Slots[I]*1364;
            const float Len=B.Text(Key[I],X,H-67,16,Parchment,2,0,0,true);
            B.Text(Label[I],X+Len+10,H-67,16,Letter,0,0,0,true);
        }
        return;
    }
    const FVector V=P->GetActorLocation()*.01;
    const auto* CastList=P->Crowd.Get();
    const auto* Voice=P->Eaves?&P->Eaves->Recital:nullptr;
    const bool Passer=Voice && !Voice->Caption.IsEmpty() && P->Mode==ERunnerMove::Free && (!CastList || CastList->SpeechTime<=0);
    const bool bSpeech=Passer || (CastList && CastList->SpeechTime>0 && !CastList->Subtitle.IsEmpty());
    if(P->bMap)
    {
        if(!MountSilk && FMath::Abs(B.W/B.H-1672.f/941.f)>.003f)
            MountSilk=BianScroll::Mount();
        auto* Trip=URiverWayfare::Current(*P);
        if(!Trip || !Trip->Moving() || Trip->Time<.359f)B.Chart(*P,Place(V),Painting,MountSilk,Vapour,River::Doorway::HousePage(P->ChartPage)?UpperPlans:Leaves);
        if(Trip)
        {
            // A skipped journey may be shorter than the normal calligraphy
            // lockout. Do not carry the previous district across the cut.
            if(Trip->Arrived())
            {
                Arrived=Glancing=Place(V);
                Reckoned=Announced=P->Clock;
            }
            B.Transit(*Trip,Vapour);
        }
        return;
    }
    if(P->bHelp){B.Help(*P,Vapour);return;}
    if(P->bClear && !P->bQuitConfirm)return;
    if(P->Eaves && P->Mode==ERunnerMove::Courtyard){B.Audience(*P->Eaves,RicePaper);return;}
    if(P->Traverse && P->Traverse->Wish.Held())
    {
        const auto& Lamp=P->Traverse->Wish;
        const float Read=Lamp.Words();
        const float Free=Lamp.Framing();
        const float Top=H*.5f-232.f;
        B.Wash(0,0,482,H,.731f*Free);
        if(Read>.001f)
        {
            const float X=102.f-17.f*(1.f-Read);
            const int32 I=Lamp.Kind;
            B.Text(FString::Printf(TEXT("灯笺　　%s"),FRiverWish::Title(I)),X-23,Top-22,19,
                   Alpha(Brass,Read),0,0,304,true,111);
            B.Line(X-22,Top+24,X+189,Top+24,Alpha(Brass,.518f*Read),1.32f);
            for(int32 C=0;C<2;C++)
            {
                const FString Quill=FRiverWish::Line(I,C);
                for(int32 K=0;K<Quill.Len();K++)
                {
                    const float Ink=Read*FMath::SmoothStep(.982f,1.21f,
                        float(Lamp.Age)-.039f*(K+C*6));
                    B.Text(Quill.Mid(K,1),X+148.f-71.f*C,Top+51.f+K*53.f,35.f,
                           Alpha(Letter,Ink),1,.5f,57.f,true);
                }
            }
            const float Signed=Read*FMath::SmoothStep(1.55f,1.86f,float(Lamp.Age));
            const FString By=FRiverWish::Author(I);
            for(int32 K=0;K<By.Len();K++)
                B.Text(By.Mid(K,1),X,Top+256+K*37,23,Alpha(Parchment,Signed),0,.5f,39,true);
            const float SealY=Top+269+37*By.Len();
            B.Rect(X-14,SealY,28,31,Alpha(Lacquer,Signed));
            B.Border(X-12,SealY+2,24,27,Alpha(Letter,.767f*Signed));
            B.Text(TEXT("愿"),X,SealY+2,16,Alpha(Letter,Signed),1,.5f,24);
            B.Text(TEXT("空格　送灯随水　　E　松手"),71,H-79,17,Alpha(Letter,Signed),0,0,385,true);
        }
        return;
    }
    if(P->Fair && P->Fair->Game==ELaneGame::Print && P->Fair->Prints)B.Proof(*P);
    if(P->Mode==ERunnerMove::Cuju && CastList && CastList->Court)
    {
        const auto& Match=*CastList->Court;
        B.Wash(0,26,482,109,.674f);
        B.Text(TEXT("蹴鞠场　西队"),47,45,13,Parchment,2,0,310,true,123);
        const bool Result=Match.ResultAge<1.323;
        const bool Final=Match.bDone;
        const FString Call=Final?FString::Printf(TEXT("三脚中得 %d 脚"),Match.Score):
            Result?(Match.bHit?FString(TEXT("好球！")):(Match.MissCm<0?FString(TEXT("低了")):FString(TEXT("高了")))):
            FString::Printf(TEXT("第 %d 脚"),FMath::Min(3,Match.Shots+(Match.Flight.Play==EBallPlay::Shoot?0:1)));
        B.Text(Call,48,70,22,Result?Brass:Letter,1,0,266,true);
        for(int32 I=0;I<3;++I)
        {
            const float X0=314+I*31;
            const bool Past=I<Match.Shots && (I!=Match.Shots-1 || Match.Flight.Play!=EBallPlay::Shoot || Match.Flight.bChecked);
            const bool Taken=(Match.Tally&(1<<I))!=0;
            B.Diamond(X0,74,10.7f,Taken?Brass:Alpha(Letter,.58f),1.38f);
            if(Taken)
            {
                B.Diamond(X0,74,5.8f,Lacquer,5);
                B.Line(X0,87,X0-3,98,Brass,2);
                B.Line(X0+2,87,X0+5,96,Lacquer,3);
            }
            else if(Past)B.Line(X0-4,74,X0+4,74,Slate,2.7f);
        }
        B.Wash(W-293,36,319,57,.61f,true);
        B.Text(TEXT("E ／ X　离场"),W-49,50,14,Letter,2,1,238,true);
        if(bSpeech && !Match.bLeaving)
        {
            B.Wash(Mid-550,31,1100,88,.626f,true);
            B.Text(CastList->Speaker,Mid,41,13,Brass,2,.5f,600,true,41);
            B.Text(CastList->Subtitle,Mid,65,18,Letter,0,.5f,791,true);
        }
        if(Match.bLeaving || Final)return;
        const bool bLive=Match.Flight.Play==EBallPlay::Keep;
        if(bLive)
        {
            const float Y0=H-105.f,L=471.f,X0=Mid-L*.5f;
            const float Target=X0+L*float(Match.TargetPhase());
            const float Reach=L*float(Match.Window()/Match.Flight.Span);
            const float Pin=X0+L*float(Match.Bead());
            const bool In=FMath::Abs(Pin-Target)<=Reach;
            B.Wash(Mid-459,Y0-41,918,107,.714f,true);
            B.Rect(X0,Y0-2,L,4,Alpha(Slate,.591f));
            B.Rect(Target-Reach,Y0-4,Reach*2,8,Alpha(Brass,In?.983f:.722f));
            for(float U:{Target-Reach,Target+Reach})
                B.Line(U,Y0-9,U,Y0+9,Brass,1.47f);
            B.Diamond(Target,Y0,12,Brass,1.54f);
            B.Diamond(Pin,Y0,9.2f,Shadow,7.f);
            B.Diamond(Pin,Y0,6.44f,In?Parchment:Letter,6.11f);
            B.Text(Match.bLocked?TEXT("已起脚"):TEXT("空格 ／ A　小珠过金线时出脚"),
                Mid,Y0+19,16,Letter,2,.5f,638,true);
        }
        else if(Match.Shots==0)
        {
            B.Wash(Mid-434,H-117,868,77,.65f,true);
            B.Text(TEXT("看准风流眼，等队友喂球。"),Mid,H-93,17,Letter,1,.5f,654,true);
        }
        return;
    }
    if(P->Mode==ERunnerMove::Offer && P->RiverLights && P->RiverLights->Watching())
    {
        const float Fade=1.f-FMath::SmoothStep(2.94f,4.38f,P->RiverLights->Wings.Now);
        if(Fade>0 && !P->bClear)
        {
            B.Wash(0,H-127,531,106,.68f*Fade);
            B.Text(TEXT("汴河灯阶"),58,H-115,12,Alpha(Brass,Fade),2,0,381,true,114);
            B.Text(TEXT("鹤过汴水"),58,H-90,26,Alpha(Parchment,Fade),1);
            B.Wash(W-341,H-91,377,49,.56f*Fade,true);
            B.Text(TEXT("E ／ X　回到岸上"),W-50,H-78,15,Alpha(Letter,Fade),2,1,275,true);
        }
        return;
    }
    if(P->Mode==ERunnerMove::Halcyon && !P->bClear)
    {
        const float Fade=1.f-FMath::SmoothStep(2.44f,3.74f,P->MoveTime);
        if(Fade>0)
        {
            B.Wash(0,33,472,94,.67f*Fade);
            B.Text(TEXT("南埠水戏"),58,43,12,Alpha(Brass,Fade),2,0,381,true,114);
            B.Text(TEXT("双翠翻波"),58,68,26,Alpha(Parchment,Fade),1);
            B.Wash(W-473,41,496,83,.56f*Fade,true);
            B.Text(TEXT("E ／ X　回到埠头"),W-50,55,15,Alpha(Letter,Fade),2,1,408,true);
            B.Text(TEXT("空格 ／ A　边走边看"),W-50,83,15,Alpha(Letter,Fade),2,1,408,true);
        }
    }
    if(P->Mode==ERunnerMove::Grain && !P->bClear)
    {
        const float Fade=1.f-FMath::SmoothStep(2.563f,3.616f,P->MoveTime);
        if(Fade>0)
        {
            B.Wash(0,33,480,94,.67f*Fade);
            B.Text(TEXT("虹桥"),58,43,12,Alpha(Brass,Fade),2,0,381,true,114);
            B.Text(TEXT("一掌之隙"),58,68,26,Alpha(Parchment,Fade),1);
            B.Wash(W-373,41,402,54,.56f*Fade,true);
            B.Text(TEXT("E ／ X　回到桥头"),W-50,59,15,Alpha(Letter,Fade),2,1,321,true);
        }
    }
    if(P->Mode==ERunnerMove::Lantern && P->Mountain)
    {
        const float Fade=1.f-FMath::SmoothStep(3.79f,5.11f,P->MoveTime);
        if(Fade>0)
        {
            B.Wash(0,H-127,541,106,.69f*Fade);
            B.Text(TEXT("陶市灯会"),58,H-115,12,Alpha(Brass,Fade),2,0,381,true,114);
            B.Text(TEXT("鳌山灯市"),58,H-90,26,Alpha(Parchment,Fade),1);
            B.Wash(W-453,H-116,484,83,.64f*Fade,true);
            B.Text(TEXT("空格 ／ A　边走边看"),W-50,H-102,15,Alpha(Letter,Fade),2,1,391,true);
            B.Text(TEXT("E ／ X　收灯"),W-50,H-73,15,Alpha(Letter,Fade),2,1,391,true);
        }
        return;
    }
    if(P->Mode==ERunnerMove::Watch)
    {
        const float Fade=1.f-FMath::SmoothStep(3.f,4.531f,P->MoveTime);
        if(Fade>0)
        {
            B.Wash(0,H-127,531,106,.68f*Fade);
            B.Text(P->Seat==3?TEXT("影戏巷"):P->Seat==2?TEXT("楼上看台"):TEXT("棚下中道"),58,H-115,12,Alpha(Brass,Fade),2,0,381,true,113);
            B.Text(P->Seat==3?TEXT("鲤鱼跳龙门"):TEXT("牡丹棚"),58,H-90,26,Alpha(Parchment,Fade),1);
            B.Wash(W-341,H-91,377,49,.56f*Fade,true);
            B.Text(TEXT("E ／ X　离席"),W-50,H-78,15,Alpha(Letter,Fade),2,1,275,true);
        }
        return;
    }
    const bool bTravel=P->UsingHands() || P->Mode==ERunnerMove::Free || P->Mode==ERunnerMove::Climb || P->Mode==ERunnerMove::Vault;
    const bool Offering=CastList && CastList->Breeze.Active();
    if(Offering && !P->bClear && CastList->Breeze.Age>.91 && CastList->Breeze.End<0. &&
       !CastList->Breeze.bPressed)
    {
        const auto& Play=CastList->Breeze;
        B.Wash(W-409,39,435,62,.61f,true);
        B.Text(FString(TEXT("空格　"))+FRiverBreeze::Action(Play.Kind),W-56,57,19,Brass,1,1,323,true,65);
        if(Play.Age>5.68)
            B.Text(TEXT("Esc　告辞"),W-56,116,15,Parchment,0,1,246,true,45);
    }
    if(bTravel && !P->bClear && !Offering)
    {
        const bool bIntro=P->Clock<13.f;
        const FString District=Place(V);
        if(Glancing!=District){Glancing=District;Reckoned=P->Clock;}
        if(Arrived!=District && P->Clock-Reckoned>(Arrived.IsEmpty()?.11f:.54f))
        {
            if(Arrived.IsEmpty() || P->Clock-Announced>3.62f)
            {
                Arrived=District;Announced=P->Clock;
            }
        }
        const float Age=P->Clock-Announced;
        const bool bLarge=!Arrived.IsEmpty() && Age<3.55f && (!CastList || CastList->Listening<.1f);
        if(bLarge)B.District(Arrived,Age,Calligraphy);
        B.Wash(0,34,470,bIntro?102:73,.47f);
        B.Seal(46,53,36);
        B.Text(Place(V),99,50,22,Letter,1,0,360,true);
        if(bIntro)B.Text(Guidance(V,*P),99,94,13,Parchment,0,0,346,true);
        if(!bLarge)
        {
            B.Wash(W-486,38,501,51,.5f,true);
            const bool Record=P->Eaves && P->Eaves->Journal.bReady;
            B.Text(Record?TEXT("B　行囊　　N　异闻　　M　舆图　　H　指引"):TEXT("M　舆图　　 H　指引"),W-49,52,14,Letter,2,1,0,true,32);
        }
        if(P->Eaves && P->Eaves->Journal.bReady)B.Lead(*P);
        const int32 LocalGuide=P->Eaves?P->Eaves->Fengle.Guide:0;
        const int32 Pointer=LocalGuide?LocalGuide:P->Bookmark;
        if(Pointer || P->Scroll.RoofPin!=INDEX_NONE)
        {
            FAtlasEntry Mark;
            if(LocalGuide)
            {
                using namespace River::Doorway;
                Mark.Title=LocalGuide==Dance?TEXT("二层 · 歌舞正台"):LocalGuide==Music?TEXT("三层 · 西花厅"):
                    LocalGuide==Rouge?TEXT("三层 · 绛绡院"):TEXT("四层 · 汤院");
            }
            else Mark=Pointer?FAtlasEntry::Find(*P,Pointer):P->Scroll.HighMark();
            if(Mark.bActive)
            {
                const bool Door=River::Doorway::Plan(Pointer);
                const URiverDistrict* Hall=Door?URiverDistrict::Near(*P):nullptr;
                const auto Step=Door?River::Doorway::Follow(Pointer,
                    V-FVector(0.,0.,P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()*.01),Hall&&Hall->Cover>=0,Mark.bLetters):
                    River::Doorway::FStep{};
                const FVector Delta=(Door?Step.Goal:Mark.Destination)-V;
                const bool Path=Pointer==FRiverWish::Chart && Mark.Trail.Num()>=2;
                const bool Waiting=Path && !Mark.Trail.Last().Equals(FVector2D(Mark.Destination),.01);
                const double Metres=Door?Step.Remaining:Path?RiverPath::Length(Mark.Trail):Delta.Size2D();
                const bool bClose=Metres<(Path?(Waiting?.56:1.69):3.1);
                const FVector Toward=Door?Step.Next-V:Path?FVector(Mark.Trail[1]-Mark.Trail[0],0.):Delta;
                const double Bearing=FMath::DegreesToRadians(Toward.Rotation().Yaw-P->GetControlRotation().Yaw);
                const float BX=Mid-154,BY=64;
                auto Offset=[&](float A,float S)
                {
                    return FVector2D(BX+S*FMath::Sin(A),BY-S*FMath::Cos(A));
                };
                B.Wash(Mid-303,36,606,56,.485f,true);
                B.Diamond(BX,BY,13,Alpha(Slate,.5f),1.15f);
                if(!bClose)
                {
                    const auto Tip=Offset(Bearing,12.f);
                    for(float Turn:{-2.57f,2.57f})
                    {
                        auto End=Offset(Bearing+Turn,6.f);
                        B.Line(Tip.X,Tip.Y,End.X,End.Y,Brass,2.4f);
                    }
                }
                else B.Rect(BX-3,BY-3,6,6,Brass);
                const FString Dest=Step.NeedMask?FString(TEXT("借面井　·　"))+Mark.Title:!Mark.Beacon.IsEmpty()?Mark.Beacon:Pointer==9?(Mark.bComplete?TEXT("霜娘"):TEXT("水闸")):Pointer==6?TEXT("未曾攀谈的街坊"):(Pointer==8?(P->Swallow==ESwallow::Missing?TEXT("纸燕"):TEXT("安宁")):Mark.Title);
                const FString Distance=bClose?(Waiting?TEXT("路旁"):Delta.Z>1.42?TEXT("上方"):(Delta.Z<-2.75?TEXT("下方"):TEXT("近旁"))):
                    FString::Printf(TEXT("%.0f 米"),Metres);
                B.Text(Dest+TEXT("     /     ")+Distance,BX+25,BY-12,15,Parchment,2,0,320,true);
            }
        }
        if(!bSpeech && P->Clock<12.f && !P->bQuitConfirm && P->NoteTime<=0 && P->Hint().IsEmpty())
        {
            B.Wash(Mid-522,H-102,1044,57,.56f,true);
            B.Text(P->bHeron && P->Clock>5.5f ? TEXT("左键　连击　　 Q　拔剑或收剑　　 E　空处试袖剑　　 C　换装　　 M　舆图") : TEXT("W A S D　移动　　 Shift　疾跑　　 空格　跳跃或攀墙　　 E　交谈"),Mid,H-87,15,Letter,2,.5f,818,true);
        }
    }
    if(!P->bClear && P->Fair && P->Fair->Game==ELaneGame::Answer && P->Fair->Troupe &&
       !P->Fair->bQuitting && P->MoveTime>.4f && P->MoveDuration-P->MoveTime>.725f)
        B.AnswerDrum(P->Fair->Troupe->Lesson);
    if(!P->bClear && P->Fair && P->Fair->Game==ELaneGame::Supper && P->Fair->Supper &&
       !P->Fair->bQuitting && P->MoveTime>.49f && P->MoveDuration-P->MoveTime>.63f)
        B.CounterWork(*P->Fair->Supper);
    const FString Prompt=P->NoteTime>0?P->Note:P->Hint();
    if(!Offering && !Prompt.IsEmpty() && (!CastList || CastList->Listening<.15f || P->bQuitConfirm) && (bTravel || P->Mode==ERunnerMove::Market || P->Mode==ERunnerMove::Passage || (P->Mode==ERunnerMove::Tea && !bSpeech) || P->bQuitConfirm) && (!P->bClear || P->bQuitConfirm))
    {
        const float Y0=bSpeech?H-182:H-99;
        const float L=FMath::Clamp(Prompt.Len()*23.f+185,405.f,1100.f);
        B.Wash(Mid-L/2,Y0,L,54,.645f,true);
        B.Text(Prompt,Mid,Y0+13,16,Parchment,2,.5f,L*.8f,true);
    }
    if(bSpeech && (bTravel || P->Mode==ERunnerMove::Market || P->Mode==ERunnerMove::Halcyon || P->Mode==ERunnerMove::Grain || P->Mode==ERunnerMove::Tea) && !P->bClear)
    {
        const auto& Spoken=Passer?Voice->Caption:CastList->Subtitle;
        const auto& Talker=Passer?Voice->Speaker:CastList->Speaker;
        const float L=FMath::Clamp(Spoken.Len()*31.f+264,732.f,1460.f);
        B.Swipe(Mid-L*.54f,H-121,L*1.08f,76,B.Soot(.81f),9);
        B.Swipe(Mid-L*.47f,H-111,L*.94f,60,Alpha(Black,.47f),6);
        B.Wash(Mid-229,H-149,458,53,.76f,true);
        const float Len=B.Text(Talker,Mid,H-144,19.8f,Parchment,1,.5f,415,true,59);
        for(int Sign : {-1,1})
        {
            B.Swipe(Mid+Sign*(Len*.5f+55)-33,H-128,66,2.f,Alpha(Brass,.76f),Sign+19);
            B.Field(Mid+Sign*(Len*.5f+15),H-127,2.6f,Brass,8);
        }
        B.Text(Spoken,Mid,H-103,21,Letter,0,.5f,L*.815f,true);
    }
}
