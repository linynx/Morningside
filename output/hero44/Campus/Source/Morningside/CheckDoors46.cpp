#include "Campus.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"

struct FDoorTest46
{
    TWeakObjectPtr<UProceduralMeshComponent> Panel[2];
    TWeakObjectPtr<UPrimitiveComponent> Body[2];
    double Clock=0., Still=0., PreviousX=0., MaxError=0., Width=10000.;
    int32 Stage=0, Crossings=0, Probes=0, SwingSamples=0, Photos=0;
    bool Finished=false;
};

// One placement outside the portico. The player approaches, waits in the
// threshold, walks inside, waits for the doors to shut and walks back out.
void AVisitor::CheckDoors46(float Dt,int32 F)
{
    auto* PC=Cast<APlayerController>(GetController());
    auto* Motor=GetCharacterMovement();
    if (!DoorTest46)
    {
        DoorTest46=MakeShared<FDoorTest46>();
        IFileManager::Get().MakeDirectory(*CheckPath46,true);
        bFirstPerson=false;
        bShowHud=false;
        bShowMap=false;
        SetDrone(false);
        SetActorLocationAndRotation(FVector(7100,0,994),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
        if (PC) PC->SetControlRotation(FRotator(-4,0,0));
    }
    auto& T=*DoorTest46;
    if (T.Finished || F<0) return;
    const FVector Pos=GetActorLocation();
    auto Fail=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Error,TEXT("CheckDoors46 FAIL frame=%d stage=%d pos=%s reason=%s"),
            F,T.Stage,*Pos.ToString(),Why);
        T.Finished=true;
        FPlatformMisc::RequestExit(false);
    };
    T.Clock+=Dt;
    if (T.Clock>31.) return Fail(TEXT("timeout"));
    if (!PC || PC->GetPawn()!=this || !PC->PlayerCameraManager || !View || !View->IsActive() ||
        PC->GetViewTarget()!=this || CineLens38!=0 || bDrone || bDriving || !HasHero42())
        return Fail(TEXT("ordinary third person camera and hero required"));
    if (!Motor->IsMovingOnGround() || !GetActorEnableCollision() || FMath::Abs(Pos.Y)>5. ||
        FMath::Abs(Pos.Z-989.)>6.) return Fail(TEXT("lost supported centreline"));
    if (F==0 || T.Stage==4)
    {
        const double Sign=F==0?1.:-1.;
        const auto Aim=PC->PlayerCameraManager->GetCameraRotation();
        if (Sign*Aim.Vector().X<.95 || Sign*PC->GetControlRotation().Vector().X<.95)
            return Fail(TEXT("camera heading"));
        if (F==0)
        {
            UE_LOG(LogTemp,Display,TEXT("CheckDoors46 camera=%s controller=%s"),*Aim.ToString(),*PC->GetControlRotation().ToString());
            T.PreviousX=Pos.X;
        }
    }
    FCollisionQueryParams Params(SCENE_QUERY_STAT(LowDoor46),false,this);
    Params.AddIgnoredActor(Hero42.Get());
    auto Trace=[&](FHitResult& Hit,FVector A,FVector B,const TCHAR* Tag)
    {
        return GetWorld()->LineTraceSingleByChannel(Hit,A,B,ECC_Pawn,Params) &&
            Hit.GetComponent() && Hit.GetComponent()->ComponentHasTag(FName(Tag));
    };
    auto Closed=[&]()
    {
        for (int32 I=0; I<2; ++I)
        {
            const double S=I?1.:-1.;
            FHitResult Hit;
            if (!Trace(Hit,{7460,S*210,1030},{7890,S*210,1030},TEXT("LowJamb46"))) return false;
            if (!Trace(Hit,{7460,S*90,1030},{7890,S*90,1030},TEXT("LowLeaf46")) ||
                FMath::Abs(Hit.ImpactPoint.X-7650.)>1.) return false;
            if (F==0)
            {
                T.Body[I]=Hit.GetComponent();
                auto* Pivot=Hit.GetComponent()->GetAttachParent();
                if (!Pivot) return false;
                for (USceneComponent* Child : Pivot->GetAttachChildren())
                    if (auto* Panel=Cast<UProceduralMeshComponent>(Child)) T.Panel[I]=Panel;
                if (!T.Panel[I].IsValid() || !T.Panel[I]->GetProcMeshSection(0)) return false;
            }
            else if (T.Body[I].Get()!=Hit.GetComponent()) return false;
        }
        UE_LOG(LogTemp,Display,TEXT("CheckDoors46 closed stage=%d frame=%d x=%.1f"),T.Stage,F,Pos.X);
        return true;
    };
    if (F==0 && !Closed()) return Fail(TEXT("initial jamb and leaf blocking"));

    // Use the actual iron mesh bounds and transformed panel normal to probe
    // the physics scene independently throughout the swing, in both directions.
    double Angle=0.;
    for (int32 I=0; I<2; ++I)
    {
        auto* Panel=T.Panel[I].Get();
        if (!Panel || !T.Body[I].IsValid()) return Fail(TEXT("detached component"));
        const FVector Center=Panel->GetComponentTransform().TransformPosition(
            Panel->GetProcMeshSection(0)->SectionLocalBox.GetCenter());
        const FVector N=Panel->GetForwardVector();
        FHitResult Hit;
        if (!Trace(Hit,Center-N*32.,Center+N*32.,TEXT("LowLeaf46")) ||
            Hit.GetComponent()!=T.Body[I].Get()) return Fail(TEXT("moving collider missing"));
        const double Error=FVector::Dist(Hit.ImpactPoint,Center-N*7.);
        T.MaxError=FMath::Max(T.MaxError,Error);
        if (Error>.5) return Fail(TEXT("physics out of sync with panel"));
        const double Opening=(I?1.:-1.)*Panel->GetComponentRotation().Yaw;
        if (I && FMath::Abs(Opening-Angle)>.1) return Fail(TEXT("asymmetric swing"));
        Angle=Opening;
        ++T.Probes;
    }
    if (Angle>2. && Angle<87.) ++T.SwingSamples;
    auto Clear=[&]()
    {
        if (Angle<88.5) return false;
        // Measure the limiting width over the swept depth, at waist height.
        double Width=10000.;
        for (double X=7666.; X<=7842.; X+=8.)
        {
            double Gap=0.;
            for (double Sign : {-1.,1.})
            {
                FHitResult Hit;
                if (!Trace(Hit,{X,0,1030},{X,Sign*250.,1030},TEXT("LowLeaf46"))) return false;
                Gap+=Sign*Hit.ImpactPoint.Y;
            }
            Width=FMath::Min(Width,Gap);
        }
        T.Width=FMath::Min(T.Width,Width);
        const auto* Capsule=GetCapsuleComponent();
        const auto Shape=FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(),Capsule->GetScaledCapsuleHalfHeight());
        for (double Y : {-130.,0.,130.})
            if (GetWorld()->SweepTestByChannel(FVector(7500,Y,991),FVector(7950,Y,991),
                FQuat::Identity,ECC_Pawn,Shape,Params)) return false;
        return Width>350.;
    };
    auto Photo=[&](const TCHAR* Name)
    {
        FScreenshotRequest::RequestScreenshot(CheckPath46/(FString(Name)+TEXT(".png")),false,false);
        UE_LOG(LogTemp,Display,TEXT("CheckDoors46 photo=%s frame=%d x=%.1f angle=%.2f"),Name,F,Pos.X,Angle);
        ++T.Photos;
    };
    if (F==0) Photo(TEXT("closed"));
    if (T.Photos==1 && Angle>=40.) Photo(TEXT("swing"));
    if (FMath::Abs(Pos.X-T.PreviousX)>400.*Dt+1.) return Fail(TEXT("discontinuous travel"));
    if ((T.PreviousX<7657.)!=(Pos.X<7657.))
    {
        if (!Clear()) return Fail(TEXT("doorway width or capsule sweep"));
        ++T.Crossings;
        UE_LOG(LogTemp,Display,TEXT("CheckDoors46 crossing=%d frame=%d angle=%.2f gapCm=%.2f"),
            T.Crossings,F,Angle,T.Width);
    }
    T.PreviousX=Pos.X;
    PaceSteps45(false);
    const bool Resting=GetVelocity().Size2D()<.5;
    switch (T.Stage)
    {
    case 0:
        if (Pos.X<7650.) AddMovementInput(FVector::ForwardVector);
        else T.Stage=1;
        break;
    case 1:
        if (Angle<88.5 || FMath::Abs(Pos.X-7657.)>25.) return Fail(TEXT("threshold occupied"));
        if (Resting) T.Still+=Dt;
        if (T.Still>.9)
        {
            if (!Clear()) return Fail(TEXT("threshold hold"));
            Photo(TEXT("threshold"));
            T.Still=0.;
            T.Stage=2;
        }
        break;
    case 2:
        if (Pos.X<8250.) AddMovementInput(FVector::ForwardVector);
        else T.Stage=3;
        break;
    case 3:
        if (Resting) T.Still+=Dt;
        PC->SetControlRotation(FRotator(-4.,180.*FMath::SmoothStep(0.,.85,T.Still),0.));
        if (T.Still>1.25)
        {
            if (!Closed()) return Fail(TEXT("interior reclose"));
            T.Stage=4;
            T.Still=0.;
        }
        break;
    case 4:
        if (T.Photos==3 && Pos.X<7860.) Photo(TEXT("return"));
        if (Pos.X>7100.) AddMovementInput(-FVector::ForwardVector);
        else T.Stage=5;
        break;
    case 5:
        if (Resting) T.Still+=Dt;
        if (T.Still<1.1) break;
        if (!Closed() || T.Crossings!=2 || T.Photos!=4 || T.SwingSamples<8)
            return Fail(TEXT("round trip or final reclose"));
        T.Finished=true;
        UE_LOG(LogTemp,Display,TEXT("CheckDoors46 PASS crossings=2 closed=3 hold=1 photos=4 frames=%d probes=%d movingFrames=%d gapCm=%.2f peakSyncErrorCm=%.3f"),
            F+1,T.Probes,T.SwingSamples,T.Width,T.MaxError);
        FPlatformMisc::RequestExit(false);
        break;
    }
}
