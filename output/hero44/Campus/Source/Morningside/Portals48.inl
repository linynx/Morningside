// 116 St, street fittings. Distances are centimetres from the first nosing.
// Both sidewalks have two independent enclosures. In particular the ad cases
// are freestanding at the *bottom* end of each run, never over the first step.
// Details checked against the Columbia Spectator (4 Nov 2021, 19 Aug 2024),
// Teachers College and Barnard College photos. Poster artwork is original.

inline void BuildPortal(FBuilder& B,const FPortal& P)
{
    const FVector Ahead(P.Dir,0,0), Right(0,P.Dir,0), Up(0,0,1);
    const double Run=P.Run, Half=P.Half, Rail=Half+8.;
    const FColor Bronze(35,79,70), Paint(42,99,88), Edge(57,118,105);
    const FColor Shadow(22,58,55), Granite(49,51,54), Lip(78,81,83);
    const FColor Steel(183,183,172), Black(19,24,29), Milk(248,246,233);
    const FColor Signal(216,47,40), White(246,248,242), Gold(220,177,69);
    const bool Columbia=P.Lip.Y>0;
    auto At=[&](double X,double Y,double Z){return P.Lip+Ahead*X+Right*Y+Up*Z;};
    auto Box=[&](double X,double Y,double Z,double L,double W,double H,FColor C,int M=2){
        B.Box(At(X,Y,Z),FVector(L,W,H),C,false,M);
    };
    auto Tube=[&](double X,double Y,double Z0,double Z1,double R,FColor C,int M=2){
        B.Rod(At(X,Y,Z0),At(X,Y,Z1),R,C,false,M,16);
    };
    // Chips on exposed corners reveal red primer and old paint. Keep these
    // small, sparse and deterministic so the two approaches age differently.
    auto Chip=[&](FVector C,FVector U,FVector V,int Index){
        const FColor Under=(Index%3)?FColor(84,122,105):FColor(123,77,58);
        B.Quad(C-U,C-U*.62+V,C+U,C+U*.24-V*.68,Under);
    };

    // Threshold: a bolted anti-slip insert flanked by worn yellow returns.
    Box(-16.,0,.28,32.,2*Half,.62,FColor(74,75,75),1);
    for(double S:{-1.,1.})
    {
        Box(-16.,S*(Half-5.),.65,32.,10.,.19,Gold,0);
        for(int I=-3;I<=3;++I)
            Tube(-16.+S*10.,I*22.,.58,.84,.99,Steel,1);
    }
    for(int I=0;I<10;++I)
        Box(-1.6-I*3.2,0,.64,.35,2*Half-20.,.16,FColor(94,96,95),1);

    // Cast post, socket rings, fluted lamp standard and two moulded lenses.
    // The white underside is luminous. Preserve saturated colour on the dome.
    auto Lamp=[&](double Y){
        constexpr double X=4., Z=271., Radius=16.5;
        Box(X,Y,145,16,16,14,Paint);
        Box(X,Y,152,18,18,3,Bronze);
        Box(X,Y,154,14,14,2,Edge);
        Tube(X,Y,155,247,3.7,Paint);
        Tube(X,Y,155,160,6.5,Bronze);
        Tube(X,Y,160,164,5.1,Edge);
        Tube(X,Y,241,245,4.3,Edge);
        Tube(X,Y,245,247,5.4,Bronze);
        Tube(X,Y,247,251,6.0,Paint);
        Tube(X,Y,251,254,8.1,Bronze);
        Tube(X,Y,254,256,9.6,Edge);
        for(int I=0;I<8;++I)
        {
            const double A=I*UE_DOUBLE_PI/4.;
            const FVector D=FVector(FMath::Cos(A),FMath::Sin(A),0);
            B.Rod(At(X,Y,243)+D*3.75,At(X,Y,254)+D*8.7,.84,Paint,false,2,6);
        }
        const FColor Lens=P.ExitOnly?FColor(186,44,38):FColor(12,155,99);
        // Two halves meeting at a steel compression band. Shared sampling
        // avoids the white light bleeding through a separately meshed cap.
        constexpr int Slices=28;
        auto Cap=[&](int I,int J){
            const double A=2.*UE_DOUBLE_PI*I/Slices, V=UE_DOUBLE_PI*J/16.;
            const double R=Radius*FMath::Cos(V);
            return At(X+R*FMath::Cos(A),Y+R*FMath::Sin(A),Z+Radius*FMath::Sin(V));
        };
        for(int I=0;I<Slices;++I)
        {
            for(int J=-7;J<7;++J)
                B.Quad(Cap(I,J),Cap(I,J+1),Cap(I+1,J+1),Cap(I+1,J),J<0?Milk:Lens,false,J<0?3:2);
            B.Face(Cap(I,7),At(X,Y,Z+Radius),Cap(I+1,7),nullptr,Lens,0,2);
            B.Face(Cap(I+1,-7),At(X,Y,Z-Radius),Cap(I,-7),nullptr,Milk,0,3);
        }
        B.Rod(At(X,Y,Z-1.42),At(X,Y,Z+1.42),Radius+.42,Shadow,false,2,Slices);
        B.Rod(At(X,Y,Z-.43),At(X,Y,Z+.43),Radius+.58,Lip,false,1,Slices);
    };

    for(double S:{-1.,1.})
    {
        const double Y=S*Rail;
        const double Mid=Run*.5, Pitch=(Run-8.)/3.;
        B.Block(At(Mid,Y,71.),FVector(Run+10,17,142));
        B.Block(At(4,Y,202.),FVector(11,11,124));
        // Stone plinth, projecting bevel and iron sill. Sink the exterior face
        // below the pavement to accommodate the grade change over one stair.
        // Project slightly past the tiled retaining wall and avoid a coplanar seam.
        Box(Mid,Y,-1.,Run+10,16.56,44,Granite,5);
        Box(Mid,Y,21.5,Run+9,16.5,1.8,Lip,1);
        Box(Mid,Y,23.6,Run+5,11,2.4,Shadow);
        Box(Mid,Y,31.6,Run+4,9,14,Paint);
        Box(Mid,Y,39.,Run,7,3,Bronze);
        Box(Mid,Y,41.,Run,8,1.3,Edge);
        Box(Mid,Y,132.,Run,8,2,Shadow);
        Box(Mid,Y,134.,Run,9,2,Paint);
        Box(Mid,Y,138.,Run+3,12,6,Bronze);
        Box(Mid,Y,141.,Run+4,12.4,1.6,Edge);
        for(int K=0;K<24;++K)
        {
            const double X=12.+(K*K*29+41*K+int(Run)+int(S*137))%int(Run-24.);
            const double F=(K%2)?S:-S;
            const bool Sill=K%3==0;
            const FVector A=At(X,Y+F*(Sill?4.66:6.38),Sill?25.7+K%10:140.9);
            Chip(A,Ahead*(.47+(K*11)%19*.107),Up*(.24+K%5*.1),K);
        }
        for(int I=0;I<4;++I)
        {
            const double X=4.+Pitch*I;
            const double W=(I==0 || I==3)?14.:10.;
            Box(X,Y,23.,W+3.,16.,2.,Bronze);
            Box(X,Y,32.,W+1.,15.,16.,Paint);
            Box(X,Y,40.,W+.4,14.,2.,Edge);
            Box(X,Y,86.,W,13.,92.,Paint);
            Box(X,Y,132.,W+1.,14.,2.4,Shadow);
            Box(X,Y,136.,W+2.,15.,5.5,Bronze);
            Box(X,Y,140.6,W+3.,16.,3.8,Paint);
            for(int K=0;K<5;++K)
            {
                const double F=(K%2)?S:-S;
                const double H=43.+(int(Run)+K*K*41+I*53)%83;
                Chip(At(X+W*.5-.72,Y+F*6.67,H),Ahead*.52,Up*(.5+.43*K),I+K);
            }
            for(double D:{-1.,1.})
                Tube(X+D*(W*.5+.6),Y-S*6.8,24.,25.,.72,Steel,1);
        }

        for(int I=0;I<3;++I)
        {
            const double X=4.+I*Pitch;
            const int Count=FMath::RoundToInt((Pitch-12.)/11.75);
            for(int J=0;J<Count;++J)
            {
                const double K=X+6.+(Pitch-12.)*(J+.5)/Count;
                Box(K,Y,86.2,2.44,2.44,91.,(J%3)?Paint:Bronze);
                // Short square cast finials on top of the flat cap rail.
                const FVector A=At(K,Y,141.8);
                const FVector D=A+Up*4.1;
                const FVector V[4]={Ahead*1.9,Right*1.9,Ahead*(-1.9),Right*(-1.9)};
                for(int F=0;F<4;++F)
                    B.Face(A+V[F],D,A+V[(F+1)%4],nullptr,Paint,0,2);
            }
        }

        // Recessed black panels in the middle bay, framed on both faces.
        Box(Mid,Y,110.,Pitch-10.,4,42.,Black);
        Box(Mid,Y,88.,Pitch-9.,7,4.,Paint);
        for(double Face:{-1.,1.})
            for(int I=-1;I<=1;++I)
            {
                const FVector A=At(Mid+I*Pitch*.32,Y+Face*3.45,88.);
                B.Rod(A,A+Right*(Face*.8),.86,Bronze,false,1,8);
            }
        const FVector Across=Ahead*S;
        const FVector Side=At(Mid,Y+S*2.45,110.);
        B.Text(P.Cathedral?TEXT("Cathedral Parkway"):P.ExitOnly?TEXT("Exit Only"):TEXT("116 Street Station"),Side+Up*5.,Across,Up,8.4,White,Pitch-22.);
        B.Text(P.Cathedral?TEXT("110 Street"):TEXT("Columbia University"),Side-Up*6.,Across,Up,7.4,White,Pitch-22.);
        // Stainless return at the post meets the sloping rail at +18 cm.
        const double Hand=S*(Half-7.);
        const FColor HandSteel(158,161,156);
        B.Rod(At(4,Y-S*5.7,90),At(4,Hand,90),2.55,HandSteel,false,1,14);
        B.Rod(At(4,Y-S*6.1,90),At(4,Y-S*7.9,90),5.12,Steel,false,1,16);
        B.Sphere(At(4,Hand,90),2.55,HandSteel,1);
        B.Rod(At(4,Hand,90),At(18,Hand,90),2.55,HandSteel,false,1,14);
        B.Sphere(At(18,Hand,90),2.55,HandSteel,1);
        B.Rod(At(18,Hand+S*9.,79.),At(16,Y,79.),1.47,HandSteel,false,1);
        Lamp(Y);
    }

    // End bulkhead. Keep the underside clear for the separate stair collision.
    const double Panel=2.*Half-18.;
    B.Block(At(Run+5.,0,73.),FVector(16.,2*Rail,146.));
    B.Block(At(Run+5.,0,190.),FVector(12.,Panel+12.,91.));
    Box(Run+7.,0,-1.,16,2*Rail+16,44,Granite,5);
    Box(Run+7.,0,21.8,16,2*Rail+16,2,Lip,1);
    Box(Run+5.,0,32.6,12,2*Rail,20.1,Paint);
    Box(Run+5.,0,43.,10,2*Rail,3,Edge);
    Box(Run+5.,0,47.,11,2*Rail,5,Bronze);
    Box(Run+5.,0,88.,9,Panel+2.,77,Black);
    Box(Run+5.,0,135.5,12,2*Rail,18,Paint);
    Box(Run+5.,0,145.5,13,2*Rail,2.5,Bronze);
    Box(Run+5.,0,190.,11,Panel+18.,88.,Shadow);
    for(double D:{-1.,1.})
    {
        const double Y=D*(Panel*.5+3.);
        Box(Run+5.,Y,83.,14,5.,125.,Bronze);
        Box(Run+5.,Y,190.,13,7.,88.,Paint);
        Box(Run+13.55,Y,65.,4,4.,164.,Paint);
        for(double Z:{7.,35.,128.,140.,153.,228.})
            B.Rod(At(Run+11.,Y,Z),At(Run+15.7,Y,Z),.92,Bronze,false,1,8);
    }
    for(int K=0;K<17;++K)
    {
        const double Y=(K*67+int(Run))%150-75.;
        Chip(At(Run+11.17,Y,25.+(K*67)%14),Right*(.53+K%4*.5),Up*(.4+K%5*.26),K);
    }
    for(double Z:{148.,232.})Box(Run+5.,0,Z,13,Panel+18.,4.,Paint);

    // Repeat the legend on both faces. Letters sit flush on the enamel and
    // reverse their local axes on the pavement side so neither face mirrors.
    for(double Face:{-1.,1.})
    {
        const FVector Lateral=Right*(-Face);
        auto Mark=[&](double Y,double Z,double Depth){
            return At(Run+5.+Face*Depth,-Face*Y,Z);
        };
        Box(Run+5.+Face*4.75,0,123.6,.35,Panel-2.,.59,White);
        if(!P.ExitOnly)
        {
            B.Text(P.Cathedral?TEXT("Cathedral Parkway"):TEXT("116 Street Station"),Mark(-4.8,113.,5.1),Lateral,Up,12.8,White,Panel-13.,6);
            B.Text(P.Cathedral?TEXT("110 Street Station"):TEXT("Columbia University"),Mark(0,96.,5.1),Lateral,Up,12.8,White,Panel-3.,6);
            if(P.Cathedral)B.Text(Columbia?TEXT("Uptown & The Bronx"):TEXT("Downtown"),Mark(18.,72.,5.8),Lateral,Up,7.8,White,Panel-51.,6);
            const double Bullet=-Panel*.5+15.1;
            B.Rod(Mark(Bullet,72.,4.4),Mark(Bullet,72.,5.25),13.8,Signal,false,2,40);
            B.Text(TEXT("1"),Mark(Bullet-.25,72.,5.68),Lateral,Up,15.7,White,15.,6);
        }
        else
        {
            // 115 St is a separate exit, not a fifth public entrance.
            Box(Run+5.+Face*4.86,0,104.,.45,Panel-2.,31.,Signal);
            B.Text(TEXT("Exit Only"),Mark(-19.,106.,5.5),Lateral,Up,17.9,White,Panel-44.,6);
            B.Text(TEXT("No entry"),Mark(-29.,75.,5.15),Lateral,Up,13.9,White,Panel-65.,6);
        }

        // Individually framed civic posters. Process colours and shallow relief
        // give the two original prints a common palette without external images.
        const bool Hudson=(Face>0) != Columbia;
        const double W=Panel-3.;
        auto Print=[&](double X,double Z,double Width,double H,double Offset,FColor Ink){
            const FVector C=Mark(X,Z,5.65+Offset), U=Lateral*(.5*Width), V=Up*(.5*H);
            B.Quad(C-U-V,C+U-V,C+U+V,C-U+V,Ink);
        };
        const FColor Paper(234,224,191), Navy(32,57,74), Sky=Hudson?FColor(151,184,187):FColor(203,173,134);
        Print(0,190,W,79.,0.,Sky);
        Print(0,161,W,21.,.15,Navy);
        B.Rod(Mark(45.,203.,5.7),Mark(45.,203.,5.93),17.,Paper,false,0,32);
        if(Hudson)
        {
            Print(0,178.,W,13.,.29,FColor(80,130,151));
            for(int I=0;I<19;++I)
            {
                const double H=4.+(I*13)%7;
                Print((I-9)*W/19.,184.+H*.5,W/19.+.1,H,.39,FColor(67,104,117));
            }
            Print(0,191,W,2.5,.49,Navy);
            for(double X:{-6.,52.})
            {
                Print(X,198.,5.6,34.,.6,Navy);
                for(int I=0;I<4;++I)Print(X,196.+I*5.,2.3,3.7,.73,Sky);
            }
            auto Cable=[](double X){
                const double D=FMath::Min(FMath::Abs(X+6.),FMath::Abs(X-52.));
                const double T=FMath::Max(0.,1.-D/29.);
                return 194.+19.*T*T;
            };
            for(int I=-12;I<=11;++I)
            {
                const double X=(I+.5)*W/24.;
                const double H=Cable(X)-191.;
                Print(X,191.+H*.5,.48,H,.82,Navy);
                const double L=I*W/24., R=(I+1)*W/24.;
                const FVector A=Mark(L,Cable(L),6.58), D=Mark(R,Cable(R),6.58);
                B.Quad(A,D,D+Up*.93,A+Up*.93,Navy);
            }
        }
        else
        {
            // Low Library's stepped podium, ten columns, pediment and dome.
            for(int I=0;I<4;++I)Print(26,173.+I*2.2,88.-I*7.,2.4,.38,Paper);
            Print(26,190.,57.,20.,.49,Navy);
            for(int I=0;I<10;++I)Print(26+(I-4.5)*6,190.,3.9,20.,.61,Paper);
            Print(26,201.,64.,3.,.72,Paper);
            for(int I=0;I<9;++I)
                Print(26,211.+I,40.*FMath::Sqrt(1.-I*I/81.),1.1,.84,Navy);
            B.Quad(Mark(-6,202,6.61),Mark(58,202,6.61),Mark(26.5,213,6.61),Mark(25.5,213,6.61),Paper);
        }
        B.Text(Hudson?TEXT("Riverside"):TEXT("Low"),Mark(-W*.285,219.,6.98),Lateral,Up,8.7,Navy,W*.365);
        B.Text(Hudson?TEXT("Park"):TEXT("Library"),Mark(-W*.285,208.,6.98),Lateral,Up,8.7,Navy,W*.365);
        B.Text(TEXT("MORNINGSIDE HEIGHTS"),Mark(0,161.,6.98),Lateral,Up,6.45,Paper,W-15.);
    }

    // Original blue Wi-Fi strip and amber prismatic weatherproof luminaire.
    if(!P.ExitOnly)
    {
        Box(Run-1.76,0,33.,1.,Panel-18.,15.,FColor(61,146,183));
        B.Text(TEXT("Transit"),At(Run-2.6,-49,36),Right,Up,3.,Milk,29.);
        B.Text(TEXT("Wireless"),At(Run-2.6,-49,30.6),Right,Up,3.,Milk,29.);
        B.Text(TEXT("WiFi"),At(Run-2.6,-25,33),Right,Up,7.7,Milk,21.);
        B.Text(TEXT("FREE WI-FI"),At(Run-2.6,27.,34),Right,Up,8.25,White,76.);
    }
    Box(Run-3.,0,-17.,8.,2*Half-23.,21.,Granite,1);
    Box(Run-7.7,0,-17.,3.,2*Half-26.,16.6,Steel,1);
    Box(Run-10.,0,-17.,3.,2*Half-31.,13.4,FColor(255,226,169),3);
    for(double Z:{-22.,-19.,-16.,-13.})
        Box(Run-11.65,0,Z,.44,2*Half-32.,.42,FColor(250,231,192),3);
}
