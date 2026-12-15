// Close street map for the Columbia portals. Draw at block scale so the
// two stairways on each side do not collapse into the station centroid.
{
    const FLinearColor Road51(.038,.072,.105),Pave51(.18,.26,.31),Lawn51(.056,.19,.16);
    auto Area51=[&](double S,double W,double N,double E,FLinearColor C)
    {
        const auto A=ProjectPoint({N,W}),B=ProjectPoint({S,E});
        const double L=FMath::Max(A.X,X+3.),R=FMath::Min(B.X,X+Side-3.);
        const double T=FMath::Max(A.Y,Y+3.),D=FMath::Min(B.Y,Y+Side-3.);
        if(R>L&&D>T)Box(L,T,R-L,D-T,C);
    };
    auto Dot51=[&](FVector2D P,double Radius,FLinearColor Color,const TCHAR* Title)
    {
        if(P.X<X+12.||P.X>X+Side-12.||P.Y<Y+13.||P.Y>Y+Side-12.)return;
        const double R=Radius;
        for(int I=-int(R);I<=int(R);I++)
        {
            const double Half=FMath::Sqrt((R+.5)*(R+.5)-I*I);
            Box(P.X-Half,P.Y+I,2.*Half,1.15,Color);
        }
        Label(Title,P.X-3.5,P.Y-7.,14.,Paper,8.);
    };
    Area51(-19000,-15700,20000,-12480,Road51);
    Area51(-19000,-16400,20000,-15700,Pave51);
    Area51(-19000,-12480,20000,-12050,Pave51);
    Area51(-1640,-24000,1030,-15700,Road51);
    Area51(-780,-12050,149,-7100,Pave51);
    Area51(-9320,-12050,-8590,-8000,Pave51);
    Area51(9830,-18700,10710,-16400,Pave51);
    Area51(9910,-12050,10620,-10180,Pave51);
    for(const auto Pair:{FVector2D(-15460,-10300),FVector2D(-7460,-2090),
                         FVector2D(1600,9760),FVector2D(10820,14300)})
        Area51(Pair.X,-14340,Pair.Y,-13863,Lawn51);
    const double Clock=FMath::Fmod(GetWorld()->GetTimeSeconds(),60.);
    const bool Walk51=Clock>=32.&&Clock<56.;
    const bool Count51=Walk51&&Clock>=39.;
    const FLinearColor Stripe=Count51?Gold:Walk51?FLinearColor(.34,.92,.66):Muted;
    for(double N:{-1410.,936.,10264.})
        for(double E=-15690.;E<-12480.;E+=132.)
            Area51(N-116.,E,N+116.,E+64.,Stripe);
    for(const auto Gate:{FVector2D(1785,-12340),FVector2D(3665,-12348),
                         FVector2D(1778,-15755),FVector2D(3665,-15759)})
        Dot51(ProjectPoint(Gate),8.,FLinearColor(.71,.018,.021),TEXT("1"));
    const auto Exit51=ProjectPoint({-5312.,-12352.});
    if(Exit51.X>X+15.&&Exit51.X<X+Side-15.&&Exit51.Y>Y+13.&&Exit51.Y<Y+Side-13.)
    {
        Box(Exit51.X-14,Exit51.Y-7.,28.,14.,Line);
        Label(TEXT("EXIT"),Exit51.X-12.,Exit51.Y-6.,12.,Paper,24.);
    }
    for(const auto B:{FVector2D(-2460.,-12360.),FVector2D(-3796.,-15791.)})
    {
        const auto P=ProjectPoint(B);
        if(P.X<X+19.||P.X>X+Side-19.||P.Y<Y+9.||P.Y>Y+Side-9.)continue;
        Box(P.X-16,P.Y-7,32.,14.,FLinearColor(.015,.135,.41));
        Label(TEXT("M104"),P.X-14.,P.Y-6.,12.,Paper,28.);
    }
    if(FMath::Abs(Here.X+240.)<2550.||FMath::Abs(Here.X-10260.)<1700.)
    {
        Box(X+4,Y+4,96,20,Ink);
        Label(Count51?TEXT("CLEAR"):Walk51?TEXT("WALK"):TEXT("WAIT"),X+9,Y+6,15,Walk51?Stripe:Gold);
        const int Remain=FMath::CeilToInt((Walk51?56.:(Clock<32.?32.:92.))-Clock);
        Label(FString::Printf(TEXT("%d s"),Remain),X+62,Y+6,14,Paper,34.);
    }
    Label(TEXT("N"),X+Side-20,Y+6,14,Paper);
}
