#include "Campus.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
#include "UObject/ConstructorHelpers.h"

AVisitor::AVisitor()
{
    PrimaryActorTick.bCanEverTick = true;
    GetCapsuleComponent()->InitCapsuleSize(31, 87);
    bUseControllerRotationYaw = false;
    auto* MotionControl = GetCharacterMovement();
    MotionControl->bOrientRotationToMovement = true;
    MotionControl->RotationRate = FRotator(0, 645, 0);
    MotionControl->MaxWalkSpeed = 310;
    MotionControl->JumpZVelocity = 450;
    MotionControl->MaxStepHeight = 43;
    MotionControl->AirControl = .36f;
    MotionControl->BrakingDecelerationFlying = 4200;
    MotionControl->MaxAcceleration = 3450;
    MotionControl->MaxFlySpeed = 1350;

    Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Camera boom"));
    Boom->SetupAttachment(GetRootComponent());
    Boom->SetRelativeLocation(FVector(0, 0, 67));
    Boom->TargetArmLength = ViewDistance;
    Boom->ProbeSize = 11;
    Boom->bUsePawnControlRotation = true;
    View = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
    View->SetupAttachment(Boom, USpringArmComponent::SocketName);
    View->FieldOfView = 83;
    View->bUsePawnControlRotation = false;
    CreateFigure();
}

// An original articulated student built from the engine's centimetre-scaled
// primitives. All clothing, headgear and joints move with their own parents.
void AVisitor::CreateFigure()
{
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Ball(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Block(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Tube(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Base(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    int32 Serial = 0;
    auto Joint = [&](USceneComponent* Parent, FVector P)
    {
        auto* Pivot = CreateDefaultSubobject<USceneComponent>(*FString::Printf(TEXT("Pivot_%02d"), ++Serial));
        Pivot->SetupAttachment(Parent);
        Pivot->SetRelativeLocation(P);
        return Pivot;
    };
    auto Part = [&](USceneComponent* Parent, UStaticMesh* Shape, FVector P, FVector Size, const TCHAR* Color)
    {
        auto* Piece = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Part_%02d"), ++Serial));
        Piece->SetupAttachment(Parent);
        Piece->SetRelativeLocation(P);
        Piece->SetRelativeScale3D(Size / 100.);
        Piece->SetStaticMesh(Shape);
        Piece->SetMaterial(0, Base.Object);
        Piece->SetCollisionProfileName(TEXT("NoCollision"));
        Piece->SetCanEverAffectNavigation(false);
        Piece->ComponentTags.Add(FName(Color));
        return Piece;
    };
    const TCHAR* Denim = TEXT("253952"), *Coat = TEXT("428BC6"), *Trim = TEXT("E9F1E4");
    const TCHAR* Skin = TEXT("BC7959"), *Hair = TEXT("241E25"), *Pack = TEXT("B6552F");

    Figure = Joint(GetRootComponent(), FVector(0, 0, -87));
    Part(Figure, Ball.Object, {0,0,88}, {27,38,29}, Denim);
    Part(Figure, Ball.Object, {0,0,112}, {30,46,63}, Coat);
    Part(Figure, Tube.Object, {0,0,100}, {26,38,27}, Coat);
    Part(Figure, Tube.Object, {0,0,88}, {27,38,4}, Denim);
    Part(Figure, Ball.Object, {-4,0,132}, {34,48,23}, Coat);
    Part(Figure, Tube.Object, {1,0,140}, {16,16,15}, Skin);
    Part(Figure, Ball.Object, {1,0,154}, {24,23,29}, Skin);
    Part(Figure, Ball.Object, {-2,0,159}, {26,26,27}, Hair);
    Part(Figure, Ball.Object, {-2,0,166}, {27,28,18}, Denim);
    Part(Figure, Ball.Object, {9,0,163}, {23,26,3}, Denim);
    Part(Figure, Ball.Object, {-17,0,112}, {21,35,47}, Pack);
    Part(Figure, Block.Object, {-19,0,110}, {13,30,32}, Pack);
    Part(Figure, Ball.Object, {-25,0,104}, {11,27,19}, TEXT("813F29"));
    Part(Figure, Block.Object, {-27,0,119}, {2,9,5}, Trim);
    for (int32 Side : {-1,1})
    {
        Part(Figure, Ball.Object, {12, Side*4.7, 155}, {2,2,2.8}, Hair);
        Part(Figure, Ball.Object, {-0.5, Side*11.2, 152}, {4,4,6}, Skin);
        Part(Figure, Ball.Object, {2, Side*14., 122}, {25,5,42}, Denim);
        auto* Arm = Joint(Figure, {0, Side*20., 128});
        Arms.Add(Arm);
        Part(Arm, Ball.Object, {0,0,-11}, {15,15,37}, Coat);
        Part(Arm, Tube.Object, {0,0,-14}, {14,14,4}, Trim);
        auto* Elbow = Joint(Arm, {0,0,-26});
        Elbows.Add(Elbow);
        Part(Elbow, Ball.Object, {0,0,-9}, {13,13,31}, Coat);
        Part(Elbow, Tube.Object, {0,0,-21}, {11,11,6}, Denim);
        Part(Elbow, Ball.Object, {0,0,-26}, {10,9,12}, Skin);
        auto* Leg = Joint(Figure, {0, Side*9.4, 86});
        Thighs.Add(Leg);
        Part(Leg, Tube.Object, {0,0,-19}, {17,17,39}, Denim);
        auto* Knee = Joint(Leg, {0,0,-39});
        Knees.Add(Knee);
        Part(Knee, Ball.Object, {0,0,0}, {17,17,17}, Denim);
        Part(Knee, Tube.Object, {0,0,-18}, {14,14,37}, Denim);
        Part(Knee, Tube.Object, {0,0,-37}, {12,12,8}, Trim);
        Part(Knee, Ball.Object, {4,0,-41}, {26,14,12}, Trim);
        Part(Knee, Block.Object, {4,0,-45}, {23,13,3}, TEXT("684030"));
    }
}

void AVisitor::BeginPlay()
{
    Super::BeginPlay();
    Game = GetWorld()->GetAuthGameMode<ACampusGameMode>();
    Classic53=FParse::Param(FCommandLine::Get(),TEXT("Classic53"));
    TMap<FName, UMaterialInstanceDynamic*> Palette;
    TInlineComponentArray<UStaticMeshComponent*> Parts(this);
    for (auto* Part : Parts)
    {
        if (!Part->ComponentTags.Num()) continue;
        FName Tag = Part->ComponentTags[0];
        auto*& Mat = Palette.FindOrAdd(Tag);
        if (!Mat)
        {
            Mat = UMaterialInstanceDynamic::Create(Part->GetMaterial(0), this);
            FColor Shade = FColor::FromHex(Tag.ToString());
            if (StudentIndex >= 0)
            {
                const FColor Coats[] = {{162,72,41}, {55,87,66}, {42,55,75}, {214,174,105}, {224,211,200}, {108,54,64}};
                const FColor Skin[] = {{123,78,54}, {223,161,107}, {234,194,147}, {192,118,81}};
                if (Tag == TEXT("428BC6")) Shade = Coats[StudentIndex % 6];
                if (Tag == TEXT("BC7959")) Shade = Skin[StudentIndex % 4];
                if (Tag == TEXT("B6552F")) Shade = Coats[(StudentIndex + 2) % 6];
            }
            Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(Shade));
        }
        Part->SetMaterial(0, Mat);
    }
    if (StudentIndex >= 0)
    {
        SetActorEnableCollision(false);
        GetCharacterMovement()->DisableMovement();
        View->Deactivate();
        Boom->SetComponentTickEnabled(false);
        return;
    }
    if (Game && Game->Problem.IsEmpty()) TravelTo(Game->FirstPlace);
    else SetDrone(true);
    if (Game && Game->Buildings.Num() >= 10) CreateStreetLife();
    if (Cars.Num() && FParse::Param(FCommandLine::Get(), TEXT("CampusCab"))) { TravelTo(6); ToggleTaxi(); }
    FParse::Value(FCommandLine::Get(), TEXT("CampusShot="), ShotPath);
    if (FParse::Param(FCommandLine::Get(), TEXT("CampusTour")))
    {
        FramesDirectory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Tour"));
        FParse::Value(FCommandLine::Get(), TEXT("TourPath="), FramesDirectory);
        IFileManager::Get().MakeDirectory(*FramesDirectory, true);
    }
    bTesting = FParse::Param(FCommandLine::Get(), TEXT("CampusTest"));

    if ((!Game || !Game->Problem.IsEmpty()) && (bTesting || !ShotPath.IsEmpty() || !FramesDirectory.IsEmpty()))
    {
        FPlatformMisc::RequestExit(false);
        return;
    }
    bShowMap = FParse::Param(FCommandLine::Get(), TEXT("CampusMap"));
    bShowHud = !FParse::Param(FCommandLine::Get(), TEXT("CampusClean"));
    if (FParse::Param(FCommandLine::Get(), TEXT("CampusFirst")))
    {
        bFirstPerson=true;
        TravelTo(Game->FirstPlace);
    }
    if (bShowMap && Game && Game->Buildings.Num()) Selected = 0;
    int32 Lens35 = 0;
    if (FParse::Value(FCommandLine::Get(), TEXT("HeightsCamera="),Lens35) && Lens35>0)
        Lookout35(Lens35);
    FParse::Value(FCommandLine::Get(),TEXT("Reel36="),Reel36);
    FParse::Value(FCommandLine::Get(),TEXT("Gallery36="),Gallery36);
    Boot37();
    Boot38();
    if(FParse::Param(FCommandLine::Get(),TEXT("Choir39")))Lookout35(14);
    FParse::Value(FCommandLine::Get(),TEXT("Album39="),Album39);
    Verify39=FParse::Param(FCommandLine::Get(),TEXT("Check39"));
    Profiling39=FParse::Param(FCommandLine::Get(),TEXT("Profile39"));
    Fast39=FParse::Param(FCommandLine::Get(),TEXT("Fast39"));
    Run39=!FParse::Param(FCommandLine::Get(),TEXT("Freeze39"));
    Target39=Game->Hour39;
    if(!Album39.IsEmpty()){bFirstPerson=true;Run39=false;Visit38(16);}
    Boot42();
    if(FParse::Param(FCommandLine::Get(),TEXT("CabNight53"))){
        Game->Hour39=Target39=20.85;Run39=false;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("Curb53")))Begin53();
    if(FParse::Value(FCommandLine::Get(),TEXT("Ride49="),RidePath49)&&!RidePath49.IsEmpty())
    {
        IFileManager::Get().MakeDirectory(*RidePath49,true);
        Run39=false;
        bShowHud=FParse::Param(FCommandLine::Get(),TEXT("RideHUD"));
    }
    if(FParse::Value(FCommandLine::Get(),TEXT("Survey48="),Survey48)&&!Survey48.IsEmpty())
    {
        IFileManager::Get().MakeDirectory(*Survey48,true);
        Run39=false;
        bShowHud=false;
    }
    FParse::Value(FCommandLine::Get(),TEXT("CheckDoors46="),CheckPath46);
    FParse::Value(FCommandLine::Get(),TEXT("CheckSeat47="),BenchPath47);
    if(FParse::Value(FCommandLine::Get(),TEXT("Survey46="),Survey46) && !Survey46.IsEmpty())
    {
        IFileManager::Get().MakeDirectory(*Survey46,true);
        Run39=false;
        bShowHud=false;
    }

    if (!FParse::Param(FCommandLine::Get(),TEXT("nosound")) || (!RidePath49.IsEmpty()&&FParse::Param(FCommandLine::Get(),TEXT("Audio53"))) || !Proof37.IsEmpty() || !Movie38.IsEmpty()) StartAmbience();
    if (bTesting && Game)
    {
        Game->ValidateScene();
        if (Game->District.Enabled()) TestFailures+=Game->District.Validate();
        const FVector Initial = GetActorLocation();
        int32 Supported = 0;
        for (int32 I=0; I<Game->Places.Num(); ++I)
        {
            const auto& P = Game->Places[I];
            const FVector Spawn = P.Feet + FVector(0,0,91);
            SetActorLocation(Spawn, false, nullptr, ETeleportType::TeleportPhysics);
            FFindFloorResult FloorResult;
            GetCharacterMovement()->FindFloor(Spawn, FloorResult, false);
            if (FloorResult.IsWalkableFloor() && !FloorResult.HitResult.bStartPenetrating) ++Supported;
            else
            {
                ++TestFailures;
                UE_LOG(LogTemp, Warning, TEXT("Campus motor test failed %d: %s"), I, *P.Name);
            }
        }
        SetActorLocation(Initial,false,nullptr,ETeleportType::TeleportPhysics);
        UE_LOG(LogTemp, Display, TEXT("Campus walkable floor sweeps: %d/%d"), Supported, Game->Places.Num());
    }
}

// V36. Optional 35 mm-equivalent study cameras in local survey coordinates.
// The same routine serves still capture and interactive free flight.
void AVisitor::Lookout35(int32 Which)
{
    if (bDriving || bShowMap || !GetController()) return;
    struct FCue { double X,Y,Z, AimX,AimY,AimZ, Lens; int32 Ground; };
    static constexpr FCue Cues[] = {
        {322.,-242.,36.4,303.,-229.,30.8,35.,18},
        {324.,-170.,40.5,299.,-188.,32.4,36.,18},
        {337.,-152.,54.5,292.,-208.,26.8,33.,18},
        {308.,-213.,43.5,291.3,-192.7,34.8,29.,18},
        {138.,-344.,26.,168.,-329.,17.,28.,17},
        {282.,-242.,20.,266.,-271.,4.,31.,20},
        {248.806,-255.82,.06,248.806,-263.1,.76,22.,19},
        {251.56,-258.83,.17,248.70,-262.97,-.05,33.,19},
        {267.85,-256.1,-.27,267.85,-281.,5.,23.,20},
        {149.80,-247.0,1.02,175.,-265.,13.,24.,21},
        {233.,-250.,.48,211.,-263.,16.5,24.,21},
        {309.,-241.,15.,279.,-271.,12.,36.,20},
        {269.20,-272.32,1.93,268.50,-288.,10.,22.,20},
        {395.,-309.,12.,316.,-328.,21.,30.,20},
        {371.,-330.,3.1,341.4,-329.,10.,26.,20},
        {351.,-318.,30.,326.,-326.,27.,39.,20},
        {315.1,-208.56,-1.755,305.,-208.7,-.086,20.,18},
        {312.,-208.83,-1.635,307.83,-205.7,-.46,22.,18}
    };
    constexpr int32 Total = static_cast<int32>(sizeof(Cues)/sizeof(Cues[0]));
    LookoutIndex35 = ((Which - 1 + Total) % Total) + 1;
    const auto& C = Cues[LookoutIndex35-1];
    GroundIndex35=C.Ground;
    const FVector Eye(C.Y*100.,C.X*100.,C.Z*100.);
    const FVector Aim(C.AimY*100.,C.AimX*100.,C.AimZ*100.);
    const FRotator Angle=(Aim-Eye).Rotation();
    SetDrone(true);
    SetActorLocationAndRotation(Eye-FVector(0,0,70.),FRotator(0,Angle.Yaw,0),
        false,nullptr,ETeleportType::TeleportPhysics);
    GetController()->SetControlRotation(Angle);
    View->FieldOfView = static_cast<float>(2.*FMath::RadiansToDegrees(FMath::Atan(18./C.Lens)));
    UE_LOG(LogTemp, Display, TEXT("Heights camera %d / %d, position %s, pitch %.4f yaw %.4f, lens %.0f"),
        LookoutIndex35, Total, *Eye.ToString(), Angle.Pitch, Angle.Yaw, C.Lens);
}




// UE centimetres (north, east, height). Follow the footway using the same
// walking input, accelerations, capsule and floor solver as manual movement.
namespace
{
const FVector Drum36(-26305.7,24880.6,-160.);
const FVector2D Path36[] = {
    {-25810.,17150.}, {-25845.,18030.}, {-25845.,19400.}, {-25845.,21390.},
    {-25845.,22800.}, {-25845.,24270.}, {-25848.,24650.},
    {-25982.,24880.6}, {-25845.,25134.}, {-25845.,26070.},
    {-25865.,26800.}, {-25948.,26946.}, {-26212.,26946.},
    {-26456.,26946.}, {-27291.,26946.}, {-27580.,26946.}
};
constexpr int32 RouteStops36=UE_ARRAY_COUNT(Path36);
}

void AVisitor::Turn36()
{
    if(!bDoorNear36 || bTurning36 || !Game->Hub36) return;
    bArmed36=false;
    bTurning36=true;
    DoorTime36=0;
    ++DoorTurns36;
    UE_LOG(LogTemp,Display,TEXT("113th door start cycle %d, pawn %s"),DoorTurns36,*GetActorLocation().ToString());
}

void AVisitor::Entrance36(float Dt)
{
    const FVector P=GetActorLocation();
    const double D=FVector::Dist2D(Drum36,P);
    bDoorNear36=!bDrone && !bDriving && D<850. && P.X>-26210. &&
        FMath::Abs(P.Z-EyeHeight-Drum36.Z)<130. && GetCharacterMovement()->IsMovingOnGround();
    if (D>875. || bDrone || bDriving) bArmed36=true;
    if (bDoorNear36 && bArmed36 && D<420. && FMath::Abs(P.Y-Drum36.Y)<182.) Turn36();
    if (!bTurning36) return;
    DoorTime36=FMath::Min(4.,DoorTime36+Dt);
    const double T=DoorTime36*.25;
    // Each 120 degree move ends at the same arrangement of identical leaves.
    // Acceleration and velocity are zero at either end.
    const double Theta=-120.*T*T*T*(10.+T*(-15.+6.*T));
    if(DoorTime36>=4.)
    {
        bTurning36=false;
        UE_LOG(LogTemp,Display,TEXT("113th door indexed %.2f degrees, %.3f s"),Theta,DoorTime36);
    }
    Game->Hub36->SetRelativeRotation(FRotator(0,bTurning36?Theta:0.,0.));
}

TConstArrayView<FVector2D> AVisitor::SurveyWalk36() const
{
    return MakeArrayView(Path36);
}

void AVisitor::Route36(bool Reverse)
{
    if(WalkTarget36>=0)
    {
        WalkTarget36=-1;
        Announce(TEXT("Walk stopped"));
        return;
    }
    const FVector2D Here(GetActorLocation());
    int32 I=-1;
    double D=700.;
    for (int32 K=1;K<RouteStops36;++K)
    {
        const auto A=Path36[K-1],V=Path36[K]-A;
        const auto T=FMath::Clamp(((Here-A)|V)/V.SizeSquared(),0.,1.);
        const auto Delta=(Here-(A+T*V)).Size();
        if(Delta>=D) continue;
        D=Delta;
        I=Reverse?K-1:K;
    }
    if(I<0 || !GetCharacterMovement()->IsMovingOnGround())
    {
        Announce(TEXT("O   Go to West 113th Street"));
        return;
    }
    if(Here.X>-25730. && FMath::Abs(Here.Y-24880.)<190.) I=7;
    if((Here-Path36[Reverse?0:RouteStops36-1]).Size()<120.)
    {
        Announce(Reverse ? TEXT("B   Walk up to the transept") : TEXT("N   Return to Amsterdam Avenue"));
        return;
    }
    WalkTarget36=I;
    WalkSign36=Reverse?-1:1;
    bArrived36=false;
    RouteMeters36=0;
    LastWalk36=Here;
    Pause36=0;
    Recover36=0;
    RouteAir36=0;
    StepSurveys36=0;
    Stuck36=0;
    Announce(Reverse?TEXT("Return along West 113th Street"):TEXT("West 113th Street to the north transept"));
}

void AVisitor::Walk36(APlayerController* PC,float Dt)
{
    if(WalkTarget36<0) return;
    auto* Motor=GetCharacterMovement();
    const FVector2D Here(GetActorLocation());
    const double Arc=(Here-LastWalk36).Size();
    LastWalk36=Here;
    RouteMeters36+=Arc*.01;
    if(Here.X<-26456.) StepSurveys36++;
    if(Motor->IsFalling()) ++RouteAir36;
    auto Delta=Path36[WalkTarget36]-Here;
    const auto Remaining=Delta.Size();
    const bool bApproach=WalkTarget36==7;
    const bool bSteps=WalkTarget36>=12;
    const bool bFast=PC->IsInputKeyDown(EKeys::LeftShift)||PC->IsInputKeyDown(EKeys::RightShift);
    const bool bStop=WalkTarget36==(WalkSign36<0?0:RouteStops36-1);
    if (Remaining < ((bApproach||bStop)?18.:49.))
    {
        UE_LOG(LogTemp,Display,TEXT("113th walk node %d at %s"),WalkTarget36,*GetActorLocation().ToString());
        Stuck36=0;
        if(bApproach) Pause36=4.15;
        WalkTarget36+=WalkSign36;
        if(WalkTarget36<0 || WalkTarget36==RouteStops36)
        {
            Motor->StopMovementImmediately();
            WalkTarget36=-1;
            bArrived36=true;
            Announce(WalkSign36<0?TEXT("Amsterdam Avenue"):TEXT("North transept"));
            return;
        }
        Delta=Path36[WalkTarget36]-Here;
    }
    FVector Aim(Delta.X,Delta.Y,0);
    if(Pause36>0. || WalkTarget36==7) Aim=Drum36-GetActorLocation();
    FRotator Facing=Aim.Rotation();
    Facing.Pitch=(Pause36>0.||WalkTarget36==7)?6.: (WalkTarget36>=10?(WalkSign36<0?-16.:20.):(WalkTarget36<6?11.:2.));
    if(WalkTarget36<6) Facing.Yaw+=14.*WalkSign36;
    if(Recover36<=0.) PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Facing,Dt,3.9));
    Recover36=FMath::Max(0.,Recover36-Dt);
    if(Pause36>0.)
    {
        Motor->StopMovementImmediately();
        Pause36=FMath::Max(0.,Pause36-Dt);
        return;
    }
    const double Speed=bSteps?(bFast?262.:149.):(bFast?484.:182.);
    Motor->MaxWalkSpeed=FMath::Min(Speed,FMath::Max(79.,Delta.Size()*2.9));
    Motor->MaxAcceleration=2750;
    AddMovementInput(FVector(Delta.X,Delta.Y,0.).GetSafeNormal(),1.f);
    if(Arc<12.*Dt) Stuck36+=Dt;else Stuck36=0.;
    if(Stuck36>1.1)
    {
        UE_LOG(LogTemp,Warning,TEXT("113th route interrupted at node %d, %s"),WalkTarget36,*GetActorLocation().ToString());
        WalkTarget36=-1;
        Announce(TEXT("Path blocked. WASD   Continue on foot"));
    }
}


