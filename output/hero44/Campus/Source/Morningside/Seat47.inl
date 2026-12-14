#pragma once
// The character keeps its walking capsule on the pavers while the skeletal
// root moves backwards onto the stone. The capsule stays solid throughout.
// Every offset below is in centimetres in a local frame facing the lawn.
int32 AVisitor::ClosestSeat47()const
{
    if(!Game||bDriving||bDrone||bShowMap||Mode37||!Board43||!Hero42||
       !GetCharacterMovement()->IsMovingOnGround())return INDEX_NONE;
    const FVector Here=GetActorLocation();
    for(int32 I=0;I<Game->FieldSeats47.Num();++I)
    {
        const auto Bench=Game->FieldSeats47[I];
        const double Offset=(Bench.Y-Here.Y)*FMath::Sign(Bench.Y);
        if(Offset>=62.&&Offset<257.&&FMath::Abs(Bench.X-Here.X)<205.&&
           FMath::Abs(Bench.Z+42.-Here.Z)<16.)return I;
    }
    for(int32 I=0;I<Game->MallSeats50.Num();++I)
    {
        const auto& Seat=Game->MallSeats50[I];
        const double Away=(Here.X-Seat.X)*Seat.W;
        if(Away>=56.&&Away<204.&&FMath::Abs(Seat.Y-Here.Y)<94.&&
           FMath::Abs(Seat.Z+42.-Here.Z)<23.)return I+Game->FieldSeats47.Num();
    }
    return INDEX_NONE;
}

bool AVisitor::BeginSeat47()
{
    if(SitStage47 || !Board43 || Board43->Active)return false;
    const int32 Which=ClosestSeat47();
    if(Which==INDEX_NONE)return false;
    TInlineComponentArray<UProceduralMeshComponent*> Parts(Hero42);
    for(int32 I=0;I<2;++I)
    {
        const FName Bone(I?TEXT("foot_r"):TEXT("foot_l"));
        auto** Part=Parts.FindByPredicate([&](auto* C){return C->GetAttachParent()==HeroBody42&&C->GetAttachSocketName()==Bone;});
        if(!Part)return false;
        ShoeSocket47[I]=(*Part)->GetRelativeTransform();
    }
    if(Game->FieldSeats47.IsValidIndex(Which))
    {
        const auto Center=Game->FieldSeats47[Which];
        const double Side=FMath::Sign(Center.Y);
        const double Along=FMath::Clamp(GetActorLocation().X-Center.X,-94.,94.);
        Mark47=Center+FVector(Along,-Side*76.,(Center.X<-6200.?.0014:7.5/3300.)*Along);
        Heading47=-90.*Side;
    }
    else
    {
        const auto& Seat=Game->MallSeats50[Which-Game->FieldSeats47.Num()];
        const double Across=FMath::Clamp(GetActorLocation().Y-Seat.Y,-39.,39.);
        Mark47=FVector(Seat.X+76.*Seat.W,Seat.Y+Across,Seat.Z);
        Heading47=Seat.W>0.?0.:180.;
    }
    Seat47=Which;
    WalkTarget36=-1;
    if(Trail38!=INDEX_NONE)End38();
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->MaxWalkSpeed=152.f;
    SitStage47=1;
    StandRequested47=false;
    Rest47=Elapsed47=Dip47=0.;
    return true;
}

void AVisitor::ExitSeat47()
{
    if(!SitStage47)return;
    if(Hero42&&Board43)Hero42->SetActorRelativeTransform(Board43->Home);
    if(HeroBody42)
        if(auto* G=Cast<UCampusGait>(HeroBody42->GetAnimInstance()))
        {
            G->BoardWeight43=0.f;
            G->BoardPose43.Reset();
        }
    GetCharacterMovement()->bOrientRotationToMovement=true;
    GetCharacterMovement()->StopMovementImmediately();
    SitStage47=0;
    Seat47=INDEX_NONE;
    Dip47=0.;
    SetView();
}

