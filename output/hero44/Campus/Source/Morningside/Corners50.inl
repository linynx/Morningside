// Broadway at W 110 St. Coordinates follow the district shell packet (cm).
// 110+Bway, district shell key 1108321, formerly a single extruded rectangle.
// PBDW: pbdw.com/broadway-110. 7+4 floors per CityRealty /31401.
// Roof plateaus resolved from 2017 tile 992230. No interiors are inferred.
inline bool ReplaceCorner50(const FVector& A,const FVector& B,const FVector& C)
{
    auto Own=[](const FVector& P)
    {
        return P.Y>=-11884.&&P.Y<=-7317.&&P.X>=-47477.&&P.X<=-44707.;
    };
    if(!Own(A)||!Own(B)||!Own(C))return false;
    // A shared lot line also carries the buildings to the east and north.
    if(FMath::Abs(A.Z-3631.)<.5||FMath::Abs(B.Z-3631.)<.5||FMath::Abs(C.Z-3631.)<.5)return true;
    const double Z=FMath::Max3(A.Z,B.Z,C.Z);
    return FMath::Abs(FMath::Fmod(Z+403.5,394.65))<1.||
           FMath::Abs(FMath::Fmod(Z+403.5,394.65)-394.65)<1.;
}

namespace BroadwayFront50
{
static const FColor Sash(49,52,52),Steel(125,129,126),Sun(213,201,177),
    Trim(182,167,145),Ink(29,32,34),Glass(62,83,89),Milk(249,236,206),Ruby(212,43,39);
struct FWall
{
    FBuilder& B;
    FVector Start,R,N;
    double W;
    FWall(FBuilder& In,FVector A,FVector End):B(In),Start(A)
    {
        R=(End-A).GetSafeNormal2D();
        N=FVector(-R.Y,R.X,0);
        W=(End-A).Size2D();
    }
    FVector P(double X,double Z,double D) const {return Start+R*X+N*D+FVector(0,0,Z);}
    void Flat(double X,double Z,double D,double L,double H,FColor C,int M=0) const
    {
        B.Quad(P(X-.5*L,Z-.5*H,D),P(X+.5*L,Z-.5*H,D),
               P(X+.5*L,Z+.5*H,D),P(X-.5*L,Z+.5*H,D),C,false,M);
    }
    void Rail(double X,double Z,double D,double L,double H,double T,FColor C,int M=0,bool Solid=false) const
    {
        // Thin depth returns are important for shadows along glancing sightlines.
        const FVector A=P(X,Z,D),U=R*(L*.5),V=FVector(0,0,H*.5),K=N*T;
        B.Quad(A-U-V,A+U-V,A+U+V,A-U+V,C,Solid,M);
        B.Quad(A+U+V,A+U+V-K,A-U+V-K,A-U+V,C,Solid,M);
        B.Quad(A-U-V,A-U-V-K,A+U-V-K,A+U-V,C,Solid,M);
        for(double S:{-1.,1.})
        {
            const FVector T0=A+U*S;
            B.Quad(T0-V*S,T0-V*S-K,T0+V*S-K,T0+V*S,C,Solid,M);
        }
    }
    void Pane(double X,double Z,double D,double L,double H,FColor C) const
    {
        Flat(X,Z,D,L,H,C,2);
        Flat(X,Z+H*.39,D+.6,L,H*.17,FColor(125,143,141),1);
        Flat(X,Z-H*.38,D+.6,L,H*.18,FColor(47,54,60),1);
    }
    void Label(double X,double Z,double D,const TCHAR* Name,double Height,double Limit,FColor Color) const
    {
        B.Text(Name,P(X,Z,D),R,FVector::UpVector,Height,Color,Limit,6);
    }
    // Mode: 0 pre-war masonry, 1 precast, 2 buff stone, 3 curtain wall.
    void Upper(double Base,double Top,int Floors,int Bays,int Mode) const
    {
        const double Pitch=(Top-Base)/Floors,Width=W/Bays;
        const FColor Stone=Mode==0?FColor(152,93,69):Mode==1?FColor(210,197,170):Mode==2?FColor(194,180,156):Steel;
        Rail(.5*W,(Top+Base)*.5,9.,W,Top-Base,11.,Stone,Mode==0?7:5);
        for(int I=0;I<Floors;++I)
        {
            const double S=Base+I*Pitch,Z=S+.515*Pitch;
            if(Mode==1||Mode==3||!I||I==Floors-1)
                Rail(.5*W,S+4,Mode==3?19:34,W,Mode==3?11:18,Mode==3?11:30,Mode==3?Steel:Sun,Mode==3?1:5);
            for(int K=0;K<Bays;++K)
            {
                const double X=Width*(K+.5);
                const int Seed=(K*37+I*47+K*I*13+Bays*23+K*K*7+I*I*3)%29;
                const bool Large=Mode==1||Mode==3;
                const double L=Width*(Mode==3?.972:Large?.74:Mode==2?.66:.59),H=Pitch*(Mode==3?.944:Large?.76:.62);
                const uint8 Blue=uint8(60+Seed*2);
                const FColor Sky(Blue-19,Blue-4,Blue);
                Flat(X,Z,10,L+13.,H+13.,Ink);
                if(Seed==5||Seed==13||Seed==25)
                    Flat(X,Z,11,L,H,FColor(176,157,127),6);
                else Flat(X,Z,11,L,H,Sky,2);
                if(Seed%3==1)
                    Flat(X,Z+H*.34,12,L,H*.32,Seed%2?FColor(161,153,139):FColor(115,118,115));
                // Same world-space reflection, pane basis and dusk control as district glass.
                B.Glass49(P(X-L*.5,Z-H*.5,13),P(X+L*.5,Z-H*.5,13),
                          P(X+L*.5,Z+H*.5,13),P(X-L*.5,Z+H*.5,13));
                auto& Vertices=B.Parts[4].ProcVertexBuffer;
                if(Vertices.Num()>=4)
                {
                    const int Axis=FMath::Abs(N.X)>.5?1:2;
                    const bool Reverse=(Axis==1?R.Y:R.X)<0.;
                    for(int J=0;J<4;++J)
                    {
                        auto& V=Vertices[Vertices.Num()-4+J];
                        V.UV1=FVector2D(((J==1||J==2)!=Reverse)?1.:0.,J<2?0.:1.);
                        V.UV2=FVector2D(FMath::Frac((I*7.136+K*2.454+I*K*.08365+Seed*.6458)),double(Axis));
                    }
                }
                // Folded curtains sit behind the outer mullions at varied intervals.
                if(Seed%3==1||Seed%7==2)
                {
                    const double Fold=(Seed%5+2)*.038*L,Side=Seed%2==0?1.:-1.;
                    const FColor Linen=Seed%2==0?FColor(162,155,131):FColor(96,107,106);
                    Flat(X+Side*(L-Fold)*.5,Z,14.,Fold,H-5.,Linen,Seed%7==2?6:0);
                    for(int J=1;J<4;++J)
                        Flat(X+Side*(L*.5-Fold*.25*J),Z,15.,1.5,H-5.,Trim);
                }
                else if(Seed%4==0)
                {
                    const double Drop=(.145+.023*(Seed%11))*H;
                    Flat(X,Z+.5*(H-Drop),14,L,Drop,Seed%2?Sun:Steel,Seed%8==0?6:0);
                    for(double F=8;F<Drop;F+=11.)Flat(X,Z+H*.5-F,15,L,1.8,Sash);
                }
                if(Mode==1)
                {
                    Rail(X-Width*.5,Z,37.,16.,Pitch-19.,29.,Sun,5);
                    Rail(X,Z+H*.5+3.,28.,L+19.,9.,21.,Trim,5);
                    Flat(X,Z-H*.5-19.,13.,L-11.,11.,Steel,1);
                    for(int Q=-1;Q<=1;++Q)Flat(X,Z-H*.5-19.+3.*Q,14.,L-15.,1.5,Sash);
                }
                for(double J:{-1.,1.})Rail(X+J*L*.5,Z,17,6,H+8,8,Mode==3?Steel:Sash,1);
                if(L>120.)Rail(X,Z,17,6,H,8,Sash,1);
                Flat(X,Z+H*(Large?.24:0.),18,L,5,Sash,1);
                Rail(X,Z-H*.5-5.,Mode==3?19:26,L+16.,10.,Mode==3?8.:19.,Mode==3?Steel:Sun,Mode==3?1:5);
                if(Mode==0&&Seed%7==0)
                {
                    Rail(X-27,Z-H*.5+17,51,53,33,35,Trim,1);
                    for(int K2=0;K2<6;++K2)Flat(X-27,Z-H*.5+6+4*K2,52.,45,2,Sash);
                }
                if(Mode==3&&K%6==1&&I<3)
                {
                    const double H0=S+49;
                    Rail(X,H0,120,Width,98,105,Sun,5,true);
                    Flat(X,H0,121,Width-31,70,Glass,2);
                    Rail(X,H0+50,124,Width+2,6,12,Steel,1);
                }
            }
        }
        Rail(W*.5,Top-9,39,W+41,19,38,Mode==3?Steel:Sun,Mode==3?1:5);
        if(Mode==0)
        {
            for(int J=0;J<int(W/48.);++J)Rail(24+J*48.,Top-40,32,20,36,24,Trim,5);
            for(double H:{Base+Pitch,Top-Pitch*2,Top-66})Rail(W*.5,H,31,W,18,24,Trim,5);
        }
    }
    void Shop(double X,double Span,double Z,double SignZ,const TCHAR* Name,FColor Board,FColor TypeColor,double DoorAt,bool Shade) const
    {
        // A closed display-front with a second glass skin, recessed transom and kickplates.
        const double H=SignZ-Z;
        Rail(X,Z+H*.5-54,10,Span,H+139,16,Ink);
        const bool Active=*Name!=0;
        const bool Grocery=Shade;
        const int Count=FMath::Max(2,FMath::RoundToInt(Span/132.));
        const double Pitch=Span/Count,Left=X-.5*Span;
        for(int I=0;I<Count;++I)
        {
            const double U=Left+(I+.5)*Pitch;
            const bool Entry=FMath::Abs(U-DoorAt)<Pitch*.55;
            const double Sill=Entry?12.:44.;
            const double Head=FMath::Min(240.,H-92.);
            Pane(U,Z+(Head+Sill)*.5,12,Pitch-8.,Head-Sill,
                 Entry?FColor(37,51,50):I%2?FColor(72,85,83):FColor(56,73,77));
            if(H-Head>59)Pane(U,Z+(H+Head-37.)*.5,12,Pitch-8.,H-Head-44.,Glass);
            // Shallow window dressing and backlit transoms. Everything stays
            // between the storefront and the kickplate, without room geometry.
            if(Active)
            {
                const double Center=Z+(Head+Sill)*.5;
                const double Drop=H-Head-48.;
                const FColor Glow=I%4==2?FColor(204,170,122):I%4==1?
                    FColor(165,160,133):FColor(185,149,103);
                if(Drop>0.)
                {
                    Flat(U,Z+Head+Drop*.5+6.,13.,Pitch-12.,Drop,Glow,6);
                    for(int J=0;J<3;++J)Flat(U,Z+Head+9.+(J+1)*Drop*.226,14.,Pitch-12.,3.7,Sash);
                    Rail(U,Z+Head+Drop*.5,20.,5.,Drop,8.,Steel,1);
                }
                Flat(U,Center+19.,13.,Pitch-12.,Head-Sill-39.,
                    Entry?FColor(148,134,103):FColor(107,98,79),6);
                Flat(U,Z+Head-15.,14.,Pitch-13.,16.,Glow,6);
                if(Grocery&&!Entry)
                {
                    const FColor Package[]={FColor(152,109,52),FColor(161,50,29),FColor(99,112,57),
                        FColor(205,170,94),FColor(124,147,133),FColor(179,134,84),FColor(82,62,40)};
                    for(int J=0;J<3;++J)
                    {
                        const double Z0=Z+57.+J*34.;
                        Rail(U,Z0,17.,Pitch-10.,5.,5.,Sash,1);
                        for(int M=0;M<8;++M)
                        {
                            const int ID=(I*5+M*3+J*2+M*M+I*J)%7;
                            const double Width=(Pitch-11.)/8.;
                            const double L=Width*(M-3.5);
                            const double T=15.+ID*1.8;
                            Flat(U+L,Z0+3.+T*.5,14.,Width-1.,T,Package[ID],6);
                            Flat(U+L,Z0+T*.6,15.,Width*.78,4.,Sun,6);
                        }
                    }
                }
                if(I%3==1&&!Entry)
                {
                    Flat(U-Pitch*.22,Z+145.,17.,41.,62.,Ink);
                    Flat(U-Pitch*.22,Z+145.,18.,37.,58.,Milk,6);
                    Flat(U-Pitch*.22,Z+165.,19.,34.,12.,Ruby,6);
                    for(int K=0;K<3;++K)Flat(U-Pitch*.22,Z+132.+K*8.,19.,28.,3.,Board);
                }
                if(I%4==0||Entry)
                    B.Lamp(P(U,Z+Head-12.,Grocery?98.:54.),Grocery?19.f:10.f,
                           Grocery?390.f:298.f,FColor(255,213,157),137.f);
                if(I%3!=1)
                    Flat(U+Pitch*.27,Z+Head*.58,18.,5.,Head*.68,FColor(145,156,153),1);
            }
            Rail(U,Z+Head,21,Pitch,8,11,Sash,1);
            Rail(U,Z+Sill,22,Pitch,9,12,Steel,1);
            if(Entry)
            {
                for(double J:{-1.,1.})
                {
                    const double V=U+J*13;
                    B.Rod(P(V,Z+84.,34),P(V,Z+151.,34),1.9,Sun,false,1);
                    for(double Y:{91.,144.})B.Rod(P(V,Z+Y,20.),P(V,Z+Y,34.),1.8,Sun,false,1);
                }
                Rail(U,Z+Head*.5,24,7,Head,13,Steel,1);
                Rail(U,Z+H-56.,19,43,15,6,Steel,1);
            }
            else
            {
                Flat(U,Z+25.,14,Pitch-10,32,Steel,1);
                Flat(U,Z+Head-32.,14,Pitch-22,2.5,Milk,3);
                Flat(U,Z+Head-48.,14,Pitch-35,1.5,Trim,6);
                if(!Active&&(I+1)%3==0)
                {
                    Flat(U,Z+121,14,32,43,Sun,5);
                    Flat(U,Z+127,15,25,21,Board);
                    for(int J=0;J<4;++J)Flat(U,Z+104+J*3.,15,22,1,Ink);
                }
            }
            Rail(U-Pitch*.5,Z+H*.5-11,24,10,H-20,19,Sash,1);
        }
        for(double S:{-1.,1.})Rail(X+Span*S*.5,Z+H*.5-45,35,23,H+137,46,Trim,5,true);
        if(Shade)
        {
            const double D=152.;
            B.Quad(P(Left,SignZ+37,11.),P(X+Span*.5,SignZ+37,11.),
                   P(X+Span*.5,SignZ-12.,D),P(Left,SignZ-12.,D),Board);
            for(int I=0;I<=Count;++I)
            {
                const double U=Left+I*Pitch;
                B.Rod(P(U,SignZ+34,11.),P(U,SignZ-15,D),1.7,Sash,false,1,6);
                if(I%3==0)B.Rod(P(U,SignZ-101.,17.),P(U,SignZ-13,D),1.4,Steel,false,1,6);
                if(I<Count)Rail(U+.5*Pitch,SignZ-24.,D-23.,Pitch*.72,3,8,Milk,3);
            }
            Rail(X,SignZ-43.,D,Span,63.,6,Board);
            Rail(X,SignZ-75.,D+1.,Span,3.,7,TypeColor);
            Label(X,SignZ-43.,D+1.6,Name,44.,Span*.86,TypeColor);
            for(double S:{-1.,1.})
            {
                const double Q=X+S*Span*.5;
                const auto A=P(Q,SignZ+37.,11.),V=P(Q,SignZ-12.,D);
                B.Quad(A,V,P(Q,SignZ-74.,D),P(Q,SignZ-74.,11.),Board);
                B.Rod(A,V,1.,Sash,false,1,6);
                if(Span>1950.)
                {
                    Rail(X+S*Span*.393,SignZ-43.,D+1.,156.,38.,3.,Sash);
                    Label(X+S*Span*.393,SignZ-43.,D+2.,Name,18.,143.,TypeColor);
                }
            }
            for(int J=0;J<Count;J+=2)
            {
                const double U=Left+(J+.5)*Pitch;
                Rail(U,SignZ-46.,D-21.,106.,7.,13.,Steel,1);
                Rail(U,SignZ-51.,D-20.,98.,4.,12.,Milk,3);
            }
        }
        else
        {
            Rail(X,SignZ,41,Span,83.,31,Board);
            Rail(X,SignZ+44,52,Span,6,44,Steel,1);
            Rail(X,SignZ-46,50,Span,6,42,Sash,1);
            Label(X,SignZ,42.2,Name,46,Span*.84,TypeColor);
        }
    }
};

// Westside Market at 2840 Broadway. A shallow run of sidewalk produce racks
// under the black valance; do not obstruct the open entrance or subway path.
inline void Produce(const FWall& Wall,const FSurveyRoads& Roads,double Begin,int Rows)
{
    const FColor Colors[]={FColor(220,61,30),FColor(136,167,53),FColor(238,148,37),
        FColor(93,129,46),FColor(167,40,25),FColor(235,195,53),FColor(100,60,80)};
    const FColor Timber(144,89,45),Dark(70,52,37);
    FRandomStream Seed(2840+Rows);
    for(int I=0;I<Rows;++I)
    {
        const double X=Begin+I*110.;
        const FVector Floor=Wall.P(X,0,84.);
        const double Z=Roads.Height(Floor.X,Floor.Y)+9.;
        Wall.Rail(X,Z+30.,136.,108.,68.,107.,Dark,0,true);
        for(int H=0;H<4;++H)Wall.Rail(X,Z+9.+H*11.,138.,102.,9.,3.,Timber);
        for(double E:{-49.,49.})
        {
            Wall.Rail(X+E,Z+27.,140.,5.,49.,3.,Dark);
            for(int J=0;J<3;++J)Wall.Rail(X+E,Z+62.+J*25.,139.-J*34.,5.,25.,4.,Dark);
        }
        for(int J=0;J<3;++J)
        {
            const double D=138.-J*34.,H=Z+64.+J*25.;
            Wall.Rail(X,H-11.,D,109.,26.,36.,Timber);
            Wall.Rail(X,H-4.,D+1.,107.,3.,4.,Dark);
            for(double T:{-1.,1.})Wall.Rail(X+T*53.,H+1.,D,3.,14.,34.,Timber);
            for(int K=0;K<16;++K)
            {
                const double Offset=(K%8-3.5)*12.6;
                const FVector Center=Wall.P(X+Offset+Seed.FRandRange(-1.f,1.f),H+5.+Seed.FRandRange(0.f,3.f),D-8.-(K/8)*15.);
                const FColor C=Colors[(I*3+J*5+(K/4)%2)%7];
                // Low-poly rounded fruit with shared rings of faces.
                const double Size=Seed.FRandRange(5.3f,7.1f);
                const FVector Up(0,0,Size);
                FVector A=Wall.R*Size;
                for(int L=1;L<=6;++L)
                {
                    const double Theta=L*UE_DOUBLE_PI/3.;
                    const FVector Q=(Wall.R*FMath::Cos(Theta)+Wall.N*FMath::Sin(Theta))*Size;
                    Wall.B.Quad(Center+A-Up*.64,Center+Q-Up*.64,Center+Q,Center+A,C);
                    Wall.B.Quad(Center+A,Center+Q,Center+Q*.67+Up*.76,Center+A*.67+Up*.76,C);
                    Wall.B.Face(Center+A*.67+Up*.76,Center+Q*.67+Up*.76,Center+Up,nullptr,C,0,0);
                    A=Q;
                }
            }
            if(J==0&&I%2==0)
            {
                Wall.Rail(X,H-10.,D+2.,41.,18.,2.,Ink);
                Wall.Flat(X,H-7.,D+3.,34.,1.5,Milk);
                Wall.Flat(X,H-13.,D+3.,15.,1.5,Sun);
            }
            if(J==2)
            {
                Wall.Rail(X,H+20,D+1.,31.,19.,2.,Ink);
                Wall.Flat(X,H+23,D+2.,21.,1.5,Milk);
                Wall.Flat(X,H+17,D+2.,15.,2.,Ruby);
            }
        }
    }
}
} // BroadwayFront50

