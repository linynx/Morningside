// Butler Walk. Paired clipped hedges with low mounds in between the seats.
// This replaces just the longitudinal runs. Keep lamps, railing, seats,
// transverse hedges, and the shrubs beyond the walkway in the original export.
#pragma once

namespace
{
struct FHedge47
{
    AActor* Owner;
    UMaterialInterface* Body=nullptr;
    UMaterialInterface* Tips=nullptr;
    FProcMeshSection Core, Leaves;
    FRandomStream Rand{791544};
    int32 Mounds=0, Sprays=0, Triangles=0;
    double Sign=1.;

    FHedge47(AActor* Site, bool Enabled, const TMap<FString,FCampusSurface>&)
        : Owner(Site)
    {
        if (!Enabled) return;
        Body=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Field47/M_Blade47.M_Blade47"));
        Tips=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Plaza46/M_Sprig46.M_Sprig46"));
    }

    bool Skip(const FString& Name, const FString& Mat, const FVector& Mid) const
    {
        if (!Body || !Tips || Mid.X > -2580. || Mid.X < -8990.) return false;
        const double E=FMath::Abs(Mid.Y);
        if (E < 735. || E > 958.) return false;
        if (Name==TEXT("Garden • Clipped hedges")) return true;
        if (Name!=TEXT("Garden • South evergreen")) return false;
        return Mat==TEXT("Yew dark") || Mat==TEXT("Yew green") || Mat==TEXT("Box-leaf") ||
               Mat==TEXT("Box-light") || Mat==TEXT("Box-shade") || Mat==TEXT("Autumn sedge");
    }

    // The same axial grade breaks as the native south-walk mesh, in cm.
    static double Floor(double N)
    {
        if (N<-8700.) return (N+9400.)*(19./700.);
        if (N<-6200.) return 19.+(N+8700.)*(3.5/2500.);
        if (N<-2900.) return 22.5+(N+6200.)*(7.5/3300.);
        return 30.+(N+2900.)*(6./700.);
    }

    static void Point(FProcMeshSection& Mesh, FVector P, FVector N, FLinearColor Dye,
                      FVector2D UV=FVector2D::ZeroVector, FVector U=FVector::ForwardVector)
    {
        auto& V=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
        V.Position=P;
        V.Normal=N;
        if (FMath::Abs(U|N)>.985) U=FVector::RightVector;
        V.Tangent=FProcMeshTangent((U-N*(N|U)).GetSafeNormal(),true);
        V.UV0=UV;
        V.Color=Dye.ToFColor(false);
        Mesh.SectionLocalBox+=P;
    }

    static void Quad(FProcMeshSection& Mesh, int32 A, int32 B, int32 C, int32 D)
    {
        const auto& V=Mesh.ProcVertexBuffer;
        const auto Normal=(V[C].Position-V[A].Position)^(V[B].Position-V[A].Position);
        if ((Normal|V[A].Normal)<0.) Swap(B,D);
        for (int32 I : {A,B,C,A,C,D}) Mesh.ProcIndexBuffer.Add(I);
    }

    // An individual branch carries many leaves. Its base is inside the plant.
    // Roll around each shoulder normal so neighbouring branch silhouettes
    // overlap, with light on the tips and the cut branches dark underneath.
    void Spray(FVector P, FVector N, float Height, float Scale)
    {
        const FVector Along=FMath::Abs(N.X)>.90 ? FVector::RightVector : FVector::ForwardVector;
        const FVector Side=(Along^N).GetSafeNormal();
        const FVector Face=(N^Side).GetSafeNormal();
        const double Angle=Rand.FRandRange(-1.32f,1.32f)+(N.Y>0.?UE_DOUBLE_PI:0.);
        const FVector U=Face*FMath::Cos(Angle)+Side*FMath::Sin(Angle);
        const FVector V=(U^N).GetSafeNormal();
        const FVector D=(V*.91+N*Rand.FRandRange(.21f,.75f)).GetSafeNormal();
        const FVector Normal=(N+FVector::UpVector*.44+V*Rand.FRandRange(-.32f,.32f)).GetSafeNormal();
        const double W=Scale*Rand.FRandRange(.85f,1.24f);
        const double L=Scale*Rand.FRandRange(.9f,1.29f);
        const FVector Mid=P+N*(Scale*.22);
        const FVector Root=Mid-D*(L*.92);
        const FVector End=Mid+D*L;
        const auto Dye=FLinearColor(.049f+.025f*Height,.097f+.045f*Height,.024f)*
                       (Rand.FRandRange(.67f,1.28f)*(.47f+.63f*Height));
        const int32 I=Leaves.ProcVertexBuffer.Num();
        Point(Leaves,Root-U*W,Normal,Dye*.52f,{0.,1.},U);
        Point(Leaves,Root+U*W,Normal,Dye*.68f,{1.,1.},U);
        Point(Leaves,End+U*W,Normal,Dye*1.15f,{1.,0.},U);
        Point(Leaves,End-U*W,Normal,Dye,{0.,0.},U);
        Quad(Leaves,I,I+1,I+2,I+3);
        ++Sprays;
    }

