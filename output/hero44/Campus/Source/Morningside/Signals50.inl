// Broadway at Cathedral Parkway. Station48::FBuilder in world centimetres.
// Mast positions, diagonal arms and lamppost heights fitted to first returns
// from NOAA NYC 2017 tile 992230. The signs, housings and phasing are
// interpretations. The simulated cycle agrees with the local traffic clock.
struct FSignalFaces50
{
    // All heads of one direction share a section per lit aspect. Only switch
    // the affected sections on changes. Lens hoods and blank faces stay put.
    TWeakObjectPtr<UProceduralMeshComponent> Lit[2][16];
    int32 Previous[2]={0,0};
    void Tick(double Seconds)
    {
        const double Phase=FMath::Fmod(Seconds,60.);
        for(int Axis=0;Axis<2;++Axis)
        {
            const double Begin=Axis?32.:0.,End=Axis?56.:28.;
            const int Aspect=Phase<Begin||Phase>=End+3.?0:Phase<End?2:1;
            const double Remain=End-Phase;
            const bool Count=Aspect==2&&Remain<=(Axis?17.:12.);
            const bool Walk=Aspect==2&&!Count;
            const int Left=Count?FMath::CeilToInt(Remain):0;
            int32 Mask=1<<Aspect;
            if(Walk)Mask|=1<<3;
            else if(!Count||FMath::Frac(Seconds)<.6)Mask|=1<<4;
            if(Count)Mask|=(Left>=10?1<<5:0)|(1<<(6+Left%10));
            const int32 Change=Mask^Previous[Axis];
            if(!Change)continue;
            for(int J=0;J<16;++J)if(Change&(1<<J))
                if(auto* M=Lit[Axis][J].Get())M->SetVisibility((Mask&(1<<J))!=0);
            Previous[Axis]=Mask;
        }
    }
};

