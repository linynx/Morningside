#pragma once

// Class of 1885 memorial (College Walk). No sphere since 1946.
// Reference photographs, not textures:
// https://eventmanagement.columbia.edu/content/sundial
// https://news.columbia.edu/news/6-iconic-inscriptions-columbias-morningside-campus-you-should-know
// https://cfiles.xdf.cn/content/image/article/8afa5b8d702f4419a5aaded4634c64a1.jpg
// Source scan fixes the centre and crown. Ring proportions, plates and figures
// below are photo fits. Neither the small reliefs nor the dial are facsimiles.
namespace
{
struct FDial47
{
    AActor* Site;
    bool Active=false;
    enum EPart { Body, Patina, Edge, Recess, Rubbed, NParts };
    UMaterialInterface* Surface[NParts]={};
    FProcMeshSection Parts[NParts];
    static constexpr double Tau=6.283185307179586;
    static constexpr double Crown=189.7, Seat=148.4, Radius=133., Base=204.;
    const FVector Up=FVector::UpVector, South=-FVector::XAxisVector;
    const FColor Rose{162,131,119}, Light{192,165,146}, Foot{109,88,82};
    int32 Letters=0;

    // Only replace the known two collision batches and eight ornaments.
    // With older or differently georeferenced exports keep the original intact.
    static bool Compatible(const RValue& Entries)
    {
        if(!Entries.IsArray())return false;
        struct FRecord {const TCHAR* Mat; int32 Verts, Tris; bool Solid;};
        const FRecord Expected[]={
            {TEXT("Axial granite"),256,504,true}, {TEXT("Stony rose"),256,504,true},
            {TEXT("Shade"),288,288,false}, {TEXT("Stony rose"),720,860,false},
            {TEXT("Jura edge"),288,288,false}, {TEXT("Axial granite"),288,288,false},
            {TEXT("Plaque Bronze"),592,888,false}, {TEXT("Warm patina"),144,236,false},
            {TEXT("Relief gold"),3957,3895,false}, {TEXT("Brass"),1648,2904,false}
        };
        int32 Mask=0;
        for(const RValue& M:Entries.GetArray())
        {
            if(!M.IsObject()||Field(M,"name")!=TEXT("Ground • Sundial"))continue;
            if(!M.HasMember("vertices")||!M.HasMember("indices")||!M.HasMember("collision")
               ||!M["collision"].IsBool())return false;
            const auto& V=M["vertices"];
            const auto& I=M["indices"];
            if(!V.IsArray()||!I.IsArray())return false;
            const bool Solid=M["collision"].GetBool();
            int32 Id=0;
            while(Id<10 && (Field(M,"material")!=Expected[Id].Mat || Solid!=Expected[Id].Solid))++Id;
            if(Id==10||(Mask&(1<<Id))||int32(V.Size())!=Expected[Id].Verts*3
               ||int32(I.Size())!=Expected[Id].Tris*3)return false;
            Mask|=1<<Id;
            for(unsigned J=0;J<V.Size();J+=3)
            {
                if(!V[J].IsNumber()||!V[J+1].IsNumber()||!V[J+2].IsNumber())return false;
                const double E=V[J].GetDouble()+.31, N=V[J+1].GetDouble()+19.16, Z=V[J+2].GetDouble();
                if(E*E+N*N>2.06*2.06 || Z<.339 || Z>1.914)return false;
            }
        }
        return Mask==1023;
    }

    FDial47(AActor* InSite,bool Enabled,const TMap<FString, FCampusSurface>& Materials,const RValue& Entries)
        : Site(InSite)
    {
        if(!Enabled||!Compatible(Entries)||!Materials.Contains(TEXT("Plaque Bronze")))return;
        Surface[Body]=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Mineral46.M_Mineral46"));
        if(!Surface[Body])return;
        const FColor Shades[]={{72,119,107},{113,149,127},{38,43,40},{161,145,107}};
        for(int32 K=Patina;K<NParts;++K)
        {
            auto* Metal=FCampusSurface::Create(Site,TEXT("Dial bronze"),Shades[K-1]).Shader;
            if(!Metal)return;
            Metal->SetScalarParameterValue(TEXT("Metalness"),K==Rubbed?.76f:.36f);
            Metal->SetScalarParameterValue(TEXT("Roughness"),K==Rubbed?.57f:.88f);
            Surface[K]=Metal;
        }
        Active=true;
    }

