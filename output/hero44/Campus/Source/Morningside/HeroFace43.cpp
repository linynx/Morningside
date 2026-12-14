#include "HeroFace43.h"

#include "Animation/AnimInstanceProxy.h"
#include "AnimNodes/AnimNode_CopyPoseFromMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Actor.h"
#include "Misc/CommandLine.h"

namespace CampusFace43
{
// DNAIndexMapping.cpp maps object.attribute to object_attribute.
// These are normalized raw controls, not the GUI control-board channels.
const FName* Names()
{
    static const FName Input[] = {
        TEXT("CTRL_expressions_eyeBlinkL"), TEXT("CTRL_expressions_eyeBlinkR"),
        TEXT("CTRL_expressions_eyeLookLeftL"), TEXT("CTRL_expressions_eyeLookLeftR"),
        TEXT("CTRL_expressions_eyeLookRightL"), TEXT("CTRL_expressions_eyeLookRightR"),
        TEXT("CTRL_expressions_eyeLookUpL"), TEXT("CTRL_expressions_eyeLookUpR"),
        TEXT("CTRL_expressions_eyeLookDownL"), TEXT("CTRL_expressions_eyeLookDownR"),
        TEXT("CTRL_expressions_eyeRelaxL"), TEXT("CTRL_expressions_eyeRelaxR"),
        TEXT("CTRL_expressions_eyeLowerLidUpL"), TEXT("CTRL_expressions_eyeLowerLidUpR"),
        TEXT("CTRL_expressions_eyeLidPressL"), TEXT("CTRL_expressions_eyeLidPressR"),
        TEXT("CTRL_expressions_eyeCheekRaiseL"), TEXT("CTRL_expressions_eyeCheekRaiseR"),
        TEXT("CTRL_expressions_browRaiseInL"), TEXT("CTRL_expressions_browRaiseInR"),
        TEXT("CTRL_expressions_browRaiseOuterL"), TEXT("CTRL_expressions_browRaiseOuterR"),
        TEXT("CTRL_expressions_browDownL"), TEXT("CTRL_expressions_browDownR"),
        TEXT("CTRL_expressions_mouthCornerPullL"), TEXT("CTRL_expressions_mouthCornerPullR"),
        TEXT("CTRL_expressions_mouthDimpleL"), TEXT("CTRL_expressions_mouthDimpleR"),
        TEXT("CTRL_expressions_jawOpen")
    };
    static_assert(UE_ARRAY_COUNT(Input)==Count);
    return Input;
}
}

struct FCampusFaceProxy43 final : FAnimInstanceProxy
{
    explicit FCampusFaceProxy43(UAnimInstance* Owner) : FAnimInstanceProxy(Owner)
    {
        Copy.bUseAttachedParent=true;
        Copy.bCopyCurves=true;
        Copy.bCopyCustomAttributes=true;
    }
    FAnimNode_CopyPoseFromMesh Copy;
    CampusFace43::FSample Snapshot;

    virtual void PreUpdate(UAnimInstance* Instance,float Dt) override
    {
        FAnimInstanceProxy::PreUpdate(Instance,Dt);
        UCampusFace43* Graph=CastChecked<UCampusFace43>(Instance);
        Graph->SampleInput(Dt);
        Snapshot=Graph->Sample;
        Copy.SourceMeshComponent=Graph->SourceBody;
        // The built-in node snapshots final body transforms and the current
        // LOD map on the game thread. No exposed Blueprint pins are needed.
        Copy.PreUpdate(Graph);
    }

    virtual bool Evaluate(FPoseContext& Output) override
    {
        Copy.Evaluate_AnyThread(Output);
        const FName* Controls=CampusFace43::Names();
        for(unsigned Index=0;Index<CampusFace43::Count;++Index)
            Output.Curve.Set(Controls[Index],Snapshot.Control[Index]);
        return true;
    }
};

FAnimInstanceProxy* UCampusFace43::CreateAnimInstanceProxy(){return new FCampusFaceProxy43(this);}
void UCampusFace43::DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy){delete Proxy;}

bool UCampusFace43::Install(USkeletalMeshComponent* Body,USkeletalMeshComponent* Face)
{
    if(FParse::Param(FCommandLine::Get(),TEXT("NoFace43")))return false;
    if(!IsValid(Body)||!IsValid(Face)||Body==Face||!Face->GetPostProcessInstance()||
       Face->GetBoneIndex(TEXT("FACIAL_C_FacialRoot"))==INDEX_NONE||
       Body->GetBoneIndex(TEXT("head"))==INDEX_NONE||Face->GetBoneIndex(TEXT("head"))==INDEX_NONE)
    {
        UE_LOG(LogTemp,Warning,TEXT("Face43 skipped: missing head, facial skeleton or post-process instance"));
        return false;
    }
    UClass* Previous=Face->GetAnimClass();
    UClass* PostClass=Face->GetPostProcessInstance()->GetClass();
    Face->AddTickPrerequisiteComponent(Body);
    Face->SetAnimInstanceClass(StaticClass());
    auto* Graph=Cast<UCampusFace43>(Face->GetAnimInstance());
    if(!Graph||!Face->GetPostProcessInstance()||Face->GetPostProcessInstance()->GetClass()!=PostClass)
    {
        Face->SetAnimInstanceClass(Previous);
        UE_LOG(LogTemp,Warning,TEXT("Face43 initialization failed, restored %s"),*GetNameSafe(Previous));
        return false;
    }
    Graph->SourceBody=Body;
    UE_LOG(LogTemp,Display,TEXT("Face43 installed mesh=%s body=%s previous=%s post=%s controls=%u mode=%u"),
        *GetNameSafe(Face->GetSkinnedAsset()),*Body->GetName(),*GetNameSafe(Previous),
        *GetNameSafe(PostClass),unsigned(CampusFace43::Count),unsigned(Graph->Check));
    return true;
}

