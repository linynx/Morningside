// Start from the pavement, pull out of the parking lane, then centre in
// the travel lane with key taps. Never write a chassis position or velocity.
if(T.Stage==1&&FParse::Param(FCommandLine::Get(),TEXT("Cruise53")))
{
    if(Bay53!=18||Age53>520)return Finish(TEXT("114th route timed out"));
    const auto Where53=TaxiPoint();
    auto Pressed53=[&](FKey K,bool State){if(PC->IsInputKeyDown(K)!=State)Key53(K,State);};
    if(Age53==24)Frame53(TEXT("ready"));
    if(Age53==29)Key53(EKeys::W,true);
    if(Age53>28&&T.Step==0)
    {
        const double V53=DriveSpeed*.01;
        const double Aim53=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Where53.X+16942.,477.+51.*V53)),-26.,26.);
        const double Error53=Aim53-FRotator::NormalizeAxis(Active37()->GetActorRotation().Yaw-90.)-
            FMath::RadiansToDegrees(WheelAngle)*(.055*V53+.05);
        Pressed53(EKeys::D,Error53>1.7);
        Pressed53(EKeys::A,Error53< -1.7);
        if(Age53%12==0)UE_LOG(LogTemp,Display,TEXT("Cruise53 east=%.2f north=%.2f bearing=%.2f speed=%.2f gear=%d"),
            Where53.Y,Where53.X,Active37()->GetActorRotation().Yaw,V53,Gear53);
        if(Age53==80)Frame53(TEXT("pull"));
        if(Gear53>=2&&!T.SawHold){T.SawHold=true;Frame53(TEXT("second"));}
        if(Gear53>=3&&!T.SawMotion){T.SawMotion=true;Frame53(TEXT("third"));}
        if(Where53.Y>25200.){
            Key53(EKeys::W,false);Key53(EKeys::SpaceBar,true);
            Pressed53(EKeys::A,false);Pressed53(EKeys::D,false);
            T.Step=1;T.Wait=F;
        }
        if(Age53>105&&V53<.02)return Finish(TEXT("eastbound obstruction"));
    }
    if(T.Step==1){
        if(F-T.Wait==10)Frame53(TEXT("braking"));
        if(DriveSpeed==0.f){
            if(!T.SawHold||T.Peak<1100.||Where53.Y>27700.)return Finish(TEXT("gearshift or stop distance"));
            T.Step=2;T.LastX=Where53.Y;T.Wait=F;
            Key53(EKeys::SpaceBar,false);
        }
    }else if(T.Step==2){
        if(F-T.Wait==12){Key53(EKeys::S,true);Key53(EKeys::C,true);}
        if(DriveSpeed< -100.&&Gear53==-1&&!T.Closed){Frame53(TEXT("reverse"));T.Closed=true;}
        if(T.LastX-Where53.Y>232.){
            Key53(EKeys::S,false);Key53(EKeys::SpaceBar,true);
            Key53(EKeys::C,false);T.Step=3;
        }
    }else if(T.Step==3&&DriveSpeed==0.f){
        if(!T.Closed||T.LastX-Where53.Y>450.)return Finish(TEXT("reverse gear"));
        Key53(EKeys::SpaceBar,false);
        UE_LOG(LogTemp,Display,TEXT("Cruise53 braking=%.2fm reverse=%.2fm third=%d"),
               (T.LastX-25200.)*.01,(T.LastX-Where53.Y)*.01,int(T.SawMotion));
        T.Step=4;T.Wait=F;
    }else if(T.Step==4){
        if(F-T.Wait==15)Frame53(TEXT("halt"));
        if(F-T.Wait==23)Key53(EKeys::T,true);
        if(F-T.Wait==25)Key53(EKeys::T,false);
        if(F-T.Wait>40)return Finish(TEXT("street dismount"));
    }
    ReadControls(PC,Dt);
    T.Peak=FMath::Max(T.Peak,double(DriveSpeed));
    T.Worst=FMath::Max(T.Worst,FMath::Abs(Side53));
    if(Mode37==5){T.Stage=2;T.Since=F;T.Step=0;}
    return;
}
