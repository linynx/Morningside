// Amsterdam at West 114th Street, in world centimetres. Pole and head
// clusters from the 2017 first returns. Castings, hanger profiles, blades
// and mounting heights interpreted from the two corner views. The game
// signal cycle follows the avenue clock, not the real DOT signal plan.
inline void Signals52(FBuilder& B,const FSurveyRoads& Roads,ACampusGameMode* Game,FSignalFaces50& Faces)
{
    auto Place=[&](auto Foot,auto Mast,auto,auto,auto Blade,auto Arm,auto SideHead,auto Ped)
    {
        const FVector Up(0,0,1),North(1,0,0),East(0,1,0);
        const FColor Black(24,28,30),Iron(40,46,46),Shine(77,83,81),Bronze(97,88,68);
        const FColor White(232,235,224),Opal(255,240,204);
        const FVector NW=Foot(-15940,12328),NE=Foot(-15949,14341);
        const FVector SW=Foot(-17891,12330),SE=Foot(-17891,14336);
        auto Tube=[&](FVector A,FVector Z,double R,FColor C)
        {
            B.Rod(A,Z,R,C,false,1,8);
        };
        // Revolve cast profiles rather than stacking flat plates. Taper
        // the shaft to the collar and pick out the flutes at eye level.
        auto Lathe=[&](FVector P,double Z0,double Z1,double R0,double R1,FColor C,int Finish=1)
        {
            auto Radial=[&](int K)
            {
                const double Angle=K*UE_DOUBLE_TWO_PI/18.;
                return FVector(FMath::Cos(Angle),FMath::Sin(Angle),0);
            };
            for(int K=0;K<18;++K)
            {
                const auto A=Radial(K),D=Radial(K+1);
                B.Quad(P+Up*Z0+A*R0,P+Up*Z1+A*R1,P+Up*Z1+D*R1,P+Up*Z0+D*R0,C,false,Finish);
            }
        };
        auto Standard=[&](FVector P,bool Light)
        {
            // Use the minor standard inside the wider decorative casing.
            // Its short solid pedestal keeps collisions off both zebra lines.
            Mast(P,Light?610.:421.,true);
            struct FStep52{double Z,R;};
            static constexpr FStep52 Profile[]={{1.,28.},{19.,28.},{23.,30.},{29.,27.},{30.,21.},
                {34.,23.},{39.,21.},{46.,19.},{50.,19.},{61.,15.},{69.,15.},{72.,17.},
                {76.,17.},{79.,12.},{86.,12.},{89.,10.},{162.,9.6},{172.,10.},{177.,9.5},
                {307.,9.2},{341.,9.1},{345.,12.8},{350.,12.8},{352.,9.1},{420.,8.7}};
            for(int I=1;I<int(UE_ARRAY_COUNT(Profile));++I)
            {
                const auto A=Profile[I-1],D=Profile[I];
                Lathe(P,A.Z,D.Z,A.R,D.R,I%5==2?Iron:Black);
            }
            for(int K=0;K<12;++K)
            {
                const double A=K*UE_DOUBLE_TWO_PI/12.;
                const FVector V(FMath::Cos(A),FMath::Sin(A),0);
                Tube(P+Up*39+V*20.,P+Up*69+V*15.,1.3,Iron);
                Tube(P+Up*90+V*10.,P+Up*164+V*9.6,.76,Iron);
            }
            for(double H:{34.,73.,85.,170.,230.,300.,350.,416.})
            {
                const double R=H<40?24.:H<80?18.:13.6;
                B.Rod(P+Up*H,P+Up*(H+3.),R,Iron,false,1,16);
                B.Rod(P+Up*(H+3.),P+Up*(H+4.25),R-.6,Shine,false,1,16);
            }
            if(!Light)
            {
                Lathe(P,420,432,12.5,4.,Iron);
                B.Sphere(P+Up*435.,7.,Black,1);
                return;
            }
            Lathe(P,420,613,8.7,8.4,Black);
            Lathe(P,613,638,8.4,15.,Iron);
            Lathe(P,638,648,15.,8.5,Black);
            Lathe(P,648,763,8.5,5.7,Iron);
            for(double H:{545.,602.,625.,638.,650.,704.,756.})
                B.Rod(P+Up*H,P+Up*(H+3.8),H>650?9.:15.,Black,false,1,12);
        };
        Standard(NE,true);Standard(SW,true);
        Standard(SE,false);Standard(NW,false);

        // A cast-iron swept arm with a secondary scroll, drop pendant,
        // ribbed bell and opal refractor. Register the lamp with the same
        // sunset controller and nearest-source light pool as the avenue.
        auto Crook=[&](FVector Pole,FVector Out,double Reach,double Peak)
        {
            auto Pt=[&](double U,double H){return Pole+Out*U+Up*H;};
            FVector Last=Pt(0.,754.);
            for(int I=1;I<=22;++I)
            {
                const double T=I/22.,S=1.-T;
                const double X=Reach*T*T*(3.-2.*T);
                const double Z=754.*S*S*S+3.*S*T*(S*Peak+T*(Peak+77.))+T*T*T*(Peak-17.);
                const FVector Next=Pt(X,Z);
                Tube(Last,Next,5.1-.069*I,Iron);
                Last=Next;
            }
            const auto Pendant=Last;
            Tube(Pt(0,738),Pt(20,802),4.4,Black);
            Tube(Pt(20,802),Pt(67,856),3.4,Black);
            Tube(Pt(67,856),Pt(Reach*.47,Peak+8.),3.4,Black);
            Tube(Pt(Reach*.47,Peak+8.),Pt(Reach*.5,Peak+16.),3.2,Black);
            Tube(Pt(10.,807.),Pt(20,802),3.2,Black);
            for(int J=0;J<2;++J)
            {
                const double X=J?69.:27.,H=J?845.:769.,R=J?19.:23.;
                for(int I=0;I<=18;++I)
                {
                    const double T=I/18.,A=T*UE_DOUBLE_PI*2.37+.48;
                    const FVector Q=Pt(X+R*(1.-T*.8)*FMath::Cos(A),H+R*(1.-T*.8)*FMath::Sin(A));
                    if(I)Tube(Last,Q,2.2,Iron);
                    else Tube(Pt(J?77.:19.,J?864.:797.),Q,2.3,Iron);
                    Last=Q;
                }
                B.Sphere(Last,3.4,Shine,1);
                Tube(Pt(X-R-1.,H),Pt(X-R+7.,H),2.8,Iron);
            }
            Lathe(Pendant,-13,2,10.,5.,Iron);
            Lathe(Pendant,-16,-13,13.,10.,Black);
            Lathe(Pendant,-34,-16,19.,12.,Iron);
            Lathe(Pendant,-39,-34,26.,19.,Black);
            Lathe(Pendant,-43,-39,29.,26.,Shine);
            Lathe(Pendant,-46,-43,29.,29.,Black);
            Lathe(Pendant,-51,-46,21.,29.,Iron);
            Lathe(Pendant,-62,-51,16.,21.,Opal,6);
            Lathe(Pendant,-70,-62,4.,16.,Opal,6);
            Lathe(Pendant,-72,-70,.25,4.,Iron);
            B.Rod(Pendant-Up*73.,Pendant-Up*70.,4.6,Iron,false,1,9);
            for(int J=0;J<12;++J)
            {
                const double A=J*UE_DOUBLE_TWO_PI/12.;
                const FVector V(FMath::Cos(A),FMath::Sin(A),0);
                Tube(Pendant-Up*17.+V*12.,Pendant-Up*39.+V*25.,1.4,Black);
            }
            Game->Register39(Pendant-Up*80.,0);
        };
        Crook(NE,-East,270.,908.);
        Crook(SW,East,296.,903.);

        // The numbered blade lies along the cross street. Amsterdam
        // runs along the avenue. Use Blade directly because Signs50
        // prepends the Broadway name even when the cross street changes.
        auto Names=[&](FVector P,FVector Along,FVector Across)
        {
            for(double H:{306.,321.,348.,366.,384.,402.})
                B.Rod(P+Up*H,P+Up*(H+3.),13.8,Iron,false,1,12);
            Blade(P+Along*94.+Up*358.,Across,173.,TEXT("Amsterdam Ave"));
            Blade(P+Across*65.+Up*394.,Along,119.,TEXT("W 114 St"));
            // Eastbound arrow. Reverse the lettering basis on the back,
            // while retaining the physical direction of travel.
            const auto Center=P+Across*60.+Up*315.;
            B.Box(Center,{4.5,100,30},White,false,1);
            B.Box(Center,{5.,98.,28.},Black,false,1);
            for(double S:{-1.,1.})
            {
                const auto Q=Center+North*(S*2.93);
                B.Box(Q-East*9.,{.5,71.,17.},White);
                B.Face(Q+East*24.+Up*(12.*S),Q+East*46.,Q+East*24.-Up*(12.*S),nullptr,White,0,0);
                B.Text(TEXT("ONE WAY"),Q+North*(S*.55)-East*9.,-East*S,Up,10.,Black,64.);
            }
            const auto Box=P-Along*11.+Up*189.;
            B.Box(Box,{10.,22.,26.},Black,false,1);
            B.Box(Box-Along*5.2,{2.,19.,23.},Iron,false,1);
            for(double D:{-1.,1.})for(double V:{-1.,1.})
            {
                const auto Screw=Box-Along*6.3+East*(D*7.)+Up*(V*8.);
                Tube(Screw,Screw-Along,1.05,Bronze);
            }
        };
        Names(NE,-North,-East);Names(SW,North,East);
        Names(NW,-North,East);Names(SE,North,-East);

        // 114th runs east through this junction. No opposing westbound
        // aspects. The two hanging clusters sit over the painted approaches.
        Arm(NE,NE+FVector(-394,-541,588),-North);
        Arm(SW,SW+FVector(448,470,584),North);
        SideHead(NE,-North,East);
        SideHead(SW,North,-East);
        // The two cross-street heads face west. Their short cantilevers
        // share the ends of the diagonal arms, as on the corner photograph.
        for(const auto& P:{NE+FVector(-394,-541,588),SW+FVector(448,470,584)})
        {
            const FVector Shift=P-Up*564.;
            SideHead(Shift,-East,North);
            Tube(P,Shift+Up*543.,4.,Black);
            Tube(Shift+Up*543.,Shift+Up*447.,3.4,Iron);
        }
        for(double D:{-1.,1.})
        {
            const auto W=D>0?SW:NW,E=D>0?SE:NE;
            Ped(W,North*D,-East);
            Ped(W,East,North*D);
            Ped(E,North*D,East);
            Ped(E,-East,North*D);
        }
    };
    BuildSignalSet50(B,Roads,Game,Faces,Place,false,true);
    UE_LOG(LogTemp,Display,TEXT("Signals52 Amsterdam W114 masts=4 crooks=2 roadway=6 walk=8 cycle=60"));
}
