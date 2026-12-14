// Included inside Station48. Local X runs uptown, positive Y faces Columbia.
// NYC LPC LP-1096, p.10; HAER NY,31-NEYO,86-26/28; Wikimedia Commons
// "116th Street Columbia University IRT" 003-007. Reconstructed details,
// not measured plans. The stair landings and wall break match the level above.
namespace Lower116
{
constexpr double South=-7800., North=8000., Extension=-2668.;
constexpr double RiseSouth=1400., RiseNorth=4200., MouthA=-5330., MouthB=-5070.;
constexpr double Lip=506., Rear=1025., Post=585., Span=457.2;
constexpr double High=381., Low=253., Beam=152.4;
const FColor Grout(99,103,97), White(234,235,230), Blue(52,107,160), Sage(93,119,122);
const FColor Fern(65,83,87), Navy(29,44,79), Ochre(161,119,52), Brass(212,175,96);
const FColor Iron(47,51,52), Tar(24,28,31), Zinc(125,133,136), Carbon(18,21,25);
const FColor Milk(238,242,240), Lamp(223,238,255), Ember(213,44,40);

// Local X is the reader's right, H is relief measured out of the wall.
struct FPanel
{
    FBuilder& B;
    double Side;
    double N;

    FVector At(double X,double Z,double H) const {return FVector(N-Side*X,Side*(Rear-H),Z);}
    void Face(double X,double Z,double W,double T,double H,FColor C,int Finish=2) const
    {
        B.Quad(At(X-W*.5,Z-T*.5,H),At(X+W*.5,Z-T*.5,H),At(X+W*.5,Z+T*.5,H),At(X-W*.5,Z+T*.5,H),C,false,Finish);
    }
    void Stroke(double X,double Z,double U,double V,double T,double H,FColor C) const
    {
        const double DX=U-X,DZ=V-Z,K=.5*T/FMath::Sqrt(DX*DX+DZ*DZ);
        B.Quad(At(X-K*DZ,Z+K*DX,H),At(X+K*DZ,Z-K*DX,H),
               At(U+K*DZ,V-K*DX,H),At(U-K*DZ,V+K*DX,H),C,false,2);
    }
    void Disc(double X,double Z,double Radius,double H,FColor C,int Sides=12) const
    {
        // A fan made of quads avoids tube end caps and hidden backfaces.
        auto Pt=[&](int I){const double A=I*6.28318530718/Sides;return At(X+Radius*FMath::Cos(A),Z+Radius*FMath::Sin(A),H);};
        for(int I=1;I+2<Sides;I+=2)B.Quad(Pt(0),Pt(I),Pt(I+1),Pt(I+2),C,false,2);
    }

    void Tablet() const
    {
        B.Box(At(0,263.,1.8),FVector(206,3.6,91.44),Sage,false,2);
        Face(0,263,202,87,3.85,Blue);
        Face(0,263,192,81,4.0,Fern);
        Face(0,264,184,68,4.3,Brass);
        Face(0,264,182,66,4.6,Navy);
        const FVector Right(-Side,0,0),Up(0,0,1);
        const FColor Ivory(250,242,204);
        B.Text(TEXT("COLUMBIA"),At(0,277.5,5.4),Right,Up,22.2,Ivory,151.,2);
        B.Text(TEXT("UNIVERSITY"),At(0,250.5,5.4),Right,Up,22.2,Ivory,169.,2);
        // Alternating gold blocks and the small scrolls on the top course.
        for(int I=-4;I<=4;++I)
        {
            Face(I*19.7,227.,16.,5.,4.5,I%2?Brass:Ochre);
            Stroke(I*19.7-8,299,I*19.7,302.5,1.8,4.5,Brass);
            Stroke(I*19.7,302.5,I*19.7+8,299,1.8,4.5,Brass);
        }
        for(double D:{-1.,1.})
        {
            Face(D*114,291,24,35,2.,Blue);
            Face(D*114,293,21,23,2.5,Fern);
            Disc(D*114,293,6.,3.1,Brass,8);
            for(int I=0;I<5;++I)Face(D*94,236+I*14,2.4,6.,5.,Brass);
        }
    }