    void Mound(double N, double Radius)
    {
        const double E=Sign*(832.+Rand.FRandRange(-1.4f,1.4f));
        const double H=Rand.FRandRange(28.f,37.f);
        const double Z=Floor(N)+9.;
        constexpr int32 Sides=11;
        const double Width[]={.71,.93,.86,.62,.31};
        const double Levels[]={-.08,.26,.59,.82,.956};
        for (int32 Row=0; Row<5; ++Row)
        {
            for (int32 K=0; K<Sides; ++K)
            {
                const double A=2.*UE_DOUBLE_PI*K/Sides+.12*Row;
                const FVector Radial(FMath::Cos(A),FMath::Sin(A),0.);
                const double R=Radius*Width[Row]*Rand.FRandRange(.9f,1.06f);
                const FVector P=FVector(N,E,Z+Levels[Row]*H+Rand.FRandRange(-1.2f,1.2f))+Radial*R;
                const FVector Out=(Radial*Width[Row]+FVector::UpVector*Levels[Row]).GetSafeNormal();
                const float Value=float(.31+.65*Levels[Row])*Rand.FRandRange(.72f,1.22f);
                Point(Core,P,Out,FLinearColor(.029f,.054f,.012f)*Value);
                if (Row>0 && Row<4) Spray(P,Out,float(Levels[Row]),8.6f);
                if (Row>0)
                {
                    const int32 I=Core.ProcVertexBuffer.Num()-1;
                    if (K>0) Quad(Core,I-Sides,I-1-Sides,I-1,I);
                    if (K==Sides-1) Quad(Core,I-Sides,I+1-2*Sides,I+1-Sides,I);
                }
            }
        }
        const int32 Last=Core.ProcVertexBuffer.Num()-Sides;
        for (int32 K=1; K+1<Sides; ++K)
            for (int32 I : {Last,Last+K+1,Last+K}) Core.ProcIndexBuffer.Add(I);
        Spray({N,E,Z+H},FVector::UpVector,.87f,10.f);
        ++Mounds;
    }

