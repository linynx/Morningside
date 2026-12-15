#include "Campus.h"

#include "Audio.h"
#include "Components/AudioComponent.h"
#include "Misc/FileHelper.h"
#include "Sound/SoundWaveProcedural.h"

void AVisitor::StartAmbience()
{
    FString File=FPaths::ProjectDir()/TEXT("../data/audio/quad.wav");
    FParse::Value(FCommandLine::Get(),TEXT("CampusAudio="),File);
    if (!FPaths::FileExists(File)) return;
    TArray<uint8> Data;
    FWaveModInfo Header;
    if (!FFileHelper::LoadFileToArray(Data,*File) || !Header.ReadWaveInfo(Data.GetData(),Data.Num()) ||
        *Header.pFormatTag != FWaveModInfo::WAVE_INFO_FORMAT_PCM ||
        *Header.pSamplesPerSec != 48000 || *Header.pChannels != 2 || *Header.pBitsPerSample != 16 ||
        Header.SampleDataSize < 48000 || Header.SampleDataSize % 4)
    {
        UE_LOG(LogTemp,Warning,TEXT("Campus ambience skipped. Expected 48 kHz 16-bit stereo PCM WAV."));
        return;
    }
    AtmospherePCM.Append(Header.SampleDataStart,Header.SampleDataSize);
    if(!Proof37.IsEmpty()||!Movie38.IsEmpty()||(!RidePath49.IsEmpty()&&FParse::Param(FCommandLine::Get(),TEXT("Audio53"))))return;
    Ambience=NewObject<USoundWaveProcedural>(this);
    Ambience->SetSampleRate(48000);
    Ambience->NumChannels=2;
    Ambience->Duration=INDEFINITELY_LOOPING_DURATION;
    Ambience->bLooping=false; // The queue handles the seam, without restarting the audio component.
    Speaker=NewObject<UAudioComponent>(this);
    Speaker->bAutoActivate=false;
    Speaker->bAllowSpatialization=false;
    Speaker->SetSound(Ambience);
    Speaker->SetVolumeMultiplier(Driver37.IsValid()?1.f:AtmosphereGain);
    Speaker->RegisterComponent();
    PumpAmbience(0);
    Speaker->Play();
    UE_LOG(LogTemp,Display,TEXT("Campus ambience: %.2f seconds, PCM stereo, playback %s"),
        AtmospherePCM.Num()/192000.,Speaker->IsPlaying()?TEXT("started"):TEXT("unavailable"));
}

void AVisitor::PumpAmbience(float Dt)
{
    if(Driver37){Sound37(false);return;}
    // Maintain a short fixed lookahead, even for a long loop. Never access disk on the audio thread.
    constexpr int32 BytesPerSecond=48000*2*2;
    for (int32 Pending=Ambience->GetAvailableAudioByteCount(); Pending<BytesPerSecond;)
    {
        const int32 Slice=FMath::Min(BytesPerSecond/2,AtmospherePCM.Num()-AudioCursor);
        Ambience->QueueAudio(AtmospherePCM.GetData()+AudioCursor,Slice);
        AudioCursor=(AudioCursor+Slice)%AtmospherePCM.Num();
        Pending+=Slice;
    }
    if (!Game || Dt<=0.f) return;
    const FVector P=GetActorLocation();
    double Distance;
    const int32 SiteID=Game->NearestBuilding(P,Distance);
    bool Inside=false;
    if (Distance<1. && Game->Buildings.IsValidIndex(SiteID))
    {
        const auto& Levels=Game->Buildings[SiteID].Floors;
        if (!Levels.IsEmpty()) Inside=P.Z < Game->Places[Levels.Last()].Feet.Z + 490.;
    }
    const float Target=Inside?.135f:(bDriving?.31f:bDrone?.36f:.7f);
    AtmosphereGain=FMath::FInterpTo(AtmosphereGain,Target,Dt,2.1f);
    Speaker->SetVolumeMultiplier(AtmosphereGain);
}

#include "GameFramework/CharacterMovementComponent.h"

