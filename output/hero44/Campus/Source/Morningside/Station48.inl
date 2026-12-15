// 116 St / Columbia University. Local north, east, up in cm, with the
// platform at zero. Only the eight street portals are tied to survey features.
// The vertical section and below-street landings are reconstruction estimates.
namespace Station48
{
static const FVector Origin(0.,-14100.,-800.);
struct FPortal
{
    FVector Lip;
    double Dir,Half,Run;
    bool ExitOnly;
    bool Cathedral=false;
};
static const FPortal Gates[]={
    {{1785,1760,784}, 1,87,460,false},
    {{3665,1752,797},-1,87,498,false},
    {{1778,-1655,757},1,87,471,false},
    {{3665,-1659,795},-1,87,493,false},
    {{-5312,1748,599},-1,87,435,true},
    {Line49::Offset()+FVector(1080,-1650,587),-1,87,432,false,true},
    {Line49::Offset()+FVector(1307,1758,580),-1,87,423,false,true},
    {Line49::Offset()+FVector(-2592,1759,543),1,87,420,false,true}
};

// Clip both the visible paving and its physics triangles. Carry the original
// tangent frame, scan UVs and baked exposure through the cut.
struct FOpening
{
    int32 Count[UE_ARRAY_COUNT(Gates)]={};
    using FPoly=TArray<FProcMeshVertex,TInlineAllocator<10>>;
    static FProcMeshVertex Interpolate(const FProcMeshVertex& A,const FProcMeshVertex& B,double T)
    {
        FProcMeshVertex V=A;
        V.Position=FMath::Lerp(A.Position,B.Position,T);
        V.UV0=FMath::Lerp(A.UV0,B.UV0,T);
        V.UV1=FMath::Lerp(A.UV1,B.UV1,T);
        V.UV2=FMath::Lerp(A.UV2,B.UV2,T);
        V.Color=FMath::Lerp(FLinearColor::FromSRGBColor(A.Color),FLinearColor::FromSRGBColor(B.Color),float(T)).ToFColor(true);
        return V;
    }
    void Clip(FProcMeshSection& Mesh)
    {
        auto& V=Mesh.ProcVertexBuffer;
        auto& I=Mesh.ProcIndexBuffer;
        const int32 Top=V.Num()-3;
        const FVector Lo=V[Top].Position.ComponentMin(V[Top+1].Position).ComponentMin(V[Top+2].Position)-Origin;
        const FVector Hi=V[Top].Position.ComponentMax(V[Top+1].Position).ComponentMax(V[Top+2].Position)-Origin;
        if(Lo.X>3700.||Hi.X<-51000.||Lo.Y>1850.||Hi.Y<-1850.)return;
        if(Hi.X<-5800.&&Lo.X>-47000.)return;
        TArray<FPoly,TInlineAllocator<6>> Polys;
        bool Changed=false;
        for(int Index=0;Index<int(UE_ARRAY_COUNT(Gates));++Index)
        {
            const auto& G=Gates[Index];
            const double X2=G.Lip.X+G.Dir*G.Run;
            const double Bounds[]={FMath::Min(G.Lip.X,X2),FMath::Max(G.Lip.X,X2),G.Lip.Y-G.Half,G.Lip.Y+G.Half};
            if(Hi.X<=Bounds[0]||Lo.X>=Bounds[1]||Hi.Y<=Bounds[2]||Lo.Y>=Bounds[3])continue;
            if(!Changed)
            {
                Polys.AddDefaulted_GetRef().Append(V.GetData()+Top,3);
                V.SetNum(Top,EAllowShrinking::No);
                I.SetNum(I.Num()-3,EAllowShrinking::No);
                Changed=true;
            }
            TArray<FPoly,TInlineAllocator<6>> Left;
            for(auto& In:Polys)
            {
                for(int K=0;K<4&&In.Num()>=3;++K)
                {
                    const int Axis=K/2;
                    const double Seal=Bounds[K]+Origin[Axis];
                    FPoly Out,Inside;
                    auto Distance=[&](const FProcMeshVertex& A){return (A.Position[Axis]-Seal)*(K%2?-1.:1.);};
                    for(int A=In.Num()-1,B=0;B<In.Num();A=B++)
                    {
                        const double Da=Distance(In[A]),Db=Distance(In[B]);
                        if((Da<0.)!=(Db<0.))
                        {
                            const auto Cut=Interpolate(In[A],In[B],Da/(Da-Db));
                            Inside.Add(Cut);
                            Out.Add(Cut);
                        }
                        (Db<0.?Out:Inside).Add(In[B]);
                    }
                    if(Out.Num()>=3)Left.Add(MoveTemp(Out));
                    In=MoveTemp(Inside);
                }
                if(In.Num()>=3)++Count[Index];
            }
            Polys=MoveTemp(Left);
        }
        for(const auto& P:Polys)
            for(int J=2;J<P.Num();++J)
            {
                if(((P[J].Position-P[0].Position)^(P[J-1].Position-P[0].Position)).SizeSquared()<.001)continue;
                for(int K:{0,J-1,J})I.Add(V.Add(P[K]));
            }
    }
};

struct FLetter
{
    double Advance=0.;
    TArray<FVector2D> Shapes;
};
struct FBuilder
{
    AActor* Site;
    UMaterialInterface* Material;
    USceneComponent* Parent;
    FProcMeshSection Parts[5];
    FVector StaticOffset=FVector::ZeroVector;
    UMaterialInstanceDynamic* Glazing=nullptr;
    TArray<FLetter> Type;
    bool Moving=false;
    int32 Triangles=0, Lamps=0;
    // Optional portable scene export. Enabled only for the selected public
    // street furniture and architecture. No player or third-party assets.
    TArray<uint8> Survey52;
    int32 Batch52=-1;
    void SaveStreet52() const
    {
        if(Survey52.IsEmpty())return;
        const auto Path=FPaths::ProjectSavedDir()/TEXT("Street52.raw");
        if(!FFileHelper::SaveArrayToFile(Survey52,*Path))
            { UE_LOG(LogTemp,Error,TEXT("WriteStreet52 failed")); }
        else { UE_LOG(LogTemp,Display,TEXT("WriteStreet52 faces=%d"),Survey52.Num()/56); }
    }
    FBuilder(AActor* Owner,UMaterialInterface* M):Site(Owner),Material(M),Parent(Owner->GetRootComponent()){}
    bool LoadType()
    {
        TArray<uint8> Raw;
        if(!FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("Station48/Letters48.bin")))||
           Raw.Num()<4||FMemory::Memcmp(Raw.GetData(),"SIG8",4))return false;
        int32 At=4;
        for(int J=32;J<127;++J)
        {
            if(At+8>Raw.Num())return false;
            int32 N;
            float W;
            FMemory::Memcpy(&W,&Raw[At],4);
            FMemory::Memcpy(&N,&Raw[At+4],4);
            At+=8;
            if(N<0||N%3||N>(Raw.Num()-At)/8)return false;
            auto& L=Type.AddDefaulted_GetRef();
            L.Advance=W;
            for(int I=0;I<N;++I)
            {
                float V[2];
                FMemory::Memcpy(V,&Raw[At],8);
                At+=8;
                L.Shapes.Add(FVector2D(V[0],V[1]));
            }
        }
        return At==Raw.Num();
    }
    void FlushPart(int Id)
    {
        FProcMeshSection& S=Parts[Id];
        if(!S.ProcIndexBuffer.Num())return;
        Triangles+=S.ProcIndexBuffer.Num()/3;
        auto* M=NewObject<UProceduralMeshComponent>(Site);
        M->SetMobility(Moving?EComponentMobility::Movable:EComponentMobility::Static);
        M->SetupAttachment(Parent);
        if(!Moving)M->SetRelativeLocation(Origin+StaticOffset);
        M->SetCanEverAffectNavigation(false);
        M->bUseComplexAsSimpleCollision=true;
        const bool Collision=Id>=1&&Id<=3;
        M->SetCollisionProfileName(Collision?(Moving?TEXT("BlockAllDynamic"):TEXT("BlockAll")):TEXT("NoCollision"));
        S.bEnableCollision=Collision;
        if(Id==3)
        {
            M->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            M->SetCollisionResponseToAllChannels(ECR_Ignore);
            M->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
        }
        if(Id==2||Id==3)
        {
            M->SetCastShadow(false);
            M->SetHiddenInGame(true);
        }
        if(Id==4)M->SetCastShadow(false);
        M->SetMaterial(0,Id==4&&Glazing?Glazing:Material);
        M->SetProcMeshSection(0,S);
        M->RegisterComponent();
        S.Reset();
    }
    void Flush(){for(int I=0;I<5;++I)FlushPart(I);}
    void Glass49(FVector A,FVector B,FVector C,FVector D)
    {
        if(!Glazing)
        {
            auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/District/M_ClearPane.M_ClearPane"));
            if(!Source)return;
            Glazing=UMaterialInstanceDynamic::Create(Source,Site);
            Glazing->SetVectorParameterValue(TEXT("Tint"),FLinearColor(.52,.64,.65,1.));
            Glazing->SetScalarParameterValue(TEXT("Reflectance"),.42f);
            Glazing->SetScalarParameterValue(TEXT("Roughness"),.12f);
            Glazing->SetScalarParameterValue(TEXT("Metalness"),.06f);
        }
        Face(A,B,C,&D,FColor::White,4,0);
    }
    void Face(const FVector& A,const FVector& B,const FVector& C,const FVector* D,FColor Tint,int Id,int Finish)
    {
        auto& S=Parts[Id];
        if(S.ProcVertexBuffer.Num()>87000)FlushPart(Id);
        const FVector N=((C-A)^(B-A)).GetSafeNormal();
        if(N.IsNearlyZero())return;
        const FVector X=FMath::Abs(N.Z)>.98?FVector(1,0,0):(FVector::UpVector^N).GetSafeNormal();
        const FVector Y=N^X;
        FProcMeshVertex V;
        V.Normal=N;
        V.Tangent=FProcMeshTangent(X,false);
        V.Color=FLinearColor::FromSRGBColor(Tint).ToFColor(false);
        V.UV1=FVector2D(Finish,0);
        const uint32 Base=S.ProcVertexBuffer.Num();
        const FVector* Points[]={&A,&B,&C,D};
        if(UNLIKELY(Batch52>=0))
        {
            const uint8 Header[]={uint8(Batch52),uint8(Id),uint8(Finish),uint8(D?4:3),Tint.R,Tint.G,Tint.B,0};
            Survey52.Append(Header,8);
            for(int J=0;J<4;++J)
            {
                const FVector3f P(Points[J]?*Points[J]:A);
                Survey52.Append(reinterpret_cast<const uint8*>(&P),12);
            }
        }
        for(int K=0;K<(D?4:3);++K)
        {
            V.Position=*Points[K];
            V.UV0=FVector2D(X|V.Position,Y|V.Position);
            S.SectionLocalBox+=V.Position;
            S.ProcVertexBuffer.Add(V);
        }
        S.ProcIndexBuffer.Append({Base,Base+1,Base+2});
        if(D)S.ProcIndexBuffer.Append({Base,Base+2,Base+3});
    }
    void Quad(FVector A,FVector B,FVector C,FVector D,FColor Tint,bool Solid=false,int Finish=0)
    {
        Face(A,B,C,&D,Tint,int(Solid),Finish);
    }
    void Cuboid(FVector At,FVector Size,FColor Tint,int Id,int Finish)
    {
        const FVector H=Size.GetAbs()*.5;
        if(H.GetMin()<.0001)return;
        for(int Axis=0;Axis<3;++Axis)
        {
            FVector P=FVector::ZeroVector,U=P,V=P;
            P[Axis]=H[Axis];
            U[(Axis+1)%3]=H[(Axis+1)%3];
            V[(Axis+2)%3]=H[(Axis+2)%3];
            for(double Sign:{-1.,1.})
            {
                const FVector Mid=At+P*Sign,R=U*Sign;
                const FVector D=Mid+R-V;
                Face(Mid-R-V,Mid-R+V,Mid+R+V,&D,Tint,Id,Finish);
            }
        }
    }
    void Box(FVector At,FVector Size,FColor Tint,bool Solid=false,int Finish=0)
    {Cuboid(At,Size,Tint,int(Solid),Finish);}
    void Block(FVector At,FVector Size){Cuboid(At,Size,FColor::White,2,0);}
    void CameraOnly(FVector At,FVector Size){Cuboid(At,Size,FColor::White,3,0);}
    void Rod(FVector A,FVector B,double R,FColor Tint,bool Solid=false,int Finish=0,int Sides=10)
    {
        const FVector Axis=(B-A).GetSafeNormal();
        if(Axis.IsNearlyZero())return;
        FVector X,Y;
        Axis.FindBestAxisVectors(X,Y);
        X*=R;
        Y=(Axis^X);
        FVector Prev=X;
        for(int K=1;K<=Sides;++K)
        {
            const double T=K*UE_DOUBLE_TWO_PI/Sides;
            const FVector Next=X*FMath::Cos(T)+Y*FMath::Sin(T);
            Quad(A+Prev,B+Prev,B+Next,A+Next,Tint,Solid,Finish);
            Face(A,A+Prev,A+Next,nullptr,Tint,int(Solid),Finish);
            Face(B,B+Next,B+Prev,nullptr,Tint,int(Solid),Finish);
            Prev=Next;
        }
    }
    void Sphere(FVector At,double R,FColor Tint,int Finish=0)
    {
        auto Point=[&](int I,int J)
        {
            const double A=UE_DOUBLE_TWO_PI*I/16.,B=UE_DOUBLE_PI*J/10.;
            return At+R*FVector(FMath::Cos(A)*FMath::Sin(B),FMath::Sin(A)*FMath::Sin(B),FMath::Cos(B));
        };
        for(int I=0;I<16;++I)for(int J=0;J<10;++J)
        {
            const auto A=Point(I,J),B=Point(I+1,J),C=Point(I+1,J+1),D=Point(I,J+1);
            if(J==0)Face(A,C,D,nullptr,Tint,0,Finish);
            else if(J==9)Face(A,B,C,nullptr,Tint,0,Finish);
            else Quad(A,B,C,D,Tint,false,Finish);
        }
    }
    void Text(const FString& Label,FVector Center,FVector Right,FVector Up,double Height,FColor Ink,double MaxWidth=0.,int Finish=0)
    {
        if(Type.Num()!=95)return;
        auto Index=[](TCHAR C){return C>=32&&C<127?int(C)-32:0;};
        double Width=0.;
        for(auto C:Label)Width+=Type[Index(C)].Advance;
        const double Scale=MaxWidth>0.&&Width*Height>MaxWidth?MaxWidth/Width:Height;
        double X=-Width*.5;
        for(auto C:Label)
        {
            const auto& L=Type[Index(C)];
            auto At=[&](int I){const auto& P=L.Shapes[I];return Center+Right*((X+P.X)*Scale)+Up*(P.Y*Height);};
            for(int I=0;I<L.Shapes.Num();I+=3)Face(At(I),At(I+1),At(I+2),nullptr,Ink,0,Finish);
            X+=L.Advance;
        }
    }
    void Lamp(FVector At,float Power,float Radius,FColor Tint=FColor(255,248,229),float Span=86.f)
    {
        auto* L=NewObject<UPointLightComponent>(Site);
        L->SetupAttachment(Parent);
        L->SetRelativeLocation(Moving?At:Origin+StaticOffset+At);
        L->SetMobility(EComponentMobility::Movable);
        L->SetCastShadows(false);
        L->SetIntensityUnits(ELightUnits::Candelas);
        L->SetIntensity(Power);
        L->SetLightColor(FLinearColor::FromSRGBColor(Tint));
        L->SetAttenuationRadius(Radius);
        L->SetSourceRadius(7.f);
        L->SetSourceLength(Span);
        L->SetRelativeRotation(FRotator(90,0,0));
        L->RegisterComponent();
        ++Lamps;
    }
};
#include "Portals48.inl"
#include "Platform48.inl"
#include "Train48.inl"
#include "Hall48.inl"
#include "Cathedral49.inl"
#include "Tunnel49.inl"
#include "Cabin49.inl"
#include "Paving50.inl"
#include "Ground52.inl"
#include "Signals50.inl"
#include "Signals51.inl"
#include "Signals52.inl"
#include "Corners50.inl"
#include "Barnard51.inl"
#include "WestBank51.inl"
#include "Portico51.inl"
#include "Furniture50.inl"
#include "Mall50.inl"
#include "Trees52.inl"
#include "Babcock52.inl"
#include "South52.inl"

