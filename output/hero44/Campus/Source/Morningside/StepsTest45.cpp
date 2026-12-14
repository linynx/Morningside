#include "Campus.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Misc/CommandLine.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"

// One initial placement. All subsequent travel is through CharacterMovement.
struct FStepTest45
{
    FTransform Shoe[2];
    FString Folder;
    int32 Way=1,Frame=0,Shot=0,Rest=0,Finish=0;
    float Clock=0,Camera=88,Pitch=-6,Pause=0;
    bool Brisk=false,Stop=false,Quiet=false;
};

void AVisitor::BeginSteps45()
{
    const TCHAR* Cmd=FCommandLine::Get();
    FString Folder;
    if(!FParse::Value(Cmd,TEXT("Steps45="),Folder)||Folder.IsEmpty())return;
    auto& T=*(TestSteps45=MakeShared<FStepTest45>());
    T.Folder=Folder;
    IFileManager::Get().MakeDirectory(*Folder,true);
    ShotPath.Reset();
    T.Way=FParse::Param(Cmd,TEXT("Down45"))?-1:1;
    T.Brisk=FParse::Param(Cmd,TEXT("Brisk45"));
    T.Stop=FParse::Param(Cmd,TEXT("Rest45"));
    T.Quiet=FParse::Param(Cmd,TEXT("Quiet45"));
    FParse::Value(Cmd,TEXT("Across45="),T.Camera);
    FParse::Value(Cmd,TEXT("Tilt45="),T.Pitch);
    float Lane=-520;
    FParse::Value(Cmd,TEXT("Lane45="),Lane);
    int32 Sides=0;
    for(double Sign:{-1.,1.})for(double X:{4200.,4600.,4925.,5225.})
    {
        FHitResult Hit;
        const FVector Start(X,Sign*2030.,588.);
        if(GetWorld()->LineTraceSingleByChannel(Hit,Start,FVector(X,Sign*2160.,588.),ECC_WorldStatic) &&
            FMath::Abs(Hit.ImpactPoint.Y-2110.*Sign)<.1)++Sides;
    }
    UE_LOG(LogTemp,Display,TEXT("Steps45 terrace wall traces=%d/8"),Sides);
    const bool Up=T.Way>0;
    const FRotator Yaw(0,Up?0.:180.,0);
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(FVector(Up?3860.:6980.,Lane,Up?374.:991.),Yaw,false,nullptr,ETeleportType::TeleportPhysics);
    if(auto* PC=GetController())PC->SetControlRotation(FRotator(T.Pitch,Yaw.Yaw+T.Camera,0));
    TInlineComponentArray<UProceduralMeshComponent*> Parts(Hero42);
    int32 Count=0;
    for(auto* P:Parts)
    {
        const FName Socket=P->GetAttachSocketName();
        if(P->GetAttachParent()!=HeroBody42||(Socket!=TEXT("foot_l")&&Socket!=TEXT("foot_r")))continue;
        T.Shoe[Socket==TEXT("foot_r")?1:0]=P->GetRelativeTransform();
        ++Count;
    }
    if(Count!=2){UE_LOG(LogTemp,Error,TEXT("Step45 shoe count %d"),Count);FPlatformMisc::RequestExit(false);return;}
    HeroBody42->RegisterOnBoneTransformsFinalizedDelegate(
        FOnBoneTransformsFinalizedMultiCast::FDelegate::CreateUObject(this,&AVisitor::TraceShoes45));
}

void AVisitor::TraceShoes45()
{
    if(!TestSteps45||!HeroBody42)return;
    const auto& T=*TestSteps45;
    auto Point=[](const FVector& P){return FString::Printf(TEXT("%.4f,%.4f,%.4f"),P.X,P.Y,P.Z);};
    auto Sample=[&](int32 I)
    {
        const auto S=T.Shoe[I]*HeroBody42->GetSocketTransform(I?TEXT("foot_r"):TEXT("foot_l"),RTS_World);
        const FQuat Q=S.GetRotation();
        return Point(S.GetLocation())+FString::Printf(TEXT(",%.7f,%.7f,%.7f,%.7f"),Q.X,Q.Y,Q.Z,Q.W);
    };
    UE_LOG(LogTemp,Display,TEXT("Step45 frame=%d way=%d ground=%d pos=%s hip=%s left=%s right=%s speed=%.3f wrists=%.3f,%.3f"),
        T.Frame,T.Way,int(GetCharacterMovement()->IsMovingOnGround()),*Point(GetActorLocation()),
        *Point(HeroBody42->GetSocketLocation(TEXT("pelvis"))),*Sample(0),*Sample(1),GetVelocity().Size2D(),
        HeroBody42->GetSocketLocation(TEXT("hand_l")).X,HeroBody42->GetSocketLocation(TEXT("hand_r")).X);
}

void AVisitor::TickSteps45(float Dt)
{
    auto& T=*TestSteps45;
    const double X=GetActorLocation().X;
    const bool Up=T.Way>0;
    T.Clock+=Dt;
    ++T.Frame;
    PaceSteps45(T.Brisk);
    if(T.Stop && T.Rest<3)
    {
        constexpr double Stops[]={4224.,4944.,6327.};
        if((X-Stops[Up?T.Rest:2-T.Rest])*T.Way>=0.){++T.Rest; T.Pause=1.2f;}
    }
    T.Pause=FMath::Max(0.f,T.Pause-Dt);
    if(T.Clock>.45f && T.Pause<=0 && T.Finish==0)
    {
        if(Up?X<6980.:X>3860.)AddMovementInput(FVector(T.Way,0,0),1.f);
        else T.Finish=1;
    }
    constexpr double Shots[]={4075.,4173.,4269.,4392.,4857.,5003.,5530.,6003.,6230.,6424.,6687.,6801.};
    constexpr int32 N=UE_ARRAY_COUNT(Shots);
    if(!T.Quiet&&T.Shot<N&&!FScreenshotRequest::IsScreenshotRequested()&&
       T.Way*(X-Shots[Up?T.Shot:N-1-T.Shot])>=0.)
    {
        const FString File=T.Folder/FString::Printf(TEXT("step-%02d.png"),++T.Shot);
        UE_LOG(LogTemp,Display,TEXT("Steps45 shot=%d frame=%d X=%.2f"),T.Shot,T.Frame,X);
        FScreenshotRequest::RequestScreenshot(File,false,false);
    }
    if((T.Finish&&++T.Finish>25)||T.Clock>65.f)
    {
        UE_LOG(LogTemp,Display,TEXT("Steps45 end frames=%d complete=%d pauses=%d x=%.2f"),T.Frame,int(T.Finish>0),T.Rest,X);
        FPlatformMisc::RequestExit(false);
    }
}