// Lightweight PCM scene mixer. Game mode keeps 90 ms queued. The native
// proof uses the same generator at 1600 samples per fixed 30 Hz frame.
struct FMix37
{
    struct FTap { int32 Age; float Tone,End,Life,Gain,Phase; bool Noise; };
    TArray<FTap> Taps;
    TArray<int16> Film;
    int32 LastMode=-1;
    double Previous=-1.,Motor=0.,Load=0.,RPM=0.,Foot=0.,Swing=0.,EngineClock=0.;
    float Hiss=0,Body=0;double Wave=0.,Slow=0.;
    FVector Tube=FVector::ZeroVector;
    double Rail=0.,Resonance=0.,Traction49=0.,Travel49=0.;
    double Speed49=0.,Cab49=0.,Drive49=0.,DoorAge49=0.;
    int32 Door49=0;
    bool Coast49=false;
    float RailDelay49[1536]={},RailSide49=0.f;
    int32 Echo49=0;

    // Consume exactly one command per edge, including a reversal while
    // someone is standing in the opening. All tones are synthesized here.
    void RailEvents49(const FVector& Target,const FVector& State)
    {
        const double Reach=FMath::Clamp(FMath::Max(State.X,Target.X),0.,1.);
        const double Near=Reach*(.74+.26*State.X);
        const int32 Cue=Reach>.05?(State.Y>0.?1:State.Y<0.?-1:0):0;
        if(Cue!=Door49)
        {
            if(Cue<0)
            {
                // An original two-note cue, with independently decaying
                // upper partials and one quieter early reflection.
                for(int J=0;J<2;++J)
                {
                    const double F=J?613.:842.,Start=J?.282:0.;
                    Tap(Start,F,F-.8,.82,Near*.064);
                    Tap(Start,F*2.013,F*2.,.34,Near*.023);
                    Tap(Start+.027,F*.999,F-2.,.62,Near*.014);
                }
            }
            if(Cue)
            {
                Tap(0.,Cue>0?344.:267.,143.,.14,Near*.046,true);
                Tap(.018,1705.,892.,.41,Near*.053,true);
            }
            else if(DoorAge49>.12&&Near>.01)
            {
                const double Stop=Near*(Door49<0?1.:.56);
                Tap(0.,295.,118.,.125,Stop*.087,true);
                Tap(.019,113.,64.,.285,Stop*.072);
                Tap(.059,882.,411.,.107,Stop*.047,true);
            }
            Door49=Cue;
            DoorAge49=0.;
        }
        // Arm only while a nearby train is slowing. A stationary car or
        // an arbitrary change of camera must not repeatedly play a stop.
        if(Reach<.05||State.Z>.41)Coast49=false;
        else if(State.Z>.05&&State.Z<Speed49&&
                (State.X>.5||Target.Z>.04||Target.Y>.035))Coast49=true;
        if(Coast49&&State.Z<.005)
        {
            Coast49=false;
            Tap(0.,88.,39.,.38,Near*.059);
            Tap(.044,163.,71.,.28,Near*.069,true);
            Tap(.147,1381.,629.,.81,Near*.048,true);
        }
    }
    double Subway(const FVector& Target,const FVector& State)
    {
        if(Target.X==0.&&State.X==0.&&Tube.X<.0001&&Cab49<.0001)
        {
            RailSide49=0.f;
            if(Echo49){FMemory::Memzero(RailDelay49,sizeof(RailDelay49));Echo49=0;}
            return 0.;
        }
        Tube+=(Target-Tube)*.00019;
        Cab49+=(State.X-Cab49)*.00015;
        Speed49+=(FMath::Clamp(State.Z,0.,1.)-Speed49)*.00044;
        const double Step=UE_DOUBLE_TWO_PI/48000.;
        const double Roll=Tube.Y*(1.-.85*Cab49)+Cab49*Speed49;
        // Pass a rail joint in the same order as the two truck pairs in
        // Train48.inl. No fixed drum loop runs under a stopped train.
        const double Last=Travel49;
        Travel49+=Speed49*(15.7/48000.);
        if(Roll>.03)
            for(double Mark:{1.82,10.56,12.38,15.6})
                if(Last<Mark&&Travel49>=Mark)
                {
                    Tap(0.,159.,62.,.132,.064*Roll,true);
                    Tap(.012,89.,42.,.19,.034*Roll);
                }
        if(Travel49>=15.6)Travel49-=15.6;
        Rail=FMath::Fmod(Rail+Step*(39.+Speed49*51.),UE_DOUBLE_TWO_PI);
        Resonance=FMath::Fmod(Resonance+Step*(697.+Tube.Z*132.+6.*FMath::Sin(3.*Travel49)),UE_DOUBLE_TWO_PI);
        Traction49=FMath::Fmod(Traction49+Step*(82.+Speed49*213.),UE_DOUBLE_TWO_PI);
        const double Hum=.003*FMath::Sin(EngineClock*120.*UE_DOUBLE_PI)+.027*Body+.0017*Hiss;
        const double Fans=.0036*FMath::Sin(EngineClock*240.*UE_DOUBLE_PI)+.062*Body+.006*Hiss;
        const double Wheels=(.193+.082*Cab49)*Body+(.041-.024*Cab49)*Hiss+
            .021*FMath::Sin(Rail)+.011*FMath::Sin(2.*Rail+.2)+.009*FMath::Sin(Traction49);
        const double BrakeAir=.038*Hiss+.013*FMath::Sin(Resonance)+.004*FMath::Sin(2.*Resonance+.42);
        // Derive motor speed from the derivative of a 1.45 s smoothstep.
        const double T=Door49?FMath::Min(1.,DoorAge49/1.45):0.;
        const double Slide=4.*T*(1.-T);
        DoorAge49+=1./48000.;
        Drive49=FMath::Fmod(Drive49+Step*(94.+Slide*116.),UE_DOUBLE_TWO_PI);
        const double Panels=Slide*FMath::Max(Cab49,Tube.X)*
            (.082*Hiss+.12*Body+.017*FMath::Sin(Drive49)+.005*FMath::Sin(3.*Drive49));
        const double Direct=(1.-Cab49)*Tube.X*Hum+Cab49*Fans+Roll*Wheels+
            (1.-.54*Cab49)*Tube.Z*BrakeAir+Panels;
        // Two short non-feedback reflections give a confined stereo image.
        const double A=RailDelay49[(Echo49+1536-571)%1536],B=RailDelay49[(Echo49+1536-1249)%1536];
        RailDelay49[Echo49]=float(Direct);
        Echo49=(Echo49+1)%1536;
        RailSide49=float((A-B)*(.17-.08*Cab49));
        return Direct+.095*(A+B);
    }
    uint32 Random=1107;
    void Tap(double Delay,double A,double B,double Duration,double Gain,bool Noise=false)
    {
        Taps.Add(FTap{-int32(Delay*48000.),float(A),float(B),float(Duration),float(Gain),0.f,Noise});
    }
    void Latch(bool Shut)
    {
        Tap(0.,2400,820,.089,.118,true);
        Tap(.029,930,300,.09,.104,true);
        Tap(.021,Shut?124:215,62,.24,Shut?.107:.062);
        if(Shut)Tap(.015,490,90,.32,.172,true);
    }
    void Belt()
    {
        Tap(0.,2720,1340,.052,.143,true);Tap(.047,3716,2020,.041,.092,true);
        Tap(.038,1163,410,.065,.047);
    }
    void Shoe()
    {
        Tap(0.,530,142,.11,.064,true);Tap(.012,131,61,.09,.031);Tap(.06,1282,680,.073,.023,true);
    }
    void Events(int32 Mode,double Time,double Step)
    {
        if(Mode!=LastMode)
        {
            Previous=-.01;
            if(Mode==3 && LastMode==2){Tap(0.,185.,97.,.43,.078,true);Tap(.13,58.,121.,.62,.062);}
            LastMode=Mode;
        }
        auto Cross=[&](double Cue){return Previous<Cue&&Time>=Cue;};
        if(Mode==2)
        {
            if(Cross(.532))Latch(false);
            if(Cross(1.225)||Cross(1.85)||Cross(2.57))Shoe();
            if(Cross(3.72))Belt();
            if(Cross(3.83))Latch(true);
        }
        if(Mode==5)
        {
            if(Cross(.33))Belt();
            if(Cross(.526))Latch(false);
            if(Cross(1.76)||Cross(2.38)||Cross(3.31))Shoe();
            if(Cross(3.42))Latch(true);
        }
        if(Mode==0||Mode==1)
        {
            Foot+=Step;
            if(Foot>.77){Shoe();Foot=FMath::Fmod(Foot,.77);}
        }
        Previous=Time;
    }
    // Firing order repeats twice per revolution in a four-stroke inline four.
    // Integrate frequency at sample rate to avoid steps between physics ticks.
    double Pedal53=0.,Slip53=0.,Trumpet53=0.,Road53=0.,Cab53=0.;
    double Target53=0.,Power53=0.,Rub53=0.;
    bool Close53=false,Beep53=false;
    float Sample(float DesiredMotor,float Speed,bool Brake)
    {
        Random=Random*1664525u+1013904223u;
        const float Noise=(int32(Random>>8)-8388608)/8388608.f;
        Hiss+=.35f*(Noise-Hiss);Body+=.018f*(Hiss-Body);
        float Out=0.;
        for(int32 I=Taps.Num()-1;I>=0;I--)
        {
            auto& T=Taps[I];
            const float t=T.Age++/48000.f;
            if(t<0.)continue;
            const float F=t/T.Life;
            if(F>=1.f){Taps.RemoveAtSwap(I);continue;}
            const float Env=FMath::Min(1.f,500.f*t)*FMath::Exp(-5.6f*F);
            T.Phase+=2.f*PI/48000.f*(T.Tone+(T.End-T.Tone)*F);
            Out+=T.Gain*Env*(T.Noise?(FMath::Sin(T.Phase)*.20f+1.8f*Hiss+2.4f*Body):FMath::Sin(T.Phase));
        }
        Motor+=(DesiredMotor-Motor)*.00024;
        if(Target53>0.||Trumpet53>.0001)
        {
            const double Hz=FMath::Max(805.,Target53)/30.;
            RPM+=(Hz+.54*FMath::Sin(EngineClock*5.3)-RPM)*.00135;
            Swing=FMath::Fmod(Swing+RPM*UE_DOUBLE_TWO_PI/48000.,UE_DOUBLE_TWO_PI);
            EngineClock+=1./48000.;
            Pedal53+=(Power53-Pedal53)*.00074;
            Road53+=(FMath::Clamp(Speed/17.,0.,1.)-Road53)*.00028;
            Slip53+=(Rub53-Slip53)*.00065;
            Cab53+=((Close53?1.:0.)-Cab53)*.00046;
            Trumpet53+=((Beep53?1.:0.)-Trumpet53)*(Beep53?.0041:.00083);
            const double Block=.55*FMath::Sin(Swing)+.33*FMath::Sin(2.*Swing+.52)
                +(.145+.14*Pedal53)*FMath::Sin(3.*Swing+1.35)+.08*FMath::Sin(5.*Swing)+Body;
            const double Tarmac=(.019+.026*Road53)*Body+.011*Hiss;
            const double Scrub=.065*Hiss+.021*FMath::Sin(EngineClock*4290.+Body);
            const double Horn=.107*FMath::Sin(EngineClock*UE_DOUBLE_TWO_PI*405.)
                +.086*FMath::Sin(EngineClock*UE_DOUBLE_TWO_PI*491.)
                +.027*FMath::Sin(EngineClock*UE_DOUBLE_TWO_PI*810.);
            Out+=float(Motor*(.94-.31*Cab53)*((.037+.089*Pedal53+.027*Road53)*Block+
                Road53*(Tarmac+Slip53*Scrub))+Horn*Trumpet53*(1.-.32*Cab53));
            return Out;
        }
        Load+=(FMath::Clamp(double(Speed)/6.,0.,1.)-Load)*.00014;
        RPM+=(47.+Load*56.+FMath::Sin(EngineClock*4.)*.8-RPM)*.00027;
        Swing=FMath::Fmod(Swing+RPM*2.*UE_DOUBLE_PI/48000.,2.*UE_DOUBLE_PI);
        EngineClock+=1./48000.;
        const double Rumble=.65*FMath::Sin(Swing)+.29*FMath::Sin(2.*Swing)+.14*FMath::Sin(3.*Swing+1.)+Body;
        Out+=float(Motor*((.023+.05*Load)*Rumble+Load*(Body*.017+Hiss*(Brake?.029:.005))));
        return Out;
    }
};

