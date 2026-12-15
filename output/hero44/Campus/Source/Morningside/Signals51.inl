// Broadway at the College Walk T junction and the Earl Hall crossing.
// XY = north, east in world centimetres. Centres, cantilevers and light
// reaches estimated from NYC 2017 laser tile 992232, against OTI roadbed.
// Street blades, heads and walk housing positions are interpretations.
// See also barnard.edu/news/barnard-celebrates-125-years for Barnard Way.
inline void Signals51(FBuilder& B,const FSurveyRoads& Roads,ACampusGameMode* Game,FSignalFaces50& Faces)
{
    auto Place=[&](auto Foot,auto Mast,auto Lamp,auto Signs,auto Blade,auto Arm,auto SideHead,auto Ped)
    {
        const FVector Up(0,0,1),North(1,0,0),East(0,1,0);
        const FColor Steel(127,132,134),Band(81,88,92),Dark(23,27,28),Silver(186,192,194);
        const FVector NW=Foot(1084,-15718),NE=Foot(1089,-12428);
        const FVector SW=Foot(-1684,-15702),SE=Foot(-1691,-12461);
        const FVector IslandN=Foot(794,-13895),IslandS=Foot(-1231,-14227);
        // Four outer poles with curved street lighting. The north-east
        // one is lower and reaches farther across the uptown carriageway.
        for(const auto& Pole:{NW,SW,SE})Mast(Pole,824.);
        Mast(NE,674.);
        Mast(IslandN,622.);
        Mast(IslandS,612.);
        Lamp(NW,East,234.,1024.);
        Lamp(SW,East,210.,1024.);
        Lamp(NE,-East,281.,871.);
        Lamp(SE,-East,249.,1028.);
        Signs(NW,-North,East,348.,TEXT("W 116 St"),126.);
        Signs(SW,North,East,352.,TEXT("W 116 St"),126.);
        Signs(NE,-North,-East,346.,TEXT("W 116 St"),126.);
        Signs(SE,North,-East,348.,TEXT("W 116 St"),126.);
        // The honorary blade shares the corner standard with the two
        // street blades, above the crossing to the main campus.
        Blade(NW+East*88.+Up*419.,-North,167.,TEXT("Barnard Way"));
        for(double H:{409.,426.})B.Rod(NW+Up*H,NW+Up*(H+3.),13.5,Band,false,1,10);

        // Only the two median poles carry long diagonal signal arms here.
        // W 116 terminates at Broadway. Signals facing west serve arrivals
        // from Riverside, without a matching approach through College Walk.
        Arm(IslandN,IslandN+FVector(-187,631,593),-North);
        Arm(IslandS,IslandS+FVector(325,-568,565),North);
        SideHead(NE,-North,-East);
        SideHead(SW,North,East);
        SideHead(IslandS,-East,North);
        SideHead(NE,-East,North);
        for(double D:{-1.,1.})
        {
            const FVector West=D>0?SW:NW,Right=D>0?SE:NE,Median=D>0?IslandS:IslandN;
            Ped(West,North*D,-East);
            Ped(West,East,-North*D);
            Ped(Right,-East,-North*D);
            Ped(Median,-East,-North*D);
            Ped(Median,East,North*D);
        }

        // The 117 St campus portals face one another across a continuous
        // planted median. A single marked pedestrian route, no side road.
        const FVector Barnard=Foot(10012,-15703),Earl=Foot(10438,-12408);
        const FVector InnerS=Foot(10120,-14280),InnerN=Foot(10490,-14280);
        Mast(Barnard,824.);
        Mast(Earl,828.);
        Mast(InnerS,376.,true);
        Mast(InnerN,375.,true);
        Lamp(Barnard,East,217.,1027.);
        Lamp(Earl,-East,236.,1032.);
        Arm(Barnard,Barnard+FVector(67,649,591),North);
        Arm(Earl,Earl+FVector(-85,-632,575),-North);
        SideHead(Barnard,North,East);
        SideHead(Earl,-North,-East);
        Ped(Barnard,East,North);
        Ped(InnerN,-East,-North);
        Ped(InnerS,East,North);
        Ped(Earl,-East,-North);

        // The Broadway blade faces the Earl Hall steps, just over the
        // shorter numbered blade at the Barnard entrance.
        Blade(Barnard+North*78.+Up*392.,East,146.,TEXT("Broadway"));
        for(double H:{382.,400.})B.Rod(Barnard+Up*H,Barnard+Up*(H+3.),13.,Band,false,1,10);
        for(double D:{-1.,1.})
        {
            const FVector Pole=D>0?Barnard:Earl;
            const FVector Out=East*D;
            for(double H:{347.,365.})
                B.Rod(Pole+Up*H,Pole+Up*(H+3.),13.,Band,false,1,10);
            Blade(Pole+Out*70.+Up*357.,North,131.,TEXT("W 117 St"));
            // Small conduit on the back of the pole, junction box and
            // raised cover with four corner screws, all above cane level.
            const FVector Box=Pole-Out*15.+Up*176.;
            B.Rod(Pole-Out*10.+Up*64.,Pole-Out*10.+Up*243.,1.8,Band,false,1,8);
            B.Box(Box,{18.,11.,28.},Steel,false,1);
            B.Box(Box-Out*5.7,{16.,1.2,26.},Dark,false,1);
            B.Box(Box-Out*6.6,{15.,1.,25.},Steel,false,1);
            for(double X:{-5.,5.})for(double Z:{-10.,10.})
            {
                const FVector S=Box-Out*7.+North*X+Up*Z;
                B.Rod(S,S-Out,1.,Silver,false,1,6);
            }
        }
    };
    BuildSignalSet50(B,Roads,Game,Faces,Place,true);
}
