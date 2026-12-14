#include "HeroGait.h"

#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "SoleContact45.inl"

namespace
{
// The two takes have different lengths and contain several steps. Put
// each foot down on the matching L/R marker when changing gait.
int32 StepCount42(const UAnimSequence* Seq)
{
    const int32 N=Seq->AuthoredSyncMarkers.Num();
    if(N>=2 && N%2==0)
    {
        for (int32 I=1;I<N;++I)
            if(Seq->AuthoredSyncMarkers[I].MarkerName==Seq->AuthoredSyncMarkers[I-1].MarkerName)
                return 0;
        return N;
    }
    return 0;
}

float AtStep42(const UAnimSequence* Seq,double Phase,int32 Steps)
{
    const float Length=Seq->GetPlayLength();
    if(!Steps)return float(FMath::Fmod(Phase,8.)/8.*Length);
    const auto& Markers=Seq->AuthoredSyncMarkers;
    const int32 First=Markers[0].MarkerName==TEXT("L")?0:1;
    const int32 I=(First+int32(Phase))%Steps;
    const float Begin=Markers[I].Time,End=I+1<Steps?Markers[I+1].Time:Markers[0].Time+Length;
    return FMath::Fmod(FMath::Lerp(Begin,End,float(Phase-int32(Phase))),Length);
}

// Copy all clock and weight data before evaluation. The worker never
// reads a live character, controller or movement component.
struct FCampusGaitProxy final : FAnimInstanceProxy
{
    explicit FCampusGaitProxy(UAnimInstance* Owner) : FAnimInstanceProxy(Owner) {}
    UAnimSequence* Clips[3]={};
    float Times[3]={},Weights[3]={};
    FFloorPose45 Ground45;
    TArray<FJointTarget45> Legs45;
    float StairWeight45=0.f;
    float Weight43=0.f;
    TArray<FBoardRotation43> Local43;
    virtual void PreUpdate(UAnimInstance* Instance,float Dt) override
    {
        FAnimInstanceProxy::PreUpdate(Instance,Dt);
        const UCampusGait* G=CastChecked<UCampusGait>(Instance);
        Clips[0]=G->Stand; Clips[1]=G->Walk; Clips[2]=G->Jog;
        Times[0]=G->IdleTime; Times[1]=G->WalkTime; Times[2]=G->JogTime;
        Weights[0]=1.f-G->Moving;
        Weights[1]=G->Moving*(1.f-G->Running);
        Weights[2]=G->Moving*G->Running;
        Ground45=G->Floor45;
        StairWeight45=G->StairWeight45;
        if(StairWeight45>0.f)Legs45=G->Legs45;
        Weight43=G->BoardWeight43;
        if(Weight43>0.f)Local43=G->BoardPose43;
    }
    virtual bool Evaluate(FPoseContext& Output) override
    {
        Output.ResetToRefPose();
        FAnimationPoseData Result(Output);
        float Total=0.f;
        for(int32 I=0;I<3;++I)
        {
            if(Weights[I]<.0005f||!Clips[I])continue;
            const FAnimExtractContext Sample(double(Times[I]),false,{},true);
            if(Total==0.f) Clips[I]->GetAnimationPose(Result,Sample);
            else
            {
                FPoseContext Incoming(Output);
                FAnimationPoseData Pose(Incoming);
                Clips[I]->GetAnimationPose(Pose,Sample);
                FAnimationRuntime::BlendTwoPosesTogetherInPlace(Result,Pose,Total/(Total+Weights[I]));
            }
            Total+=Weights[I];
        }
        // Translation comes from the collision capsule. Preserve the hips
        // and all other authored local-space body motion.
        if(Output.Pose.GetNumBones())
            Output.Pose[FCompactPoseBoneIndex(0)].SetTranslation(FVector::ZeroVector);
        if(StairWeight45>0.f && Weight43==0.f)
        {
            const auto& Bones=Output.Pose.GetBoneContainer();
            for(const auto& Target:Legs45)
            {
                const auto I=Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Target.MeshIndex));
                if(I.GetInt()==INDEX_NONE)continue;
                FTransform& Node=Output.Pose[I];
                FTransform Solved;
                Solved.Blend(Node,Target.Local,StairWeight45);
                Node=Solved;
            }
        }
        if(Ground45.Feet && Weight43==0.f) SoleContact45::Apply(Output,Ground45);
        // This buffer is independent of the game thread and the current LOD.
        // Blend out the idle hip translation so that the solved wrist can
        // stay on the wheel. Each target uses this mesh's own bind lengths.
        if(Weight43>0.f)
        {
            const auto& Bones=Output.Pose.GetBoneContainer();
            for(const auto& Target:Local43)
            {
                const auto I=Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Target.MeshIndex));
                if(I.GetInt()==INDEX_NONE)continue;
                FTransform& Node=Output.Pose[I];
                Node.SetRotation(FQuat::Slerp(Node.GetRotation(),Target.Rotation,Weight43));
                Node.SetTranslation(FMath::Lerp(Node.GetTranslation(),Bones.GetRefPoseTransform(I).GetTranslation(),Weight43));
            }
        }
        Output.Pose.NormalizeRotations();
        return true;
    }
};
}