void AVisitor::Sound37(bool Capture)
{
    if(AtmospherePCM.IsEmpty() || (!Capture&&!Ambience))return;
    if(!Mix37)Mix37=MakeShared<FMix37>();
    auto& Bus=*Mix37;
    const int32 Frames=Capture?1600:FMath::Max(0,4320-Ambience->GetAvailableAudioByteCount()/4);
    const float Step=GetCharacterMovement()->IsMovingOnGround()?GetVelocity().Size2D()*.01f:0.f;
    Bus.Events(Mode37,Clock37,Frames/48000.f*Step);
    const bool Moving=Mode37==3||Mode37==4||bDriving;
    const bool Vehicle53=Moving&&!Classic53&&(Mode37==3||Mode37==4);
    Bus.Target53=Vehicle53?FMath::Max(805.,RPM53):(Bus.Motor>.001&&!Moving?Bus.Target53:0.);
    Bus.Power53=Vehicle53?Gas53:0.;
    Bus.Close53=Vehicle53&&bFirstPerson&&!Rear53;
    Bus.Beep53=Vehicle53&&Horn53;
    Bus.Rub53=Vehicle53?FMath::SmoothStep(5.4,9.6,FMath::Sqrt(Side53*Side53+Force53*Force53)):0.;
    const double RiverDistance=FVector::Dist(GetActorLocation(),FVector(-20113.,42773.,-3030.));
    const double Flow=.13/(1.+FMath::Square(RiverDistance/2850.));
    const FVector RailAudio=Game?Game->RailMix48:FVector::ZeroVector;
    const FVector Ride=Game?Game->RailSound49:FVector::ZeroVector;
    if(Frames>0)Bus.RailEvents49(RailAudio,Ride);
    const double Environment=(Moving?(bFirstPerson?.24:.46):(bDrone?.32:.63))*
        (1.-.94*FMath::Max(Ride.X,RailAudio.X))*(1.-.78*Ride.X);
    TArray<int16> PCM;PCM.SetNumUninitialized(2*Frames);
    for(int32 I=0;I<Frames;++I)
    {
        const auto* Ambient=reinterpret_cast<int16*>(AtmospherePCM.GetData()+AudioCursor);
        AtmosphereGain+=float((Environment-AtmosphereGain)*.000085);
        const float Sound=Bus.Sample(Moving&&Mode37!=5?1.f:0.f,FMath::Abs(DriveSpeed)*.01f,Brake37);
        Bus.Wave+=(Bus.Hiss-Bus.Wave)*.31;Bus.Slow+=(Bus.Wave-Bus.Slow)*.026;
        const double Fall=Flow*(Bus.Wave*.89+Bus.Slow*.94+Bus.Hiss*.104)*(1.+.092*FMath::Sin(Bus.EngineClock*3.77));
        const double Train=Bus.Subway(RailAudio,Ride);
        for(int32 C=0;C<2;++C)
        {
            const double Mix=Sound+Fall*(C?.86:1.)+Train+(C?Bus.RailSide49:-Bus.RailSide49);
            PCM[2*I+C]=int16(FMath::Clamp(Ambient[C]*AtmosphereGain+Mix*32767.f*(C?.94f:1.f),-32766.f,32766.f));
        }
        AudioCursor=(AudioCursor+4)%AtmospherePCM.Num();
    }
    if(Capture)Bus.Film.Append(PCM);
    else if(Frames>0)Ambience->QueueAudio(reinterpret_cast<const uint8*>(PCM.GetData()),4*Frames);
}

void AVisitor::Save37()
{
    if(!Mix37)return;
    TArray<uint8> Bytes;
    Bytes.Append(reinterpret_cast<const uint8*>(Mix37->Film.GetData()),Mix37->Film.Num()*2);
    const FString Folder=(!RidePath49.IsEmpty()&&FParse::Param(FCommandLine::Get(),TEXT("Audio53")))?
        RidePath49:(Movie38.IsEmpty()?Proof37:Movie38);
    FFileHelper::SaveArrayToFile(Bytes,*(Folder/TEXT("drive.pcm")));
    UE_LOG(LogTemp,Display,TEXT("Drive37 stereo audio frames %d"),Mix37->Film.Num()/2);
}
