// Included by Campus.cpp beside the RapidJSON helpers. Reuse the measured
// branch endpoints. Street-tree corrections move each complete plant as a unit.
#include "Engine/Texture2D.h"

namespace
{
struct FGarden46
{
    bool ReplacedSprays=false;
    const FSurveyRoads* Paving52=nullptr;
    int32 Grounded52=0,Shifted52=0;

    FGarden46(AActor* Owner,bool Enabled) : Site(Owner)
    {
        if(!Enabled)return;
        auto* Sprig=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Sprig46.M_Sprig46"));
        auto* Blade=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Leaf46.M_Leaf46"));
        auto* Cherry=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Plaza46/T_Cherry46.T_Cherry46"));
        if(!Sprig||!Blade||!Cherry)
        {
            UE_LOG(LogTemp,Warning,TEXT("Garden46 assets missing, retaining the original foliage"));
            return;
        }
        Mats[0]=UMaterialInstanceDynamic::Create(Sprig,Site);
        Mats[1]=UMaterialInstanceDynamic::Create(Sprig,Site);
        Mats[1]->SetTextureParameterValue(TEXT("Sprig"),Cherry);
        Mats[2]=UMaterialInstanceDynamic::Create(Blade,Site);
    }

    bool Prepare(const FString& Name,const FString& Material,TArray<FVector>& P,
                 const RValue& M,UMaterialInstanceDynamic*& Shader)
    {
        Mode=EPart::None;
        if(!Mats[0])return false;
        const bool Block=M.HasMember("collision") && M["collision"].IsBool() && M["collision"].GetBool();
        if(Block && Name==TEXT("Garden • Trunks") && Material==TEXT("Bark") &&
           M.HasMember("trees") && M.HasMember("anchors") && !ReplacedSprays)
        {
            if(Verify(P,M["trees"],M["anchors"]))
            {
                Metadata=&M["trees"];
                MakeCrowns(P,M["trees"],M["anchors"]);
                ReplacedSprays=true;
                Mode=EPart::Stem;
            }
            else UE_LOG(LogTemp,Warning,TEXT("Garden46 tree metadata incompatible, keeping original crowns"));
            return false;
        }
        if(Block)return false;
        if(ReplacedSprays && Name==TEXT("Garden • Trunks") && Material==TEXT("Bark"))
        {
            return Woodwork(P,M["indices"],Shader);
        }
        if(ReplacedSprays && Name==TEXT("Garden • Crowns") && Material.StartsWith(TEXT("Leaf")))
        {
            Retired+=M["indices"].Size()/3;
            return true;
        }
        if(!Name.StartsWith(TEXT("Low garden • ")))return false;
        if(!Material.StartsWith(TEXT("Low foliage ")) && !Material.StartsWith(TEXT("Low shoots ")) &&
           !Material.StartsWith(TEXT("Low broad grass ")))return false;
        const int32 Tone=FMath::Clamp(FCString::Atoi(*Material.Right(1)),0,4);
        const FColor Greens[]={{58,85,50},{70,100,52},{83,114,57},{97,125,58},{112,136,63}};
        Pigment=FLinearColor::FromSRGBColor(Greens[Tone]);
        if(Material.StartsWith(TEXT("Low foliage ")) && Name.EndsWith(TEXT(" • fans")) && P.Num()%9==0)
        {
            Mode=EPart::Fan;
            Shader=Mats[1];
            Fans+=P.Num()/9;
        }
        else if(Material.StartsWith(TEXT("Low shoots ")) && Name.EndsWith(TEXT(" • shoots")) && P.Num()%89==0)
        {
            Mode=EPart::Tip;
            Shader=Mats[2];
            Shoots+=P.Num()/89;
        }
        else if(Material.StartsWith(TEXT("Low broad grass ")) && Name.EndsWith(TEXT(" • border")) && P.Num()%4==0)
        {
            Mode=EPart::Border;
            Shader=Mats[2];
            Border+=P.Num()/4;
        }
        return false;
    }

