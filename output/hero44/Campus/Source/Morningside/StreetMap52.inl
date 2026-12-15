// Hospital district inset. Same north/east axes and scale as the radar.
{
    const FLinearColor Asph(.035,.063,.085),Walkway(.21,.27,.31),Roof(.09,.137,.175),Link(.28,.53,.62);
    auto Rect=[&](double South,double W,double North,double E,FLinearColor Shade){
        const auto Left=ProjectPoint({North,W}),Right=ProjectPoint({South,E});
        const double U=FMath::Max(Left.X,X+3.),V=FMath::Max(Left.Y,Y+3.);
        const double A=FMath::Min(Right.X,X+Side-3.),D=FMath::Min(Right.Y,Y+Side-3.);
        if(A>U&&D>V)Box(U,V,A-U,D-V,Shade);
    };
    Rect(-24600,11850,-11300,15100,Walkway);
    Rect(-17980,8590,-15887,28000,Walkway);
    Rect(-24600,12385,-11300,14232,Asph);
    Rect(-17435,8590,-16400,28000,Asph);
    Rect(-15670,15079,-9792,16682,Roof);
    Rect(-15887,16682,-9792,20870,Roof);
    Rect(-23900,15034,-17768,18546,Roof);
    Rect(-23900,18546,-17744,24025,Roof);
    for(int I=0;I<10;++I){
        const double E=12415.+I*194.;
        Rect(-16281,E,-15956,E+68,Walkway);Rect(-17770,E,-17453,E+68,Walkway);
    }
    for(int I=0;I<6;++I){
        const double N=-17362.+I*174.;
        Rect(N,11800,N+66,12250,Walkway);Rect(N,14200,N+66,14652,Walkway);
    }
    Rect(-17773,16295,-15679,16687,Link);
    Rect(-18016,17725,-15889,18181,Link);
    auto Mark=[&](FVector2D Pin,const TCHAR* Name,double Offset){
        const auto Point=ProjectPoint(Pin);
        if(!InMap(Point))return;
        Box(Point.X-3,Point.Y-3,6,6,Gold);
        if(Point.X>X+18&&Point.X<X+Side-18&&Point.Y+Offset>Y+6&&Point.Y+Offset<Y+Side-18)
            Label(Name,Point.X-11,Point.Y+Offset,13,Paper,30);
    };
    Mark({-15960,17624},TEXT("419"),-19.);
    Mark({-17770,16776},TEXT("440"),6.);
    if(const auto* CarActor=Player->Curb52()){
        const auto Car=CarActor->GetActorLocation();
        Mark({Car.X,Car.Y},TEXT("T"),-18.);
    }
    Box(X+3,Y+3,Side-6,23,Ink);
    Label(TEXT("W 114 St    /    Amsterdam"),X+12,Y+7,13,Paper,Side-19);
}