    template<class T>
    bool Select(const FString& Name,const FString&,bool,T*&) const
    {
        return Active && Name==TEXT("Ground • Sundial");
    }

    static FVector P(double E,double N,double Z) {return {N-1916.,E-31.,Z};}
    static FVector Rad(double A) {return {-FMath::Cos(A),FMath::Sin(A),0.};}
    static FVector At(double A,double R,double Z) {return P(0.,0.,Z)+R*Rad(A);}
    void Tri(EPart Index,FVector A,FVector B,FVector C,const FVector& Face,FColor Col=FColor::White)
    {
        FVector Normal=((C-A)^(B-A)).GetSafeNormal();
        if(Normal.IsNearlyZero())return;
        if((Normal|Face)<0.){Swap(B,C);Normal=-Normal;}
        auto& Section=Parts[Index];
        const FVector Axis=FMath::Abs(Normal.Z)>.8?FVector::YAxisVector:(Normal^Up).GetSafeNormal();
        const FVector U=(Axis-(Axis|Normal)*Normal).GetSafeNormal();
        const FVector V=Normal^U;
        for(const auto& Q:{A,B,C})
        {
            FProcMeshVertex W;
            W.Position=Q;
            W.Normal=Normal;
            W.Tangent=FProcMeshTangent(U,false);
            W.Color=FLinearColor::FromSRGBColor(Col).ToFColor(false);
            W.UV0=FVector2D(Q|U,Q|V)*.01;
            W.UV1=W.UV0;
            W.UV2=FVector2D(2.,Q.Z*.01);
            Section.SectionLocalBox+=Q;
            Section.ProcIndexBuffer.Add(Section.ProcVertexBuffer.Add(W));
        }
    }
    void Quad(EPart Index,FVector A,FVector B,FVector C,FVector D,const FVector& Face,FColor Col=FColor::White)
    {
        Tri(Index,A,B,C,Face,Col);Tri(Index,A,C,D,Face,Col);
    }

    // Low-profile, bevelled raised strokes. Width and height in centimetres.
    void Line(EPart Index,FVector A,FVector B,FVector Normal,double Width,double Lift=.10)
    {
        if((B-A).SizeSquared()<.0001)return;
        const FVector Across=((B-A)^Normal).GetSafeNormal()*(Width*.5);
        const FVector Tip=Normal*Lift;
        const FVector Cap=.63*Across;
        Quad(Index,A+Cap+Tip,A-Cap+Tip,B-Cap+Tip,B+Cap+Tip,Normal);
        for(double S:{-1.,1.})
            Quad(Index,A+S*Across,B+S*Across,B+S*Cap+Tip,A+S*Cap+Tip,Normal);
    }

