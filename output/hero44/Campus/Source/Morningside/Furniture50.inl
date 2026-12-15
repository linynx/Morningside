// Local OSM platform points. MTA Manhattan GTFS, stops 403150, 403119
// and 400598, determines the routes, not the exact pole positions.
// At 110 St only the southbound stop has a shelter. At 116 St NYC DOT
// t4f2-8md7 lists two, MN0346 / 403147 and MN0345 / 403122.
inline void Furniture50(FBuilder& B,const FSurveyRoads& Roads)
{
    const FVector Up(0,0,1),North(1,0,0),East(0,1,0);
    const FColor Navy(20,54,112),Blue(18,90,166),Royal(10,65,151),Pale(192,214,229);
    const FColor Paper(243,244,232),Red(190,36,26),Steel(113,125,132),Silver(183,193,194),Ink(22,32,39);
    auto Foot=[&](double X,double Y){return FVector(X,Y,Roads.Height(X,Y));};
    auto Flat=[&](FVector P,FVector N,double W,double H,double T,FColor C,int Finish=0)
    {B.Box(P,{FMath::Abs(N.X)*T+FMath::Abs(N.Y)*W,FMath::Abs(N.Y)*T+FMath::Abs(N.X)*W,H},C,false,Finish);};
    auto Post=[&](FVector P,FVector N,const TCHAR* Route,const TCHAR* Place)
    {
        B.Block(P+Up*110.,{15.,15.,242.});
        B.Rod(P-Up*12.,P+Up*386.,4.9,Steel,false,1,12);
        B.Rod(P-Up*6.,P+Up*28.,8.,Ink,false,1,12);
        B.Rod(P+Up*27.,P+Up*31.,9.,Silver,false,1,12);
        Flat(P+Up*290.,N,65.,112.,11.,Silver,1);
        Flat(P+Up*142.,N,34.,57.,15.,Ink,1);
        const auto C=P+Up*385.;
        B.Rod(C-N*6.,C+N*6.,36.,Steel,false,1,36);
        for(double D:{-1.,1.})
        {
            const auto A=D*N,R=A^Up;
            const auto Top=C+A*6.2;
            B.Rod(Top,Top+A,34.5,Paper,false,0,36);
            B.Rod(Top+A,Top+A*1.8,31.8,Blue,false,0,36);
            Flat(Top+A*2.4+Up*3.,A,32.,32.,1.,Paper);
            Flat(Top+A*3.25+Up*6.,A,26.,13.,1.,Royal);
            Flat(Top+A*3.25+Up*15.,A,20.,2.,1.,Royal);
            for(double H:{-1.,1.})
            {
                Flat(Top+A*2.8+R*(11.*H)-Up*14.,A,6.,7.,1.,Paper);
                Flat(Top+A*3.4+R*(10.*H)-Up*7.,A,5.,4.,1.,Blue);
            }
            const auto Face=P+A*5.9;
            Flat(Face+Up*290.,A,63.,110.,1.,Paper);
            Flat(Face+A*.6+Up*325.,A,63.,39.,.5,Blue);
            B.Text(Route,Face+A+Up*325.,R,Up,19.,Paper,56.,6);
            B.Text(Place,Face+A+Up*292.,R,Up,7.,Ink,56.);
            Flat(Face+A*.6+Up*270.,A,58.,.8,.5,Blue);
            B.Text(TEXT("NO STANDING"),Face+A+Up*254.,R,Up,6.,Red,56.);
            Flat(Face+A*2.1+Up*142.,A,29.,53.,1.,Paper);
            Flat(Face+A*2.8+Up*163.,A,29.,10.,.6,Blue);
            B.Text(Route,Face+A*3.4+Up*163.,R,Up,4.8,Paper,25.);
            for(int J=0;J<11;++J)
                Flat(Face+A*2.95+Up*(155.-3.4*J),A,J%4?20.:25.,.65,.4,J%4?Silver:Blue);
        }
    };
    Post(Foot(-45539.8,-12531.9),-North,TEXT("M104"),TEXT("West Harlem"));
    Post(Foot(-48109.4,-11731.3),East,TEXT("M4"),TEXT("Washington Hts"));
    // The shelter occupies the mapped waiting point. Its sign is the taller
    // discrete return just off the north-east corner of the roof.
    Post(Foot(-52220.,-15797.),North,TEXT("M104"),TEXT("Midtown"));
    auto Shelter=[&](FVector H,double Sign,const TCHAR* Name)
    {
        const FVector Out=East*Sign;
        auto Pane=[&](FVector P,FVector V,double W)
        {
            B.Glass49(P-V*W+Up*33.,P-V*W+Up*258.,P+V*W+Up*258.,P+V*W+Up*33.);
            for(double Z:{32.,113.,121.,258.})
                B.Box(P+Up*Z,{FMath::Abs(V.X)*W*2.+1.5,FMath::Abs(V.Y)*W*2.+1.5,Z==113.?3.5:1.8},
                        Z==32.||Z==258.?Silver:Pale,false,1);
        };
        for(double D:{-1.,1.})
        {
            for(double K:{-1.,1.})
                B.Box(H+North*(D*168.)+Out*(K*79.)+Up*129.,{9.,9.,282.},Steel,true,1);
            Pane(H+North*(D*84.)-Out*79.,North,84.);
            Pane(H+North*(D*168.),Out,79.);
            B.Block(H+North*(D*168.)+Up*136.,{6.,159.,246.});
            B.Box(H+North*(D*168.)+Up*257.,{15.,180.,12.},Silver,false,1);
            B.Box(H+North*(D*80.)-Out*40.+Up*27.,{9.,39.,46.},Steel,true,1);
        }
        B.Box(H+Up*273.,{368.,193.,10.},Steel,true,1);
        B.Box(H+Up*279.,{360.,186.,3.},Pale,false,2);
        B.Box(H+Up*267.,{356.,187.,4.},Silver,false,1);
        B.Box(H+Up*264.+Out*39.,{299.,15.,2.},Paper,false,6);
        B.Box(H+Up*259.+Out*97.,{310.,4.,22.},Blue,false,1);
        B.Text(Name,H+Up*259.+Out*100.,North*Sign,Up,12.,Paper,254.,6);
        B.Block(H-Out*79.+Up*136.,{336.,6.,246.});
        B.Box(H+Up*49.-Out*42.,{223.,41.,7.},Silver,true,1);
        for(int J=-16;J<=16;++J)B.Box(H+North*(J*6.5)-Out*42.+Up*53.,{1.2,40.,1.4},Steel,false,1);
    };
    Shelter(Foot(-52509.8,-15920.2),1.,TEXT("Broadway & W 110 St"));
    // DOT coordinates rounded to four decimals. Fit the footprint within
    // the curb and the through path. Leave the 115 St exit landing free.
    Post(Foot(-3490.,-15720.),North,TEXT("M104"),TEXT("Midtown"));
    Post(Foot(-2140.,-12412.),-North,TEXT("M104"),TEXT("West Harlem"));
    Shelter(Foot(-3796.,-15791.)+Up*7.,1.,TEXT("Broadway & W 116 St"));
    Shelter(Foot(-2460.,-12360.)+Up*6.,-1.,TEXT("Broadway & W 116 St"));

    auto Mail=[&](FVector P,FVector N)
    {
        const auto R=N^Up;
        for(double D:{-1.,1.})for(double K:{-1.,1.})
            B.Box(P+R*(D*26.)+N*(K*24.)+Up*15.,{6.,6.,50.},Navy,false,1);
        B.Block(P+Up*60.,{57.,59.,132.});
        Flat(P+Up*65.,N,61.,70.,55.,Navy,1);
        auto Top=[&](int J){const double T=J*UE_DOUBLE_PI/16.;return P+Up*(100.+28.*FMath::Sin(T))+N*(28.*FMath::Cos(T));};
        for(int J=0;J<16;++J)
        {
            const auto A=Top(J),D=Top(J+1);
            B.Quad(A-R*30.5,D-R*30.5,D+R*30.5,A+R*30.5,Navy,false,1);
            for(double K:{-30.5,30.5})B.Face(P+Up*99.+R*K,A+R*K,D+R*K,nullptr,Navy,0,1);
        }
        Flat(P+N*28.+Up*97.,N,52.,15.,4.,Ink,1);
        Flat(P+N*30.+Up*105.,N,55.,5.,7.,Royal,1);
        Flat(P+N*31.+Up*90.,N,44.,4.,5.,Silver,1);
        Flat(P+N*28.+Up*69.,N,28.,30.,1.4,Paper);
        Flat(P+N*29.+Up*80.,N,26.,5.,1.,Blue);
        for(int K=0;K<6;++K)Flat(P+N*29.+Up*(74.-3.*K),N,22.,.8,1.,Steel);
        B.Text(TEXT("U.S. MAIL"),P+N*28.9+Up*43.,R,Up,5.5,Paper,49.);
    };
    Mail(Foot(-50616.7,-15885.9),-East);
    Mail(Foot(-47527.,-12531.9),East);
    B.Flush();
}
