#include "RiverTutor.h"
#include "Async/Async.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/ScopeExit.h"
#include "Containers/Queue.h"
#include "RHI.h"

#if PLATFORM_WINDOWS
#include "Windows/WindowsHWrapper.h"
#include "Windows/AllowWindowsPlatformTypes.h"
THIRD_PARTY_INCLUDES_START
#include <wincred.h>
#include <winhttp.h>
THIRD_PARTY_INCLUDES_END
#include "Windows/HideWindowsPlatformTypes.h"
#endif

namespace
{
    using FNote=TSharedPtr<FJsonObject>;
    FNote Object(const FString& Text)
    {
        FNote Out;
        auto Parser=TJsonReaderFactory<>::Create(Text);
        if(!FJsonSerializer::Deserialize(Parser,Out))Out.Reset();
        return Out;
    }
    FString Print(const TSharedRef<FJsonObject>& Value)
    {
        FString Text;
        auto Writer=TJsonWriterFactory<TCHAR,TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text);
        FJsonSerializer::Serialize(Value,Writer);
        return Text;
    }
    FString Content(const FString& Body,bool Chunk=false)
    {
        auto Top=Object(Body);
        const TArray<TSharedPtr<FJsonValue>>* Items=nullptr;
        const FNote* Row=nullptr;
        const FNote* Text=nullptr;
        FString Response;
        if(Top && Top->TryGetArrayField(TEXT("choices"),Items) && Items && Items->Num() &&
           (*Items)[0]->TryGetObject(Row) && (*Row)->TryGetObjectField(Chunk?TEXT("delta"):TEXT("message"),Text))
            (*Text)->TryGetStringField(TEXT("content"),Response);
        return Response;
    }

    void Erase(FString& Value)
    {
        if(Value.Len())FMemory::Memzero(Value.GetCharArray().GetData(),Value.Len()*sizeof(TCHAR));
        Value.Empty();
    }

