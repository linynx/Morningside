// 600 West 116th Street / The Rexor. NYC OTI footprint 151183. Original
// architect G. Ajello, 1911-12. LPC LP-2584 pp.142-143 describes the twelve
// storeys, rustication, terracotta hoods and removal of the historic cornice.
// Storefront proportions informed by the LPC 2017-05-23 2957 Broadway sheets.
// Roof and tank use 2017 first returns in the district's vertical datum.
// Openings and sculptural trim are interpretations. No apartments or shops
// are accessible behind the closed fronts. All coordinates in world cm.
inline bool ReplaceWestBank51(const FVector& A,const FVector& B,const FVector& C)
{
    auto InLot=[](const FVector& P)
    {
        return P.X>=-4800.&&P.X<=-1743.&&P.Y>=-19148.&&P.Y<=-16395.;
    };
    if(!InLot(A)||!InLot(B)||!InLot(C))return false;
    // Preserve 601 W 115's 38.24 m party-wall faces and its rear glazing.
    if(FMath::Abs(FMath::Max3(A.Z,B.Z,C.Z)-3824.)<.5)return false;
    return FMath::Max3(A.X,B.X,C.X)>=-4725.||FMath::Max3(A.Y,B.Y,C.Y)>=-17570.;
}

namespace Rexor51
{
using FFront=BroadwayFront50::FWall;
static const FColor Cream(221,207,176),Stone(195,175,147),Band(178,157,128),
    Salt(218,208,186),Reveal(68,60,55),Grout(139,122,103),Bronze(59,54,44),
    Iron(35,38,37),White(243,238,219),Filament(254,204,125),Shadow(27,30,33);

inline void Body(FBuilder& B,const TArray<FVector>& Plan)
{
    const FVector Low(0,0,-651),High(0,0,3948);
    constexpr int Tri[][3]={{3,1,2},{3,4,5},{6,7,8},{9,10,11},{1,3,0},
                           {6,8,9},{5,11,0},{0,3,5},{5,6,9},{11,5,9}};
    for(const auto& Face:Tri)
        B.Face(Plan[Face[0]]+High,Plan[Face[1]]+High,Plan[Face[2]]+High,
               nullptr,FColor(127,124,117),1,5);
    for(int K=0;K<Plan.Num();++K)
    {
        const FVector P=Plan[K],Q=Plan[(K+1)%Plan.Num()];
        const FFront W(B,P,Q);
        const bool Street=K==0||K==11;
        B.Quad(P+Low,Q+Low,Q+High,P+High,Street?Salt:FColor(157,129,106),true,7);
        W.Rail(W.W*.5,3986.,7.,W.W+5.,84.,26.,Stone,5);
        W.Rail(W.W*.5,4029.,12.,W.W+5.,10.,37.,Cream,5);
        if(!Street&&W.W>250.&&K!=10)
        {
            const int Count=FMath::Max(1,int(W.W/286.));
            for(int J=0;J<Count;++J)
            {
                const double X=(J+.5)*W.W/Count;
                for(int I=0;I<11;++I)
                {
                    const double Z=530.+I*322.;
                    W.Flat(X,Z,1.,115.,189.,Reveal);
                    W.Flat(X,Z,2.,102.,177.,(J+I*3+K)%11==0?FColor(174,138,94):FColor(62,71,73),2);
                    W.Flat(X,Z,3.,106.,7.,Bronze,1);
                    W.Rail(X,Z-97.,13.,127.,10.,14.,Stone,5);
                }
            }
        }
    }
    // Two irregular rooftop levels. Keep the light well on the west side.
    auto Cap=[&](double X0,double X1,double Y0,double Y1,double H)
    {
        B.Box({(X0+X1)*.5,(Y0+Y1)*.5,(3946.+H)*.5},{X1-X0,Y1-Y0,H-3946.},Band,true,7);
        B.Box({(X0+X1)*.5,(Y0+Y1)*.5,H},{X1-X0+11,Y1-Y0+11,14.},Grout,false,5);
    };
    Cap(-3108.,-2835.,-18142.,-17258.,4254.);
    Cap(-3316.,-3108.,-17737.,-17257.,4246.);
    Cap(-2835.,-2593.,-17938.,-17658.,4250.);
    Cap(-3332.,-3086.,-17361.,-17134.,4551.);
    Cap(-4494.,-4290.,-18170.,-18083.,4158.);
    Cap(-2858.,-2720.,-18569.,-18421.,4134.);
    // Timber staves and iron hoops of the water tank on the rear wing.
    const FVector C(-3868.,-18204.,0.);
    const FVector Up=FVector::UpVector;
    for(double SX:{-1.,1.})for(double SY:{-1.,1.})
    {
        FVector L=C+FVector(SX*155.,SY*155.,0.);
        B.Box(L+Up*4135.,{22,22,376},Bronze,false,1);
        B.Rod(L+Up*3952.,L+FVector(-310*SX,0,0)+Up*4312.,5.,Bronze,false,1,5);
        B.Rod(L+Up*3952.,L+FVector(0,-310*SY,0)+Up*4312.,5.,Bronze,false,1,5);
    }
    B.Box(C+Up*4319.,{439,439,26},Bronze,false,1);
    for(int I=0;I<36;++I)
    {
        auto Ring=[&](int J,double Z,double Radius=198.)
        {
            return C+FVector(FMath::Cos(J*UE_DOUBLE_TWO_PI/36.)*Radius,
                              FMath::Sin(J*UE_DOUBLE_TWO_PI/36.)*Radius,Z);
        };
        const FColor Plank=I%3==0?FColor(139,107,77):FColor(120,93,73);
        B.Quad(Ring(I,4330.),Ring(I,4796.),Ring(I+1,4796.),Ring(I+1,4330.),Plank);
        B.Face(Ring(I,4796.,217.),C+Up*4903.,Ring(I+1,4796.,217.),nullptr,Iron,0,1);
        for(double Height:{4341.,4385.,4454.,4545.,4653.,4767.})
            B.Quad(Ring(I,Height,201.),Ring(I,Height+5.,201.),Ring(I+1,Height+5.,201.),
                   Ring(I+1,Height,201.),Iron,false,1);
    }
}

// Set UVs exactly as the time-dependent district window material expects.
inline void Mirror(const FFront& W,double X,double Z,double Width,double Height,int Code)
{
    const double U=Width*.5,V=Height*.5;
    W.B.Glass49(W.P(X-U,Z-V,8.),W.P(X+U,Z-V,8.),W.P(X+U,Z+V,8.),W.P(X-U,Z+V,8.));
    auto& Buffer=W.B.Parts[4].ProcVertexBuffer;
    if(Buffer.Num()<4)return;
    const bool North=FMath::Abs(W.N.X)>.5;
    for(int J=0;J<4;++J)
    {
        auto& Vertex=Buffer[Buffer.Num()-4+J];
        Vertex.UV1=FVector2D(((J==1||J==2)!=North)?1.:0.,J<2?0.:1.);
        Vertex.UV2=FVector2D(FMath::Frac(Code*.726958),North?1.:2.);
    }
}

inline void Arch(const FFront& W,double X,double Z,double Radius)
{
    auto At=[&](double T,double R,double D)
    {
        return W.P(X+FMath::Cos(T)*R,Z+FMath::Sin(T)*R,D);
    };
    for(int J=0;J<13;++J)
    {
        const double T=UE_DOUBLE_PI*J/13.,U=UE_DOUBLE_PI*(J+1)/13.;
        const double Crown=Radius+(J==6?44.:27.);
        const double Front=J==6?43.:31.;
        W.B.Face(W.P(X,Z,6.),At(T,Radius,6.),At(U,Radius,6.),nullptr,FColor(52,63,64),0,2);
        W.B.Quad(At(T,Radius-4.,15.),At(T,Radius+2.,15.),At(U,Radius+2.,15.),At(U,Radius-4.,15.),Iron,false,1);
        W.B.Quad(At(T+.007,Radius+3.,Front),At(T+.007,Crown,Front),
                 At(U-.007,Crown,Front),At(U-.007,Radius+3.,Front),J%3?Cream:Stone,false,5);
        W.B.Quad(At(T,Radius+3.,7.),At(T,Radius+3.,Front),At(U,Radius+3.,Front),At(U,Radius+3.,7.),Grout,false,5);
        W.B.Quad(At(T,Crown,Front),At(T,Crown,0.),At(U,Crown,0.),At(U,Crown,Front),Band,false,5);
        if(J%3==0&&J>0)W.B.Rod(W.P(X,Z,11.),At(T,Radius,11.),1.8,Bronze,false,1,5);
    }
}

inline void Bracket(const FFront& W,double X,double Z,double Depth)
{
    W.Rail(X,Z-21.,Depth-5.,24.,14.,Depth-5.,Cream,5);
    W.Rail(X,Z-42.,Depth*.68,18.,30.,Depth*.68,Stone,5);
    W.Rail(X,Z-58.,Depth*.49,13.,12.,Depth*.49,Band,5);
}

inline void Window(const FFront& W,double X,double Z,double L,int Floor,int Bay)
{
    const double H=Floor==10?154.:187.;
    const int Id=Bay*137+Floor*431+Floor*Bay*57+Bay*Bay*31;
    const uint8 Shade=uint8(42+(Id%13)*3);
    const double Half=L*.5;
    const FColor Frame=Id%8?FColor(76,76,69):FColor(140,136,123);
    W.Flat(X,Z,1.,L+20.,H+17.,Reveal);
    W.Flat(X,Z,2.,L,H,FColor(Shade-6,Shade+4,Shade+9),2);
    if(Id%4!=0)
    {
        const double Drop=(Id%8+1)*11.;
        W.Flat(X,Z+(H-Drop)*.5,4.,L,Drop,Id%3?FColor(146,140,122):FColor(181,173,148));
        W.Flat(X,Z+H*.5-Drop,5.,L,3.,Band);
    }
    Mirror(W,X,Z,L,H,Id);
    for(double S:{-1.,1.})
    {
        W.Rail(X+S*(Half+2.),Z,14.,7.,H+8.,13.,Frame,1);
        W.Rail(X,Z+S*H*.5,14.,L,5.,11.,Frame,1);
    }
    W.Flat(X,Z+5.,15.,L,7.,Frame,1);
    if(L>132.)W.Rail(X,Z,16.,9.,H,9.,Frame,1);
    W.Rail(X,Z-H*.5-9.,30.,L+32.,14.,30.,Cream,5);
    if(Floor==10)
    {
        Arch(W,X,Z+H*.5,Half);
        for(double S:{-1.,1.})
        {
            W.Rail(X+S*(Half+16.),Z,26.,20.,H,25.,Stone,5);
            W.Rail(X+S*(Half+16.),Z+H*.5-3.,35.,30.,14.,35.,Cream,5);
        }
    }
    const bool Ornate=Floor==0||Floor==2||Floor==8;
    if(Ornate)
    {
        for(double S:{-1.,1.})
        {
            W.Rail(X+S*(Half+11.),Z+3.,23.,12.,H+15.,23.,Cream,5);
            Bracket(W,X+S*(Half-8.),Z-H*.5-1.,32.);
        }
        W.Rail(X,Z+H*.5+14.,24.,L+37.,17.,24.,Stone,5);
        W.Rail(X,Z+H*.5+28.,38.,L+49.,11.,38.,Cream,5);
        W.Rail(X,Z+H*.5+26.,47.,30.,36.,33.,Band,5);
        W.Rail(X,Z+H*.5+30.,50.,21.,21.,10.,Cream,5);
    }
    else if(Floor==1||Floor==9)
    {
        W.Rail(X,Z-141.,17.,L+12.,54.,17.,Stone,5);
        W.Flat(X,Z-141.,18.,L-6.,39.,Grout,5);
        W.Flat(X,Z-141.,19.,L-16.,31.,Cream,5);
    }
    if((Floor==7||Floor==9)&&Bay%4==1)
    {
        W.Rail(X,Z-107.,66.,L+47.,20.,66.,Stone,5);
        for(double S:{-1.,1.})Bracket(W,X+Half*S,Z-104.,64.);
        for(int J=-4;J<=4;++J)W.Rail(X+J*(L+26.)/8.,Z-64.,61.,9.,69.,13.,Cream,5);
        W.Rail(X,Z-29.,65.,L+47.,10.,20.,Cream,5);
    }
    else if(Id%9==2&&Floor<9)
    {
        const double Side=Half-32.;
        W.Rail(X+Side,Z-73.,47.,59.,39.,36.,FColor(162,157,141),1);
        for(int J=0;J<7;++J)W.Flat(X+Side,Z-87.+4.5*J,48.,50.,2.3,Iron,1);
    }
}

inline void Elevation(const FFront& W,bool Avenue)
{
    // Setbacks between brick piers allow the frames and stone reveals to
    // cast their own shadows. Balcony groups flank the center bays.
    const int Bays=Avenue?13:11;
    const double Width=(W.W-88.)/Bays;
    for(int Floor=0;Floor<11;++Floor)
    {
        const double Sill=432.+322.*Floor;
        const double Z=Sill+(Floor==10?77.:93.5);
        for(int K=0;K<Bays;++K)
        {
            const double X=44.+Width*(K+.5);
            const int Group=FMath::Min(K,Bays-K-1);
            const double L=Group==0||Group==2||Group==Bays/2?149.:108.;
            const double Face=Floor==10?28.:19.;
            for(double Sign:{-1.,1.})
                W.Rail(X+Sign*(L+Width)*.25,Z,Face,(Width-L)*.5-5.,316.,Face,
                       Floor==0||Floor==10?Stone:Salt,Floor==0||Floor==10?5:7);
            if(Floor<10)
            {
                W.Rail(X,Z+125.,Face,L+10.,56.,Face,Salt,7);
                W.Rail(X,Z-134.,Face,L+10.,49.,Face,Salt,7);
            }
            Window(W,X,Z,L,Floor,K);
        }
    }
    for(double X:{22.,W.W-22.})W.Rail(X,2145.,19.,44.,3525.,19.,Salt,7);
    for(double Level:{353.,678.,1028.,1990.,2635.,3270.,3600.,3926.})
    {
        const bool Deep=Level==353.||Level==1028.||Level==3270.;
        W.Rail(W.W*.5,Level-10.,32.,W.W+34.,Deep?36.:19.,32.,Stone,5);
        W.Rail(W.W*.5,Level+13.,Deep?52.:39.,W.W+60.,12.,Deep?52.:39.,Cream,5);
        if(Deep)W.Rail(W.W*.5,Level-30.,44.,W.W+47.,10.,44.,Band,5);
    }
    for(double Level:{350.,1011.,3255.})
        for(int J=0;J<Bays*3;++J)
            W.Rail(44.+(J+.5)*Width/3.,Level-31.,48.,20.,23.,22.,Cream,5);
    // Rusticated plinth. Individual store bays sit forward of the joints.
    W.Rail(W.W*.5,-1.,5.,W.W,695.,6.,Grout,5);
    for(int J=0;J<16;++J)
    {
        const double Z=304.-43.*J;
        const double Offset=(J%2)*72.;
        for(double Left=-Offset;Left<W.W;Left+=144.)
        {
            const double A=FMath::Max(0.,Left),D=FMath::Min(W.W,Left+144.);
            if(D-A>2.)W.Rail((A+D)*.5,Z,22.,D-A-1.6,41.,17.,J%4?Stone:FColor(198,180,153),5);
        }
    }
}

inline void Entry(const FFront& W,const FSurveyRoads& Roads)
{
    constexpr double X=1360.;
    const FVector P=W.P(X,0.,225.);
    const double Foot=Roads.Height(P.X,P.Y)+8.;
    const double Level=Foot+16.*6;
    for(int J=0;J<6;++J)
    {
        const double Depth=232.-30.*J;
        W.Rail(X,Foot+16.*(J+1)-61.,Depth,412.,122.,Depth,Stone,5,true);
        W.Rail(X,Foot+16.*(J+1)-3.,Depth+2.,412.,6.,13.,Cream,5);
    }
    for(double Side:{-1.,1.})
    {
        const double At=X+Side*183.;
        for(double D:{74.,147.,220.})
        {
            const double H=Level-16.*(D-74.)/30.;
            W.B.Rod(W.P(At,H-9.,D),W.P(At,H+88.,D),3.,Iron,false,1,8);
        }
        for(double H:{31.,85.})
           W.B.Rod(W.P(At,Level+H,74.),W.P(At,Level+H-78.,220.),2.8,Iron,false,1,8);
        W.B.Block(W.P(At,Foot+80.,147.),{147.,8.,161.});
        W.Rail(At,Level+93.,75.,54.,186.,71.,Stone,5);
        W.Rail(At,Level+180.,90.,63.,18.,82.,Cream,5);
        W.Rail(At,Level+203.,86.,47.,28.,69.,Stone,5);
        W.Rail(At,Level+233.,94.,29.,47.,31.,Iron,1);
        W.Rail(At,Level+234.,98.,22.,35.,9.,Filament,3);
        W.Rail(At,Level+260.,99.,42.,8.,46.,Bronze,1);
    }
    W.Rail(X,Level+155.,28.,288.,310.,15.,Shadow,1);
    for(double Side:{-1.,1.})
    {
        const double U=X+Side*52.;
        W.Rail(U,Level+104.,40.,102.,208.,16.,Bronze,1);
        W.Pane(U,Level+122.,41.,87.,152.,FColor(57,53,44));
        W.Flat(U,Level+170.,42.,81.,10.,FColor(153,137,109),6);
        W.Rail(U,Level+22.,43.,84.,29.,3.,FColor(112,94,63),1);
        W.Rail(U-Side*35.,Level+101.,52.,5.,51.,14.,FColor(204,161,83),1);
        W.Rail(X+Side*128.,Level+146.,62.,42.,298.,47.,Cream,5);
        W.Rail(X+Side*128.,Level+146.,66.,29.,273.,7.,Band,5);
        for(int K=-2;K<=2;++K)W.Rail(X+Side*128.+K*5.,Level+146.,69.,3.,260.,7.,Cream,5);
        for(double H:{13.,269.,282.,302.})
            W.Rail(X+Side*128.,Level+H,78.,H==302.?73.:59.,14.,67.,Stone,5);
    }
    W.Rail(X,Level+213.,44.,212.,9.,18.,Bronze,1);
    W.Pane(X,Level+249.,37.,204.,61.,FColor(51,65,67));
    for(int J=-3;J<=3;++J)W.Flat(X+J*26.,Level+249.,41.,3.,61.,Bronze,1);
    W.Rail(X,Level+286.,44.,215.,9.,21.,Bronze,1);
    W.Rail(X,Level+316.,74.,308.,48.,61.,Stone,5);
    W.Rail(X,Level+319.,77.,132.,40.,10.,Grout,5);
    W.Rail(X,Level+319.,79.,124.,34.,5.,Cream,5);
    W.B.Text(TEXT("600"),W.P(X,Level+316.,80.),W.R,FVector::UpVector,27.,Bronze,98.,1);
    W.Rail(X,Level+352.,92.,351.,19.,80.,Cream,5);
    W.Rail(X,Level+372.,103.,389.,21.,91.,Stone,5);
    for(int J=-7;J<=7;++J)W.Rail(X+20.*J,Level+340.,82.,12.,12.,35.,Band,5);
    for(int J=-7;J<=7;++J)
    {
        const double U=X+J*25.;
        W.Rail(U,Level+399.,51.,23.,29.,39.,J%2?Stone:Cream,5);
    }
}

enum class ELot:uint8 { Shake,Pickup,Paper,Coffee,Print };

inline void Retail(const FFront& W,const FSurveyRoads& Roads,double A,double D,ELot Lot)
{
    const bool Shake=Lot==ELot::Shake||Lot==ELot::Pickup;
    const bool Copy=Lot==ELot::Paper||Lot==ELot::Print;
    const bool Pret=Lot==ELot::Coffee;
    const FVector Front=W.P((A+D)*.5,0.,25.);
    const double Z=Roads.Height(Front.X,Front.Y)+8.;
    const double X=(A+D)*.5,Span=D-A;
    const double Head=Z+294.,Sign=Head+45.;
    const auto Board=Pret?FColor(105,21,36):Lot==ELot::Paper?FColor(19,53,89):
                     Lot==ELot::Print?FColor(236,233,218):Iron;
    const int Count=FMath::Max(3,FMath::RoundToInt(Span/129.));
    const double Pitch=Span/Count;
    const double Screen=Head-Z;
    W.Rail(X,Z+167.,25.,Span,474.,11.,Shadow);
    for(int I=0;I<Count;++I)
    {
        const double U=A+(I+.5)*Pitch;
        const bool Door=I==(Shake?Count-2:Count/2);
        const double Sill=Door?1.:40.;
        W.Flat(U,Z+(Screen+Sill)*.5,27.,Pitch-8.,Screen-Sill,Copy?FColor(107,110,104):FColor(83,69,53),2);
        // Window displays only. Leave the glass line closed to the street.
        for(int K=0;K<4;++K)
        {
            const double V=U+Pitch*(K-1.5)*.21;
            W.Flat(V,Z+251.,29.,Pitch*.18,37.,K%2?FColor(75,69,60):FColor(119,104,78),6);
            W.Flat(V,Z+264.,30.,Pitch*.17,3.,Filament,6);
        }
        if(Copy&&!Door)
        {
            for(int R=0;R<3;++R)
            {
                for(int K=0;K<6;++K)
                {
                    const int Tint=(I*5+R*13+K*32)%9;
                    W.Flat(U+Pitch*(K-2.5)*.148,Z+66.+R*37.,29.,Pitch*.133,21.+Tint,
                          FColor(64+Tint*16,98+Tint*8,157-Tint*11),6);
                }
                W.Flat(U,Z+49.+R*37.,30.,Pitch-8.,7.,White,1);
            }
        }
        else if(!Door)
        {
            W.Flat(U,Z+91.,29.,Pitch-9.,101.,FColor(129,96,61));
            for(int J=-3;J<=3;++J)W.Flat(U+J*Pitch*.117,Z+91.,30.,1.6,101.,Bronze);
            W.Flat(U,Z+141.,31.,Pitch-6.,8.,Bronze);
            if(I%3!=1)
            {
                W.Flat(U,Z+196.,30.,88.,68.,Shadow);
                for(int J=0;J<6;++J)
                    W.Flat(U-12.,Z+216.-8.*J,31.,J%2?39.:49.,2.,Cream,6);
                W.Flat(U+26.,Z+195.,31.,12.,49.,Pret?FColor(180,62,48):FColor(139,177,92),6);
            }
            else
            {
                W.Flat(U,Z+187.,30.,Pitch-9.,84.,FColor(103,92,75),2);
                W.Flat(U,Z+211.,31.,3.,36.,Iron,1);
                W.Flat(U,Z+190.,32.,25.,8.,Bronze,1);
                W.Flat(U,Z+184.,33.,21.,4.,Filament,3);
            }
        }
        W.Rail(U-Pitch*.5,Z+143.,48.,8.,306.,28.,Iron,1);
        W.Rail(U,Z+232.,47.,Pitch,8.,29.,Bronze,1);
        W.Rail(U,Z+Sill,48.,Pitch,10.,28.,Bronze,1);
        W.Flat(U,Z+211.,36.,Pitch-12.,8.,FColor(145,149,134),2);
        W.B.Glass49(W.P(U-Pitch*.5+4.,Z+Sill,37.),W.P(U+Pitch*.5-4.,Z+Sill,37.),
                    W.P(U+Pitch*.5-4.,Head,37.),W.P(U-Pitch*.5+4.,Head,37.));
        if(Door)
        {
            W.Rail(U-Pitch*.33,Z+103.,58.,6.,68.,24.,Cream,1);
            W.Rail(U,Z+18.,45.,Pitch-6.,32.,14.,Iron,1);
            W.Flat(U+Pitch*.17,Z+151.,39.,36.,44.,White);
            W.Flat(U+Pitch*.17,Z+161.,40.,27.,14.,Pret?Board:Iron);
        }
        else W.Rail(U,Z+1.,44.,Pitch,70.,27.,Board,1);
    }
    W.Rail(D,Z+144.,48.,9.,298.,26.,Iron,1);
    W.Rail(X,Sign,49.,Span+7.,89.,30.,Board,1);
    W.Rail(X,Sign+49.,53.,Span+12.,12.,32.,Bronze,1);
    W.Rail(X,Sign-46.,55.,Span+12.,7.,37.,Bronze,1);
    const double Diff=288.-(Sign+56.);
    if(Diff>0.)
    {
        W.Rail(X,Sign+56.+Diff*.5,31.,Span,Diff,14.,Iron);
        for(int K=0;K<Count;++K)
            W.Flat(A+(K+.5)*Pitch,Sign+56.+Diff*.5,32.,Pitch-9.,Diff-6.,FColor(75,72,60),2);
    }
    for(int J=-4;J<=4;++J)
    {
        const double U=X+J*Span/9.;
        W.Rail(U,308.,J==0?42.:32.,Span/9.-2.,J==0?48.:35.,23.,J==0?Cream:Stone,5);
    }
    if(Shake)
    {
        // Shallow charcoal canopy and projecting white fascia lettering.
        const double Rise=Sign+4.;
        W.B.Quad(W.P(A,Rise,121.),W.P(D,Rise,121.),W.P(D,Rise+44.,46.),W.P(A,Rise+44.,46.),Iron,false,1);
        W.Rail(X,Rise-14.,121.,Span,29.,81.,Iron,1);
        W.Rail(X,Rise+25.,122.,Span,51.,25.,Iron,1);
        W.Label(X+43.,Rise+25.,124.,TEXT("SHAKE SHACK"),50.,Span*.7,White);
        W.Label(X,Rise-16.,123.,Lot==ELot::Pickup?TEXT("SHAKES   HOT DOGS   SODA   FLOATS"):
              TEXT("BURGERS   FROZEN CUSTARD   FRIES   SHAKES"),12.,Span-35.,Cream);
        for(double Side:{-1.,1.})
            W.B.Rod(W.P(X+Side*(Span*.5-22.),Rise-26.,120.),W.P(X+Side*(Span*.5-22.),Rise+48.,41.),2.3,Iron,false,1,6);
        // A stack of lit green strips on the projecting fascia.
        for(int K=-2;K<=2;++K)
            W.Rail(X-286.,Rise+26.+10.*K,126.,K%2?56.:46.,4.,8.,FColor(137,205,59),6);
        if(Lot==ELot::Pickup)
        {
            W.Rail(X-106.,Z+121.,68.,199.,10.,48.,Bronze,1);
            W.Label(X-106.,Z+176.,54.,TEXT("PICK UP"),18.,174.,White);
        }
    }
    if(Pret)
    {
        W.Label(X,Sign,54.,TEXT("PRET A MANGER"),42.,Span-163.,White);
        for(double S:{-1.,1.})
        {
            const double U=X+S*(Span*.5-64.);
            for(int K=0;K<5;++K)
            {
                const double T=UE_DOUBLE_TWO_PI*K/5.,R=UE_DOUBLE_TWO_PI*(K+1)/5.;
                const FVector V=W.P(U,Sign,56.);
                auto Ray=[&](double T0,double Radius)
                {
                    return W.P(U+Radius*FMath::Sin(T0),Sign+Radius*FMath::Cos(T0),56.);
                };
                W.B.Quad(V,Ray(R,32.),Ray((T+R)*.5,13.),Ray(T,32.),White,false,6);
            }
        }
    }
    if(Lot==ELot::Paper)
    {
        W.Label(X,Sign+8.,54.,TEXT("IVY LEAGUE STATIONERS"),31.,Span-26.,White);
        W.Label(X,Sign-23.,54.,TEXT("PRINTING    OFFICE   &   ART SUPPLIES"),12.,Span-69.,White);
    }
    if(Lot==ELot::Print)
    {
        auto Label=[&](const TCHAR* Word,double Offset,FColor Hue)
        {
            W.B.Text(Word,W.P(X+Offset,Sign,54.),W.R,FVector::UpVector,51.,Hue,193.,0);
        };
        Label(TEXT("Fed"),-90.,FColor(62,34,117));
        Label(TEXT("Ex"),10.,FColor(231,87,27));
        Label(TEXT("Office"),132.,FColor(79,71,92));
    }
}

inline void Service(const FFront& W,const FSurveyRoads& Roads)
{
    const double X=W.W-136.;
    const FVector P=W.P(X,0.,80.);
    const double Ground=Roads.Height(P.X,P.Y)+8.;
    const double Base=Ground+48.;
    for(int K=0;K<3;++K)
        W.Rail(X,Ground+16.*K-20.,131.-29.*K,175.,72.,131.-29.*K,Stone,5,true);
    W.Rail(X,Base+134.,28.,162.,270.,14.,Reveal,1);
    W.Rail(X,Base+110.,39.,128.,221.,15.,Bronze,1);
    W.Pane(X,Base+136.,41.,105.,142.,FColor(41,54,55));
    W.Rail(X+46.,Base+93.,48.,5.,45.,8.,Stone,1);
    for(double S:{-1.,1.})
    {
        W.Rail(X+S*85.,Base+148.,51.,18.,310.,29.,Cream,5);
        W.B.Rod(W.P(X+S*73.,Base+86.,59.),W.P(X+S*73.,Base+47.,128.),3.,Iron,false,1,6);
        W.B.Rod(W.P(X+S*73.,Base+47.,128.),W.P(X+S*73.,Ground,128.),3.,Iron,false,1,6);
    }
    W.Rail(X,Base+283.,62.,204.,22.,52.,Cream,5);
    W.Rail(X,Base+361.,32.,151.,111.,20.,Iron,1);
    for(int J=-5;J<=5;++J)W.Rail(X,Base+361.+J*9.,39.,140.,5.,7.,Grout,1);
}
}

