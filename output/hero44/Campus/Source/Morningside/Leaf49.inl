// Included in Station48. Distances in car-local cm. The platform is +Y.
// Door pairs and ID order from NTSB RRD24MR004, Survival Factors pp. 5–7.
// Pocket depth, lettering, window radii and exact panel widths are estimates.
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
    // Each reveal spans the full thickness from the sheet metal to the
    // inner skin. The actual translucent rectangle is bedded in the gasket.
    void Window(double X,double Z,double W,double H,double Front,double Back) const
    {
        const FColor Sheet(175,179,177),Rubber(25,29,30),Return(88,94,95);
        const double A=W*.5,T=H*.5,Glass=(Front+Back)*.5;
        const auto Corner=[&](int I,int Level)
        {
            const int J=(I%12)/3;
            const double L=(J==0||J==3)?1.:-1.,S=J<2?1.:-1.;
            if(!Level||Level==6)return Pt(X+A*L,Z+T*S,Level?Back:Front);
            const double Angle=(J*2+I%3)*UE_DOUBLE_PI*.25;
            const double Radius=Level==1||Level==5?8.:Level==3?4.5:5.8;
            const double Surface[]={Front,Front+.63,Front+.18,Glass,Back-.18,Back-.63};
            return Pt(X+(A-10.)*L+Radius*FMath::Cos(Angle),
                      Z+(T-10.)*S+Radius*FMath::Sin(Angle),Surface[Level]);
        };
        for(int I=0;I<12;++I)
        {
            if(I%3==2)
            {
                Mesh.Quad(Corner(I,0),Corner(I+1,0),Corner(I+1,1),Corner(I,1),Sheet,false,1);
                Mesh.Quad(Corner(I,6),Corner(I,5),Corner(I+1,5),Corner(I+1,6),Sheet,false,1);
            }
            else
            {
                Mesh.Face(Corner(I,0),Corner(I+1,1),Corner(I,1),nullptr,Sheet,0,1);
                Mesh.Face(Corner(I,6),Corner(I,5),Corner(I+1,5),nullptr,Sheet,0,1);
            }
            for(int K=1;K<5;++K)
                Mesh.Quad(Corner(I,K),Corner(I+1,K),Corner(I+1,K+1),Corner(I,K+1),
                          K==1||K==4?Rubber:Return,false,2);
        }
        Mesh.Glass49(Pt(X-A+4.,Z-T+4.,Glass),Pt(X+A-4.,Z-T+4.,Glass),
                     Pt(X+A-4.,Z+T-4.,Glass),Pt(X-A+4.,Z+T-4.,Glass));
    }
    // Inner and outer panels around a rectangular window frame. No full
    // backing polygon behind the opening, even on the non-platform side.
    void Skins(double L,double R,double Low,double High,double W,double H,
               double Z,double Outer,double Inner,FColor Tint) const
    {
        const double X=(L+R)*.5;
        for(double D:{Outer,Inner})
        {
            const bool In=D==Inner;
            const auto Skin=[&](double A,double B,double P,double Q){
                Strip(In?B:A,In?A:B,P,Q,D,D,Tint);
            };
            Skin(L,R,Low,Z-H*.5);
            Skin(L,R,Z+H*.5,High);
            Skin(L,X-W*.5,Z-H*.5,Z+H*.5);
            Skin(X+W*.5,R,Z-H*.5,Z+H*.5);
        }
        Window(X,Z,W,H,Outer,Inner);
    }
    // Jamb returns stop short of the leaf channel on both sides. The outer
    // steel lip and the inside cover hide the moving panels inside the wall.
    void Jamb(double X) const
    {
        const FColor Steel(160,165,163),Bright(211,215,211),Dark(57,61,61);
        for(double Sign:{-1.,1.})
        {
            const double A=X+Sign*61.,B=X+Sign*65.;
            Strip(A,B,1.5,201,126,126,Steel);
            Strip(B,A,1.5,220,114,114,Steel);
            const auto Return=[&](double Y,double T,FColor C){
                Mesh.Quad(Pt(A,2.,Y),Pt(A,194.,Y),Pt(A,194.,T),Pt(A,2.,T),C,false,1);
            };
            Return(126.,124.,Bright);
            Return(124.,123.2,Dark);
            Return(114.,115.4,Bright);
            Return(115.4,116.,Dark);
            Plate(A+Sign*.7,98,1.4,191.,126.16,Dark,2);
            Plate(A+Sign*.8,98,1.6,191.,113.84,Dark,2);
            for(double Z:{15.,91.,184.})
                Disc(A+Sign*2.55,Z,.63,126.25,Dark,1,8);
        }
        Strip(X-61.,X+61.,194.,201.,126.,126.,Dark);
        Strip(X+61.,X-61.,194.,220.,114.,114.,Steel);
        Strip(X-61.,X+61.,194.,194.,114.,126.,Dark);
        Strip(X-61.,X+61.,194.,195.,126.2,126.2,Bright);
        Strip(X-61.,X+61.,-.7,2.1,129.,129.,Bright);
        Strip(X-61.,X+61.,2.1,2.1,129.,111.,Steel);
        for(double Y:{113.,116.,119.5,123.,126.})
            Strip(X-61.,X+61.,2.24,2.24,Y+.55,Y-.55,Dark);
        for(int K=-2;K<=2;++K)
        {
            const double Vent=X+K*20.;
            Plate(Vent,197.6,17.,1.7,126.26,Dark,0);
            Plate(Vent,199.1,17.,.7,126.47,Bright);
        }
        Plate(X+70.,185.,6.,11.,126.6,Dark);
        Disc(X+70.,185,2.,127.,FColor(111,49,32),2,8);
    }
    void Leaf(double X,double Sign,int Number) const
    {
        const FColor Steel(178,182,179),Bright(212,214,208),Smoke(117,123,124);
        const FColor Ink(20,24,24),White(250,250,243),Alert(220,44,38);
        const FVector Up(0,0,1);
        const double M=X+Sign*31.65;
        // The meeting rubber occupies the first 1.5 cm of each half.
        Skins(M-30.15,M+30.15,2.5,193.7,49.,87.,138.,122.,117.,Steel);
        const double J=X+Sign*1.5;
        Mesh.Quad(Pt(J,2.5,117.),Pt(J,193.7,117.),Pt(J,193.7,122.),Pt(J,2.5,122.),Smoke,false,1);
        const double Edge=X+Sign*61.8;
        Mesh.Quad(Pt(Edge,2.5,122.),Pt(Edge,193.7,122.),Pt(Edge,193.7,117.),Pt(Edge,2.5,117.),Smoke,false,1);
        Mesh.Box(Pt(X+Sign*.75,98.1,119.5),FVector(1.5,5.8,191.2),Ink,false,2);
        for(double S:{-1.,1.})
        {
            const double D=S>0.?122.:117.;
            const FVector Right=U*S;
            Plate(M,48.,55.,82.,D+S*.12,FColor(160,165,163));
            Plate(M,90.,55.,1.,D+S*.21,Bright);
            Plate(M,5.1,56.,4.,D+S*.28,Smoke);
            Plate(M,83.,48.,8.,D+S*.28,Ink,0);
            Plate(M,86.2,47.,.5,D+S*.39,Alert,2);
            Mesh.Text(S>0.?TEXT("Stand clear"):TEXT("Do not lean on door"),
                      Pt(M,82.75,D+S*.52),Right,Up,3.45,White,44.,6);
            for(double Z:{9.,186.})
                for(double U0:{-24.,24.})Disc(M+U0,Z,.57,D+S*.31,Smoke,1,6);
            const double ID=M+Sign*19.;
            Plate(ID,188.,11.,7.,D+S*.24,Ink,0);
            Mesh.Text(FString::FromInt(Number),Pt(ID,188.,D+S*.38),Right,Up,4.8,White,8.,6);
            Plate(J+Sign*1.,98.,1.,186.,D+S*.32,Bright);
        }
    }
};

// A single movable component carries all three panels on the same rail.
// Side = -1 travels towards the rear. Only the +Y doors can open here.
inline void BuildLeaves49(FBuilder& B,int Side)
{
    const FCarWall48 P{B,{1,0,0},{0,1,0}};
    for(int I=0;I<3;++I)P.Leaf((I-1)*512.,double(Side),7+2*I+(Side>0));
}