#if PLATFORM_WINDOWS
    // The client never writes a key, request payload, or error body into a
    // log. No credential is staged with the game or given to the local model.
    FString ReadService()
    {
        FString Key=FPlatformMisc::GetEnvironmentVariable(TEXT("SILICONFLOW_API_KEY"));
        if(Key.IsEmpty())
        {
            PCREDENTIALW Record=nullptr;
            if(::CredReadW(L"Bianjing/SiliconFlow",CRED_TYPE_GENERIC,0,&Record))
            {
                if(Record->CredentialBlobSize>0 && Record->CredentialBlobSize<=2048 && Record->CredentialBlobSize%2==0)
                    Key=FString(Record->CredentialBlobSize/2,reinterpret_cast<const TCHAR*>(Record->CredentialBlob));
                ::CredFree(Record);
            }
        }
        Key.TrimStartAndEndInline();
        for(TCHAR C:Key)if(C<33 || C>126){Erase(Key);break;}
        return Key;
    }

    struct FDeskConnection
    {
        HINTERNET Value=nullptr;
        FDeskConnection(HINTERNET P):Value(P){}
        ~FDeskConnection(){if(Value)::WinHttpCloseHandle(Value);}
    };

    // Keep the two destinations fixed. In particular never follow a redirect
    // with the bearer header, and never use a proxy for the loopback client.
    int32 Post(int32 LocalPort,const FString& Token,const FString& Body,FString& Out,
               const TFunction<void(const FString&)>& Preview={})
    {
        const bool OnDevice=LocalPort>0;
        FDeskConnection Client(::WinHttpOpen(L"Bianjing/1.0",WINHTTP_ACCESS_TYPE_NO_PROXY,
                    WINHTTP_NO_PROXY_NAME,WINHTTP_NO_PROXY_BYPASS,0));
        if(!Client.Value)return -1;
        ::WinHttpSetTimeouts(Client.Value,4000,OnDevice?650:5000,6000,OnDevice?33000:18000);
        FDeskConnection Link(::WinHttpConnect(Client.Value,OnDevice?L"127.0.0.1":L"api.siliconflow.cn",
                                  OnDevice?INTERNET_PORT(LocalPort):INTERNET_DEFAULT_HTTPS_PORT,0));
        if(!Link.Value)return -1;
        FDeskConnection Query(::WinHttpOpenRequest(Link.Value,L"POST",L"/v1/chat/completions",nullptr,
                        WINHTTP_NO_REFERER,WINHTTP_DEFAULT_ACCEPT_TYPES,OnDevice?0:WINHTTP_FLAG_SECURE));
        if(!Query.Value)return -1;
        ::DWORD Policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
        if(!::WinHttpSetOption(Query.Value,WINHTTP_OPTION_REDIRECT_POLICY,&Policy,sizeof(Policy)))return -1;
        FString Headers=TEXT("Content-Type: application/json; charset=utf-8\r\nAuthorization: Bearer ")+Token+TEXT("\r\n");
        FTCHARToUTF8 Utf(*Body);
        const bool Sent=::WinHttpSendRequest(Query.Value,*Headers,Headers.Len(),const_cast<ANSICHAR*>(Utf.Get()),Utf.Length(),Utf.Length(),0);
        Erase(Headers);
        if(!Sent || !::WinHttpReceiveResponse(Query.Value,nullptr))return -1;
        ::DWORD Status=0,Size=sizeof(Status);
        if(!::WinHttpQueryHeaders(Query.Value,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,
               WINHTTP_HEADER_NAME_BY_INDEX,&Status,&Size,WINHTTP_NO_HEADER_INDEX))return -1;
        if(Status!=200)return int32(Status);
        // A server-sent event can straddle two reads in the middle of one
        // Chinese character. Decode only complete lines. Nothing from a
        // reasoning field or error body goes to the screen.
        TArray<ANSICHAR> Bytes;
        Out.Reset();
        const bool Streaming=bool(Preview);
        const double Deadline=FPlatformTime::Seconds()+(OnDevice?74.:29.);
        int32 Total=0;
        while(Total<(Streaming?196608:32768) && FPlatformTime::Seconds()<Deadline)
        {
            ANSICHAR Block[4096];
            ::DWORD Read=0;
            if(!::WinHttpReadData(Query.Value,Block,sizeof(Block),&Read))return -1;
            if(!Read)
            {
                if(Streaming)return -2;
                Bytes.Add(0);
                Out=Content(UTF8_TO_TCHAR(Bytes.GetData()));
                return Out.IsEmpty()?-2:200;
            }
            Total+=int32(Read);
            if(!Streaming){Bytes.Append(Block,int32(Read));continue;}
            for(int32 I=0;I<int32(Read);++I)
            {
                if(Block[I]!='\n')
                {
                    if(Bytes.Num()>=16384)return -3;
                    Bytes.Add(Block[I]);
                    continue;
                }
                Bytes.Add(0);
                FString Data(UTF8_TO_TCHAR(Bytes.GetData()));
                Bytes.Reset();
                if(!Data.RemoveFromStart(TEXT("data:")))continue;
                Data.TrimStartAndEndInline();
                if(Data==TEXT("[DONE]"))return Out.IsEmpty()?-2:200;
                const auto Next=Content(Data,true);
                if(Next.IsEmpty())continue;
                if(Out.Len()+Next.Len()>1024)return -3;
                Out+=Next;
                Preview(Out);
            }
        }
        return -3;
    }
#endif
}