inline void Corners50(FBuilder& B,const FSurveyRoads& Roads,UMaterialInstanceDynamic* CityGlass=nullptr)
{
    using namespace BroadwayFront50;
    B.FlushPart(4);
    auto* PreviousGlass=B.Glazing;
    if(CityGlass)B.Glazing=CityGlass;
    // Shell outlines are the original metre-space district controls, already
    // transformed to north/east. FBuilder is configured with world coordinates.
    auto Mass=[&](double X0,double Y0,double Bottom,double X1,double Y1,double Top,FColor C)
    {
        B.Box({(X0+X1)*.5,(Y0+Y1)*.5,(Bottom+Top)*.5},{X1-X0,Y1-Y0,Top-Bottom},C,true,5);
    };
    // The northeast corner has a low rear courtyard and two perpendicular
    // residential wings. Values are estimated from the 2017 LiDAR returns.
    Mass(-47470,-11877,-1070,-44715,-7323,-198,Trim);
    Mass(-47470,-11877,-198,-45630,-7323,1720,Trim);
    Mass(-45630,-11877,-198,-44715,-10485,1720,Trim);
    Mass(-47287,-11698,1720,-45795,-7545,2950,Glass);
    Mass(-45795,-11698,1720,-44874,-10545,2950,Glass);
    Mass(-46700,-9560,2950,-46200,-8910,3525,Steel);
    Mass(-46100,-10215,2950,-45880,-9930,3500,Sash);
    Mass(-47070,-7960,2950,-46200,-7560,3360,Steel);
    FWall Market(B,{-44715,-11877,0},{-47470,-11877,0});
    FWall South(B,{-47470,-11877,0},{-47470,-7323,0});
    Market.Upper(-239.,1720.,6,9,1);
    South.Upper(-239.,1720.,6,15,1);
    FWall(B,{-44874,-11698,0},{-47287,-11698,0}).Upper(1720,2950,4,11,3);
    FWall(B,{-47287,-11698,0},{-47287,-7545,0}).Upper(1720,2950,4,19,3);
    FWall(B,{-45795,-7545,0},{-45795,-10545,0}).Upper(1720,2950,4,14,3);
    FWall(B,{-45630,-7323,0},{-45630,-10485,0}).Upper(-198,1720,6,10,1);
    for(double U:{0.,423.,840.,1250.,1690.})
        B.Box({-47289,-11510+U,1731},{18,11,106},Steel,false,1);
    // Entrance near the 2840 address point, fruit display to each side.
    Market.Shop(Market.W*.5,Market.W-18.,-718.,-295.,TEXT("WESTSIDE  MARKET"),Ink,Ruby,1780.,true);
    Market.Rail(Market.W*.5,-251.,24,Market.W,33,16,Trim,5);
    Market.Label(1780.,-454.,21.,TEXT("2840"),12.,87.,Milk);
    Produce(Market,Roads,175.,13);
    Produce(Market,Roads,2080.,5);
    South.Shop(663.,1295.,-720.,-295.,TEXT("WESTSIDE  MARKET"),Ink,Ruby,-500.,true);
    South.Shop(1915.,1150.,-735.,-295.,TEXT("545"),Sash,Milk,1900.,false);
    South.Rail(3526.,-503.,22.,2021.,517.,22.,Trim,5);
    for(int K=0;K<8;++K)
    {
        const double U=2590.+K*268.;
        if(U>3000.&&U<4030.)continue;
        South.Rail(U,-511.,34.,33.,477.,16.,Sun,5);
        South.Rail(U+101.,-445.,35.,135.,133.,16.,Steel,1);
        for(int J=0;J<10;++J)South.Flat(U+101.,-500.+12.*J,36.,120.,8.,Sash);
        South.Rail(U+101.,-574.,37.,151.,12.,21.,Trim,5);
    }
    South.Rail(3524.,-557.,33.,674.,431.,34.,Sash,1);
    for(int J=0;J<19;++J)South.Flat(3524.,-757.+22.*J,34.,668.,19.,Steel,1);
    South.Rail(1915.,-403.,190.,520.,22.,177.,Steel,1);
    South.Rail(1915.,-424.,185.,511.,6.,169.,Milk,6);

    // SE 2828 Broadway, Columbia. Shell 913108 with the two stepped heights.
    FWall HMart(B,{-50540,-11917,0},{-54664,-11933,0});
    FWall North(B,{-50555,-8103,0},{-50540,-11917,0});
    HMart.Upper(-252.,3778.,11,14,2);
    HMart.Shop(1441.,2862.,-762.,-344.,TEXT("H MART"),Ink,Milk,688.,true);
    HMart.Rail(1441.,-268.,27.,2880.,64.,21.,Trim,5);
    HMart.Rail(1441.,-417.,155.,2863.,7.,6.,Ruby,1);
    HMart.Shop(3504.,1215.,-791.,-321.,TEXT(""),Sash,Milk,3660.,false);
    HMart.Rail(3504.,-278.,26.,1234.,23.,19.,Trim,5);
    FWall(B,{-50555,-8103,0},{-50545,-10768,0}).Upper(-252,3135,11,9,2);
    FWall(B,{-50545,-10768,0},{-50540,-11917,0}).Upper(-252,3778,11,4,2);
    North.Shop(3100.,1405.,-753.,-344.,TEXT("H MART"),Ink,Milk,-100.,true);
    North.Shop(1196.,2364.,-746.,-341.,TEXT(""),Sash,Milk,1520.,false);
    North.Rail(North.W*.5,-272.,27.,North.W,63.,23.,Trim,5);
    North.Rail(3100.,-417.,155.,1405.,7.,6.,Ruby,1);

    // NW 601 West 110th. Shell 757537. Business order matches the three
    // mapped frontage addresses (2841, 2843, 2847). Temporary scaffolding
    // came down in May 2025, per the June 3 West Side Rag report.
    FWall Shops(B,{-47453,-16516,0},{-44703,-16497,0});
    Shops.Upper(-297,3425,12,11,0);
    Shops.Shop(336.,650.,-715.,-351.,TEXT("PLAYA BOWLS"),FColor(39,112,123),Milk,330.,false);
    Shops.Shop(1216.,1071.,-700.,-351.,TEXT("CHIPOTLE"),FColor(88,56,39),Milk,1419.,false);
    Shops.Shop(2258.,960.,-674.,-351.,TEXT("FIVE GUYS"),Ruby,Milk,2347.,false);
    for(int I=0;I<10;++I)Shops.Rail(I*96.+1828.,-596.,22.,49.,20.,7.,I%2?Milk:Ruby);
    FWall Front(B,{-47435,-19191,0},{-47453,-16516,0});
    Front.Upper(-297,3425,12,10,0);
    Front.Shop(1000.,1967.,-711.,-348.,TEXT("601"),Sash,Milk,841.,false);
    Front.Shop(2329.,661.,-716.,-351.,TEXT("PLAYA BOWLS"),FColor(39,112,123),Milk,-500.,false);
    Front.Rail(840.,-413.,190.,472.,26.,185.,Sash,1);
    Front.Label(840.,-413.,192.,TEXT("601"),16.,84.,Milk);
    FWall Wing(B,{-47420,-21483,0},{-47431,-19810,0});
    Wing.Upper(-297,3425,12,6,0);
    Wing.Shop(Wing.W*.5,Wing.W-22.,-756.,-350.,TEXT(""),Sash,Milk,-500.,false);

    // SW 518811 is a one-storey retail shell. Tenancy was not verified.
    FWall Low(B,{-53181,-16535,0},{-50567,-16515,0});
    Low.Shop(Low.W*.5,Low.W-21.,-751.,-365.,TEXT(""),Sash,Milk,2190.,false);
    FWall Side(B,{-50567,-16515,0},{-50545,-19511,0});
    Side.Rail(Side.W*.5,-556.,13.,Side.W,562.,17.,FColor(162,93,69),7);
    for(int K=0;K<6;++K)Side.Rail(220.+K*501.,-554.,21.,81.,356.,16.,Trim,5);
    for(const FWall* Sheet:{&Low,&Side})
    {
        Sheet->Rail(Sheet->W*.5,-294.,25.,Sheet->W,72.,24.,FColor(154,91,67),7);
        Sheet->Rail(Sheet->W*.5,-256.,39.,Sheet->W+29,12.,39.,Trim,1);
    }
    B.Flush();
    B.Glazing=PreviousGlass;
}