    // The southern tablet is rectangular, not a continuation of the cylinder.
    // Two courses sit across the existing six treads. Their northern edge
    // meets College Walk, leaving both approaches to the steps clear.
    void Foundation()
    {
        auto Course=[&](double W,double SouthEdge,double NorthEdge,double Lo,double Hi,FColor Tone)
        {
            for(double S:{1.,-1.})
            {
                const double N=S>0?NorthEdge:SouthEdge;
                Quad(Body,P(-W,N,Lo),P(W,N,Lo),P(W,N,Hi),P(-W,N,Hi),-South*S,Tone);
                Quad(Body,P(W*S,SouthEdge,Lo),P(W*S,NorthEdge,Lo),
                     P(W*S,NorthEdge,Hi),P(W*S,SouthEdge,Hi),FVector::YAxisVector*S,Tone);
            }
            Quad(Body,P(-W,SouthEdge,Hi),P(W,SouthEdge,Hi),P(W,NorthEdge,Hi),P(-W,NorthEdge,Hi),Up,Tone);
        };
        Course(249.,-242.,211.,34.,66.5,Foot);
        Course(247.,-241.,210.,66.5,67.5, {70,60,53});
        Course(248.,-241.,210.,67.5,125.2,{149,126,117});

        constexpr int32 Seg=144;
        for(int32 I=0;I<Seg;++I)
        {
            const double A=Tau*I/Seg,B=Tau*(I+1)/Seg;
            auto Band=[&](double R0,double Z0,double R1,double Z1,FColor Tone)
            {
                Quad(Body,At(A,R0,Z0),At(B,R0,Z0),At(B,R1,Z1),At(A,R1,Z1),
                     Rad(.5*(A+B))*(Z1-Z0)+Up*(R0-R1),Tone);
            };
            Band(Base-1.,125.2,Base,126.2,Foot);
            Band(Base,126.2,Base,Seat-.65,Rose);
            Band(Base,Seat-.65,Base-.65,Seat,Light);
            Band(Base-.65,Seat,Radius,Seat,{172,144,127});
            Band(Radius,Seat,Radius,Seat+1.4,Foot);
            Band(Radius,Seat+1.4,Radius,Crown-.85,Rose);
            Band(Radius,Crown-.85,Radius-.85,Crown,Light);
            Band(Radius-.85,Crown,56.,Crown,{168,145,131});
            Band(56.,Crown,55.45,Crown,Foot);
            Tri(Body,At(A,55.45,Crown),At(B,55.45,Crown),P(0.,0.,Crown),Up,Light);
            if(I%18==9)
            {
                Line(Recess,At(A,Base+.06,126.2),At(A,Base+.06,Seat-.65),Rad(A),.55);
                Line(Recess,At(A,Radius,Seat+.06),At(A,Base-.65,Seat+.06),Up,.55);
            }
        }
        Line(Recess,P(0.,-55.,Crown+.04),P(0.,55.,Crown+.04),Up,.39);
    }

    // Coordinates on a 7 by 9 inscription grid. Each pair describes a node,
    // spaces raise the pen. Only glyphs visible in the two inscriptions occur.
    static const char* Glyph(TCHAR C)
    {
        switch(C)
        {
        case 'A':return "003860 1353 0010 5060";
        case 'B':return "00084867665404 445362514000";
        case 'C':return "675848281706021120405061";
        case 'D':return "000838576662514000";
        case 'E':return "68080060 0454";
        case 'F':return "680800 0454";
        case 'G':return "67582817060211204051626434";
        case 'H':return "0008 0464 6068";
        case 'I':return "1050 3038 1858";
        case 'J':return "286858525140201102";
        case 'L':return "080060";
        case 'M':return "0008336860";
        case 'N':return "00086068";
        case 'O':return "06021120405162665748281706";
        case 'P':return "00084867665404";
        case 'R':return "00084867665404 3460";
        case 'S':return "6758281706051454636251402001";
        case 'T':return "0868 3830";
        case 'U':return "0802112040516268";
        case 'V':return "083068";
        case 'W':return "0810355068";
        case 'X':return "0860 0068";
        case 'Y':return "083468 3430";
        case '1':return "163830 1050";
        case '5':return "6808041555636251402001";
        case '8':return "1444556657482817060514445362514020110214";
        case '9':return "66574828170605142444666251402001";
        case '0':return "06021120405162665748281706";
        default:return "";
        }
    }
    void Row(const TCHAR* Words,double W,double H,double Y,bool Top)
    {
        const int32 Length=FCString::Strlen(Words);
        const double Cell=W/Length;
        const FVector Face=Top?Up:South;
        for(int32 I=0;I<Length;++I)
        {
            const char* Path=Glyph(Words[I]);
            if(*Path)++Letters;
            FVector Last=FVector::ZeroVector;
            bool Touch=false;
            while(*Path)
            {
                if(*Path==' '){++Path;Touch=false;continue;}
                const double X=-W*.5+Cell*(I+.5+(Path[0]-'3')*.125);
                const double Z=Y+H*(Path[1]-'4')*.125;
                const FVector Next=Top ? P(X,Z,Crown+.41):P(X,-241.15,Z);
                if(Touch)Line(Top?Recess:Patina,Last,Next,Face,H*.127,Top?.103:.20);
                Last=Next;Touch=true;Path+=2;
            }
        }
    }

