if(FParse::Param(FCommandLine::Get(),TEXT("Rest50")))
{
    const int Count=Game->MallSeats50.Num();
    if(Count!=26)return Finish(TEXT("mall seats missing"));
    if(T.Stage>=Count)
    {
        UE_LOG(LogTemp,Display,TEXT("Rest50 PASS benches=%d boarded=%d maxDepartureCm=%.2f"),
            Count,T.MotorFrames,T.Worst);
        T.Done=true;FPlatformMisc::RequestExit(false);
        return;
    }
    auto Key=[&](FKey K,bool Down)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
            Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    const auto& C=Game->MallSeats50[T.Stage];
    const double Facing=C.W>0.?0.:180.;
    if(T.Step==0)
    {
        M->StopMovementImmediately();
        const FVector Approach(C.X+C.W*148.,C.Y,C.Z+48.);
        SetActorLocationAndRotation(Approach,FRotator(0,Facing+180.,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-12,Facing+148.,0));
        T.Step=1;T.Since=F;
        return;
    }
    ReadControls(PC,Dt);
    if(Age>165)return Finish(TEXT("bench timeout"));
    if(T.Step==1&&Age>=12)
    {
        if(ClosestSeat47()!=Game->FieldSeats47.Num()+T.Stage)return Finish(TEXT("approach"));
        Key(EKeys::E,true);T.Step=2;T.Since=F;
    }
    else if(T.Step==2)
    {
        if(Age==2)Key(EKeys::E,false);
        if(SitStage47==4)
        {
            T.Step=3;T.Since=F;
            ++T.MotorFrames;
            PC->SetControlRotation(FRotator(-12,Facing+114.,0));
        }
    }
    else if(T.Step==3)
    {
        if(!M->IsMovingOnGround()||SitStage47!=4)return Finish(TEXT("stable seated pose"));
        if(Age==9)
        {
            const FVector Pelvis=HeroBody42->GetSocketLocation(TEXT("pelvis"));
            if(FMath::Abs(Pelvis.X-C.X)>32.||FMath::Abs(Pelvis.Y-C.Y)>19.||
               Pelvis.Z<C.Z||Pelvis.Z-C.Z>24.)return Finish(TEXT("seated contact"));
            UE_LOG(LogTemp,Display,TEXT("Rest50 id=%d hip=%s above=%.1f"),T.Stage,*Pelvis.ToCompactString(),Pelvis.Z-C.Z);
            if(T.Stage==0)Capture(TEXT("restSouth"));
            if(T.Stage==2)Capture(TEXT("restNorth"));
            if(T.Stage==5)Capture(TEXT("rest111"));
            if(T.Stage==24)Capture(TEXT("rest116"));
        }
        if(Age==16)
        {
            Key(EKeys::E,true);
            T.Step=4;T.Since=F;
        }
    }
    else if(T.Step==4)
    {
        if(Age==2)Key(EKeys::E,false);
        if(!SitStage47)
        {
            const double Off=FVector::Dist2D(GetActorLocation(),FVector(C.X+76.*C.W,C.Y,C.Z));
            if(Off>4.||!M->IsMovingOnGround())return Finish(TEXT("stand"));
            T.Worst=FMath::Max(T.Worst,Off);
            ++T.Stage;T.Step=0;T.Since=F;
        }
    }
    return;
}
