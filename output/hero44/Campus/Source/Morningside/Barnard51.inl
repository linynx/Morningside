// The Quad, west side of Broadway, north of W 116. World cm, X north.
// NYC footprints 1302529 (Reid), 825737 (Brooks), 525841 (Hewitt) and
// 565085 (Sulzberger). The last polygon includes BOTH low wings and tower.
// Outside planes, parapets and plant enclosures informed by the 2017 NOAA
// first returns on 992232. Bays, cornice profiles and finishes are estimates.
// See barnard.edu/reslife/housing-options/{reid,brooks,hewitt,sulz-tower}.
// The four original, disconnected shells have a clear margin on all sides.
inline bool ReplaceBarnard51(const FVector& A,const FVector& B,const FVector& C)
{
    auto InQuad=[](const FVector& P)
    {
        return P.X>=1324.&&P.X<=7510.&&P.Y>=-22520.&&P.Y<=-16388.;
    };
    return InQuad(A)&&InQuad(B)&&InQuad(C);
}

namespace Quad51
{
using FFront=BroadwayFront50::FWall;
static const FColor Clay(143,68,53),Umber(118,58,46),Clinker(156,84,66),Cut(196,180,153),
    Cap(216,202,175),Joint(109,96,82),ZincRoof(66,81,85),Verdigris(82,131,120),
    Bronze(54,51,48),Recess(32,35,34),Linen(211,202,176),Frame(106,102,89);

// True reveals. The back of the glazing is flush with the structural wall.
// All projecting window parts sit between the panes and the masonry face.
inline void Sash(const FFront& Wall,double U,double Z,double L,double H,int Seed,bool Paired,bool Front)
{
    const double V=H*.5,A=L*.5;
    const int Grey=68+(Seed%19)*2;
    const bool Warm=Seed%13==3||Seed%17==5;
    const FColor Mull=Paired?Bronze:Frame;
    Wall.Flat(U,Z,1.8,L+5.,H+5.,Recess);
    Wall.Flat(U,Z,2.6,L,H,Warm?FColor(186,158,114):FColor(Grey-24,Grey-9,Grey),Warm?6:2);
    if(Seed%5==2||Seed%5==3)
    {
        const double Drop=H*(.22+.041*(Seed%15));
        Wall.Flat(U,Z+V-Drop*.5,3.3,L-2.,Drop,Seed%2?Linen:FColor(147,148,134));
        Wall.Flat(U,Z+V-Drop,4.0,L-2.,3.,Frame,1);
    }
    if(Seed%7==1||Warm)
    {
        const double Side=Seed%2?1.:-1.;
        for(int J=0;J<5;++J)
            Wall.Flat(U+Side*(A-L*(J+.5)*.056),Z,4.5,L*.057,H-5.,
                J%2?FColor(141,134,119):Linen,Warm?6:0);
    }
    Wall.B.Glass49(Wall.P(U-A,Z-V,6),Wall.P(U+A,Z-V,6),Wall.P(U+A,Z+V,6),Wall.P(U-A,Z+V,6));
    auto& Vertices=Wall.B.Parts[4].ProcVertexBuffer;
    if(Vertices.Num()>=4)
    {
        const int Axis=FMath::Abs(Wall.N.X)>.5?1:2;
        const bool Mirror=(Axis==1?Wall.R.Y:Wall.R.X)<0.;
        for(int K=0;K<4;++K)
        {
            auto& Vertex=Vertices[Vertices.Num()-4+K];
            Vertex.UV1=FVector2D(((K==1||K==2)!=Mirror)?1.:0.,K<2?0.:1.);
            Vertex.UV2=FVector2D(FMath::Frac(Seed*.086735),double(Axis));
        }
    }
    for(double S:{-1.,1.})
    {
        Wall.Rail(U+S*(A-2.5),Z,12.,5.,H,10.,Mull,1);
        Wall.Flat(U,Z+S*(V-2.5),12.,L,5.,Mull,1);
    }
    Wall.Rail(U,Z+(Paired?-H*.135:0.),13.,L,5.,8.,Mull,1);
    if(Paired)Wall.Rail(U,Z,13.,6.,H,8.,Mull,1);
    if(Front)
    {
        if(!Paired)Wall.Flat(U,Z,13.6,2.5,H-5.,Frame,1);
        if(H>174.)Wall.Flat(U,Z+H*.265,13.6,L-5.,2.5,Frame,1);
        Wall.Flat(U,Z-V+7.,13.,L-9.,2.,Linen);
    }
    Wall.Rail(U,Z-V-4.,29.,L+19.,9.,30.,Cut,5);
}

// Mullioned brick bays at the Broadway corner. The horizontal setbacks
// picked up by the laser scan recur at about 5.6, 8.6, 11.6 and 14.6 m.
inline void Modern(const FFront& Wall,int Bays,bool Late,bool Front,bool Top=false)
{
    const FColor Red=Late?Umber:Clay;
    const double Pitch=Wall.W/Bays;
    const double Base=Top?2620.:0.,Deck=Top?5330.:2620.;
    const int Rows=Top?9:8;
    const double Gap=Top?301.:296.;
    const double Sill=Deck-Rows*Gap;
    if(!Top)
    {
        Wall.Rail(Wall.W*.5,-92.,18.,Wall.W,504.,20.,Joint,5);
        Wall.Rail(Wall.W*.5,161.,27.,Wall.W,22.,31.,Cut,5);
        for(int K=0;K<Bays;++K)
        {
            const double U=Pitch*(K+.5);
            if(Front)
            {
                Wall.Rail(U,73.,24.,Pitch-3.,150.,17.,Cut,5);
                Wall.Flat(U,92.,25.,Pitch*.53,65.,Bronze,1);
                for(int I=0;I<7;++I)Wall.Flat(U,63.+I*9.,26.,Pitch*.53,3.,Frame,1);
            }
        }
    }
    for(int K=0;K<=Bays;++K)
    {
        double T=Pitch*(Late?.31:.25);
        const bool Outer=K==0||K==Bays;
        if(Outer)T*=.5;
        const double U=K*Pitch+(K==0?.5*T:K==Bays?-.5*T:0.);
        const double Start=Top?Base:173.;
        Wall.Rail(U,(Deck+Start)*.5,22.,T,Deck-Start,24.,K%4==1?Clinker:Red,7);
        if(Late&&!Outer)Wall.Rail(U,(Start+Deck)*.5,28.,T*.7,Deck-Start,12.,Red,7);
    }
    for(int J=0;J<Rows;++J)
    {
        const double Floor=Sill+J*Gap;
        const double H=Top?174.:J?171.:231.;
        const double Z=Floor+Gap-H*.5-32.;
        if(!Late&&!Top)Wall.Rail(Wall.W*.5,Floor+Gap-2.,24.,Wall.W+3.,8.,26.,Cut,5);
        for(int K=0;K<Bays;++K)
        {
            const double U=Pitch*(K+.5),L=Pitch*(Late?.69:.75);
            const int Seed=(K*61+J*97+K*J*47+Bays*13+(Late?73:0))%269;
            const double Bottom=J?Floor:Top?Base:173.;
            Wall.Rail(U,(Bottom+Z-H*.5)*.5,19.,L,Z-H*.5-Bottom,22.,Late?Red:Clinker,7);
            Wall.Rail(U,Floor+Gap-17.,19.,L,30.,21.,Red,7);
            Sash(Wall,U,Z,L,H,Seed,true,Front);
            if(!Top&&J==0&&Front)
            {
                for(int Bar=-4;Bar<=4;++Bar)Wall.Rail(U+Bar*L*.099,Z,27.,2.4,H,3.,Bronze,1);
                for(double S:{-1.,1.})Wall.Rail(U,Z+S*H*.36,28.,L,4.,5.,Bronze,1);
            }
        }
    }
    Wall.Rail(Wall.W*.5,Deck-12.,32.,Wall.W+9.,12.,33.,Cut,5);
    Wall.Rail(Wall.W*.5,Deck+8.,34.,Wall.W+16.,26.,38.,Late?ZincRoof:Verdigris,1);
    Wall.Rail(Wall.W*.5,Deck+22.,39.,Wall.W+19.,6.,40.,Verdigris,1);
}

// A segmented semicircular brick arch with real intrados, imposts and a
// projecting keystone. The fanlight closes the space above the sash.
inline void Fanlight(const FFront& Wall,double U,double Z,double Radius)
{
    const int Segments=15;
    auto Arc=[&](int K,double R,double D)
    {
        const double A=K*UE_DOUBLE_PI/Segments;
        return Wall.P(U+FMath::Cos(A)*R,Z+FMath::Sin(A)*R,D);
    };
    for(int K=0;K<Segments;++K)
    {
        const bool Centre=K==Segments/2;
        const FColor C=Centre?Cap:K%2?Cut:FColor(184,168,144);
        const double H=Centre?29.:18.,Depth=Centre?37.:30.;
        const auto A=Arc(K,Radius,Depth),B=Arc(K+1,Radius,Depth);
        const auto C0=Arc(K,Radius+H,Depth),D=Arc(K+1,Radius+H,Depth);
        Wall.B.Quad(A,C0,D,B,C,false,5);
        Wall.B.Quad(A,B,Arc(K+1,Radius,6.),Arc(K,Radius,6.),Joint,false,5);
        Wall.B.Quad(C0,Arc(K,Radius+H,16.),Arc(K+1,Radius+H,16.),D,C,false,5);
        const FVector P=Wall.P(U,Z,5.);
        Wall.B.Face(P,Arc(K,Radius,5.),Arc(K+1,Radius,5.),nullptr,Recess,0,2);
        if(K%3==0&&K>0)Wall.B.Rod(Wall.P(U,Z,12.),Arc(K,Radius,12.),1.6,Frame,false,1,5);
    }
    Wall.Rail(U,Z,20.,2.*Radius+2.,7.,19.,Bronze,1);
    for(double S:{-1.,1.})Wall.Rail(U+S*(Radius+10.),Z,33.,32.,11.,30.,Cap,5);
}

inline void Eaves(const FFront& Wall,double Top)
{
    for(int K=0;K<3;++K)
        Wall.Rail(Wall.W*.5,Top-46.+K*12.,32.+11.*K,Wall.W+48.+15.*K,12.,39.+11.*K,K==1?Joint:Cut,5);
    const int Teeth=FMath::RoundToInt(Wall.W/41.);
    for(int K=0;K<Teeth;++K)
        Wall.Rail(Wall.W*(K+.5)/Teeth,Top-26.,63.,17.,22.,28.,Cap,5);
    Wall.Rail(Wall.W*.5,Top-7.,72.,Wall.W+100.,15.,74.,Cap,5);
    Wall.Rail(Wall.W*.5,Top+5.,79.,Wall.W+106.,9.,82.,Verdigris,1);
}

// Brooks and Hewitt have a pitched metal roof over an occupied attic,
// contrasting with the flat parapet of the 1961 Reid extension.
inline void Classic(const FFront& Wall,int Bays,bool Front,bool Dormers)
{
    const double Pitch=Wall.W/Bays;
    const double Top=2435.;
    const double Half=Wall.W*.5;
    const int Courses=7;
    const double Step=311.;
    const double Base=Top-Step*Courses-59.;
    Wall.Rail(Half,-155.,18.,Wall.W,560.,19.,Joint,5);
    for(int J=0;J<3;++J)
    {
        for(int K=0;K<Bays*2;++K)
            Wall.Rail(Pitch*(K+.5)*.5,41.+54.*J,24.,Pitch*.5-2.,52.,25.,(J+K)%3==0?Cap:Cut,5);
    }
    Wall.Rail(Half,185.,34.,Wall.W+9.,25.,35.,Cap,5);
    for(int K=0;K<Bays;++K)
    {
        const double U=(K+.5)*Pitch;
        const double L=FMath::Min(143.,Pitch*.57);
        const double Pier=(Pitch-L)*.5;
        for(double S:{-1.,1.})
        {
            Wall.Rail(U+S*(L+Pier)*.5,1250.,18.,Pier,2110.,19.,K%3?Clay:Clinker,7);
            Wall.Rail(U+S*(L+Pier)*.5,523.,24.,Pier,652.,25.,Cut,5);
            if(Front)
                for(double H=245.;H<836.;H+=48.)
                    Wall.Flat(U+S*(L+Pier)*.5,H,25.,Pier,2.,Joint);
        }
        for(int J=0;J<Courses;++J)
        {
            const double F=Base+J*Step;
            const int Seed=(K*K*73+K*7+J*11+K*J*13+Bays)%277;
            const bool Arch=J==1;
            const bool Rusticated=J<2;
            const double H=Arch?154.:J==0?180.:196.,Z=F+(Arch?128.:166.);
            const double Tail=J==0?197.:F;
            Wall.Rail(U,(Tail+Z-H*.5)*.5,17.,L,Z-H*.5-Tail,19.,Rusticated?Cut:Clay,Rusticated?5:7);
            Wall.Rail(U,(F+Step+Z+H*.5)*.5,Arch?2.:17.,L,F+Step-Z-H*.5,19.,
                      Rusticated?Cut:Clay,Rusticated?5:7);
            Sash(Wall,U,Z,L,H,Seed,false,Front);
            if(Arch)Fanlight(Wall,U,Z+H*.5,L*.5);
            else
            {
                Wall.Rail(U,Z+H*.5+10.,26.,L+38.,20.,27.,J==0?Joint:Cut,5);
                if(J==2||J==5)
                {
                    Wall.Rail(U,Z+H*.5+24.,36.,L+51.,9.,36.,Cap,5);
                    for(double S:{-1.,1.})Wall.Rail(U+S*(L*.5+9.),Z,24.,14.,H+5.,10.,Cut,5);
                }
            }
            if(Front&&J==0)
            {
                for(int I=-4;I<=4;++I)Wall.Rail(U+I*L*.099,Z,34.,2.4,H,4.,Bronze,1);
                Wall.Rail(U,Z-50.,35.,L,4.,5.,Bronze,1);
            }
        }
    }
    for(double H:{Base+Step,Base+2.*Step+14.,Base+6.*Step+3.})
    {
        Wall.Rail(Half,H,33.,Wall.W+9.,23.,34.,Cut,5);
        Wall.Rail(Half,H+15.,43.,Wall.W+12.,9.,43.,Cap,5);
    }
    Eaves(Wall,Top);
    if(!Dormers)return;
    // Folded copper panels on the steep lower pitch.
    const int Seams=FMath::CeilToInt(Wall.W/61.);
    for(int K=0;K<Seams;++K)
    {
        const double A=Wall.W*K/Seams,D=Wall.W*(K+1)/Seams;
        Wall.B.Quad(Wall.P(A,Top,21),Wall.P(D,Top,21),Wall.P(D,2657,-171),Wall.P(A,2657,-171),
                    K%3?Verdigris:FColor(77,121,111),false,1);
        Wall.B.Rod(Wall.P(A,Top,22.),Wall.P(A,2657,-170.),1.7,ZincRoof,false,1,4);
    }
    for(int K=0;K<Bays;++K)
    {
        const double U=Pitch*(K+.5);
        Wall.Rail(U,2531.,15.,138.,191.,201.,Verdigris,1);
        Wall.Flat(U,2530.,15.5,108.,145.,Recess,2);
        Wall.Flat(U,2530.,16.,97.,132.,K%3?FColor(65,80,87):FColor(163,151,121),K%3?2:0);
        Wall.Rail(U,2530.,21.,5.,144.,8.,Frame,1);
        Wall.Rail(U,2525.,21.,106.,5.,8.,Frame,1);
        Wall.Rail(U,2607.,27.,154.,14.,221.,ZincRoof,1);
        Wall.B.Face(Wall.P(U-76.,2614.,21),Wall.P(U+76.,2614.,21),Wall.P(U,2656.,21),
                    nullptr,Verdigris,0,1);
        for(double S:{-1.,1.})
        {
            Wall.B.Quad(Wall.P(U,2656.,29.),Wall.P(U+S*85.,2611.,29.),Wall.P(U+S*85.,2611.,-187.),
                        Wall.P(U,2656.,-187.),Verdigris,false,1);
            Wall.B.Rod(Wall.P(U,2656.,29.),Wall.P(U+S*85.,2611.,29.),3.8,Cut,false,5,6);
        }
    }
}

// As the street descends toward Claremont, lower windows and additional
// stone courses come into view below the common Quad floor datum.
inline void Lower(const FFront& Wall,const FSurveyRoads& Roads,int Bays)
{
    const double Spacing=Wall.W/Bays;
    for(int K=0;K<Bays;++K)
    {
        const double U=(K+.5)*Spacing;
        const FVector P=Wall.P(U,0.,35.);
        const double Street=Roads.Height(P.X,P.Y);
        for(int I=0;I<15;++I)
        {
            const double Z=-14.-55.*I;
            if(Z+28.<Street-75.)break;
            for(double S:{-1.,1.})
                Wall.Rail(U+S*Spacing*.25,Z,26.,Spacing*.5-1.8,53.5,29.,(I+K)%3?Cut:FColor(173,155,131),5);
        }
        for(double Head:{-45.,-300.})
        {
            if(Head-Street<120.)continue;
            const double H=FMath::Min(137.,Head-Street-38.);
            Wall.Rail(U,Head-H*.5,30.,128.,H+23.,5.,Joint,5);
            Wall.Flat(U,Head-H*.5,31.,108.,H,Recess,2);
            Wall.Rail(U,Head-H-3.,42.,146.,12.,20.,Cut,5);
            for(int I=-4;I<=4;++I)Wall.Rail(U+12.*I,Head-H*.5,39.,2.5,H+12.,3.,Bronze,1);
            Wall.Rail(U,Head-H*.56,40.,108.,3.,4.,Bronze,1);
        }
    }
}

inline void Banner(const FFront& Wall,double Loc)
{
    // Dark blue vertical collegiate fabric between brass-capped brackets.
    const FColor Cloth(27,63,96),Edge(190,153,86);
    const double Pivot=835.;
    for(double S:{-1.,1.})
    {
        const FVector A=Wall.P(Loc,Pivot+S*293.,28.);
        Wall.Rail(Loc,Pivot+S*293.,31.,22.,50.,25.,Bronze,1);
        Wall.B.Rod(A,A+Wall.N*144.,4.,Bronze,false,1,8);
        Wall.B.Sphere(A+Wall.N*145.,6.,Edge,1);
    }
    for(double S:{-1.,1.})
    {
        const FVector C=Wall.P(Loc+S*.8,Pivot,102.);
        const FVector Up=Wall.N;
        Wall.B.Quad(C-FVector::UpVector*291.-Up*58.,C+FVector::UpVector*291.-Up*58.,
                    C+FVector::UpVector*291.+Up*58.,C-FVector::UpVector*291.+Up*58.,Cloth);
        Wall.B.Text(TEXT("Barnard"),C+Wall.R*S*1.6,FVector::UpVector*S,Up,75.,FColor(236,233,219),459.,0);
    }
}

inline void Plant(const FFront& Wall,int Bays)
{
    const double Pitch=Wall.W/Bays;
    for(int K=0;K<Bays;++K)
    {
        const double U=Pitch*(K+.5);
        Wall.Rail(U,5840.,18.,Pitch-14.,378.,19.,ZincRoof,1);
        for(int J=0;J<14;++J)Wall.Rail(U,5670.+26.*J,26.,Pitch-25.,11.,10.,Frame,1);
    }
    Wall.Rail(Wall.W*.5,6143.,36.,Wall.W+52.,17.,40.,Verdigris,1);
}

inline void Portico(const FFront& Wall,const TCHAR* Title)
{
    const double Mid=Wall.W*.5;
    // Inward-facing limestone entrance and large sheltered landing.
    Wall.Rail(Mid,332.,43.,340.,342.,36.,Cut,5);
    Wall.Rail(Mid,325.,49.,246.,296.,12.,Bronze,1);
    Wall.Flat(Mid,323.,50.,223.,274.,Recess,2);
    Wall.Rail(Mid,325.,55.,10.,285.,8.,Frame,1);
    Wall.Rail(Mid,446.,55.,230.,9.,8.,Frame,1);
    for(double U:{-428.,-226.,226.,428.})
    {
        const FVector Start=Wall.P(Mid+U,163.,224.);
        Wall.B.Rod(Start,Start+FVector::UpVector*485.,27.,Cap,true,5,14);
        for(double H:{43.,465.})
        {
            Wall.B.Rod(Start+FVector::UpVector*(H-18.),Start+FVector::UpVector*(H+18.),35.,Cut,false,5,14);
            Wall.B.Rod(Start+FVector::UpVector*(H+8.),Start+FVector::UpVector*(H+15.),39.,Joint,false,5,14);
        }
    }
    Wall.Rail(Mid,657.,287.,1005.,38.,298.,Cap,5,true);
    Wall.Rail(Mid,719.,264.,974.,86.,271.,Cut,5,true);
    Wall.Rail(Mid,778.,305.,1035.,34.,313.,Cap,5,true);
    Wall.Label(Mid,718.,266.,Title,39.,618.,Bronze);
}
} // namespace Quad51

