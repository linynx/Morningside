// Street exteriors only. World cm, X north, Y east. NYC building IDs
// 78844 / 58341, DA13 roof breaks & NOAA 2017 first returns. 114 St
// elevations follow the St. Luke's Hospital NRHP nomination (100003934,
// pp. 8–9, 16–19). The entrance axes use OSM 2764229398 and the bridge
// abutments. Openings, finishes, setbacks and facade lighting are estimates.
namespace SouthFront52
{
using FFace52=BroadwayFront50::FWall;
static const FColor Buff(186,161,132),Clay(166,139,113),Vein(186,179,163),Cream(224,211,183),
    Ash(123,119,110),Granite(118,111,103),Joint(73,73,70),Alloy(160,159,150),
    Dark(39,42,44),Warm(255,224,176),Marine(27,52,94),Mint(78,115,122),
    Lead(66,76,78),RedSlate(126,76,66),Ecru(211,181,141);
inline void Vent(const FFace52& W,double U,double Z,double D,double L,double H)
{
    W.Rail(U,Z,D,L,H,6.,Alloy,1);
    W.Flat(U,Z,D+1,L-6,H-4,Dark);
    for(double V=6;V<H-4;V+=6)W.Flat(U,Z-.5*H+V,D+2,L-8,2.,Ash,1);
}
// Vertical stone dividers and spandrels in the 1954 Clark street wings.
// Set the window backs on the structural plane. Project the surrounds
// outward so that low sun catches the window heads and jambs.
inline void ClarkBase(const FFace52& W,int Bays,double Top,bool Entry=false)
{
    const double Floor=Top-3.*354.;
    const double Field=W.W-62.,Pitch=Field/Bays,Mid=W.W*.5;
    W.Rail(Mid,Floor-335,14,W.W,670,16,Granite,5);
    W.Rail(Mid,Floor-27,24,W.W,25,25,Vein,5);
    W.Rail(Mid,(Top+Floor)*.5,15,W.W,Top-Floor,20,Vein,5);
    for(int K=0;K<=Bays;++K)
    {
        const double U=31+K*Pitch;
        W.Rail(U,(Top+Floor)*.5,40,18,Top-Floor,32,Cream,5);
        W.Flat(U+6,(Top+Floor)*.5,41,3,Top-Floor,Vein,5);
        if(K==Bays)continue;
        const double X=U+.5*Pitch;
        for(int J=0;J<3;++J)
        {
            const double Z=Floor+210.+354.*J;
            const double L=Pitch-25.;
            W.Flat(X,Z,16,L+7.,211.,Joint);
            W.Pane(X,Z,17,L,200,K%3?FColor(70,86,97):FColor(94,106,107));
            W.Flat(X,Z+3,18,L,5.,Dark,1);
            if((K+J*2)%5==0)W.Flat(X,Z+53,19,L-3,87,FColor(196,182,155),6);
            W.B.Glass49(W.P(X-L*.5,Z-100,20),W.P(X+L*.5,Z-100,20),
                        W.P(X+L*.5,Z+100,20),W.P(X-L*.5,Z+100,20));
            W.Rail(X,Z-106,26,L+7,12,14,Alloy,1);
            W.Flat(X,Z-185,16,L+6.,136.,(K+J)%3==1?Ash:FColor(152,146,133),5);
            if((K*3+J)%7==2)Vent(W,X,Z-160,22.,L-6,63);
        }
        if(Entry)continue;
        const double L=Pitch-15.;
        W.Rail(X,Floor-187,21,L+12,274,14,Cream,5);
        W.Pane(X,Floor-187,23,L,251,Mint);
        W.Flat(X,Floor-103,25,L,7,Alloy,1);
        W.Flat(X,Floor-187,25,5,251,Alloy,1);
        W.Rail(X,Floor-316,29,L+13,12,17,Vein,5);
    }
    W.Rail(Mid,Top-8,32,W.W+8,19,34,Cream,5);
}
inline void BrickRows(const FFace52& W,int Bays,int Rows,double Low,double High,int Salt,bool Paired=false)
{
    const double Pitch=(W.W-68.)/Bays,Step=(High-Low)/Rows;
    for(int J=0;J<Rows;++J)
    {
        const double Z=Low+(J+.51)*Step;
        for(int K=0;K<Bays;++K)
        {
            const int Q=K*53+J*79+K*J*7+Salt;
            const double U=34.+Pitch*(K+.5),L=FMath::Min(Pitch*.68,Paired?238.:128.);
            const double H=FMath::Min(194.,Step*.61);
            Quad51::Sash(W,U,Z,L,H,Q,Paired,true);
            if(Q%4<2)Vent(W,U,Z-H*.5-32.,10,L*.67,38);
        }
    }
    W.Rail(W.W*.5,High-6.,18,W.W+12.,14.,21.,Cream,5);
}
// Fixed exterior glazing. Keep the walls solid but let people pass under
// the projecting canopy. The fine lights are luminous soffit discs.
inline void Portal(const FFace52& W,const FSurveyRoads& Roads,double U,double Span,
                   double Depth,double Roof,const TCHAR* Title,const TCHAR* Number,bool Blue)
{
    const FVector Foot=W.P(U,0,32.);
    const double Ground=Roads.Height(Foot.X,Foot.Y)+6;
    const double Gap=Roof-Ground-71.,M=Ground+Gap*.5;
    const auto Face=Blue?Marine:Dark;
    W.Rail(U,M,24,Span,Gap+12,27,Dark,1,true);
    const int Count=Span>820.?10:6;
    const double Step=Span/Count;
    for(int K=0;K<Count;++K)
    {
        const double X=U+Step*(.5+K-.5*Count);
        W.Flat(X,M,25,Step-5,Gap-8,K%4?Mint:Lead,2);
        W.Flat(X,Ground+110,26,Step-6,21,Vein);
        W.Flat(X,Roof-116,26,Step-8,64,K%4?FColor(163,158,133):Warm,6);
        W.B.Glass49(W.P(X-Step*.5,Ground,27),W.P(X+Step*.5,Ground,27),
                    W.P(X+Step*.5,Ground+Gap,27),W.P(X-Step*.5,Ground+Gap,27));
        W.Rail(X-Step*.5,M,34,6,Gap,13,Alloy,1);
        W.Rail(X,Ground+13,33,Step,24,9,Alloy,1);
        if(K==Count/2||K==Count/2-1)W.Rail(X,Ground+85,34,Step,6,11,Alloy,1);
    }
    for(double S:{-1.,1.})W.Rail(U+S*(Span*.5+15),M,46,31,Gap+15,47,Vein,5,true);
    W.Rail(U,Roof-76,42,Span+4,9,26,Alloy,1);
    W.Rail(U,Roof-32,Depth,Span+98,62,Depth+5,Face,1,true);
    W.Rail(U,Roof,Depth+3,Span+106,7,Depth+10,Alloy,1);
    W.Rail(U,Roof-64,Depth+1,Span+101,4,Depth+6,Alloy,1);
    if(*Title)W.Label(U,Roof-31,Depth+1.2,Title,Blue?36:30,Span-85,Warm);
    if(*Number)W.Label(U+Span*.5-3,Roof-31,Depth+1.4,Number,21,60,Warm);
    for(int I=-2;I<=2;++I)
    {
        const auto P=W.P(U+I*Span*.19,Roof-67,Depth*.72);
        W.B.Rod(P,P-FVector(0,0,2.5),9,Warm,false,6,10);
    }
    W.B.Lamp(W.P(U,Roof-81,Depth*.7),9.f,355.f,Warm,128.f);
}
// The 1971 street elevation reads as eight strips, 1 + 2 + 2 + 2 + 1.
// Narrow metal spandrels sit between the glazing, behind pale stone reveals.
inline void Research(const FFace52& W,const FSurveyRoads& Roads)
{
    const double Mid=W.W*.5;
    for(int K=0;K<16;++K)
    {
        const double X=W.W/16.*(K+.5);
        W.Rail(X,-55,14,W.W/16.-2,614,16,K%3?Granite:Ash,5);
        for(double Z:{-49.,96.})W.Flat(X,Z,15,W.W/16.,1.7,Joint);
        if(K==2||K==3||K==4||K==12||K==13)continue;
        W.Rail(X,62.,22.,148.,208.,14.,Vein,5);
        W.Pane(X,62.,24.,135.,194.,Mint);
        W.Rail(X,62.,28.,5.,194.,8.,Alloy,1);
        W.Flat(X,119.,29.,135.,6.,Alloy,1);
        W.Rail(X,-42.,31.,157.,10.,12.,Cream,5);
    }
    Portal(W,Roads,700,487,96,249,TEXT("Mount Sinai Morningside"),TEXT(""),false);
    Portal(W,Roads,2600,352,82,249,TEXT("Service and Research"),TEXT(""),false);
    W.Rail(Mid,262,28,W.W,24.,34.,Vein,5);
    static constexpr double PanelAxes[]={.070,.222,.307,.458,.542,.693,.778,.930};
    for(int K=0;K<8;++K)
    {
        const double U=PanelAxes[K]*W.W,L=238.;
        W.Flat(U,2039.,1,L,3502,Joint,1);
        for(int I=0;I<12;++I)
        {
            const double Base=288.+I*349.;
            const double H=I==6?107.:191.,Z=Base+278.-.5*H;
            if(I<10)W.Flat(U,Base+173.,1.4,L-6,345,I%3?FColor(126,130,123):Alloy,1);
            Quad51::Sash(W,U,Z,L-16,H,7+K*67+I*23,true,true);
            if((I*17+K)%13==6)Vent(W,U,Z,15.,L-28,H-12);
            if(I<10)W.Rail(U,Base+326.,12.,L,5,10,Alloy,1);
        }
        for(double S:{-1.,1.})W.Rail(U+S*L*.5,2040,21,15,3504,22,Vein,5);
        W.Rail(U,3794,22,L+15,18,23,Cream,5);
    }
    W.Rail(Mid,4559,16,W.W+12,16,18,Vein,5);
}
// Chapel rear, Flagg 1896. Model the round-headed stained-glass opening,
// marble cross, side pilasters and pediment rather than a flat decal.
inline void Chapel(const FFace52& W,const FSurveyRoads& Roads)
{
    const double U=W.W*.5;
    auto Ring=[&](double X,double Z,double D,double R,double T,FColor Tint,bool Full=false,int M=5)
    {
        const int Steps=Full?32:24;
        for(int K=0;K<Steps;++K)
        {
            auto Point=[&](int J,double Rad)
            {
                const double A=UE_DOUBLE_PI*(Full?2.:1.)*J/Steps;
                return W.P(X+Rad*FMath::Cos(A),Z+Rad*FMath::Sin(A),D);
            };
            W.B.Quad(Point(K,R),Point(K,R+T),Point(K+1,R+T),Point(K+1,R),Tint,false,M);
        }
    };
    auto Arch=[&](double X,double Z,double D,double R,double H,FColor Tint,int M)
    {
        W.Flat(X,Z-H*.5,D,R*2,H,Tint,M);
        for(int K=0;K<32;++K)
        {
            const double A=UE_DOUBLE_PI*K/32.,A1=UE_DOUBLE_PI*(K+1)/32.;
            W.B.Face(W.P(X,Z,D),W.P(X+R*FMath::Cos(A),Z+R*FMath::Sin(A),D),
                     W.P(X+R*FMath::Cos(A1),Z+R*FMath::Sin(A1),D),nullptr,Tint,0,M);
        }
    };
    auto Pediment=[&](double X,double Base,double D,double Half,double Rise)
    {
        W.B.Face(W.P(X-Half,Base,D),W.P(X+Half,Base,D),W.P(X,Base+Rise,D),nullptr,Ecru,0,7);
        W.Rail(X,Base,D+7,Half*2+18,28,24,Cream,5);
        for(double S:{-1.,1.})
        {
            const auto A=W.P(X+S*Half,Base,D+9),Q=W.P(X,Base+Rise,D+9);
            W.B.Rod(A,Q,13,Cream,false,5,6);
            W.B.Rod(A+FVector(0,0,13),Q+FVector(0,0,13),7,Lead,false,1,5);
        }
    };
    W.Rail(U,21,12,W.W,203,13,Granite,5);
    for(double Z:{128.,794.,2114.,2461.})
    {
        W.Rail(U,Z,38,W.W+36,32,40,Cream,5);
        W.Rail(U,Z-23,27,W.W+20,15,28,Vein,5);
    }
    for(double S:{-1.,1.})
    {
        W.Rail(U+S*(U-76),1440.,24.,128.,1260,26,Ecru,7);
        for(double Z:{835.,2068.})W.Rail(U+S*(U-76),Z,45.,150.,46.,42.,Cream,5);
        for(int J=0;J<6;++J)
        {
            const double Z=J==5?2285.:J==0?271.:209.+J*414.;
            const double X=U+S*828;
            Quad51::Sash(W,X,Z,145.,223.,J*5+(S<0?9:4),false,true);
            W.Rail(X,Z+122,22,183,23,23,Cream,5);
        }
    }
    const double StepZ=Roads.Height(W.Start.X,W.Start.Y-U)+7;
    for(int K=-1;K<=1;++K)
    {
        const double X=U+K*333.,L=K?161.:304.,H=316.-StepZ;
        W.Rail(X,StepZ+H*.5,22,L,H,24,Joint,1,true);
        for(double S:{-1.,1.})
        {
            W.Rail(X+S*(L*.5+19.),StepZ+H*.5,53,40,H+15,58,Cream,5,true);
            W.Rail(X+S*(L*.5+19.),311.,59,54,27,48,Vein,5);
            W.Flat(X+S*L*.236,StepZ+H*.44,24,L*.435,H*.82,Lead,1);
            W.Flat(X+S*L*.236,StepZ+H*.582,25,L*.36,H*.39,Mint,2);
            W.Rail(X+S*8,StepZ+103.,32.,4,45,9,Alloy,1);
        }
        W.Rail(X,303,38,L,23,21,Vein,5);
    }
    Arch(U,309.,23.,154.,16.,Dark,1);
    Ring(U,309.,25.,154.,29.,Cream);
    W.Rail(U,461.,39.,53.,73.,28.,Vein,5);
    W.Rail(U,491.,58.,884.,32.,62.,Cream,5);
    W.Rail(U,578.,31.,689.,159.,34.,Clay,7);
    W.Rail(U,580.,44.,22.,138.,18.,Cream,5);
    W.Rail(U,609.,44.,110.,21.,18.,Cream,5);
    Pediment(U,664,40.,388.,92.);
    constexpr double Spring=1314.,R=405.;
    Arch(U,Spring,8.,R,430.,Dark,1);
    Ring(U,Spring,11.,R+1,56.,Clay, false,7);
    Ring(U,Spring,17.,R-6,22.,Cream);
    Ring(U,Spring,18.,R+56,12.,Vein);
    for(double S:{-1.,1.})
    {
        W.Rail(U+S*(R+32.),1099,23.,57.,431.,25.,Clay,7);
        W.Rail(U+S*(R+32.),Spring,35.,85.,31.,35.,Cream,5);
    }
    for(int I=-6;I<=6;++I)
    {
        for(int J=0;J<15;++J)
        {
            const double X=I*61.,Z=921.+J*53.;
            if(FMath::Square(FMath::Abs(X)+28.)+FMath::Square(FMath::Max(0.,Z+26-Spring))>R*R)continue;
            const int Key=(17*I+11*J+511)%19;
            const FColor Tone=Key%5==1?FColor(135,87,54):Key%5==3?FColor(51,91,105):
                Key%5==2?FColor(115,51,55):Key%5==4?FColor(63,77,103):FColor(98,96,75);
            W.Flat(U+X,Z,10.,56.,48.,Tone,Key%3?6:2);
        }
    }
    for(int I=-1;I<=1;++I)
    {
        const double X=U+I*255.;
        W.Rail(X,1100,15,9,416,6,Dark,1);
        Ring(X,1140,18.,85.,12.,Dark,true,1);
        Ring(X,1140,19.,78.,6.,Vein,true,5);
        Quad51::Sash(W,X,1924.,154.,204.,10+I,true,true);
        Quad51::Sash(W,X,2286.,171.,212.,15-I,true,true);
        Ring(U+I*171.,1433.,15.,59.,10.,Dark,true,1);
    }
    W.Rail(U,1782.,38,1118,31,41,Cream,5);
    W.Rail(U,875.,44,1151,36,48,Vein,5);
    for(int I=0;I<61;++I)W.Rail((I+.5)*W.W/61.,2423.,31,17,30,24,Cream,5);
    // Projecting three-light dormer. Sloping walls meet the roof plane.
    W.Rail(U,2707,18.,1230.,462.,425.,Ecru,7);
    for(int I=-1;I<=1;++I)
    {
        const double X=U+I*351;
        Arch(X,2730.,23.,121.,206.,Mint,2);
        Ring(X,2730.,34.,121.,23.,Cream);
        for(double S:{-1.,1.})W.Rail(X+S*132.5,2627.,35.,23.,207.,24.,Cream,5);
        for(int J=-3;J<=3;++J)W.Flat(X+J*30,2664.,24.,3.,271.,Vein,1);
        for(int J=0;J<9;++J)W.Flat(X,2540.+29.*J,25.,197.,3.,Vein,1);
        for(int J=-4;J<=4;++J)W.Rail(X+J*26.,2550.,50.,12.,86.,20.,Cream,5);
        W.Rail(X,2592.,56.,259.,12.,27.,Cream,5);
    }
    Pediment(U,2925,36.,654.,185.);
}
} // namespace SouthFront52
// X north Y east. Street perimeter in survey centimetres; split the old
// 58 m extrusion into measured cross-arms, pavilions and roof setbacks.
inline void South52(FBuilder& B,const FSurveyRoads& Roads)
{
    using namespace SouthFront52;
    B.Flush();
    const int StartTris=B.Triangles;
    auto NorthFace=[&](double X,double W,double E){return FFace52(B,{X,E,0},{X,W,0});};
    auto SouthFace=[&](double X,double W,double E){return FFace52(B,{X,W,0},{X,E,0});};
    auto WestFace=[&](double Y,double S,double N){return FFace52(B,{N,Y,0},{S,Y,0});};
    auto EastFace=[&](double Y,double S,double N){return FFace52(B,{S,Y,0},{N,Y,0});};
    auto Mass=[&](double W,double E,double S,double N,double Top,FColor C,double Lo=-630.)
    {
        B.Box({(N+S)*.5,(W+E)*.5,(Top+Lo-9.)*.5},{N-S,E-W,Top-Lo-9},C,true,7);
        B.Box({(N+S)*.5,(W+E)*.5,Top-4.5},{N-S+3,E-W+3,9},Lead,true,5);
    };
    auto Equipment=[&](double W,double E,double S,double N,double Low,double Top)
    {
        B.Box({(N+S)*.5,(E+W)*.5,(Top+Low)*.5},{N-S,E-W,Top-Low},Ash,true,1);
        B.Box({(N+S)*.5,(E+W)*.5,Top},{N-S+7,E-W+7,8},Lead,false,1);
        const auto Edge=NorthFace(N,W,E);
        for(double Z=Low+18.;Z<Top-8.;Z+=19.)Edge.Rail(Edge.W*.5,Z,9,Edge.W-10,7,13,Alloy,1);
        for(double X=S+10;X<N;X+=139)B.Box({X,W-3,(Top+Low)*.5},{8,10,Top-Low},Vein,false,1);
    };
    // Amsterdam Avenue and W 114. The two four-storey wings of Clark
    // return around the corner; only the narrow central arm is nine high.
    Mass(15033,15775,-20070,-17992,1266,Buff);
    Mass(15775,17126,-20070,-17768,3100,Buff);
    Mass(17126,18547,-20070,-18015,1329,Buff);
    Mass(14802,15735,-21570,-20070,3117,Buff);
    Mass(15735,17135,-21570,-20070,3870,Buff);
    Mass(17135,19700,-21570,-20070,3468,Clay);
    Equipment(16252,17123,-20065,-18284,3100,3442);
    Equipment(15785,16332,-18090,-17774,3100,3480);
    Equipment(17140,19010,-21563,-20078,3468,4250);
    Equipment(19094,19700,-20694,-20070,3468,4151);
    ClarkBase(NorthFace(-17992,15033,15775),4,1266.);
    ClarkBase(WestFace(15033,-20070,-17992),13,1266.);
    ClarkBase(NorthFace(-18015,17126,18547),8,1329.,true);
    ClarkBase(WestFace(15775,-17992,-17768),1,1266.);
    ClarkBase(EastFace(17126,-18015,-17768),1,1329.);
    const auto ACC=NorthFace(-17768,15775,17126);
    const auto Right=NorthFace(-18015,17126,18547);
    ClarkBase(ACC,7,1271.,true);
    const double ACCAt=17126.-16765.;
    Portal(ACC,Roads,ACCAt,545.,165.,194.,TEXT("Ambulatory Care Center"),TEXT("440"),true);
    // A continuous return of silver-framed panes along the two bridge feet.
    auto GlazedBase=[&](const FFace52& F,double U0,double U1,int Count,double Head)
    {
        const double Pitch=(U1-U0)/Count;
        for(int I=0;I<Count;++I)
        {
            const double U=U0+(I+.5)*Pitch;
            const auto P=F.P(U,0,30);
            const double Low=Roads.Height(P.X,P.Y)+42.,Height=Head-Low;
            F.Rail(U,Low-36,23,Pitch-2,77,10,Granite,5);
            F.Pane(U,Low+Height*.5,20,Pitch-6,Height,I%4==1?Lead:Mint);
            B.Glass49(F.P(U-Pitch*.5,Low,21),F.P(U+Pitch*.5,Low,21),
                      F.P(U+Pitch*.5,Head,21),F.P(U-Pitch*.5,Head,21));
            F.Rail(U-Pitch*.5,Low+Height*.5,28,7,Height+4,15,Alloy,1);
            F.Rail(U,Head-70,28,Pitch,7,15,Alloy,1);
            F.Flat(U,Low+73,24,Pitch-6,24,Vein,5);
        }
    };
    GlazedBase(ACC,677,1324,5,157);
    GlazedBase(Right,23,1398,11,204);
    BrickRows(ACC,5,5,1271.,3098.,17,false);
    BrickRows(WestFace(15775,-20070,-17768),8,5,1266,3098,18);
    BrickRows(EastFace(17126,-20070,-17768),8,5,1329,3098,22);
    const auto Entry=WestFace(14802,-21570,-20070);
    ClarkBase(Entry,6,1613,true);
    BrickRows(Entry,3,4,1613,3116,19);
    Portal(Entry,Roads,819.,1241,296.,163.,TEXT("Mount Sinai Morningside"),TEXT(""),false);
    for(int K=0;K<3;++K)
    {
        const double X=336.+K*483.;
        for(int J=0;J<2;++J)
        {
            const auto L=Entry.P(X,147.,282.-J*110.);
            B.Box(L-FVector(0,0,55),{7,7,108},Dark,false,1);
            B.Rod(L-FVector(0,0,105),L-FVector(0,0,118),7,Warm,false,6);
        }
    }
    BrickRows(NorthFace(-20070,14802,15775),3,5,1266,3115,13,true);
    BrickRows(SouthFace(-21570,14802,15735),3,5,1257,3115,14,true);
    // South return to W 113. Follow the recessed street line from Clark
    // to the lower connecting piece and then to the Stuyvesant wing.
    Mass(15043,15734,-23626,-21570,1257,Buff);
    Mass(15734,17098,-23888,-21570,3072,Buff);
    Mass(17098,17814,-23676,-21570,1253,Buff);
    Mass(17814,18745,-23346,-21570,923,Vein);
    Equipment(16251,17094,-23260,-21572,3072,3448);
    ClarkBase(WestFace(15043,-23626,-21570),12,1257);
    ClarkBase(SouthFace(-23626,15043,15734),4,1257);
    ClarkBase(SouthFace(-23676,17098,17814),4,1253);
    const auto SouthClark=SouthFace(-23888,15734,17098);
    ClarkBase(SouthClark,7,1257,true);
    Portal(SouthClark,Roads,SouthClark.W*.5,1152,224.,175.,TEXT(""),TEXT("443"),false);
    SouthClark.Rail(SouthClark.W*.5,146.,225,1192,52,2,FColor(169,26,36),1);
    SouthClark.Label(SouthClark.W*.5,146.,227,TEXT("EMERGENCY"),41.,880.,Warm);
    BrickRows(SouthClark,5,5,1257,3068,8);
    BrickRows(WestFace(15734,-23888,-21570),8,5,1257,3068,9);
    BrickRows(EastFace(17098,-23888,-21570),8,5,1257,3068,14);
    BrickRows(SouthFace(-23346,17814,18745),4,3,-190,921,8,true);
    Mass(18745,21112,-23346,-21570,3048,Buff);
    Mass(19020,21756,-23898,-22640,2710,Buff);
    BrickRows(WestFace(18745,-23346,-21570),6,6,924,3046,19);
    const auto Stuy=SouthFace(-23898,19020,21756);
    GlazedBase(Stuy,55,2680,14,141);
    BrickRows(Stuy,8,7,153,2708,26,true);
    for(int J=0;J<7;++J)
    {
        const double Z=156.+J*365.;
        Stuy.Rail(1368.,Z,31.,2739.,16.,34.,Vein,5);
        Stuy.Rail(1368.,Z+305,23.,2739.,11.,25.,Vein,5);
    }
    BrickRows(EastFace(21756,-23898,-22640),4,8,-170,2708,5,true);
    BrickRows(EastFace(21112,-22640,-21570),4,8,-176,3048,21,true);
    // Service and Research. The roof fan decks rise behind a lower
    // parapet, so the tower reads at different heights from each sidewalk.
    Mass(18547,21748,-20140,-17748,4563,Clay);
    Mass(18547,21748,-20140,-18455,5495,Clay,4563.);
    Mass(19700,20065,-21510,-20140,4899,Clay);
    Mass(20065,20718,-21022,-20140,4603,Buff);
    Mass(20065,21112,-21570,-21022,3465,Buff);
    Equipment(18780,19786,-20068,-19200,5495,6094);
    Equipment(19790,20740,-19956,-19432,5495,6037);
    Equipment(19895,21400,-19102,-18600,5495,6004);
    Equipment(18890,19374,-18418,-18072,4563,4900);
    const auto Main=NorthFace(-17748,18547,21748);
    Research(Main,Roads);
    const auto Rear=NorthFace(-18455,18547,21748);
    BrickRows(Rear,8,1,4571,4985,37,true);
    for(int K=0;K<9;++K)Vent(Rear,200.+K*350,5208,11,287,184);
    BrickRows(WestFace(18547,-20070,-17748),5,9,1329,4563,31,true);
    BrickRows(SouthFace(-20140,20718,21748),4,6,3110,5459,9);
    // The blank eastern firewall has a single high-level opening.
    Quad51::Sash(EastFace(21748,-20140,-17748),1204,4290,148,173,46,false,true);
    // Chapel Pavilion and the short link to the earlier administration block.
    Mass(21748,24039,-19491,-17740,2486,Ecru);
    const auto Front=NorthFace(-17740,21748,24039);
    Chapel(Front,Roads);
    const FVector A(-17740,21748,2486),D(-19491,21748,2486);
    const FVector L(-18155,22147,3250),H(-19112,22147,3250);
    const FVector V(0,2291,0),R(0,1493,0);
    B.Quad(A,L,L+R,A+V,RedSlate,true,5);
    B.Quad(D,H,L,A,RedSlate,true,5);
    B.Quad(D+V,H+R,H,D,RedSlate,true,5);
    B.Quad(A+V,L+R,H+R,D+V,RedSlate,true,5);
    B.Quad(L,H,H+R,L+R,Lead,true,1);
    for(int K=0;K<=20;++K)
    {
        const double P=K/20.;
        B.Rod(A+V*P,L+R*P,3.,Lead,false,1,5);
        B.Rod(D+V*P,H+R*P,3.,Lead,false,1,5);
    }
    for(double E:{21912.,23881.})
    {
        Mass(E-60,E+60,-19261,-19167,3343,Buff,2675);
        B.Box({-19214,E,3343},{118,142,21},Vein,false,5);
    }
    BrickRows(EastFace(24039,-19491,-17740),5,6,55,2470,28,true);
    Mass(24039,24687,-19750,-18510,620,Granite);
    Mass(22116,24485,-20140,-19491,2832,Ecru);
    Mass(21112,24691,-21712,-20140,3021,Ecru);
    Mass(22278,23580,-22335,-21712,3018,Ecru);
    Mass(22572,23122,-22821,-22335,688,Vein);
    Mass(22385,23383,-22117,-21153,3964,RedSlate,3017);
    Mass(23895,24046,-19623,-19242,4212,Ecru);
    B.Box({-19432,23970,4209},{412,169,27},Vein,false,5);
    Equipment(21803,22313,-20862,-20480,3021,3419);
    Equipment(24041,24636,-19685,-19107,620,829);
    const auto Original=SouthFace(-22335,22278,23580);
    BrickRows(Original,4,6,718,3006,9,true);
    for(const auto& F:{SouthFace(-21712,21112,22278),SouthFace(-21712,23580,24691)})
    {
        BrickRows(F,4,7,-95,3006,38,true);
        for(int J=0;J<7;++J)F.Rail(F.W*.5,295+J*444.,32.,F.W+12.,21.,35.,Cream,5);
    }
    Portal(SouthFace(-22821,22572,23122),Roads,275.,347.,93.,283.,TEXT(""),TEXT(""),false);
    BrickRows(WestFace(22278,-22335,-21712),2,7,57,3005,36,true);
    BrickRows(EastFace(23580,-22335,-21712),2,7,57,3005,49,true);
    B.Flush();
    UE_LOG(LogTemp,Display,TEXT("South52 Clark, Research, Chapel and 113 St return triangles=%d"),B.Triangles-StartTris);
}