    void Vertex(FProcMeshVertex& V,int32 Index) const
    {
        if(Mode==EPart::None)return;
        if(Mode==EPart::Stem)
        {
            const FStem& S=Stem[Index];
            // At the last face of a ring the source face tangent points back
            // toward +Y. Duplicate just its UV seam, keeping all positions.
            const bool Wrap=S.First && V.Tangent.TangentX.Y>0.;
            V.UV0=FVector2D(S.U+(Wrap?S.Repeats:0.),-V.Position.Z/148.);
            V.Normal=S.N;
            V.Tangent=FProcMeshTangent(FVector(S.N.Y,-S.N.X,0.),false);
            const double Contact=FMath::Clamp((V.Position.Z-S.Base)/50.,0.,1.);
            V.Color=(FLinearColor(.82f,.96f,1.f)*float(.63+.37*Contact)).ToFColor(false);
            return;
        }

        if(Mode==EPart::Fan)
        {
            // The V19 export retained the 3 x 3 control net but stripped UVs.
            const int32 K=Index%9;
            V.UV0=FVector2D(.5*(K%3),1.-.5*(K/3));
            V.Color=(Pigment*(.60f+.23f*(K/3))).ToFColor(false);
        }
        else if(Mode==EPart::Tip)
        {
            // Nine stem vertices, followed by ten curled eight-vertex blades.
            const int32 K=Index%89;
            constexpr float Fold[]={.57f,.76f,1.17f,.86f,.81f,1.13f,.89f,1.03f};
            V.Color=K<9 ? FColor(20,14,6) :
                (Pigment*(Fold[(K-9)%8]*(.85f+.018f*((K-9)/8)))).ToFColor(false);
        }
        else
        {
            constexpr float Blade[]={.55f,.88f,1.07f,.78f};
            V.Color=(Pigment*Blade[Index%4]).ToFColor(false);
        }
    }

    void Spray50(FVector C,double Radius,double Floor,int Tone,FRandomStream& Rand,int Count)
    {
        if(!Mats[0])return;
        const FColor Palette[]={{67,101,51},{76,111,47},{108,127,58},{56,83,46},
            {77,100,53},{129,133,63},{119,96,46}};
        auto Color=FLinearColor::FromSRGBColor(Palette[Tone]);
        const double First=Rand.FRandRange(0,6.28f);
        for(int K=0;K<Count;++K)
        {
            const double Angle=First+2.39996*K;
            Fan(C,Radius,Floor,Angle,2.*(K+.5)/Count-1.,0,true,Color,Rand);
        }
        if(Radius<58.&&Count>=10)
            for(int K=0;K<4;++K)
            {
                const double T=First+K*1.58;
                Twig(C,FVector(FMath::Cos(T),FMath::Sin(T),.5).GetSafeNormal(),Radius,Color,Rand,Floor);
            }
    }
    // Street infill uses the same tapered, bark-textured sections as the
    // original crowns. A caller supplies collision for the lower stem.
    bool Limb52(FVector A,FVector B,double Radius,double Tip,double BendAmount,FRandomStream& Rand)
    {
        if(!Mats[3])return false;
        Wood(Bend(A,B,BendAmount,Rand),Radius,Tip,Radius>8.?10:Radius>2.?6:4,Radius>8.?5:3);
        return true;
    }

    void Finish()
    {
        if(!Mats[0])return;
        for(auto& Batch:Sections)Flush(Batch.Value,Batch.Key.Z);
        Sections.Empty();
        UE_LOG(LogTemp,Display,TEXT("Garden46 trees=%d anchors=%d crownFans=%d detailedLeaves=%d retired=%d lowFans=%d shoots=%d border=%d batches=%d triangles=%d rootTips=%d mature=%d lateralTwigs=%d"),
            Trees,Buds,Sprigs,Leaves,Retired,Fans,Shoots,Border,Batches,Triangles,RootTips,Interior,Forks);
    }

private:
    enum class EPart : uint8 { None, Stem, Fan, Tip, Border };
    struct FStem
    {
        FVector N;
        double U,Repeats,Base;
        bool First;
    };
    AActor* Site;
    UMaterialInstanceDynamic* Mats[4]={};
    EPart Mode=EPart::None;
    FLinearColor Pigment=FLinearColor::White;
    TArray<FStem> Stem;
    const RValue* Metadata=nullptr;
    int32 RootTips=0,Interior=0,Forks=0;
    TMap<FIntVector,FProcMeshSection> Sections;
    int32 Trees=0,Buds=0,Sprigs=0,Leaves=0,Retired=0,Fans=0,Shoots=0,Border=0,Batches=0,Triangles=0;

