#include "Campus.h"
#include "HeroGait.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "ProceduralMeshComponent.h"

namespace Ride43
{
const FQuat BodyToCar(FVector::UpVector,-UE_DOUBLE_HALF_PI);

struct FChain
{
    int32 First=-1,Middle=-1,End=-1;
    FVector Hinge;
    FQuat Align=FQuat::Identity;
    double A=0.,B=0.;
};

static FQuat Basis(const FVector& X,const FVector& Y)
{
    return FRotationMatrix::MakeFromXY(X,Y).ToQuat();
}

static FQuat Blend(FQuat A,FQuat B,double Alpha)
{
    return FQuat::Slerp(A,B,Alpha).GetNormalized();
}
}

// All constraints use car-local centimetres. Store real bind transforms and
// bone indices on the game thread. Only local rotations cross to animation.
struct FBoardRig43
{
    TArray<uint8> Curves;
    TArray<FTransform> Bind,Local,Pose;
    TArray<int32> Parent;
    TMap<FName,int32> Id;
    TArray<FBoardRotation43> Targets;
    Ride43::FChain Arm[2],Leg[2];
    FTransform Home=FTransform::Identity,From=FTransform::Identity;
    FTransform BodyRelative=FTransform::Identity,Desired=FTransform::Identity;
    FVector Hand[2],Foot[2];
    double Weight=0.,Timer=0.,Sole=1.45,SeatLift=0.;
    int32 Mode=-1;
    bool Active=false,HideFace=false,Trace=false;

    int32 Index(const TCHAR* Name)const {const int32* Found=Id.Find(FName(Name));return Found?*Found:INDEX_NONE;}
    FVector P(int32 I)const{return Pose[I].GetLocation();}
    FVector R(int32 I)const{return Bind[I].GetLocation();}
    void Orient(int32 I,const FQuat& Rotation)
    {
        const auto& Base=Pose[Parent[I]];
        Pose[I]=Local[I]*Base;
        Pose[I].SetRotation(Rotation.GetNormalized());
        Targets.Add(FBoardRotation43{I,(Base.GetRotation().Inverse()*Rotation).GetNormalized()});
    }
    bool Chain(Ride43::FChain& C,int32 A,int32 B,int32 D,bool Hands)
    {
        if(A<0||B<0||D<0||Parent[B]!=A||Parent[D]!=B)return false;
        C.First=A; C.Middle=B; C.End=D;
        const FVector Upper=R(B)-R(A),Lower=R(D)-R(B);
        C.A=Upper.Size(); C.B=Lower.Size();
        const FVector Axis=(R(D)-R(A)).GetSafeNormal();
        C.Hinge=(Upper-Axis*FVector::DotProduct(Upper,Axis)).GetSafeNormal();
        // A straight reference limb has an ill-defined bend plane.
        const FVector Pole(0,Hands?-1.:1.,0);
        if(FVector::DotProduct(C.Hinge,Pole)<.18)
            C.Hinge=(Pole-Axis*FVector::DotProduct(Pole,Axis)).GetSafeNormal();
        return C.A>5.&&C.B>5.;
    }
    bool Init(USkeletalMeshComponent* Body)
    {
        const auto& Ref=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        Local=Ref.GetRefBonePose();
        for(int32 I=0;I<Local.Num();++I)
        {
            Parent.Add(Ref.GetParentIndex(I));
            Id.Add(Ref.GetBoneName(I),I);
            Bind.Add(Parent[I]<0?Local[I]:Local[I]*Bind[Parent[I]]);
        }
        Pose=Bind;
        for(auto N:{TEXT("pelvis"),TEXT("spine_01"),TEXT("spine_02"),TEXT("spine_03"),TEXT("spine_04"),
                    TEXT("spine_05"),TEXT("neck_01"),TEXT("neck_02"),TEXT("head"),TEXT("clavicle_l"),TEXT("clavicle_r")})
            if(Index(N)<0||Parent[Index(N)]<0)return false;
        for(int32 S=0;S<2;++S)
        {
            auto Side=[&](const TCHAR* N){return Index(*(FString(N)+(S?TEXT("_r"):TEXT("_l"))));};
            if(!Chain(Arm[S],Side(TEXT("upperarm")),Side(TEXT("lowerarm")),Side(TEXT("hand")),true)||
               !Chain(Leg[S],Side(TEXT("thigh")),Side(TEXT("calf")),Side(TEXT("foot")),false))return false;
            const int32 Mid=Side(TEXT("middle_01")),Fore=Side(TEXT("index_01")),Little=Side(TEXT("pinky_01"));
            if(Mid>=0&&Fore>=0&&Little>=0)
                Arm[S].Align=Ride43::Basis(FVector::DownVector,FVector::YAxisVector)*
                    Ride43::Basis(R(Mid)-R(Arm[S].End),R(Fore)-R(Little)).Inverse();
        }
        const TCHAR* Cmd=FCommandLine::Get();
        FParse::Value(Cmd,TEXT("Sole42="),Sole);
        FParse::Value(Cmd,TEXT("SeatLift43="),SeatLift);
        Trace=FParse::Param(Cmd,TEXT("DriverTrace43"));
        FString Path=FPaths::ProjectContentDir()/TEXT("Movement/Board43.bin");
        FParse::Value(Cmd,TEXT("Board43="),Path);
        if(!FFileHelper::LoadFileToArray(Curves,*Path)||Curves.Num()!=16+909*67*4)return false;
        const uint32 Header[4]={0x33484d44,1,909,67};
        if(FMemory::Memcmp(Curves.GetData(),Header,16)!=0)return false;
        UE_LOG(LogTemp,Display,TEXT("Driver43 ready mesh=%s pelvis=%.2f seated torso=%.2f L/R arm=%.2f/%.2f L/R leg=%.2f/%.2f"),
            *Body->GetSkeletalMeshAsset()->GetName(),R(Index(TEXT("pelvis"))).Z,R(Index(TEXT("head"))).Z-R(Index(TEXT("pelvis"))).Z,
            Arm[0].A+Arm[0].B,Arm[1].A+Arm[1].B,Leg[0].A+Leg[0].B,Leg[1].A+Leg[1].B);
        return true;
    }

