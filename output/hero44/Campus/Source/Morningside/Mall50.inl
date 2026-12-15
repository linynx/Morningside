// Broadway malls: the stem and canopy seeds are the district inventory.
// Bed margins, fencing and furniture are an interpretation of the street.
inline void Mall50(FBuilder& B,const FSurveyRoads& R,FGarden46& Canopy,const RValue& Geo,
                   TArray<FVector4>& Seats)
{
    FRandomStream Random(50110);
    const FVector X(1,0,0),Y(0,1,0),Z(0,0,1);
    const FColor Iron(37,50,46),Rim(79,85,72),Oak(103,82,59);
    auto At=[&](double N,double E){return FVector(N,E,R.Height(N,E)+8.);};
    auto Axis=[&](double N){return -14142.+(N+49000.)*.00235;};
    auto Top=[&](double A,double D){return At(A,Axis(A)+D);};
    auto Stem=[&](FVector A,FVector End,double Rad,double Final,FColor C)
    {
        const FVector Dir=(End-A).GetSafeNormal();
        FVector Left,Up;
        Dir.FindBestAxisVectors(Left,Up);
        const int Sides=Rad>7.?10:6;
        FVector L=Left;
        for(int I=1;I<=Sides;++I)
        {
            const double T=2.*I*UE_DOUBLE_PI/Sides;
            const FVector H=Left*FMath::Cos(T)+Up*FMath::Sin(T);
            const auto Tone=FLinearColor::FromSRGBColor(C)*Random.FRandRange(.71f,1.23f);
            B.Quad(A+L*Rad,End+L*Final,End+H*Final,A+H*Rad,Tone.ToFColor(true),false,5);
            L=H;
        }
    };
    int Trees=0,Clusters=0;
    for(const auto& T:Geo["trees"].GetArray())
    {
        const double N=100*T[1].GetDouble(),E=100*T[0].GetDouble();
        if(!MallTree50(N,E))continue;
        ++Trees;
        const FVector Foot=At(N,E);
        const double H=100*T[3].GetDouble(),Crow=100*T[4].GetDouble(),Dia=FMath::Clamp(H*.029,11.,57.);
        const FColor Bark=Trees%3?FColor(91,79,66):FColor(105,95,79);
        const FVector Fork=Foot+Z*FMath::Max(204.,.285*H)+X*Random.FRandRange(-13,13)+Y*Random.FRandRange(-12,12);
        const FVector Heart=Fork+Z*(.23*H)+X*Random.FRandRange(-26,26);
        Stem(Foot-Z*12.,Foot+Z*34.,Dia*.88,Dia*.57,Bark);
        Stem(Foot+Z*33.,Fork,Dia*.59,Dia*.44,Bark);
        Stem(Fork,Heart,Dia*.48,Dia*.23,Bark);
        B.Block(Foot+Z*116.,{Dia*.88,Dia*.88,232.});
        for(int J=0;J<12;++J)
        {
            const double Heading=J*2.39996+N*.14+Random.FRandRange(-.25,.25);
            const FVector Out=X*FMath::Cos(Heading)+Y*FMath::Sin(Heading),Left=Z^Out;
            const double Rise=(J+.3)*.082;
            const FVector Base=FMath::Lerp(Fork,Heart,Rise);
            const FVector Tip=Foot+Out*(Crow*(.77-.48*Rise)*Random.FRandRange(.74f,1.13f))+
                Z*FMath::Max(264.,H*(.46+.425*Rise));
            const FVector Bend=.65*Base+.35*Tip+Out*Random.FRandRange(-14,24);
            Stem(Base,Bend,Dia*(.258-.085*Rise),Dia*.151,Bark);
            Stem(Bend,Tip,Dia*.16,1.7,Bark);
            for(double D:{-1.,1.})
            {
                const FVector C=Tip+Left*(D*Crow*Random.FRandRange(.125,.34))+Z*H*Random.FRandRange(-.02,.08);
                const double Radius=Crow*Random.FRandRange(.234f,.40f);
                Stem(.43*Bend+.57*Tip,C,Dia*.083,.9,Bark);
                Canopy.Spray50(C,Radius,Foot.Z+220.,(Trees*5+J)%7,Random,11);
                ++Clusters;
            }
        }
    }
    // Stone edging, looped guard, resting place and low plant bands.
    int Borders=0;
    auto Bed=[&](double Lo,double Hi,bool Full,bool Benches=true)
    {
        const int K=FMath::CeilToInt((Hi-Lo)/123.);
        auto Rail=[&](FVector A,FVector D)
        {
            ++Borders;
            B.Rod(A-Z*6.,A+Z*58.,2.6,Iron,false,1,8);
            B.Rod(A+Z*58.,A+Z*61.,3.3,Rim,false,1,8);
            for(double Height:{12.,47.})B.Rod(A+Z*Height,D+Z*Height,1.6,Iron,false,1,6);
            if(Full)for(int L=0;L<6;++L)
            {
                const FVector P=FMath::Lerp(A,D,(L+.5)/6.);
                B.Rod(P+Z*9.,P+Z*52.,.89,Iron,false,1,5);
            }
            B.Block(.5*(A+D)+Z*23.,{FMath::Abs(A.X-D.X)+4,FMath::Abs(A.Y-D.Y)+4,52.});
        };
        for(int I=0;I<K;++I)
        {
            const double A=FMath::Lerp(Lo,Hi,I/double(K)),D=FMath::Lerp(Lo,Hi,(I+1)/double(K));
            for(double S:{-1.,1.})
            {
                Rail(Top(A,S*234.),Top(D,S*234.));
                const int Plants=Full?4:2;
                for(int J=0;J<Plants;++J)
                {
                    double N=FMath::Lerp(A,D,(J+.5)/Plants);
                    const double T=S*Random.FRandRange(76.,200.);
                    const double Radius=Random.FRandRange(29.f,56.f);
                    const FVector C=Top(N,T)+Z*Radius*Random.FRandRange(.53f,1.3f);
                    Canopy.Spray50(C,Radius,Top(N,T).Z,((I/3+J/3)%5)+1,Random,Full?10:6);
                }
            }
            if(Full&&I%2==1)
            {
                const FVector P=Top((A+D)*.5,0.);
                B.Box(P+Z*1.5,{112,96,4},Iron,false,1);
                for(int J=-9;J<=9;++J)B.Box(P+X*(5.7*J)+Z*4.,{2.5,96,1.8},Rim,false,1);
            }
        }
        for(double A:{Lo,Hi})
        {
            if(A<-54000.)continue;
            for(int J=0;J<4;++J)Rail(Top(A,-234+117.*J),Top(A,-117.+117.*J));
            if(!Benches)continue;
            const double S=A==Hi?1.:-1.;
            for(double D:{-1.,1.})
            {
                const auto Foot=Top(A+S*66.,D*109.);
                B.Block(Foot+Z*23.,{49,184,50.2});
                B.Block(Foot-X*S*27.+Z*65.,{7,184,43.});
                Seats.Emplace(Foot.X,Foot.Y,Foot.Z+48.1,S);
                for(double L:{-74.,74.})
                {
                    auto P=Foot+Y*L;
                    B.Box(P+Z*23.,{37,7,46},Iron,false,1);
                    B.Rod(P-X*21.*S+Z*31.,P-X*30.*S+Z*89.,3.,Iron,false,1,7);
                    B.Rod(P+Z*45.,P+Z*67.,2.5,Iron,false,1,7);
                    B.Rod(P+Z*67.+X*20.*S,P+Z*67.-X*26.*S,2.7,Iron,false,1,8);
                }
                for(int J=0;J<7;++J)B.Box(Foot+Z*46.+X*(J-3)*7.,{6.1,184,4.2},Oak,false,5);
                for(int J=0;J<5;++J)B.Box(Foot+Z*(53.+7.4*J)-X*S*(23.+J),{3,184,6.7},Oak,false,5);
            }
        }
    };
    Bed(-54340.,-50860.,true);
    Bed(-47210.,-42170.,true);
    Bed(-39360.,-34190.,false);
    Bed(-31400.,-26260.,false);
    Bed(-23400.,-18260.,false);
    Bed(-15460.,-10300.,false);
    Bed(-7460.,-2090.,false);
    Bed(1600.,9760.,true,false);
    Bed(10820.,14300.,true,false);
    UE_LOG(LogTemp,Display,TEXT("Mall50 upgraded trees=%d crowns=%d edges=%d"),Trees,Clusters,Borders);
}