template<typename TLayout>
inline void BuildSignalSet50(FBuilder& B,const FSurveyRoads& Roads,ACampusGameMode* Game,FSignalFaces50& Faces,TLayout Place,bool Campus,bool Amsterdam=false)
{
    const FVector Up(0,0,1);
    int MastCount=0,LampCount=0;
    const FColor Steel(123,130,135),Base(73,81,86),Cap(159,163,162),Bolt(196,195,189);
    const FColor Honey(226,141,22),Sun(249,173,29),Lip(179,104,18),Ink(23,26,28),Shadow(9,12,15);
    const FColor Green(0,88,67),Ivory(246,246,230),White(228,249,255),Orange(255,73,6);
    const FColor Lit[3]={{255,22,9},{255,159,14},{0,241,158}};
    const FColor Dim[3]={{55,21,22},{52,37,23},{12,44,36}};
    auto Foot=[&](double X,double Y){return FVector(X,Y,Roads.Height(X,Y));};
    auto Tube=[&](FVector A,FVector D,double R,FColor C){B.Rod(A,D,R,C,false,1,10);};
    auto Plate=[&](FVector P,FVector N,double W,double H,double T,FColor C,int Finish=0)
    {
        B.Box(P,{FMath::Abs(N.X)*T+FMath::Abs(N.Y)*W,FMath::Abs(N.Y)*T+FMath::Abs(N.X)*W,H},C,false,Finish);
    };
    auto Cylinder=[&](FVector A,FVector N,double R,double D,FColor C,int Finish)
    {B.Rod(A,A+N*D,R,C,false,Finish,18);};
    auto Mast=[&](FVector P,double H,bool Minor=false)
    {
        ++MastCount;
        const double R=Minor?5.5:10.;
        const double W=Minor?31.:47.;
        B.Block(P+Up*108.,{W-5.,W-5.,240.});
        B.Box(P+Up*2.,{W+6.,W+6.,28.},Base,false,1);
        B.Box(P+Up*19.,{W,W,7.},Cap,false,1);
        Tube(P+Up*21.,P+Up*53.,R+7.,Base);
        Tube(P+Up*53.,P+Up*59.,R+9.,Steel);
        Tube(P+Up*59.,P+Up*70.,R+4.,Cap);
        Tube(P+Up*69.,P+Up*227.,R+1.,Steel);
        Tube(P+Up*227.,P+Up*H,R,Steel);
        Tube(P+Up*H,P+Up*(H+4.),R+2.,Cap);
        for(double D:{-1.,1.})for(double S:{-1.,1.})
        {
            const FVector Q=P+FVector(D*.395*W,S*.395*W,22.);
            B.Rod(Q,Q+Up*3.,2.1,Bolt,false,1,6);
        }
        for(double H1:{71.,164.,235.,299.})
            Tube(P+Up*H1,P+Up*(H1+2.5),R+2.,Base);
    };
    // Curved cobra-neck streetlights. Actual night lights use the district pool.
    auto Lamp=[&](FVector P,FVector N,double Reach,double H)
    {
        ++LampCount;
        FVector Last=P+Up*(H-204.);
        for(int J=1;J<=9;++J)
        {
            const double A=J*UE_DOUBLE_PI/18.;
            const FVector Next=P+Up*(H-204.+204.*FMath::Sin(A))+N*((Reach-24.)*(1.-FMath::Cos(A)));
            Tube(Last,Next,5.7-.24*J,Steel);
            Last=Next;
        }
        const FVector Center=P+N*Reach+Up*H;
        Tube(Center-N*47.,Center-N*29.,6.,Base);
        Plate(Center,N,41.,10.,94.,Base,1);
        Plate(Center+Up*7.-N*4.,N,34.,6.,83.,Steel,1);
        Plate(Center-Up*6.,N,39.,3.,86.,Cap,1);
        Plate(Center-Up*8.+N*8.,N,28.,2.,58.,White,6);
        Game->Register39(Center-Up*19.,0);
    };
    // Double-sided green guide blades with folded aluminium rims and clips.
    auto Blade=[&](FVector P,FVector N,double W,const TCHAR* Name)
    {
        Plate(P,N,W+2.,32.,4.5,Steel,1);
        Plate(P,N,W,30.,5.,Ivory);
        Plate(P,N,W-2.,28.,5.3,Green);
        for(double D:{-1.,1.})
        {
            const FVector T=N*D,V=T^Up;
            B.Text(Name,P+T*2.96,V,Up,17.1,Ivory,W-12.,6);
            for(double S:{-1.,1.})
                Cylinder(P+T*2.7+V*(S*(W*.5-3.)),T,.84,.55,Bolt,1);
        }
    };
    auto Signs=[&](FVector P,FVector Along,FVector Across,double H,
                   const TCHAR* Street=TEXT("Cathedral Pkwy"),double Width=181.)
    {
        for(double Z:{H-9.,H+9.,H+26.,H+44.})
            Tube(P+Up*Z,P+Up*(Z+3.),13.5,Base);
        Blade(P+Along*78.+Up*H,Across,146.,TEXT("Broadway"));
        Blade(P+Across*((Width+9.)*.5)+Up*(H+35.),Along,Width,Street);
    };

    struct FUnit{FVector C,N;int Axis;};
    TArray<FUnit> Heads,Peds;
    auto Head=[&](FVector C,FVector N)
    {
        Heads.Add({C,N,FMath::Abs(N.X)>.5?0:1});
        const FVector R=N^Up;
        Plate(C-N*16.,N,33.,103.,25.,Lip,1);
        for(int K=0;K<3;++K)
        {
            const FVector O=C+Up*((1-K)*34.);
            Plate(O-N*12.,N,35.,33.,22.,Honey,1);
            Plate(O-N*1.,N,33.,32.,3.,Sun);
            Cylinder(O,N,15.3,1.4,Ink,0);
            Cylinder(O+N*1.4,N,12.7,.8,Dim[K],2);
            // Open visor with a black inner lining and a rolled yellow edge.
            auto Arc=[&](int J)
            {
                const double A=(J-7)*UE_DOUBLE_PI/11.;
                return Up*FMath::Cos(A)+R*FMath::Sin(A);
            };
            for(int J=0;J<14;++J)
            {
                const auto U=Arc(J),V=Arc(J+1);
                const auto End=O+N*16.;
                B.Quad(O+U*14.,O+V*14.,End+V*14.,End+U*14.,Honey,false,1);
                B.Quad(O+U*13.4,O+V*13.4,End+V*13.4,End+U*13.4,Ink);
                B.Quad(End+U*13.4,End+V*13.4,End+V*14.,End+U*14.,Sun);
            }
            for(double D:{-1.,1.})Plate(O+R*(D*16.5)-N*6.,N,3.,14.,7.,Sun);
        }
    };
    auto Arm=[&](FVector P,FVector Tip,FVector N)
    {
        const FVector Root=P+Up*555.;
        const auto L=(Tip-Root).GetSafeNormal2D();
        Tube(Root,Tip,5.7,Steel);
        Tube(Root+Up*46.,Tip-L*25.,3.4,Cap);
        Tube(Root+Up*46.,Root,7.,Steel);
        for(double T:{.12,.25,.38,.51,.64,.77})
        {
            const FVector A=FMath::Lerp(Root,Tip,T);
            Tube(A,A+Up*(46.*(1.-T)),2.,Base);
        }
        const FVector Mount=Tip-L*15.;
        Tube(Mount+Up*9.,Mount-Up*13.,5.,Base);
        Tube(Mount-Up*12.,Mount-Up*73.,3.,Ink);
        Head(Mount-Up*69.+N*15.,N);
    };
    auto SideHead=[&](FVector P,FVector N,FVector V)
    {
        for(double H:{447.,543.})Tube(P+Up*H,P+Up*H+V*48.,4.,Base);
        Head(P+Up*495.+V*44.+N*18.,N);
    };
    // One walk head per approach, including the ones on safety islands.
    auto Ped=[&](FVector P,FVector N,FVector V)
    {
        const FVector C=P+Up*266.+V*51.+N*17.;
        Peds.Add({C,N,FMath::Abs(N.X)>.5?0:1});
        Tube(P+Up*243.,P+V*51.+Up*243.,3.4,Base);
        Tube(P+Up*289.,P+V*51.+Up*289.,3.4,Base);
        Tube(P+V*51.+Up*243.,P+V*51.+Up*289.,3.5,Steel);
        Plate(C-N*13.,N,70.,45.,24.,Honey,1);
        Plate(C-N*23.,N,62.,34.,8.,Lip,1);
        Plate(C-N*2.,N,69.,43.,5.,Sun);
        Plate(C+N*.1,N,64.,38.,2.,Ink);
        Plate(C+N*.8,N,61.,35.,1.,Shadow);
        const FVector R=N^Up;
        Plate(C+N*8.+Up*21.,N,70.,2.6,17.,Honey,1);
        Plate(C+N*8.+Up*19.3,N,67.,.9,16.,Ink);
        for(double D:{-1.,1.})
        {
            Plate(C+R*(D*34.)+N*5.,N,2.,40.,10.,Honey);
            for(double H:{-18.,18.})Cylinder(C+R*(D*32.)+Up*H+N*.6,N,.75,.45,Bolt,1);
        }
        // Accessibility push-button housing facing the waiting pedestrian.
        const FVector Button=P-V*14.+Up*111.;
        Plate(Button,-V,17.,34.,12.,Sun,1);
        Plate(Button-V*6.,-V,15.,31.,1.,Ink);
        Cylinder(Button-V*7.-Up*6.,-V,6.,2.,Cap,1);
        Cylinder(Button-V*9.-Up*6.,-V,4.5,.65,Base,1);
        Plate(Button-V*7.+Up*8.,-V,12.,10.,1.,Ivory);
        Plate(Button-V*7.8+Up*8.,-V,9.,1.,.6,Ink);
    };
    Place(Foot,Mast,Lamp,Signs,Blade,Arm,SideHead,Ped);
    B.Flush();

    // The builder supplies vertex colors and the same shader as the station.
    // Small dynamic batches use only the emissive finish and no shadows.
    auto Seal=[&](int Axis,int Slot)
    {
        auto& Mesh=B.Parts[0];
        if(Mesh.ProcIndexBuffer.IsEmpty())return;
        auto* Unit=NewObject<UProceduralMeshComponent>(B.Site);
        Unit->SetMobility(EComponentMobility::Movable);
        Unit->SetupAttachment(B.Parent);
        Unit->SetRelativeLocation(Origin+B.StaticOffset);
        Unit->SetCanEverAffectNavigation(false);
        Unit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Unit->SetCastShadow(false);
        Unit->SetVisibility(false);
        Unit->SetMaterial(0,B.Material);
        Unit->SetProcMeshSection(0,Mesh);
        Unit->RegisterComponent();
        Faces.Lit[Axis][Slot]=Unit;
        B.Triangles+=Mesh.ProcIndexBuffer.Num()/3;
        Mesh.Reset();
    };
    for(int Axis=0;Axis<2;++Axis)
    {
        for(int K=0;K<3;++K)
        {
            if(B.Batch52>=0)B.Batch52=8+16*Axis+K;
            for(const auto& T:Heads)if(T.Axis==Axis)
            {
                const auto At=T.C+Up*(34.*(1-K))+T.N*2.35;
                Cylinder(At,T.N,12.25,1.,Lit[K],3);
            }
            Seal(Axis,K);
        }
        for(int Slot=3;Slot<16;++Slot)
        {
            if(B.Batch52>=0)B.Batch52=8+16*Axis+Slot;
            for(const auto& T:Peds)if(T.Axis==Axis)
            {
                const FVector R=T.N^Up,A=T.C+T.N*1.68;
                auto Stroke=[&](double X,double Y,double U,double V,double Width,FColor C)
                {
                    const FVector L=A+R*X+Up*Y,Q=A+R*U+Up*V;
                    const FVector W=((Q-L)^T.N).GetSafeNormal()*(.5*Width);
                    B.Quad(L-W,L+W,Q+W,Q-W,C,false,3);
                };
                if(Slot==3)
                {
                    // Walking figure. The two-sided emissive geometry stays
                    // legible from the other side of the intersection.
                    Cylinder(A-R*12.+Up*11.,T.N,3.2,.45,White,3);
                    Stroke(-13,7,-17,-3,6.,White);
                    Stroke(-14,6,-21,3,3.,White);
                    Stroke(-21,4,-23,-1,3.,White);
                    Stroke(-12,6,-7,0,3.,White);
                    Stroke(-17,-2,-22,-14,3.8,White);
                    Stroke(-16,-2,-10,-7,3.8,White);
                    Stroke(-10,-6,-8,-14,3.8,White);
                }
                else if(Slot==4)
                {
                    Stroke(-15,-8,-15,5,14.,Orange);
                    Stroke(-14,-13,-14,-7,9.,Orange);
                    for(int K=0;K<4;++K)
                    {
                        const double X=-20.8+3.95*K;
                        Stroke(X,3.,X,14.-FMath::Abs(K-1)*2.,2.7,Orange);
                    }
                    Stroke(-21,-6,-26,3,3.,Orange);
                    Stroke(-20,-7,-14,-11,4.,Orange);
                }
                else
                {
                    static constexpr int Bits[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
                    const int Segments=Bits[Slot==5?1:Slot-6];
                    const double X=Slot==5?7.5:22.;
                    for(int I=0;I<7;++I)if(Segments&(1<<I))
                    {
                        if(I==0||I==3||I==6)
                        {
                            const double H=I==0?10.:I==3?-10.:0.;
                            Stroke(X-4.6,H,X+4.6,H,2.15,Orange);
                        }
                        else
                        {
                            const double U=X+(I<3?5.:-5.);
                            const double H=I==1||I==5?5.:-5.;
                            Stroke(U,H-4.2,U,H+4.2,2.15,Orange);
                        }
                    }
                }
            }
            Seal(Axis,Slot);
        }
    }
    Faces.Tick(Game->GetWorld()->GetTimeSeconds());
    if(Amsterdam)return;
    if(Campus){
        UE_LOG(LogTemp,Display,TEXT("Signals51 masts=%d luminaire=%d roadway=%d walk=%d cycle=60"),MastCount,LampCount,Heads.Num(),Peds.Num());
    }else{
        UE_LOG(LogTemp,Display,TEXT("Signals50 masts=%d luminaire=%d roadway=%d walk=%d cycle=60"),MastCount,LampCount,Heads.Num(),Peds.Num());
    }
}

inline void Signals50(FBuilder& B,const FSurveyRoads& Roads,ACampusGameMode* Game,FSignalFaces50& Faces)
{
    auto Place=[](auto Foot,auto Mast,auto Lamp,auto Signs,auto,auto Arm,auto SideHead,auto Ped)
    {
        const FVector Up(0,0,1),North(1,0,0),East(0,1,0);
        const FVector NW=Foot(-48233,-15834),NE=Foot(-48234,-12425);
        const FVector SW=Foot(-50290,-15802),SE=Foot(-49978,-12486);
        const FVector IslandN=Foot(-48070,-14153),IslandS=Foot(-50065,-14177);
        const FVector Side=Foot(-49940,-11947);
        for(const auto& P:{NW,NE,SW,IslandS,Side})Mast(P,822.);
        Mast(IslandN,614.);
        Mast(SE,410.,true);
        Lamp(NW,-North,242.,1026.);
        Lamp(NE,-East,250.,1021.);
        Lamp(SW,East,236.,1030.);
        Lamp(IslandS,North,218.,1022.);
        Lamp(Side,North,244.,1014.);
        Signs(NW,-North,East,369.);
        Signs(NE,-North,-East,364.);
        Signs(SW,North,East,362.);
        Signs(SE,North,-East,356.);

        Arm(NE,NE-East*638.+Up*561.,-North);
        Arm(SW,SW+East*643.+Up*570.,North);
        Arm(IslandN,IslandN+FVector(-473,476,559),-North);
        Arm(IslandS,IslandS+FVector(511,-408,559),North);
        SideHead(NW,East,-North);
        SideHead(IslandN,East,-North);
        SideHead(IslandS,-East,North);
        SideHead(Side,-East,North);

        for(double D:{-1.,1.})
        {
            const FVector West=D>0?SW:NW,Right=D>0?SE:NE,Median=D>0?IslandS:IslandN;
            Ped(West,North*D,-East);
            Ped(West,East,-North*D);
            Ped(Right,North*D,East);
            Ped(Right,-East,-North*D);
            Ped(Median,-East,-North*D);
            Ped(Median,East,North*D);
        }
    };
    BuildSignalSet50(B,Roads,Game,Faces,Place,false);
}
