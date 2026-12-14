#include "Campus.h"
#include "HeroGait.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "ProceduralMeshComponent.h"

// Vertical distance from a palm/finger joint to the *posed* denim exterior.
// This samples the actual animated triangles and cannot see the hand skin.
static double LapHeight47(AActor* Hero,FVector Point)
{
    TInlineComponentArray<UProceduralMeshComponent*> Meshes(Hero);
    for(auto* Mesh:Meshes)
    {
        if(Mesh->GetFName()!=TEXT("IndigoDenim43"))continue;
        auto* Cloth=Mesh->GetProcMeshSection(0);
        const auto& V=Cloth->ProcVertexBuffer;
        const auto& Id=Cloth->ProcIndexBuffer;
        const FTransform ToWorld=Mesh->GetComponentTransform();
        double Best=-1000.;
        for(int I=0;I<Id.Num();I+=3)
        {
            const FVector A=ToWorld.TransformPosition(V[Id[I]].Position);
            const FVector B=ToWorld.TransformPosition(V[Id[I+1]].Position);
            const FVector C=ToWorld.TransformPosition(V[Id[I+2]].Position);
            if(Point.X<FMath::Min3(A.X,B.X,C.X)||Point.X>FMath::Max3(A.X,B.X,C.X)||
               Point.Y<FMath::Min3(A.Y,B.Y,C.Y)||Point.Y>FMath::Max3(A.Y,B.Y,C.Y))continue;
            const double D=((B-A)^(C-A)).Z;
            if(FMath::Abs(D)<.00001)continue;
            const double X=((Point-A)^(C-A)).Z/D;
            const double Y=((B-A)^(Point-A)).Z/D;
            if(X>=0.&&Y>=0.&&X+Y<=1.)Best=FMath::Max(Best,A.Z+(B.Z-A.Z)*X+(C.Z-A.Z)*Y);
        }
        return Point.Z-Best;
    }
    return -1000.;
}

struct FSeatTest47
{
    int32 I=0, Step=0, At=0, Previous=0, Covered=0, Counts=0;
    double TopError=0.,FootError=0.,Slip=0.,ExitWalk=0.,Gap=0.,HipSpeed=0.;
    FVector Last=FVector::ZeroVector, PrevHip=FVector::ZeroVector, Stance[2];
    bool Done=false;
};