bool AVisitor::SitControls47(APlayerController* PC,float Dt)
{
    auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    auto Hold=[PC](FKey K){return int32(PC->IsInputKeyDown(K));};
    if(!SitStage47)return Press(EKeys::E)&&BeginSeat47();
    if(Press(EKeys::E)||Hold(EKeys::W)||Hold(EKeys::A)||Hold(EKeys::S)||Hold(EKeys::D)||Press(EKeys::SpaceBar))
    {
        if(SitStage47<3){ExitSeat47();return true;}
        StandRequested47=true;
    }
    if(Press(EKeys::V)){bFirstPerson=!bFirstPerson;SetView();}
    if(!bFirstPerson && (Press(EKeys::MouseScrollUp)||Press(EKeys::MouseScrollDown)))
    {
        ViewDistance=FMath::Clamp(ViewDistance*(Press(EKeys::MouseScrollUp)?.86f:1.f/.86f),92.f,690.f);
        SetView();
    }
    float Dx=0,Dy=0;
    PC->GetInputMouseDelta(Dx,Dy);
    FRotator Look=PC->GetControlRotation();
    Look.Yaw+=Dx*.17+(Hold(EKeys::Right)-Hold(EKeys::Left))*Dt*95.;
    if(bFirstPerson&&SitStage47>=3)
        Look.Yaw=Heading47+FMath::Clamp(FRotator::NormalizeAxis(Look.Yaw-Heading47),-96.,96.);
    Look.Pitch=FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch)+Dy*.17+
        (Hold(EKeys::Up)-Hold(EKeys::Down))*Dt*65.,-75.,65.);
    PC->SetControlRotation(Look);
    return true;
}

void AVisitor::MoveSeat47(float Dt)
{
    auto* Move=GetCharacterMovement();
    if(!Move->IsMovingOnGround()||!Hero42||Mode37||bDriving||bDrone){ExitSeat47();return;}
    Elapsed47+=Dt;
    const auto Here=GetActorLocation();
    if(SitStage47==1)
    {
        const FVector Step=Mark47-Here;
        if(Elapsed47>4.2){ExitSeat47();return;}
        if(Step.Size2D()>2.25)
        {
            Move->MaxWalkSpeed=FMath::Clamp(Step.Size2D()*7.,16.,152.);
            Move->MaxAcceleration=2700.f;
            AddMovementInput(Step.GetSafeNormal2D());
            return;
        }
        Move->StopMovementImmediately();
        Move->bOrientRotationToMovement=false;
        SitStage47=2;
        Elapsed47=0.;
        Landing47=GetActorRotation().Yaw;
    }
    if(SitStage47==2)
    {
        // Settle, turn to face the opposite bank and brace both feet.
        const double Angle=FRotator::NormalizeAxis(Heading47-Landing47);
        const double T=FMath::SmoothStep(0.,.21+FMath::Abs(Angle)*.00265,Elapsed47);
        SetActorRotation(FRotator(0.,Landing47+Angle*T,0.));
        if(T>=.999999)
        {
            SitStage47=3;
            Elapsed47=0.;
        }
    }
    else if(SitStage47==3)
    {
        Dip47=FMath::Min(1.,Elapsed47/1.55);
        if(Dip47>=1.){SitStage47=4;Elapsed47=0.;}
    }
    else if(SitStage47==4)
    {
        Rest47+=Dt;
        if(StandRequested47){SitStage47=5;Elapsed47=0.;}
    }
    else if(SitStage47==5)
    {
        Dip47=1.-FMath::Min(1.,Elapsed47/1.39);
        if(Dip47<=0.)ExitSeat47();
    }
}

