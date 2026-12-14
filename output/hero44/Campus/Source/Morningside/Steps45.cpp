#include "Campus.h"
#include "HeroGait.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

// Heights in UE centimetres. Start is always the lower end of the flight.
// Low Plaza uses collision ramps. Station48 has individual walkable boxes.
namespace Low45
{
struct FFlight
{
    double Start,End,Low,High,HalfWidth;
    int32 Count;
    double Lane=0.;
    bool BoxSteps=false;
    double Uphill()const{return End>Start?1.:-1.;}
    double Run()const{return FMath::Abs(End-Start)/Count;}
    double Rise()const{return (High-Low)/Count;}
    double ShoeX(int32 Step,int32 Way,double Travel=0.)const
    {
        const double StartX=Way>0?Start:End;
        // A fitted shoe is about 31 cm long. On the 28 cm station treads
        // leave the overhang on the free edge, clear of the higher riser.
        return StartX+Uphill()*(Way*(Step+.5+2.*Travel)*Run()-(BoxSteps?3.8:0.));
    }
    double ShoeY(double Y)const
    {
        return BoxSteps?FMath::Clamp(Y,Lane-HalfWidth+14.,Lane+HalfWidth-14.):Y;
    }
    double Ramp(double X,double Y)const
    {
        // Only the pelvis follows this interpolant between tread centres.
        if(BoxSteps)
            return Low+Rise()*FMath::Clamp((X-Start)*Uphill()/Run()-.5,0.,double(Count));
        if(X>5161. && X<5400.)
        {
            const double T=(X-5161.)/239.,Q=FMath::Clamp((FMath::Abs(Y)-1300.)/500.,0.,1.);
            return 569.+31.*(Y>=0.?FMath::Min(T,Q):FMath::Max(0.,T+Q-1.));
        }
        if(X>=5400. && X<5820.)return 569.+31.*(X-5400.)/1870.;
        return FMath::Lerp(Low,High,FMath::Clamp((X-Start)/(End-Start),0.,1.));
    }
    double Surface(int32 Step,int32 Way,double Y)const
    {
        const int32 N=Way>0?Step:Count-1-Step;
        // Station48::FTransit::Flight drops one rise from the upper landing
        // before the first tread. Its last tread is flush with the bottom.
        if(BoxSteps)return Low+FMath::Clamp(N,0,Count)*Rise();
        if(N<0||N>=Count)return Ramp(Start+(N+.5)*Run(),Y);
        return Low+(N+1)*Rise();
    }
    double Blend(FVector P)const
    {
        const double Distance=FMath::Max((Start-P.X)*Uphill(),(P.X-End)*Uphill());
        const double Side=FMath::Abs(P.Y-Lane);
        if(Distance>=108.||Side>=HalfWidth)return 0.;
        // A capsule bridges adjacent nosings. Allow that variation, keeping
        // the same XY on another floor and the plaza statue plinth excluded.
        if(FMath::Abs(P.Z-89.15-Ramp(P.X,P.Y))>(BoxSteps?1.5*Rise()+4.:12.))return 0.;
        double Alpha=1.-FMath::SmoothStep(47.,108.,Distance);
        // The capsule is 31 cm in radius. Keep full two-tread contact
        // next to a station wall instead of blending onto one floor plane.
        Alpha*=FMath::SmoothStep(0.,BoxSteps?24.:32.,HalfWidth-Side);
        if(Start==4700. && P.X<5100.)
            Alpha*=FMath::Max(FMath::SmoothStep(210.,244.,Side),FMath::SmoothStep(5068.,5100.,P.X));
        return Alpha;
    }
};
// Mirror the local section of Station48.inl here. The renderer is private
// to Campus.cpp and its cut in the street is shorter than the stair run.
constexpr FFlight Subway(double TopX,double Y,double TopZ,double FootX,double Bottom,double Half,int32 Steps)
{
    return {FootX,TopX,Bottom-800.,TopZ-800.,Half,Steps,Y-14100.,true};
}
constexpr FFlight Street(double TopX,double Y,double TopZ,double Direction)
{
    const int32 Steps=int32((TopZ-440.)/17.+.5);
    return Subway(TopX,Y,TopZ,TopX+Direction*28.*Steps,440.,87.,Steps);
}
constexpr FFlight Flights[]={
    {4018,4479,286,427,1916,10},{4700,5161,427,569,1916,10},{5820,6894,576,900,1193,23},
    Street(1785,1760,784,1.),Street(3665,1752,797,-1.),
    Street(1778,-1655,757,1.),Street(3665,-1659,795,-1.),
    Subway(2441,836,440,1700,0,102,26),Subway(3159,836,440,3900,0,102,26),
    Subway(2441,-836,440,1700,0,102,26),Subway(3159,-836,440,3900,0,102,26),
    Subway(-5844,1280,277,-5330,0,93,17),Subway(-5312,1748,599,-5844,277,87,19),
    Subway(-47238,-1760,67,-48190,-520,87,34),Subway(-47011,1648,60,-47963,-520,87,34),
    Subway(-50910,1649,23,-50014,-520,87,32)
};

static const FFlight* Find(FVector P,double& Alpha)
{
    for(const FFlight& F:Flights)
    {
        Alpha=F.Blend(P);
        if(Alpha>.00001)return &F;
    }
    return nullptr;
}

static FQuat Frame(const FVector& Direction,const FVector& Pole)
{
    return FRotationMatrix::MakeFromXY(Direction,Pole).ToQuat();
}

struct FLeg
{
    int32 A,B,C;
    double Upper,Lower;
    FVector Hinge;
    FTransform Socket;
};

// Heel strike begins just before the centre of mass crosses a riser.
// At transfer both soles bear weight for 7% of a step. During swing the
// shoe clears the first edge before moving forward across the second.
static FTransform Sole(const FFlight& F,FVector P,FVector Forward,int32 Way,
                       double Phase,int32 Side,double Stop,int32& RestStep)
{
    const int32 Step=2*FMath::FloorToInt((Phase-Side)*.5)+Side;
    const double A=FMath::Clamp((Phase-Step-1.07)/.93,0.,1.);
    // Lift before crossing the narrow station riser. Reverse the same
    // clearance curve on descent, keeping heel and toe out of the box.
    const double Travel=F.BoxSteps?FMath::SmoothStep(.095,.905,A):FMath::SmoothStep(0.,1.,A);
    const double Outside=Side?1.:-1.;
    const double X=F.ShoeX(Step,Way,Travel);
    const double Y=F.ShoeY(P.Y+(X-P.X)*Forward.Y/Forward.X+Outside*9.2/Forward.X);
    const double Z0=F.Surface(Step,Way,Y),Z1=F.Surface(Step+1,Way,Y),Z2=F.Surface(Step+2,Way,Y);
    const double Rise=FMath::Abs(Z2-Z0)/28.4;
    const double T=Way>0?A:1.-A;
    const double From=Way>0?Z0:Z2,To=Way>0?Z2:Z0;
    const double Arc=FMath::Square(FMath::Sin(UE_DOUBLE_PI*A));
    const double Lift=FMath::Sin(UE_DOUBLE_PI*A);
    const double Z=From+(Z1-From)*FMath::SmoothStep(0.,.185,T)+(To-Z1)*FMath::SmoothStep(.15,.52,T)
        +Lift*(7.+4.*Rise)+3.*Arc;
    const double Pitch=-(Way>0?13.:16.)*Arc;
    const FRotator R(Pitch,Forward.Rotation().Yaw+Outside*5.,0.);
    const double Clearance=F.BoxSteps?.46:.12;
    FTransform Foot(R,FVector(X,Y,Z+Clearance)-Forward*7.85);
    if(Stop<=0.)RestStep=Step+FMath::RoundToInt(2.*Travel);
    if(Stop>0.)
    {
        // Keep the chosen landing through the entire stop and restart.
        // No jump to a different tread when the moving phase wraps.
        const double Center=F.ShoeX(RestStep,Way);
        const double Lateral=F.ShoeY(P.Y+(Center-P.X)*Forward.Y/Forward.X+Outside*9.2/Forward.X);
        const FVector Target=FVector(Center,Lateral,F.Surface(RestStep,Way,Lateral)+Clearance)-Forward*7.85;
        const FTransform Rest(FRotator(0,R.Yaw,0),Target);
        FTransform Result;
        Result.Blend(Foot,Rest,Stop);
        Result.AddToTranslation(FVector(0,0,FMath::Sin(Stop*UE_DOUBLE_PI)*
            FMath::Clamp(FMath::Abs(Center-X)*.52,0.,23.)));
        return Result;
    }
    return Foot;
}
}

