// Independent eye and chase cameras. Coordinates are centimetres in the
// driver's chassis. The free-look offset is separate from the vehicle yaw.
struct FCabSight53
{
    double Azimuth=0.,Elevation=0.,Chase=0.,Hold=0.,Zoom=0.,Detail=0.,Watch=0.,Peek=0.;
    double Arm=1.,Yaw=0.,Z=0.,Velocity=0.,Sway=0.,Bend=0.,Roll=0.;
    bool Init=false;
    static double Follow(double X,double To,double Rate,double Dt){
        return To+(X-To)*FMath::Exp(-Dt*Rate);
    }
};

void AVisitor::Begin53()
{
    if(!Game||!Driver37||!Curb52()||Game->Hospital52==INDEX_NONE)return;
    TravelTo(Game->Hospital52);
    const auto At=Curb52()->GetActorTransform();
    // Leave enough room to see the driver's door and the medical centre.
    FVector P=At.TransformPosition(FVector(-306.,-455.,0.));
    if(!Ground37(P))return;
    const double Face=(At.GetLocation()-P).Rotation().Yaw;
    SetActorLocationAndRotation(P+FVector(0,0,89.5),FRotator(0,Face,0),false,nullptr,ETeleportType::TeleportPhysics);
    GetController()->SetControlRotation(FRotator(-10.,Face,0));
    bFirstPerson=false;SetView();
    Announce(TEXT("T   Enter vehicle      V   Change view"));
}

void AVisitor::Pilot53(APlayerController* PC,float Dt,float DX,float DY)
{
    if(!Sight53)Sight53=MakeShared<FCabSight53>();
    auto& S=*Sight53;
    auto Down=[PC](FKey K){return PC->IsInputKeyDown(K);};
    auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    const auto Follow=FCabSight53::Follow;
    const double Slice=FMath::Clamp(double(Dt),0.,.1);
    const FRotator Facing=Cars[0]->GetActorRotation();
    const double Speed=FMath::Abs(DriveSpeed)*.01;
    Glance53=Down(EKeys::I)&&bFirstPerson;
    Rear53=Down(EKeys::C);
    Horn53=Down(EKeys::F);
    const int Look53=int(Down(EKeys::E))-int(Down(EKeys::Q));
    Peeking53=Look53!=0;
    if(!S.Init||Press(EKeys::V)||Press(EKeys::MiddleMouseButton)){
        S.Yaw=Facing.Yaw;S.Z=TaxiPoint().Z;
        S.Azimuth=S.Elevation=S.Hold=S.Detail=S.Watch=S.Peek=0.;
        S.Init=true;
    }
    const double Pan=double(DX)*.18+Slice*106.*(int(Down(EKeys::Right))-int(Down(EKeys::Left)));
    const double Pitch=double(DY)*.18+Slice*64.*(int(Down(EKeys::Up))-int(Down(EKeys::Down)));
    if(FMath::Abs(Pan)+FMath::Abs(Pitch)>.001){
        S.Azimuth=FRotator::NormalizeAxis(S.Azimuth+Pan);
        if(bFirstPerson)S.Azimuth=FMath::Clamp(S.Azimuth,-105.,108.);
        S.Elevation=FMath::Clamp(S.Elevation+Pitch,bFirstPerson?-35.:-43.,bFirstPerson?46.:21.);
        S.Hold=1.14;
    }else if(S.Hold>0.)S.Hold-=Slice;
    else if(Speed>.42){
        const double Ease=FMath::Clamp(2.8+Speed*.21,2.8,5.1);
        S.Azimuth=Follow(S.Azimuth,0.,Ease,Slice);
        S.Elevation=Follow(S.Elevation,0.,Ease,Slice);
    }
    const double Scroll=int(Press(EKeys::MouseScrollUp))-int(Press(EKeys::MouseScrollDown));
    if(bFirstPerson)S.Zoom=FMath::Clamp(S.Zoom+Scroll*5.,-6.,32.);
    else S.Chase=FMath::Clamp(S.Chase-Scroll*65.,-138.,282.);
    S.Peek=Follow(S.Peek,Look53,12.,Slice);
    S.Watch=Follow(S.Watch,Look53>0?1.:0.,11.,Slice);
    S.Detail=Follow(S.Detail,Glance53?1.:0.,11.,Slice);
    S.Yaw+=FRotator::NormalizeAxis(Facing.Yaw-S.Yaw)*(1.-FMath::Exp(-Slice*6.7));
    S.Z=Follow(S.Z,TaxiPoint().Z,10.,Slice);
    S.Sway=Follow(S.Sway,FMath::Clamp(-Side53*.29,-3.,3.),8.,Slice);
    S.Bend=Follow(S.Bend,FMath::Clamp(-Force53*.41,-2.,4.),9.,Slice);
    S.Roll=Follow(S.Roll,FMath::Clamp(Side53*.14,-1.65,1.65),6.,Slice);
    S.Velocity=Follow(S.Velocity,Speed,4.2,Slice);
    PC->SetControlRotation(FRotator(-12.+S.Elevation,Facing.Yaw+S.Azimuth,0.));
}