// Absorb discontinuous stair risers in first-person camera space. The
// character itself remains on the actual Chaos floor and never floats.
void AVisitor::Pace36(float Dt)
{
    if (bDrone || bDriving || !bFirstPerson || !Reel36.IsEmpty())
    {
        bPaceValid36=false;
        return;
    }
    const FVector Here=GetActorLocation();
    // A moving rail floor changes world position even when standing still.
    const double Dist=Game&&Game->Rider49.Inside?GetVelocity().Size2D()*Dt:FVector::Dist2D(Here,LastPace36);
    const bool Feet=GetCharacterMovement()->IsMovingOnGround();
    if(!bPaceValid36 || Dist>76. || FMath::Abs(Here.Z-LastPace36.Z)>54. || !Feet)
    {
        SmoothedZ36=Here.Z;
        BodyAmplitude36=0;
        Phase36=0;
    }
    else
    {
        SmoothedZ36+=FMath::Clamp((Here.Z-SmoothedZ36)*(1.-FMath::Exp(-13.*Dt)),-18.,18.);
        const double StepLength=FMath::Clamp(53.+GetVelocity().Size2D()*.105,55.,116.);
        Phase36=FMath::Fmod(Phase36+Dist*UE_DOUBLE_PI/StepLength,2.*UE_DOUBLE_PI);
        BodyAmplitude36+=(FMath::Clamp(GetVelocity().Size2D()/230.,0.,1.)-BodyAmplitude36)*(1.-FMath::Exp(-11.*Dt));
    }
    LastPace36=Here;
    bPaceValid36=Feet;
    const double RiseOverStep=FMath::Clamp(SmoothedZ36-Here.Z,-12.,12.);
    const double Sway=.76*FMath::Sin(Phase36)*BodyAmplitude36;
    const double Lift=1.18*FMath::Cos(Phase36*2.)*BodyAmplitude36;
    Boom->SetRelativeLocation(FVector(0.,Sway,70.+RiseOverStep+Lift));
}

