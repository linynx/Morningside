// Live driver of the four existing rigged car shapes. The road query and UE
// transforms use cm. Powertrain, rear-axle movement and tyre paths use SI.
struct FChassis53
{
    struct FHub
    {
        FVector Mount=FVector::ZeroVector;
        double Spin=0., Steer=0., Travel=0.;
    } Hub[4];
    struct FSpring
    {
        double X=0.,V=0.;
        void Follow(double Goal,double Step,double Rate,double Damping,double Travel,double RoadSpeed=0.)
        {
            // A viscous damper opposes relative velocity, so an unchanging
            // uphill grade doesn't gradually compress the suspension.
            V+=Step*(Rate*Rate*(Goal-X)+2.*Rate*Damping*(RoadSpeed-V));
            X+=V*Step;
            if(FMath::Abs(X-Goal)>Travel)
            {
                X=Goal+FMath::Clamp(X-Goal,-Travel,Travel);
                V=RoadSpeed;
            }
        }
    } Pitch,Roll,Bounce;
    TWeakObjectPtr<AActor> Car;
    int32 Bay=INDEX_NONE;
    double Wheelbase=0.,RearArm=0.,Radius=0.,RoadZ=0.,Loaded=0.;
    double Shift=0.,ReverseHold=0.,Time=0.,LogAt=0.,Top=0.,PeakSide=0.,PeakGrip=0.;
    double Bump=0.,MaxError=0.,PeakSplit=0.,ContactTrip=0.;
    int32 Changes=0,Stops=0,MaxGear=1;
    bool Trace=false,Contact=false;

    void Begin(AActor* Unit,int32 Id,const TArray<USceneComponent*>& Wheels)
    {
        Car=Unit;Bay=Id;
        Trace=FParse::Param(FCommandLine::Get(),TEXT("TraceChassis53"));
        const FRotator Heading=Unit->GetActorRotation();
        RoadZ=Bounce.X=Unit->GetActorLocation().Z;
        Pitch.X=Heading.Pitch;
        Roll.X=Heading.Roll;
        for(int32 I=0;I<4;++I)
        {
            auto* Part=Wheels[Id*4+I];
            const FQuat Q=Part->GetRelativeRotation().Quaternion();
            auto& H=Hub[I];
            H.Mount=Part->GetRelativeLocation();
            // Convert through the wheel basis so pitch wraps past 90 degrees.
            H.Spin=FMath::Atan2(Q.GetAxisX().Z,Q.GetAxisZ().Z);
        }
        RearArm=-Hub[2].Mount.X*.01;
        Wheelbase=RearArm+Hub[0].Mount.X*.01;
        Radius=Hub[0].Mount.Z*.01;
    }

    // Six forward ratios, one reverse. The converter permits slip at low
    // road speeds. A short torque cut, rev fall and hysteresis separate gears.
    double Motor(double Step,double RoadSpeed,double Demand,bool Braking,double& Pedal,int32& Gear,double& RPM)
    {
        static constexpr double Ratio[]={3.15,4.22,2.66,1.8,1.32,1.,.8};
        static constexpr double Pull[]={3.35,4.50,3.38,2.61,2.04,1.66,1.35};
        const double Rev=FMath::Abs(RoadSpeed)*3.59*30./(UE_DOUBLE_PI*Radius);
        const bool Opposing=RoadSpeed*Demand<-.01;
        ReverseHold=Opposing?.125:FMath::Max(0.,ReverseHold-Step);
        const bool Cut=Braking||Opposing||ReverseHold>0.;
        const double Request=Cut?0.:FMath::Abs(Demand);
        Pedal+=(Request-Pedal)*(1.-FMath::Exp(-Step*(Request>Pedal?19.:24.)));
        Shift=FMath::Max(0.,Shift-Step);
        const int32 Old=Gear;
        if(FMath::Abs(RoadSpeed)<.05)
        {
            if(!Cut&&Demand!=0.)Gear=Demand<0.?-1:1;
            else if(Gear!=-1)Gear=1;
            Shift=0.;
        }
        else if(Gear>0&&Shift<=0.)
        {
            if(Gear<6&&Rev*Ratio[Gear]>2240.+1560.*Pedal)++Gear;
            else if(Gear>1&&Rev*Ratio[Gear]<1010.+1010.*Pedal&&
                    Rev*Ratio[Gear-1]<2150.+1450.*Pedal)--Gear;
            if(Gear!=Old){Shift=.285;++Changes;}
        }
        MaxGear=FMath::Max(MaxGear,Gear);
        const int32 Index=FMath::Max(0,Gear);
        const double Slip=Pedal*FMath::Max(0.,1280.-128.*FMath::Abs(RoadSpeed));
        const double Goal=FMath::Max(805.+Slip,Rev*Ratio[Index]+.18*Slip);
        RPM+=(Goal-RPM)*(1.-FMath::Exp(-Step*12.));
        const double Torque=Shift>.1?1.-.55*FMath::Sin((Shift-.1)*(UE_DOUBLE_PI/.185)):1.;
        return Cut?0.:FMath::Sign(double(Gear))*Pedal*Pull[Index]*Torque;
    }

