#pragma once
#include "Components/RectLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

// The sky light in this forward-facing plaza is a single cubemap. Approximate
// the broad north-sky opening and reflected paving light in channel 1 only.
// Keep daylight modulated by the world clock and retain the sun's own shadows.
namespace PlazaBounce42
{
static void Fabric(USkinnedMeshComponent* Garment)
{
    for(int32 i=0;i<Garment->GetNumMaterials();++i)
    {
        UMaterialInterface* Base=Garment->GetMaterial(i);
        if(!Base)continue;
        const FString Label=Base->GetName();
        const bool Tee=Label.Contains(TEXT("Shirt"));
        if(!Tee&&!Label.Contains(TEXT("Short")))continue;
        TArray<FMaterialParameterInfo> Parameters;
        TArray<FGuid> Identifiers;
        Base->GetAllVectorParameterInfo(Parameters,Identifiers);
        UMaterialInstanceDynamic* Coat=Garment->CreateDynamicMaterialInstance(i,Base);
        if(!Coat)continue;
        const FLinearColor Color=Tee?FLinearColor(.059,.109,.171):FLinearColor(.018,.027,.044);
        for(const FMaterialParameterInfo& Info:Parameters)
        {
            FLinearColor Old;
            Base->GetVectorParameterValue(Info,Old);
            const FString Tag=Info.Name.ToString();
            if(Tag==TEXT("diffuse_color")||Tag==TEXT("DiffuseColor1")||Tag==TEXT("DiffuseColor2")||Tag==TEXT("B_diffuse_color")||Tag==TEXT("diffuse_color_1")||Tag==TEXT("diffuse_color_2")||Tag==TEXT("B_diffuse_color_1"))
            {
                FLinearColor T=Color;
                if(Tag.StartsWith(TEXT("B_diffuse_color")))T*=.86f;
                T.A=Old.A;
                Coat->SetVectorParameterValueByInfo(Info,T);
            }
        }
    }
}
static URectLightComponent* Window(AActor* Owner,const FVector& Offset,float Width,float Height,FLinearColor Temp)
{
    auto* Area=NewObject<URectLightComponent>(Owner);
    Area->SetMobility(EComponentMobility::Movable);
    Area->SetupAttachment(Owner->GetRootComponent());
    Area->SetRelativeLocation(Offset);
    Area->SetRelativeRotation((FVector(0,0,58)-Offset).Rotation());
    Area->SetLightingChannels(false,true,false);
    Area->SetLightColor(Temp);
    Area->SetIntensityUnits(ELightUnits::Candelas);
    Area->SetIntensity(0.f);
    Area->SetSourceWidth(Width);
    Area->SetSourceHeight(Height);
    Area->SetAttenuationRadius(796.f);
    Area->SetSpecularScale(.57f);
    Area->SetCastShadows(false);
    Area->SetVolumetricScatteringIntensity(0.f);
    Area->RegisterComponent();
    return Area;
}
}