// Native offline camera rail and four-second rotor demonstration. The world
// continues to tick at a fixed dt. Angles are always derived from 3-D targets.
void AVisitor::Cinema36()
{
    const int F=ReelFrame36++;
    if(F>=410)
    {
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (F==30)
    {
        DoorTime36=0.; bTurning36=true;
        UE_LOG(LogTemp,Display,TEXT("113th reel animation start"));
    }
    auto Smooth36=[](double X)
    {
        const double T=FMath::Clamp(X,0.,1.);
        return T*T*(3.-2.*T);
    };
    auto Lerp36=[](FVector A,FVector B,double U){return (A+(B-A)*U);};
    FVector Eye,Aim;
    double Lens;
    if(F<168)
    {
        const double T=Smooth36(F/168.);
        Eye=Lerp36({250.14,-254.93,.18},{247.87,-259.38,-.08},T);
        Aim=Lerp36({248.80,-263.34,.80},{248.81,-263.1,-.03},T);
        Lens=24.+7.*T;
    }
    else if(F<275)
    {
        const double T=Smooth36((F-176.)/99.);
        Eye=Lerp36({160.,-243.,1.42},{186.,-246.,2.9},T);
        Aim=Lerp36({187.,-268.,12.},{207.,-268.,13.},T);
        Lens=22.;
    }
    else
    {
        const double T=Smooth36((F-287.)/106.);
        Eye=Lerp36({268.25,-251.,.68},{269.36,-272.17,3.37},T);
        Aim=Lerp36({267.97,-281.,6.2},{268.59,-281.3,9.4},T);
        Lens=22.;
    }
    FVector W(Eye.Y*100.,Eye.X*100.,Eye.Z*100.);
    FVector Z(Aim.Y*100.,Aim.X*100.,Aim.Z*100.);
    const FRotator Angle=(Z-W).Rotation();
    if(!bDrone) SetDrone(true);
    SetActorLocationAndRotation(W-FVector(0,0,70.),FRotator(0,Angle.Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    GetController()->SetControlRotation(Angle);
    View->FieldOfView=static_cast<float>(2.*FMath::RadiansToDegrees(FMath::Atan(18./Lens)));
    if(F>=0 && F<395)
    {
        if(F%15==0) UE_LOG(LogTemp,Display,TEXT("113th reel frame %d, eye %s, door %.3f"),F,*W.ToString(),Game->Hub36->GetRelativeRotation().Yaw);
        FScreenshotRequest::RequestScreenshot(Reel36 / FString::Printf(TEXT("native-%04d.png"),F),false,false);
    }
}

void AVisitor::Album36()
{
    const int32 T=ReelFrame36++;
    if(T<0) return;
    const int32 Group=T/36, Frame=T%36;
    if(Group>=18)
    {
        FPlatformMisc::RequestExit(false);
        return;
    }
    const bool Air=Group<13;
    const int32 Id=Air?1+Group:17+Group-13;
    if(Frame==0)
    {
        if(Air)Lookout35(Id);else TravelTo(Id);
    }
    if(Frame==32)
    {
        const FString Stem=FString::Printf(TEXT("%s-%d"),Air?TEXT("Sky"):TEXT("Street"), Id);
        UE_LOG(LogTemp,Display,TEXT("113th photo %s / %s / %s / %.4f"),*Stem,
            *View->GetComponentLocation().ToString(), *View->GetComponentRotation().ToString(), View->FieldOfView);
        FScreenshotRequest::RequestScreenshot(Gallery36 / (Stem+TEXT(".png")),false,false);
    }
}


void AVisitor::SetView()
{
    if (Hero42 && !(Board43&&Mode37>=2&&Mode37<=5))
        Hero42->SetActorHiddenInGame(bFirstPerson || bDrone || bDriving);
    if (bDriving)
    {
        Boom->TargetArmLength = bFirstPerson ? 0 : (Mode37?585:805);
        Boom->bDoCollisionTest = !bFirstPerson;
        Boom->SetRelativeLocation(bFirstPerson ? (Borrowed36==INDEX_NONE ? FVector(106, -34, 70):FVector(25,-36,27)) : FVector(0, 0, 98));
        View->FieldOfView = 79;
        Figure->SetHiddenInGame(true, true);
        return;
    }
    const bool bNear = bDrone || bFirstPerson;
    Boom->TargetArmLength = bNear ? 0 : ViewDistance;
    Boom->bDoCollisionTest = !bNear;
    Boom->SetRelativeLocation(FVector(0, 0, bNear ? 70 : 83));
    View->FieldOfView = bNear ? 91 : 83;
    Figure->SetHiddenInGame(bNear || Driver37.IsValid() || HasHero42(), true);
    if (Hero42 && !bNear) Lens42();
}

void AVisitor::SetDrone(bool bOn)
{
    WalkTarget36=-1;
    bDrone = bOn;
    GetCharacterMovement()->StopMovementImmediately();
    SetActorEnableCollision(!bOn);
    GetCharacterMovement()->SetMovementMode(bOn ? MOVE_Flying : MOVE_Falling);
    SetView();
}

void AVisitor::Announce(const FString& Message)
{
    Toast = Message;
    ToastEnd = GetWorld()->GetTimeSeconds() + 3.0;
}

void AVisitor::TravelTo(int32 Destination)
{
    if (!Game || !Game->Places.IsValidIndex(Destination)) return;
    if(SitStage47)ExitSeat47();
    Reset37();
    Park36();
    End38();
    const FDestination& P = Game->Places[Destination];
    bDriving = false;
    DriveSpeed = 0;
    SetDrone(false);
    bShowMap = false;
    SetActorLocationAndRotation(P.Feet + FVector(0, 0, EyeHeight + 4.), FRotator(0, P.Yaw, 0),
        false, nullptr, ETeleportType::TeleportPhysics);
    if (GetController()) GetController()->SetControlRotation(FRotator(bFirstPerson ? -3 : (Destination == 0 ? 0 : -7), P.Yaw, 0));
    if (Destination>=17 && Destination<=21 && GetController() && bFirstPerson)
    {
        static constexpr float Pitches[]={21.0f,6.f,10.2f,14.f,12.f};
        GetController()->SetControlRotation(FRotator(Pitches[Destination-17],P.Yaw,0));
        View->FieldOfView=74.f;
    }
    Announce(P.Name);
    UE_LOG(LogTemp, Display, TEXT("Campus visit %d: %s at %s"), Destination, *P.Name, *P.Feet.ToString());
}

void AVisitor::ReadControls(APlayerController* PC, float Dt)
{
    auto Press = [PC](FKey Key) { return PC->WasInputKeyJustPressed(Key); };
    auto Down = [PC](FKey Key) { return PC->IsInputKeyDown(Key); };
    const FVector P = GetActorLocation();
    const int32 Count = Game->Buildings.Num();
    if (Press(EKeys::H)) bShowHud = !bShowHud;
    if (Press(EKeys::R)) { TravelTo(0); return; }
    if(Press(EKeys::Semicolon)&&!bDrone&&Game->Hospital52!=INDEX_NONE){TravelTo(Game->Hospital52);return;}
    if(Press(EKeys::L)&&!bDrone&&Game->Metro48!=INDEX_NONE){TravelTo(Game->Metro48);return;}
    if(Press(EKeys::Backslash)&&!bDrone&&Game->Metro49!=INDEX_NONE){TravelTo(Game->Metro49);return;}
    if(!bShowMap&&!bDrone&&Game->Rider49.Active&&(Press(EKeys::E)||Press(EKeys::Q)))
    {
        if(Press(EKeys::E)&&Game->Rider49.CanWait)Game->Wait49=true;
        return;
    }
    if(SitControls47(PC,Dt))return;
    if(Trail38!=INDEX_NONE && (Down(EKeys::W)||Down(EKeys::A)||Down(EKeys::S)||Down(EKeys::D)||
        (Press(EKeys::T)||Press(EKeys::M)||Press(EKeys::B)||Press(EKeys::F)||Press(EKeys::G)||
        Press(EKeys::N)||Press(EKeys::I)||Press(EKeys::U)||Press(EKeys::SpaceBar))))End38();
    if(Press(EKeys::P)){Start37(6);return;}
    if(Mode37==1 || Mode37==2 || Mode37==5 || Mode37==6)
    {
        if(Mode37==1 && (Press(EKeys::T)||Press(EKeys::W)||Press(EKeys::S)||Press(EKeys::A)||Press(EKeys::D)||Press(EKeys::SpaceBar)))
        {Reset37(); GetCharacterMovement()->StopMovementImmediately(); Announce(TEXT("Approach stopped"));return;}
        if(Press(EKeys::V)&&Mode37!=1) Cabin37=!Cabin37;
        return;
    }
    if (Press(EKeys::M))
    {
        WalkTarget36=-1;
        bShowMap = !bShowMap;
        if (bShowMap)
        {
            double D;
            Selected = Game->NearestBuilding(P, D);
            Floor = Game->ClosestFloor(Selected, P.Z - EyeHeight);
            GetCharacterMovement()->StopMovementImmediately();
        }
    }
    const FKey Keys[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five,
        EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero };
    for (int32 I = 0; I < FMath::Min(10, Game->Landmarks.Num()); ++I)
        if (Press(Keys[I])) { TravelTo(Game->Landmarks[I]); return; }
    if (bShowMap)
    {
        if (!Count) return;
        const int32 Step = int(Press(EKeys::Down) || Press(EKeys::S) || Press(EKeys::MouseScrollDown))
            - int(Press(EKeys::Up) || Press(EKeys::W) || Press(EKeys::MouseScrollUp))
            + 9 * (int(Press(EKeys::PageDown)) - int(Press(EKeys::PageUp)));
        if (Step)
        {
            Selected = ((Selected + Step) % Count + Count) % Count;
            Floor = Game->Buildings[Selected].Entrance;
        }
        if (!Game->Buildings.IsValidIndex(Selected)) return;
        const auto& Options = Game->Buildings[Selected].Floors;
        if (Options.Num())
        {
            const int32 Change = int(Press(EKeys::Right) || Press(EKeys::D)) - int(Press(EKeys::Left) || Press(EKeys::A));
            Floor = (Floor + Change + Options.Num()) % Options.Num();
            if (Press(EKeys::Enter)) TravelTo(Options[Floor]);
        }
        return;
    }
    if (Press(EKeys::T) && !bDrone) { WalkTarget36=-1; Use37(); return; }
    if (Press(EKeys::G) && !bDrone) { WalkTarget36=-1; if(Mode37) Use37(); else ToggleTaxi(); return; }
    if (bDriving)
    {
        if (Press(EKeys::V)) { bFirstPerson=!bFirstPerson; SetView(); }
        Drive(PC, Dt); return;
    }
    if(Press(EKeys::Z)){Visit38(12);return;}
    if(Press(EKeys::X)){Visit38(11);return;}
    if(Press(EKeys::Y)&&!Game->District.Stops38.IsEmpty()){Visit38((Stop38+1)%Game->District.Stops38.Num());return;}
    if(Press(EKeys::C)&&!bDrone){Hike38();return;}
    if (Press(EKeys::J)) { TravelTo(19); return; }
    if (Press(EKeys::K)) { TravelTo(20); return; }
    if (Press(EKeys::O)) { TravelTo(21); return; }
    if (!bDrone && bDoorNear36 && Press(EKeys::E)) { Turn36(); return; }
    if (!bDrone && (Press(EKeys::B)||Press(EKeys::N))) { Route36(Press(EKeys::N)); return; }
    if (WalkTarget36>=0 && (bDrone || Down(EKeys::W) || Down(EKeys::A) || Down(EKeys::S) ||
        Down(EKeys::D) || Down(EKeys::SpaceBar)))
    {
        WalkTarget36=-1;
        Announce(TEXT("Free walk"));
    }
    if (bFirstPerson && !bDrone && (Press(EKeys::MouseScrollUp) || Press(EKeys::MouseScrollDown)))
    {
        View->FieldOfView=FMath::Clamp(View->FieldOfView+(Press(EKeys::MouseScrollUp)?-4.f:4.f),26.f,98.f);
        return;
    }

    // The 13 original cameras keep their order and wrap-around behaviour.
    // The second circuit has its own five locations and can be entered from anywhere.
    if (Press(EKeys::Equals)) { Lookout35(LookoutIndex35>=14 && LookoutIndex35<18 ? LookoutIndex35+1 : 14); return; }
    if (Press(EKeys::Hyphen)) { Lookout35(LookoutIndex35>14 ? LookoutIndex35-1 : 18); return; }
    if (Press(EKeys::U)) { Lookout35(LookoutIndex35>=13 ? 1 : LookoutIndex35 + 1); return; }
    if (Press(EKeys::I)) { Lookout35(LookoutIndex35>1 && LookoutIndex35<=13 ? LookoutIndex35 - 1 : 13); return; }
    if (Press(EKeys::L) && bDrone) { TravelTo(GroundIndex35); return; }
    if (bDrone && (Press(EKeys::MouseScrollUp) || Press(EKeys::MouseScrollDown)))
    {
        const float DeltaLens=Press(EKeys::MouseScrollUp) ? -4.f : 4.f;
        View->FieldOfView=FMath::Clamp(View->FieldOfView + DeltaLens, 22.f, 101.f);
        return;
    }
    if (Press(EKeys::F)) SetDrone(!bDrone);
    if (Press(EKeys::V) && !bDrone) { bFirstPerson = !bFirstPerson; SetView(); }
    if (Hero42 && !bDrone && Press(EKeys::Tab)) { Orbit42(PC); return; }
    if (Press(EKeys::MouseScrollUp) || Press(EKeys::MouseScrollDown))
    {
        if (Hero42) ViewDistance = FMath::Clamp(ViewDistance * (Press(EKeys::MouseScrollUp) ? .86f : 1.f/.86f), 62.f, 770.f);
        else ViewDistance = FMath::Clamp(ViewDistance + (Press(EKeys::MouseScrollUp) ? -40.f : 40.f), 145.f, 770.f);
        SetView();
    }
    if (!bDrone && (Press(EKeys::Q) || Press(EKeys::E)))
    {
        double Distance;
        const int32 Near = Game->NearestBuilding(P, Distance);
        if (!Game->Buildings.IsValidIndex(Near) || Distance > 2500 ||
            !Game->Buildings[Near].Floors.Num()) { Announce(TEXT("Move closer to a building or open M")); return; }
        const auto& Options = Game->Buildings[Near].Floors;
        int32 Index = Game->ClosestFloor(Near, P.Z - EyeHeight);
        if (Distance < 1) Index = (Index + (Press(EKeys::E) ? 1 : -1) + Options.Num()) % Options.Num();
        else Index = Game->Buildings[Near].Entrance;
        TravelTo(Options[Index]);
        return;
    }

    float DX = 0, DY = 0;
    PC->GetInputMouseDelta(DX, DY);
    auto Look = PC->GetControlRotation();
    Look.Yaw += DX * .17f + (int(Down(EKeys::Right)) - int(Down(EKeys::Left))) * Dt * 95;
    Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch) + DY * .17f +
        (int(Down(EKeys::Up)) - int(Down(EKeys::Down))) * Dt * 70, -86., 86.);
    PC->SetControlRotation(Look);
    if(WalkTarget36>=0)
    {
        if(FMath::Abs(DX)+FMath::Abs(DY)>.01f || Down(EKeys::Left) || Down(EKeys::Right) ||
            Down(EKeys::Up) || Down(EKeys::Down)) Recover36=2.6;
        Walk36(PC,Dt);
        return;
    }
    if(Trail38!=INDEX_NONE){
        if(FMath::Abs(DX)+FMath::Abs(DY)>.01f||Down(EKeys::Left)||Down(EKeys::Right)||Down(EKeys::Up)||Down(EKeys::Down))UserLook38=2.85;
        Follow38(PC,Dt,Down(EKeys::LeftShift)||Down(EKeys::RightShift));return;
    }
    const bool bRun = Down(EKeys::LeftShift) || Down(EKeys::RightShift);
    auto* Motor = GetCharacterMovement();
    Motor->MaxWalkSpeed = bRun ? 514 : 172;
    Motor->MaxFlySpeed = bRun ? 3800 : 1100;
    Motor->MaxAcceleration = bDrone ? 12500 : 3400;
    if(Hero42 && !bDrone)
    {
        PaceSteps45(bRun);
    }
    const FRotator Heading(0, Look.Yaw, 0);
    AddMovementInput(bDrone ? Look.Vector() : Heading.Vector(), int(Down(EKeys::W)) - int(Down(EKeys::S)));
    AddMovementInput(Heading.RotateVector(FVector::RightVector), int(Down(EKeys::D)) - int(Down(EKeys::A)));
    if (bDrone)
        AddMovementInput(FVector::UpVector, int(Down(EKeys::E) || Down(EKeys::SpaceBar)) -
            int(Down(EKeys::Q) || Down(EKeys::LeftControl)));
    else if (Press(EKeys::SpaceBar)) Jump();
    else if (!Down(EKeys::SpaceBar)) StopJumping();
}

void AVisitor::Animate(float Dt)
{
    if (Hero42) { Pose42(Dt); return; }
    if (Driver37.IsValid() || bDrone || bFirstPerson || bDriving) return;
    if (StudentIndex < 0)
        Figure->SetHiddenInGame(FVector::DistSquared(View->GetComponentLocation(), Boom->GetComponentLocation()) < 3600, true);
    const float Speed = StudentIndex >= 0 ? Pace * 1.7f : GetVelocity().Size2D();
    const bool bAir = GetCharacterMovement()->IsFalling();
    Motion = FMath::FInterpTo(Motion, FMath::Clamp(Speed / 505.f, 0.f, 1.f), Dt, 12);
    Phase = FMath::Fmod(Phase + Dt * (4.0f + 8.0f * Motion), 2 * PI);
    Figure->SetRelativeLocation(FVector(0, 0, -87 + FMath::Abs(FMath::Sin(Phase)) * Motion * 3));
    Figure->SetRelativeRotation(FRotator(-Motion * 3.0f, Motion * 4.f * FMath::Sin(Phase), 0));
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const float T = Phase + Side * PI;
        const float Swing = Motion * FMath::Sin(T);
        Thighs[Side]->SetRelativeRotation(FRotator(bAir ? (Side ? 30 : -16) : 34 * Swing + Motion * 7, 0, 0));
        Knees[Side]->SetRelativeRotation(FRotator(bAir ? -48 : -Motion * (8 + 49 * FMath::Max(0.f, FMath::Cos(T))), 0, 0));
        Arms[Side]->SetRelativeRotation(FRotator(-Swing * 39 - 12, 0, (Side ? 1 : -1) * (bAir ? 45 : 5)));
        Elbows[Side]->SetRelativeRotation(FRotator(19 + Motion * 38, 0, 0));
    }
}

