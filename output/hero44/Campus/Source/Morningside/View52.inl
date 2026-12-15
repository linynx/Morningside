// All the comparison views share a district datum and fixed lens, including
// the earlier build. Use fixed world Z, sampled from the corrected grid,
// so changing the grade does not move the camera in the earlier shot.
if(FParse::Param(FCommandLine::Get(),TEXT("Views52")))
{
    struct FFrame52 { const TCHAR* Name; FVector From,Aim; float Lens,Hour; };
    static const FFrame52 Frames[]={
        {TEXT("avenue"),{-15580,12220,-120.6},{-18900,16000,1200},70,14.67f},
        {TEXT("sign"),{-17220,14280,-152.2},{-16000,15200,200},70,14.67f},
        {TEXT("cross"),{-17560,12400,-140.8},{-17000,15900,410},71,14.67f},
        {TEXT("bridge"),{-16940,14300,-147.2},{-16900,17000,620},72,14.67f},
        {TEXT("walk"),{-17560,15160,-138},{-17600,18000,80},76,14.67f},
        {TEXT("glass"),{-17410,18690,16.85},{-15900,18000,348},78,14.67f},
        {TEXT("entrance"),{-16830,17270,-51.2},{-15960,17620,-18},73,14.67f},
        {TEXT("east"),{-16280,22480,133},{-17700,19400,820},75,14.67f},
        {TEXT("side"),{-17535,22860,127.55},{-17588,20800,45},75,14.67f},
        {TEXT("amsterdam"),{-19400,12100,-161},{-20100,15200,851},76,14.67f},
        {TEXT("west"),{-22500,14500,-161},{-19900,14600,30},81,14.67f},
        {TEXT("court"),{-16640,23810,99.55},{-18400,23500,1050},82,14.67f},
        {TEXT("tower"),{-14500,13000,2263.5},{-19900,20500,1950},76,14.67f},
        {TEXT("roofs"),{-7900,25000,11200},{-17100,18900,1470},65,14.67f},
        {TEXT("end"),{-17580,26000,37.8},{-17500,23100,173},65,14.67f},
        {TEXT("dusk"),{-16610,14920,-135.3},{-17100,18100,420},75,18.43f},
        {TEXT("night"),{-17120,18460,0},{-15900,17600,83},75,21.3f},
        {TEXT("portal"),{-16350,17420,-40.65},{-15960,17610,-14},80,14.67f},
        {TEXT("clark"),{-16878,16150,-86.39},{-17760,16800,4},75,14.67f},
        {TEXT("westwing"),{-14270,12260,-82.5},{-14500,15100,821},76,14.67f},
        {TEXT("gap"),{-17230,19500,37.65},{-16400,16800,327},71,14.67f},
    };
    const int Period=30,I=F/Period;
    if(I>=int(UE_ARRAY_COUNT(Frames)))
    {
        UE_LOG(LogTemp,Display,TEXT("Views52 completed=%d"),I);
        T.Done=true;FPlatformMisc::RequestExit(false);return;
    }
    const auto& V=Frames[I];
    CineEye38=V.From;
    CineLook38=(V.Aim-CineEye38).Rotation();CineLens38=V.Lens;
    Game->Hour39=V.Hour;
    if(F%Period==27)
    {
        UE_LOG(LogTemp,Display,TEXT("View52 shot=%s eye=%s aim=%s lens=%.1f hour=%.2f"),
            V.Name,*CineEye38.ToString(),*V.Aim.ToString(),V.Lens,V.Hour);
        Capture(V.Name);
    }
    return;
}
