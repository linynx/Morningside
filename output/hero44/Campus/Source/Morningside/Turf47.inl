// South Field. Each turf root lies on the original rendered grass triangles,
// including the crossfall and setback at the library. Source axes are exchanged
// in ToWorld(), so top faces have negative signed area in UE coordinates.
#pragma once
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"

namespace
{
struct FTurf47
{
    static constexpr double TileSize = 250.; // centimetres
    static constexpr double Reach = 865.; // shader folds the last blades away by 810 cm
    static constexpr double Retain = Reach+84.;

    struct FFacet
    {
        FVector A, AB, AC;
        double InvDet;

        bool Ground(double X, double Y, double& Z) const
        {
            X -= A.X;
            Y -= A.Y;
            const double B = (X*AC.Y-Y*AC.X)*InvDet;
            if (B<0. || B>1.) return false;
            const double C = (AB.X*Y-AB.Y*X)*InvDet;
            if (C<0. || B+C>1.) return false;
            Z = A.Z + B*AB.Z + C*AC.Z;
            return true;
        }
    };

    struct FCell
    {
        TArray<int32> Faces;
        double Bottom=MAX_dbl, Top=-MAX_dbl;
        double Range2(FIntPoint Id, const FVector& Eye) const
        {
            const double X = FMath::Max(0., FMath::Abs(Eye.X-(Id.X+.5)*TileSize)-TileSize*.5);
            const double Y = FMath::Max(0., FMath::Abs(Eye.Y-(Id.Y+.5)*TileSize)-TileSize*.5);
            const double Z = Eye.Z-FMath::Clamp(Eye.Z, Bottom, Top);
            return X*X+Y*Y+Z*Z;
        }
    };

    struct FField
    {
        TArray<FFacet> Facets;
        TMap<FIntPoint,FCell> Cells;
        TMap<FIntPoint,UProceduralMeshComponent*> Active;
        TArray<UProceduralMeshComponent*> Free;
        FProcMeshSection Work;
        FVector LastEye = FVector::ZeroVector;
        int32 Tufts=0, Blades=0, Seeds=0;
        bool Settled=false, Reported=false;

        static UProceduralMeshComponent* MakePatch(AActor* Site, UMaterialInterface* Blade)
        {
            auto* Patch = NewObject<UProceduralMeshComponent>(Site);
            Patch->SetMobility(EComponentMobility::Movable);
            Patch->SetupAttachment(Site->GetRootComponent());
            Patch->SetCanEverAffectNavigation(false);
            Patch->SetCollisionProfileName(TEXT("NoCollision"));
            Patch->SetGenerateOverlapEvents(false);
            Patch->SetCastShadow(false);
            Patch->SetBoundsScale(1.03f);
            Patch->SetMaterial(0,Blade);
            Patch->RegisterComponent();
            return Patch;
        }

