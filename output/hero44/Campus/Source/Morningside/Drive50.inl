// Use the cab, normal input and vehicle controller to cross W 110 and W 111.
// The initial pose is the only fixed position. Verify both raster seams with
// the full fifteen-point wheel/body probe, even if a frame skips a cell.
if(FParse::Param(FCommandLine::Get(),TEXT("Drive50")))
{
    const bool Up=FParse::Param(FCommandLine::Get(),TEXT("Uptown50"));
    const double Dir50=Up?1.:-1.,Yaw50=Up?0.:180.,Lane50=Up?-13560.:-14710.;
    const double Start50=Up?-51820.:-36500.,Goal50=Up?-36500.:-51820.;
    auto Key50=[&](FKey K,bool Down){
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
            Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    if(F==0)
    {
        if(Cars.Num()==0||bDriving||bDrone)return Finish(TEXT("cab start"));
        for(double Test50=-51820.;Test50<=-36500.;Test50+=10.)
            if(!Game->District.Room(FVector(Test50,Lane50,0),Yaw50))return Finish(TEXT("road clearance"));
        Cars[0]->SetActorTransform(Game->District.Pose(FVector(Start50,Lane50,0),Yaw50));
        M->StopMovementImmediately();
        SetActorLocation(TaxiPoint()+FVector(0,0,112.),false,nullptr,ETeleportType::TeleportPhysics);
        ToggleTaxi();
        T.Previous50=TaxiPoint();
        Key50(EKeys::W,true);
        return;
    }
    if(!bDriving||F>540)return Finish(TEXT("cab drive"));
    ReadControls(PC,Dt);
    const auto Here50=TaxiPoint();
    const double Move50=(Here50.X-T.Previous50.X)*Dir50;
    if(Move50<-.01||Move50>63.||FMath::Abs(Here50.Y-Lane50)>5.||
       !TrafficClear(0,Here50,Yaw50)||!Game->District.Room(Here50,Yaw50))
        return Finish(TEXT("cab path"));
    T.Previous50=Here50;
    T.Peak=FMath::Max(T.Peak,double(DriveSpeed)*.036);
    if(!T.Step&&Here50.X*Dir50>=(Up?-51160.:46600.))
    {
        Capture(TEXT("approach"));
        T.Step=1;
    }
    if(T.Step==1&&Here50.X*Dir50>=(Up?-49360.:48500.))
    {
        Capture(TEXT("junction"));
        T.Step=2;
    }
    if(T.Step==2&&(Here50.X-Goal50)*Dir50>=0.)
    {
        Key50(EKeys::W,false);
        Key50(EKeys::SpaceBar,true);
        T.Step=3;
    }
    if(T.Step==3&&DriveSpeed==0.)
    {
        Key50(EKeys::SpaceBar,false);
        UE_LOG(LogTemp,Display,TEXT("Drive50 PASS up=%d travel=%.2fm max=%.1fkmh n=%.1f brake=1"),int(Up),
            (Here50.X-Start50)*Dir50*.01,T.Peak,Here50.X);
        T.Done=true;FPlatformMisc::RequestExit(false);
    }
    return;
}