    void RollWheels(double Distance,double Curvature)
    {
        for(FHub& H:Hub)
        {
            // A right-hand turn has positive curvature. The inner wheels
            // cover less ground. Each front wheel points tangent to its arc.
            const double Along=1.-Curvature*H.Mount.Y*.01;
            const double Across=Curvature*(H.Mount.X*.01+RearArm);
            H.Steer=FMath::Atan2(Across,Along);
            const double Run=Distance*FMath::Sqrt(Along*Along+Across*Across);
            H.Travel+=Run;
            H.Spin=FMath::Fmod(H.Spin-Run/(H.Mount.Z*.01),UE_DOUBLE_TWO_PI);
        }
        PeakSplit=FMath::Max(PeakSplit,FMath::Abs(Hub[0].Steer-Hub[1].Steer));
    }

    void Suspension(double Step,const FTransform& Road,double ForwardLoad,double RightLoad,double Motion)
    {
        const FRotator R=Road.Rotator();
        const double Z=Road.GetLocation().Z;
        const double Rate=FMath::Clamp((Z-RoadZ)/Step,-440.,440.);
        RoadZ=Z;
        Loaded=FMath::Min(1.,Loaded+Step*4.);
        const double Grip=FMath::SmoothStep(0.,1.25,Motion);
        // The inside rises under a transverse load. A stopped body settles
        // before the door swing. No body rotation is applied to a wheel.
        Pitch.Follow(R.Pitch+Grip*.208*ForwardLoad,Step,10.6,.72,2.65);
        Roll.Follow(R.Roll-Grip*.302*RightLoad,Step,9.6,.71,3.);
        Bounce.Follow(Z-.78*Loaded,Step,11.8,.66,3.8,Rate);
    }

    void Place(AActor* Unit,const FTransform& Road,const FSurveyRoads& Roads,
               const TArray<USceneComponent*>& Wheels,bool Rest)
    {
        const FRotator R=Road.Rotator();
        const FVector P=Road.GetLocation();
        const FTransform Body=Rest?Road:FTransform(FRotator(Pitch.X,R.Yaw,Roll.X),FVector(P.X,P.Y,Bounce.X));
        Unit->SetActorTransform(Body);
        const double GroundScale=1./FMath::Max(.94,Road.GetRotation().GetAxisZ().Z);
        FCollisionQueryParams Query(SCENE_QUERY_STAT(Tyres53),false,Unit);
        for(int32 I=0;I<4;++I)
        {
            const FHub& H=Hub[I];
            FVector Position=H.Mount;
            FQuat Rotation=FRotator(FMath::RadiansToDegrees(H.Spin),0.,0.).Quaternion();
            if(!Rest)
            {
                const FVector Centre=Body.TransformPosition(H.Mount);
                double Ground=Roads.Height(Centre.X,Centre.Y);
                // Use the actual solid street when available. Raised paint
                // and movable cars must not be interpreted as suspension input.
                const FVector At(Centre.X,Centre.Y,Ground);
                const FVector Up(0,0,14.);
                FHitResult Hit;
                if(Unit->GetWorld()->LineTraceSingleByChannel(Hit,At+Up,At-Up,ECC_Pawn,Query)
                   &&Hit.ImpactNormal.Z>.86&&FMath::Abs(Hit.ImpactPoint.Z-Ground)<11.)
                    Ground=Hit.ImpactPoint.Z;
                const double Support=Ground+H.Mount.Z*GroundScale;
                const double UpTravel=(Support-Centre.Z)/FMath::Max(.92,Body.GetRotation().GetAxisZ().Z);
                Position.Z+=Loaded*FMath::Clamp(UpTravel,-11.,9.);
                const FQuat Turn=FRotator(0.,FMath::RadiansToDegrees(H.Steer),0.).Quaternion();
                Rotation=Body.GetRotation().Inverse()*Road.GetRotation()*Turn*Rotation;
                if(Loaded>=1.)MaxError=FMath::Max(MaxError,FMath::Abs(Body.TransformPosition(Position).Z-Support));
            }
            Wheels[4*Bay+I]->SetRelativeLocationAndRotation(Position,Rotation.GetNormalized());
        }
    }
};