void UCampusFace43::NativeInitializeAnimation()
{
    Super::NativeInitializeAnimation();
    using namespace CampusFace43;
    auto* Face=GetSkelMeshComponent();
    if(!Face)return;
    if(!SourceBody.IsValid())SourceBody=Cast<USkeletalMeshComponent>(Face->GetAttachParent());
    Names();
    const TCHAR* Cmd=FCommandLine::Get();
    FString Mode;
    if(FParse::Value(Cmd,TEXT("FaceTest43="),Mode))
    {
        Mode.ToLowerInline();
        if(Mode==TEXT("blink"))Check=ECheck::Blink;
        else if(Mode==TEXT("open"))Check=ECheck::Open;
        else if(Mode==TEXT("left"))Check=ECheck::Left;
        else if(Mode==TEXT("right"))Check=ECheck::Right;
        else if(Mode==TEXT("smile"))Check=ECheck::Smile;
    }
    if(!TraceHandle.IsValid()&&(Check!=ECheck::Live||FParse::Param(Cmd,TEXT("FaceTrace43"))))
    {
        TraceHandle=Face->RegisterOnBoneTransformsFinalizedDelegate(
            FOnBoneTransformsFinalizedMultiCast::FDelegate::CreateUObject(this,&UCampusFace43::TraceFinalPose));
    }
    HaveYaw=false;
}

void UCampusFace43::NativeUninitializeAnimation()
{
    if(auto* Mesh=GetSkelMeshComponent();Mesh&&TraceHandle.IsValid())
        Mesh->UnregisterOnBoneTransformsFinalizedDelegate(TraceHandle);
    TraceHandle.Reset();
    Super::NativeUninitializeAnimation();
}

void UCampusFace43::SampleInput(float Dt)
{
    AActor* Character=GetOwningActor();
    if(Character&&Character->GetAttachParentActor())Character=Character->GetAttachParentActor();
    const double Yaw=Character?Character->GetActorRotation().Yaw:0.;
    const float Speed=Character?float(Character->GetVelocity().Size2D()):0.f;
    const float Rate=HaveYaw&&Dt>.0001f?float(FMath::FindDeltaAngleDegrees(PreviousYaw,Yaw)/Dt):0.f;
    PreviousYaw=Yaw; HaveYaw=Character!=nullptr;
    Sample=Performance.Advance(Dt,Speed,Rate,Check);
}

// Inspect the finished mesh after post-process evaluation. This intentionally
// logs actual eyelid, eye and jaw transforms as well as the input curves.
void UCampusFace43::TraceFinalPose()
{
    using namespace CampusFace43;
    auto* Mesh=GetSkelMeshComponent();
    auto* Body=SourceBody.Get();
    if(!Mesh||!Body)return;
    const float* C=Sample.Control;
    const bool Closed=C[BlinkL]>.78f;
    if(Sample.Time<NextReport&&Closed==WasBlink)return;
    NextReport=Sample.Time+.16; WasBlink=Closed;
    const FTransform Head=Mesh->GetSocketTransform(TEXT("head"),RTS_Component);
    const auto Local=[&](FName Bone)
    {
        return Mesh->GetSocketTransform(Bone,RTS_Component).GetRelativeTransform(Head);
    };
    const auto Eye=Local(TEXT("FACIAL_L_Eye")).Rotator();
    const auto JawBone=Local(TEXT("FACIAL_C_Jaw")).Rotator();
    const auto Top=Local(TEXT("FACIAL_L_EyelidUpperA2")).GetLocation();
    const auto Bottom=Local(TEXT("FACIAL_L_EyelidLowerA2")).GetLocation();
    const double Gap=FVector::Dist(Mesh->GetSocketLocation(TEXT("head")),Body->GetSocketLocation(TEXT("head")));
    bool Has=false;
    const float Readback=Mesh->GetAnimCurves().Get(Names()[BlinkL],Has);
    UE_LOG(LogTemp,Display,TEXT("Face43 t=%.3f lod=%d speed=%.1f headGap=%.3f blink=%.3f,%.3f read=%d:%.3f gaze=%.3f,%.3f lidCM=%.4f eye=%.3f,%.3f,%.3f smile=%.3f jaw=%.3f jawDeg=%.3f,%.3f,%.3f"),
        Sample.Time,Mesh->GetPredictedLODLevel(),Sample.Speed,Gap,C[BlinkL],C[BlinkR],int(Has),Readback,
        Sample.GazeX,Sample.GazeY,FVector::Dist(Top,Bottom),Eye.Pitch,Eye.Yaw,Eye.Roll,C[CornerL],C[Jaw],
        JawBone.Pitch,JawBone.Yaw,JawBone.Roll);
}
