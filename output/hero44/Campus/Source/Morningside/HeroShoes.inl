#pragma once
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

// One compact right-foot last. Mirror the vertices, not the component transform,
// so culling stays correct on the left foot. Coordinates are in UE centimetres.
namespace HeroShoes42
{
inline bool Load(UProceduralMeshComponent* Mesh, bool bRight, const FString& Path,
                 FVector Scale=FVector::OneVector, FVector Offset=FVector::ZeroVector)
{
    if(!Mesh || Scale.GetMin()<=0.) return false;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num()<12) return false;
    FMemoryReader File(Bytes);
    int32 Magic=0,Count=0,Num=0;
    File<<Magic<<Count<<Num;
    if(Magic!=0x32345348 || Count<3 || Count>100000 || Num<3 || Num>600000 || Num%3 ||
       Bytes.Num()!=12+28*Count+4*Num) return false;
    TArray<FVector> Positions,Normals;
    TArray<FColor> Colors;
    TArray<FProcMeshTangent> Tangents;
    TArray<int32> Indices;
    Positions.Reserve(Count); Normals.Reserve(Count); Colors.Reserve(Count); Tangents.Reserve(Count);
    const FVector SignedScale(Scale.X,bRight?Scale.Y:-Scale.Y,Scale.Z);
    for(int32 I=0; I<Count; ++I)
    {
        float V[6];
        uint8 RGB[4];
        File.Serialize(V,24); File.Serialize(RGB,4);
        FVector P=FVector(V[0],V[1],V[2])*SignedScale+Offset;
        FVector N=(FVector(V[3],V[4],V[5])/SignedScale).GetSafeNormal();
        if(P.ContainsNaN() || N.ContainsNaN() || N.IsNearlyZero()) return false;
        Positions.Add(P); Normals.Add(N);
        Colors.Add(FLinearColor::FromSRGBColor(FColor(RGB[0],RGB[1],RGB[2])).ToFColor(false));
        FVector T,B;
        N.FindBestAxisVectors(T,B);
        Tangents.Emplace(T,false);
    }
    Indices.SetNumUninitialized(Num);
    File.Serialize(Indices.GetData(),Num*4);
    if(File.IsError()) return false;
    for(int32 Id:Indices) if(Id<0 || Id>=Count) return false;
    if(!bRight) for(int32 K=0; K<Num; K+=3) Swap(Indices[K+1],Indices[K+2]);
    auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
    if(!Parent) return false;
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->CreateMeshSection(0,Positions,Indices,Normals,TArray<FVector2D>(),Colors,Tangents,false);
    auto* Mat=UMaterialInstanceDynamic::Create(Parent,Mesh);
    Mat->SetVectorParameterValue(TEXT("Tint"),FLinearColor::White);
    Mat->SetScalarParameterValue(TEXT("Roughness"),.72f);
    Mesh->SetMaterial(0,Mat);
    return true;
}
}
