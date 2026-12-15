#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Character.h"
#include "GameFramework/HUD.h"
#include "District.h"
#include "Campus.generated.h"

namespace Station48 {struct FTransit;}

struct FRider49
{
    bool Active=false,Inside=false,CanWait=false,Through=false,Terminal=false,Holding=false;
    int32 Stop=-1,Track=-1,Car=-1;
    double Seconds=0.,Speed=0.,Leaf=0.,LocalX=0.,LocalY=0.,Meters=0.;
    FVector Ahead=FVector::ZeroVector;
};

struct FDestination
{
    FString Name, Building, Level;
    FVector Feet = FVector::ZeroVector;
    double Yaw = 0;
};

struct FFootprint
{
    FString Name;
    TArray<FVector2D> Boundary;
    TArray<int32> Floors;
    TSet<FString> PublishedLabels;
    int32 Entrance = 0;

    // Squared distance to the polygon, including its interior, in cm.
    double DistanceSq(const FVector2D& P) const;
};

UCLASS()
class ACampusGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACampusGameMode();
    virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
    virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
    TArray<FDestination> Places;
    TArray<int32> Landmarks;
    TArray<FFootprint> Buildings;
    FBox2D MapBounds = FBox2D(ForceInit);
    FString Problem;
    FSurveyRoads District;
    TArray<FVector> PlazaFinish45;
    TArray<FVector> FieldSeats47;
    TArray<FVector4> MallSeats50;
    TSharedPtr<Station48::FTransit> Rail48;
    int32 Metro48=INDEX_NONE;
    FVector RailMix48=FVector::ZeroVector;
    FVector RailSound49=FVector::ZeroVector;
    FRider49 Rider49;
    bool Wait49=false;
    int32 Metro49=INDEX_NONE;
    int32 Hospital52=INDEX_NONE;
    void UpdateRail48(double Dt,const FVector& Feet,bool OnFoot);
    UPROPERTY() TObjectPtr<USceneComponent> Hub36;
    int32 Pane36=0,Metal36=0,Gap36=0;
    int32 FirstPlace = 0;
    int32 NearestBuilding(const FVector& P, double& Distance) const;
    int32 ClosestFloor(int32 Building, double FeetZ) const;
    void Mirror38(const FMinimalViewInfo& Shot);
    UPROPERTY() TObjectPtr<class USceneCaptureComponent2D> Reflection38;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> WaterMID38;
    FVector LastEye38=FVector::ZeroVector;
    FRotator LastAim38=FRotator::ZeroRotator;
    double RenderStamp38=-1;
    TArray<class UProceduralMeshComponent*> Bed38;
    void ValidateScene();
    struct FFitting39{FVector At; int32 Type;};
    TArray<FFitting39> Fittings39;
    TArray<class UPointLightComponent*> Pool39;
    TArray<class USpotLightComponent*> Facade39;
    TArray<class USpotLightComponent*> Court46;
    TArray<float> Candelas46;
    TArray<class UMaterialInstanceDynamic*> Bulbs39,Glass39;
    TArray<float> Strength39;
    TArray<class UMaterialInstanceDynamic*> Flow39;

    TArray<FVector> LastCluster39;
    class UDirectionalLightComponent* Sun39=nullptr;
    class USkyLightComponent* Sky39=nullptr;
    class UExponentialHeightFogComponent* Air39=nullptr;
    class UMaterialInstanceDynamic* Hue39=nullptr;
    class APostProcessVolume* FilmGrade39=nullptr;
    double Hour39=18.35, Lit39=0., Night39=0., Delta39=0., Prior39=-1., Capture39=0.;
    int32 Count39=0, Windows39=0, Colors39=0, City39=0;
    void Register39(const FVector& P,int32 Type);
    void Init39();
    void Light39(const FVector& Spot,bool Jump=false);


private:
    bool Glen38();
    int32 Retired38=0;
    TArray<class UProceduralMeshComponent*> Water38;
    bool ImportScene(const FString& File);
    void SunAndSky();
    UPROPERTY() TObjectPtr<AActor> Start;
    UPROPERTY() TObjectPtr<AActor> Site;
};

