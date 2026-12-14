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
    if(!Proof37.IsEmpty()||!Movie38.IsEmpty())return;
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
    double Axle=0.,Rail=0.,Resonance=0.;
    double Subway(const FVector& Target)
    {
        if(Target.X==0.&&Tube.X<.0001)return 0.;
        Tube+=(Target-Tube)*.00019;
        const double Step=UE_DOUBLE_TWO_PI/48000.;
        const double Motion=FMath::Min(1.,Tube.Y);
        Axle=FMath::Fmod(Axle+Step*(.48+Motion*3.1),UE_DOUBLE_TWO_PI);
        Rail=FMath::Fmod(Rail+Step*(49.+Motion*44.),UE_DOUBLE_TWO_PI);
        Resonance=FMath::Fmod(Resonance+Step*(737.+Tube.Z*102.+1.9*FMath::Sin(Axle)),UE_DOUBLE_TWO_PI);
        const double Joint=.48+.52*FMath::Pow(FMath::Max(0.,FMath::Cos(Axle*2.)),10.);
        const double Hum=.003*FMath::Sin(EngineClock*120.*UE_DOUBLE_PI)+.027*Body+.0017*Hiss;
        const double Wheels=Joint*(.33*Body+.048*Hiss)+.022*FMath::Sin(Rail)+.014*FMath::Sin(2.*Rail+.2);
        const double BrakeAir=.038*Hiss+.013*FMath::Sin(Resonance)+.004*FMath::Sin(1.993*Resonance);
        return Tube.X*Hum+Tube.Y*Wheels+Tube.Z*BrakeAir;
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
    const double RiverDistance=FVector::Dist(GetActorLocation(),FVector(-20113.,42773.,-3030.));
    const double Flow=.13/(1.+FMath::Square(RiverDistance/2850.));
    const FVector RailAudio=Game?Game->RailMix48:FVector::ZeroVector;
    const double Environment=(Moving?(bFirstPerson?.24:.46):(bDrone?.32:.63))*(1.-.94*RailAudio.X);
    TArray<int16> PCM;PCM.SetNumUninitialized(2*Frames);
    for(int32 I=0;I<Frames;++I)
    {
        const auto* Ambient=reinterpret_cast<int16*>(AtmospherePCM.GetData()+AudioCursor);
        AtmosphereGain+=float((Environment-AtmosphereGain)*.000085);
        const float Sound=Bus.Sample(Moving&&Mode37!=5?1.f:0.f,FMath::Abs(DriveSpeed)*.01f,Brake37);
        Bus.Wave+=(Bus.Hiss-Bus.Wave)*.31;Bus.Slow+=(Bus.Wave-Bus.Slow)*.026;
        const double Fall=Flow*(Bus.Wave*.89+Bus.Slow*.94+Bus.Hiss*.104)*(1.+.092*FMath::Sin(Bus.EngineClock*3.77))
            +Bus.Subway(RailAudio);
        for(int32 C=0;C<2;++C)PCM[2*I+C]=int16(FMath::Clamp(Ambient[C]*AtmosphereGain+(Sound+Fall*(C?.86:1.))*32767.f*(C?.94f:1.f),-32766.f,32766.f));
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
    FFileHelper::SaveArrayToFile(Bytes,*((Movie38.IsEmpty()?Proof37:Movie38)/TEXT("drive.pcm")));
    UE_LOG(LogTemp,Display,TEXT("Drive37 stereo audio frames %d"),Mix37->Film.Num()/2);
}