    void Plant(double Begin, double End)
    {
        // An inset bark bed sits over the lawn lip. Include both sides of
        // the thin bed so that the end of each run is visible at ground level.
        const int32 Steps=FMath::CeilToInt((End-Begin)/14.);
        const FLinearColor Bark(.052f,.028f,.015f);
        const int32 Start=Core.ProcVertexBuffer.Num();
        for (int32 I=0; I<=Steps; ++I)
        {
            const double N=FMath::Lerp(Begin,End,double(I)/Steps);
            const double Z=Floor(N);
            for (const double E : {827.,946.})
            {
                Point(Core,{N,Sign*E,Z+11.8},FVector::UpVector,Bark*Rand.FRandRange(.65f,1.02f));
                Point(Core,{N,Sign*E,Z+3.9},FVector::UpVector,Bark*.41f);
            }
            if (!I) continue;
            const int32 J=Start+4*I;
            Quad(Core,J-4,J-2,J+2,J);
            Quad(Core,J-4,J,J+1,J-3);
            Quad(Core,J-2,J-1,J+3,J+2);
            for (int32 L=0; L<4; ++L)
            {
                const FVector P(N-Rand.FRandRange(1.f,10.f),Sign*Rand.FRandRange(829.f,941.f),Z+12.15);
                const FVector U(Rand.FRandRange(-2.f,2.f),Rand.FRandRange(-1.8f,1.8f),0.);
                const FVector V(-U.Y*.38,U.X*.38,.04);
                const int32 K=Core.ProcVertexBuffer.Num();
                for (const FVector& Pos : {P-U,P+V,P+U,P-V})
                    Point(Core,Pos,FVector::UpVector,Bark*Rand.FRandRange(.53f,1.66f));
                Quad(Core,K,K+1,K+2,K+3);
            }
        }
        for (int32 I : {Start,Start+4*Steps}) Quad(Core,I,I+1,I+3,I+2);

        // A softly arched clipping line covers a continuous, darker mass.
        // Width narrows towards the rail, leaving room behind the bench caps.
        struct FKnot { double Offset,Height; };
        static constexpr FKnot Section[]={
            {-19.,5.},{-23.,21.},{-24.,37.},{-24.,53.},{-23.,69.},
            {-20.,78.},{-11.,82.},{1.,83.},{13.,82.},{20.,77.},
            {23.,68.},{24.,53.},{24.,37.},{23.,21.},{20.,5.}
        };
        constexpr int32 Size=UE_ARRAY_COUNT(Section);
        const int32 First=Core.ProcVertexBuffer.Num();
        for (int32 I=0; I<=Steps; ++I)
        {
            const double N=FMath::Lerp(Begin+9.,End-9.,double(I)/Steps);
            const double E=897.+1.65*FMath::Cos(N*.023);
            const double Lift=Floor(N);
            const double Arc=1.4*FMath::Cos(N*.051)+FMath::Sin(N*.009);
            for (int32 J=0; J<Size; ++J)
            {
                const double H=Section[J].Height;
                const float T=float(H/84.);
                const FVector P(N,E*Sign+Sign*(Section[J].Offset+Rand.FRandRange(-1.62f,1.62f)),
                                Lift+H+T*Arc+Rand.FRandRange(-1.4f,1.4f));
                const FVector Normal=FVector(Rand.FRandRange(-.11f,.11f),Sign*Section[J].Offset/21.,
                                             .08+FMath::Max(0.,H-62.)/17.).GetSafeNormal();
                const auto Green=FLinearColor(.021f,.048f,.012f)*((.31f+.59f*T)*Rand.FRandRange(.62f,1.39f));
                const int32 K=Core.ProcVertexBuffer.Num();
                Point(Core,P,Normal,Green);
                if (I && J) Quad(Core,K-Size-1,K-Size,K,K-1);
                if (J>0 && J<Size-1)
                {
                    Spray(P,Normal,T,14.3f);
                    if (J<=8 && Rand.FRand()<.45f)
                        Spray(P+FVector(7.,0.,3.),Normal,T,10.5f);
                }
            }
        }
        // Fill trimmed ends at the two openings.
        for (int32 I : {First,First+Steps*Size})
        {
            const FVector N(I==First?-1.:1.,0.,0.);
            const FVector Center=Core.ProcVertexBuffer[I].Position;
            const int32 K=Core.ProcVertexBuffer.Num();
            Point(Core,Center+FVector(0.,20.*Sign,38.),N,FLinearColor(.02f,.033f,.009f));
            for (int32 J=0; J<Size-1; ++J)
            {
                for (int32 Id : {K,I+J,I+J+1}) Core.ProcIndexBuffer.Add(Id);
                if (J>0) Spray(Core.ProcVertexBuffer[I+J].Position,N,.54f,11.f);
            }
            for (int32 J=1; J<5; ++J) Spray(Center+FVector(0.,18.*Sign,J*16.),N,.61f,14.f);
        }

        // Keep room for the entire 3.04 m cap plus at least 5 cm and the
        // outermost tips on each side. The narrow row stops at the crossing.
        double Last=Begin;
        auto Shrubs=[&](double A, double B)
        {
            const int32 Count=FMath::FloorToInt((B-A)/48.);
            if (Count<1) return;
            for (int32 I=0; I<Count; ++I)
                Mound(FMath::Lerp(A,B,(I+.5)/Count),Rand.FRandRange(19.5f,23.f));
        };
        for (double X : {-8080.,-6580.,-5070.,-3570.})
        {
            if (X<Begin || X>End) continue;
            Shrubs(Last,X-177.);
            Last=X+177.;
        }
        Shrubs(Last,End);
    }

    void Finish()
    {
        if (!Body || !Tips) return;
        for (double Side : {-1.,1.})
        {
            Sign=Side;
            for (int32 I=0; I<2; ++I)
            {
                Plant(I?-6160.:-8940., I?-2582.:-6400.);
                auto* Mesh=NewObject<UProceduralMeshComponent>(Owner);
                Mesh->SetMobility(EComponentMobility::Static);
                Mesh->SetupAttachment(Owner->GetRootComponent());
                Mesh->SetCanEverAffectNavigation(false);
                Mesh->SetCollisionProfileName(TEXT("NoCollision"));
                Mesh->SetBoundsScale(1.02f);
                Mesh->SetMaterial(0,Body);
                Mesh->SetMaterial(1,Tips);
                Mesh->SetProcMeshSection(0,Core);
                Mesh->SetProcMeshSection(1,Leaves);
                Mesh->RegisterComponent();
                Triangles+=(Core.ProcIndexBuffer.Num()+Leaves.ProcIndexBuffer.Num())/3;
                Core.Reset();
                Leaves.Reset();
            }
        }
        UE_LOG(LogTemp,Display,TEXT("Hedge47 beds=4 mounds=%d sprays=%d triangles=%d"),Mounds,Sprays,Triangles);
    }
};
}