UCLASS()
class AVisitor : public ACharacter
{
    GENERATED_BODY()
public:
    AVisitor();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    void TravelTo(int32 Destination);
    bool bShowMap = false;
    bool bShowHud = true;
    bool bDrone = false;
    bool bFirstPerson = false;
    bool bDriving = false;
    bool HasHero42() const { return Hero42 != nullptr; }
    bool bTurning36=false, bDoorNear36=false;
    void Visit38(int32 ID);
    void End38();
    void Hike38();
    void Follow38(APlayerController* PC,float Dt,bool Fast);
    void Boot38();
    bool Run39=true;
    void Profile39(int32 F,APlayerController* PC);
    double Mark39=0.,Sample39=0.;
    bool TestPass39=true;

    void Time39(float Dt);
    void Film39(float Dt,int32 F,APlayerController* PC);
    void Lights39();
    void Plate39(int32 F, APlayerController* PC);
    void CheckClock39(int32 F,APlayerController* PC);
    FString Album39;
    FString Survey46;
    FString Survey48;
    TSharedPtr<struct FRailTest48> RailTest48;
    void Observe48(float Dt,int32 Frame);
    FString RidePath49;
    TSharedPtr<struct FTripTest49> Trial49;
    void Prove49(float Dt,int32 Frame);
    void Observe46(int32 Frame);
    FString BenchPath47;
    TSharedPtr<struct FSeatTest47> TestSeat47;
    int32 Seat47=INDEX_NONE, SitStage47=0;
    double Elapsed47=0., Dip47=0., Rest47=0., Heading47=0., Landing47=0.;
    FVector Mark47=FVector::ZeroVector;
    FTransform ShoeSocket47[2];
    bool StandRequested47=false;
    int32 ClosestSeat47()const;
    bool SitControls47(APlayerController* PC,float Dt);
    bool BeginSeat47();
    void ExitSeat47();
    void MoveSeat47(float Dt);
    void PoseSeat47(class UCampusGait* Gait);
    void CheckSeat47(float Dt,int32 F);
    FString CheckPath46;
    TSharedPtr<struct FDoorTest46> DoorTest46;
    void CheckDoors46(float Dt,int32 F);
    double Target39=0.,Scrub39=0.,Shift39=0.,Start39=0.;
    int32 Frame39=-50;
    bool Track39=false,Verify39=false,Fast39=false,Profiling39=false;
    TArray<double> Perf39;
    TArray<class USpotLightComponent*> Beams39;
    TArray<class UMaterialInstanceDynamic*> Head39;

