#include "Campus.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "Camera/CameraComponent.h"

namespace {
double Wrap39(double H){return H-24.*FMath::FloorToDouble(H/24.);}
double Smooth39(double A,double B,double X){
 const double T=FMath::Clamp((X-A)/(B-A),0.,1.);
 return T*T*(3.-2.*T);
}
FLinearColor Color39(const FLinearColor& A,const FLinearColor& B,double T){
 return FMath::Lerp(A,B,float(T));
}
FVector Pt39(double X,double Y,double Z){return FVector(Y,X,Z)*100.;}
void Key39(APlayerController* PC,FKey K,bool Press){
 PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),K,
 Press?IE_Pressed:IE_Released,Press?1.f:0.f,false,FPlatformTime::Cycles64()));
}
}
void ACampusGameMode::Register39(const FVector& At,int32 Kind){
 for(const auto& S:Fittings39)if(FVector::DistSquared(S.At,At)<(Kind==2?185.*185.:231.*231.))return;
 Fittings39.Add({At,Kind});
}
void ACampusGameMode::Init39(){
 FParse::Value(FCommandLine::Get(),TEXT("Hour39="),Hour39);Hour39=Wrap39(Hour39);
 if(!Site||!Hue39)return;
 TArray<int> Counts;Counts.Init(0,4);
 for(auto L:Fittings39)Counts[L.Type]++;
 UE_LOG(LogTemp,Display,TEXT("Dusk39 inventory street=%d globes=%d entrances=%d park=%d paneTriangles=%d cityTriangles=%d mosaicTriangles=%d glass=%d sources=%d"),
    Counts[0],Counts[1],Counts[2],Counts[3],Windows39,City39,Colors39,Glass39.Num(),Bulbs39.Num());
 LastCluster39.Init(FVector(1e9,1e9,1e9),20);
 for(int32 J=0;J<LastCluster39.Num();++J){
    auto* Glow=NewObject<UPointLightComponent>(Site);
    Glow->SetMobility(EComponentMobility::Movable);
    Glow->SetIntensityUnits(ELightUnits::Candelas);
    Glow->SetIntensity(0);
    Glow->SetCastShadows(false);
    Glow->SetSourceRadius(16.f);
    Glow->SetAttenuationRadius(1250.);
    Glow->RegisterComponent();Pool39.Add(Glow);
 }
 // Unobtrusive architectural uplights. The enclosed volumes stay closed.
 auto Spot=[&](FVector From,FVector Aim,double Radius,double Inner,double Outer,FLinearColor Hue){
    auto* Light=NewObject<USpotLightComponent>(Site);
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(0);
    Light->SetSourceRadius(20.);
    Light->SetCastShadows(false);
    Light->SetLightColor(Hue);
    Light->SetWorldLocationAndRotation(From,(Aim-From).Rotation());
    Light->SetAttenuationRadius(Radius);
    Light->SetInnerConeAngle(Inner);
    Light->SetOuterConeAngle(Outer);
    Light->ContactShadowLength=.015f;
    Light->RegisterComponent();Facade39.Add(Light);
 };
 for(double Side:{-1.,1.}){
    Spot(Pt39(155,-329.1+Side*17.,.53),Pt39(165,-329.1+Side*18.,20.),5000.,12.,37.,{1.,.654,.337});
    Spot(Pt39(268.6+Side*7.1,-279.5,1.7),Pt39(268.6+Side*6.2,-282.,13.),2600.,10.,29.,{1.,.67,.39});
    Spot(Pt39(310.7,-208.8+Side*4.8,-1.17),Pt39(305.,-208.8+Side*4.8,10.),2230.,10.,28.,{1.,.62,.35});
    Spot(Pt39(152.,-329.1+Side*3.78,-.72),Pt39(166.,-329.1+Side*4.,17.),3450.,14.,28.,{1.,.67,.39});
 }
 if(!FParse::Param(FCommandLine::Get(),TEXT("Classic46")))
 {
    // Model the luminous areas in the references. Position, output and
    // shutdown schedule are game parameters rather than fixture records.
    auto Court=[&](FVector At,FVector Aim,double Range,double Inner,double Outer,
                   float Candela,FLinearColor Hue)
    {
        Spot(At,Aim,Range,Inner,Outer,Hue);
        auto* Lamp=Facade39.Pop();
        Lamp->SetSourceRadius(32.f);
        Lamp->SetSpecularScale(.36f);
        Lamp->SetMaxDrawDistance(24500.f);
        Lamp->SetMaxDistanceFadeRange(4000.f);
        Court46.Add(Lamp);
        Candelas46.Add(Candela);
    };
    for(int I=-4;I<=4;I+=2)
        Court(Pt39(I*3.02,72.98,9.33),Pt39(I*3.02,76.31,16.92),1780.,24.,48.,245.f,{1.,.59,.283});
    for(double S:{-1.,1.})
    {
        Court(Pt39(S*9.5,59.13,10.74),Pt39(S*9.2,72.06,16.17),3020.,19.,49.,389.f,{1.,.748,.48});
        Court(Pt39(S*14.,60.,12.56),Pt39(S*5.5,51.,5.25),2730.,26.,71.,371.f,{1.,.633,.363});
        Court(Pt39(S*21.77,37.28,9.15),Pt39(S*9.2,41.82,3.5),3160.,24.,64.,469.f,{1.,.656,.321});
        Court(Pt39(S*18.3,34.74,8.89),Pt39(S*22.9,30.8,3.64),1570.,23.,64.,141.f,{1.,.741,.49});
        Court(Pt39(S*10.8,27.6,9.2),Pt39(S*5.2,44.5,3.75),3450.,23.,58.,366.f,{1.,.723,.426});
    }
    Court(Pt39(0,55.17,12.13),Pt39(0,71.16,22.81),3550.,20.,47.,428.f,{1.,.758,.54});
    Court(Pt39(-2.97,36.26,6.87),Pt39(0,46.68,8.12),1910.,12.,34.,117.f,{1.,.745,.5});
    UE_LOG(LogTemp,Display,TEXT("Plaza46 clocked lights=%d"),Court46.Num());
 }
 Sun39->ContactShadowLength=.045f;
 Sun39->ContactShadowCastingIntensity=.74f;
 Light39(FVector(-26000,25000,0),true);
}
void ACampusGameMode::Light39(const FVector& Spot,bool Jump){
 if(!Site||!Hue39)return;
 // Idealized autumn equinox, local solar noon 12:48 EDT.
 // The world +X axis points uptown, about 29 degrees east of true north.
 const double Angle=(Hour39-12.8)*UE_DOUBLE_PI/12., Phi=FMath::DegreesToRadians(40.8075);
 const FVector Sun=FRotator(0.,-28.91,0.).RotateVector(
   FVector(-FMath::Sin(Phi)*FMath::Cos(Angle),-FMath::Sin(Angle),FMath::Cos(Phi)*FMath::Cos(Angle)));
 const double H=Sun.Z;
 const double Lit=1.-Smooth39(-.039,.086,H);
 const double Day=Smooth39(-.165,.28,H);
 const double Night=1.-Smooth39(-.221,-.069,H);
 const double Evening=FMath::Exp(-FMath::Square((H-.009)/.136));
 const double Shift=1.-Smooth39(2.0,5.3,FMath::Abs(Wrap39(Hour39-2.+12.)-12.));
 Lit39=Lit;Night39=Night;
 const double Radiance=.038+.94*Day+.138*Evening;
 if(!Capture39)Capture39=Radiance;
 if(Jump||Hour39!=Prior39){
   const bool Moon=H<-.032;
   const double Strength=Moon?.405*Smooth39(-.032,-.22,H):(2.47+7.37*FMath::Sqrt(FMath::Max(0.,H)))*Smooth39(-.032,.086,H);
   Sun39->SetWorldRotation((Moon?Sun:-Sun).Rotation());
   Sun39->SetIntensity(Strength);
   Sun39->SetLightColor(Moon?FLinearColor(.46,.65,1.):Color39({1.,.256,.066},{1.,.917,.788},Smooth39(-.003,.53,H)));
   Sun39->SetLightSourceAngle(Moon?2.2f:.87f);
   Hue39->SetVectorParameterValue(TEXT("SunAxis"),FLinearColor(Sun.X,Sun.Y,Sun.Z,1.));
   const auto Cool=Color39({.445,.626,1.},{.947,.975,1.},Smooth39(-.18,.34,H));
   Sky39->SetLightColor(Cool);
   Sky39->SetIntensity(.203+1.32*Day+.4*Evening);
   const auto Air=Color39({.043,.067,.118},{.66,.708,.823},Day);
   Air39->SetFogInscatteringColor(Color39(Air,{.69,.317,.237},Evening*.61));
   Air39->SetDirectionalInscatteringColor(Color39({.028,.043,.082},{.78,.641,.477},Day)+FLinearColor(.44,.165,.054)*Evening);
   Air39->SetFogDensity(.036f+.014f*Night+.014f*Evening);
   auto& G=FilmGrade39->Settings;
   G.bOverride_BloomIntensity=true;
   G.BloomIntensity=.43f+.35f*Lit;
   G.BloomThreshold=1.72f-Lit*.94f;
   static const bool Studio46=!FParse::Param(FCommandLine::Get(),TEXT("Classic46"));
   G.AutoExposureBias=-.035f+.23f*Night-(Studio46?.275f*Day-.39f*Night:0.);
   if(Studio46)
   {
       Air39->SetFogDensity(.036f-.013f*Day+.014f*Night+.014f*Evening);
       Sky39->SetIntensity(.203+1.32*Day+.4*Evening+.164*Night);
       G.ColorSaturation=FVector4(.96,.94,.95,.92+.067*Day);
   }
   G.ColorContrast=FVector4(1.,1.,1.,1.035-.028*Lit);
   for(auto* V:Bulbs39)V->SetScalarParameterValue(TEXT("Emission"),.19+7.31*Lit);
   for(int32 I=0;I<Glass39.Num();I++){
     auto* V=Glass39[I];
     V->SetScalarParameterValue(TEXT("Night"),Lit);
     V->SetScalarParameterValue(TEXT("Rest"),Shift);
     V->SetScalarParameterValue(TEXT("Reflectance"),Strength39[I]*FMath::Clamp(Radiance/Capture39,.029,2.2));
   }
   const double Luminance[]={975.,226.,156.,364.};
   for(int32 I=0;I<Facade39.Num();I++) Facade39[I]->SetIntensity(Luminance[I%4]*Lit*(1.-.87*Shift));
   for(int32 I=0;I<Court46.Num();I++)
       Court46[I]->SetIntensity(Candelas46[I]*Lit*(1.-.64*Shift));
   Prior39=Hour39;
   const FLinearColor Water=Color39({.099,.135,.165},{1.,1.,1.},Smooth39(-.24,.05,H));
   for(auto* M:Flow39)M->SetVectorParameterValue(TEXT("Exposure39"),Water);
   if(WaterMID38)WaterMID38->SetScalarParameterValue(TEXT("Room39"),FMath::Clamp(Radiance/Capture39,.027,2.2));

 }
 if(!Jump&&Lit<.0001&&!Count39)return;
 struct FPick39 { int32 J;double D;};
 TArray<FPick39,TInlineAllocator<64>> Close;
 for(int32 J=0;J<Fittings39.Num();J++){
   const double D=FVector::DistSquared(Fittings39[J].At,Spot);
   if(D<6400.*6400.)Close.Add({J,FMath::Sqrt(D)});
 }
 Close.Sort([](const FPick39& A,const FPick39& B){return A.D<B.D;});
 const double Edge=Close.Num()>Pool39.Num()?Close[Pool39.Num()].D:6400.;
 Count39=0;
 for(int32 I=0;I<Pool39.Num();I++){
   auto* Glow=Pool39[I];
   if(I>=Close.Num()||Lit<.0001){Glow->SetIntensity(0);continue;}
   const auto& F=Fittings39[Close[I].J];
   constexpr double Power[]={124.,32.,14.5,44.};
   constexpr double Range[]={1760.,1140.,892.,1310.};
   if(F.At!=LastCluster39[I]){
     Glow->SetWorldLocation(F.At-FVector(0,0,F.Type==2?21.:13.));
     Glow->SetAttenuationRadius(Range[F.Type]);
     Glow->SetLightColor(F.Type==0?FLinearColor(.90,.934,1.):F.Type==3?FLinearColor(1.,.611,.269):FLinearColor(1.,.55,.219));
     LastCluster39[I]=F.At;
   }
   Glow->SetIntensity(Power[F.Type]*Lit*Smooth39(Edge,.63*Edge,Close[I].D));
   Count39++;
 }
}
void AVisitor::Time39(float Dt){
 auto* PC=Cast<APlayerController>(GetController());if(!PC)return;
 const auto Press=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
 const auto Down=[PC](FKey K){return PC->IsInputKeyDown(K);};
 double H=Game->Hour39;
 const int Axis=int32(Down(EKeys::Period))-int32(Down(EKeys::Comma));
 const int Seek=int32(Press(EKeys::RightBracket))-int32(Press(EKeys::LeftBracket));
 if(Press(EKeys::Slash)){Run39=!Run39;Track39=false;}
 if(Axis){
   Run39=false;Track39=false;Scrub39+=Dt;
   H+=Axis*Dt*(.29+2.11*Smooth39(.35,1.7,Scrub39));
 }else Scrub39=0.;
 if(Seek){
    const double Presets[]={6.71,7.31,12.8,17.26,18.51,18.975,19.46,21.15,.4,4.95};
    double Best=24.;
    for(double P:Presets){
      const double Gap=Wrap39((P-H)*Seek);
      if(Gap>.033&&Gap<Best)Best=Gap;
    }
    Run39=false;Track39=true;Target39=H+Seek*Best;Start39=H;Shift39=0.;
 }
 if(Track39){
    Shift39=FMath::Min(1.,Shift39+Dt/1.45);
    H=FMath::Lerp(Start39,Target39,Smooth39(0.,1.,Shift39));
    if(Shift39==1.)Track39=false;
 }else if(Run39)H+=Dt/60.;
 Game->Hour39=Wrap39(H);
}

