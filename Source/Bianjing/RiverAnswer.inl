        void AnswerDrum(const FRiverTroupe::FGalleryDrum& Drum)
        {
            using FBeat=FRiverTroupe::FGalleryDrum;
            const float Mid=W*.5f+FMath::Min(W*.117f,206.f),Y=H-218.f;
            const bool Ended=Drum.Front==FBeat::Passes;
            const float To=float(Drum.Until());
            const float Close=1.f-FMath::SmoothStep(0.f,1.58f,To);
            const bool Ready=!Drum.Locked && !Ended && To<=.075f && To>=-.50f;
            const double Time=Drum.Now-Drum.Cheer;
            const float Shine=float(FMath::Max(0.,1.-Time/.621));
            // Four faces keep their result. The falling, broken circle
            // closes on the *rear* footfall. Timing is visible without sound.
            Wash(Mid-401,Y-47,802,122,.65f,true);
            Swipe(Mid-245,Y-36,491,87,Soot(.57f),8);
            Text(TEXT("接　鼓"),Mid-211,Y-14,20,Hemp(),1,0,106,true,50);
            for(int I=0;I<FBeat::Passes;++I)
            {
                const float PX=Mid-82+I*55;
                const bool Now=I==Drum.Front;
                const auto Mark=Now && !Drum.Hit?FBeat::Waiting:Drum.Marks[I];
                const bool Good=Mark==FBeat::Clean || Mark==FBeat::Good;
                const bool Late=Mark!=FBeat::Waiting && !Good;
                const bool Call=Now && Ready;
                Field(PX,Y,19,Good?Rubric(.99f):Call?Hemp():Soot(.89f));
                Hollow(PX,Y,19.6f,Alpha(Brass,Now || Good?.978f:.55f),Now?2.5f:1.7f);
                if(Now && !Drum.Locked && To>0.f && To<1.61f)
                {
                    Hollow(PX,Y,20+21*(1-Close),Hemp(.378f+.62f*Close),2.6f,-1.58f,4.34f);
                }
                if(Good && Shine>.001f && (Now || (Ended && I==3)))
                    Hollow(PX,Y,22+(1-Shine)*19.f,Hemp(Shine*.94f),2.8f);
                const TCHAR* MarkName=Mark==FBeat::Early?TEXT("早"):Mark==FBeat::Late?TEXT("迟"):Late?TEXT("空"):
                    Mark==FBeat::Clean?TEXT("正"):Mark==FBeat::Good?TEXT("合"):Call?TEXT("击"):TEXT("");
                if(*MarkName)Text(MarkName,PX,Y-13.f,16.6f,Call?Rubric():Hemp(.95f),1,.5f,32.f);
                else if(Now)Field(PX,Y,4.f,Hemp());
            }
            Text(FString::Printf(TEXT("%d / 4"),Drum.Correct),Mid+211,Y-14,17.8f,
                Drum.Correct>=3?Brass:Hemp(),4,1,93,true,53);
            Text(Drum.Advice(),Mid,Y+39,Ready?26.4f:21.4f,Ready || Shine>0?Brass:Letter,
                1,.5f,393,true,46);
        }
