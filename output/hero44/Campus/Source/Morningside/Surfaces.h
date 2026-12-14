#pragma once

#include "CoreMinimal.h"

struct FCampusSurface
{
    class UMaterialInstanceDynamic* Shader = nullptr;
    float Tile = 200;
    bool bFoliage = false;
    bool bGlass = false;
    bool bDamp = false;
    bool bSculpture = false;
    bool bWeathered = false;

    static FCampusSurface Create(AActor* Owner, const FString& Name, const FColor& Color, bool bDistrict = false);
};

void CaptureReflections(AActor* Owner, const TArray<class UMaterialInstanceDynamic*>& Glass,int32 Local36=0);