struct FStepRig45
{
    TArray<FTransform> Local,Bind;
    Low45::FLeg Legs[2];
    int32 Pelvis=-1,Root=-1;
    TSharedPtr<FShoeCloud45> Cloud;
    double Idle=0.;
    int32 RestStep[2]={0,0};
    const Low45::FFlight* Prior=nullptr;
    int32 Heading=0;
    bool Init(USkeletalMeshComponent* Body,AActor* Hero)
    {
        const auto& Ref=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
        Pelvis=Ref.FindBoneIndex(TEXT("pelvis"));
        if(Pelvis<0)return false;
        Root=Ref.GetParentIndex(Pelvis);
        if(Root!=0)return false;
        Local=Ref.GetRefBonePose();
        for(int32 I=0;I<Local.Num();++I)
        {
            const int32 Parent=Ref.GetParentIndex(I);
            Bind.Add(Parent<0?Local[I]:Local[I]*Bind[Parent]);
        }
        Cloud=MakeShared<FShoeCloud45>();
        Cloud->Root=Root;
        Cloud->Pelvis=Pelvis;
        TInlineComponentArray<UProceduralMeshComponent*> Shoes(Hero);
        for(int32 S=0;S<2;++S)
        {
            auto& L=Legs[S];
            const FName Foot(S?TEXT("foot_r"):TEXT("foot_l"));
            L.C=Ref.FindBoneIndex(Foot);
            if(L.C<0)return false;
            L.B=Ref.GetParentIndex(L.C);
            if(L.B<0)return false;
            L.A=Ref.GetParentIndex(L.B);
            if(L.A<0||Ref.GetParentIndex(L.A)!=Pelvis)return false;
            bool Found=false;
            for(auto* Shoe:Shoes)
                if(Shoe->GetAttachParent()==Body && Shoe->GetAttachSocketName()==Foot)
                {
                    L.Socket=Shoe->GetRelativeTransform();
                    auto* Part=Shoe->GetProcMeshSection(0);
                    if(!Part||Part->ProcVertexBuffer.IsEmpty())return false;
                    auto& Points=Cloud->Shoe[S];
                    Points.Thigh=L.A;
                    Points.Calf=L.B;
                    Points.Foot=L.C;
                    Points.Socket=L.Socket;
                    Points.Vertices.Reserve(Part->ProcVertexBuffer.Num());
                    for(const auto& V:Part->ProcVertexBuffer)Points.Vertices.Add(V.Position);
                    Found=true;
                }
            if(!Found)return false;
            const FVector A=Bind[L.A].GetLocation(),B=Bind[L.B].GetLocation(),C=Bind[L.C].GetLocation();
            const FVector Axis=(C-A).GetSafeNormal();
            L.Upper=FVector::Dist(A,B);
            L.Lower=FVector::Dist(B,C);
            L.Hinge=((B-A)-Axis*FVector::DotProduct(B-A,Axis)).GetSafeNormal();
            if(L.Hinge.Y<.2)L.Hinge=FVector::YAxisVector;
        }
        return true;
    }