void AVisitor::Lights39(){
  if(Beams39.Num()!=Head39.Num()*2)return;
  for(int32 J=0;J<Head39.Num();J++){
    const bool Live=J==Target37-FirstCar36&&Mode37>0&&Mode37<6;
    const double On=Live?Game->Lit39:0.;
    const double Unlock=Mode37==1?.36:1.;
    for(int Side=0;Side<2;Side++)Beams39[J*2+Side]->SetIntensity(On*Unlock*264.);
    Head39[J]->SetScalarParameterValue(TEXT("Emission"),.028+On*19.*Unlock);
    if(!Live)Lamps37[J]->SetScalarParameterValue(TEXT("Emission"),.04);
  }
}

void AVisitor::Profile39(int32 F,APlayerController* PC){
 if(F<0||!PC)return;
 const int32 Id=F/228,T=F%228;
 if(Id>=3){FPlatformMisc::RequestExit(false);return;}
 const int Stops[]={16,11,18};const double Times[]={18.91,19.58,16.56};
 if(T==0){Visit38(Stops[Id]);Run39=true;Game->Hour39=Times[Id];Perf39.Reset();}
 if(T>=48){
    const double Now=FPlatformTime::Seconds();
    if(T>48)Perf39.Add((Now-Mark39)*1000.);
    Mark39=Now;
 }
 if(T==227){
   Perf39.Sort();double Sum=0.;for(double V:Perf39)Sum+=V;
   UE_LOG(LogTemp,Display,TEXT("Dusk39 profile id=%d n=%d meanfps=%.3f medianms=%.3f p95ms=%.3f maxms=%.3f"),Stops[Id],Perf39.Num(),1000.*Perf39.Num()/Sum,Perf39[Perf39.Num()/2],Perf39[Perf39.Num()*95/100],Perf39.Last());
 }
}
void AVisitor::CheckClock39(int32 F,APlayerController* PC){
 if(!PC)return;
 auto Verify=[&](bool Value,const TCHAR* Name){
   if(!Value)TestPass39=false;
   UE_LOG(LogTemp,Display,TEXT("Dusk39 test %d %s pass=%d hour=%.4f glow=%.4f driving=%d"),F,Name,int32(Value),Game->Hour39,Game->Lit39,Mode37);
 };
 auto Tap=[&](int Start,FKey Key,int Len=2){
    if(F==Start)Key39(PC,Key,true);
    if(F==Start+Len)Key39(PC,Key,false);
 };
 if(F==-9){Game->Hour39=18.41;Run39=false;Start37(6);}
 if(F==0){Mark39=Game->Hour39;Verify(Game->Fittings39.Num()>=400&&Game->Windows39>3800&&Game->Colors39>8000&&Head39.Num()==(Game->Hospital52!=INDEX_NONE?19:18)&&Beams39.Num()==2*Head39.Num(),TEXT("loaded"));}
 Tap(2,EKeys::Slash);Tap(38,EKeys::Slash);
 if(F==41){Verify(!Run39&&Game->Hour39-Mark39>.015,TEXT("elapsed"));Mark39=Game->Hour39;}
 if(F==53)Verify(FMath::Abs(Game->Hour39-Mark39)<1.e-8,TEXT("steady"));
 Tap(54,EKeys::Period,49);
 if(F==106){Verify(Game->Hour39-Mark39>.75&&Game->Lit39>.9,TEXT("fast"));Mark39=Game->Hour39;}
 Tap(108,EKeys::Comma,12);
 if(F==123){Verify(Game->Hour39<Mark39,TEXT("rewind"));Game->Hour39=23.82;}
 Tap(128,EKeys::RightBracket);
 if(F==175)Verify(!Track39&&FMath::Abs(Game->Hour39-.4)<.01,TEXT("midnight"));
 Tap(181,EKeys::LeftBracket);
 if(F==230)Verify(!Track39&&FMath::Abs(Game->Hour39-21.15)<.01,TEXT("cycle"));
 Tap(235,EKeys::T);
 if(!ProofStage37&&Mode37==3){ProofStage37=1;ProofStart37=F;}
 if(ProofStage37==1){
    const int D=F-ProofStart37;
    if(D==6)Verify(bDriving&&Beams39[12]->Intensity>260&&Beams39[13]->Intensity>260,TEXT("headlights"));
    Tap(ProofStart37+8,EKeys::Slash);
    Tap(ProofStart37+30,EKeys::W,25);
    Tap(ProofStart37+30,EKeys::A,11);
    Tap(ProofStart37+57,EKeys::D,7);
    Tap(ProofStart37+57,EKeys::SpaceBar,16);
    if(D==75)Verify(Run39&&Game->Hour39>21.168,TEXT("moving"));
    Tap(ProofStart37+92,EKeys::T);
    if(D==94)ProofStage37=2;
 }
 ReadControls(PC,1.f/30.f);
 if((ProofStage37==2&&Mode37==0&&Exits37)||F>982){
    Verify(Entries37==1&&Exits37==1&&Beams39[12]->Intensity<.01&&!bDriving&&GetActorEnableCollision(),TEXT("restored"));
    UE_LOG(LogTemp,Display,TEXT("Dusk39 clock complete pass=%d"),int32(TestPass39));
    FPlatformMisc::RequestExit(false);
 }
}

