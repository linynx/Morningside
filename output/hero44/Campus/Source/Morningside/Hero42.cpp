#include "Campus.h"
#include "HeroGait.h"
#include "HeroFace43.h"

#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Misc/CommandLine.h"
#include "UnrealClient.h"
#include "Misc/PackageName.h"
#include "TrackFit.inl"
#include "HeroDenim43.inl"
#include "PlazaBounce.inl"

namespace
{
UAnimSequence* LoadMotion42(const TCHAR* Suffix)
{
    const FString Name=FString(TEXT("AS_MH_Neutral_"))+Suffix;
    for (const TCHAR* Folder : {TEXT("/Game/HeroMotion/"),TEXT("/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/")})
    {
        const FString File=FString(Folder)+Name;
        if(!FPackageName::DoesPackageExist(File))continue;
        auto* Clip=LoadObject<UAnimSequence>(nullptr,*(File+TEXT(".")+Name));
        if(!Clip||!Clip->GetSkeleton()||Clip->GetPlayLength()<=.001f)continue;
        UE_LOG(LogTemp,Display,TEXT("Hero42 motion=%s length=%.3f markers=%d skeleton=%s"),*Clip->GetPathName(),
               Clip->GetPlayLength(),Clip->AuthoredSyncMarkers.Num(),*Clip->GetSkeleton()->GetPathName());
        return Clip;
    }
    UE_LOG(LogTemp,Error,TEXT("Hero42 missing motion %s"),*Name);
    return nullptr;
}
}