        // UV0.y is the true vertex height above a buried root. The material
        // tapers the geometry into the soil with camera distance, before its
        // tile is recycled. The whole tuft shares a single wind phase.
        void Tuft(FVector Root, FRandomStream& R)
        {
            const float Patch = FMath::PerlinNoise2D(FVector2D(Root.X,Root.Y)*.019);
            const bool Center = FMath::Abs(Root.Y)<500.;
            const float Height = FMath::Clamp((Center? 3.49f:3.92f)+Patch*1.93f+
                R.FRandRange(-.92f,.82f),2.25f,5.4f);
            const float Tone = R.FRandRange(.77f,1.14f)+Patch*.21f;
            const float Dry = FMath::Clamp(.06f-Patch*.19f + R.FRandRange(-.21f,.19f),0.f,.5f);
            const float Phase = R.FRand();
            const FVector Up = FVector::UpVector;
            const FLinearColor Leaf = FLinearColor((Center?.046f:.062f)+.093f*Dry,
                (Center?.109f:.131f)+.03f*Dry,.019f+.012f*Dry)*Tone;
            const FLinearColor Sun(.107f,.189f,.031f);
            Root.Z -= .58;
            ++Tufts;
            auto& Vertices = Work.ProcVertexBuffer;
            auto& Indices = Work.ProcIndexBuffer;
            auto Point = [&](const FVector& Pos, const FVector& Side, const FVector& N, const FColor& Ink)
            {
                FProcMeshVertex& V = Vertices.AddDefaulted_GetRef();
                V.Position=Pos;
                V.Normal=N;
                V.Tangent=FProcMeshTangent(Side,false);
                V.UV0=FVector2D(Phase,Pos.Z-Root.Z);
                V.Color=Ink;
                Work.SectionLocalBox+=Pos;
            };
            auto Tri = [&](int32 I, int32 J, int32 K)
            {
                Indices.Add(I);
                Indices.Add(J);
                Indices.Add(K);
            };

            const int32 Count = R.RandRange(Center?7:6,Center?11:9);
            float Angle = Phase*2.f*PI;
            for (int32 J=0; J<Count; ++J)
            {
                Angle += 2.39996f+R.FRandRange(-.23f,.23f);
                float S,C;
                FMath::SinCos(&S,&C,Angle);
                const FVector Out(C,S,0.), Side(-S,C,0.);
                const bool Curved = J==0;
                const double H = Height*(Curved? R.FRandRange(.88f,1.17f):R.FRandRange(.49f,1.11f));
                const double W = R.FRandRange(.128f,.306f); // blade half-width
                const double Bend = H*R.FRandRange(.14f,.89f);
                const FVector N = (Up+Out*.31).GetSafeNormal();
                // Several laterally spreading tillers fill the cut sward
                // between the tuft centers instead of growing in tight rows.
                const double Spread = J<2?1.46:4.02;
                const FVector Base = Root+Out*(R.FRandRange(-.97f,.96f)*Spread)
                                         +Side*(R.FRandRange(-.90f,.94f)*Spread);
                const FVector Tip = Base+Up*H+Out*Bend+Side*R.FRandRange(-.73f,.73f);
                const float Light = R.FRandRange(.81f,1.22f);
                const auto Low = (Leaf*(.55f*Light)).ToFColor(false);
                const auto High = ((Leaf*.89f+Sun*.42f)*Light).ToFColor(false);
                const int32 Start = Vertices.Num();
                Point(Base-Side*W,Side,N,Low);
                Point(Base+Side*W,Side,N,Low);
                if (Curved)
                {
                    const FVector Mid = Base+Up*(H*.63)+Out*(Bend*.28);
                    const auto Green = (Leaf*Light).ToFColor(false);
                    Point(Mid-Side*(W*.83),Side,N,Green);
                    Point(Mid+Side*(W*.83),Side,N,Green);
                    Tri(Start,Start+1,Start+2);
                    Tri(Start+2,Start+1,Start+3);
                }
                Point(Tip,Side,N,High);
                const int32 Last = Vertices.Num()-1;
                Tri(Last-2,Last-1,Last);
            }
            Blades+=Count;

            // A few uncut stems, with alternating spikelets near their tips.
            if (R.FRand()>.003f) return;
            ++Seeds;
            const FVector Axis(0.,1.,0.);
            const FVector Head = Root+FVector(R.FRandRange(-1.f,2.f),.48,Height*1.7);
            const auto Husk = FLinearColor(.30f,.30f,.081f).ToFColor(false);
            const auto Green = (Leaf*.8f).ToFColor(false);
            const int32 Start = Vertices.Num();
            Point(Root-Axis*.09,Axis,Up,Green);
            Point(Root+Axis*.09,Axis,Up,Green);
            Point(Head-Axis*.048,Axis,Up,Husk);
            Point(Head+Axis*.048,Axis,Up,Husk);
            Tri(Start,Start+1,Start+2);
            Tri(Start+2,Start+1,Start+3);
            for (int32 J=0; J<5; ++J)
            {
                const FVector P = FMath::Lerp(Head,Root,.032*(J+1));
                const FVector ReachOut = (J%2? 1. : -1.)*FVector(.23,.28,0.);
                const int32 I=Vertices.Num();
                Point(P,Axis,Up,Green);
                Point(P+ReachOut+Up*.55,Axis,Up,Husk);
                Point(P+Up*.66,Axis,Up,Husk);
                Tri(I,I+1,I+2);
            }
        }

