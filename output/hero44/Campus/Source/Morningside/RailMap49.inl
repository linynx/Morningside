// North up. On the platform show the boarding marks of the next berthed
// consist. On board, use stable car space so speed and grade do not move the pin.
const double S=Line49::Dir(Rail.Track),Mid=X+Side*.5;
const FLinearColor Ready(.13,.92,.48),Red(.91,.08,.055);
const auto Door=Rail.Through?Ready:Rail.Inside?Red:Paper;
const double Bearing=FMath::DegreesToRadians(Player->GetControlRotation().Yaw);
const FVector2D Forward(FMath::Sin(Bearing),-FMath::Cos(Bearing));
const FVector2D Right(-Forward.Y,Forward.X);
FVector2D P;
if(Rail.Inside)
{
    // Longitudinal scale is compressed, lateral scale is expanded.
    const double Cy=Y+102.;
    Box(Mid-31,Cy-74,62,148,Muted);
    Box(Mid-29,Cy-72,58,144,Water);
    for(double H:{-1.,1.})for(double D:{-1.,1.})
    {
        Box(Mid+H*21.-7.,Cy+D*25.-18.,14,36,Line);
        Box(Mid+H*21.-7.,Cy+D*64.-7.,14,14,Line);
    }
    for(double K:{-1.,0.,1.})
    {
        Box(Mid+S*30.-3.,Cy+K*50.-6.,6.,12.,Door);
        Box(Mid+S*43.-6.,Cy+K*50.-1.,12.,2.,Door);
        Box(Mid+S*49.-1.,Cy+K*50.-3.,2.,6.,Door);
    }
    Label(S>0.?TEXT("DOORS  /  EAST"):TEXT("DOORS  /  WEST"),X+10,Y+7,14,Door);
    Label(Rail.Through?TEXT("OPEN"):TEXT("CLOSED"),X+10,Y+Side-22,13,Door);
    P={Mid+Rail.LocalY*.225*S,Cy-Rail.LocalX*.098*S};
}
else
{
    const double StopX=Line49::Center(Rail.Stop);
    const double E=Here.Y-Line49::World().Y-Line49::Section(StopX).Y;
    const double Cy=Y+99.;
    const auto Row=[&](double At){return Cy+(Here.X-At)*.067;};
    const double Top=FMath::Clamp(Row(StopX+Line49::Half),Y+27.,Y+169.);
    const double Low=FMath::Clamp(Row(StopX-Line49::Half),Y+27.,Y+169.);
    for(double H:{-1.,1.})
    {
        Box(Mid+H*53.-18.,Top,36,Low-Top,H==S?FLinearColor(.13,.24,.33):Line);
        Box(Mid+H*35.-1.,Top,2,Low-Top,H==S?Gold:Muted);
        Box(Mid+H*25.-.6,Y+27,1.2,142,Line);
    }
    for(int I=0;I<10;++I)for(int K=-1;K<=1;++K)
    {
        const double At=StopX+Line49::BodyX(I)+512.*K;
        const double Q=Row(At);
        if(Q<Y+31||Q>Y+165)continue;
        const bool Close=FMath::Abs(Rail.Ahead.X-At)<1.;
        Box(Mid+S*33.-(Close?6.:3.),Q-4.,Close?12.:6.,8.,Door);
    }
    double Distance=1.e6;
    auto Exit=[&](double At)
    {
        if(FMath::Abs(At-Here.X)<FMath::Abs(Distance))Distance=At-Here.X;
        const double Q=Row(At);
        if(Q>=Y+32&&Q<=Y+164)Box(Mid+S*65.-6.,Q-5.,12.,10.,Azure);
    };
    if(Rail.Stop==0){Exit(1550.);Exit(4050.);if(S>0.)Exit(-5200.);}
    else if(S<0.)Exit(StopX-168.);
    else {Exit(StopX+93.);Exit(StopX-1463.);}
    Label(Rail.Through?TEXT("DOORS OPEN"):TEXT("BOARDING POINTS"),X+10,Y+7,14,Door);
    Label(FMath::Abs(Distance)<140.?FString(TEXT("EXIT   /   HERE")):
        FString::Printf(TEXT("EXIT   /   %d m   %s"),FMath::RoundToInt(FMath::Abs(Distance)*.01),
            Distance>0.?TEXT("NORTH"):TEXT("SOUTH")),X+10,Y+Side-23,14,Azure,179);
    P={Mid+E*.069,Cy};
}
Label(TEXT("N"),X+Side-21,Y+7,14,Muted);
for(double H:{-1.,1.})Segment(P+Forward*8.,P-Forward*5.+Right*H*5.,Gold,3.);
return;