void AVisitor::Boot42()
{
    const TCHAR* Cmd=FCommandLine::Get();
    FString Asset;
    if(!FParse::Value(Cmd,TEXT("Hero42="),Asset)||Asset.IsEmpty())return;
    UClass* Blueprint=LoadClass<AActor>(nullptr,*Asset);
    if(!Blueprint)
    {
        UE_LOG(LogTemp,Error,TEXT("Hero42 cannot load class %s"),*Asset);
        return;
    }
    UAnimSequence* Stand=LoadMotion42(TEXT("Stand_Idle_Loop"));
    UAnimSequence* Walk=LoadMotion42(TEXT("Walk_Loop_F"));
    UAnimSequence* Jog=LoadMotion42(TEXT("Run_Loop_F"));
    if(!Stand||!Walk||!Jog)return;

    float Yaw=-90.f,Z=-.35f;
    FParse::Value(Cmd,TEXT("HeroYaw42="),Yaw);
    FParse::Value(Cmd,TEXT("HeroZ42="),Z);
    const FTransform Relative(FRotator(0,Yaw,0),FVector(0,0,Z-GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
    FActorSpawnParameters Params;
    Params.Owner=this;
    Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Hero=GetWorld()->SpawnActor<AActor>(Blueprint,Relative*GetActorTransform(),Params);
    if(!Hero)return;
    Hero->SetActorEnableCollision(false);
    Hero->AttachToComponent(GetRootComponent(),FAttachmentTransformRules::KeepRelativeTransform);
    Hero->SetActorRelativeTransform(Relative,false,nullptr,ETeleportType::TeleportPhysics);
    TInlineComponentArray<USkinnedMeshComponent*> Parts(Hero);
    USkeletalMeshComponent* Body=nullptr;
    USkeletalMeshComponent* Face=nullptr;
    for(auto* Part:Parts)
    {
        UE_LOG(LogTemp,Display,TEXT("Hero42 component=%s type=%s mesh=%s bones=%d materials=%d leader=%s visible=%d"),
            *Part->GetName(),*Part->GetClass()->GetName(),*GetNameSafe(Part->GetSkinnedAsset()),Part->GetNumBones(),
            Part->GetNumMaterials(),*GetNameSafe(Part->LeaderPoseComponent.Get()),int(Part->IsVisible()));
        if(!Part->GetSkinnedAsset())continue;
        if(auto* Skeletal=Cast<USkeletalMeshComponent>(Part))
        {
            if(Skeletal->GetFName()==TEXT("Body"))Body=Skeletal;
            if(Skeletal->GetFName()==TEXT("Face"))Face=Skeletal;
            if(!Body&&Part->GetBoneIndex(TEXT("foot_l"))>=0&&Part->GetBoneIndex(TEXT("hand_r"))>=0)Body=Skeletal;
            if(!Face&&Part->GetBoneIndex(TEXT("FACIAL_C_FacialRoot"))>=0)Face=Skeletal;
        }
    }
    if(!Body||!Face||Body==Face)
    {
        UE_LOG(LogTemp,Error,TEXT("Hero42 cannot identify Body and Face in %s"),*Asset);
        Hero->Destroy();
        return;
    }
    // Only replace the body graph. In particular don't overwrite the
    // RigLogic post-process graphs or turn the face into a rigid attachment.
    Body->SetLeaderPoseComponent(nullptr);
    Body->SetAnimInstanceClass(UCampusGait::StaticClass());
    auto* Gait=Cast<UCampusGait>(Body->GetAnimInstance());
    if(!Gait)
    {
        UE_LOG(LogTemp,Error,TEXT("Hero42 could not initialize gait"));
        Hero->Destroy();
        return;
    }
    Gait->Stand=Stand; Gait->Walk=Walk; Gait->Jog=Jog;
    TrackFit42::Fit(Hero,Body);
    // The original groom remains linked to the face. Use a per-player
    // lighting channel rather than increasing exposure on the streets.
    for(auto* Part:Parts)Part->SetLightingChannels(true,true,false);
    North42=PlazaBounce42::Window(this,FVector(172,118,153),210,172,FLinearColor(.88,.928,1.));
    Ground42=PlazaBounce42::Window(this,FVector(145,-84,6),208,91,FLinearColor(1.,.8,.65));
    FParse::Value(Cmd,TEXT("Bounce42="),SkyGain42);
    Hero42=Hero;
    HeroBody42=Body;
    HeroFace42=Face;
    FitDriver43();
    Body->AddTickPrerequisiteActor(this);
    Body->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    for(auto* Part:Parts)
    {
        if(Part==Body||!Part->GetSkinnedAsset())continue;
        Part->AddTickPrerequisiteComponent(Body);
        Part->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        if(Part==Face)continue;
        Garments42.Add(Part);
        PlazaBounce42::Fabric(Part);
        if(auto* Garment=Cast<USkeletalMeshComponent>(Part))
        {
            if(!Garment->LeaderPoseComponent.IsValid()&&!Garment->GetAnimInstance()&&
               Garment->GetBoneIndex(TEXT("pelvis"))>=0)
                Garment->SetLeaderPoseComponent(Body);
        }
    }
    if(HeroDenim43::Fit(Hero,Body,Parts)&&!FParse::Param(Cmd,TEXT("NoMask43"))&&
        FPackageName::DoesPackageExist(TEXT("/Game/Movement/MI_CampusSleeves")))
    {
        if(auto* Skin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Movement/MI_CampusSleeves.MI_CampusSleeves")))
        {
            Body->SetMaterial(0,Skin);
            UE_LOG(LogTemp,Display,TEXT("Denim43 covered leg material installed"));
        }
    }
    UCampusFace43::Install(Body,Face);
    Figure->SetHiddenInGame(true,true);
    Figure->SetVisibility(false,true);
    GetCharacterMovement()->RotationRate=FRotator(0,485,0);
    GetCharacterMovement()->BrakingDecelerationWalking=755.f;
    GetCharacterMovement()->bUseSeparateBrakingFriction=true;
    GetCharacterMovement()->BrakingFriction=1.6f;
    ViewDistance=347.f;
    FParse::Value(Cmd,TEXT("HeroDistance42="),ViewDistance);
    ViewDistance=FMath::Clamp(ViewDistance,62.f,770.f);
    bHeroPortrait42=ViewDistance<=160.f;
    if(FParse::Param(Cmd,TEXT("Third38")))bFirstPerson=false;
    SetView();
    if(auto* PC=Cast<APlayerController>(GetController()); PC&&!bFirstPerson&&!bDrone)
    {
        float Orbit=0.f,Pitch=bHeroPortrait42?-2.f:-6.f;
        FParse::Value(Cmd,TEXT("HeroOrbit42="),Orbit);
        FParse::Value(Cmd,TEXT("HeroPitch42="),Pitch);
        PC->SetControlRotation(FRotator(Pitch,GetActorRotation().Yaw+Orbit,0));
    }
    if(FParse::Param(Cmd,TEXT("HeroTest42"))) HeroTestTime42=0.f;
    if(FParse::Value(Cmd,TEXT("HeroFrames42="),HeroFrames42)&&!HeroFrames42.IsEmpty())
    {
        IFileManager::Get().MakeDirectory(*HeroFrames42,true);
        HeroTestTime42=0.f;
        ShotPath.Reset();
    }
    bTraceHero42=FParse::Param(Cmd,TEXT("HeroTrace42"));
    SkipStairs45=FParse::Param(Cmd,TEXT("NoStairs45"));
    BeginSteps45();
    UE_LOG(LogTemp,Display,TEXT("Hero42 ready=%s yaw=%.1f z=%.2f distance=%.0f body=%s skeleton=%s post=%s face=%s faceAnim=%s facePost=%s garments=%d test=%d"),
        *Hero->GetName(),Yaw,Z,ViewDistance,*Body->GetName(),*GetNameSafe(Body->GetSkeletalMeshAsset()->GetSkeleton()),
        *GetNameSafe(Body->GetPostProcessInstance()),*Face->GetName(),*GetNameSafe(Face->GetAnimInstance()),
        *GetNameSafe(Face->GetPostProcessInstance()),Garments42.Num(),int(HeroTestTime42>=0.f));
}

void AVisitor::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Reason==EEndPlayReason::Destroyed&&IsValid(Hero42))Hero42->Destroy();
    Hero42=nullptr;
    HeroBody42=nullptr;
    HeroFace42=nullptr;
    Garments42.Reset();
    Super::EndPlay(Reason);
}

void AVisitor::Lens42()
{
    const float Portrait=1.f-FMath::SmoothStep(105.f,302.f,ViewDistance);
    Boom->SetRelativeLocation(FVector(0,0,FMath::Lerp(17.f,82.5f,Portrait)));
    View->FieldOfView=FMath::Lerp(69.f,49.f,Portrait);
}

void AVisitor::Orbit42(APlayerController* PC)
{
    bFirstPerson=false;
    bHeroPortrait42=!bHeroPortrait42;
    if(bHeroPortrait42)PriorDistance42=FMath::Max(265.f,ViewDistance);
    ViewDistance=bHeroPortrait42?104.f:PriorDistance42;
    SetView();
    PC->SetControlRotation(FRotator(bHeroPortrait42?-1.f:-6.f,GetActorRotation().Yaw+(bHeroPortrait42?180.:0.),0));
}

// Optional automated run uses the same capsule, ground contacts and input
// accumulation as the player. No teleporting or animation-only pose changes.
void AVisitor::Exercise42(float Dt)
{
    const bool Walk=HeroTestTime42>=.5f&&HeroTestTime42<2.1f;
    const bool Jog=HeroTestTime42>=2.1f&&HeroTestTime42<3.6f;
    if(Walk||Jog)
    {
        GetCharacterMovement()->MaxWalkSpeed=Jog?394.f:150.f;
        GetCharacterMovement()->MaxAcceleration=Jog?1100.f:835.f;
        AddMovementInput(GetActorForwardVector().GetSafeNormal2D(),1.f);
    }
    HeroTestTime42+=HeroFrames42.IsEmpty()?Dt:FMath::Min(Dt,.1f);
    if(!HeroFrames42.IsEmpty())
    {
        static const float CaptureTimes[]={.44f,1.21f,1.66f,2.85f,3.32f,4.43f};
        if(HeroFrame42<6&&HeroTestTime42>=CaptureTimes[HeroFrame42]&&!FScreenshotRequest::IsScreenshotRequested())
        {
            const FString File=HeroFrames42/FString::Printf(TEXT("hero-%02d.png"),++HeroFrame42);
            UE_LOG(LogTemp,Display,TEXT("Hero42 shutter t=%.3f %s"),HeroTestTime42,*File);
            FScreenshotRequest::RequestScreenshot(File,false,false);
        }
        if(HeroFrame42==6&&!FScreenshotRequest::IsScreenshotRequested()&&++HeroTail42==6)FPlatformMisc::RequestExit(false);
    }
    else if(HeroTestTime42>=4.5f)
    {
        HeroTestTime42=-1.f;
        UE_LOG(LogTemp,Display,TEXT("Hero42 end of movement test, input returned to player"));
    }
}

void AVisitor::Pose42(float Dt)
{
    if(!IsValid(HeroBody42)||!IsValid(HeroFace42))return;
    auto* MotionGraph=Cast<UCampusGait>(HeroBody42->GetAnimInstance());
    const bool InCar=DriveHero43(MotionGraph,Dt);
    const bool Hide=bDrone||(!InCar&&(bFirstPerson||bDriving||(Mode37>=2&&Mode37<=5)||
        FVector::DistSquared(View->GetComponentLocation(),Boom->GetComponentLocation())<34.*34.));
    if(Hide!=Hero42->IsHidden())Hero42->SetActorHiddenInGame(Hide);
    if(North42 && Ground42 && Game)
    {
        const float Day=float(Game->Lit39);
        // A car interior is sheltered from the plaza. Keep only a little fill when seated.
        const float Close=1.f-FMath::SmoothStep(115.f,265.f,ViewDistance);
        const float Light=Hide ? 0.f : (.011f+.989f*Day)*SkyGain42*(InCar?.24f:1.f+.86f*Close);
        const float Fill=Light*(1.f-.74f*float(Game->RailMix48.X));
        North42->SetIntensity(Fill*15.4f);
        Ground42->SetIntensity(Fill*3.5f);
    }
    if(!MotionGraph)return;
    const float Speed=(bDriving||bDrone)?0.f:float(GetVelocity().Size2D());
    MotionGraph->AdvanceGait(Dt,Speed);
    PlaceFeet45(MotionGraph,Dt,!InCar&&!bDrone&&!bDriving&&Mode37==0);
    if(SitStage47>=3 && !InCar)PoseSeat47(MotionGraph);
    const int32 State=Speed<7.f?0:Speed<260.f?1:2;
    HeroLog42-=Dt;
    if(State==HeroState42&&(HeroLog42>0.f||(!bTraceHero42&&HeroTestTime42<0.f)))return;
    const bool First=HeroState42<0;
    HeroLog42=.2f;
    HeroState42=State;
    const FVector Hand=HeroBody42->GetSocketTransform(TEXT("hand_r"),RTS_Component).GetLocation();
    const FVector Foot=HeroBody42->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation();
    const FVector Head=HeroBody42->GetSocketLocation(TEXT("head"));
    const FVector OtherHead=HeroFace42->GetSocketLocation(TEXT("head"));
    const float Error=FVector::Dist(Head,OtherHead);
    FString Cloth;
    for(USkinnedMeshComponent* Part:Garments42)
    {
        if(!IsValid(Part))continue;
        Cloth+=FString::Printf(TEXT("%s:%s rev=%u leader=%s shown=%d "),*Part->GetName(),*GetNameSafe(Part->GetSkinnedAsset()),
            Part->GetBoneTransformRevisionNumber(),*GetNameSafe(Part->LeaderPoseComponent.Get()),int(Part->IsVisible()&&!Hide));
    }
    UE_LOG(LogTemp,Display,TEXT("Hero42 t=%.3f %s speed=%.1f move=%.3f run=%.3f bodyRev=%u faceRev=%u headGap=%.2f hand=%s foot=%s dHand=%.2f dFoot=%.2f world=%s floor=%d cloth=%s"),
        HeroTestTime42>=0.f?double(HeroTestTime42):GetWorld()->GetTimeSeconds(),State==0?TEXT("idle"):State==1?TEXT("walk"):TEXT("run"),
        Speed,MotionGraph->Moving,MotionGraph->Running,HeroBody42->GetBoneTransformRevisionNumber(),HeroFace42->GetBoneTransformRevisionNumber(),
        Error,*Hand.ToCompactString(),*Foot.ToCompactString(),First?0.:FVector::Dist(Hand,Hand42),First?0.:FVector::Dist(Foot,Foot42),
        *GetActorLocation().ToCompactString(),int(GetCharacterMovement()->IsMovingOnGround()),*Cloth);
    Hand42=Hand;Foot42=Foot;
}