    void Tick38(float Dt);
    FVector Smooth38=FVector::ZeroVector,CineEye38=FVector::ZeroVector;
    FRotator CineLook38=FRotator::ZeroRotator;
    float CineLens38=0.;
    void Film38(float Dt,int32 F,APlayerController* PC);
    int32 Trail38=INDEX_NONE,Direction38=1,Finished38=0,Stop38=12,Frame38=-52,ReverseFrame38=-1;
    FVector Track38=FVector::ZeroVector;
    double Quiet38=0,Left38=0,UserLook38=0,GroundTime38=0,AirTime38=0,RouteDistance38=0;
    bool Test38=false;
    FString Album38,Movie38;
    int32 WalkTarget36=-1,WalkSign36=1;
    TConstArrayView<FVector2D> SurveyWalk36() const;
    double RouteMeters36=0;
    float DriveSpeed = 0;
    bool NearTaxi() const;
    int32 Near36() const;
    int32 FirstCar36=INDEX_NONE,Borrowed36=INDEX_NONE;
    const AActor* Curb52()const
    {
        if(FirstCar36<0||!Cars.IsValidIndex(FirstCar36+18))return nullptr;
        return Cars[Borrowed36==FirstCar36+18?0:FirstCar36+18].Get();
    }
    bool PrevView36=false;
    TArray<USceneComponent*> Wheels36;
    virtual void CalcCamera(float DeltaTime,FMinimalViewInfo& OutResult) override;
    int32 Mode37=0,Target37=INDEX_NONE,Leg37=0;
    int32 Entries37=0,Exits37=0,Checks37=0;
    double Clock37=0.,Walk37=0.,Door37=0.,BrakePulse37=0.,GT37=0.,Approach37=0.;
    double AnchorDistance37=0.,MaxDoor37=0.,NearGap37=0.,FarGap37=0.;
    bool Brake37=false,Cabin37=false,Entering37=true,ExitReady37=false;
    // Control data shared by the physical chassis, driver, instruments, audio
    // and camera. Speeds remain in cm/s. Acceleration uses m/s^2, trip uses m.
    bool Classic53=false,Glance53=false,Rear53=false,Peeking53=false,Horn53=false;
    double LastExit53=-10.,RPM53=800.,Trip53=0.,Gas53=0.,Force53=0.,Side53=0.;
    int32 Gear53=1;
    TSharedPtr<struct FCluster53> Cluster53;
    TSharedPtr<struct FMirror53> Mirror53;
    TSharedPtr<struct FChassis53> Chassis53;
    TSharedPtr<struct FCabSight53> Sight53;
    void Wheels53(float Dt,float Throttle,float Steer,bool Brake);
    void Park53();
    void Instruments53();
    void Reflect53(float Dt);
    void Pilot53(APlayerController* PC,float Dt,float DX,float DY);
    void FrameCar53(float Dt,FMinimalViewInfo& Result);
    bool FootCamera53(FMinimalViewInfo& Result);
    void Begin53();
    TSharedPtr<struct FDriver37> Driver37;
    TArray<int32> Body37;
    TArray<USceneComponent*> Hinge37,Steering37;
    TArray<class UMaterialInstanceDynamic*> Lamps37;
    TArray<FVector> Path37;
    FVector Stance37,Last37,Head37,Hips37,Eye37;
    FRotator Face37;
    float Blend37=0.f;
    FString Proof37;
    int32 ProofFrame37=-48,ProofStage37=0,ProofStart37=0;
    TSharedPtr<struct FMix37> Mix37;
    void Sound37(bool Capture);
    void Save37();
    void Boot37();
    void Start37(int32 Index);
    void Reset37();
    void Use37();
    void Step37(float Dt);
    void Pose37(float Dt);
    bool Ground37(FVector& P,AActor* Ignore=nullptr)const;
    bool Safe37(AActor* Unit,FVector& End)const;
    bool Plan37(AActor* Unit,const FVector& End);
    AActor* Active37()const;
    FString Label37()const;
    void ProofTick37(float Dt);
    void Free37();


    void Fleet36();

