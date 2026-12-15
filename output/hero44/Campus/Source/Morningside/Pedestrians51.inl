// Four crowd paths, sampled at constant arclength. The crosswalk is a
// 120-second loop with two walkers one signal cycle apart. Both leave the
// curb during WALK, then turn down the sidewalk until the next cycle.
{
    auto Build51=[&](int32 Count51,double Length51,bool Crossing,auto At51)
    {
        auto& Track51=Data->Routes.AddDefaulted_GetRef();
        Track51.Count=Count51;
        Track51.Crossing51=Crossing;
        Track51.Length=float(Length51);
        const int Samples51=FMath::CeilToInt(Length51/10.);
        for(int J=0;J<Samples51;J++)
        {
            const double D=Length51*J/Samples51;
            const FVector2D P=At51(D);
            const FVector2D H=(At51(FMath::Fmod(D+2.,Length51))-
                               At51(FMath::Fmod(D+Length51-2.,Length51))).GetSafeNormal();
            Track51.Points.Emplace(float(P.X),float(P.Y),float(H.X),float(H.Y));
        }
    };
    auto Avenue51=[&](int Count51,double South,double North,double E,double R)
    {
        const double Leg=North-South,Half=Leg+UE_DOUBLE_PI*R;
        Build51(Count51,2.*Half,false,[&](double D)
        {
            const bool Back=D>=Half;
            if(Back)D-=Half;
            const double A=(D-Leg)/R;
            const FVector2D P=D<Leg?FVector2D(South+D,E+R):
                FVector2D(North+R*FMath::Sin(A),E+R*FMath::Cos(A));
            return Back?FVector2D(South+North,2.*E)-P:P;
        });
    };
    Avenue51(8,1560.,9930.,-16205.,51.);
    Avenue51(4,-4580.,-1950.,-16167.,51.);
    Avenue51(6,-8530.,-2860.,-12159.,44.);
    constexpr double Half=60.*172.,R=70.,K=R*UE_DOUBLE_PI*.5;
    constexpr double Straight=3730.,L=(Half-Straight-4.*K-91.)*.5;
    Build51(2,Half*2.,true,[&](double D)
    {
        const bool Back=D>=Half;
        if(Back)D-=Half;
        FVector2D P;
        if(D<Straight)P={992.,-12370.-D};
        else if((D-=Straight)<K)P={1062.-R*FMath::Cos(D/R),-16100.-R*FMath::Sin(D/R)};
        else if((D-=K)<L)P={1062.+D,-16170.};
        else if((D-=L)<2.*K)P={1062.+L+R*FMath::Sin(D/R),-16100.-R*FMath::Cos(D/R)};
        else if((D-=2.*K)<L+91.)P={1062.+L-D,-16030.};
        else
        {
            D-=L+91.;
            P={971.-R*FMath::Sin(D/R),-15960.-R*FMath::Cos(D/R)};
        }
        return Back?FVector2D(1893.,-28330.)-P:P;
    });
    if(Game->Hospital52!=INDEX_NONE)
    {
        auto Cross52=[&](int People,double N,double West,double East,double Radius)
        {
            const double Leg=East-West,Lap=Leg+Radius*UE_DOUBLE_PI;
            Build51(People,Lap*2.,false,[&](double D){
                const bool Back=D>=Lap;
                if(Back)D-=Lap;
                const double Angle=(D-Leg)/Radius;
                const FVector2D P=D<Leg?FVector2D(N-Radius,West+D):
                    FVector2D(N-Radius*FMath::Cos(Angle),East+Radius*FMath::Sin(Angle));
                return Back?FVector2D(2.*N,West+East)-P:P;
            });
        };
        Cross52(6,-16125.,15190.,20970.,46.);
        Cross52(5,-17635.,15188.,22172.,33.);
        Avenue51(3,-21000.,-18170.,14545.,48.);
        UE_LOG(LogTemp,Display,TEXT("Hospital52 walkers=14 loops=3"));
    }
    UE_LOG(LogTemp,Display,TEXT("College51 walkers=20 loops=4 crossing=2"));
}
