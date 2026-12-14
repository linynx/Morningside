// Automated loop using the normal player movement component. No mid-route
// repositioning or collision overrides. X north and Y east (world cm).
if(FParse::Param(FCommandLine::Get(),TEXT("Walk50")))
{
    struct FWay50{double N,E;int Gate;const TCHAR* Shot;};
    static const FWay50 Points[]={
        {-46718,-12191,-1,TEXT("produce")},
        {-47890,-12207,-1,TEXT("northeast")},
        {-50222,-12207,0,TEXT("southeast")},
        {-50171,-14160,1,TEXT("island")},
        {-50171,-16045,-1,TEXT("southwest")},
        {-47855,-16045,0,TEXT("northwest")},
        {-46948,-16045,-1,TEXT("downtown")},
        {-47920,-16045,-1,TEXT("barnes")},
        {-47920,-12209,1,TEXT("across")},
        {-46656,-12209,-1,TEXT("return")},
    };
    if(T.Stage>=int(UE_ARRAY_COUNT(Points)))
    {
        if(Age<6)return;
        UE_LOG(LogTemp,Display,TEXT("Crossing50 PASS corners=%d walked=%.2fm maxStep=%.2fcm air=%d"),T.Stage,T.Peak*.01,T.Worst,T.Air);
        T.Done=true;FPlatformMisc::RequestExit(false);
        return;
    }
    const FVector Feet=GetActorLocation()-FVector(0,0,89.);
    const auto& Node=Points[T.Stage];
    const FVector Target(Node.N,Node.E,Game->District.Height(Node.N,Node.E));
    const double Phase50=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
    if(F>0)
    {
        const double Step=FVector::Dist2D(Feet,T.Previous50);
        T.Peak+=Step;
        T.Worst=FMath::Max(T.Worst,FMath::Abs(Feet.Z-T.Previous50.Z));
        if(!M->IsMovingOnGround())++T.Air;
        if(Step>20.||T.Worst>22.||Feet.Z<Game->District.Height(Feet.X,Feet.Y)-22.)return Finish(TEXT("street grade"));
    }
    T.Previous50=Feet;
    if(F>6600||Age>1960)return Finish(TEXT("street loop"));
    if(!T.Step)
    {
        M->StopMovementImmediately();
        PC->SetControlRotation(FRotator(-7.,(Target-Feet).Rotation().Yaw,0.));
        if(Age<17)return;
        if(Age==18&&Node.Gate>=0)Capture(Node.Gate?TEXT("watch"):TEXT("wait"));
        const bool Green=Node.Gate==0?Phase50<10.:Phase50>32.&&Phase50<37.;
        if(Node.Gate>=0&&!Green)return;
        UE_LOG(LogTemp,Display,TEXT("Crossing50 start=%d signal=%d phase=%.2f world=%s"),T.Stage,Node.Gate,Phase50,*Feet.ToCompactString());
        ++T.Step;T.Since=F;
    }
    if(Age>695&&T.Since!=F)return Finish(TEXT("street obstacle"));
    if(T.Stage==3&&Age==49)Capture(TEXT("headingwest"));
    if(T.Stage==8&&Age==83)Capture(TEXT("eastbound"));
    if(Walk(Target-Line49::World(),196.))
    {
        Capture(Node.Shot);
        T.Step=0;
        ++T.Stage;T.Since=F;
    }
    return;
}