    void Park36();
    void Spin36(double Meters36);
    void Cast36();
    void MoveCast36(float Dt);
    int32 CrowdSize36=0;
    TSharedPtr<struct FStroll36> Stroll36;
    FVector TaxiPoint() const;
    int32 Selected = INDEX_NONE;
    int32 Floor = 0;
    FString Toast;
    double ToastEnd = 0;
    double EyeHeight = 87.0;
private:
    UPROPERTY() TObjectPtr<class USpringArmComponent> Boom;
    UPROPERTY() TObjectPtr<class UCameraComponent> View;
    UPROPERTY() TObjectPtr<USceneComponent> Figure;
    UPROPERTY(Transient) TObjectPtr<AActor> Hero42;
    UPROPERTY(Transient) TObjectPtr<class USkeletalMeshComponent> HeroBody42;
    UPROPERTY(Transient) TObjectPtr<class USkeletalMeshComponent> HeroFace42;
    UPROPERTY(Transient) TArray<TObjectPtr<class USkinnedMeshComponent>> Garments42;
    UPROPERTY(Transient) TObjectPtr<class URectLightComponent> North42;
    UPROPERTY(Transient) TObjectPtr<class URectLightComponent> Ground42;
    float SkyGain42=30.f;
    float HeroTestTime42 = -1.f, HeroLog42 = 0.f;
    FString HeroFrames42;
    int32 HeroFrame42=0, HeroTail42=0;
    int32 HeroState42 = -1;
    bool bHeroPortrait42 = false, bTraceHero42 = false;
    FVector Hand42 = FVector::ZeroVector, Foot42 = FVector::ZeroVector;
    float PriorDistance42 = 325.f;
    void Boot42();
    TSharedPtr<struct FStepTest45> TestSteps45;
    void BeginSteps45();
    void TickSteps45(float Dt);
    void TraceShoes45();
    void PaceSteps45(bool Run);
    bool SkipStairs45=false;
    TSharedPtr<struct FStepRig45> StepRig45;
    void PlaceFeet45(class UCampusGait* Gait,float Dt,bool Allowed);
    TSharedPtr<struct FBoardRig43> Board43;
    void FitDriver43();
    void SampleDriver43(int32 A,int32 B,float Blend,const FTransform& Car);
    bool DriveHero43(class UCampusGait* Gait,float Dt);
    void Pose42(float Dt);
    void Orbit42(APlayerController* PC);
    void Lens42();
    void Exercise42(float Dt);
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    UPROPERTY() TObjectPtr<ACampusGameMode> Game;
    UPROPERTY() TObjectPtr<class USoundWaveProcedural> Ambience;
    UPROPERTY() TObjectPtr<class UAudioComponent> Speaker;
    TArray<uint8> AtmospherePCM;
    int32 AudioCursor = 0;
    float AtmosphereGain = .035f;
    void StartAmbience();
    void PumpAmbience(float Dt);
    TArray<USceneComponent*> Arms, Thighs, Knees, Elbows;
    float Phase = 0, Motion = 0;
    float ViewDistance = 420;
    bool bTesting = false;
    int32 TestFailures = 0;
    int32 TestStep = 0;
    float TestTime = 0;
    FString ShotPath;
    int32 ShotFrames = 0;
    int32 LookoutIndex35 = 0;
    int32 GroundIndex35 = 18;
    void Lookout35(int32 Which);
    int32 DoorTurns36=0,RouteAir36=0,StepSurveys36=0;
    bool bArmed36=true,bArrived36=false;
    double DoorTime36=0.,Pause36=0.,Recover36=0.,Stuck36=0.;
    FVector2D LastWalk36=FVector2D::ZeroVector;
    void Entrance36(float Dt);
    void Turn36();
    void Route36(bool Reverse);
    void Pace36(float Dt);
    bool bPaceValid36=false;
    FVector LastPace36=FVector::ZeroVector;
    double BodyAmplitude36=0., Phase36=0., SmoothedZ36=0.;
    void Walk36(APlayerController* PC,float Dt);
    void Cinema36();
    FString Reel36, Gallery36;
    void Album36();
    int32 ReelFrame36=-95;
    FString FramesDirectory;
    int32 FrameNumber = -65;
    void RecordTour(float Dt);
    void RecordGolden(float Dt);
    void CreateFigure();
    void Animate(float Dt);
    void SetView();
    void SetDrone(bool bOn);
    void ReadControls(APlayerController* PC, float Dt);
    void Announce(const FString& Message);
    void Exercise(float Dt);
    void CreateStreetLife();
    void UpdateTraffic(float Dt);
    void ToggleTaxi();
    void Drive(APlayerController* PC, float Dt);
    float WheelAngle = 0;
    TArray<double> Odometers;
    TSharedPtr<struct FBroadway50> Broadway50;
    bool TrafficClear(int32 Id,const FVector& P,double Yaw) const;
    void FollowPath(float Dt);
    int32 StudentIndex = INDEX_NONE;
    float Pace = 0;
    FVector PathA, PathB;
    float Progress = 0;
    UPROPERTY() TArray<TObjectPtr<AActor>> Cars;
};

UCLASS()
class ACampusHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