    // Analytical two-link solve with the captured bend direction. The
    // reference hinge also orients the bone rolls, including mirrored arms.
    void Solve(const Ride43::FChain& C,const FVector& Goal,const FVector& Pole,const FQuat& End)
    {
        const int32 A=C.First,B=C.Middle,D=C.End;
        const FVector Begin=Pose[Parent[A]].TransformPosition(Local[A].GetLocation());
        const FVector Axis=(Goal-Begin).GetSafeNormal();
        const double Length=FMath::Clamp((Goal-Begin).Size(),FMath::Abs(C.A-C.B)+.05,C.A+C.B-.05);
        const double Along=(C.A*C.A-C.B*C.B+Length*Length)/(2.*Length);
        const FVector Bend=(Pole-Axis*FVector::DotProduct(Axis,Pole)).GetSafeNormal();
        const FVector Mid=Axis*Along+Bend*FMath::Sqrt(FMath::Max(0.,C.A*C.A-Along*Along));
        const FVector Lower=Axis*Length-Mid;
        auto Aim=[&](int32 I,const FVector& Direction,const FVector& Rest)
        {
            const FQuat Turn=Ride43::Basis(Direction,Bend)*Ride43::Basis(Rest,C.Hinge).Inverse();
            Orient(I,Turn*Bind[I].GetRotation());
        };
        Aim(A,Mid,R(B)-R(A));
        Aim(B,Lower,R(D)-R(B));
        Orient(D,End*Ride43::BodyToCar*C.Align*Bind[D].GetRotation());
    }

    void Curl(int32 S,double Amount)
    {
        // The right side of a +Y-facing bind pose is -X.
        const FVector Axis=Arm[S].Align.UnrotateVector(FVector(0,S?-1.:1.,0));
        for(auto Digit:{TEXT("index"),TEXT("middle"),TEXT("ring"),TEXT("pinky")})
            for(int32 J=1;J<=3;++J)
            {
                const int32 I=Index(*FString::Printf(TEXT("%s_0%d_%s"),Digit,J,S?TEXT("r"):TEXT("l")));
                if(I<0)continue;
                const double Angle=.12+Amount*(J==2?1.10:(J==1?.72:.69));
                const FQuat Bend(Bind[I].GetRotation().UnrotateVector(Axis),Angle);
                Targets.Add(FBoardRotation43{I,Local[I].GetRotation()*Bend});
            }
    }