void AVisitor::Park53()
{
    if(!Chassis53)return;
    auto& S=*Chassis53;
    if(AActor* Unit=S.Car.Get();Unit&&Game&&Game->District.Enabled()&&Wheels36.IsValidIndex(4*S.Bay+3))
    {
        const auto Road=Game->District.Pose(Unit->GetActorLocation(),Unit->GetActorRotation().Yaw);
        S.Place(Unit,Road,Game->District,Wheels36,true);
    }
    UE_LOG(LogTemp,Display,TEXT("Chassis53 park bay=%d trip=%.3fm peak=%.2fm/s gear=%d shifts=%d contacts=%d peakSide=%.3f grip=%.3f split=%.3fdeg supportError=%.3fcm"),
        S.Bay,Trip53,S.Top,S.MaxGear,S.Changes,S.Stops,S.PeakSide,S.PeakGrip,FMath::RadiansToDegrees(S.PeakSplit),S.MaxError);
    Gas53=Side53=Force53=0.;
    Gear53=0;RPM53=0.;
    Chassis53.Reset();
}

void AVisitor::Wheels53(float Dt,float Throttle,float Steer,bool Brake)
{
    auto* Unit=Cars[0].Get();
    const int32 Bay=Borrowed36-FirstCar36;
    if(Bay<0||!Wheels36.IsValidIndex(Bay*4+3))return;
    if(!Chassis53||Chassis53->Car.Get()!=Unit)
    {
        Park53();
        Chassis53=MakeShared<FChassis53>();
        Chassis53->Begin(Unit,Bay,Wheels36);
        Gear53=1;RPM53=805.;Trip53=0.;
    }
    auto& S=*Chassis53;
    const FSurveyRoads& Roads=Game->District;
    FVector P=Unit->GetActorLocation();
    double Yaw=Unit->GetActorRotation().Yaw;
    FTransform Road=Roads.Pose(P,Yaw);
    double V=double(DriveSpeed)*.01;
    const int32 Steps=FMath::Clamp(FMath::CeilToInt(Dt*120.f),1,12);
    const double Step=FMath::Clamp(double(Dt),0.,.1)/Steps;
    if(Step<=0.)return;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(Body53),false,this);
    Query.AddIgnoredActor(Unit);
    const FCollisionShape Hull=FCollisionShape::MakeBox(FVector(220.,90.,35.));
    for(int32 J=0;J<Steps;++J)
    {
        const double Power=S.Motor(Step,V,Throttle,Brake,Gas53,Gear53,RPM53);
        const double Pitch=FMath::DegreesToRadians(Road.Rotator().Pitch);
        const double Grade=9.81*FMath::Sin(Pitch);
        const double Drag=.21+.032*FMath::Abs(V)+.0041*V*V;
        const double BrakeForce=Brake?9.45:S.ReverseHold>0.?7.4:0.;
        const bool Held=FMath::Abs(V)<.01&&(BrakeForce>0.||Throttle==0.f);
        const double Requested=BrakeForce>0.?-FMath::Sign(V)*BrakeForce:Power;
        // Bound rack travel as speed rises and share available tyre force
        // between cornering and longitudinal acceleration (including ABS).
        constexpr double TyreLimit=9.55;
        constexpr double CornerLimit=7.05;
        const double Lock=FMath::Min(.575,FMath::Atan2(S.Wheelbase*CornerLimit,FMath::Max(1.,V*V)));
        double Rack=FMath::Clamp(double(WheelAngle),-Lock,Lock);
        Rack+=(Steer*Lock-Rack)*(1.-FMath::Exp(-Step*(Steer==0?8.6:8.25)));
        if(FMath::Abs(Rack)<.00001)Rack=0.;
        WheelAngle=float(Rack);
        const double K=FMath::Tan(Rack)/S.Wheelbase;
        const double Lateral=V*V*K;
        const double LongLimit=FMath::Sqrt(FMath::Max(0.,TyreLimit*TyreLimit-Lateral*Lateral));
        const double Fx=FMath::Clamp(Requested,-LongLimit,LongLimit);
        S.PeakGrip=FMath::Max(S.PeakGrip,FMath::Sqrt(Fx*Fx+Lateral*Lateral));
        const double A=Fx-Grade-FMath::Sign(V)*Drag;
        double Next=FMath::Clamp(V+Step*A,-5.1,18.3);
        if(Held||((BrakeForce>0.||Throttle==0.f)&&V*Next<=0.)||(V*Throttle>=0.&&Next*Throttle<0.))Next=0.;
        const double Signed=.5*(V+Next)*Step;
        const double Distance=Signed*FMath::Cos(Pitch);
        const double Turn=Distance*K;
        const double Delta=FMath::RadiansToDegrees(Turn);
        const auto Forward=[](double Angle){return FRotator(0.,Angle,0.).Vector();};
        const double Heading=Yaw+Delta;
        const FVector Centre=P+Forward(Yaw+.5*Delta)*(100.*Distance*(1.-Turn*Turn/24.))+
            (Forward(Heading)-Forward(Yaw))*(100.*S.RearArm);
        bool Blocked=false;
        double Covered=Signed;
        if(FMath::Abs(Signed)>1.e-9)
        {
            auto Clear=[&](const FVector& Position,double Bearing,FTransform& Ahead)
            {
                if(!Roads.Room(Position,Bearing)||!TrafficClear(0,Position,Bearing))return false;
                Ahead=Roads.Pose(Position,Bearing);
                return !GetWorld()->OverlapBlockingTestByChannel(Ahead.TransformPosition(FVector(0.,0.,77.)),
                    Ahead.GetRotation(),ECC_Pawn,Hull,Query);
            };
            FTransform Target;
            Blocked=!Clear(Centre,Heading,Target);
            if(Blocked)
            {
                if(!S.Contact)
                {
                    S.Bump=-FMath::Clamp(V*2.2,-11.,11.);
                    ++S.Stops;
                    if(S.Trace)UE_LOG(LogTemp,Display,TEXT("Chassis53 contact bay=%d at=%s speed=%.3f"),Bay,*P.ToString(),V);
                }
                // Resolve the last short arc to a fraction of a centimetre.
                // Keep a single impact while the driver holds the accelerator.
                double Lo=0.,Hi=1.;
                for(int I=0;I<9&&(Hi-Lo)*FMath::Abs(Signed)>.0003;++I)
                {
                    const double T=(Lo+Hi)*.5;
                    if(Clear(P+(Centre-P)*T,Yaw+Delta*T,Target)){Lo=T;Road=Target;}
                    else Hi=T;
                }
                Covered=Signed*Lo;
                P=Road.GetLocation();Yaw+=Delta*Lo;
                S.Contact=true;S.ContactTrip=Trip53;Next=0.;Brake37=true;
            }
            else
            {
                Road=Target;P=Road.GetLocation();Yaw=Heading;
                if(Trip53-S.ContactTrip>.12)S.Contact=false;
            }
            Trip53+=FMath::Abs(Covered);
        }
        S.RollWheels(Covered,K);
        const double Longitudinal=Blocked?S.Bump:(Next-V)/Step;
        Force53+=(Longitudinal-Force53)*(1.-FMath::Exp(-Step*21.));
        Side53+=((Blocked?0.:Lateral)-Side53)*(1.-FMath::Exp(-Step*18.));
        S.Bump*=FMath::Exp(-Step*16.);
        S.PeakSide=FMath::Max(S.PeakSide,FMath::Abs(Side53));
        S.Top=FMath::Max(S.Top,FMath::Abs(Next));
        V=Next;
        S.Suspension(Step,Road,Force53,Side53,FMath::Abs(V));
        S.Time+=Step;
    }
    DriveSpeed=float(V*100.);
    S.Place(Unit,Road,Roads,Wheels36,false);
    SetActorLocationAndRotation(Unit->GetActorLocation()+FVector(0,0,90.),FRotator(0.,Yaw,0.));
    if(S.Trace&&S.Time>=S.LogAt)
    {
        S.LogAt+=.1;
        const auto Deg=[](double R){return FMath::RadiansToDegrees(R);};
        UE_LOG(LogTemp,Display,TEXT("Chassis53 t=%.3f bay=%d v=%.3f gear=%d rpm=%.1f pedal=%.3f ax=%.3f ay=%.3f pitch=%.3f roll=%.3f z=%.3f rack=%.3f left=%.3f right=%.3f fl=%.3f fr=%.3f rl=%.3f rr=%.3f odometer=%.3f"),
            S.Time,Bay,V,Gear53,RPM53,Gas53,Force53,Side53,S.Pitch.X-Road.Rotator().Pitch,
            S.Roll.X-Road.Rotator().Roll,S.Bounce.X-S.RoadZ,Deg(WheelAngle),Deg(S.Hub[0].Steer),Deg(S.Hub[1].Steer),
            S.Hub[0].Travel,S.Hub[1].Travel,S.Hub[2].Travel,S.Hub[3].Travel,Trip53);
    }
}
