// Start at the regular map destination. Walk the actual sidewalks and
// crossings. Use the same door sweep, approach, driver and exit as T.
if(FParse::Param(FCommandLine::Get(),TEXT("Walk52")))
{
    const bool Motor=FParse::Param(FCommandLine::Get(),TEXT("Car52"));
    const FVector Feet=GetActorLocation()-FVector(0,0,89.);
    const double Seconds52=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
    struct FLeg52 {double N,E;int Direction;const TCHAR* Title;};
    static const FLeg52 OnFoot[]={
        {-16110,14555,0,TEXT("corner")},
        {-16110,12140,1,TEXT("west")},
        {-17620,12140,-1,TEXT("south")},
        {-17610,14455,1,TEXT("across")},
        {-17627,16120,0,TEXT("clark")},
        {-17618,16780,0,TEXT("clinic")},
        {-17624,20229,0,TEXT("research")},
        {-17632,22942,0,TEXT("pavilion")},
        {-17613,14448,0,TEXT("return")},
        {-16126,14445,-1,TEXT("north")},
        {-16129,16020,0,TEXT("span")},
        {-16135,17624,0,TEXT("main")},
        {-16052,17624,0,TEXT("door")},
    };
    static const FLeg52 Curb[]={
        {-16110,14555,0,TEXT("corner")},
        {-16123,15770,0,TEXT("westbridge")},
        {-16127,17624,0,TEXT("entrance")},
        {-16120,18550,0,TEXT("sedan")},
    };
    const int Count=Motor?int(UE_ARRAY_COUNT(Curb)):int(UE_ARRAY_COUNT(OnFoot));
    const auto* Legs=Motor?Curb:OnFoot;
    // Four light phases put the last crossing at 180 s. Allow the final
    // 33 m walk to the door after that, keeping the per-leg stall limits.
    if(F>(Motor?1800:6300)||Age>1980||Game->Hospital52==INDEX_NONE)return Finish(TEXT("timeout"));
    if(T.Stage<Count)
    {
        if(F>0)
        {
            const double Stride=FVector::Dist2D(T.Previous50,Feet);
            T.Peak+=Stride;
            if(!M->IsMovingOnGround())++T.Air;
            T.Worst=FMath::Max(T.Worst,FMath::Abs(Feet.Z-T.Previous50.Z));
            if(Stride>21.||T.Worst>22.||Feet.Z< -420.)return Finish(TEXT("pavement"));
        }
        T.Previous50=Feet;
        const auto& Leg=Legs[T.Stage];
        const FVector Goal(Leg.N,Leg.E,Feet.Z);
        const double Remain=FVector::Dist2D(Goal,Feet);
        const FRotator Look(-4.5,(Goal-Feet).Rotation().Yaw,0.);
        if(!T.Step)
        {
            M->StopMovementImmediately();PC->SetControlRotation(Look);
            if(Age<14)return;
            if(Leg.Direction>0&&(Seconds52<32.15||Seconds52>36.))return;
            if(Leg.Direction<0&&(Seconds52<.15||Seconds52>7.))return;
            T.Step=1;T.Since=F;T.Wait=0;T.LastX=Remain;
            UE_LOG(LogTemp,Display,TEXT("Walk52 start=%s dir=%d phase=%.3f"),Leg.Title,Leg.Direction,Seconds52);
        }
        if(Leg.Direction>0&&(Seconds52<32.||Seconds52>=56.))return Finish(TEXT("late east west"));
        if(Leg.Direction<0&&Seconds52>=28.)return Finish(TEXT("late north south"));
        if(T.LastX-Remain>1.){T.Wait=0;T.LastX=Remain;}
        if(++T.Wait>42)
        {
            UE_LOG(LogTemp,Display,TEXT("Walk52 stuck at %s on way to %s"),*Feet.ToString(),Leg.Title);
            Capture(TEXT("blocked"));
            if(T.Wait>46)return Finish(TEXT("obstruction"));
            return;
        }
        if(Walk(Goal-Line49::World(),265.))
        {
            UE_LOG(LogTemp,Display,TEXT("Walk52 reached=%s phase=%.3f pos=%s"),Leg.Title,Seconds52,*Feet.ToString());
            Capture(Leg.Title);
            T.Step=0;T.Since=F;++T.Stage;
        }
        return;
    }
    if(T.Air>0)return Finish(TEXT("lost floor"));
    if(!Motor)
    {
        if(Age<24)return;
        if(!M->IsMovingOnGround()||T.Peak<22800.)return Finish(TEXT("short route"));
        FHitResult Glass;
        const FVector Eye=Feet+FVector(0,0,115.);
        if(!GetWorld()->LineTraceSingleByChannel(Glass,Eye,Eye+FVector(240,0,0),ECC_Pawn,
            FCollisionQueryParams(SCENE_QUERY_STAT(Babcock52),false,this)))return Finish(TEXT("open doorway"));
        UE_LOG(LogTemp,Display,TEXT("Walk52 PASS legs=%d walked=%.2fm maxStep=%.2fcm air=%d door=%.2fcm"),
            Count,T.Peak*.01,T.Worst,T.Air,Glass.Distance);
        T.Done=true;FPlatformMisc::RequestExit(false);return;
    }
    auto Input=[&](FKey Key,bool Pressed){
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,
            Pressed?IE_Pressed:IE_Released,Pressed?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    if(T.Stage==Count)
    {
        if(Age<10)return;
        if(Near36()!=FirstCar36+18)return Finish(TEXT("wrong bay"));
        Use37();
        if(Mode37!=1)return Finish(TEXT("curb sweep"));
        ++T.Stage;T.Since=F;return;
    }
    if(T.Stage==Count+1)
    {
        if(Mode37==2&&Clock37>1.63&&!T.SawHold){Capture(TEXT("board"));T.SawHold=true;}
        if(Mode37==3)
        {
            if(!bDriving||Borrowed36!=FirstCar36+18||MaxDoor37<31)return Finish(TEXT("seating"));
            T.LastX=TaxiPoint().Y;T.SawMotion=true;
            Input(EKeys::W,true);++T.Stage;T.Since=F;
        }
        else if(Mode37==0||Age>380)return Finish(TEXT("entry"));
        return;
    }
    if(T.Stage==Count+2)
    {
        ReadControls(PC,Dt);
        const double Dist=TaxiPoint().Y-T.LastX;
        if(Age>250||Dist< -1.||Dist>2000.)return Finish(TEXT("driving"));
        if(Dist>480.&&!T.Closed)
        {
            Input(EKeys::W,false);Input(EKeys::SpaceBar,true);T.Closed=true;
            Capture(TEXT("rolling"));
        }
        if(T.Closed&&DriveSpeed==0.)
        {
            Input(EKeys::SpaceBar,false);
            UE_LOG(LogTemp,Display,TEXT("Car52 parked delta=%.3fm"),Dist*.01);
            Use37();++T.Stage;T.Since=F;
        }
        return;
    }
    // The first stop is beside the tree pit. A real input must leave the
    // driver seated when the exit is blocked. Move to a clear kerb and retry.
    if(T.Stage==Count+3&&Mode37==3&&Age>=12&&!T.Step)
    {
        FVector Landing52;
        if(Safe37(Active37(),Landing52)||!bDriving||Exits37!=0||Door37>1.)return Finish(TEXT("unsafe exit"));
        Capture(TEXT("blocked"));
        UE_LOG(LogTemp,Display,TEXT("Car52 retained at obstruction E=%.2f"),TaxiPoint().Y);
        // Ease away from the kerb before braking. A parallel roll alone
        // still leaves the door over the raised pavement at this spot.
        T.Step=1;T.LastX=TaxiPoint().Y;T.MotorFrames=0;
        Input(EKeys::D,true);Input(EKeys::W,true);return;
    }
    if(T.Stage==Count+3&&T.Step&&Mode37==3)
    {
        if(T.MotorFrames++==18)Input(EKeys::D,false);
        ReadControls(PC,Dt);
        const double Distance52=TaxiPoint().Y-T.LastX;
        if(Distance52< -1.||Distance52>940.)return Finish(TEXT("curb approach"));
        if(T.Step==1&&Distance52>317.)
        {
            Input(EKeys::W,false);Input(EKeys::SpaceBar,true);T.Step=2;
        }
        if(T.Step==2&&DriveSpeed==0.)
        {
            Input(EKeys::SpaceBar,false);
            UE_LOG(LogTemp,Display,TEXT("Car52 retry delta=%.3fm N=%.2f"),Distance52*.01,TaxiPoint().X);
            Use37();++T.Stage;T.Since=F;
        }
        return;
    }
    if(T.Stage==Count+3&&Mode37==5)return Finish(TEXT("obstructed exit opened"));
    if(T.Stage==Count+4&&Mode37==3)return Finish(TEXT("retry still blocked"));
    if(Mode37==5&&Clock37>1.57&&!T.HeldAtEnd){Capture(TEXT("exit"));T.HeldAtEnd=true;}
    if(Age>260)return Finish(TEXT("leaving"));
    if(T.Stage==Count+4&&Mode37==0&&M->IsMovingOnGround()&&!bDriving&&T.SawMotion&&T.HeldAtEnd)
    {
        if(!GetActorEnableCollision()||Entries37!=1||Exits37!=1)return Finish(TEXT("recovery"));
        if(T.Step==2){T.LastX=Feet.Y;T.Previous50=Feet;T.Step=3;}
        if(T.Step==3)
        {
            const double Stride=FVector::Dist2D(T.Previous50,Feet);
            T.Peak+=Stride;
            T.Worst=FMath::Max(T.Worst,FMath::Abs(Feet.Z-T.Previous50.Z));
            if(Stride>21.||T.Worst>22.)return Finish(TEXT("post-exit footing"));
            T.Previous50=Feet;
            if(!Walk(FVector(-16119,T.LastX+160.,Feet.Z)-Line49::World(),177.))return;
            if(FVector::Dist2D(Hero42->GetActorLocation(),GetActorLocation())>2.)return Finish(TEXT("driver root drift"));
            if(Feet.Y-T.LastX<150.)return Finish(TEXT("post-exit walk"));
            // Face down the street after stepping away. Facing the wall
            // here would pin the follow camera against the parked car.
            PC->SetControlRotation(FRotator(-8.,98.,0.));
            T.MotorFrames=0;T.Step=4;return;
        }
        if(T.Step==4)
        {
            if(++T.MotorFrames<14)return;
            Capture(TEXT("standing"));T.Step=5;return;
        }
        UE_LOG(LogTemp,Display,TEXT("Car52 PASS walked=%.2fm maxStep=%.2fcm air=%d entered=%d exited=%d floor=1 postExit=%.2fcm"),
            T.Peak*.01,T.Worst,T.Air,Entries37,Exits37,Feet.Y-T.LastX);
        T.Done=true;FPlatformMisc::RequestExit(false);
    }
    else if(T.Step>=3)return Finish(TEXT("post-exit control"));
    return;
}