        void Fill(FIntPoint Id)
        {
            // Identical grass when a player returns from across campus. A
            // stratified lattice keeps density uniform on narrow triangles.
            const bool Center = FMath::Abs((Id.Y+.5)*TileSize)<500.;
            const int32 Rows = Center?29:24;
            Work.ProcVertexBuffer.Reset(Rows*Rows*30);
            Work.ProcIndexBuffer.Reset(Rows*Rows*35);
            Work.SectionLocalBox.Init();
            const auto& Cell = Cells.FindChecked(Id);
            const uint32 Hash = (uint32(Id.X)*73856093u) ^ (uint32(Id.Y)*19349663u);
            FRandomStream R(int32(Hash & 0x7fffffffu));
            const double Pitch = TileSize/Rows;
            for (int32 I=0; I<Rows; ++I)
            {
                for (int32 J=0; J<Rows; ++J)
                {
                    const double X = Id.X*TileSize+(I+R.FRand())*Pitch;
                    const double Y = Id.Y*TileSize+(J+R.FRand())*Pitch;
                    // Parts of the original turf continue beneath both
                    // axial curbs and the new planting beds.
                    if (FMath::Abs(Y)>=700. && FMath::Abs(Y)<946.) continue;
                    double Z=0.;
                    for (int32 Index : Cell.Faces)
                    {
                        if (!Facets[Index].Ground(X,Y,Z)) continue;
                        Tuft({X,Y,Z},R);
                        break;
                    }
                }
            }
        }

        void Update(AActor* Site, UMaterialInterface* Blade)
        {
            const auto* PC = Site->GetWorld()->GetFirstPlayerController();
            if (!PC || !PC->PlayerCameraManager) return;
            FVector Eye;
            FRotator Rotation;
            PC->GetPlayerViewPoint(Eye,Rotation);
            if (Settled && FVector::DistSquared(Eye,LastEye)<144.) return;
            LastEye = Eye;

            // Hysteresis avoids recycling the same patch each time the
            // camera bobs near a tile edge. Recycle pending tiles first.
            const int32 OldFree=Free.Num();
            for (auto It=Active.CreateIterator(); It; ++It)
            {
                if (Cells.FindChecked(It.Key()).Range2(It.Key(),Eye) <= Retain*Retain) continue;
                Free.Add(It.Value());
                It.RemoveCurrent();
            }
            struct FNear {FIntPoint Id; double D;};
            TArray<FNear,TInlineAllocator<72>> Needed;
            const int32 X0=FMath::FloorToInt((Eye.X-Reach)/TileSize);
            const int32 X1=FMath::FloorToInt((Eye.X+Reach)/TileSize);
            const int32 Y0=FMath::FloorToInt((Eye.Y-Reach)/TileSize);
            const int32 Y1=FMath::FloorToInt((Eye.Y+Reach)/TileSize);
            for (int32 X=X0; X<=X1; ++X)
            {
                for (int32 Y=Y0; Y<=Y1; ++Y)
                {
                    const FIntPoint Id(X,Y);
                    const auto* Cell=Cells.Find(Id);
                    if (!Cell || Active.Contains(Id)) continue;
                    const double D = Cell->Range2(Id,Eye);
                    if (D<=Reach*Reach) Needed.Add(FNear{Id,D});
                }
            }
            Needed.Sort([](const FNear& A, const FNear& B) { return A.D<B.D; });

            // Bound geometry construction per update. Distinct vacant
            // components are reused, even after a long-distance map jump.
            constexpr int32 Budget=3;
            const int32 Count=FMath::Min(Needed.Num(),Budget);
            for (int32 K=0; K<Count; ++K)
            {
                const FIntPoint Id=Needed[K].Id;
                Fill(Id);
                auto* Mesh = Free.IsEmpty()? MakePatch(Site,Blade) : Free.Pop(EAllowShrinking::No);
                if (Work.ProcIndexBuffer.IsEmpty()) Mesh->ClearAllMeshSections();
                else Mesh->SetProcMeshSection(0,Work);
                Active.Add(Id,Mesh);
            }
            for (int32 I=OldFree; I<Free.Num(); ++I) Free[I]->ClearAllMeshSections();
            Settled = Count==Needed.Num();
            if (!Reported && Settled && !Active.IsEmpty() && Tufts>0)
            {
                Reported=true;
                UE_LOG(LogTemp,Display,TEXT("Turf47 streaming active=%d builtTufts=%d blades=%d seedheads=%d"),
                    Active.Num(),Tufts,Blades,Seeds);
            }
        }
    };

