#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "HeroFaceTiming.h"
#include "HeroFace43.generated.h"

class USkeletalMeshComponent;
struct FCampusFaceProxy43;

// Replace the simple face input graph only. The MetaHuman mesh still owns its
// compiled post-process animation blueprint with its original DNA and RigLogic.
UCLASS(Transient)
class UCampusFace43 final : public UAnimInstance
{
    GENERATED_BODY()
public:
    static bool Install(USkeletalMeshComponent* Body,USkeletalMeshComponent* Face);

private:
    friend struct FCampusFaceProxy43;
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
    virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;
    virtual void NativeInitializeAnimation() override;
    virtual void NativeUninitializeAnimation() override;
    void SampleInput(float Dt);
    void TraceFinalPose();

    TWeakObjectPtr<USkeletalMeshComponent> SourceBody;
    CampusFace43::FPerformance Performance;
    CampusFace43::FSample Sample;
    CampusFace43::ECheck Check=CampusFace43::ECheck::Live;
    FDelegateHandle TraceHandle;
    double PreviousYaw=0., NextReport=0.;
    bool HaveYaw=false, WasBlink=false;
};