    void Motto()
    {
        Row(TEXT("PRESENTED BY"),95.,7.9,111.,false);
        Row(TEXT("THE CLASS OF 1885 COLUMBIA COLLEGE"),244.,7.9,100.,false);
        Row(TEXT("ON THEIR TWENTY FIFTH ANNIVERSARY"),244.,7.9,89.,false);
        Row(TEXT("JUNE 1 1910"),91.,7.9,78.,false);

        const double Z=Crown+.32;
        auto Rim=[&](double T,double V)
        {
            return P(T*(23.2-5.2*V),-117.+37.*V+1.4*T*T,Z);
        };
        for(int32 J=0;J<18;++J)
        {
            const double A=(J-9.)/9., B=(J-8.)/9.;
            Quad(Patina,Rim(A,0.),Rim(A,1.),Rim(B,1.),Rim(B,0.),Up);
            for(double V:{0.,1.})Line(Rubbed,Rim(A,V),Rim(B,V),Up,.87,.24);
        }
        Row(TEXT("HORAM"),32.,6.3,-87.3,true);
        Row(TEXT("EXPECTA"),38.,6.3,-98.1,true);
        Row(TEXT("VENIET"),34.,6.3,-109.,true);

        for(double S:{-1.,1.})
        {
            Line(Rubbed,Rim(S,0.),Rim(S,1.),Up,.87,.24);
            auto Moon=[&](double A,double R)
            {
                return P(S*(40.-R*FMath::Sin(A)-6.7*FMath::Cos(A)),
                         -95.+19.*FMath::Cos(A),Z);
            };
            for(int32 K=0;K<32;++K)
            {
                const double A=K*Tau/64.,B=(K+1)*Tau/64.;
                Quad(Patina,Moon(A,16.),Moon(A,10.),Moon(B,10.),Moon(B,16.),Up);
                for(double R:{10.,16.})
                    Line(Edge,Moon(A,R),Moon(B,R),Up,.56,.18);
            }
            for(int32 J=0;J<2;++J)
            {
                const FVector C=P(S*(27.-5.5*J),-110.+29.*J,Z+.11);
                auto Ray=[&](int32 K)
                {
                    const double R=(K%2?.98:2.97)*(J?.72:1.);
                    return C+R*Rad(K*Tau/8.);
                };
                for(int32 K=0;K<8;++K)Tri(Edge,C+.53*Up,Ray(K),Ray(K+1),Up);
            }
            Tri(Rubbed,P(17.2*S,-109.8,Z+.09),P(17.3*S,-108.,Z+.09),P(19.7*S,-109.5,Z+.09),Up);
        }
    }

    // East and west time plates. Twelve concentric arcs on each, following the
    // period description in the New York Tribune, May 27, 1914. The fine dots
    // suggest the dated bores, they do not calculate solar time.
    void Plates()
    {
        for(double S:{-1.,1.})
        {
            auto Arc=[&](double A,double R,double Sink)
            {
                return P(S*R*FMath::Cos(A),R*FMath::Sin(A),Crown+.23+Sink);
            };
            for(int32 J=0;J<46;++J)
            {
                const double A=-.72+.035*J,B=A+.035;
                Quad(Patina,Arc(A,86.,0.),Arc(B,86.,0.),Arc(B,116.,0.),Arc(A,116.,0.),Up);
                for(double R:{86.,116.})Line(Edge,Arc(A,R,0.),Arc(B,R,0.),Up,.48,.13);
                for(int32 I=0;I<12;++I)
                {
                    const double R=88.6+I*2.22;
                    const double H=J*.035;
                    if(H>=.035*(I%4) && H<1.60-.035*(I%3))
                    {
                        Quad(Recess,Arc(A,R-.085,.061),Arc(B,R-.085,.061),
                             Arc(B,R+.085,.061),Arc(A,R+.085,.061),Up);
                        if((J+I)%3==0)
                            Quad(Recess,Arc(A,R-.39,.075),Arc(A+.007,R-.39,.075),
                                 Arc(A+.007,R+.39,.075),Arc(A,R+.39,.075),Up);
                    }
                }
            }
            for(double A:{-.72,.89})Line(Edge,Arc(A,86.,0.),Arc(A,116.,0.),Up,.53,.14);
        }
    }