// Each case starts on the open approach. E, V and W go through the same
// player controller as interactive play. Never directly advance a seat phase.
void AVisitor::CheckSeat47(float Dt,int32 F)
{
    if(!TestSeat47)
    {
        TestSeat47=MakeShared<FSeatTest47>();
        IFileManager::Get().MakeDirectory(*BenchPath47,true);
        bFirstPerson=false;
        bShowMap=false;
        bShowHud=false;
        SetDrone(false);
    }
    if(F<0)return;
    auto& T=*TestSeat47;
    auto* PC=Cast<APlayerController>(GetController());
    if(T.Done)return;
    auto Stop=[&](const TCHAR* Why)
    {
        UE_LOG(LogTemp,Error,TEXT("Seat47 FAIL %s bench=%d frame=%d test=%d stage=%d near=%d at=%s"),
            Why,T.I,F,T.Step,SitStage47,ClosestSeat47(),*GetActorLocation().ToCompactString());
        T.Done=true;
        FPlatformMisc::RequestExit(false);
    };
    if(!PC||PC->GetPawn()!=this||PC->GetViewTarget()!=this||!PC->PlayerCameraManager||
       !HeroBody42||!Board43||Game->FieldSeats47.Num()!=8||!GetActorEnableCollision())
        return Stop(TEXT("world"));
    ReadControls(PC,Dt);
    auto Key=[&](FKey K,bool Down)
    {
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
            Down?IE_Pressed:IE_Released,Down?1.f:0.f,false,FPlatformTime::Cycles64()));
    };
    auto Photo=[&](const TCHAR* K)
    {
        FScreenshotRequest::RequestScreenshot(BenchPath47/FString::Printf(TEXT("s%d-%s.png"),T.I,K),false,false);
    };
    auto NextStage=[&](int32 N){T.Step=N;T.At=F;};
    const int32 Since=F-T.At;
    if(Since>180||F>2600)return Stop(TEXT("timeout"));
    const auto C=Game->FieldSeats47[T.I];
    const double Side=FMath::Sign(C.Y);
    const FVector P=GetActorLocation();
    const FVector Hip=HeroBody42->GetSocketLocation(TEXT("pelvis"));
    FCollisionQueryParams Q(SCENE_QUERY_STAT(Seat47),false,this);
    Q.AddIgnoredActor(Hero42.Get());
    auto Ground=[&](FVector V)
    {
        FHitResult Hit;
        if(!GetWorld()->LineTraceSingleByChannel(Hit,V+FVector(0,0,92),V-FVector(0,0,142),ECC_Visibility,Q))return -100000.;
        return Hit.ImpactPoint.Z;
    };
    if(T.Step>=2 && T.Step<=4)
    {
        if(!GetCharacterMovement()->IsMovingOnGround() || bDriving || bDrone || Mode37 || CineLens38!=0.)
            return Stop(TEXT("mode"));
        if(!T.PrevHip.IsZero())
            T.HipSpeed=FMath::Max(T.HipSpeed,FVector::Dist(Hip,T.PrevHip));
        T.PrevHip=Hip;
        if(T.Previous!=SitStage47)
        {
            UE_LOG(LogTemp,Display,TEXT("Seat47 bench=%d f=%d stage=%d hip=%s"),T.I,F,SitStage47,*Hip.ToCompactString());
            T.Previous=SitStage47;
        }
        if(SitStage47)T.Covered|=(1<<SitStage47);
        if(SitStage47>=3&&Seat47!=T.I)return Stop(TEXT("wrong bench"));
    }
    if(T.Step==0)
    {
        const auto Yaw=Side*90.;
        bFirstPerson=false;
        ViewDistance=278.f;
        SetView();
        GetCharacterMovement()->StopMovementImmediately();
        const double Along=T.I==1?0.:T.I%3==1?157.:T.I%3==2?-165.:61.;
        FVector Start(C.X+Along,Side*605.,C.Z+49.);
        if(T.I==1)Key(EKeys::Three,true);
        else SetActorLocationAndRotation(Start,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetControlRotation(FRotator(-9.,Yaw+41.,0));
        T.PrevHip=FVector::ZeroVector;
        T.TopError=FMath::Max(T.TopError,FMath::Abs(Ground(C)-C.Z));
        T.Covered=0;
        NextStage(1);
    }
    else if(T.Step==1 && T.I==1 && Since==3)
    {
        Key(EKeys::Three,false);
        if(FVector::Dist2D(P,FVector(-3500,600,0))>1.)return Stop(TEXT("field jump"));
        UE_LOG(LogTemp,Display,TEXT("Seat47 South Field reached by shortcut 3"));
    }
    else if(T.Step==1&&Since>=12)
    {
        if(ClosestSeat47()!=T.I)return Stop(TEXT("near"));
        if(T.I==0)Photo(TEXT("approach"));
        Key(EKeys::E,true);NextStage(2);
    }
    else if(T.Step==2)
    {
        if(Since==2)Key(EKeys::E,false);
        if(SitStage47==3 && T.I<2)
        {
            if(Elapsed47>=.33&&Elapsed47<.33+Dt)Photo(TEXT("brace"));
            if(Elapsed47>=.82&&Elapsed47<.82+Dt)Photo(TEXT("lower"));
        }
        if(SitStage47==4)
        {
            if(T.I==1)PC->SetControlRotation(FRotator(-6.,Side*90.-5.,0.));
            NextStage(3);
        }
    }
    else if(T.Step==3)
    {
        if(SitStage47!=4)return Stop(TEXT("unstable dwell"));
        if(Since>=4)
        {
            ++T.Counts;
            for(int32 S=0;S<2;++S)
            {
                const FTransform Shoe=ShoeSocket47[S]*HeroBody42->GetSocketTransform(S?TEXT("foot_r"):TEXT("foot_l"));
                const auto Heel=Shoe.GetLocation();
                const auto Toe=Shoe.TransformPosition(FVector(15.6,0,0));
                for(FVector A:{Heel,Toe})
                    T.FootError=FMath::Max(T.FootError,FMath::Abs(A.Z-Ground(A)));
                if(Since==4)T.Stance[S]=Heel;
                T.Slip=FMath::Max(T.Slip,FVector::Dist(Heel,T.Stance[S]));
            }
            const double Gap=Hip.Z-Ground(Hip);
            T.Gap=FMath::Max(T.Gap,FMath::Abs(Gap-10.37));
            if(Since==8)
            {
                for(const TCHAR* S:{TEXT("l"),TEXT("r")})
                {
                    auto GapAt=[&](const TCHAR* Joint)
                    {
                        const auto Name=FName(*(FString(Joint)+TEXT("_")+S));
                        return LapHeight47(Hero42,HeroBody42->GetSocketLocation(Name));
                    };
                    UE_LOG(LogTemp,Display,TEXT("Seat47 hand=%s wrist=%.3f palm=%.3f distal=%.3f index=%.3f pinky=%.3f"),
                        S,GapAt(TEXT("hand")),GapAt(TEXT("middle_01")),GapAt(TEXT("middle_03")),
                        GapAt(TEXT("index_02")),GapAt(TEXT("pinky_02")));
                }
                UE_LOG(LogTemp,Display,TEXT("Seat47 seated bench=%d hipGap=%.3f foot=%.3f drift=%.3f hip=%s"),
                       T.I,Gap,T.FootError,T.Slip,*Hip.ToCompactString());
                Photo(TEXT("rest"));
            }
        }
        if(T.I==0)
        {
            if(Since==12||Since==35)Key(EKeys::V,true);
            if(Since==14||Since==37)Key(EKeys::V,false);
            if(Since==25)
            {
                if(!bFirstPerson||!Hero42->IsHidden())return Stop(TEXT("first person"));
                Photo(TEXT("view"));
            }
            if(Since==38)PC->SetControlRotation(FRotator(-10.,-Side*90.-98.,0.));
            if(Since==52)Photo(TEXT("profile"));
            if(Since==54)
            {
                ViewDistance=226.f;
                SetView();
                PC->SetControlRotation(FRotator(-25.,Side*90.+28.,0.));
            }
            if(Since==61)Photo(TEXT("hands"));
        }
        if(Since==(T.I==0?64:16))
        {
            T.Last=P;
            Key(T.I%2?EKeys::W:EKeys::E,true);NextStage(4);
        }
    }
    else if(T.Step==4)
    {
        if(Since==2)Key(T.I%2?EKeys::W:EKeys::E,false);
        if(SitStage47==5 && T.I<2 && Elapsed47>=.72&&Elapsed47<.72+Dt)Photo(TEXT("rise"));
        if(!SitStage47)
        {
            if(T.Covered!=62 || !GetCharacterMovement()->bOrientRotationToMovement || bFirstPerson ||
                FVector::Dist(P,T.Last)>1.)return Stop(TEXT("restore"));
            PC->SetControlRotation(FRotator(-7.,-Side*90.,0.));
            Key(EKeys::W,true);NextStage(5);
        }
    }
    else if(T.Step==5)
    {
        if(Since==16)Key(EKeys::W,false);
        if(Since<22)return;
        const double Distance=FVector::DotProduct(P-T.Last,FVector(0,-Side,0));
        if(Distance<49.||!GetCharacterMovement()->IsMovingOnGround())return Stop(TEXT("walk away"));
        T.ExitWalk+=Distance;
        ++T.I;
        if(T.I<8){NextStage(0);return;}
        UE_LOG(LogTemp,Display,TEXT("Seat47 results contacts=%d top=%.3f foot=%.3f drift=%.3f pelvis=%.3f frameTravel=%.3f exit=%.1f"),
            T.Counts,T.TopError,T.FootError,T.Slip,T.Gap,T.HipSpeed,T.ExitWalk);
        if(T.Counts<125||T.TopError>.25||T.FootError>.55||T.Slip>.4||T.Gap>1.||
           T.HipSpeed>12.)return Stop(TEXT("contact tolerance"));
        UE_LOG(LogTemp,Display,TEXT("Seat47 PASS benches=8 steps=5 view=1 frames=%d"),F);
        T.Done=true;
        FPlatformMisc::RequestExit(false);
    }
}