    void Sample(int32 A,int32 B,float F,const FTransform& Car,const FVector& Hip,const FVector& Head)
    {
        using namespace Ride43;
        const float* Data=reinterpret_cast<const float*>(Curves.GetData()+16);
        const float* X=Data+67*(A-186);
        const float* Y=Data+67*(B-186);
        auto N=[&](int32 I)->double{return FMath::Lerp(X[I],Y[I],F);};
        auto V=[&](int32 I){return FVector(N(I),N(I+1),N(I+2));};
        auto Q=[&](int32 I){return Blend(FQuat(X[I],X[I+1],X[I+2],X[I+3]),FQuat(Y[I],Y[I+1],Y[I+2],Y[I+3]),F);};
        const double Inside=N(0);
        const int32 Pelvis=Index(TEXT("pelvis"));
        const FQuat Facing=Q(1)*BodyToCar;
        const FQuat Pel=Q(5),Spine=Q(9),Chest=Q(13),Neck=Q(17);
        const double Height=R(Index(TEXT("head"))).Z-R(Pelvis).Z;
        // Match the existing roof envelope without rescaling the skeleton.
        const double Sit=SeatLift+FMath::Clamp((Head.Z-Hip.Z-Height)*.55,-5.,2.);
        FVector Root=Hip;
        Root.Z+=FMath::Lerp(FMath::Clamp(R(Pelvis).Z-93.3+Sole,-5.,11.),Sit,Inside);
        const FTransform Goal(Facing,Root-Facing.RotateVector(R(Pelvis)));
        Desired=BodyRelative.Inverse()*Goal*Car;
        Targets.Reset();
        Pose[Parent[Pelvis]]=Bind[Parent[Pelvis]]*Goal;
        Targets.Add(FBoardRotation43{Parent[Pelvis],Local[Parent[Pelvis]].GetRotation()});
        auto Torso=[&](const TCHAR* Name,const FQuat& Heading){
            int32 I=Index(Name);
            Orient(I,Heading*BodyToCar*Bind[I].GetRotation());
        };
        Torso(TEXT("pelvis"),Pel);
        Torso(TEXT("spine_01"),Blend(Pel,Spine,.57));
        Torso(TEXT("spine_02"),Spine);
        Torso(TEXT("spine_03"),Blend(Spine,Chest,.55));
        Torso(TEXT("spine_04"),Blend(Spine,Chest,.82));
        Torso(TEXT("spine_05"),Chest);
        Torso(TEXT("neck_01"),Blend(Chest,Neck,.57));
        Torso(TEXT("neck_02"),Neck);
        Torso(TEXT("head"),Q(21));

        for(int32 S=0;S<2;++S)
        {
            const int32 I=25+21*S;
            const int32 Clav=Index(S?TEXT("clavicle_r"):TEXT("clavicle_l"));
            FVector Ankle=V(I+10);
            const double Lift=FMath::Clamp(R(Leg[S].End).Z+Sole-8.7,-2.,5.);
            Ankle.Z+=Lift;
            Solve(Leg[S],Ankle,V(I+13),Q(I+16));
            Foot[S]=Ankle;
            Orient(Clav,Chest*BodyToCar*Bind[Clav].GetRotation());
            const FVector Shoulder=Pose[Clav].TransformPosition(Local[Arm[S].First].GetLocation());
            const FVector Wrist=V(I);
            const double Reach=(Wrist-Shoulder).Size()-Arm[S].A-Arm[S].B;
            if(Reach>-.5)
            {
                const FQuat Aim=FQuat::FindBetweenNormals((Shoulder-P(Clav)).GetSafeNormal(),(Wrist-P(Clav)).GetSafeNormal());
                const double Turn=FMath::Clamp((Reach+.5)/FMath::Max(1.,(Shoulder-P(Clav)).Size()),0.,.39);
                Orient(Clav,Blend(FQuat::Identity,Aim,FMath::Min(1.,Turn/FMath::Max(.001,Aim.GetAngle())))*Pose[Clav].GetRotation());
            }
            Solve(Arm[S],Wrist,V(I+3),Q(I+6));
            Curl(S,N(I+20));
            Hand[S]=Wrist;
        }
    }
};