    AActor* Owner;
    UMaterialInterface* Material;
    TSharedPtr<FField> FieldData;
    double Area=0.;

    FTurf47(AActor* Site, bool Enabled, UMaterialInterface* BladeShader)
        : Owner(Site), Material(BladeShader)
    {
        if (Enabled && Material) FieldData=MakeShared<FField>();
    }

    void Consider(const FString& Name, const FString& Mat, const TArray<FVector>& Positions,
                  const RValue& Mesh, bool Solid)
    {
        if (!FieldData || Solid || Name!=TEXT("Garden • Front lawns") ||
            (Mat!=TEXT("Grass") && Mat!=TEXT("Grass3"))) return;
        const auto& I=Mesh["indices"];
        for (unsigned J=0; J+2<I.Size(); J+=3)
        {
            const int32 IA=I[J].GetInt(), IB=I[J+1].GetInt(), IC=I[J+2].GetInt();
            if (!Positions.IsValidIndex(IA) || !Positions.IsValidIndex(IB) ||
                !Positions.IsValidIndex(IC)) continue;
            const FVector A=Positions[IA], B=Positions[IB], C=Positions[IC];
            const FVector Center=(A+B+C)/3.;
            if (Center.X<=-10300. || Center.X>=-2200. || FMath::Abs(Center.Y)>=4800.) continue;
            const FVector AB=B-A, AC=C-A;
            const double Det=AB.X*AC.Y-AB.Y*AC.X;
            if (Det>=-.1) continue; // side skirts, downward caps, slivers below 0.05 cm²
            Area-=Det*.00005;
            const int32 Index=FieldData->Facets.Add(FFacet{A,AB,AC,1./Det});
            const FVector Lo=A.ComponentMin(B).ComponentMin(C);
            const FVector Hi=A.ComponentMax(B).ComponentMax(C);
            for (int32 X=FMath::FloorToInt(Lo.X/TileSize); X<=FMath::FloorToInt(Hi.X/TileSize); ++X)
            {
                for (int32 Y=FMath::FloorToInt(Lo.Y/TileSize); Y<=FMath::FloorToInt(Hi.Y/TileSize); ++Y)
                {
                    auto& Cell=FieldData->Cells.FindOrAdd(FIntPoint(X,Y));
                    Cell.Faces.Add(Index);
                    Cell.Bottom=FMath::Min(Cell.Bottom,Lo.Z);
                    Cell.Top=FMath::Max(Cell.Top,Hi.Z+18.);
                }
            }
        }
    }

    void Finish()
    {
        if (!FieldData || FieldData->Cells.IsEmpty()) return;
        // Registered components belong to the site and retain the material.
        // Only the plain mesh index and pool outlive the scene parser.
        FieldData->Free.Add(FField::MakePatch(Owner,Material));
        FTimerHandle Handle;
        Owner->GetWorld()->GetTimerManager().SetTimer(Handle,
            FTimerDelegate::CreateWeakLambda(Owner,[Site=Owner,Blade=Material,Data=FieldData]()
            {
                Data->Update(Site,Blade);
            }),1.f/30.f,true);
        UE_LOG(LogTemp,Display,TEXT("Turf47 facets=%d cells=%d planM2=%.2f"),
            FieldData->Facets.Num(), FieldData->Cells.Num(), Area);
    }
};
}