void AVisitor::Tick(float Dt)
{
    Super::Tick(Dt);
    if (!Game || !Game->Problem.IsEmpty()) return;
    if (StudentIndex >= 0) { Animate(Dt); FollowPath(Dt); return; }
    UpdateTraffic(Dt);
    Time39(Dt);
    MoveCast36(Dt);
    Entrance36(Dt);
    Pace36(Dt);
    if(!Gallery36.IsEmpty())
    {
        Album36();
        return;
    }
    if(!Reel36.IsEmpty())
    {
        Cinema36();
        return;
    }
    if (Speaker) PumpAmbience(Dt);
    if (!ShotPath.IsEmpty())
    {
        if (++ShotFrames == 135)
        {
            UE_LOG(LogTemp, Display,TEXT("Heights shutter %d / %s / %s / %.4f"),LookoutIndex35,
                *View->GetComponentLocation().ToString(), *View->GetComponentRotation().ToString(), View->FieldOfView);
            FScreenshotRequest::RequestScreenshot(ShotPath, false, false);
        }
        if (ShotFrames > 153) FPlatformMisc::RequestExit(false);
    }
    if(!RidePath49.IsEmpty())Prove49(Dt,Frame39++);
    else if(!Survey48.IsEmpty())Observe48(Dt,Frame39++);
    else if(!BenchPath47.IsEmpty())CheckSeat47(Dt,Frame39++);
    else if(!CheckPath46.IsEmpty())CheckDoors46(Dt,Frame39++);
    else if(!Survey46.IsEmpty())Observe46(Frame39++);
    else if(TestSteps45)TickSteps45(Dt);
    else if(HeroTestTime42>=0.f)Exercise42(Dt);
    else if(Profiling39)Profile39(Frame39++,Cast<APlayerController>(GetController()));
    else if(!Album39.IsEmpty())Plate39(Frame39++,Cast<APlayerController>(GetController()));
    else if(Verify39)CheckClock39(Frame39++,Cast<APlayerController>(GetController()));
    else if(Test38||!Album38.IsEmpty()||!Movie38.IsEmpty())Tick38(Dt);
    else if(!Proof37.IsEmpty()) ProofTick37(Dt);
    else if (!FramesDirectory.IsEmpty()) RecordTour(Dt);
    else if (bTesting) Exercise(Dt);
    else if (ShotPath.IsEmpty())
    {
        if (auto* PC = Cast<APlayerController>(GetController())) ReadControls(PC, Dt);
    }
    if(SitStage47)MoveSeat47(Dt);
    Game->UpdateRail48(Dt,GetActorLocation()-FVector(0,0,89.),!bDriving&&!bDrone);
    Step37(Dt);
    if(!Classic53&&Driver37){
        Instruments53();
        Reflect53(Dt);
    }
    Game->Light39(CineLens38?CineEye38:GetActorLocation());Lights39();
    if (GetActorLocation().Z < -4800) TravelTo(0);
    Animate(Dt);
}

void AVisitor::Exercise(float Dt)
{
    auto* PC = Cast<APlayerController>(GetController());
    if (!PC) return;
    auto Key = [&](FKey K, bool bPressed)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr, FInputDeviceId::CreateFromInternalId(0), K,
            bPressed ? IE_Pressed : IE_Released, bPressed ? 1.f : 0.f, false, FPlatformTime::Cycles64()));
    };
    auto Verify = [&](bool Condition, const TCHAR* Check)
    {
        if (!Condition)
        {
            ++TestFailures;
            UE_LOG(LogTemp, Warning, TEXT("Campus play test failed: %s"), Check);
        }
    };
    ReadControls(PC, Dt);
    TestTime += Dt;
    if (TestTime < .5 * TestStep) return;
    if (TestStep==47 && WalkTarget36>=0 && TestTime<95) return;
    if(TestStep==50 && WalkTarget36>=0 && TestTime<195) return;
    UE_LOG(LogTemp, Display, TEXT("Campus test %d | %s | %s"), TestStep, *GetActorLocation().ToString(),
        *GetCharacterMovement()->GetMovementName());
    const int32 LastFloor=(Game->Metro48!=INDEX_NONE?Game->Metro48:Game->Places.Num())-1;
    switch (TestStep++)
    {
    case 0: Key(EKeys::W,true); break;
    case 1:
        Verify(FVector::Dist2D(GetActorLocation(),Game->Places[Game->FirstPlace].Feet) > 35., TEXT("W walk"));
        Key(EKeys::W,false); Key(EKeys::SpaceBar,true); break;
    case 2: Verify(GetCharacterMovement()->IsFalling(),TEXT("jump")); Key(EKeys::SpaceBar,false); break;
    case 3: Key(EKeys::F,true); break;
    case 4: Verify(bDrone,TEXT("F fly")); Key(EKeys::F,false); Key(EKeys::E,true); break;
    case 5: Verify(GetActorLocation().Z > 160,TEXT("fly up")); Key(EKeys::E,false); Key(EKeys::M,true); break;
    case 6: Verify(bShowMap,TEXT("M map")); Key(EKeys::M,false); Key(EKeys::Enter,true); break;
    case 7: Verify(!bShowMap && !bDrone,TEXT("travel")); Key(EKeys::Enter,false); TravelTo(LastFloor); break;
    case 8:
        Verify(GetCharacterMovement()->IsMovingOnGround(),TEXT("last floor"));
        if (Cars.Num()) Key(EKeys::Seven,true);
        else TestStep = 13;
        break;
    case 9: Verify(NearTaxi(),TEXT("cab available")); Key(EKeys::Seven,false); Key(EKeys::G,true); break;
    case 10: Verify(bDriving,TEXT("enter cab")); Key(EKeys::G,false); Key(EKeys::W,true); break;
    case 11: Verify(DriveSpeed > 80,TEXT("cab speed")); Key(EKeys::W,false); Key(EKeys::G,true); break;
    case 12: Verify(!bDriving,TEXT("exit cab")); Key(EKeys::G,false); break;
    case 13: TravelTo(LastFloor); Key(EKeys::Q,true); break;
    case 14:
        Verify(GetActorLocation().Z < Game->Places[LastFloor].Feet.Z-80,TEXT("Q lower floor"));
        Key(EKeys::Q,false); Key(EKeys::E,true); break;
    case 15:
        Verify(FMath::Abs(GetActorLocation().Z-Game->Places[LastFloor].Feet.Z-89) < 20,TEXT("E upper floor"));
        Key(EKeys::E,false); Key(EKeys::V,true); break;
    case 16:
        Verify(bFirstPerson,TEXT("V first person"));
        Key(EKeys::V,false); TravelTo(0); break;
    case 17: Key(EKeys::U,true); break;
    case 18:
        Verify(bDrone && LookoutIndex35==1 && FMath::Abs(View->GetComponentLocation().Z-3640.)<2.,
            TEXT("Heights enter"));
        Key(EKeys::U,false); Key(EKeys::I,true); break;
    case 19:
        Verify(LookoutIndex35==13 && GroundIndex35==20,TEXT("Heights wrap"));
        Key(EKeys::I,false); Key(EKeys::MouseScrollUp,true); break;
    case 20:
        Verify(FMath::Abs(View->FieldOfView-74.57868f)<.1f,TEXT("Heights tighter lens"));
        Key(EKeys::MouseScrollUp,false); Key(EKeys::MouseScrollDown,true); break;
    case 21:
        Verify(FMath::Abs(View->FieldOfView-78.57868f)<.1f,TEXT("Heights wider lens"));
        Key(EKeys::MouseScrollDown,false); Key(EKeys::L,true); break;
    case 22:
        Verify(!bDrone && GetCharacterMovement()->IsMovingOnGround() &&
            FVector::Dist2D(GetActorLocation(),Game->Places[20].Feet)<2.,TEXT("Heights return to steps"));
        Key(EKeys::L,false); Key(EKeys::U,true); break;
    case 23:
        Verify(bDrone && LookoutIndex35==1 && GroundIndex35==18,TEXT("Heights next"));
        Key(EKeys::U,false); Key(EKeys::L,true); break;
    case 24:
        Verify(!bDrone && GetCharacterMovement()->IsMovingOnGround() &&
            FVector::Dist2D(GetActorLocation(),Game->Places[18].Feet)<2.,TEXT("Heights return to entry"));
        Key(EKeys::L,false); break;

    case 25:
        Key(EKeys::J,true);break;
    case 26:
        Key(EKeys::J,false);
        Verify(!bDrone && bDoorNear36 && GetCharacterMovement()->IsMovingOnGround(),TEXT("400 arrival"));
        Key(EKeys::E,true);break;
    case 27:
        Key(EKeys::E,false);
        Verify(bTurning36 && DoorTurns36==1 && Game->Hub36 && Game->Metal36==712 && Game->Pane36==6 && Game->Gap36==44,TEXT("star and rails"));
        Key(EKeys::E,true);break;
    case 28:
        Key(EKeys::E,false);Verify(DoorTurns36==1,TEXT("double tap suppressed"));break;
    case 29:
        Key(EKeys::LeftShift,true);Key(EKeys::W,true);break;
    case 30:
        Key(EKeys::LeftShift,false);
        Verify(bTurning36 && FMath::Abs(Game->Hub36->GetRelativeRotation().Yaw+60)<5,TEXT("star reaches midpoint"));
        break;
    case 31: case 32: case 33: case 34: break;
    case 35:
        Key(EKeys::LeftShift,false);Key(EKeys::W,false);
        Verify(GetActorLocation().X > -26179. && GetActorLocation().X < -26115.,TEXT("stop outside moving glass"));
        Verify(GetCharacterMovement()->IsMovingOnGround() && !bTurning36 && DoorTurns36==1 && Game->Hub36 &&
            FMath::Abs(Game->Hub36->GetRelativeRotation().Yaw)<.1,TEXT("settled and locked"));
        Key(EKeys::K,true);break;
    case 36:
        Key(EKeys::K,false);
        Verify(FVector::Dist2D(GetActorLocation(),Game->Places[20].Feet)<2.,TEXT("return to steps"));
        Key(EKeys::B,true);break;
    case 37:
        Key(EKeys::B,false);Verify(WalkTarget36>0,TEXT("walk engaged"));
        Key(EKeys::A,true);break;
    case 38:
        Key(EKeys::A,false);Verify(WalkTarget36<0,TEXT("manual override"));Key(EKeys::J,true);break;
    case 39:
        Key(EKeys::J,false);
        Key(EKeys::W,true);break;
    case 40: case 41: case 42: break;
    case 43:
        Key(EKeys::W,false);
        Verify(bTurning36 && DoorTurns36==2,TEXT("proximity trigger"));break;
    case 44: Key(EKeys::O,true);break;
    case 45:
        Key(EKeys::O,false);Verify(FVector::Dist2D(GetActorLocation(),Game->Places[21].Feet)<2.,TEXT("west start"));
        Key(EKeys::B,true);Key(EKeys::LeftShift,true);break;
    case 46:
        Key(EKeys::B,false);Verify(WalkTarget36>0,TEXT("west route started"));break;
    case 47:

        Key(EKeys::LeftShift,false);
        Verify(bArrived36 && RouteMeters36>112. && DoorTurns36==3 && RouteAir36==0 && StepSurveys36>0 && GetActorLocation().Z>95.,
               TEXT("continuous walk reaches terrace"));
        UE_LOG(LogTemp,Display,TEXT("113th route %.2f m, stair samples %d, airborne %d, stopped %s, cycles %d"),
            RouteMeters36,StepSurveys36,RouteAir36,*GetActorLocation().ToString(),DoorTurns36);
        break;


    case 48:
        Key(EKeys::N,true);break;
    case 49:
        Verify(WalkTarget36>=0 && WalkSign36<0,TEXT("return trip engaged"));
        Key(EKeys::N,false);break;
    case 50:
        UE_LOG(LogTemp,Display,TEXT("113th return %.2f m, stair samples %d, airborne %d, stopped %s, cycles %d"),
            RouteMeters36,StepSurveys36,RouteAir36,*GetActorLocation().ToString(),DoorTurns36);
        Verify(bArrived36&&RouteMeters36>112.&&DoorTurns36==4&&StepSurveys36>0&&RouteAir36==0&&
            FVector::Dist2D(GetActorLocation(),Game->Places[21].Feet)<60.,TEXT("continuous return walk"));
        break;



    case 51:
    {
        TestTime=25.5f;
        Verify(Driver37.IsValid()&&CrowdSize36==(Game->Hospital52!=INDEX_NONE?79:Game->Rail48?65:25),TEXT("textured driver plus sidewalk walkers"));
        int32 Ready37=0,Access37=0;
        if(FirstCar36>=0)
        for(int32 I=FirstCar36;I<Cars.Num();I++)
        {
            FVector P;
            if(Safe37(Cars[I],P))
            {
                ++Ready37;
                Start37(I-FirstCar36);
                if(Plan37(Cars[I],P))++Access37;
                else UE_LOG(LogTemp,Display,TEXT("Drive37 no access bay %d"),I-FirstCar36);
            }
            else UE_LOG(LogTemp,Display,TEXT("Drive37 no landing bay %d"),I-FirstCar36);
        }
        UE_LOG(LogTemp,Display,TEXT("Drive37 checked %d curb approaches, %d door sweeps"),Access37,Ready37);
        Verify(Ready37==(Game->Hospital52!=INDEX_NONE?19:18) && Access37>=(Game->Hospital52!=INDEX_NONE?17:16),TEXT("bay routes"));
        Start37(6);
        break;
    }
    case 52:
        Verify(Near36()==FirstCar36+6,TEXT("find 113th roadster"));Key(EKeys::T,true);break;
    case 53:
        Key(EKeys::T,false);Verify(Mode37==1,TEXT("approach active"));
        Key(EKeys::T,true);break;
    case 54:
        Key(EKeys::T,false);Verify(Mode37==0,TEXT("cancel approach"));Start37(6);break;
    case 55: Key(EKeys::T,true);break;
    case 56:
        Key(EKeys::T,false);Verify(Mode37==1 && Path37.Num()>1,TEXT("bumper routing"));break;
    case 57:
        if(Mode37==1&&TestTime<43.f){--TestStep;break;}
        Verify(Mode37==2&&Walk37>350.&&NearGap37>=30.&&AnchorDistance37<4.,TEXT("continuous approach"));
        TestTime=28.5f;break;
    case 58:
        Verify(Mode37==2&&Clock37<.6&&Door37<1.,TEXT("hand reaches before opening"));break;
    case 59: Verify(Door37>22.&&Door37<56.,TEXT("panel opening"));break;
    case 60: Verify(Door37>55.&&Door37<58.,TEXT("hinge limit"));break;
    case 61: case 62: case 63: break;
    case 64: Verify(Door37>0.&&Door37<55.,TEXT("panel closing"));break;
    case 65: Verify(Door37<1.,TEXT("latch"));break;
    case 66:
    {
        // Deliberately block the door in the physical world while the car is
        // stopped. A departure must keep the occupant seated in this case.
        if(Active37())
        {
            const auto Frame=Active37()->GetActorTransform();
            FVector End;
            Verify(Safe37(Active37(),End),TEXT("clear before obstruction"));
            FCollisionQueryParams Query37(SCENE_QUERY_STAT(Probe37),false,this);
            FHitResult BodyHit;
            Verify(GetWorld()->LineTraceSingleByChannel(BodyHit,Frame.TransformPosition(FVector(-25.,-210.,84.)),
                   Frame.TransformPosition(FVector(-25.,0.,84.)),ECC_Pawn,Query37) && BodyHit.GetActor()==Active37(),
                   TEXT("parked car physically blocks pawn"));
            auto* Dummy=GetWorld()->SpawnActor<AActor>();
            auto* Post=NewObject<UBoxComponent>(Dummy);
            Dummy->SetRootComponent(Post);
            Post->SetBoxExtent(FVector(13.,13.,82.));
            Post->SetCollisionProfileName(TEXT("BlockAllDynamic"));
            Post->RegisterComponent();
            Dummy->SetActorLocation(Frame.TransformPosition(FVector(-36.,-146.,78.)));
            Verify(!Safe37(Active37(),End),TEXT("obstruction at landing rejected"));
            Dummy->SetActorLocation(Frame.TransformPosition(FVector(81.,-103.,87.)));
            Verify(!Safe37(Active37(),End),TEXT("hinge obstruction rejected"));
            Use37();Step37(.033f);
            Verify(Mode37==3 && bDriving && Door37<.1,TEXT("blocked exit keeps driver inside"));
            Dummy->SetActorEnableCollision(false);
            Dummy->Destroy();
            Verify(Safe37(Active37(),End),TEXT("clear after obstruction"));
        }
        Verify(Mode37==3&&bDriving&&Borrowed36==FirstCar36+6&&Entries37==1,TEXT("driver seated"));
        Key(EKeys::V,true);Key(EKeys::W,true);Key(EKeys::A,true);break;
    }
    case 67:
        Verify(bFirstPerson&&DriveSpeed>130.&&WheelAngle<-.1,TEXT("cockpit and steering"));
        UE_LOG(LogTemp,Display,TEXT("Drive37 cockpit speed %.2f cm/s, wheel %.3f radians"),DriveSpeed,WheelAngle);
        Key(EKeys::V,false);Key(EKeys::A,false);Key(EKeys::W,false);Key(EKeys::T,true);break;
    case 68:
        Verify(Mode37==5&&!DriveSpeed,TEXT("stop before dismount"));Key(EKeys::T,false);break;
    case 69: case 70: case 71: case 72: case 73: case 74: case 75: case 76:break;
    case 77:
        Verify(Exits37==1&&Mode37==0&&!bDriving&&GetActorEnableCollision()&&GetCharacterMovement()->IsMovingOnGround()&&
               FVector::Dist2D(GetActorLocation(),Stance37)<8.,TEXT("landing and collision"));
        Key(EKeys::W,true);break;
    case 78:
        Key(EKeys::W,false);
        Verify(FVector::Dist2D(GetActorLocation(),Stance37)>55.,TEXT("walk away"));
        break;

    default:
        UE_LOG(LogTemp, Display, TEXT("Campus test complete: %d failures"), TestFailures);
        FPlatformMisc::RequestExit(false);
        bTesting = false;
    }
}