    void Hours()
    {
        // Alternating round and figured bronzes. Project the reliefs onto the
        // curved drum; the original sketch used twelve flat rectangular badges.
        for(int32 I=0;I<24;++I)
        {
            const double A=Tau*I/24.;
            const FVector Face=Rad(A);
            auto Q=[&](double X,double H,double Relief)
            {
                return At(A+X/Radius,Radius+Relief,169.7+H);
            };
            auto Disk=[&](double X,double H,double R,double Lift,int32 Count)
            {
                for(int32 J=0;J<Count;++J)
                {
                    auto Ring=[&](int32 K,double D,double L)
                    {
                        const double B=Tau*K/Count;
                        return Q(X+D*R*FMath::Cos(B),H+D*R*FMath::Sin(B),L);
                    };
                    Quad(Recess,Ring(J,1.,.09),Ring(J+1,1.,.09),
                         Ring(J+1,.91,Lift),Ring(J,.91,Lift),Face);
                    Tri(Patina,Ring(J,.91,Lift),Ring(J+1,.91,Lift),Q(X,H,Lift+.57),Face);
                }
            };
            if(I%2)
            {
                Disk(0.,0.,8.4,.76,32);
                for(int32 J=0;J<12;++J)
                {
                    auto Ray=[&](double R,double K)
                    {
                        const double B=Tau*(J+K)/12.;
                        return Q(R*FMath::Cos(B),R*FMath::Sin(B),1.56);
                    };
                    const FVector Tip=Ray(6.95,0.);
                    Tri(Edge,Tip,Ray(3.75,-.46),Ray(3.75,.46),Face);
                }
                Disk(0.,0.,3.82,1.86,16);
            }
            else
            {
                // Simplified contours only; do not assign subjects to the
                // silhouettes obscured in the reference photographs.
                const double Spread=I%6==0?1.:.88;
                Disk(0.,6.85,2.99,1.43,14);
                Disk(0.,.13,4.92,1.6,16);
                for(double S:{-1.,1.})
                {
                    const double D=S*Spread;
                    const double H=I%8==4?6.2:8.;
                    Quad(Recess,Q(0.,-7.,.55),Q(D*8.2,-9.,.55),Q(D*11.,H,.55),Q(0.,3.,.55),Face);
                    for(int32 J=0;J<4;++J)
                    {
                        const double Z=H-J*2.56;
                        Quad(Patina,Q(1.2*D,Z-4.82,1.2),Q((11.-J)*D,Z-1.3,1.26),
                             Q((11.2-J)*D,Z+.82,1.56),Q(D*1.4,Z-2.,1.58),Face);
                        Line(Edge,Q(1.2*D,Z-2.,1.69),Q((11.2-J)*D,Z+.82,1.69),Face,.62,.24);
                    }
                    Disk(D*4.7,-4.8,4.,1.1,14);
                    Line(Edge,Q(D,-2.5,2.1),Q(D*6.,-8.,2.13),Face,1.65,.42);
                }
                Line(Patina,Q(-8.7,-9.4,1.4),Q(8.7,-9.4,1.4),Face,1.85,.4);
            }
        }
    }

    void Finish()
    {
        if(!Active)return;
        Foundation();
        Motto();
        Plates();
        Hours();
        int32 Count=0;
        for(int32 I=Body;I<NParts;++I)
        {
            auto* Mesh=NewObject<UProceduralMeshComponent>(Site);
            Mesh->SetMobility(EComponentMobility::Static);
            Mesh->SetupAttachment(Site->GetRootComponent());
            Mesh->bUseComplexAsSimpleCollision=true;
            Mesh->bUseAsyncCooking=false;
            Mesh->SetCanEverAffectNavigation(false);
            Mesh->SetCollisionProfileName(I==Body?TEXT("BlockAll"):TEXT("NoCollision"));
            Mesh->SetCastShadow(I==Body);
            Parts[I].bEnableCollision=I==Body;
            Mesh->SetMaterial(0,Surface[I]);
            Mesh->SetProcMeshSection(0,Parts[I]);
            Mesh->RegisterComponent();
            Count+=Parts[I].ProcIndexBuffer.Num()/3;
        }
        UE_LOG(LogTemp,Display,TEXT("Dial47 bronze=24 plates=2 letters=%d triangles=%d solid=%d top=%.1f"),
               Letters,Count,Parts[Body].ProcIndexBuffer.Num()/3,Crown);
    }
};
}
