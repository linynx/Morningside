// Included inside Station48. R62/R62A Conductor Induction 5A (NYCT), p.1
// and photographs of cars 2286 and 2305. Proportions adapted to the tunnel.
// X points toward the head car. The platform is on the local +Y side.
#include "Leaf49.inl"

inline void BuildCar48(FBuilder& B,int Car,int Dir)
{
    const FColor Steel(174,177,175),Clean(203,206,204),Flash(234,233,222);
    const FColor Dull(123,132,135),Lead(74,81,85),Seal(31,35,36),Void(15,18,20);
    const FColor Red(202,32,42),Ivory(246,243,229),Cab(43,56,64);
    const FVector Up(0,0,1);
    auto Case=[&](FVector Pos,FVector Size,FColor C){B.Box(Pos,Size,C,false,1);};
    auto Strut=[&](FVector A,FVector D,double R,FColor C){B.Rod(A,D,R,C,false,1,6);};

    // A complete shell with a rolled shoulder and shallow arched roof.
    Case({0,0,-7},{1492,250,17},Lead);
    // 218.5 cm from top of floor to underside, with the original arched roof.
    Case({0,0,223},{1490,230,6},Steel);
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
        for(int I=0;I<3;++I)
        {
            const double X=(I-1)*512.;
            P.Jamb(X);
            if(S<0.)
                for(int J=0;J<2;++J)P.Leaf(X,J?1.:-1.,1+2*I+J);
        }
        // Four uninterrupted spans of corrugated stainless steel below the panes.
        for(double Sign:{-1.,1.})for(int Span=0;Span<2;++Span)
        {
            const double X=Sign*(Span?661.5:256.),W=Span?169.:382.;
            const double Left=X-W*.5,Right=X+W*.5;
            P.Plate(X,45,W,92,126,Steel);
            P.Strip(Right,Left,1.5,91.,114.,114.,Steel);
            P.Strip(Right,Left,185.,220.,114.,114.,Steel);
            P.Plate(X,193,W,16,126,Steel);
            P.Plate(X,-5,W,8,126,Dull);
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
            // The 62 cm leaves slide between the inboard lining and outer
            // corrugation. Keep this entire pocket clear of window reveals.
            double Edge=Left;
            for(int J=0;J<(Span?1:2);++J)
            {
                const double Mid=Span?Sign*686.:X+(J?66.:-66.),Width=Span?72.:126.;
                const double L=Mid-Width*.5,R=Mid+Width*.5;
                P.Strip(Edge,L,91,185,126,126,Steel);
                P.Strip(L,Edge,91,185,114,114,Steel);
                Edge=R;
                P.Window(Mid,138,Width,94,126.,114.);
                if(!Span&&(Sign<0.||!J))
                    Case(P.Pt(Mid,162.,120.),{Width-10.,10.7,3.},Dull);
                if(!Span&&Sign>0.&&J)
                {
                    // A physical rollsign housing behind the glass. Its
                    // opposite face and interior signage belong to Cabin49.
                    Case(P.Pt(Mid,154.,116.72),{112.,3.4,41.},Lead);
                    P.Plate(Mid,154,108,38,118.57,Void,0);
                    P.Disc(Mid-37,154,14.5,118.87,Red,6,24);
                    B.Text(TEXT("1"),P.Pt(Mid-37,154,119.21),P.U,Up,18,Ivory,15,6);
                    const FString Terminal=Dir>0?TEXT("242 St"):TEXT("South Ferry");
                    B.Text(Terminal,P.Pt(Mid+15.,154,119.21),P.U,Up,9.8,Ivory,68.,6);
                }
            }
            P.Strip(Edge,Right,91,185,126,126,Steel);
            P.Strip(Right,Edge,91,185,114,114,Steel);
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
        // Outward end walls follow the original silhouette. The center
        // passage remains closed but now has an actual end-door window.
        End.Skins(-39.5,39.5,-5.,201.,60.,89.,138.,747.5,741.5,Clean);
        for(double D:{-1.,1.})
        {
            End.Plate(D*38.,99.,2.85,201.,747.72,Lead);
            End.Plate(D*38.,99.,2.85,201.,741.21,Lead);
        }
        End.Plate(0,198.5,75.,2.,747.9,Lead);
        End.Plate(0,2.,75.,2.,747.9,Lead);
        End.Strip(-39.5,39.5,201.,201.,746.,747.5,Steel);
        Case({S*747.,0,-12},{11.,250.,12.},Lead);
        Case({S*751.,0,-44},{37.,48.,23.},Seal);
        End.Plate(30,85,3,23,749.,Seal);
        for(double L:{-1.,1.})
        {
            const double X=L*81.;
            End.Skins(X-41.5,X+41.5,-5.,201.,69.,87.,140.,746.5,741.5,Steel);
            End.Strip(L*122.5,L*126.,-5.,201.,746.5,746.5,Steel);
            End.Strip(L*39.5,L*126.,201.,201.,746.,746.5,Steel);
            B.Quad(End.Pt(L*126.,-5.,746.5),End.Pt(L*126.,201.,746.5),
                   End.Pt(L*126.,201.,746.),End.Pt(L*126.,-5.,746.),Steel,false,1);
            B.Quad(End.Pt(L*39.5,0.,746.5),End.Pt(L*39.5,201.,746.5),
                   End.Pt(L*39.5,201.,747.5),End.Pt(L*39.5,0.,747.5),Lead,false,1);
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
            // Recess the end route disc inside the cab behind the glass.
            Case(End.Pt(79.,143.,738.),{6.,57.,61.},Void);
            End.Disc(79.,143.,25.,741.6,Red,6,32);
            B.Text(TEXT("1"),End.Pt(79.,143.,742.2),End.U,Up,32.,Ivory,28.,6);
            Strut(End.Pt(-107.,103.,751.),End.Pt(-69.,152.,751.),1.,Seal);
            Strut(End.Pt(-86.,130.,752.),End.Pt(-62.,171.,752.),1.45,Seal);
        }
    }
}