void AVisitor::PoseSeat47(UCampusGait* Gait)
{
    using namespace Ride43;
    if(!Board43||!Gait||!Hero42)return;
    auto& Rig=*Board43;
    const bool OnMall=Seat47>=Game->FieldSeats47.Num();
    const FRotator Facing(0.,Heading47,0.);
    const FTransform Base(Facing,Mark47-Facing.Vector()*76.-FVector(0.,0.,47.2));
    const double W=FMath::SmoothStep(0.,.215,Dip47);
    const double Sink=FMath::SmoothStep(.19,.83,Dip47);
    const double Settle=FMath::SmoothStep(.705,.98,Dip47);
    const double Lean=FMath::SmoothStep(.121,.57,Dip47)*(1.-Settle);
    const double Breath=Settle*FMath::Sin(Rest47*2.19);
    const double Reach=FMath::SmoothStep(.22,.84,Dip47);
    const double Tilt=Lean*.52+Settle*.093+.011*Breath;
    const FVector Hip(75.8-61.5*Sink+3.4*Lean,.65*Settle,96.2-38.25*Sink-.38*Settle);
    auto Pitch=[](double R){return FQuat(FVector::YAxisVector,R);};
    const FQuat Root=BodyToCar;
    const int32 Pelvis=Rig.Index(TEXT("pelvis"));
    const FTransform Goal(Root,Hip-Root.RotateVector(Rig.R(Pelvis)));
    Rig.Targets.Reset();
    const int32 BaseBone=Rig.Parent[Pelvis];
    Rig.Pose[BaseBone]=Rig.Bind[BaseBone]*Goal;
    Rig.Targets.Add({BaseBone,Rig.Local[BaseBone].GetRotation()});
    auto BodyBone=[&](const TCHAR* Name,FQuat T)
    {
        const int32 I=Rig.Index(Name);
        Rig.Orient(I,T*Root*Rig.Bind[I].GetRotation());
    };
    BodyBone(TEXT("pelvis"),Pitch(Tilt*.70-.028*Settle));
    BodyBone(TEXT("spine_01"),Pitch(Tilt*.76));
    BodyBone(TEXT("spine_02"),Pitch(Tilt*.87));
    BodyBone(TEXT("spine_03"),Pitch(Tilt*.94));
    BodyBone(TEXT("spine_04"),Pitch(Tilt*.99));
    BodyBone(TEXT("spine_05"),Pitch(Tilt));
    const double Glance=Settle*(.135*FMath::Sin(.62*Rest47)+.066*FMath::Sin(1.73*Rest47));
    auto Head=[&](double K){return FQuat(FVector::UpVector,Glance*K)*Pitch(Tilt*(1.-.63*K)+.109*Lean*K);};
    BodyBone(TEXT("neck_01"),Head(.31));
    BodyBone(TEXT("neck_02"),Head(.64));
    BodyBone(TEXT("head"),Head(1.));
    for(int32 S=0;S<2;++S)
    {
        const double Sign=S?1.:-1.;
        const double Slope=(Mark47.X<-6200.?.0014:7.5/3300.)*FMath::Sign(Heading47)*-1.;
        const double Lateral=Sign*14.8;
        const FQuat Turn=FQuat(FVector::XAxisVector,FMath::Atan(Slope))*
                         FQuat(FVector::UpVector,Sign*.17);
        FVector Heel(73.3+Sign*2.45,Lateral,Lateral*Slope+.12);
        if(OnMall)
        {
            const FVector Spot=Base.TransformPosition(Heel);
            FCollisionQueryParams Trace(SCENE_QUERY_STAT(BroadwaySeatContact),true,this);
            Trace.AddIgnoredActor(Hero42.Get());
            FHitResult Hit;
            if(GetWorld()->LineTraceSingleByChannel(Hit,Spot+FVector(0,0,25),Spot-FVector(0,0,25),ECC_Visibility,Trace))
                Heel.Z=Hit.ImpactPoint.Z-Base.GetLocation().Z+.12;
        }
        const FTransform Ankle=ShoeSocket47[S].Inverse()*FTransform(Turn,Heel);
        const auto& Leg=Rig.Leg[S];
        Rig.Solve(Leg,Ankle.GetLocation(),FVector(1.,Sign*.118,0.),FQuat::Identity);
        Rig.Orient(Leg.End,Ankle.GetRotation());
        const auto& Arm=Rig.Arm[S];
        const int32 Clav=Rig.Index(S?TEXT("clavicle_r"):TEXT("clavicle_l"));
        Rig.Orient(Clav,Pitch(Tilt)*Root*Rig.Bind[Clav].GetRotation());
        const FVector Knee=Rig.P(Leg.Middle);
        const FVector Free(4.+18.*Lean,Sign*(21.+4.*Lean),-6.+11.*Lean);
        const FVector Lap=FMath::Lerp(Hip,Knee,.553)+FVector(0.,Sign*3.35,14.15-.28*Sign+.15*Breath);
        const FVector Wrist=FMath::Lerp(Hip+Free,Lap,Reach);
        const FVector Finger=FMath::Lerp(FVector(.16,0.,-1.),FVector(1.,-.16*Sign,.095),Reach);
        const FVector Across=FMath::Lerp(FVector(1.,0.,0.),FVector(0.,-Sign,-.14),Reach);
        const FQuat Palm=Basis(Finger,Across)*Basis(FVector::DownVector,FVector::XAxisVector).Inverse();
        Rig.Solve(Arm,Wrist,FVector(-.84,Sign*.54,-.86),Palm);
        Rig.Curl(S,-.06+.13*Lean);
    }
    Gait->BoardPose43=Rig.Targets;
    Gait->BoardWeight43=float(W);
    const FTransform Desired=(Rig.BodyRelative.Inverse()*Goal*Base).GetRelativeTransform(GetActorTransform());
    FTransform Blended;
    Blended.Blend(Rig.Home,Desired,float(W));
    Hero42->SetActorRelativeTransform(Blended);
    const float Portrait=1.f-FMath::SmoothStep(115.f,265.f,ViewDistance);
    const double H=bFirstPerson?70.:FMath::Lerp(17.f,82.5f,Portrait);
    Boom->SetRelativeLocation(FVector((Hip.X-76.)*W,0,H-(bFirstPerson?37.:26.+11.*Portrait)*Sink));
}
