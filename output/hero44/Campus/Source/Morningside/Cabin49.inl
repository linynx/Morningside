// R62A passenger saloon. Included inside Station48, in car-local cm.
// NYCT Conductor Induction 5A, pp. 1 and 6 (five-car unit / cab types).
// Photo studies: Wikimedia Commons "R62A 1 Train Interior.jpg" and
// "MTA NYC Subway R62A interior.jpg". All the geometry and notices below
// are original. Seat pitch and fittings are adapted to the playable shell.
inline void Cabin49(FBuilder& B,int Car,int Dir)
{
    const FColor Steel(158,159,153),Bright(198,202,197),Shadow(73,77,75),Nickel(130,130,124);
    const FColor Cream(218,207,174),Ceiling(203,194,174),Ink(23,28,34),White(237,238,224);
    const FColor Cherry(192,62,39),Citrus(222,90,26),Honey(232,158,61),Black(29,31,33);
    const FVector Up(0.,0.,1.);
    auto Case=[&](FVector Center,FVector Size,FColor Tone,int Finish=1)
    {
        B.Box(Center,Size,Tone,false,Finish);
    };
    auto Tube=[&](FVector A,FVector C,double Radius=1.62)
    {
        // The tubes are welded into brackets at both ends. No hidden discs.
        const FVector Axis=(C-A).GetSafeNormal();
        const FVector Radial=(A.X==C.X?FVector(1.,0.,0.):Up)*Radius;
        const FVector Around=Axis^Radial;
        FVector Last=Radial;
        for(int K=1;K<=8;++K)
        {
            const double Angle=K*UE_DOUBLE_PI*.25;
            const FVector Next=Radial*FMath::Cos(Angle)+Around*FMath::Sin(Angle);
            B.Quad(A+Last,C+Last,C+Next,A+Next,Bright,false,1);
            Last=Next;
        }
    };
    // Polished sheet flooring divided into the narrow edge coves and
    // two longitudinal runs of joined black material.
    Case({0,0,1.58},{1481.,228.,.16},Black,2);
    Case({0,0,1.69},{1480.,.32,.07},Shadow,0);
    for(double D:{-1.,1.})
    {
        Case({0,109.*D,1.76},{1479.,9.,.21},Ink,2);
        Case({0,104.*D,1.76},{1479.,.52,.21},Shadow);
    }
    // A continuous moulded shell carrying nine cupped inserts in a main
    // bay. The outer columns of a seat form a thin ivory separator. Seating
    // back, lumbar radius and rounded apron share one cross-section.
    auto Bench=[&](double Center,double S,double Length,int Count,int Pattern)
    {
        constexpr double Profile[][4]={
            {65.,37.,0.,1.},{60.6,38.8,0.,1.},{59.1,42.,0.,1.},
            {60.4,44.9,.14,0.},{64.,46.,.8,0.},{75.,45.9,1.5,0.},
            {89.,45.5,1.9,0.},{97.,46.5,1.45,.7},{100.7,49.7,.8,1.6},
            {102.,56.,.1,2.},{104.5,73.,0.,2.},{106.2,80.,0.,.82},
            {108.2,82.4,0.,0.},{113.4,83.,0.,0.}
        };
        constexpr double Cross[]={-1.,-.935,-.55,0.,.55,.935,1.};
        constexpr int Rows=14,Columns=7;
        const double Pitch=Length/Count;
        Case({Center,S*88.65,36.18},{Length+.1,50.,2.55},Cream,2);
        Case({Center,S*63.74,36.3},{Length,.28,2.76},Nickel);
        Case({Center,S*105.,21.},{Length,16.,31.},Shadow);
        Case({Center,S*109.,9.},{Length,8.,14.},Ink);
        Case({Center,S*112.,58.},{Length,3.,48.7},Cream,2);
        Case({Center,S*112.7,86.},{Length,1.7,6.},Steel);
        const FColor Colors[]={Citrus,Citrus,Honey,Honey,Cherry,Cherry,Citrus,Honey,Honey};
        for(int I=0;I<Count;++I)
        {
            const double X=Center+(I-.5*(Count-1))*Pitch;
            const FColor Color=Colors[(Pattern+I)%9];
            FVector Grid[Rows][Columns];
            for(int J=0;J<Rows;++J)
            {
                const auto& Row=Profile[J];
                for(int K=0;K<Columns;++K)
                {
                    const double Bend=1.-Cross[K]*Cross[K];
                    Grid[J][K]=FVector(X+S*Cross[K]*Pitch*.5,S*(Row[0]+Row[3]*Bend),Row[1]-Row[2]*Bend);
                }
            }
            for(int J=0;J<Rows-1;++J)
            {
                for(int K=0;K<Columns-1;++K)
                {
                    const bool Edge=J<2||J==Rows-2||K==0||K==Columns-2;
                    B.Quad(Grid[J][K],Grid[J+1][K],Grid[J+1][K+1],Grid[J][K+1],Edge?Cream:Color,false,2);
                }
            }
            // The ends of the moulding face the doors and need real returns.
            if(I==0||I==Count-1)
            {
                for(int K:{0,Columns-1})
                {
                    const bool FirstEnd=(K==0)==(S>0.);
                    if(I!=(FirstEnd?0:Count-1))continue;
                    const FVector Base(Grid[0][K].X,113.5*S,35.1);
                    for(int J=0;J<Rows-1;++J)
                        B.Face(Base,Grid[J][K],Grid[J+1][K],nullptr,Cream,0,2);
                }
            }
        }
        for(double D:{-1.,1.})
        {
            const double X=Center+D*(.5*Length+1.9);
            const FVector Bottom(X,59.*S,38.),Top(X,59.*S,196.);
            Tube(Bottom,Top);
            Tube(Bottom,{X,101.*S,38.});
            // Offset elbow follows the sloped outer armrest.
            const double Points[][2]={{59.,61.},{65.,61.},{69.,62.2},{90.,81.},{94.,82.5},{111.,82.5}};
            for(int J=1;J<6;++J)
                Tube({X,S*Points[J-1][0],Points[J-1][1]},{X,S*Points[J][0],Points[J][1]},1.43);
            Case({X,S*110.,82.5},{5.,5.,5.},Steel);
            Case({X-D*3.75,108.*S,61.},{.52,4.6,11.},Nickel);
        }
    };
    for(double S:{-1.,1.})
    {
        const FVector R(-S,0,0),Inside(0,-S,0);
        for(double D:{-1.,1.})
        {
            const bool Full=(D>0.?Car%5==0:Car%5==4);
            Bench(D*256.,S,370.,9,(D*S>0.?2:0)+(Car%3)*2);
            if(Full||D==S)Bench(D*606.,S,43.,1,2);
            else Bench(D*653.,S,137.,3,1);
            // Framed pocket panels blank out only solid steel between the
            // doorway and window. One side carries a simplified strip map.
            for(double Offset:{-1.,1.})
            {
                const double BayX=D*(256.+Offset*160.);
                const FVector P(BayX,S*112.1,133.);
                Case(P,{53.,2.4,90.},Nickel);
                Case(P+Inside*1.32,{49.,.45,86.},Ink,0);
                Case(P+Inside*1.61,{48.,.28,85.},Cream,0);
                const FVector Paper=P+Inside*1.89;
                if(D*S*Offset<0.)
                {
                    Case(Paper,{47.8,.27,84.9},FColor(166,194,197),0);
                    const auto Point=[&](double Xp,double H,double T){return Paper+R*Xp+Up*H+Inside*T;};
                    // Abstract river and island diagram, not a navigation map.
                    B.Quad(Point(-18,-34,.22),Point(-10,-38,.22),Point(8,8,.22),Point(-5,10,.22),White);
                    B.Quad(Point(-5,10,.23),Point(8,8,.23),Point(17,34,.23),Point(5,34,.23),White);
                    B.Quad(Point(-7,-41,.23),Point(23,-41,.23),Point(23,17,.23),Point(13,4,.23),Cream);
                    B.Quad(Point(-23,-32,.23),Point(-20,-31,.23),Point(-6,34,.23),Point(-23,34,.23),Cream);
                    auto Stroke=[&](double X1,double H1,double X2,double H2,FColor Tint,double T=.43)
                    {
                        const FVector A=Point(X1,H1,T),C=Point(X2,H2,T);
                        const FVector V=((C-A)^Inside).GetSafeNormal()*.35;
                        B.Quad(A-V,A+V,C+V,C-V,Tint);
                    };
                    const FColor Lines[]={Cherry,FColor(48,83,147),Citrus,FColor(29,126,92)};
                    for(int J=0;J<4;++J)
                    {
                        const double X=J*2.24-.93;
                        Stroke(X-16.,-32.,X-10.,-16.,Lines[J]);
                        Stroke(X-10.,-16.,X-10.,-12.+J,Lines[J]);
                        Stroke(X-10.,-12.+J,X+1.,11.,Lines[J]);
                        Stroke(X+1.,11.,X+8.,31.,Lines[J]);
                        for(int K=0;K<5;++K)
                        {
                            const double U=(K+1)/6.;
                            const FVector A=Point(X-10.+11.*U,(1.-U)*(-12.+J)+11.*U,.53);
                            B.Quad(A-R*.38-Up*.42,A-R*.38+Up*.42,A+R*.38+Up*.42,A+R*.38-Up*.42,Ink);
                        }
                    }
                    for(int J=0;J<3;++J)
                    {
                        const double Y=-23.+J*9.,X=-8.+J*4.;
                        Stroke(X,Y,14.,Y-2.,Lines[J],.48);
                        Stroke(14.,Y-2.,22.,Y-10.,Lines[J],.48);
                    }
                    Stroke(-17.,-27.,-13.,-36.,Cherry);
                    Stroke(-13.,-36.,-10.,-31.,Cherry);
                    Stroke(-11.,-16.,-22.,-21.,Nickel);
                    Stroke(-3.,8.,-17.,4.,Nickel);
                    Case(Paper+Up*37.+Inside*.44,{47.8,.26,9.},Ink,0);
                    B.Text(TEXT("Manhattan"),Paper+Up*37.+Inside*.8,R,Up,4.7,White,42.);
                }
                else
                {
                    const FColor Lake(42,86,106);
                    Case(Paper+Up*16.,{47.5,.35,51.},Lake,0);
                    B.Rod(Paper+Up*22.-R*6.+Inside*.2,Paper+Up*22.-R*6.+Inside*.5,10.7,Honey,false,0,16);
                    for(int J=-4;J<=4;++J)
                    {
                        const double H=8.+((Car+J*J*3)%15);
                        Case(Paper+R*(J*5.1)+Up*(H*.5-9.4)+Inside*.69,{4.94,.22,H},Ink,0);
                    }
                    B.Text(TEXT("Uptown"),Paper-Up*20.+Inside*.73,R,Up,6.9,Ink,42.);
                    for(int J=0;J<3;++J)
                        Case(Paper-Up*(29.+J*2.7)+Inside*.5,{38.-J*4.,.24,.71},Lake,0);
                }
                Case(P+Up*48.,{33.,.46,5.4},Ink,0);
                for(int J=-1;J<=1;++J)
                    B.Rod(P+Up*48.+R*(J*8.)+Inside*.35,P+Up*48.+R*(J*8.)+Inside*.68,1.88,Cherry,false,2,8);
            }
            // Window surround and a narrow stainless kick strip.
            Case({256.*D,113.3*S,87.},{378,.74,3.},Bright);
            for(double X:{190.,322.})
            {
                Case({X*D,113.53*S,94.},{128.,.74,4.5},Cream,2);
                Case({X*D,112.*S,94.},{128.,2.5,.83},Nickel);
            }
        }
        const FVector Sign(322.*S,112.4*S,154.);
        Case(Sign,{117.,2.7,45.},Cream,2);
        Case(Sign+Inside*1.51,{108.,.6,34.},Ink,0);
        const FVector Disc=Sign+Inside*2.45+R*38.;
        B.Rod(Disc,Disc+Inside*.32,12.,Cherry,false,6,22);
        B.Text(TEXT("1"),Disc+Inside*.54,R,Up,14.6,White,13.,6);
        B.Text(Dir>0?TEXT("242 St"):TEXT("South Ferry"),Sign+Inside*2.07-R*14.+Up*6.1,R,Up,7.1,White,66.,6);
        B.Text(TEXT("Broadway"),Sign+Inside*2.07-R*14.-Up*5.4,R,Up,6.9,White,68.,6);
        // A sand-coloured perforated ceiling flanked by the ad coves and
        // two parallel light banks. Ads are original geometric compositions.
        Case({0.,S*35.,219.},{1481.,70.,1.},Ceiling,0);
        for(double Y:{17.,21.,25.})Case({0.,S*Y,218.3},{1481.,1.15,.48},Shadow,0);
        for(int I=-4;I<=4;++I)
        {
            const double X=I*164.;
            Case({X,S*37.,218.22},{.42,72.,.55},Nickel);
            Case({X,S*71.,214.5},{163.,18.,5.8},Nickel);
            Case({X,S*71.,211.35},{160.,15.4,1.4},FColor(248,238,214),3);
            Case({X,S*107.,196.8},{163.,13.,3.4},Steel);
            Case({X,S*107.,194.85},{160.,10.4,.95},FColor(247,247,235),3);
            const FVector C(X,S*91.,205.8);
            const FVector V(0,-.816*S,.578),N(0,-.578*S,-.816);
            const auto Tile=[&](double L,double H,double W,double Height,double Depth,FColor Tint)
            {
                const FVector P=C+R*L+V*H+N*Depth;
                B.Quad(P-R*(W*.5)-V*(Height*.5),P-R*(W*.5)+V*(Height*.5),
                       P+R*(W*.5)+V*(Height*.5),P+R*(W*.5)-V*(Height*.5),Tint);
            };
            Tile(0.,0.,164.,33.5,0.,Shadow);
            const FColor Stock[]={FColor(41,92,101),FColor(193,99,53),FColor(32,64,94),FColor(223,201,157)};
            const int Id=(Car+I+5+(S>0.?1:0))%4;
            Tile(0.,0.,161.5,31.,.38,Stock[Id]);
            const FColor Letter=Id==3?Ink:White;
            const TCHAR* Titles[]={TEXT("RIVER WALK"),TEXT("JAZZ"),TEXT("LIBRARY"),TEXT("HARLEM")};
            B.Text(Titles[Id],C-R*23.+V*2.+N*.68,R,V,10.,Letter,87.);
            Tile(-23.,-7.,58.,.65,.74,Letter);
            for(int K=0;K<5;++K)
                Tile(35.+8.*K,0.,6.5,9.+((K*7+I+8)%18),.75,Stock[(Id+1+K%3)%4]);
        }
        Tube({-741.5,59.*S,196.},{741.5,59.*S,196.},1.73);
        for(double X:{-708.,-577.,-439.,-257.,-73.,73.,257.,439.,577.,708.})
        {
            Tube({X,59.*S,196.},{X,59.*S,218.4},1.54);
            B.Rod({X,59.*S,214.3},{X,59.*S,218.6},3.14,Shadow,false,1,8);
        }
    }
    // The central standing space is deliberately uninterrupted for the
    // character capsule. A high grab rail replaces the central floor poles.
    Tube({-629.,0.,202.},{629.,0.,202.},1.84);
    for(int I=-3;I<=3;++I)
    {
        const double X=180.*I;
        Tube({X,0.,202.},{X,0.,218.},1.61);
        B.Rod({X,0.,214.},{X,0.,218.},3.45,Shadow,false,1,8);
    }
    for(double D:{-1.,1.})
    {
        const bool Full=D>0.?Car%5==0:Car%5==4;
        const FVector R(0,D,0),In(-D,0,0);
        const FVector Bulkhead(635.*D,Full?0.:79.5*D,110.);
        const double Width=Full?228.:69.;
        Case(Bulkhead,{4.,Width,216.},Nickel);
        if(!Full)
            Case({688.*D,47.*D,110.},{106.,4.,216.},Steel);
        for(double Z:{11.,196.})
            Case({632.8*D,Bulkhead.Y,Z},{1.,Width,6.},Shadow);
        if(Full)
        {
            Case(Bulkhead+In*2.3,{.6,77.,200.},Shadow);
            Case(Bulkhead+In*2.8,{.57,73.,195.},Steel);
            Case(Bulkhead+In*3.2+Up*17.,{.55,35.,15.},Ink,0);
            B.Text(TEXT("Crew"),Bulkhead+In*3.6+Up*17.,R,Up,6.,White,30.);
            Case(Bulkhead+In*3.7-Up*57.,{1.3,44.,32.},Nickel);
            for(int J=-4;J<=4;++J)
                Case(Bulkhead+In*4.6-Up*(57.+J*3.),{1.,41.,1.1},Shadow,0);
            B.Rod(Bulkhead+In*3.2+Up*40.,Bulkhead+In*3.8+Up*40.,10.,Cherry,false,2,10);
            Case(Bulkhead+In*4.1+Up*40.,{.7,14.,3.},White,0);
        }
        const FVector Number=Bulkhead+In*2.7+Up*66.+R*(Full?76.:0.);
        Case(Number,{.6,35.,12.},Black,0);
        B.Text(FString::FromInt(2286+Car),Number+In*.43,R,Up,8.1,White,29.);
        const FVector Notice=Bulkhead+In*3.3+Up*18.+R*(Full?76.:0.);
        Case(Notice,{2.,47.,55.},Bright);
        Case(Notice+In*1.2,{.5,43.,51.},White,0);
        Case(Notice+In*1.7+Up*18.,{.32,43.,13.},Ink,0);
        B.Text(TEXT("1  Local"),Notice+In*2.+Up*18.,R,Up,6.4,White,41.);
        for(int I=-3;I<4;++I)
            Case(Notice+In*1.85-Up*(7.+4.*I),{.29,27.+I*1.7,1.1},Nickel,0);
    }
}