struct FRiverTutorServer
{
    TAtomic<bool> Stopping{false};
    TQueue<FString,EQueueMode::Spsc> Answers;
    bool NoService=false,NoLocal=false;
    int32 Status=0,Port=0;
    bool LayersOnCard=false;
    FString Ticket;
    ~FRiverTutorServer(){Close();}
#if PLATFORM_WINDOWS
    ::HANDLE Child=nullptr,Group=nullptr;
    void Close()
    {
        if(Group){::CloseHandle(Group);Group=nullptr;}
        if(Child){::CloseHandle(Child);Child=nullptr;}
        Port=0;
        Erase(Ticket);
    }
    bool Start()
    {
        if(Child && ::WaitForSingleObject(Child,0)==WAIT_TIMEOUT)return true;
        Close();
        const FString Room=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Local/Scholar"));
        const FString Binary=Room/TEXT("llama-server.exe");
        const FString Model=Room/TEXT("qwen.gguf");
        if(::GetFileAttributesW(*Model)==INVALID_FILE_ATTRIBUTES ||
           ::GetFileAttributesW(*Binary)==INVALID_FILE_ATTRIBUTES)return false;
        // Only a random, single-process loopback ticket, never a service key.
        // The Windows job kills the child even if the game crashes or exits.
        Ticket=FGuid::NewGuid().ToString(EGuidFormats::Digits);
        Port=49152+int32(FGuid::NewGuid().A%13300);
        // CPU-only builds remain supported. Leave the desktop and the
        // world renderer some memory when the Vulkan backend is present.
        if(FParse::Param(FCommandLine::Get(),TEXT("ScholarTiming")))
            UE_LOG(LogTemp,Display,TEXT("BIAN reading room tries %s"),LayersOnCard?TEXT("video"):TEXT("processor"));
        FString Layers=LayersOnCard?TEXT("-ngl auto -fit on -fitt 704"):TEXT("--device none -ngl 0");
        if(LayersOnCard)
        {
            // Vulkan may estimate a larger budget than is actually left by
            // the renderer. Explicitly share on mid-range graphics cards.
            const uint64 MiB=uint64(GRHIGlobals.GpuInfo.DedicatedVideoMemory)>>20;
            const int32 DefaultCap=FApp::CanEverRender() && MiB && MiB<10240?(MiB>=7800?21:13):0;
            int32 LayerLimit=0;
            if(FParse::Value(FCommandLine::Get(),TEXT("ScholarLayers="),LayerLimit) || DefaultCap)
            {
                if(!LayerLimit)LayerLimit=DefaultCap;
                if(LayerLimit>0)Layers=FString::Printf(TEXT("-ngl %d -fit off"),FMath::Min(LayerLimit,99));
            }
            if(FParse::Param(FCommandLine::Get(),TEXT("ScholarTiming")))
                UE_LOG(LogTemp,Display,TEXT("BIAN reading room %llu MiB layer cap %d"),MiB,LayerLimit);
        }
        // CreateProcessW passes Room as the working directory. A full model
        // path in narrow argv loses non-ASCII directory names on Windows.
        FString Cmd=FString::Printf(TEXT("\"%s\" -m qwen.gguf --host 127.0.0.1 --port %d --api-key %s ")
            TEXT("--no-webui --no-slots --log-disable --no-warmup %s -b 128 -ub 128 -t 5 -tb 5 -c 4096 -np 1 --reasoning-budget 0"),
            *Binary,Port,*Ticket,*Layers);
        Group=::CreateJobObjectW(nullptr,nullptr);
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION Limits{};
        Limits.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        if(!Group || !::SetInformationJobObject(Group,JobObjectExtendedLimitInformation,&Limits,sizeof(Limits)))return false;
        STARTUPINFOW Info{};
        Info.cb=sizeof(Info);
        PROCESS_INFORMATION Result{};
        // Restrict inherited environment. An optional service key supplied
        // to the main process must not propagate into third-party code.
        // The CPU loader needs the process architecture. The runtime also
        // looks up its profile and temporary directory before opening weights.
        TArray<TCHAR> Environment;
        for(const TCHAR* Name:{TEXT("APPDATA"),TEXT("LOCALAPPDATA"),TEXT("NUMBER_OF_PROCESSORS"),
          TEXT("PROCESSOR_ARCHITECTURE"),TEXT("PROGRAMDATA"),TEXT("SystemRoot"),TEXT("TEMP"),TEXT("TMP"),
          TEXT("USERPROFILE"),TEXT("WINDIR")})
        {
            const FString Value=FPlatformMisc::GetEnvironmentVariable(Name);
            if(Value.IsEmpty())continue;
            const FString Pair=FString(Name)+TEXT("=")+Value;
            Environment.Append(Pair.GetCharArray());
        }
        Environment.Add(0);
        if(!::CreateProcessW(*Binary,Cmd.GetCharArray().GetData(),nullptr,nullptr,0,
             CREATE_NO_WINDOW|CREATE_SUSPENDED|CREATE_UNICODE_ENVIRONMENT|BELOW_NORMAL_PRIORITY_CLASS,
             Environment.GetData(),*Room,&Info,&Result))return false;
        Child=Result.hProcess;
        const bool Ok=::AssignProcessToJobObject(Group,Child) && ::ResumeThread(Result.hThread)!=::DWORD(-1);
        if(!Ok)::TerminateProcess(Child,1);
        ::CloseHandle(Result.hThread);
        return Ok;
    }
#else
    void Close(){}
#endif
    bool Ask(const FString& Payload,bool OnDevice,FString& Out,
             const TFunction<void(const FString&)>& Preview={})
    {
#if PLATFORM_WINDOWS
        if(Stopping.Load())return false;
        if(!OnDevice)
        {
            if(NoService)return false;
            FString Key=ReadService();
            if(Key.IsEmpty()){NoService=true;return false;}
            Status=Post(0,Key,Payload,Out);
            Erase(Key);
            if(Status==200)return true;
            NoService=true;
            return false;
        }
        if(Stopping.Load())return false;
        if(NoLocal || !Start()){NoLocal=true;return false;}
        const double Until=FPlatformTime::Seconds()+14.;
        do
        {
            if(Stopping.Load() || ::WaitForSingleObject(Child,0)!=WAIT_TIMEOUT)break;
            const int32 Code=Post(Port,Ticket,Payload,Out,Preview);
            if(Code==200)return true;
            if(Code!=503 && Code!=-1)break;
            FPlatformProcess::Sleep(.16f);
        }while(FPlatformTime::Seconds()<Until);
        Close();
        if(LayersOnCard && !Stopping.Load())
        {
            LayersOnCard=false;
            return Ask(Payload,true,Out,Preview);
        }
        NoLocal=true;
#endif
        return false;
    }
};