void AVisitor::FrameCar53(float Dt,FMinimalViewInfo& Result)
{
    auto* Unit=Active37();if(!Unit)return;
    const auto Car=Unit->GetActorTransform();
    const auto Heading=Car.Rotator();
    if(!Sight53)Sight53=MakeShared<FCabSight53>();
    auto& S=*Sight53;
    if(!S.Init){S.Yaw=Heading.Yaw;S.Z=Car.GetLocation().Z;}
    const double Speed=FMath::Clamp(S.Velocity/18.,0.,1.);
    if(bFirstPerson&&!Rear53){
        const double W=FMath::Abs(S.Peek);
        const FVector Eye=Head37+Car.TransformVectorNoScale(FVector(-2.8+S.Bend,S.Sway+.9*W,5.1-.18*S.Bend));
        const FVector Local=Car.InverseTransformPosition(Eye);
        auto Aim=FRotator(-19.+S.Elevation-.46*S.Bend,S.Azimuth,S.Roll);
        const auto Target=FRotator(S.Peek<0.?-8.:-5.,S.Peek<0.?-39.:37.,0.);
        Aim=FQuat::Slerp(Aim.Quaternion(),Target.Quaternion(),W).Rotator();
        const FRotator Stack=(FVector(59.7,0.,86.)-Local).Rotation();
        Aim=FQuat::Slerp(Aim.Quaternion(),Stack.Quaternion(),S.Detail).Rotator();
        // Baked-light occlusion otherwise darkens emissive instrumentation
        // when the driver reaches across it. Keep dynamic contact shadows.
        Result.PostProcessBlendWeight=1.f;
        Result.PostProcessSettings.bOverride_AmbientOcclusionStaticFraction=true;
        Result.PostProcessSettings.AmbientOcclusionStaticFraction=.22f;
        Result.Location=Eye;
        Result.Rotation=(Car.GetRotation()*Aim.Quaternion()).Rotator();
        Result.FOV=FMath::Lerp(100.-S.Zoom+Speed*2.-W*14.,46.,S.Detail);
        return;
    }
    const double Swing=Rear53?180.:FMath::Lerp(S.Azimuth,85.*FMath::Sign(S.Peek),FMath::Abs(S.Peek));
    const double Bearing=S.Yaw+Swing;
    const FVector Forward=FRotator(0,Bearing,0).Vector();
    const FVector Road=Car.GetLocation();
    // Frame the whole swept footprint, including the near tyres. Maintain a
    // road horizon through fast turns and don't inherit the vehicle roll.
    const double Half=FMath::DegreesToRadians(Heading.Yaw-Bearing);
    const double Span=240.*FMath::Abs(FMath::Cos(Half))+103.*FMath::Abs(FMath::Sin(Half));
    const double Reach=674.+S.Chase+78.*Speed;
    const double BoomHeight=FMath::Clamp(276.+S.Chase*.20+Speed*33.,225.,360.);
    const double Radius=FMath::Sqrt(Reach*Reach+FMath::Square(BoomHeight-126.));
    const double Arc=FMath::Clamp(FMath::Atan2(BoomHeight-126.,Reach)-FMath::DegreesToRadians(S.Elevation),-.043,1.04);
    const FVector Axis=Road+FVector(0,0,126.+FMath::Clamp(S.Z-Road.Z,-10.,10.));
    const FVector Nominal=Axis+Radius*(-Forward*FMath::Cos(Arc)+FVector::UpVector*FMath::Sin(Arc));
    const FVector Pivot=Road+FVector(0,0,175.);
    FCollisionQueryParams Test(SCENE_QUERY_STAT(FollowCar53),false,this);
    Test.AddIgnoredActor(Unit);if(Hero42)Test.AddIgnoredActor(Hero42);
    FHitResult Hit;
    double Safe=1.;
    if(GetWorld()->SweepSingleByChannel(Hit,Pivot,Nominal,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(12.f),Test))
        Safe=FMath::Max(0.,double(Hit.Time)-.018);
    S.Arm=FMath::Min(Safe,FCabSight53::Follow(S.Arm,Safe,5.,double(Dt)));
    FVector Eye=FMath::Lerp(Pivot,Nominal,S.Arm);
    const double Near=FMath::Max(58.,FVector::Dist2D(Eye,Road)-Span);
    double Dip=FMath::RadiansToDegrees(FMath::Atan2(Eye.Z-Road.Z-98.,FVector::Dist2D(Eye,Road)));
    const double HFov=74.+Speed*8.+(1.-S.Arm)*15.;
    if(FMath::Abs(S.Elevation)<.5){
        const double Aspect=FMath::Clamp(double(Result.AspectRatio),1.48,2.4);
        const double VerticalHalf=FMath::RadiansToDegrees(FMath::Atan(FMath::Tan(FMath::DegreesToRadians(HFov*.5))/Aspect));
        Dip=FMath::Max(Dip,FMath::RadiansToDegrees(FMath::Atan2(Eye.Z-Road.Z+3.,Near))-VerticalHalf+3.);
    }
    Result.Location=Eye;
    Result.Rotation=FRotator(-Dip,Bearing,S.Roll*.13);
    Result.FOV=HFov;
}