void AVisitor::FitDriver43()
{
    if(!Driver37||!Hero42||!HeroBody42)return;
    auto Candidate=MakeShared<FBoardRig43>();
    if(!Candidate->Init(HeroBody42))
    {
        UE_LOG(LogTemp,Warning,TEXT("Driver43 missing compatible rig or Movement/Board43.bin, retaining legacy drive mode"));
        return;
    }
    Candidate->Home=Hero42->GetRootComponent()->GetRelativeTransform();
    Candidate->BodyRelative=HeroBody42->GetComponentTransform().GetRelativeTransform(Hero42->GetActorTransform());
    Board43=Candidate;
}

#include "Seat47.inl"

void AVisitor::SampleDriver43(int32 A,int32 B,float Blend,const FTransform& Car)
{
    if(!Board43||!Hero42||A<186||B<186||A>1094||B>1094)return;
    auto& S=*Board43;
    if(!S.Active)
    {
        // Keep the attachment, but decouple its world pose from the capsule.
        // The existing boarding code moves the capsule to the hip, then the
        // moving car origin. Neither handoff should move the skinned mesh.
        S.From=Hero42->GetActorTransform();
        Hero42->GetRootComponent()->SetAbsolute(true,true,false);
        Hero42->SetActorTransform(S.From,false,nullptr,ETeleportType::TeleportPhysics);
        S.Active=true;
    }
    S.Sample(A,B,Blend,Car,Car.InverseTransformPosition(Hips37),Car.InverseTransformPosition(Head37));
    S.Weight=1.;
    FTransform Standing=S.From;
    if(Mode37==2)S.Weight=FMath::SmoothStep(0.,.35,Clock37);
    if(Mode37==5)
    {
        S.Weight=1.-FMath::SmoothStep(3.81,4.18,Clock37);
        const FTransform Landing(FRotator(0,Car.Rotator().Yaw+15.47,0),Stance37+FVector(0,0,89.3));
        Standing=S.Home*Landing;
    }
    FTransform Result;
    Result.Blend(Standing,S.Desired,float(S.Weight));
    Result.SetScale3D(S.From.GetScale3D());
    Hero42->SetActorTransform(Result);
    const FVector SolvedHead=Car.TransformPosition(S.P(S.Index(TEXT("head"))));
    Head37=FMath::Lerp(Head37,SolvedHead,S.Weight);
}

bool AVisitor::DriveHero43(UCampusGait* Gait,float Dt)
{
    if(!Board43||!Gait)return false;
    auto& S=*Board43;
    const bool Rig=S.Active&&Mode37>=2&&Mode37<=5;
    const bool Eye=Rig&&((Mode37==2||Mode37==5)?Cabin37:(bFirstPerson&&!Rear53));
    if(Eye!=S.HideFace)
    {
        HeroFace42->SetHiddenInGame(Eye,true);
        S.HideFace=Eye;
    }
    if(!Rig)
    {
        if(S.Active)
        {
            Hero42->GetRootComponent()->SetAbsolute(false,false,false);
            Hero42->SetActorRelativeTransform(S.Home,false,nullptr,ETeleportType::TeleportPhysics);
            UE_LOG(LogTemp,Display,TEXT("Driver53 returned root=%.3f"),
                FVector::Dist(Hero42->GetRootComponent()->GetRelativeLocation(),S.Home.GetLocation()));
            S.Active=false;S.Mode=-1;
            Gait->BoardWeight43=0.f;
            Gait->BoardPose43.Reset();
            UE_LOG(LogTemp,Display,TEXT("Driver43 restored on-foot rig"));
        }
        return false;
    }
    Gait->BoardPose43=S.Targets;
    Gait->BoardWeight43=float(S.Weight);
    S.Timer-=Dt;
    if(S.Mode!=Mode37||(S.Trace&&S.Timer<=0.))
    {
        S.Mode=Mode37; S.Timer=.17;
        auto Error=[&](const Ride43::FChain& Chain,const FVector& Point){return FVector::Distance(S.P(Chain.End),Point);};
        UE_LOG(LogTemp,Display,TEXT("Driver43 stage=%d t=%.3f w=%.3f joints=%d reachCM L=%.2f R=%.2f ankleCM L=%.2f R=%.2f head=%s scale=%s eye=%d"),
            Mode37,Clock37,S.Weight,S.Targets.Num(),Error(S.Arm[0],S.Hand[0]),Error(S.Arm[1],S.Hand[1]),
            Error(S.Leg[0],S.Foot[0]),Error(S.Leg[1],S.Foot[1]),*Head37.ToCompactString(),*Hero42->GetActorScale3D().ToCompactString(),int(Eye));
    }
    return true;
}