    // Anchor positions are in district centimetres. Verify against the original
    // rings before applying any offset, then use one vector for stem collision,
    // curved wood and crown anchors. The two hospital elms originally sat on
    // the asphalt. A plane at the campus edge had inherited the raised pad Z.
    FVector PlantOffset52(FVector Base) const
    {
        if(!Paving52)return FVector::ZeroVector;
        const bool Front=Base.X>-16400.&&Base.X< -16200.&&Base.Y>15400.&&Base.Y<27500.;
        const bool East=(Base.X>-20000.&&Base.X< -10000.&&Base.Y>14250.&&Base.Y<14350.)||
                        (Base.X> -9600.&&Base.X< -8200.&&Base.Y>15400.&&Base.Y<15700.);
        const bool South=FVector::DistSquared2D(Base,FVector(-17369.6,18724.2,0.))<1.||
                         FVector::DistSquared2D(Base,FVector(-17357.,19656.7,0.))<1.;
        const bool Campus=FVector::DistSquared2D(Base,FVector(-16231.7,10737.5,0.))<1.;
        if(!Front&&!East&&!South&&!Campus)return FVector::ZeroVector;
        const double N=South?-17525.:Campus?-16294.:Base.X;
        const double Rise=Campus?4.5:9.;
        return FVector(N-Base.X,0.,Paving52->Height(N,Base.Y)+Rise-Base.Z);
    }

    static bool Verify(const TArray<FVector>& P,const RValue& List,const RValue& Anchors)
    {
        if(!List.IsArray()||!List.Size()||!Anchors.IsArray())return false;
        int32 Start=0;
        uint32 First=0;
        constexpr int32 Sides[]={5,7,10};
        for(const auto& Tree:List.GetArray())
        {
            if(!Tree.IsObject())return false;
            for(const char* Key:{"lod","first","count","seed"})
                if(!Tree.HasMember(Key)||!Tree[Key].IsUint())return false;
            for(const char* Key:{"x","y","z","height"})
                if(!Tree.HasMember(Key)||!Tree[Key].IsNumber())return false;
            const uint32 Lod=Tree["lod"].GetUint(),Count=Tree["count"].GetUint();
            if(Lod>2 || Tree["first"].GetUint()!=First || !Count || Count>Anchors.Size()-First)return false;
            First+=Count;
            const int32 N=Sides[Lod];
            if(Start+2*N>P.Num())return false;
            FVector Center=FVector::ZeroVector;
            for(int32 J=0;J<N;++J)Center+=P[Start+J]/double(N);
            if(FVector::Dist2D(Center,ToWorld(Number(Tree,"x"),Number(Tree,"y"),0.))>5.)return false;
            Start+=2*N;
        }
        if(Start!=P.Num() || First!=Anchors.Size())return false;
        for(const auto& A:Anchors.GetArray())
        {
            if(!A.IsArray()||A.Size()!=5)return false;
            for(const auto& X:A.GetArray())if(!X.IsNumber())return false;
            if(A[3].GetDouble()<=0. || A[3].GetDouble()>12. || !A[4].IsInt())return false;
        }
        return true;
    }

    void Flush(FProcMeshSection& S,int32 Id)
    {
        if(!S.ProcIndexBuffer.Num())return;
        auto* Mesh=NewObject<UProceduralMeshComponent>(Site);
        Mesh->SetMobility(EComponentMobility::Static);
        Mesh->SetupAttachment(Site->GetRootComponent());
        Mesh->SetCanEverAffectNavigation(false);
        S.bEnableCollision=false;
        Mesh->SetCollisionProfileName(TEXT("NoCollision"));
        Mesh->SetBoundsScale(1.02f);
        Mesh->SetMaterial(0,Mats[Id]);
        Mesh->SetProcMeshSection(0,S);
        Mesh->RegisterComponent();
        ++Batches;
        Triangles+=S.ProcIndexBuffer.Num()/3;
        S.Reset();
    }