#include "Engine/Texture2D.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

namespace
{
double Ease37(double T)
{
    T=FMath::Clamp(T,0.,1.);
    return T*T*(3.-2.*T);
}
struct FKey37
{
    float Door,Belt;
    FVector3f Hip,Head;
};
struct FSkin37 { FVector3f P,N; };
struct FBlend37 { int32 A=0,B=0; float F=0.f; };
FBlend37 Span37(int32 Offset,int32 Count,double Cursor,bool Loop=false)
{
    double X=Loop ? FMath::Fmod(Cursor,1.)*Count : FMath::Clamp(Cursor,0.,1.)*(Count-1);
    int32 J=FMath::Clamp(int32(X),0,Count-1);
    return {Offset+J,Offset+(J==Count-1 ? (Loop?0:J):J+1),float(X-J)};
}
}

struct FDriver37
{
    struct FPart
    {
        int32 Start=0;
        TArray<FVector2D> UV;
        TArray<int32> Tri;
    };
    UProceduralMeshComponent* Person=nullptr;
    TArray<FPart> Parts;
    TArray<uint8> Clips;
    TArray<FVector> V,N;
    TArray<FSkin37> Last,Snapshot;
    int64 Base=0,Stride=0;
    int32 Count=0;
    double Idle=0.,Phase=0.,Speed=0.,Walk=0.,Steer=0.,Jump=0.;
    FVector Anchor=FVector::ZeroVector;
    bool Visible=false,HasPose=false,Fast=false,HarnessOnly=false;
    const FKey37* Key(int32 K) const
    {
        return reinterpret_cast<const FKey37*>(Clips.GetData()+Base+Stride*K);
    }
    const FSkin37* Mesh(int32 K) const
    {
        return reinterpret_cast<const FSkin37*>(Clips.GetData()+Base+Stride*K+sizeof(FKey37));
    }
    bool Init(AVisitor* Owner,const FString& Root)
    {
        TArray<uint8> Map;
        if(!FFileHelper::LoadFileToArray(Clips,*(Root/TEXT("driver.dat")))||
           !FFileHelper::LoadFileToArray(Map,*(Root/TEXT("maps.dat"))))return false;
        FMemoryReader S(Clips),M(Map);
        int32 Sig=0,P=0,Frames=0;
        S<<Sig<<P<<Count<<Frames;
        if(Sig!=0x37305244 || P!=7 || Count!=5745 || Frames!=1095)return false;
        static_assert(sizeof(FKey37)==32 && sizeof(FSkin37)==24);
        auto* Unit=Owner->GetWorld()->SpawnActor<AActor>();
        Person=NewObject<UProceduralMeshComponent>(Unit);
        Unit->SetRootComponent(Person);
        Person->SetCanEverAffectNavigation(false);
        Person->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Person->RegisterComponent();
        Person->SetHiddenInGame(true);
        auto Texture=[&](int32 W,int32 H)
        {
            TConstArrayView64<uint8> Bytes(Map.GetData()+M.Tell(),4*W*H);
            M.Seek(M.Tell()+4*W*H);
            auto* T=UTexture2D::CreateTransient(W,H,PF_B8G8R8A8,NAME_None,Bytes);
            T->SRGB=true;T->UpdateResource();return T;
        };
        int32 Cursor=0;
        for(int32 I=0;I<P;I++)
        {
            int32 Nv=0,Ni=0;
            S<<Nv<<Ni;
            if(Nv<=0 || Nv>3000 || Ni<=0 || Ni>16000 || Ni%3 || S.Tell()+8*Nv+4*Ni>S.TotalSize())return false;
            auto& G=Parts.AddDefaulted_GetRef();
            G.Start=Cursor;
            for(int32 J=0;J<Nv;++J){float U=0,W=0;S<<U<<W;G.UV.Emplace(U,W);}
            Cursor+=Nv;
            G.Tri.SetNumUninitialized(Ni);
            S.Serialize(G.Tri.GetData(),Ni*4);
            for(auto Ndx:G.Tri)if(Ndx<0||Ndx>=Nv)return false;
            if(I==4)for(int32 J=0;J<Ni;J+=3){const int32 A=G.Tri[J],B=G.Tri[J+1],C=G.Tri[J+2];G.Tri.Add(A);G.Tri.Add(C);G.Tri.Add(B);}
            auto* Parent=LoadObject<UMaterialInterface>(nullptr,I==1?TEXT("/Game/Golden/M_Leaves.M_Leaves"):TEXT("/Game/Golden/M_Stone.M_Stone"));
            if(!Parent)return false;
            auto* Mat=UMaterialInstanceDynamic::Create(Parent,Unit);
            if(I<4)
            {
                int32 W=0,H=0;M<<W<<H;
                if(W<8 || H<8 || W>2048 || H>2048 || M.Tell()+(I==1?8:4)*W*H>M.TotalSize())return false;
                Mat->SetTextureParameterValue(TEXT("Albedo"),Texture(W,H));
                if(I==1){Mat->SetTextureParameterValue(TEXT("Canopy"),Texture(W,H));Mat->SetScalarParameterValue(TEXT("Transmission"),.07f);}
            }
            FLinearColor Tint=I==4?FLinearColor(.032,.037,.041):(I==5?FLinearColor(.21,.22,.25):(I==6?FLinearColor(.014,.018,.019):FLinearColor::White));
            Mat->SetVectorParameterValue(TEXT("Tint"),Tint);
            Mat->SetScalarParameterValue(TEXT("Metalness"),I==5?.57f:0.f);
            Mat->SetScalarParameterValue(TEXT("Specular"),I==1?.18f:.32f);
            Mat->SetScalarParameterValue(TEXT("Roughness"),I==5?.33f:(I==0?.59f:.81f));
            Person->SetMaterial(I,Mat);
        }
        Base=S.Tell();Stride=32+24*Count;
        if(Cursor!=Count || Base+Stride*Frames!=S.TotalSize() || M.Tell()!=M.TotalSize() || S.IsError() || M.IsError())return false;
        Last.SetNumUninitialized(Count);
        UE_LOG(LogTemp,Display,TEXT("Drive37 door and seat reference %d vertices, %d phases, %d layers"),Count,Frames,P);
        return true;
    }
    // Save the current skinned surface in the next reference frame, so the
    // approach and exit can blend across moving feet and sloping pavement.
    void Capture(const FTransform& To)
    {
        Snapshot.Reset();
        if(!HasPose||HarnessOnly)return;
        const FTransform Relative=Person->GetComponentTransform().GetRelativeTransform(To);
        Snapshot.SetNumUninitialized(Count);
        for(int32 I=0;I<Count;I++)
        {
            Snapshot[I].P=FVector3f(Relative.TransformPosition(FVector(Last[I].P)));
            Snapshot[I].N=FVector3f(Relative.TransformVector(FVector(Last[I].N)));
        }
    }
    void Draw(const FBlend37& A,const FBlend37& B,float Mix,const FTransform& Frame,float Previous,bool Eyes,bool Belt)
    {
        const auto* Aa=Mesh(A.A);const auto* Ab=Mesh(A.B);
        const auto* Ba=Mesh(B.A);const auto* Bb=Mesh(B.B);
        const bool Morph=Previous>0 && Snapshot.Num()==Count;
        Person->SetWorldTransform(Frame);
        if(!Visible){Person->SetHiddenInGame(false);Visible=true;}
        for(int32 I=0;I<Parts.Num();I++)
        {
            if(HarnessOnly&&I<4)continue;
            const auto& G=Parts[I];
            const int32 Num=G.UV.Num();
            V.SetNumUninitialized(Num);N.SetNumUninitialized(Num);
            for(int32 J=0;J<Num;++J)
            {
                const int32 K=G.Start+J;
                auto X=Aa[K].P+(Ab[K].P-Aa[K].P)*A.F;
                auto Y=Aa[K].N+(Ab[K].N-Aa[K].N)*A.F;
                if(Mix>0.f)
                {
                    X+=(Ba[K].P+(Bb[K].P-Ba[K].P)*B.F-X)*Mix;
                    Y+=(Ba[K].N+(Bb[K].N-Ba[K].N)*B.F-Y)*Mix;
                }
                if(Morph)
                {
                    X+=(Snapshot[K].P-X)*Previous;
                    Y+=(Snapshot[K].N-Y)*Previous;
                }
                Last[K].P=X;Last[K].N=Y;
                V[J]=FVector(X);N[J]=FVector(Y).GetSafeNormal();
                if(N[J].IsNearlyZero())N[J]=FVector::UpVector;
            }
            if(!HasPose)
            {
                TArray<FColor> C;C.Init(FColor::White,Num);
                if(I==4)for(int32 J=0;J<Num;J++)if((J%7)==1 || (J%7)==5)C[J]=FColor(109,111,116);
                TArray<FProcMeshTangent> T;T.Reserve(Num);
                for(auto& Normal:N){FVector U,W;Normal.FindBestAxisVectors(U,W);T.Emplace(U,false);}
                Person->CreateMeshSection(I,V,G.Tri,N,G.UV,C,T,false);
            }
            else Person->UpdateMeshSection(I,V,N,TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>());
            const bool Show=(I<4||Belt)&&(!Eyes||I>=2);
            if(Show!=Person->IsMeshSectionVisible(I))Person->SetMeshSectionVisible(I,Show);
        }
        HasPose=true;
    }
};

void AVisitor::Boot37()
{
    FString Dir;
    if(!FParse::Value(FCommandLine::Get(),TEXT("Driver37="),Dir))return;
    auto Data=MakeShared<FDriver37>();
    const int32 FleetCount=Cars.Num()-FirstCar36;
    if(!Data->Init(this,Dir)||FirstCar36<0||FleetCount<18||Body37.Num()!=FleetCount||
       Steering37.Num()!=FleetCount||Hinge37.Num()!=FleetCount||Lamps37.Num()!=FleetCount)
    {
        TestFailures++;
        UE_LOG(LogTemp,Error,TEXT("Drive37 assets not ready"));return;
    }
    Driver37=Data;
    Figure->SetHiddenInGame(true,true);
    FParse::Value(FCommandLine::Get(),TEXT("Proof37="),Proof37);
    FString HeroPath;
    if(!bTesting && !FParse::Param(FCommandLine::Get(),TEXT("Tour36"))&&!FParse::Value(FCommandLine::Get(),TEXT("Hero42="),HeroPath))
    {
        int32 Row=6;
        FParse::Value(FCommandLine::Get(),TEXT("Bay37="),Row);
        Start37(Row);
    }
}

