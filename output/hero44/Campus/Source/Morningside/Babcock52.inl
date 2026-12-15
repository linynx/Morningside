// Mount Sinai Morningside, W 114 St, north side. All dimensions in UE cm,
// X north, Y east, Z NAVD88 minus 40.5 m. Exterior only. Plan from NYC
// 1296263/722536, roof tiers and bridge sections from the 2017 first returns.
// NPS 100003934 describes the window cadence and the stepped H-plan.
namespace Babcock52
{
using FWall=BroadwayFront50::FWall;
static const FColor Buff(186,159,126),Side(175,147,116),Granite(128,123,118),Stone(191,183,166),
    Mortar(112,99,80),Edge(198,192,181),Zinc(139,141,139),Metal(112,116,114),
    Char(49,56,59),Shade(32,43,49),Linen(196,193,175),Sky(116,162,177),
    Cobalt(21,54,117),Blue(13,121,177),Smoke(87,124,131),White(239,238,230),Warm(255,232,191);
static const FVector Up(0,0,1);

// Use the original wall normals on the returns so the side lights and
// sills really occlude panes on approach from Amsterdam.
inline void Pane(const FWall& W,double U,double Z,double L,double H,int Seed,int Count)
{
    const double Base=Z-.5*H;
    const double Film=Seed%17;
    const FColor Frame=Seed%5==2?Zinc:Edge;
    W.Flat(U,Z,1,L+7,H+10,Shade);
    W.Flat(U,Z,2,L,H,FColor(49+Film,66+Film,74+Film),2);
    const bool Day=Seed%21==2;
    const double Drop=Day?.75:(Seed%3?.045*(Seed%17):0.);
    if(Drop>.03)
    {
        W.Flat(U,Z+.5*(1.-Drop)*H,3,L-3,H*Drop,Day?Warm:(Seed%2?Linen:FColor(151,152,144)),Day?6:0);
        W.Rail(U,Z+(.5-Drop)*H,5,L-4,2.8,2,Metal,1);
    }
    for(int I=0;I<Count;++I)
    {
        const double X=U+L*((I+.5)/Count-.5);
        const double R=L*.5/Count-2.;
        W.B.Glass49(W.P(X-R,Base,6),W.P(X+R,Base,6),W.P(X+R,Base+H,6),W.P(X-R,Base+H,6));
    }
    for(int J=0;J<=Count;++J)W.Rail(U+L*(double(J)/Count-.5),Z,11,5.4,H,8,Frame,1);
    W.Rail(U,Base+H,16,L+11,6.,14,Char,1);
    W.Rail(U,Base,23,L+19,7.,23,Stone,5);
    W.Flat(U,Base+H*.205,11.5,Count==3?L/3.:L,5.2,Frame,1);
    if(Count!=3)W.Flat(U,Base+H*.75,11.,L,3.6,Zinc,1);
}

// The projecting granite base follows the avenue slope. Upper windows
// follow the floor datums, including the blind strip at the 8th storey.
inline void Wing(const FWall& W,double Top,int Bays,int Style,int Floors=9)
{
    const bool West=Style==0,Return=Style==1,Front=Style==2;
    const double Course=154.,Rise=(Top-Course-34.)/Floors,Span=W.W/Bays;
    W.Rail(W.W/2,Course-372,1,W.W,744,9,Granite,5);
    W.Rail(W.W/2,Course,14,W.W+5,18,17,Stone,5);
    W.Rail(W.W/2,Top-10.,14,W.W+12,21,14,Stone,5);
    W.Rail(W.W/2,Top+4.,15,W.W+12,6,17,Metal,1);
    const int Ground=West?7:Front?3:4;
    for(int J=0;J<Ground;++J)
    {
        const double U=W.W*(J+.5)/Ground;
        W.Flat(J*W.W/Ground+1,-154,3,1.6,582,Mortar);
        if((West&&J==5)||Return)continue;
        const double H=West?244.:208.;
        Pane(W,U,Course-84.-H*.5,W.W/Ground*.68,H,2+J,West?4:3);
    }
    for(int J=0;J<Bays;++J)
    {
        const double U=Span*(J+.5);
        for(int K=0;K<Floors;++K)
        {
            const int Seed=(K*29+J*7+(J*K+1)*11+Style*13)%181;
            const double Z=Course+(K+.51)*Rise;
            if((West&&K==6&&J<6)||(Front&&K<5&&J<2)||Return)continue;
            const int Lights=West||Front?3:2;
            const double H=Rise*(K==0?.61:.55),L=FMath::Min(Span*.65,238.);
            Pane(W,U,Z,L,H,Seed,Lights);
            for(double S:{-1.,1.})W.Rail(U+S*(L*.5+8),Z,13.,11.,H+15,14,Buff,7);
            W.Flat(U,Z-H*.5-7,1.5,L+10,4,Mortar);
        }
    }
}

// The high bridge has opaque spandrels. The lower crossing has two
// transparent storeys behind its X-braces, with no public collision path.
inline void Mark(const FWall& W,double U,double Z,double D,double Unit)
{
    for(int K=0;K<3;++K)
    {
        const double X=U+(K-1)*.25*Unit;
        auto Stripe=[&](double A,double C,const FColor Tint,double Depth)
        {
            W.B.Quad(W.P(A-.068*Unit,Z,Depth),W.P(A+.068*Unit,Z,Depth),
                W.P(C+.068*Unit,Z+.69*Unit,Depth),W.P(C-.068*Unit,Z+.69*Unit,Depth),Tint);
        };
        Stripe(X-.54*Unit,X,K==0?FColor(31,178,212):Blue,D);
        Stripe(X+.54*Unit,X,K==2?FColor(206,44,113):FColor(99,63,119),D+.23);
    }
}
inline void Bridge(FBuilder& B,bool High)
{
    const double North=High?-15660.:-15828.,South=High?-17830.:-18045.;
    const double Low=High?1260.:514.,Top=High?1947.:1293.,Floor=(Top+Low)*.5;
    const double C=High?16495.:17970.,Width=High?398.:466.;
    const double Length=North-South,Mid=(North+South)*.5;
    const double Offset=High?0.:36.;
    auto At=[&](double A,double S,double H){return FVector(Mid+A*Length*.5,C+S*Width*.5-A*Offset,H);};
    auto Slab=[&](double Z,double Depth,FColor Colour){
        for(int SideId=0;SideId<2;SideId++)
        {
            const double D=SideId?1.:-1.,Y=Z+D*.5*Depth;
            B.Quad(At(-1,-D,Y),At(-1,D,Y),At(1,D,Y),At(1,-D,Y),Colour,false,1);
            B.Quad(At(1,D,Z-Depth*.5),At(1,D,Z+Depth*.5),At(-1,D,Z+Depth*.5),At(-1,D,Z-Depth*.5),Colour,false,1);
        }
    };
    Slab(Low+16,32,Zinc);Slab(Top-12,24,Zinc);Slab(Floor,21,Metal);
    for(int K=0;K<=16;K++)
    {
        const double A=K/8.-1.;
        B.Rod(At(A,-1.,Low-.3),At(A,1.,Low-.3),1.8,Char,false,1,5);
    }
    for(double K:{-.5,0.,.5})B.Rod(At(-1,K,Low-.6),At(1,K,Low-.6),1.7,Char,false,1,5);
    for(double S:{-1.,1.})
    {
        FWall W(B,At(-S,S,0),At(S,S,0));
        const int Modules=High?8:4;
        const double Step=W.W/Modules,Pitch=(Top-Low)*.5;
        for(int J=0;J<Modules;++J)
        {
            const double U=Step*(J+.5),L=J*Step,R=L+Step;
            if(!High)
            {
                for(double D:{-1.,1.})
                {
                    const double A=U-Step*.5*D;
                    B.Rod(W.P(A,Low+21,18),W.P(U+Step*.5*D,Top-20,18),4.6,Edge,false,1);
                }
                B.Rod(W.P(U,Floor,14),W.P(U,Floor,35),13,Zinc,false,1);
            }
            for(int K=0;K<2;++K)
            {
                const double Z=Low+Pitch*K;
                if(High)
                {
                    W.Flat(U,Z+Pitch*.5,-2,Step+3,Pitch+2,Edge,1);
                    W.Rail(U,Z+Pitch*.52,4,Step-8,Pitch*.68,6,Char,1);
                    W.Flat(U,Z+Pitch*.465,6,Step-13,Pitch*.50,FColor(128+7*K,164+J,172+K*9),2);
                    W.Rail(U,Z+Pitch*.74,10,Step,6,6,Zinc,1);
                    W.Flat(U,Z+Pitch*.785,6,Step-13,22,Shade,2);
                    W.Rail(U,Z+Pitch*.20,11,Step,6,8,White,1);
                }
                else
                {
                    for(int D=1;D<=3;++D)
                        W.Flat(L+Step*D*.25,Z+Pitch*.5,-4,3.4,Pitch,Zinc,1);
                    for(int D=0;D<2;++D)W.Flat(U,Z+70+D*44,1,Step,4,Metal,1);
                }
                B.Glass49(W.P(L,Z+6,8),W.P(R,Z+6,8),W.P(R,Z+Pitch-4,8),W.P(L,Z+Pitch-4,8));
            }
        }
        for(int J=0;J<=Modules;++J)
        {
            W.Rail(J*Step,Floor,24,High?11:26,Top-Low,32,High?Edge:Metal,1);
            W.Flat(J*Step,Floor,25,3,Top-Low,Stone,1);
        }
        for(double Z:{Top-12,Floor,Low+14})W.Rail(W.W*.5,Z,15,W.W,High?14:27,18,Zinc,1);
        if(High)
        {
            const double U=W.W*.5;
            W.Rail(U,Floor,32,Step*2.-6,Top-Low-30,14,White,5);
            Mark(W,U,Floor+65,34,193);
            W.B.Text(TEXT("Mount"),W.P(U,Floor-5,35),W.R,Up,58,Char,320);
            W.B.Text(TEXT("Sinai"),W.P(U,Floor-77,35),W.R,Up,58,Char,310);
            W.B.Text(TEXT("Morningside"),W.P(U,Floor-148,35),W.R,Up,54,Char,Step*1.77);
        }
    }
}

// Two square, hipped caps. Z is the best-fit crown, not the bounding box.
inline void Atrium(FBuilder& B,double E,double N,double Peak)
{
    const double Radius=375.,Eave=Peak-.34*Radius;
    const FVector C(N,E,Peak);
    for(int K=0;K<4;++K)
    {
        const FVector A=C+FVector((K<2?-1.:1.)*Radius,(K==0||K==3?-1.:1.)*Radius,Eave-Peak);
        const FVector D=C+FVector((K==0||K==3?-1.:1.)*Radius,(K<2?1.:-1.)*Radius,Eave-Peak);
        B.Face(A,D,C,nullptr,FColor(114,139,143),0,1);
        B.Rod(A,C,4.,Edge,false,1,6);
        for(int I=0;I<6;++I)
        {
            const double T=I/6.;
            B.Rod(FMath::Lerp(A,C,T),FMath::Lerp(D,C,T),2.8,Zinc,false,1,6);
            if(I)B.Rod(FMath::Lerp(A,D,T),C,2.3,Metal,false,1,5);
        }
        FWall F(B,FVector(A.X,A.Y,0),FVector(D.X,D.Y,0));
        const bool Front=K==0;
        F.Rail(Radius,Eave-5,11,Radius*2+19,12,16,Edge,1);
        for(int J=0;J<6;++J)
        {
            const double L=J*125.,R=L+125;
            for(int I=0;I<3;++I)
            {
                const double Z=40.+I*(Eave-40.)/3.,High=40.+(I+1)*(Eave-40.)/3.;
                F.Flat(L+62.5,Z+(High-Z)*.5,-21.,125,High-Z,
                    I==0?FColor(151,177,176):FColor(86+I*14+J,132+I*12,143+J*2),2);
                if(Front&&I==0)F.Flat(L+62.5,Z+63,-18,120,5,Warm,6);
                B.Glass49(F.P(L,Z,-3),F.P(R,Z,-3),F.P(R,High,-3),F.P(L,High,-3));
                F.Rail(L+62.5,Z,4.,125,6,13,Zinc,1);
            }
            F.Rail(L,(Eave+40)*.5,8,6,Eave-40,15,Edge,1);
        }
    }
}

// The doors and vestibule have real depth but the hospital is closed.
inline void MainDoor(FBuilder& B,const FSurveyRoads& R)
{
    const double S=17624.,Y=-15960.,Base=R.Height(Y-75,S)+8.;
    FWall W(B,{Y,S-200,0},{Y,S+200,0});
    const FColor Ivory(202,192,175),Pale(218,212,204);
    auto Part=[&](double U,double Z,double D,double L,double H,double T,FColor C,int M=1){
        W.Rail(200+U,Base+Z,D,L,H,T,C,M);
    };
    B.Block({Y+10,S,Base+131},{21,399,299});
    Part(0,120,-104,398,280,8,Shade);
    Part(0,220,-65,378,16,4,Linen);
    for(int K=0;K<4;++K)
    {
        const double U=K*98.-147.;
        Part(U,135,-101,93,252,4,K==1?FColor(113,124,117):FColor(96,106,108),K==2?6:2);
        Part(U,178,-99,92,5,2,Warm,6);
        Part(U,106,-99,92,23,1,Stone);
    }
    for(int K=0;K<8;++K)
    {
        Part(-182.+K*52,108,-86,3,211,4,Zinc);
        Part(-182.+K*52,29,-85,51,34,4,Char);
    }
    for(double Sign:{-1.,1.})
    {
        Part(Sign*196,149,5,11,306,116,Ivory);
        B.Box({Y+54,S+Sign*198,Base+124},{105,11,251},Ivory,false,1);
        B.Box({Y+36,S+Sign*181,Base+231},{42,13,4},Warm,false,3);
    }
    Part(0,251,8,394,37,119,Ivory);
    Part(0,287,6,400,45,9,White);
    Part(104,287,7,192,45,4,Blue);
    Part(0,229,10,396,6,116,Zinc);
    Part(0,2,8,397,4,114,Char);
    auto Ink=[&](const TCHAR* Text,double U,double Z,double D,double Height,FColor C,double Width,int Finish=0){
        B.Text(Text,W.P(U+200,Base+Z,D),W.R,Up,Height,C,Width,Finish);
    };
    Ink(TEXT("Mount Sinai Morningside"),-88,285,7.8,13,Cobalt,172);
    Mark(W,15,Base+278,8,16);
    Ink(TEXT("Main Entrance"),105,292,8.6,20,White,177,6);
    Ink(TEXT("1111 Amsterdam Ave     419 W. 114 St"),104,275,8.6,7,White,174,6);
    Ink(TEXT("THE DOROTHY DOUBLEDAY BABCOCK BUILDING"),-12,250,10,10,Char,316);
    Part(174,251,10,32,17,2,Cobalt);Ink(TEXT("419"),174,251,11,10,White,29);
    for(int I=0;I<4;++I)
    {
        const double L=8.+96*I,H=Base+226,D=(I==1||I==2)?2.5:5.;
        B.Glass49(W.P(L,Base+2,D),W.P(L+96,Base+2,D),W.P(L+96,H,D),W.P(L,H,D));
        Part(L-152,112,D+1,96,20,2,FColor(156,168,161),2);
        Part(L-152,83,D+3,96,8,5,Ivory);
        Part(L-152,6,D+3,96,10,6,Ivory);
        for(double EdgeX:{L,L+96})Part(EdgeX-200,115,D+3,4.5,229,7,Ivory);
        if(I==1||I==2)
        {
            Part(L-152,134,D+3,18,24,1,White);
            for(int J=0;J<5;++J)Part(L-152,140-J*2.8,D+3.6,13-(J%3)*2,.9,.5,Metal);
        }
        else Mark(W,L+48,Base+106,D+2,15.);
    }
    for(double SideLamp:{-1.,1.})B.Lamp({Y-71,S+SideLamp*139.,Base+216},9.2f,351.f,Warm,101.f);
}

// West corner marker, including the sloping boundary between sign panels.
inline void Marker(FBuilder& B,const FSurveyRoads& R)
{
    const double N=-15940,E=14722,Z=R.Height(N,E)+8.;
    const FVector C(N,E,0.),Dir(-.729,-.685,0),Right(Dir.Y,-Dir.X,0);
    FWall W(B,C-Right*69,C+Right*69);
    W.Rail(69,Z+219,0,138,438,17,Cobalt,1,true);
    W.Flat(69,Z+363,1,138,150,White);
    B.Face(W.P(0,Z+289,2),W.P(138,Z+229,2),W.P(138,Z+292,2),nullptr,White,0,0);
    Mark(W,47,Z+381,3,59);
    auto Label=[&](const TCHAR* T,double U,double H,double Size,FColor Colour,double Width){
        B.Text(T,W.P(U,Z+H,4),Right,Up,Size,Colour,Width);
    };
    Label(TEXT("Mount"),49,365,20,Char,78);Label(TEXT("Sinai"),41,341,20,Char,62);
    Label(TEXT("Morningside"),68,317,18,Char,119);
    Label(TEXT("1111"),103,185,15,White,46);Label(TEXT("AMSTERDAM"),97,164,9,White,63);
    Label(TEXT("AVENUE"),105,151,10,White,46);
    // Small fenced gravel bed. Keep the through path west and south clear.
    const double N0=-16002,N1=-15550,E0=14640,E1=15079;
    B.Box({(N0+N1)*.5,(E0+E1)*.5,Z-4},{N1-N0,E1-E0,28},Stone,false,5);
    FRandomStream Rand(419);
    for(int J=0;J<640;++J)
    {
        const double X=Rand.FRandRange(N0,N1),Y=Rand.FRandRange(E0,E1);
        B.Box({X,Y,Z+11},{Rand.FRandRange(4,16),Rand.FRandRange(3,11),Rand.FRandRange(1,4)},J%2?Zinc:Edge,false,5);
    }
    auto Fence=[&](FVector A,FVector D){
        const int Steps=FMath::CeilToInt(FVector::Distance(A,D)/13.);
        for(int I=0;I<=Steps;++I){
            const auto V=FMath::Lerp(A,D,double(I)/Steps);
            B.Rod(V+Up*12,V+Up*98,I%8?1.35:2.7,Zinc,false,1,6);
        }
        for(double H:{16.,98.})B.Rod(A+Up*H,D+Up*H,3.2,Edge,false,1);
    };
    Fence({N0,E0,Z},{N1,E0,Z});Fence({N0,E0,Z},{N0,E1,Z});Fence({N1,E0,Z},{N1,E1,Z});
    B.Block({(N0+N1)*.5,(E0+E1)*.5,Z+42},{N1-N0,E1-E0,115});
}

inline void Build(FBuilder& B,const FSurveyRoads& R)
{
    const auto Mass=[&](double W,double South,double E,double North,double Z,double H,FColor C,int M){
        B.Box({(North+South)*.5,(W+E)*.5,(Z+H)*.5},{North-South,E-W,H-Z},C,true,M);
    };
    Mass(15079,-15669,16682,-9792,-491,3499,Buff,7);
    Mass(19045,-15886,20870,-9792,-491,3480,Buff,7);
    Mass(16682,-14412,19045,-11658,-490,3481,Buff,7);
    Mass(16682,-11658,19045,-9792,-490,1611,Side,7);
    Mass(16682,-14972,19045,-14412,-490,1575,Buff,7);
    // At street level the roof terrace steps out a further nine metres.
    Mass(16682,-15842,19045,-14972,-460,161,Granite,5);
    Mass(15680,-15557,16682,-11089,3499,4039,Side,7);
    Mass(16682,-14412,19045,-13431,3481,4039,Buff,7);
    Mass(19045,-15643,20265,-13639,3480,4049,Side,7);
    Mass(15679,-14374,16642,-13431,4039,4249,Zinc,5);
    Mass(15679,-11995,16642,-11088,4039,4282,Zinc,5);
    Mass(15680,-11089,16642,-9793,3499,3965,Buff,7);
    Mass(17476,-13431,18929,-12453,3481,4040,Side,7);
    for(int K=0;K<2;++K)
    {
        double A=19524.+K*31,N=-12980.+K*760;
        Mass(A,N,A+675,N+278,3480,3910,Metal,1);
        for(int I=0;I<17;++I)
            B.Box({N-4,A+336,3522.+I*22.},{11,660,4},Zinc,false,1);
    }
    Wing(FWall(B,{-9792,15079,0},{-15669,15079,0}),3499,16,0);
    Wing(FWall(B,{-15669,15079,0},{-15669,16682,0}),3499,4,1);
    Wing(FWall(B,{-15886,19045,0},{-15886,20870,0}),3480,5,2);
    Wing(FWall(B,{-15886,20870,0},{-9792,20870,0}),3480,16,2);
    Wing(FWall(B,{-9792,16682,0},{-9792,15079,0}),3499,4,3);
    Wing(FWall(B,{-9792,20870,0},{-9792,19045,0}),3480,5,3);
    Wing(FWall(B,{-9792,19045,0},{-9792,16682,0}),1611,7,3,4);
    for(int K=0;K<22;K++)
        B.Box({-9784,17863,1339.+K*11.},{12,2280,6},K%2?Zinc:Metal,false,1);
    // West stair return. The louvres are set back behind the brick cheek.
    for(int K=0;K<9;++K)
    {
        const double Z=162.+K*364.;
        B.Box({-15673,16095,Z+189},{14,426,348},Shade);
        B.Box({-15708,16095,Z+64},{87,426,116},Buff,false,7);
        for(int I=0;I<=26;++I)
            B.Box({-15737,15893.+15.4*I,Z+233},{4,1.6,225},Metal,false,1);
        for(int I=0;I<14;++I)
            B.Box({-15735,16094,Z+132.+16*I},{3,419,1.7},Char,false,1);
        B.Box({-15704,15861,Z+173},{97,51,371},Buff,false,7);
    }
    for(double S:{-1.,1.})
    {
        const double E=S<0?16682.:19045.;
        FWall Wall(B,{-15020+S*598,E,0},{-15020-S*598,E,0});
        for(int I=0;I<8;++I)for(int J=0;J<3;++J)
            Pane(Wall,203+390*J,760+350*I,184,191,I*41+J,2);
    }
    for(int K=0;K<6;++K)
    {
        const double U=192.+K*394.;
        FWall Wall(B,{-14412,16682,0},{-14412,19045,0});
        for(int I=0;I<5;++I)Pane(Wall,U,1800+346*I,226,196,K*31+I,2);
        FWall Rear(B,{-11658,19045,0},{-11658,16682,0});
        for(int I=0;I<5;++I)Pane(Rear,U,1820+346*I,204,192,K*31+I,2);
    }
    for(int K=0;K<10;++K)
    {
        FWall Wall(B,{-14972,16682,0},{-14972,19045,0});
        for(int I=0;I<4;++I)Pane(Wall,118+K*236.,355+332*I,224,262,22*K+I,2);
    }
    B.Box({-14972,17860,1584},{37,2387,26},Edge,false,1);
    B.Box({-15755,17882,796},{298,698,1264},Zinc,false,1);
    B.Box({-15910,17882,1423},{54,704,19},Edge,false,1);
    for(int I=0;I<7;++I)B.Box({-15908,17583.+I*99,796},{17,5,1243},Char,false,1);
    Atrium(B,17163.,-15585.,646.);
    Atrium(B,18627.,-15585.,644.);
    FWall Front(B,{-15955,16682,0},{-15955,19045,0});
    for(double C:{17163.,18627.})
    {
        const double U=C-16682.;
        const double Base=R.Height(-16002.,C)+22.;
        Front.Rail(U,Base-86,16,761,175,148,Granite,5,true);
        for(int J=0;J<6;++J)
        {
            const double L=U-375+125*J,D=L+125;
            const double Z=0.5*(Base+59.);
            Front.Rail(L+62.5,Z,-92.,125,59.-Base,15,Smoke,2);
            Front.Flat(L+62.5,19.,-47.,119.,3.6,Warm,6);
            Front.Flat(L+62.5,Base+38.,-47.,119.,15.,Char,1);
            B.Glass49(Front.P(L,Base,0),Front.P(D,Base,0),Front.P(D,57,0),Front.P(L,57,0));
            for(double A:{L,D})Front.Rail(A,Z,8,6,58.-Base,18,Edge,1);
            Front.Flat(L+62.5,Base+124.,3.,125,6.,Zinc,1);
        }
        Front.Rail(U,52.,17.,757.,12.,18.,Edge,1);
        for(double A:{C-395.,C+395.})B.Box({-15894,A,109},{132,39,794},Edge,false,1);
        B.Block({-15938,C,-75.},{30,749,280});
    }
    for(auto A:{FVector2D(16682,16788),FVector2D(17995,18252),FVector2D(19002,19045)})
        Mass(A.X,-15950,A.Y,-15842,-385,163,Stone,1);
    // Entry recess frame, set behind the door and the glinting side lights.
    B.Box({-15884,17646,142},{147,545,38},Edge,false,1);
    for(double V:{17451.,17893.})B.Box({-15899,V,-30},{102,31,322},Zinc,false,1);
    MainDoor(B,R);
    // The smaller opening on Amsterdam is not the 114 St main entrance.
    const double Z=R.Height(-15770.,15492.)+9.;
    FWall Corner(B,{-15669,15079,0},{-15669,15860,0});
    Corner.Rail(453,Z+128,11,527,278,22,Shade,2);
    for(int K=0;K<6;++K)
    {
        const double A=202.+K*84.;
        B.Glass49(Corner.P(A,Z,14),Corner.P(A+84,Z,14),Corner.P(A+84,Z+231,14),Corner.P(A,Z+231,14));
        Corner.Rail(A,Z+128,21,5,258,12,Edge,1);
        Corner.Flat(A+42,Z+98,22,84,7,Metal,1);
    }
    B.Box({-15787,15508,Z+310},{238,761,31},Char,true,1);
    for(int J=0;J<6;++J)B.Rod({-15820.,15212.+117.*J,Z+292},{-15820.,15212.+117.*J,Z+296},9,Warm,false,3);
    B.Text(TEXT("Mount Sinai Morningside"),{-15907,15513,Z+310},{0,1,0},Up,21,White,570,6);
    Marker(B,R);Bridge(B,true);Bridge(B,false);
    B.Flush();
}
}
