// The two open leaves are part of the existing south portico mesh. Separate
// just those faces into moving panels, retaining the glass, hardware and pulls.
#pragma once
#include "Components/BoxComponent.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"

namespace
{
struct FLowDoor46
{
    AActor* Owner;
    UStaticMesh* Cube = nullptr;
    static constexpr double Hinge = 188.6;
    static constexpr double Plane = 7657.;
    static constexpr double Sill = 900.;
    static constexpr const TCHAR* FinishNames[] = {
        TEXT("Columbia_Iron"), TEXT("Columbia_LeadGlass"), TEXT("Columbia_Bronze"), TEXT("Columbia_Gilt")
    };
    struct FPart
    {
        int32 Slot = 0;
        TArray<int32> Indices;
    };
    TMap<const RValue*, FPart> Parts;
    FProcMeshSection Surfaces[2][4];

    FLowDoor46(AActor* Site, bool Enabled, const RValue& Entries) : Owner(Site)
    {
        if (!Enabled || !Entries.IsArray()) return;
        // Fail open for an older or revised export. No original vertex may be
        // removed until both complete, disconnected sets have been identified.
        int32 Count[2][4] = {};
        for (const RValue& Mesh : Entries.GetArray())
        {
            if (!Mesh.IsObject() || Field(Mesh,"name") != TEXT("Low • Rotunda and portico")) continue;
            const FString Mat = Field(Mesh,"material");
            int32 Slot = 0;
            while (Slot < 4 && Mat != FinishNames[Slot]) ++Slot;
            if (Slot == 4 || !Mesh.HasMember("collision") || !Mesh["collision"].IsBool() ||
                Mesh["collision"].GetBool()) continue;
            if (!Mesh.HasMember("vertices") || !Mesh.HasMember("indices")) return;
            const auto& V = Mesh["vertices"];
            const auto& I = Mesh["indices"];
            if (!V.IsArray() || V.Size()%3 || !I.IsArray() || I.Size()%3) return;
            FPart Part;
            Part.Slot = Slot;
            TArray<uint8> Used;
            Used.Init(0,V.Size()/3);
            for (unsigned J=0; J<I.Size(); J+=3)
            {
                int32 Id[3];
                int32 Side = INDEX_NONE;
                bool Select = true;
                for (unsigned K=0; K<3; ++K)
                {
                    if (!I[J+K].IsInt() || !Used.IsValidIndex(I[J+K].GetInt())) return;
                    Id[K] = I[J+K].GetInt();
                    const unsigned N = Id[K]*3;
                    if (!V[N].IsNumber() || !V[N+1].IsNumber() || !V[N+2].IsNumber()) return;
                    const double X = V[N].GetDouble(), Y = V[N+1].GetDouble(), Z = V[N+2].GetDouble();
                    if (K==0) Side = X>0 ? 1 : 0;
                    const double Local = Side ? Y-77.631 : Y-75.769;
                    Select &= (X>0)==(Side==1) && FMath::Abs(FMath::Abs(X)-2.232)<.222 &&
                        FMath::Abs(Local)<.943 && Z>9.002 && Z<12.466;
                }
                for (int32 Index : Id)
                {
                    Used[Index] |= Select ? 1 : 2;
                    if (Used[Index]==3) return;
                    if (Select) Part.Indices.Add(Index);
                }
                if (Select) ++Count[Side][Slot];
            }
            if (!Part.Indices.IsEmpty()) Parts.Add(&Mesh,MoveTemp(Part));
        }
        constexpr int32 Expected[] = {12,4,192,184};
        for (const auto& Side : Count)
            for (int32 K=0; K<4; ++K)
                if (Side[K]!=Expected[K]) return;
        Cube = LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    }

    void Set(const FString&, const FString&, TArray<FVector>& Points, const RValue& Mesh, bool Solid)
    {
        if (!Cube || Solid) return;
        const FPart* Part = Parts.Find(&Mesh);
        if (!Part) return;
        const auto& Indices = Part->Indices;
        for (int32 J=0; J<Indices.Num(); J+=3)
        {
            const int32 Side = Points[Indices[J]].Y>0 ? 1 : 0;
            const double Sign = Side ? 1. : -1.;
            FProcMeshSection& Section = Surfaces[Side][Part->Slot];
            FVector P[3];
            for (int32 K=0; K<3; ++K)
            {
                const FVector& Source = Points[Indices[J+K]];
                // Both pulls belong near the meeting stile. The old left
                // pull was at the hinge. Rotate the entire brass pair by pi.
                const double Turn = (!Side && Part->Slot==3) ? -1. : 1.;
                P[K] = FVector(Turn*(Source.Y-Sign*223.2),
                    -Sign*94.2-Turn*(Source.X-7670.-Sign*93.1),Source.Z-Sill);
            }
            const FVector N = ((P[2]-P[0])^(P[1]-P[0])).GetSafeNormal();
            const FVector U = (N^(FMath::Abs(N.Z)<.79 ? FVector::UpVector : FVector::ForwardVector)).GetSafeNormal();
            for (const FVector& At : P)
            {
                FProcMeshVertex Corner;
                Corner.Position = At;
                Corner.Normal = N;
                Corner.Tangent = FProcMeshTangent(U,false);
                Corner.UV0 = FVector2D(At|U,At|(N^U))/150.;
                Corner.Color = FColor::White;
                Section.SectionLocalBox += At;
                Section.ProcIndexBuffer.Add(Section.ProcVertexBuffer.Add(Corner));
            }
        }
        // The importer skips degenerate triangles. No frame or wall vertex
        // shares these indices, as checked above.
        for (int32 Id : Indices) Points[Id] = FVector(Plane,0.,Sill);
    }

