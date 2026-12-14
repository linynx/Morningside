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

struct FShoeCloud45
{
    struct FSide
    {
        FTransform Socket;
        int32 Thigh,Calf,Foot;
        TArray<FVector> Vertices;
    } Shoe[2];
    int32 Root,Pelvis;
};

// Plane in mesh space. All geometry is shared read-only with the worker.
struct FFloorPose45
{
    TSharedPtr<const FShoeCloud45> Feet;
    FVector Normal=FVector::UpVector;
    double Ground=0.;
    bool Walk=false;
    TArray<FVector> Inlays;
};

struct FJointTarget45
{
    int32 MeshIndex;
    FTransform Local;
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
    void SyncTreads45(double Phase,double Dt);
    TArray<FJointTarget45> Legs45;
    float StairWeight45=0.f;
    FFloorPose45 Floor45;
    float BoardWeight43=0.f;
    TArray<FBoardRotation43> BoardPose43;
private:
    double FootPhase = 0.;
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
    virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;
};