inline void WestBank51(FBuilder& B,const FSurveyRoads& Roads,UMaterialInterface* Glass)
{
    using namespace Rexor51;
    B.FlushPart(4);
    auto* Previous=B.Glazing;
    if(auto* DistrictGlass=Cast<UMaterialInstanceDynamic>(Glass))B.Glazing=DistrictGlass;
    const TArray<FVector> Plan={
        {-1752,-16413,0},{-1759,-19137,0},{-2922,-19134,0},{-2919,-18144,0},
        {-3109,-18143,0},{-3109,-18087,0},{-3534,-18086,0},{-3536,-18868,0},
        {-4518,-18866,0},{-4514,-17481,0},{-4799,-17481,0},{-4796,-16405,0}
    };
    Body(B,Plan);
    const FFront Avenue(B,Plan[11],Plan[0]),Street(B,Plan[0],Plan[1]);
    Elevation(Avenue,true);
    Elevation(Street,false);
    Entry(Street,Roads);
    Service(Street,Roads);
    B.FlushPart(4);
    B.Glazing=Previous;
    Retail(Street,Roads,59.,1110.,ELot::Pickup);
    Retail(Street,Roads,1613.,2430.,ELot::Print);
    Retail(Avenue,Roads,47.,924.,ELot::Coffee);
    Retail(Avenue,Roads,991.,1855.,ELot::Paper);
    Retail(Avenue,Roads,1919.,Avenue.W-60.,ELot::Shake);
    B.Flush();
    B.Glazing=Previous;
}