void AVisitor::Plate39(int32 F,APlayerController* PC){
 if(F<0||!PC)return;
 if(FParse::Param(FCommandLine::Get(),TEXT("Compare39"))){
   const int Len=16,Index=F/Len;
   if(Index>=10){FPlatformMisc::RequestExit(false);return;}
   if(F%Len==0){
     Visit38(Index<5?17:15);
     Game->Hour39=Index==4||Index==9?19.32:10.67;
     auto Frame=[&](FVector Eye,FVector Aim,double Lens){
       CineEye38=Eye;CineLook38=(Aim-Eye).Rotation();CineLens38=Lens;
     };
     switch(Index){
       case 0:Frame(Pt39(395.,-309.,12.),Pt39(316.,-328.,21.),61.);break;
       case 1:Frame(Pt39(371.,-330.,3.1),Pt39(341.4,-329.,10.),68.);break;
       case 2:Frame(Pt39(351.,-318.,30.),Pt39(326.,-326.,27.),49.);break;
       case 3:Frame(Pt39(355.,-377.,44.),Pt39(311.,-328.,23.),81.);break;
       case 4:Frame(Pt39(372.,-309.,30.),Pt39(311.,-329.,20.),70.);break;
       case 5:Frame(Pt39(315.1,-208.56,-1.755),Pt39(305.,-208.7,-.086),85.);break;
       case 6:Frame(Pt39(312.,-208.83,-1.635),Pt39(307.83,-205.7,-.46),79.);break;
       case 7:Frame(Pt39(327.63,-228.376,1.241),Pt39(310.408,-228.366,5.8),36.);break;
       case 8:Frame(Pt39(319.26,-214.19,-2.61),Pt39(311.53,-212.91,-2.314),78.);break;
       case 9:Frame(Pt39(315.1,-209.724,-1.755),Pt39(305.,-208.7,-.086),81.);break;
     }
   }
   if(F%Len==Len-2){
      FScreenshotRequest::RequestScreenshot(Album39/FString::Printf(TEXT("%02d.png"),Index),false,false);
      UE_LOG(LogTemp,Display,TEXT("Close39 frame=%d hour=%.2f"),Index,Game->Hour39);
   }
   return;
 }

 static const int Stops[]={16,15,17,11,18,7,14,12,16,17,16,15,17,15};
 static const double Hours[]={13.1,17.25,18.76,19.33,21.31};
 const int Cycle=Fast39?9:12,Hr=Fast39?2:5;
 const int Frame=F/Cycle, Shot=Frame/Hr+(Fast39?5:0), Day=Frame%Hr;
 if(Shot>=UE_ARRAY_COUNT(Stops)){FPlatformMisc::RequestExit(false);return;}
 if(F%Cycle==0){
   CineLens38=0.;
   Visit38(Stops[Shot]);
   Game->Hour39=Hours[Fast39?(Day?4:2):Day];
   auto Look=[&](FVector Origin,FVector Aim,double Lens){
      CineEye38=Origin;CineLook38=(Aim-Origin).Rotation();CineLens38=Lens;
   };
   if(Shot==8)Look(Pt39(233.,-249.,1.1),Pt39(211.,-263.,16.5),78.);
   if(Shot==9)Look(Pt39(115.3,-324.4,13.6),Pt39(166.,-329.,25.),91.);
   if(Shot==10)Look(Pt39(246.,-246.,14.),Pt39(209.,-263.,14.),73.);
   if(Shot==11)Look(Pt39(333.,-224.,24.),Pt39(296.,-210.,20.5),65.);
   if(Shot==12)Look(Pt39(267.,-257.,1.94),Pt39(268.59,-283.,11.83),69.);
   if(Shot==13)Look(Pt39(402.,-202.,77.),Pt39(259.,-281.,19.),72.);
 }
 if(F%Cycle==Cycle-2){
   auto Name=FString::Printf(TEXT("%02d-%d.png"),Shot,Day);
   FScreenshotRequest::RequestScreenshot(Album39/Name,false,false);
   UE_LOG(LogTemp,Display,TEXT("Dusk39 photo %s stop=%d hour=%.3f lamps=%d intensity=%.3f"),*Name,Stops[Shot],Game->Hour39,Game->Count39,Game->Lit39);
 }
}