void AVisitor::Pose37(float Dt)
{
    if(!Driver37)return;
    auto& D=*Driver37;
    const bool Rig=Mode37>=2&&Mode37<=5;
    const bool Seated=Mode37==3||Mode37==4;
    const bool Hide=bDrone||(bDriving && !Rig)||(!Rig&&bFirstPerson&&Mode37==0)||(Hero42 && !Rig);
    if(Hide)
    {
        D.Person->SetHiddenInGame(true);
        D.Visible=false;return;
    }
    if(!Rig)
    {
        const double Velocity=GetVelocity().Size2D();
        const double Gap=FVector::Dist2D(GetActorLocation(),D.Anchor);
        D.Anchor=GetActorLocation();
        D.Idle=FMath::Fmod(D.Idle+Dt/3.2,1.);
        D.Speed=FMath::FInterpTo(D.Speed,Velocity,Dt,12.);
        D.Walk=FMath::FInterpTo(D.Walk,Velocity>6.?1.:0.,Dt,14.);
        const bool Air=GetCharacterMovement()->IsFalling()&&FMath::Abs(GetVelocity().Z)>35.;
        if(Gap<80.)D.Phase=FMath::Fmod(D.Phase+Gap/(D.Speed>300.?316.:153.1),1.);
        const FBlend37 Idle=Span37(0,96,D.Idle,true);
        const FBlend37 Stride=D.Speed>300.?Span37(132,30,D.Phase,true):Span37(96,36,D.Phase,true);
        const FBlend37 Floating=Span37(162,24,.34);
        const FTransform Ground(FRotator(0,GetActorRotation().Yaw,0),GetActorLocation()-FVector(0,0,89.));
        D.Draw(Idle,Air?Floating:Stride,Air?1.f:float(D.Walk),Ground,
               Mode37==6?1.f-float(Ease37(Clock37/.36)):0.f,false,false);
        return;
    }
    auto* Unit=Active37();if(!Unit)return;
    const int32 Bay=Target37-FirstCar36;
    const int32 Offset=186+303*Body37[Bay];
    const double Q=Clock37/4.18;
    D.Steer=FMath::FInterpTo(D.Steer,double(WheelAngle),Dt,24.);
    const auto K=Seated?Span37(Offset+254,49,(D.Steer+.575)/1.15):
        Span37(Offset+(Mode37==5?127:0),127,Q);
    const auto* A=D.Key(K.A);const auto* B=D.Key(K.B);
    const FTransform Frame=Unit->GetActorTransform();
    Head37=Frame.TransformPosition(FVector(A->Head+(B->Head-A->Head)*K.F));
    Hips37=Frame.TransformPosition(FVector(A->Hip+(B->Hip-A->Hip)*K.F));
    Door37=(A->Door+(B->Door-A->Door)*K.F)*68.;
    D.HarnessOnly=Board43.IsValid();
    if(D.HarnessOnly)SampleDriver43(K.A,K.B,K.F,Frame);
    MaxDoor37=FMath::Max(MaxDoor37,Door37);
    Hinge37[Bay]->SetRelativeRotation(FRotator(0,Door37,0));
    Steering37[Bay]->SetRelativeRotation(FQuat(FVector(.946,0.,-.324),D.Steer*8.3));
    Lamps37[Bay]->SetScalarParameterValue(TEXT("Emission"),Brake37 ? 5.5f : .08f+Game->Lit39*1.49f);
    D.Draw(K,K,0.f,Frame,Mode37==2 ? float(1.-Ease37(Clock37/.315)) : 0.f,
        Seated?(bFirstPerson&&!Rear53):Cabin37,A->Belt>.5f&&B->Belt>.5f);
}





AActor* AVisitor::Active37() const
{
    if(Mode37==0 || !Cars.IsValidIndex(Target37))return nullptr;
    return Cars[Borrowed36==INDEX_NONE?Target37:0].Get();
}

FString AVisitor::Label37()const
{
    switch(Mode37)
    {
    case 1:return TEXT("Approaching driver’s door");
    case 2:return Clock37<.55?TEXT("Reaching for handle"):Clock37<1.45?TEXT("Opening door"):
        Clock37<2.67?TEXT("Taking the seat"):Clock37<3.7?TEXT("Fastening belt"):TEXT("Closing door");
    case 4:return TEXT("Stopping before exit");
    case 5:return Clock37<.94?TEXT("Checking the street"):Clock37<2.76?TEXT("Stepping out"):TEXT("Closing the door");
    case 6:return TEXT("Back on foot");
    default:return TEXT("West 113th Street");
    }
}

void AVisitor::Reset37()
{
    if(!Classic53&&Driver37)Park53();
    Glance53=Peeking53=Rear53=Horn53=false;
    Sight53.Reset();
    int32 Bay=Target37-FirstCar36;
    if(Mode37&&Hinge37.IsValidIndex(Bay))
    {
        Hinge37[Bay]->SetRelativeRotation(FRotator::ZeroRotator);
        Steering37[Bay]->SetRelativeRotation(FRotator::ZeroRotator);
        Lamps37[Bay]->SetScalarParameterValue(TEXT("Emission"),.08f);
    }
    Mode37=0;Target37=INDEX_NONE;Leg37=0;Path37.Reset();
    Door37=Clock37=Walk37=Approach37=0.;
    Brake37=Cabin37=false;Blend37=0;BrakePulse37=0.;
    if(Driver37){Driver37->Walk=0.;Driver37->Speed=0.;Driver37->Steer=0.;}
    if(!Classic53&&Driver37){Instruments53();Reflect53(0.f);}
}

bool AVisitor::Ground37(FVector& P,AActor* Ignore)const
{
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Drive37Floor),false,this);
    if(Ignore)Params.AddIgnoredActor(Ignore);
    FHitResult Hit;
    const double GroundZ=Game->District.Height(P.X,P.Y);
    const FVector Base(P.X,P.Y,GroundZ);
    if(!GetWorld()->LineTraceSingleByChannel(Hit,Base+FVector(0,0,72),Base-FVector(0,0,75),ECC_Pawn,Params) ||
       Hit.ImpactNormal.Z<.71 || FMath::Abs(Hit.ImpactPoint.Z-GroundZ)>32.)return false;
    P.Z=Hit.ImpactPoint.Z;
    return true;
}

bool AVisitor::Safe37(AActor* Unit,FVector& End)const
{
    if(!Unit)return false;
    const FTransform Car=Unit->GetActorTransform();
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Drive37Landing),false,this);
    Params.AddIgnoredActor(Unit);
    End=Car.TransformPosition(FVector(-38,-146,-2.4));
    if(!Ground37(End,Unit))return false;
    // Check full standing capsule and all lunge locations against the native
    // world. The capsule used while walking has half height 87 and radius 31.
    for(FVector Q:{FVector(-38,-146,0),FVector(-17,-173,0),FVector(4,-156,0),FVector(39,-138,0),
                   FVector(69,-117,0),FVector(41,-200,0),FVector(9,-192,0)})
    {
        FVector Point=Car.TransformPosition(Q);
        if(!Ground37(Point,Unit)||FMath::Abs(Point.Z-End.Z)>24.)return false;
        const auto Shape=FCollisionShape::MakeCapsule(32.f,85.f);
        if(GetWorld()->OverlapBlockingTestByChannel(Point+FVector(0,0,91.),FQuat::Identity,ECC_Pawn,Shape,Params))return false;
    }
    // Test the entire swept panel as ten upright slabs, including the mirror.
    const FCollisionShape Slab=FCollisionShape::MakeBox(FVector(59.,12.,55.));
    for(int32 I=0;I<=10;++I)
    {
        const FQuat Q=FRotator(0.,5.75*I,0).Quaternion();
        const FVector Mid=FVector(91.,-90.,66.5)+Q.RotateVector(FVector(-54.,-3.,9.));
        if(GetWorld()->OverlapBlockingTestByChannel(Car.TransformPosition(Mid),Car.GetRotation()*Q,ECC_Pawn,Slab,Params))return false;
    }
    return true;
}

bool AVisitor::Plan37(AActor* Unit,const FVector& End)
{
    // Visibility graph. Paths starting on the passenger side pass one bumper.
    // Every candidate edge uses floor probes and the actual UE pawn channel.
    const FTransform Car=Unit->GetActorTransform();
    const FVector Here=GetActorLocation()-FVector(0,0,89.);
    TArray<FVector> Nodes={Here,End};
    for(double Ahead:{1.,-1.})for(double Side:{-1.,1.})for(double R:{0.,59.})
    {
        FVector P=Car.TransformPosition(FVector(Ahead*(306.+R),Side*(157.+R),0));
        if(Ground37(P))Nodes.Add(P);
    }
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Drive37Approach),false,this);
    const auto Shape=FCollisionShape::MakeCapsule(32.5f,81.f);
    auto Clear=[&](FVector A,FVector B)
    {
        const int32 Samples=FMath::Max(1,FMath::CeilToInt(FVector::Dist2D(A,B)/22.));
        FVector Prev=A;
        for(int32 I=1;I<=Samples;++I)
        {
            auto P=FMath::Lerp(A,B,double(I)/Samples);
            if(!Ground37(P)||FMath::Abs(P.Z-Prev.Z)>25.)return false;
            const FVector Lift(0.,0.,111.);
            if(GetWorld()->SweepTestByChannel(Prev+Lift,P+Lift,FQuat::Identity,ECC_Pawn,Shape,Params))return false;
            Prev=P;
        }
        return true;
    };
    TArray<double> Costs;Costs.Init(1.e7,Nodes.Num());
    TArray<int32> Via;Via.Init(INDEX_NONE,Nodes.Num());
    TArray<bool> Seen;Seen.Init(false,Nodes.Num());
    Costs[0]=0;
    for(int32 Round=0;Round<Nodes.Num();++Round)
    {
        int32 I=INDEX_NONE;double Best=1.e6;
        for(int32 J=0;J<Nodes.Num();++J)if(!Seen[J]&&Costs[J]<Best){I=J;Best=Costs[I];}
        if(I==INDEX_NONE||I==1)break;
        Seen[I]=true;
        for(int32 J=1;J<Nodes.Num();++J)
        {
            if(Seen[J])continue;
            const double Sum=Best+FVector::Distance(Nodes[I],Nodes[J])+8.;
            if(Sum<Costs[J]&&Clear(Nodes[I],Nodes[J])){Costs[J]=Sum;Via[J]=I;}
        }
    }
    if(Via[1]==INDEX_NONE)return false;
    Path37.Reset();Leg37=0;
    for(int32 J=1;J>0;J=Via[J])Path37.Insert(Nodes[J],0);
    return true;
}