// The printed leaves are also the starting points of a live conversation.
// Keeping this separate means an unavailable endpoint never fabricates a
// reply from the model or prevents finishing a conversation in the courtyard.
namespace
{
    struct FLeaf
    {
        const TCHAR* Query;
        const TCHAR* Answer;
        int32 Next[3];
    };
    const FLeaf Leaves[]={
        {TEXT("家有余粮，救济饥邻是情分还是本分？"),TEXT("我看是本分。一斗米于我不过少做些糕饼，于邻人却是今晚的性命。若要我把一家过冬的口粮也交出去，那就另当别论了。"),{1,5,3}},
        {TEXT("顾全自家，算不算私心？"),TEXT("我病时，邻家的药能救我，他却先煎给母亲。若说这便是恶，天下孝子恐怕都站不住了。可他有两剂，我又当怎样想？"),{3,4,5}},
        {TEXT("明知不能践诺，能先应急么？"),TEXT("有个船夫，答应送人过河。遇大风而不发舟，恰是守住了乘客最初所托。若他早知船底破了还收渡钱，又该如何？"),{6,7,8}},
        {TEXT("行善还求个好名声，善就变味了么？"),TEXT("若你是那挨饿的孩子，先尝到的是粥，还是施粥人的心思？我愿先把粥端过去，再看人散了以后，他还肯不肯添柴。"),{9,4,6}},
        {TEXT("无人看见时，善恶由谁来裁？"),TEXT("前夜我捡了一把伞，四下无人，便有一瞬觉得它合该归我。那一瞬是谁在跟谁讲道理？不妨先从这两个我辩起。"),{10,11,5}},
        {TEXT("人人都偏爱亲人，陌生人靠谁呢？"),TEXT("虹桥失火，你先牵自家孩子的手，我也一样。可若出口只容一人通行，便得先教孩子别推旁人。你看，公道从何处起？"),{0,12,7}},
        {TEXT("结果好，做法便可以不问么？"),TEXT("有人拆了邻舍的梁造桥，桥稳而屋塌。路人说他有功，屋主说他有罪。若你肯把自家的梁也算进去，再说一句好，我才信服。"),{5,12,8}},
        {TEXT("若两边都有理，谁该先退？"),TEXT("船头相对，谁先收篙，谁就先让水路活过来。可若日日叫同一条小船退让，那便成了规矩里的欺负。你愿意如何订这个约？"),{12,13,1}},
        {TEXT("不说真话也能算仁慈吗？"),TEXT("儿子远行，母亲来问凶吉。我可以陪她等船，却不敢说亲眼见他平安。替她受一刻的难，或许比编一句好话还难。"),{2,14,11}},
        {TEXT("若把善事记在碑上，会不会招来假善？"),TEXT("写名字能招来十担粮，也能叫一位无名的挑夫寒心。若由我刻碑，我想先把每担米去了何处刻明白。这样可还会有人捐？"),{3,6,7}},
        {TEXT("从前的我与今日的我，还是同一人么？"),TEXT("你脚下这架桥，换过木，补过索，乡人仍叫虹桥。若明日把旧木另搭一架，两座桥里，哪一座该承你儿时的脚印？"),{11,14,2}},
        {TEXT("记错了往事，那段往事还算我的吗？"),TEXT("我记得初读书时窗外有雪。师兄说那日正值盛夏。雪或许是借来的，可后来每逢落雪便想读书的那个人，又分明是我。"),{10,8,4}},
        {TEXT("一条公道的规矩，能容许例外么？"),TEXT("城门入夜便闭。有人抱着病儿求医，守卒开了一条缝。第二天若有人也抱个孩子来行私呢？请你替守卒写下一条可行的办法。"),{5,7,6}},
        {TEXT("若知道命数，还用尽力吗？"),TEXT("船家见晚霞便知有风，反把缆绳多系一扣。知道的若是风，尽力的便是绳。你手里可也攥着一截绳？"),{14,2,0}},
        {TEXT("占卜若说不准，为何还去求签？"),TEXT("来此问前程的学子，求到下签，偏又坐下多读一更。签筒没说出他的明天，倒照出了他今日最舍不得丢的东西。你求的是什么？"),{13,4,9}}
    };