    void Pose(UCampusGait* Graph,const FTransform& Body,const Low45::FFlight& F,FVector P,
              FVector Forward,double Dt)
    {
        using namespace Low45;
        const int32 Way=Forward.X*F.Uphill()>0.?1:-1;
        const double Phase=(Way>0?P.X-F.Start:F.End-P.X)*F.Uphill()/F.Run()+.10;
        const double PIPhase=Phase*UE_DOUBLE_PI;
        // The stock L/R markers are near mid-stance, about half a step
        // after the initial heel strike measured in world space.
        Graph->SyncTreads45(Phase-.54,Dt);
        const bool Entering=Prior!=&F||Heading!=Way;
        Heading=Way;
        Prior=&F;
        const double Sway=FMath::Sin(PIPhase-.13);
        const double Roll=FMath::Cos(PIPhase);
        Idle=FMath::Clamp(Idle+(Graph->SpeedCM<4.?Dt*3.6:-Dt*5.6),0.,1.);
        if(Entering)Idle=0.;
        const double Hold=FMath::SmoothStep(.04,1.,Idle);
        const double Move=1.-Hold;
        const double Gait=FMath::SmoothStep(0.,75.,double(Graph->SpeedCM));
        FTransform Target[2];
        const FQuat Torso=FQuat(FVector::XAxisVector,-Gait*(Way>0?.094:.039))*
            FQuat(FVector::YAxisVector,.023*Sway*Move)*FQuat(FVector::ZAxisVector,.055*Roll*Move);
        const FQuat PelvisRot=(Torso*Bind[Pelvis].GetRotation()).GetNormalized();
        FVector Hip(2.35*Sway*Move,-1.4+Gait*(Way>0?-.45:.7),
            F.Ramp(P.X,P.Y)-Body.GetLocation().Z+95.8-Move*2.30*FMath::Cos(2.*(PIPhase-(Way>0?.2:-.03))));
        if(Hold>0.)
        {
            const double Standing=FMath::Min(F.Surface(RestStep[0],Way,P.Y),F.Surface(RestStep[1],Way,P.Y))
                -Body.GetLocation().Z+96.4;
            Hip.Z=FMath::Lerp(Hip.Z,Standing,Hold);
        }
        FVector Offset[2];
        for(int32 S=0;S<2;++S)
        {
            const auto& L=Legs[S];
            const FTransform Shoe=Sole(F,P,Forward,Way,Phase,S,Hold,RestStep[S]);
            Target[S]=(L.Socket.Inverse()*Shoe).GetRelativeTransform(Body);
            Offset[S]=PelvisRot.RotateVector(Local[L.A].GetLocation());
            // Keep actual segment lengths. Lower the pelvis a little when
            // the rear leg approaches full extension rather than pulling
            // a planted ankle up the slope.
            const FVector G=Target[S].GetLocation()-Offset[S];
            const double Reach=L.Upper+L.Lower-.4;
            const double Limit=G.Z+FMath::Sqrt(FMath::Max(0.,Reach*Reach-FVector::DistSquared2D(Hip,G)));
            const double Ease=FMath::Max(0.,2.-FMath::Abs(Hip.Z-Limit));
            Hip.Z=FMath::Min(Hip.Z,Limit)-Ease*Ease*.125;
        }
        auto& Out=Graph->Legs45;
        Out.Reset(8);
        const FTransform Center(PelvisRot,Hip);
        Out.Add({Root,Local[Root]});
        Out.Add({Pelvis,Center.GetRelativeTransform(Bind[Root])});
        for(int32 S=0;S<2;++S)
        {
            const auto& L=Legs[S];
            const FVector Delta=Target[S].GetLocation()-Hip-Offset[S];
            const double Length=FMath::Clamp(Delta.Size(),FMath::Abs(L.Upper-L.Lower)+.01,L.Upper+L.Lower-.01);
            const FVector Axis=Delta.GetSafeNormal();
            const FVector Pole(S?-.08:.08,1.,0.);
            const FVector Bend=(Pole-Axis*FVector::DotProduct(Pole,Axis)).GetSafeNormal();
            const double Along=(L.Upper*L.Upper-L.Lower*L.Lower+Length*Length)/(2.*Length);
            const FVector Knee=Axis*Along+Bend*FMath::Sqrt(FMath::Max(0.,L.Upper*L.Upper-Along*Along));
            FQuat Parent=PelvisRot;
            auto Put=[&](int32 Index,FQuat Rotation)
            {
                FTransform Bone=Local[Index];
                Bone.SetRotation((Parent.Inverse()*Rotation).GetNormalized());
                Out.Add({Index,Bone});
                Parent=Rotation;
            };
            auto Aim=[&](int32 I,int32 J,const FVector& Direction)
            {
                const FVector Reference=Bind[J].GetLocation()-Bind[I].GetLocation();
                Put(I,Frame(Direction,Bend)*Frame(Reference,L.Hinge).Inverse()*Bind[I].GetRotation());
            };
            Aim(L.A,L.B,Knee);
            Aim(L.B,L.C,Axis*Length-Knee);
            Put(L.C,Target[S].GetRotation());
        }
    }
};

