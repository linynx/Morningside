// Passenger service, included inside FTransit. Horizontal motion uses a short
// approach, two station dwells, and a 43-second trapezoidal velocity profile.
// Times are local gameplay choices, independent of the clock shown on the map.
struct FCar49
{
    USceneComponent* Body=nullptr;
    USceneComponent* Leaf[2]={};
    UBoxComponent* Floor=nullptr;
};
struct FRun49
{
    double Phase=0.,X=0.,Speed=0.,Opening=0.;
    bool Waiting=false;
    int Stop=INDEX_NONE;
    FCar49 Cars[10];
    UBoxComponent* Screen[2]={};
};
FRun49 Runs[2];
FRider49 Rider;
FVector Noise=FVector::ZeroVector;

static constexpr double First=18.,Dwell=24.,Ride=43.,Last=First+Dwell+Ride,Loop=Last+Dwell+First;
static constexpr double Accel=14.,Fast=Line49::Length/(Ride-Accel),StartBrake=Ride-Accel;
static constexpr double Slide=1.45,Pause=.76;
static double Distance49(double T)
{
    if(T<Accel)return .5*Fast/Accel*T*T;
    if(T>StartBrake)return Line49::Length-.5*Fast/Accel*(Ride-T)*(Ride-T);
    return Fast*(T-.5*Accel);
}
static void Timetable(FRun49& Run,int J)
{
    const double Time=Run.Phase;
    const int From=J==0?1:0;
    const double A=Line49::Center(From),D=Line49::Center(J),Way=Line49::Dir(J);
    Run.Stop=INDEX_NONE;
    Run.Speed=0.;
    if(Time<First)
    {
        Run.X=A-Way*56.*FMath::Square(First-Time);
        Run.Speed=112.*(First-Time);
    }
    else if(Time<First+Dwell){Run.X=A;Run.Stop=From;}
    else if(Time<Last)
    {
        const double T=Time-(First+Dwell);
        Run.X=A+Way*Distance49(T);
        Run.Speed=Fast*FMath::Clamp(FMath::Min(T,Ride-T)/Accel,0.,1.);
    }
    else if(Time<Last+Dwell){Run.X=D;Run.Stop=J;}
    else
    {
        Run.X=D+Way*56.*FMath::Square(Time-Last-Dwell);
        Run.Speed=112.*(Time-Last-Dwell);
    }
}
static UBoxComponent* Hull49(FBuilder& B,USceneComponent* Parent,FVector At,FVector Size)
{
    auto* Box=NewObject<UBoxComponent>(B.Site);
    Box->SetMobility(EComponentMobility::Movable);
    Box->SetupAttachment(Parent);
    Box->SetRelativeLocation(At);
    Box->SetBoxExtent(Size*.5);
    Box->SetCollisionProfileName(TEXT("BlockAllDynamic"));
    Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Box->SetCanEverAffectNavigation(false);
    Box->SetGenerateOverlapEvents(false);
    Box->CanCharacterStepUpOn=ECB_Yes;
    Box->RegisterComponent();
    return Box;
}
void RollingStock(FBuilder& B)
{
    using namespace Line49;
    for(int J=0;J<2;++J)
    {
        auto& Run=Runs[J];
        Run.Phase=J?6.:72.;
        const double S=Line49::Dir(J);
        // An uninterrupted edge while there is no train. Once fully berthed,
        // only the sixty matched thresholds open; between-car gaps stay closed.
        for(int Stop=0;Stop<2;++Stop)
        {
            const auto Hub=Section(Center(Stop));
            double Left=-Half;
            for(int I=9;I>=0;--I)for(int K=-1;K<=1;++K)
            {
                const double X=BodyX(I)+512.*K;
                B.Block(Hub+FVector((Left+X-61.)*.5,S*(Edge+8.),151.),{X-61.-Left,16.,314.});
                Left=X+61.;
            }
            B.Block(Hub+FVector((Left+Half)*.5,S*(Edge+8.),151.),{Half-Left,16.,314.});
            Run.Screen[Stop]=Hull49(B,B.Site->GetRootComponent(),
                Origin+Hub+FVector(0,S*(Edge+8.),151.),{2.*Half,16.,314.});
        }
        B.Flush();
        B.Moving=true;
        for(int I=0;I<10;++I)
        {
            FCar49& Car=Run.Cars[I];
            Car.Body=Pivot(B,Section(Center(J))+FVector(BodyX(I)*S,Radius*S,0.));
            B.Parent=Car.Body;
            BuildCar48(B,I,Line49::Dir(J));
            Cabin49(B,I,Line49::Dir(J));
            // A true movable primitive supplies CharacterMovement's base.
            // Side skins, seat blocks, end partitions and doors move with it.
            Car.Floor=Hull49(B,Car.Body,{0.,9.,Landing-7.},{1488.,260.,14.});
            B.Block({0,0,228.},{1492,242,16});
            B.Block({0,-121.,107.},{1492,14,224});
            for(const auto& Band:{FVector2D(-746.,-573.),FVector2D(-451.,-61.),
                                  FVector2D(61.,451.),FVector2D(573.,746.)})
                B.Block({(Band.X+Band.Y)*.5,121.,107.},{Band.Y-Band.X,14,224});
            for(double X:{-512.,0.,512.})B.Block({X,121.,209.},{123.,14.,29.});
            for(double H:{-1.,1.})
            {
                B.Block({H*735.,0,105.},{16,238,218});
                const bool Full=FullCab(I,H);
                B.Block({H*682.,Full?0.:H*79.5,105.},{95.,Full?230.:69.,218.});
                for(double Y:{-1.,1.})
                {
                    B.Block({H*256.,Y*86.,46.},{379.,59.,89.});
                    const double End=Full||Y==H?635.:728.;
                    B.Block({H*(578.+End)*.5,Y*86.,46.},{End-578.,59.,89.});
                    for(double X:{70.,442.,584.})
                        B.Block({X*H,Y*60.,111.},{5.,6.,211.});
                }
            }
            // Generous, localized fill avoids the yellow platform glare.
            for(int K=-1;K<=1;++K)B.Lamp({K*490.,0,186.},8.6,374.,FColor(251,242,221),270.);
            B.Flush();
            for(int K=0;K<2;++K)
            {
                auto* Leaf=NewObject<USceneComponent>(B.Site);
                Leaf->SetMobility(EComponentMobility::Movable);
                Leaf->SetupAttachment(Car.Body);
                Leaf->RegisterComponent();
                Car.Leaf[K]=Leaf;
                B.Parent=Leaf;
                const int H=K?1:-1;
                BuildLeaves49(B,H);
                for(double X:{-512.,0.,512.})
                    B.Block({X+31*H,119.5,96.},{62.,6.,192.});
                B.Flush();
            }
        }
        B.Moving=false;
        B.Parent=B.Site->GetRootComponent();
        Timetable(Run,J);
    }
}
static void PositionCars(FRun49& Run,int J)
{
    using namespace Line49;
    const double Way=Line49::Dir(J);
    for(int I=0;I<10;++I)
    {
        const double X=Run.X+Way*BodyX(I);
        const auto Centerline=Section(X);
        const FVector Tangent=(Section(X+555.)-Section(X-555.))*Way;
        FCar49& Car=Run.Cars[I];
        Car.Body->SetRelativeLocationAndRotation(Origin+Centerline+FVector(0,Way*Radius,0),
            Tangent.Rotation(),false,nullptr,ETeleportType::None);
        for(int K=0;K<2;++K)Car.Leaf[K]->SetRelativeLocation(FVector((K?62.:-62.)*Run.Opening,0,0));
    }
    for(int Stop=0;Stop<2;++Stop)
    {
        const bool CanCross=Run.Stop==Stop&&Run.Opening>.97;
        const auto Wanted=CanCross?ECollisionEnabled::NoCollision:ECollisionEnabled::QueryOnly;
        if(Run.Screen[Stop]->GetCollisionEnabled()!=Wanted)Run.Screen[Stop]->SetCollisionEnabled(Wanted);
    }
}
FVector Operate(double Dt,const FVector& P,bool Foot,bool Wait)
{
    using namespace Line49;
    const auto Grade=Section(P.X);
    const double E=P.Y-Grade.Y,Z=P.Z-Grade.Z;
    const bool Below=Foot&&P.X>Cathedral-8270.&&P.X<Columbia+8270.&&FMath::Abs(E)<2020.&&Z>-164.;
    FVector Mix=FVector::ZeroVector;
    Rider=FRider49();
    Noise=FVector::ZeroVector;
    if(Below)
    {
        const double Cover=P.X<EndB?524.:(P.X<-4900.&&E>1040.?592.:728.);
        Mix.X=FMath::SmoothStep(0.,271.,Cover-Z);
    }
    const int NearStop=P.X<(Columbia+Cathedral)*.5?1:0;
    for(int J=0;J<2;++J)
    {
        auto& Run=Runs[J];
        const double S=Line49::Dir(J);
        const bool Local=Below&&S*E>188.&&Z<172.;
        const bool Stand=Local&&OnPlatform(P)&&S*E<1035.;
        const int I=FMath::Clamp(FMath::RoundToInt(4.5-S*(P.X-Run.X)/Pitch),0,9);
        const double X=S*(P.X-Run.X)-BodyX(I),Y=S*E-Radius;
        const bool InCar=Local&&FMath::Abs(X)<746.&&Y>-125.&&Y<131.;
        const bool InPortal=Local&&Run.Stop>=0&&Y>78.&&Y<Edge+16.+31.-Radius&&
            FMath::Abs(X-512.*FMath::Clamp(FMath::RoundToInt(X/512.),-1,1))<67.;
        const bool Final=Run.Stop==J;
        const double OpenAt=Final?Last:First;
        const double CloseAt=OpenAt+Dwell-Pause-Slide;
        // The conductor waits for a clear threshold and, at the end of the
        // modelled leg, for the player to alight. Never move an occupied
        // consist into the off-stage reset, or push someone onto the tracks.
        const bool WasHeld=Run.Waiting;
        Run.Waiting=Run.Stop!=INDEX_NONE&&(InPortal||(InCar&&Final))&&
            Run.Phase+Dt>=CloseAt-.04&&Run.Opening>.97;
        const double Old=Run.Opening;
        const bool Skip=Stand&&!InCar&&NearStop!=J&&Run.Stop!=NearStop&&
            FMath::Abs(Run.X-Center(NearStop))>16600.&&Run.Phase>First+Dwell;
        if(Wait&&Skip)Run.Phase=First-12.;
        // Restore a short, fully-open dwell only once the doorway clears.
        // Both phases are stationary, so this never rewinds a moving car.
        else if(WasHeld&&!Run.Waiting)Run.Phase=CloseAt-2.25;
        if(Run.Waiting)Run.Phase=CloseAt-.04;
        else Run.Phase=FMath::Fmod(Run.Phase+Dt,Loop);
        Timetable(Run,J);
        const double Since=Run.Phase-(Run.Stop==J?Last:First);
        Run.Opening=Run.Stop<0?0.:FMath::SmoothStep(0.,Slide,FMath::Min(Since,Dwell-Since)-Pause);
        PositionCars(Run,J);
        const double Gap=FMath::Max(FMath::Abs(P.X-Run.X)-7740.,0.);
        const double Near=Mix.X/(1.+FMath::Square(Gap/1500.)+FMath::Square(Y/839.)+FMath::Square(Z/298.));
        Mix.Y+=Near*FMath::Clamp(Run.Speed/Fast,0.,1.);
        if(Run.Phase<First||(Run.Phase>Last-Accel&&Run.Phase<Last))
            Mix.Z+=Near*FMath::SmoothStep(0.,140.,Run.Speed)*(1.-FMath::SmoothStep(190.,770.,Run.Speed));
        if(!Local)continue;
        Noise={InCar?1.:0.,Near>.28?FMath::Sign(Run.Opening-Old):0.,FMath::Min(1.,Run.Speed/Fast)};
        if(!Stand&&!InCar)continue;
        Rider.Active=true;
        Rider.Track=J;
        Rider.Stop=NearStop;
        Rider.CanWait=Skip;
        Rider.Car=I;
        Rider.LocalX=X;
        Rider.LocalY=Y;
        Rider.Inside=InCar;
        Rider.Leaf=Run.Opening;
        Rider.Holding=Run.Waiting;
        Rider.Speed=Run.Speed;
        Rider.Through=Run.Stop==NearStop&&Run.Opening>.97;
        Rider.Terminal=J==NearStop&&Run.Stop==J;
        Rider.Meters=FMath::Abs(Run.X-Center(J))*.01;
        const double Due=NearStop==J?Last:First;
        Rider.Seconds=Run.Stop==NearStop?FMath::Max(0.,Dwell-Pause-Slide-Since):
            FMath::Fmod(Due-Run.Phase+Loop,Loop);
        if(InCar&&Run.Stop==INDEX_NONE)Rider.Seconds=FMath::Max(0.,Last-Run.Phase);
        const double Row=S*(P.X-Center(NearStop)),At=BodyX(FMath::Clamp(FMath::RoundToInt(4.5-Row/Pitch),0,9));
        Rider.Ahead=Origin+Section(Center(NearStop))+FVector(S*(At+512.*FMath::Clamp(FMath::RoundToInt((Row-At)/512.),-1,1)),S*662.,0.);
    }
    return Mix;
}