    FRiverDiscourse Leaf(int32 At,bool Intro=false)
    {
        FRiverDiscourse R;
        R.Answer=Intro?TEXT("你从桥上来，可遇见什么难断的事？且坐。你举一件，我辩一句。"):Leaves[At].Answer;
        R.Voice=Intro?TEXT("开题"):TEXT("书札");
        for(int32 I=0;I<3;++I)
            R.Choices.Emplace(Leaves[Intro?(I==0?0:I==1?10:13):Leaves[At].Next[I]].Query);
        return R;
    }
    // These are three settings and an initial position, not a transcript.
    // The question-writer receives the reply the player just read.
    struct FLesson { const TCHAR *Event,*Thesis,*Leads; };
    constexpr FLesson Lessons[]={
        {TEXT("学生家有余粮，隔壁老人却快饿死了。给他一斗米，家人仍能吃饱。"),
         TEXT("我以为，此时送米是本分。说清本分和情分的区别。"),
         TEXT("救急和长期供养、义务与自愿、家人和邻里、名声与善意")},
        {TEXT("学生小时候走过虹桥。如今桥换了不少木料，顽童也长成了大人。"),
         TEXT("我看，仍是同一个人。试从人为什么还要守多年前的诺言说起。"),
         TEXT("记忆、诺言、名字、身体、他人的看法、虹桥的旧木")},
        {TEXT("学生抽到下签，担心考不中，犹豫还要不要用功。"),
         TEXT("仍要尽力。签不能预言未来。读书有考试以外的益处。"),
         TEXT("机缘、求签的用处、努力的代价、选择、责任、失败的价值")}
    };
    FString Compose(const TArray<FRiverDispute>& Memory,const FString& Current,const FString& Reply,
                    bool Local,uint32 Round,int32 Retry,int32 Lesson)
    {
        const bool Follow=!Reply.IsEmpty();
        const FLesson& Task=Lessons[FMath::Clamp(Lesson,0,2)];
        TSharedRef<FJsonObject> Packet=MakeShared<FJsonObject>();
        Packet->SetStringField(TEXT("model"),Local?TEXT("Qwen3-4B-Instruct-2507"):TEXT("Qwen/Qwen3.5-4B"));
        Packet->SetNumberField(TEXT("temperature"),Follow?.95:.55);
        Packet->SetNumberField(TEXT("max_tokens"),Follow?156:136);
        Packet->SetNumberField(TEXT("top_p"),.9);
        Packet->SetBoolField(TEXT("stream"),Local && !Follow);
        if(Local)
        {
            Packet->SetNumberField(TEXT("repeat_penalty"),1.048);
            Packet->SetNumberField(TEXT("frequency_penalty"),.12);
            auto Template=MakeShared<FJsonObject>();
            Template->SetBoolField(TEXT("enable_thinking"),false);
            Packet->SetObjectField(TEXT("chat_template_kwargs"),Template);
        }
        else Packet->SetBoolField(TEXT("enable_thinking"),false);
        TArray<TSharedPtr<FJsonValue>> Messages;
        auto Add=[&](const TCHAR* Role,const FString& Say)
        {
            TSharedRef<FJsonObject> Row=MakeShared<FJsonObject>();
            Row->SetStringField(TEXT("role"),Role);
            Row->SetStringField(TEXT("content"),Say);
            Messages.Add(MakeShared<FJsonValueObject>(Row));
        };
        const uint32 Key=Round+Retry*5u;
        if(!Follow)
        {
            Add(TEXT("system"),FString::Printf(TEXT("你是一位平和睿智、善于讲道理的先生。学生在同你讨论生活中的哲学问题。第一句正面回答最后一个问题，第二句给出具体理由。回答要经得起推敲。试着让学生理解你的判断，给他留有反驳的余地。不用比喻、口号和排比。假设请说「假如」，不可把臆想当成事实。背景为古代，避免科技和现代事物。")
                TEXT("\n起因：%s\n只说两三句，合计三十至六十字。用简体中文白话。"),Task.Event));
            // Preserve speaker roles. Do not include the generation hints in the next turn.
            for(int32 I=FMath::Max(0,Memory.Num()-10);I<Memory.Num();++I)
            {
                Add(TEXT("user"),Memory[I].Student);
                Add(TEXT("assistant"),Memory[I].Master);
            }
            constexpr const TCHAR* Reason[]={
                TEXT("把分寸讲清楚"),TEXT("承认对方有道理的地方"),TEXT("试举一个反例"),
                TEXT("说清谁应当承担后果"),TEXT("从对方的处境考虑"),TEXT("区分假设与事实"),
                TEXT("想想这条规矩长期会怎样"),TEXT("看看是否遗漏了一种情况"),
                TEXT("说说自己拿不准的是哪一处"),TEXT("把善意和义务分开讲")
            };
            const auto Hint=Current==Leaves[0].Query || Current==Leaves[10].Query || Current==Leaves[13].Query?
                FString::Printf(TEXT("（请发挥这个观点：%s）"),Task.Thesis):
                FString::Printf(TEXT("（不要重复前文。若合适，试着%s。）"),Reason[Key%UE_ARRAY_COUNT(Reason)]);
            Add(TEXT("user"),Current+Hint);
        }
        else
        {
            Add(TEXT("system"),TEXT("你是喜欢追根问底的学生。用简短、直接的简体中文白话。不编造事实，不用比喻。"));
            constexpr const TCHAR* Probe[]={
                TEXT("这个理由到哪一步就不管用了"),TEXT("不接受老师的前提会怎样"),
                TEXT("过了十年会有何不同"),TEXT("如果换作自己会怎么选"),
                TEXT("要是一城的人都这么做会如何"),TEXT("有人因此吃了亏怎么办"),
                TEXT("若只能保全一件事如何取舍"),TEXT("还有什么办法验证这句话")
            };
            // The new pair uses one of the ten slots. Only prior questions
            // are needed to avoid repetition, never the discarded oldest pair.
            FString AskedBefore;
            for(int32 I=FMath::Max(0,Memory.Num()-9);I<Memory.Num();++I)
                AskedBefore+=Memory[I].Student;
            Add(TEXT("user"),FString::Printf(TEXT("背景：%s\n已问过：%s\n刚才学生问：%s\n老师回答：%s\n")
                TEXT("针对老师的最新回答，以学生的身份提出三个不同的追问。分别提出反例、询问理由、追究后果。可以想想%s。可从这些角度取材：%s。")
                TEXT("每句只问一件事，十至二十字。不要引用书籍名人，不问旧问题，不编造人物。只输出三个问题，一行一个，末尾用问号。不加序号。"),
                Task.Event,*AskedBefore,*Current,*Reply,Probe[Key%UE_ARRAY_COUNT(Probe)],Task.Leads));
        }
        Packet->SetArrayField(TEXT("messages"),Messages);
        return Print(Packet);
    }
    bool Han(FString& Text,int32 Least,int32 Most)
    {
        Text.TrimStartAndEndInline();
        if(Text.Len()<Least || Text.Len()>Most)return false;
        int32 Letters=0;
        for(auto C:Text)
        {
            if(C>=0x4e00 && C<=0x9fff)++Letters;
            else if((C>='A' && C<='Z') || (C>='a' && C<='z') || C<' ' || C=='<' || C=='>')return false;
        }
        return Letters>=Least-2;
    }
    void StripSpeaker(FString& Sentence)
    {
        Sentence.TrimStartAndEndInline();
        for(const auto* Lead:{TEXT("夫子答："),TEXT("夫子："),TEXT("学生问："),TEXT("学生："),TEXT("追问："),TEXT("答："),TEXT("问：")})
            if(Sentence.RemoveFromStart(Lead)){Sentence.TrimStartInline();break;}
    }
    // Literal repetition is common in long exchanges on smaller models.
    // Exclude copied phrases while allowing the same names and nouns.
    bool Echo(const FString& A,const FString& B,float Fraction)
    {
        if(A==B)return true;
        if(A.Len()<5 || B.Len()<5)return false;
        int32 Same=0;
        for(int32 I=0;I<A.Len()-2;++I)
            if(B.Contains(A.Mid(I,3),ESearchCase::CaseSensitive))++Same;
        return Same>=FMath::Max(3.f,float(A.Len()-2)*Fraction);
    }
    FRiverDiscourse Discuss(FRiverTutorServer& Worker,const TArray<FRiverDispute>& Memory,const FString& Ask,int32 Backup,uint32 Round,int32 Lesson)
    {
        FRiverDiscourse R;
        bool Answered=false;
        for(bool Local:{false,true})
        {
            if((!Local && Worker.NoService) || (Local && Worker.NoLocal))continue;
            FString Body;
            for(int32 Attempt=0; !Answered && Attempt<2; ++Attempt)
            {
                TFunction<void(const FString&)> Draft;
                if(Local)
                {
                    // Post complete clauses, not isolated tokens. Apply the
                    // same language/length checks before queuing a preview.
                    Draft=[&Worker,&Memory](const FString& Written)
                    {
                        if(Written.Len()<7 || Written.Len()>118)return;
                        const TCHAR LastChar=Written[Written.Len()-1];
                        if(!FCString::Strchr(TEXT("。？！；，"),LastChar))return;
                        FString Part=Written.Replace(TEXT("\n"),TEXT("")).Replace(TEXT("\r"),TEXT(""));
                        StripSpeaker(Part);
                        if(!Han(Part,7,118) || Part.Contains(TEXT("作为语言模型")) ||
                           Part.Contains(TEXT("学生：")) || Part.Contains(TEXT("（请")) ||
                           Memory.ContainsByPredicate([&](const FRiverDispute& D){return Echo(Part,D.Master,.51f);}))return;
                        if(Part.EndsWith(TEXT("，")) || Part.EndsWith(TEXT("。")))Part.LeftChopInline(1);
                        Worker.Answers.Enqueue(Part+TEXT("…"));
                    };
                }
                if(!Worker.Ask(Compose(Memory,Ask,TEXT(""),Local,Round,Attempt,Lesson),Local,Body,Draft))break;
                FString Candidate=Body.Replace(TEXT("\r"),TEXT("")).Replace(TEXT("\n"),TEXT(""));
                const int32 Close=Candidate.Find(TEXT("</think>"),ESearchCase::IgnoreCase,ESearchDir::FromEnd);
                if(Close!=INDEX_NONE)Candidate.RightChopInline(Close+8);
                // Fade-to-paper retries are preferable to showing a sentence
                // cut off when an inference hits its token budget.
                int32 Last=-1;
                for(int32 I=0;I<Candidate.Len() && I<118;++I)
                    if(Candidate[I]==TEXT('。') || Candidate[I]==TEXT('！') || Candidate[I]==TEXT('？'))Last=I;
                if(Last!=INDEX_NONE && Candidate.Len()>Last+2)Candidate.LeftInline(Last+1);
                StripSpeaker(Candidate);
                if(Last<0 || !Han(Candidate,11,121) || Candidate.Contains(TEXT("作为语言模型")) ||
                   Candidate.Contains(TEXT("学生：")) || Candidate.Contains(TEXT("（请")) || Memory.ContainsByPredicate([&](const FRiverDispute& D){
                    return Echo(Candidate,D.Master,.51f);}))continue;
                R.Answer=MoveTemp(Candidate);
                R.Voice=Local?TEXT("本地推演"):TEXT("云端推演");
                Answered=true;
                Worker.Answers.Enqueue(R.Answer);
            }
            if(!Answered)continue;
            // A separate, warmer pass keeps the three questions varied
            // without shifting the teacher's voice between answers.
            for(int32 Attempt=0;Attempt<2;++Attempt)
            {
                if(!Worker.Ask(Compose(Memory,Ask,R.Answer,Local,Round,Attempt,Lesson),Local,Body))break;
                TArray<FString> Next;
                Body.ReplaceInline(TEXT("?"),TEXT("？"));
                Body.ReplaceInline(TEXT("？"),TEXT("？\n"));
                Body.ParseIntoArrayLines(Next,true);
                for(auto Q:Next)
                {
                    StripSpeaker(Q);
                    static const FString Prefix=TEXT("123456789０１２３４５①②③、.． -()（）");
                    while(!Q.IsEmpty() && Prefix.Contains(Q.Left(1)))Q.RightChopInline(1);
                    if(!Q.EndsWith(TEXT("？")))continue;
                    // Keep one terminal mark even when a provider ends a
                    // question with a full stop or returns mixed punctuation.
                    static const FString Ends=TEXT("？?。！!，,.、；： ");
                    while(!Q.IsEmpty() && Ends.Contains(Q.Right(1)))Q.LeftChopInline(1);
                    if(!Han(Q,6,33) || Q.Contains(TEXT("漏洞")) || Q.Contains(TEXT("原来的判断")) ||
                       Q.Contains(TEXT("夫子刚才哪句话")) || Q.Contains(TEXT("？")) || Q.Contains(TEXT("?")))continue;
                    Q+=TEXT("？");
                    if(Echo(Q,Ask,.69f) || Memory.ContainsByPredicate([&](const FRiverDispute& D){return Echo(Q,D.Student,.69f);}) ||
                       R.Choices.ContainsByPredicate([&](const FString& Other){return Echo(Q,Other,.57f);}))continue;
                    R.Choices.AddUnique(Q);
                    if(R.Choices.Num()==3)
                    {
                        R.bFresh=true;
                        R.Service=Worker.Status;
                        return R;
                    }
                }
            }
        }
        if(!Answered)
        {
            R=Leaf(Backup);
            // A free follow-up is not one of the authored questions.
            // If the service has gone away, offer a clear return to the
            // collected letters instead of answering a different question.
            if(Ask!=Leaves[Backup].Query)
            {
                R=Leaf(0,true);
                R.Voice=TEXT("书札");
                R.Answer=TEXT("这句且容我再想想。案上有三页旧札，选一页，我们从头再辩。");
            }
        }
        else
        {
            R.Voice+=TEXT(" · 补问");
            const TCHAR* Prompts[]={TEXT("若将情形倒过来，夫子还肯这样说么？"),TEXT("这番道理的根基又在哪里？"),TEXT("穷人与富人可以照同一个法子做么？"),TEXT("若众人都这样想，会有什么隐患？")};
            for(const auto* Q:Prompts)if(Ask!=Q && R.Choices.Num()<3)R.Choices.AddUnique(Q);
        }
        R.Service=Worker.Status;
        return R;
    }
}

