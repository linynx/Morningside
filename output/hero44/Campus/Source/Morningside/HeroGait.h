#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "HeroGait.generated.h"

class UAnimSequence;

struct FBoardRotation43
{
    int32 MeshIndex;
    FQuat Rotation;
};

// Samples three stock MetaHuman clips. Body owns this instance. The
// generated face, outfit, rig logic and groom components retain their BPs.
UCLASS(Transient)
class UCampusGait : public UAnimInstance
{
    GENERATED_BODY()
public:
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Stand;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Walk;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Jog;
    float SpeedCM = 0.f;
    float IdleTime = 0.f, WalkTime = 0.f, JogTime = 0.f;
    float Moving = 0.f, Running = 0.f;
    void AdvanceGait(float Dt, float Speed);
    float BoardWeight43=0.f;
    TArray<FBoardRotation43> BoardPose43;
private:
    double FootPhase = 0.;
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
    virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;
};