void AVisitor::Film39(float Dt,int32 F,APlayerController* PC){
 const bool Study=FParse::Param(FCommandLine::Get(),TEXT("Study38"));
 if(F>=900){
    if(!Study)Save37();
    UE_LOG(LogTemp,Display,TEXT("Dusk39 film complete frames=%d entered=%d mode=%d"),F,Entries37,Mode37);
    FPlatformMisc::RequestExit(false);return;
 }
 Run39=false;
 auto Look=[&](FVector Origin,FVector Aim,double Lens){
    CineEye38=Origin;CineLook38=(Aim-Origin).Rotation();CineLens38=Lens;
 };
 auto Ease=[&](double A,double B){return Smooth39(A,B,F);};
 if(F<95){
    const double t=FMath::Max(0.,F/94.);
    Game->Hour39=15.55+2.42*Ease(0,95);
    Look(Pt39(118.4+8.*t,-323.-4.8*t,13.6+6.48*t),Pt39(165.,-329.,25.5+1.7*t),84.-12.*t);
 }else if(F<205){
    const double t=(F-95.)/109.;
    Game->Hour39=17.97+.681*Ease(95,205);
    Look(Pt39(402.-15.*t,-201.-16.*t,75.+2.3*t),Pt39(259.,-281.+3.*t,47.-4.8*t),74.-4.*t);
 }else if(F<303){
    if(F==205)Visit38(11);
    const double t=(F-205.)/97.;
    Game->Hour39=18.651+.171*Ease(205,303);
    Look(Pt39(461.49-3.67*t,-198.38+1.94*t,-29.27+.57*t),Pt39(423.76,-200.13,-25.31-.58*t),56.+4.*t);
 }else if(F<386){
    if(F==303)Visit38(15);
    const double t=(F-303.)/82.;
    Game->Hour39=18.822+.138*Ease(303,386);
    Look(Pt39(317.82-2.08*t,-209.65+1.43*t,-2.21+.58*t),Pt39(305.,-208.81,1.45+.46*t),76.-3.*t);
 }else if(F<475){
    if(F==386)Visit38(16);
    const double t=(F-386.)/88.;
    Game->Hour39=18.96+.343*Ease(386,475);
    Look(Pt39(233.24+4.81*t,-249.26+1.85*t,.91+.77*t),Pt39(212.,-263.,16.5-3.97*t),79.-4.42*t);
 }else if(F<548){
    const double t=(F-475.)/72.;
    Game->Hour39=19.303+.237*Ease(475,548);
    Look(Pt39(247.5+1.66*t,-254.07-1.5*t,.023),Pt39(248.78,-263.,1.07-.46*t),73.-9.*t);
    if(F==527)Start37(6);
 }else{
    CineLens38=0.;Game->Hour39=19.54+.5*Ease(548.,899.);
    if(F==548)Key39(PC,EKeys::T,true);
    if(F==550)Key39(PC,EKeys::T,false);
    if(ProofStage37==0&&Mode37==3){ProofStage37=1;ProofStart37=F;}
    if(ProofStage37){
      const int J=F-ProofStart37;
      if(J==14)Key39(PC,EKeys::V,true);
      if(J==16)Key39(PC,EKeys::V,false);
      if(J==18){Key39(PC,EKeys::W,true);Key39(PC,EKeys::A,true);}
      if(J==52)Key39(PC,EKeys::A,false);
      if(J==58)Key39(PC,EKeys::D,true);
      if(J==75)Key39(PC,EKeys::D,false);
      if(J==68)Key39(PC,EKeys::W,false);
      if(J==50)Key39(PC,EKeys::V,true);
      if(J==52)Key39(PC,EKeys::V,false);
    }
    ReadControls(PC,Dt);
 }
 if(F<0)return;
 if(!Study)Sound37(true);
 const bool Sample=F%24==11||F==899||F==548||F==385||F==475||F==545||F==303||F==205||F==95||F==0;
 if(!Study||Sample){
    const FString Filename=Movie38/FString::Printf(TEXT("frame-%04d.png"),F);
    FScreenshotRequest::RequestScreenshot(Filename,false,false);
 }
 if(Sample){
   UE_LOG(LogTemp,Display,TEXT("Dusk39 shutter=%d hour=%.4f light=%.3f mode=%d POV=%d speed=%.1f beams=%.2f XY=%.1f,%.1f"),F,Game->Hour39,Game->Lit39,Mode37,int32(bFirstPerson),DriveSpeed,Beams39[12]->Intensity,GetActorLocation().Y,GetActorLocation().X);
 }
}