void AVisitor::Start37(int32 Index)
{
    if(!Driver37||!Cars.IsValidIndex(FirstCar36+Index)||Index<0)return;
    TravelTo(19);
    bFirstPerson=FParse::Param(FCommandLine::Get(),TEXT("DriveEyes"));
    const auto Car=Cars[FirstCar36+Index]->GetActorTransform();
    FVector P=Car.TransformPosition(FVector(438.,176.,0.));
    if(!Ground37(P))P=Car.TransformPosition(FVector(315.,167.,0.));
    Ground37(P);
    // Keep the 400 entrance to the player's left on the southern curb.
    const auto Look=(Car.GetLocation()-P).Rotation();
    SetActorLocationAndRotation(P+FVector(0,0,91),FRotator(0,Look.Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    GetController()->SetControlRotation(FRotator(-12,Look.Yaw,0));
    SetView();
    View->FieldOfView=bFirstPerson?83.f:66.f;
    Driver37->Anchor=GetActorLocation();
    Announce(TEXT("T   Approach & enter     V   View"));
    UE_LOG(LogTemp,Display,TEXT("Drive37 start bay %d feet %s"),Index,*P.ToString());
}

void AVisitor::Use37()
{
    if(!Driver37||bDrone)return;
    if(bDriving && Borrowed36==INDEX_NONE){ToggleTaxi();return;}
    if(Mode37==3)
    {
        Mode37=4;Clock37=0.;Brake37=true;
        Announce(TEXT("Parking before exit"));
        return;
    }
    if(Mode37!=0)return;
    const int32 I=Near36();
    if(I==INDEX_NONE){Announce(TEXT("P   Go to parked roadster"));return;}
    if(!GetCharacterMovement()->IsMovingOnGround()){Announce(TEXT("Wait for solid ground"));return;}
    if(!Safe37(Cars[I],Stance37)){Announce(TEXT("Not enough room for the door"));return;}
    if(!Plan37(Cars[I],Stance37)){Announce(TEXT("Walk a little closer to the door"));return;}
    Target37=I;PrevView36=bFirstPerson;
    bFirstPerson=false;Cabin37=false;
    SetView();
    WalkTarget36=-1;Mode37=1;Clock37=0.;Walk37=0.;MaxDoor37=0.;
    Last37=GetActorLocation();Leg37=0;NearGap37=999.;
    UE_LOG(LogTemp,Display,TEXT("Drive37 approach bay=%d legs=%d position=%s"),I-FirstCar36,Path37.Num(),*Last37.ToString());
}

void AVisitor::Free37()
{
    auto* Car=Active37();
    if(!Car)return;
    // Capture the final exit pose before resetting the camera and armature.
    const auto Face=FRotator(0,Car->GetActorRotation().Yaw+15.47,0);
    const FVector Feet=Stance37;
    Driver37->Capture(FTransform(Face,Feet));
    Park36();
    bDriving=false;
    SetActorLocationAndRotation(Feet+FVector(0,0,89.3),Face,false,nullptr,ETeleportType::TeleportPhysics);
    SetActorEnableCollision(true);
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    GetController()->SetControlRotation(FRotator(-9.,Face.Yaw,0.));
    Mode37=6;Clock37=0.;Door37=0.;
    Driver37->Walk=0.;Driver37->Speed=0.;Driver37->Anchor=GetActorLocation();
    Hinge37[Target37-FirstCar36]->SetRelativeRotation(FRotator::ZeroRotator);
    Exits37++;LastExit53=GT37;
    SetView();
    UE_LOG(LogTemp,Display,TEXT("Drive37 landed %s, %.3f deg maximum, pawn collision %d"),*Feet.ToString(),MaxDoor37,int32(GetActorEnableCollision()));
}

void AVisitor::Step37(float Dt)
{
    if(!Driver37)return;
    auto* Unit=Active37();
    Clock37+=Dt;
    GT37+=Dt;
    if(Mode37==1 && Unit)
    {
        auto* Motor=GetCharacterMovement();
        auto Here=GetActorLocation();
        const double Distance=FVector::Dist2D(Here,Last37);
        Last37=Here;Walk37+=Distance;
        const auto Local=Unit->GetActorTransform().InverseTransformPosition(Here);
        const double DX=FMath::Max(0.,FMath::Abs(Local.X)-231.);
        const double DY=FMath::Max(0.,FMath::Abs(Local.Y)-95.);
        NearGap37=FMath::Min(NearGap37,FMath::Sqrt(DX*DX+DY*DY));
        if(Clock37>10. || !Path37.IsValidIndex(Leg37))
        {
            Reset37();Announce(TEXT("Approach interrupted"));return;
        }
        const bool Final=Leg37==Path37.Num()-1;
        const auto Goal=Path37[Leg37];
        const double Left=FVector::Dist2D(Goal,Here);
        if(Left<(Final?3.5:13.5))
        {
            ++Leg37;
            if(Final)
            {
                FVector Landing37;
                if(!Safe37(Unit,Landing37)||FVector::Dist2D(Landing37,Stance37)>11. || !Motor->IsMovingOnGround())
                { Reset37();Announce(TEXT("Door area obstructed"));return;}
                AnchorDistance37=Left;
                Motor->StopMovementImmediately();Motor->DisableMovement();
                Driver37->Capture(Unit->GetActorTransform());
                Mode37=2;Clock37=0.;Cabin37=!Classic53&&PrevView36;
                SetActorEnableCollision(false);
                ++Checks37;
                UE_LOG(LogTemp,Display,TEXT("Drive37 reach %.2f cm walk, %.2f cm clearance, %.2f cm handoff, legs %d"),Walk37,NearGap37,Left,Leg37);
            }
        }
        else
        {
            Motor->MaxWalkSpeed=Final?FMath::Clamp(Left*4.1,29.,172.):178.;
            Motor->MaxAcceleration=980.;
            Motor->BrakingDecelerationWalking=1460.;
            const auto Dir=(Goal-Here).GetSafeNormal2D();
            AddMovementInput(Dir);
            auto Look=GetControlRotation();
            Look=FMath::RInterpTo(Look,FRotator(-14.,Dir.Rotation().Yaw,0.),Dt,3.);
            GetController()->SetControlRotation(Look);
        }
    }
    if(Mode37==4 && Unit)
    {
        if(FMath::Abs(DriveSpeed)<1.)
        {
            if(!Safe37(Unit,Stance37))
            {
                Mode37=3;
                Announce(TEXT("Exit blocked    /    Move to a clear spot"));
                UE_LOG(LogTemp,Display,TEXT("Drive37 exit blocked at %s"),*Unit->GetActorLocation().ToString());
            }
            else
            {
                if(!Classic53)Park53();
                Mode37=5;Clock37=0.;DriveSpeed=WheelAngle=0.f;
                Rear53=Glance53=Peeking53=Horn53=false;
                Brake37=false;Cabin37=!Classic53&&bFirstPerson;
                UE_LOG(LogTemp,Display,TEXT("Drive37 braking complete, safe standing area %s"),*Stance37.ToString());
            }
        }
    }
    if(Mode37==2 || Mode37==5)
    {
        Pose37(Dt);
        // Keep the pawn's location, map and any audio source tracking the hips.
        SetActorLocation(Hips37,false,nullptr,ETeleportType::TeleportPhysics);
        if(Clock37>=4.18)
        {
            if(Mode37==2)
            {
                Cars.Swap(0,Target37);Borrowed36=Target37;DriveSpeed=WheelAngle=0.f;
                Mode37=3;Clock37=0.;bDriving=true;
                SetActorLocationAndRotation(Unit->GetActorLocation()+FVector(0,0,90),FRotator(0,Unit->GetActorRotation().Yaw,0));
                bFirstPerson=Cabin37 || (Classic53&&PrevView36);
                GetController()->SetControlRotation(FRotator(bFirstPerson?-7.:-12.,GetActorRotation().Yaw,0.));
                SetView();
                ++Entries37;
                UE_LOG(LogTemp,Display,TEXT("Drive37 seated after 4.18 s, maximum opening %.3f deg, head %s"),MaxDoor37,*Head37.ToString());
                Announce(TEXT("W  Drive    Space  Brake    T  Park & exit"));
            }
            else Free37();
        }
        return;
    }
    if(Mode37==6 && Clock37>.47)
    {
        const bool Restore=bFirstPerson;
        Reset37();bFirstPerson=Restore;SetView();
        Announce(TEXT("On foot     T   Enter     P   Roadster"));
    }
    Pose37(Dt);
}




// Build the boarding camera in the vehicle's rigid reference frame. The arm
// still owns the player's ordinary first- and third-person controls.
void AVisitor::CalcCamera(float Dt,FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(Dt,OutResult);
    // Leave room over the shoulder in confined platforms. Preserve portrait zoom.
    if(Game&&Game->Rider49.Active&&!bFirstPerson&&!bDrone&&!bDriving&&Hero42)
        OutResult.FOV+=14.f*FMath::SmoothStep(154.f,289.f,ViewDistance);
    if(CineLens38>0.f){
        OutResult.Location=CineEye38;
        OutResult.Rotation=CineLook38;
        OutResult.FOV=CineLens38;
    }
    if(Game&&StudentIndex<0&&!bDriving)Game->Mirror38(OutResult);
    if(!Classic53&&Driver37&&StudentIndex<0&&!bDrone&&!bFirstPerson&&!CineLens38&&
       (Mode37==6||Mode37==1||(!Mode37&&GT37-LastExit53<2.2&&!SitStage47&&Game&&!Game->Rider49.Active)))
        FootCamera53(OutResult);
    if(!Driver37||!Mode37||!Active37())return;
    const auto Car=Active37()->GetActorTransform();
    const bool Ride=Mode37==3||Mode37==4;
    if(!Classic53&&Ride){
        FrameCar53(Dt,OutResult);
        if(bFirstPerson||Mode37==4||Rear53||Clock37>=1.07||Trip53>.01)return;
    }
    if(Ride && bFirstPerson)
    {
        auto Aim=GetControlRotation();
        Aim.Pitch=FMath::Clamp(FRotator::NormalizeAxis(Aim.Pitch)-17.,-46.,17.);
        Aim.Yaw=Car.Rotator().Yaw+FMath::Clamp(FRotator::NormalizeAxis(Aim.Yaw-Car.Rotator().Yaw),-98.,98.);
        Aim.Roll=Car.Rotator().Roll;
        OutResult.Location=Head37+Car.TransformVectorNoScale(FVector(-.5,0.,5.5));
        OutResult.Rotation=Aim;OutResult.FOV=102.f;return;
    }
    if((Mode37==2 || Mode37==5)&&Cabin37)
    {
        const double T=Mode37==2?Clock37:4.18-Clock37;
        const double Turn=T<1.68?17.:17.-79.*Ease37((T-1.68)/.5)+62.*Ease37((T-2.18)/.77);
        const auto Aim=FRotator(-20.-22.*Ease37((T-.08)/.44)*(1.-Ease37((T-2.8)/.95)),Car.Rotator().Yaw+Turn,Car.Rotator().Roll);
        OutResult.Location=Head37+Aim.Vector()*8.+FVector(0,0,7.);
        OutResult.Rotation=Aim;OutResult.FOV=98.f;return;
    }
    if(Mode37==6&&bFirstPerson)return;
    const FVector LocalPawn=Car.InverseTransformPosition(GetActorLocation());
    const FVector DoorEye(-208.,-451.,146.),DoorAim(-33.,-124.,86.);
    FVector Eye=DoorEye,Aim=DoorAim;
    double Lens=56.,Ease=1.;
    if(Mode37==1)
    {
        const FVector Radial=LocalPawn.GetSafeNormal2D();
        const double At=Ease37(1.-FVector::Dist2D(LocalPawn,FVector(-38,-146,0))/248.);
        Eye=FMath::Lerp(LocalPawn+Radial*347.+FVector(20.,0.,87.),DoorEye,At);
        Aim=FMath::Lerp(LocalPawn*.83+FVector(0,0,12.),DoorAim,At);
        Lens=65.+2.*At;Ease=Ease37(Clock37/.44);
    }
    else if(Mode37==2||Mode37==5)
    {
        const double T=Mode37==2?Clock37:FMath::Max(0.,4.18-Clock37);
        const double Turn=Ease37((T-.24)/1.82);
        const double Seat=Ease37((T-1.6)/1.39);
        const double Close=Ease37((T-3.13)/1.05);
        Eye=FMath::Lerp(DoorEye,FVector(-215.,-391.,142.),Turn);
        Eye=FMath::Lerp(Eye,FVector(-74.,-262.,176.),Seat);
        Aim=FMath::Lerp(DoorAim,FVector(-32.,-127.,90.),Turn);
        Aim=FMath::Lerp(Aim,FVector(19.,-60.,93.),Seat);
        Lens=67.-6.*Turn-10.*Seat;
        Eye=FMath::Lerp(Eye,FVector(-286.,-356.,193.),Close);
        Aim=FMath::Lerp(Aim,FVector(8.,-45.,86.),Close);
        Lens+=4.*Close;
        if(Mode37==5&&Clock37<.57&&!bFirstPerson)Ease=Ease37(Clock37/.57);
    }
    else if(Ride)
    {
        Eye=FVector(-286.,-356.,193.);Aim=FVector(8.,-45.,86.);Lens=55.;
        Ease=1.-Ease37(Clock37/1.07);
        if(Mode37==4||Ease<=0.)return;
    }
    else if(Mode37==6)Ease=1.-Ease37(Clock37/.47);
    const FVector Focus=Car.TransformPosition(Aim);
    FVector Camera=Car.TransformPosition(Eye);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Drive37Camera),false,this);
    Params.AddIgnoredActor(Active37());
    FHitResult Hit;
    if(GetWorld()->SweepSingleByChannel(Hit,Focus,Camera,FQuat::Identity,ECC_Camera,FCollisionShape::MakeSphere(8.f),Params))
        Camera=Hit.Location+(Focus-Hit.Location).GetSafeNormal()*8.;
    const auto Rotation=(Focus-Camera).Rotation();
    OutResult.Location=FMath::Lerp(OutResult.Location,Camera,Ease);
    OutResult.Rotation=FQuat::Slerp(OutResult.Rotation.Quaternion(),Rotation.Quaternion(),Ease).Rotator();
    OutResult.FOV=FMath::Lerp(OutResult.FOV,float(Lens),float(Ease));
}





void AVisitor::ProofTick37(float Dt)
{
    auto* PC=Cast<APlayerController>(GetController());if(!PC)return;
    auto Key=[&](FKey K,bool Press)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
            Press?IE_Pressed:IE_Released,Press?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    const int32 F=ProofFrame37++;
    if(F==-4)Key(EKeys::T,true);
    if(F==-2)Key(EKeys::T,false);
    const bool Film=FParse::Param(FCommandLine::Get(),TEXT("Film37"));
    const double Delta=Clock37;
    if(ProofStage37==0&&Mode37==3){ProofStage37=1;ProofStart37=F;}
    if(ProofStage37==1)
    {
        const int32 D=F-ProofStart37;
        if(D==28)Key(EKeys::V,true);
        if(D==30)Key(EKeys::V,false);
        if(D==32){Key(EKeys::W,true);Key(EKeys::A,true);}
        if(D==43)Key(EKeys::A,false);
        if(D==57)Key(EKeys::W,false);
        if(D==59){Key(EKeys::D,true);Key(EKeys::SpaceBar,true);}
        if(D==66)Key(EKeys::D,false);
        if(D==74)Key(EKeys::SpaceBar,false);
        if(D==78)Key(EKeys::V,true);
        if(D==80)Key(EKeys::V,false);
        if(D==92)Key(EKeys::T,true);
        if(D==94){Key(EKeys::T,false);ProofStage37=2;}
    }
    if(ProofStage37==2&&Mode37==0&&Exits37)
    {ProofStage37=3;ProofStart37=F;Key(EKeys::W,true);}
    if(ProofStage37==3&&F-ProofStart37==24)Key(EKeys::W,false);
    ReadControls(PC,Dt);
    if(F>=0)Sound37(true);
    bool Save=Film && F>=0;
    if(!Film)
    {
        if(F==-10)Save=true;
        if(Mode37==1&&F%26==0)Save=true;
        if(Mode37==2||Mode37==5)
        {
            for(double T:{.22,.54,.98,1.42,1.76,2.16,2.57,3.10,3.47,3.98})
                if(Delta<=T&&Delta+Dt>T)Save=true;
        }
        if(Mode37==3&&((F-ProofStart37==20)||(F-ProofStart37==41)||(F-ProofStart37==61)))Save=true;
        if(Mode37==0&&Exits37&&F-ProofStart37==12) Save=true;
    }
    if(Save)
    {
        const FString Shot=Film?FString::Printf(TEXT("frame-%04d.png"),F):
            FString::Printf(TEXT("still-%d-%04d.png"),Mode37,F+10);
        FScreenshotRequest::RequestScreenshot(Proof37/Shot,false,false);
        if(!Film || (F%10)==0) UE_LOG(LogTemp,Display,TEXT("Drive37 shutter %s stage=%d %.3fs opening=%.2f view=%d"),*Shot,Mode37,Delta,Door37,int32(bFirstPerson));
    }
    if((ProofStage37==3&&F-ProofStart37>=33) || F>760 || (F>25 && Mode37==0 && !Entries37))
    {
        Save37();
        UE_LOG(LogTemp,Display,TEXT("Drive37 proof end frames=%d entries=%d exits=%d"),F+1,Entries37,Exits37);
        FPlatformMisc::RequestExit(false);
    }
}



