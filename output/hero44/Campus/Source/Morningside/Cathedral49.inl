// Cathedral Parkway / Broadway, local north, east, up in centimetres.
// Field references: Wikimedia Commons "110 Street IRT vc", "110 Street
// panorama vc", and "Cathedral Parkway 110th Street IRT Broadway 001-004".
// Original bay spacing 15 ft. The southern extension has a different soffit.
// Locations of individual bays, fixtures and ornament proportions estimated.
namespace CathedralPlatform49
{
constexpr double South=-7900., North=7900., Extension=-2768., Pitch=457.2;
constexpr double Lip=506., Rear=1025., Bay0=(Extension+North-23.*Pitch)*.5;
const FColor Buff(202,174,109),Bronze(136,112,68),Roman(150,108,60),Terra(156,84,59);
const FColor White(230,230,220),Ink(20,24,25),Blue(29,45,72),Shell(222,214,190);
const FColor Jade(76,96,77),Pine(37,57,45),Leaf(104,121,95),Cream(245,237,204);
const FColor Metal(137,138,130),Anchor(49,54,55),Yellow(242,185,46),Red(220,44,38);
const FVector Up(0,0,1);

// The brick adhesive, mosaic borders and relief tile are offset individually
// from the structural wall. U always increases toward the reader's right.
struct FTile
{
    FBuilder& B;
    double X,S;
    FVector P(double U,double Z,double D) const {return {X-S*U,S*(Rear-D),Z};}
    void Rect(double U,double Z,double W,double H,double D,FColor C,int K=2)const
    {
        const double L=U-W*.5,R=U+W*.5,A=Z-H*.5,T=Z+H*.5;
        B.Quad(P(L,A,D),P(R,A,D),P(R,T,D),P(L,T,D),C,false,K);
    }
    void Line(double U,double Z,double V,double T,double W,double D,FColor C)const
    {
        const double I=V-U,J=T-Z,H=W*.5/FMath::Sqrt(I*I+J*J);
        B.Quad(P(U-J*H,Z+I*H,D),P(U+J*H,Z-I*H,D),
               P(V+J*H,T-I*H,D),P(V-J*H,T+I*H,D),C,false,2);
    }
    void Petal(double U,double Z,double V,double T,double W,double D,FColor C)const
    {
        const double I=V-U,J=T-Z,H=W*.5/FMath::Sqrt(I*I+J*J);
        B.Quad(P(U,Z,D),P(U+I*.5-J*H,Z+J*.5+I*H,D+.45),
               P(V,T,D),P(U+I*.5+J*H,Z+J*.5-I*H,D+.28),C,false,2);
    }
    void Tablet()const
    {
        // Dark green field, white letter tesserae, upper scroll and checked
        // sill. Period retained after PARKWAY, as on the actual name tablets.
        Rect(0,193.,253.,109.,1.43,Buff);
        Rect(0,194.,231.,91.,1.58,Shell);
        Rect(0,195.,220.,72.,1.75,Pine);
        for(int I=-67;I<=67;++I)Rect(I*1.61,195.,.083,71.9,1.91,Jade);
        for(int I=-22;I<=22;++I)Rect(0,195.+I*1.59,220.,.073,1.95,Jade);
        const FVector Right(-S,0,0);
        B.Text(TEXT("CATHEDRAL"),P(0,211.6,2.13),Right,Up,24.7,Cream,199.);
        B.Text(TEXT("PARKWAY."),P(0,178.7,2.13),Right,Up,24.7,Cream,171.);
        for(double D:{-1.,1.})
        {
            for(int J=0;J<3;++J)
            {
                const double Z=171.+J*21.;
                Petal(D*113.,Z-9.,D*113.,Z+10.,4.9,1.8,Jade);
            }
            const double U=121.*D;
            Rect(U,234.,4.,4.,1.7,Pine);
            for(double I:{-1.,1.})for(double J:{-1.,1.})
                Petal(U+I,234.+J,U+I*5.,234.+J*5.,3.8,1.88,Jade);
        }
        for(int I=-5;I<=5;++I)
        {
            const double U=I*22.;
            Rect(U,149.5,6.6,6.6,1.86,Pine);
            Rect(U,149.5,3.3,3.3,1.92,Shell);
            if(I==5)continue;
            for(double D:{-1.,1.})
            {
                Petal(U+11.,149.5,U+11.+D*7.,149.5,3.7,1.91,Cream);
                Petal(U+11.,236.,U+11.+D*10.5,236.+D*2.9,4.1,1.87,Jade);
            }
        }
    }
    void Wreath()const
    {
        const FColor Gold(207,163,77),Edge(235,195,113),Shade(115,80,41);
        B.Box(P(0,239.,2.1),{105.,4.,65.},Jade,false,2);
        Rect(0,243.,66.,49.,4.28,Pine);
        Rect(0,244.,63.,47.,4.6,Blue);
        Rect(0,220.,61.,1.8,4.76,Leaf);
        // The low glazed relief is built with leaves, scrolls and a serrated
        // edge. Gold highlights sit just in front of the shadowed stems.
        for(double D:{-1.,1.})
        {
            double U=0.,Y=222.7;
            for(int I=1;I<=11;++I)
            {
                const double T=I*.163,V=D*27.*FMath::Sin(T),Z=245.8-23.1*FMath::Cos(T);
                Line(U,Y,V,Z,5.6,4.88,Shade);
                Line(U,Y,V,Z,3.9,5.03,Gold);
                Line(U-D*.96,Y+.91,V-D*.96,Z+.91,.87,5.18,Edge);
                U=V;Y=Z;
            }
            Line(26.*D,251,18.*D,264,2.8,5.08,Gold);
            Line(18.*D,264,0,266,2.7,5.08,Gold);
            Petal(9.*D,225.,19.*D,232.,5.4,5.34,Gold);
            Petal(19.*D,233.,22.*D,246.,5.4,5.34,Edge);
            Petal(18.*D,233.,16.*D,241.,3.3,5.45,Gold);
            Petal(18.*D,247.,13.*D,255.,5.,5.47,Gold);
            Petal(18.*D,247.,21.*D,255.,5.,5.44,Gold);
            Petal(8.*D,264.,2.*D,258.,4.,5.3,Edge);
            // Four-step Greek-key surround and undercut floral tiles.
            for(int J=0;J<3;++J)
            {
                const double Z=222.+J*19.;
                Rect(42.*D,Z,14.,15.,4.24,Pine);
                Rect(42.*D,Z,11.5,12.,4.38,Jade);
                for(double K:{-1.,1.})
                    Line(D*38.,Z+4.*K,D*46.,Z-4.*K,2.2,4.74,Leaf);
            }
        }
        for(int I=-3;I<=3;++I)
        {
            const double U=I*11.;
            Rect(U,212.,8.4,8.4,4.34,Pine);
            Rect(U,212.,5.6,5.6,4.57,Leaf);
            Rect(U,212.,3.1,3.1,4.7,Jade);
        }
        // Numerals on these plaques are tall, hand-cut figures.
        for(double U:{-11.,-4.5})
        {
            Rect(U,244.,3.35,17.,5.7,Cream);
            Line(U-3.,248.,U+.7,252.,2.2,5.8,Cream);
            Rect(U,235.1,4.7,1.5,5.83,Edge);
        }
        for(int J=0;J<16;++J)
        {
            const double A=UE_DOUBLE_TWO_PI*J/16.,T=UE_DOUBLE_TWO_PI*(J+1)/16.;
            Line(7.9+5.6*FMath::Cos(A),244.+8.*FMath::Sin(A),
                 7.9+5.6*FMath::Cos(T),244.+8.*FMath::Sin(T),3.35,5.7,Cream);
        }
    }
};

inline void Walls(FBuilder& B,double Side)
{
    auto Run=[&](double A,double D,bool Old)
    {
        const double W=D-A,M=(A+D)*.5,Top=Old?320.:255.;
        B.Box({M,Side*(Rear+10.),Top*.5},{W,20.,Top},White,true,7);
        const FTile P{B,M,Side};
        P.Rect(0,32.,W,64.,.37,Roman,7);
        P.Rect(0,3.,W,6.,.66,Bronze);
        P.Rect(0,65.,W,7.,.74,Buff);
        if(!Old)
        {
            P.Rect(0,202.,W,12.,.72,Terra);
            for(double N=A+280.;N<D-145.;N+=Pitch*2.)
                B.Text(TEXT("110 ST"),{N,Side*(Rear-1.),149.},{-Side,0,0},Up,14.,Ink,119.);
            return;
        }
        P.Rect(0,274.,W,41.,.66,Jade);
        P.Rect(0,261.,W,6.,.72,Pine);
        P.Rect(0,247.,W,12.,.79,Buff);
        P.Rect(0,87.,W,7.62,.84,Terra);
        for(double N=A+9.;N<D-9.;N+=30.48)
        {
            const FTile L{B,N,Side};
            L.Rect(0,276.,16.,13.,.89,Leaf);
            L.Rect(0,276.,12.,9.,1.08,Pine);
            L.Rect(0,276.,7.,4.,1.16,Jade);
        }
        for(int J=0;J<=23;++J)
        {
            const double N=Bay0+J*Pitch;
            if(N-56.>A&&N+56.<D)
            {
                const FTile R{B,N,Side};
                R.Rect(0,202.,104.,13.,1.09,Buff);
                R.Rect(0,87.,70.,8.3,1.12,Buff);
                for(double S:{-1.,1.})
                {
                    R.Rect(11.8*S,132.,8.3,130.,1.25,Buff);
                    R.Rect(35.*S,133.,8.,134.,1.26,Buff);
                    R.Rect(58.*S,143.,8.,110.,1.32,Terra);
                    R.Rect(65.*S,205.,7.,17.,1.32,Terra);
                    R.Rect(72.*S,222.,7.,17.,1.32,Terra);
                    R.Rect(58.*S,222.,7.,8.,1.32,Terra);
                }
                R.Wreath();
            }
            const double U=N+Pitch*.5;
            if(J%2==0&&U-130.>A&&U+130.<D)FTile{B,U,Side}.Tablet();
        }
    };
    Run(South,Extension,false);
    auto Portal=[&](double L,double R,const TCHAR* Label)
    {
        const double M=(L+R)*.5;
        B.Box({M,Side*(Rear+10.),317.},{R-L,20.,14.},Shell,true,5);
        const FVector P(M,Side*(Rear-25.),261.),Right(-Side,0,0),Normal(0,-Side,0);
        B.Box(P,{305.,6.,40.},Ink,false,2);
        B.Box(P+Up*17.,{305.,6.6,.85},White,false,2);
        B.Text(TEXT("Exit"),P+Normal*3.42-Right*119.,Right,Up,15.,Red,51.,6);
        B.Text(Label,P+Normal*3.55+Right*28.,Right,Up,13.,White,218.,6);
        B.Text(Side>0?TEXT("Uptown & The Bronx"):TEXT("Downtown"),P-Normal*3.55,-Right,Up,13.,White,246.,6);
        for(double S:{-1.,1.})B.Rod(P+Right*(127.*S)+Up*20.,P+Right*(127.*S)+Up*53.,1.3,Anchor,false,1,6);
    };
    if(Side>0.)
    {
        Run(Extension,-1713.,true);
        Portal(-1713.,-1213.,TEXT("110 St & Broadway SE"));
        Run(-1213.,-157.,true);
        Portal(-157.,343.,TEXT("110 St & Broadway NE"));
        Run(343.,North,true);
    }
    else
    {
        Run(Extension,-418.,true);
        Portal(-418.,82.,TEXT("110 St & Broadway NW"));
        Run(82.,North,true);
    }
}

inline void Roof(FBuilder& B)
{
    const FColor Enamel(187,182,159),Shadow(116,110,99);
    auto Run=[&](double A,double D,bool Old)
    {
        const double W=D-A,M=(D+A)*.5,T=Old?316.:254.,Half=Old?574.:Lip;
        B.Box({M,0,306},{W,2.*Half,22},Anchor,false,5);
        for(double S:{-1.,1.})
        {
            const double Width=Rear-Half,E=S*(Half+Rear)*.5;
            B.Box({M,E,T+10.},{W,Width,20},Enamel,true,5);
            B.Box({M,S*(Half+4.),(T+294.)*.5},{W,8.,FMath::Abs(T-294.)+4.},Anchor,false,1);
            for(double N=A;N<D;N+=152.4)
            {
                const double L=FMath::Min(D-N,152.4);
                if(Old)
                {
                    auto Pt=[&](int J,double Y)
                    {
                        const double R=(J-3.)/3.;
                        return FVector(N+L*J/6.,E+Y,T-1.-8.5*R*R);
                    };
                    for(int K=0;K<6;++K)
                        B.Quad(Pt(K,-.5*Width),Pt(K+1,-.5*Width),Pt(K+1,.5*Width),Pt(K,.5*Width),Enamel,false,5);
                    B.Box({N,E,T-11.},{14.,Width,4.6},Shell,false,5);
                    for(double Offset:{-6.,6.})B.Box({N+Offset,E,T-13.4},{1.2,Width,1.1},Shadow,false,5);
                }
                else B.Box({N,E,T-2.},{11.,Width,5.},Shadow,false,5);
            }
            for(double Wire:{461.,477.,493.})B.Box({M,Wire*S,285.},{W,7,7},Anchor,false,1);
            const double LampY=644.*S,LampZ=Old?274.:231.;
            B.Box({M,LampY,LampZ+5.},{W,32.,10.},Metal,false,1);
            for(double N=A;N<D;N+=152.4)
            {
                const double L=FMath::Min(152.4,D-N);
                if(L<9.)continue;
                for(double Offset:{-8.,0.,8.})
                    B.Box({N+L*.5,LampY+Offset,LampZ},{L-6.,6.,2.8},FColor(244,249,240),false,3);
                B.Box({N,LampY,LampZ+3.},{5.,34.,10.},Metal,false,1);
                B.Box({N,LampY,(T+LampZ+8.)*.5},{2,4,T-LampZ-8.},Anchor,false,1);
            }
            if(Old)
            {
                for(double N=A+230.;N<D;N+=Pitch)
                {
                    B.Box({N,871.*S,299.},{34,34,8},Shell,false,2);
                    B.Rod({N,871.*S,293.},{N,871.*S,295.},10.,Metal,false,1,10);
                    B.Box({N,766.*S,301.},{1.3,184.,1.5},Shadow,false,1);
                }
            }
        }
    };
    Run(South,Extension,false);
    Run(Extension,North,true);
    for(double S:{-1.,1.})
        B.Box({Extension,765.5*S,285.},{9.,519.,65.},Enamel,false,5);
}

inline void Platform(FBuilder& B,double S)
{
    constexpr double W=Rear-Lip,Length=North-South;
    const double E=(Rear+Lip)*.5*S;
    B.Box({0,E,-4.},{Length,W,8.},FColor(164,161,148),true,4);
    B.Box({0,E,-75.},{Length,W,134.},Anchor,false,5);
    auto Print=[&](double X,double Y,double Z,double SizeX,double SizeY,FColor C,int K=0)
    {
        const double A=X-SizeX*.5,D=X+SizeX*.5,H=Y*S+SizeY*.5,L=Y*S-SizeY*.5;
        B.Quad({A,H,Z},{D,H,Z},{D,L,Z},{A,L,Z},C,false,K);
    };
    Print(0,Lip+30.5,.38,Length,61.,Yellow,8);
    for(double X=South+30.48;X<North;X+=30.48)
    {
        Print(X,796.,.26,.54,458.,FColor(93,87,77));
        if(FMath::Fmod(X-South+.1,60.96)<1.)Print(X,536.5,.55,.68,61.,Bronze);
    }
    for(int K=0;K<15;++K)Print(0,567.+30.48*K,.27,Length,.48,FColor(86,84,74));
    for(double D:{-1.,1.})
    {
        B.Box({D*7908.,E,163.},{16.,W,326.},White,true,7);
        B.Box({D*7898.,E,32.},{5.,W,64.},Roman,false,7);
        B.Box({D*7897.,E,87.},{5.,W,8.},Terra,false,2);
    }
    // Keep the lane through the door centre clear. Adjust an individual
    // pier within the bay when it would coincide with the stopped train.
    auto Pier=[&](double X,bool Old)
    {
        for(int J=0;J<10;++J)for(double K:{-512.,0.,512.})
        {
            const double Door=(4.5-J)*1560.+K;
            if(FMath::Abs(X-Door)<68.)X=Door+(X>Door?68.:-68.);
        }
        const double Y=589.*S,T=Old?297.:254.;
        if(Old)
        {
            B.Box({X,Y,T*.5},{38.,38.,T},White,true,7);
            B.Box({X,Y,8.},{41.,41.,16.},Metal,false,1);
            B.Box({X,Y,271.},{39.,39.,7.6},FColor(83,74,68),false,7);
            B.Box({X,Y,291.},{45.,45.,12.},Shell,false,5);
        }
        else
        {
            B.Box({X,Y,T*.5},{31,4,T},Anchor,false,1);
            for(double D:{-1.,1.})B.Box({X,Y+13.*D,T*.5},{32,3,T},Anchor,false,1);
            B.Block({X,Y,T*.5},{32,29,T});
            B.Box({X,Y,5.},{35,34,10},Anchor,false,1);
        }
        for(double D:{-1.,1.})
        {
            const FVector P(X+(Old?19.45:16.5)*D,Y,160.);
            B.Box(P,{1.,34.,20.},White,false,2);
            B.Text(TEXT("110"),P+FVector(D*.75,0,0),{0,-D,0},Up,13.,Ink,30.);
        }
    };
    for(double X=Bay0;X<North-30.;X+=Pitch)Pier(X,true);
    for(double X=Extension-.5*Pitch;X>South+33.;X-=Pitch)Pier(X,false);
    // Route boards face both the platform and passing trains.
    for(double N:{-6720.,-3280.,-885.,1640.,4960.,7120.})
    {
        const bool Low=N<Extension;
        const FVector P(N,534.*S,Low?221.:246.);
        B.Box(P,{266.,4.,38.},Ink,false,2);
        B.Box(P+Up*16.,{266.,4.6,.83},White,false,2);
        for(double D:{-1.,1.})
        {
            const FVector R(D,0,0),Z(0,D,0),Q=P+Z*2.75;
            B.Rod(Q-R*109.,Q-R*109.+Z*.6,13.3,Red,false,2,22);
            B.Text(TEXT("1"),Q-R*109.+Z,R,Up,16.,White,12.,6);
            B.Text(S>0?TEXT("Uptown & The Bronx"):TEXT("Downtown"),Q+R*14.+Up*5.3,R,Up,10.4,White,201.,6);
            B.Text(S>0?TEXT("To Van Cortlandt Park-242 St"):TEXT("To South Ferry"),Q+R*14.-Up*8.,R,Up,8.4,White,212.,6);
            const FVector Stem=P+R*95.;
            B.Rod(Stem+Up*18.,Stem+Up*(Low?37.:50.),1.2,Anchor,false,1,6);
        }
    }
}
} // namespace CathedralPlatform49

inline void Cathedral49(FBuilder& B)
{
    CathedralPlatform49::Roof(B);
    for(double S:{-1.,1.})
    {
        CathedralPlatform49::Platform(B,S);
        CathedralPlatform49::Walls(B,S);
    }
}