    void Plaque(bool bSeal) const
    {
        B.Box(At(0,315,2.65),FVector(83,5.3,109.),Fern,false,2);
        Face(0,315,79,106,5.65,Sage);
        Face(0,332,55,73,6.,Navy);
        for(double D:{-1.,1.})
        {
            Face(D*34,331,10,64,6.,Fern);
            for(int I=0;I<4;++I)
            {
                Face(D*34,308+I*15,8,11,6.25,Sage);
                Face(D*34,308+I*15,4,4,6.45,Navy);
            }
            Face(D*46,332,9,38,3.3,Fern);
            Face(D*46,332,5,31,3.65,Navy);
            Disc(D*62,335,4.3,4.3,Brass,8);
            Disc(D*21,276,10,6.,Fern,8);
            Disc(D*29,280,6.5,6.2,Brass,8);
            Disc(D*28,279,3.,6.4,Ochre,8);
        }
        Face(0,274,18.,21.,6.15,Brass);
        Face(0,274,15.,18.,6.4,Sage);
        Disc(0,332,26.5,6.6,Ochre,20);
        for(int I=0;I<16;++I)
        {
            const double A=I*.3926990817,U=FMath::Cos(A),V=FMath::Sin(A);
            Stroke(U*21.-V*4.,332+V*21.+U*4.,U*27.+V*2.,332+V*27.-U*2.,3.8,6.85,I%2?Brass:FColor(234,201,129));
        }
        Disc(0,332,20.,7.1,Navy,20);
        if(!bSeal)
            B.Text(TEXT("116"),At(0,332,7.4),FVector(-Side,0,0),FVector(0,0,1),16.,Brass,32.,2);
        else
        {
            // A low relief silhouette of the seated figure, book and children.
            Disc(0,342,3.7,7.5,Brass,8);
            Face(0,335,8,8,7.5,Brass);
            B.Quad(At(-8,321,7.5),At(8,321,7.5),At(4,332,7.5),At(-4,332,7.5),Brass,false,2);
            Stroke(-3,337,-12,337,2,7.55,Brass);
            Face(-13,338.5,5,4,7.6,Brass);
            Stroke(3,337,10,332,2.5,7.6,Brass);
            for(int I=0;I<3;++I)
            {
                const double X=I==0?-10.:I==1?9.5:13.5;
                Disc(X,330.,1.9,7.7,Brass,6);
                Stroke(X,328,X,322,2.4,7.65,Brass);
            }
        }
    }
};


inline void Walls(FBuilder& B,double Side)
{
    auto Section=[&](double A,double D,double Top,bool Original)
    {
        const double M=(A+D)*.5,W=D-A;
        const FPanel P{B,Side,M};
        B.Box(P.At(0,Top*.5,-10),FVector(W,20,Top),White,true,7);
        B.Box(P.At(0,38.1,.35),FVector(W,.7,76.2),FColor(188,146,87),false,7);
        P.Face(0,4,W,8,.85,FColor(135,103,67));
        P.Face(0,77,W,2,.85,FColor(145,118,81));
        P.Face(0,87.63,W,7.62,1.,Blue);
        if(!Original)
        {
            P.Face(0,Top-24,W,7.62,1.,Blue);
            P.Face(0,Top-11,W,8,1.,FColor(145,170,179));
            for(double X=A+Span*.5;X<D-74.;X+=Span)
            {
                const FPanel Tag{B,Side,X};
                Tag.Face(0,175.,105.,32.,1.,White);
                B.Text(TEXT("116 ST"),Tag.At(0,175,1.4),FVector(-Side,0,0),FVector(0,0,1),16.,Tar,91.,2);
            }
            return;
        }
        P.Face(0,308.61,W,7.62,.8,Blue);
        B.Box(P.At(0,337,1.4),FVector(W,3.1,34),Sage,false,2);
        B.Box(P.At(0,362,2.2),FVector(W,4.4,18),Fern,false,2);
        B.Box(P.At(0,371.5,3.5),FVector(W,7,4),Sage,false,2);
        P.Face(0,354,W,2.6,4.7,Grout);
        P.Face(0,359,W,1.8,4.8,Sage);
        P.Face(0,365,W,1.8,4.8,Sage);
        for(double X=A+15.;X<D-15.;X+=30.48)
        {
            const FPanel Tile{B,Side,X};
            Tile.Face(0,362.,13.,10.,5.,Sage);
            Tile.Face(0,362.,8.,5.,5.2,Fern);
            Tile.Face(0,336.,.65,32.,3.1,Fern);
        }
    };
    if(Side>0)
    {
        Section(South,MouthA,Low,false);
        Section(MouthB,Extension,Low,false);
        B.Box(FVector((MouthA+MouthB)*.5,Rear+9,Low-5),FVector(MouthB-MouthA,18,10),White,true,7);
    }
    else Section(South,Extension,Low,false);
    Section(Extension,North,410.,true);
    const double First=(North+Extension-23.*Span)*.5;
    for(int I=0;I<=23;++I)
    {
        const double N=First+I*Span;
        const FPanel P{B,Side,N};
        P.Face(0,191.,12.,214.,1.2,White);
        for(double D:{-1.,1.})
        {
            P.Face(D*7.62,174.,7.62,180.,1.45,Blue);
            P.Face(D*37.,263.,67.,7.62,1.49,Blue);
            P.Face(D*68.,276.,7.62,30.48,1.6,Blue);
            P.Face(D*60.5,289.,23.,7.62,1.65,Blue);
            P.Face(D*52.8,300.,7.62,23.,1.7,Blue);
        }
        P.Plaque((I%2)!=0);
        if(I%2==0 && I<23)FPanel{B,Side,N+.5*Span}.Tablet();
    }
}

inline void Deck(FBuilder& B,double Side)
{
    constexpr double M=(North+South)*.5,L=North-South,Width=Rear-Lip,Edge=61.;
    auto Floor=[&](double N,double E,double Z,double A,double D,FColor C,int Finish=4)
    {
        const double E0=Side*E+D*.5,E1=Side*E-D*.5;
        B.Quad(FVector(N-A*.5,E0,Z),FVector(N+A*.5,E0,Z),
               FVector(N+A*.5,E1,Z),FVector(N-A*.5,E1,Z),C,false,Finish);
    };
    B.Box(FVector(M,Side*(Rear+Lip)*.5,-4.),FVector(L,Width,8.),FColor(171,169,158),true,4);
    B.Box(FVector(M,Side*(Rear+Lip+24)*.5,-75),FVector(L,Width-24.,133.9),Tar,false,5);
    B.Box(FVector(M,Side*(Lip+6),-6.7),FVector(L,12.,11.),FColor(78,68,54),false,1);
    B.Box(FVector(M,Side*(Lip+1),-1.),FVector(L,2.,1.95),Zinc,false,1);
    // The collision wall is kept inside the first 16 cm of the warning strip.
    B.Block(FVector(M,Side*(Lip+8),194.),FVector(L,16.,392.));
    Floor(M,Lip+Edge*.5,.34,L,Edge,FColor(240,182,45),8);
    constexpr double Step=(Width-Edge)/15.;
    for(int Row=0;Row<=14;++Row)
        Floor(M,Lip+Edge+Row*Step,.27,L,.44,Grout,0);
    for(int I=0;I<518;++I)
    {
        const double N=South+I*30.48;
        if(I>0)Floor(N,(Rear+Lip+Edge)*.5,.29,.48,Width-Edge,Grout,0);
        if(I%2==1)Floor(N,Lip+Edge*.5,.47,.72,Edge,FColor(134,97,35),0);
        // Vary a few complete flagstones. Avoid transparent overlays on the tile joints.
        for(int J=0;J<3;++J)
        {
            const int K=(I*179+J*71+I*I*7)%113;
            const double E=Lip+Edge+(K%5+J*5+.5)*Step;
            Floor(N+15.24,E,.15,29.98,Step-.5,K%3?FColor(160,158,149):FColor(185,182,168));
        }
    }
    Floor(M,Rear-2.,.3,L,4.,FColor(122,117,106),0);
    for(double N:{South,North})
    {
        B.Box(FVector(N,Side*(Rear+Lip)*.5,191.),FVector(20,Width,398),FColor(149,153,149),true,7);
        B.Box(FVector(N,Side*(Rear+Lip)*.5,34.),FVector(23,Width,68),FColor(151,116,76),false,7);
        B.Box(FVector(N,Side*(Rear+Lip)*.5,85.),FVector(23,Width,7.6),Blue,false,2);
    }
}

// Three tracks. The outer two are the local running tracks. Keep clear to
// either end for rolling stock, including when most cars are still in tunnel.
inline void Trackway(FBuilder& B)
{
    constexpr double End=25000., L=End*2., Rail=-110., Mid=(North+South)*.5;
    B.Box(FVector(0,0,-158.),FVector(L,Lip*2,33.),FColor(46,44,43),false,5);
    for(double S:{-1.,1.})
    {
        const double A=S>0?North:South,M=(A+S*End)*.5,W=End-FMath::Abs(A);
        B.Box(FVector(M,0,304),FVector(W,Lip*2.,24),Tar,false,5);
        for(double D:{-1.,1.})
            B.Box(FVector(M,D*(Lip+10),76.),FVector(W,20.,438.),Tar,false,5);
        B.Box(FVector(S*End,0,76.),FVector(12.,Lip*2+40.,438.),FColor(4,5,6),true);
    }
    for(double Y:{-365.,0.,365.})
    {
        B.Box(FVector(0,Y,-141.),FVector(L,28,5),Carbon,false,1);
        for(double D:{-1.,1.})
        {
            const double R=Y+D*75.15;
            B.Box(FVector(0,R,Rail-15.),FVector(L,14,3.),Iron,false,1);
            B.Box(FVector(0,R,Rail-8.),FVector(L,2.8,12.),FColor(83,64,52),false,1);
            B.Box(FVector(0,R,Rail-2.),FVector(L,6.8,4.),FColor(149,150,144),false,1);
        }
        for(int I=-151;I<=151;++I)
            B.Box(FVector(Mid+I*60.96,Y,Rail-24.),FVector(20.5,245.,15.),
                  I%3?FColor(62,55,48):FColor(74,65,55),false,5);
    }
    const double A=South-1100.,D=North+1100.,U=D-A;
    for(double S:{-1.,1.})
    {
        const double Y=182.5*S;
        B.Box(FVector(Mid,Y,264.),FVector(U,30.,34.),Iron,false,1);
        B.Box(FVector(Mid,Y,246.),FVector(U,43.,4.),Tar,false,1);
        B.Box(FVector(Mid,Y,-122.),FVector(U,39.,40.),Iron,false,5);
        for(double Z:{202.,213.,221.,232.})
            B.Box(FVector(Mid,Y-15.*S,Z),FVector(U,7.,6.),Carbon,false,1);
        for(int I=-59;I<=59;++I)
        {
            const double N=Mid+I*Beam;
            // Riveted girders between the tracks. All three plates are open webs.
            for(double Offset:{-12.,12.})
            {
                const double E=Y+Offset;
                B.Quad(FVector(N-13.,E,-103.),FVector(N+13.,E,-103.),
                       FVector(N+13.,E,246.),FVector(N-13.,E,246.),Iron,false,1);
            }
            B.Quad(FVector(N,Y-12.,-103.),FVector(N,Y+12.,-103.),
                   FVector(N,Y+12.,246.),FVector(N,Y-12.,246.),Tar,false,1);
            B.Box(FVector(N,Y,230.),FVector(33.,29.,13.),Iron,false,1);
            B.Box(FVector(N,Y,-88.),FVector(32.,28.,30.),Tar,false,1);
        }
    }
}


// Shallow transverse arches between the original beams. The southern
// extension has the much lower flat soffit visible past the last tiled bay.
inline void Ceiling(FBuilder& B)
{
    const FColor Plaster(183,179,160),Mould(199,193,174);
    auto Part=[&](double A,double D,bool Historic)
    {
        const double M=(A+D)*.5,L=D-A,T=Historic?High:Low;
        const double Half=Historic?Post:Lip;
        B.Box(FVector(M,0,307.),FVector(L,Half*2,22.),FColor(70,68,62),false,5);
        for(double S:{-1.,1.})
        {
            const double Inner=S*Half,Outer=S*Rear,E=(Inner+Outer)*.5,W=Rear-Half;
            B.Box(FVector(M,E,T+11.),FVector(L,W,22),Plaster,false,5);
            B.Box(FVector(M,Inner+(Historic?0.:S*8.),(T+295.)*.5),FVector(L,14,FMath::Abs(295.-T)+8.),Iron,false,1);
            for(double Y:{494.,481.,465.})
                B.Box(FVector(M,S*Y,286.),FVector(L,7.,6.),Tar,false,1);
            if(!Historic)
            {
                for(double N=A+Beam*.5;N<D-10.;N+=Beam)
                    B.Box(FVector(N,E,T-3.),FVector(11,W,6),Grout,false,5);
                continue;
            }
            for(double N=A;N<D;N+=Beam)
            {
                const double Run=FMath::Min(D-N,Beam);
                auto Pt=[&](int J,double Y)
                {
                    const double R=(J-3.)/3.;
                    return FVector(N+Run*J/6.,Y,T-.9-10.*R*R);
                };
                for(int I=0;I<6;++I)
                    B.Quad(Pt(I,-.5*W+E),Pt(I+1,-.5*W+E),Pt(I+1,.5*W+E),Pt(I,.5*W+E),Plaster,false,5);
                B.Box(FVector(N,E,T-10.),FVector(14.,W,5.),Mould,false,5);
                if(Run>30.)
                    for(double X:{-5.,5.})
                        B.Box(FVector(N+X,E,T-12.5),FVector(1.6,W,1.8),Plaster,false,5);
            }
        }
    };
    Part(South,Extension,false);
    Part(Extension,RiseSouth,true);
    Part(RiseNorth,North,true);
    // Seal the ceiling height changes against the mezzanine deck.
    for(double N:{RiseNorth,RiseSouth})
        B.Box(FVector(N,0,361.),FVector(7,Lip*2.,130.),Tar,false,5);
    for(double S:{-1.,1.})
    {
        const double E=(Rear+Lip)*.5*S;
        B.Box(FVector(Extension,E,318.),FVector(14.,Rear-Lip,131.),Plaster,false,5);
        for(double N:{RiseNorth,RiseSouth})
        {
            B.Box(FVector(N,E,390.),FVector(12.,Rear-Lip,42.),Mould,false,5);
            B.Box(FVector(N,(Post+Lip)*.5*S,330.),FVector(12.,Post-Lip,79.),Iron,false,1);
        }
        // The pair of rails on the platform side continues below fare control.
        B.Box(FVector((RiseSouth+RiseNorth)*.5,Post*S,284.),FVector(RiseNorth-RiseSouth,34.,21.),Iron,false,1);
    }
    for(double N=South+Beam*.5;N<North;N+=Beam)
        if(N<RiseSouth||N>RiseNorth)
            B.Box(FVector(N,0,289.),FVector(14.,Lip*2.,14.),FColor(67,66,61),false,1);
}

inline void Columns(FBuilder& B,double Side)
{
    const double E=Post*Side;
    const FVector Up(0,0,1);
    auto Upright=[&](double N,bool Old)
    {
        const double Top=Old?280.:Low;
        if(Old)
        {
            // The older supports are boxed in by a white tiled sleeve,
            // turquoise collar, low metal shoe and black inset numerals.
            B.Box(FVector(N,E,Top*.5),FVector(33.,33.,Top),White,true,7);
            B.Box(FVector(N,E,7.),FVector(36.,36.,14.),Grout,false,1);
            B.Box(FVector(N,E,1.3),FVector(41.,41.,2.6),Zinc,false,1);
            B.Box(FVector(N,E,Top-20.),FVector(34.,34.,7.62),FColor(121,172,192),false,7);
            B.Box(FVector(N,E,Top-6.),FVector(36.,36.,6.),Zinc,false,1);
            B.Box(FVector(N,E,Top),FVector(46.,46.,8.),Iron,false,1);
        }
        else
        {
            B.Box(FVector(N,E,Top*.5),FVector(28.,4.,Top),Iron,false,1);
            B.Block(FVector(N,E,Top*.5),FVector(29.,27.,Top));
            for(double D:{-1.,1.})
                B.Box(FVector(N,E+D*12.,Top*.5),FVector(30.,3.,Top),FColor(56,69,81),false,1);
            B.Box(FVector(N,E,5.),FVector(36.,30.,10.),Iron,false,1);
            B.Box(FVector(N,E,Top-8.),FVector(38.,31.,16.),Iron,false,1);
        }
        for(double D:{-1.,1.})
        {
            const double X=N+D*(Old?16.8:15.);
            B.Box(FVector(X,E,165.),FVector(1.1,31.,19.),Old?White:FColor(196,192,172),false,2);
            B.Text(TEXT("116"),FVector(X+D*.84,E,165.),FVector(0,-D,0),Up,13.,Carbon,28.,2);
            if(Old&&FMath::Fmod(FMath::Abs(N),3.*Span)<Span)
            {
                const FVector P(X+D*.87,E,132.),Right(0,-D,0),Front(D,0,0);
                B.Box(P,{1.2,25.,32.},Carbon,false,2);
                B.Box(P+Front*.72,{.3,22.,23.},Milk,false,2);
                const FVector M=P+Front*1.;
                B.Quad(M-Right*9.-Up*7.,M+Right*9.-Up*7.,M+Right*.23+Up*9.,M-Right*.23+Up*9.,FColor(244,193,21));
                B.Text(TEXT("!"),M+Front*.2-Up*1.,Right,Up,9.,Carbon);
                B.Text(TEXT("Stay back"),M+Up*13.5,Right,Up,2.7,Milk,22.);
            }
        }
        B.Box(FVector(N,E-Side*(Old?16.8:14.),165.),FVector(31.,1.1,19.),White,false,2);
        B.Text(TEXT("116"),FVector(N,E-Side*(Old?17.7:14.9),165.),FVector(-Side,0,0),Up,13.,Carbon,28.,2);
    };
    for(double N=(North+Extension-23.*Span)*.5;N<North-40.;N+=Span)Upright(N,true);
    for(double N=Extension-Span*.5;N>South+40.;N-=Span)Upright(N,false);
}

inline void Lights(FBuilder& B,double Side)
{
    const FColor Case(157,162,154);
    auto Fixtures=[&](double A,double D,double Y,double Z,double Top)
    {
        const double M=(A+D)*.5,L=D-A,E=Y*Side;
        B.Box(FVector(M,E,Z+5.),FVector(L,16.,10.),Case,false,1);
        B.Box(FVector(M,E,Z+.25),FVector(L,14.,.9),Iron,false,1);
        for(int I=0;;++I)
        {
            const double Start=A+I*Beam;
            if(Start>D-8.)break;
            const double Run=FMath::Min(Beam,D-Start);
            for(double R:{-3.4,3.4})
                B.Box(FVector(Start+Run*.5,E+R,Z-.7),FVector(Run-6.,4.3,1.7),
                      I%7?Lamp:FColor(250,241,211),false,3);
            if(I%2==0)
                B.Box(FVector(Start+2.,E,(Top+Z+9.)*.5),FVector(1.5,1.5,Top-Z-9.),Tar,false,1);
        }
    };
    Fixtures(South,Extension,Post,229.,Low);
    Fixtures(South,Extension,864.,229.,Low);
    Fixtures(Extension,RiseSouth,Post,273.,High-11.);
    Fixtures(RiseSouth,RiseNorth,Post,273.,410.);
    Fixtures(RiseNorth,North,Post,273.,High-11.);
    Fixtures(Extension,RiseSouth,864.,282.,High-11.);
    Fixtures(RiseNorth,North,864.,282.,High-11.);
}

inline void Signs(FBuilder& B,double Side)
{
    const FVector Up(0,0,1);
    const bool Uptown=Side>0.;
    // Two-sided black enamel wayfinding over the platform edge.
    for(double N:{-6210.,-1040.,790.,5020.,6850.})
    {
        const bool Short=N<Extension;
        const double Z=Short?221.:248.,E=Side*531.;
        const double Top=Short?Low:296.;
        B.Box(FVector(N,E,Z),FVector(253.,4.5,35.),Carbon,false,2);
        B.Box(FVector(N,E,Z+15.),FVector(253.,5.,.8),Milk,false,2);
        for(double D:{-1.,1.})
        {
            B.Box(FVector(N+96.*D,E,(Top+Z)*.5),FVector(2.,2.,Top-Z),Iron,false,1);
            const FVector Right(D,0,0),C(N,E+D*2.6,Z);
            auto Text=[&](const TCHAR* Label,double X,double H,double MaxW)
            {
                B.Text(Label,C+Right*X+Up*H,Right,Up,9.5,Milk,MaxW,6);
            };
            Text(Uptown?TEXT("Uptown &"):TEXT("Downtown"),-80.,5.4,80.);
            Text(Uptown?TEXT("The Bronx"):TEXT("Manhattan"),-80.,-6.8,80.);
            const FVector Logo=C-Right*21.;
            B.Rod(Logo,Logo+FVector(0,D*.6,0),13.,Ember,false,2,24);
            B.Text(TEXT("1"),Logo+FVector(0,D,0),Right,Up,16.,Milk,11.,6);
            Text(Uptown?TEXT("To Van Cortlandt"):TEXT("To South Ferry"),60.,5.4,117.);
            Text(Uptown?TEXT("Park-242 St"):TEXT("all times"),60.,-6.8,117.);
        }
    }
    // Face the arrivals from either end. The arrow points straight ahead.
    for(double D:{-1.,1.})
    {
        const double N=2800.+D*1390.;
        const double E=Side*835.;
        const FVector Right(0,-D,0),C(N+D*2.6,E,244.);
        B.Box(FVector(N,E,244.),FVector(4.5,194.,34.),Carbon,false,2);
        for(double R:{-1.,1.})
            B.Box(FVector(N,E+R*68.,327.),FVector(2.,2.,166.),Iron,false,1);
        B.Box(FVector(N,E,258.),FVector(5.,194.,.9),Milk,false,2);
        B.Text(TEXT("Exit"),C-Right*40.,Right,Up,16.,FColor(245,67,52),46.,6);
        B.Text(TEXT("116 St"),C+Right*40.+Up*5.,Right,Up,9.,Milk,99.,6);
        B.Text(TEXT("Broadway"),C+Right*40.-Up*7.,Right,Up,9.,Milk,99.,6);
        const FVector RearFace(N-D*2.6,E,244.);
        const FVector Marker=RearFace+Right*76.;
        B.Rod(Marker,Marker-FVector(D*.8,0,0),12.3,Ember,false,2,24);
        B.Text(TEXT("1"),Marker-FVector(D,0,0),-Right,Up,14.,Milk,12.,6);
        B.Text(Uptown?TEXT("Uptown & The Bronx"):TEXT("Downtown"),RearFace-Right*12.,-Right,Up,11.5,Milk,143.,6);
        const FVector Base=C-Right*79.;
        B.Box(Base-Up*2.,FVector(.4,2.8,15.),Milk,false,6);
        for(double S:{-1.,1.})
            B.Rod(Base+Right*(7.*S),Base+Up*7.,1.3,Milk,false,6,6);
    }
}


inline void Fixtures(FBuilder& B,double Side)
{
    const FColor Cherry(126,74,39),Walnut(94,55,36),Bark(70,50,38);
    const FVector Up(0,0,1);
    for(double N:{-6610.,-3570.,-1410.,405.,5440.,7100.})
    {
        // Long timber benches and cast dividers, with a compact collision hull.
        const double E=Side*(Rear-37.);
        auto At=[&](double X,double Y,double Z){return FVector(N+X,E+Y*Side,Z);};
        B.Block(At(0,0,23.),FVector(280.,55.,46.));
        B.Block(At(0,24.,66.),FVector(280.,8.,43.));
        for(int I=0;I<6;++I)
            B.Box(At(0,8.4*I-21.,44.),FVector(278.,7.95,5.),I%2?Cherry:Walnut,false,2);
        for(int I=0;I<4;++I)
            B.Box(At(0,22.+I,54.+I*9.),FVector(278.,5.,8.45),I%2?Walnut:Cherry,false,2);
        for(double X:{-137.,-69.,0.,69.,137.})
        {
            B.Box(At(X,1.,39.),FVector(4.,52.,5.),Bark,false,1);
            B.Box(At(X,27.,64.),FVector(4.,5.,50.),Iron,false,1);
            B.Box(At(X,-5.,61.),FVector(4.,48.,4.),Iron,false,1);
            B.Box(At(X,-26.,53.),FVector(4.,4.,18.),Iron,false,1);
            if(FMath::Abs(X)<100.)continue;
            B.Box(At(X,0,18.),FVector(7.,28.,36.),Iron,false,1);
            B.Box(At(X,0,2.),FVector(12.,46.,4.),Iron,false,1);
        }
        const FVector Base=At(193.,-3.,0.);
        B.Rod(Base,Base+Up*96.,27.,Tar,false,1,16);
        B.Rod(Base+Up*92.,Base+Up*99.,29.,Iron,false,1,16);
        B.Rod(Base+Up*99.,Base+Up*100.,20.,Carbon,false,0,16);
        B.Rod(Base+Up*7.,Base+Up*9.,27.5,Iron,false,1,16);
        B.Block(Base+Up*50.,FVector(52.,52.,100.));
    }
}
} // namespace Lower116

inline void BuildPlatforms(FBuilder& B)
{
    Lower116::Trackway(B);
    Lower116::Ceiling(B);
    for(double Side:{-1.,1.})
    {
        Lower116::Deck(B,Side);
        Lower116::Walls(B,Side);
        Lower116::Columns(B,Side);
        Lower116::Lights(B,Side);
        Lower116::Signs(B,Side);
        Lower116::Fixtures(B,Side);
    }
}