struct FTransit
{
    FSignalFaces50 SignalFaces;
    FSignalFaces50 SignalFaces51,SignalFaces52;
    USceneComponent* ExitLeaf=nullptr;
    double Open=0.;
    bool Leaving=false;
    const FColor Tile=FColor(224,225,210),Zinc=FColor(158,161,156),Charcoal=FColor(32,37,38),
        Dark=FColor(62,64,61),Light=FColor(248,250,241),Red=FColor(214,44,30),Gold=FColor(241,186,58);
    USceneComponent* Pivot(FBuilder& B,FVector Point)
    {
        auto* P=NewObject<USceneComponent>(B.Site);
        P->SetMobility(EComponentMobility::Movable);
        P->SetupAttachment(B.Site->GetRootComponent());
        P->SetRelativeLocation(Origin+Point);
        P->RegisterComponent();
        return P;
    }
    // The treads have individual walkable faces, including the top and bottom
    // nosings. No warp between surface, unpaid concourse or platform.
    void Flight(FBuilder& B,FVector Start,double EndX,double Bottom,double Half,int Steps)
    {
        const double Run=EndX-Start.X,Dir=FMath::Sign(Run),H=Start.Z-Bottom;
        const double Depth=FMath::Abs(Run)/Steps, Rise=H/Steps;
        const auto At=[&](double T,double Y=0.){return Start+FVector(T*Run,Y,-T*H);};
        for(int I=0;I<Steps;++I)
        {
            const FVector P=At((I+.5)/Steps)-FVector(0,0,Rise*.5);
            const FColor Cement=I%3?FColor(136,132,122):FColor(128,125,117);
            B.Box(P-FVector(0,0,12),{Depth+.01,2*Half,24},Cement,true,5);
            const FVector Edge=P+FVector(Dir*(Depth*.5-3),0,.13);
            B.Box(Edge,{6.,2*Half,.28},I==0||I==Steps-1?Gold:Dark,false,1);
            for(int J=-1;J<=1;++J)B.Box(Edge+FVector(1.66*J,0,.17),{.52,2*Half,.13},Zinc,false,1);
            for(double S:{-1.,1.})B.Box(P+FVector(0,(Half-4.)*S,.24),{Depth,7,.38},Gold);
        }
        for(double S:{-1.,1.})
        {
            const double Y=S*(Half-7.);
            const FVector A=At(0,Y)+FVector(18*Dir,0,90),C=At(1,Y)+FVector(0,0,90);
            B.Rod(A,C,2.55,Zinc,false,1,14);
            B.Rod(C,C+FVector(23*Dir,0,0),2.55,Zinc,false,1,14);
            for(int K=0;K<=5;++K)
            {
                const FVector P=FMath::Lerp(A,C,K/5.);
                B.Rod(P,P+FVector(0,S*9.,-11.),1.47,Zinc,false,1);
                if(H>400.)
                {
                    B.Rod(P,P-FVector(0,0,125),2.2,Zinc,false,1);
                }
            }
        }
    }
    void Board(FBuilder& B,FVector P,FVector Facing,const TCHAR* Line,double W,bool IsExit=false)
    {
        const FVector U(0,0,1),R=Facing^U;
        const auto Size=[&](double D,double Width,double H){return Facing.GetAbs()*D+R.GetAbs()*Width+U*H;};
        B.Box(P,Size(6,W,39),FColor(20,21,22),false,2);
        B.Box(P+Facing*3.2+U*16.,Size(.38,W-3,.92),Light);
        B.Text(Line,P+Facing*3.4+R*14.-U*2.,R,U,13.3,Light,W-48.,6);
        const FVector Dot=P+Facing*3.6-R*(W*.5-20)-U*1.4;
        B.Rod(Dot,Dot+Facing*.55,13.4,Red,false,2,30);
        B.Text(IsExit?TEXT("Exit"):TEXT("1"),Dot+Facing*.92,R,U,IsExit?7.7:17.,Light,22.,6);
    }
    void Strip(FBuilder& B,FVector P,float Power=21.f)
    {
        B.Box(P+FVector(0,0,4),{170,29,7},Zinc,false,1);
        for(double Y:{-7.,7.})
            B.Rod(P+FVector(-82,Y,0),P+FVector(82,Y,0),2.65,FColor(241,246,233),false,3);
        B.Lamp(P-FVector(0,0,18),Power,509,FColor(255,233,192),146);
    }
    void Concourse(FBuilder& B)
    {
        auto Slab=[&](double X0,double X1,double Y0,double Y1,double Z,double H,int Finish=4){
            B.Box({(X0+X1)*.5,(Y0+Y1)*.5,Z-H*.5},{X1-X0,Y1-Y0,H},
                  Finish==4?FColor(117,113,102):FColor(169,168,156),true,Finish);
        };
        // Four floor openings in the mezzanine. Dense side walls occupy the
        // otherwise inaccessible strip between the stairs and platform wall.
        Slab(1400,4200,-734,734,440,30);
        for(double S:{-1.,1.})
        {
            const double Y=S*836.;
            for(auto Range:{FVector2D(1400,1700),FVector2D(2441,3159),FVector2D(3900,4200)})
                Slab(Range.X,Range.Y,Y-102,Y+102,440,30);
            Slab(1400,4200,S>0?938.:-1960.,S>0?1960.:-938.,440,30);
            B.Box({2800,S*1970,574},{2800,20,332},Tile,true,7);
            for(double X:{1390.,4210.})B.Box({X,980*S,574},{20,1960,332},Tile,true,7);
            // Structural lintel over the two platform approaches.
            B.Box({2800,S*730,387},{2800,10,46},Zinc,false,1);
            for(int I=0;I<2;++I)
            {
                const double D=I?1.:-1.;
                const double Top=2800.+359*D,Foot=Top+D*741.,Mid=(Foot+Top)*.5;
                Flight(B,{Top,Y,440},Foot,0,102,26);
                B.Box({Mid,981.5*S,205},{741,87,410},Tile,true,7);
                B.Box({Mid,731*S,205},{741,6,410},Tile,true,7);
                B.Box({Mid,731*S,431},{744,10,44},Dark,true,2);
                B.Box({Mid,947*S,430},{744,18,44},Dark,true,2);
                for(double EY:{731*S,946*S})
                {
                    B.Block({Mid,EY,494},{741,8,111});
                    for(int J=0;J<14;++J)
                    {
                        const double X=Top+(J+.5)*D*53;
                        B.Rod({X,EY,452},{X,EY,546},2.6,Zinc,false,1,8);
                    }
                    B.Rod({Top,EY,546},{Foot,EY,546},3.6,Zinc,false,1,10);
                }
                B.Box({Foot+D*11,Y,493},{22,225,106},Tile,true,7);
                B.Box({Foot+D*11,Y,547},{25,233,5},Dark,false,1);
                Board(B,{Top+15*D,Y,674},{-D,0,0},S>0?TEXT("Uptown & The Bronx"):TEXT("Downtown"),212);
                B.Lamp({Mid,Y,466},17,355);
                B.Lamp({Foot,Y,309},16,376);
            }
            // A pair of open vestibules, bank of readers and central passage.
            // No fare transaction or live system is represented here.
            for(int J=0;J<6;++J)
            {
                const double X=2740+(J-2.5)*114;
                const FVector P(X,S*1240.,440.);
                B.Box(P+FVector(0,0,48),{24,135,96},Zinc,true,1);
                B.Box(P+FVector(0,0,97),{25,138,4},Charcoal,false,1);
                for(double V:{-1.,1.})
                {
                    B.Box(P+FVector(0,62*V,104),{21,17,16},Charcoal,false,2);
                    B.Box(P+FVector(0,71*V,105),{15,1,9},FColor(59,150,146),false,6);
                    B.Box(P+FVector(0,67.8*V,62),{16,1,8},FColor(85,228,133),false,6);
                }
                for(int I=-1;I<=1;++I)B.Box(P+FVector(0,I*31,99.35),{23,.8,.28},Zinc,false,1);
            }
            for(auto R:{FVector2D(1400,2455),FVector2D(3025,4200)})
            {
                const double X=(R.X+R.Y)*.5,L=R.Y-R.X;
                B.Block({X,1240*S,554},{L,11,228});
                for(double Z:{447.,547.,664.})B.Box({X,1240*S,Z},{L,9,7},Zinc,false,1);
                for(double Q=R.X;Q<R.Y;Q+=13)B.Box({Q,1240*S,553},{2.1,4,214},Zinc,false,1);
            }
            Board(B,{2740,S*1245,672},{0,S,0},TEXT("Uptown & Downtown"),316);
            Board(B,{2740,S*1235,672},{0,-S,0},S>0?TEXT("Columbia University"):TEXT("Barnard College"),282,true);
            for(double X:{1630.,2130.,3320.,3880.})
            {
                B.Box({X,386*S,581},{36,36,282},Tile,true,7);
                B.Box({X,386*S,466},{43,43,52},Dark,true,5);
                B.Box({X,386*S,699},{52,52,30},Zinc,false,1);
            }
            for(double X:{1640.,2220.,2780.,3420.,3930.})
                for(double Lane:{315.,1035.}) Strip(B,{X,Lane*S,696});
            Strip(B,{2730,1660*S,695});
        }
        Slab(1400,4200,-1470,1470,737,18,5);
        for(double S:{-1.,1.})
        {
            const double A=S>0?1470.:-1960.,End=A+490.;
            Slab(1400,1730,A,End,737,18,5);
            Slab(2270,3140,A,End,737,18,5);
            Slab(3710,4200,A,End,737,18,5);
            for(double X:{1540.,1950.,2360.,2770.,3180.,3590.,4000.})
            {
                B.Box({X,735*S,710},{13,1470,21},FColor(109,112,104),false,1);
                B.Box({X,735*S,699},{26,1470,3},Zinc,false,1);
            }
        }
        for(int I=0;I<4;++I)
        {
            const auto& P=Gates[I];
            const double X=P.Lip.X,Y=P.Lip.Y,D=P.Dir,Z=P.Lip.Z;
            const int N=FMath::RoundToInt((Z-440.)/17.);
            const double Run=N*28.;
            // Return the ceiling exactly to the four edges of the stairwell.
            const double X0=D>0?1730.:3140.,X1=D>0?2270.:3710.;
            const double L=FMath::Min(X,X+D*P.Run),R=FMath::Max(X,X+D*P.Run);
            const double Y0=Y>0?1470.:-1960.,Y1=Y0+490.;
            Slab(X0,X1,Y0,Y-P.Half,737,18,5);
            Slab(X0,X1,Y+P.Half,Y1,737,18,5);
            Slab(X0,L,Y-P.Half,Y+P.Half,737,18,5);
            Slab(R,X1,Y-P.Half,Y+P.Half,737,18,5);
            Flight(B,P.Lip,X+D*Run,440,P.Half,N);
            for(double S:{-1.,1.})
            {
                const double Height=Z-440.;
                B.Box({X+D*Run*.5,Y+S*(P.Half+9.),440.+Height*.5},{Run,18,Height},Tile,true,7);
                B.Box({X+D*Run*.5,Y+S*(P.Half+1.),496},{Run,2.6,14},Dark,false,2);
                const double W=245.-P.Half;
                B.Box({X+D*P.Run*.5,Y+S*(P.Half+W*.5),Z-30},{P.Run,W,26},Dark,false,5);
            }
            B.Box({X-D*12,Y,(Z+440.)*.5},{24,2*P.Half,Z-440.},Tile,true,7);
            B.Box({X+D*(P.Run+8),Y,(Z+719.)*.5},{16.,2*P.Half,Z-719.},Tile,false,7);
            Board(B,{X+D*(Run+36),Y,671},{D,0,0},I%2?TEXT("Broadway North"):TEXT("Broadway South"),203,true);
            Board(B,{X+D*(Run+28),Y,671},{-D,0,0},TEXT("Uptown & Downtown"),203);
        }
    }