void AVisitor::PaceSteps45(bool Run)
{
    auto* Motor=GetCharacterMovement();
    Motor->MaxWalkSpeed=Run?394.f:150.f;
    Motor->MaxAcceleration=Run?1100.f:835.f;
    if(SkipStairs45||!Motor->IsMovingOnGround())return;
    double Weight=0.;
    const auto* F=Low45::Find(GetActorLocation(),Weight);
    if(!F)return;
    const FVector Forward=GetActorForwardVector();
    const double Across=FMath::Abs(Forward.X);
    Weight*=FMath::SmoothStep(.58,.91,Across);
    const double Tempo=Run?2.71:(Forward.X*F->Uphill()>0.?1.71:1.84);
    Motor->MaxWalkSpeed=FMath::Lerp(double(Motor->MaxWalkSpeed),Tempo*F->Run()/FMath::Max(.8,Across),Weight);
}

void AVisitor::PlaceFeet45(UCampusGait* Graph,float Dt,bool Allowed)
{
    Graph->StairWeight45=0.f;
    Graph->Floor45.Feet.Reset();
    auto* Motor=GetCharacterMovement();
    if(!Allowed||SkipStairs45||!Motor->IsMovingOnGround())return;
    if(!StepRig45)
    {
        auto Rig=MakeShared<FStepRig45>();
        if(!Rig->Init(HeroBody42,Hero42)){SkipStairs45=true;return;}
        StepRig45=Rig;
    }
    double Weight=0.;
    const FVector P=GetActorLocation();
    const auto* F=Low45::Find(P,Weight);
    const FVector Forward=GetActorForwardVector().GetSafeNormal2D();
    const auto Body=HeroBody42->GetComponentTransform();
    Weight*=FMath::SmoothStep(.77,.93,FMath::Abs(Forward.X));
    if(F && Weight>.0001)
    {
        Graph->StairWeight45=Weight;
        StepRig45->Pose(Graph,Body,*F,P,Forward,Dt);
        if(Weight>.9999)return;
    }
    else {StepRig45->Idle=0.;StepRig45->Prior=nullptr;}
    // During the handoff to the motion clip, blended shin/foot rotations can
    // put the tip of a long shoe through the landing even with a high ankle.
    const auto& Hit=Motor->CurrentFloor.HitResult;
    if(!Motor->CurrentFloor.IsWalkableFloor()||Hit.ImpactNormal.Z<.90)return;
    const FVector N=Body.InverseTransformVectorNoScale(Hit.ImpactNormal)/Hit.ImpactNormal.Z;
    const double H=FVector::DotProduct(N,Body.InverseTransformPosition(Hit.ImpactPoint));
    if(FMath::Abs(H)>12.)return;
    auto& GroundState=Graph->Floor45;
    GroundState.Feet=StepRig45->Cloud;
    GroundState.Normal=N;
    GroundState.Ground=H;
    GroundState.Walk=Graph->SpeedCM<212.f;
    GroundState.Inlays.Reset();
    if(Game&&P.X>1650.&&P.X<4050.&&FMath::Abs(P.Y)<4110.)
    {
        // The plaza inlays are visible, but excluded from capsule sweeps.
        // Pass only triangles near the current shoes into the worker.
        const auto& Finish=Game->PlazaFinish45;
        for(int32 I=0;I+2<Finish.Num();I+=3)
        {
            const FVector A=Finish[I]-P,B=Finish[I+1]-P,C=Finish[I+2]-P;
            if(FMath::Min3(A.X,B.X,C.X)>92.||FMath::Max3(A.X,B.X,C.X)<-92.||
               FMath::Min3(A.Y,B.Y,C.Y)>92.||FMath::Max3(A.Y,B.Y,C.Y)<-92.)continue;
            for(int J=0;J<3;++J)GroundState.Inlays.Add(Body.InverseTransformPosition(Finish[I+J]));
        }
    }
}