// Select from real network endpoints. There is no warp during a walk.
// CharacterMovement performs the same floor sweeps as with keyboard input.
void AVisitor::Visit38(int32 ID)
{
    const auto& Streets=Game->District;
    if(!Streets.Stops38.IsValidIndex(ID)||bDriving)return;
    GetCharacterMovement()->StopMovementImmediately();
    End38();
    SetDrone(false);
    WalkTarget36=-1;
    const FVector Foot=Streets.Stops38[ID];
    const FRotator Aim=(Streets.Look38[ID]-Foot).Rotation();
    Stop38=ID;
    bShowMap=false;
    SetActorLocationAndRotation(Foot+FVector(0,0,EyeHeight+8.),Aim,false,nullptr,ETeleportType::TeleportPhysics);
    const float Angle=ID==11?6.f:ID==12?-11.f:ID==10?-4.f:ID==7?12.f:ID>=15&&ID<18?14.f:ID==18?-18.f:-3.f;
    SetView();
    if(GetController())GetController()->SetControlRotation(FRotator(Angle,Aim.Yaw,0));
    View->FieldOfView=bFirstPerson?(ID==11?63.f:76.f):75.f;
    static const TCHAR* Names[]={TEXT("W 123   /   Playground"),TEXT("North Woods"),TEXT("Upper Walk"),
        TEXT("West Ridge"),TEXT("North Court"),TEXT("W 117   /   Playground"),TEXT("Hillside Walk"),
        TEXT("Carl Schurz Memorial"),TEXT("Lower Walk"),TEXT("Rock Walk"),TEXT("Bear and Faun"),
        TEXT("Morningside Pond"),TEXT("W 113   /   Stone steps"),TEXT("South Court"),TEXT("Ballfields"),TEXT("30 Morningside"),TEXT("Enclave"),TEXT("North transept"),TEXT("W 113   /   Landing")};
    Announce(Names[ID]);
    UE_LOG(LogTemp,Display,TEXT("Glen38 visit=%d feet=%s"),ID,*Foot.ToString());
}

void AVisitor::End38()
{
    if(Trail38!=INDEX_NONE){
        GetCharacterMovement()->StopMovementImmediately();
        Trail38=INDEX_NONE;
    }
}

void AVisitor::Hike38()
{
    if(Trail38!=INDEX_NONE){End38();Announce(TEXT("Free walk"));return;}
    if(bDriving||bDrone||bShowMap)return;
    const auto& R=Game->District.Route38;const auto Pt=GetActorLocation();
    double Best=1.e15;int32 Saved=INDEX_NONE;
    for(int32 I=0;I<R.Num();I++){
        const double D=FVector::DistSquared(Pt,R[I]);
        if(D<Best){Saved=I;Best=D;}
    }
    if(Saved<0||Best>940.*940.){Announce(TEXT("X    Pond       Z    West 113th"));return;}
    WalkTarget36=-1;
    if(Saved==0)Direction38=1;
    if(Saved==R.Num()-1)Direction38=-1;
    Trail38=Saved;Track38=Pt;Quiet38=0.;UserLook38=0.;GroundTime38=0.;AirTime38=0.;RouteDistance38=0.;
    Announce(Direction38==1?TEXT("Down to the waterfall"):TEXT("Up to West 113th"));
}

void AVisitor::Follow38(APlayerController* PC,float Dt,bool Fast)
{
    const auto& R=Game->District.Route38;
    if(!R.IsValidIndex(Trail38)||bDriving||bDrone||bShowMap){End38();return;}
    const auto Here=GetActorLocation();
    const double Step=FVector::Dist2D(Track38,Here);
    RouteDistance38+=Step;
    Quiet38=Step<.16?Quiet38+Dt:0.;
    Track38=Here;
    if(GetCharacterMovement()->IsMovingOnGround())GroundTime38+=Dt;else AirTime38+=Dt;
    const double Gap=FVector::Dist2D(Here,R[Trail38]);
    if(Gap<(Fast?37.:23.)){
        UE_LOG(LogTemp,Display,TEXT("Glen38 walk dir=%d node=%d feet=%.1f easting=%.2f northing=%.2f gap=%.2f"),Direction38,Trail38,Here.Z-89.,Here.Y*.01,Here.X*.01,Gap);
        Trail38+=Direction38;
        if(!R.IsValidIndex(Trail38)){
            UE_LOG(LogTemp,Display,TEXT("Glen38 arrived dir=%d horizontal=%.3f ground=%.3f air=%.3f"),Direction38,RouteDistance38*.01,GroundTime38,AirTime38);
            End38();
            const bool Down=Direction38>0;
            Stop38=Down?11:12;
            Direction38*=-1;
            Announce(Down?TEXT("Morningside Pond"):TEXT("West 113th Street"));
            if(!UserLook38)PC->SetControlRotation(Down?FRotator(6,-95.25,0):FRotator(-4,-86.,0));
            ++Finished38;return;
        }
    }
    if(Quiet38>1.85){
        UE_LOG(LogTemp,Warning,TEXT("Glen38 stalled dir=%d node=%d position=%s target=%s"),Direction38,Trail38,*Here.ToString(),*R[Trail38].ToString());
        End38();Announce(TEXT("Walk around the obstacle"));return;
    }
    FVector Dir=(R[Trail38]-Here).GetSafeNormal2D();
    auto* Motor=GetCharacterMovement();
    const bool Stairs=Trail38<=16;
    Motor->MaxWalkSpeed=Fast?(Stairs?232.f:377.f):(Stairs?164.f:187.f);
    Motor->MaxAcceleration=3180;
    AddMovementInput(Dir);
    Left38=FVector::Dist2D(Here,R[Trail38])*.01;
    for(int32 I=Trail38+Direction38;R.IsValidIndex(I);I+=Direction38)Left38+=FVector::Dist(R[I-Direction38],R[I])*.01;
    UserLook38=FMath::Max(0.,UserLook38-Dt);
    if(UserLook38<=0.){
        FVector Look38=R[Trail38];
        double Remaining=570.-FVector::Dist2D(Here,Look38);
        for(int32 I=Trail38+Direction38;Remaining>0&&R.IsValidIndex(I);I+=Direction38){
            const auto Delta=R[I]-Look38;
            Look38+=Delta*FMath::Min(1.,Remaining/FMath::Max(1.,Delta.Size2D()));
            Remaining-=Delta.Size2D();
        }
        FRotator Desired=(Look38-Here).Rotation();
        Desired.Pitch=(Direction38==1?(Stairs?-16.:-5.):(Stairs?6.:-6.))-(bFirstPerson?0.:6.);
        if(Direction38==1&&Left38<16.)Desired=FMath::Lerp(Desired,FRotator(6,-95.25,0),1.-Left38/16.);
        PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Desired,Dt,3.5f));
    }
}

void AVisitor::Boot38()
{
    FParse::Value(FCommandLine::Get(),TEXT("Album38="),Album38);
    FParse::Value(FCommandLine::Get(),TEXT("Movie38="),Movie38);
    Test38=FParse::Param(FCommandLine::Get(),TEXT("Walk38"));
    int32 Place38=12;
    if(!bTesting&&(Test38||!Album38.IsEmpty()||!Movie38.IsEmpty()||
           FParse::Value(FCommandLine::Get(),TEXT("Visit38="),Place38))){
        bFirstPerson=!FParse::Param(FCommandLine::Get(),TEXT("Third38"));
        Visit38(Place38);
    }
    if(Test38){
        int32 Room=0,Support=0;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(ForestStep),false,this);
        for(const auto& X:Game->District.Stops38){
            FHitResult H;const FVector Up(0.,0.,1.);
            const bool FloorOk=GetWorld()->LineTraceSingleByChannel(H,X+Up*38,X-Up*48,ECC_Visibility,Query);
            const bool CapsuleOk=!GetWorld()->OverlapBlockingTestByChannel(X+Up*96,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(30,87),Query);
            Room+=CapsuleOk;Support+=FloorOk;
            UE_LOG(LogTemp,Display,TEXT("Glen38 probe %s ground=%d clearance=%d delta=%.2f"),*X.ToString(),int(FloorOk),int(CapsuleOk),H.ImpactPoint.Z-X.Z);
        }
        FString Dir;
        TArray<uint8> Steps;
        int32 Hits38=0,Total38=0;double Delta38=0.;
        if(FParse::Value(FCommandLine::Get(),TEXT("Forest38="),Dir)&&FFileHelper::LoadFileToArray(Steps,*(Dir/TEXT("steps.dat")))){
            Total38=Steps.Num()/12;
            for(int J=0;J<Total38;J++){
                float X[3]; FMemory::Memcpy(X,Steps.GetData()+J*12,12);
                FHitResult Hit;
                FVector C(X[1]*100.,X[0]*100.,X[2]*100.);
                const bool Ground=GetWorld()->LineTraceSingleByChannel(Hit,C+FVector(0,0,47),C-FVector(0,0,47),ECC_Visibility,Query);
                const double Err=Ground?FMath::Abs(Hit.ImpactPoint.Z-C.Z):500;
                Delta38=FMath::Max(Err,Delta38);
                if(Err<.5)Hits38++;else UE_LOG(LogTemp,Warning,TEXT("Glen38 step %d expected=%s actual=%s"),J,*C.ToString(),*Hit.ImpactPoint.ToString());
            }
        }
        UE_LOG(LogTemp,Display,TEXT("Glen38 steps ground=%d/%d maxcm=%.4f"),Hits38,Total38,Delta38);
        UE_LOG(LogTemp,Display,TEXT("Glen38 endpoints support=%d/%d room=%d/%d"),Support,Game->District.Stops38.Num(),Room,Game->District.Stops38.Num());
    }
}

void AVisitor::Tick38(float Dt)
{
    const int32 F=Frame38++;
    auto* PC=Cast<APlayerController>(GetController());if(!PC)return;
    if(Test38){
        if(F==6)Hike38();
        if(Finished38==1&&ReverseFrame38<0) ReverseFrame38=F+21;
        if(F>=0&&F==ReverseFrame38)Hike38();
        if(Trail38!=INDEX_NONE)Follow38(PC,Dt,FParse::Param(FCommandLine::Get(),TEXT("Quick38")));
        if((F>15&&Trail38==INDEX_NONE&&(Finished38==0||Finished38>=2||(ReverseFrame38>0&&F>ReverseFrame38)))||F>16500){
            UE_LOG(LogTemp,Display,TEXT("Glen38 exercise frames=%d arrived=%d"),F,Finished38);
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if(!Movie38.IsEmpty()){
       Film39(Dt,F,PC);return;
    }
    if(F>=0&&F%16==0){
        const int32 K=F/16;
        static const int32 Stops[]={11,12,10,7,8,4,3,5,1,13,14,0,6,2,9,15,16,17,18};
        if(K>=Game->District.Stops38.Num()){FPlatformMisc::RequestExit(false);return;}
        Visit38(Stops[K]);
    }
    if(F>=0&&F%16==14){
        const FString Path=Album38/FString::Printf(TEXT("park-%02d.png"),Stop38);
        FScreenshotRequest::RequestScreenshot(Path,false,false);
        UE_LOG(LogTemp,Display,TEXT("Glen38 photo %d at %s"),Stop38,*GetActorLocation().ToString());
    }
}

void AVisitor::Film38(float Dt,int32 F,APlayerController* PC)
{

    const bool Study=FParse::Param(FCommandLine::Get(),TEXT("Study38"));
    const int32 K=Study?F*5:F;
    if(K>=600){
        if(!Study)Save37();
        UE_LOG(LogTemp,Display,TEXT("Glen38 film complete frames=%d"),F);
        FPlatformMisc::RequestExit(false);return;
    }
    if(F==-16){
        bFirstPerson=false; Visit38(18);Direction38=1;
    }
    if(F==-9)Hike38();
    if(Trail38>=0)Follow38(PC,Dt,false);
    auto Pt=[](double X,double Y,double Z){return FVector(Y,X,Z)*100.;};
    auto Look=[&](FVector Origin,FVector Aim,double Lens){
        CineEye38=Origin;CineLook38=(Aim-Origin).Rotation();CineLens38=Lens;
    };
    double T=FMath::Max(0.,K/149.);
    const auto Feet=GetActorLocation()-FVector(0,0,89);
    if(K<150){
        if(F==-14)Smooth38=Feet;
        Smooth38=FMath::VInterpTo(Smooth38,Feet,Dt,5.4f);
        const FVector H=FVector(.264,1.,0.).GetSafeNormal2D();
        const FVector Side(-H.Y,H.X,0.);
        Look(Smooth38-H*(345.+20.*T)+FVector(0,0,357.-72.*T)+Side*(68.-87.*T),
            Smooth38+FVector(0,0,115.)+H*77.,68.-8.*T);
    }else if(K<246){
        T=(K-150)/95.;
        if(K==150){End38();bFirstPerson=true;Visit38(10);}
        Look(Pt(449.4-1.94*T,-154.84+.93*T,-27.88+.82*T),
            Pt(444.24,-158.3,-27.29+.37*T),59.-4.*T);
    }else if(K<378){
        T=(K-246)/131.;
        if(K==(Study?250:246)){End38();bFirstPerson=true;Visit38(11);}
        Look(Pt(460.73-4.58*T,-197.6+3.21*T,-29.19+.27*T),
            Pt(424.57,-201.1,-26.51+.32*T),58.-7.5*T);
    }else if(K<486){
        T=(K-378)/107.;
        Look(Pt(434.35-1.38*T,-201.37+1.7*T,-30.24+1.26*T),
            Pt(425.36-2.15*T,-200.84,-30.06+3.91*T),65.-7.*T);
    }else {
        T=(K-486)/113.;
        Look(Pt(443.9+3.4*T,-196.47-1.55*T,-29.92+3.64*T),
            Pt(421.26,-200.92,-25.56+.86*T),64.+17.*T);
    }
    if(K<0)return;
    if(!Study)Sound37(true);
    if(!Study||F%6==2||F==119){
        const FString Filename=Movie38/FString::Printf(TEXT("frame-%04d.png"),K);
        FScreenshotRequest::RequestScreenshot(Filename,false,false);
        if(Study||K%30==0)
            UE_LOG(LogTemp,Display,TEXT("Glen38 shutter=%d position=%s camera=%s"),K,*GetActorLocation().ToString(),*CineEye38.ToString());
    }
}

#include "Sight53.inl"
#include "Mirror53.inl"
