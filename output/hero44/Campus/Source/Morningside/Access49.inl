// Included in FTransit. At Cathedral Parkway, stairs meet the platforms
// directly. Preserve the separation of the two fare areas and the grade of
// each sidewalk. The junctions below the sidewalk are clearance estimates.
void Street110(FBuilder& B)
{
    B.Flush();
    B.StaticOffset=Line49::Offset();
    Cathedral49(B);
    for(int I=0;I<3;++I)
    {
        static constexpr double Centers[]={-168.,93.,-1463.};
        const auto& G=Gates[I+5];
        const FVector P=G.Lip-B.StaticOffset;
        const double S=P.Y>0.?1.:-1.,X=Centers[I],E=FMath::Abs(P.Y),D=G.Dir;
        const int Count=FMath::RoundToInt(P.Z/17.);
        const double End=P.X+D*Count*28.;
        const double Edge=X+D*250., Far=X-D*250.;
        const double Mouth=P.X+D*G.Run,Joist=P.Z-41.;
        const FVector U(0,0,1),R(S,0,0),V(0,S,0);
        auto Span=[&](double X0,double X1,double E0,double E1,double Base,double Top,FColor Tint,int Style=7)
        {
            B.Box({(X0+X1)*.5,S*(E0+E1)*.5,(Base+Top)*.5},
                {FMath::Abs(X1-X0),FMath::Abs(E1-E0),Top-Base},Tint,true,Style);
        };
        Flight(B,P,End,0.,G.Half,Count);
        Span(Edge,Far,1025,E-G.Half,-18.,0.,FColor(157,155,145),4);
        Span(Edge,End,E-G.Half,E+G.Half,-18.,0.,FColor(157,155,145),4);
        const double Return=D<0?FMath::Min(End,Far):FMath::Max(End,Far);
        Span(Edge,Edge+D*16,1025,E+G.Half+15,-15,Joist,Tile);
        Span(Far,Far-D*14,1025,E-G.Half,-15,Joist,Tile);
        Span(P.X,Edge,E+G.Half,E+G.Half+15,-15,P.Z-4,Tile);
        Span(P.X,Return,E-G.Half-13,E-G.Half,-15,P.Z-4,Tile);
        Span(P.X-D*16,P.X,E-G.Half-12,E+G.Half+12,-15,P.Z-4,Tile);
        Span(Mouth,Edge,E-G.Half,E+G.Half,Joist,Joist+14,Dark,5);
        Span(Edge,Far,1025,E-G.Half,331,Joist,Dark,5);
        Span(Mouth,Mouth+D*11,E-G.Half,E+G.Half,Joist,P.Z-4,Tile);
        for(double Side:{-1.,1.})
        {
            const double A=Side>0?250.:246.;
            B.Box({X+Side*A,S*1237,31},{9,424,62},FColor(174,115,80),false,7);
            for(double Z:{68.,270.})B.Box({X+Side*A,S*1237,Z},{10,425,7},FColor(97,131,111),false,2);
        }
        // Leave the middle of each fare lane continuously traversable.
        for(double Step:{-187.5,-62.5,62.5,187.5})
        {
            const FVector At(X+Step,1295*S,0.);
            B.Box(At+U*48.,{28,133,96},Zinc,true,1);
            B.Box(At+U*96.,{29,137,5},Charcoal,false,1);
            B.Box(At+U*9.,{29,134,18},Dark,false,1);
            for(double EndSign:{-1.,1.})
            {
                const FVector Q=At+V*(EndSign*63.)+U*103.;
                B.Box(Q,{24,18,17},Charcoal,false,2);
                B.Box(Q+V*(EndSign*10.),{17,2,12},FColor(45,105,122),false,6);
                B.Text(TEXT("GO"),Q+V*(EndSign*11.2),R*EndSign,U,5.,Light,14.,6);
            }
        }
        Board(B,{X,1294*S,251},V,S>0?TEXT("Uptown & The Bronx"):TEXT("Downtown"),275);
        Board(B,{X,1286*S,251},-V,TEXT("Broadway & 110 St"),275,true);
        Strip(B,{X,S*1172,309},17.);
        Strip(B,{X,S*E,305},14.);
        B.Lamp({End-D*230.,S*E,348.},13,344);
        for(double H:{122.,206.})
        {
            const FVector At(X+D*183,E*S,H);
            B.Box(At,{16,11,7},Zinc,false,1);
        }
        B.Rod({X+D*183,E*S,0},{X+D*183,E*S,Joist},9.,FColor(53,76,60),true,1,14);
    }
    for(double S:{-1.,1.})for(int J=0;J<32;++J)
    {
        const double X=-7700.+J*497.;
        B.Lamp({X,682*S,X<-2768.?207.:249.},24,526,J%4?FColor(247,246,242):FColor(255,233,198),154);
    }
    B.Flush();
    B.StaticOffset=FVector::ZeroVector;
}