    FProcMeshSection& BatchFor(const FVector& P,int32 Id)
    {
        const FIntVector Key(FMath::FloorToInt(P.X/8200.),FMath::FloorToInt(P.Y/8200.),Id);
        auto& S=Sections.FindOrAdd(Key);
        if(S.ProcVertexBuffer.Num()>58000)Flush(S,Id);
        return S;
    }

    static void Point(FProcMeshSection& S,const FVector& P,const FVector& N,const FVector& U,
                      const FVector2D& UV,const FLinearColor& Color)
    {
        FProcMeshVertex& V=S.ProcVertexBuffer.AddDefaulted_GetRef();
        V.Position=P;
        V.Normal=N;
        V.Tangent=FProcMeshTangent((U-(U|N)*N).GetSafeNormal(),true);
        V.Color=Color.ToFColor(false);
        V.UV0=UV;
        S.SectionLocalBox+=P;
    }

    // Small three-dimensional terminal shoots. Narrow folded blades attach
    // to a tapered twig. They share the same lobe center as the parent fans.
    void Twig(const FVector& Root,const FVector& Ray,double Size,
              const FLinearColor& Color,FRandomStream& Rand,double Floor)
    {
        auto& S=BatchFor(Root,2);
        const FVector U=(Ray^FVector::UpVector).GetSafeNormal();
        const FVector Side=(Ray^U).GetSafeNormal();
        const double Length=FMath::Min(Size*.91,128.);
        FVector End=Root+Ray*Length;
        End.Z=FMath::Max(End.Z,Floor+14.);
        const int32 Start=S.ProcVertexBuffer.Num();
        const FLinearColor Wood(.069f,.042f,.019f);
        for(int32 J=0;J<3;++J)
        {
            const double A=J*(UE_DOUBLE_PI*2./3.);
            const FVector R=FMath::Cos(A)*U+FMath::Sin(A)*Side;
            Point(S,Root+R*.56,R,Ray,{0.,0.},Wood);
            Point(S,End+R*.16,R,Ray,{0.,0.},Wood);
            int32 K=J*2,L=(K+2)%6;
            for(int32 I:{K,L,L+1,K,L+1,K+1})S.ProcIndexBuffer.Add(Start+I);
        }
        for(int32 J=0;J<7;++J)
        {
            const double T=.41+.098*J;
            const FVector P=Root+(End-Root)*T;
            const double A=J*2.39996+Rand.FRandRange(-.41f,.41f);
            const FVector SideLeaf=FMath::Cos(A)*U+FMath::Sin(A)*Side;
            const FVector D=(.61*Ray+SideLeaf+FVector::UpVector*.12).GetSafeNormal();
            const FVector W=(Ray^SideLeaf).GetSafeNormal();
            const FVector N=(W^D).GetSafeNormal();
            const double L=Rand.FRandRange(6.9f,11.4f);
            const FLinearColor Hue=Color*Rand.FRandRange(.72f,1.19f);
            const int32 F=S.ProcVertexBuffer.Num();
            Point(S,P,N,W,{.5,1.},Hue*.61f);
            Point(S,P+L*(D*.44-W*.237+N*.079),N,W,{0.,.55},Hue*.79f);
            Point(S,P+L*(D*.53+N*.037),N,W,{.5,.47},Hue*1.15f);
            Point(S,P+L*(D*.44+W*.235+N*.083),N,W,{1.,.55},Hue*.87f);
            Point(S,P+L*(D-N*.055),N,W,{.5,0.},Hue);
            for(int32 I:{0,2,1,0,3,2,1,2,4,2,3,4})S.ProcIndexBuffer.Add(F+I);
            ++Leaves;
        }
    }

