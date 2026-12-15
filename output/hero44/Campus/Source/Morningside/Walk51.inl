// Both trips begin outside the real east entrance. Let the character
// movement component handle collisions, stair stepping and the final stop.
// No teleports after spawn. The light clocks are read, never advanced.
if(FParse::Param(FCommandLine::Get(),TEXT("Walk51")))
{
    struct FLeg51{double N,E;int Light;const TCHAR* Label;};
    const bool Shops=FParse::Param(FCommandLine::Get(),TEXT("Shops51"));
    static const FLeg51 HallTrip[]={
        {936,-12229,0,TEXT("station")},
        {936,-16164,116,TEXT("quad")},
        {2403,-16166,0,TEXT("reid")},
        {6350,-16166,0,TEXT("tower")},
        {10300,-16166,0,TEXT("iron")},
        {10300,-17080,0,TEXT("court")},
        {10300,-17840,0,TEXT("foot")},
        {10300,-18343,0,TEXT("landing")},
        {10300,-17246,0,TEXT("leave")},
        {10300,-15950,0,TEXT("barnard")},
        {10264,-12212,117,TEXT("earl")},
        {10256,-11590,0,TEXT("stair")},
        {10256,-10940,0,TEXT("half")},
        {10256,-10206,0,TEXT("upper")},
    };
    static const FLeg51 BookTrip[]={
        {800,-12160,0,TEXT("lamp")},
        {-310,-12160,0,TEXT("main")},
        {-2890,-12154,0,TEXT("stop")},
        {-6220,-12154,0,TEXT("exit")},
        {-8860,-12148,0,TEXT("gates")},
        {-9752,-12148,0,TEXT("doors")},
        {-9752,-11959,0,TEXT("bookstore")},
        {-9752,-12148,0,TEXT("back")},
        {-8954,-12148,0,TEXT("lerner")},
        {-8954,-11462,0,TEXT("enter")},
        {-8954,-9360,0,TEXT("walk")},
    };
    const int Count=Shops?int(UE_ARRAY_COUNT(BookTrip)):int(UE_ARRAY_COUNT(HallTrip));
    const auto* Plan=Shops?BookTrip:HallTrip;
    const auto Feet51=GetActorLocation()-FVector(0,0,89.);
    if(T.Stage>=Count)
    {
        if(Age<10)return;
        if(!M->IsMovingOnGround()||(!Shops&&Feet51.Z<555.))return Finish(TEXT("upper level"));
        UE_LOG(LogTemp,Display,TEXT("Walk51 PASS shops=%d legs=%d distance=%.2fm maxStep=%.2fcm air=%d end=%.1f"),
            int(Shops),Count,T.Peak*.01,T.Worst,T.Air,Feet51.Z);
        T.Done=true;FPlatformMisc::RequestExit(false);return;
    }
    if(F>0)
    {
        const double Step51=FVector::Dist2D(Feet51,T.Previous50);
        T.Peak+=Step51;T.Worst=FMath::Max(T.Worst,FMath::Abs(Feet51.Z-T.Previous50.Z));
        if(!M->IsMovingOnGround())++T.Air;
        if(Step51>22.||T.Worst>34.||Feet51.Z< -370.)return Finish(TEXT("grade discontinuity"));
    }
    T.Previous50=Feet51;
    const auto& Leg=Plan[T.Stage];
    const double Time51=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
    const FVector Goal(Leg.N,Leg.E,Feet51.Z);
    const double Dist=FVector::Dist2D(Feet51,Goal);
    if(!T.Step)
    {
        M->StopMovementImmediately();
        PC->SetControlRotation(FRotator(-6.,(Goal-Feet51).Rotation().Yaw,0));
        if(Age<15)return;
        if(Age>1900)return Finish(TEXT("no walk interval"));
        if(Leg.Light&&(Time51<32.05||Time51>35.))return;
        T.Step=1;T.Since=F;T.LastX=Dist;T.Wait=0;
        UE_LOG(LogTemp,Display,TEXT("Walk51 begin=%d signal=%d phase=%.2f pos=%s"),T.Stage,Leg.Light,Time51,*Feet51.ToCompactString());
    }
    if(T.LastX-Dist>2.){T.Wait=0;T.LastX=Dist;}
    if(++T.Wait>51)
    {
        UE_LOG(LogTemp,Display,TEXT("Walk51 blocked %s at %s left=%.1f"),Leg.Label,*Feet51.ToCompactString(),Dist);
        Capture(TEXT("blocked"));
        if(T.Wait>55)return Finish(TEXT("blocked"));
        return;
    }
    if(Leg.Light&&Age==240)Capture(Leg.Light==116?TEXT("northmall"):TEXT("crossing"));
    if(Walk(Goal-Line49::World(),Leg.Light?212.:245.))
    {
        if(Leg.Light&&(Time51<32.||Time51>=56.))return Finish(TEXT("late crossing"));
        if(!Shops&&T.Stage==7&&Feet51.Z<218.)return Finish(TEXT("portico landing"));
        UE_LOG(LogTemp,Display,TEXT("Walk51 reached=%s phase=%.2f at=%s"),Leg.Label,Time51,*Feet51.ToCompactString());
        Capture(Leg.Label);T.Step=0;T.Since=F;++T.Stage;
    }
    if(F>7900)return Finish(TEXT("walk deadline"));
    return;
}
