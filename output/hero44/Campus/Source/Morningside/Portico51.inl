// Barnard Hall and Broadway entrance. East elevation follows the surveyed
// district shell. The 18.1m entablature and 1.2m forecourt are first-return
// levels relative to the project datum, not dimensions above a common street.
// Four-storey, four-column arrangement per Students' Hall (NRHP 03001150).
namespace Students51
{
const FColor Chalk(228,215,191),Ash(196,180,154),Sand(173,151,124),Red(147,71,52),
    Ink(35,43,46),Metal(64,70,65),Brass(196,163,91),Blue(22,54,85),Timber(95,56,35);
const FVector X(1,0,0),Y(0,1,0),Z(0,0,1);
constexpr double Center=10303.,Pier=-16426.;
inline void Oval(FBuilder& B,FVector C,double W,double H,double T,FColor Tint,int Count=16)
{
    FVector A=C+X*W;
    for(int I=1;I<=Count;++I)
    {
        const double Q=I*UE_DOUBLE_PI/Count;
        const FVector Next=C+X*(W*FMath::Cos(Q))+Z*(H*FMath::Sin(Q));
        B.Rod(A,Next,T,Tint,false,1,6);
        A=Next;
    }
}
inline void Gate(FBuilder& B,const FSurveyRoads& R,FGarden46& Leaves)
{
    FRandomStream Seed(11751);
    const double Grade=R.Height(Center,Pier)+1.;
    const FVector G(Center,Pier,Grade);
    auto Fence=[&](double Start,double End)
    {
        const int Sections=FMath::CeilToInt((End-Start)/261.);
        const double W=(End-Start)/Sections;
        for(int I=0;I<Sections;++I)
        {
            const double N=Start+(I+.5)*W;
            const FVector V(N,Pier,R.Height(N,Pier));
            B.Block(V+Z*132.,{W,37,306});
            B.Box(V+Z*19.,{W+.3,39,83},Ash,false,5);
            B.Box(V+Z*59.,{W+.2,47,11},Sand,false,5);
            B.Box(V+Z*66.,{W+.2,51,7},Chalk,false,5);
            B.Box(V-X*(W*.5)+Z*167.,{10,10,220},Metal,false,1);
            for(double A:{83.,214.,235.})B.Box(V+Z*A,{W,6.5,6.5},Ink,false,1);
            for(int J=0;J<16;++J)
            {
                FVector C=V+X*(W*((J+.5)/16.-.5));
                B.Rod(C+Z*65.,C+Z*256.,2.65,Ink,false,1,6);
                B.Sphere(C+Z*256.,4.,Metal,1);
                B.Rod(C+Z*256.,C+Z*265.,1.7,Metal,false,1,5);
            }
            for(int J=0;J<4;++J)
            {
                auto C=V-Y*95.+X*((J-1.5)*W*.25)+Z*Seed.FRandRange(77.f,123.f);
                Leaves.Spray50(C,Seed.FRandRange(60.f,88.f),V.Z,3+(I+J)%3,Seed,13);
            }
        }
    };
    Fence(7470.,Center-559.);
    Fence(Center+559.,18285.);
    for(double Sign:{-1.,1.})
    {
        // Rusticated piers with projecting limestone cornices and urns.
        for(int K=0;K<2;++K)
        {
            const double W=K?71.:108.,H=K?327.:497.;
            const auto V=G+X*(Sign*(K?581.:332.));
            B.Block(V+Z*(H*.5-12.),{W,W,H+28.});
            B.Box(V+Z*(H*.5-12.),{W,W,H+28.},Sand,false,5);
            const int Courses=K?8:12;
            for(int I=0;I<Courses;++I)
                B.Box(V+Z*((I+.5)*(H-12.)/Courses),{W+3,W+3,(H-12.)/Courses-1.8},
                      (I+K)%3?Ash:FColor(211,200,180),false,5);
            for(int I=0;I<6;++I)
            {
                const double Lift[]={14.,42.,H-49.,H-19.,H-7.,H+9.};
                const double Size[]={21.,14.,11.,16.,27.,6.};
                const double Depth[]={42.,14.,10.,17.,9.,18.};
                B.Box(V+Z*Lift[I],{W+Size[I],W+Size[I],Depth[I]},Chalk,false,5);
            }
            B.Rod(V+Z*(H+15.),V+Z*(H+28.),W*.29,Ash,false,5,18);
            B.Sphere(V+Z*(H+W*.52),W*.393,Ash,5);
            if(!K)
            {
                B.Box(V+Y*56.+Z*182.,{72,8,128},Ink,false,1);
                B.Box(V+Y*60.5+Z*182.,{66,2,122},Blue);
                B.Text(TEXT("B"),V+Y*62.+Z*202.,X,Z,50.,Chalk,48.,6);
                B.Text(TEXT("BARNARD"),V+Y*62.+Z*153.,X,Z,8.,Chalk,56.,6);
            }
        }
        const FVector L=G+Sign*X*472.;
        B.Block(L+Z*142.,{176,15,310});
        for(double H:{26.,61.,258.,291.,316.})B.Box(L+Z*H,{182,9,7},Ink,false,1);
        for(int I=-5;I<=5;++I)
        {
            const auto V=L+X*(I*16.);
            B.Rod(V-Z*4.,V+Z*334.,3.,Metal,false,1,7);
            B.Sphere(V+Z*336.,6.,Ink,1);
            Oval(B,V+X*8.+Z*275.,6.,13.,1.35,Metal,10);
        }
        // The gate leaves stand open into the court. Collision follows
        // the doors and the narrow fixed panels on each side of the walk.
        const auto Jamb=G+X*(Sign*268.);
        B.Block(Jamb-Y*129.+Z*164.,{11.,265.,328.});
        for(double H:{17.,67.,274.,307.})B.Box(Jamb-Y*130.+Z*H,{8,265,7},Ink,false,1);
        for(int J=0;J<17;++J)
        {
            const auto V=Jamb-Y*(16.35*J);
            B.Rod(V+Z*4.,V+Z*329.,J%8?2.4:4.7,Ink,false,1,7);
            B.Sphere(V+Z*330.,5.,Brass,1);
        }
        for(int J=0;J<4;++J)
        {
            const auto C=G+Sign*X*(36.+68.*J)+Z*457.;
            Oval(B,C,30,27,2.4,Ink);
            Oval(B,C,19,17,2.,Metal);
            B.Sphere(C+Y*2.,5.,Brass,1);
        }
    }
    B.Box(G+Z*399.,{570.,14.,48.},Ink,false,1);
    for(double H:{369.,427.,487.})B.Box(G+Z*H,{570.,16.,8.},Metal,false,1);
    B.Text(TEXT("BARNARD COLLEGE OF COLUMBIA UNIVERSITY"),G+Y*8.+Z*399.,X,Z,22.,Brass,538.,6);
    for(int K=0;K<2;++K)
    {
        const double Width=274.-K*9.,Height=110.-K*23.;
        FVector Last=G+X*Width+Z*487.;
        for(int J=1;J<=40;++J)
        {
            const double Angle=J*UE_DOUBLE_PI/40.;
            const FVector P=G+X*(Width*FMath::Cos(Angle))+Z*(487.+Height*FMath::Sin(Angle));
            B.Rod(Last,P,K?2.5:4.,Ink,false,1,8);Last=P;
        }
    }
    for(int I=-9;I<=9;++I)
    {
        const FVector P=G+X*(I*26.)+Z*487.;
        B.Rod(P,P+Z*(89.*FMath::Sqrt(1.-I*I/107.)),2.4,Ink,false,1,7);
    }
    const FVector Crest=G+Z*559.+Y*10.;
    B.Rod(Crest-Y*9.,Crest+Y*5.,49.,Blue,false,1,36);
    Oval(B,Crest+Y*6.,48.,48.,3.7,Brass,36);
    B.Text(TEXT("B"),Crest+Y*7.,X,Z,58.,Chalk,53.,6);
    for(int I=-2;I<=2;++I)
    {
        const auto P=Crest+X*I*11.+Z*47.;
        B.Rod(P,P+X*I*6.+Z*22.,3.,Brass,false,1,7);
        B.Sphere(P+X*I*6.+Z*23.,4.,Brass,1);
    }
    B.Box(Crest+Z*48.,{61,10,8},Brass,false,1);

    // Entry walk graded to the survey at its edges. Uneven individual
    // brick tones, with the joints following a running bond.
    auto Pave=[&](double U,double V){return FVector(Center+U,Pier-V,R.Height(Center+U,Pier-V)+3.6);};
    for(int J=0;J<122;++J)
    {
        const double A=12.*J,D=A+12.,Span=J<31?243.:J<84?416.:730.;
        for(double Q=-Span-(J%2)*12.;Q<Span;Q+=24.)
        {
            const double L=FMath::Max(Q,-Span),T=FMath::Min(Q+24.,Span);
            if(T-L<1.)continue;
            FColor Brick(Seed.RandRange(132,163),Seed.RandRange(67,86),Seed.RandRange(52,65));
            B.Quad(Pave(L,A),Pave(T,A),Pave(T,D),Pave(L,D),Brick,false,5);
        }
        if(J%4==0)
        {
            const double Q=J<32?257.:J<84?430.:744.;
            for(double S:{-1.,1.})B.Box(Pave(S*Q,A+16.),{27,47,6},Ash,false,5);
        }
    }
    for(double S:{-1.,1.})
    {
        for(int I=0;I<3;++I)
        {
            const double N=Center+S*(I?810.+I*80.:608.);
            const double E=Pier-375.-I*532.;
            const auto V=FVector(N,E,R.Height(N,E));
            B.Block(V+Z*155.,{40,40,312});
            B.Rod(V-Z*20.,V+Z*426.,21.,FColor(84,70,48),false,5,12);
            for(int K=0;K<13;++K)
            {
                const double Angle=K*2.39996+S;
                const auto Side=FVector(FMath::Sin(Angle),FMath::Cos(Angle),0.);
                const auto Bend=V+Z*(340.+K*19.)+Side*76.;
                const auto Tip=V+Side*(305.-K*16.)+Z*(545.+K*36.);
                B.Rod(V+Z*294.,Bend,10.,FColor(97,82,64),false,5,8);
                B.Rod(Bend,Tip,5.,FColor(87,78,65),false,5,6);
                Leaves.Spray50(Tip,185.,V.Z+265.,(K+I)%6,Seed,16);
                Leaves.Spray50(Tip+Side*110.,133.,V.Z+240.,(K+I+1)%6,Seed,13);
            }
            for(int J=0;J<16;++J)
            {
                const double A=J*.392699;
                const auto P=V+X*(145.*FMath::Cos(A))+Y*(98.*FMath::Sin(A));
                Leaves.Spray50(P+Z*64.,73.,V.Z,2+(I+J)%4,Seed,11);
            }
        }
    }
}

// Applied to the retained four-storey hall shell. The entry and windows
// here mask its earlier, generic window grid, keeping the other three walls.
inline void Hall(FBuilder& B,const FSurveyRoads& R,UMaterialInstanceDynamic* Glass)
{
    auto* Saved=B.Glazing;
    B.Flush();B.Glazing=Glass;
    const auto At=[](double U,double D,double H)
    {
        return FVector(Center+U,-18541.-U*.0102+D,H);
    };
    const auto Box=[&](double U,double D,double H,double L,double W,double T,FColor F,int M=5,bool Solid=false)
    {
        B.Box(At(U,D,H),{L,W,T},F,Solid,M);
    };
    const auto Pane=[&](double U,double H,double D,double Width,double Height,int ID)
    {
        Box(U,D,H,Width,7.,Height,FColor(57+ID%17,66+ID%24,77+ID%35),2);
        const double W=Width*.5,V=Height*.5;
        B.Glass49(At(U-W,D+4,H-V),At(U+W,D+4,H-V),At(U+W,D+4,H+V),At(U-W,D+4,H+V));
        auto& Buffer=B.Parts[4].ProcVertexBuffer;
        if(Buffer.Num()<4)return;
        for(int K=0;K<4;++K)
        {
            auto& Vertex=Buffer[Buffer.Num()-4+K];
            Vertex.UV1=FVector2D(K==1||K==2?1.:0.,K<2?0.:1.);
            Vertex.UV2=FVector2D(FMath::Frac(.793*ID),2.);
        }
    };
    // The wall datum varies only 47cm over the entire face.
    for(int I=-8;I<=8;++I)
    {
        const double U=I*277.;
        Box(U,10.,1272.,278.,32.,2441.,Red,7);
        for(double H:{257.,325.,700.,1815.,2304.,2399.})
            Box(U,35.,H,278.,31.,H==325.?66.:26.,Ash);
        Box(U,27.,120.,278.,32.,250.,Sand);
        Box(U,40.,2465.,278.,77.,50.,Chalk);
        Box(U,41.,2500.,278.,95.,21.,Ash);
        for(int K=0;K<7;++K)Box(U+K*39.57-119.,52.,2415.,21.,36.,41.,Chalk);
        if(FMath::Abs(I)==8)for(int J=0;J<31;++J)
            Box(U+(I>0.?1.:-1.)*(J%2?101.:87.),29.,381.+J*62.,J%2?79.:106.,24.,61.,Ash);
        for(int J=0;J<4;++J)
        {
            if(J==0&&FMath::Abs(I)<=3)continue;
            const double Width=I==0?167.:133.;
            const double Heights[]={488.,955.,1418.,2044.};
            const double H=Heights[J],D=J==3?256.:291.;
            const int ID=(I+8)*37+J*181;
            Box(U,31.,H,Width+22.,14.,D+15.,Sand);
            Pane(U,H,42.,Width,D,ID);
            for(double Side:{-1.,1.})
            {
                Box(U+Side*Width*.5,51.,H,10.,12.,D+12.,Chalk);
                Box(U+Side*Width*.25,48.,H,3.,5.,D,Metal,1);
            }
            for(int K=-2;K<=2;++K)Box(U,48.,H+K*D/5.,Width,5.,3.7,Ink,1);
            Box(U,54.,H-D*.5-4.,Width+42.,27.,16.,Chalk);
            Box(U,52.,H+D*.5+4.,Width+37.,23.,13.,Chalk);
            Box(U,51.,H,6.,8.,D+4.,Chalk);
        }
    }
    // Four carved capitals, shafts with vertical flutes and moulded bases.
    for(int I=0;I<4;++I)
    {
        const double U=(I-1.5)*499.;
        const auto P=At(U,210.,229.);
        B.Block(P+Z*633.,{123.,137.,1350.});
        Box(U,210.,262.,176.,176.,72.,Ash);
        for(int J=0;J<5;++J)
        {
            const double T[]={91.,79.,82.,74.,69.};
            B.Rod(P+Z*(66.+J*12.),P+Z*(78.+J*12.),T[J],J%2?Ash:Chalk,false,5,32);
        }
        for(int J=0;J<24;++J)
        {
            const double Q=J*UE_DOUBLE_PI/12.;
            const auto Axis=X*FMath::Cos(Q)+Y*FMath::Sin(Q);
            const auto Side=Z^Axis;
            B.Rod(P+Z*125.+Axis*59.,P+Z*1141.+Axis*52.,9.,Chalk,false,5,8);
            for(int K=0;K<2;++K)
            {
                const auto C=P+Axis*(58.+K*9.)+Z*(1174.+K*51.);
                B.Rod(C-Z*13.,C+Axis*11.+Z*32.,6.6,Ash,false,5,7);
                B.Rod(C-Z*5.,C+Axis*14.+Side*6.+Z*21.,5.2,Chalk,false,5,7);
                B.Sphere(C+Axis*12.+Z*32.,7.7,Chalk,5);
            }
        }
        B.Rod(P+Z*119.,P+Z*1143.,55.,Ash,false,5,32);
        B.Rod(P+Z*1143.,P+Z*1267.,62.,Sand,false,5,28);
        for(double H:{1140.,1156.,1266.,1298.})
            B.Rod(P+Z*H,P+Z*(H+13.),H>1200.?89.:72.,Chalk,false,5,28);
        Box(U,210.,1552.,199.,195.,58.,Chalk);
        for(double Sign:{-1.,1.})Oval(B,P+X*(Sign*70.)+Y*71.+Z*1284.,19.,19.,5.,Ash);
    }
    for(int J=0;J<6;++J)
    {
        const double L[]={1561.,1604.,1648.,1710.,1785.,1815.};
        const double W[]={296.,315.,314.,311.,344.,363.};
        Box(0.,131.,L[J],1886.+J*22.,W[J],J==3?130.:39.,J==3?Ash:Chalk);
    }
    for(int K=-31;K<=31;++K)Box(K*31.,300.,1769.,17.,25.,24.,Chalk);
    B.Text(TEXT("B A R N A R D"),At(0.,294.,1706.),X,Z,75.,Ink,832.,5);
    // Three arched entries. Keep the threshold behind the landing closed.
    for(int I=-1;I<=1;++I)
    {
        const double U=I*499.;
        Box(U,45.,420.,338.,51.,409.,Ash);
        Box(U,70.,414.,289.,20.,418.,Ink);
        B.Rod(At(U,59.,554.),At(U,78.,554.),140.,Ink,false,2,42);
        for(int K=0;K<19;++K)
        {
            const double A=K*UE_DOUBLE_PI/19.,D=(K+.983)*UE_DOUBLE_PI/19.;
            const FVector C=At(U,88.,554.),Axis=X*FMath::Cos(A)+Z*FMath::Sin(A),End=X*FMath::Cos(D)+Z*FMath::Sin(D);
            B.Quad(C+Axis*139.,C+End*139.,C+End*183.,C+Axis*183.,K%2?Chalk:Ash,false,5);
            if(K%2==1)B.Rod(C,C+Axis*140.,2.,Chalk,false,5,6);
        }
        Oval(B,At(U,89.,554.),100.,100.,3.1,Chalk);
        for(int J=-1;J<=1;++J)
        {
            const double V=U+J*86.;
            Box(V,80.,389.,84.,11.,315.,Timber,5);
            Pane(V,432.,87.,62.,179.,J+I*3+72);
            Box(V,94.,318.,74.,7.,16.,Sand,1);
            Box(V,89.,268.,71.,3.,58.,Brass,1);
            B.Rod(At(V+31.,100.,303.),At(V+31.,100.,365.),2.5,Brass,false,1);
        }
        B.Block(At(U,84.,387.),{341.,22.,342.});
        for(double S:{-1.,1.})Box(U+S*157.,79.,396.,39.,47.,322.,Chalk);
    }
    // Paved landing, articulated staircase with eased outer cheeks.
    constexpr double Foot=-17888.,Deck=-18231.,Top=229.;
    const double Base=R.Height(Center,Foot)+3.;
    const int Count=7;
    for(int K=0;K<Count;++K)
    {
        const double H=FMath::Lerp(Base,Top,(K+1.)/Count);
        const double V=FMath::Lerp(Foot,Deck,(K+.5)/Count);
        B.Box({Center,V,H-39.},{1732.,(Foot-Deck)/Count+.2,78.},Ash,true,5);
        B.Box({Center,V+23.,H-2.},{1732.,5.,4.},Chalk,false,5);
        for(int J=-6;J<=6;++J)B.Box({Center+J*127.,V,H+.13},{.84,48.6,.24},Sand);
    }
    B.Box({Center,-18387.,Top-82.},{1930.,312.,164.},Chalk,true,5);
    for(double U:{-884.,-271.,271.,884.})
    {
        const auto P=FVector(Center+U,Foot-12.,Base+101.);
        const auto Target=FVector(Center+U,Deck-18.,Top+97.);
        B.Rod(P,Target,3.3,Metal,true,1,10);
        for(int K=0;K<=3;++K)
        {
            auto C=FMath::Lerp(P,Target,K/3.);
            B.Rod(C-Z*116.,C,3.,Metal,true,1,9);
        }
    }
    Box(0.,89.,1097.,304.,8.,538.,Blue);
    B.Text(TEXT("B"),At(0.,96.,1157.),X,Z,194.,Chalk,234.,6);
    B.Text(TEXT("BARNARD"),At(0.,96.,1008.),X,Z,40.,Chalk,260.,6);
    B.Flush();B.Glazing=Saved;
}
} // namespace Students51