    void Fan(const FVector& C,double Radius,double Floor,double A,double Z,
             int32 Id,bool Near,const FLinearColor& Dye,FRandomStream& Rand)
    {
        auto& S=BatchFor(C,Id);
        const double Q=FMath::Sqrt(1.-Z*Z);
        const FVector Ray(Q*FMath::Cos(A),Q*FMath::Sin(A),Z);
        const FVector Side(-FMath::Sin(A),FMath::Cos(A),0.);
        const FVector Tilt=(Ray^Side).GetSafeNormal();
        const double Roll=Rand.FRandRange(-.87f,.87f);
        const FVector U=Side*FMath::Cos(Roll)+Tilt*FMath::Sin(Roll);
        const FVector D=(Ray+Tilt*Rand.FRandRange(-.42f,.37f)).GetSafeNormal();
        const FVector N=(U^D).GetSafeNormal();
        const double Width=Radius*Rand.FRandRange(.58f,.88f);
        const double Span=Radius*Rand.FRandRange(1.12f,1.46f);
        const double Base=Rand.FRandRange(-.23f,-.04f);
        const FLinearColor Col=Dye*Rand.FRandRange(.78f,1.14f)*float(.92+.21*Z);
        const int32 First=S.ProcVertexBuffer.Num();
        const int32 Rows=Near?3:2;
        for(int32 J=0;J<Rows;++J)
        {
            const double T=double(J)/(Rows-1);
            for(int32 I=0;I<3;++I)
            {
                const double X=I-1.;
                const double Fold=.18*X*X+.092*X*T-.13*T*T;
                FVector P=C+(Base*Radius+T*Span)*D+(X*Width)*U+Radius*Fold*N;
                const FVector Delta=P-C;
                P=C+Delta.GetClampedToMaxSize(1.53*Radius);
                P.Z=FMath::Max(P.Z,Floor);
                const FVector Normal=(N*.64-X*.27*U+(.33+.42*T)*Ray+FVector::UpVector*.39).GetSafeNormal();
                Point(S,P,Normal,U,{.5*I,1.-T},Col*float(.68+.43*T));
                if(J && I)
                {
                    const int32 K=First+J*3+I;
                    for(int32 V:{K-4,K-1,K-3,K-1,K,K-3})S.ProcIndexBuffer.Add(V);
                }
            }
        }
        ++Sprigs;
    }

    // Paired rings in the non-blocking wood mesh correspond to limbs in
    // planting.py. A bend is applied along each axis, never at a measured
    // terminal. A child attaches to the bent path of its parent.
    struct FAxis
    {
        FVector A,B;
        double R,S;
        int32 Sides;
    };

    struct FPath
    {
        FVector Start,End,Arc,Crook;
        FVector At(double T) const
        {
            return Start+(End-Start)*T+Arc*FMath::Sin(UE_DOUBLE_PI*T)+Crook*FMath::Sin(2.*UE_DOUBLE_PI*T);
        }
    };

    static FPath Bend(const FVector& Start,const FVector& End,double Amount,FRandomStream& Rand)
    {
        const FVector D=End-Start;
        const FVector U=(D^FVector::UpVector).GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,FVector::ForwardVector);
        const FVector V=(D^U).GetSafeNormal();
        const double Length=D.Size()*Amount;
        const double A=Rand.FRandRange(-.88f,.88f);
        const double B=Rand.FRandRange(-.42f,.92f);
        return {Start,End,Length*(A*U+B*V),Length*(.32*B*U-.36*A*V)};
    }

