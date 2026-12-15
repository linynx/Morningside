#include "Campus.h"
#include "Line49.h"
#include "UnrealClient.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Components/SkeletalMeshComponent.h"

struct FTripTest49
{
    FVector Previous50=FVector::ZeroVector;
    TArray<FVector> Route;
    int Stage=0,Step=0,Since=0,MotorFrames=0,Air=0,Wait=0;
    double Peak=0.,Worst=0.,LastX=0.,LastSpeed=0.;
    bool Done=false,SawHold=false,SawMotion=false,Closed=false,HeldAtEnd=false;
};

// At most one initial relocation in the optional platform-only test. By
// default start at the real street spawn. Board, walk, ride and get out via
// the same collision and movement components used by a player.
void AVisitor::Prove49(float Dt,int32 F)
{
    using namespace Line49;
    if(F<0)return;
    if(!Trial49)Trial49=MakeShared<FTripTest49>();
    auto& T=*Trial49;
    if(T.Done)return;
    const auto& R=Game->Rider49;
    const bool North=FParse::Param(FCommandLine::Get(),TEXT("North49"));
    const bool Short=FParse::Param(FCommandLine::Get(),TEXT("Below49"));
    const bool Delay=FParse::Param(FCommandLine::Get(),TEXT("Hold49"));
    const bool Head=FParse::Param(FCommandLine::Get(),TEXT("Views49"));
    const double S=North?1.:-1.,From=North?Cathedral:Columbia,To=North?Columbia:Cathedral;
    const FVector A=Section(From),End=Section(To),P=GetActorLocation()-Line49::World()-FVector(0,0,89.);
    const double X=North?780.:3900.;
    auto* PC=Cast<APlayerController>(GetController());
    auto* M=GetCharacterMovement();
    auto Capture=[&](const TCHAR* File){FScreenshotRequest::RequestScreenshot(RidePath49/(FString(File)+TEXT(".png")),false,false);};
    auto Finish=[&](const TCHAR* Reason){
        UE_LOG(LogTemp,Error,TEXT("Ride49 FAIL %s stage=%d.%d frame=%d P=%s local=%.1f,%.1f v=%.1f leaf=%.3f in=%d level=%d"),
            Reason,T.Stage,T.Step,F,*P.ToCompactString(),R.LocalX,R.LocalY,R.Speed,R.Leaf,int(R.Inside),R.Stop);
        T.Done=true;FPlatformMisc::RequestExit(false);
    };
    if(!Game->Rail48||!HeroBody42||!PC)return Finish(TEXT("world"));
    #include "Run53.inl"
    #include "Drive50.inl"
    if(!GetActorEnableCollision()&&!FParse::Param(FCommandLine::Get(),TEXT("Car52")))return Finish(TEXT("collision"));
    #include "View50.inl"
    #include "View51.inl"
    #include "View52.inl"
    if(Head)
    {
        struct FShot{const TCHAR* Name;FVector At,Look;float Lens;};
        const auto C=Section(Cathedral),U=Section(Columbia);
        const FShot Survey[]={
            {TEXT("cathedral"),C+FVector(2070,1900,748),C+FVector(1050,1725,675),68},
            {TEXT("nw"),C+FVector(1800,-1775,747),C+FVector(950,-1640,672),69},
            {TEXT("se"),C+FVector(-3250,1870,707),C+FVector(-2360,1750,627),71},
            {TEXT("arch"),C+FVector(96,1593,155),C+FVector(67,651,130),83},
            {TEXT("110"),C+FVector(5768,680,153),C+FVector(2700,601,134),79},
            {TEXT("tile"),C+FVector(6681,650,152),C+FVector(6681,1025,190),74},
            {TEXT("110south"),C+FVector(-3730,-760,155),C+FVector(-6490,-640,148),73},
            {TEXT("hall"),C+FVector(-1171,654,154),C+FVector(-1463,1340,138),79},
            {TEXT("late"),U+FVector(2705,-779,158),U+FVector(1550,-373,141),74},
            {TEXT("arrival"),U+FVector(7790,557,148),U+FVector(6910,344,131),74},
            {TEXT("twoway"),U+FVector(4790,-684,153),U+FVector(3360,-430,142),79},
            {TEXT("window"),U+FVector(4170,-551,151),U+FVector(4095,-350,123),78},
            {TEXT("pair"),U+FVector(3900,-832,143),U+FVector(3900,-320,115),73},
            {TEXT("aisle"),U+FVector(3350,-371,153),U+FVector(4410,-365,125),87},
            {TEXT("seats"),U+FVector(4060,-411,131),U+FVector(3755,-297,91),88},
            {TEXT("door"),U+FVector(3893,-321,152),U+FVector(3903,-923,101),82},
            {TEXT("lining"),U+FVector(4190,-350,145),U+FVector(3863,-477,155),84},
            {TEXT("local"),U+FVector(140,722,161),U+FVector(-2330,599,140),77},
            {TEXT("both"),U+FVector(-4424,822,145),U+FVector(-5100,401,130),76},
        };
        const int K=F/35;
        if(K>=int(UE_ARRAY_COUNT(Survey)))
        {
            UE_LOG(LogTemp,Display,TEXT("Ride49 photographed %d"),K);
            T.Done=true;FPlatformMisc::RequestExit(false);return;
        }
        auto& Shot=Survey[K];
        CineEye38=Line49::World()+Shot.At;
        CineLook38=(Shot.Look-Shot.At).Rotation();
        CineLens38=Shot.Lens;
        if(F%35==32)Capture(Shot.Name);
        return;
    }
    auto Next=[&](){
        UE_LOG(LogTemp,Display,TEXT("Ride49 stage=%d frame=%d P=%s car=%d local=%.2f,%.2f speed=%.1f open=%.2f stop=%d"),
            T.Stage,F,*P.ToCompactString(),R.Car,R.LocalX,R.LocalY,R.Speed,R.Leaf,R.Stop);
        ++T.Stage;T.Since=F;T.Step=0;M->StopMovementImmediately();
    };
    auto Walk=[&](FVector V,double Limit=340.)
    {
        const FVector D=V-P;
        if(D.Size2D()<9.)
        {
            M->StopMovementImmediately();
            return true;
        }
        const auto Aim=D.GetSafeNormal2D();
        PC->SetControlRotation(FRotator(D.Z<-55.?-17.:-5.,Aim.Rotation().Yaw,0));
        PaceSteps45(true);
        M->MaxWalkSpeed=FMath::Min3(double(M->MaxWalkSpeed),Limit,FMath::Max(66.,D.Size2D()*6.));
        M->MaxAcceleration=3400;
        AddMovementInput(Aim,1.);
        return false;
    };
    auto Path=[&](){
        if(T.Route.IsEmpty())return true;
        if(Walk(T.Route[T.Step]))
        {
            if(FMath::Abs(T.Route[T.Step].Z-P.Z)>28.){Finish(TEXT("floor"));return false;}
            ++T.Step;T.Since=F;
            if(T.Step==T.Route.Num()){T.Route.Reset();T.Step=0;return true;}
        }
        return false;
    };
    const int Age=F-T.Since;
    #include "Crossing50.inl"
    #include "Walk51.inl"
    #include "Walk52.inl"
    #include "Rest50.inl"
    if(F>13600||Age>4100||P.Z<-570)return Finish(TEXT("bounds"));
    switch(T.Stage)
    {
    case 0:
        if(Short)
        {
            SetActorLocation(Line49::World()+A+FVector(X,S*754.,93.),false,nullptr,ETeleportType::TeleportPhysics);
        }
        else if(North&&FParse::Param(FCommandLine::Get(),TEXT("SouthEast49")))
            T.Route={A+FVector(-2750,1759,543),A+FVector(-1463,1759,0),A+FVector(-1463,790,0),A+FVector(X,790,0)};
        else if(North)
            T.Route={A+FVector(1470,1758,580),A+FVector(93,1758,0),A+FVector(93,790,0),A+FVector(X,790,0)};
        else T.Route={{1640,1760,784},{2740,1760,440},{2740,-836,440},{1530,-836,0},{1068,-781,0}};
        Next();break;
    case 1:
        if(Age==80)Capture(TEXT("stairs"));
        if(Age>850)return Finish(TEXT("approach"));
        if(Path()&&F>5)Next();
        break;
    case 2:
        PC->SetControlRotation(FRotator(-5.,-90.*S,0));
        if(Age==8)Capture(TEXT("waiting"));
        if(R.CanWait&&T.Wait++==0)
        {
            PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::E,IE_Pressed,1.f,false,FPlatformTime::Cycles64()));
        }
        if(T.Wait)ReadControls(PC,Dt);
        if(R.Through&&!R.Terminal&&R.Seconds>4.){Capture(TEXT("opening"));Next();}
        break;
    case 3:
        if(Age>145)return Finish(TEXT("threshold"));
        if(Walk(A+FVector(X,S*484.,0),126.))Next();
        break;
    case 4:
        if(Age==3)Capture(TEXT("threshold"));
        if(R.Holding&&!T.SawHold){T.SawHold=true;Capture(TEXT("held"));}
        if(!Delay||(T.SawHold&&Age>50))
        {
            if(Walk(A+FVector(X,S*365.,0),128.))Next();
        }
        if(Age>900)return Finish(TEXT("hold"));
        break;
    case 5:
        if(!R.Inside||R.Car!=(North?4:7))return Finish(TEXT("not aboard"));
        if(Age==12){bFirstPerson=true;SetView();PC->SetControlRotation(FRotator(-5.,North?0.:180.,0));}
        if(Age==22)Capture(TEXT("inside"));
        if(Age>10&&R.Speed<.1&&R.Leaf<.1&&!T.Closed)
        {Capture(TEXT("closed"));T.Closed=true;}
        if(R.Speed>.5){T.LastX=P.X;Next();}
        break;
    case 6:
    {
        if(!R.Inside)return Finish(TEXT("lost moving base"));
        const double Shift=(P.X-T.LastX)*S;
        T.LastX=P.X;
        T.Peak=FMath::Max(T.Peak,R.Speed);
        T.Worst=FMath::Max(T.Worst,FMath::Abs(Shift-R.Speed*Dt));
        if(!M->IsMovingOnGround())++T.Air;
        if(Age<158&&FMath::Abs(R.LocalX)>76.)return Finish(TEXT("drift"));
        if(Age==90)Capture(TEXT("rolling"));
        if(Age==155)PC->SetControlRotation(FRotator(-7.,90.*S,0));
        if(Age==235)Capture(TEXT("tunnel"));
        // Walk the length of a bay while accelerating, stop at the next doors.
        if(Age>260&&R.LocalX<503.&&!T.SawMotion)
        {
            PC->SetControlRotation(FRotator(-8.,North?0.:180.,0));
            M->MaxWalkSpeed=122.;
            AddMovementInput(FVector(S,0,0),1.);
            ++T.MotorFrames;
        }
        else if(T.MotorFrames&&!T.SawMotion)
        {
            M->StopMovementImmediately();
            T.SawMotion=true;
            PC->SetControlRotation(FRotator(-6.,90.*S,0));
        }
        if(Age==692)Capture(TEXT("crossing"));
        if(Age==1150)Capture(TEXT("braking"));
        if(Age%150==0)UE_LOG(LogTemp,Display,TEXT("Ride49 run f=%d local %.2f,%.2f v=%.1f x=%.2f z=%.1f air=%d"),Age,R.LocalX,R.LocalY,R.Speed,P.X,P.Z,T.Air);
        if(R.Through&&R.Terminal)
        {
            if(!T.SawMotion||T.MotorFrames<65||T.Peak<1480.||T.Air>3||T.Worst>18.||
                FMath::Abs(P.X-(To+X+512.*S))>26.||FMath::Abs(P.Z-End.Z)>10.)return Finish(TEXT("travel"));
            Capture(TEXT("destination"));Next();
        }
        break;
    }
    case 7:
        if(!R.Terminal||!R.Through)return Finish(TEXT("premature departure"));
        if(FParse::Param(FCommandLine::Get(),TEXT("EndHold49"))&&!T.HeldAtEnd)
        {
            if(Age<800)return;
            if(!R.Holding||!R.Inside||R.Speed>.01)return Finish(TEXT("terminal hold"));
            T.HeldAtEnd=true;
            T.Since=F;
            UE_LOG(LogTemp,Display,TEXT("Ride49 destination held %d frames"),Age);
            return;
        }
        if(Age==5){bFirstPerson=false;SetView();}
        if(Age>=12)
        {
            if(T.HeldAtEnd&&Age==73)Capture(TEXT("clear"));
            if(Walk(End+FVector(X+512.*S,780.*S,0),127.))
            {
                Capture(TEXT("exit"));
                if(North)T.Route={{1530,836,0},{2740,836,440},{2740,1760,440},{1570,1760,784}};
                else T.Route={End+FVector(-168,-780,0),End+FVector(-168,-1650,0),End+FVector(1260,-1650,587)};
                Next();
            }
        }
        if(Age>260)return Finish(TEXT("alighting"));
        break;
    case 8:
        if(Age>930)return Finish(TEXT("street"));
        if(Path()){Capture(TEXT("street"));Next();}
        break;
    default:
        if(Age<8)return;
        if(Delay&&!T.SawHold)return Finish(TEXT("door test"));
        T.Done=true;
        UE_LOG(LogTemp,Display,TEXT("Ride49 PASS dir=%d frames=%d peak=%.2f maxError=%.2f air=%d aisleFrames=%d hold=%d street=%d final=%s"),
            int(S),F,T.Peak,T.Worst,T.Air,T.MotorFrames,int(T.SawHold),int(!Short),*P.ToCompactString());
        FPlatformMisc::RequestExit(false);
    }
}
