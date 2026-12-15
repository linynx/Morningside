// Route driven by simulated player key events through ReadControls. The only
// initial placement is the same roadside arrival as the player hotkey.
if(FParse::Param(FCommandLine::Get(),TEXT("Wheel53")))
{
    const bool Audio53=FParse::Param(FCommandLine::Get(),TEXT("Audio53"));
    if(Audio53)Sound37(true);
    int32 Bay53=6;
    FParse::Value(FCommandLine::Get(),TEXT("Bay53="),Bay53);
    auto Key53=[&](FKey K,bool Down){
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
            Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    auto Frame53=[&](const TCHAR* Label){
        const auto* Lens=PC->PlayerCameraManager.Get();
        const auto Eye=Lens->GetCameraLocation();
        const auto* Unit=Active37();
        const auto Local=Unit?Unit->GetActorTransform().InverseTransformPosition(Eye):Eye-GetActorLocation();
        const auto Head=Unit?Unit->GetActorTransform().InverseTransformPosition(Head37):Local;
        const auto Aim=Lens->GetCameraRotation();
        UE_LOG(LogTemp,Display,TEXT("Wheel53 frame=%s t=%d mode=%d first=%d local=%s head=%s rot=%.2f,%.2f lens=%.2f v=%.3f yaw=%.2f gear=%d rpm=%.1f trip=%.2f a=%.3f lat=%.3f door=%.2f hidden=%d"),
            Label,F,Mode37,int(bFirstPerson),*Local.ToCompactString(),*Head.ToCompactString(),Aim.Yaw,Aim.Pitch,Lens->GetFOVAngle(),
            DriveSpeed,GetActorRotation().Yaw,Gear53,RPM53,Trip53,Force53,Side53,Door37,int(Hero42->IsHidden()));
        UE_LOG(LogTemp,Display,TEXT("Align53 %s actor=%s delta=%s pelvis=%s bounds=%s visible=%d rendered=%d"),
            Label,*GetActorLocation().ToCompactString(),*(Hero42->GetActorLocation()-GetActorLocation()).ToCompactString(),
            *(HeroBody42->GetSocketLocation(TEXT("pelvis"))-GetActorLocation()).ToCompactString(),
            *(HeroBody42->Bounds.Origin-GetActorLocation()).ToCompactString(),int(HeroBody42->IsVisible()),int(HeroBody42->WasRecentlyRendered(.22f)));
        Capture(Label);
    };
    if(F==0){
        if(Bay53==18){
            Begin53();
        }else Start37(Bay53);
        return;
    }
    if(F>920)return Finish(TEXT("Wheel53 timeout"));
    if(T.Stage==0)
    {
        if(F==18)Frame53(TEXT("kerb"));
        if(F==23)Key53(EKeys::T,true);
        if(F==25)Key53(EKeys::T,false);
        ReadControls(PC,Dt);
        if(Mode37==2)
        {
            if(T.Step==0&&Clock37>.87){Frame53(TEXT("latch"));T.Step++;}
            if(T.Step==1&&Clock37>2.2){Frame53(TEXT("seat"));T.Step++;}
            if(T.Step==2&&Clock37>3.5){Frame53(TEXT("close"));T.Step++;}
        }
        if(Mode37==3){
            if(Borrowed36!=FirstCar36+Bay53||T.Step!=3||Entries37!=1||MaxDoor37<45.)return Finish(TEXT("wrong vehicle"));
            T.Stage=1;T.Since=F;T.Step=0;T.Previous50=TaxiPoint();
        }else if(F>400||(F>28&&Mode37==0))return Finish(TEXT("approach"));
        return;
    }
    const int Age53=F-T.Since;
    // Contact regression for the parked queue on 113th. Keep the throttle
    // down after impact, check for drift, then back away under player input.
    if(T.Stage==1&&FParse::Param(FCommandLine::Get(),TEXT("Contact53"))){
        if(Age53>265||Mode37!=3)return Finish(TEXT("contact timeout"));
        if(Age53==33)Key53(EKeys::W,true);
        if(Age53==72)Frame53(TEXT("approach"));
        ReadControls(PC,Dt);
        T.Peak=FMath::Max(T.Peak,double(DriveSpeed));
        const double Dist53=FVector::Dist2D(T.Previous50,TaxiPoint());
        if(!T.Step&&T.Peak>470.&&DriveSpeed==0.f){
            if(Dist53<650.||Dist53>1020.)return Finish(TEXT("missed queued car"));
            T.Step=1;T.Wait=F;T.LastX=Dist53;
        }else if(T.Step==1){
            T.Worst=FMath::Max(T.Worst,FMath::Abs(Dist53-T.LastX));
            if(T.Worst>1.||FMath::Abs(DriveSpeed)>1.)return Finish(TEXT("bumper drift"));
            if(F-T.Wait==12)Frame53(TEXT("contact"));
            if(F-T.Wait==41){
                Key53(EKeys::W,false);Key53(EKeys::S,true);T.Step=2;
            }
        }else if(T.Step==2&&T.LastX-Dist53>190.&&Gear53<0){
            Frame53(TEXT("recover"));
            Key53(EKeys::S,false);Key53(EKeys::SpaceBar,true);T.Step=3;
        }else if(T.Step==3&&DriveSpeed==0.f){
            if(T.LastX-Dist53>370.)return Finish(TEXT("retreat drift"));
            UE_LOG(LogTemp,Display,TEXT("Contact53 PASS travel=%.3fm speed=%.2f drift=%.3fcm retreat=%.3fm"),
                T.LastX*.01,T.Peak*.01,T.Worst,(T.LastX-Dist53)*.01);
            T.Done=true;FPlatformMisc::RequestExit(false);
        }
        return;
    }
#include "Cruise53.inl"
    if(T.Stage==1){
        // On 114th the kerb rises just east of the parked blue car.
        // Aim out into the street to leave room for the open driver door.
        const bool Kerb53=Bay53==18;
        const int KeyTime53=Kerb53&&Age53>=255?FMath::Max(254,Age53-9):Age53;
        switch(KeyTime53){
            case 12:Key53(EKeys::F,true);break;
            case 23:Key53(EKeys::F,false);break;
            case 43:Frame53(TEXT("chase"));break;
            case 46:case 172:case 215:Key53(EKeys::V,true);break;
            case 48:case 174:case 217:Key53(EKeys::V,false);break;
            case 65:Frame53(TEXT("cockpit"));break;
            case 69:Key53(EKeys::Q,true);break;
            case 87:Frame53(TEXT("shoulder"));break;
            case 90:Key53(EKeys::Q,false);Key53(EKeys::E,true);break;
            case 110:Frame53(TEXT("mirror"));break;
            case 112:Key53(EKeys::E,false);Key53(EKeys::I,true);break;
            case 132:Frame53(TEXT("console"));break;
            case 134:Key53(EKeys::I,false);break;
            case 156:Frame53(TEXT("forward"));break;
            case 177:Key53(EKeys::C,true);break;
            case 198:Frame53(TEXT("rear"));break;
            case 200:Key53(EKeys::C,false);break;
            case 226:Key53(EKeys::W,true);Key53(Bay53==18?EKeys::D:EKeys::A,true);break;
            case 237:if(!Kerb53)Key53(EKeys::A,false);break;
            case 244:if(Kerb53)Key53(EKeys::D,false);break;
            case 240:Frame53(TEXT("turn"));break;
            case 246:if(!Kerb53)Key53(EKeys::D,true);break;
            case 250:Frame53(TEXT("throttle"));break;
            case 253:if(!Kerb53)Key53(EKeys::D,false);break;
            case 255:Key53(EKeys::W,false);Key53(EKeys::SpaceBar,true);break;
            case 260:Frame53(TEXT("brake"));break;
            case 274:Key53(EKeys::SpaceBar,false);Key53(EKeys::V,true);break;
            case 276:Key53(EKeys::V,false);break;
            case 290:Frame53(TEXT("parked"));break;
            case 296:Key53(EKeys::T,true);break;
            case 298:Key53(EKeys::T,false);break;
        }
        ReadControls(PC,Dt);
        if(Mode37==3||Mode37==4){
            T.Peak=FMath::Max(T.Peak,double(DriveSpeed));
            T.Worst=FMath::Max(T.Worst,FMath::Abs(Side53));
            if(KeyTime53>304)return Finish(TEXT("exit blocked"));
            if(KeyTime53==290&&(T.Peak<245.||FMath::Abs(DriveSpeed)>1.||FVector::Dist(T.Previous50,TaxiPoint())<146.))return Finish(TEXT("drive did not advance"));
        }
        else if(Mode37==5){T.Stage=2;T.Since=F;}
        else return Finish(TEXT("unexpected dismount"));
        return;
    }
    if(T.Stage==2)
    {
        if(Mode37==5&&T.Step==0&&Clock37>1.74){Frame53(TEXT("release"));T.Step++;}
        if(Mode37==5&&T.Step==1&&Clock37>3.46){Frame53(TEXT("landing"));T.Step++;}
        if(Mode37==0&&Exits37==1&&M->IsMovingOnGround()){
            T.Stage=3;T.Since=F;T.Previous50=GetActorLocation();
        }
        if(Age53>190)return Finish(TEXT("did not land"));
        return;
    }
    if(Age53==5)Key53(EKeys::W,true);
    if(Age53==30)Key53(EKeys::W,false);
    ReadControls(PC,Dt);
    if(Age53==22)Frame53(TEXT("resume"));
    if(Age53==41){
        const double Walk53=FVector::Dist2D(T.Previous50,GetActorLocation());
        if(!GetActorEnableCollision()||!M->IsMovingOnGround()||Walk53<30.||!Hero42||T.Step!=2)
            return Finish(TEXT("post drive walk"));
        const FVector Delta53=Hero42->GetActorLocation()-GetActorLocation();
        if(!Classic53&&(Delta53.Size2D()>1.||FMath::Abs(Delta53.Z+87.35)>2.||Hero42->IsHidden()||
            FVector::Dist(HeroBody42->GetSocketLocation(TEXT("pelvis")),GetActorLocation())>32.||
            !HeroBody42->IsVisible()||!HeroBody42->WasRecentlyRendered(.25f)))
            return Finish(TEXT("driver not visible after exit"));
        UE_LOG(LogTemp,Display,TEXT("Wheel53 PASS bay=%d entered=%d exited=%d speed=%.2f side=%.2f walk=%.2f enabled=1 classic=%d"),
            Bay53,Entries37,Exits37,T.Peak,T.Worst,Walk53,int(Classic53));
        if(Audio53)Save37();
        T.Done=true;FPlatformMisc::RequestExit(false);
    }
    return;
}
