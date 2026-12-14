#include "Campus.h"

#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

namespace
{
struct FLens
{
    const TCHAR* Name;
    int Frames;
    FVector From,To,Look,LookEnd;
    float Fov;
};
constexpr int PreRoll = 12;
const FLens Angles[] = {
    {TEXT("Low"),75,{19,5,9},{6,14,7.7},{1,78,17.8},{0,78,18.1},61},
    {TEXT("Walk"),87,{},{},{},{},79},
    {TEXT("Alma"),60,{-4.2,40.8,5.1},{-1.0,42.2,5.57},{-.2,49.,6.95},{.2,49,7.1},62},
    {TEXT("Taxi"),81,{},{},{},{},78},
    {TEXT("Library"),75,{-21,-114.55,6.03},{-13,-114.45,6.3},{0,-113,7.20},{2,-116,7.52},82},
    {TEXT("Rotunda"),60,{-1,93.6,10.65},{1.4,97,11.15},{0,105,14.5},{0,104.3,18.7},94},
    {TEXT("Autumn"),64,{34,-3.65,.47},{21,-3.75,.74},{-25,-.5,4.3},{-25,-.5,4.9},68},
    {TEXT("Aerial"),98,{-63,-66,89},{-13,5,113},{2,80,15},{0,91,14},74},
    {TEXT("District"),1,{218,-268,300},{218,-268,300},{-15,15,6},{-15,15,6},62},
    {TEXT("Broadway"),1,{-135,-182,13},{-135,-182,13},{-124,70,10},{-124,70,10},65},
    {TEXT("Carman"),1,{-80.88,-147.81,31.65},{-80.88,-147.81,31.65},{-79.58,-144.1,31.71},{-79.58,-144.1,31.71},83},
    {TEXT("Window"),1,{-81.27,-139.96,31.93},{-81.27,-139.96,31.93},{-28,55,11},{-28,55,11},91},
    {TEXT("Amsterdam"),1,{132.9,220,4.5},{132.9,220,4.5},{111,35,16},{111,35,16},75},
    {TEXT("Hudson"),1,{-355,-85,124},{-355,-85,124},{-12,69,17},{-12,69,17},73}
};

FVector Position(const FVector& P)
{
    return FVector(P.Y,P.X,P.Z)*100.;
}
}

void AVisitor::RecordGolden(float Dt)
{
    auto* PC=Cast<APlayerController>(GetController());
    if (PC==nullptr) return;
    const bool Sample=FParse::Param(FCommandLine::Get(),TEXT("GoldenStills"));
    const int F=FrameNumber++;
    if (F<0) return;
    int Cursor=0,Base=0,Idx=0;
    for (const auto& Lens:Angles)
    {
        if (Idx>=8 && (!Sample || !Game->District.Enabled())) break;
        const int Count=Sample?1:Lens.Frames;
        const int Local=F-Cursor;
        if (Local<PreRoll+Count)
        {
            const int Shot=Local-PreRoll;
            const double Alpha=Sample?.48:FMath::Clamp(double(Shot)/(Count-1.),0.,1.);
            const FVector Eye=Position(FMath::Lerp(Lens.From,Lens.To,Alpha));
            const FVector Target=Position(FMath::Lerp(Lens.Look,Lens.LookEnd,Alpha));
            const bool bWalking=Idx==1;
            const bool bTaxi=Idx==3;
            if (Local==0)
            {
                if (bDriving) ToggleTaxi();
                if (bWalking)
                {
                    TravelTo(0);
                    Boom->TargetArmLength=485;
                }
                else if (bTaxi)
                {
                    TravelTo(6);
                    ToggleTaxi();
                    PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::W,IE_Pressed,1.f,false,FPlatformTime::Cycles64()));
                }
                else SetDrone(true);
                View->FieldOfView=Lens.Fov;
                bShowHud=bWalking||bTaxi;
                UE_LOG(LogTemp,Display,TEXT("Campus golden %s | frame %d | dt %.5f"),Lens.Name,Base,Dt);
            }
            if (bWalking)
            {
                PC->SetControlRotation(FRotator(-1.,0.,0.));
                GetCharacterMovement()->MaxWalkSpeed=575.f;
                AddMovementInput(FVector::ForwardVector,1.);
            }
            else if (bTaxi) Drive(PC,Dt);
            else
            {
                SetActorLocation(Eye-FVector(0,0,70),false,nullptr,ETeleportType::TeleportPhysics);
                PC->SetControlRotation((Target-Eye).Rotation());
                // Indoor fixtures are dimmer than direct sun. Keep adaptation
                // fixed per lens so moving past a window cannot pump exposure.
                View->PostProcessSettings.bOverride_AutoExposureBias=true;
                View->PostProcessSettings.AutoExposureBias = (Idx==4 || Idx==5) ? .75f : -.22f;
            }
            if (Shot>=0)
            {
                const FString Name=Sample ? FString(Lens.Name)+TEXT(".png") : FString::Printf(TEXT("Frame%04d.png"),Base+Shot);
                FScreenshotRequest::RequestScreenshot(FramesDirectory/Name,false,false);
            }
            return;
        }
        Cursor+=Count+PreRoll;
        Base+=Count;
        ++Idx;
    }
    if (F>Cursor+10)
    {
        UE_LOG(LogTemp,Display,TEXT("Campus golden complete: %d frames"),Base);
        FPlatformMisc::RequestExit(false);
    }
}