    void Finish(const TMap<FString,FCampusSurface>& Materials)
    {
        if (!Cube) return;
        auto* Bronze = Materials.FindRef(FinishNames[2]).Shader;
        auto Trim = [&](USceneComponent* Parent, FVector Center, FVector Size, bool Fixed)
        {
            auto* Piece = NewObject<UStaticMeshComponent>(Owner);
            Piece->SetMobility(Fixed ? EComponentMobility::Static : EComponentMobility::Movable);
            Piece->SetupAttachment(Parent);
            Piece->SetStaticMesh(Cube);
            Piece->SetMaterial(0,Bronze);
            Piece->SetRelativeLocation(Center);
            Piece->SetRelativeScale3D(Size/100.);
            Piece->SetCanEverAffectNavigation(false);
            Piece->SetCollisionProfileName(Fixed ? TEXT("BlockAll") : TEXT("NoCollision"));
            if (Fixed) Piece->ComponentTags.Add(TEXT("LowJamb46"));
            Piece->RegisterComponent();
        };
        USceneComponent* Root = Owner->GetRootComponent();
        USceneComponent* Pivots[2];
        for (int32 Side=0; Side<2; ++Side)
        {
            const double Sign = Side ? 1. : -1.;
            Trim(Root,{Plane,Sign*210.5,1073.5},{16.,44.,347.},true);
            Trim(Root,{Plane-9.,Sign*215.,1073.5},{3.2,4.6,347.},true);
            auto* Pivot = NewObject<USceneComponent>(Owner);
            Pivots[Side] = Pivot;
            Pivot->SetMobility(EComponentMobility::Movable);
            Pivot->SetupAttachment(Root);
            Pivot->SetRelativeLocation({Plane,Hinge*Sign,Sill});
            Pivot->RegisterComponent();
            auto* Panel = NewObject<UProceduralMeshComponent>(Owner);
            Panel->SetMobility(EComponentMobility::Movable);
            Panel->SetupAttachment(Pivot);
            Panel->SetCanEverAffectNavigation(false);
            Panel->SetCollisionProfileName(TEXT("NoCollision"));
            for (int32 K=0; K<4; ++K)
            {
                Panel->SetMaterial(K,Materials.FindRef(FinishNames[K]).Shader);
                Panel->SetProcMeshSection(K,Surfaces[Side][K]);
            }
            Panel->RegisterComponent();
            if (Side) Trim(Pivot,{-6.3,-188.1,173.4},{1.7,3.2,346.},false);
            auto* Body = NewObject<UBoxComponent>(Owner);
            Body->SetMobility(EComponentMobility::Movable);
            Body->SetupAttachment(Pivot);
            Body->SetCanEverAffectNavigation(false);
            Body->SetRelativeLocation({0.,-94.2*Sign,173.4});
            Body->InitBoxExtent({7.,94.4,173.});
            Body->SetCollisionProfileName(TEXT("BlockAllDynamic"));
            Body->ComponentTags.Add(TEXT("LowLeaf46"));
            Body->RegisterComponent();
        }
        // Open toward the foyer early enough to clear a running visitor on
        // either approach. The larger hold zone keeps the swing area free.
        FTimerHandle Handle;
        Owner->GetWorld()->GetTimerManager().SetTimer(Handle,FTimerDelegate::CreateWeakLambda(Owner,
            [Site=Owner, Left=Pivots[0], Right=Pivots[1], T=0., Near=false]() mutable
            {
                const auto* PC = Site->GetWorld()->GetFirstPlayerController();
                const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
                if (!Pawn) return;
                const FVector P = Pawn->GetActorLocation();
                const double X = P.X-Plane;
                Near = X > (Near ? -455. : -362.) && X < (Near ? 510. : 464.) &&
                    FMath::Abs(P.Y) < (Near ? 325. : 231.) && P.Z>835. && P.Z<1290.;
                const double Next = FMath::Clamp(T+(Near ? 1./33. : -1./52.),0.,1.);
                if (Next==T) return;
                T = Next;
                const double Angle = 89.*T*T*(3.-2.*T);
                Left->SetRelativeRotation(FRotator(0.,-Angle,0.));
                Right->SetRelativeRotation(FRotator(0.,Angle,0.));
            }),1.f/60.f,true);
        UE_LOG(LogTemp,Display,TEXT("LowDoor46 paired leaves=2 faces=784 pulls=4"));
    }
};
}