inline void Barnard51(FBuilder& B,const FSurveyRoads& Roads,UMaterialInterface* Glass)
{
    using namespace Quad51;
    B.Flush();
    auto* Prior=B.Glazing;
    if(auto* Shared=Cast<UMaterialInstanceDynamic>(Glass))B.Glazing=Shared;
    const int Before=B.Triangles;
    auto Mass=[&](double X0,double X1,double Y0,double Y1,double Lo,double Hi,FColor C,int Finish=7)
    {
        B.Box({(X0+X1)*.5,(Y0+Y1)*.5,(Lo+Hi)*.5},{X1-X0,Y1-Y0,Hi-Lo},C,true,Finish);
    };
    auto Roof=[&](double X0,double X1,double Y0,double Y1,double Top)
    {
        Mass(X0,X1,Y0,Y1,Top-12.,Top,FColor(98,99,95),5);
    };
    auto East=[&](double X0,double X1,double Y){return FFront(B,{X0,Y,0},{X1,Y,0});};
    auto West=[&](double X0,double X1,double Y){return FFront(B,{X1,Y,0},{X0,Y,0});};
    auto South=[&](double Y0,double Y1,double X){return FFront(B,{X,Y0,0},{X,Y1,0});};
    auto North=[&](double Y0,double Y1,double X){return FFront(B,{X,Y1,0},{X,Y0,0});};

    // Reid and the Broadway wing of Sulzberger Hall. No public entrance
    // through either wall. The street faces stay behind both station lips.
    Mass(1375,4288,-17540,-16428,-362,2607,Clay);
    Mass(4288,7025,-17540,-16443,-301,2607,Umber);
    Roof(1375,4288,-17540,-16428,2619);
    Roof(4288,7025,-17540,-16443,2619);
    const auto ReidEast=East(1375.,4288.,-16428.);
    Modern(ReidEast,11,false,true);
    Modern(South(-17540.,-16428.,1375.),4,false,true);
    Modern(West(2715.,4288.,-17540.),6,false,false);
    Modern(East(4288.,7025.,-16443.),10,true,true);
    Modern(North(-16837.,-16443.,7025.),2,true,true);
    Modern(West(4288.,5387.,-17540.),4,true,false);
    Banner(ReidEast,ReidEast.W/11.);
    Mass(1570,2980,-17531,-17077,2619,2905,Umber);
    Roof(1566,2984,-17535,-17073,2917);
    Mass(4412,5127,-17238,-16845,2619,2974,Umber);
    Roof(4408,5131,-17242,-16841,2986);

    // W 116 Street. Both roof ridges run parallel to their primary facades.
    Mass(1410,2715,-21169,-17540,-670,2435,Clay);
    Mass(1338,7324,-22491,-21169,-740,2435,Clay);
    const auto Brooks=South(-21169.,-17540.,1410.);
    const auto Hewitt=South(-22491.,-21169.,1338.);
    Classic(Brooks,14,true,true);
    Classic(Hewitt,5,true,false);
    Lower(Brooks,Roads,14);
    Lower(Hewitt,Roads,5);
    Classic(West(1338.,7324.,-22491.),22,false,true);
    Classic(North(-22491.,-21169.,7324.),5,false,false);
    const auto InnerBrooks=North(-21169.,-17540.,2715.);
    const auto InnerHewitt=East(2715.,6210.,-21169.);
    Classic(InnerBrooks,14,false,true);
    Classic(InnerHewitt,13,false,true);
    Portico(InnerBrooks,TEXT("BROOKS"));
    Portico(InnerHewitt,TEXT("HEWITT"));

    // The low inclined roof faces meet at a shallow ridge. End caps at
    // Hewitt and the flanking masonry on Brooks prevent light leaks.
    auto PitchRoof=[&](const FFront& Wall,double Run,double Ridge)
    {
        const double Mid=Run*.5;
        const auto Eave=[&](double Pos,double Depth){return Wall.P(Pos,2656.,-Depth);};
        for(double D:{171.,Run-171.})
        {
            const auto L=Eave(0.,D),R=Eave(Wall.W,D);
            const auto Q=Wall.P(0.,Ridge,-Mid),V=Wall.P(Wall.W,Ridge,-Mid);
            B.Quad(L,R,V,Q,Verdigris,false,1);
            for(double U:{0.,Wall.W})
            {
                const FVector Peak=Wall.P(U,Ridge,-Mid);
                B.Face(Eave(U,D),Eave(U,Mid),Peak,nullptr,Verdigris,0,1);
            }
        }
        B.Rod(Wall.P(0.,Ridge,-Mid),Wall.P(Wall.W,Ridge,-Mid),8.,ZincRoof,false,1,8);
    };
    PitchRoof(Brooks,1305.,2786.);
    PitchRoof(West(1338.,7324.,-22491.),1322.,2800.);
    Mass(1581,2544,-21168,-17541,2435,2655,Umber);
    Mass(1338,7324,-22320,-21340,2435,2655,Verdigris,1);
    for(double X:{1338.,7324.})
    {
        for(double Y:{-22491.,-21340.})Mass(X-2.,X+3.,Y,Y+171.,2435,2655,Verdigris,1);
    }
    for(double E:{-20610.,-19980.,-19300.,-18350.})
        Mass(2070,2210,E-62.,E+62.,2725,2913,Umber);
    for(double X:{2190.,4570.,6780.})Mass(X-88.,X+88.,-21919,-21727,2700,2990,Umber);

    // Low north connector, then the nine upper residential levels at
    // the narrower, offset tower. Roof heights vary by up to 13 m.
    Mass(6210,7325,-21169,-18700,-396,2607,Clinker);
    Roof(6210,7325,-21169,-18700,2619);
    Modern(South(-21169.,-18700.,6210.),9,true,false);
    Modern(North(-21169.,-18700.,7325.),9,true,false);
    Mass(5387,7325,-18700,-17540,-386,2619,Umber);
    Mass(7025,7480,-18175,-16837,-386,2619,Umber);
    Mass(5390,5665,-17302,-16837,2619,2621,ZincRoof,1);
    Modern(South(-18700.,-17540.,5387.),4,true,false);
    Modern(West(5387.,6210.,-18700.),3,true,false);
    Modern(North(-18175.,-16837.,7480.),5,true,false);
    Modern(North(-18700.,-18175.,7325.),2,true,false);
    Modern(East(7025.,7480.,-16837.),2,true,false);
    Mass(5387,7325,-18700,-17302,2619,5317,Umber);
    Mass(5665,7480,-17302,-16837,2619,5317,Umber);
    Mass(7325,7480,-18175,-17302,2619,5317,Umber);
    Modern(South(-18700.,-17302.,5387.),5,true,true,true);
    Modern(South(-17302.,-16837.,5665.),2,true,true,true);
    Modern(East(5387.,5665.,-17302.),1,true,true,true);
    Modern(East(5665.,7480.,-16837.),7,true,true,true);
    Modern(North(-18175.,-16837.,7480.),5,true,true,true);
    Modern(North(-18700.,-18175.,7325.),2,true,true,true);
    Modern(West(5387.,7325.,-18700.),7,true,false,true);
    Roof(5387,7325,-18700,-17302,5329);
    Roof(5665,7480,-17302,-16837,5329);
    Roof(7325,7480,-18175,-17302,5329);
    Mass(5448,7403,-18289,-17203,5329,5662,Clinker);
    Mass(5816,7403,-18289,-17203,5662,6145,Umber);
    Plant(East(5816.,7403.,-17203.),6);
    Plant(South(-18289.,-17203.,5816.),4);
    Plant(North(-18289.,-17203.,7403.),4);
    Plant(West(5816.,7403.,-18289.),6);
    Roof(5811,7408,-18294,-17198,6157);
    for(int J=0;J<3;++J)
    {
        const double Y=-17840.+J*263.;
        Mass(6654,7306,Y-113.,Y+113.,6157,6359,ZincRoof,1);
        for(int K=0;K<6;++K)
            Mass(6660,7297,Y+113.,Y+119.,6187.+K*25.,6199.+K*25.,Frame,1);
    }

    // An enclosed quad is visible from raised views. Its fountain, paved
    // apron and raised planting beds are visual references, not room plans.
    Mass(2715,6210,-21169,-17540,-420,162,FColor(157,111,91),7);
    for(double X:{3375.,5480.})
        for(double Y:{-20488.,-18132.})
        {
            Mass(X-441.,X+441.,Y-396.,Y+396.,162,181,Cut,5);
            Mass(X-409.,X+409.,Y-359.,Y+359.,181,185,FColor(78,111,51),5);
        }
    const FVector Centre(4450.,-19283.,162.);
    B.Rod(Centre,Centre+FVector::UpVector*37.,333.,Cut,true,5,34);
    B.Rod(Centre+FVector::UpVector*37.,Centre+FVector::UpVector*39.,306.,FColor(68,104,109),false,2,34);
    B.Rod(Centre,Centre+FVector::UpVector*153.,47.,Cap,true,5,12);
    B.Rod(Centre+FVector::UpVector*103.,Centre+FVector::UpVector*114.,132.,Cut,false,5,21);
    B.Rod(Centre+FVector::UpVector*151.,Centre+FVector::UpVector*160.,80.,Cut,false,5,18);
    B.Sphere(Centre+FVector::UpVector*167.,16.,Cap,5);
    B.Flush();
    B.Glazing=Prior;
    UE_LOG(LogTemp,Display,TEXT("Barnard51 halls=4 tower=17 faces=%d"),B.Triangles-Before);
}
