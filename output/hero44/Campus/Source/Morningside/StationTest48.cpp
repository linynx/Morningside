#include "Campus.h"
#include "UnrealClient.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/World.h"
#include "InputKeyEventArgs.h"

struct FRailTest48
{
    int Route=0,Step=0,Start=0,Blocked=0,Air=0,Most=0,Images=0;
    double Metres=0.;
    TArray<FVector> Targets;
    FVector Last=FVector::ZeroVector;
    bool Done=false;
};

void AVisitor::Observe48(float Dt,int32 Frame)
{
    if(Frame<0)return;
    if(!Game->Rail48)
    {
        UE_LOG(LogTemp,Error,TEXT("Station48 assets missing"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    const FVector Origin(0,-14100,-800);
    if(FParse::Param(FCommandLine::Get(),TEXT("Walk48")))
    {
        if(!RailTest48)RailTest48=MakeShared<FRailTest48>();
        auto& T=*RailTest48;
        if(T.Done)return;
        auto* PC=Cast<APlayerController>(GetController());
        auto* Motor=GetCharacterMovement();
        const auto Feet=[&](){return GetActorLocation()-Origin-FVector(0,0,89.);};
        auto Abort=[&](const TCHAR* Reason)
        {
            UE_LOG(LogTemp,Error,TEXT("Station48 FAIL %s route=%d target=%d frame=%d at=%s"),
                   Reason,T.Route,T.Step,Frame,*Feet().ToCompactString());
            T.Done=true;FPlatformMisc::RequestExit(false);
        };
        if(!PC||!GetActorEnableCollision()||!HeroBody42||bDrone||bDriving)return Abort(TEXT("pawn"));
        if(Frame<3)
        {
            if(Frame==0||Frame==1)PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),
                EKeys::L,Frame==0?IE_Pressed:IE_Released,Frame==0?1.f:0.f,false,FPlatformTime::Cycles64()));
            ReadControls(PC,Dt);
            return;
        }
        if(T.Targets.IsEmpty())
        {
            Motor->StopMovementImmediately();
            T.Step=0;
            T.Start=Frame;
            T.Blocked=0;
            if(T.Route<4)
            {
                const double EY[]={1760,1752,-1655,-1659};
                const double X[]={1785,3665,1778,3665};
                const double Z[]={784,797,757,795};
                const int J=T.Route;
                const double Dir=J%2?-1.:1.,S=J<2?1.:-1.;
                const double Stair=Dir>0?1700.:3900.;
                if(J==0)
                {
                    if(FVector::Dist2D(GetActorLocation(),Game->Places[Game->Metro48].Feet)>20.)
                        return Abort(TEXT("keyboard L"));
                }
                else SetActorLocation(Origin+FVector(X[J]-Dir*238.,EY[J],Z[J]+96.),false,nullptr,ETeleportType::TeleportPhysics);
                T.Targets={{X[J]-Dir*76.,EY[J],Z[J]},{2740,EY[J],440},{2740,836*S,440},
                    {Stair-175.*Dir,836*S,0},{2740,836*S,440},{2740,EY[J],440},{X[J]-Dir*110.,EY[J],Z[J]}};
            }
            else if(T.Route==4)
            {
                SetActorLocation(Origin+FVector(-5200,787,91),false,nullptr,ETeleportType::TeleportPhysics);
                T.Targets={{-5200,1280,0},{-5960,1280,277},{-5960,1748,277},{-5140,1748,599}};
            }
            else if(T.Route==5)
                T.Targets={{-5960,1748,277},{-5960,1280,277},{-5200,1280,0},{-5200,820,0}};
            else if(T.Route==6)
            {
                SetActorLocation(Origin+FVector(760,759,91),false,nullptr,ETeleportType::TeleportPhysics);
                T.Targets={{760,341,0}};
            }
            else
            {
                UE_LOG(LogTemp,Display,TEXT("Station48 PASS 4 street/platform round trips, 115 exit, reverse and edge blocked, %.1fm, longest air=%d, frames=%d"),T.Metres,T.Most,Frame);
                T.Done=true;FPlatformMisc::RequestExit(false);return;
            }
            T.Last=Feet();
            return;
        }
        const FVector P=Feet(),Q=T.Targets[T.Step];
        if(T.Route==0||T.Route==4)
        {
            auto Take=[&](const TCHAR* Name)
            {
                FScreenshotRequest::RequestScreenshot(Survey48/(FString(Name)+TEXT(".png")),false,false);
                ++T.Images;
            };
            if(T.Images==0&&Frame==11)Take(TEXT("entrance"));
            if(T.Images==1&&T.Step==1&&P.X>2130.)Take(TEXT("descent"));
            if(T.Images==2&&T.Step==2&&P.Y<1540.)Take(TEXT("entry"));
            if(T.Images==3&&T.Step==3&&P.X<2080.)Take(TEXT("flight"));
            if(T.Images==4&&T.Step==3&&P.X<1580.)Take(TEXT("arrival"));
            if(T.Images==5&&T.Step==4&&P.X>2060.)Take(TEXT("climb"));
            if(T.Images==6&&T.Route==4&&T.Step==3&&P.X>-5610.)Take(TEXT("out"));
        }
        const double Distance=FVector::Dist2D(P,Q),Move=FVector::Dist2D(P,T.Last);
        const bool Reverse=T.Route==5&&T.Step==3,Edge=T.Route==6;
        if(Move>28.||FMath::Abs(P.Z-T.Last.Z)>48.)return Abort(TEXT("discontinuity"));
        T.Metres+=Move*.01;
        T.Last=P;
        T.Air=Motor->IsMovingOnGround()?0:T.Air+1;
        T.Most=FMath::Max(T.Most,T.Air);
        T.Blocked=Move<.2?T.Blocked+1:0;
        if(Frame-T.Start>600||P.Z<-42.||T.Air>14)return Abort(TEXT("floor or timeout"));
        if((Reverse||Edge)&&T.Blocked>19)
        {
            // East rim 506, 16 cm strip kept clear, 31 cm capsule radius.
            if((Reverse&&FMath::Abs(P.Y-(1070.+4.+31.))>3.)||
               (Edge&&FMath::Abs(P.Y-(506.+16.+31.))>3.))return Abort(TEXT("barrier"));
        }
        else if(Distance<13.)
        {
            if(Reverse||Edge)return Abort(TEXT("passed closed boundary"));
            if(FMath::Abs(P.Z-Q.Z)>36.)return Abort(TEXT("level"));
        }
        else
        {
            if(T.Blocked>45)return Abort(TEXT("obstruction"));
            const FVector D=(Q-P).GetSafeNormal2D();
            PC->SetControlRotation(FRotator(Q.Z<P.Z-60.?-21.:-7.,D.Rotation().Yaw,0));
            if(T.Route==0||T.Route==4)PaceSteps45(true);
            else Motor->MaxWalkSpeed=368.;
            Motor->MaxWalkSpeed=FMath::Min(double(Motor->MaxWalkSpeed),FMath::Max(Distance*6.,86.));
            Motor->MaxAcceleration=3950;
            AddMovementInput(D,1.f);
            return;
        }
        UE_LOG(LogTemp,Display,TEXT("Station48 walk %d / %d frame %d %s"),T.Route,T.Step,Frame,*P.ToCompactString());
        Motor->StopMovementImmediately();
        T.Start=Frame;T.Blocked=0;
        if(++T.Step==T.Targets.Num()){++T.Route;T.Targets.Reset();}
        return;
    }
    struct FPoint {const TCHAR* Name;FVector At,Look;float Lens;};
    static const FPoint Survey[]={
        {TEXT("columbia"),{1140,1856,949},{2020,1736,879},68},
        {TEXT("steps"),{1640,1761,943},{2380,1755,493},77},
        {TEXT("lower"),{2328,1751,615},{2720,1570,549},80},
        {TEXT("rotors"),{2479,1560,600},{3258,1340,584},78},
        {TEXT("mezzanine"),{2695,1660,597},{2788,460,579},83},
        {TEXT("wayfinding"),{2740,58,597},{2810,1115,561},84},
        {TEXT("cab"),{7660,557,147},{7280,376,121},74},
        {TEXT("stairs"),{2685,836,604},{1920,836,260},84},
        {TEXT("uptown"),{1360,722,163},{-1310,599,144},78},
        {TEXT("wall"),{1070,668,151},{380,1015,173},77},
        {TEXT("tablet"),{6770,620,160},{6770,1025,222},75},
        {TEXT("local"),{7560,741,154},{5550,653,165},79},
        {TEXT("tracks"),{470,594,160},{-135,-845,147},77},
        {TEXT("downtown"),{4360,-716,154},{5850,-567,140},71},
        {TEXT("express"),{7450,-759,157},{5590,-302,134},75},
        {TEXT("south"),{-3120,735,153},{-5350,723,126},77},
        {TEXT("exit"),{-5042,677,151},{-5198,1083,120},76},
        {TEXT("barnard"),{4355,-1800,983},{3390,-1620,901},68},
        {TEXT("115"),{-4770,1842,763},{-5550,1720,673},71},
        {TEXT("night"),{1220,1908,947},{2090,1711,863},62}
    };
    const int Period=25,Index=Frame/Period;
    if(Index>=int(UE_ARRAY_COUNT(Survey)))
    {
        UE_LOG(LogTemp,Display,TEXT("Survey48 completed %d views"),Index);
        FPlatformMisc::RequestExit(false);
        return;
    }
    const auto& V=Survey[Index];
    if(Frame%Period==0)
    {
        CineEye38=Origin+V.At;
        CineLook38=(V.Look-V.At).Rotation();
        CineLens38=V.Lens;
        Game->Hour39=Index==int(UE_ARRAY_COUNT(Survey))-1?21.:14.67;
    }
    if(Frame%Period==Period-3)
        FScreenshotRequest::RequestScreenshot(Survey48/(FString(V.Name)+TEXT(".png")),false,false);
}
