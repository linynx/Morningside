// NYC Forestry Tree Points hn5i-inap as projected in street-trees/trees.json.
// Tree silhouettes, low edging and root spread are artistic estimates. The
// asphalt and the soil cutouts are part of the baked AV50 collision surface.
inline void Trees52(FBuilder& B,const FSurveyRoads& Roads,FGarden46& Garden)
{
    if(!Garden.ReplacedSprays)return;
    const FVector Z=FVector::UpVector;
    auto Top=[&](double N,double E){return FVector(N,E,Roads.Height(N,E)+9.);};
    FRandomStream Rand(114052);
    struct FYoung52 {double N,E,H,Radius; int Tone;};
    const FYoung52 Young[]={
        {-23066.,12337.,909.,268.,1},
        {-16302.,23634.,557.,170.,1},
        {-16295.,22962.,575.,175.,1}
    };
    const FColor Bark(91,77,62);
    auto Limb=[&](FVector A,FVector End,double R,double Tip,double Bend)
    {
        if(!Garden.Limb52(A,End,R,Tip,Bend,Rand))
            B.Rod(A,End,(R+Tip)*.5,Bark,false,5,7);
    };
    int Sprays=0;
    for(const FYoung52& Row:Young)
    {
        const FVector Foot=Top(Row.N,Row.E);
        const double H=Row.H,R=Row.Radius;
        const double Trunk=FMath::Clamp(H*.014,7.,13.);
        const FVector Fork=Foot+FVector(Rand.FRandRange(-9,9),Rand.FRandRange(-6,6),FMath::Max(228.,.31*H));
        const FVector Apex=Foot+FVector(Rand.FRandRange(-16,16),Rand.FRandRange(-13,13),.90*H);
        Limb(Foot-15.*Z,Foot+42.*Z,1.57*Trunk,Trunk,.019);
        Limb(Foot+40.*Z,Fork,Trunk,.87*Trunk,.022);
        Limb(Fork,Apex,.91*Trunk,1.7,.019);
        B.Block(.5*(Foot+Fork),FVector(Trunk*1.86,Trunk*1.86,Fork.Z-Foot.Z));
        const double Start=Rand.FRandRange(0.f,6.28f);
        for(int I=0;I<11;++I)
        {
            const double T=I/11.,A=Start+I*2.399963+Rand.FRandRange(-.19f,.19f);
            const FVector Ray(FMath::Cos(A),FMath::Sin(A),0.);
            const FVector Cross=Z^Ray;
            const FVector Base=FMath::Lerp(Fork,Apex,.79*T);
            const FVector End=Foot+Ray*(R*(.69-.41*T*T)*Rand.FRandRange(.84f,1.09f))
                              +Z*(.55*H+.31*H*T+Rand.FRandRange(-16.f,16.f));
            const FVector Knee=FMath::Lerp(Base,End,.48)+Cross*Rand.FRandRange(-12.f,12.f);
            Limb(Base,Knee,Trunk*(.43-.16*T),.21*Trunk,.066);
            Limb(Knee,End,.22*Trunk,1.1,.081);
            for(int J=-1;J<=1;++J)
            {
                const FVector Tip=End+Cross*(J*R*.173)+Z*Rand.FRandRange(-11.f,26.f);
                if(J)Limb(FMath::Lerp(Knee,End,.52),Tip,1.55,.52,.073);
                const double Cluster=R*Rand.FRandRange(.204f,.31f);
                const int Tone=(I+J+2)%6==0?2:Row.Tone;
                Garden.Spray50(Tip,Cluster,Foot.Z+224.,Tone,Rand,13);
                ++Sprays;
            }
        }
        Garden.Spray50(Apex,R*.28,Foot.Z+224.,Row.Tone,Rand,16);
        ++Sprays;
    }

    // A thin iron retaining strip follows each grade. On tight Amsterdam
    // plots the road-side strip stops inside the clipped soil boundary.
    struct FBed52 {double N,E,Left,Right;};
    const FBed52 Beds[]={
        {-23066,12337,76,11}, {-21645,14270,66,76}, {-23061,14318,76,76},
        {-16302,23634,73,73}, {-16295,22962,73,73}, {-16386,32505,40,76},
        {-16287.7,15745.1,73,73}, {-16289.7,17014.2,73,73},
        {-16292.7,19331.3,73,73}, {-16325.8,26103.1,73,73},
        {-16311.3,26974.8,73,73}, {-19782.1,14268.8,51,76},
        {-18631.1,14270.3,44,76}, {-14685.7,14312.5,38,76},
        {-17525,18724.2,73,73}, {-17525,19656.7,73,73},
        {-13417.9,14307.4,44,76}, {-12535.8,14304.2,44,76},
        {-11767.7,14301.3,44,76}, {-10777.2,14297.,44,76},
        {-8326.,15622.6,73,73}, {-9406.,15503.8,73,73}
    };
    const FColor Iron(66,67,57);
    for(const FBed52& Bed:Beds)
    {
        const bool Avenue=Bed.E<14600.||Bed.E>32200.;
        auto Point=[&](double Along,double Across)
        {
            return Top(Bed.N+(Avenue?Along:Across),Bed.E+(Avenue?Across:Along))+1.1*Z;
        };
        auto Edge=[&](double A,double C,double D,double F)
        {
            FVector P=Point(A,C);
            for(int I=1;I<=4;++I)
            {
                const FVector Q=Point(FMath::Lerp(A,D,I*.25),FMath::Lerp(C,F,I*.25));
                B.Rod(P,Q,1.63,Iron,false,1,5);
                P=Q;
            }
        };
        for(double Side:{-1.,1.})
        {
            const double V=Side<0?-Bed.Left:Bed.Right;
            Edge(-104.,V,104.,V);
            Edge(Side*104.,-Bed.Left,Side*104.,Bed.Right);
            // Small paired bands of low perennials leave the main pedestrian
            // path and the root flare open. There is no raised collision step.
            if(!Avenue)for(int I=0;I<4;++I)
            {
                const FVector P=Point(Side*Rand.FRandRange(61.f,87.f),I*30.-45.);
                Garden.Spray50(P+Z*8.,Rand.FRandRange(12.f,19.f),P.Z-1.,I%3,Rand,8);
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Trees52 grounded=%d shifted=%d planted=%d sprays=%d beds=%d"),
        Garden.Grounded52,Garden.Shifted52,int(UE_ARRAY_COUNT(Young)),Sprays,int(UE_ARRAY_COUNT(Beds)));
}
