#pragma once
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkinnedAsset.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"

// Original Rocketbox denim, refitted from the neutral bind skeleton.
// See Movement/Denim43-LICENSE.txt. No alteration of shared MetaHuman assets.
namespace HeroDenim43
{
static constexpr int32 BoneCount=8;
struct FThread
{
    FVector Rest,Normal;
    float W[BoneCount];
};
struct FJeans
{
    TWeakObjectPtr<UProceduralMeshComponent> Model;
    TWeakObjectPtr<USkeletalMeshComponent> Body;
    int32 Id[BoneCount]{};
    FTransform Inverse[BoneCount];
    TArray<FThread> Fabric;
    TArray<FVector> P,N;
    void Step()
    {
        if(!IsInGameThread())return;
        auto* Mesh=Model.Get();auto* Driver=Body.Get();
        if(!Mesh||!Driver||!Mesh->IsRegistered()||!Mesh->GetOwner()||Mesh->GetOwner()->IsHidden())return;
        const auto& Cache=Driver->GetComponentSpaceTransforms();
        FTransform Pose[BoneCount];
        for(int32 I=0;I<BoneCount;++I)
        {
            if(!Cache.IsValidIndex(Id[I]))return;
            Pose[I]=Inverse[I]*Cache[Id[I]];
        }
        for(int32 I=0;I<Fabric.Num();++I)
        {
            const FThread& V=Fabric[I];
            FVector Point=FVector::ZeroVector,Normal=FVector::ZeroVector;
            for(int32 J=0;J<BoneCount;++J)
            {
                if(V.W[J]<.000001f)continue;
                Point+=Pose[J].TransformPosition(V.Rest)*V.W[J];
                Normal+=Pose[J].TransformVectorNoScale(V.Normal)*V.W[J];
            }
            P[I]=Point;N[I]=Normal.GetSafeNormal();
        }
        Mesh->UpdateMeshSection(0,P,N,TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>());
    }
};

// The source and target bind poses face +Y, left thigh at +X. Map centre
// lines per leg with the actual femur, shin and ankle positions. Fade lateral
// offset towards the centre seam so both UV islands meet at the fly.
static FVector Axis(const FVector* J,int32 H,double T)
{
    return T<=1.?J[H]+(J[H+1]-J[H])*T:J[H+1]+(J[H+2]-J[H+1])*(T-1.);
}

static bool Fit(AActor* Owner,USkeletalMeshComponent* Body,const TInlineComponentArray<USkinnedMeshComponent*>& Parts)
{
    const TCHAR* Args=FCommandLine::Get();
    if(FParse::Param(Args,TEXT("NoDenim43"))||!Owner||!Body||!Body->GetSkeletalMeshAsset())return false;
    // Identify the original mesh section before any change. The shirt and
    // running shorts are different material slots on one generated outfit.
    USkinnedMeshComponent* Outfit=nullptr;
    TArray<int32> Shorts;
    for(auto* Part:Parts)
    {
        if(!Part||Part==Body||!Part->GetSkinnedAsset())continue;
        const auto& Slots=Part->GetSkinnedAsset()->GetMaterials();
        for(int32 I=0;I<Slots.Num();++I)
        {
            const auto& Slot=Slots[I];
            FString Label=Slot.MaterialSlotName.ToString();
            if(Slot.MaterialInterface)Label+=Slot.MaterialInterface->GetName();
            if(!Label.Contains(TEXT("Short")))continue;
            if(!Outfit)Outfit=Part;
            if(Part==Outfit)Shorts.Add(I);
        }
    }
    if(!Outfit||!Shorts.Num())
    {
        UE_LOG(LogTemp,Warning,TEXT("Denim43 short material not found, keeping default"));
        return false;
    }
    auto State=MakeShared<FJeans>();
    const FReferenceSkeleton& Skel=Body->GetSkeletalMeshAsset()->GetRefSkeleton();
    const TCHAR* Labels[BoneCount]={TEXT("pelvis"),TEXT("spine_01"),TEXT("thigh_l"),TEXT("calf_l"),TEXT("foot_l"),TEXT("thigh_r"),TEXT("calf_r"),TEXT("foot_r")};
    FVector Dest[BoneCount],Src[BoneCount];
    for(int32 I=0;I<BoneCount;++I)
    {
        State->Id[I]=Skel.FindBoneIndex(FName(Labels[I]));
        if(State->Id[I]<0)return false;
        FTransform Bind=FTransform::Identity;
        for(int32 J=State->Id[I];J>=0;J=Skel.GetParentIndex(J))Bind*=Skel.GetRefBonePose()[J];
        Bind.NormalizeRotation();State->Inverse[I]=Bind.Inverse();Dest[I]=Bind.GetLocation();
        UE_LOG(LogTemp,Display,TEXT("Denim43 bind %s %s"),Labels[I],*Dest[I].ToString());
    }
    if(Dest[2].X<=Dest[5].X||Dest[2].Z<=Dest[3].Z||Dest[3].Z<=Dest[4].Z)return false;
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Movement/Denim43.bin")))||Bytes.Num()<108)return false;
    FMemoryReader Input(Bytes);
    int32 Sig=0,Count=0,Ni=0;
    Input<<Sig<<Count<<Ni;
    constexpr int32 PixelBytes=1024*1024*4;
    if(Sig!=0x33344D44||Count<100||Count>16000||Ni<300||Ni%3||Ni>90000||
        Bytes.Num()!=108+64*Count+4*Ni+PixelBytes)return false;
    for(auto& S:Src)
    {
        float X,Y,Z;Input<<X<<Y<<Z;S=FVector(X,Y,Z);
    }
    float Rise=0.f,Width=1.f,Seat=1.f,Hem=0.f,Depth=1.f,Wash=.94f,Forward=0.f;
    FParse::Value(Args,TEXT("DenimWidth43="),Width);
    FParse::Value(Args,TEXT("DenimSeat43="),Seat);
    FParse::Value(Args,TEXT("DenimRise43="),Rise);
    FParse::Value(Args,TEXT("DenimHem43="),Hem);
    FParse::Value(Args,TEXT("DenimDepth43="),Depth);
    FParse::Value(Args,TEXT("DenimWash43="),Wash);
    FParse::Value(Args,TEXT("DenimForward43="),Forward);
    const FVector Mid=.5*(Dest[2]+Dest[5]);
    const double Size=FMath::Clamp((Mid.Z-Dest[4].Z)/(Src[2].Z-Src[4].Z),.98,1.24);
    State->Fabric.Reserve(Count);State->P.Reserve(Count);State->N.Reserve(Count);
    TArray<FVector2D> UV;UV.Reserve(Count);
    TArray<FProcMeshTangent> Tangents;Tangents.Reserve(Count);
    for(int32 I=0;I<Count;++I)
    {
        float F[16];Input.Serialize(F,sizeof(F));
        FThread& V=State->Fabric.AddDefaulted_GetRef();
        const double Z=F[2],X=F[0],Y=F[1];
        const int32 H=X>0?2:5;
        const double Along=Z>Src[H+1].Z?(Src[H].Z-Z)/(Src[H].Z-Src[H+1].Z):1.+(Src[H+1].Z-Z)/(Src[H+1].Z-Src[H+2].Z);
        const FVector A=Axis(Src,H,Along),B=Axis(Dest,H,Along);
        const double SeatMix=FMath::SmoothStep(63.,84.,Z);
        const double Cuff=1.-FMath::SmoothStep(5.,27.,Z);
        const double Knee=FMath::SmoothStep(29.,48.,Z)*(1.-FMath::SmoothStep(54.,73.,Z));
        const double Ease=Width*(1.145+.087*Knee-.207*Cuff+.31*(Size-1.));
        const double BaseX=B.X+(X-A.X)*Ease;
        const double BaseY=B.Y+(Y-A.Y)*Ease*Depth;
        const double SeatX=Mid.X+X*Seat*(1.066+.24*(Size-1.));
        const double SeatY=Mid.Y+(Y*1.124-1.22)*Seat*Depth+Forward;
        const double FittedZ=FMath::Lerp(B.Z,Mid.Z+(Z-Src[2].Z)*Size+Rise,SeatMix)+(6.2+Hem)*Cuff;
        V.Rest=FVector(FMath::Lerp(BaseX,SeatX,SeatMix),FMath::Lerp(BaseY,SeatY,SeatMix),FittedZ);
        V.Normal=FVector(F[3],F[4],F[5]).GetSafeNormal();
        if(V.Rest.ContainsNaN()||V.Normal.ContainsNaN()||V.Normal.IsNearlyZero())return false;
        double Weight=0.;
        for(int32 J=0;J<BoneCount;++J)
        {
            V.W[J]=F[8+J];Weight+=V.W[J];
            if(V.W[J]<0.f||V.W[J]>1.0001f)return false;
        }
        if(!FMath::IsNearlyEqual(Weight,1.,.001))return false;
        State->P.Add(V.Rest);State->N.Add(V.Normal);
        UV.Emplace(F[6],F[7]);
        FVector Tangent,Bitangent;V.Normal.FindBestAxisVectors(Tangent,Bitangent);
        Tangents.Emplace(Tangent,false);
    }
    TArray<int32> Tris;Tris.SetNumUninitialized(Ni);
    Input.Serialize(Tris.GetData(),4*Ni);
    if(Input.IsError())return false;
    for(int32 Id:Tris)if(Id<0||Id>=Count)return false;
    auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Golden/M_Stone.M_Stone"));
    if(!Base)return false;
    const TConstArrayView64<uint8> Pixels(Bytes.GetData()+Input.Tell(),PixelBytes);
    auto* Albedo=UTexture2D::CreateTransient(1024,1024,PF_B8G8R8A8,NAME_None,Pixels);
    if(!Albedo)return false;
    Albedo->SRGB=true;Albedo->UpdateResource();
    auto* Mesh=NewObject<UProceduralMeshComponent>(Owner,TEXT("IndigoDenim43"));
    Mesh->SetupAttachment(Body);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetCastShadow(true);
    Mesh->SetLightingChannels(true,true,false);
    Mesh->CreateMeshSection(0,State->P,Tris,State->N,UV,TArray<FColor>(),Tangents,false);
    auto* Material=UMaterialInstanceDynamic::Create(Base,Mesh);
    Material->SetTextureParameterValue(TEXT("Albedo"),Albedo);
    Material->SetVectorParameterValue(TEXT("Tint"),FLinearColor(Wash,Wash,Wash,1.f));
    Material->SetScalarParameterValue(TEXT("Roughness"),.88f);
    Material->SetScalarParameterValue(TEXT("Specular"),.217f);
    Mesh->SetMaterial(0,Material);
    Mesh->RegisterComponent();State->Model=Mesh;State->Body=Body;
    if(!Mesh->IsRegistered())return false;
    // The driver owns this delegate, which holds only weak object pointers. It
    // runs after the body post-process, keeping jog poses in the same frame.
    const FDelegateHandle Handle=Body->RegisterOnBoneTransformsFinalizedDelegate(
        FOnBoneTransformsFinalizedMultiCast::FDelegate::CreateLambda([State](){State->Step();}));
    if(!Handle.IsValid()){Mesh->DestroyComponent();return false;}
    State->Step();
    for(int32 I:Shorts)
        for(int32 Lod=0;Lod<Outfit->GetNumLODs();++Lod)Outfit->ShowMaterialSection(I,INDEX_NONE,false,Lod);
    UE_LOG(LogTemp,Display,TEXT("Denim43 fitted %d vertices, %d triangles, %d slots hidden, LOD count %d"),Count,Ni/3,Shorts.Num(),Outfit->GetNumLODs());
    return true;
}
}