    void Wood(const FPath& Path,double R,double S,int32 Sides,int32 Steps)
    {
        auto& Part=BatchFor(Path.Start,3);
        const int32 Width=Sides+1;
        const int32 First=Part.ProcVertexBuffer.Num();
        FVector Previous=FVector::ZeroVector;
        const double Length=(Path.End-Path.Start).Size();
        for(int32 J=0;J<=Steps;++J)
        {
            const double T=double(J)/Steps;
            const FVector Axis=(Path.At(T+.014)-Path.At(T-.014)).GetSafeNormal();
            FVector U=J?(Previous-(Previous|Axis)*Axis):(Axis^FVector::UpVector);
            U=U.GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,FVector::ForwardVector);
            const FVector V=Axis^U;
            Previous=U;
            const FVector P=Path.At(T);
            const double Radius=R+(S-R)*T+.12*R*FMath::Sin(UE_DOUBLE_PI*T);
            for(int32 I=0;I<=Sides;++I)
            {
                const double A=2.*UE_DOUBLE_PI*I/Sides;
                const FVector N=U*FMath::Cos(A)+V*FMath::Sin(A);
                const double Relief=1.+.061*FMath::Sin(A*3.+T*4.)+.032*FMath::Sin(2.*A+T*9.);
                const FVector2D UV(A*R/142.,-T*Length/148.);
                Point(Part,P+N*Radius*Relief,N,Axis^N,UV,FLinearColor(.76f,.88f,.95f));
                if(I&&J)
                {
                    const int32 K=First+J*Width+I;
                    for(int32 Id:{K-Width-1,K-1,K,K-Width-1,K,K-Width})Part.ProcIndexBuffer.Add(Id);
                }
            }
        }
    }

    // Infill stays within the interior of mature branching trees, leaving
    // young avenue trees, outer survey tips and the pedestrian clearance intact.
    void Fork(const FPath& Path,double T,double Reach,double Radius,
              double Floor,const FLinearColor& Dye,int32 Detail,FRandomStream& Rand)
    {
        const FVector A=Path.At(T);
        const FVector Aim=(Path.At(T+.07)-Path.At(T-.07)).GetSafeNormal();
        const FVector Side=(Aim^FVector::UpVector).GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,FVector::RightVector);
        const double Flip=Rand.FRand()>.5?1.:-1.;
        const FVector Dir=(Aim*.35+Side*Flip+FVector::UpVector*Rand.FRandRange(.36f,1.3f)).GetSafeNormal();
        const FVector B=A+Dir*Reach;
        const FPath Limb=Bend(A,B,.13,Rand);
        Wood(Limb,FMath::Clamp(Radius*.33,1.4,6.),.62,4,3);
        const double Az=FMath::Atan2(Dir.Y,Dir.X);
        for(int32 K=0;K<3;++K)
        {
            const FVector Start=Limb.At(.42+.29*K);
            const double Angle=Az+(K-1)*1.39;
            const FVector D=FVector(FMath::Cos(Angle),FMath::Sin(Angle),Rand.FRandRange(-.65f,.76f)).GetSafeNormal();
            const FVector End=Start+D*Reach*Rand.FRandRange(.41f,.84f);
            Wood(Bend(Start,End,.09,Rand),1.18,.30,3,2);
            const double Width=Reach*Rand.FRandRange(.50f,.83f);
            const int32 Count=Detail==2?7:4;
            for(int32 F=0;F<Count;++F)
            {
                const double Height=Rand.FRandRange(-.77f,.90f);
                Fan(End,Width,Floor,Angle+2.4*F,Height,0,false,Dye,Rand);
            }
            ++Forks;
        }
    }

    bool Woodwork(const TArray<FVector>& P,const RValue& Indices,UMaterialInstanceDynamic* Bark)
    {
        if(!Metadata || P.Num()%2 || Indices.Size()!=uint32(P.Num()*3))return false;
        TArray<FAxis> Segments;
        int32 K=0;
        while(K<P.Num())
        {
            int32 N=0;
            FVector A(0.),B(0.);
            for(;;)
            {
                const int32 I=K+2*N;
                if(I+1>=P.Num() || N>=10)return false;
                A+=P[I];B+=P[I+1];++N;
                const auto& Next=Indices[I*3+1];
                if(!Next.IsInt())return false;
                if(Next.GetInt()==K)break;
                if(Next.GetInt()!=I+2)return false;
            }
            if(N<3)return false;
            A/=N;B/=N;
            Segments.Add(FAxis{A,B,(P[K]-A).Size(),(P[K+1]-B).Size(),N});
            K+=2*N;
        }
        // Guard the layout before replacing any geometry. A new exporter can
        // change branch counts without losing the original static wood.
        constexpr int32 Lengths[]={16,22,69};
        constexpr int32 Sides[]={5,6,8};
        int32 Start=0;
        for(const auto& Tree:Metadata->GetArray())
        {
            const int32 Lod=Tree["lod"].GetInt();
            const int32 Leader=Start+(Lod==2?5:0);
            const FVector Base=ToWorld(Number(Tree,"x"),Number(Tree,"y"),Number(Tree,"z"));
            if(Start+Lengths[Lod]>Segments.Num() || Segments[Leader].Sides!=Sides[Lod] ||
               FVector::Dist2D(Base,Segments[Leader].A)>5.)return false;
            Start+=Lengths[Lod];
        }
        if(Start!=Segments.Num())return false;
        Mats[3]=Bark;
        Start=0;
        TArray<FPath> Curves;
        for(const auto& Tree:Metadata->GetArray())
        {
            const FVector Original=ToWorld(Number(Tree,"x"),Number(Tree,"y"),Number(Tree,"z"));
            const FVector Translation=PlantOffset52(Original);
            const FVector Base=Original+Translation;
            const int32 Lod=Tree["lod"].GetInt();
            const int32 Leader=Lod==2?5:0;
            const int32 Count=Lengths[Lod];
            if(!Translation.IsZero())
            {
                for(int32 J=0;J<Count;++J)
                {
                    Segments[Start+J].A+=Translation;
                    Segments[Start+J].B+=Translation;
                }
            }
            const double H=Number(Tree,"height")*100.;
            const bool Mature=H>1280. && Field(Tree,"species")!=TEXT("columnar");
            const bool Quad=FMath::Abs(Base.X)<12400. && FMath::Abs(Base.Y)<10000.;
            const int32 Detail=Mature && Quad?(Lod==2?2:1):Translation.IsZero()?0:1;
            if(Detail)++Interior;
            const FLinearColor Dye=FLinearColor::FromSRGBColor(FColor(79,104,58));
            FRandomStream Rand(int32(Tree["seed"].GetUint())^4617);
            Curves.Reset();
            for(int32 J=0;J<Count;++J)
            {
                const FAxis& L=Segments[Start+J];
                FVector A=L.A,B=L.B;
                const bool Root=Lod==2 && J<Leader && H>1000.;
                if(Root)
                {
                    B.Z=Base.Z-10.;
                    B+=.12*FVector(B.X-Base.X,B.Y-Base.Y,0.);
                    ++RootTips;
                }
                if(Detail && J>Leader)
                {
                    double Best=FMath::Square(20.);
                    for(int32 I=Leader;I<J;++I)
                    {
                        const FAxis& S=Segments[Start+I];
                        const FVector D=S.B-S.A;
                        const double T=FMath::Clamp(((L.A-S.A)|D)/FMath::Max(1.,D.SizeSquared()),0.,1.);
                        const double Error=(L.A-S.A-D*T).SizeSquared();
                        if(Error<Best)
                        {
                            A=Curves[I].At(T);
                            Best=Error;
                        }
                    }
                }
                const double Length=(B-A).Size();
                const double Arc=Root?.065:Detail?(J==Leader?.05:.105):0.;
                auto Path=Bend(A,B,Arc,Rand);
                if(Root)Path.Arc=FVector(0.,0.,-Length*.10);
                Curves.Add(Path);
                const int32 Steps=Root?5:Detail?FMath::Clamp(FMath::CeilToInt(Length/118.),3,9):1;
                const int32 N=Root?7:Detail?FMath::Max(4,L.Sides+1):L.Sides;
                Wood(Path,L.R*(Detail?1.09:1.),L.S,N,Steps);
                if(!Detail || J<Leader || Length<130.)continue;
                const int32 Arms=J==Leader?(Detail==2?5:3):L.Sides>=4?(Detail==2?3:2):L.R>6.?1:0;
                for(int32 R=0;R<Arms;++R)
                {
                    const double T=.26+.62*(R+Rand.FRandRange(.2f,.8f))/Arms;
                    const double Span=FMath::Min(.14*H,Length*.61)*Rand.FRandRange(.64f,1.08f);
                    Fork(Path,T,Span,L.R,Base.Z+249.,Dye*Rand.FRandRange(.68f,1.18f),Detail,Rand);
                }
            }
            Start+=Count;
        }
        return true;
    }

    void MakeCrowns(TArray<FVector>& P,const RValue& List,const RValue& Anchors)
    {
        // Foliage colors in sRGB, blended in linear light. Keep the warmer
        // canopy lobes coherent rather than randomizing individual leaves.
        const FColor Colors[]={{56,81,45},{65,92,50},{79,106,56},{89,108,56},
                               {117,106,55},{113,81,47},{108,115,61}};
        constexpr int32 Sides[]={5,7,10};
        Stem.Reserve(P.Num());
        for(const auto& Tree:List.GetArray())
        {
            const int32 Lod=Tree["lod"].GetInt(),N=Sides[Lod];
            const FVector Original=ToWorld(Number(Tree,"x"),Number(Tree,"y"),Number(Tree,"z"));
            const FVector Translation=PlantOffset52(Original);
            const FVector Base=Original+Translation;
            const int32 Start=Stem.Num();
            if(!Translation.IsZero())
            {
                for(int32 J=0;J<2*N;++J)P[Start+J]+=Translation;
                ++Grounded52;
                if(Translation.X!=0.)++Shifted52;
            }
            const double Circumference=2.*UE_DOUBLE_PI*FVector::Dist2D(P[Start],Base);
            const double Repeats=FMath::Max(1.,FMath::RoundToDouble(Circumference/140.));
            FRandomStream Rand(int32(Tree["seed"].GetUint()));
            const double Offset=Rand.FRand();
            for(int32 J=0;J<2*N;++J)
            {
                const int32 Slot=J%N;
                const FVector Radial=(P[Start+J]-Base).GetSafeNormal2D();
                Stem.Add(FStem{Radial,Offset+Repeats*Slot/N,Repeats,Base.Z,Slot==0});
            }
            const bool Cherry=Field(Tree,"species")==TEXT("cherry");
            const int32 Id=Cherry?1:0;
            const int32 Count=Tree["count"].GetInt(),First=Tree["first"].GetInt();
            const double Floor=Base.Z+(Cherry?222.:214.);
            for(int32 K=0;K<Count;++K)
            {
                const auto& A=Anchors[First+K];
                const FVector C=ToWorld(A[0].GetDouble(),A[1].GetDouble(),A[2].GetDouble())+Translation;
                const double R=A[3].GetDouble()*100.;
                const int32 Tone=FMath::Clamp(A[4].GetInt(),0,6);
                const auto Warm=FLinearColor::FromSRGBColor(Colors[Tone]);
                const auto Green=FLinearColor::FromSRGBColor(Colors[K%3]);
                const float Season=.54f+.29f*float(FMath::Sin(double(K*7+First)));
                const FLinearColor Dye=Green+(Warm-Green)*Season;
                const bool Close=Lod==2||!Translation.IsZero();
                const int32 CountFans=Close?11:Lod==1?9:7;
                const double Angle=Rand.FRand()*2.*UE_DOUBLE_PI;
                for(int32 I=0;I<CountFans;++I)
                {
                    const double Z=2.*(I+.5)/CountFans-1.;
                    const double Az=Angle+I*2.39996+Rand.FRandRange(-.24f,.24f);
                    Fan(C,R,Floor,Az,Z,Id,Close,Dye,Rand);
                }
                if(Close)
                {
                    FVector Ray=(C-Base).GetSafeNormal2D();
                    if(Ray.IsNearlyZero())Ray=FVector::ForwardVector;
                    Ray.Z=Rand.FRandRange(-.72f,.46f);
                    Twig(C,Ray.GetSafeNormal(),R,Dye,Rand,Floor);
                }
                ++Buds;
            }
            ++Trees;
        }
    }
};
}
