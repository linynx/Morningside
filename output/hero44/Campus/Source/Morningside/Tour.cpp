// Deterministic UE gameplay capture. All images come directly from the active
// game viewport. No desktop capture or pre-rendered plates.
#include "Campus.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

void AVisitor::RecordTour(float Dt)
{
    if (FParse::Param(FCommandLine::Get(),TEXT("Golden"))) { RecordGolden(Dt); return; }
    auto* PC = Cast<APlayerController>(GetController());
    if (!PC) return;
    if (Cars.Num() == 0)
    {
        UE_LOG(LogTemp, Error, TEXT("CampusTour requires the complete campus file"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    const int32 F = FrameNumber++;
    auto Key = [&](FKey K, bool bPressed)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr, FInputDeviceId::CreateFromInternalId(0), K,
            bPressed ? IE_Pressed : IE_Released, bPressed ? 1.f : 0.f, false, FPlatformTime::Cycles64()));
    };
    auto Camera = [&](FVector Position, FRotator Look)
    {
        SetActorLocation(Position - FVector(0,0,70),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(Look);
    };
    // Five hard cuts with twelve unrecorded warm-up frames for each camera
    // change. Timeline runs at a fixed 30 simulation ticks per second.
    int32 Output = INDEX_NONE;
    if (F < 120)
    {
        if (F == -18) { Key(EKeys::LeftShift,true); Key(EKeys::W,true); }
        ReadControls(PC, Dt);
        PC->SetControlRotation(FRotator(1.0, 0, 0));
        if (F >= 0) Output = F;
    }
    else if (F < 237)
    {
        if (F == 120)
        {
            Key(EKeys::LeftShift,false);
            TravelTo(6);
            ToggleTaxi();
        }
        Drive(PC,Dt);
        if (F >= 132) Output = F - 12;
    }
    else if (F < 303)
    {
        if (F == 237)
        {
            Key(EKeys::W,false);
            ToggleTaxi();
            bShowMap = true;
            Selected = Game->Buildings.IndexOfByPredicate([](const FFootprint& B){ return B.Name == TEXT("Butler Library"); });
        }
        if (Game->Buildings.IsValidIndex(Selected))
        {
            const auto& Options = Game->Buildings[Selected].Floors;
            const FString Target = F < 270 ? TEXT("2") : TEXT("3");
            Floor = Options.IndexOfByPredicate([&](int32 I){ return Game->Places[I].Level == Target; });
        }
        if (F >= 249) Output = F - 24;
    }
    else if (F < 405)
    {
        if (F == 303)
        {
            if (Game->Buildings.IsValidIndex(Selected) && Game->Buildings[Selected].Floors.IsValidIndex(Floor))
                TravelTo(Game->Buildings[Selected].Floors[Floor]);
            bShowHud = false;
            SetDrone(true);
        }
        // First-person movement along the aisle between the reading tables.
        const double T = FMath::Max(0., (F-315)/89.);
        Camera(FVector(-11440, -1970 + T * 930, 625), FRotator(4.+T*3., 85.+T*13., 0));
        if (F >= 315) Output = F - 36;
    }
    else if (F < 537)
    {
        const double T = FMath::Max(0., (F-417)/119.);
        const FVector P(-6550+T*8100, -5140+T*4300, 7520+T*2520);
        const FVector Focus(9050, 0, 1480);
        Camera(P,(Focus-P).Rotation());
        if (F >= 417) Output = F - 48;
    }
    else if (F > 548)
    {
        UE_LOG(LogTemp, Display, TEXT("CampusTour done, 489 frames requested"));
        FPlatformMisc::RequestExit(false);
    }
    if (Output != INDEX_NONE)
    {
        const FString File = FramesDirectory / FString::Printf(TEXT("Frame%04d.png"), Output);
        FScreenshotRequest::RequestScreenshot(File,false,false);
        if (!(Output % 60)) UE_LOG(LogTemp, Display, TEXT("CampusTour frame %d / 489 at %.4fs per tick"),Output,Dt);
    }
}
