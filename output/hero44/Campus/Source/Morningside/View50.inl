// Called from AVisitor::Prove49. World units, lens in degrees. Each view
// uses the same sun, collision, material and traffic clock as the normal game.
if(FParse::Param(FCommandLine::Get(),TEXT("Avenue50")))
{
    struct FLook50{const TCHAR* Label;FVector Eye,Goal;float Width;};
    static const FLook50 Shots[]={
        {TEXT("westside"),{-48812,-14497,-557},{-46210,-11874,-374},71},
        {TEXT("parkway"),{-49707,-12583,-567},{-47680,-15324,-481},74},
        {TEXT("gate"),{-46248,-12328,-571},{-47635,-12526,-645},70},
        {TEXT("market"),{-48006,-12281,-564},{-46269,-11840,-556},83},
        {TEXT("hmart"),{-50082,-12122,-576},{-51820,-11954,-530},77},
        {TEXT("south"),{-48650,-14100,-570},{-50918,-11918,-423},68},
        {TEXT("median"),{-48456,-14063,-589},{-46336,-14104,-543},76},
        {TEXT("corner"),{-47304,-16142,-570},{-49581,-15623,-433},73},
        {TEXT("shelter"),{-51601,-16116,-613},{-53122,-15820,-608},72},
        {TEXT("bay"),{-50109,-16378,-586},{-48822,-11802,-312},74},
        {TEXT("cross"),{-48780,-12970,-593},{-48234,-12425,-454},65},
        {TEXT("bus"),{-47236,-12147,-579},{-45305,-12695,-539},69},
        {TEXT("street"),{-47791,-12517,-571},{-48939,-15590,-515},69},
        {TEXT("aerial"),{-54200,-17600,4460},{-48431,-13693,376},65},
        {TEXT("top"),{-49060,-14142,5700},{-49061,-14142,-720},66},
        {TEXT("mall"),{-43918,-15315,-388},{-46160,-14486,-337},73},
        {TEXT("north"),{-49668,-15052,-601},{-47522,-14143,-525},70},
        {TEXT("cathedral"),{-46248,-12310,-572},{-47268,-12485,-645},68},
        {TEXT("campus"),{1140,-12244,146},{2020,-12364,79},68},
        {TEXT("college"),{-2233,-12869,97},{397,-14872,181},74},
        {TEXT("dusk"),{-48481,-15230,-538},{-45980,-11830,-232},69},
        {TEXT("night"),{-49707,-12583,-567},{-47680,-15324,-481},74},
        {TEXT("neon"),{-48614,-13343,-574},{-46403,-11856,-307},67},
    };
    const int Period=36;
    const int I=F/Period;
    if(I>=int(UE_ARRAY_COUNT(Shots)))
    {
        UE_LOG(LogTemp,Display,TEXT("Avenue50 views=%d"),I);
        T.Done=true;FPlatformMisc::RequestExit(false);return;
    }
    const auto& V=Shots[I];
    CineEye38=V.Eye;
    CineLook38=(V.Goal-V.Eye).Rotation();
    CineLens38=V.Width;
    if(F%Period==0)Game->Hour39=I>=21?21.5:I==20?18.68:14.67;
    if(F%Period==32)Capture(V.Label);
    return;
}