// A wall can shorten a spring arm to less than the head radius. Try shoulder
// or high angles with a swept camera, retaining the player's intended heading.
bool AVisitor::FootCamera53(FMinimalViewInfo& Result)
{
    if(!Hero42||bHeroPortrait42||ViewDistance<210.)return false;
    const FVector Root=GetActorLocation();
    const double Dist=FVector::Dist(Result.Location,Root);
    if(Dist>=FMath::Min(188.,ViewDistance*.68))return false;
    FCollisionQueryParams Query(SCENE_QUERY_STAT(Foot53),false,this);
    Query.AddIgnoredActor(Hero42);
    const FVector Anchor=Root+FVector(0,0,52.);
    double Best=Dist;
    FVector Choice=Result.Location;
    for(double Offset:{0.,-27.,27.,-51.,51.})for(double Tilt:{-16.,-34.,-57.}){
        const FRotator Look(Tilt,GetControlRotation().Yaw+Offset,0.);
        const FVector End=Anchor-Look.Vector()*FMath::Min(337.,double(ViewDistance));
        FHitResult Hit;
        const bool Block=GetWorld()->SweepSingleByChannel(Hit,Anchor,End,FQuat::Identity,ECC_Camera,
            FCollisionShape::MakeSphere(12.f),Query);
        const auto Point=Block?FMath::Lerp(Anchor,End,FMath::Max(0.,double(Hit.Time)-.018)):End;
        const double Score=FVector::Dist(Point,Root)-.98*FMath::Abs(Offset)-1.17*FMath::Abs(Tilt);
        if(Score>Best){Best=Score;Choice=Point;}
    }
    if(Best<=Dist)return false;
    Result.Location=Choice;
    Result.Rotation=(Root+FVector(0,0,27.)-Choice).Rotation();
    Result.FOV=82.;
    return true;
}
