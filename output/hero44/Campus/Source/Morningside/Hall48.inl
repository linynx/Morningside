// Public concourse details. The 2008 photo by Luigi Novi shows green
// fluted posts, a blue-belt booth and banks of full-height exit turnstiles.
// Locations and proportions estimated, with the through lanes left clear.
inline void FurnishHall48(FBuilder& B)
{
    const FColor Iron(58,86,65),Glaze(27,48,60),Steel(173,173,156),Base(67,74,73),
        Cream(213,207,182),Ink(22,24,26),Blue(39,86,139),White(245,244,234);
    const FVector U(0,0,1);
    for(double S:{-1.,1.})
    {
        const FVector V(0,S,0),R(S,0,0);
        for(double X:{1820.,2380.,3100.,3640.})
        {
            const double E=1332*S;
            B.Rod({X,E,439},{X,E,699},16.8,Iron,true,2,18);
            for(double Z:{447.,462.,656.,662.,672.,683.})
                B.Rod({X,E,Z},{X,E,Z+6},Z>664.?25.:19.,Iron,false,2,18);
            B.Box({X,E,692},{60,60,13},Iron,false,2);
        }
        // The vertical bars on the back of the bank remain a collision boundary.
        for(double X:{1980.,2170.})
        {
            const FVector Center(X,1324*S,440.);
            B.Rod(Center,Center+U*209.,6.,Steel,false,1,14);
            B.Block(Center+U*101.,{156.,146.,202.});
            for(int I=0;I<3;++I)
            {
                const double Angle=I*UE_DOUBLE_TWO_PI/3.+.28;
                const FVector D=FVector(FMath::Cos(Angle),FMath::Sin(Angle),0);
                for(int K=0;K<14;++K)
                {
                    const FVector P=Center+U*(12.+K*13.6);
                    B.Rod(P,P+D*71.,2.12,Steel,false,1,7);
                }
            }
            for(double A:{-78.,78.})
            {
                const FVector P=Center+R*A+V*47.;
                B.Rod(P,P+U*211.,3.1,Steel,false,1);
            }
            B.Box(Center+U*209.,{165,144,8},Steel,false,1);
            B.Box(Center+U*207.+V*74.,{115,4,24},Ink,false,2);
            B.Text(TEXT("No entry"),Center+U*207.+V*76.5,R,U,12,White,108.);
        }
        // Framed glazing, plinth, ticket ledge and blue horizontal band.
        const FVector Cabin(3378.,1334.*S,440.);
        B.Box(Cabin+U*122.,{314,211,244},Cream,true,2);
        B.Box(Cabin+U*9.,{318,216,18},Base,false,1);
        B.Box(Cabin+U*98.,{315,213,25},Blue,false,2);
        B.Box(Cabin+U*166.,{317,214,111},Glaze,false,2);
        for(double A:{-153.,-78.,0.,78.,153.})
            B.Box(Cabin+R*A+U*166.,{6,217,117},Steel,false,1);
        B.Box(Cabin+U*227.,{319,218,9},Steel,false,1);
        B.Box(Cabin+U*220.+V*108.,{297,2,3},White,false,3);
        B.Box(Cabin+U*97.+V*119.,{190,27,6},Steel,false,1);
        B.Box(Cabin+U*99.+V*108.,{89,7,11},Ink,false,2);
        B.Box(Cabin+U*236.+V*108.,{208,4,21},Ink,false,2);
        B.Text(TEXT("Station Agent"),Cabin+U*236.+V*111.,R,U,13,White,191.);
        for(double X:{2643.,2740.,2837.})
        {
            const FVector P(X,1922*S,440.);
            B.Box(P+U*98.,{94,75,196},Steel,true,1);
            B.Box(P+U*12.,{91,82,24},Base,false,1);
            B.Box(P+U*176.-V*38.5,{90,4,34},Blue,false,2);
            B.Text(TEXT("Tickets"),P+U*176.-V*41.,-R,U,11.,White,77.,6);
            B.Box(P+U*124.-V*39.,{69,5,54},Ink,false,2);
            B.Box(P+U*124.-V*42.,{59,2,39},FColor(63,149,164),false,6);
            B.Box(P+U*77.-V*40.,{35,7,11},Ink,false,2);
            B.Box(P+U*66.-V*45.,{46,14,4},Base,false,1);
        }
        // Existing roof has downstand beams. Shallow conduits, acoustic
        // panels, narrow light boxes and a warm tiled wall base unify the bays.
        for(double E:{542.,558.,1510.,1524.})
        {
            B.Rod({1410.,S*E,686},{4190.,S*E,686},3.4,Base,false,1,9);
            for(int I=0;I<9;++I)B.Box({1530.+310.*I,S*E,687},{5,13,12},Steel,false,1);
        }
        B.Box({2800,S*1959,467},{2798.,4.,54.},FColor(170,127,76),false,7);
        B.Box({2800,S*1956,494},{2798.,2.,6.},Blue,false,2);
        for(double N:{1570.,3990.})
        {
            const FVector P(N,619*S,440.);
            B.Box(P+U*139.,{51,51,277},Cream,true,7);
            B.Box(P+U*22.,{58,58,44},Base,true,5);
            B.Box(P+U*234.,{55,55,15},Blue,false,2);
        }
        for(int J=0;J<6;++J)
        {
            const FVector P(2740.+(J-2.5)*114.,S*1240.,440.);
            B.Box(P+U*9.,{26.,136.,18.},Base,false,1);
            for(double D:{-1.,1.})
            {
                const FVector Q=P+V*(D*72.)+U*105.;
                B.Box(Q,{20.,3.,18.},Ink,false,2);
                B.Box(Q+V*(D*1.8),{15.,1.,10.},FColor(23,97,112),false,6);
                B.Text(TEXT("GO"),Q+V*(D*2.7),R*D,U,4.9,White,13.,6);
                B.Box(P+V*(D*68.)+U*31.,{17.,2.,27.},Base,false,1);
            }
        }
    }
}