FRiverTutor::FRiverTutor()=default;
FRiverTutor::~FRiverTutor()
{
    if(Server)Server->Stopping.Store(true);
}

void FRiverTutor::Enter()
{
    bOpen=true;
    if(!Lines.Choices.Num())Lines=Leaf(0,true);
}
void FRiverTutor::Leave()
{
    Reviewing=0;
    bOpen=false;
    LastSeen=FPlatformTime::Seconds();
}
const FRiverDispute* FRiverTutor::Page() const
{
    const int32 Index=Reviewing-(Turns-Kept()+1);
    return bOpen && Reviewing>0 && Logbook.IsValidIndex(Index)?&Logbook[Index]:nullptr;
}
bool FRiverTutor::Browse(int32 Direction)
{
    if(!bOpen || !Kept())return false;
    const int32 Before=Reviewing;
    if(Direction<0)Reviewing=Reviewing?FMath::Max(Turns-Kept()+1,Reviewing-1):Turns;
    else if(Direction>0 && Reviewing && Reviewing<Turns)++Reviewing;
    else Reviewing=0;
    return Before!=Reviewing;
}
bool FRiverTutor::Select(int32 Index)
{
    if(Page() || !Ready() || !Lines.Choices.IsValidIndex(Index))return false;
    if(!Server)
    {
        Server=MakeShared<FRiverTutorServer,ESPMode::ThreadSafe>();
        Server->LayersOnCard=(GRHIGlobals.GpuInfo.DedicatedVideoMemory>=(uint64(7)<<30) ||
            FParse::Param(FCommandLine::Get(),TEXT("ScholarGPU"))) && !FParse::Param(FCommandLine::Get(),TEXT("ScholarCPU"));
        if(FParse::Param(FCommandLine::Get(),TEXT("ScholarPaper")))
        {
            Server->NoLocal=Server->NoService=true;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("ScholarLocal")))Server->NoService=true;
    }
    Asked=Lines.Choices[Index];
    Preview.Reset();
    FirstSeconds=0.;
    Server->Answers.Empty();
    Subject=Turns?Leaves[Subject].Next[Index]:(Index==0?0:Index==1?10:13);
    for(int32 I=0;I<UE_ARRAY_COUNT(Leaves);++I)
    {
        if(Asked==Leaves[I].Query){Subject=I;break;}
    }
    if(Asked==Leaves[0].Query)Topic=0;
    else if(Asked==Leaves[10].Query)Topic=1;
    else if(Asked==Leaves[13].Query)Topic=2;
    Start=FPlatformTime::Seconds();
    Flight=Async(EAsyncExecution::ThreadPool,[Room=Server,Memory=Logbook,QuestionSent=Asked,Backup=Subject,Round=Turns,Lesson=Topic]()
    {
        return Discuss(*Room,Memory,QuestionSent,Backup,uint32(Round),Lesson);
    });
    return true;
}
void FRiverTutor::Tick()
{
    if(Flight.IsValid())
    {
        FString Phrase;
        while(Server->Answers.Dequeue(Phrase))
        {
            Preview=MoveTemp(Phrase);
            if(FirstSeconds==0.)FirstSeconds=FPlatformTime::Seconds()-Start;
        }
        if(!Flight.IsReady())return;
        Lines=Flight.Get();
        Preview.Reset();
        if(FirstSeconds==0.)FirstSeconds=FPlatformTime::Seconds()-Start;
        Flight=TFuture<FRiverDiscourse>();
        if(Logbook.Num()>=10)Logbook.RemoveAt(0,1,EAllowShrinking::No);
        Logbook.Add({Asked,Lines.Answer});
        ++Turns;
        // A new answer may arrive while the oldest page is open. Keep the
        // selected exchange until it is evicted, then show the oldest left.
        if(Reviewing)Reviewing=FMath::Max(Reviewing,Turns-Kept()+1);
        if(Lines.bFresh)++Generated;
    }
    if(Server && !bOpen && FPlatformTime::Seconds()-LastSeen>65.)Server->Close();
}
