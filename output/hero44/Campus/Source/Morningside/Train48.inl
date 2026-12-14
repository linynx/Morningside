// Included inside Station48. R62/R62A Conductor Induction 5A (NYCT), p.1
// and photographs of cars 2286 and 2305. Proportions adapted to the tunnel.
// X points toward the head car. The platform is on the local +Y side.
inline void BuildCar48(FBuilder& B,int Car,int Dir)
{
    const FColor Steel(174,177,175),Clean(203,206,204),Flash(234,233,222);
    const FColor Dull(123,132,135),Lead(74,81,85),Seal(31,35,36),Void(15,18,20);
    const FColor Red(202,32,42),Ivory(246,243,229),Cab(43,56,64);
    const FVector Up(0,0,1);
    auto Case=[&](FVector Pos,FVector Size,FColor C){B.Box(Pos,Size,C,false,1);};
    auto Strut=[&](FVector A,FVector D,double R,FColor C){B.Rod(A,D,R,C,false,1,6);};

    // A panel's U points to the viewer's right and V points out of the car.
    // Rounded panes use two chords per corner. The final inner edge is open
    // so the interior behind the reveal has true parallax as the car passes.
    struct FCarWall48
    {
        FBuilder& Mesh;
        FVector U,V;
        FVector Pt(double X,double Z,double D) const {return U*X+V*D+FVector(0,0,Z);}
        void Strip(double L,double R,double Z,double H,double D,double E,FColor C,int K=1) const
        {
            Mesh.Quad(Pt(L,Z,D),Pt(R,Z,D),Pt(R,H,E),Pt(L,H,E),C,false,K);
        }
        void Plate(double X,double Z,double W,double H,double D,FColor C,int K=1) const
        {
            Strip(X-W*.5,X+W*.5,Z-H*.5,Z+H*.5,D,D,C,K);
        }
        void Disc(double X,double Z,double R,double D,FColor C,int K=1,int Count=16) const
        {
            auto Rim=[&](int I){
                const double T=I*UE_DOUBLE_TWO_PI/Count;
                return Pt(X+R*FMath::Cos(T),Z+R*FMath::Sin(T),D);
            };
            for(int I=1;I<Count-1;I+=2)
                Mesh.Quad(Rim(0),Rim(I),Rim(I+1),Rim(I+2),C,false,K);
        }
        void Pane(double X,double Z,double W,double H,double D,bool Closed,FColor Tint) const
        {
            const double A=W*.5,T=H*.5;
            auto Corner=[&](int I,int Level)
            {
                const int J=(I%12)/3;
                const double L=(J==0||J==3)?1.:-1.,S=(J<2)?1.:-1.;
                if(Level==0)return Pt(X+A*L,Z+T*S,D);
                const double Angle=(J*2+I%3)*UE_DOUBLE_PI*.25;
                const double Radius=Level==1?8.:Level==2?6.:4.5;
                const double Front=Level==1?D+.75:Level==2?D+.22:D-3.2;
                return Pt(X+(A-10.)*L+Radius*FMath::Cos(Angle),
                          Z+(T-10.)*S+Radius*FMath::Sin(Angle),Front);
            };
            for(int I=0;I<12;++I)
            {
                if(I%3==2)
                    Mesh.Quad(Corner(I,0),Corner(I+1,0),Corner(I+1,1),Corner(I,1),FColor(166,169,169),false,1);
                else
                    Mesh.Face(Corner(I,0),Corner(I+1,1),Corner(I,1),nullptr,FColor(166,169,169),0,1);
                for(int J=1;J<3;++J)
                    Mesh.Quad(Corner(I,J),Corner(I+1,J),Corner(I+1,J+1),Corner(I,J+1),
                              J==1?FColor(24,28,31):FColor(63,72,72),false,2);
            }
            if(Closed)
            {
                for(int I=1;I<11;I+=2)
                    Mesh.Quad(Corner(0,3),Corner(I,3),Corner(I+1,3),Corner(I+2,3),Tint,false,2);
                // Close the raised window frame against the flush door leaf.
                for(int I=0;I<12;I+=3)
                {
                    const FVector Start=Corner(I,0),Stop=Corner(I+3,0),Inset=V*(-4.3);
                    Mesh.Quad(Start,Stop,Stop+Inset,Start+Inset,FColor(114,119,121),false,1);
                }
            }
        }
    };

    // A complete shell with a rolled shoulder and shallow arched roof.
    Case({0,0,-7},{1492,250,17},Lead);
    Case({0,0,204},{1490,250,9},Steel);
    for(double S:{1.,-1.})
    {
        const FCarWall48 P{B,{S,0,0},{0,S,0}};
        const double Rim[][2]={{126.,201.},{126.,212.},{125.,219.},{121.,227.},
            {115.,233.},{103.,239.},{85.,243.},{57.,246.},{28.,248.},{0.,248.6}};
        for(int I=1;I<10;++I)
        {
            P.Strip(-746,746,Rim[I-1][1],Rim[I][1],Rim[I-1][0],Rim[I][0],I<4?Steel:Dull);
            for(double End:{-746.,746.})
            {
                const FVector A=P.Pt(End,Rim[I-1][1],Rim[I-1][0]);
                const FVector D=P.Pt(End,Rim[I][1],Rim[I][0]);
                B.Face(P.Pt(End,201,0),A,D,nullptr,Steel,0,1);
            }
        }
        P.Strip(-746,746,202.,204.,126.,128.,Clean);
        P.Strip(-746,746,204.,206.,128.,126.,Lead);
        for(double X:{-512.,0.,512.})
        {
            P.Plate(X,100,130,202,120,Seal,0);
            P.Plate(X,198,130,7,125,Lead);
            P.Plate(X,1,130,4,129,Clean);
            for(double L:{-1.,1.})
            {
                const double Leaf=X+L*31.;
                P.Plate(Leaf,98,59.,192.,122.,Clean);
                P.Plate(Leaf,49,54,84,122.3,Steel);
                P.Plate(Leaf,5,56,4,122.6,Dull);
                P.Pane(Leaf,137,48,84,126.1,true,Cab);
                P.Plate(Leaf,159,36,20,123.15,FColor(121,142,141),6);
                P.Plate(Leaf,164,36,2.8,123.4,FColor(206,207,184),6);
                P.Plate(Leaf,125,35,43,123.2,FColor(60,78,84),2);
                P.Plate(Leaf+L*11,136,2,69,123.6,FColor(141,155,150),2);
                P.Plate(Leaf,84,29,4,122.65,Seal,0);
                P.Plate(Leaf,84,21,.55,122.9,Ivory,0);
                P.Plate(X+L*63,99,4.,199.,126.,Dull);
                const double J=X+L*65.;
                B.Quad(P.Pt(J,1,120),P.Pt(J,195,120),P.Pt(J,195,126),P.Pt(J,1,126),Lead,false,1);
            }
            P.Plate(X,98,3,193,123,Void,0);
            P.Plate(X,194,124,2,126,Flash);
            for(int K=-2;K<=2;++K)
            {
                const double Vent=X+K*20.;
                P.Plate(Vent,197.6,17.,1.7,125.4,Seal,0);
                P.Plate(Vent,199.1,17.,.7,125.6,Clean);
            }
            P.Plate(X+70.,185.,6.,11.,126.6,Lead);
            P.Disc(X+70.,185,2.,127.,FColor(111,49,32),2,8);
        }
        // Four uninterrupted spans of corrugated stainless steel below the panes.
        for(double Sign:{-1.,1.})for(int Span=0;Span<2;++Span)
        {
            const double X=Sign*(Span?661.5:256.),W=Span?169.:382.;
            const double Left=X-W*.5,Right=X+W*.5;
            P.Plate(X,45,W,92,126,Steel);
            P.Plate(X,193,W,16,126,Steel);
            P.Plate(X,-5,W,11,126,Dull);
            P.Strip(Left,Right,-12.,-9.,124.,126.,Lead);
            for(int K=0;K<9;++K)
            {
                const double Z=7.+K*8.8;
                P.Strip(Left,Right,Z,Z+1.7,126.,128.4,Lead);
                P.Strip(Left,Right,Z+1.7,Z+4.8,128.4,128.4,K%3==1?Dull:Steel);
                P.Strip(Left,Right,Z+4.8,Z+6.3,128.4,126.,Clean);
            }
            P.Strip(Left,Right,85.,86.8,126,129,Dull);
            P.Strip(Left,Right,86.8,88.,129,126,Flash);
            // Windows are cut through the outer wall, with window reveals,
            // seat shells, dark aisle, light strips and vertical grab poles.
            double Edge=Left;
            for(int J=0;J<(Span?1:2);++J)
            {
                const double Mid=Span?Sign*682.:X+(J?82.:-82.),Width=Span?74.:150.;
                const double L=Mid-Width*.5,R=Mid+Width*.5;
                P.Strip(Edge,L,91,185,126,126,Steel);
                Edge=R;
                P.Pane(Mid,138,Width,94,126,false,Cab);
                if(!Span&&(Sign<0.||!J))P.Plate(Mid,162.,Width-7,3.,125.5,Dull);
                P.Strip(L,R,91,185,44.,44.,FColor(72,88,90),6);
                P.Strip(L,R,142,184,45.,45.,FColor(135,150,149),6);
                P.Strip(L,R,169,175,47.,47.,FColor(214,219,200),6);
                P.Strip(L,R,91,94,44.,124.,Lead);
                P.Strip(L,R,185,181,44.,124.,FColor(153,161,155),6);
                for(double U:{L,R})
                    B.Quad(P.Pt(U,91,44),P.Pt(U,185,44),P.Pt(U,185,123),P.Pt(U,91,123),Dull,false,1);
                if(!Span)
                {
                    for(int I=0;I<3;++I)
                    {
                        const double Q=L+25+I*50.;
                        const FColor Seat=(I==1)?FColor(157,83,38):FColor(193,130,55);
                        P.Strip(Q-24,Q+24,91.,111.,56.,53.,Seat,6);
                        P.Plate(Q,111.,41,2.,54.,FColor(208,154,94),6);
                    }
                    const double Pole=Mid+(J?32.:-32.);
                    P.Plate(Pole,138.,3.,91.,86.,Dull);
                    P.Plate(Pole+.7,138.,.9,91.,86.4,Flash,6);
                    P.Plate(Mid,156.,Width-8,1.3,103.,Lead);
                }
                else P.Plate(Mid,138,Width-8,83,118,Cab,2);
                if(!Span&&Sign>0.&&J)
                {
                    P.Plate(Mid,151,136,51,120,Lead);
                    P.Plate(Mid,151,132,47,120.65,Void,0);
                    P.Disc(Mid-44,151,16,121.,Red,6,24);
                    B.Text(TEXT("1"),P.Pt(Mid-44,151,121.4),P.U,Up,20,Ivory,16,6);
                    const FString Terminal=Dir>0?TEXT("242 St"):TEXT("South Ferry");
                    B.Text(Terminal,P.Pt(Mid+18,151,121.4),P.U,Up,10.5,Ivory,80,6);
                }
            }
            P.Strip(Edge,Right,91,185,126,126,Steel);
            if(Span)
            {
                const double Seam=Sign*733.;
                P.Plate(Seam,141.,1.1,116.,126.25,Lead);
                P.Plate(Seam+1.,141.,.7,116.,126.35,Clean);
                for(double Z:{37.,101.,165.})
                {
                    const double Mount=Sign*741.;
                    P.Plate(Mount,Z,8.,8.,128.5,Dull);
                    P.Disc(Mount,Z,1.45,129.,Seal,1,8);
                }
                const double Badge=Sign*611.;
                P.Plate(Badge,167,51,19,126.6,Lead);
                P.Plate(Badge,167,48,17,127.,Void,0);
                B.Text(FString::FromInt(2286+Car),P.Pt(Badge,167,127.5),P.U,Up,10.,Ivory,43.);
                if(Sign>0.)
                {
                    P.Plate(Badge,138.,41.,23.,126.4,Ivory,0);
                    for(int J=-3;J<=3;++J)P.Plate(Badge,138.+J*3.5,41.,1.8,126.7,Red,0);
                    P.Plate(Badge-11.5,143.3,18.,12.4,127.,FColor(39,57,92),0);
                    for(int J=-1;J<=1;++J)
                        for(int K=0;K<5;++K)P.Plate(Badge-18.+K*3.3,143.3+J*3.3,1.2,1.2,127.3,Ivory,0);
                }
                else
                {
                    P.Disc(Badge,135,17,126.6,FColor(40,79,138),2,24);
                    B.Text(TEXT("NYC"),P.Pt(Badge,135,127.),P.U,Up,8.,Ivory,28.);
                }
            }
        }
    }

    // Traction cabinets and two trucks. Rail heads are 110 cm below platform.
    Case({0,0,-23},{1468,180,23},Seal);
    for(int I=-2;I<=2;++I)
    {
        const double X=I*132.;
        Case({X,0,-50},{124,187,51},I%2?Lead:Seal);
        for(double S:{-1.,1.})for(int J=0;J<4;++J)
        {
            const FCarWall48 Wall{B,{S,0,0},{0,S,0}};
            Wall.Plate(X,-39-J*7.,94.,3.,94.,Void);
        }
    }
    for(double X:{-528.,528.})
    {
        Case({X,0,-44},{235,145,37},Void);
        for(double Y:{-1.,1.})
        {
            const FCarWall48 Truck{B,{Y,0,0},{0,Y,0}};
            Case({X,Y*93,-56},{235,17,23},Seal);
            Case({X,Y*100,-68},{90,12,20},Lead);
            for(double U:{X-91.,X+91.})
            {
                B.Rod({U,Y*65,-72},{U,Y*82,-72},38.,Seal,false,1,16);
                Truck.Disc(U,-72,31,83.,Lead);
                Truck.Disc(U,-72,23,83.4,Seal);
                Case({U,Y*96,-68},{33,19,32},Lead);
                Truck.Disc(U,-69,11,106.,Seal,1,12);
            }
        }
    }

    // Center end door, black rubber surround, lower twin lamps and folded gates.
    for(double S:{-1.,1.})
    {
        const FCarWall48 End{B,{0,-S,0},{S,0,0}};
        const bool Head=S>0&&Car==0,Tail=S<0&&Car==9;
        Case({S*744.,0,98},{5.,251.,208.},Steel);
        Case({S*747.,0,-12},{11.,250.,12.},Lead);
        Case({S*751.,0,-44},{37.,48.,23.},Seal);
        End.Plate(0,99,79,201,747.,Lead);
        End.Plate(0,99,73,195,747.5,Clean);
        End.Pane(0,138,60,89,751.,true,Cab);
        End.Plate(30,85,3,23,749.,Seal);
        for(double L:{-1.,1.})
        {
            const double X=L*81.;
            End.Pane(X,140,69,87,750.,true,Cab);
            End.Plate(X,157.,54.,12.,747.1,FColor(68,85,92),2);
            End.Plate(X,170.,52.,1.2,747.4,FColor(128,141,142),2);
            End.Plate(X,70.,52.,31.,748.,Lead);
            for(double J:{-1.,1.})
            {
                End.Disc(X+J*12.,70.,11.6,748.6,Void);
                End.Disc(X+J*12.,70.,8.6,749.1,Head?Ivory:Cab,Head?3:2);
            }
            End.Disc(L*111.,204.,9.3,747.5,Seal);
            End.Disc(L*111.,204.,6.8,748.1,Tail?Red:FColor(85,31,32),Tail?3:2);
            for(double U:{42.,119.})
                Strut(End.Pt(U*L,3,758),End.Pt(U*L,93,758),1.9,Lead);
            for(int J=0;J<2;++J)
            {
                const double Z=J*40.+5.;
                Strut(End.Pt(42*L,Z,757),End.Pt(119*L,Z+37.,757),1.5,Dull);
                Strut(End.Pt(119*L,Z,760),End.Pt(42*L,Z+37.,760),1.5,Clean);
            }
        }
        if(Head||Tail)
        {
            End.Plate(79.,143.,57.,61.,750.7,Void,0);
            End.Disc(79.,143.,25.,751.3,Red,6,32);
            B.Text(TEXT("1"),End.Pt(79.,143.,752.),End.U,Up,32.,Ivory,28.,6);
            Strut(End.Pt(-107.,103.,751.),End.Pt(-69.,152.,751.),1.,Seal);
            Strut(End.Pt(-86.,130.,752.),End.Pt(-62.,171.,752.),1.45,Seal);
        }
    }
}
