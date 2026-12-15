// Driving HUD. A heading-up plot uses the same centre lines that name the
// streets. During entry, exit and first-person driving leave the glass clear.
const FLinearColor Glass(.005,.009,.014,.79),Mint(.25,.93,.77),Snow(.94,.965,.99);
auto Ribbon=[&](const FString& S,float W,FLinearColor Tone){
    const float Left=(Width-W)*.5f;
    Box(Left,28,W,32,Glass);
    Box(Left,28,3,32,Tone);
    Label(S,Left+15,35,17,Tone,W-25);
};
if(Player->Mode37==1){Ribbon(TEXT("T    Stop approach       WASD    Walk"),277,Paper);return;}
if(Player->Mode37!=3&&Player->Mode37!=4)return;
const double MPH=FMath::Abs(Player->DriveSpeed)*.0223693629;
const bool Stopped=MPH<.5;
const bool Alert=Player->ToastEnd>GetWorld()->GetTimeSeconds()&&Player->Toast.Contains(TEXT("blocked"));
if(Alert)Ribbon(Player->Toast,328,Gold);
else if(Stopped&&!Player->Rear53&&!Player->Peeking53&&!Player->Glance53){
    if(Player->bFirstPerson)
        Ribbon(TEXT("Q / E    Mirrors       I    Console       C    Rear       V    Chase       T    Exit"),493,Paper);
    else Ribbon(TEXT("W / S    Drive       A / D    Steer       Space    Brake       V    Cabin       T    Exit"),548,Paper);
}
if(Player->bFirstPerson&&!Player->Rear53)return;
auto Stroke=[&](FVector2D A,FVector2D B,FLinearColor Color,float Thick){
    DrawLine(A.X*Scale,A.Y*Scale,B.X*Scale,B.Y*Scale,Color,Scale*Thick);
};
const FVector2D Origin(128.,Height-132.);
const double Radius=91.;
const double Yaw=FMath::DegreesToRadians(Player->GetActorRotation().Yaw);
const FVector2D Along(FMath::Cos(Yaw),FMath::Sin(Yaw)),Right(-Along.Y,Along.X);
auto Local=[&](FVector2D Point){
    const auto Delta=Point-FVector2D(Here);
    return FVector2D(Delta|Right,-(Delta|Along))*(Radius/18300.);
};
for(int Row=-94;Row<=94;++Row){
    const double Span=FMath::Sqrt(94.5*94.5-double(Row*Row));
    Box(Origin.X-Span,Origin.Y+Row,Span*2,1.,Glass);
}
struct FSegment {FVector2D A,B;int32 Road;};
TArray<FSegment,TInlineAllocator<80>> Lines;
double NearestSq=55.;
int Closest=INDEX_NONE;
for(const auto& Link:Game->District.Links){
    const auto A=Local(Link.A),B=Local(Link.B),D=B-A;
    const double Length=D.Size();if(Length<.01)continue;
    const auto Dir=D/Length;
    const double Foot=-(A|Dir);
    const double Distance=(A+Dir*FMath::Clamp(Foot,0.,Length)).SizeSquared();
    if(Distance>Radius*Radius)continue;
    if(Distance<NearestSq){NearestSq=Distance;Closest=Link.Name;}
    const double Run=FMath::Sqrt(FMath::Max(0.,Radius*Radius-(A+Dir*Foot).SizeSquared()));
    Lines.Add(FSegment{Origin+A+Dir*FMath::Max(0.,Foot-Run),Origin+A+Dir*FMath::Min(Length,Foot+Run),Link.Name});
}
for(const auto& Path:Lines)Stroke(Path.A,Path.B,FLinearColor(.04,.08,.11),6.);
for(const auto& Path:Lines)Stroke(Path.A,Path.B,FLinearColor(.32,.44,.50),2.);
for(const auto& Path:Lines)if(Path.Road==Closest)Stroke(Path.A,Path.B,Mint,3.);
for(int Layer=0;Layer<2;++Layer)for(double Sign:{-1.,1.})
    Stroke(Origin+FVector2D(Sign*7.,6.),Origin+FVector2D(0.,-9.),Layer?Gold:Glass,Layer?4.:8.);
const double North=Yaw+FMath::DegreesToRadians(29.);
const auto Cardinal=Origin-FVector2D(FMath::Sin(North),FMath::Cos(North))*80.;
Box(Cardinal.X-8,Cardinal.Y-9,16,18,Glass);
Label(TEXT("N"),Cardinal.X-5.,Cardinal.Y-8.,15.,Snow);
const auto Name53=Game->District.Street(Here);
Box(26,Height-50,224,27,Glass);
Label(Name53.IsEmpty()?TEXT("Morningside"):Name53,36,Height-46,17,Snow,145);
const int Minutes=(FMath::RoundToInt(Game->Hour39*60.)+1440)%1440;
Label(FString::Printf(TEXT("%02d:%02d"),Minutes/60,Minutes%60),196,Height-46,16,Mint,48);
const float Panel=Width-203;
Box(Panel,Height-107,174,81,Glass);
const FString Gear=Player->Gear53<0?TEXT("R"):FString::Printf(TEXT("D%d"),Player->Gear53);
const auto Accent=Player->Gear53<0?Gold:Mint;
Box(Panel+124,Height-86,36,27,Accent);
Label(Gear,Panel+(Player->Gear53<0?136:131),Height-83,20,Ink,26);
Label(FString::Printf(TEXT("%02d"),FMath::RoundToInt(MPH)),Panel+12,Height-104,54,Snow,66);
Label(TEXT("MPH"),Panel+79,Height-80,16,Paper);
for(int J=0;J<25;++J)
    Box(Panel+13+J*6,Height-44,4.6,6.,Player->RPM53>(J+.25)*255.?(J>=21?Gold:Accent):Line);