FAnimInstanceProxy* UCampusGait::CreateAnimInstanceProxy(){return new FCampusGaitProxy(this);}
void UCampusGait::DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy){delete Proxy;}

void UCampusGait::AdvanceGait(float Dt,float Speed)
{
    if(!Stand||!Walk||!Jog)return;
    SpeedCM=Speed;
    IdleTime=FMath::Fmod(IdleTime+Dt,Stand->GetPlayLength());
    const float Walking=FMath::SmoothStep(1.f,88.f,Speed);
    Moving+=(Walking-Moving)*(1.f-FMath::Exp(-(Walking>Moving?17.f:13.f)*Dt));
    const float Fast=FMath::SmoothStep(157.f,325.f,Speed);
    Running+=(Fast-Running)*(1.f-FMath::Exp(-13.f*Dt));
    const int32 WalkSteps=StepCount42(Walk),JogSteps=StepCount42(Jog);
    const float WalkHz=(WalkSteps?WalkSteps:8)/Walk->GetPlayLength();
    const float JogHz=(JogSteps?JogSteps:8)/Jog->GetPlayLength();
    const float NominalSpeed=FMath::Lerp(150.f,394.f,Running);
    const float Freq=FMath::Lerp(WalkHz,JogHz,Running)*FMath::Clamp(Speed/NominalSpeed,.58f,1.23f);
    if(Moving>.006f)FootPhase+=double(Freq)*Dt;
    else FootPhase=0.;
    WalkTime=AtStep42(Walk,FootPhase,WalkSteps);
    JogTime=AtStep42(Jog,FootPhase,JogSteps);
}

void UCampusGait::SyncTreads45(double Phase,double Dt)
{
    // Keep the arm swing locked to heel strikes. Blend across the clip seam
    // using the nearest same-side marker so the arms do not rewind a cycle.
    if(!Walk||!Jog||Moving<.01f)return;
    const double Delta=FMath::Fmod(Phase-FootPhase,2.);
    const double Offset=Delta>1.?Delta-2.:(Delta< -1.?Delta+2.:Delta);
    // Phase matching must not skip over the push-off in a single frame.
    const double Limit=Dt*(.36+1.15*StairWeight45*StairWeight45);
    FootPhase+=FMath::Clamp(Offset*StairWeight45,-Limit,Limit);
    if(FootPhase<0.)FootPhase+=8.;
    WalkTime=AtStep42(Walk,FootPhase,StepCount42(Walk));
    JogTime=AtStep42(Jog,FootPhase,StepCount42(Jog));
}