    // Exit-only branch to 115th. The turns and rise split are a clearance
    // solution, not a measured drawing of the sub-surface passage.
    void Exit115(FBuilder& B)
    {
        const auto& P=Gates[4];
        const double E=P.Lip.Y,Turn=-5844.;
        auto Wall=[&](double X,double Y,double L,double W,double Base,double Top)
        {B.Box({X,Y,(Base+Top)*.5},{L,W,Top-Base},Tile,true,7);};
        B.Box({-5200,1196.,-14},{260.,354.,28.},Dark,true,4);
        B.Box({-5972,1511,262},{256,648,30},Dark,true,4);
        Wall(-5059,1205,22,376,0,526);
        Wall(-6110,1511,20,681,255,526);
        Wall(-5590,1177,520,20,0,526);
        Wall(-5970,1177,260,20,255,526);
        Wall(-5455,1383,784,20,0,526);
        Wall(-5320,1094,20,185,0,526);
        Wall(-5710,1845,804,20,254,599);
        Wall(-5578,1651,537,20,254,599);
        Wall(-5302,1748,20,196,254,599);
        B.Box({-5587,1276,534},{1040.,199,18},Zinc,true,5);
        B.Box({-5938,1604,534},{343.,477.,18},Zinc,true,5);
        B.Box({-5200,1105,244},{260.,173.,22},Zinc,true,5);
        B.Box({-5760,E,560},{26.,189.,78},Tile,false,7);
        Flight(B,{Turn,1280,277},-5330.,0.,93.,17);
        Flight(B,P.Lip,Turn,277,P.Half,19);
        Board(B,{-5200,1020,210},{0,-1,0},TEXT("115 St & Broadway"),219,true);
        Board(B,{-5200,1097,210},{0,1,0},TEXT("No entry"),217,true);
        Strip(B,{-5960,1665,511},21);
        B.Lamp({-5590,1275,373},19,402);
        B.Lamp({-5200,1235,227},12,269);
        B.Flush();
        ExitLeaf=Pivot(B,{-5200,1070,0});
        B.Moving=true; B.Parent=ExitLeaf;
        B.Block({0,0,102},{254,8,204});
        for(double X=-121.;X<=121.;X+=11.)B.Box({X,0,101},{2.7,5,197},Zinc,false,1);
        for(double Z:{6.,98.,197.})B.Box({0,0,Z},{254,7,6},Zinc,false,1);
        for(double D:{-1.,1.})
        {
            B.Box({0,D*5.,124},{111,3,30},Red,false,2);
            B.Text(D<0?TEXT("Exit only"):TEXT("No entry"),{0,D*7.,124},{D,0,0},{0,0,1},11,Light,94.,6);
        }
        B.Flush(); B.Moving=false; B.Parent=B.Site->GetRootComponent();
    }
#include "Access49.inl"
#include "Service49.inl"
    void Build(FBuilder& B,const FOpening& Cut)
    {
        for(auto& G:Gates)
        {
            BuildPortal(B,G);
            // The overhead fascia should shorten the camera boom before it
            // can look through the back of the stair light on the way out.
            B.CameraOnly(G.Lip+FVector(G.Dir*(G.Run+10.),0,-43.),{58.,201.,117.});
            for(double Side:{-1.,1.})B.Lamp(G.Lip+FVector(G.Dir*4.,95*Side,271),3.4,182,
                G.ExitOnly?FColor(255,213,177):FColor(188,255,216),13);
            B.Lamp(G.Lip+FVector(G.Dir*(G.Run-13.),0,-29.),9,328,FColor(255,222,159),48);
        }
        Concourse(B);
        FurnishHall48(B);
        Exit115(B);
        BuildPlatforms(B);
        for(double S:{-1.,1.})
            for(int J=0;J<32;++J)
            {
                const double X=Lower116::South+195.+J*497.,Z=X<Lower116::Extension?212.:254.;
                B.Lamp({X,715*S,Z},23,512,J%3?FColor(251,247,233):FColor(245,247,238),160);
            }
        B.Flush();
        Street110(B);
        B.StaticOffset=Line49::Offset()-FVector(Line49::Columbia,0,0);
        Lower116::Trackway(B);
        B.Flush(); B.StaticOffset=FVector::ZeroVector;
        Tunnel49(B);
        RollingStock(B);
        Advance(0,FVector::ZeroVector,false,false);
        UE_LOG(LogTemp,Display,TEXT("Station48 cuts=%d,%d,%d,%d,%d lights=%d faces=%d"),
            Cut.Count[0],Cut.Count[1],Cut.Count[2],Cut.Count[3],Cut.Count[4],B.Lamps,B.Triangles);
        UE_LOG(LogTemp,Display,TEXT("Line49 Cathedral cuts=%d,%d,%d length=%.2fm"),Cut.Count[5],Cut.Count[6],Cut.Count[7],Line49::Length*.01);
    }
    FVector Advance(double Dt,const FVector& Feet,bool OnFoot,bool Wait)
    {
        const FVector Mix=Operate(Dt,Feet,OnFoot,Wait);
        const bool Within=OnFoot&&FMath::Abs(Feet.X+5200.)<128.&&Feet.Z<112.;
        if(Within&&Feet.Y>921.&&Feet.Y<1050.)Leaving=true;
        if(!Within||Feet.Y<895.||Feet.Y>1135.)Leaving=false;
        const double Target=Leaving?1.:0.;
        if(ExitLeaf&&Open!=Target)
        {
            Open=FMath::FInterpConstantTo(Open,Target,Dt,2.25);
            ExitLeaf->SetRelativeLocation(Origin+FVector(-5200.+264*Open,1070.,0.));
        }
        return Mix;
    }
};
}
