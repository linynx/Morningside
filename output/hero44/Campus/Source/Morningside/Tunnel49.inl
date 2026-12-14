// Three continuous tracks and a graded twin-platform running section. The
// local coordinate frame below follows the public platform centre estimates.
inline void Tunnel49(FBuilder& B)
{
    using namespace Line49;
    const FColor Dark(26,28,28),Soot(39,38,36),Oxide(86,68,55),Metal(110,111,110),
        Bed(57,51,45),Stone(80,73,64),White(255,227,177);
    constexpr double Lo=Cathedral-29000.,Hi=Columbia+29000.;
    auto Panel=[&](double L,double R,double Y0,double Y1,double Z0,double Z1,FColor C,int M)
    {
        const FVector A=Section(L),D=Section(R);
        const FVector U(0,Y0,Z0),V(0,Y1,Z1);
        B.Quad(A+U,D+U,D+V,A+V,C,false,M);
    };
    const double Ends[]={Lo,Cathedral-Half,EndB,EndA,Columbia+Half,Hi};
    for(int Bay=0;Bay<5;++Bay)
    {
        const bool Running=Bay%2==0;
        const int Count=FMath::CeilToInt((Ends[Bay+1]-Ends[Bay])/304.8);
        const double Width=(Ends[Bay+1]-Ends[Bay])/Count;
        for(int I=0;I<Count;++I)
        {
            const double X=Ends[Bay]+I*Width,Y=X+Width;
            const FVector P=Section(X+Width*.5);
            Panel(X,Y,-517.,517.,-141.,-141.,Bed,5);
            if(Running)
            {
                Panel(X,Y,534,-534,308,308,Dark,5);
                B.Box(P+FVector(0,0,296),{16.,1064.,23},Soot,false,1);
                for(double S:{-1.,1.})
                {
                    Panel(X,Y,S*534,S*534,-144,310,I%5?Soot:Dark,5);
                    B.Box(P+FVector(0,519*S,72.),{24.,34.,440.},Stone,false,5);
                    for(double Z:{54.,62.,92.,131.,138.})Panel(X,Y,514*S,514*S,Z,Z+4.5,Dark,1);
                    B.Box(P+FVector(0,182.5*S,86.),{12.,19.,432.},Dark,false,1);
                    for(double D:{-1.,1.})B.Box(P+FVector(0,182.5*S+D*10.,84.),{28.,4.,428.},Oxide,false,1);
                    if((I+(S>0?0:2))%5==0)
                    {
                        const FVector At=P+FVector(0,508*S,176.);
                        B.Box(At,{19.,12.,49.},Dark,false,1);
                        B.Box(At-FVector(0,8*S,0),{12.,6.,31.},White,false,3);
                        B.Lamp(At-FVector(0,20*S,0),9.,355.,White,20);
                    }
                    if(I%9==2)
                    {
                        B.Box(P+FVector(0,518*S,86),{72,23,82},Stone,false,1);
                        for(int J=-3;J<=3;++J)
                            B.Box(P+FVector(0,505*S,89+6.*J),{58,3,2},Soot,false,1);
                    }
                }
            }
            for(double Y0:{-365.,0.,365.})
            {
                for(double S:{-1.,1.})
                {
                    const double R=Y0+75.15*S;
                    Panel(X,Y,R-4.,R+4.,-110.,-110.,Metal,1);
                    Panel(X,Y,R,R,-110.,-134.,Oxide,1);
                    Panel(X,Y,R-7.,R+7.,-133.,-133.,Dark,1);
                }
                for(int K=0;K<5;++K)
                    B.Box(Section(X+(K+.5)*Width*.2)+FVector(0,Y0,-136.),{20.5,245.,11.},I%4?Soot:Bed,false,5);
            }
        }
    }
    for(double End:{Lo,Hi})B.Box(Section(End)+FVector(0,0,74.),{18,1090,475},FColor(5,5,6),false);
    B.Flush();
}
