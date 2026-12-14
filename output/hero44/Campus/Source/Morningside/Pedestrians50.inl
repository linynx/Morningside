// Included in Cast36 before any pointers to routes are taken. Each sidewalk
// has an inner and outer lane around a single building corner. Unit-speed
// lines and arcs keep the baked walk phase tied to distance, including
// during turns. The two ends turn back before the next building frontage.
{
    auto CornerRoute50=[&](double X,double Y,double NS,double EW,
                           double Avenue,double CrossStreet,double Inner,double Outer)
    {
        const FVector2D Base50(X,Y),U(NS,0.),V(0.,EW);
        const double R=(Outer-Inner)*.5,Mid=(Outer+Inner)*.5;
        constexpr double Quarter=UE_DOUBLE_PI*.5;
        const double Length50=2.*(Avenue+CrossStreet)+Quarter*(Outer+Inner)+2.*UE_DOUBLE_PI*R;
        auto Point50=[&](double D)->FVector2D
        {
            D=FMath::Fmod(D+Length50,Length50);
            if(D<Avenue)return Base50+U*(Avenue-D)-V*Inner;
            D-=Avenue;
            if(D<Inner*Quarter)
                return Base50-(U*FMath::Sin(D/Inner)+V*FMath::Cos(D/Inner))*Inner;
            D-=Inner*Quarter;
            if(D<CrossStreet)return Base50-U*Inner+V*D;
            D-=CrossStreet;
            if(D<R*UE_DOUBLE_PI)
                return Base50-U*(Mid-R*FMath::Cos(D/R))+V*(CrossStreet+R*FMath::Sin(D/R));
            D-=R*UE_DOUBLE_PI;
            if(D<CrossStreet)return Base50-U*Outer+V*(CrossStreet-D);
            D-=CrossStreet;
            if(D<Outer*Quarter)
                return Base50-(U*FMath::Cos(D/Outer)+V*FMath::Sin(D/Outer))*Outer;
            D-=Outer*Quarter;
            if(D<Avenue)return Base50+U*D-V*Outer;
            D-=Avenue;
            return Base50-V*(Mid+R*FMath::Cos(D/R))+U*(Avenue+R*FMath::Sin(D/R));
        };
        auto& Fresh50=Data->Routes.AddDefaulted_GetRef();
        Fresh50.Count=5;
        Fresh50.Length=float(Length50);
        const int32 Samples50=FMath::CeilToInt(Length50/12.);
        Fresh50.Points.Reserve(Samples50);
        for(int32 J50=0;J50<Samples50;++J50)
        {
            const double D=Length50*J50/Samples50;
            const FVector2D P=Point50(D),Heading=(Point50(D+3.)-Point50(D-3.)).GetSafeNormal();
            Fresh50.Points.Emplace(float(P.X),float(P.Y),float(Heading.X),float(Heading.Y));
        }
    };
    // Clearance for Westside Market produce racks, H Mart cycle stands,
    // both uptown stairs, the downtown stair and the southbound bus shelter.
    CornerRoute50(-47470.,-11877., 1., 1.,2290.,1540.,270.,379.);
    CornerRoute50(-50540.,-11917.,-1., 1.,2500.,1740.,188.,315.);
    CornerRoute50(-47453.,-16516., 1.,-1.,2340.,2080.,204.,352.);
    CornerRoute50(-50567.,-16515.,-1.,-1.,2160.,1970.,178.,301.);
    UE_LOG(LogTemp,Display,TEXT("Broadway50 walkers=20 loops=4 rigs=6"));
}
